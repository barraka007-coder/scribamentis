"""One model per process. JSON files isolate inference logs from MCP stdio."""
import importlib.metadata
import json
import os
from pathlib import Path
import sys
import time

def write_json(path,value):
    temp=path.with_suffix('.tmp')
    temp.write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf-8')
    temp.replace(path)

def main(request_path,reply_path):
    req=json.loads(Path(request_path).read_text(encoding='utf-8')); reply_path=Path(reply_path)
    # Also protects already-running MCP servers that imported an older Core module.
    mode_path=Path(request_path).parents[2]/'operation-mode.json'
    if mode_path.exists():
        mode=json.loads(mode_path.read_text(encoding='utf-8'))
        expected=req.get('execution_mode','WORK')
        if mode['mode']!=expected:raise RuntimeError(f'Worker requires {expected}; Scribamentis is {mode["mode"]}.')
    import faulthandler
    faulthandler.dump_traceback_later(60,repeat=True)
    print('Scribamentis worker: importing torch',flush=True)
    import torch
    print('Scribamentis worker: torch imported',flush=True)
    from PIL import Image
    torch.set_num_threads(req.get('threads',4))
    device=req.get('device','cpu')
    if device!='cpu' and not torch.cuda.is_available():
        raise RuntimeError('CUDA není dostupná v tomto prostředí. Použijte device=cpu nebo nainstalujte CUDA PyTorch.')
    if device.startswith('cuda'): torch.cuda.reset_peak_memory_stats()
    began=time.monotonic()
    engine=req['engine']; options=req.get('options',{})
    versions={'python':sys.version,'torch':torch.__version__}
    if req.get('operation')=='segment':
        im=Image.open(req['image']).convert('RGB')
        if req.get('method')=='kraken-classic':
            from kraken import binarization,pageseg
            seg=pageseg.segment(binarization.nlbin(im),scale=req.get('line_scale'),maxcolseps=0)
            boxes=seg.get('boxes',[])if isinstance(seg,dict)else[line.bbox for line in seg.lines]
            lines=[{'box':list(box),'polygon':None,'baseline':None}for box in boxes]
        else:
            from kraken import blla
            seg=blla.segment(im,device=device)
            lines=[{'polygon':[list(p) for p in line.boundary], 'baseline':[list(p) for p in line.baseline]} for line in seg.lines]
        write_json(reply_path,{'lines':lines,'method':req.get('method','kraken'),'complete':True,'versions':{'kraken':importlib.metadata.version('kraken')}})
        return
    if engine=='trocr':
        from transformers import TrOCRProcessor,VisionEncoderDecoderModel
        versions['transformers']=importlib.metadata.version('transformers')
        processor=TrOCRProcessor.from_pretrained(req['model_path'],local_files_only=True,use_fast=False)
        model=VisionEncoderDecoderModel.from_pretrained(req['model_path'],local_files_only=True,use_safetensors=True).to(device).eval()
    elif engine=='kraken':
        from kraken.lib import models
        from kraken import rpred
        from kraken.containers import BBoxLine,Segmentation
        versions['kraken']=importlib.metadata.version('kraken')
        model=models.load_any(req['model_path'],device=device)
    else: raise ValueError(f'Unsupported engine: {engine}')
    load_sec=time.monotonic()-began
    previous=json.loads(reply_path.read_text(encoding='utf-8')) if reply_path.exists() else {}
    lines=previous.get('lines',[])
    for index,item in enumerate(req['inputs']):
        if index<len(lines): continue
        t=time.monotonic(); im=Image.open(item['path']).convert('RGB')
        alternatives=[]; character_scores=None
        with torch.inference_mode():
            if engine=='trocr':
                beams=int(options.get('beams',2)); count=int(options.get('alternatives',2))
                pixels=processor(images=im,return_tensors='pt').pixel_values.to(device)
                generated=model.generate(pixels,num_beams=beams,num_return_sequences=count,
                                         max_new_tokens=int(options.get('max_new_tokens',128)),
                                         return_dict_in_generate=True,output_scores=count>1)
                texts=processor.batch_decode(generated.sequences,skip_special_tokens=True)
                scores=getattr(generated,'sequences_scores',None)
                for rank,text in enumerate(texts):
                    alternatives.append({'text':text,'sequence_score':float(scores[rank]) if scores is not None else None,
                                         'score_meaning':'length-normalized beam log score, not calibrated confidence' if scores is not None else None})
                text=texts[0]
                truncated=generated.sequences.shape[-1]>=int(options.get('max_new_tokens',128))+1 and int(generated.sequences[0,-1])!=model.generation_config.eos_token_id
            else:
                # The supplied crop is one line; do not invent a handwritten baseline.
                seg=Segmentation(type='bbox',imagename=item['path'],text_direction='horizontal-lr',
                                 lines=[BBoxLine(id='line',bbox=(0,0,im.width,im.height))],script_detection=False)
                preds=list(rpred.rpred(model,im.convert('L'),seg,bidi_reordering=True))
                text=preds[0].prediction if preds else ''
                character_scores=[float(x) for x in preds[0].confidences] if preds else []
                truncated=False
        lines.append({'index':index,'path':item['path'],'box':item.get('box'),'text':text,
                      'alternatives':alternatives,'confidence':None,'confidence_reason':'No calibrated probability of transcription correctness is available.',
                      'character_scores':character_scores,'character_score_meaning':'Kraken decoder per-character score; uncalibrated' if character_scores is not None else None,
                      'truncated':truncated,'inference_sec':time.monotonic()-t})
        write_json(reply_path,{'lines':lines,'complete':len(lines)==len(req['inputs']),'load_sec':load_sec,'versions':versions,
                              'device':device,'peak_vram_allocated_bytes':torch.cuda.max_memory_allocated() if device.startswith('cuda') else None})
        print(f'{index+1}/{len(req["inputs"])} lines; {time.monotonic()-began:.1f}s elapsed',flush=True)
    del model
    faulthandler.cancel_dump_traceback_later()

if __name__=='__main__':
    main(sys.argv[1],sys.argv[2])
