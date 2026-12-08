import json
import tomllib
import pytest
from scripts.register_codex import rename_registration


def configuration(root):
    return ('# keep this comment\nmodel = "existing-model"\n'
            '[mcp_servers.other]\ncommand = "keep.exe"\n'
            '[mcp_servers.scriba]\ncommand = '+json.dumps(str(root/'.venv/Scripts/python.exe'))+
            '\nargs = '+json.dumps(['-X','utf8',str(root/'scripts/mcp_entry.py')])+
            '\ntool_timeout_sec = 2345\nenabled_tools = ["transcribe"]\n'
            '[mcp_servers.scriba.env]\nUSER_OPTION = "unchanged"\n'
            '[projects."other-project"]\ntrust_level = "trusted"\n')


def test_registration_renames_owned_tables_and_preserves_every_other_setting(tmp_path):
    text=configuration(tmp_path);result=rename_registration(text,tmp_path);old=tomllib.loads(text);new=tomllib.loads(result)
    assert '# keep this comment'in result and 'scriba'not in new['mcp_servers']
    expected=old['mcp_servers'].pop('scriba');expected['startup_timeout_sec']=30
    assert new['mcp_servers']['scribamentis']==expected
    new['mcp_servers'].pop('scribamentis');assert new==old
    assert rename_registration(result,tmp_path)==result


def test_registration_refuses_collision_and_does_not_claim_another_project(tmp_path):
    text=configuration(tmp_path)
    with pytest.raises(ValueError,match='points elsewhere'):rename_registration(text,tmp_path/'other')
    duplicate=text+'\n[mcp_servers.scribamentis]\ncommand = '+json.dumps(str(tmp_path/'.venv/Scripts/python.exe'))+'\nargs = ["-m", "scriba.server"]\n'
    with pytest.raises(ValueError,match='Both registrations'):rename_registration(duplicate,tmp_path)


def test_fresh_registration_uses_existing_runtime_without_changing_other_settings(tmp_path):
    text='model = "my-model"\n[mcp_servers.other]\ncommand = "keep.exe"\n'
    result=tomllib.loads(rename_registration(text,tmp_path));app=result['mcp_servers'].pop('scribamentis')
    assert result==tomllib.loads(text)
    assert app['args'][-1]==str(tmp_path/'scripts/mcp_entry.py')


def test_owned_noncanonical_paths_are_migrated_without_changing_other_options(tmp_path):
    root=tmp_path/'project';root.mkdir();alias=root/'..'/'project'
    text=configuration(alias).replace('[mcp_servers.scriba.env]','cwd = '+json.dumps(str(alias))+'\n[mcp_servers.scriba.env]')
    result=tomllib.loads(rename_registration(text,root));entry=result['mcp_servers']['scribamentis']
    assert entry['command']==str(root/'.venv/Scripts/python.exe')
    assert entry['args']==['-X','utf8',str(root/'scripts/mcp_entry.py')]
    assert entry['cwd']==str(root)and entry['env']=={'USER_OPTION':'unchanged'}
    assert entry['enabled_tools']==['transcribe']and entry['tool_timeout_sec']==2345
