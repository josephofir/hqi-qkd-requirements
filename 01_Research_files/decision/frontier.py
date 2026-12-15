"""Enumerate attainable coverage and topic retention for the two consultation constraints."""
from pathlib import Path
import csv,sys
from fractions import Fraction as F
from itertools import combinations
from collections import defaultdict
here = Path(__file__).resolve().parent
def read(name):
    with (here.parent/name).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))
def data(explicit):
    links=read('ontology/links.csv')
    items=sorted(r['id'] for r in read('evidence/instrument.csv') if r['id'].startswith('Q'))
    bank={r['hqi_id'] for r in read('macsec/topic_counts.csv') if r['hqi_id'].startswith('Q')}
    links=[r for r in links if not explicit or r['basis']=='explicit']
    names=sorted({r['class'] for r in links})
    masks={q:sum(1<<names.index(t) for t in {r['class'] for r in links if r['id']==q}) for q in items}
    assert len(items)==47 and len(bank)==12 and len(names)==(17 if explicit else 19)
    return items,bank,names,masks
def solve(items,bank,names,masks,mandatory=(),limit=9):
    # For a fixed size and union, a higher overlap dominates a lower overlap.
    # Each question appears exactly once and a descending update avoids reuse.
    forced=0
    for q in mandatory: forced |= masks[q]
    dp=[{} for _ in range(limit+1)]
    dp[len(mandatory)][forced]=(len(set(mandatory)&bank),tuple(mandatory))
    for q in items:
        if q in mandatory: continue
        bit=masks[q]
        inc=int(q in bank)
        for k in range(limit,len(mandatory),-1):
            for u,(h,qs) in dp[k-1].items():
                v=u|bit
                prior=dp[k].get(v)
                if prior and prior[0]>h+inc: continue
                option=qs+(q,)
                if prior is None or prior[0]<h+inc or prior[1]>option:
                    dp[k][v]=(h+inc,option)
    best={}
    for u,(h,qs) in dp[limit].items():
        c=u.bit_count()
        best[c,h]=min(tuple(sorted(qs)),best.get((c,h),('ZZ',)))
    return {k:best[k] for k in sorted(best,reverse=True)
            if all(k==j or k[0]>j[0] or k[1]>j[1] for j in best)}
def weight_interval(pair,front,n,m):
    # The affine scores take the form b+w*a, for the coverage swing weight w.
    def coef(z):
        b=F(z[1],m)
        return F(z[0],n)-b,b
    a,b=coef(pair)
    lo,hi=F(0),F(1)
    for z in front:
        x,y=coef(z)
        if x==a and y>b: return 'empty'
        if x<a: lo=max(lo,(y-b)/(a-x))
        if x>a: hi=min(hi,(y-b)/(a-x))
    if lo>hi:return 'empty'
    return f'[{lo}, {hi}]'
def verify(items,bank,names,masks,gate):
    # Cross-check the recurrence independently against enumeration on a tractable budget.
    must=set(gate)
    pairs=set()
    for x in combinations(items,3):
        if must<=set(x):
            u=masks[x[0]]|masks[x[1]]|masks[x[2]]
            pairs.add((u.bit_count(),len(bank&set(x))))
    maximal={p for p in pairs if all(q==p or p[0]>q[0] or p[1]>q[1] for q in pairs)}
    assert maximal==set(solve(items,bank,names,masks,gate,3))
def run():
    rows=[]
    for direct in (False,True):
        args=data(direct)
        items,bank,names,masks=args
        for gate in [(),('Q31',)]:
            verify(*args,gate)
            for budget in (8,9,10):
                front=solve(*args,gate,budget)
                for (c,h),qs in front.items():
                    union=0
                    for q in qs:union|=masks[q]
                    assert len(set(qs))==budget and set(gate)<=set(qs) and c==union.bit_count() and len(set(qs)&bank)==h
                    rows.append(['explicit' if direct else 'combined',gate[0] if gate else 'open',budget,len(names),c,h,
                          weight_interval((c,h),front,len(names),len(bank)),' '.join(qs)])
    import io
    s=io.StringIO()
    w=csv.writer(s,lineterminator='\n')
    w.writerow(['coding','required','budget','reachable','covered','retained','optimal_coverage_weight','one_witness'])
    w.writerows(rows)
    if '--write' in sys.argv:
        (here/'frontier.csv').write_text(s.getvalue(),encoding='utf8')
    assert s.getvalue()==(here/'frontier.csv').read_text(encoding='utf8')
    print(s.getvalue())
if __name__=='__main__':run()
