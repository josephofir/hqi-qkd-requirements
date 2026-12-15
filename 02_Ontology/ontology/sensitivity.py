"""Recompute question cover and overlap after isolated hypothetical link edits."""
import argparse
from collections import Counter
import csv
from functools import lru_cache
from io import StringIO
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent


def read(path):
    with path.open(encoding='utf-8-sig', newline='') as file:
        return list(csv.DictReader(file))


def mapping(prompts, classes, annotations, mode):
    rows = {q: set() for q in sorted(prompts)}
    seen = set()
    for link in annotations:
        q, c = link['id'], link['class']
        if (q not in rows or c not in classes or (q,c) in seen
                or link['basis'] not in {'explicit','context'}):
            raise ValueError(f'Check annotation {q} {c}')
        seen.add((q,c))
        if mode == 'combined' or link['basis'] == 'explicit':
            rows[q].add(c)
    return rows


def optimum(rows, targets, later):
    """Minimise prompt count and then maximise retained IDs among those minima."""
    index = {c: tuple(q for q in rows if c in rows[q]) for c in targets}
    if any(not qs for qs in index.values()):
        return None

    @lru_cache(None)
    def search(left):
        if not left:
            return 0, 0, ()
        c = min(left, key=lambda t: (len(index[t]), t))
        choices = []
        for q in index[c]:
            n, penalty, ids = search(left - rows[q])
            choices.append((n + 1, penalty - int(q in later), tuple(sorted(ids + (q,)))))
        return min(choices)

    size, negative_overlap, ids = search(frozenset(targets))
    if not (len(set(ids)) == size and len(later.intersection(ids)) == -negative_overlap
            and set().union(*(rows[q] for q in ids)) >= targets):
        raise ValueError('Check cover witness')
    return size, -negative_overlap, ids


def stress(rows, targets, later, mode, detail):
    counts = Counter()
    for q in sorted(rows):
        for c in sorted(targets):
            action = 'remove' if c in rows[q] else 'add'
            altered = rows.copy()
            altered[q] = rows[q] ^ {c}
            answer = optimum(altered, targets, later)
            if answer is None:
                key, ids = ('infeasible', '', '', ''), ()
            else:
                size, overlap, ids = answer
                key = ('feasible', size, overlap, min(size, len(later)))
            counts[(action,) + key] += 1
            if detail:
                detail.writerow([mode, action, q, c, *key, ' '.join(ids)])
    if sum(counts.values()) != len(rows) * len(targets):
        raise ValueError('Stress test dimensions')
    return counts


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--details', action='store_true', help='Print each hypothetical perturbation as CSV')
    p.add_argument('--links', type=Path, help='Evaluate a modified mapping on the same 47 IDs')
    p.add_argument('--write', action='store_true', help='Rebuild the archived summary from original inputs')
    args = p.parse_args()
    if args.links and args.write:
        p.error('Choose one mode')
    prompts = {r['id'] for r in read(ROOT.parent/'evidence'/'instrument.csv') if r['kind']=='primary'}
    later = {r['hqi_id'] for r in read(ROOT.parent/'macsec'/'topic_counts.csv')
             if r['hqi_id'].startswith('Q')}
    classes = {r['class'] for r in read(ROOT/'classes.csv')}
    if len(prompts)!=47 or len(later)!=12 or not later <= prompts:
        raise ValueError('Primary prompt and comparator sets')
    links = read(args.links or ROOT/'links.csv')
    report = StringIO()
    writer = csv.writer(report, lineterminator='\n')
    metrics = ['status', 'minimum_size', 'max_overlap_at_minimum', 'max_overlap_at_equal_budget']
    writer.writerow(['coding', 'target_count', 'hypothetical_change', *metrics, 'cases'])
    detail = csv.writer(sys.stdout, lineterminator='\n') if args.details else None
    if detail:
        detail.writerow(['coding', 'hypothetical_change', 'id', 'class', *metrics, 'one_witness'])
    for mode in ['combined', 'explicit']:
        rows = mapping(prompts, classes, links, mode)
        targets = set().union(*rows.values())
        base = optimum(rows, targets, later)
        if not args.links and (len(targets), *base[:2]) != (
                (19,9,3) if mode=='combined' else (17,9,4)):
            raise ValueError('Reference objectives')
        if not detail:
            print(mode, 'reference', len(targets), 'classes, minimum', base[0],
                  'maximum overlap', base[1], 'witness', *base[2])
        counts = stress(rows, targets, later, mode, detail)
        for key, n in sorted(counts.items()):
            writer.writerow([mode, len(targets), *key, n])
        feasible = sum(n for k,n in counts.items() if k[1]=='feasible')
        common = sum(n for k,n in counts.items() if k[1]=='feasible' and k[3]==k[4])
        if not detail:
            print('feasible', feasible, 'of', sum(counts.values()), 'common optima', common)
    if args.links:
        if not detail:
            print(report.getvalue())
    else:
        summary = ROOT / 'results' / 'sensitivity.csv'
        if args.write:
            summary.write_text(report.getvalue(), encoding='utf-8')
        if report.getvalue() != summary.read_text(encoding='utf-8'):
            raise ValueError('Changed sensitivity results')
        if not detail:
            print('PASS')


if __name__ == '__main__':
    main()
