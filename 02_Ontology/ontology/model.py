"""Build the HQI graph from archived instrument text and revision annotations."""
from pathlib import Path
import csv
from rdflib import Graph, Literal, Namespace, RDF, RDFS, OWL, XSD

ROOT = Path(__file__).resolve().parent
HQ = Namespace('http://example.org/hqi#')
FACETS = {'FR': 'FunctionalRequirement', 'QR': 'QualityRequirement',
          'DC': 'DesignConstraint', 'PR': 'PerformanceRequirement'}


def read(name):
    with (ROOT / name).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def unique(rows, key):
    result = {row[key]: row for row in rows}
    if len(result) != len(rows) or '' in result:
        raise ValueError(f'Repeated or empty {key}')
    return result


def load():
    return dict(
        items=unique(read('../evidence/instrument.csv'), 'id'),
        classes=unique(read('classes.csv'), 'class'),
        relations=read('relations.csv'), links=read('links.csv'),
        probes=unique(read('additional_probes.csv'), 'class'),
        certificate=unique(read('certificate.csv'), 'class')
    )


def build(data):
    g = Graph(bind_namespaces='none')
    for p, uri in [('hqi', HQ), ('rdf', RDF), ('rdfs', RDFS), ('owl', OWL), ('xsd', XSD)]:
        g.bind(p, uri)

    def declare(term, kind, parent=None):
        g.add((HQ[term], RDF.type, kind))
        if parent:
            g.add((HQ[term], RDFS.subClassOf, HQ[parent]))

    def property_(name, domain, target):
        literal = target == 'string'
        p = HQ[name]
        g.add((p, RDF.type, OWL.DatatypeProperty if literal else OWL.ObjectProperty))
        g.add((p, RDFS.domain, HQ[domain]))
        g.add((p, RDFS.range, XSD.string if literal else HQ[target]))

    def string(subject, key, value):
        if value:
            g.add((HQ[subject], HQ[key], Literal(value)))

    declare('model', OWL.Ontology)
    g.add((HQ.model, OWL.versionInfo, Literal('HQI QKD revision 1')))
    for name in ['Requirement', 'Prompt', 'Mapping', 'RelationRecord',
                 'SoftGoal', 'DomainAssumption']:
        declare(name, OWL.Class)
    for name in ['PrimaryPrompt', 'FollowUp']:
        declare(name, OWL.Class, 'Prompt')
    for short, facet in FACETS.items():
        declare(facet, OWL.Class, 'Requirement')
        g.add((HQ[facet], RDFS.label, Literal(short)))

    for field in ['role', 'stage', 'promptText', 'sourceFacet', 'sourceParagraph',
                  'sourceSection', 'roleSource', 'annexRow']:
        property_(field, 'Prompt', 'string')
    property_('elicits', 'PrimaryPrompt', 'Requirement')
    property_('mapsPrompt', 'Mapping', 'PrimaryPrompt')
    property_('mapsTopic', 'Mapping', 'Requirement')
    for field in ['basis', 'cue', 'interpretation']:
        property_(field, 'Mapping', 'string')
    for field in ['edgeSource', 'edgeTarget']:
        property_(field, 'RelationRecord', 'Requirement')
    for field in ['predicateName', 'provenance', 'reading']:
        property_(field, 'RelationRecord', 'string')
    for field in ['conflictsWith', 'affects', 'supports', 'mitigates', 'requires']:
        property_(field, 'Requirement', 'Requirement')
    property_('hasQuality', 'FunctionalRequirement', 'QualityRequirement')
    declare('conflictsWith', OWL.SymmetricProperty)
    for key, row in data['classes'].items():
        declare(key, OWL.Class, FACETS[row['facet']])
        g.add((HQ[key], RDFS.label, Literal(row['label'])))
        declare('topic' + key, OWL.NamedIndividual)
        declare('topic' + key, HQ[key])
        g.add((HQ['topic' + key], RDFS.label, Literal(row['label'])))

    for key, row in data['items'].items():
        declare(key, OWL.NamedIndividual)
        declare(key, HQ.PrimaryPrompt if row['kind'] == 'primary' else HQ.FollowUp)
        for role in row['roles'].split(', '):
            string(key, 'role', role)
        for key1, key2 in [('stage', 'stage'), ('promptText', 'prompt'),
                           ('sourceFacet', 'facet'), ('sourceParagraph', 'source_paragraph'),
                           ('sourceSection', 'section'), ('roleSource', 'role_source'),
                           ('annexRow', 'annex_row')]:
            string(key, key1, row[key2])

    for row in data['links']:
        q, topic = row['id'], 'topic' + row['class']
        g.add((HQ[q], HQ.elicits, HQ[topic]))
        ref = 'map' + q + '_' + row['class']
        declare(ref, OWL.NamedIndividual)
        declare(ref, HQ.Mapping)
        g.add((HQ[ref], HQ.mapsPrompt, HQ[q]))
        g.add((HQ[ref], HQ.mapsTopic, HQ[topic]))
        for key in ['basis', 'cue', 'interpretation']:
            string(ref, key, row[key])

    for index, row in enumerate(data['relations'], 1):
        a, b = HQ['topic' + row['from']], HQ['topic' + row['to']]
        g.add((a, HQ[row['relation']], b))
        ref = f'edge{index:02}'
        declare(ref, OWL.NamedIndividual)
        declare(ref, HQ.RelationRecord)
        g.add((HQ[ref], HQ.edgeSource, a))
        g.add((HQ[ref], HQ.edgeTarget, b))
        string(ref, 'predicateName', row['relation'])
        string(ref, 'provenance', row['source'])
        string(ref, 'reading', row['interpretation'])
    return g
