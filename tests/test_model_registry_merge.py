import json
from concurrent.futures import ThreadPoolExecutor
import pytest
from scriba.model_registry import register_variant


def entry(ident):return{'derived':True,'weight_sha256':ident,'dataset_version':'frozen','parent_model':'kraken-bohemica'}


def test_concurrent_registry_writers_preserve_all_variants(tmp_path):
    path=tmp_path/'registry.json'
    with ThreadPoolExecutor(max_workers=4)as pool:
        list(pool.map(lambda i:register_variant(path,'m1-'+str(i),entry(str(i))),range(20)))
    result=json.loads(path.read_text(encoding='utf-8'))
    assert set(result)=={'m1-'+str(i)for i in range(20)}
    assert all(result['m1-'+str(i)]['weight_sha256']==str(i)for i in range(20))


def test_revalidation_can_enrich_metadata_but_not_replace_weights(tmp_path):
    path=tmp_path/'registry.json';register_variant(path,'m1-one',entry('original'))
    register_variant(path,'m1-one',dict(entry('original'),attribution='retained'))
    assert json.loads(path.read_text(encoding='utf-8'))['m1-one']['attribution']=='retained'
    with pytest.raises(ValueError,match='identity changed'):register_variant(path,'m1-one',entry('replacement'))
    assert json.loads(path.read_text(encoding='utf-8'))['m1-one']['weight_sha256']=='original'


def test_original_model_cannot_be_shadowed(tmp_path):
    with pytest.raises(ValueError,match='separate derived'):register_variant(tmp_path/'registry.json','kraken-bohemica',entry('bad'))
