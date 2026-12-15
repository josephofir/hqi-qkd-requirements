# Which questions belong in a consultation?

## The response criterion in Section 6.4

The [MACsec decision comparison](macsec_choice.html) reproduces the analysis of key management responses in Table 6. The [methods and worked examples](macsec_choice.md), [numerical results](macsec_choice.csv) and [reproduction script](macsec_choice.py) specify the three evidence measures and both mandatory question policies. The five examples in the manuscript use the combined mapping with Q31 mandatory.

## Alternative criterion for the breadth of prior question use

The following supplementary analysis counts previously used questions independently of their response categories. Its options A to C belong to the separate breadth comparison in consultation.csv. The weights in this comparison concern the retention of twelve primary questions, while the article evaluates the responses associated with two particular questions.

The comparison asks whether preserving topic breadth also preserves the prompts represented in the later MACsec study. [The interactive worksheet](index.html) reads the computed alternatives embedded in the distributed page and works after extraction. The worksheet displays the exact feasible options under specified coverage and budget constraints. Its numerical choices describe analysis settings and remain independent of stakeholder preferences.

## Role eligibility and coding sensitivity

The [role analysis](role_coverage.md) tests how a coverage rule affects eligibility to contribute evidence. The [annotation analysis](annotation_effects.md) tests a different interpretation of Q01 and every single change to the fixed target mappings. The [source comparison](../macsec/source_alignment.md) examines how matching complete respondent turns affects the application example.

## WinWin conditions and feasible choices

The table describes constraints on question selection derived from the recorded mapping. Each row in the linked table identifies a computed set of questions. A negotiated agreement would require a separate record of decisions by participating stakeholders.

| WinWin element | Analytical entry |
|---|---|
| Object | Planning the contents of a role-specific consultation on link protection |
| Condition A | Reach all 19 topics obtainable through the combined question mapping |
| Condition B | Preserve at least three of the twelve represented primary questions |
| Basis for B | Best attainable overlap at minimum complete coverage under open choice |
| Additional condition | Include Q31 for an explicit question about existing link protection |
| Issue | Nine questions, including Q31, allow only one later prompt at full reach |
| Option A | Ten questions, including Q31, cover nineteen topics and retain four later prompts |
| Option B | Nine questions, including Q31, cover eighteen topics and retain four later prompts |
| Option C | Preserve nine questions and full reach while reducing the retention target to one |
| Interpretation | The options describe feasible choices under the model and convey no stakeholder endorsement. |
| Source | Computed question sets for the three options in the linked decision table |

The [decision table](consultation.csv) identifies the selected questions, retained identifiers and omitted subclasses for each option. Option B illustrates how reducing coverage by one subclass would affect a consultation about resource utilisation.

## Computation and replication

Each primary prompt costs one count unit, with follow-ups and proposed additions outside the optimisation. Each candidate set receives a coverage count C and a later-use count H. The coverage denominator U equals nineteen under combined coding and seventeen under explicit coding. The historical comparator contains twelve prompts, preserving the same denominator across all policies. For each alternative, the normalised score is w C/U + (1 − w) H/12.

Let a selection state store its size and the union of covered classes. After processing the first i questions, the algorithm retains the largest H attainable for each state. Subsequent questions contribute the same additional options for all selections within that state. This makes discarding lower H values safe for the specified pair of objectives. The decision procedure retains one witness among ties and returns efficient score pairs. A pair is efficient if any further improvement in one count reduces the other. The optimal weight intervals intersect the linear inequalities comparing each efficient score against every other efficient score. Rational arithmetic preserves ties at boundaries, including alternatives optimal only at a single weight.

The following commands run inside the decision directory using Python 3.12. The first two require only standard library modules and compare calculated tables with the distributed results.

```sh
python frontier.py
python scope.py
python check_milp.py
```

The [frontier table](frontier.csv) gives the question budget, target size, both attained counts, exact weight interval and one witnessing set. The [scope table](scope.csv) recomputes the comparison using only the target classes mentioned by the later primary set. The comparison still offers all 47 primary prompts as possible choices. This target is intentionally derived from the comparison sample and tests sensitivity to scope.

The third script independently verifies twelve main frontiers through 114 binary integer programmes in SciPy 1.17.0. Binary question indicators sum to the selected budget and selected historical indicators sum to each tested retention level. A binary coverage indicator can equal one only when a selected question covers its class. Maximising the sum of those indicators gives the best coverage at that retention level. The solver enforces Q31 by fixing its selection indicator under the mandatory policy. Comparing the efficient sets permits different witnesses when several question sets share the same optimum.

