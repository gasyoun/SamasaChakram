# Top-1000 typed samāsa compounds

Mode: **live** (batched JEV, 10 compounds/request; **frozen legacy snapshot**) · Source: DCS Kompozity +
word_frequency_norm.txt + lemma_frequency.tsv (CC BY 4.0).

Validation (60 H989 holdout): coverage 1.000, coarse accuracy
0.733, unknown rate 0.000 (equals H989 *tatpuruṣa* majority baseline 44/60). Kill-gate (≥0.70):
PASS.

Ranking: 348 measured compound-surface frequencies;
652 member-frequency proxies (NOT attested compound
frequency). Types are classifier outputs, not corpus annotations (FINDINGS §449).

CAVEAT: the 60-item gold and its few-shot examples come from Sangram P4 (H989),
a tatpuruṣa-only pilot. The measured 0.733 accuracy and the heavily tatpuruṣa-skewed
type distribution (`972 tatpurusa / 18 karmadharaya / 10 unknown / 0 bahuvrihi / 0 dvandva / 0 avyayibhava`)
reflect that biased gold; they are NOT a balanced estimate of accuracy across classes.
Do not read the column as a corpus type-frequency claim.

W3.1/W3.2 Rebaseline & Agreement Audit (16-12-2026): `rules.json` and `check_rules.py`
now track live `docs/drumam/index.html` (`15` nodes, `8` `ask_km_type` options, `27` numerals,
`40` clean preverbs minus `an-`). Pure offline `classify()` covers `0/1000` without LLM answers
(`ask_dvandva` / `check_avyayi` semantic gates), so this frozen table is retained under its schema
gate while [`reports/W3_1_2_TOP1000_DRUMAM_AUDIT_2026-12-16.md`](../../../reports/W3_1_2_TOP1000_DRUMAM_AUDIT_2026-12-16.md)
documents every divergence against Drumam `CANONICAL_DB` (`2/5` coarse agree, `macro_f1 = 0.2857`),
external multi-source gold (`N=14` unique, `coarse_accuracy = 0.7857 == majority`, `macro_f1 = 0.2933`),
and Drumam JS deterministic signals (`10` failed-chunk unknowns `#531–540`, `37` single-stem duplicate
non-compounds, `15` clause chunks >=5 members, `atharvāṅgirasaḥ` circular trainer import).
