import hashlib
import json
from pathlib import Path
import shutil
import sys
import time
import urllib.request
from .models import MODELS,DEFAULT_MODELS

def digest(path, algorithm='sha256'):
    h=hashlib.new(algorithm)
    with Path(path).open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''): h.update(block)
    return h.hexdigest()

def fetch(url, target, size, checksum=None, algorithm='sha256'):
    """Range resume, disk preflight, streamed hashing and atomic completion."""
    target=Path(target)
    target.parent.mkdir(parents=True,exist_ok=True)
    if target.exists() and target.stat().st_size==size and (not checksum or digest(target,algorithm)==checksum):
        print(f'cache: {target.name}',file=sys.stderr,flush=True)
        return
    part=target.with_name(target.name+'.part')
    start=part.stat().st_size if part.exists() else 0
    if start>size:
        raise ValueError(f'Neplatná velikost částečného souboru: {part}')
    if start==size and (not checksum or digest(part,algorithm)==checksum):
        part.replace(target)
        return
    if start==size:
        part.rename(part.with_name(part.name+'.corrupt-'+str(time.time_ns())))
        start=0
    if shutil.disk_usage(target.parent).free < (size-start)+512*1024**2:
        raise RuntimeError(f'Nedostatek místa pro {target}; nutná rezerva 512 MiB.')
    headers={'User-Agent':'SCRIBA-M0/0.1'}
    if start: headers['Range']=f'bytes={start}-'
    with urllib.request.urlopen(urllib.request.Request(url,headers=headers),timeout=120) as response:
        if start and (response.status!=206 or not response.headers.get('Content-Range','').startswith(f'bytes {start}-')):
            start=0
        done=start; began=time.monotonic(); last=0
        with part.open('ab' if start else 'wb') as f:
            while block:=response.read(1024*1024):
                f.write(block); done+=len(block)
                elapsed=time.monotonic()-began
                if elapsed-last>=5:
                    rate=(done-start)/elapsed
                    print(f'{target.name}: {done/1e6:.1f}/{size/1e6:.1f} MB; ETA {(size-done)/max(rate,1):.0f}s',file=sys.stderr,flush=True)
                    last=elapsed
    if part.stat().st_size!=size or (checksum and digest(part,algorithm)!=checksum):
        raise RuntimeError(f'Integrita staženého souboru nesouhlasí: {part}')
    part.replace(target)

def download_models(config, model_ids=None):
    config.prepare()
    for model_id in model_ids or DEFAULT_MODELS:
        spec=MODELS[model_id]; folder=config.model_dir/model_id
        folder.mkdir(parents=True,exist_ok=True)
        if spec['engine']=='trocr':
            endpoint=f"https://huggingface.co/api/models/{spec['repo']}/revision/{spec['revision']}?blobs=true"
            with urllib.request.urlopen(endpoint,timeout=60) as response: meta=json.load(response)
            if meta['sha']!=spec['revision']: raise RuntimeError('HF metadata neodpovídají připnuté revizi.')
            files=[f for f in meta['siblings'] if f['rfilename'] in ('config.json','generation_config.json','preprocessor_config.json','tokenizer_config.json','tokenizer.json','vocab.json','merges.txt','special_tokens_map.json','model.safetensors','LICENSE','README.md')]
            total=sum(f['size'] for f in files)
            print(f'{model_id}: {total/1e9:.3f} GB; volno {shutil.disk_usage(folder).free/1e9:.1f} GB',file=sys.stderr,flush=True)
            for f in files:
                sha=f.get('lfs',{}).get('sha256')
                fetch(f"https://huggingface.co/{spec['repo']}/resolve/{spec['revision']}/{f['rfilename']}",folder/f['rfilename'],f['size'],sha)
        else:
            with urllib.request.urlopen(f"https://zenodo.org/api/records/{spec['zenodo_record']}",timeout=60) as response: meta=json.load(response)
            f=next(x for x in meta['files'] if x['key']==spec['filename'])
            checksum=f['checksum'].split(':',1)
            fetch(spec['url'],folder/spec['filename'],f['size'],checksum[1],checksum[0])
        manifest={'model_id':model_id,'identity':spec,'metadata':meta,'downloaded_at':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())}
        (folder/'download-manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
