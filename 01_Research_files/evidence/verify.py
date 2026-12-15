#!/usr/bin/env python3
"""This audit recalculates the published tables from aggregate counts and archival labels."""
import csv
from collections import Counter
from itertools import combinations
from pathlib import Path
from unicodedata import normalize

base = Path(__file__).resolve().parent


def load(name):
    with (base / (name + '.csv')).open(encoding='utf-8', newline='') as handle:
        return list(csv.DictReader(handle))


def normal(text):
    return ''.join(c for c in normalize('NFKD', text.casefold()) if c.isalnum())


def check(condition, where):
    if not condition:
        raise ValueError(where)


def theme_comparison(records, counts):
    """Compare two archival summaries while keeping their domain allocations separate."""
    codes = tuple(f'T{i}' for i in range(1, 6))
    rows = load('thematic_domains')
    domains = ('Infrastructure', 'Blockchain', 'QKD', 'MACsec', 'SDN', 'Other')
    check(tuple(row['domain'] for row in rows) == domains, 'Thematic domain labels')
    # Combining domains describes the marginal totals within this table alone.
    domain_sizes = tuple(int(row['statements']) for row in rows)
    split = [tuple(int(row[c]) for c in codes) for row in rows]
    check(domain_sizes == (7, 5, 6, 4, 3, 1), 'Thematic report, Appendix E.2')
    check(all(0 <= x <= n for n, group in zip(domain_sizes, split) for x in group),
          'Theme frequency within each domain')
    score_three = Counter(r['domain'] for r in records.values() if r['score'] == '3')
    register_sizes = tuple(score_three[k] for k in domains[:-1])
    register_sizes += (sum(score_three.values()) - sum(register_sizes),)
    check(register_sizes == (5, 6, 7, 5, 3, 0), 'Grade-three domain distribution')
    n = sum(domain_sizes)
    check(n == sum(register_sizes) == 26 and all(counts[c][1] == n for c in codes),
          'Summary denominators')
    original = tuple(counts[c][0] for c in codes)
    by_domain = tuple(map(sum, zip(*split)))
    check(original == (23, 22, 20, 18, 16), 'Thematic report, main summary')
    check(by_domain == (21, 25, 18, 17, 13), 'Thematic report, totals by domain')
    order = lambda values: tuple(sorted(codes, key=dict(zip(codes, values)).get, reverse=True))
    check(order(original)[:2] == ('T1', 'T2') and order(by_domain)[:2] == ('T2', 'T1'),
          'Leading themes in the two summaries')
    # Enumerate admissible joint counts independently in each domain.
    attainable = {0}
    for size, (a, b, *rest) in zip(domain_sizes, split):
        valid = {x for x in range(size + 1) if min(a - x, b - x, size - a - b + x) >= 0}
        attainable = {x + y for x in attainable for y in valid}
    check(attainable == {20, 21}, 'T1 and T2 overlap conditional on Appendix E.2')
    print('Domains', domains)
    print('High-scored records', register_sizes, 'Thematic report allocation', domain_sizes)
    print('T1 to T5 in main summary', original, 'Totals by domain', by_domain)
    print('T1 and T2 joint counts given the domain breakdown', sorted(attainable))


