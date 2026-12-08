import json
from pathlib import Path
import pytest
from scriba.operations import operation,set_mode,state,stop_requested
from scriba.inventory import scan,connect

def make_config(tmp_path):
    from scriba.config import Config
    inputs=tmp_path/'archive';inputs.mkdir()
    config=Config(tmp_path/'data',tmp_path/'models',[inputs],{'trocr':Path('missing'),'kraken':Path('missing')})
    config.prepare();return config,inputs

def test_training_mode_blocks_work_and_pending_switch_stops_training(tmp_path):
    config,_=make_config(tmp_path)
    set_mode(config,'TRAINING')
    with pytest.raises(RuntimeError):
        with operation(config,'WORK'):pass
    with operation(config,'TRAINING'):
        assert not stop_requested(config)
        from scriba.store import atomic_json
        atomic_json(config.data_dir/'operation-mode.json',{'mode':'TRAINING','requested_mode':'WORK'})
        assert stop_requested(config)
    set_mode(config,'WORK')
    with operation(config,'WORK'):pass

def test_inventory_resume_preserves_archive_and_does_not_certify_quotes(tmp_path):
    config,archive=make_config(tmp_path);path=archive/'evidence.md'
    content='Čtení je jisté: „Jan Nowak“. Identita je podpořená.\n';path.write_text(content,encoding='utf-8')
    set_mode(config,'TRAINING')
    first=scan(config,archive);second=scan(config,archive)
    assert first['processed_now']==1 and second['processed_now']==0 and second['resumed_unchanged']==1
    assert path.read_text(encoding='utf-8')==content
    con=connect(config);rows=con.execute('SELECT category,review_status FROM candidates').fetchall();con.close()
    assert rows and all(category=='D'and review=='pending'for category,review in rows)

def test_structured_genealogy_export_is_not_an_ocr_label(tmp_path):
    config,archive=make_config(tmp_path);(archive/'identity.json').write_text(json.dumps({'name':'Example Name','status':'Ověřeno'}),encoding='utf-8')
    set_mode(config,'TRAINING');scan(config,archive)
    con=connect(config);assert con.execute('SELECT COUNT(*)FROM documents').fetchone()[0]==1
    assert con.execute('SELECT COUNT(*)FROM candidates').fetchone()[0]==0
    con.close()

def test_derived_registry_cannot_replace_original_and_checks_weight_hash(tmp_path):
    from scriba.models import list_models,all_models
    from scriba.store import atomic_json,sha256
    config,_=make_config(tmp_path);folder=config.data_dir/'m1';folder.mkdir()
    weight=folder/'test.mlmodel';weight.write_bytes(b'local experiment')
    registry=folder/'model-registry.json'
    spec={'derived':True,'engine':'kraken','local_path':str(weight),'weight_bytes':weight.stat().st_size,
          'weight_sha256':sha256(weight),'confidence':None,'revision':'test'}
    atomic_json(registry,{'m1-test':spec})
    item=next(r for r in list_models(config)if r['id']=='m1-test');assert item['downloaded']
    weight.write_bytes(b'changed content!');assert not next(r for r in list_models(config)if r['id']=='m1-test')['downloaded']
    atomic_json(registry,{'kraken-bohemica':spec})
    with pytest.raises(ValueError):all_models(config)

def test_knowledge_identity_does_not_return_literal_label(tmp_path):
    import sqlite3
    from scriba.knowledge import search
    config,_=make_config(tmp_path);folder=config.data_dir/'m1';folder.mkdir()
    c=sqlite3.connect(folder/'knowledge.sqlite3')
    c.executescript('CREATE TABLE samples(id,category,literal_text,period,language,parish,scribe,image,metadata); CREATE TABLE evidence(id,category,source,context,metadata);')
    c.execute('INSERT INTO evidence VALUES(?,?,?,?,?)',('identity','C','test.md','Example Name from Sampletown',json.dumps({'literal_text':None,'training_eligible':False})))
    c.commit();c.close()
    result=search(config,text='Example',category='C')
    assert result['samples']==[]and result['evidence'][0]['metadata']['literal_text']is None
