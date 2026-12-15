# How transcript wording affects the application comparison

The [grouped results](source_alignment.csv) compare the full MACsec coding register with a subset selected by textual agreement. The [script](source_alignment.py) fixes the original ontology links and guide identifiers across both comparisons. The selection rule tests dependence on source wording and leaves recruitment, authorship, consent and coding validity outside its scope.

## The two transcript identifiers

At commit `60b8fe984d72c3f56f2f579f42dda9110cd239af` of the cited MACsec repository, the manifest and the stored transcript identify different byte sequences. All four CSV files used here agree with their entries in the manifest. The calculation uses the actual document at that commit and preserves the manifest discrepancy for inspection.

| Source within Research Data Package | Bytes | SHA-256 |
|---|---:|---|
| MANIFEST.csv entry for the transcript | 40,390 | `b8314f42338fad1efc5ef0526814c52e2eb536a6347963ff46050c79a4ce5b96` |
| controlled_source/Transcripts.docx at the cited commit | 41,393 | `ceda706e549520d25396a977ec1b338de3a2925ad226df86998519043daec5ba` |

## Matching rule and units

The source comparison joins the response matrix and the coding register by participant and canonical topic. The two tables agree on all 166 keys associated with twenty participant identifiers. The script reads 258 respondent turns in document order and groups them by speaker. For comparison, it case-folds each text and extracts successive tokens matching `[a-z0-9]+`. A response qualifies if one or more complete turns from the corresponding speaker reproduce its entire normalised token sequence in order. The comparison permits intervening turns, so a match can span separate exchanges. The test retains 150 records, including 108 primary records and 42 follow-ups. A difference may reflect editing or version history, and the comparison alone leaves its origin open.

A separate check compares the coding appendix with the validation register using unit identifiers, participant–topic pairs, codes, categories and excerpts. The comparison finds all 461 normalised excerpts within their corresponding matrix responses. Of these, 450 occur as contiguous token sequences within the joined respondent turns for the corresponding speaker, including all 27 key management excerpts. An excerpt can satisfy that test even when the complete matrix response differs elsewhere. The 450 excerpt matches measure textual agreement independently of the classification of 450 units under the eight principal categories.

## Effect on guide selection

| Grouped comparison | Complete register | Matched responses |
|---|---:|---:|
| Primary records across twelve registered identifiers | 119 | 108 |
| Matched primary records across the 94 global minimum guides | 13–39 | 10–34 |
| Responses about key management outside every global minimum guide | 22 of 22 | 20 of 20 |
| Matched primary records across the 44 tied application guides | 61–112 | 53–101 |
| Paired example with Q01 and Q03, primary records and responses about key management | 112 and 22 | 101 and 20 |
| Paired example with Q11 and Q16, primary records and responses about key management | 81 and 0 | 72 and 0 |

The global comparison requires coverage of all nineteen reachable subclasses under combined coding. The application comparison fixes the target at eleven subclasses and maximises overlap at nine questions. Both [example guides](../decision/case_replay.md) retain seven common questions and differ only in the remaining two positions. In each population, twelve of the 44 tied guides match every key management record, while six match zero. The subset may select certain topics disproportionately, so the restricted results describe sensitivity to the matching rule.

## Holding role eligibility constant

All 44 application guides include Q06, which accounts for twenty records in the complete register. The authorised source check confirms that the participant identifiers attached to Q06 comprise all twenty identifiers in that register. Differences between these guides therefore concern the number of matched records and their coded content, while the set of represented participant identifiers remains constant. Role eligibility describes the questionnaire assignments and is distinct from an individual respondent's recorded participation.

The two guides in the preceding table retain six and seven eligible roles respectively. We formed all 946 unordered pairs from the 44 equally scoring guides. Of these pairs, 237 had identical sets of eligible roles under the original assignments. The assignments include both direct and inherited roles from the [original questionnaire](../evidence/instrument.csv). Every guide reaches the same eleven application subclasses with nine registered primary questions.

Repeating the calculation with only roles assigned directly to individual questions preserves each guide's set of eligible roles. The same 237 pairs therefore qualify under both assignment rules and produce identical comparisons within each population.

Grouping the 44 guides by their eligible role sets gives six groups of sizes 1, 1, 3, 13, 13 and 13. A group of size n contributes n(n − 1)/2 unordered pairs, so the three largest groups account for 234 of the 237 comparisons. The pair counts give greater weight to these groups and describe overlapping comparisons among guides.

| Comparison across the 237 pairs | Complete register | Matched responses |
|---|---:|---:|
| Pairs with different primary record totals | 220 | 232 |
| Range of absolute differences in primary record totals | 0–38 | 0–36 |
| Pairs matching every key management record in one guide and zero in the other | 12 | 12 |

The analysis fixes the set of eligible roles while allowing the specific questions within each role to change. Each guide may occur in several pairs, so the counts describe this finite collection of question sets. The matched subset excludes some records and can consequently break ties in the complete register. The program uses the full-register aggregates directly and checks the restricted counts against the authorised source.

## Reproduction and access

From the extracted supplement root, run the following command using Python 3.12 and its standard library.

```sh
python macsec/source_alignment.py
```

This mode reproduces the guide sets and full-register comparisons from the distributed aggregates and checks bounds on the restricted summaries. Identifying the matching records and reproducing the restricted results requires authorised access to the source files. The archive's access and confidentiality notice governs the controlled materials separately from the software. Use an authorised byte-preserving local checkout of the cited revision for the following optional command, with the path identifying its root directory.

```sh
python macsec/source_alignment.py --repository /path/to/resilient-qkd-macsec
```

The source mode verifies all input digests, then recomputes both rows using local files. Both modes print only grouped results and leave the source files unchanged.

## Sensitivity of joint coding

The archived categories are Security infrastructure and Performance and latency. The full register contains 35 and 17 records with these codes respectively, including five records carrying both. Restricting the comparison to the 150 text-matched records yields 32 and 17 respectively. All seventeen records associated with F38A remain in that subset, including the five joint records. The authorised repository mode of [source_alignment.py](source_alignment.py) checks both sets of counts directly. The overlap describes the coding of this specific follow-up.
