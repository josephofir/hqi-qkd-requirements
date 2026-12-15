# Retrospective comparison with the QKD–MACsec study

The analysis addresses three questions about guide correspondence, category co-occurrence and software behaviour. Each calculation uses an existing source and preserves its original unit of analysis. The additional comparisons and sensitivity checks form part of this journal revision.

## Evidence and provenance

The related article reports the application study under the title [Resilient QKD Integration with MACsec in Critical Telecommunications Infrastructure](https://www.sciencedirect.com/science/article/pii/S2590005626009161). The calculations use the [associated research archive](https://github.com/josephofir/resilient-qkd-macsec/tree/60b8fe984d72c3f56f2f579f42dda9110cd239af) at the fixed revision `60b8fe984d72c3f56f2f579f42dda9110cd239af`. The repository citation file identifies the research data package as version 2026-08-09.

| Source within the pinned repository | Role in this analysis |
| --- | --- |
| Research Data Package/data/questionnaire_topics_represented.csv | Canonical labels of all 15 represented topics |
| Research Data Package/data/response_level_coding_clean.csv | Participant–topic category sets and links to source meaning units |
| Research Data Package/data/category_mapping_clean.csv | Category identifiers, meaning-unit totals and participant counts |
| Research Data Package/data/manuscript_claim_traceability.csv | Claims C01–C02 on coverage, C05–C06 on operational concerns, C07 on accountable governance, C09–C12 on software and scope |
| Research Data Package/documentation/PACKAGE_SCOPE_NOTE.md | Boundaries of the available canonical guide and profile information |
| supplementary_material.pdf | Overlap of review scope on pages 1–3 and proposed state transitions in Table 4, with diagnostics in Table 6 |
| mka_protocol.py | Baseline and extended constructors, record serialisation and local parsing |
| experiment_runner.py | Source of the two-peer configuration, used for identifying the record layout only |

The original HQI guide appears in [the accompanying instrument file](../evidence/instrument.csv), with stable identifiers for each prompt. The two reports share authors, the search date, database limits, review totals and the distribution of quality grades. We therefore count the literature evidence once and treat the MACsec register as a related application of the questionnaire. The main comparison counts identifiers and category assignments in the separate MACsec archive. Additional checks examine canonical labels, source alignment, documentary claims and encoded record lengths.

## Reproduction

The standard checks use Python 3.12 and the associated standard library modules. Run the command from this directory while preserving the adjacent evidence directory.

```sh
python3 replay.py
```

This mode checks the supplied aggregate tables, recomputes lexical ranks and reconstructs expected byte lengths analytically. The optional second command rebuilds the numerical tables and executes the original serialiser from an authorised local checkout. Replace the example path with the directory containing the pinned source files.

```sh
python3 replay.py --repository /path/to/resilient-qkd-macsec --output ../../regenerated
```

The script verifies SHA-256 digests for all four computation inputs before executing the original serialiser. A byte-preserving checkout retains the original line endings and therefore preserves those digests. Both modes check their calculated outputs against the accompanying reference tables. The source mode reads three CSV files and one Python module, retaining only aggregate outputs. The script reads verified serialiser bytes in an isolated temporary directory during source replay. Seven tables support numerical replay, while the eighth records two paraphrased claims for documentary comparison.

### Scope of disclosure

The [topic table](topic_counts.csv) provides identifiers, response denominators and key management counts for the selection analysis. The [group table](group_counts.csv) consolidates security and performance counts into the targeted follow-up and all other topics. The [category table](categories.csv) reports coded units and contributor counts across the entire study. Participant records, quotations and topic-level coding profiles remain outside the distributed materials. The source-level check additionally confirms the security infrastructure code for all twenty responses to Q06.

## Source version sensitivity

The [source comparison](source_alignment.md) reports a discrepancy between the archived transcript and its manifest. The principal calculations use the coding register and its original identifiers throughout. We repeated the application comparison for 150 records that match complete respondent turns in the stored document. The [grouped results](source_alignment.csv) include both populations and retain the distinction between primary and follow-up topics.

## Guide correspondence

The source identifies 12 principal topics and three follow-ups in the analysed corpus. Principal prompts retain their numeric identifiers across both sets of study materials. The structural crosswalk uses guide placement to match F02A, F05A and F38A to F01, F02 and F03 respectively. These canonical labels describe topic placement, while the wording of individual interviewer turns varies. For example, F38A has 17 records while Q38 has a single record.

The lexical check compares each canonical topic with all 51 HQI prompt positions. It uses the canonical text field alone, including any embedded descriptive prefixes. The script case-folds the text and collects unique matches to `[a-z0-9]+` into sets. Each score divides the size of the intersection by the size of the union. Ranking uses exact fractions and retains every tied maximum before comparing results with positional identifiers. The sensitivity analysis repeats this calculation using text preceding the first question mark.

All 15 full labels yield a unique maximum consistent with the structural crosswalk. Scores range from 20/23 to unity, with ten identical token sets. The shorter wording gives 14 unique maxima and one tie between F03 and F04 for F38A. These results establish lexical correspondence for canonical labels derived from related guides. The comparison concerns label alignment, with actual interviewer phrasing and elicitation effectiveness requiring separate evaluation. The MACsec-specific Q31 remains outside the 15 canonical labels represented in this corpus.

## Co-coding and interpretation

The source contains 166 unique participant–topic pairs across 20 participant identifiers and 461 distinct meaning-unit identifiers. The eight principal categories contain 450 units, with 11 additional units retaining the source designation CAT09. Each response contributes at most once to the count for any given category. The denominator therefore counts responses, while multiple categories may describe the same response. The optional source run independently checks participant coverage against each category summary.

The analysis selects security infrastructure (CAT01) and performance and latency (CAT04) because F38A explicitly asks about their trade-off. The pair occurs jointly in five of 17 responses under F38A and zero of 149 responses elsewhere. Among the 17 responses to F38A, six contain CAT01 and sixteen contain CAT04. These margins force the joint count into the interval from five to six. The observed count reaches the minimum, so the margins alone already require all five joint records. Repeated participants, role-dependent topic coverage and explicit prompting constrain interpretation to descriptive co-coding. Establishing a directional effect would require measurements under independently varied operating conditions.

## Software comparison

The source check calls the archived baseline and extended record constructors directly and measures their serialised byte lengths. The archived configuration uses two peer identifiers, and the length check covers one through eight peer identifiers. Each comparison concerns the encoded record produced by the corresponding software constructor. The calculation is independent of key supply, scheduling and elapsed time.

The baseline length combines a four-byte record header with three separately padded parameter sets. Each set adds two header bytes before rounding its length upward to the next multiple of four. For two peers, the resulting record contains 4 + 20 + 28 + 24 = 76 bytes. The optional metadata adds 24 payload bytes, two header bytes and two padding bytes. The resulting record occupies 104 bytes, with a constant 28-byte increment across all eight tested configurations.

The scope of this test is the record length produced by the archived software. Operational resilience, standards conformance and hardware performance each require separate empirical evaluation.

## Output dictionary

| File | Content |
| --- | --- |
| topic_tokens.csv | Canonical topic token sets for full and shortened wording |
| crosswalk.csv | Structural identifier, lexical maxima, two highest scores, score gap and correspondence flag |
| categories.csv | Source label, retained units and distinct participant identifiers by category |
| topic_counts.csv | Topic and HQI identifiers, response totals and counts of key management responses (CAT03) |
| group_counts.csv | Response totals, security and performance frequencies and joint counts for two groups |
| co_coding.csv | Joint, exclusive and residual counts plus mathematically possible intersections |
| sizes.csv | Computed record lengths, constant byte difference and configuration provenance |
| readiness.csv | Paraphrased summaries of claims C05 and C07 for the readiness analysis |
