import pytest
from scriba.practical_benchmark import paired_gain,matched_reference_tokens


def test_recovered_word_with_invented_prefix_is_not_exact_crop():
    r=paired_gain({'a':'Sohn'},{'a':'Meyr'},{'a':'3 Sohn'})
    assert r['new_exact_reference_tokens']==1 and r['newly_exact_crops']==0
    assert r['assisted_exact_crops']==0 and r['pairs'][0]['assisted_output_tokens']==2


def test_new_errors_are_subtracted_and_names_are_not_normalized():
    r=paired_gain({'a':'Buresch','b':'13'},{'a':'Buresch','b':'fl'},{'a':'Bursch','b':'13'})
    assert r['newly_exact_crops']==1 and r['lost_exact_crops']==1 and r['net_exact_crops']==0
    assert r['new_exact_reference_tokens']==1 and r['lost_exact_reference_tokens']==1


def test_no_substring_case_or_punctuation_credit():
    assert matched_reference_tokens('Sohn','Sohnes')==[]
    assert matched_reference_tokens('Thomas Buresch','thomas Buresch.')==[]
    assert matched_reference_tokens('Anna Anna','Anna')==[0]
    assert matched_reference_tokens('č. 12.','č. 12')==[0]


def test_incomplete_or_duplicate_pairings_are_not_scored_as_subset():
    with pytest.raises(ValueError,match='identical'):paired_gain({'a':'word'},{'a':'word'},{'b':'word'})
    with pytest.raises(ValueError,match='nonempty'):paired_gain({},{},{})
