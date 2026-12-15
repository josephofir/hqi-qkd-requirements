"""Check the archived graph and reproduce the structural analysis and query tables."""
import argparse
import csv
from collections import Counter
from functools import lru_cache
from io import StringIO
from pathlib import Path
import sys
sys.dont_write_bytecode = True
from rdflib import Graph, RDF, RDFS, OWL
from model import ROOT, HQ, FACETS, load, build


def check(test, reason):
    if not test:
        raise ValueError(reason)


def table(fields, rows):
    text = StringIO()
    writer = csv.writer(text, lineterminator='\n')
    writer.writerow(fields)
    writer.writerows(rows)
    return text.getvalue()


def output(path, data, rebuild):
    if rebuild:
        path.write_text(data, encoding='utf-8')
    else:
        check(path.read_text(encoding='utf-8') == data, f'Changed output: {path.name}')


def validate(data):
    items, classes, edges = data['items'], data['classes'], data['relations']
    Q = {f'Q{i:02}' for i in range(1, 48)}
    F = {f'F{i:02}' for i in range(1, 5)}
    check(set(items) == Q | F, 'Unexpected prompt identifiers')
    check(all(items[q]['kind'] == 'primary' and items[q]['stage'] and
              items[q]['roles'] for q in Q), 'Primary metadata')
    check(all(items[q]['kind'] == 'follow-up' for q in F), 'Follow-up metadata')
    check(Counter(v['facet'] for v in classes.values()) ==
          Counter(FR=5, QR=7, DC=7, PR=6), 'Facet totals')
    pairs = set()
    for link in data['links']:
        q, topic, cue = link['id'], link['class'], link['cue']
        check(q in Q and topic in classes, 'Invalid mapping endpoint')
        check(link['basis'] in {'context', 'explicit'}, 'Unknown coding basis')
        check(cue and cue in items[q]['prompt'], f'Check source cue for {q}')
        check((q, topic) not in pairs, 'Duplicate mapping')
        pairs.add((q, topic))
    check({q for q, _ in pairs} == Q, 'Unmapped primary question')
    check(set(classes) - {c for _, c in pairs} == set(data['probes']), 'Probe scope')
    check(set(classes) == set(data['certificate']), 'Coverage certificate scope')
    for e in edges:
        check(e['from'] in classes and e['to'] in classes and e['from'] != e['to'],
              'Relation endpoint')
        check(e['relation'] in {'conflictsWith', 'mitigates', 'supports', 'hasQuality'},
              'Relation vocabulary')
        if e['relation'] == 'hasQuality':
            check((classes[e['from']]['facet'], classes[e['to']]['facet']) == ('FR','QR'),
                  'Quality relation type')
    return sorted(Q)


def run_queries(g, data, rebuild):
    results = {}
    for path in sorted((ROOT / 'queries').glob('*.rq')):
        out = g.query(path.read_text(encoding='utf-8'))
        rows = [tuple(str(v).removeprefix(str(HQ)) for v in row) for row in out]
        output(ROOT / 'results' / (path.stem + '.csv'), table(out.vars, rows), rebuild)
        results[path.stem] = rows
        print(f'{path.name:24} {len(rows):>3} rows')
    check(results['01_conflict'] == [('SecureKeyRate',)], 'Performance conflict')
    check(results['02_mitigation'] == [('KeyManagementSystemDesign',),
          ('QuantumChannelParameters',), ('TrustModelArchitecture',)], 'Design review')
    check(results['04_support'] == [('InteroperabilityQuality',)], 'Support relation')
    check(results['06_gaps'] == [(c,) for c in sorted(data['probes'])], 'Class gaps')
    check(results['08_trace'] == [('topicKeyManagement', 'topicSecurity',
          'topicSecureKeyRate', 'topicKeyManagementSystemDesign')], 'Worked trace')
    roles = Counter()
    for link in data['links']:
        item, c = data['items'][link['id']], link['class']
        if item['stage'] == 'Analysis' and 'System Architects' in item['roles'].split(', '):
            roles[FACETS[data['classes'][c]['facet']], c] += 1
    check(results['03_role'] == [(a, b, str(v)) for (a,b), v in sorted(roles.items())],
          'Role and stage query')
    return results


