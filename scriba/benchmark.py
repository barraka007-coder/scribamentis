"""Reproducible evaluation. No reference is inferred from model agreement."""
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import sys
import unicodedata
from .store import atomic_json,sha256,now

def distance(a,b):
    row=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        new=[i]
        for j,y in enumerate(b,1): new.append(min(new[-1]+1,row[j]+1,row[j-1]+(x!=y)))
        row=new
    return row[-1]

def normalize(text,policy='literal-nfc'):
    text=unicodedata.normalize('NFC',text)
    if policy=='literal-nfc': return text
    if policy=='whitespace-nfc': return ' '.join(text.split())
    raise ValueError('Neznámá normalizační politika.')

def metrics(reference,prediction,policy='literal-nfc'):
    a,b=normalize(reference,policy),normalize(prediction,policy)
    if not a: raise ValueError('Prázdná reference se nepoužívá pro CER/WER.')
    aw,bw=a.split(),b.split()
    ce,we=distance(a,b),distance(aw,bw)
    return {'character_errors':ce,'reference_characters':len(a),'cer':ce/len(a),
            'word_errors':we,'reference_words':len(aw),'wer':we/len(aw) if aw else None,'exact':a==b}

def eligible(sample):
    ref=sample.get('reference',{})
    return bool(ref.get('status')=='verified_literal' and ref.get('independently_verified') is True
                and ref.get('verification_source') and ref.get('verification_method') and ref.get('text'))

def entity_metrics(reference_entities,predicted_entities):
    # Entity slots are annotated explicitly; never infer recognition of a name from substring coincidence.
    totals={}
    for category,slots in reference_entities.items():
        predicted=predicted_entities.get(category,{})
        totals[category]={'correct':sum(normalize(str(predicted.get(k,'')))==normalize(str(v)) for k,v in slots.items()),'total':len(slots)}
    return totals

def load_manifest(config,path):
    p=config.input_path(path)
    samples=[json.loads(line) for line in p.read_text(encoding='utf-8-sig').splitlines() if line.strip()]
    seen=set()
    for sample in samples:
        if sample['id'] in seen: raise ValueError('Duplicitní sample id.')
        seen.add(sample['id'])
        image=Path(sample['image'])
        if not image.is_absolute(): image=p.parent/image
        sample['image']=str(config.input_path(image))
        for field in ('period','language','script','quality','difficulty'):
            if field not in sample.get('strata',{}): raise ValueError(f'Chybí strata.{field}')
    return p,samples

def run(core,manifest,model_ids,variant=None,resume=True):
    p,samples=load_manifest(core.config,manifest)
    from .models import all_models
    MODELS=all_models(core.config)
    from .config import ROOT
    run_identity={'manifest_sha256':sha256(p),'model_ids':model_ids,'variant':variant,'normalization':'literal-nfc','benchmark_version':2,
                  'worker_sha256':sha256(ROOT/'scriba'/'worker.py'),
                  'model_revisions':{m:MODELS[m]['revision'] for m in model_ids},
                  'runtime_sha256':{m:sha256(core.config.workers[MODELS[m]['engine']].parent.parent/'scriba-runtime.json') for m in model_ids},
                  'device':core.config.device,'threads':core.config.threads,
                  'sample_hashes':{s['id']:sha256(s['image']) for s in samples}}
    key=hashlib.sha256(json.dumps(run_identity,sort_keys=True).encode()).hexdigest()
    folder=core.config.data_dir/'benchmarks'/key; folder.mkdir(parents=True,exist_ok=True)
    checkpoint=folder/'checkpoint.json'
    old=json.loads(checkpoint.read_text(encoding='utf-8')) if resume and checkpoint.exists() else {'rows':[]}
    rows=old['rows']; finished={(r['sample_id'],r['model_id']) for r in rows if r.get('ok')}
    for sample in samples:
        image=sample['image']
        if variant: image=core.generate_variants(image,[variant])[variant]['path']
        for model_id in model_ids:
            if (sample['id'],model_id) in finished: continue
            print(f'Benchmark: {sample["id"]} / {model_id}; {len(rows)}/{len(samples)*len(model_ids)} položek zaznamenáno',file=sys.stderr,flush=True)
            row={'sample_id':sample['id'],'model_id':model_id,'arm':'B','variant':variant,'strata':sample['strata'],'reference_eligible':eligible(sample)}
            try:
                result=core.transcribe(image,model_id,level=sample.get('level','line'),segmentation=sample.get('segmentation','projection'),
                                       page=sample.get('page',0),line_scale=sample.get('line_scale'),resume=resume)
                raw=result['result']; row.update(ok=True,result_path=result['path'],text=raw['text'],measurement=raw['measurement'],
                                                reused_inference=raw.get('resumed_from_completed_job',False))
                if eligible(sample):
                    row['metrics']=metrics(sample['reference']['text'],raw['text'])
                else: row['metrics']=None
                row['entities']=None # Raw HTR has no entity-slot annotations.
            except Exception as exc: row.update(ok=False,error=str(exc),metrics=None)
            rows=[r for r in rows if (r['sample_id'],r['model_id'])!=(sample['id'],model_id)]+[row]
            atomic_json(checkpoint,{'identity':run_identity,'rows':rows,'updated_at':now()})
    report={'identity':run_identity,'rows':rows,'aggregates':aggregate(rows),'created_at':now()}
    atomic_json(folder/'report.json',report)
    return {'report_path':str(folder/'report.json'),**report}

