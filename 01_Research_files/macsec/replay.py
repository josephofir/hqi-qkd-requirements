#!/usr/bin/env python3
"""Recompute the published tables from aggregates or verify them against local repository files."""
import argparse
import csv
import hashlib
import importlib.util
import re
import sys
from tempfile import TemporaryDirectory
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REV = '60b8fe984d72c3f56f2f579f42dda9110cd239af'
DATA = Path('Research Data Package') / 'data'
CODE = 'mka_protocol.py'
REMOTE = {
    'questionnaire_topics_represented.csv': '74b84fdc25b9e239db705fd806cb45e395864a288edb11923f4d18d8f27ef889',
    'response_level_coding_clean.csv': '9069e379bf7b71de4d6773a01e60d91dd6c43ec744c8e741bbe9c6a60af87573',
    'category_mapping_clean.csv': 'c5a33fb0e5ccec8384f625826f5131f71811a41986a9c8e667b7b01ebe2e9f30',
    CODE: '1d5e44a9e5edc77d4c2170cbd6a16895ee59f470ff02caa3f33d235e8e501674',
}
FOLLOW = {'F02A': 'F01', 'F05A': 'F02', 'F38A': 'F03'}
CATS = ['CAT%02d' % i for i in range(1, 10)]
FOCUS = 'F38A'


def check(ok, label):
    if not ok:
        raise ValueError(label)


