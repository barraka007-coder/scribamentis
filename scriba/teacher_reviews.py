"""Resolve immutable source-bound literal-scope reviews without rewriting history."""
import json
from pathlib import Path
from .store import sha256

LOCATION_STATUSES={'located_literal_pending_dataset','located_requires_literal_review','located_with_literal_difference',
                   'located_prior_tentative_reading','located_normalized_quote','located_multiline_reference','located_already_paired_literal_variant'}


def location_reviews(folder):
    folder=Path(folder);review_folder=folder/'quote-review';pointer=review_folder/'locations-current.json'
    path=review_folder/'reviewed-locations.json'
    if pointer.exists():
        value=json.loads(pointer.read_text(encoding='utf-8'));path=Path(value['path']).resolve()
        if not path.is_relative_to((review_folder/'versions').resolve()):raise ValueError('Location review pointer escapes version folder.')
        if sha256(path)!=value['sha256']:raise ValueError('Versioned location review checksum mismatch.')
    if not path.exists():return None,{}
    value=json.loads(path.read_text(encoding='utf-8'));records=value['records'];result={}
    for row in records:
        if row['excerpt_id']in result:raise ValueError('Duplicate reviewed excerpt.')
        result[row['excerpt_id']]=row
    return path,result


def reviewed_teacher_category(row,review):
    if not review:return row['category'],None
    if review.get('excerpt_id')!=row['id']or review['quoted_research_text']!=row['text']or review.get('verification_source_sha256')!=row['source_sha256']:
        raise ValueError('Literal-scope review no longer matches quoted source.')
    category=review.get('quote_category',row['category'])
    if category not in('A','B','C','D','E'):raise ValueError('Invalid reviewed quote category.')
    if category=='A'and review.get('independent_human_verified')is not True:raise ValueError('A requires explicit independent literal verification.')
    return category,{'quote_category':category,'review_status':review['review_status'],'source_sha256':row['source_sha256'],
                     'quote_text':row['text'],'image_region_id':review['id'],'reason':review['verification_method']}