## Scope of interpretation

The additive calculation assumes linear preferences and mutual preferential independence across the two attributes. The outcome concerns selection among eligible questions using the recorded links and unit costs. An actual consultation would require stakeholder confirmation of eligibility, effort, mandatory topics, valued trade-offs and agreement. The prospective design should record outcomes independently of the prompts that analysts expected to generate them.

## Readiness, archival agreement and subsequent responses

Run `python structure.py` to examine archival agreement and the readiness constraint independently. The first check recomputes label and year agreement, then bounds theme counts among the five matching score-three positions. These bounds assume fixed historical assignments and one statement per score-three position. The second check validates both nine-question covers and their integer certificates directly against the annotated links. Requiring Q02, Q37 and Q47 raises each minimum to ten because Q02 and Q37 address distinct tasks through the same security topic. Adding Q37 to each stored exact cover attains this bound, with F01 counted separately as a follow-up.

The [historical comparison](case_replay.md) and [complete results](case_replay.csv) give the ranges for equally scoring selections. Run `python case_replay.py` to recompute the matches using the supplied aggregate tables.

The program structure.py checks the eleven-question bound for retaining both Q01 and Q03. The combined mapping makes Q15 necessary for system interoperability, and it already covers integration architecture. Each of the two protected prompts has only that single contextual assignment. Removing both thus preserves full reach, leaving a minimum of nine other questions. Adding both to a stored minimum selection supplies a matching eleven-question witness under each coding rule.

## Testing the boundary of the measured record length

The [size criterion](size_check.py) reads the eight layouts in the [application size register](../macsec/sizes.csv). Run the following commands to inspect the two-peer comparison with an unspecified limit, just below the extended size and exactly at the extended size.

~~~sh
python size_check.py --peers 2
python size_check.py --peers 2 --limit 103
python size_check.py --peers 2 --limit 104
~~~

The first command reports measurements, while the remaining commands check the boundary at the recorded extended length. The [boundary tests](requirement_record.csv) use the measured value and its immediate predecessor in bytes. These test values describe the software boundary, while a deployment limit requires separate project evidence.

## Sensitivity to weights for the breadth criterion

The table gives the efficient alternatives for nine questions under combined coding. Each pair reports the number of subclasses covered and the number of previously used primary questions retained. A weight of zero assigns all value to retention, while a weight of one assigns all value to coverage.

| Open choice (C, H) | Optimal weight for coverage | Q31 required (C, H) | Optimal weight for coverage |
|---|---|---|---|
| 19, 3 | 19/25 to 1 | 19, 1 | 19/23 to 1 |
| 18, 5 | 19/31 to 19/25 | 18, 4 | 19/31 to 19/23 |
| 17, 6 | 19/43 to 19/31 | 17, 5 | 19/43 to 19/31 |
| 15, 7 | 19/43 only | 15, 6 | 19/43 only |
| 13, 8 | 19/43 only | 13, 7 | 19/43 only |
| 11, 9 | 0 to 19/43 | 11, 8 | 0 to 19/43 |

All endpoints are inclusive because two or more selections can have equal value. With open choice, the final subclass costs two retained questions, giving the equality w/19 = 2(1 − w)/12. Requiring Q31 raises that cost to three retained questions and yields w/19 = 3(1 − w)/12. These equalities give the two thresholds reported in the article, independently of any observed stakeholder preferences.

## Exhaustive check of the breadth comparison

With Q31 mandatory, each nine-question set retaining exactly four MACsec identifiers contains four other unregistered questions. The 12 registered questions yield 495 four-question subsets, and the 34 remaining unregistered questions yield 46,376 subsets. Their Cartesian product contains 22,956,120 distinct selections under the combined mapping.

The [enumeration](paired.py) groups subsets by the subclasses they cover and retains every combination of identifiers. Only the following two selections cover at least eighteen of the nineteen reachable subclasses.

| Selection | Question identifiers | Omitted subclass |
|---|---|---|
| Option B | Q04 Q07 Q08 Q15 Q31 Q38 Q45 Q46 Q47 | Resource utilisation |
| Alternative to B | Q05 Q07 Q08 Q15 Q31 Q38 Q45 Q46 Q47 | Resource utilisation |

Both selections omit Q28, the only mapped question about device memory and computing constraints. Adding Q28 to option B yields option A and preserves all four registered identifiers. The enumeration establishes feasibility under the specified mapping and gives each question equal cost. Stakeholder preferences and the effort needed to answer each question require separate observation.
