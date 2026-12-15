"""List candidate reviews for topic changes or edits to an instrument copy."""
import argparse
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def records(path):
    with path.open(encoding='utf-8-sig', newline='') as table:
        yield from csv.DictReader(table)


def prompts(path):
    fields = {'id', 'prompt', 'kind', 'section', 'facet', 'roles', 'stage', 'role_source'}
    rows = {}
    for row in records(path):
        if not fields <= row.keys() or not row['id'] or not row['prompt'] or row['id'] in rows:
            raise ValueError('Check headers, unique prompt identifiers and prompt text')
        rows[row['id']] = {k: row[k] for k in fields}
    if not rows:
        raise ValueError('Expected prompt records')
    return rows


def impact(original, revised, topics, expand, explicit):
    links = list(records(ROOT / 'links.csv'))
    accepted = [r for r in links if not explicit or r['basis'] == 'explicit']
    graph = list(records(ROOT / 'relations.csv'))
    selected = set(topics)
    if expand:
        for edge in graph:
            ends = {edge['from'], edge['to']}
            if edge['relation'] == 'conflictsWith' and ends & set(topics):
                selected |= ends
    edits = {}
    for q in sorted(original.keys() | revised.keys()):
        if q not in original:
            edits[q] = ['added']
        elif q not in revised:
            edits[q] = ['removed']
        elif original[q] != revised[q]:
            edits[q] = sorted(k for k in original[q] if original[q][k] != revised[q][k])
    candidates = {r['id'] for r in accepted if r['class'] in selected} | set(edits)
    retained = {r['class'] for r in accepted if r['id'] not in edits}
    changed = {r['class'] for r in accepted if r['id'] in edits}
    cues = [f"{r['id']} {r['class']}" for r in links
            if r['id'] in revised and r['cue'] not in revised[r['id']]['prompt']]
    return {
        'requested_topics': sorted(set(topics)),
        'expanded_topics': sorted(selected),
        'basis': 'explicit' if explicit else 'combined',
        'candidate_ids': sorted(candidates),
        'edited_ids_and_fields': edits,
        'existing_topics_of_edited_ids': sorted(changed),
        'topics_relying_entirely_on_edited_ids': sorted(changed - retained),
        'source_cues_requiring_revision': sorted(cues)
    }


def main():
    classes = sorted(r['class'] for r in records(ROOT / 'classes.csv'))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--topic', choices=classes, action='append', default=[])
    parser.add_argument('--expand', action='store_true', help='Add one conflict step')
    parser.add_argument('--explicit', action='store_true', help='Filter topic links to explicit cues')
    parser.add_argument('--compare', type=Path, help='Edited copy of the instrument CSV')
    args = parser.parse_args()
    if not (args.compare or args.topic):
        parser.error('Choose a topic or an edited instrument copy')
    original = prompts(ROOT.parent / 'evidence' / 'instrument.csv')
    revised = prompts(args.compare) if args.compare else original
    print(json.dumps(impact(original, revised, args.topic, args.expand, args.explicit), indent=2))


if __name__ == '__main__':
    main()
