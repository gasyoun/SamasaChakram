_Created: 10-12-2026 · Last updated: 23-12-2026 (W4.2 truth pass, #198)_

# SamasaChakram Research Agenda & Methodology Memo

## 1. Executive Summary (Re-baselined 16-12-2026)

Seven registered empirical hypotheses (`SC-H1`, `SC-H6`, `SC-H11`, `SC-H2`, `SC-H12`, `SC-H7`, `SC-H3`) and the `W3.1`–`W3.3` dataset audits are now executed and documented. This re-baseline moves resolved hypotheses into an adjudicated ledger, prunes `SC-H13` (metric ceiling / underpowered), re-targets `SC-H5` onto valid ground-truth inputs, and concentrates remaining work into three tracks:

1. **[P1 — Validated Corpus Skew (`SC-H5`, Plan Unit A3)]** Replace the `10`-entry placeholder in `evaluate_corpus_gini()` and re-target `SC-H5` away from unvalidated `top1000_typed.tsv` (`W3.1/W3.2`: `816/1000` collapse into `ṣaṣṭhī` or `dvitīyā`, `macro_f1 = 0.2857–0.2933`) onto validated subtype-annotated gold pools (`N=725` 4-source gold pool + Kulkarni & Kumar 2013 Table 5 / SaCTI/NeCTI mapped to the 58 wheel leaves), publishing a Lorenz/Pareto view in [`docs/chastotnosti/`](https://github.com/gasyoun/SamasaChakram/tree/main/docs/chastotnosti).
2. **[P2 — Human-Gated Track (`SC-H8`, `SC-H10`, `SC-H4`, `SC-H9`)]** Consolidate human validation into two explicit sittings: (a) an expert double-annotation sitting covering `SC-H8` ($N=20$), `SC-H10` ($N=15$), and [`samasacakra/DATASHEET.md`](https://github.com/gasyoun/SamasaChakram/blob/main/samasacakra/DATASHEET.md) §6 `human×human` $\kappa/\alpha$ ($N \ge 50$), and (b) learner-cohort trials ($N \ge 20$) for `SC-H4` and `SC-H9`.
3. **[P2 — Drumam Audit & Policy Prep (Plan Unit A6)]** Agent prep completed (`PR #187` for `W1.1`; `DRUMAM_SEMANTIC_HINT_POLICY_17-12-2026.md` + `W1_2_3_A6_DVIGU_AND_POLICY_REVIEW_2026-12-17.md` for `W1.2`/`W1.3`); awaiting MG review-sheet rulings on `@DECIDE-A`..`J` (`W1.1` uncovered `§§` / 3 editorial drafts / 18 withheld leaf plates, `W1.2` `D-6`, `W1.3` `D-2`–`D-4`).

---

## 2. Resolved / Adjudicated Hypotheses (15–16 Dec 2026)

| ID | Hypothesis | Verdict | Key Empirical Findings & Denominators | Primary Artifact |
| :--- | :--- | :--- | :--- | :--- |
| **`SC-H1`** | Branching-Depth vs. Subtype Accuracy Decay | **`CONFIRMED`** | Across 4 model families (`N=18` matched gallery compounds, `human×model`), error rises with depth ($\rho = 0.3401\text{–}0.5289$; `d=1` [`N=5`]: `0.8000–1.0000`, `d>=3` [`N=11`]: `0.1818–0.4545`). On `N=19` approved *Klammerdiagramm* ASTs, monotonic baselines score `0.0000` EM (`0/10`) on `n>=4` (`right_branching` `0.0816` vs. `left_branching` `0.5714` internal USS), motivating DepNeCTI. | [`reports/SC_H1_DEPTH_AND_SPAN_EVAL_2026-12-16.md`](https://github.com/gasyoun/SamasaChakram/blob/main/reports/SC_H1_DEPTH_AND_SPAN_EVAL_2026-12-16.md) |
| **`SC-H11`** | Confidence-Gated Calibration Transfer Across Depths | **`PARTIAL` (Split by Calibration Type)** | Logprob-calibrated `jev-1.13.0` retains `Gate>=0.6` precision `1.0000` at $d \ge 3$ (`5/5`) by abstaining on `6/11` (`54.5%`). Generative JSON-confidence models (`deepseek-flash`, `qwen4-35b`, `nemotron-3.5`) never abstain (`coverage=1.0000`) and exhibit `d>=3` `ECE = 0.4927–0.7273`. | [`reports/SC_H1_DEPTH_AND_SPAN_EVAL_2026-12-16.md`](https://github.com/gasyoun/SamasaChakram/blob/main/reports/SC_H1_DEPTH_AND_SPAN_EVAL_2026-12-16.md) |
| **`SC-H6`** | Cross-Family LLM Agreement on Compound Subtypes | **`CONFIRMED`** | Across 4 families (`jev-1.13.0`, `deepseek-flash`, `qwen4-35b`, `nemotron-3.5`) on `N=18` gold compounds, `0/6` `model×model` pairs reach $\kappa \ge 0.65$ on non-*tatpuruṣa* classes (`0.1176–0.6250`; 4-rater Krippendorff's $\alpha = 0.3664$). | [`reports/SC_H6_CROSS_FAMILY_AGREEMENT_2026-12-15.md`](https://github.com/gasyoun/SamasaChakram/blob/main/reports/SC_H6_CROSS_FAMILY_AGREEMENT_2026-12-15.md) |
| **`SC-H2`** | Type-Order Priors Improve Nested Disambiguation | **`DEFER` (Locked Out of `drumam/`)** | On frozen `N=100` [`sc_h2_frozen_gold.tsv`](https://github.com/gasyoun/SamasaChakram/blob/main/samasacakra/top1000/data/sc_h2_frozen_gold.tsv) + `N=725` 4-source gold pool, `norm_s1_s2` passes 80/20 (`93.22% @ 40.7%`, `+0.3672 F0.5`) yet fails OOD (`Gita -> Non-Gita` `79.17%`, `1 gain < 5 harms`) and canonical simulation (`87.10%`, `2 gains < 4 harms`). | [`reports/SC_H2_MULTISOURCE_PRIOR_ABLATION_2026-12-16.md`](https://github.com/gasyoun/SamasaChakram/blob/main/reports/SC_H2_MULTISOURCE_PRIOR_ABLATION_2026-12-16.md) |
| **`SC-H12`** | Lexicon-to-Corpus Density (Compositional vs. Lexicalized) | **`SUPPORTED`** | `672/1000` (`0.6720` > `0.65` threshold) of frozen `top1000_typed.tsv` compounds are absent as exact-form standalone headwords in Cologne MW/PWG exports, with a sharp length gradient (`2`-member `0.5466` [`393/719`], `3`-member `0.9910` [`221/223`], `4+` `1.0000` [`58/58`]); secondary `dcs_cdsl_xref.tsv` lens matches `71/1000` (`71/71` `in_cdsl=1`). | [`reports/SC_H12_LEXICON_DENSITY_2026-12-16.md`](https://github.com/gasyoun/SamasaChakram/blob/main/reports/SC_H12_LEXICON_DENSITY_2026-12-16.md) |
| **`SC-H7`** | Compound-Boundary (Sandhi-Split) Segmentation Accuracy (`Re-scoped`) | **`MIXED` (Architecture-Dependent)** | On frozen `N=200` sandhied `dcs-conllu` compounds (`80` `m=2`, `40` `m=3`, `80` `m>=4`): `drumam_once` **confirms** decay (`F0.5`: `0.8376` $\to$ `0.5644`; `EM`: `0.5750` $\to$ `0.0000`), `drumam_rec` hits `49.5%` harm, and remote DharmaMitra ByT5 (`unsandhied`) **refutes** F0.5 decay (`e2e`: `0.8717` $\to$ `0.9031` due to `18.8%` vs `6.2%` bare-token API errors; `valid` `N=168`: `0.9170` $\to$ `0.9152` F0.5, while `Harm` doubles `4.6%` $\to$ `9.3%`). | [`reports/SC_H7_SANDHI_SPLIT_2026-12-16.md`](https://github.com/gasyoun/SamasaChakram/blob/main/reports/SC_H7_SANDHI_SPLIT_2026-12-16.md) |
| **`SC-H3`** | Exact-Word vs. Family-Illustration Linkage Gap (`Unit A4` + Month-2 B1/B2) | **`CONFIRMED` / `DONE`** | Replacing all `9` proxy links (`8/17 = 0.4706`) with exact-word renders (`26/58` in A4), adding Month-2 batch 1 (`PR #219`, `+17` plates → `43/58`), and Month-2 batch 2 (`+15` plates incl. nested `bhavanetrajanmā`) reaches **`58/58`** (`precision = 1.0000`, `recall = 1.0000`, `F0.5 = 1.0000`, `0` proxies, `70` pack examples: `37 approved / 33 withheld`). | [`reports/SC_H3_WHEEL_COVERAGE_A4_2026-12-16.md`](https://github.com/gasyoun/SamasaChakram/blob/main/reports/SC_H3_WHEEL_COVERAGE_A4_2026-12-16.md) |
| **`SC-H5`** | Corpus Frequency vs. Taxonomy Granularity Mismatch (`Unit A3`) | **`DONE` (`#209`/`#221`)** | `lorenz_curve_58leaves()` + `corpus_lorenz` landed (`PR #209`, Gini `0.4540` over `5` certified Table-5 shares, `N = 44,702`, `53` uncertified leaves unpadded per ADR 0002) and `#lorenz-58` SVG chart published in `docs/chastotnosti/index.html` (`PR #221`). | [`reports/SC_H5_CORPUS_GINI_PARETO_2026-12-16.md`](https://github.com/gasyoun/SamasaChakram/blob/main/reports/SC_H5_CORPUS_GINI_PARETO_2026-12-16.md) |
| **`SC-H7` (context)** | DharmaMitra Full-Sentence Context + `id`-Collision Fix (`#195`) | **`DONE` (`PR #220`)** | Full DCS sentence-context snapshot (`N=200/200`) lifts valid API responses `84.5%` → **`97.0%`** (`191/200` aligned); fixing duplicate-`id` collisions in `evaluate_bench()` corrects bare `m>=4` harm `7/75 = 9.33%` → **`3/74 = 4.05%`**. Neural DepNeCTI (`SC-H1`, `N=19` ASTs) recorded `BLOCKED` (`PR #221`, missing local PyTorch/weights). | [`reports/SC_H7_DHARMAMITRA_CONTEXT_2026-12-23.md`](https://github.com/gasyoun/SamasaChakram/blob/main/reports/SC_H7_DHARMAMITRA_CONTEXT_2026-12-23.md) |

---

## 3. Active Testable Hypotheses

### 3A. Agent-Executable Hypotheses

#### SC-H5: Corpus Frequency vs. Taxonomy Granularity Mismatch (`Plan Unit A3`)
- **Claim:** Across **validated subtype-annotated Sanskrit compound corpora**, the 58-leaf *Samāsacakra* taxonomy exhibits a power-law coverage skew where `<= 15` leaves account for `> 70%` of attested occurrences.
- **Re-baseline fence (16-12-2026):** Do **not** test this against `top1000_typed.tsv` subtype labels; [`reports/W3_1_2_TOP1000_DRUMAM_AUDIT_2026-12-16.md`](https://github.com/gasyoun/SamasaChakram/blob/main/reports/W3_1_2_TOP1000_DRUMAM_AUDIT_2026-12-16.md) established that `top1000_typed.tsv` collapses `816/1000` compounds into `ṣaṣṭhī` or `dvitīyā` (`macro_f1 = 0.2857–0.2933`).
- **Committed / external validated datasets:** The `N=725` 4-source gold pool (`Gita`, `Sangram P4`, `Scharf`, `Sangram BV` used in `SC-H2`) + Kulkarni & Kumar (2013) Table 5 (`~64k` contextual compounds cited in `samasacakra/pilot_data.json`) / SaCTI/NeCTI benchmark tagsets mapped to [`samasacakra/samasacakra-taxonomy.json`](https://github.com/gasyoun/SamasaChakram/blob/main/samasacakra/samasacakra-taxonomy.json).
- **Method:** Replace the `10`-entry `pilot_data.json` placeholder in `evaluate_corpus_gini()` with explicit per-source denominators (`N=`), compute Gini coefficient and cumulative coverage curve separately per validated source, and surface Lorenz/Pareto figures in [`docs/chastotnosti/`](https://github.com/gasyoun/SamasaChakram/tree/main/docs/chastotnosti).
- **Expected output:** Lorenz curve + ranked leaf-frequency table with explicit source separation per ADR 0002/0003.
- **Research / Learner read:** Quantifies divergence between classical *śāstra* taxonomy granularity and attested distribution / guides curriculum ordering to high-yield leaves.
- **Nearest existing ID + delta:** H8606 (`/chastotnosti/` frequency page) + W3.1/W3.2 audit — H8606 used 10 pilot entries; SC-H5 measures full 58-leaf Gini skew on validated gold distributions only.
- **Data-readiness:** Ready now (validated gold pools + Kulkarni & Kumar 2013 Table 5 committed/referenced).

---

### 3B. Human-Gated Track (Two Consolidated Sittings)

#### Sitting A — Expert Double-Annotation Pass (`SC-H8`, `SC-H10`, `DATASHEET §6`)
- **`SC-H8` (Klammerübersetzung Gloss-Alignment Fidelity):** Test whether bracketed *Klammerübersetzung* translations preserve head–modifier case-role alignment better than linear translations on a frozen 20-compound sample from [`docs/LEITAN_TRANSLATION_COMPARISON.md`](https://github.com/gasyoun/SamasaChakram/blob/main/docs/LEITAN_TRANSLATION_COMPARISON.md) + `example_pack_manifest.json` (double-annotated, target Cohen's $\kappa \ge 0.80$).
- **`SC-H10` (Visual-Annotation Stability — Ghost Members & `II_START`):** Measure per-layer inter-annotator $\kappa$ on a frozen 15-compound sample from [`docs/LEITAN_VISUAL_ANNOTATION.md`](https://github.com/gasyoun/SamasaChakram/blob/main/docs/LEITAN_VISUAL_ANNOTATION.md) + `klammerdiagramm/*.json`, testing whether binary brackets achieve $\kappa \ge 0.80$ while ghost-member insertion and `II_START` placement fall below $\kappa < 0.65$.
- **Paired artifact gate (`DATASHEET.md` §6 `human×human`):** Expand/nest the same double-annotation sitting to a stratified `N >= 50` compound seed so `human×human` $\kappa/\alpha$ is established alongside `SC-H8` and `SC-H10`.

#### Sitting B — Learner Cohort Trials (`SC-H4`, `SC-H9`, $N \ge 20$)
- **`SC-H4` (Right-to-Left Bracketed Reading Reduces Parse Time):** Two-arm crossover trial ($N \ge 20$) using [`docs/LEITAN_66_1_LEARNER_TRIAL.md`](https://github.com/gasyoun/SamasaChakram/blob/main/docs/LEITAN_66_1_LEARNER_TRIAL.md) + [`sanskrit-right-to-left-reading.md`](https://github.com/gasyoun/SamasaChakram/blob/main/sanskrit-right-to-left-reading.md); report Cohen's $d$ on case-role accuracy, median time-to-parse on 4+ member compounds, and inter-rater $\kappa$ on open translations.
- **`SC-H9` (Reading-Route Ordering vs. Arbitrary Ordering):** Two-arm pilot ($N \ge 20$) comparing [`docs/route/`](https://github.com/gasyoun/SamasaChakram/tree/main/docs/route) sequence against frequency-only/alphabetical ordering on unseen 3+ member compound error rate and completion rate.

---

### 3C. Pruned / Retired Diagnostics

- **`SC-H13` (`II_START` Position Predicts Translation Clause Reordering) — PRUNED / DEFERRED:** [`reports/SC_H13_IISTART_REORDERING_2026-12-16.md`](https://github.com/gasyoun/SamasaChakram/blob/main/reports/SC_H13_IISTART_REORDERING_2026-12-16.md) established that [`scripts/eval_iistart_reordering.py`](https://github.com/gasyoun/SamasaChakram/blob/main/scripts/eval_iistart_reordering.py) saturates at Kendall's $\tau = 1.0000$ on both strata (`6 vs 6`, total `N=12`) because it substring-matches Latin IAST stems against Cyrillic Russian `aligned_translation` text. Underpowered at $N=12$ and cross-script uninstrumented; [`scripts/eval_iistart_reordering.py`](https://github.com/gasyoun/SamasaChakram/blob/main/scripts/eval_iistart_reordering.py) and [`scripts/test_eval_iistart_reordering.py`](https://github.com/gasyoun/SamasaChakram/blob/main/scripts/test_eval_iistart_reordering.py) remain in Gate 1 purely as a retired diagnostic regression check.

---

## 4. Visualisation Proposals (Status Updated 16-12-2026)

1. **Taxonomy Coverage & Linkage Funnel (`SC-H3`, Plan Unit A4 — Landed `PR #185` + Closeout)**
   - **Path:** [`docs/samasa-indexes.html`](https://github.com/gasyoun/SamasaChakram/blob/main/docs/samasa-indexes.html) + [`docs/index.html`](https://github.com/gasyoun/SamasaChakram/blob/main/docs/index.html)
   - **Dataset + loader:** Fixed `eval_samasachakram.py` + `samasacakra/samasacakra-taxonomy.json` + `example_pack_manifest.json` (`taxonomy_link_audit`)
   - **Landed trajectory:** `58` total leaves $\to$ `17` linked / `8` exact-word (`precision 0.4706`) $\to$ `26` exact-word (`PR #185`) $\to$ `43/58` (`PR #219`) $\to$ **`58/58` exact-word (`precision 1.0000`, `recall 1.0000`, `F0.5 1.0000`, `0` proxies, M2-B2)**.
2. **Compound Depth vs. Probe Accuracy (`SC-H1` / `SC-H11` — Data Computed, Viz Optional)**
   - **Path:** Optional `docs/reports/depth_accuracy.html` (or section in `docs/samasa-indexes.html`)
   - **Dataset:** [`reports/SC_H1_DEPTH_AND_SPAN_EVAL_2026-12-16.md`](https://github.com/gasyoun/SamasaChakram/blob/main/reports/SC_H1_DEPTH_AND_SPAN_EVAL_2026-12-16.md) (`4` model families, `d=1/2/3+` accuracy & `d>=3` ECE).
   - **Effort:** S.
3. **Corpus Frequency vs. Wheel Granularity Lorenz Curve (`SC-H5`, Plan Unit A3 — Pending)**
   - **Path:** Upgrade [`docs/chastotnosti/`](https://github.com/gasyoun/SamasaChakram/tree/main/docs/chastotnosti)
   - **Dataset:** Validated `N=725` gold pool + Kulkarni & Kumar (2013) Table 5 mapped to `samasacakra-taxonomy.json` (no unvalidated `top1000_typed.tsv` subtype labels).
   - **Effort:** M.
4. **Cross-Family Subtype Confusion Matrix (`SC-H1` / `SC-H6` — Data Computed, Viz Optional)**
   - **Path:** Optional `docs/reports/subtype_confusion.html`
   - **Dataset:** `4` probe JSONs (`jev-1.13.0`, `deepseek-flash`, `qwen4-35b`, `nemotron-3.5`) 4×4 macro confusion matrices already computed in `eval_samasachakram.py`.
   - **Effort:** S–M.
5. **Diachronic Pack & Gate Timeline (`W4.2` Consolidation)**
   - **Path:** Upgrade [`docs/SAMASA_KNOWLEDGE_HUB.md`](https://github.com/gasyoun/SamasaChakram/blob/main/docs/SAMASA_KNOWLEDGE_HUB.md) from `.ai_state.md` milestones + `example_pack_manifest.json`.
   - **Effort:** S.

---

## 5. ACL-Anthology Method Crosswalk

| Method | Linked ACL / Scholarly Paper(s) | Committed Dataset | Enables | Repo Status (16-12-2026) |
| :--- | :--- | :--- | :--- | :--- |
| **SaCTI (4-class binary + tagset frequencies)** | [Krishna et al., WSSANLP 2016 (W16-3701)](https://aclanthology.org/W16-3701/); [Kulkarni & Kumar, 5SCLS 2013](https://sanskrit.uohyd.ac.in/faculty/amba/PUBLICATIONS/papers/scti-5scls.pdf) | `N=18` probes + `N=725` gold pool | `SC-H1`, `SC-H5`, Confusion Matrix | **4-class macro rollup landed** in `eval_samasachakram.py` (`nemotron-3.5` `0.8889`); Table 5 Gini Lorenz pending (`Unit A3`) |
| **Neural Feature-vs-End2End** | [Sandhan et al., ISCLS 2019 (W19-7503)](https://aclanthology.org/W19-7503/) | `sc_h2_frozen_gold.tsv` (`N=100`) + `N=725` pool | `SC-H2` | **Completed & `DEFER`ed** (`PR #168/#170`): `norm_s1_s2` fails OOD (`79.17%`) and canonical sim |
| **DepNeCTI (Nested Compounds)** | [Sandhan et al., EMNLP 2023 Findings](https://aclanthology.org/2023.findings-emnlp.914/) | `example_pack_manifest.json` (`N=19` ASTs) | `SC-H1`, Depth Viz | **USS/EM span baselines landed** (`PR #174`): monotonic baselines hit `0/10` EM on `n>=4`; neural DepNeCTI eval open |
| **DiffNeCTIS (Generative Nested Parsing)** | [Ray et al., EMNLP 2026](https://aclanthology.org/2026.emnlp-main.2378/) | `N=18` 4-family probes | `SC-H1` / `SC-H11` | **Calibration read landed** (`PR #174`): generative JSON confidence fails (`ECE=0.49–0.73` at `d>=3`) |
| **SanskritShala / DharmaMitra** | [Sandhan et al., ACL 2023 Demo](https://aclanthology.org/2023.acl-demo.10/); [Nehrdich et al., EMNLP 2024 Findings](https://aclanthology.org/2024.findings-emnlp.805/) | `sc_h7_dcs_sandhi_bench.tsv` (`N=200`) | `SC-H7`, Pedagogical UI | **DharmaMitra `unsandhied` bench landed** (`F0.5=0.9224` valid, `0.8942` e2e); local HF / sentence-context run open |
| **Word Segmentation Dataset** | [Krishna et al., SIGHUM 2017 (W17-2214)](https://aclanthology.org/W17-2214/) | `sc_h7_dcs_sandhi_bench.tsv` (`N=200`) | Boundary F0.5 (`SC-H7`) | **Re-scoped sandhied-form eval landed** (`uniform2` vs. `drumam_once`/`drumam_rec` vs. DharmaMitra) |

---

## 6. New Sections Mining Additional Layers

1. **Withheld & Superseded Readings Gallery**
   - **Surfaces:** `withheld` examples (e.g., `uddama-plate-historical` superseded by MG vote D5).
   - **Reuse asset + join key:** `teaching-pack/example_pack_manifest.json` (`id` + `withheld_reason`).
   - **Boundary:** Owned by `SamasaChakram`.
2. **Lexicon-to-Corpus Density Crosswalk (`SC-H12` — Landed `PR #181`)**
   - **Surfaces:** [`reports/SC_H12_LEXICON_DENSITY_2026-12-16.md`](https://github.com/gasyoun/SamasaChakram/blob/main/reports/SC_H12_LEXICON_DENSITY_2026-12-16.md) + `scripts/eval_lexicon_density.py`.
   - **Reuse asset + join key:** Read-only `csl-apidev` `dcs_cdsl_xref.tsv` + Cologne MW/PWG unique-key exports + `scripts/_sanskrit_util.py`.

---

## 7. Prioritised Build Backlog (Post-16-12-2026 Wave)

> **Execution tracker:** Ordered Track A (`A1`–`A6`) and Track B (human-gated) specs live in [`docs/plans/2026-12-16-samasachakram-next-implementation-plan.md`](plans/2026-12-16-samasachakram-next-implementation-plan.md); the 1-month Astra 6.3 execution program across Issues `#195`–`#198` lives in [`docs/plans/2026-12-17-astra-6-3-one-month-program.md`](plans/2026-12-17-astra-6-3-one-month-program.md).

| Rank | Item | Status | Leverage | Effort | Dependencies | Owning Repo | Tier |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `SC-H5` / Plan `Unit A3`: Corpus Gini & Pareto (`lorenz_curve_58leaves()` + `#lorenz-58` SVG) | **DONE (`PR #183`, `#208`, `#209`, `#221`)** | High | M | `eval_samasachakram.py`, `build_frequency.py`, `docs/chastotnosti/` | `SamasaChakram` | Fable 5 (`claude-fable-5`) |
| 2 | Plan `Unit A6`: MG rulings on review sheets (`W1.1` uncovered `§§`, 3 editorial drafts, 18 withheld leaf plates, `W1.2` `D-6`, `W1.3` `D-2`–`D-4`, `W2.4` `dvigu` trainer) | **DONE (`PR #206`, `#211`, `#222`)** | Medium | S | `W1_1_A6_REVIEW_SHEET_2026-12-16.md`, `W1_2_3_A6_DVIGU_AND_POLICY_REVIEW_2026-12-17.md` | `SamasaChakram` | Human + Sonnet 5 |
| 3 | Track B Sitting A: Double-annotation (`SC-H8` $N=20$, `SC-H10` $N=15$, `DATASHEET §6 human×human` $N \ge 50$) | **Human-Gated (`@DECIDE`)** | High | M | Second human annotator | `SamasaChakram` | Human + Opus 4.8 |
| 4 | Track B Sitting B: Learner cohort trials (`SC-H4` crossover + `SC-H9` route pilot, $N \ge 20$) | **Human-Gated (`@WAITING`)** | Medium | L | `LEITAN_66_1_LEARNER_TRIAL.md`, `docs/route/` | `SamasaChakram` | Human |
| — | `SC-H1` + `SC-H11`, `SC-H6`, `SC-H2`, `SC-H12`, `SC-H7`, `SC-H3`, Plan `A1`, `A2`, `A4`, `A5`, `A7` | **Done (`PR #167–#185` + A4 closeout)** | — | — | Resolved ledger (§2) | `SamasaChakram` | — |
| — | `SC-H13` (`II_START` reordering) | **Pruned / Deferred** | — | — | Metric ceiling ($\tau=1.0$) & $N=12$; retired diagnostic only | `SamasaChakram` | — |

---

## 8. Deferred / Out-of-Scope Appendix

- **TEI / OntoLex compound serialization** — routed to `csl-standards` (boundary rule).
- **Full DCS corpus-wide compound extraction** — routed to `VisualDCS` (boundary rule); `SamasaChakram` consumes `top1000` / registered `dcs_cdsl_xref.tsv` downstream only.
- **Unverified external assets:** Any *Amarakoṣa* or *Aṣṭādhyāyī* sūtra-mapping table not yet present in `SamasaChakram` or kosha manifests is marked *unverified* and deferred until a committed join key is confirmed.

_Dr. Mārcis Gasūns_