def solve(data, rows, mode):
    universe = frozenset().union(*rows.values())
    index = {c: sorted(q for q in rows if c in rows[q]) for c in universe}

    @lru_cache(maxsize=None)
    def exact(remaining):
        if not remaining:
            return ()
        # Every cover must contain a question covering the chosen remaining class.
        pivot = min(remaining, key=lambda c: (len(index[c]), c))
        branches = (tuple(sorted((q,) + exact(remaining - rows[q]))) for q in index[pivot])
        return min(branches, key=lambda ids: (len(ids), ids))

    left, greedy = universe, []
    while left:
        q = min(rows, key=lambda k: (-len(left & rows[k]), k))
        greedy.append(q)
        left = left - rows[q]
    optimum = exact(universe)
    # A manually checkable optimality certificate independent of the recursive search.
    units = {c: int(v[mode]) for c, v in data['certificate'].items()}
    check(all(w >= 0 and (w == 0 or c in universe) for c, w in units.items()),
          'Certificate support')
    check(all(sum(units[c] for c in row) <= 2 for row in rows.values()),
          'Certificate capacity per question')
    check(sum(units.values()) == 17, 'Certificate mass')
    lower = (sum(units.values()) + 1) // 2
    check(len(optimum) == lower, 'Certificate fails to match the computed minimum')
    report = []
    for method, selection in [('all prompts', sorted(rows)), ('greedy', greedy), ('exact', optimum)]:
        check(set().union(*(rows[q] for q in selection)) == universe, 'Incomplete cover')
        report.append([mode, len(universe), sum(map(len, rows.values())),
                       sum(bool(r) for r in rows.values()), method, len(selection),
                       lower, ' '.join(selection)])
    print(f'{mode:8} {len(universe)} classes, {sum(map(len, rows.values()))} links, '
          f'{len(greedy)} greedy, {len(optimum)} exact, {lower} lower bound')
    return report


def compare(data, Q, results, rebuild):
    direct, explicit = ({q: set() for q in Q} for _ in range(2))
    for link in data['links']:
        direct[link['id']].add(link['class'])
        if link['basis'] == 'explicit':
            explicit[link['id']].add(link['class'])
    covers = solve(data, direct, 'all') + solve(data, explicit, 'explicit')
    output(ROOT / 'results' / 'covers.csv', table(
        ['basis', 'classes', 'pairs', 'linked_prompts', 'method', 'size', 'lower_bound', 'ids'],
        covers), rebuild)
    # Each direct scan precedes expansion by zero or one symmetric conflict edge.
    neighbours = {c: {c} for c in data['classes']}
    for rel in data['relations']:
        if rel['relation'] == 'conflictsWith':
            a, b = rel['from'], rel['to']
            neighbours[a].add(b)
            neighbours[b].add(a)
    report = []
    for query, scope in [('05_impact', 'direct'), ('07_neighbours', 'one conflict')]:
        inverse = {c: set() for c in neighbours}
        for c, q in results[query]:
            inverse[c].add(q)
        for c in sorted(inverse):
            targets = {c} if scope == 'direct' else neighbours[c]
            scan = sorted(q for q in Q if direct[q] & targets)
            check(scan == sorted(inverse[c]), f'Retrieval mismatch for {scope} {c}')
            report.append([scope, c, len(Q), len(scan), ' '.join(scan)])
        print(f'{scope:12} {len(inverse)} matched scans, {len(results[query])} pairs')
    output(ROOT / 'results' / 'impact.csv', table(
        ['scope', 'class', 'rows_scanned', 'candidate_count', 'ids'], report), rebuild)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rebuild', action='store_true', help='Rebuild graph, results and viewer')
    parser.add_argument('--query', choices=[p.stem for p in (ROOT / 'queries').glob('*.rq')],
                        help='Print one result table after verification')
    args = parser.parse_args()
    data = load()
    Q = validate(data)
    graph_file = ROOT / 'hqi.ttl'
    expected = build(data)
    if args.rebuild:
        expected.serialize(destination=graph_file, format='turtle')
    graph = Graph().parse(graph_file, format='turtle')
    check(set(graph) == set(expected), 'Graph differs from source tables')
    check((HQ.conflictsWith, RDF.type, OWL.SymmetricProperty) in graph, 'Symmetric conflict')
    print(f'{len(graph)} RDF triples')
    results = run_queries(graph, data, args.rebuild)
    compare(data, Q, results, args.rebuild)
    from viewer import render
    output(ROOT / 'index.html', render(data), args.rebuild)
    if args.query:
        print((ROOT / 'results' / (args.query + '.csv')).read_text(encoding='utf-8'))
    print('PASS')


if __name__ == '__main__':
    main()
