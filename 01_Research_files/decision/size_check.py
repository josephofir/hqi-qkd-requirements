"""Test the size criterion for every record layout in the supplied size register."""
import csv
from pathlib import Path
import argparse

HERE=Path(__file__).resolve().parent

def assess(observed,limit):
    for n in (observed,limit):
        if n is not None and (type(n) is not int or n<0):
            raise ValueError('Use a nonnegative whole number of bytes.')
    if observed is None or limit is None:
        return 'measurement or limit unspecified'
    return 'within limit' if observed<=limit else 'exceeds limit'

def read():
    with (HERE.parent/'macsec'/'sizes.csv').open(encoding='utf8') as f:
        return {int(r['peer_ids']):[int(r[key]) for key in ('baseline_bytes','extended_bytes')] for r in csv.DictReader(f)}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--peers',type=int,choices=range(1,9),default=2)
    p.add_argument('--limit',type=int,help='Optional project size criterion in bytes')
    args=p.parse_args()
    rows=read()
    assert set(rows)==set(range(1,9)) and rows[2]==[76,104]
    for n,(b,e) in rows.items():
        assert e-b==28 and b==52+12*n
        for observation in (b,e):
            assert assess(observation,observation-1)=='exceeds limit'
            assert assess(observation,observation)=='within limit'
            assert assess(observation,None)=='measurement or limit unspecified'
            assert assess(None,observation)=='measurement or limit unspecified'
    with (HERE/'requirement_record.csv').open(encoding='utf8',newline='') as src:
        values=list(csv.DictReader(src))
    assert len(values)==4
    baseline,extended=rows[2]
    expected={(kind,n,ln,assess(n,ln)) for kind,n in zip(['Baseline','Extended'],[baseline,extended])
              for ln in (extended-1,extended)}
    assert all(v['prompt_id']=='Q31' and v['peer_identifiers']=='2' for v in values)
    assert {(v['layout'],int(v['observed_bytes']),int(v['limit_bytes']),v['criterion_outcome'])
            for v in values}==expected
    for label,size in zip(['baseline','extended'],rows[args.peers]):
        print(label,'|',args.peers,'peer identifiers |',size,'bytes |',assess(size,args.limit))
    print('Scope: encoded record size only. Service acceptance requires separate review.')

if __name__=='__main__':
    main()
