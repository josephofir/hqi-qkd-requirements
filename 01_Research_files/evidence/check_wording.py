"""Reproduce the wording comparison in Appendix C using the archived questionnaires."""
from pathlib import Path
import csv
import re
import sys

BASE=Path(__file__).resolve().parent
MARKERS=re.compile(r'\b(?:e\.g\.|for example\b|for instance\b)',re.I)
EXAMPLES={
    'Q08':('SDN','software-defined networking'),
    'Q30':('lattice-based PQC','lattice-based post-quantum cryptography'),
    'Q32':('keying','cryptographic key distribution'),
    'Q34':('SDN','software-defined network'),
    'Q39':('system design','placement of trusted nodes'),
    'Q42':('protocol designs','trusted repeater chains'),
    'Q44':('performance limitations','latency or throughput'),
    'Q45':('MCF','multi-core fiber')
}
def rows(name):
    with (BASE/name).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
def check(test,message):
    if not test:
        raise ValueError(message)
def compare():
    working=[r for r in rows('prompt_history.csv') if r['primary_id']]
    final=[r for r in rows('instrument.csv') if r['kind']=='primary']
    keys={r['primary_id']:r for r in working}
    check(len(working)==len(keys)==len(final)==47 and set(keys)=={r['id'] for r in final},'Question identifiers')
    check(sum(r['stage']=='Analysis' for r in final)==46 and sum(r['stage']=='Elicitation' for r in final)==1,'Stages')
    for r in final:
        q=r['id']
        a=keys[q]
        check(a['annex_row']==r['annex_row'] and a['annex_prompt'],q)
        before,after=a['annex_prompt'],r['prompt']
        old,new=EXAMPLES.get(q,('',''))
        if old:
            check(old.casefold() in before.casefold() and new.casefold() in after.casefold() and new.casefold() not in before.casefold(),q+' wording')
        yield dict(primary_id=q,candidate_id=a['candidate_id'],working_cell=a['annex_row'],
            working_marker=str(int(bool(MARKERS.search(before)))),final_marker=str(int(bool(MARKERS.search(after)))),
            selected_working_phrase=old,selected_final_phrase=new)
def main():
    table=list(compare())
    if '--csv' in sys.argv:
        w=csv.DictWriter(sys.stdout,fieldnames=list(table[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(table)
        return
    check(rows('wording.csv')==table,'Archived comparison')
    counts=[sum(int(r[k]) for r in table) for k in ['working_marker','final_marker']]
    check(counts==[0,16],'Marker totals')
    print('Compared 47 pairs. Questions using selected example markers:',*counts)
    print('Checked eight selected wording contrasts and all stage assignments.')
if __name__=='__main__':
    main()
