_Created: 10-12-2026 · Last updated: 16-12-2026 · Model: Gemini 4 Hydrogen (High)_

# SamasaChakram Research Agenda & Methodology Memo

## 1. Executive Summary (Re-baselined 16-12-2026)

Five registered empirical hypotheses (`SC-H1`, `SC-H6`, `SC-H11`, `SC-H2`, `SC-H12`) and the `W3.1`–`W3.3` dataset audits are now executed and documented. This re-baseline moves resolved hypotheses into an adjudicated ledger, prunes `SC-H13` (metric ceiling / underpowered), re-targets `SC-H5` and `SC-H7` onto valid ground-truth inputs, fixes the `SC-H3` proxy-link baseline (`9` links in `taxonomy_link_audit`, not `8`), and concentrates remaining work into two tracks:

1. **[P0 — Wheel Exact-Word Coverage (`SC-H3`, Plan Unit A4)]** Fix the `evaluate_wheel_coverage()` bug in [`scripts/eval_samasachakram.py`](https://github.com/gasyoun/SamasaChakram/blob/main/scripts/eval_samasachakram.py) (currently reading `scope.coverage.family_illustration_links = 0` instead of the `9` recorded proxy links in `taxonomy_link_audit`), resolve `Q1` by replacing all `9` family-illustration links in [`samasacakra/samasacakra-taxonomy.json`](https://github.com/gasyoun/SamasaChakram/blob/main/samasacakra/samasacakra-taxonomy.json) with exact-word *Klammerdiagramm* renders (`8/17` = `0.4706` -> `1.0000` precision), and expand coverage to `25+` exact-word leaves (`recall >= 0.4310`).
2. **[P1 — Validated Corpus Skew (`SC-H5`, Plan Unit A3)]** Replace the `10`-entry placeholder in `evaluate_corpus_gini()` and re-target `SC-H5` away from unvalidated `top1000_typed.tsv` (`W3.1/W3.2`: `816/1000` collapse into `ṣaṣṭhī` or `dvitīyā`, `macro_f1 = 0.2857–0.2933`) onto validated subtype-annotated gold pools (`N=725` 4-source gold pool + Kulkarni & Kumar 2013 Table 5 / SaCTI/NeCTI mapped to the 58 wheel leaves), publishing a Lorenz/Pareto view in [`docs/chastotnosti/`](https://github.com/gasyoun/SamasaChakram/tree/main/docs/chastotnosti).
3. **[P1 — Sandhi-Split Segmentation on Surface Forms (`SC-H7`)]** Evaluate automated compound-boundary segmentation on true sandhied surface forms (`CANONICAL_DB` / `dcs-conllu`, not hyphen-stripped `example_pack` hiatus) comparing Drumam's `splitCompound` / `firstMemberOf` against an external neural splitter (`DharmaMitra` / `SanskritShala`), keeping the offline `uniform2` fixture strictly as a CI regression controller.
4. **[P2 — Human-Gated Track (`SC-H8`, `SC-H10`, `SC-H4`, `SC-H9`)]** Consolidate human validation into two explicit sittings: (a) an expert double-annotation sitting covering `SC-H8` ($N=20$), `SC-H10` ($N=15$), and [`samasacakra/DATASHEET.md`](https://github.com/gasyoun/SamasaChakram/blob/main/samasacakra/DATASHEET.md) §6 `human×human` $\kappa/\alpha$ ($N \ge 50$), and (b) learner-cohort trials ($N \ge 20$) for `SC-H4` and `SC-H9`.
5. **[P2 — Drumam Audit & Policy Prep (Plan Unit A6)]** Prepare MG-ready review sheets for remaining `W1.1` uncovered `§§` / 3 editorial drafts, `W1.2` semantic hint policy (`D-6`), and `W1.3` *dvigu* checks (`D-2`–`D-4`).

---

## 2. Resolved / Adjudicated Hypotheses (15–16 Dec 2026)

| ID | Hypothesis | Verdict | Key Empirical Findings & Denominators | Primary Artifact |
| :--- | :--- | :--- | :--- | :--- |
| **`SC-H1`** | Branching-Depth vs. Subtype Accuracy Decay | **`CONFIRMED`** | Across 4 model families (`N=18` matched gallery compounds, `human×model`), error rises with depth ($\rho = 0.3401\text{–}0.5289$; `d=1` [`N=5`]: `0.8000–1.0000`, `d>=3` [`N=11`]: `0.1818–0.4545`). On `N=19` approved *Klammerdiagramm* ASTs, monotonic baselines score `0.0000` EM (`0/10`) on `n>=4` (`right_branching` `0.0816` vs. `left_branching` `0.5714` internal USS), motivating DepNeCTI. | [`reports/SC_H1_DEPTH_AND_SPAN_EVAL_2026-12-16.md`](https://github.com/gasyoun/SamasaChakram/blob/main/reports/SC_H1_DEPTH_AND_SPAN_EVAL_2026-12-16.md) |
| **`SC-H11`** | Confidence-Gated Calibration Transfer Across Depths | **`PARTIAL` (Split by Calibration Type)** | Logprob-calibrated `jev-1.13.0` retains `Gate>=0.6` precision `1.0000` at $d \ge 3$ (`5/5`) by abstaining on `6/11` (`54.5%`). Generative JSON-confidence models (`deepseek-flash`, `qwen4-35b`, `nemotron-3.5`) never abstain (`coverage=1.0000`) and exhibit `d>=3` `ECE = 0.4927–0.7273`. | [`reports/SC_H1_DEPTH_AND_SPAN_EVAL_2026-12-16.md`](https://github.com/gasyoun/SamasaChakram/blob/main/reports/SC_H1_DEPTH_AND_SPAN_EVAL_2026-12-16.md) |
| **`SC-H6`** | Cross-Family LLM Agreement on Compound Subtypes | **`CONFIRMED`** | Across 4 families (`jev-1.13.0`, `deepseek-flash`, `qwen4-35b`, `nemotron-3.5`) on `N=18` gold compounds, `0/6` `model×model` pairs reach $\kappa \ge 0.65$ on non-*tatpuruṣa* classes (`0.1176–0.6250`; 4-rater Krippendorff's $\alpha = 0.3664$). | [`reports/SC_H6_CROSS_FAMILY_AGREEMENT_2026-12-15.md`](https://github.com/gasyoun/SamasaChakram/blob/main/reports/SC_H6_CROSS_FAMILY_AGREEMENT_2026-12-15.md) |
| **`SC-H2`** | Type-Order Priors Improve Nested Disambiguation | **`DEFER` (Locked Out of `drumam/`)** | On frozen `N=100` [`sc_h2_frozen_gold.tsv`](https://github.com/gasyoun/SamasaChakram/blob/main/samasacakra/top1000/data/sc_h2_frozen_gold.tsv) + `N=725` 4-source gold pool, `norm_s1_s2` passes 80/20 (`93.22% @ 40.7%`, `+0.3672 F0.5`) yet fails OOD (`Gita -> Non-Gita` `79.17%`, `1 gain < 5 harms`) and canonical simulation (`87.10%`, `2 gains < 4 harms`). | [`reports/SC_H2_MULTISOURCE_PRIOR_ABLATION_2026-12-16.md`](https://github.com/gasyoun/SamasaChakram/blob/main/reports/SC_H2_MULTISOURCE_PRIOR_ABLATION_2026-12-16.md) |
| **`SC-H12`** | Lexicon-to-Corpus Density (Compositional vs. Lexicalized) | **`SUPPORTED`** | `672/1000` (`0.6720` > `0.65` threshold) of frozen `top1000_typed.tsv` compounds are absent as exact-form standalone headwords in Cologne MW/PWG exports, with a sharp length gradient (`2`-member `0.5466` [`393/719`], `3`-member `0.9910` [`221/223`], `4+` `1.0000` [`58/58`]); secondary `dcs_cdsl_xref.tsv` lens matches `71/1000` (`71/71` `in_cdsl=1`). | [`reports/SC_H12_LEXICON_DENSITY_2026-12-16.md`](https://github.com/gasyoun/SamasaChakram/blob/main/reports/SC_H12_LEXICON_DENSITY_2026-12-16.md) |

---

## 3. Active Testable Hypotheses

### 3A. Agent-Executable Hypotheses

#### SC-H3: Exact-Word vs. Family-Illustration Linkage Gap (`Plan Unit A4`)
- **Claim:** Replacing the `9` family-illustration links flagged in `taxonomy_link_audit` of [`teaching-pack/example_pack_manifest.json`](https://github.com/gasyoun/SamasaChakram/blob/main/teaching-pack/example_pack_manifest.json) (`prathama`, `sasthi`, `upapada`, `madhyamapadalopin`, `upamita`, `rupaka`, `sasthyartha`, `adi`, `itaretara`) with exact-word *Klammerdiagramm* renders (`pūrvakāyaḥ`, `rājaputraḥ`, `kumbhakāraḥ`, `śāka-[priya]-pārthivaḥ`, `puruṣavyāghraḥ`, `saṃsārārṇavaḥ`, `pītāmbaraḥ`, `rāgādayaḥ`, `rāmakṛṣṇau`) raises taxonomy linkage precision from `8/17 = 0.4706` to `1.0000`, and plating high-yield uncovered leaves raises recall from `8/58 = 0.1379` to `>= 25/58 = 0.4310` (`F0.5 >= 0.79`).
- **Committed dataset(s):** [`samasacakra/samasacakra-taxonomy.json`](https://github.com/gasyoun/SamasaChakram/blob/main/samasacakra/samasacakra-taxonomy.json) + [`teaching-pack/example_pack_manifest.json`](https://github.com/gasyoun/SamasaChakram/blob/main/teaching-pack/example_pack_manifest.json).
- **Method & code fix:** Fix `evaluate_wheel_coverage()` in [`scripts/eval_samasachakram.py`](https://github.com/gasyoun/SamasaChakram/blob/main/scripts/eval_samasachakram.py) to read `len(manifest["taxonomy_link_audit"]["family_illustration_links"])` (`9`) rather than `scope.coverage.family_illustration_links` (`0`, which currently over-reports `precision = 1.0`). Resolve manifest `unresolved.Q1` by generating exact-word renders for the `9` proxy leaves plus high-yield uncovered leaves, using split grounds per [ADR 0004](https://github.com/gasyoun/SamasaChakram/blob/main/docs/adr/0004-compound-forms-and-attestations.md) + `drumam/src/attested_splits.js`.
- **Expected output:** Updated `eval_samasachakram.py --json` trajectory + coverage funnel in [`docs/samasa-indexes.html`](https://github.com/gasyoun/SamasaChakram/blob/main/docs/samasa-indexes.html).
- **Research / Learner read:** Separates true lexical-example coverage from type-level proxy illustrations / eliminates learner confusion when clicking a wheel card whose diagram depicts a different compound.
- **Nearest existing ID + delta:** H8028 (`example_pack_manifest.json` audit, `Q1`) — H8028 audited the `9` proxy links; SC-H3 fixes the measurement bug, resolves `Q1`, and tracks conversion to `25+` exact-word renders.
- **Data-readiness:** Ready now (baseline audit committed).

#### SC-H5: Corpus Frequency vs. Taxonomy Granularity Mismatch (`Plan Unit A3`)
- **Claim:** Across **validated subtype-annotated Sanskrit compound corpora**, the 58-leaf *Samāsacakra* taxonomy exhibits a power-law coverage skew where `<= 15` leaves account for `> 70%` of attested occurrences.
- **Re-baseline fence (16-12-2026):** Do **not** test this against `top1000_typed.tsv` subtype labels; [`reports/W3_1_2_TOP1000_DRUMAM_AUDIT_2026-12-16.md`](https://github.com/gasyoun/SamasaChakram/blob/main/reports/W3_1_2_TOP1000_DRUMAM_AUDIT_2026-12-16.md) established that `top1000_typed.tsv` collapses `816/1000` compounds into `ṣaṣṭhī` or `dvitīyā` (`macro_f1 = 0.2857–0.2933`).
- **Committed / external validated datasets:** The `N=725` 4-source gold pool (`Gita`, `Sangram P4`, `Scharf`, `Sangram BV` used in `SC-H2`) + Kulkarni & Kumar (2013) Table 5 (`~64k` contextual compounds cited in `samasacakra/pilot_data.json`) / SaCTI/NeCTI benchmark tagsets mapped to [`samasacakra/samasacakra-taxonomy.json`](https://github.com/gasyoun/SamasaChakram/blob/main/samasacakra/samasacakra-taxonomy.json).
- **Method:** Replace the `10`-entry `pilot_data.json` placeholder in `evaluate_corpus_gini()` with explicit per-source denominators (`N=`), compute Gini coefficient and cumulative coverage curve separately per validated source, and surface Lorenz/Pareto figures in [`docs/chastotnosti/`](https://github.com/gasyoun/SamasaChakram/tree/main/docs/chastotnosti).
- **Expected output:** Lorenz curve + ranked leaf-frequency table with explicit source separation per ADR 0002/0003.
- **Research / Learner read:** Quantifies divergence between classical *śāstra* taxonomy granularity and attested distribution / guides curriculum ordering to high-yield leaves.
- **Nearest existing ID + delta:** H8606 (`/chastotnosti/` frequency page) + W3.1/W3.2 audit — H8606 used 10 pilot entries; SC-H5 measures full 58-leaf Gini skew on validated gold distributions only.
- **Data-readiness:** Ready now (validated gold pools + Kulkarni & Kumar 2013 Table 5 committed/referenced).

#### SC-H7: Compound-Boundary (Sandhi-Split) Segmentation Accuracy (`Re-scoped`)
- **Claim:** Automated *samāsa* boundary segmentation achieves lower boundary F0.5 on 4+ member sandhied compounds than on 2-member sandhied compounds due to internal sandhi ambiguity.
- **Re-baseline fence (16-12-2026):** Stripping hyphens from `example_pack_manifest.json` (`source_text.replace("-", "")`) yields un-sandhied hiatus rather than true internal sandhi. Evaluate **sandhied surface forms** (`CANONICAL_DB` / `dcs-conllu` multiword surface `form` + gold member spans), while retaining the offline `uniform2` controller in [`scripts/eval_sandhi_split.py`](https://github.com/gasyoun/SamasaChakram/blob/main/scripts/eval_sandhi_split.py) strictly as a Gate 1 CI regression fixture.
- **Committed / local datasets:** `drumam/src/` (`CANONICAL_DB` + `KNOWN_SPLITS` / `attested_splits.js`) + local `dcs-conllu` multiword compounds (graceful skip in CI).
- **Method:** Benchmark both Drumam's in-house `splitCompound` / `firstMemberOf` heuristic and an external neural splitter (`DharmaMitra` / `SanskritShala`) on boundary P/R/F0.5 and harm rate stratified by member count (`2` vs. `>= 4`), benchmarked against `W17-2214` framing.
- **Expected output:** Sandhied-form boundary F0.5 comparison table (`Drumam heuristic` vs. `neural splitter`, `m=2` vs. `m>=4`).
- **Research / Learner read:** Separates internal-sandhi segmentation errors from structural-typing errors / identifies high-error sandhi joins for learners.
- **Nearest existing ID + delta:** PR #179 (`eval_sandhi_split.py` + `uniform2` offline baseline) — PR #179 added CI regression scaffolding; re-scoped SC-H7 runs actual splitters on sandhied surface forms.
- **Data-readiness:** Ready locally (`CANONICAL_DB` + `dcs-conllu`); needs splitter run wiring.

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

1. **Taxonomy Coverage & Linkage Funnel (`SC-H3`, Plan Unit A4 — Pending)**
   - **Path:** Upgrade [`docs/samasa-indexes.html`](https://github.com/gasyoun/SamasaChakram/blob/main/docs/samasa-indexes.html)
   - **Dataset + loader:** Fixed `eval_samasachakram.py --json` + `samasacakra/samasacakra-taxonomy.json` + `example_pack_manifest.json` (`taxonomy_link_audit`)
   - **Baseline (actual 16-12):** `58` total leaves $\to$ `17` linked (`29.3%`) $\to$ `8` exact-word (`13.8%`, `9` family proxies) $\to$ target `25+` exact-word (`>= 43.1%`).
   - **Effort:** S (plus diagram generation for the `9` proxy + uncovered high-yield leaves).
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
| **SanskritShala Toolkit** | [Sandhan et al., ACL 2023 Demo](https://aclanthology.org/2023.acl-demo.10/) | `CANONICAL_DB` / `dcs-conllu` + `docs/route/` | `SC-H7`, Pedagogical UI | Live neural splitter benchmark pending (`SC-H7` re-scoped to sandhied surface forms) |
| **Word Segmentation Dataset** | [Krishna et al., SIGHUM 2017 (W17-2214)](https://aclanthology.org/W17-2214/) | `CANONICAL_DB` + `dcs-conllu` | Boundary F0.5 (`SC-H7`) | CI regression scaffolding (`uniform2`) landed (`PR #179`); real sandhied-form eval pending |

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

> **Execution tracker:** Ordered Track A (`A1`–`A6`) and Track B (human-gated) specs live in [`docs/plans/2026-12-16-samasachakram-next-implementation-plan.md`](plans/2026-12-16-samasachakram-next-implementation-plan.md).

| Rank | Item | Status | Leverage | Effort | Dependencies | Owning Repo | Tier |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `SC-H3` / Plan `Unit A4`: Fix `evaluate_wheel_coverage()` (`9` proxy bug), replace `9` proxy links, plate `25+` leaves + funnel viz | **NEXT (Unblocked)** | High | S–M | `eval_samasachakram.py`, `build_samasa_indexes.py`, `/klammerdiagramm` | `SamasaChakram` | Sonnet 5 (`claude-sonnet-5`) |
| 2 | `SC-H5` / Plan `Unit A3`: Corpus Gini & Pareto Viz on validated `N=725` gold + Kulkarni & Kumar 2013 Table 5 | **NEXT (Unblocked)** | High | M | `eval_samasachakram.py`, `build_frequency.py`, `docs/chastotnosti/` | `SamasaChakram` | Fable 5 (`claude-fable-5`) |
| 3 | `SC-H7` (Re-scoped): Sandhi-split boundary F0.5 on sandhied surface forms (`CANONICAL_DB` / `dcs-conllu`, `splitCompound` + neural splitter) | **Open (Local data ready)** | Medium | M | `eval_sandhi_split.py`, `drumam/src/drumam.js`, local `dcs-conllu` | `SamasaChakram` | Sonnet 5 (`claude-sonnet-5`) |
| 4 | Plan `Unit A6`: `W1.1`–`W1.3` Drumam audit & policy prep (16 uncovered `§§`, 3 editorial drafts, `D-6` hint policy, `D-2`–`D-4` *dvigu*) | **Open (Unblocked)** | Medium | S | `LEITAN_COVERAGE_AUDIT_15-12-2026.md`, `DRUMAM_SEMANTIC_SIGNALS_15-12-2026.md` | `SamasaChakram` | Sonnet 5 (`claude-sonnet-5`) |
| 5 | Track B Sitting A: Double-annotation (`SC-H8` $N=20$, `SC-H10` $N=15$, `DATASHEET §6 human×human` $N \ge 50$) | **Human-Gated (`@DECIDE`)** | High | M | Second human annotator | `SamasaChakram` | Human + Opus 4.8 |
| 6 | Track B Sitting B: Learner cohort trials (`SC-H4` crossover + `SC-H9` route pilot, $N \ge 20$) | **Human-Gated (`@WAITING`)** | Medium | L | `LEITAN_66_1_LEARNER_TRIAL.md`, `docs/route/` | `SamasaChakram` | Human |
| — | `SC-H1` + `SC-H11`, `SC-H6`, `SC-H2`, `SC-H12`, Plan `A1`, Plan `A2` | **Done (`PR #167–#181`)** | — | — | Resolved ledger (§2) | `SamasaChakram` | — |
| — | `SC-H13` (`II_START` reordering) | **Pruned / Deferred** | — | — | Metric ceiling ($\tau=1.0$) & $N=12$; retired diagnostic only | `SamasaChakram` | — |

---

## 8. Deferred / Out-of-Scope Appendix

- **TEI / OntoLex compound serialization** — routed to `csl-standards` (boundary rule).
- **Full DCS corpus-wide compound extraction** — routed to `VisualDCS` (boundary rule); `SamasaChakram` consumes `top1000` / registered `dcs_cdsl_xref.tsv` downstream only.
- **Unverified external assets:** Any *Amarakoṣa* or *Aṣṭādhyāyī* sūtra-mapping table not yet present in `SamasaChakram` or kosha manifests is marked *unverified* and deferred until a committed join key is confirmed.

_Dr. Mārcis Gasūns_
