"""One shared lock for WORK inference and TRAINING preparation/optimization."""
from contextlib import contextmanager
import json
import os
import time
from filelock import FileLock
from .store import atomic_json,now

MODES={'WORK','TRAINING'}

def state(config):
    p=config.data_dir/'operation-mode.json'
    return json.loads(p.read_text(encoding='utf-8')) if p.exists() else {'mode':'WORK','requested_mode':None}

def stop_requested(config):
    s=state(config)
    return s.get('requested_mode') not in (None,s['mode']) or (config.data_dir/'stop-training.request').exists()

@contextmanager
def operation(config,expected='WORK',name='operation',timeout=None):
    with FileLock(str(config.data_dir/'inference.lock'),timeout=timeout or config.worker_timeout_sec):
        s=state(config)
        if s['mode']!=expected or s.get('requested_mode') not in (None,expected):
            raise RuntimeError(f"Scribamentis je v režimu {s['mode']} (požadavek {s.get('requested_mode')}); operace {name} vyžaduje {expected}.")
        p=config.data_dir/'active-operation.json'
        atomic_json(p,{'pid':os.getpid(),'name':name,'mode':expected,'started_at':now()})
        try:yield
        finally:p.unlink(missing_ok=True)

def set_mode(config,mode,timeout=1800):
    if mode not in MODES:raise ValueError('Režim musí být WORK nebo TRAINING.')
    with FileLock(str(config.data_dir/'mode-change.lock'),timeout=timeout):
        old=state(config)
        atomic_json(config.data_dir/'operation-mode.json',dict(old,requested_mode=mode,requested_at=now()))
        try:
            with FileLock(str(config.data_dir/'inference.lock'),timeout=timeout):
                result={'mode':mode,'requested_mode':None,'changed_at':now(),'previous_mode':old['mode']}
                atomic_json(config.data_dir/'operation-mode.json',result)
                (config.data_dir/'stop-training.request').unlink(missing_ok=True)
                return result
        except Exception:
            # Keep request pending; the active job may still be saving its checkpoint.
            raise

if __name__=='__main__':
    import argparse
    from .config import Config
    parser=argparse.ArgumentParser();parser.add_argument('mode',choices=sorted(MODES));args=parser.parse_args()
    print(json.dumps(set_mode(Config.load(),args.mode)))
