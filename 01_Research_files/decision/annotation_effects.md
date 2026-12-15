# How question coding affects responses about key management and operations eligibility

The [original wording of Q01](../evidence/instrument.csv) asks about project drivers and illustrates them with “secure TLS or IPSec channels”. The [recorded mapping](../ontology/links.csv) treats those examples as context for integration architecture. A reader could also interpret the adjective “secure” as a direct reference to security. The following comparison tests the consequences of that interpretation while keeping the original data intact.

Run `python annotation_effects.py` from the decision directory using a standard Python 3.12 environment. The [analysis](annotation_effects.py) counts distinct shortest guides covering all reachable subclasses under each coding rule. It adds one explicit association between Q01 and Security for the alternative interpretation. All other assignments, the target set for each rule and the unit cost per primary question remain fixed.

| Coding rule | Mapping | Subclasses | Minimum questions | Shortest guides | Guides including Q01 | Guides including Q03 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Combined | Recorded | 19 | 9 | 94 | 0 | 0 |
| Combined | Additional security link | 19 | 9 | 98 | 4 | 0 |
| Explicit | Recorded | 17 | 9 | 512 | 0 | 0 |
| Explicit | Additional security link | 17 | 9 | 544 | 32 | 0 |

The [archived topic counts](../macsec/topic_counts.csv) associate eleven responses about key management with each of Q01 and Q03. Under the alternative coding, each minimum guide containing Q01 therefore matches eleven of the 22 records. The other minimum guides retain zero identifier matches for that particular category. These figures describe historical record assignments and leave the results of future interviews open.

## All single changes to the mapping

The second calculation uses the same fixed targets as the [coverage sensitivity analysis](../ontology/sensitivity.py). Each trial reverses membership for one question and one reachable subclass in the recorded mapping. Each rule therefore contributes 47 times its number of reachable subclasses to the comparison. The Q01 alternative above already belongs to each rule's set of trials.

| Coding rule | Trials | Feasible trials | Every minimum excludes both | Some minimum contains exactly one | Some minimum contains both |
| --- | ---: | ---: | ---: | ---: | ---: |
| Combined | 893 | 889 | 869 | 20 | 0 |
| Explicit | 799 | 796 | 782 | 14 | 0 |
| Total | 1,692 | 1,685 | 1,651 | 34 | 0 |

Seven deletions remove the sole association supporting one of the required subclasses. Each column describing shortest guides counts feasible trials satisfying the condition in its heading. In each of the 34 exceptional trials, at least one shortest guide still excludes both questions. The maximum number of these two questions in any shortest guide across the feasible trials is one.

For combined coding, six changes permit Q01 alone and six permit Q03 alone. Eight further changes permit either question individually in different shortest guides for the same trial. For explicit coding, seven changes permit Q01 alone and seven permit Q03 alone. Each of these 34 changes adds an association to the recorded mapping. These counts describe a finite set of coding alternatives under the specified rules.

## Eligibility of operations managers under the same changes

The [role analysis](role_coverage.md) identifies Q10 and Q19 as the only primary questions assigned to operations managers. We kept the role assignments fixed and used the same single changes to the question–subclass mapping. For each feasible change we counted whether zero, some or all shortest guides contained at least one of these questions. The middle column of outcomes covers changes allowing shortest guides both with and without operations eligibility.

| Coding rule | Feasible changes | Zero shortest guides | Some shortest guides | All shortest guides |
|---|---:|---:|---:|---:|
| Combined | 889 | 835 | 53 | 1 |
| Explicit | 796 | 747 | 48 | 1 |
| Total | 1,685 | 1,582 | 101 | 2 |

The two cases in the final column represent the same deletion evaluated under each coding rule. Removing the link from Q07 to resilience makes Q19 the sole remaining question for resilience. Every guide covering the original target must then include Q19, which also provides a route to operations managers. The alternative security link for Q01 leaves operations managers outside every shortest guide under both rules.

The totals count changes to the mapping, with each feasible change contributing once per applicable rule. They describe the sensitivity of this instrument to annotation choices, while the likelihood of particular coding changes remains an empirical question.

## Verification method

At each step the search chooses an uncovered subclass with the fewest available questions. Every complete guide must include at least one question associated with this subclass. The search considers each such question and removes all subclasses it covers from the remaining target. The minimum count equals one plus the smallest completion count across those branches. Sets of question identifiers remove duplicates when several paths recover the same guide.

For the recorded and Q01 alternatives, the algorithm retains all distinct shortest guides. For each single change it retains all distinct intersections of shortest guides with the four questions Q01, Q03, Q10 and Q19. The analysis then examines the first pair for responses about key management and the second pair for operations eligibility. This preserves every possible pattern of inclusion among tied optima while reducing storage. The calculations evaluate the consequences of annotations, while domain experts would assess which annotations best represent the original questions.
