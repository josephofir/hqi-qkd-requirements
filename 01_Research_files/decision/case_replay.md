# Traceability to MACsec interview responses across nine-question sets

This check asks what an interviewer can infer from question coverage alone. It compares every eligible nine-question set with the [archived MACsec response counts](../macsec/topic_counts.csv). The twelve represented primary identifiers account for 119 of the 166 participant–topic records. The other 47 records belong to follow-ups, whose delivery depends on interview routing. Each response contributes once to its primary prompt regardless of how many meaning units it contains.

## Scope and selection

The global target contains all reachable subclasses under the applicable coding rule. The case target contains only those subclasses reached by the twelve represented primary identifiers. Both targets allow all 47 original primary questions as candidates for selection. The mandatory policy reserves one of the nine places for the MACsec-specific question Q31.

For each target, the analysis counts every nine-question set reaching all target subclasses. It separately counts the subset that also maximises overlap with the twelve represented prompts. These two families correspond to the rows labelled `all` and `highest_overlap` in [the results](case_replay.csv). All counts refer to distinct unordered selections and each range spans every tied selection. Different columns can attain their endpoints on different selections within a family.

A record matches a selection when its registered primary identifier belongs to that selection. Contributor counts measure distinct participant identifiers associated with at least one matched archive record. Category counts cover the eight principal MACsec categories represented among the matched records. Key management counts use CAT03, the source category sharing its label with an HQI subclass. These measures describe recorded associations and leave potential answers to other questions unspecified.

## Combined coding at a fixed budget of nine

| Scope | Mandatory prompt | Selection rule | Tied sets | Matched records of 119 | Contributors of 20 | Principal categories of 8 |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| Global | Open | Complete coverage | 94 | 13–39 | 13–20 | 2–5 |
| Global | Open | Complete coverage, maximum overlap | 6 | 15–39 | 13–20 | 3–5 |
| Global | Q31 | Complete coverage, maximum overlap | 4 | 13–18 | 13–18 | 2–3 |
| Case | Open | Complete coverage | 15,714,820 | 13–112 | 13–20 | 2–8 |
| Case | Open | Complete coverage, maximum overlap | 44 | 61–112 | 20 | 7–8 |
| Case | Q31 | Complete coverage, maximum overlap | 54 | 44–99 | 20 | 7–8 |

The 94 global covers reach all 19 classes yet match zero responses about key management. The 22 responses carrying that category occur under Q01 and Q03 in the archive. Among the 44 case-specific maximum-overlap sets, twelve match all 22 records and six match zero. Requiring Q31 leaves nine of the 54 corresponding sets matching every key management record. The individual choice of prompts therefore matters even among sets sharing both optimisation scores.

Both the case target and the overlap criterion use identifiers from this same archive. Differences across scopes reflect different objectives, historical routing and unequal frequencies of recorded responses. The ranges describe finite sets of alternatives conditional on the observed archive. A prospective comparison requires independent assessment of the resulting requirements and the effort spent eliciting them.

## Computation and checks

The algorithm enumerates every eligible subset of the twelve historically represented identifiers. For the other 35 questions, a dynamic programme counts completions by size and covered topic union. A completion contributes its multiplicity whenever that union contains every remaining target. Binomial totals verify the number of candidate sets before applying coverage constraints. An independent branch search verifies every global minimum cover under each rule. Direct enumeration verifies the case-specific maximum-overlap selections using only represented prompts and the mandatory item where applicable.

Run the following command inside the decision directory using Python 3.10 or later.

```sh
python case_replay.py
```

The offline check reproduces selections, ties, matched response counts and key management counts from the released aggregates. Verifying the ranges for contributors and principal categories requires authorised access to the pinned response coding file. The source run combines contributor identifiers and category labels across the selected prompts in memory and reports only aggregate ranges. The [source description](../macsec/README.md) gives the exact repository revision and file location. The optional source-level command verifies the input digest and checks every output column.

```sh
python case_replay.py --records /path/to/response_level_coding_clean.csv
```

The optional `--export` argument writes the calculated table to a specified CSV file. The released result limits the displayed information to aggregate ranges and counts.

## Swapping two questions while holding coverage constant

Run `python paired.py` from this directory to enumerate the 220 ways of choosing nine identifiers from the twelve registered primary questions. The comparison fixes the combined target at the eleven subclasses those twelve questions reach. Forty-four selections attain full coverage while retaining nine registered identifiers, the maximum possible at this budget. Holding Q02, Q04, Q05, Q06, Q08, Q38 and Q45 fixed makes the difference particularly clear.

| Additional pair | Matched primary records out of 119 | Matched responses about key management out of 22 |
|---|---:|---:|
| Q01 and Q03 | 112 | 22 |
| Q11 and Q16 | 81 | 0 |

These counts relate existing records to registered identifiers and describe the consequences of a selection rule. Predicting the responses to a newly administered guide would require a separate study. The script also verifies the three choices in the [consultation table](consultation.csv) against the original nineteen-subclass target.
