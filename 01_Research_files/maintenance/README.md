# Comparing the working guide with the final questionnaire

The developmental register pairs 47 working questions in Annex 1 with their final wording in Appendix D. The [prompt history](../evidence/prompt_history.csv) supplies the earlier text in the `annex_prompt` column. Each `primary_id` and `annex_row` pair links that text to its [final question](../evidence/instrument.csv). The analysis holds roles, stages and the four follow-up positions constant throughout.

The [ontology annotations](../ontology/links.csv) assign each of 89 question–subclass pairs a phrase from the final question. We ask whether the corresponding earlier question already contains that phrase. The direction of comparison matters because the annotations describe the final instrument. A difference identifies a candidate for human review and leaves the semantic interpretation open.

## Reproducing the comparison

Run `python check.py` in this directory to reproduce the [comparison table](comparison.csv) and the joint coverage bound. The script checks positions, compares full prompts, applies the change detector in [changes.py](../ontology/changes.py) and independently tests each cue against the earlier text.

| Comparison | Matching cases | Cases for review |
|---|---:|---:|
| Complete question, literal equality | 1 of 47 | 46 questions |
| Complete question, normalised equality | 2 of 47 | 45 questions |
| Final cue as a case-sensitive substring | 71 of 89 | 18 links across 16 questions |
| All final cue tokens as complete words | 72 of 89 | 17 links across 14 questions |

Full-question normalisation applies Unicode case folding, NFKD decomposition and retention of alphanumeric characters. The `same_prompt_normalised` field records this result once per link for the corresponding question. Question counts use distinct primary identifiers to avoid counting questions with several annotations more than once.

The `exact` field measures literal substring occurrence at the earlier position. The `all_tokens` field tests containment of every distinct case-folded token matching `[a-z0-9]+`, allowing intervening words and changes in order. In each field, one indicates a match and zero indicates a difference.

The two cue rules differ for three links in this comparison. Whole-token matching accommodates capitalisation in Q09 and an intervening word in Q15. Conversely, the literal search finds “cloud infrastructure” within the plural “cloud infrastructures” in Q38. The token rule distinguishes those word endings and flags this link for inspection. In Q44 both rules identify throughput and latency as explicit examples introduced in the final question.

The counts measure the review set under each rule for these two versions. Assessing the actual labour involved would require independent judgements about each difference and recorded review times.

## Protecting two sets of questions

The final check combines the two independently motivated constraints from the manuscript. Requiring Q01, Q02, Q03, Q37 and Q47 preserves two routes to archived evidence and three distinct readiness tasks. Every full cover can then lose Q01, Q03 and Q37 simultaneously while preserving reach. Under combined coding, Q15 is compulsory and supplies the architecture topic of the first two questions. Under explicit coding, those two have empty topic sets, and Q02 supplies the security topic of Q37 under either rule.

The resulting cover needs at least nine prompts by the certificate verified in [structure.py](../decision/structure.py). Restoring three protected prompts gives a lower bound of twelve under either rule. The stored exact covers contain Q02 and Q47, so adding the other three prompts attains twelve. These are counts of primary questions and exclude the time needed to gather evidence.
