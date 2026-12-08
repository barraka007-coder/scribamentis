"""Paired added/lost literal readings; never turn substring presence into accuracy."""
from .benchmark import normalize,metrics


def matched_reference_tokens(reference,prediction):
    """Return reference positions in a deterministic exact-token monotone alignment."""
    a,b=normalize(reference).split(),normalize(prediction).split()
    table=[[0]*(len(b)+1)for _ in range(len(a)+1)]
    for i in range(len(a)-1,-1,-1):
        for j in range(len(b)-1,-1,-1):
            table[i][j]=1+table[i+1][j+1]if a[i]==b[j]else max(table[i+1][j],table[i][j+1])
    matched=[];i=j=0
    while i<len(a)and j<len(b):
        if a[i]==b[j]:matched.append(i);i+=1;j+=1
        elif table[i+1][j]>=table[i][j+1]:i+=1
        else:j+=1
    return matched


def paired_gain(references,baseline,assisted):
    """All inputs map explicit sample IDs to strings; no inferred entity positions."""
    if not references or set(references)!=set(baseline)or set(references)!=set(assisted):
        raise ValueError('Paired comparison requires identical nonempty sample IDs.')
    pairs=[]
    for ident,reference in references.items():
        old,new=baseline[ident],assisted[ident]
        if not all(isinstance(s,str)for s in(reference,old,new)):raise ValueError('Literal inputs must be strings.')
        a,b=metrics(reference,old),metrics(reference,new);old_match=set(matched_reference_tokens(reference,old));new_match=set(matched_reference_tokens(reference,new));tokens=normalize(reference).split()
        pairs.append({'sample_id':ident,'reference':reference,'baseline':old,'assisted':new,
          'newly_exact_crop':not a['exact']and b['exact'],'lost_exact_crop':a['exact']and not b['exact'],
          'baseline_exact':a['exact'],'assisted_exact':b['exact'],
          'baseline_matched_reference_positions':sorted(old_match),'assisted_matched_reference_positions':sorted(new_match),
          'new_exact_tokens':[{'reference_position':i,'token':tokens[i]}for i in sorted(new_match-old_match)],
          'lost_exact_tokens':[{'reference_position':i,'token':tokens[i]}for i in sorted(old_match-new_match)],
          'reference_tokens':len(tokens),'assisted_output_tokens':len(normalize(new).split()),
          'character_error_delta':b['character_errors']-a['character_errors'],
          'word_error_delta':b['word_errors']-a['word_errors']})
    added=sum(r['newly_exact_crop']for r in pairs);lost=sum(r['lost_exact_crop']for r in pairs)
    added_tokens=sum(len(r['new_exact_tokens'])for r in pairs);lost_tokens=sum(len(r['lost_exact_tokens'])for r in pairs)
    return {'crops':len(pairs),'newly_exact_crops':added,'lost_exact_crops':lost,'net_exact_crops':added-lost,
      'new_exact_reference_tokens':added_tokens,'lost_exact_reference_tokens':lost_tokens,'net_exact_reference_tokens':added_tokens-lost_tokens,
      'baseline_exact_crops':sum(r['baseline_exact']for r in pairs),'assisted_exact_crops':sum(r['assisted_exact']for r in pairs),
      'character_error_delta':sum(r['character_error_delta']for r in pairs),'word_error_delta':sum(r['word_error_delta']for r in pairs),
      'pairs':pairs,'matching_policy':'NFC exact case/punctuation-preserving ordered token LCS. Repeated-token alignment uses a deterministic tie rule. Token matches never imply an exact whole crop; extra output remains an error in CER/WER.',
      'causal_effect_proven':False,'independent_reference_proven':False}
