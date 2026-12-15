"""Compare topic assignments and response categories under an exact display-label rule."""
import csv
from pathlib import Path
base = Path(__file__).resolve().parent
def rows(f):
    with (base/f).open(encoding="utf-8-sig",newline="") as src:
        return list(csv.DictReader(src))
cls={r['label'].casefold():r['class'] for r in rows('../ontology/classes.csv')}
cat={r['label'].casefold():r['id'] for r in rows('categories.csv') if r['id']!='CAT09'}
assert set(cls)&set(cat)=={'key management'}
label='key management'
topics=[r for r in rows('topic_counts.csv') if r['hqi_id'].startswith('Q')]
assert len(topics)==12 and sum(int(r['responses']) for r in topics)==119
reused={r['hqi_id'] for r in topics}
prompt_links={r['id'] for r in rows('../ontology/links.csv') if r['class']==cls[label]}&reused
coded={r['hqi_id']:int(r[cat[label]]) for r in topics if int(r[cat[label]])}
assert prompt_links=={'Q06'} and coded=={'Q01':11,'Q03':11}
print('Exact shared label:',label,'| prompt links:',sorted(prompt_links),'| coded responses:',coded)

