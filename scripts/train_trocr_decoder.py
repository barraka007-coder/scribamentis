"""Parameter-efficient local TrOCR adaptation: frozen encoder, one decoder block trained."""
import argparse,hashlib,importlib.metadata,json,math,os,random,signal,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',TOKENIZERS_PARALLELISM='false')
import numpy as np
import psutil,torch
from PIL import Image
from transformers import TrOCRProcessor,VisionEncoderDecoderModel
from transformers.modeling_outputs import BaseModelOutput
from scriba.config import Config
from scriba.models import MODELS
from scriba.operations import operation,stop_requested
from scriba.benchmark import metrics
from scriba.store import atomic_json,sha256,now
from scriba.training_paths import TrainingPaths,validate_supervised_rows,supervised_target_corrections

def load(p):return[json.loads(s)for s in p.read_text(encoding='utf-8').splitlines()if s.strip()]
def phash(module):
 h=hashlib.sha256()
 for name,p in module.named_parameters():h.update(name.encode());h.update(p.detach().cpu().contiguous().numpy().tobytes())
 return h.hexdigest()
def main():
 parser=argparse.ArgumentParser();parser.add_argument('--config',required=True);parser.add_argument('--path-map');parser.add_argument('--resume',action='store_true');parser.add_argument('--interrupt-after-steps',type=int);parser.add_argument('--interrupt-after-microsteps',type=int);args=parser.parse_args()
 config=Config.load();m1=config.data_dir/'m1';paths=TrainingPaths(args.path_map)
 spec=json.loads(Path(args.config).read_text(encoding='utf-8'));args.model=spec['base_model_id'];ident=spec['id']
 if MODELS[args.model]['engine']!='trocr':raise ValueError('TrOCR model required.')
 if spec['device']!='cpu'or spec['seed']!=17 or spec['epochs']!=5 or spec['batch_size']!=1:raise ValueError('This TrOCR trainer supports its verified CPU/seed17/five-epoch/batch1 settings.')
 accumulation=spec.get('gradient_accumulation',1);max_rss_gib=spec.get('max_rss_gib',3.5)
 if type(accumulation)is not int or accumulation<1:raise ValueError('gradient_accumulation must be a positive integer.')
 if not isinstance(max_rss_gib,(int,float))or not math.isfinite(max_rss_gib)or max_rss_gib<=0:raise ValueError('max_rss_gib must be finite and positive.')
 folder=m1/'experiments'/ident
 if folder.resolve().parent!=(m1/'experiments').resolve():raise ValueError('Invalid experiment ID.')
 folder.mkdir(parents=True,exist_ok=True)
 if __import__('shutil').disk_usage(folder).free<3*1024**3:raise RuntimeError('Less than 3 GiB disk reserve for derived weights/checkpoint.')
 cfg=m1/'experiment-configs'/(ident+'.json')
 if cfg.exists()and json.loads(cfg.read_text(encoding='utf-8'))!=spec:raise ValueError('Frozen spec conflict.')
 if not cfg.exists():atomic_json(cfg,spec)
 torch.set_num_threads(spec['threads']);torch.manual_seed(17);np.random.seed(17);random.seed(17)
 source=paths.resolve(spec['base_model']);source_hash=sha256(source/'model.safetensors');checkpoint=folder/'checkpoint.pt'
 with operation(config,'TRAINING','fine-tune:'+ident):
  train_rows=paths.rows(spec['train']);val_rows=paths.rows(spec['validation']);hashes={k:sha256(paths.resolve(spec[k]))for k in('train','validation')}
  validate_supervised_rows(train_rows,val_rows,spec.get('categories',('A','B')),superseded=supervised_target_corrections(m1))
  processor=TrOCRProcessor.from_pretrained(source,local_files_only=True,use_fast=False)
  model=VisionEncoderDecoderModel.from_pretrained(source,local_files_only=True,use_safetensors=True)
  model.requires_grad_(False);tail=model.decoder.model.decoder.layers[-1];tail.requires_grad_(True)
  optimizer=torch.optim.AdamW(tail.parameters(),lr=spec['lr'],weight_decay=0)
  initial=phash(tail);cursor={'epoch':0,'position':0,'step':0,'microstep':0,'pending_microsteps':0,'best_cer':None,'best_epoch':None};history=[];began=time.monotonic();peak=0
  feature_dir=m1/'features'/args.model;feature_dir.mkdir(parents=True,exist_ok=True)
  def prepare(rows):
   prepared=[];model.eval()
   for i,row in enumerate(rows):
    text=row['literal_text'];ids=processor.tokenizer.encode(text,add_special_tokens=True)
    if len(ids)>128:raise ValueError('Target exceeds declared sequence limit; not silently truncated.')
    decoded=processor.tokenizer.decode(processor.tokenizer.encode(text,add_special_tokens=False),clean_up_tokenization_spaces=False)
    if decoded!=text:raise ValueError('Tokenizer target roundtrip mismatch.')
    key=hashlib.sha256((source_hash+row['image_sha256']+'processor-default-v1').encode()).hexdigest();cache=feature_dir/(key+'.pt')
    if cache.exists():feature=torch.load(cache,map_location='cpu',weights_only=True)
    else:
     with Image.open(row['image'])as image:pixels=processor(images=image.convert('RGB'),return_tensors='pt').pixel_values
     with torch.no_grad():feature=model.encoder(pixel_values=pixels).last_hidden_state.detach()
     torch.save(feature,cache)
    prepared.append((row,feature,torch.tensor([ids],dtype=torch.long)))
    print(f'Frozen encoder {i+1}/{len(rows)}; feature cached',flush=True)
   return prepared
  training=prepare(train_rows);validation=prepare(val_rows)
  if checkpoint.exists()and not args.resume:raise ValueError('Use --resume; experiment exists.')
  legacy_checkpoint=False
  if args.resume:
   c=torch.load(checkpoint,map_location='cpu',weights_only=False)
   legacy_checkpoint='gradient_accumulation'not in c
   if c['spec']!=spec or c['dataset_hashes']!=hashes or c['source_sha256']!=source_hash:raise ValueError('Resume identity mismatch.')
   if c.get('gradient_accumulation',1)!=accumulation:raise ValueError('Checkpoint gradient accumulation mismatch; legacy checkpoints support only accumulation=1.')
   tail.load_state_dict(c['tail']);optimizer.load_state_dict(c['optimizer']);cursor=c['cursor'];history=c['history'];initial=c['initial_hash']
   cursor.setdefault('microstep',cursor['step']);cursor.setdefault('pending_microsteps',0)
   expected_pending=0 if cursor['position']==len(train_rows)else cursor['position']%accumulation
   if cursor['pending_microsteps']!=expected_pending:raise ValueError('Checkpoint accumulation cursor mismatch.')
   gradients=c.get('pending_gradients',{})
   if cursor['pending_microsteps']and not gradients:raise ValueError('Missing pending gradients in interrupted accumulation window.')
   for name,p in tail.named_parameters():p.grad=gradients[name].clone()if name in gradients else None
   random.setstate(c['random']);np.random.set_state(c['numpy']);torch.set_rng_state(c['torch'])
  stop={'value':False};signal.signal(signal.SIGINT,lambda *_:stop.update(value=True))
  manifest={'experiment_id':ident,'spec':spec,'dataset_hashes':hashes,'base_sha256':source_hash,'parameter_count':sum(p.numel()for p in model.parameters()),
       'runtime_path_map':paths.describe(),'resolved_base_model':str(source),
       'trainable_parameters':sum(p.numel()for p in model.parameters()if p.requires_grad),'initial_parameter_hash':initial,
       'effective_gradient_accumulation':accumulation,'effective_max_rss_gib':max_rss_gib,
       'training_sample_ids':[r['id']for r in train_rows],'validation_sample_ids':[r['id']for r in val_rows],
       'versions':{n:importlib.metadata.version(n)for n in('torch','transformers','Pillow')},'test_data_loaded_during_training':False,
       'resumed_from_checkpoint':args.resume,'resumed_legacy_checkpoint':legacy_checkpoint,'start_step_this_invocation':cursor['step'],'start_microstep_this_invocation':cursor['microstep'],
       'resumed_pending_microsteps':cursor['pending_microsteps'],'decoder_start_token_id':model.config.decoder_start_token_id,
       'status':'training','hardware':{'device':'cpu','ram_bytes':psutil.virtual_memory().total}}
  def save(status):
   gradients={name:p.grad.detach().cpu().clone()for name,p in tail.named_parameters()if p.grad is not None}if cursor['pending_microsteps']else{}
   temp=checkpoint.with_suffix('.tmp');torch.save({'tail':tail.state_dict(),'optimizer':optimizer.state_dict(),'cursor':dict(cursor),'history':history,
       'gradient_accumulation':accumulation,'pending_gradients':gradients,
       'spec':spec,'dataset_hashes':hashes,'source_sha256':source_hash,'initial_hash':initial,
       'random':random.getstate(),'numpy':np.random.get_state(),'torch':torch.get_rng_state()},temp);temp.replace(checkpoint)
   manifest.update(status=status,cursor=dict(cursor),history=history,parameter_hash=phash(tail),parameters_updated=phash(tail)!=initial,
       peak_rss_bytes=peak,wall_sec_this_invocation=time.monotonic()-began,updated_at=now());atomic_json(folder/'manifest.json',manifest)
  try:
   while cursor['epoch']<spec['epochs']:
    indices=list(range(len(training)));random.Random(17+cursor['epoch']).shuffle(indices);model.train();model.encoder.eval();torch.set_grad_enabled(True)
    loss_sum=cursor.get('loss_sum',0.0)
    for pos in range(cursor['position'],len(indices)):
     row,feature,labels=training[indices[pos]]
     if not cursor['pending_microsteps']:optimizer.zero_grad()
     output=model(encoder_outputs=BaseModelOutput(last_hidden_state=feature),labels=labels,use_cache=False)
     loss=output.loss
     if not torch.isfinite(loss):raise RuntimeError('Non-finite TrOCR loss.')
     window_size=min(accumulation,len(indices)-(pos//accumulation)*accumulation)
     (loss/window_size).backward();loss_sum+=float(loss.detach());cursor['pending_microsteps']+=1
     updated=cursor['pending_microsteps']==window_size
     if updated:
      torch.nn.utils.clip_grad_norm_(tail.parameters(),1);optimizer.step();cursor.update(step=cursor['step']+1,pending_microsteps=0)
     cursor.update(position=pos+1,microstep=cursor['microstep']+1,loss_sum=loss_sum);peak=max(peak,psutil.Process().memory_info().rss)
     if peak>max_rss_gib*1024**3:raise MemoryError('TrOCR sampled training RSS bound exceeded: '+str(max_rss_gib)+' GiB.')
     if updated and cursor['step']%10==0:save('training')
     if stop['value']or stop_requested(config)or(args.interrupt_after_steps and cursor['step']>=args.interrupt_after_steps)or(args.interrupt_after_microsteps and cursor['microstep']>=args.interrupt_after_microsteps):save('interrupted');return
    model.eval();scores=[]
    with torch.inference_mode():
     for row,feature,labels in validation:
      generated=model.generate(encoder_outputs=BaseModelOutput(last_hidden_state=feature),num_beams=2,max_new_tokens=128)
      text=processor.batch_decode(generated,skip_special_tokens=True)[0];scores.append({'id':row['id'],'text':text,'reference':row['literal_text'],'metrics':metrics(row['literal_text'],text)})
    ce=sum(r['metrics']['character_errors']for r in scores);nc=sum(r['metrics']['reference_characters']for r in scores);cer=ce/nc
    history.append({'epoch':cursor['epoch']+1,'train_loss':loss_sum/len(indices),'validation_cer':cer,'validation_rows':scores})
    if cursor['best_cer']is None or cer<cursor['best_cer']:
     cursor.update(best_cer=cer,best_epoch=cursor['epoch']+1);temp=folder/'best-tail.tmp';torch.save(tail.state_dict(),temp);temp.replace(folder/'best-tail.pt')
    cursor.update(epoch=cursor['epoch']+1,position=0,loss_sum=0.0);save('training')
    print(f"TrOCR epoch {cursor['epoch']}/5; val CER {cer}; loss {history[-1]['train_loss']:.4f}; updates {cursor['step']}; microsteps {cursor['microstep']}; accumulation {accumulation}; ETA {(time.monotonic()-began)/cursor['epoch']*(5-cursor['epoch']):.0f}s",flush=True)
   save('trained_exporting');tail.load_state_dict(torch.load(folder/'best-tail.pt',map_location='cpu',weights_only=True))
   model.save_pretrained(folder/'best',safe_serialization=True);processor.save_pretrained(folder/'best')
   manifest.update(status='complete',best_model_sha256=sha256(folder/'best/model.safetensors'),base_unchanged=sha256(source/'model.safetensors')==source_hash,
       exported_parameter_hash=phash(tail),updated_at=now());atomic_json(folder/'manifest.json',manifest)
  except BaseException:save('failed_checkpoint_saved');raise
 print(json.dumps({'experiment_id':ident,'status':'complete','trainable_parameters':manifest['trainable_parameters'],'peak_rss_bytes':peak}))
if __name__=='__main__':main()
