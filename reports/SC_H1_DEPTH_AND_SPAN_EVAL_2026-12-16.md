# SC-H1 & DepNeCTI Structural Evaluation Report (2026-12-16)

_Created: 16-12-2026 via `/acl-uplift codebase` (Shape 1 benchmark fit + Shape 2 field-standard metrics) · Owner: `gasyoun/SamasaChakram`_

Recomputable from committed data via:

```bash
python scripts/eval_samasachakram.py --all-probes
```

All probe figures below measure `human×model` agreement against single-curator Leitan-anchored gold labels (`N=18` matched gold-gallery compounds; `yatpadambhojasevarucisucimanasam` is in the `N=19` approved pack but outside the `N=18` probe file). Structural bracket-span metrics measure deterministic baselines against Leitan-anchored `human`-curated *Klammerdiagramm* ASTs (`N=19` approved examples in [`teaching-pack/example_pack_manifest.json`](../teaching-pack/example_pack_manifest.json)).

---

## 1. Benchmark Placement (DepNeCTI / SaCTI / DiffNeCTIS)

- **Coarse 4-class framing ([Krishna et al., WSSANLP 2016](https://aclanthology.org/W16-3701/)):** Maps all `58` *samāsacakra* leaf predictions onto the four canonical Pāṇinian macro-classes (*Avyayībhāva, Tatpuruṣa, Bahuvrīhi, Dvandva*) via `samasacakra/samasacakra-taxonomy.json`.
- **Nested span framing ([Sandhan et al., EMNLP 2023 Findings — DepNeCTI](https://aclanthology.org/2023.findings-emnlp.914/)):** Evaluates constituency spans extracted from `klammerdiagramm/*.json` ASTs using DepNeCTI's **Unlabeled Span Score (USS, micro-F1)** and **Exact Match (EM)** alongside **micro-F0.5** (consistent with SamasaChakram's precision-prioritized evaluation).
- **Generative nested parsing context ([Ray et al., EMNLP 2026 — DiffNeCTIS](https://aclanthology.org/2026.emnlp-main.2378/)):** Motivates evaluating both monotonic branching heuristics and LLM subtype confidence calibration across increasing constituent depth (`d >= 3`).

---

## 2. SC-H1 & SC-H11: Depth-Stratified Probe Accuracy & Calibration (`N=18`, `human×model`)

Hypothesis `SC-H1` (accuracy decays with `len(constituent_groups)`) is **confirmed across all four committed model families**, with positive Spearman $\rho$ between constituent depth and error rate in every family (`d=1`: `N=5`; `d=2`: `N=2`; `d>=3`: `N=11`).

| Model (`version`) | Channel | $\rho$ (depth vs. err) | `all` Acc / F0.5 (`N=18`) | `d=1` Acc (`N=5`) | `d=2` Acc (`N=2`) | `d>=3` Acc / F0.5 (`N=11`) | `d>=3` ECE | `Gate>=0.6` Cov / Prec (`N=18`) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `jev-1.13.0` | `human×model` | `0.5289` | `0.6111` (`11/18`) | `1.0000` (`5/5`) | `0.5000` (`1/2`) | `0.4545` (`5/11`) | `0.0509` | `0.6111` / `1.0000` |
| `nvidia/nemotron-3.5-lightning-30b-a3b` | `human×model` | `0.5289` | `0.6111` (`11/18`) | `1.0000` (`5/5`) | `0.5000` (`1/2`) | `0.4545` (`5/11`) | `0.4927` | `1.0000` / `0.6111` |
| `deepseek-flash` | `human×model` | `0.3401` | `0.5000` (`9/18`) | `0.8000` (`4/5`) | `0.5000` (`1/2`) | `0.3636` (`4/11`) | `0.5073` | `1.0000` / `0.5000` |
| `qwen/qwen4-35b-a3b` | `human×model` | `0.4501` | `0.3889` (`7/18`) | `0.8000` (`4/5`) | `0.5000` (`1/2`) | `0.1818` (`2/11`) | `0.7273` | `1.0000` / `0.3889` |

### `SC-H11` Calibration Read

- **Logprob-calibrated `jev-1.13.0`:** Keeps `Gate>=0.6` precision at `1.0000` across `d=1` (`5/5`), `d=2` (`1/1`), and `d>=3` (`5/5`), at the cost of abstaining on `6/11` (`54.5%`) of `d>=3` items (`coverage=0.4545`).
- **Generative JSON-confidence models (`deepseek-flash`, `qwen4-35b`, `nemotron-3.5`):** Never abstain (`Gate>=0.6` coverage `1.0000` across all `18` items), causing `d>=3` Expected Calibration Error (`ECE`) to jump to `0.4927–0.7273`. Self-reported JSON confidences are **unvalidated** as abstention signals on nested compounds.

---

## 3. 4-Class Macro Rollup & Confusion Matrices (`N=18`, `human×model`)

Mapping the 58 fine-grained leaves onto the 4 SaCTI macro-classes (`avyayibhava`: `1`, `tatpurusa`: `12`, `bahuvrihi`: `3`, `dvandva`: `2`) separates coarse typing from fine subtype collapse:

| Model (`version`) | Coarse Acc (`N=18`) | Coarse Macro-F1 | Dominant Error Mode (`human×model`) |
|---|---:|---:|---|
| `nvidia/nemotron-3.5-lightning-30b-a3b` | `0.8889` (`16/18`) | `0.8474` | Misses only `1` *bahuvrīhi* $\to$ *tatpuruṣa* and `1` *dvandva* $\to$ *tatpuruṣa*; remaining `5` errors are within-class subtype mismatches. |
| `deepseek-flash` | `0.7222` (`13/18`) | `0.4917` | `0/1` *avyayībhāva* and `1/2` *dvandva* collapsed to *tatpuruṣa*; within *tatpuruṣa* collapses toward *ṣaṣṭhī*. |
| `jev-1.13.0` | `0.6667` (`12/18`) | `0.6292` | `100%` on *avyayībhāva* (`1/1`) and *bahuvrīhi* (`3/3`); `5/12` *tatpuruṣa* misclassified (`1` $\to$ *avyayībhāva*, `2` $\to$ *bahuvrīhi*, `2` $\to$ *dvandva*), plus `1/2` *dvandva* $\to$ *tatpuruṣa*. |
| `qwen/qwen4-35b-a3b` | `0.6667` (`12/18`) | `0.4048` | `0/1` *avyayībhāva* ($\to$ *bahuvrīhi*), `1/3` *bahuvrīhi* (`1` $\to$ *tatpuruṣa*, `1` $\to$ *dvandva*). |

---

## 4. DepNeCTI-Aligned Bracket-Span Baselines (`N=19` approved *Klammerdiagramm* ASTs)

Each approved `klammerdiagramm/*.json` AST defines constituent token-index spans `(lo, hi)` (supporting binary brackets, mirrored blocks, flat *dvandva* bands, and directed joins). To avoid denominator artifacts from 2-token root spans `(0, 1)`, results are reported under **both** denominators:
- `all_spans`: all non-leaf constituent nodes including the compound root `(0, n-1)` (`66` spans across `N=19`), matching DepNeCTI **USS** convention.
- `internal_spans`: strictly internal brackets `(lo, hi) != (0, n-1)` (`47` spans across the `N=13` compounds with `n >= 3` tokens).

| Baseline | Stratum | Scope | `N` | TP / Gold Spans | Precision | Recall | F0.5 | USS (F1) | EM |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| `right_branching` | `all` | `all_spans` | `19` | `23/66` | `0.3286` | `0.3485` | `0.3324` | `0.3382` | `0.3158` |
| `right_branching` | `all` | `internal_spans` | `19` | `4/47` | `0.0784` | `0.0851` | `0.0797` | `0.0816` | `0.3158` |
| `right_branching` | `n=2` | `all_spans` | `6` | `6/6` | `1.0000` | `1.0000` | `1.0000` | `1.0000` | `1.0000` |
| `right_branching` | `n>=3` | `internal_spans` | `13` | `4/47` | `0.0784` | `0.0851` | `0.0797` | `0.0816` | `0.0000` |
| `right_branching` | `n>=4` | `internal_spans` | `10` | `4/45` | `0.0833` | `0.0889` | `0.0844` | `0.0860` | `0.0000` |
| `left_branching` | `all` | `all_spans` | `19` | `47/66` | `0.6714` | `0.7121` | `0.6792` | `0.6912` | `0.4211` |
| `left_branching` | `all` | `internal_spans` | `19` | `28/47` | `0.5490` | `0.5957` | `0.5578` | `0.5714` | `0.4211` |
| `left_branching` | `n=2` | `all_spans` | `6` | `6/6` | `1.0000` | `1.0000` | `1.0000` | `1.0000` | `1.0000` |
| `left_branching` | `n>=3` | `internal_spans` | `13` | `28/47` | `0.5490` | `0.5957` | `0.5578` | `0.5714` | `0.1538` |
| `left_branching` | `n>=4` | `internal_spans` | `10` | `26/45` | `0.5417` | `0.5778` | `0.5485` | `0.5591` | `0.0000` |

### Key Structural Findings & Caveats

1. **Right-branching semantic reading $\neq$ right-branching constituency:** Although *SamasaChakram* parses *pradhāna* right-to-left, pure `right_branching` recovers only **`4/47` (`8.5%`)** of internal brackets on `n>=3` compounds (`4` tail nodes of `uddama-leitan`, `0/43` across the remaining `12` multi-member compounds) and scores **`0/13` (`0.0000`) EM**.
2. **Monotonic heuristics fail completely on `n>=4` (`0/10` EM):** Even though `left_branching` outperforms `right_branching` (`0.5714` vs. `0.0816` internal USS) due to left-embedded modifier and *dvandva* blocks, **both** monotonic baselines score **`0.0000` EM (`0/10`)** on `n>=4` compounds (`N=10`), empirically motivating **DepNeCTI**-style non-monotonic nested parsing ([Sandhan et al., 2023](https://aclanthology.org/2023.findings-emnlp.914/), `96.21–96.35` USS / `63.92–79.85` EM on NeCTIS).
3. **Unvalidated-instrument & corpus-skew caveats:** `N=19` approved teaching-pack compounds are a curated pedagogical gallery skewed toward complex 4–10 token examples (`10/19` have `n>=4`), not an i.i.d. corpus sample; raw USS/EM numbers here are diagnostic baselines for the pack rather than a direct leaderboard comparison against NeCTIS test splits.
