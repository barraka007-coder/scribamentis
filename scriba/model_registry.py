"""Merge completed variants under a dedicated lock, without stale-writer loss."""
import json
from pathlib import Path
from filelock import FileLock
from .models import MODELS
from .store import atomic_json


def register_variant(path,model_id,entry):
    path=Path(path)
    if model_id in MODELS or not model_id.startswith('m1-')or entry.get('derived')is not True:
        raise ValueError('Only separate derived M1 model IDs may be registered.')
    path.parent.mkdir(parents=True,exist_ok=True)
    with FileLock(str(path)+'.lock',timeout=60):
        # Never merge into a snapshot loaded before inference/another writer.
        registry=json.loads(path.read_text(encoding='utf-8'))if path.exists()else{}
        old=registry.get(model_id)
        if old is not None:
            for key in('weight_sha256','dataset_version','parent_model'):
                if old.get(key)!=entry.get(key):raise ValueError('Existing model identity changed: '+model_id+' / '+key)
        registry[model_id]=entry
        atomic_json(path,registry)
        return registry