def aggregate(rows):
    groups=defaultdict(list)
    for row in rows:
        if row.get('ok') and row.get('metrics') is not None:
            groups[(row.get('arm','B'),row.get('model_id'),row.get('variant'))].append(row)
    result=[]
    for (arm,model,variant),items in groups.items():
        ce=sum(r['metrics']['character_errors'] for r in items); nc=sum(r['metrics']['reference_characters'] for r in items)
        we=sum(r['metrics']['word_errors'] for r in items); nw=sum(r['metrics']['reference_words'] for r in items)
        result.append({'arm':arm,'model_id':model,'variant':variant,'verified_samples':len(items),'micro_cer':ce/nc if nc else None,'micro_wer':we/nw if nw else None})
    return result

def score_manual(core,manifest,predictions):
    _,samples=load_manifest(core.config,manifest); by_id={s['id']:s for s in samples}
    path=core.config.input_path(predictions)
    rows=[]
    for line in path.read_text(encoding='utf-8-sig').splitlines():
        if not line.strip(): continue
        pred=json.loads(line); sample=by_id[pred['sample_id']]
        if pred['arm'] not in ('A','C','D'): raise ValueError('Ruční vstup: arm A, C nebo D.')
        for field in ('codex_identity','context_id','input_artifacts','elapsed_sec','text'):
            if field not in pred: raise ValueError(f'Chybí {field}.')
        if not isinstance(pred['text'],str) or not pred['codex_identity'] or not pred['context_id']:
            raise ValueError('Ruční přepis vyžaduje text a neprázdnou identifikaci Codexu i kontextu.')
        if not isinstance(pred['input_artifacts'],list) or not pred['input_artifacts']:
            raise ValueError('Dokumentujte skutečné vstupy experimentu v input_artifacts.')
        if not isinstance(pred['elapsed_sec'],(int,float)) or pred['elapsed_sec']<0:
            raise ValueError('elapsed_sec musí být nezáporné číslo.')
        row=dict(pred,ok=True,reference_eligible=eligible(sample),strata=sample['strata'],metrics=None)
        if eligible(sample):
            row['metrics']=metrics(sample['reference']['text'],pred['text'])
            row['entities']=entity_metrics(sample['reference'].get('entities',{}),pred.get('entities',{}))
        rows.append(row)
    report={'rows':rows,'aggregates':aggregate(rows),'created_at':now(), 'limitation':'Obsluha dokládá oddělení kontextů A/C/D. SCRIBA neprovádí automatické volání Codexu.'}
    dest=core.config.data_dir/'benchmarks'/('manual-'+sha256(path)+'.json'); atomic_json(dest,report)
    return {'report_path':str(dest),**report}
