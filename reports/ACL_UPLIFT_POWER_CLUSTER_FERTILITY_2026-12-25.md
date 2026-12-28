# ACL/ARR Uplift — Power/MDE, Clustered SEs & Indic Script Signature

_Generated: 25-12-2026 via `scripts/eval_acl_diagnostics.py` (stdlib stats core; optional `tiktoken` + `indic_transliteration` for subword fertility)_

- **Metric signature (`sacrebleu`-style, Post 2018):** `norm=NFC(non_nfc=0)|script=IAST+SLP1+Deva|zwj=0|zwnj=0|virama=preserved|tok=cl100k_base+o200k_base|stats=wilson95+miller2024_cse+card2020_mde`
- **Scope fence:** Diagnostic reporting uplift only for `A75` (EMNLP 2027 May ARR primary / WSC 2027 Sec. 19 fallback). Pre-existing pinned numbers, `ALL_STATES_HINT_HARM_BASELINE = 0`, `SC-H2 DEFER`, `DepNeCTI BLOCKED`, and `W5.1 PENDING_HUMAN_DATA` remain untouched.

## 1. Minimum Detectable Effect (MDE) & Statistical Power (Card et al., EMNLP 2020)

All MDEs assume two-sided **α = 0.05** and **80% power**. Small gold slices (`N=2–18`) can only detect large effects, quantifying why `W5.1` Sitting A (`N=50`) and Sitting B (`N≥20`, reference `N=34` for `d=0.50`) remain essential.

| Slice | Kind | N | Test | MDE Δp | MDE \|ρ\| | MDE paired d | Note |
|---|---|---:|---|---:|---:|---:|---|
| SC-H1 probe (all matched) | existing | 18 | 1-prop vs 0.50 | 0.309 | 0.632 | — | Underpowered for modest deltas; strong depth effect only |
| SC-H1 probe (d=1 stratum) | existing | 5 | 1-prop vs 0.50 | 0.485 | — | — | Ceiling/tiny stratum (Wilson CI spans ~0.57–1.00 at 5/5) |
| SC-H1 probe (d=2 stratum) | existing | 2 | 1-prop vs 0.50 | — | — | — | Descriptive only (N=2) |
| SC-H1 probe (d>=3 stratum) | existing | 11 | 1-prop vs 0.50 | 0.378 | 0.770 | — | Can only reliably detect ~38+ pp shift |
| SC-H6 non-tatpurusa | existing | 6 | 1-prop vs 0.50 | 0.464 | — | — | Wide bootstrap CIs; motivator for Sitting A N>=50 |
| SC-H7 bare->context EM | existing | 200 | paired McNemar (p_disc=0.270) | 0.103 | — | — | Observed delta=+0.210 (6 vs 48) |
| SC-H7 bare->context Harm | existing | 200 | paired McNemar (p_disc=0.030) | — | — | — | Observed delta=-0.030 (6 vs 0); no 80%-power MDE exists (difference cannot exceed p_disc) |
| Drumam OOD hints (compounds) | existing | 100 | 1-prop vs 0.50 | 0.138 | 0.285 | — | N=100 independent compounds (NOT 300 independent checks) |
| SC-H2 OOD (Gita->Non-Gita) | existing | 151 | 1-prop vs 0.70 bar | 0.107 | — | — | Non-Gita test slice (111+23+17) |
| Top-1000 vs SC-H12 (all) | existing | 1000 | 1-prop vs 0.65 | 0.043 | — | — | Well-powered for >=4.3 pp threshold margins |
| Sitting A: SC-H8 (prospective) | prospective | 20 | 1-prop vs 0.80 | 0.269 | 0.604 | — | PENDING_HUMAN_DATA; target kappa >= 0.80 |
| Sitting A: SC-H10 (prospective) | prospective | 15 | 1-prop vs 0.80 | 0.311 | 0.682 | — | PENDING_HUMAN_DATA; binary brackets vs ghost/II_START |
| Sitting A: HxH (prospective) | prospective | 50 | 1-prop vs 0.70 | 0.186 | 0.398 | — | PENDING_HUMAN_DATA; 2-arm N=50 vs N=50 MDE=0.275 |
| Sitting B: SC-H4/H9 (prospective) | prospective | 20 | paired t (N=20 learners) | — | — | 0.644 | PENDING_HUMAN_DATA; detects medium-large paired d only (0.644); N=34 for d~0.50 |
| Sitting B alt (N=34 learners) | prospective | 34 | paired t (N=34 learners) | — | — | 0.488 | Reference sample size for 80% power near d=0.49 |

## 2. Naive vs. Cluster-Robust SEs (Miller, 2024)

### 2.1 Drumam OOD Hints (`300` compound×node checks clustered into `100` compounds)

