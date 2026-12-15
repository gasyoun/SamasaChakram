# Type-prior probe (SC-H2 redo): per-stem1 TP/BV prior for `ask_bv_role` hints

_Date: 15-12-2026 · Issue: #161 · Script: `scripts/eval_prior_ablation.py --probe-gita` · Sidecar: `reports/type_prior_probe_15-12-2026.json`_

**Verdict: DEFER** — no abstention gate variant meets the predeclared wiring bar
(support ≥ 3, majority ≥ 0.7, coverage ≥ 30%, answered accuracy ≥ 90%, gains > harms),
and the canonical‑words simulation is net‑negative ungated. No hint wiring shipped.
The follow‑up is gold growth and stem‑normalisation alignment, not threshold tuning
(same lesson as the Jev probe, 24‑09‑2026: 61.1% leaf accuracy DEFER).

## Question

Can a per‑stem1 tatpuruṣa/bahuvrīhi prior (the `ask_bv_role` branch: yes → bahuvrīhi,
no → karmadhāraya/tatpuruṣa) be wired into drumam hints as an abstention‑gated
suggestion, the way channel 2 of the dataset‑reuse plan proposes?

## The committed probe was vacuous (defect recorded)

`scripts/eval_prior_ablation.py` as committed cannot answer that question:

- `load_priors` aggregates `base_productivity.tsv` counts by `(base, role)` where
  `role` is **positional** (`pūrvapada`/`uttarapada` — no‑gold run: 106 entries,
  99 bases, roles `['pūrvapada', 'uttarapada']`), while the TP/BV scoring looks up
  class roles (`tatpurusa`/`bahuvrihi`). Both scores are therefore always 0, the
  prior prediction always ties to the tatpuruṣa baseline, and gains/harms are
  structurally 0. `base_productivity.tsv` intentionally carries no per‑compound
  type label (ADR 0002), so no class prior can be recovered from it.
- Its `--gold` mode needs a frozen stem1/stem2/gold_class TSV that does not exist
  in-tree.

The probe added here (`--probe-gita`) keeps the legacy modes documented and
implements the holdout design below.

## Data

- Gold: kosha `data/gita/gita_morphology_gold.tsv` (sha256 in sidecar), rows with
  class ∈ {tatpurusa, bahuvrihi}: 756 rows → **580 compounds** after dedupe by lemma
  (2 lemmas with mixed classes dropped; slash‑ambiguous rows excluded upstream).
  Split: seeded (20261215) stratified 80/20 → train 464, test 116
  (67 tatpurusa / 49 bahuvrihi). Baseline (always tatpurusa) accuracy on test: **57.76%**.
- Prior: per‑stem1 class counts from the train split only (stem1 = first
  hyphen‑segment of the gold lemma). 32.8% of test compounds have a stem1 unseen
  in train (abstain even ungated).

## Results (holdout)

| support ≥ | majority ≥ | answered | coverage | acc answered | gains | harms | McNemar χ² |
|---|---|---|---|---|---|---|---|
| 1 (ungated*) | 0.0 | 78 | 0.672 | 0.8205 | 23 | 7 | 7.5000 |
| 1 | 0.6 | 73 | 0.629 | 0.8356 | 21 | 5 | 8.6538 |
| 1 | 0.7 | 63 | 0.543 | 0.8571 | 18 | 3 | 9.3333 |
| 3 | 0.6 | 47 | 0.405 | 0.8085 | 12 | 4 | 3.0625 |
| 3 | 0.7 | 37 | 0.319 | **0.8378** | 9 | 2 | 3.2727 |
| 3 | 0.8 | 35 | 0.302 | 0.8286 | 9 | 2 | 3.2727 |
| 5 | 0.7 | 18 | 0.155 | 0.8889 | 2 | 0 | 0.5000 |
| 5 | 0.8 | 16 | 0.138 | 0.8750 | 2 | 0 | 0.5000 |

\* Ungated still requires the stem1 to appear in train. The prior signal is real
(McNemar χ² = 7.5 ungated, p ≈ 0.006) but no variant reaches the predeclared
90% answered accuracy at ≥30% coverage: the best coverage‑passing gate (3, 0.7)
answers 83.8% correctly; the most accurate gates (support ≥ 5) cover only ~15%.

## Canonical simulation (circularity/harm guard)

Same prior trained on the full gold, evaluated on stemmed canonical clickthrough
words (n=152; TP/KD side vs BV side from `CANONICAL_DB` keys, stem1 from
`KNOWN_SPLITS`/`ATTESTED_SPLITS`):

- Ungated: accuracy 0.7556, **gains 4, harms 11** — net negative. All 11 harms are
  tatpuruṣa‑side words predicted bahuvrīhi, driven by Gita stem skews that do not
  transfer to the textbook canon: `mahā` (Gita 5 BV : 2 TP) flips `mahārājaḥ`,
  `mahāvīraḥ`; `a` (11 BV : 6 TP) flips nañ‑tatpuruṣa examples `abrāhmaṇaḥ`,
  `ajñānam`, `akāraṇam`.
- Gated (support ≥ 3, majority ≥ 0.7): answered 19/152 (12.5%), accuracy 0.8947
  (gains 4, harms 2) — still below the bar and far too sparse to wire.

## `top1000_typed.tsv` cannot supply node priors (checked)

Aggregating `decision_path` + `type_fine` from top1000 hits a wall: the typed set
contains **zero bahuvrihi rows** (type_coarse ∈ {tatpurusa 972, karmadharaya 18,
unknown 10}; `type_fine` has no BAHUVRĪHI label; `ask_bv_sub` appears in 0 of 1,000
paths — every compound answers No at `ask_bv_role`). Per‑node prior tables built
from it would be degenerate at exactly the node channel 2 targets. A BV‑positive
typed corpus at scale does not exist in this repo today.

## Verdict and follow-ups

**DEFER.** No `ask_bv_role` prior wiring. What would change the verdict:

1. **Gold growth, not threshold tuning** (Jev precedent): a BV‑positive typed set
   beyond the Gita (e.g. DCS compounds typed bahuvrīhi at scale), so per‑stem1
   counts are not register‑skewed.
2. **Stem normalisation alignment**: Gita lemma first‑segments vs `KNOWN_SPLITS`
   stems differ in sandhi/vowel‑length realisations (`a` vs `an`, `mahā` splits);
   the canonical sim shows this mismatch alone flips textbook words.
3. Re‑run this exact probe (same predeclared bar, sidecar sha‑pinned) on the
   grown gold; wire only the `ask_bv_role` node, abstention‑gated, behind the
   locked clickthrough zero‑harm baselines.

Reproduce: `python scripts/eval_prior_ablation.py --probe-gita --out-json reports/type_prior_probe_15-12-2026.json`
(needs `../kosha/data/gita/gita_morphology_gold.tsv`; sha256 recorded in the sidecar).
