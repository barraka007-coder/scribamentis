import json
from types import SimpleNamespace
import pytest
from scriba.config import Config
from scriba.identity import registered_mcp


def test_new_environment_overrides_old_and_explicit_configuration_still_wins(tmp_path,monkeypatch):
    for prefix in ('SCRIBA','SCRIBAMENTIS'):
        for suffix in ('CONFIG','DATA_DIR','MODEL_DIR'):monkeypatch.delenv(prefix+'_'+suffix,raising=False)
    path=tmp_path/'config.toml';path.write_text('data_dir = "data"\nmodel_dir = "models"\n[workers]\nkraken = "python.exe"\n')
    monkeypatch.setenv('SCRIBA_CONFIG',str(path));monkeypatch.setenv('SCRIBA_DATA_DIR',str(tmp_path/'old-data'))
    assert Config.load().data_dir==tmp_path/'old-data'
    monkeypatch.setenv('SCRIBAMENTIS_CONFIG',str(path));monkeypatch.setenv('SCRIBAMENTIS_DATA_DIR',str(tmp_path/'new-data'))
    monkeypatch.setenv('SCRIBAMENTIS_MODEL_DIR',str(tmp_path/'new-models'))
    assert Config.load().data_dir==tmp_path/'new-data'
    assert Config.load().model_dir==tmp_path/'new-models'
    monkeypatch.setenv('SCRIBAMENTIS_CONFIG',str(tmp_path/'missing'))
    assert Config.load(path,use_environment=False).data_dir==tmp_path/'data'


def test_old_mcp_is_fallback_only_for_an_absent_new_registration(monkeypatch):
    calls=[]
    def run(args,**kwargs):
        calls.append(args[3])
        if args[3]=='scribamentis':return SimpleNamespace(returncode=1,stderr="No MCP server named 'scribamentis' found.")
        return SimpleNamespace(returncode=0,stdout=json.dumps({'name':'scriba','enabled':True}))
    monkeypatch.setattr('scriba.identity.subprocess.run',run)
    assert registered_mcp()['name']=='scriba'and calls==['scribamentis','scriba']
    def failure(args,**kwargs):return SimpleNamespace(returncode=1,stderr='Cannot read config')
    monkeypatch.setattr('scriba.identity.subprocess.run',failure)
    with pytest.raises(RuntimeError,match='Cannot read config'):registered_mcp()


def test_disabled_new_registration_is_not_bypassed_by_old_alias(monkeypatch):
    def run(args,**kwargs):return SimpleNamespace(returncode=0,stdout=json.dumps({'name':'scribamentis','enabled':False}))
    monkeypatch.setattr('scriba.identity.subprocess.run',run)
    with pytest.raises(RuntimeError,match='disabled'):registered_mcp()