def audit():
    rows = load('instrument')
    q = {r['id']: r for r in rows if r['kind'] == 'primary'}
    follow = [r['id'] for r in rows if r['kind'] == 'follow-up']
    check(len(rows) == 51 and list(q) == [f'Q{i:02}' for i in range(1,48)]
          and follow == ['F01','F02','F03','F04'], 'Question identifiers')
    check(all('?' in r['prompt'] and r['roles'] for r in rows), 'Prompts and roles')
    roles = Counter(role for r in q.values() for role in r['roles'].split(', '))
    print('Primary prompts', len(q), 'Follow-ups', len(follow))
    print('Roles', roles.most_common())
    print('Section facets', sorted(Counter(r['facet'] for r in q.values()).items()))
    history = load('prompt_history')
    matched = {r['primary_id']: r for r in history if r['primary_id']}
    check(set(matched) == set(q) and len(history) == 48, 'Prompt coverage')
    for key,r in matched.items():
        same = normal(r['annex_prompt']) == normal(r['appendix_e_prompt'])
        check(same == (r['prompt_alignment'] == 'normalised match'), key)
        check(q[key]['annex_row'] == r['annex_row'], key)
        same = normal(r['annex_prompt']) == normal(q[key]['prompt'])
        check(same == (r['submitted_wording'] == 'normalised match'), key)
    print('Candidate alignment', sorted(Counter(r['prompt_alignment'] for r in history).items()))
    cells = load('coverage')
    check(len({(r['category'],r['dimension']) for r in cells}) == len(cells) == 48, 'Matrix size')
    print('Coverage cells', len(cells))
    for stage in ['before','after']:
        print('Full coverage',stage, sum(r[stage]=='full' for r in cells))
    records = {int(r['record']):r for r in load('records')}
    check(len(records)==48 and set(records)=={int(r['archive_id']) for r in load('locators')}, 'Registers')
    check({int(r['candidate_id'][1:]) for r in history}==set(records), 'Candidate positions')
    for k,r in records.items():
        check((normal(r['archive_label'])==normal(r['appendix_e_label']))==(r['normalised_labels']=='same'), k)
        check((r['archive_year']==r['appendix_e_year'])==(r['recorded_years']=='same'), k)
        check((2019 <= int(r['archive_year']) <= 2025)==(r['in_window']=='yes'), k)
    print('Label and year agreement', sorted(Counter((r['normalised_labels'],r['recorded_years']) for r in records.values()).items()))
    print('Priority of seven or above',sum(int(r['priority'])>=7 for r in records.values()))
    scores = {k:int(r['score']) for k,r in records.items()}
    earlier = {k for k,r in records.items() if r['in_window']=='earlier'}
    check(earlier=={15,51}, 'Archive years')
    exclusions = {'archive years':earlier, 'first publication scenario':earlier|{12}}
    for scenario,remove in {'all records':set(),**exclusions}.items():
        print(scenario, 'score counts', sorted(Counter(sc for k,sc in scores.items() if k not in remove).items()))
    counts = {r['code']:(int(r['count']),int(r['denominator'])) for r in load('counts')}
    for r in load('counts'):
        n,N = counts[r['code']]
        check(0 <= n <= N and r['percent']==f'{100*n/N:.1f}',r['code'])
        check(N == (sum(s==3 for s in scores.values()) if r['code'].startswith('T') else len(scores)),r['code'])
    theme_comparison(records, counts)
    for r in load('coding_examples'):
        check(scores[int(r['archive_id'])]==3 and r['primary_theme'] in counts,r['example'])
        check(r['secondary_theme'] in counts or r['secondary_theme']=='',r['example'])
    pairs = load('overlap')
    expected = {(a,b) for a,b in combinations(counts,2) if a[0]==b[0]}
    check(len(pairs)==len(expected) and {(r['code_a'],r['code_b']) for r in pairs}==expected,'Pairs')
    for r in pairs:
        a,N = counts[r['code_a']]
        b,M = counts[r['code_b']]
        # Feasibility of all four cells in each pairwise contingency table.
        allowed = [x for x in range(N+1) if min(x,a-x,b-x,N-a-b+x)>=0]
        check((a,b,N)==tuple(map(int,(r['count_a'],r['count_b'],r['denominator']))) and M==N,r)
        check((min(allowed),max(allowed))==(int(r['min_joint']),int(r['max_joint'])),r)
        if (r['code_a'], r['code_b']) == ('T1', 'T2'):
            check(allowed == [19, 20, 21, 22], 'T1 and T2 overlap given the main summary')
            print('T1 and T2 joint counts given the main summary', allowed)
    print('Feasible overlap intervals',len(pairs))
    sensitivity = load('sensitivity')
    check(len({(r['scenario'],r['code']) for r in sensitivity}) == len(sensitivity) == len(counts)*2,'Deletion intervals')
    for r in sensitivity:
        code = r['code']
        n,N = counts[code]
        check((n,N)==(int(r['original_count']),int(r['original_denominator'])),code)
        remove = {k for k in exclusions[r['scenario']] if code.startswith('C') or scores[k]==3}
        check(remove==set(map(int,r['removed_ids'].split())),r)
        D = N-len(remove)
        check(D==int(r['retained_denominator']),r)
        possible = [n-x for x in range(len(remove)+1) if 0<=n-x<=D]
        for tag,num in [('min',min(possible)),('max',max(possible))]:
            check(num==int(r[tag+'_count']) and f'{100*num/D:.1f}'==r[tag+'_percent'],r)
    print('Feasible deletion intervals',len(sensitivity))


if __name__ == '__main__':
    audit()
