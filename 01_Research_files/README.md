# HQI for quantum key distribution integration

This repository contains the research materials for *Holistic Quantum Integration (HQI): Ontology-Based Requirements Elicitation for Quantum Key Distribution Networks*. The [printable guide](HQI_Guide.pdf) includes the instrument, proposed questions and worked checks. The [source file](HQI_Guide.tex) typesets the guide using pdfLaTeX.

The [offline index](index.html) connects each part of the article to the relevant companion files. Extract the complete archive before opening the index in a local web browser. The interactive pages run locally and retain the supplied files unchanged.

## Select questions for a consultation

After extraction, open the [consultation guide](decision/guide.html) locally and choose which questions and roles to retain. The selector displays the shortest guide for each of 32 combinations, compares its size with a deterministic greedy baseline and offers printing and CSV export. The [recorded selections](decision/plans.csv) and [method](decision/role_coverage.md) provide the same comparison in tabular form.

For example, combined coding requires nine questions to cover the nineteen reachable subclasses. Requiring the three readiness questions and both questions that elicited key management concerns raises the minimum to twelve. Also requiring all ten stakeholder roles raises the minimum to sixteen questions. These counts measure questionnaire coverage under stated assumptions, independently of actual consultation times or negotiated outcomes.

## Evaluation of the HQI framework

The literature synthesis identifies requirements and trade-offs for integrating quantum key distribution into classical infrastructure. The evaluation follows these concerns through the questionnaire, its ontology and an application involving MACsec.

| Evidence | Source | Interpretation |
|---|---|---|
| Expert review during development | [Four reported concerns](evidence/feedback.csv) and [paired design ratings](evidence/coverage.csv) | Section 6.1 relates interview summaries to coverage and [wording changes](evidence/wording.csv). |
| Structural analysis | [Question mappings](ontology/links.csv) and [role coverage](decision/role_coverage.md) | Sections 6.2–6.4 examine retrieval, coverage and feasible question selections. |
| Application analysis | [Readiness records](macsec/readiness.csv) and [source comparison](macsec/source_alignment.md) | Sections 6.5–6.6 trace selected prompts to a related application archive. |

For an example, follow the resilience concern through Q07 and Q19 in the [instrument](evidence/instrument.csv). The application register records network separation under Q02 in claim C05. The common concern connects the two analyses at the level of requirements. Participant identities and individual consultation records remain outside this comparison.

## MCDA and WinWin in the MACsec interviews

The [decision comparison](decision/macsec_choice.html) implements the response criterion in Table 6 and the original question mappings. The [methods](decision/macsec_choice.md) explain how 48 integer programmes yield 144 comparisons across three measures of historical evidence. With Q31 mandatory, eleven questions suffice to retain full subclass coverage and both prompts that elicited the 22 responses about key management. The [breadth comparison](decision/index.html) explores a separate criterion based on the twelve primary questions used in the interviews.

## Traceability to MACsec interview responses across nine-question sets

Section 6.6 distinguishes two targets. The first comprises all 19 subclasses reachable under combined coding. The second comprises the eleven subclasses associated with registered MACsec questions. The [response comparison](decision/case_replay.md) links each selection to archived records by question identifier. These matches measure correspondence with the archive. The [role analysis](decision/role_coverage.md) measures eligibility under questionnaire assignments, with actual participation requiring separate observation.

The [mapping sensitivity analysis](decision/annotation_effects.md) evaluates individual link changes exhaustively. The [record size check](decision/size_check.py) uses an adjustable acceptance boundary. These calculations test analytical assumptions and software behaviour. The proposed questions in the guide are design recommendations.

## Reproduction resources

| Research task | Start here | Evidence to inspect |
|---|---|---|
| Locate the question about key management resilience | [Working and final versions](evidence/prompt_history.csv) | Follow E09 through sheet 2, cell B5, to Q07 in the [instrument](evidence/instrument.csv). |
| Examine what the question covers | [Recorded assignments](ontology/links.csv) | Q07 covers key management, resilience and key management system design. |
| Determine whose input a shorter guide retains | [Role analysis](decision/role_coverage.md) | Inspect the maximum number of roles at each budget from nine to thirteen questions and the [effect of changing one link](decision/annotation_effects.md). |
| Review the separate application analysis | [Source comparison](macsec/source_alignment.md) | Compare the complete register with records matching the archived respondent turns. |
| Check the historical evidence | [Source register](evidence/records.csv) and [identity audit](provenance/source_identity.csv) | A record name and a verified publication identity carry different evidential weight. |

## Scope of this repository

