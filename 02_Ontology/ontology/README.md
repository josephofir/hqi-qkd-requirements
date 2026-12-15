# HQI ontology and structural evaluation

The provenance labels “Submitted Figures 7 and 8” and “Submitted Appendix H” refer to the original diagrams and competency questions. Figures 2 and 3 and Appendix B of the current article present the class structure, populated example and executable queries.

The graph uses the local namespace defined in hqi.ttl for stable RDF identifiers. The queries operate on the supplied graph and resolve these identifiers locally.

## Start with a single trace

Open [index.html](index.html) locally to navigate the question mappings and examine saved query results. Select **Secure key rate** and enable **Include one conflict step** to retrieve thirteen security prompts. Search for **MACsec** within this selection to isolate the original question Q31. Its wording addresses outbound link protection, while the connection to key rate comes from the model. Select **8 queries** and **Worked trace** to inspect the complete path through Q10, Q31 and Q07.

The browser computes interactive filters locally and displays previously calculated SPARQL results. The following commands execute those queries directly against [hqi.ttl](hqi.ttl) and check their answers. Extract the entire supplement first, preserving the sibling [instrument file](../evidence/instrument.csv) and directory structure. Run these commands from the ontology directory in a Python 3.12 environment.

```sh
python -m pip install -r requirements.txt
python audit.py
python audit.py --query 08_trace
```

The final **PASS** indicates agreement between the source tables, graph, query results and coverage certificates. To regenerate the distributed files, run the following command in a working copy. This command writes the Turtle graph, query tables, evaluation tables and HTML viewer.

```sh
python audit.py --rebuild
```

The pipeline uses RDFLib 7.6.0 and pyparsing 3.3.3 for the reported checks. Readers can also load the graph into an RDF editor and execute the supplied queries independently. All queries use explicit assertions and property paths with standard simple entailment.

## Evidence and revision decisions

The source instrument preserves 47 primary question paragraphs and four follow-up occurrences in submitted Appendix D. The identifiers Q01–Q47 and F01–F04 follow their respective sequences within that appendix. Role labels come from the question itself or its applicable section heading. Stage tags come from the corresponding primary rows in the earlier Annex 1 workbook. These tags describe archived annotations and warrant separate review for each new project. Source prompts retain the original assumptions and phrasing for comparison with the deposited instrument. When a prompt presupposes a benefit, an interviewer should invite supporting evidence and alternative explanations.

The revision supplies a new, inspectable mapping between the original primary prompts and the model. In [links.csv](links.csv), each row records a prompt identifier, class, coding basis, verbatim cue and interpretation. An **explicit** link identifies a named concept or a directly described operation in the prompt. For example, key provisioning in Q10 describes an operation within key management. A **context** link identifies an engineering issue suggested by the setting or technology. For example, the deep-space setting in Q46 motivates reviewing distance alongside the explicit latency concern. The mapping keeps independently relevant associations and permits several classes per question. Source section membership and the new substantive annotations therefore describe different dimensions. The mappings support inspection of topic coverage, while each project requires its own judgement about applicability. Language-model assistance informed the revision annotations, and the supplied scripts evaluate the resulting fixed assignments.

Several coding boundaries deserve particular attention when interpreting the six uncovered topics. Q12 concerns confidentiality and verifiability, while privacy obligations and integrity mechanisms require more specific evidence. Q47 addresses compatibility with installed optical infrastructure, which we treat as an interoperability attribute. Its general reference to error rates leaves the affected channel and parameter definition open. Q43 concerns key generation workflows, whereas a secure key rate requires a quantity over time. The interpretation of Q46 as a distance prompt depends on the physical context of the link. Stakeholder communication difficulties and operator usability also call for distinct forms of evidence.

The 25 subclasses in [classes.csv](classes.csv) follow the labels shown in both submitted diagrams. This decision resolves the difference between those diagrams and the approximate inventory in the original prose. The four facets share the parent class `hqi:Requirement` and use the following names.

| Code | OWL class | Subclasses | Explicit or contextual links reach | Explicit links reach |
|---|---|---:|---:|---:|
| FR | FunctionalRequirement | 5 | 5 | 4 |
| QR | QualityRequirement | 7 | 4 | 4 |
| DC | DesignConstraint | 7 | 5 | 5 |
| PR | PerformanceRequirement | 6 | 5 | 4 |
| Total | | 25 | 19 | 17 |

The following concordance explains how this revision interprets the additional terminology from submitted Appendix H. These correspondences document modelling decisions and preserve distinctions between broader terms and particular examples.