Each compound contributes 3 binary checks (ask_bv_role, check_avyayi, ask_dvandva). Because ask_dvandva always fires while check_avyayi never fires, within-compound correlation is negative (deff < 1) for coverage/agreement — proving why treating the 300 checks as i.i.d. Bernoulli trials misstates uncertainty.

| Metric | k / 300 | Mean | Naive SE | Clustered SE | DEFF | Naive Wilson 95% CI | Cluster Boot 95% CI |
|---|---:|---:|---:|---:|---:|---|---|
| `hinted` | 102 | 0.3400 | 0.0274 | 0.0047 | 0.029 | [0.2887, 0.3953] | [0.3333, 0.3500] |
| `agree_of_total` | 91 | 0.3033 | 0.0266 | 0.0117 | 0.194 | [0.2541, 0.3576] | [0.2800, 0.3267] |
| `ambig_of_total` | 11 | 0.0367 | 0.0109 | 0.0105 | 0.930 | [0.0206, 0.0645] | [0.0167, 0.0567] |
| `harm_of_total` | 0 | 0.0000 | 0.0000 | 0.0000 | 1.000 | [0.0000, 0.0126] | [0.0000, 0.0000] |

### 2.2 `SC-H7` DCS Sandhi Bench (`N=200` across `160` chapter files, `31` multi-item files, max `4`/file)

| Metric | Mean | Naive SE | File-Clustered SE | DEFF | Naive 95% CI | Cluster Boot 95% CI |
|---|---:|---:|---:|---:|---|---|
| `ctx_em` | 0.8650 | 0.0242 | 0.0242 | 0.995 | [0.8175, 0.9125] | [0.8159, 0.9113] |
| `ctx_first_acc` | 0.9100 | 0.0203 | 0.0196 | 0.932 | [0.8702, 0.9498] | [0.8691, 0.9479] |
| `ctx_harm` | 0.0050 | 0.0050 | 0.0050 | 1.004 | [-0.0048, 0.0148] | [0.0000, 0.0160] |
| `paired_delta_em` | 0.2100 | 0.0337 | 0.0337 | 1.003 | [0.1440, 0.2760] | [0.1435, 0.2772] |
| `paired_delta_harm` | -0.0300 | 0.0121 | 0.0120 | 0.986 | [-0.0537, -0.0063] | [-0.0573, -0.0096] |

**Epic-stratified check (`SC-H7`):**

| Epic | N | Files | Bare EM | Context EM [95% CI] | Δ EM | Context Harm |
|---|---:|---:|---:|---|---:|---:|
| Mahābhārata | 122 | 93 | 0.6393 | 0.8443 [0.7695, 0.8980] | +0.2049 | 0.0082 |
| Rāmāyaṇa | 78 | 67 | 0.6795 | 0.8974 [0.8105, 0.9471] | +0.2179 | 0.0000 |

### 2.3 `SC-H2` Frozen Gold (`N=100` across `4` source clusters)

With only G=4 source clusters, finite-cluster SE is heavily dominated by cross-genre BV share skew (gita vs sangram_p4/scharf/sangram_bv).

- Pooled BV share: **`0.4700`** · Naive SE `0.0502` · Source-clustered SE **`0.0855`** (DEFF `2.904`).
- Per-source breakdown: `gita`: `25/50` BV (`0.500`) · `sangram_bv`: `10/10` BV (`1.000`) · `sangram_p4`: `8/26` BV (`0.308`) · `scharf`: `4/14` BV (`0.286`)

## 3. Low-Resource Indic Script Audit & Tokenization Fertility

### 3.1 Unicode Normalization & Control Characters

| Dataset | Strings | Non-NFC | Non-NFD | Virāma | ZWJ | ZWNJ | Deva chars | Non-ASCII |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `taxonomy_ex_iast` | 58 | 0 | 49 | 0 | 0 | 0 | 0 | 123 |
| `taxonomy_ru_gloss` | 58 | 0 | 19 | 0 | 0 | 0 | 0 | 881 |
| `sc_h7_surface_iast` | 200 | 0 | 197 | 0 | 0 | 0 | 0 | 650 |
| `sc_h7_gold_members_iast` | 619 | 0 | 399 | 0 | 0 | 0 | 0 | 624 |
| `sc_h2_compound_iast` | 100 | 0 | 87 | 0 | 0 | 0 | 0 | 165 |
| `top1000_compound_iast` | 1000 | 0 | 861 | 0 | 0 | 0 | 0 | 1814 |
| `sc_h7_derived_deva` | 200 | 0 | 0 | 404 | 0 | 0 | 2998 | 2998 |

### 3.2 Byte & Subword Tokenization Fertility (honest script labels: `ru` = Russian gloss, NOT English)

