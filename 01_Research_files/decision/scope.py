"""Recompute the frontier using only subclasses represented among the twelve later primary topics."""
from frontier import data,solve
from functools import reduce
from operator import or_
from pathlib import Path
import sys,io,csv

def main():
    s=io.StringIO()
    w=csv.writer(s,lineterminator='\n')
    w.writerow(['policy','targets','budget','reached','retained','one_witness'])
    for direct in (False, True):
        items,bank,names,masks=data(direct)
        scope=reduce(or_,(masks[q] for q in bank))
        restricted={q:masks[q]&scope for q in items}
        n=scope.bit_count()
        first=joint=None
        for k in range(1,10):
            front=solve(items,bank,names,restricted,(),k)
            for (c,h),ids in front.items():
                assert c==reduce(or_,(restricted[i] for i in ids)).bit_count() and len(set(ids)&bank)==h
                w.writerow(['explicit' if direct else 'combined',n,k,c,h,' '.join(ids)])
                if c==n and first is None:first=k
                if c==n and h==k and joint is None:joint=k
        print('explicit' if direct else 'combined',n,first,joint)
        assert (n, first, joint)==((10,5,6) if direct else (11,5,7))
    out=Path(__file__).with_suffix('.csv')
    if '--write' in sys.argv:out.write_text(s.getvalue(),encoding='utf8')
    assert s.getvalue()==out.read_text(encoding='utf8')
if __name__=='__main__':main()

