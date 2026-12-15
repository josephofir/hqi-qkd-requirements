"""Reproduce a controlled exchange of questions in the application-specific comparison."""
import csv
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def read(file):
    with (ROOT / file).open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))

topics = {row['hqi_id']: (int(row['responses']), int(row['CAT03']))
          for row in read('macsec/topic_counts.csv') if row['hqi_id'].startswith('Q')}
links = read('ontology/links.csv')

def reach(ids):
    return {r['class'] for r in links if r['id'] in ids}

def counts(ids):
    return tuple(sum(topics[q][k] for q in ids) for k in (0, 1))

target = reach(topics)
assert len(topics) == 12 and counts(topics) == (119, 22) and len(target) == 11
# Retaining nine register identifiers at budget nine restricts every choice to this set.
sets = [set(s) for s in combinations(sorted(topics), 9) if reach(s) == target]
assert len(sets) == 44
common = set('Q02 Q04 Q05 Q06 Q08 Q38 Q45'.split())
for pair, expected in [('Q01 Q03', (112, 22)), ('Q11 Q16', (81, 0))]:
    selection = common | set(pair.split())
    assert selection in sets and counts(selection) == expected
    print(' '.join(sorted(selection)), '| subclasses', len(target),
          '| primary records and CAT03', counts(selection))
print(len(sets), 'tied selections among the twelve registered primary identifiers.')
# Confirm the distinct full-guide WinWin example against its enumerated efficient options.
options = read('decision/consultation.csv')
assert len(options) == 3
for option, expected in zip(options, [(10,19,4),(9,18,4),(9,19,1)]):
    ids = set(option['selected_questions'].split())
    assert 'Q31' in ids and (len(ids),len(reach(ids)),len(ids & topics.keys())) == expected
    assert tuple(int(option[k]) for k in ('budget','covered','retained')) == expected
    assert ', '.join(sorted(reach({r['id'] for r in links})-reach(ids))) == option['omitted_subclasses'].replace('None','')
    assert any(r['coding']=='combined' and r['required']=='Q31' and
               r['one_witness']==option['selected_questions'] for r in read('decision/frontier.csv'))
print('Three distinct Q31 options verified against their question sets.')

# Enumerate the whole class of options at the same budget and retention as B.
# Equal coverage masks share a bucket, but every question set is retained.
from collections import defaultdict
universe = {r['id'] for r in links}
classes = sorted(reach(universe))
registered = set(topics)
other = universe - registered - {'Q31'}
assert len(universe) == 47 and len(classes) == 19 and len(other) == 34
assert 'Q31' not in registered and len(registered) == 12

def mask(ids):
    return sum(1 << classes.index(c) for c in reach(ids))

def groups(pool):
    buckets = defaultdict(list)
    for four in combinations(sorted(pool), 4):
        buckets[mask(four)].append(four)
    return buckets

left, right = groups(registered), groups(other)
required = mask({'Q31'})
winners = []
total = 0
for a, aa in left.items():
    for b, bb in right.items():
        total += len(aa) * len(bb)
        if bin(required | a | b).count('1') >= 18:
            winners.extend(set(x + y) | {'Q31'} for x in aa for y in bb)
assert total == 22956120 and len(winners) == 2
option_b = set(next(r['selected_questions'] for r in options if r['option']=='B').split())
assert option_b in winners and winners[0] ^ winners[1] == {'Q04','Q05'}
for ids in winners:
    assert set(classes)-reach(ids) == {'ResourceUtilization'}
    print(' '.join(sorted(ids)), 'omits resource utilisation')
print('Sets with nine questions, Q31 and exactly four register identifiers:', total)