| Sample | Words | B/word | B/char | Ch/word | `cl100k_base` tok/w | `o200k_base` tok/w |
|---|---:|---:|---:|---:| ---:| ---:|
| `taxonomy_58_iast` | 58 | 13.741 | 1.304 | 10.534 | 8.224 | 5.517 |
| `taxonomy_58_ru_gloss` | 146 | 12.315 | 1.965 | 6.267 | 3.904 | 2.815 |
| `sc_h7_200_iast` | 200 | 21.710 | 1.261 | 17.215 | 12.315 | 8.765 |
| `taxonomy_58_deva` | 58 | 27.534 | 2.985 | 9.224 | 10.879 | 5.172 |
| `taxonomy_58_slp1` | 58 | 10.121 | 1.000 | 10.121 | 5.379 | 4.948 |
| `sc_h7_200_deva` | 200 | 44.970 | 3.000 | 14.990 | 17.255 | 8.325 |
| `sc_h7_200_slp1` | 200 | 16.320 | 1.000 | 16.320 | 8.135 | 7.535 |

**Key fertility ratios:** `sc_h7_cl100k_base_deva_over_slp1` = `2.121×` · `sc_h7_cl100k_base_deva_over_iast` = `1.401×` · `tax_cl100k_base_deva_over_ru` = `2.787×` · `sc_h7_o200k_base_deva_over_slp1` = `1.105×` · `sc_h7_o200k_base_deva_over_iast` = `0.950×` · `tax_o200k_base_deva_over_ru` = `1.837×`

## 4. Input SHA-256 Manifest

| Input | Bytes | SHA-256 (prefix 16) |
|---|---:|---|
| `samasacakra/samasacakra-taxonomy.json` | 22439 | `04f756b014b46b6d` |
| `teaching-pack/example_pack_manifest.json` | 100586 | `7bd9bc4aa147f82c` |
| `docs/drumam/index.html` | 467948 | `921505251c8487dd` |
| `samasacakra/top1000/data/sc_h2_frozen_gold.tsv` | 14136 | `d5913365b5f8f7e6` |
| `samasacakra/top1000/data/sc_h7_dcs_sandhi_bench.tsv` | 26627 | `e8a7944433e17464` |
| `samasacakra/top1000/data/sc_h7_dharmamitra_snapshot.json` | 30296 | `ae30ef22a8356171` |
| `samasacakra/top1000/data/sc_h7_dharmamitra_context_snapshot.json` | 116809 | `c44d307ad2d8986a` |
| `samasacakra/top1000/data/top1000_typed.tsv` | 226020 | `d34cfbd3ac1d9016` |
| `samasacakra/jev-subtype-choice-results.json` | 27755 | `295d3e95647c55a1` |
| `samasacakra/sc_h6_deepseek_flash_results.json` | 9190 | `90499e48076001b7` |
| `samasacakra/sc_h6_qwen4_35b_results.json` | 7907 | `23de69ddcf34675e` |
| `samasacakra/sc_h6_nemotron_3_5_results.json` | 8261 | `a72074617f36d16a` |

## 5. Citation Verification Dossier

| Citation | ID | Check Date | Method | Status |
|---|---|---|---|---|
| [Card et al., EMNLP 2020](https://aclanthology.org/2020.emnlp-main.745/) — *With Little Power Comes Great Responsibility* | `2020.emnlp-main.745` | 2026-12-25 | Web/ACL Anthology metadata corroboration | **PASS** |
| [Miller, 2024](https://arxiv.org/abs/2411.00640) — *Adding Error Bars to Evals: A Statistical Approach to Language Model Evaluations* | `arXiv:2411.00640` | 2026-12-25 | Web/arXiv metadata corroboration | **PASS** |
| [Post, WMT 2018](https://aclanthology.org/W18-6319/) — *A Call for Clarity in Reporting BLEU Scores* | `W18-6319` | 2026-12-25 | Web/ACL Anthology metadata corroboration | **PASS** |

## 6. Caveats & Reproducibility

- Power formulas use standard asymptotic normal/Fisher-z approximations; for `mde_paired_d`, exact noncentral-*t* power at the reported values is `0.77–0.79` across `N=15–50` (verified against `scipy.stats.nct`). Exact small-sample Fisher MDEs are slightly larger at `N < 15`.
- `tiktoken` (`cl100k_base`, `o200k_base`) proxies modern GPT-family BPE fertility; open-weight Indic-adapted tokenizers (e.g., ByT5 UTF-8 byte tokens) behave proportionally to `B/word` above.
- Re-run: `python scripts/eval_acl_diagnostics.py --write`.

_Dr. Mārcis Gasūns_
