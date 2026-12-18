# SC-H5: measured subset and source-separated annotation coverage

18 December 2026 · partial evidence for [#195](https://github.com/gasyoun/SamasaChakram/issues/195) · baseline `9d36fe9294594e006f832fb91c66c11dca80efa8`

## What the published frequency table measures

[Table 5 of Kulkarni & Kumar, §4](https://sanskrit.uohyd.ac.in/faculty/amba/PUBLICATIONS/papers/scti-5scls.pdf#page=14) reports only the five most frequent tags in a sample of approximately 64,000 contextual two-member compound occurrences. The paper does not give an exact total in that section. Appendix A gives the tag meanings; Table 6 reports a different evaluation slice, not additional frequency counts for Table 5.

| Tag | Project leaf | Count | Published percent |
| --- | --- | ---: | ---: |
| T6 | `sasthi` | 26,097 | 40.56 |
| K1 | `visesanapurvapada` | 7,909 | 12.29 |
| Bs6 | `sasthyartha` | 4,113 | 6.39 |
| Tn | `nan-tp` | 3,801 | 5.90 |
| U | `upapada` | 2,782 | 4.32 |
| **Measured subset** | **5 of 58 leaves** | **44,702** | **69.46** |

The last percentage is the sum of rounded published percentages, not 44,702 divided by a presumed exact 64,000. Gini `0.4540` and the CLI's top-five 100% use the measured **subset** as their denominator. There is no observed zero for any of the other 53 leaves. The five estimates in the pilot and the [proper-name population lens](SC_H5_CORPUS_GINI_PARETO_2026-12-16.md) are separate, not extra counts to fill the gaps.

## What the four annotation sources can resolve

| Source | Unit / coverage | What the counts do not show |
| --- | --- | --- |
| Gita morphology | 9,091 distinct token keys; 815 have a compound tag: 759 single coarse/family labels, 56 slash alternatives | No tag here identifies an exact taxonomy leaf. The 8,276 blanks are not zeros for any subtype. |
| Sangram P4 | 120 cards with two linked passes: 56 exact leaf agreements, 17 family agreements, 23 coarse-only, 20 fine conflicts with shared coarse, 3 coarse conflicts, 1 unclear | The 240 pass rows are not 240 independent items. Unresolved rows cannot be distributed over leaves. |
| Sangram BV | 17 exemplars; all 17 IDs occur as agreed BV in P4 | This is a view of the same sample, not 17 additional observations. |
| Scharf | 32 released examples; 18 exact leaf, 9 above leaf, 5 with competing analyses withheld | These are examples, not an occurrence-frequency sample. Explicit alternatives in provenance are withheld even if the flag is clear. |

The [Scharf rights receipt](../samasacakra/top1000/data/scharf_rights_receipt.md) covers the released derivative, not republication of the underlying PDF. This note and the audit contain only aggregates, crosswalk labels, and links. The `N=725` selection stated in the plan was not reproduced: no immutable inclusion/exclusion list and deduplication contract were found for that pool. Even with such a list, coarse labels cannot supply an exact 58-leaf distribution. Do not combine these annotation samples, the Table 5 corpus, and possibly different SaCTI/NeCTI releases into one denominator.

## Reproduce offline

Use these public snapshots as **local inputs** in this order; use exact file bytes, not a parsed spreadsheet export:

1. [Gita TSV](https://github.com/gasyoun/kosha/blob/59944d8263b38c61ad4a27130facb4ef70859fc8/data/gita/gita_morphology_gold.tsv)
2. [Sangram P4 sample](https://github.com/gasyoun/SanskritGrammar/blob/2b9c30bd1e20e052ab1b32114b13cce58451c1ac/sangram/articles/tatpurusha/data/validation_sample.tsv)
3. [Sangram P4 annotations](https://github.com/gasyoun/SanskritGrammar/blob/2b9c30bd1e20e052ab1b32114b13cce58451c1ac/sangram/articles/tatpurusha/data/annotations_full.tsv)
4. [Sangram P4 verdicts](https://github.com/gasyoun/SanskritGrammar/blob/2b9c30bd1e20e052ab1b32114b13cce58451c1ac/sangram/articles/tatpurusha/data/validation_verdicts.tsv)
5. [Sangram BV exemplars](https://github.com/gasyoun/SanskritGrammar/blob/2b9c30bd1e20e052ab1b32114b13cce58451c1ac/sangram/articles/bahuvrihi/data/bahuvrihi_exemplars.tsv)
6. [Scharf released TSV](https://github.com/gasyoun/SamasaChakram/blob/9d36fe9294594e006f832fb91c66c11dca80efa8/samasacakra/top1000/data/scharf_gold.tsv)
7. [58-leaf taxonomy](https://github.com/gasyoun/SamasaChakram/blob/9d36fe9294594e006f832fb91c66c11dca80efa8/samasacakra/samasacakra-taxonomy.json)

```sh
python3 -B scripts/audit_sc_h5_gold.py GITA P4_SAMPLE P4_ANNOTATIONS P4_VERDICTS BV SCHARF TAXONOMY
python3 -B scripts/eval_samasachakram.py
python3 -B scripts/eval_samasachakram.py --json
```

The audit verifies all seven Git blob SHA-1 identities, pairs P4 by token ID and pass, checks label agreement against the verdicts, and emits counts only. The exact inputs were tested successfully; a wrong pinned input failed with exit 1 and no aggregate output. The evaluator's ordinary CLI labels its denominator explicitly; JSON results and the regenerated frequency page are byte-identical to the baseline. The 11 evaluator test functions passed under direct Python invocation (the pytest runner was unavailable).

This does not complete #195. It does not infer the remaining leaf counts, publish a 58-way Lorenz/Pareto curve, or evaluate new DepNeCTI/DharmaMitra predictions.
