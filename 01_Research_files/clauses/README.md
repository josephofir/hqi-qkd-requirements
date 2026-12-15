# Tracing interview prompts to selected key delivery requirements

This exercise asks what additional information an integration team would need when applying an established interface specification. It compares the archived HQI wording with twelve selected topics in [ETSI GS QKD 014 V1.1.1, February 2019](https://www.etsi.org/deliver/etsi_gs/QKD/001_099/014/01.01.01_60/gs_qkd014v010101p.pdf). The specification concerns communication between a Secure Application Entity (SAE) and a Key Management Entity (KME). The table uses *application* and *key manager* as short names for these entities.

## Interpreting the assessment

[The crosswalk](topics.csv) records the clause and printed page for each selected topic. The first eight groups concern deployment boundaries, identity, key delivery, eligibility, transport, certificates and supply. Three groups examine technical details of message encoding, request routing and extension processing. The last group examines the application’s decision to proceed after verifying its peer. This purposive set illustrates differences between architectural concerns and protocol conditions within one specification. Several groups rely on the same clause, and the unit of analysis is a selected topic.

Each row separates three judgements that have different implications for a requirements review.

1. **Clause interpretation.** A concise paraphrase identifies the behaviour or condition to investigate against the cited source. For EO12 the scope is the application’s obligation to verify the key manager before using the interface. Clause 5.1 also describes rejection at the manager, but its rejection sentence refers to the KME identifier after discussing the SAE identifier. The present exercise confines that check to the application side, preserving the distinction between peer validation and rejection behaviour.
2. **Interview route.** The proposed route selects an existing prompt whose subject could introduce a more specific question. Nine topics use eight different primary prompts, with Q37 serving two distinct purposes. The remaining three topics go directly to specification review, where a reviewer would inspect the encoding, routing and extension rules. Alternative routes are possible because local responsibilities and the order of discussion vary between projects.
3. **Textual signal.** The indicator field lists selected technical names, phrases or response codes associated with each topic. These terms were chosen during the revision and remain visible for alternative analyses. The resulting counts measure literal vocabulary overlap and are sensitive to those choices. Assessing whether a question addresses a particular obligation requires separate interpretation of its scope.

The labels *explicit* and *context* refer solely to the original question-to-class links in [the ontology mapping](../ontology/links.csv). For example, Q39 explicitly concerns trusted-node placement, while the proposed follow-up asks whether the communicating pair occupies the same security boundary. An analyst can use the class to open a discussion even when the site arrangement still requires documentary evidence.

The twelve proposed questions are new review aids associated with the selected specification. The archived guide, the six additional ontology probes and all reported selection budgets remain unchanged. The evidence column identifies possible records to request in future project reviews. Demonstrating conformance requires assessment of actual implementations against every applicable normative condition.

## Reproducing and challenging the comparison

Run these commands inside this directory using Python 3.9 or later with its standard library. The programme reads the surrounding supplement locally and displays the results on standard output.

```sh
python check.py
python check.py --inspect EO06
python check.py --inspect EO03
```

The script checks all twelve group identifiers and resolves each chosen question, class and verbatim cue. It scans the complete text of [47 primary prompts and four follow-up occurrences](../evidence/instrument.csv) and repeats the comparison after removing balanced parenthetical passages. This second pass removes any enclosed material, including examples and qualifications. A separate pass searches [the six proposed ontology probes](../ontology/additional_probes.csv) with the same dictionaries. The programme case-folds strings and splits them into runs of ASCII letters and digits. An indicator matches a contiguous sequence of complete tokens in the original order. The vertical bar between indicators denotes alternatives, and each group counts once per text set.

| Text set | Group with a match | Prompt and indicator | Interpretation |
|---|---|---|---|
| Original 51 prompt occurrences | EO06 | Q01, TLS | Example of an application channel |
| Same 51 occurrences with parenthetical passages removed | None | — | Sensitivity to example wording |
| Six proposed ontology probes | EO03 | N05, key identifiers | Integrity of identifier metadata |

Q01 uses TLS to illustrate a possible motivation for adopting quantum key distribution. Clause 5.1 instead specifies the transport and minimum protocol version for the application’s connection to the key manager. N05 asks about integrity checks for key identifiers, whereas the peer retrieval procedure associates those identifiers with matching keys. Both matches illustrate why an analyst should inspect what a question asks before treating it as evidence of coverage.

To assess alternative interpretations, copy the table, edit the indicators or selected routes, and run the following command. The alternative table retains structural checks and reports its own counts independently of the original expected matches.

```sh
python check.py --topics revised_topics.csv
```

The checks establish consistency with the released guide and reproducibility of the stated lexical comparison. Readers can independently examine the interpretation of each group using the cited pages and tables.
