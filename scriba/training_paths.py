"""Relocate training inputs without changing frozen manifests or checkpoint identity."""
import json
from pathlib import Path
from .store import sha256


def supervised_target_corrections(m1):
    path=Path(m1)/'supervised-target-corrections.json'
    if not path.exists():return{}
    body=json.loads(path.read_text(encoding='utf-8'))
    if body.get('format')!='scriba-supervised-target-corrections-v1'or not isinstance(body.get('superseded_samples'),dict):raise ValueError('Invalid supervision corrections registry.')
    return body['superseded_samples']


def validate_supervised_rows(training,validation,categories=('A','B'),*,superseded=()):
    """Reject wrong-purpose manifests before loading weights or encoding targets."""
    allowed=set(categories)
    if not allowed or not allowed<={'A','B'}:
        raise ValueError('Supervised training allows only explicit categories A/B.')
    if not training or not validation:
        raise ValueError('Supervised train and validation must both be nonempty.')
    for split,rows in(('train',training),('validation',validation)):
        for row in rows:
            if row.get('id')in superseded:
                raise ValueError('Superseded literal target or withdrawn reference requires a reviewed replacement: '+row['id'])
            if row.get('split')!=split:
                raise ValueError('Wrong supervised split for '+row.get('id','unknown')+': expected '+split)
            if row.get('training_eligible')is not True:
                raise ValueError('Sample is not explicitly eligible for supervised targets: '+row.get('id','unknown'))
            if row.get('category')not in(allowed if split=='train'else{'A','B'}):
                raise ValueError('Unapproved supervised category: '+row.get('id','unknown'))
            if not isinstance(row.get('literal_text'),str)or not row['literal_text'].strip():
                raise ValueError('Missing nonempty literal target: '+row.get('id','unknown'))
    for a in training:
        for b in validation:
            if a['source_page_id']==b['source_page_id']or a['source_sha256']==b['source_sha256']or a['image_sha256']==b['image_sha256']:
                raise ValueError('Supervised train/validation source-page-image leakage.')
            if a['document_id']==b['document_id']and('unknownpage'in a['source_page_id']or'unknownpage'in b['source_page_id']):
                raise ValueError('Unknown-page book overlaps supervised validation.')

class TrainingPaths:
    def __init__(self,path_map=None):
        raw=json.loads(Path(path_map).read_text(encoding='utf-8'))if path_map else {}
        if not isinstance(raw,dict):raise ValueError('Path map must be an object of absolute source/target roots.')
        self.mapping=[]
        for source,target in raw.items():
            a,b=Path(source),Path(target)
            if not a.is_absolute()or not b.is_absolute():raise ValueError('Path-map roots must be absolute.')
            if not b.is_dir():raise ValueError('Mapped target root does not exist: '+str(b))
            self.mapping.append((a,b.resolve()))
        self.mapping.sort(key=lambda pair:len(pair[0].parts),reverse=True)

    def resolve(self,value):
        source=Path(value)
        for origin,target in self.mapping:
            if source.is_relative_to(origin):
                path=(target/source.relative_to(origin)).resolve(strict=True)
                if path!=target and target not in path.parents:raise ValueError('Mapped input escapes target root.')
                return path
        return source.resolve(strict=True)

    def rows(self,value):
        result=[]
        for line in self.resolve(value).read_text(encoding='utf-8').splitlines():
            if not line.strip():continue
            row=json.loads(line);image=self.resolve(row['image'])
            if sha256(image)!=row['image_sha256']:raise ValueError('Training image checksum mismatch: '+row['id'])
            result.append(dict(row,image=str(image)))
        return result

    def describe(self):return{str(a):str(b)for a,b in self.mapping}
