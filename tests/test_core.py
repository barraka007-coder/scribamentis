import json
from pathlib import Path
import pytest
from PIL import Image,ImageDraw
from scriba.config import Config
from scriba.core import Core
from scriba.store import sha256
from scriba.benchmark import metrics,eligible,aggregate,entity_metrics

@pytest.fixture
def setup(tmp_path):
    inputs=tmp_path/'inputs';inputs.mkdir()
    source=inputs/'source.png'
    im=Image.new('RGB',(240,120),'white'); draw=ImageDraw.Draw(im)
    draw.rectangle((20,20,180,35),fill='black');draw.rectangle((20,70,200,85),fill='black');im.save(source)
    config=Config(tmp_path/'data',tmp_path/'models',[inputs,tmp_path/'data'],{'trocr':Path('missing'),'kraken':Path('missing')})
    return Core(config),source

def test_original_unchanged_and_provenance_survives_result(setup):
    core,source=setup;before=sha256(source)
    crop=core.crop_image(str(source),[10,10,220,100])
    variant=core.preprocess_image(crop['path'],[{'type':'grayscale'},{'type':'contrast'}])
    saved=core.save_result({'text':'raw','image_path':variant['path']})
    p=saved['result']['provenance']
    assert p['operation']['type']=='preprocess'
    assert p['parent']['operation']['type']=='crop'
    assert p['parent']['parent']['sha256']==before
    assert sha256(source)==before
    assert saved['result']['status']=='unverified_machine'

def test_changed_artifact_cannot_keep_old_provenance(setup):
    core,source=setup;crop=core.crop_image(str(source),[10,10,220,100])
    Image.new('RGB',(210,90),'red').save(crop['path'])
    with pytest.raises(ValueError):core.save_result({'text':'test','image_path':crop['path']})

def test_corrections_append_and_require_evidence(setup):
    core,source=setup;saved=core.save_result({'text':'uncertain','image_path':str(source)})
    original=Path(saved['path']).read_bytes()
    with pytest.raises(ValueError): core.save_correction(result_id=saved['id'],text='literal',status='verified_literal')
    first=core.save_correction(result_id=saved['id'],text='candidate',status='hypothesis')
    second=core.save_correction(result_id=saved['id'],text='literal',status='verified_literal',verification_source='archive scan 2',verification_method='independent human reading')
    assert not first['training_eligible'] and second['training_eligible']
    assert Path(saved['path']).read_bytes()==original
    assert len(list((core.config.data_dir/'corrections').glob('*.json')))==2

def test_reject_outside_roots_and_bad_crop(setup,tmp_path):
    core,source=setup;outside=tmp_path/'outside.png';Image.new('RGB',(10,10)).save(outside)
    with pytest.raises(ValueError): core.inspect_document(str(outside))
    with pytest.raises(ValueError): core.crop_image(str(source),[-1,0,20,20])
    with pytest.raises(ValueError): core.crop_image(str(source),[0,0,999,20])

def test_segment_page_and_mask_keep_evidence(setup):
    core,source=setup;seg=core.segment_page(str(source))
    assert len(seg['lines'])==2
    assert all(Path(line['path']).is_file() for line in seg['lines'])
    masked=core.isolate_line(str(source),[[5,5],[230,5],[230,55],[5,55]])
    assert Path(masked['mask']['path']).is_file()
    assert not masked['generatively_reconstructed']
    assert masked['parent']['sha256']==sha256(source)

def test_tiff_frames(setup):
    core,source=setup;p=source.with_suffix('.tiff')
    Image.new('RGB',(20,20),'white').save(p,save_all=True,append_images=[Image.new('RGB',(20,20),'black')])
    assert core.inspect_document(str(p))['frames']==2
    crop=core.crop_image(str(p),[0,0,20,20],page=1)
    assert Image.open(crop['path']).getpixel((0,0))==(0,0,0)
    assert crop['operation']['page']==1

def test_exif_orientation_dimensions_match_crop(setup):
    core,source=setup;p=source.with_name('oriented.jpg')
    im=Image.new('RGB',(20,10),'red');exif=Image.Exif();exif[274]=6
    im.save(p,exif=exif)
    info=core.inspect_document(str(p))
    assert (info['width'],info['height'])==(10,20)
    crop=core.crop_image(str(p),[0,0,10,20])
    assert Image.open(crop['path']).size==(10,20)

def test_metrics_known_edit_cases_and_unicode():
    assert metrics('abc','axc')['cer']==pytest.approx(1/3)
    assert metrics('a b','a x y')['wer']==1
    assert metrics('á','a\u0301')['cer']==0
    assert metrics('a','aaa')['cer']==2
    with pytest.raises(ValueError): metrics('','x')

def test_unverified_reference_excluded():
    assert not eligible({'reference':{'text':'agreement','status':'hypothesis','independently_verified':True}})
    assert not eligible({'reference':{'text':'x','status':'verified_literal','independently_verified':True}})

def test_micro_average_not_mean_of_percentages():
    rows=[{'ok':True,'model_id':'x','metrics':metrics('a','b')},{'ok':True,'model_id':'x','metrics':metrics('123456789','123456789')}]
    assert aggregate(rows)[0]['micro_cer']==pytest.approx(.1)

def test_entity_slots_and_comparison_no_winner(setup):
    core,_=setup
    counts=entity_metrics({'names':{'father':'Jan','mother':'Anna'}},{'names':{'father':'Jan','mother':'Eva'}})
    assert counts['names']=={'correct':1,'total':2}
    comparison=core.compare_results([{'model_id':'a','text':'one'},{'model_id':'b','text':'two'}])
    assert comparison['decision'] is None
    assert not comparison['pairwise'][0]['identical']
    failed=core.compare_results([{'model_id':'a','ok':False,'error':'timeout'},{'model_id':'b','ok':False,'error':'missing weights'}])
    assert failed['pairwise'][0]['identical'] is None
    assert failed['results'][0]['text'] is None

def test_all_variants_and_original_hash(setup):
    core,source=setup;before=sha256(source)
    variants=core.generate_variants(str(source))
    assert len(variants)==6
    for variant in variants.values():
        assert Path(variant['path']).is_file()
        assert variant['parent']['sha256']==before
    core.preprocess_image(str(source),[{'type':'deskew'}])
    assert sha256(source)==before
