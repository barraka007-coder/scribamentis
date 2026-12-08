import difflib
import hashlib
import json
import logging
import os
from pathlib import Path
import platform
import subprocess
import sys
import time
import psutil
from filelock import FileLock
from .config import Config,ROOT
from . import images
from .models import MODELS,all_models,available,list_models,model_path
from .store import Store,atomic_json,now,sha256
from .operations import operation,state

class Core:
    def __init__(self,config=None,execution_mode='WORK'):
        self.config=config or Config.load(); self.store=Store(self.config)
        self.execution_mode=execution_mode

    def list_models(self): return list_models(self.config)
    def search_knowledge(self,**kwargs):
        from .knowledge import search
        return search(self.config,**kwargs)
    def inspect_document(self,path): return images.inspect_document(self.config,path)
    def crop_image(self,path,box,page=0): return images.crop_image(self.config,self.store,path,box,page)
    def preprocess_image(self,path,operations,page=0): return images.preprocess_image(self.config,self.store,path,operations,page)
    def generate_variants(self,path,names=None,page=0): return images.generate_variants(self.config,self.store,path,names,page)
    def isolate_line(self,path,polygon,page=0): return images.polygon_crop(self.config,self.store,path,polygon,page)

    def _worker(self,engine,request,job_dir,resume=True):
        python=self.config.workers[engine]
        if not python.is_file(): raise RuntimeError(f'Nenainstalované prostředí: {python}. Spusťte install.bat.')
        job_dir.mkdir(parents=True,exist_ok=True)
        req=job_dir/'request.json'; reply=job_dir/'reply.json'; log=job_dir/'worker.log'
        if reply.exists() and not resume:
            # Keep the prior run as evidence instead of overwriting its checkpoint.
            reply.rename(job_dir/('reply-'+str(time.time_ns())+'.json'))
        if state(self.config)['mode']!=self.execution_mode:
            raise RuntimeError(f'Inference vyžaduje režim {self.execution_mode}; aktuálně {state(self.config)["mode"]}.')
        if reply.exists():
            result=json.loads(reply.read_text(encoding='utf-8'))
            if result.get('complete') and result.get('measurement'):
                return dict(result,resumed_from_completed_job=True)
        request=dict(request,device=self.config.device,threads=self.config.threads,execution_mode=self.execution_mode)
        atomic_json(req,request)
        worker_snapshot=job_dir/'worker-source.py'
        worker_snapshot.write_bytes((ROOT/'scriba'/'worker.py').read_bytes())
        env=dict(os.environ,HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',HF_HUB_DISABLE_TELEMETRY='1',PYTHONUTF8='1',TOKENIZERS_PARALLELISM='false',OMP_NUM_THREADS=str(self.config.threads))
        queued=time.monotonic(); peak_rss=0
        with operation(self.config,self.execution_mode,'recognition/evaluation'):
            queue_wait_sec=time.monotonic()-queued
            began=time.monotonic()
            with log.open('a',encoding='utf-8') as stream:
                process=subprocess.Popen([str(python),str(worker_snapshot),str(req),str(reply)],cwd=ROOT,env=env,stdin=subprocess.DEVNULL,stdout=stream,stderr=stream,
                                         creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0)
                active_path=self.config.data_dir/'active-worker.json'
                atomic_json(active_path,{'pid':process.pid,'engine':engine,'model_path':request.get('model_path'),'operation':request.get('operation','transcribe'),'started_at':now()})
                last=0
                try:
                    while process.poll() is None:
                        try:
                            proc=psutil.Process(process.pid)
                            peak_rss=max(peak_rss,proc.memory_info().rss+sum(c.memory_info().rss for c in proc.children(recursive=True) if c.is_running()))
                        except (psutil.NoSuchProcess,psutil.AccessDenied): pass
                        elapsed=time.monotonic()-began
                        if elapsed>self.config.worker_timeout_sec:
                            raise TimeoutError(f'Inference překročila {self.config.worker_timeout_sec}s. Checkpoint: {job_dir}')
                        if elapsed-last>=15:
                            print(f'Scribamentis {engine}: {elapsed:.0f}s; peak RSS {peak_rss/1024**2:.0f} MiB; log {log}',file=sys.stderr,flush=True)
                            last=elapsed
                        time.sleep(0.1)
                except BaseException:
                    try:
                        for child in psutil.Process(process.pid).children(recursive=True): child.kill()
                    except psutil.Error: pass
                    process.kill(); process.wait()
                    raise
                finally:
                    active_path.unlink(missing_ok=True)
        if process.returncode:
            tail=log.read_text(encoding='utf-8',errors='replace')[-3500:]
            raise RuntimeError(f'Worker selhal ({process.returncode}), log {log}:\n{tail}')
        result=json.loads(reply.read_text(encoding='utf-8'))
        result['measurement']={'wall_sec':time.monotonic()-began,'peak_rss_sampled_bytes':peak_rss,'rss_sample_interval_sec':0.1,
                               'includes_model_loading':True,'queue_wait_sec':queue_wait_sec,'measured_at':now()}
        atomic_json(reply,result)
        return result

    def segment_page(self,path,method='projection',page=0,line_scale=None):
        if line_scale is not None and not 5<=float(line_scale)<=300: raise ValueError('line_scale: 5–300 pixelů.')
        image=images.open_image(self.config,path,page)
        source=self.store.image(image,path,{'type':'frame','page':page,'exif_oriented':True})['path']
        lines=[]
        if method=='projection':
            for box in images.projection_boxes(image):
                crop=self.crop_image(source,box)
                lines.append({'box':box,'path':crop['path'],'polygon':None})
            warning='Heuristická jednosloupcová segmentace. Tabulky, spojité tahy a složitý layout vyžadují kontrolu nebo Kraken blla.'
        elif method in ('kraken','kraken-classic'):
            key=hashlib.sha256((sha256(source)+method+str(line_scale)+sha256(ROOT/'scriba'/'worker.py')).encode()).hexdigest()
            response=self._worker('kraken',{'engine':'kraken','operation':'segment','image':source,'method':method,'line_scale':line_scale},self.config.data_dir/'jobs'/key)
            for line in response['lines']:
                if line.get('polygon'):
                    isolated=self.isolate_line(source,line['polygon'])
                    lines.append(dict(line,path=isolated['path'],box=isolated['operation']['box']))
                else:
                    crop=self.crop_image(source,[int(v) for v in line['box']])
                    lines.append(dict(line,path=crop['path']))
            warning=('Klasická segmentace jediného sloupce; měřítko je odhad výšky písma v pixelech. Ověřte fragmentaci a ořez tahů.' if method=='kraken-classic' else 'Neurální polygony jsou odhad. Tahy spojené uvnitř polygonu nejsou fyzicky odděleny.')
        else: raise ValueError('method musí být projection, kraken nebo kraken-classic.')
        return {'source':self.store.provenance(source),'method':method,'page':page,'line_scale':line_scale,'lines':lines,'warning':warning}

    def transcribe(self,path,model_id,level='line',segmentation='projection',page=0,beams=2,alternatives=2,max_new_tokens=128,resume=True,line_scale=None):
        registry=all_models(self.config)
        if model_id not in registry: raise ValueError('Neznámý model.')
        if not available(self.config,model_id): raise RuntimeError(f'Váhy {model_id} nejsou připravené. Spusťte download-models.bat {model_id}.')
        if not (1<=beams<=8 and 1<=alternatives<=beams and 1<=max_new_tokens<=512): raise ValueError('beams 1–8, alternatives 1–beams, max_new_tokens 1–512.')
        if level not in ('page','line','word','crop'): raise ValueError('level: page, line, word nebo crop.')
        spec=registry[model_id]
        source=self.store.snapshot(path)
        if level=='page':
            segmentation_result=self.segment_page(source,segmentation,page,line_scale)
            inputs=segmentation_result['lines']
        else:
            image=images.open_image(self.config,source,page)
            frame=self.store.image(image,source,{'type':'inference_frame','page':page,'exif_oriented':True})
            inputs=[{'path':frame['path'],'box':[0,0,image.width,image.height]}]
            segmentation_result=None
        if not inputs: raise ValueError('Segmentace nenašla žádný řádek. Zkontrolujte výřez nebo použijte jinou metodu.')
        options={'beams':beams,'alternatives':alternatives,'max_new_tokens':max_new_tokens}
        runtime_marker=self.config.workers[spec['engine']].parent.parent/'scriba-runtime.json'
        identity={'image_sha256':sha256(source),'model_id':model_id,'revision':spec['revision'],'level':level,'page':page,
                  'segmentation':segmentation if level=='page' else None,'line_scale':line_scale,'options':options,'device':self.config.device,'threads':self.config.threads,
                  'input_hashes':[sha256(item['path']) for item in inputs],'adapter_version':1,
                  'worker_sha256':sha256(ROOT/'scriba'/'worker.py'),
                  'runtime_sha256':sha256(runtime_marker) if runtime_marker.is_file() else None}
        key=hashlib.sha256(json.dumps(identity,sort_keys=True).encode()).hexdigest()
        result=self._worker(spec['engine'],{'engine':spec['engine'],'model_path':str(model_path(self.config,model_id)),
                                          'inputs':inputs,'options':options},self.config.data_dir/'jobs'/key,resume)
        result.update(model_id=model_id,model_revision=spec['revision'],model=spec,image_path=source,level=level,page=page,
                      job_id=key,identity=identity,segmentation=segmentation_result,status='unverified_machine',
                      warning='Slovo/výřez je experimentální vstup řádkového modelu.' if level in ('word','crop') else None)
        # Fresh image paths may differ from a resumed job. Return the actual checkpoint paths.
        result['text']='\n'.join(line['text'] for line in result['lines'])
        return self.store.save_result(result)

    def transcribe_all(self,path,model_ids=None,**options):
        ids=model_ids if model_ids is not None else [k for k in all_models(self.config) if available(self.config,k)]
        if not ids: raise RuntimeError('Žádné stažené modely.')
        results=[]
        for index,model_id in enumerate(ids,1):
            print(f'Scribamentis {index}/{len(ids)}: {model_id}',file=sys.stderr,flush=True)
            try: results.append({'model_id':model_id,'ok':True,**self.transcribe(path,model_id,**options)})
            except Exception as exc:
                logging.exception('Inference failed: %s',model_id)
                results.append({'model_id':model_id,'ok':False,'error':str(exc)})
        return {'independent':True,'voting':False,'results':results}

    def compare_results(self,results):
        normalized=[r.get('result',r) for r in results]
        texts=[None if r.get('ok') is False or r.get('error') else r.get('text','') for r in normalized]
        return {'results':[{'model_id':r.get('model_id'),'text':t,'error':r.get('error'),'ok':t is not None} for r,t in zip(normalized,texts)],
                'pairwise':[{'left':i,'right':j,'identical':texts[i]==texts[j] if texts[i] is not None and texts[j] is not None else None,
                             'diff':list(difflib.ndiff(texts[i].splitlines(),texts[j].splitlines())) if texts[i] is not None and texts[j] is not None else None}
                            for i in range(len(texts)) for j in range(i+1,len(texts))],
                'decision':None,'warning':'Shoda je pouze shoda; není důkaz správnosti.'}

    def save_result(self,result): return self.store.save_result(result)
    def save_correction(self,**kwargs): return self.store.save_correction(**kwargs)

    def get_system_status(self):
        import shutil
        mem=psutil.virtual_memory()
        active_path=self.config.data_dir/'active-worker.json'
        try:
            active=json.loads(active_path.read_text(encoding='utf-8'))
            if not psutil.pid_exists(active['pid']): active=None
        except (OSError,ValueError,KeyError): active=None
        active_operation=None;active_training=None
        try:
            record=json.loads((self.config.data_dir/'active-operation.json').read_text(encoding='utf-8'))
            if psutil.pid_exists(record['pid']):active_operation=record
        except (OSError,ValueError,KeyError):pass
        if active_operation and active_operation.get('name','').startswith(('fine-tune:','image-only-pretraining:','self-supervised-pretraining:')):
            ident=active_operation['name'].partition(':')[2]
            folder=(self.config.data_dir/'m1/experiments'/ident).resolve()
            if folder.parent==(self.config.data_dir/'m1/experiments').resolve():
                try:
                    progress=json.loads((folder/'manifest.json').read_text(encoding='utf-8'))
                    active_training={'experiment_id':ident,'progress_source':'latest_saved_checkpoint','checkpoint_updated_at':progress.get('updated_at'),
                                     'cursor':progress.get('cursor'),'epochs_total':progress.get('spec',{}).get('epochs'),
                                     'checkpoint_status':progress.get('status'),'peak_rss_bytes':progress.get('peak_rss_bytes')}
                except (OSError,ValueError):active_training={'experiment_id':ident,'progress_source':'manifest_not_available_yet'}
        hardware_path=ROOT/'docs'/'evidence'/'hardware.json'
        hardware=json.loads(hardware_path.read_text(encoding='utf-8')) if hardware_path.is_file() else None
        return {'application_name':'Scribamentis','platform':platform.platform(),'processor':platform.processor(),'logical_cpus':os.cpu_count(),
                'ram_total_bytes':mem.total,'ram_available_bytes':mem.available,'disk_free_bytes':shutil.disk_usage(self.config.data_dir).free,
                'device':self.config.device,'loaded_models':None if active or active_operation else [],'active_worker':active,
                'active_operation':active_operation,'active_training':active_training,'execution':'sequential isolated processes; models released on process exit',
                'operation_mode':state(self.config),'project_dir':str(ROOT),'data_dir':str(self.config.data_dir),'model_dir':str(self.config.model_dir),'hardware_at_installation':hardware,'models':self.list_models()}
