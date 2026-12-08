import json
from pathlib import Path
import pytest
from scriba.store import sha256
from scriba.training_paths import TrainingPaths

def test_relocation_uses_mapped_inputs_even_if_originals_exist_and_keeps_bytes(tmp_path):
    old=tmp_path/'old';new=tmp_path/'new';old.mkdir();new.mkdir()
    (old/'image.png').write_bytes(b'wrong original')
    image=new/'image.png';image.write_bytes(b'copied input')
    row={'id':'one','image':str(old/'image.png'),'image_sha256':sha256(image)}
    frozen=json.dumps(row)+'\n';(new/'train.jsonl').write_text(frozen)
    mapping=tmp_path/'map.json';mapping.write_text(json.dumps({str(old):str(new)}))
    paths=TrainingPaths(mapping);resolved=paths.rows(old/'train.jsonl')
    assert resolved[0]['image']==str(image.resolve())
    assert (new/'train.jsonl').read_text()==frozen
    image.write_bytes(b'tampered')
    with pytest.raises(ValueError,match='checksum'):paths.rows(old/'train.jsonl')

def test_mapping_respects_path_components_and_does_not_escape_root(tmp_path):
    origin=tmp_path/'old';target=tmp_path/'mapped';target.mkdir();other=tmp_path/'older';other.mkdir();file=other/'ok';file.write_text('ok')
    mapping=tmp_path/'map.json';mapping.write_text(json.dumps({str(origin):str(target)}));paths=TrainingPaths(mapping)
    assert paths.resolve(file)==file
    with pytest.raises(ValueError,match='escapes'):paths.resolve(origin/'..'/'older'/'ok')

def test_isolated_config_can_ignore_parent_directory_overrides(tmp_path,monkeypatch):
    from scriba.config import Config
    conf=tmp_path/'portable.toml';conf.write_text('data_dir="data"\nmodel_dir="models"\n[workers]\nkraken="worker.exe"\n')
    monkeypatch.setenv('SCRIBA_DATA_DIR',str(tmp_path/'parent-data'));monkeypatch.setenv('SCRIBA_MODEL_DIR',str(tmp_path/'parent-models'))
    assert Config.load(conf).data_dir==tmp_path/'parent-data'
    isolated=Config.load(conf,use_environment=False)
    assert isolated.data_dir==tmp_path/'data'and isolated.model_dir==tmp_path/'models'