| Earlier term | Graph interpretation |
|---|---|
| ArchitectureDesign | SystemArchitecture or IntegrationArchitecture, depending on the context |
| Interoperability | InteroperabilityQuality for the attribute and SystemInteroperability for the functional interaction |
| DataIntegrity | DataIntegrityDesign |
| KeyManagementSystem | KeyManagementSystemDesign |
| TrustedNodeAssumptions, TrustModelFlexibility | Specific aspects of TrustModelArchitecture |
| PQCIntegration | IntegrationArchitecture for joint deployment and QuantumThreatProtection for protective objectives |
| RegulatoryCompliance | Specific application of Compliance |
| ResourceUtilisation | ResourceUtilization |

The graph distinguishes each domain class from an individual representing its topic for discussion. For instance, `hqi:topicSecurity` instantiates `hqi:Security`, itself a direct subclass of `hqi:QualityRequirement`. The relation `hqi:elicits` connects a primary prompt to such a topic individual. Each pair also has a separate mapping record containing its coding basis and cue. Namespace identifiers under `http://example.org/hqi#` retain the convention from the original Appendix B. They serve as local identifiers and the complete graph resides in the distributed file.

Each row in [relations.csv](relations.csv) documents the provenance and intended interpretation of a model relation. Two symmetric conflict pairs reproduce the connections drawn in the submitted diagrams. Three mitigation candidates and one supporting association adapt the competency examples in Appendix H. The worked trace instantiates the general quality association between key management and security. An engineer should interpret each conflict as a tension worth investigating under specified conditions. A mitigation link identifies a candidate design review when the requested key supply exceeds availability. Buffering can address temporary shortages while sustained supply remains a separate engineering question. The model reserves `affects`, `requires`, `DomainAssumption` and `SoftGoal` for further project-specific elaboration.

## Competency checks and change impact

The first four queries implement the questions proposed in submitted Appendix H. The role query uses the archived **System Architects** label and the **Analysis** stage. Its results describe the annotated prompts assigned to this role in the instrument.

| Query | Task | Expected answer |
|---|---|---|
| [01](queries/01_conflict.rq) | Performance topic in direct conflict with Security | SecureKeyRate |
| [02](queries/02_mitigation.rq) | Design topics to review for supply limitations | KeyManagementSystemDesign, QuantumChannelParameters, TrustModelArchitecture |
| [03](queries/03_role.rq) | System Architects at Analysis | 18 subclasses and per-class prompt counts |
| [04](queries/04_support.rq) | Quality supporting functional interoperability | InteroperabilityQuality |
| [05](queries/05_impact.rq) | Inverse question lookup | 89 class–question pairs |
| [06](queries/06_gaps.rq) | Subclasses without primary prompt links | Six classes |
| [07](queries/07_neighbours.rq) | Direct links plus one symmetric conflict step | 111 distinct class–question pairs |
| [08](queries/08_trace.rq) | Q10 to Q31 through key management and security, then key rate and Q07 | One path |

The direct rule retrieves the primary questions mapped to the selected subclass. The expanded rule adds questions mapped to either endpoint of an incident conflict link. The query considers both edge directions and limits expansion to a single step. Its results therefore avoid repeated traversal through unrelated chains of model associations. The script independently scans the 47 annotated primary questions for every subclass under both rules. All 50 candidate sets agree with the corresponding SPARQL results, including empty sets. [Impact results](results/impact.csv) report the identifiers, set cardinalities and reference scan size for each case.

These comparisons test retrieval under fixed annotations that both implementations share by design. They measure candidate scope and agreement, leaving annotation validity and maintenance effort for field assessment. Teams should review empty results for possible omissions before closing a change request. The six questions in [additional_probes.csv](additional_probes.csv) are prospective extensions for those gaps. They address privacy, compliance, usability, channel parameters, integrity design and secure key rate. All reported coverage calculations use the original primary prompts exclusively, keeping these proposals separate.

## Deterministic coverage benchmark

For each coding rule, the target set contains exactly the subclasses reached by that rule. Each prompt has unit cost and contributes the set of its assigned classes. The task minimises the number of prompts whose union reaches the target set. This benchmark omits the additional constraints of stakeholder participation, domain relevance, depth and sequencing. The resulting sets provide a structural comparison and require independent evaluation before operational use.

The greedy comparator repeatedly chooses the prompt covering the most remaining classes. Equal gains resolve in favour of the lowest available numerical question identifier. The exact search selects a remaining class with the fewest associated prompts, breaking ties alphabetically. Every feasible cover must include at least one prompt containing that class. The algorithm branches over those prompts and solves each smaller uncovered set recursively. It stores previously solved sets and selects the lexicographically first sorted minimum cover.

| Mapping rule | Linked prompts | Pairs | Target classes | Full instrument | Greedy size | Exact minimum |
|---|---:|---:|---:|---:|---:|---:|
| Explicit and contextual | 47 | 89 | 19 | 47 | 9 | 9 |
| Explicit only | 44 | 75 | 17 | 47 | 9 | 9 |

[Cover results](results/covers.csv) give exact identifiers and greedy selection order for both conditions. Removing contextual links drops Distance and SystemInteroperability from the target set. The selected prompts change even though the minimum cardinality remains nine.