def read(file):
    with file.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def save(file, rows):
    with file.open('w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def verify_source(repository, name):
    file = repository / name if name == CODE else repository / DATA / name
    check(hashlib.sha256(file.read_bytes()).hexdigest() == REMOTE[name],
          f'{name} SHA-256 differs from revision {REV}. Check Git newline conversion settings.')
    return file


def token_set(s, stem=False):
    if stem:
        s = s.split('?', 1)[0]
    return set(re.findall(r'[a-z0-9]+', s.casefold()))


def collect(repo):
    topics, rows, codes = (read(verify_source(repo, f)) for f in list(REMOTE)[:3])
    check(len(set((r['participant_id'], r['question_id']) for r in rows)) == len(rows) == 166,
          'Unique participant and topic pairs')
    check(len(set(r['participant_id'] for r in rows)) == 20, 'Participant count')
    check(len(set(r['response_id'] for r in rows)) == 166, 'Response IDs')
    check(len(topics) == 15 and {r['question_id'] for r in topics} ==
          {r['question_id'] for r in rows}, 'Canonical topic inventory')
    labels = {c['category_name']: c['category_id'] for c in codes}
    check(sorted(labels.values()) == CATS, 'Category keys')
    ids = []
    for r in rows:
        r['cats'] = {labels[name.strip()] for name in r['categories'].split(';')}
        check(len(r['cats']) == int(r['category_count']), 'Category cardinality')
        r['units'] = [v.strip() for v in r['detailed_coding_rows'].split(';') if v.strip()]
        ids.extend(r['units'])
    check(len(ids) == len(set(ids)) == 461, 'Unique meaning units')
    cats = []
    for c in sorted(codes, key=lambda x: x['category_id']):
        count = len({r['participant_id'] for r in rows if c['category_id'] in r['cats']})
        check(count == int(c['participant_count']), 'Participant count by category')
        cats.append(dict(id=c['category_id'], label=c['category_name'],
                         units=c['coded_segment_count'], participants=count))
    words, summary = [], []
    for t in sorted(topics, key=lambda x: x['question_id']):
        q, prompt = t['question_id'], t['canonical_question_text']
        words.append(dict(topic=q, full=' '.join(sorted(token_set(prompt))),
                          stem=' '.join(sorted(token_set(prompt, True)))))
        group = [r for r in rows if r['question_id'] == q]
        summary.append(dict(topic=q, hqi_id=FOLLOW.get(q, q), responses=len(group),
                            CAT03=sum('CAT03' in r['cats'] for r in group)))
    grouped = []
    for name in (FOCUS, 'others'):
        group = [r for r in rows if (r['question_id'] == FOCUS) == (name == FOCUS)]
        grouped.append(dict(group=name, records=len(group),
                            security=sum('CAT01' in r['cats'] for r in group),
                            performance=sum('CAT04' in r['cats'] for r in group),
                            both=sum({'CAT01','CAT04'} <= r['cats'] for r in group)))
    q06 = [r for r in rows if r['question_id'] == 'Q06']
    check(len(q06) == 20 and all('CAT01' in r['cats'] for r in q06), 'Q06 security example')
    return {'topic_counts.csv': summary, 'categories.csv': cats,
            'topic_tokens.csv': words, 'group_counts.csv': grouped}


def rank(words, prompts):
    out = []
    for w in words:
        for field in ('full', 'stem'):
            source = set(w[field].split())
            scores = {}
            for identifier, prompt in prompts.items():
                target = token_set(prompt, field == 'stem')
                scores[identifier] = Fraction(len(source & target), len(source | target))
            high = max(scores.values())
            winners = sorted(k for k, v in scores.items() if v == high)
            second = sorted(scores.values(), reverse=True)[1]
            expected = FOLLOW.get(w['topic'], w['topic'])
            out.append(dict(topic=w['topic'], text=field, hqi_by_position=expected,
                            nearest=' '.join(winners), jaccard=str(high),
                            runner_up_score=str(second), gap=str(high-second),
                            in_top_set=int(expected in winners)))
    return out


def check_categories(counts, cats, grouped):
    check(len(cats) == 9 and [c['id'] for c in cats] == CATS, 'Eight categories and residual')
    check(all(list(c) == ['id','label','units','participants'] for c in cats), 'Category fields')
    check(sum(int(c['units']) for c in cats[:-1]) == 450 and int(cats[-1]['units']) == 11,
          'Retained units inside and outside the eight principal categories')
    check(all(0 < int(c['participants']) <= min(20, int(c['units'])) for c in cats),
          'Distinct contributor counts')
    check(len(counts) == len({r['topic'] for r in counts}) == 15, 'Topic count')
    check(all(list(r) == ['topic','hqi_id','responses','CAT03'] for r in counts), 'Topic fields')
    check(sum(int(r['responses']) for r in counts) == 166, 'Response total')
    primary = [r for r in counts if r['topic'].startswith('Q')]
    check(len(primary) == 12 and sum(int(r['responses']) for r in primary) == 119,
          'Primary response total')
    check({r['hqi_id']:int(r['CAT03']) for r in counts if int(r['CAT03'])}
          == {'Q01':11,'Q03':11}, 'Key management counts')
    for r in counts:
        check(0 <= int(r['CAT03']) <= int(r['responses']) <= 20, 'Topic cell bounds')
        check(r['hqi_id'] == FOLLOW.get(r['topic'], r['topic']), 'Topic mapping')
    check([r['group'] for r in grouped] == [FOCUS,'others'], 'Co-coding groups')
    cols = ('records', 'security', 'performance', 'both')
    check(all(list(r) == ['group',*cols] for r in grouped), 'Group fields')
    for r in grouped:
        size = sum(int(t['responses']) for t in counts
                   if (t['topic'] == FOCUS) == (r['group'] == FOCUS))
        check(size == int(r['records']), 'Response total per group')
    all_rows = {k:sum(int(r[k]) for r in grouped) for k in cols}
    out = []
    for r in [*grouped,dict(group='overall',**all_rows)]:
        n, a, b, ab = [int(r[c]) for c in cols]
        low, high = max(0, a+b-n), min(a, b)
        check(0 <= a <= n and 0 <= b <= n and low <= ab <= high, 'Intersection bounds')
        out.append(dict(group=r['group'], records=n, security=a, performance=b, both=ab,
                        security_only=a-ab, performance_only=b-ab, neither=n-a-b+ab,
                        minimum_joint=low, maximum_joint=high))
    return out


def geometry(repo):
    if repo:
        sys.dont_write_bytecode = True
        source = verify_source(repo, CODE)
        # Execute a fresh, verified source copy independently of checkout bytecode caches.
        with TemporaryDirectory() as folder:
            isolated = Path(folder) / CODE
            isolated.write_bytes(source.read_bytes())
            check(hashlib.sha256(isolated.read_bytes()).hexdigest() == REMOTE[CODE],
                  'Verified serialiser bytes')
            spec = importlib.util.spec_from_file_location('pinned_serializer', isolated)
            mod = importlib.util.module_from_spec(spec)
            sys.modules[spec.name] = mod
            spec.loader.exec_module(mod)
    def padded(n):
        return 4 * ((n + 2 + 3) // 4)
    sizes = []
    for k in range(1, 9):
        baseline = 4 + padded(16) + padded(12*k) + padded(20)
        extended = baseline + padded(24)
        if repo:
            peers = [bytes([i])*12 for i in range(1, k+1)]
            session = mod.MKA_Session(bytes(12), bytes(16))
            before = session.create_baseline_mkpdu(peers).to_bytes()
            after = session.create_qkd_mkpdu(peers, bytes(16)).to_bytes()
            check((len(before),len(after)) == (baseline,extended), 'Serialised record length')
            check(mod.MKPDU.from_bytes(before).get_qkd_key_id() is None, 'Baseline format')
            check(len(mod.MKPDU.from_bytes(after).get_qkd_key_id().to_bytes()) == 24,
                  'Experimental metadata payload')
        sizes.append(dict(peer_ids=k, baseline_bytes=baseline, extended_bytes=extended,
                          difference_bytes=extended-baseline,
                          design='repository configuration' if k==2 else 'revision sensitivity'))
    return sizes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repository', type=Path, help='Local repository checkout at '+REV)
    parser.add_argument('--output', type=Path, help='Directory for recomputed aggregate tables')
    args = parser.parse_args()
    if args.repository:
        files = collect(args.repository)
    else:
        files = {name: read(ROOT / name) for name in
                 ('topic_counts.csv', 'categories.csv', 'topic_tokens.csv', 'group_counts.csv')}
    guide = read(ROOT.parent / 'evidence' / 'instrument.csv')
    prompts = {r['id']: r['prompt'] for r in guide}
    check(len(prompts) == len(guide) == 51, 'Complete guide')
    check(set(r['topic'] for r in files['topic_counts.csv']) ==
          set(w['topic'] for w in files['topic_tokens.csv']), 'Topic-token alignment')
    files['crosswalk.csv'] = rank(files['topic_tokens.csv'], prompts)
    files['co_coding.csv'] = check_categories(files['topic_counts.csv'], files['categories.csv'],
                                               files['group_counts.csv'])
    files['sizes.csv'] = geometry(args.repository)
    for name, table in files.items():
        actual = [{k: str(v) for k,v in row.items()} for row in table]
        check(actual == read(ROOT / name), f'Table mismatch in {name}')
    if args.output:
        check(args.output.resolve() != ROOT, 'Choose a different directory for regenerated tables')
        args.output.mkdir(exist_ok=True, parents=True)
        for name, table in files.items():
            save(args.output / name, table)
    for mode in ('full','stem'):
        items = [r for r in files['crosswalk.csv'] if r['text'] == mode]
        n = sum(' ' not in r['nearest'] for r in items)
        print(f'{mode}: {n}/{len(items)} unique maxima, {sum(r["in_top_set"] for r in items)} structural IDs among maxima')
    for row in files['co_coding.csv']:
        print('{group}: {both}/{records} joint records, possible range {minimum_joint}-{maximum_joint}'.format(**row))
    print('Differential size in bytes:', [r['difference_bytes'] for r in files['sizes.csv']])
    print('Source reanalysis complete' if args.repository else 'Aggregate replay complete')


if __name__ == '__main__':
    main()
