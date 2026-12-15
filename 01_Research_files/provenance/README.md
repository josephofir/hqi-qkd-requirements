# Which HQI version supports this article?

The historical comparison uses the restricted HQI development record at Git commit `f40fda6575911e073158797684c07fbf2e9fca78`. The six development tables are identified by path and digest in [inputs.csv](inputs.csv). The article repository contains the instrument used for this analysis, its annotations and the derived comparisons. The underlying restricted development history remains separate from the research files distributed here.

## Checking continuity

| Item | Development record at f40fda6 | This article and Supplement S1 |
|---|---|---|
| Extraction records | `data/historical_inventory_identity_audit.csv` | The 48 original identifiers, both title fields, scoring years and grades agree with [records.csv](../evidence/records.csv). |
| Source identification | Historical classifications of bibliographic identity | [Source identity by record](source_identity.csv) lists those classifications independently of the title locators. |
| Question wording | `data/questionnaire_v2.csv` field `original_text` | [Wording comparison](wording.csv) distinguishes 20 exact copies and 27 copies with an exact stakeholder suffix. |
| Questionnaire versions | All 47 corresponding `revised_text` entries differ after normalisation. | [Original instrument](../evidence/instrument.csv) retains the 47 historical primary questions and four follow-up occurrences. |
| Requirement vocabulary | `data/concerns.csv` and `data/traceability.csv` define 24 concerns and 143 pairs. | The [class inventory](../ontology/classes.csv) defines 25 subclasses and [links.csv](../ontology/links.csv) defines 89 question–subclass pairs. |
| Extra questions | Eleven optional prompts in `data/optional_probes_v21.csv` | The six [proposed questions](../ontology/additional_probes.csv) address gaps in the historical instrument. |
| Interface assessment | Twelve obligation identifiers and manual alignment ratings in `data/standards_crosswalk.csv` | The [clause comparison](../clauses/README.md) checks textual indicators in the original instrument using a separate rule. |
| Software tests | The development implementation reports five families of software tests. | The included verification suite evaluates only the graphs, mappings and results supplied here. |

Source identification describes an archived judgement about a record's identity. It provides a separate measure from title agreement between the two historical registers. The archived audit identifies 34 sources, records one metadata candidate and leaves thirteen identities unresolved. Eighteen of the 26 highest-scored records have an identified source, with one candidate and seven unresolved entries. These historical classifications support interpretation of the review and leave field prevalence outside the scope of this analysis.

## A worked trace from the development register

At position 9 the historical registers agree on the title and recorded publication year. [Candidate E09](../evidence/prompt_history.csv) matches the working prompt at cell B5 on sheet 2 after normalisation. The corresponding final question Q07 asks about planning and resilience when implementing key management. Its three explicit assignments concern key management, resilience and key management system design. The trace connects design records while keeping question authorship distinct from the recorded publication.

## Two levels of reproduction

Run `python provenance/compare.py` from the root directory to verify the distributed comparison, grade totals and Q07 trace. This mode checks the reported results for consistency using only the accompanying files.

With authorised access, run `python provenance/compare.py --repository /path/to/HQI` against the pinned development checkout. The program reads only the six files named in [inputs.csv](inputs.csv). It converts CRLF line endings to LF before checking the recorded file digests. All comparisons of the historical text then use exact field values, preserving punctuation and case. To compare the alternate wording, the program case-folds each string, applies Unicode NFKD decomposition and retains alphanumeric characters.

The application study has a [different repository and matching rule](../macsec/source_alignment.md). The comparison uses the application register to assess correspondence between question identifiers and recorded topics.
