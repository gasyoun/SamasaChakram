# Type-prior probe, round 2 (GTD ZM7): extra gold + stem normalisation

_Date: 16-12-2026 · Row: ZM7 · Predecessor: reports/TYPE_PRIOR_PROBE_15-12-2026.md (DEFER) · Script: `scripts/eval_prior_ablation.py` · Sidecar: `reports/type_prior_probe_16-12-2026.json`_

**Verdict: DEFER (unchanged)** — no abstention-gate variant meets the predeclared wiring bar
(support ≥ 3, majority ≥ 0.7, coverage ≥ 30%, answered accuracy ≥ 90%, gains > harms) on the
grown gold. `ask_bv_role` wiring stays undone; thresholds were not the lever (Jev precedent).

## What this round did

### 1. "DCS bahuvrihi at scale" — checked, not obtainable in this estate

| Candidate | Probe | Why it cannot supply typed BV |
|---|---|---|
| `dcs-conllu` (local clone, 252 MB, 557 files, Mahābhārata + Rāmāyaṇa) | 251,944 tokens, only **532 rows carry a DEPREL** | Morphology only (LemmaId, gender, Case=Cpd). Bahuvrīhi is an external-referent test (does the whole agree with an outside head?) and needs syntax; with no dependency parse the type is not derivable. |
| `VisualDCS/derived-data/Kompozity/cmps.csv` (the 401,478-split pool kosha's trainer cites) | directory absent in the local VisualDCS clone; kosha's own contract: split-only, "**no verified type**" so never used for `identify` | Splits without type. |
| `top1000_typed.tsv` | type_coarse: tatpurusa 972, karmadharaya 18, unknown 10, **0 bahuvrīhi** (15-12 report §`top1000_typed.tsv`) | Degenerate at exactly the BV node. |

So the growth below uses every typed source that does exist; a DCS-typed derivative or a
hand-typed BV set would be needed to reach "at scale". The script keeps the door open:
any such TSV can be added to `load_extra_gold()`.

### 2. Extra gold (`--with-extra-gold`)

Sources, all committed in this repo: `samasacakra/top1000/data/scharf_gold.tsv`
(Scharf 2003 Ramopakhyana compound gold), `drumam/src/trainer_data.js` TYPE_QUESTIONS,
`data/systema_samasa_pack.json`. Only rows whose type maps onto the probe's binary
(tatpuruṣa / bahuvrīhi) are taken; karmadhāraya, dvandva and avyayībhāva rows are skipped
because `ask_bv_role` is a TP-vs-BV branch. Group `en`/`ru` entries are English/Russian
teaching parallels, not Sanskrit gold, and are excluded.

Result: 51 candidate rows → **27 added (21 TP · 6 BV), 24 duplicates dropped** against the
Gita gold and against each other. Gold pool 580 → **607 compounds**. Added BV stems:
`pītāmbara`, `abhārya`, `cakrapāṇi`, `nirjitakāma`, `dīrghabāhu`, `gataprāṇa`.

### 3. Stem normalisation (`--stem-norm`, default since this round)

One function on BOTH sides (gold first-segments and KNOWN_SPLITS/ATTESTED_SPLITS stems):
gloss parentheses stripped · visarga/anusvāra residue dropped · `an` → `a` (nañ) ·
stem-final nasal elided when >3 chars remain (`rājan` → `rāja`, `ātman` → `ātma`, but
`man` stays `man`).

Variants were measured, not assumed (A gloss+visarga only · B + `an`→`a` · C nasal at len>2 ·
D nasal at len>3): C raised canonical harms 11 → 13; **D is the only variant that improves
without adding harms**, so D is what shipped.

## Results (same predeclared bar)

Best bar-relevant gate (support ≥ 3, majority ≥ 0.7):

| config | answered | coverage | acc answered | gains | harms | bar met |
|---|---|---|---|---|---|---|
| 15-12 (raw, Gita only) | 37 | 0.319 | 0.8378 | 9 | 2 | no (acc < 90%) |
| stem-norm, Gita only | 37 | 0.319 | 0.8378 | 9 | 2 | no (acc < 90%) |
| + extra gold, stem-norm | 34 | 0.279 | 0.8235 | 5 | 1 | no (coverage < 30%, acc < 90%) |

Ungated prior on the grown pool: answered 69, acc 0.7391, gains 19, harms 9 (baseline
always-tatpuruṣa on this test split 0.5820). The merged set does not tighten majorities:
more BV examples from teaching sets lower precision rather than raise it.

Canonical simulation (circularity/harm guard, n=152 textbook words):

| config | ungated acc | ungated gains/harms | gated(3,0.7) answered | gated acc |
|---|---|---|---|---|
| 15-12 raw | 0.7556 | 4 / 11 | 19 | 0.8947 |
| stem-norm | **0.8000** | 4 / 11 | 29 | **0.9310** |
| + extra gold, stem-norm | **0.8382** | 4 / 11 | 32 | **0.9375** |

Stem alignment is a real improvement on the canonical side (accuracy up, harms flat), but the
holdout bar is what gates wiring and it is still not met.

## Decision and next lever

- **No `ask_bv_role` wiring.** The abstention-gated suggestion behind locked zero-harm
  baselines remains conditional on PASS.
- What would change the verdict: a BV-typed corpus at scale with a different register than
  the epic Gita gold (or a hand-typed BV set with stem1 splits), not threshold tuning.
- Advisory for a future round: a deactivate→edit→reactivate cycle in n8n is out of this
  probe's scope; here the question is the type prior only.

Reproduce:

```sh
python scripts/eval_prior_ablation.py --probe-gita ../kosha/data/gita/gita_morphology_gold.tsv --no-stem-norm   # 15-12 numbers
python scripts/eval_prior_ablation.py --probe-gita ../kosha/data/gita/gita_morphology_gold.tsv --stem-norm
python scripts/eval_prior_ablation.py --probe-gita ../kosha/data/gita/gita_morphology_gold.tsv --with-extra-gold --stem-norm \
    --out-json reports/type_prior_probe_16-12-2026.json
```
