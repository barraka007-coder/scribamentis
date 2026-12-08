import os
import pytest
from scriba.config import Config
from scriba.core import Core
from scriba.store import atomic_json


def core(tmp_path,monkeypatch):
    config=Config(tmp_path/'data',tmp_path/'models',[],{})
    result=Core(config);monkeypatch.setattr(result,'list_models',lambda:[])
    atomic_json(config.data_dir/'operation-mode.json',{'mode':'TRAINING','requested_mode':None})
    return result


@pytest.mark.parametrize('prefix',['fine-tune:','image-only-pretraining:','self-supervised-pretraining:'])
def test_training_status_reports_checkpoint_instead_of_idle(tmp_path,monkeypatch,prefix):
    result=core(tmp_path,monkeypatch);data=result.config.data_dir
    atomic_json(data/'active-operation.json',{'pid':os.getpid(),'name':prefix+'example','mode':'TRAINING'})
    atomic_json(data/'m1/experiments/example/manifest.json',{'status':'training','updated_at':'checkpoint-time','cursor':{'epoch':2,'step':50},'spec':{'epochs':10},'peak_rss_bytes':1234})
    status=result.get_system_status()
    assert status['active_training']['cursor']=={'epoch':2,'step':50}
    assert status['active_training']['progress_source']=='latest_saved_checkpoint'
    assert status['active_training']['epochs_total']==10
    assert status['loaded_models']is None and status['active_worker']is None


def test_stale_operation_is_not_reported_as_running(tmp_path,monkeypatch):
    result=core(tmp_path,monkeypatch)
    atomic_json(result.config.data_dir/'active-operation.json',{'pid':12345,'name':'fine-tune:stale'})
    monkeypatch.setattr('scriba.core.psutil.pid_exists',lambda _:False)
    status=result.get_system_status()
    assert status['active_operation']is None and status['active_training']is None
    assert status['loaded_models']==[]


def test_initial_training_can_have_no_checkpoint_yet(tmp_path,monkeypatch):
    result=core(tmp_path,monkeypatch)
    atomic_json(result.config.data_dir/'active-operation.json',{'pid':os.getpid(),'name':'fine-tune:starting','mode':'TRAINING'})
    status=result.get_system_status()
    assert status['active_training']=={'experiment_id':'starting','progress_source':'manifest_not_available_yet'}
    assert status['loaded_models']is None
