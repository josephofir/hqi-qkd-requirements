# HQI evidence and instrument

The evidence files document the original HQI instrument and the sources used to develop it. The analysis distinguishes the wording of the questions, the classification of source records and the frequencies reported in the original synthesis. The comparisons below assess how differences between the available records affect interpretation of the results.

### Historical sources

Appendices D, E and F in this guide refer to the archived document *HQI Supplementary*. They contain the questionnaire, candidate questions with source labels, and search account respectively. The report *Thematic Analysis* has its own appendix numbering, which the comparison of theme frequencies identifies separately. Each reference to a historical table or appendix identifies its source independently of the accompanying article.

[Questionnaire](instrument.html) · [Primary prompts and follow-ups](instrument.csv) · [Prompt history](prompt_history.csv) · [Coverage matrix](coverage.csv) · [Record comparison](records.csv) · [Source locators](locators.csv)

## Questionnaire

### Archived instrument

The [questionnaire](instrument.html) reproduces Appendix D of *HQI Supplementary*, preserving its examples and follow-up passages. Its role assignments describe the intended audience for each question in the instrument. The analysis uses these assignments to examine how filtering by role affects the range of available questions.

The primary identifiers Q01–Q47 follow the order of the question paragraphs across eight sections. Four passages marked “Follow-up” receive identifiers F01–F04 separately so that repeated questions remain visible. The security and performance sections repeat the same central trade-off question with different parenthetical text. Counting the labelled paragraphs gives a consistent basis for comparing these occurrences.

[Instrument data](instrument.csv) retain the question text, section facet and stakeholder assignments in distinct fields. The role field follows each item’s explicit assignment wherever the questionnaire supplies one. The remaining assignments follow section headings, with typography and capitalisation standardised across role names. The source paragraph counts top-level paragraphs from one, including the document title and empty paragraphs.

The earlier *Annex 1* workbook supplies a stage for each primary prompt at the corresponding position. The column named `annex_row` identifies the worksheet number and objective cell within that workbook. Worksheet one contains general project questions and worksheet two contains category-specific questions. The stage labels describe those earlier worksheets, with 46 analysis entries and one elicitation entry. Blank stage and worksheet fields designate the follow-up passages drawn directly from Appendix D.

### Candidate history

[Prompt history](prompt_history.csv) compares the candidate questions in the final column of Appendix E with objectives in the *Annex 1* workbook. The comparison uses Unicode case folding, NFKD decomposition and retention of alphanumeric characters. Forty-six candidate prompts match a workbook objective under this rule, including the earlier MACsec wording at E11. The healthcare question E45 shares its focus on operational drivers with the broader formulation in Q03. Candidate E51 addresses deployment barriers separately and therefore retains its own position in the history.

The workbook and Appendix D preserve the same ordered sequence of 47 primary topics. Under the same normalisation rule, two prompts retain identical wording and 45 show revisions. An earlier summary entitled *QKD Integration Question Set Development and Validation Process* reports 46 items after four exclusions from an initial pool of 50. The analysis uses the 47 primary prompts common to the final instrument and the workbook.

### Use in a new interview

Several archived prompts assume a technical benefit or a particular prior deployment. For example, Q29 invites a claim concerning cloud infrastructure that requires independent technical evidence. The following neutral follow-up supports prospective use and remains separate from the archived instrument.

> Which system component changes, what evidence supports that change, and which risks remain within the original trust boundary?

Role assignments overlap because multiple specialists may contribute to a single answer. The system architect role occurs on 44 primary prompts, security experts on 18 and network engineers on seven. These counts measure the reach of role filters, while observed interviewing effort requires separate measurement.

## Search provenance

The original manuscript dates the search to 1 July 2025 and identifies IEEE Xplore, Google Scholar, Scite.ai and selected vendor materials. Its example query combines the QKD concept with alternative terms for integration, deployment, networks, blockchain and cloud services.

```text
("quantum key distribution" OR QKD) AND
(integration OR deployment OR network OR blockchain OR cloud)
```

The scope prioritises English-language evidence concerning integration with classical infrastructure, key management, cloud services or blockchain systems. The selection criteria emphasise design guidance, evidence from implementation and specific integration constraints. The archived scoring register also contains contextual sources covering adjacent technologies and governance.

