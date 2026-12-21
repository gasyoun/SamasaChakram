# Top-1000 provenance verification - 2026-12-21

Verdict: **VERIFIED** · manifest sha256 pin: OK

| metric | value |
|---|---|
| published rows (TSV) | 1000 |
| derived rows (deterministic prefix) | 1000 |
| matched rank/compound/members/freq | 1000 |
| published-only ranks | none |
| basis counts derived | measured=348 lemma_proxy=652 |
| gold/fewshot/holdout | 120/60/60 |

The live-JEV tail (type predictions, validation kill-gate) is not
re-derivable offline; see samasacakra/top1000/PROVENANCE.md.

```json
{
  "cmps.csv": "68d542bff8b6ccf3677dcf4349da3a9e35a5688782a6d7ec56f7838360a94b53",
  "word_frequency_norm.txt": "7a260bf45324d5df55bed4eefb5152d33ae7141855a03e4b634b0e05be85280d",
  "lemma_frequency.tsv": "c07f6a0229067267d2bf18ba79f43f5081f05fef8875a352cc18f5e157ceccef",
  "gold_base": "dir:annotations_full.tsv=da2481849eb73e607d80269cdc6593ce05cd82459d27b5e781b2b7e617e3af17,validation_sample.tsv=948416b115281f1a5f6eca924f2912abd6aa0c8d3554b59fd01f236e28de5b67,validation_verdicts.tsv=7e89aff90abde04e96857ef984b1a2d691ddb3fb24cfca56217d4e737ec2def2"
}
```
