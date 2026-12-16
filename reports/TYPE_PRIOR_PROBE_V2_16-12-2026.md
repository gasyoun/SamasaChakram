# Type-prior probe v2 (ZM7): grown gold + stem normalisation — verdict DEFER again

_Date: 16-12-2026 · Issue: #169 · GTD: ZM7 · Script: `scripts/eval_prior_ablation.py --probe-grown` · Sidecar: `reports/type_prior_probe_v2_16-12-2026.json`_

**Verdict: DEFER (again).** With the BV-positive gold grown as far as any local
source allows (691 compounds) and stem normalisation applied, no gate variant
meets the unchanged predeclared bar (support ≥ 3, majority ≥ 0.7, coverage ≥ 30%,
answered accuracy ≥ 90%, gains > harms). The best coverage-passing gate answers
80.0%; the gate that reaches 90.3% covers only 22.5%. No hint wiring shipped.
The stem1-only feature has hit its ceiling — more labels of the same kind will
not move this bar.

## Census: where BV type labels exist (checked 16-12-2026)

| Source | BV labels | Verdict |
|---|---|---|
| DCS corpus (`dcs_full.sqlite`, 5,688,416 tokens) | none | EM4 hard: DCS carries **no** compound-type label (`feat_case='Cpd'` marks members only, 841,052) — H989 scout |
| Kompozity `cmps.csv` (VisualDCS, 401,478 member breakdowns) | none | `surface; split` only — splits at scale, zero type column |
| SanskritGrammar Concordance workbooks | Gita only | `Gita.xlsm` is the sole concordance; no sibling texts |
| `top1000_typed.tsv` | 0 BV rows | `ask_bv_sub` in 0/1000 paths (v1 finding) |
| Sangram tatpurusha pilot, pass A (H989) | 18 BV / 94 TP / 7 DV / 1 unclear | usable: 120 compounds, surfaces + vigraha |
| Sangram bahuvrihi exemplars (SG-WF-009) | 17, all BV | all token-ids already inside the pilot pass — 0 new compounds |
| kosha `gita_morphology_gold.tsv` | 265-ish BV of 580 | v1 gold, unchanged |

SG-WF-009's own coverage doc states the structural reason: bahuvrīhi is
exocentric — the referent lies outside the compound, so TP-vs-BV is **not
identifiable from internal structure** (stem1 included) without external
semantics/syntax. That is the ceiling this probe keeps hitting.

## Grown gold v2

- Gita 580 + Sangram pass-A binary 112, merged by normalised surface key:
  **691 compounds** (1 same-gold duplicate dropped, 0 conflicts).
  Classes: tatpurusa 426 / bahuvrihi 265 (38.3% BV, vs 42% in Gita-only —
  the pilot sample is TP-heavy). Split: seeded (20261215) stratified 80/20 →
  train 553 / test 138. Baseline (always tatpurusa): 61.59%.
- Stem normalisation (identical on train/test/canonical): first hyphen
  segment; strip one trailing -ḥ/-ṃ (or ascii -m, len>3); final ā/ī/ū → a/i/u;
  nañ `an`→`a`. Measured effect on canonical stems: 9/152 changed
  (`mahā`→`maha` etc.), all matched symmetrically — normalisation was
  coverage-neutral here because v1 harms were exact-match stems flipped by
  class skew, not normalisation misses.

## Results (holdout, same grid/bar as v1)

| support ≥ | majority ≥ | answered | coverage | acc answered | gains | harms | McNemar χ² |
|---|---|---|---|---|---|---|---|
| 1 (ungated*) | 0.0 | 91 | 0.659 | 0.7912 | 20 | 9 | 3.4483 |
| 1 | 0.6 | 87 | 0.630 | 0.7931 | 19 | 9 | 2.8929 |
| 1 | 0.7 | 78 | 0.565 | 0.7692 | 19 | 9 | 2.8929 |
| 3 | 0.6 | 59 | 0.428 | 0.8305 | 14 | 5 | 3.3684 |
| 3 | 0.7 | 50 | 0.362 | **0.8000** | 14 | 5 | 3.3684 |
| 3 | 0.8 | 31 | 0.225 | 0.9032 | 7 | 0 | 5.1429 |
| 5 | 0.7 | 34 | 0.246 | 0.8235 | 5 | 3 | 0.1250 |
| 5 | 0.8 | 22 | 0.159 | 0.8636 | 1 | 0 | 0.0000 |

\* Ungated still requires the normalised stem1 to appear in train. Vs v1
(Gita-only): the (3, 0.7) gate *dropped* 83.8% → 80.0% despite +19% data —
pilot compounds are textbook-hard cases where stem1 genuinely does not
determine type. The (3, 0.8) gate reaches the 90% accuracy line (90.3%,
7/0) but at 22.5% coverage, below the 30% bar. No variant passes.

## Canonical simulation (unchanged protocol)

Full-train prior on stemmed canonical clickthrough words (n=152), stems
normalised: ungated accuracy 0.7660, gains 4 / harms 11 (identical harm set
to v1 — `mahā`/`a-` register skews); gated (3, 0.7): 19 answered, 89.47%,
gains 4 / harms 2 — byte-identical outcome to v1. Wiring would still mislead
the tree's own textbook words. `wiring_recommended=false` in the sidecar.

## Verdict and follow-ups

**DEFER stands.** ZM7's prescribed work (grow gold → normalise stems →
re-run same probe/bar) is complete; the row closes on this evidence. What
would change the verdict is a *different feature*, not more stem1 counts:

1. **Head/uttarapada + vigraha-pattern features** (BV vigrahas end in
   `yena/yasya saḥ`-type external-referent patterns — visible in the pilot
   annotations themselves), i.e. classify from the analysis pattern, not
   the first member alone.
2. External-referent semantics (SG-WF-009's C6 gap) — a programme of its
   own, not a probe tweak.

## Addendum (16-12-2026, merge of parallel PR #168)

A parallel session landed #168 (`--probe-multisource`: pool N=725 incl.
Scharf gold, stem1+stem2 backoff, OOD Gita→non-Gita regime, frozen-100 CV
in-tree) while this probe ran — a dual execution of the same ZM7 question.
Salvage merged both modes into one script (this `--probe-grown` + their
`--probe-multisource`/`--gold` frozen modes, their test suite green).
Verdicts concur: **DEFER**. Their richer evidence strengthens it —
in-distribution stem1+stem2 passes the bar (93.22% @ 40.7%) but OOD fails
(79.17%, gains 1 < harms 5) and the canonical sim fails for the backoff
feature (gains 2 < harms 4); only sparse raw-stem1 (3, 0.7) is harm-free on
canonical words (19/152, 100%). This report's unique contribution remains
the source census (EM4/Kompozity/Concordance dead-ends) and the stem1-only
normalisation measurement. Neither probe wires anything.

Reproduce: `python scripts/eval_prior_ablation.py --probe-grown --out-json reports/type_prior_probe_v2_16-12-2026.json`
(needs `../kosha/data/gita/gita_morphology_gold.tsv` and
`../SanskritGrammar/sangram/articles/{tatpurusha,bahuvrihi}/data/*`;
all four input sha256s pinned in the sidecar). V1 remains reproducible via
`--probe-gita` (unchanged output verified).
