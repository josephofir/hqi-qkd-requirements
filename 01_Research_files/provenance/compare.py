"""Check the IST release and, with authorised access, six HQI development tables."""
import argparse
from collections import Counter
import csv
from hashlib import sha256
from pathlib import Path
import unicodedata

base = Path(__file__).resolve().parent.parent

def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def index(path, key):
    rows = read(path)
    result = {r[key]:r for r in rows}
    assert len(result) == len(rows)
    return result

def normal(text):
    return ''.join(c for c in unicodedata.normalize('NFKD', text.casefold()) if c.isalnum())

def check(source):
    assert __debug__
    audit = index(base/'provenance/source_identity.csv', 'record')
    records = index(base/'evidence/records.csv', 'record')
    assert set(audit) == set(records) and len(records) == 48
    for level, expected in [(None,(34,13,1)),('3',(18,7,1))]:
        counts = Counter(row['repository_classification'] for k,row in audit.items()
                         if level is None or records[k]['score']==level)
        assert tuple(counts[t] for t in ['source_identified','identity_not_verified','metadata_candidate_only'])==expected
    assert Counter(r['domain'] for r in records.values())['Blockchain'] == 13
    assert sum(r['score']=='3' and r['domain']=='Blockchain' for r in records.values())==6
    assert [(k,r['score'])for k,r in records.items() if r['domain']=='Cloud']==[('30','2')]
    prompt=index(base/'evidence/instrument.csv','id')
    wording=index(base/'provenance/wording.csv','primary_id')
    assert set(wording)=={k for k in prompt if k.startswith('Q')} and len(wording)==47
    counts=Counter(r['historical_field']for r in wording.values())
    assert counts=={'literal':20,'role_suffix':27}
    assert all(r['revised_prompt_changed']=='yes'for r in wording.values())
    assert len(read(base/'ontology/classes.csv'))==25
    assert len(read(base/'ontology/links.csv'))==89
    assert len(read(base/'ontology/additional_probes.csv'))==6
    history=index(base/'evidence/prompt_history.csv','candidate_id')
    q=history['E09']
    assert (q['annex_row'],q['primary_id'])==('2!B5','Q07')
    assert normal(q['annex_prompt'])==normal(q['appendix_e_prompt'])
    assert prompt['Q07']['annex_row']==q['annex_row']
    assert records['9']['normalised_labels']==records['9']['recorded_years']=='same'
    assert audit['9']['repository_classification']=='source_identified'
    assert {r['class'] for r in read(base/'ontology/links.csv') if r['id']=='Q07'} == {'KeyManagement','Resilience','KeyManagementSystemDesign'}
    print('IST files and reported comparisons agree. The independent source comparison requires the development files.')
    if source is None:
        return
    # Restrict the comparison to six non-dialogue inputs and normalise line endings only.
    allowed={'data/'+k+'.csv' for k in ('questionnaire_v2','concerns','traceability','optional_probes_v21','standards_crosswalk','historical_inventory_identity_audit')}
    digests=index(base/'provenance/inputs.csv','path')
    assert set(digests)==allowed
    for path in allowed:
        data=(source/path).read_bytes().replace(b'\r\n',b'\n')
        assert sha256(data).hexdigest()==digests[path]['sha256_lf'],path
    src=source/'data'
    inv=index(src/'historical_inventory_identity_audit.csv','original_id')
    assert inv.keys()==records.keys()
    for k,r in inv.items():
        for a,b in [('prisma_title','archive_label'),('prisma_year','archive_year'),
                    ('slr_title','appendix_e_label'),('original_score','score')]:
            assert r[a]==records[k][b],(k,a)
        assert r['status']==audit[k]['repository_classification']
    ref=index(src/'questionnaire_v2.csv','id')
    assert ref.keys()==wording.keys()
    for k,r in ref.items():
        expected=prompt[k]['prompt']
        if wording[k]['historical_field']=='role_suffix':
            expected+=' (Stakeholders: '+prompt[k]['roles']+')'
        assert r['original_text']==expected,k
        assert normal(r['revised_text'])!=normal(prompt[k]['prompt']),k
    concerns=index(src/'concerns.csv','id')
    pairs=read(src/'traceability.csv')
    assert len(concerns)==24 and len(pairs)==len({(r['question_id'],r['concern_id'])for r in pairs})==143
    assert set(ref)=={r['question_id']for r in pairs} and set(concerns)=={r['concern_id']for r in pairs}
    assert len(index(src/'optional_probes_v21.csv','probe_id'))==11
    ob=index(src/'standards_crosswalk.csv','obligation_id')
    assert set(ob)==set(index(base/'clauses/topics.csv','group')) and len(ob)==12
    print('Verified six authorised files, 48 record positions, 47 original prompts and distinct guide versions.')

if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Please run with assertions enabled.')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repository',type=Path,help='Authorised local copy of HQI at f40fda6')
    check(p.parse_args().repository)

