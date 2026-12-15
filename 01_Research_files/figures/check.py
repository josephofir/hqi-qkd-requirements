"""Check the three editable TikZ figures against the distributed study artefacts."""
import csv, re
from pathlib import Path
from collections import Counter
here=Path(__file__).resolve().parent
root=here.parent
def table(s):
    with (root/(s+'.csv')).open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))
def tex(i):
    return (here/f"Fig{i}.tex").read_text(encoding="utf8")
prompts={r['id']:r['prompt'] for r in table('evidence/instrument')}
classes={r['class']:r for r in table('ontology/classes')}
edges=table('ontology/links')
probes={r['class']:r['id'] for r in table('ontology/additional_probes')}
assert set(re.findall(r"\b[QF]\d\d\b",tex(1)))=={'Q02','Q37','Q47','F01'}
for k,cue in [('Q02','readiness'),('Q37','security properties'),('Q47','optical infrastructure'),('F01','pressures for rapid deployment')]:
    assert cue in prompts[k]
assert all('{' + s + '}' in tex(1) for s in ('help','hurt'))
print('Figure 1. All four prompt identifiers and source cues are present.')
counts=Counter((r['class'],r['basis']) for r in edges)
patt=r"\\hqirow\{[0-9.]+\}\{([^}]+)\}\{(\d+)\}\{(\d+)\}\{([^}]*)\}"
plotted=re.findall(patt,tex(2))
expected=[(r['label'],str(counts[k,'explicit']),str(counts[k,'context']),probes.get(k,'')) for k,r in classes.items()]
assert len(plotted)==25 and plotted==expected
assert [r['facet'] for r in classes.values()]==['FR']*5+['QR']*7+['DC']*7+['PR']*6
assert sum(int(e) for _,e,_,_ in plotted)==75
assert sum(int(c) for _,_,c,_ in plotted)==14
assert {k for k in classes if counts[k,'explicit']+counts[k,'context']==0}==set(probes)
print('Figure 2. All 25 classes, 89 links and six probe assignments match.')
trace,=table('ontology/results/08_trace')
nodes=re.findall(r"\\topicnode\{(\d+)\}\{(.+?)\}\{(\w+)\}\{\?(\w+)\}",tex(3))
questions=dict(re.findall(r"\\questionnode\{(\d+)\}\{(Q\d+)\}",tex(3)))
assert len(nodes)==4 and len(questions)==3 and set(trace)=={n[-1] for n in nodes}
pairs={(r['id'],r['class']) for r in edges}
binding={key:value.removeprefix('topic') for key,value in trace.items()}
for y,label,facet,var in nodes:
    cls=binding[var]
    assert (classes[cls]['label'],classes[cls]['facet'])==(label,facet)
    if y in questions:
        assert (questions[y],cls) in pairs and questions[y] in prompts
    else:
        assert var=='rate' and probes[cls]=='N06' and r'\textbf{N06}' in tex(3)
rels={(r['from'],r['relation'],r['to']) for r in table('ontology/relations')}
for a,r,b in [('function','hasQuality','quality'),('rate','conflictsWith','quality'),('design','mitigates','rate')]:
    assert (binding[a],r,binding[b]) in rels and '{'+r+'}' in tex(3)
print('Figure 3. All four bindings, three prompt links and three relations match query 08.')

