"""Wrong-role or unverified targets must fail before model initialization."""
import pytest
from scriba.training_paths import validate_supervised_rows


def row(ident,split,category='B'):
    return {'id':ident,'split':split,'category':category,'training_eligible':True,'literal_text':'Jan',
            'document_id':ident,'source_page_id':ident+'-001','source_sha256':'source-'+ident,'image_sha256':'image-'+ident}


@pytest.mark.parametrize('change',[
    {'split':'test'},{'split':'validation'},{'training_eligible':False},{'training_eligible':None},
    {'category':'C'},{'category':'D'},{'category':'E'},{'literal_text':None},{'literal_text':' '},
])
def test_wrong_role_or_unverified_training_target_is_rejected(change):
    a=row('a','train');a.update(change)
    with pytest.raises(ValueError):validate_supervised_rows([a],[row('b','validation')])


@pytest.mark.parametrize('field',['source_page_id','source_sha256','image_sha256'])
def test_relabeling_a_duplicate_does_not_make_an_independent_validation(field):
    a,b=row('a','train'),row('b','validation');b[field]=a[field]
    with pytest.raises(ValueError,match='leakage'):validate_supervised_rows([a],[b])


def test_only_a_training_can_have_explicit_b_validation_but_not_c():
    a,b=row('a','train','A'),row('b','validation','B')
    validate_supervised_rows([a],[b],categories=['A'])
    b['category']='C'
    with pytest.raises(ValueError):validate_supervised_rows([a],[b],categories=['A'])


def test_unknown_page_excludes_whole_book_and_configuration_cannot_enable_c():
    a,b=row('a','train'),row('b','validation')
    a.update(document_id='book',source_page_id='book-unknownpage');b.update(document_id='book',source_page_id='book-002')
    with pytest.raises(ValueError,match='Unknown-page book'):validate_supervised_rows([a],[b])
    with pytest.raises(ValueError,match='categories A/B'):validate_supervised_rows([row('a','train')],[row('b','validation')],categories=['B','C'])


@pytest.mark.parametrize('bad_id',['a','b'])
@pytest.mark.parametrize('replacement',['reviewed-new-id',None])
def test_frozen_labels_do_not_override_a_later_recorded_correction(bad_id,replacement):
    with pytest.raises(ValueError,match='Superseded literal target'):
        validate_supervised_rows([row('a','train')],[row('b','validation')],superseded={bad_id:{'replacement_sample':replacement}})