| Source | Reported hits after date filter | Reported boundary |
|:--|--:|:--|
| IEEE Xplore | 2,636 | Title, abstract and keywords |
| Google Scholar | ≈17,400 | First 500 results by relevance |
| Scite.ai | 49 | Metadata |
| Vendor material | ≈200 | Selected technical sources |

The arithmetic sum of the displayed estimates is approximately 20,285 hits before allowing for overlap. Substituting the reported Google Scholar screening boundary gives approximately 3,385 potential records across sources before overlap. Both calculations describe retrieval boundaries and leave the number of distinct screened records undetermined.

Appendix F of *HQI Supplementary* gives approximately 20,300 as both the initial estimate and the deduplicated count. The original manuscript describes normalisation of titles, author names and identifiers together with the inspection of near duplicates. The earlier protocol in *PRISMA Analysis* describes a January–June 2025 search, an initial estimate of 25,900 records, 54 full texts, six exclusions and 48 retained entries. The earlier protocol specifies one screener, while the original manuscript describes two researchers. The authors confirm that they screened titles and abstracts independently and then compared their inclusion decisions.

Both accounts report 48 retained records, which define the denominator for the documentary trade-off analysis. The retained records leave both the number of unique records screened and the extent of overlapping screening uncertain. Estimating agreement before comparison would require the independent decisions for each shared record.

## Record reconciliation

The [source identity comparison](../provenance/README.md) separates the historical classifications from the retrieval links provided in this register. The [source identity table](../provenance/source_identity.csv) lists the original audit classification for every position.

[The register](records.csv) places the two archival label sets side by side by their shared numerical positions. The first set contains the row number, title label, year, domain and score from *PRISMA Evidence*. The second set preserves the title label, year and priority from Appendix E of *HQI Supplementary*. Original labels serve as transcription data, including abbreviated titles and possible transcription errors. The matching procedure treats a shared position as a comparison key and requires independent evidence for article identity.

The normalised labels in Appendix E agree with all 48 retained labels in the *SLR* workbook. Only ten of those labels agree with the labels in the separate *PRISMA Evidence* register under the same textual rule. Seven positions agree on both label and year, while 28 show different recorded years. Label differences include both minor wording changes and assignments to substantively different topics. Consequently, the candidate history uses Appendix E for prompt text and the score analysis uses *PRISMA Evidence* for quality categories.