The files in this repository correspond to Supplement S1 of the article. The [wording analysis](maintenance/README.md) compares working prompts with the submitted instrument, finding 45 differences after normalisation. The [version comparison](provenance/README.md) separately compares the submitted instrument with a later development version that revised all 47 primary questions. This distribution includes the question texts, analytical code, derived tables and verification procedures. The release provides materials for aggregate analysis, while individual research records remain restricted.

Download the complete repository and open the local index.html to use the interactive pages. Run the first command on a clean copy before rebuilding figures or generating reports. It checks each of the 126 other files against the release manifest. The remaining commands check the results from the recorded inputs and aggregate data.

## Reproducing the results

The basic check uses Python 3.12 and its standard library for the aggregate analyses. The full suite also executes the graph queries, validation shapes and independent integer programming checks. The following commands run from the extracted directory in an activated virtual environment. Place the environment outside the extracted folder because the manifest check also reports additional files.

```sh
python check_files.py
python verify.py
python -m pip install -r requirements.txt
python verify.py --full
```

The basic checks reproduce all 32 guide selections using the original question assignments. The full suite independently verifies each minimum with an integer programming solver and compares the offline data with the instrument. The initial installation of third-party packages requires access to a Python package source. The full test run uses local files once those dependencies are available. The supplied checks compare recomputed outputs with the included tables and graph constraints. Rebuilding aggregates from the separate MACsec archive requires an authorised local copy of the cited version. The [source verification instructions](macsec/README.md) describe the expected file digests and execution modes.

| Directory | Contents and supporting information |
|---|---|
| [provenance](provenance/README.md) | Historical fields, source identity, versions, exact input digests and controlled comparisons |
| [evidence](evidence/index.html) | Search provenance, candidate history, source inventories, role routing, question text and aggregate checks |
| [ontology](ontology/index.html) | OWL graph, role and topic browser, competency queries, validation shapes and change reports |
| [macsec](macsec/README.md) | Later-study labels, response-level aggregate counts, software record sizes and replication instructions |
| [decision](decision/index.html) | Exact feasible selections, weight thresholds, scope comparison and WinWin conditions |
| [maintenance](maintenance/README.md) | Comparison of the working guide and final questionnaire, with the combined constraint proof |
| [clauses](clauses/README.md) | Twelve selected ETSI topics, proposed follow-ups, evidence requests and indicator checks |
| [figures](figures/README.md) | Editable TikZ diagrams, production PDFs and their data checks |

The full evaluation combines twenty-six executable checks and preserves distinct levels of evidence. Running `python macsec/key_management.py` separately isolates the comparison of the one category label shared by both coding systems. The [two claim summaries](macsec/readiness.csv) identify the documentary basis of the readiness example and preserve the distinction between different respondents. The topic comparison concerns reanalysis of prior materials with shared investigators, so it provides a test of traceability within this research programme.

## Reading the data responsibly

The [wording index](evidence/quotation_index.md) traces the excerpts in Section 6.1 to the development report, the working and final questionnaires and the proposed compliance question.

The original prompts retain their wording and their archived positions for traceability. The instrument, class mappings and six proposed extensions have separate provenance and support different analyses. The historical selection records are working labels and require separate bibliographic verification before reuse as citations. The [figure instructions](figures/README.md) explain how to verify the data and regenerate the three diagrams. The [application comparison](decision/case_replay.md) explains the difference between covering topics and matching the observed response records.

OpenAI Codex (GPT-6) assisted with record comparison, diagram code, initial question annotations and computational analysis. The supplied inputs and deterministic checks allow inspection of the consequences of those choices. Agreement between different implementations tests the calculations under the same inputs, while substantive interpretation requires domain judgement. The comparison uses aggregates derived from the cited MACsec archive at a fixed revision. The contributor and category ranges for tied guides require authorised access to the corresponding coding records. The comparison concerns recorded topic assignments and leaves participant outcomes outside its scope.

## Evidence and access

The 48 records in the historical inventory describe the development of the questionnaire. The [archived identification audit](provenance/source_identity.csv) identifies 34 sources and distinguishes one candidate from thirteen unresolved records. These entries document working labels and require bibliographic verification before citation as primary literature.

The related [MACsec study](https://www.sciencedirect.com/science/article/pii/S2590005626009161) supplies a separate retrospective comparison based on previously coded records. The [software check](macsec/README.md) measures encoded lengths using the two archived record constructors. The [decision analysis](decision/README.md) calculates exact constraints and provides a basis for discussion with stakeholders. Its outcomes concern the question sets and their recorded links, independently of any field decision.

Authorisation for reuse of the original source materials rests with the respective rights holders. This distribution provides aggregate tables and keeps individual source records under their existing access conditions. The release manifest covers the distributed files and excludes itself from the checksums.
