"""Cross-check every isolated perturbation with a binary integer programme."""
from pathlib import Path
import csv
import io
import subprocess
import sys
from collections import Counter

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp

ROOT = Path(__file__).resolve().parent


def records(path):
    with (ROOT / path).open(encoding='utf-8-sig', newline='') as source:
        return list(csv.DictReader(source))


def crosscheck():
    questions = sorted(r['id'] for r in records('../evidence/instrument.csv') if r['kind']=='primary')
    later = {r['hqi_id'] for r in records('../macsec/topic_counts.csv') if r['hqi_id'] in questions}
    membership = np.array([int(q in later) for q in questions])
    # One additional prompt always costs more than the largest possible overlap gain.
    objective = (len(later) + 1) - membership
    detail = subprocess.check_output([sys.executable, str(ROOT / 'sensitivity.py'), '--details'], text=True)
    rows = list(csv.DictReader(io.StringIO(detail)))
    solutions = Counter()
    for mode in ('combined', 'explicit'):
        active = {(r['id'], r['class']) for r in records('links.csv')
                  if mode == 'combined' or r['basis'] == 'explicit'}
        targets = sorted({c for q,c in active})
        reference = np.array([[(q,c) in active for q in questions] for c in targets], dtype=int)
        seen = set()
        for r in rows:
            if r['coding'] != mode:
                continue
            key = (r['id'], r['class'])
            if key in seen or r['hypothetical_change'] != ('remove' if key in active else 'add'):
                raise ValueError((mode, key, 'flip identity'))
            seen.add(key)
            A = reference.copy()
            A[targets.index(r['class']), questions.index(r['id'])] ^= 1
            result = milp(objective, integrality=1, bounds=Bounds(0,1),
                          constraints=LinearConstraint(A,1,np.inf), options={'mip_rel_gap':0.0})
            if r['status'] == 'infeasible':
                if result.status != 2 or np.all(A.sum(axis=1)>0):
                    raise ValueError((mode, key, 'feasibility'))
            else:
                n, overlap = int(r['minimum_size']), int(r['max_overlap_at_minimum'])
                if result.status != 0 or abs(result.fun - ((len(later)+1)*n-overlap))>1e-7:
                    raise ValueError((mode, key, 'objective'))
                ids = set(r['one_witness'].split())
                x = np.array([int(q in ids) for q in questions])
                if not (x.sum()==n and membership@x==overlap and np.all(A@x>=1)):
                    raise ValueError((mode, key, 'witness'))
            solutions[(mode, r['status'])] += 1
        if len(seen) != len(questions)*len(targets):
            raise ValueError('Perturbation count')
    print(dict(solutions))
    print('PASS')


if __name__ == '__main__':
    crosscheck()