[Source locators](locators.csv) provide independent lookup links for investigating the scoring register and its available excerpts. Title lookups point to matching titles, while label variants cover abbreviations, subtitles and appended date text. The comparison at position 11 concerns the product title alone, irrespective of edition or pagination. At positions 33 and 38, the lookup follows distinctive LACChain and Origami evidence excerpts because the registered titles differ. The corresponding articles are [Quantum-resistance in blockchain networks](https://doi.org/10.1038/s41598-023-32701-6) and [Origami Store](https://doi.org/10.1109/ACCESS.2021.3085413). These links explain the basis for each comparison and preserve the distinction between finding a related publication and identifying the edition originally assessed.

### Scoring conventions

The three-point rubric in the scoring workbook describes the type of support associated with a record. Score three denotes deployment or testing with stakeholder or organisational context, score two denotes partial validation of a design, and score one denotes conceptual material. These values preserve historical scoring judgements across a heterogeneous collection of sources. The register contains 26 entries at score three, 14 at score two and eight at score one. Appendix E uses a separate relevance priority, with 37 of 48 entries reaching seven or higher. That priority describes the initial prompt pool and remains distinct from the evidence rubric.

## Coding and analytical bounds

[Reported counts](counts.csv) reproduce Tables 2 and 3 of the original HQI manuscript, with separate units and denominators. The report *Thematic Analysis* describes one evidence statement from each of 26 highly scored records. The report describes how a single analyst coded the extracted statements and developed the themes. [Three coding examples](coding_examples.csv) reproduce the initial codes and assignments in Appendix A of that report. Each example summarises the assigned topic and identifies the corresponding extraction by content.

The report *Trade-offs* describes single-reviewer summative coding across the wider set of 48 records. Its frequency table agrees with all eight counts in the original manuscript. Each document contributes at most once per category and may contribute to several categories.

### Comparison of the two thematic summaries

Section 4 of *Thematic Analysis* reports the same five frequencies as the original HQI manuscript. Summing the six rows in the [domain breakdown](thematic_domains.csv) from Appendix E.2 of *Thematic Analysis* gives different totals for every theme. The two summaries describe 26 statements each and support multiple assignments per statement.

| Theme | Main summary | Sum by domain |
|:--|--:|--:|
| T1 · Standardisation and integration complexity | 23 | 21 |
| T2 · Deployment validation | 22 | 25 |
| T3 · Performance and security | 20 | 18 |
| T4 · Integration architecture | 18 | 17 |
| T5 · Domain-specific patterns | 16 | 13 |

Standardisation and deployment validation are the two most frequent themes in both summaries, although their order changes. The analysis treats these themes jointly and attributes each frequency to its respective source. The comparison of domains below also shows why equal totals alone provide limited evidence of a shared set of statements.

| Domain | Score-three records | Statements in the domain breakdown |
|:--|--:|--:|
| Infrastructure | 5 | 7 |
| Blockchain | 6 | 5 |
| QKD | 7 | 6 |
| MACsec | 5 | 4 |
| Software-defined networking | 3 | 3 |
| Other domains | 0 | 1 |
| Total | 26 | 26 |

The first column of counts uses the domain assignments in the [scoring register](records.csv). The second uses the six domain labels from the thematic report, expanding SDN for readability. Appendix E.1 of *Thematic Analysis* gives individual theme assignments for seven statements, limiting reconciliation across all 26 positions. The calculations therefore keep the two summaries separate and quantify the consequences of each reported distribution.

### Feasible intersections

[Pairwise bounds](overlap.csv) quantify the possible intersection of any two categories sharing an analytical unit. If A and B are their counts among N units, the smallest possible overlap is max(0, A + B − N) and the largest is min(A, B). These are combinatorial bounds under the reported marginal counts and a common universe of coded units. Each interval describes a separate pair and leaves the joint arrangement of all categories open.

The main summary permits 19 to 22 statements to cover both standardisation and deployment validation. The domain breakdown separately permits 20 or 21 such statements when the feasible intersections are calculated within each domain and then summed. Both ranges describe possible joint counts conditional on the corresponding summary. The two largest trade-off categories permit any joint count from zero through 21 documents. These intervals describe documentary overlap and leave causal relationships to separate investigation.

### Temporal sensitivity

The working date fields place [position 15](https://grouper.ieee.org/groups/802/1/files/public/docs2006/af-weis-key-management-lks-051506.pdf) in 2006 and [position 51](https://doi.org/10.1088/2058-9565/aabc6b) in 2018. Retaining only years from 2019 through 2025 in that field leaves 46 records, including 25 with score three. A second scenario also removes position 12 because the [matching Red Hat article](https://developers.redhat.com/blog/2016/10/14/macsec-a-different-solution-to-encrypt-network-traffic) first appeared in 2016 and received an update in 2024. This additional check leaves 45 records under a first-publication convention for that article. Both scenarios hold other archived assignments fixed and address only the stated date discrepancies.

[Deletion bounds](sensitivity.csv) assume that the main summary counts correspond to the scored register and that each score-three record contributed one thematic unit. Removing k eligible units from N units with c positive codes leaves between max(0, c − k) and min(c, N − k) positive codes. The endpoints divided by N − k give the feasible percentage range for each category. Both scenarios remove one score-three entry, leaving standardisation at 22–23 of 25 and deployment validation at 21–22 of 25. Changes in the remaining articles, full recoding and alternative eligibility criteria would require another analysis.

## Documented practitioner feedback

The report *Questionnaire Validation and Enhancement* describes purposive consultations with 26 practitioners. The paragraph immediately before the traceability matrix identifies four concerns for refinement. The [feedback table](feedback.csv) lists each concern, the related assessment row where applicable, all explicit and contextual links to the comparison subclass, selected working prompts and the proposed compliance question.

The design report supplies the four concerns. The alignment with the 25 subclasses represents a retrospective interpretation. Integration without trusted nodes has a broader comparator in trust model architecture and a blank matrix row because the report gives that specific concern no separate rating. Blank question fields represent empty sets. N02 belongs exclusively to the proposed extensions. The archived wording demonstrates differences between versions, while attribution to individual practitioners would require separate records.

The paired ratings describe 48 design judgements across 16 categories. Seventeen retained full coverage, thirteen changed from partial to full, sixteen from minimal or absent to full and two from minimal or absent to partial. The unit of analysis is the pairing of a category with an assessment dimension.

Run [check_feedback.py](check_feedback.py) to verify the links, transitions, selected wording changes and C05 cross-reference from the distributed tables. The internal report supplies the aggregate account and remains restricted because it contains participant details. The script checks the distributed tables and their correspondence, leaving the source account and individual interview conditions outside its scope.

## Scope of the design assessment

This assessment uses the questionnaire, its recorded assignments and the documented coverage criteria. The ratings describe the content of successive guide versions and the extent of coverage within each version. The MACsec comparison uses the separate application archive described in the accompanying materials.

[Coverage data](coverage.csv) reproduce Table 2 in *Questionnaire Validation and Enhancement* across 16 categories and three dimensions. Objectives concern the purpose of a requirement, trade-offs capture competing considerations, and stages concern its treatment throughout requirements engineering. The recorded categories distinguish full, partial and minimal or absent coverage before and after refinement. The number of full judgements rises from 17 to 46 across 48 cells. The two partial judgements after refinement concern objectives and trade-offs for quantum threat protection. These cells describe documentary assessments of coverage, with separate evidence needed to evaluate usability or field outcomes.

## Expert review and terminology

The study account describes interviews with 26 practitioners concerning the relevance, clarity and coverage of the ontology and questionnaire. Two authors independently coded interview statements and then compared their interpretations of practitioner feedback. The authors describe this procedure in the original study account and confirm it in the revision. The paired design ratings compare two versions of the instrument against the same criteria. Estimating agreement between researchers would require separate decisions on the same units before comparison. The aggregate summary records appreciation of explicit trade-offs and a request for terminology accessible to specialists from other fields. The [wording index](quotation_index.md) locates the four priorities in the development report and distinguishes them from the actual question texts. Both accounts describe the same study. The earlier account and the final instrument differ in their item counts. All computations here use the 47 final primary questions and their corresponding working prompts.

The participant table and the project roster agree on all 26 recorded experience labels and QKD experience indicators. Nineteen entries indicate at least twenty years of professional experience. Twenty explicitly record QKD experience and six leave that field unspecified. The public materials contain group summaries and exclude participant names and organisational affiliations. These group descriptions differ from the ten roles specified in the questionnaire. The ratings in [coverage.csv](coverage.csv) concern 48 category and dimension pairs. They describe the design assessment at two stages.

The [paired wording comparison](wording.csv) joins each primary identifier in [instrument.csv](instrument.csv) to its working entry in [prompt_history.csv](prompt_history.csv). The working text comes from the annex_prompt field. The final text comes from the prompt field. Each record also preserves the location in the working document. The eight phrase comparisons illustrate changes to terminology or specificity. Blank phrase fields identify the other prompts. The comparison describes the wording in each version and leaves attribution to particular practitioners outside its scope.

The marker columns equal one when the question uses at least one of the case-insensitive expressions e.g., for example or for instance. The corresponding totals are zero working questions and sixteen final questions. These expressions identify a particular convention for introducing examples. Other language also serves that purpose, as illustrated by the word like in E01. The analysis measures wording and provides no estimate of respondent comprehension.

Run [check_wording.py](check_wording.py) from the evidence directory to reproduce these checks using Python. The option --csv writes the 47 paired observations to standard output. The public checks cover the instrument and mappings, with review of participant characteristics requiring authorised access to the restricted study documents.

## Reproduction

Run the following command from the evidence directory using a standard Python 3 installation.

```sh
python3 verify.py
```

The [audit script](verify.py) compares identifiers and textual matches, recomputes domain totals and checks the ordering of the leading themes in each summary. It enumerates 38 pairwise intervals, the additional intersection for the domain breakdown and 26 deletion intervals. These checks establish the arithmetic consequences of the archived summaries and preserve the distinction between aggregate counts and individual coding decisions.
