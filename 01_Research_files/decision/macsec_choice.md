# Selecting questions for a MACsec consultation

The published MACsec interviews provide a retrospective test of how questionnaire design affects access to previously documented concerns. This analysis compares proposed consultation guides using the original question identifiers, independently of any subsequent stakeholder agreement. The weights and constraints are analytical choices, and the results describe historical correspondence rather than predicted answers.

## Evidence and unit of analysis

The [MACsec archive](https://github.com/josephofir/resilient-qkd-macsec/tree/60b8fe984d72c3f56f2f579f42dda9110cd239af) groups each participant’s contribution on a given interview topic into one response. Among 166 such responses, 22 concerned key management, with eleven under each of Q01 and Q03. These questions ask about the motivation for QKD adoption and the operational reasons for using QKD in data exchange. The 22 responses contain 27 coded meaning units and represent 13 distinct contributors. Nine people contributed to both questions, as the two groups of eleven share nine of their thirteen members.

The [question counts](../macsec/topic_counts.csv) and [category totals](../macsec/categories.csv) distinguish these units of analysis. The [source comparison](../macsec/source_alignment.md) limits the sensitivity analysis to 150 responses matching complete respondent turns in the archived transcript. This restriction retains nine key management responses under Q01 and eleven under Q03. The archived transcript differs from the version identified by its manifest, which motivates this separate check.

## Decision model

The [original breadth analysis](README.md) counts how many of twelve previously used primary questions a guide retains. Here the second criterion measures the proportion of historical key management responses linked to the selected questions. Selecting Q01 or Q03 provides access to the corresponding archived responses through their identifiers. A different question can cover the same ontology subclass while referring to different evidence.

Each guide contains nine, ten or eleven of the 47 primary questions. The analysis requires Q31 to address link protection, a design choice separate from the twelve previously used questions. A second policy also requires Q04, the only primary question assigning a role to project managers. Both policies count each question equally and leave follow-up questions outside the budget.

The additive score is **w × C/U + (1 − w) × K/N**. Here C counts covered subclasses, and U counts reachable subclasses under the chosen mapping. Combined coding reaches nineteen subclasses, while explicit coding alone reaches seventeen subclasses. The second term measures matched responses, distinct contributors or complete-turn responses using the corresponding denominator N of 22, 13 or 20. Each analysis assumes linear values and preferential independence between the two criteria.

For each exact inclusion pattern, the binary integer programme maximises the number of covered subclasses subject to the budget and mandatory questions. A subclass receives credit only when at least one selected question links to it. The second score depends exclusively on inclusion of Q01 and Q03, so the four conditional maxima suffice for comparing the alternatives. Pairwise inequalities between the resulting linear scores yield exact weight intervals.

## WinWin options under combined coding

The conflict arises when engineers require full subclass coverage and both historically relevant questions within nine places. The following examples keep Q31 and identify the consequences of relaxing each condition. Letters A–E identify selections in this analysis, independently of the example labels used in the original breadth comparison.

| Example | Selected primary questions | Subclasses | Eligible roles | Responses | Contributors | Complete-turn responses |
|---|---|---:|---:|---:|---:|---:|
| A | Q04 Q07 Q15 Q27 Q28 Q31 Q42 Q46 Q47 | 19 | 5 | 0 | 0 | 0 |
| B | Q03 Q04 Q07 Q27 Q28 Q31 Q42 Q46 Q47 | 18 | 5 | 11 | 11 | 11 |
| C | Q01 Q03 Q07 Q27 Q28 Q31 Q42 Q46 Q47 | 17 | 3 | 22 | 13 | 20 |
| D | Q01 Q03 Q04 Q07 Q27 Q28 Q31 Q42 Q46 Q47 | 18 | 5 | 22 | 13 | 20 |
| E | Q01 Q03 Q04 Q07 Q15 Q27 Q28 Q31 Q42 Q46 Q47 | 19 | 5 | 22 | 13 | 20 |

Replacing Q15 with Q03 in A gives B, which omits system interoperability while preserving the five eligible roles. Replacing Q04 with Q01 in B gives C, which also omits stakeholder communication and removes eligibility for project managers and requirements engineers. Adding Q01 to B instead gives D, preserving both question identifiers and all five roles. Restoring Q15 in D yields E, the shortest feasible length for full coverage and both identifiers. These alternatives characterise a negotiation problem, while acceptance of a particular option would require a recorded decision by the stakeholders involved.

## Sensitivity to the evidence criterion

With nine questions and mandatory Q31, examples A, B and C tie at a coverage weight of 19/21 when scoring all 22 responses. Below this threshold C attains the highest score, while above it A does. Requiring Q04 as well reduces the maximum coverage with both identifiers from seventeen to sixteen subclasses. Under this additional constraint, a single identifier is optimal between 19/23 and 19/21, with ties at the boundaries.

At the illustrative weight of 0.90, counting all responses favours both identifiers when only Q31 is mandatory under combined coding. Counting distinct contributors instead favours either single identifier, because the second question adds only two contributors. Restricting the analysis to complete-turn responses favours Q03 alone at the same weight. The corresponding intervals for a single identifier are 38/51 through 209/222 for contributors and 171/191 through 209/229 for complete-turn responses under Q03. Under explicit coding, the full-response threshold becomes 17/19, favouring full coverage at 0.90.

## Reproduction

Install the [listed dependencies](../requirements.txt) and execute these commands from the decision directory.

~~~sh
python -B macsec_choice.py
python -B macsec_choice.py --export /tmp/choice.csv
~~~

The [script](macsec_choice.py) checks 48 integer programmes and all 144 rows of the [results](macsec_choice.csv). The default mode uses the published aggregates and the recorded nine-to-eleven split for complete-turn matches. The optional command below verifies that split against an authorised local checkout of the pinned archive. It invokes the [source comparison](../macsec/source_alignment.py), checks the source digests and verifies the overlap between contributor groups. The exported results contain only aggregates and identifiers for questionnaire items.

~~~sh
python -B macsec_choice.py --repository /path/to/resilient-qkd-macsec
~~~

Each row specifies the mapping, mandatory questions, budget, inclusion pattern and unit of analysis. The two counts and denominators describe a conditional maximum and its matched evidence. The nondominated indicator identifies alternatives where improving either criterion necessarily reduces the other. Weight bounds include both endpoints, and equal bounds identify ties at a single weight. Empty bounds indicate that another option scores higher at every weight. At an endpoint, an alternative can tie despite losing on the criterion receiving zero weight. The remaining columns identify optimality at 0.90 and any corresponding named example.
