"""Check the released graph, five isolated mutations and selected OWL RL entailments."""
import sys
sys.dont_write_bytecode = True
from rdflib import Graph, Literal, RDF, SH
from pyshacl import validate
from owlrl import DeductiveClosure, OWLRL_Semantics
from model import HQ, ROOT

original = Graph().parse(ROOT / 'hqi.ttl', format='turtle')
shapes = Graph().parse(ROOT / 'shapes.ttl', format='turtle')


def expect(title, graph, focus=None):
    ok, report, text = validate(graph, shacl_graph=shapes, inference='none')
    if (focus is None) != ok or (focus is not None and focus not in set(report.objects(None, SH.focusNode))):
        raise ValueError(f'Unexpected shape result for {title}: {text}')
    print(f"{title:<32} {'conforms' if ok else 'flagged at ' + str(focus).split('#')[-1]}")


def mutated():
    return original + Graph()


expect('Distributed graph', original)
g = mutated()
g.remove((HQ.Q31, HQ.elicits, HQ.topicSecurity))
expect('Missing Q31 edge', g, HQ.Q31)
g = mutated()
g.add((HQ.F03, HQ.elicits, HQ.topicSecurity))
expect('Follow-up in primary scope', g, HQ.F03)
g = mutated()
g.set((HQ.mapQ10_KeyManagement, HQ.cue, Literal('MUTATION_CONTROL')))
expect('Altered source cue', g, HQ.mapQ10_KeyManagement)
g = mutated()
g.add((HQ.topicSecurity, HQ.conflictsWith, HQ.topicSecurity))
expect('Self-conflict', g, HQ.topicSecurity)
g = mutated()
g.remove((HQ.Q37, HQ.role, None))
expect('Missing role metadata', g, HQ.Q37)

g = mutated()
before = set(original.subject_objects(HQ.conflictsWith))
DeductiveClosure(OWLRL_Semantics).expand(g)
after = set(g.subject_objects(HQ.conflictsWith))
if len(before) != 2 or len(after) != 4 or after != before | {(b, a) for a, b in before}:
    raise ValueError('Conflict closure')
topics = {t for t in original.subjects(RDF.type, None)
          if str(t).startswith(str(HQ) + 'topic')}
if len(topics) != 25 or set(g.subjects(RDF.type, HQ.Requirement)) != topics:
    raise ValueError('Requirement membership')
print('OWL RL                          2 reverse conflicts, 25 requirement topics')
print('PASS')
