"""Compare final question annotations with earlier wording in the developmental register."""
from pathlib import Path
import csv
import re
import sys
from collections import defaultdict
from unicodedata import normalize

sys.dont_write_bytecode = True
here = Path(__file__).resolve().parent
base = here.parent
sys.path.insert(0, str(base/'ontology'))
from changes import impact, prompts, records


def words(text):
    return set(re.findall(r'[a-z0-9]+', text.casefold()))


def normal(text):
    return ''.join(c for c in normalize('NFKD', text.casefold()) if c.isalnum())


def main():
    final = prompts(base/'evidence'/'instrument.csv')
    annex = {k: dict(row) for k, row in final.items()}
    ids = {k for k, row in final.items() if row['kind'] == 'primary'}
    entries = [r for r in records(base/'evidence'/'prompt_history.csv') if r['primary_id']]
    history = {r['primary_id']:r for r in entries}
    assert len(entries) == len(ids) == 47 and history.keys() == ids
    cells = {r['id']:r['annex_row'] for r in records(base/'evidence'/'instrument.csv') if r['id'] in ids}
    assert len(set(cells.values())) == 47
    for key, row in history.items():
        assert cells[key] == row['annex_row'] and row['annex_prompt'].strip()
        annex[key]['prompt'] = row['annex_prompt']
    identical = {q for q in ids if final[q]['prompt'] == annex[q]['prompt']}
    equal = {q for q in ids if normal(final[q]['prompt']) == normal(annex[q]['prompt'])}
    assert identical == {'Q02'} and equal == {'Q02', 'Q09'}
    assert equal == {q for q, r in history.items() if r['submitted_wording'] == 'normalised match'}
    # The annotations refer to Appendix D, so the comparison reads backwards.
    result = impact(final, annex, [], False, False)
    assert set(result['candidate_ids']) == ids - identical
    assert all(fields == ['prompt'] for fields in result['edited_ids_and_fields'].values())
    links = list(records(base/'ontology'/'links.csv'))
    report = []
    for row in links:
        q, cl, cue = row['id'], row['class'], row['cue']
        earlier = annex[q]['prompt']
        assert cue and cue in final[q]['prompt']
        report.append(dict(primary_id=q, annex_row=cells[q], topic=cl, final_cue=cue,
                           same_prompt_normalised=str(int(q in equal)),
                           exact=str(int(cue in earlier)),
                           all_tokens=str(int(words(cue) <= words(earlier)))))
    flagged = [r for r in report if r['exact'] == '0']
    token_flagged = [r for r in report if r['all_tokens'] == '0']
    assert {r['primary_id']+' '+r['topic'] for r in flagged} == set(result['source_cues_requiring_revision'])
    assert len({(r['primary_id'], r['topic']) for r in report}) == len(report) == 89
    assert (len(flagged), len({r['primary_id'] for r in flagged})) == (18, 16)
    assert (len(token_flagged), len({r['primary_id'] for r in token_flagged})) == (17, 14)
    assert {r['primary_id'] for r in flagged if r['all_tokens'] == '1'} == {'Q09', 'Q15'}
    assert [(r['primary_id'], r['final_cue']) for r in token_flagged if r['exact'] == '1'] == [('Q38', 'cloud infrastructure')]
    assert {r['final_cue'] for r in flagged if r['primary_id'] == 'Q44'} == {'throughput', 'latency'}
    if '--write' in sys.argv:
        with (here/'comparison.csv').open('w', encoding='utf8', newline='') as f:
            out = csv.DictWriter(f, fieldnames=list(report[0]), lineterminator='\n')
            out.writeheader()
            out.writerows(report)
    assert list(records(here/'comparison.csv')) == report
    print('Primary questions 47 | different literally 46 | different after normalisation 45')
    print('Earlier wording contains the final cue literally 71/89 | all tokens 72/89')
    print('Literal review 18 links across 16 questions | token review 17 links across 14 questions')

    # Independent arithmetic on the five protected questions on both fixed mappings.
    covers=list(records(base/'ontology'/'results'/'covers.csv'))
    for mode in ['all','explicit']:
        targets=defaultdict(set)
        for r in links:
            if mode=='all' or r['basis']==mode:
                targets[r['id']].add(r['class'])
        coverage=lambda ids:set().union(*(targets[q] for q in ids))
        base_set,=[set(r['ids'].split()) for r in covers if r['method']=='exact' and r['basis']==mode]
        keep={'Q01','Q02','Q03','Q37','Q47'}
        removable={'Q01','Q03','Q37'}
        if mode=='all':
            assert {q for q,t in targets.items() if 'SystemInteroperability' in t}=={'Q15'}
            keep.add('Q15')
        assert coverage(removable)<=coverage(keep-removable)
        witness=base_set|keep
        assert len(witness)==12 and len(witness-removable)==9
        assert coverage(witness-removable)==coverage(targets)
        print(mode,'combined constraints | minimum 12 |',' '.join(sorted(witness)))
if __name__=='__main__':
    main()
