from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import uuid

STATES = {'unverified_machine','hypothesis','genealogically_supported','verified_literal'}

def now():
    return datetime.now(timezone.utc).isoformat()

def sha256(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
    return h.hexdigest()

def atomic_json(path, data):
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    temp=path.with_name(path.name+'.'+uuid.uuid4().hex+'.tmp')
    temp.write_text(json.dumps(data,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
    temp.replace(path)

class Store:
    def __init__(self,config):
        self.config=config; config.prepare()

    def snapshot(self,path):
        """Store exact original bytes; external file stays untouched."""
        path=self.config.input_path(path)
        if path.parent==self.config.data_dir/'images' and path.with_suffix(path.suffix+'.json').is_file():
            self.provenance(path)
            return str(path)
        checksum=sha256(path)
        dest=self.config.data_dir/'images'/(checksum+path.suffix.lower())
        if not dest.exists():
            temp=dest.with_name(dest.name+'.'+uuid.uuid4().hex+'.tmp')
            shutil.copyfile(path,temp)
            if sha256(temp)!=checksum:
                temp.unlink()
                raise RuntimeError('Zdroj se během čtení změnil. Zopakujte operaci.')
            temp.replace(dest)
        meta=dest.with_suffix(dest.suffix+'.json')
        if not meta.exists():
            atomic_json(meta,{'kind':'original_snapshot','path':str(dest),'sha256':checksum,'source_path':str(path),'created_at':now(),'operations':[]})
        return str(dest)

    def provenance(self,path):
        p=self.config.input_path(path); sidecar=p.with_suffix(p.suffix+'.json')
        # Sidecars are trusted only in our own managed image directory.
        if p.parent==(self.config.data_dir/'images') and sidecar.is_file():
            meta=json.loads(sidecar.read_text(encoding='utf-8'))
            if meta.get('sha256')!=sha256(p):
                raise ValueError(f'Obrazový artefakt byl změněn mimo Scribamentis; jeho původ už nelze potvrdit: {p}')
            return meta
        return {'kind':'external','path':str(p),'sha256':sha256(p),'source_path':str(p)}

    def image(self,image,parent,operation):
        parent=self.snapshot(parent) if self.provenance(parent)['kind']=='external' else str(self.config.input_path(parent))
        dest=self.config.data_dir/'images'/(uuid.uuid4().hex+'.png')
        image.save(dest,format='PNG')
        meta={'kind':'working_variant','path':str(dest),'sha256':sha256(dest),'parent':self.provenance(parent),
              'operation':operation,'created_at':now(),'generatively_reconstructed':False}
        atomic_json(dest.with_suffix('.png.json'),meta)
        return meta

    def save_result(self,result):
        if result.get('status') not in (None,'unverified_machine'):
            raise ValueError('Výsledek modelu musí mít stav unverified_machine. Interpretace patří do samostatné opravy.')
        result=dict(result,status='unverified_machine',schema_version=1,id=uuid.uuid4().hex,saved_at=now())
        if result.get('image_path'):
            image=self.snapshot(result['image_path'])
            result['image_path']=image; result['provenance']=self.provenance(image)
        path=self.config.data_dir/'results'/(result['id']+'.json')
        atomic_json(path,result)
        return {'id':result['id'],'path':str(path),'result':result}

    def save_correction(self,result_id,text,status,verification_source='',verification_method='',interpretation=''):
        if not result_id.isalnum(): raise ValueError('Neplatné ID výsledku.')
        result_path=self.config.data_dir/'results'/(result_id+'.json')
        if not result_path.is_file(): raise ValueError('Výsledek neexistuje.')
        if status not in STATES-{'unverified_machine'}: raise ValueError('Neplatný stav opravy.')
        if status in ('verified_literal','genealogically_supported') and not (verification_source.strip() and verification_method.strip()):
            raise ValueError('Ověřená oprava i podpořená identifikace vyžaduje zdroj a způsob ověření.')
        record={'id':uuid.uuid4().hex,'schema_version':1,'result_id':result_id,'text':text,'status':status,
                'verification_source':verification_source,'verification_method':verification_method,'interpretation':interpretation,'created_at':now(),
                'training_eligible':status=='verified_literal'}
        path=self.config.data_dir/'corrections'/(record['id']+'.json')
        atomic_json(path,record)
        return {'path':str(path),**record}