A short certificate independently establishes the lower bound in each condition. The two columns of [certificate.csv](certificate.csv) assign nonnegative integer units to the respective target classes. Each column sums to 17 and each prompt covers at most two units. Consequently, eight prompts cover at most sixteen units even when every contribution is distinct. The displayed nine-prompt covers attain the resulting lower bound in both conditions. These mathematical certificates remain entirely separate from stakeholder preferences and decision weights.

The benchmark establishes a minimum for this particular graph, cost function and coverage definition. Decisions about questionnaire length, conceptual adequacy and engineering effort require separate evidence from practical use.

## Optional semantic checks

The additional checks apply six SHACL node shapes to the graph before inference. Install the following optional dependencies in the same environment used for reproduction.

```sh
python -m pip install -r requirements-shapes.txt
python shape_checks.py
```

The released graph conforms to the six node shapes defined in [shapes.ttl](shapes.ttl). Five isolated in-memory changes exercise the constraints by removing Q31’s security edge, attaching a primary mapping to F03, replacing the Q10 cue, adding a self-conflict and removing Q37’s roles. Each change triggers a violation at the corresponding expected focus node. A separate OWL RL check derives both reverse conflicts and verifies all 25 topic memberships under Requirement. These controls test selected structural invariants and entailments within the distributed model.

## Maintaining a project copy

The independent [change report](changes.py) uses only the Python standard library and reads the archived mappings. Select one or more changed classes or compare an edited copy of the instrument. The following examples first report key-rate candidates and then verify a matching instrument snapshot.

```sh
python changes.py --topic SecureKeyRate --expand
python changes.py --compare ../evidence/instrument.csv
```

Store your working copy separately and preserve stable identifiers across successive revisions. The comparison checks text, primary or follow-up status, source section, facet, roles, role provenance and stage. It reports added or removed prompts, modified fields and source cues requiring renewed inspection. The report also identifies topics whose entire existing coverage depends on edited prompts. The optional `--explicit` flag restricts topic selection while preserving every changed identifier for manual review. Original source coordinates remain metadata and the script compares substantive fields only. Review candidate items with stakeholders before changing the local mapping or retiring an existing prompt. The command writes its results to standard output and preserves the original files.

## Sensitivity of the comparison with the later study

A separate stress test uses the twelve primary identifiers in the [MACsec register](../macsec/topic_counts.csv). The combined rule yields nineteen reachable classes and the explicit rule yields seventeen. For each rule the test fixes those target classes and toggles one question–class entry at a time. This procedure removes each recorded link once and introduces each absent link once. Each trial starts from the original matrix and holds the twelve comparison identifiers fixed. These hypothetical edits test sensitivity to an individual judgement, including deliberately implausible assignments. The resulting counts describe an exhaustive finite test space under fixed inputs.

For each edited matrix, the algorithm first minimises the number of selected prompts subject to covering every fixed target. Among equally small covers it maximises overlap with the later study, resolving further ties by ascending identifiers. At a prompt budget of *k*, maximising overlap alone retains the smaller of *k* and twelve. The comparison allows all 47 primary prompts and applies equal cost to each selection.

| Rule | Single changes | Feasible | Infeasible | Minimum size among feasible changes | Maximum overlap among minimum covers |
|---|---:|---:|---:|---:|---:|
| Combined | 893 | 889 | 4 | 8–10 | 0–5 |
| Explicit | 799 | 796 | 3 | 8–10 | 1–5 |

In each infeasible case, the edit removes the only link to a target class. Across the 1,685 feasible cases, unrestricted overlap reaches at least eight identifiers at the corresponding minimum budget. The best overlap under full coverage reaches at most five identifiers in those same cases. This separation concerns the recorded comparison set, which provides one historical example of topic selection. Simultaneous changes to several links, new topics and alternative comparison studies require further evaluation.

The standard Python script recomputes [the grouped results](results/sensitivity.csv) through memoised branching on the sparsest remaining target. Its optional detailed report includes the edited position and one feasible witness whenever a cover exists. The last command accepts an alternative copy of the annotation table using the original identifiers. For an alternative mapping, the program establishes its own reachable target classes before applying the perturbations.

```sh
python sensitivity.py
python sensitivity.py --details > hypothetical_edits.csv
python sensitivity.py --links links.csv
```

An independent binary integer programme checks each perturbation and verifies the reported witness against its incidence matrix. The objective minimises thirteen times the selection count minus the overlap count under full target coverage. The coefficient thirteen exceeds every possible gain in overlap across twelve comparison prompts. The integer solver therefore prioritises prompt count and subsequently selects maximum overlap among tied minima. This verification checks objective values and feasibility while allowing equally optimal witnesses to differ. The following commands reproduce the additional check using the tested package versions.

```sh
python -m pip install numpy==2.3.5 scipy==1.17.0
python check_sensitivity.py
```
