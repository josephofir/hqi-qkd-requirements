"""Check how individual annotations affect key management records and operations eligibility."""
import csv
from collections import Counter
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SPECIAL = ('Q01', 'Q03')
OPERATIONS = frozenset(('Q10', 'Q19'))


def read_csv(relative):
    with (ROOT / relative).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def solve(masks, n_topics, enumerate_sets=False, protected=SPECIAL):
    """Return the minimum and every possible protected-question subset among its ties."""
    options = []
    for index in range(n_topics):
        bit = 1 << index
        ids = tuple(q for q, mask in masks.items() if mask & bit)
        if not ids:
            return None
        options.append((bit, ids))
    options.sort(key=lambda item: len(item[1]))

    @lru_cache(None)
    def best(remaining):
        if remaining == 0:
            return 0, frozenset({frozenset()})
        # Every cover must select some question for this uncovered topic.
        ids = next(qs for bit, qs in options if bit & remaining)
        minimum, ties = len(masks) + 1, set()
        for q in ids:
            cost, tails = best(remaining & ~masks[q])
            if cost + 1 < minimum:
                minimum, ties = cost + 1, set()
            if cost + 1 == minimum:
                mark = {q} if enumerate_sets or q in protected else set()
                ties.update(t | mark for t in tails)
        return minimum, frozenset(ties)

    result = best((1 << n_topics) - 1)
    best.cache_clear()
    return result


def classify(selection):
    return ' '.join(q for q in SPECIAL if q in selection) or 'neither'


def main():
    rows = [r for r in read_csv('evidence/instrument.csv') if r['kind'] == 'primary']
    prompts = {r['id']:r['prompt'] for r in rows}
    assert {r['id'] for r in rows if 'Operations Managers' in
            {role.strip() for role in r['roles'].split(',')}} == OPERATIONS
    links = read_csv('ontology/links.csv')
    counts = {r['hqi_id']:int(r['CAT03']) for r in read_csv('macsec/topic_counts.csv')
              if r['hqi_id'].startswith('Q')}
    assert len(prompts) == 47 and 'secure TLS or IPSec channels' in prompts['Q01']
    assert {k:v for k,v in counts.items() if v} == {'Q01':11, 'Q03':11}
    assert not any(x['id']=='Q01' and x['class']=='Security' for x in links)

    feasible_sum, changed_sum = 0, 0
    operation_totals = Counter()
    for mode in ('combined', 'explicit'):
        used = [r for r in links if mode == 'combined' or r['basis'] == 'explicit']
        classes = sorted({r['class'] for r in used})
        assert len(classes) == (19 if mode == 'combined' else 17)
        bits = {name:1 << i for i,name in enumerate(classes)}
        masks = dict.fromkeys(sorted(prompts), 0)
        for row in used:
            masks[row['id']] |= bits[row['class']]

        original, added = (94, 4) if mode == 'combined' else (512, 32)
        for label in ('recorded', 'Q01 with Security'):
            data = masks.copy()
            if label != 'recorded':
                data['Q01'] |= bits['Security']
            size, guides = solve(data, len(classes), enumerate_sets=True)
            groups = Counter(classify(g) for g in guides)
            expected = Counter({'neither':original})
            if label != 'recorded':
                expected['Q01'] = added
            assert size == 9 and groups == expected
            assert all(g.isdisjoint(OPERATIONS) for g in guides)
            for g in guides:
                covered = 0
                for q in g:
                    covered |= data[q]
                assert covered.bit_count() == len(classes) and len(g) == size
                assert sum(counts.get(q,0) for q in g) == (11 if 'Q01' in g else 0)
            print(mode, label, '| minimum', size, '| guides', len(guides), '|', dict(groups))

        outcomes = Counter()
        operations = Counter()
        forced = []
        for q in masks:
            for topic, bit in bits.items():
                data = masks.copy()
                data[q] ^= bit
                result = solve(data, len(classes), protected=OPERATIONS.union(SPECIAL))
                if result is None:
                    outcomes['infeasible'] += 1
                    continue
                size, ties = result
                # Project ties separately onto each question pair.
                paths = {bool(s & OPERATIONS) for s in ties}
                if paths == {True}:
                    forced.append((q, topic))
                    assert all(s & OPERATIONS == {'Q19'} for s in ties)
                    assert {x for x in data if data[x] & bits['Resilience']} == {'Q19'}
                    operations['every'] += 1
                elif paths == {False}:
                    operations['zero'] += 1
                else:
                    assert paths == {False, True}
                    operations['some'] += 1
                labels = {classify(s) for s in ties}
                assert 'neither' in labels and 'Q01 Q03' not in labels
                # A changed conclusion must result from adding an association.
                if labels != {'neither'}:
                    assert (masks[q] & bit) == 0
                classes_of_ties = tuple(sorted(labels - {'neither'}))
                outcomes[classes_of_ties] += 1
        base = 869 if mode == 'combined' else 782
        single = 6 if mode == 'combined' else 7
        assert outcomes == Counter({
            ():base, ('Q01',):single, ('Q03',):single,
            ('Q01','Q03'):8 if mode == 'combined' else 0,
            'infeasible':4 if mode == 'combined' else 3})
        total = len(masks) * len(classes)
        assert sum(outcomes.values()) == total
        feasible = total - outcomes['infeasible']
        assert sum(operations.values()) == feasible
        assert forced == [('Q07', 'Resilience')]
        assert operations == (Counter(zero=835, some=53, every=1) if mode == 'combined'
                              else Counter(zero=747, some=48, every=1))
        operation_totals.update(operations)
        print(mode, '| operations eligibility among shortest guides', dict(operations),
              '| universal eligibility after deleting', forced[0])
        feasible_sum += feasible
        changed_sum += feasible - outcomes[()]
        print(mode, '| feasible', feasible, 'of', total,
              '| every minimum excludes both', outcomes[()],
              '| some minimum includes one', feasible-outcomes[()],
              '| any minimum includes both', 0)
    assert (feasible_sum, changed_sum) == (1685, 34)
    assert operation_totals == Counter(zero=1582, some=101, every=2)
    print('Across coding rules | operations eligibility among shortest guides',
          dict(operation_totals))
    print('Across coding rules | feasible', feasible_sum,
          '| every minimum excludes both', feasible_sum - changed_sum,
          '| some minimum includes one', changed_sum)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions to execute all verification checks.')
    main()
