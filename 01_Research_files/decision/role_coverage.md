# Which stakeholder roles does a shorter guide retain?

Run `python decision/role_coverage.py` from the extracted supplement using the Python standard library. The calculation uses only the [archived instrument](../evidence/instrument.csv) and [question–subclass links](../ontology/links.csv).

A role counts as eligible when at least one selected primary question lists that role. The 47 primary questions use ten distinct roles, and a question can list several roles. Twenty-seven questions name roles individually, while twenty inherit their assignments from section headings. System architects appear on 24 questions directly and on another 20 through headings. The sensitivity analysis suppresses inherited assignments while keeping all questions and subclass links available.

## Role eligibility at the minimum topic budget

The search branches on an uncovered subclass and tries each question linked to that subclass. Every complete solution must include at least one of those candidates. The program retains distinct shortest sets, counting each set once regardless of selection order. The shortest sets contain nine primary questions under both coding rules.

| Subclass links | Eligible roles counted | 4 roles | 5 roles | 6 roles | 7 roles | Total sets |
|---|---|---:|---:|---:|---:|---:|
| Combined | Items and headings | 0 | 70 | 24 | 0 | 94 |
| Combined | Items alone | 38 | 44 | 12 | 0 | 94 |
| Explicit | Items and headings | 0 | 336 | 160 | 16 | 512 |
| Explicit | Items alone | 0 | 336 | 160 | 16 | 512 |

The mapping explains why topic coverage alone removes both routes to operations managers. Q07 covers key management, resilience and key management system design under both coding rules. Under explicit coding, only Q07 addresses the design of the key management system. Under combined coding, any complete guide omitting Q07 requires Q43 for that design and Q19 for resilience. Replacing Q43 and Q19 with Q07 preserves all their topics and shortens such a guide. Consequently, every shortest guide contains Q07, already covering the sole topic of Q10 and that of Q19.

Operations managers appear only on Q10 and Q19, both outside every minimum set. Each minimum set includes exactly one of Q04 and Q05, which share the stakeholder communication subclass. Half retain Q04 for project managers and half retain Q05 for testbed coordinators.

## Minimum budget for all reachable subclasses and all ten roles

The following sets of questions achieve both requirements under either treatment of inherited assignments.

| Coding | Subclasses | Minimum | One achieving selection |
|---|---:|---:|---|
| Combined | 19 | 13 | Q04 Q05 Q07 Q10 Q11 Q13 Q15 Q28 Q32 Q37 Q38 Q46 Q47 |
| Explicit | 17 | 12 | Q04 Q05 Q07 Q10 Q11 Q13 Q28 Q36 Q37 Q42 Q44 Q47 |

Six roles require distinct questions for project managers, testbed coordinators, application architects, risk analysts, blockchain specialists and operations managers. Five further targets require separate questions for interoperability quality, resource utilisation, key management system design, scalability and quantum threat protection. Combined coding adds distance and system interoperability to this proof, while explicit coding adds latency. The script verifies that the candidate sets for these selected targets are pairwise disjoint. Every feasible guide therefore needs at least one question for each of these 13 or 12 targets, and the displayed selections attain the respective bounds.

## Maximum role coverage at each question budget

The following maxima hold under both treatments of roles inherited from section headings. Each guide must cover all reachable subclasses under its own coding rule.

| Primary questions | Combined coding, 19 subclasses | Explicit coding, 17 subclasses |
|---:|---:|---:|
| 9 | 6 | 7 |
| 10 | 7 | 8 |
| 11 | 8 | 9 |
| 12 | 9 | 10 |
| 13 | 10 | 10 |

Consider a guide with *b* questions that reaches every subclass and retains *r* roles. Adding one question per missing role achieves full eligibility with at most *b* + 10 − *r* questions. This total must equal or exceed the joint minimum established by the disjoint sets above. Consequently, combined coding permits at most *b* − 3 roles and explicit coding permits at most *b* − 2, each capped at ten.

Taking the first *b* questions from the corresponding row attains each upper bound. The tenth question in each sequence restores a route to operations managers.

| Coding | First nine questions | Tenth | Eleventh | Twelfth | Thirteenth |
|---|---|---|---|---|---|
| Combined | Q04 Q07 Q13 Q15 Q28 Q38 Q45 Q46 Q47 | Q10 | Q05 | Q37 | Q11 |
| Explicit | Q04 Q07 Q11 Q13 Q28 Q36 Q42 Q44 Q47 | Q10 | Q05 | Q37 | Q01 |

The [annotation analysis](annotation_effects.md) tests how a change to a single topic assignment affects the routes to operations managers. This calculation counts potential routes to stakeholders under the original assignments. A project should determine the relevant roles and evidence before using these bounds. Actual attendance, decision authority, interview effort and the completeness of answers require separate observation.

## Consultation planning under combined constraints

The [offline selector](guide.html) displays one minimum guide per setting and exports the original wording and role assignments. The [selection table](plans.csv) records all 32 settings, including the questions chosen by each algorithm. Both procedures begin with any mandatory questions and cover all reachable subclasses under the chosen mapping. Requiring every stakeholder role adds ten coverage targets to those subclass targets.

| Field | Interpretation when selected |
|---|---|
| roles | Include at least one question for each of the ten eligible stakeholder roles |
| readiness | Retain Q02, Q37 and Q47 to represent the assessment in Figure 1 |
| evidence | Retain Q01 and Q03, the two prompts associated with responses about key management in the MACsec register |
| link | Retain Q31 for its explicit question about existing link protection |

The two mappings and four binary conditions yield 32 distinct combinations of decision criteria. The [exact procedure](plan.py) branches on an uncovered target with few candidate questions. It solves the remaining coverage problem recursively and caches results for each set of outstanding targets. Each branch removes every target reached by the selected question, and every feasible solution must include at least one candidate for the chosen target. Ties between minimum guides favour the lexicographically first sorted set of question identifiers. The greedy comparator selects the question adding the most outstanding targets, resolving ties by the lowest identifier. Both output lists give the selected identifiers in ascending order, independently of selection order.

The columns minimum and greedy report guide lengths, while eligible and matched describe the displayed minimum guide. The matched count sums CAT03 records for the selected primary identifiers in the complete MACsec register. The calculation treats each question as one unit of cost and counts roles inherited from section headings. Role eligibility concerns assignments in the questionnaire and leaves actual participation open. Historical matches describe recorded questions and cannot predict answers to an alternative interview.

| Combined mapping | Minimum | Greedy |
|---|---:|---:|
| Topic coverage alone | 9 | 9 |
| Additional requirement to retain Q31 | 9 | 11 |
| Readiness and both evidence questions, with Q31 optional | 12 | 13 |
| Readiness, evidence and all ten roles, with Q31 optional | 16 | 16 |
| All four requirements | 17 | 17 |

Greedy selection attained the minimum in 25 of the 32 specified settings. The settings share their source data and represent an exhaustive comparison of the specified switches. Their frequencies describe the chosen design space and carry no probabilities for future projects.

Run the following checks from the release root after installing the listed dependencies.

    python decision/plan.py
    python decision/verify_plans.py

The first calculation uses the standard library and compares the generated table with the release. The [independent check](verify_plans.py) minimises the sum of 47 binary variables, one per question. For each required target the sum of the variables of its providers must be at least one. Mandatory variables have both bounds fixed at one, and each other variable ranges from zero to one. The check also recomputes the greedy selections and compares the data embedded in the offline selector with the distributed files.
