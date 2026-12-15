"""Verify documentary links and aggregate ratings. The report supplies the concern labels."""
import csv
from collections import Counter
from pathlib import Path
root = Path(__file__).resolve().parents[1]
def rows(path):
    with (root/path).open(encoding='utf-8',newline='') as stream:
        return list(csv.DictReader(stream))

def check():
    traces = rows('evidence/feedback.csv')
    cells = rows('evidence/coverage.csv')
    links = rows('ontology/links.csv')
    history = {r['candidate_id']:r for r in rows('evidence/prompt_history.csv')}
    final = {r['id']:r for r in rows('evidence/instrument.csv')}
    extra = {r['id']:r for r in rows('ontology/additional_probes.csv')}
    index = (root/'evidence/quotation_index.md').read_text(encoding='utf-8')
    excerpts = [(history['E48']['annex_prompt'], "your grid's resilience"),
                (final['Q19']['prompt'], 'your grid or network’s resilience'),
                (extra['N02']['proposed_probe'], extra['N02']['proposed_probe'])]
    for source, excerpt in excerpts:
        assert excerpt in source and '“' + excerpt + '”' in index
    assert history['E48']['annex_row'] == final['Q19']['annex_row'] == '2!B17'
    print('Question text verified for E48, Q19 and proposed item N02.')
    assert len(traces)==len({r['concern'] for r in traces})==4
    assert len(cells)==len({(r['row'],r['dimension']) for r in cells})==48
    trans=Counter((r['before'],r['after']) for r in cells)
    assert trans=={('full','full'):17,('partial','full'):13,
                   ('minimal or absent','full'):16,('minimal or absent','partial'):2}
    print('Paired assessments',dict(trans))
    for r in traces:
        for kind in ('explicit','context'):
            ids=sorted(l['id'] for l in links if l['class']==r['comparison_class'] and l['basis']==kind)
            assert r[kind+'_ids'].split()==ids
        for e in r['working_ids'].split():
            q=history[e]['primary_id']
            assert q in (r['explicit_ids']+' '+r['context_ids']).split()
            assert history[e]['annex_row']==final[q]['annex_row']
        if r['matrix_row']:
            d=[v for v in cells if v['row']==r['matrix_row']]
            assert len(d)==3 and all(v['category'].replace(' ','').lower()==r['comparison_class'].lower() for v in d)
            assert sum(v['after']=='full' for v in d)==(1 if r['matrix_row']=='9' else 3)
        else:
            assert r['comparison_class']=='TrustModelArchitecture'
        if r['proposed_id']:
            assert extra[r['proposed_id']]['class']==r['comparison_class']
            assert r['proposed_id'] not in final
        print(r['concern'],r['explicit_ids'],r['context_ids'],r['proposed_id'])
    for e,q,phrase in [('E48','Q19','grid or network'),('E05','Q39','placement of trusted nodes'),
                       ('E32','Q30','complementary way')]:
        assert history[e]['primary_id']==q
        assert phrase in final[q]['prompt'] and phrase not in history[e]['annex_prompt']
    assert 'Operations Managers' in final['Q19']['roles'] and 'Operations Managers' not in final['Q07']['roles']
    topics={r['hqi_id'] for r in rows('macsec/topic_counts.csv')}
    assert 'Q02' in topics and topics.isdisjoint({'Q07','Q19'})
    assert any(r['claim_key']=='C05' and r['guide_id']=='Q02' and 'network separation' in r['issue_summary'] for r in rows('macsec/readiness.csv'))
    print('Checked design traces, role assignments and the application cross-reference.')
if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions to verify the data.')
    check()
