# Samasacakram (`samasacakra`) — Datasheet for Datasets & Eval Card

_Created: 15-12-2026 · Last updated: 23-12-2026 via `/acl-uplift samasachakra` (W4.2 truth pass, #198)_

## 1. Motivation

- **Purpose:** Pedagogical and analytical resource for Sanskrit compound (*samāsa*) taxonomy, interactive wheel visualization (`samasacakra-wheel.html` / `docs/index.html`), five-lesson reading pilot (`pilot_data.json`), assessed learner pilot (`assessment_data.json`), 58-way subtype choice probe (`jev-subtype-choice-results.json`), and corpus/base-productivity derivatives (`top1000/`).
- **Owner & Maintainer:** [`gasyoun/SamasaChakram`](https://github.com/gasyoun/SamasaChakram) (Dr. Mārcis Gasūns).
- **Primary Doctrinal Authority:** É. Z. Leitan's *samāsa* conspectus (`docs/SAMASA_Leitan_COMPLETE.docx`, `leitan/leitan-samasa-konspekt-export-15-07-2026.txt`), governed by [`docs/adr/0001-leitan-source-and-editorial-differences.md`](https://github.com/gasyoun/SamasaChakram/blob/main/docs/adr/0001-leitan-source-and-editorial-differences.md).

## 2. Composition

| Artifact | Path | Unit & Verified Count | Notes & Rights |
|---|---|---|---|
| Taxonomy | `samasacakra/samasacakra-taxonomy.json` | `4` classes, `9` families, `N=58` leaves | *Tatpuruṣa* (`4` families, `25` leaves), *Bahuvrīhi* (`3` families, `20` leaves), *Dvandva* (`1` family, `2` leaves), *Avyayībhāva* (`1` family, `11` leaves); plus `1` off-wheel *kevala-samāsa* card in `pilot_data.json`. |
| Pilot & Frequency Layer | `samasacakra/pilot_data.json` | `5` lessons, `2` legacy aliases, `10` frequency entries | Of `N=10` frequency entries: `5` measured Table-5 shares (`kind="share"`, `scope="leaf"`, Kulkarni & Kumar 2013 over `≈64,000` binary compounds), `4` § 14 leaf estimates (`kind="estimate"`, `scope="leaf"`), `1` § 14 group estimate (`kind="estimate"`, `scope="group"`). Separated per [ADR 0002](https://github.com/gasyoun/SamasaChakram/blob/main/docs/adr/0002-corpus-frequency-and-wheel-labels.md) and [ADR 0003](https://github.com/gasyoun/SamasaChakram/blob/main/docs/adr/0003-corpus-share-band-scale.md). |
| Assessed Pilot | `samasacakra/assessment_data.json` | `4` items (`simple`, `nested`, `context`, `unseen`), `3` readiness gates | `2`-skill rubric (`total_max=6`, partial credit; classifier never assigns scores). |
| Teaching Pack | `teaching-pack/example_pack_manifest.json` | `N=70` rendered *Klammerdiagramm* examples (`69` approved, `1` withheld) | `17` Month-2 batch-1 plates (`PR #219`, `prapitamaha-m2b1` … `pratigramam-m2b1`) + `15` Month-2 batch-2 plates (`puraskara-m2b2` … `kimlaksana-m2b2`) approved by MG 24-12-2026 (queued for external E. Z. Leitan review in 2027: `docs/LEITAN_2027_M2_PLATE_REVIEW.md`); only `1` superseded `uddama-plate-historical` (MG vote D5) remains `withheld`. |
| Subtype Choice Probe | `samasacakra/jev-subtype-choice-results.json` · `sc_h6_*_results.json` | `N=18` gold-gallery compounds (`58` options, `4` model families) | Leak-free lexical glosses + traditional *vigraha*; scored against curator-linked taxonomy leaves (`jev-1.13.0`, `deepseek-flash`, `qwen/qwen4-35b-a3b`, `nvidia/nemotron-3.5-lightning-30b-a3b`). |
| Typed Corpus Sample | `samasacakra/top1000/data/top1000_typed.tsv` | `N=1,000` DCS compounds (`348` measured surface freq., `652` member proxies) | Classifier outputs (`mode=live`), NOT human corpus gold annotations; DCS CC BY 4.0. |
| Base Productivity | `samasacakra/top1000/data/base_productivity.tsv` | `48,791` rows across `99` bases from `58` canonical examples | Derived from DCS `cmps.csv` (CC BY 4.0) and `MWderivations/compounds/compounds.txt` (public domain); `count` = distinct compound count, NOT token frequency. |
| Scharf Fragment Gold & Receipt | `samasacakra/top1000/data/scharf_gold.tsv` · `scharf_rights_receipt.md` | `N=32` cleared compound rows (`permission verdict: granted`) | Cleared 15-12-2026 (W3.3 / Z67, MG ruling) for excerpt `scharf-ramopakhyana-2003-compounds` (printed pp. 38–59); guarded by `check_scharf_receipt.py`, `0` PDFs/chapters committed. |
| SC-H2 Frozen Cross-Genre Gold | `samasacakra/top1000/data/sc_h2_frozen_gold.tsv` | `N=100` binary (`TP/KD=53`, `BV=47`) stratified compounds | Seeded (`20261215`) across `gita` (`50`), `sangram_p4` (`26`), `scharf` (`14`), and `sangram_bv` (`10`), `0` overlaps; standalone 5-fold CV & OOD prior ablation (`DEFER`, `SC_H2_MULTISOURCE_PRIOR_ABLATION_2026-12-16.md`). |

- **Fonts & Licensing:** Repository code and docs are Apache 2.0 (`LICENSE`). Embedded Devanāgarī subset (`samasacakra/noto-deva-klammer-subset.woff2`) is licensed under `samasacakra/OFL-NotoSerifDevanagari.txt` (SIL OFL 1.1).

## 3. Collection, Build Pipeline & Provenance

- **Deterministic Generators:**
  - `samasacakra/build_samasacakra.py` → `samasacakra/samasacakra-wheel.html`, `docs/index.html`, `samasacakra-wheel.svg`, `samasacakra-wheel.png` (wheel + embedded 58-leaf quiz built from a single `META` object).
  - `samasacakra/build_pilot.py` → `docs/uroki/*.html` (`5` lessons) and `docs/paragrafy/index.html` (`67` § entries).
  - `samasacakra/build_assessment.py` → `docs/ocenka/index.html` and `docs/ocenka/readout_template.csv`.
  - `samasacakra/build_frequency.py` → `docs/chastotnosti/index.html` (guarded by `.githooks/pre-commit` + `check_frequency.py --selftest`).
  - `samasacakra/build_samasa_indexes.py` → `docs/samasa-indexes.html`.
  - `samasacakra/top1000/run_pipeline.py` and `build_base_productivity.py` → `samasacakra/top1000/data/*`.
- **Generated-Artifact Rule:** Generated HTML/CSV pages must never be hand-edited; byte-identical regeneration gates enforce parity.
- **Optional External Cache:** `..\MWderivations` → `just mw-cache` → `.cache/mwderivations.sqlite` (gitignored) → `just mine-candidates`.

## 4. Benchmark Fit & Canonical ACL Spine (Shape 1)

| Task Axis | Live-Verified ACL Reference | SamasaChakram Equivalent & Placement |
|---|---|---|
| **Coarse 4-Class SaCTI** | [Krishna et al., WSSANLP 2016 (`W16-3701`)](https://aclanthology.org/W16-3701/); [Sandhan et al., ISCLS 2019 (`W19-7503`)](https://aclanthology.org/W19-7503/) | Standardizes 4 Pāṇinian classes (`>32,000` compounds / `9,952`-item split). `samasacakra` refines these into `N=58` leaves across `9` families; `top1000/evaluate.py` maps predictions back to the 4 coarse classes. |
| **Compound Segmentation** | [Krishna et al., SIGHUM 2017 (`W17-2214`)](https://aclanthology.org/W17-2214/) | `scripts/eval_sandhi_split.py` evaluates constituent-boundary P/R/F0.5 (`N=19` approved manifest compounds, stratified `m=2` vs. `m>=4`; accepts `--preds` and `--dcs-conllu`). |
| **Nested Compound Typing (NeCTI)** | [Sandhan et al., EMNLP 2023 Findings (`2023.findings-emnlp.914`)](https://aclanthology.org/2023.findings-emnlp.914/); [Kulkarni et al., ISCLS 2026 (`2026.iscls-1.8`)](https://aclanthology.org/2026.iscls-1.8/); [Ray et al., EMNLP 2026 (`2026.emnlp-main.2378`)](https://aclanthology.org/2026.emnlp-main.2378/) | `klammerdiagramm/*.json` bracket trees and `scripts/eval_samasachakram.py` depth stratification (`len(constituent_groups)`) align with nested compound typing, but `samasacakra` is a curated pedagogical gold gallery (`N=19` approved, `N=18` probed), not a large-scale nested sequence-labeling corpus. |
| **Pedagogical NLP Toolkit** | [Sandhan et al., ACL 2023 Demo (`2023.acl-demo.10`)](https://aclanthology.org/2023.acl-demo.10/) | `SanskritShala` provides neural web demos; `samasacakra` + `drumam/` focus on deterministic Pāṇinian/Leitan bracket pedagogy and fail-closed verification gates. |

## 5. Field-Standard Metrics, Two-Gates Separation & Recomputed Baseline (Shape 2)

### Two-Gates Principle

Shipping/publishing gates and research metrics serve distinct roles and are never relaxed into one another:

- **Shipping Hard Gates:** `samasacakra/check_pilot.py` (`267/267` checks), `samasacakra/check_quiz.py` (`PASS`), `samasacakra/check_frequency.py --selftest` (`PASS`, byte-identical canary + mutation refusal), `samasacakra/check_assessment.py` (`PASS`), `samasacakra/top1000/check_scharf_receipt.py` (`PASS`), and `samasacakra/top1000/evaluate.py::gate()` (`coarse_accuracy >= 0.70` AND `coverage >= 0.80` to block abstention inflation).
- **Research Metrics:** Unconditional `overall_accuracy` (with Wilson 95% CI), `macro_f1`, micro-`F0.5`, Expected Calibration Error (`ECE`), Spearman `rho`, Gini concentration, and `harm` / selective-abstention rates.

### Recomputed Baseline Metrics (from committed scripts on `main`)

1. **H5278 Depth-Stratified 58-Way Subtype Probe (`python scripts/eval_samasachakram.py --json`, `model=jev-1.13.0`, `N=18` matched compounds):**
   - `all` (`N=18`): `11/18` hits, accuracy `0.6111`, F0.5 `0.6111`, macro-F1 `0.5263`, mean conf `0.6217`, ECE `0.0106`, gated (`conf >= 0.60`) coverage `0.6111` (`11/18`), gated precision `1.0000` (`11/11`).
   - `d == 1` (`N=5`): `5/5`, accuracy `1.0000`, macro-F1 `1.0000`, mean conf `0.8660`.
   - `d == 2` (`N=2`): `1/2`, accuracy `0.5000`, macro-F1 `0.3333`, mean conf `0.6500`.
   - `d >= 3` (`N=11`): `5/11`, accuracy `0.4545`, macro-F1 `0.3333`, mean conf `0.5055`, gated (`conf >= 0.60`) coverage `0.4545`, gated precision `1.0000`.
   - Depth vs. error correlation: Spearman `rho = 0.5289` (`N=18`).
2. **Wheel Diagram Coverage Funnel (`python scripts/eval_samasachakram.py --json`, `N=58` leaves):**
   - Linked leaves: `58/58` (`0` family-illustration proxy links, `58` exact-word *Klammerdiagramm* links).
   - Exact-word precision `1.0000` (`58/58`), recall `1.0000` (`58/58`), F0.5 `1.0000`, F1 `1.0000`.
3. **Corpus Frequency Skew (`python scripts/eval_samasachakram.py --json`, `N=5` certified Table-5 shares, total count `44,702`):**
   - Gini across `58` leaves = `0.4540`. **Caveat:** `53/58` leaves have no certified corpus share (ADR 0002 exact-match discipline) and are NOT folded in as zeros (pre-A3 padding artifact removed); Gini reflects documented coverage sparsity over the 5 certified Table-5 shares only. Lorenz/Pareto SVG (`#lorenz-58`) published in `docs/chastotnosti/index.html` (`PR #221`).
4. **Top-1000 Classifier Validation (`samasacakra/top1000/data/top1000_manifest.json`, `N=60` holdout) & W3.1/W3.2 Offline Rebaseline (`16-12-2026`):**
   - Coverage `1.0000` (`60/60`), coarse accuracy `0.7333` (`44/60`), unknown rate `0.0000`, shipping gate (`>=0.70`, coverage `>=0.80`) `PASS`.
   - **Unvalidated-Instrument / Skew Caveat & W3.1/W3.2 Audit:** `44/60 = 0.7333` equals the H989 *tatpuruṣa* majority baseline (`60`-item holdout and few-shot prompts came from Sangram P4). Under the W3.1/W3.2 offline audit (`reports/W3_1_2_TOP1000_DRUMAM_AUDIT_2026-12-16.md`), `rules.json`/`check_rules.py` now track live `docs/drumam/index.html`, pure zero-shot offline `classify()` covers `0/1000` (`ask_dvandva`/`check_avyayi` semantic gates), and legacy `top1000_typed.tsv` (`972 tatpurusa / 18 dvigu / 10 unknown / 0 BV / 0 DV / 0 AV`) scores `2/5 = 0.4000` (`macro_f1 = 0.2857`) on `CANONICAL_DB` overlaps and `macro_f1 = 0.2933` (`0.7857 == majority`) on `N=14` unique external gold overlaps.
5. **Pilot Composition Metrics (`python samasacakra/check_pilot.py --metrics`):**
   - Taxonomy: `N=58` leaves, `9` families, `2` legacy aliases.
   - Frequency coverage: `10/58` (`17.2%`) — breakdown (`N=10`): `measured_leaf_share=5`, `leaf_estimate=4`, `group_estimate=1`.
6. **DepNeCTI-Aligned Bracket-Span Baselines & 4-Class Macro Rollup (`python scripts/eval_samasachakram.py --all-probes`, `16-12-2026`, `reports/SC_H1_DEPTH_AND_SPAN_EVAL_2026-12-16.md`):**
   - Across `N=19` approved *Klammerdiagramm* ASTs (`66` total spans, `47` internal spans on `n >= 3`): pure `right_branching` scores `0.3382` all-spans USS / `0.0816` internal USS (`4/47` spans, `0/13` EM on `n >= 3`), `left_branching` scores `0.6912` all-spans USS / `0.5714` internal USS (`28/47`), and **both** monotonic baselines score `0.0000` EM (`0/10`) on `n >= 4`.
   - Across all `4` committed probes (`N=18`, `human×model`), Spearman `rho` (depth vs. error) is positive (`0.3401–0.5289`, confirming `SC-H1`), and 4-class macro accuracy spans `0.6667` (`jev-1.13.0`, `qwen4-35b`) to `0.8889` (`nemotron-3.5`).
   - **Neural DepNeCTI Status (`PR #221`, `reports/SC_H1_DEPNECTI_BLOCKED_2026-12-23.md`):** **`BLOCKED`** — missing local PyTorch/`transformers` runtime and weights; no metrics fabricated.
7. **`SC-H7` DharmaMitra Full-Sentence Context & ID-Collision Fix (`PR #220`, `reports/SC_H7_DHARMAMITRA_CONTEXT_2026-12-23.md`, `N=200` frozen DCS sample):**
   - Keying `evaluate_bench()` by `(id, surface)` corrects bare-token `m >= 4` valid harm from `7/75 = 9.33%` to `3/74 = 4.05%` (`dharmamitra_valid` `all`, `N=169`: `F0.5 = 0.9528`, `Harm = 0.0414`).
   - Providing full DCS sentence context lifts valid API responses to `194/200 = 97.0%` (`191/200 = 95.5%` target-aligned). Paired `bare_e2e` → `context_e2e` (`N=200`): `Cov` `0.780 → 0.945`, `F0.5` `0.9241 → 0.9855`, `EM` `0.6550` (`131/200`) → `0.8650` (`173/200`), `FirstAcc` `0.7100 → 0.9100`, `Harm` `0.0350` (`7/200`) → `0.0050` (`1/200`, *sa-* granularity on `savṛṣṇibhojāndhakayodhamukhyā`).
8. **ACL/ARR Power/MDE, Clustered SEs & Indic Script Signature (`25-12-2026`, `scripts/eval_acl_diagnostics.py`, `reports/ACL_UPLIFT_POWER_CLUSTER_FERTILITY_2026-12-25.md`):**
   - **Metric signature (`sacrebleu`-style, Post 2018):** `norm=NFC(non_nfc=0)|script=IAST+SLP1+Deva|zwj=0|zwnj=0|virama=preserved|tok=cl100k_base+o200k_base|stats=wilson95+miller2024_cse+card2020_mde`.
   - **Power / MDE (α=0.05, 80% power, Card et al. 2020):** `SC-H1` `N=18` (`Δp=0.309`, `|ρ|=0.632`), `SC-H6` non-TP `N=6` (`Δp=0.464`), `SC-H7` paired McNemar `N=200` EM (`Δp=0.103`, observed `+0.210`), `Sitting B` `N=20` learners (`d=0.644`; reference `N=34` for `d=0.488`).
   - **Cluster-robust SEs (Miller 2024):** Drumam OOD `hinted` (`102/300`, `100` compound clusters): naive SE `0.0274` → compound-clustered SE `0.0047` (`DEFF=0.029`, cluster-boot CI `[0.3333, 0.3500]`). `SC-H7` file-clustered SEs (`160` files) track naive SEs (`DEFF=0.932–1.004`), replicating bare→context EM lift across `Mahābhārata` (`+0.2049`) and `Rāmāyaṇa` (`+0.2179`). `SC-H2` source-clustered BV share SE (`G=4`): `0.0502 → 0.0855` (`DEFF=2.904`).
   - **Tokenization fertility (`sc_h7_200`):** `cl100k_base` Deva `17.255` tok/w vs SLP1 `8.135` (`2.121×`) & IAST `12.315` (`1.401×`); `o200k_base` Deva `8.325` tok/w vs IAST `8.765` (`0.950×`) & SLP1 `7.535` (`1.105×`); UTF-8 bytes/word Deva `44.970` vs SLP1 `16.320`.

## 6. Annotator Validity & Agreement Status (Shape 3)

- **Current Status:** `samasacakra` taxonomy, pilot lessons, and H5278 gold labels (`N=18`) are single-curator (`human`) annotations anchored to Leitan's conspectus. On 15-12-2026, `scripts/eval_cross_family_kappa.py` fixed a substring bug (`NON_TATPURUSA_PREFIXES` previously misclassified `samahare-dvigu` as non-*tatpuruṣa* and missed `itaretara` / `sasthyartha`) and ran live cross-family evaluation across **4 distinct model families** (`reports/SC_H6_CROSS_FAMILY_AGREEMENT_2026-12-15.md`):
  - **`human×model` (`jev-1.13.0`, corrected `N=18`):** All `κ = 0.5896`, `α = 0.5977` (`11/18`); Non-*tatpuruṣa* (`N=6`) `κ = 0.6250`, `α = 0.6452` (`4/6`).
  - **`human×model` (`nvidia/nemotron-3.5-lightning-30b-a3b`):** Fine `κ = 0.5882`, `α = 0.5882` (`11/18`), Coarse 4-class `16/18 (88.9%)`, `κ = 0.7551`; Non-*tatpuruṣa* `κ = 0.6250` (`4/6`).
  - **`human×model` (`deepseek-flash`):** Fine `κ = 0.4706`, `α = 0.4697` (`9/18`); Non-*tatpuruṣa* `κ = 0.4545` (`3/6`), *ṣaṣṭhī*-collapse (`6/9` misses).
  - **`human×model` (`qwen/qwen4-35b-a3b`):** Fine `κ = 0.3529`, `α = 0.3430` (`7/18`); Non-*tatpuruṣa* `κ = 0.2500` (`2/6`).
  - **`model×model` (6 pairwise pairs + 4-rater `α`):** All 6 pairs stay below `κ < 0.65` on non-*tatpuruṣa* (`0.1176–0.6250`); 4-rater nominal Krippendorff's `α = 0.4415` overall (`0.3664` non-*tatpuruṣa*, `0.3528` coarse 4-class), confirming **`SC-H6`**. Generative JSON confidences fail H5278's `conf >= 0.60` gate (`ECE = 0.3372–0.5406`, `prec = 38.9%–61.1%` vs. `jev-1.13.0` `100%`).
- **Remaining Protocol Gap (`human×human`):**
  1. Cross-family `model×model` & `human×model` baselines are now complete and committed (`sc_h6_*_results.json`, strict `temp=0`, `--prior` OFF).
  2. Anchor against a stratified **`human×human`** double-annotated seed (`N >= 50` compounds).
  3. Report every agreement figure with explicit channel labels (`human×human`, `human×model`, `model×model` — never relabel model channels as `human×human`).

## 7. Intended & Out-of-Scope Uses

- **Intended:** Sanskrit *samāsa* instruction, interactive wheel/quiz self-study, *Klammerdiagramm* worked-example teaching, and reproducible diagnostic evaluation (`eval_samasachakram.py`, `eval_sandhi_split.py`, `eval_cross_family_kappa.py`).
- **Out-of-Scope / Misuse Warnings:**
  - Do NOT treat `top1000_typed.tsv` classifier outputs as human corpus gold annotations.
  - Do NOT interpret `base_productivity.tsv` `count` as corpus token frequency (it counts distinct attested compounds sharing a base).
  - Do NOT extrapolate `0.7333` accuracy on the `N=60` H989 *tatpuruṣa* holdout to other compound classes.
  - Do NOT treat `scharf_gold.tsv` (`N=32`, fragment pp. 38–59) as the complete 2023 *Rāmopākhyāna* glossary, and never commit the source PDF or full prose chapters.

## 8. Distribution & Reproducibility

- **Canonical Repository:** [`gasyoun/SamasaChakram`](https://github.com/gasyoun/SamasaChakram).
- **Full Local & CI Verification (22 gates):**
  ```bash
  python scripts/run_all_checks.py
  ```
- **Module & Eval Commands:**
  ```bash
  python samasacakra/check_pilot.py --metrics
  python samasacakra/check_assessment.py
  python scripts/eval_samasachakram.py --all-probes
  python -m pytest scripts/test_eval_samasachakram.py -q
  python scripts/eval_cross_family_kappa.py --other samasacakra/sc_h6_deepseek_flash_results.json --other samasacakra/sc_h6_qwen4_35b_results.json --other samasacakra/sc_h6_nemotron_3_5_results.json
  python scripts/eval_prior_ablation.py --gold samasacakra/top1000/data/sc_h2_frozen_gold.tsv
  python scripts/eval_top1000_drumam_audit.py
  ```

## 9. Companion Artifacts, Contamination Exposure & Canary String (Shape 4)

- **Venue (locked 25-12-2026, confirmed by MG 28-12-2026):** primary = **EMNLP 2027** via the May 2027 ARR cycle. **20th WSC 2027, Section 19** (*Computational Sanskrit & Digital Humanities*, IIT Bombay; deadline **1 February 2027**) is open in parallel only to a demo paper of at most 2 pages; no full paper goes there while the ARR submission stands.
- **ReproEvalCard & ARR Section E AI-Use Disclosure:** [`docs/REPRO_EVAL_CARD.md`](https://github.com/gasyoun/SamasaChakram/blob/main/docs/REPRO_EVAL_CARD.md) (served model IDs, decoding params, snapshot dates, prompt provenance, non-authorship AI disclosure).
- **Croissant JSON-LD (MLCommons 1.0):** [`samasacakra/croissant.json`](https://github.com/gasyoun/SamasaChakram/blob/main/samasacakra/croissant.json) (`scripts/build_croissant.py --check`, `15` committed blobs with real SHA-256 digests, validated via `mlcroissant validate --jsonld`).
- **Pretraining Contamination Status:** **`public-text exposure unverified`** for closed/frontier LLMs on public Sanskrit sources (*Mahābhārata*, *Rāmāyaṇa*, *Bhagavadgītā*, DCS, MW/PWG). DharmaMitra (`chronbmm/sanskrit5-multitask`) trains on DCS epics, so `SC-H7` absolute scores are in-domain; only the paired bare-vs-context delta is controlled.
- **Unique Benchmark Canary String:** `SAMASACHAKRAM_CANARY_2026_12_25:7f4c9a2e-3b1d-4e8a-9c5f-a1b2c3d4e5f6`
