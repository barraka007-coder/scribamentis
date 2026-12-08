import json
import pytest
from scriba.store import atomic_json,sha256
from scriba.teacher_reviews import location_reviews,reviewed_teacher_category


def test_normalized_quote_category_survives_teacher_reimport():
    row={'id':'e','text':'po porodu','source_sha256':'source','category':'B'}
    review={'excerpt_id':'e','quoted_research_text':'po porodu','verification_source_sha256':'source','quote_category':'C','review_status':'located_with_literal_difference','id':'image-region','verification_method':'Image has capital Porodu.'}
    category,metadata=reviewed_teacher_category(row,review)
    assert category=='C'and metadata['image_region_id']=='image-region'
    assert row['category']=='B'and row['text']=='po porodu'
    for changed in(dict(row,id='other'),dict(row,source_sha256='changed'),dict(row,text='different')):
        with pytest.raises(ValueError,match='no longer matches'):reviewed_teacher_category(changed,review)


def test_source_scope_review_does_not_invent_independent_human_verification():
    row={'id':'e','text':'word','source_sha256':'source','category':'B'}
    review={'excerpt_id':'e','quoted_research_text':'word','verification_source_sha256':'source','quote_category':'A','review_status':'located_literal_pending_dataset','id':'region','verification_method':'Codex only.'}
    with pytest.raises(ValueError,match='independent'):reviewed_teacher_category(row,review)


def test_immutable_location_pointer_checks_hash_and_folder(tmp_path):
    folder=tmp_path/'teacher';out=folder/'quote-review';version=out/'versions'/'one.json';atomic_json(version,{'records':[{'excerpt_id':'one'}]})
    atomic_json(out/'locations-current.json',{'path':str(version),'sha256':sha256(version)})
    path,rows=location_reviews(folder);assert path==version and set(rows)=={'one'}
    version.write_text(json.dumps({'records':[]}),encoding='utf-8')
    with pytest.raises(ValueError,match='checksum'):location_reviews(folder)
    outside=tmp_path/'outside.json';atomic_json(outside,{'records':[]});atomic_json(out/'locations-current.json',{'path':str(outside),'sha256':sha256(outside)})
    with pytest.raises(ValueError,match='escapes'):location_reviews(folder)
