_Created: 10-12-2026 · Last updated: 15-12-2026 · Model: Gemini 4 Hydrogen (Low)_

# SamasaChakram Research Agenda & Methodology Memo

## 1. Executive Summary

1. **[P0 — Eval & Gold Baseline]** Extend [`scripts/eval_samasachakram.py`](https://github.com/gasyoun/SamasaChakram/blob/main/scripts/eval_samasachakram.py) with bracket-level span F0.5/F1 and confusion-matrix reporting over the 19 approved compounds in [`teaching-pack/example_pack_manifest.json`](https://github.com/gasyoun/SamasaChakram/blob/main/teaching-pack/example_pack_manifest.json).
2. **[P1 — Nested Compound Parsing]** Adopt dependency-based nested compound parsing (DepNeCTI, EMNLP 2023 Findings) as the canonical baseline for multi-member *samāsa* trees, replacing ad-hoc prompt-only subtype probes.
3. **[P1 — Taxonomy Coverage]** Close the 41-leaf diagram gap in [`samasacakra/samasacakra-taxonomy.json`](https://github.com/gasyoun/SamasaChakram/blob/main/samasacakra/samasacakra-taxonomy.json) (currently `R=0.1552` exact-word linkage) by prioritising high-frequency `top1000` Drumam classes.
4. **[P2 — Cross-Repo Reuse]** Join `top1000` Drumam-typed DCS compounds with Cologne dictionary headwords (SLP1 lemma join) to test whether pedagogical frequency matches classical lexicon density.
5. **[P2 — Learner Trial Telemetry]** Instrument [`docs/LEITAN_66_1_LEARNER_TRIAL.md`](https://github.com/gasyoun/SamasaChakram/blob/main/docs/LEITAN_66_1_LEARNER_TRIAL.md) with pre/post comprehension splits on right-to-left *Klammerdiagramm* vs. linear glosses.

---

## 2. New Testable Hypotheses

### SC-H1: Branching-Depth vs. Subtype Accuracy Decay
- **Claim:** Automated subtype classification accuracy on multi-member compounds drops monotonically with binary-tree depth ($d \ge 3$ vs. $d = 2$).
- **Committed dataset(s):** [`teaching-pack/example_pack_manifest.json`](https://github.com/gasyoun/SamasaChakram/blob/main/teaching-pack/example_pack_manifest.json) (19 approved examples) + [`JEV_SAMASA_SUBTYPE_CHOICE_PROBE_24-09-2026.md`](https://github.com/gasyoun/SamasaChakram/blob/main/JEV_SAMASA_SUBTYPE_CHOICE_PROBE_24-09-2026.md) (18 gold gallery compounds).
- **Method:** Stratify probe predictions by `len(constituent_groups)` ($2$ vs. $\ge 3$); compute exact-leaf accuracy, macro-F1, and Spearman $\rho$ between depth and error rate.
- **Expected output:** Depth-stratified accuracy table + calibration curve.
- **Research read:** Tests whether flat 58-way subtype classification fails on nested *samāsa*s, motivating hierarchical/dependency formulations (DepNeCTI).
- **Learner read:** Identifies which compound depths require explicit bracket scaffolding before learners attempt independent reading.
- **Nearest existing ID + delta:** H5278 (Jev choice probe, `61.1%` overall accuracy) — H5278 reported aggregate accuracy only; SC-H1 stratifies by constituent-group depth.
- **Data-readiness:** Ready now (committed).

### SC-H2: Type-Order Priors Improve Nested Disambiguation
- **Claim:** Conditioning constituent-order priors (ADR 0006 `type-order-priors`) reduces *tatpuruṣa* vs. *bahuvrīhi* confusion on `top1000` Drumam compounds by $\ge 5$ F0.5 points.
- **Committed dataset(s):** `drumam/` base-productivity crosswalk (H8607) + `docs/chastotnosti/` `top1000` Drumam-typed DCS compounds.
- **Method:** Ablation (`--prior` on vs. off) over a frozen 100-compound stratified gold sample (Cohen's $\kappa \ge 0.80$ double-annotated); report P/R/F0.5 and harm rate.
- **Expected output:** Paired McNemar's test + confusion matrix delta.
- **Research read:** Quantifies the value of Pāṇinian/corpus order priors in low-resource compound disambiguation.
- **Learner read:** Surfaces which compound types have reliable positional cues that students can use as reading heuristics.
- **Nearest existing ID + delta:** H8607 (base-productivity crosswalk) — H8607 established the prior table; SC-H2 tests its causal impact on disambiguation F0.5.
- **Data-readiness:** Needs 100-item frozen gold sample.

### SC-H3: Exact-Word vs. Family-Illustration Linkage Gap
- **Claim:** Replacing the 8 family-illustration links in [`samasacakra/samasacakra-taxonomy.json`](https://github.com/gasyoun/SamasaChakram/blob/main/samasacakra/samasacakra-taxonomy.json) with exact-word *Klammerdiagramm* renders raises taxonomy linkage precision from `0.5294` to `1.0000` and F0.5 from `0.3571` to $\ge 0.65$.
- **Committed dataset(s):** [`samasacakra/samasacakra-taxonomy.json`](https://github.com/gasyoun/SamasaChakram/blob/main/samasacakra/samasacakra-taxonomy.json) + [`teaching-pack/example_pack_manifest.json`](https://github.com/gasyoun/SamasaChakram/blob/main/teaching-pack/example_pack_manifest.json).
- **Method:** Re-run [`scripts/eval_samasachakram.py`](https://github.com/gasyoun/SamasaChakram/blob/main/scripts/eval_samasachakram.py) after each batch of exact-word renders.
- **Expected output:** Updated P/R/F0.5/F1 trajectory in `eval_samasachakram.py --json`.
- **Research read:** Separates true lexical-example coverage from type-level proxy illustrations in digital-edition taxonomies.
- **Learner read:** Ensures every wheel leaf links to a diagram of the exact compound shown on the card, eliminating learner confusion.
- **Nearest existing ID + delta:** H8028 (`example_pack_manifest.json` audit) — H8028 flagged the 8 family-illustration links; SC-H3 tracks their conversion to exact-word F0.5.
- **Data-readiness:** Ready now (baseline computed).

### SC-H4: Right-to-Left Bracketed Reading Reduces Parse Time
- **Claim:** Learners trained with right-to-left *Klammerdiagramm* + *Klammerübersetzung* brackets achieve higher case-role accuracy and lower reading time on 4+ member compounds than linear-gloss controls.
- **Committed dataset(s):** [`docs/LEITAN_66_1_LEARNER_TRIAL.md`](https://github.com/gasyoun/SamasaChakram/blob/main/docs/LEITAN_66_1_LEARNER_TRIAL.md) + [`sanskrit-right-to-left-reading.md`](https://github.com/gasyoun/SamasaChakram/blob/main/sanskrit-right-to-left-reading.md).
- **Method:** Two-arm crossover trial ($N \ge 20$); report Cohen's $d$ on accuracy and median time-to-parse, with inter-rater $\kappa$ on open-ended translations.
- **Expected output:** Crossover effect-size table.
- **Research read:** Provides empirical pedagogical validation for visual bracket-tree notation in Sanskrit reading instruction.
- **Learner read:** Directly measures whether the *Klammerdiagramm* method speeds up real-text comprehension.
- **Nearest existing ID + delta:** H1020/H8028 (reading pilot) — pilot verified diagram correctness; SC-H4 tests learner comprehension gain.
- **Data-readiness:** Needs trial protocol + learner cohort data.

### SC-H5: Corpus Frequency vs. Taxonomy Granularity Mismatch
- **Claim:** The 58-leaf *Samāsacakra* taxonomy exhibits a power-law coverage skew where $\le 15$ leaves account for $> 70\%$ of `top1000` Drumam-typed DCS compounds.
- **Committed dataset(s):** `docs/chastotnosti/` `top1000` Drumam-typed DCS compounds + [`samasacakra/samasacakra-taxonomy.json`](https://github.com/gasyoun/SamasaChakram/blob/main/samasacakra/samasacakra-taxonomy.json).
- **Method:** Map `top1000` types to the 58 taxonomy leaves; compute Gini coefficient and cumulative coverage curve.
- **Expected output:** Lorenz curve + ranked leaf-frequency table.
- **Research read:** Quantifies the divergence between classical *śāstra* taxonomy granularity and attested epic/kāvya corpus distribution.
- **Learner read:** Guides curriculum ordering so students master the high-yield 15 leaves first.
- **Nearest existing ID + delta:** H8606 (`/chastotnosti/` frequency page) — H8606 published raw counts; SC-H5 measures Gini skew against the 58-leaf wheel.
- **Data-readiness:** Ready now (committed).

### SC-H6: Cross-Family LLM Agreement on Compound Subtypes
- **Claim:** A cross-family (non-Anthropic) annotator blinded to pass provenance achieves $\kappa < 0.65$ with the H5278 probe on non-*tatpuruṣa* classes, revealing systematic label-bias.
- **Committed dataset(s):** [`JEV_SAMASA_SUBTYPE_CHOICE_PROBE_24-09-2026.md`](https://github.com/gasyoun/SamasaChakram/blob/main/JEV_SAMASA_SUBTYPE_CHOICE_PROBE_24-09-2026.md) (18 gold compounds).
- **Method:** Run DeepSeek / open-weight model blinded on the 18 gold compounds; report `model×model` and `human×model` Cohen's $\kappa$ and Krippendorff's $\alpha$.
- **Expected output:** Cross-family agreement matrix with honest channel labels.
- **Research read:** Eliminates single-family self-preference confounds per ACL annotator-validity standards.
- **Learner read:** Flags which compound classes are genuinely ambiguous even for strong models and need explicit teacher notes.
- **Nearest existing ID + delta:** H5278 (single-model probe) — H5278 used one model; SC-H6 adds cross-family agreement.
- **Data-readiness:** Ready now (18 gold compounds committed).

### SC-H7: Compound-Boundary (Sandhi-Split) Segmentation Accuracy
- **Claim:** Automated *samāsa* boundary segmentation (e.g., neural/transformer splitter) achieves lower boundary F0.5 on 4+ member compounds than on 2-member compounds due to internal sandhi ambiguity.
- **Committed dataset(s):** `klammerdiagramm/*.json` word/constituent boundaries + [`teaching-pack/example_pack_manifest.json`](https://github.com/gasyoun/SamasaChakram/blob/main/teaching-pack/example_pack_manifest.json).
- **Method:** Evaluate boundary P/R/F0.5 and harm rate stratified by member count ($2$ vs. $\ge 4$), benchmarked against `W17-2214` baselines.
- **Expected output:** Boundary F0.5 table stratified by compound length.
- **Research read:** Separates segmentation errors from structural-typing errors in end-to-end *samāsa* parsing.
- **Learner read:** Identifies which sandhi-join patterns cause the most splitting errors for students.
- **Nearest existing ID + delta:** H8028 (`example_pack_manifest.json`) — H8028 stores gold constituent groups; SC-H7 tests automated boundary recovery.
- **Data-readiness:** Ready now (gold boundaries committed).

### SC-H8: Klammerübersetzung Gloss-Alignment Fidelity
- **Claim:** Bracketed *Klammerübersetzung* translations preserve head–modifier case-role alignment better than unbracketed linear translations on multi-member compounds.
- **Committed dataset(s):** [`docs/LEITAN_TRANSLATION_COMPARISON.md`](https://github.com/gasyoun/SamasaChakram/blob/main/docs/LEITAN_TRANSLATION_COMPARISON.md) + `teaching-pack/example_pack_manifest.json` (`aligned_translation`).
- **Method:** Double-annotate dependency/case-role preservation on a frozen 20-compound sample (Cohen's $\kappa \ge 0.80$); compare bracketed vs. linear glosses.
- **Expected output:** Paired accuracy + $\kappa$ table.
- **Research read:** Tests whether bracketed glossing reduces structural drift in Sanskrit-to-Russian/English translation.
- **Learner read:** Shows whether bracketed glosses help learners map each Sanskrit stem to its exact role in the translation.
- **Nearest existing ID + delta:** H1010/H8028 (Leitan translation alignment) — previous work documented examples; SC-H8 measures head–modifier fidelity.
- **Data-readiness:** Ready now (comparison doc + manifest committed).

### SC-H9: Reading-Route Ordering vs. Arbitrary Ordering
- **Claim:** Following the `docs/route/` pilot sequence reduces learner parse-error rate on unseen 3+ member compounds compared to frequency-only or alphabetical ordering.
- **Committed dataset(s):** `docs/route/` + [`scripts/check_route_pilot.py`](https://github.com/gasyoun/SamasaChakram/blob/main/scripts/check_route_pilot.py).
- **Method:** Two-arm pilot ($N \ge 20$ learners); compare error rate and completion rate between route-ordered and shuffled-order cohorts.
- **Expected output:** Cohort error-rate comparison + effect size.
- **Research read:** Evaluates curriculum-sequencing effects in computational/pedagogical Sanskrit reading.
- **Learner read:** Validates whether the recommended route actually makes hard compounds easier to reach.
- **Nearest existing ID + delta:** H8620 (route pilot) — H8620 shipped the route; SC-H9 tests its pedagogical effect.
- **Data-readiness:** Needs learner cohort run.

### SC-H10: Visual-Annotation Stability (Ghost Members & II_START)
- **Claim:** Independent annotators achieve high agreement ($\kappa \ge 0.80$) on standard binary *Klammerdiagramm* brackets, but lower agreement ($\kappa < 0.65$) on ghost-member insertion and `II_START` placement.
- **Committed dataset(s):** [`docs/LEITAN_VISUAL_ANNOTATION.md`](https://github.com/gasyoun/SamasaChakram/blob/main/docs/LEITAN_VISUAL_ANNOTATION.md) + `klammerdiagramm/*.json`.
- **Method:** Double-annotate a frozen 15-compound sample for bracket structure, ghost members, and `II_START`; report per-layer Cohen's $\kappa$.
- **Expected output:** Per-layer inter-annotator agreement table.
- **Research read:** Pinpoints which visual-annotation conventions are underspecified and require formalisation.
- **Learner read:** Prevents inconsistent diagram conventions across lessons.
- **Nearest existing ID + delta:** H8424 (historical plate verification) — H8424 checked plate geometry; SC-H10 measures human annotation stability.
- **Data-readiness:** Needs double-annotation pass.

### SC-H11: Confidence-Gated Calibration Transfer Across Compound Depths
- **Claim:** The H5278 confidence gate ($\text{conf} \ge 0.60 \implies 100\%$ precision) holds at $d = 1, 2$ but degrades at $d \ge 3$ due to overconfident misclassifications on nested compounds.
- **Committed dataset(s):** [`samasacakra/jev-subtype-choice-results.json`](https://github.com/gasyoun/SamasaChakram/blob/main/samasacakra/jev-subtype-choice-results.json) + [`teaching-pack/example_pack_manifest.json`](https://github.com/gasyoun/SamasaChakram/blob/main/teaching-pack/example_pack_manifest.json).
- **Method:** Compute Expected Calibration Error (ECE) and gated precision/coverage at $\text{conf} \ge 0.60$, stratified by `len(constituent_groups)`.
- **Expected output:** Depth-stratified calibration & gate-precision table.
- **Research read:** Tests whether confidence-based abstention remains reliable on multi-member *samāsa*s.
- **Learner read:** Prevents showing false-confidence automated hints on deep compounds.
- **Nearest existing ID + delta:** H5278 / SC-H1 — H5278 reported aggregate gate precision; SC-H11 tests calibration stability across depths.
- **Data-readiness:** Ready now (committed).

### SC-H12: Lexicon-to-Corpus Density (Compositional vs. Lexicalized Compounds)
- **Claim:** $> 65\%$ of `top1000` Drumam-typed DCS compounds do not appear as standalone headwords in Cologne `csl-orig` dictionaries, confirming productive compositionality over lexicalization.
- **Committed dataset(s):** `docs/chastotnosti/` + `samasacakra/top1000/` + `csl-orig` SLP1 headword exports (read-only join).
- **Method:** Exact SLP1 lemma join against MW/PWG headword lists; report match rate stratified by compound length.
- **Expected output:** Headword match-rate table by compound length.
- **Research read:** Quantifies lexicalization vs. productivity in epic/kāvya compounds.
- **Learner read:** Tells learners when to look up a compound in a dictionary vs. parse it compositionally.
- **Nearest existing ID + delta:** Section 5.2 (Lexicon-to-Corpus Density Crosswalk) — formalised as a falsifiable hypothesis.
- **Data-readiness:** Ready now (with `csl-orig` headword export).

### SC-H13: `II_START` Position Predicts Translation Clause Reordering
- **Claim:** Compounds with non-final head (`II_START` $< \text{len}(\text{tokens}) - 1$) exhibit higher token-to-gloss reordering distance in `aligned_translation` than pure right-branching compounds.
- **Committed dataset(s):** `klammerdiagramm/*.json` (`II_START`, `tokens`) + [`teaching-pack/example_pack_manifest.json`](https://github.com/gasyoun/SamasaChakram/blob/main/teaching-pack/example_pack_manifest.json) (`aligned_translation`).
- **Method:** Compute Kendall's $\tau$ between Sanskrit token order and Russian gloss order, stratified by `II_START` position.
- **Expected output:** Reordering-distance ($\tau$) comparison table.
- **Research read:** Links *Klammerdiagramm* structural head placement to cross-lingual word-order divergence.
- **Learner read:** Explains why non-final-head compounds require jumping ahead in the Russian translation.
- **Nearest existing ID + delta:** H8028 (`example_pack_manifest.json`) — H8028 stored `II_START` and `aligned_translation`; SC-H13 correlates them.
- **Data-readiness:** Ready now (committed).

---

## 3. Visualisation Proposals

1. **Taxonomy Coverage & Linkage Funnel**
   - **Path:** Upgrade [`docs/samasa-indexes.html`](https://github.com/gasyoun/SamasaChakram/blob/main/docs/samasa-indexes.html)
   - **Dataset + loader:** `scripts/eval_samasachakram.py --json` + `samasacakra/samasacakra-taxonomy.json`
   - **Chart type:** Stacked horizontal bar / funnel (58 total leaves $\to$ 17 linked $\to$ 9 exact-word)
   - **ASCII mockup:**
     ```text
     All Leaves (58)  [==================================================] 100%
     Linked     (17)  [===============                                   ]  29%
     Exact-Word  (9)  [========                                          ]  16%
     ```
   - **Research read:** Surfaces exact-word vs. proxy-illustration recall at a glance.
   - **Learner read:** Shows which branches of the wheel have full worked diagrams.
   - **Effort:** S

2. **Compound Depth vs. Probe Accuracy Scatter/Bar**
   - **Path:** New `docs/reports/depth_accuracy.html` (or section in `docs/samasa-indexes.html`)
   - **Dataset + loader:** `JEV_SAMASA_SUBTYPE_CHOICE_PROBE_24-09-2026.md` results JSON + `teaching-pack/example_pack_manifest.json`
   - **Chart type:** Grouped bar chart (depth $2, 3, 4+$ vs. accuracy %)
   - **ASCII mockup:**
     ```text
     Acc% | [###] 85%   [## ] 60%   [#  ] 35%
          +-----------------------------------
            Depth 2     Depth 3     Depth 4+
     ```
   - **Research read:** Visualises structural complexity decay for ACL error analysis.
   - **Learner read:** Sets expectations for when multi-step bracketing is needed.
   - **Effort:** S

3. **Corpus Frequency vs. Wheel Granularity Lorenz Curve**
   - **Path:** Upgrade [`docs/chastotnosti/`](https://github.com/gasyoun/SamasaChakram/tree/main/docs/chastotnosti)
   - **Dataset + loader:** `top1000` Drumam-typed DCS compounds + `samasacakra-taxonomy.json`
   - **Chart type:** Lorenz curve + Pareto bar overlay
   - **ASCII mockup:**
     ```text
     Cum% |          .--*
          |       .-'
          |    .-'   (Gini = 0.xx)
          +----------------
            0%   50%  100% Leaves
     ```
   - **Research read:** Demonstrates Zipfian concentration of attested *samāsa* types.
   - **Learner read:** Highlights the "core 15" compound types worth learning first.
   - **Effort:** M

4. **Cross-Family Subtype Confusion Matrix**
   - **Path:** New `docs/reports/subtype_confusion.html`
   - **Dataset + loader:** H5278 probe JSON + cross-family run JSON
   - **Chart type:** 4×4 macro-class heatmap (*Avyayībhāva, Tatpuruṣa, Bahuvrīhi, Dvandva*)
   - **ASCII mockup:**
     ```text
             Avy  Tat  Bah  Dva
     Avy  [  100   0    0    0 ]
     Tat  [    5  75   15    5 ]
     ```
   - **Research read:** Pinpoints *tatpuruṣa*–*bahuvrīhi* boundary errors.
   - **Learner read:** Warns learners about the most common semantic misreadings.
   - **Effort:** M

5. **Diachronic Pack & Gate Timeline**
   - **Path:** Upgrade [`docs/SAMASA_KNOWLEDGE_HUB.md`](https://github.com/gasyoun/SamasaChakram/blob/main/docs/SAMASA_KNOWLEDGE_HUB.md)
   - **Dataset + loader:** `.ai_state.md` milestones + `teaching-pack/example_pack_manifest.json`
   - **Chart type:** Milestone timeline (v0.1.0 $\to$ v0.7.0 $\to$ H8028 $\to$ H8607)
   - **ASCII mockup:**
     ```text
     07-2026 [v0.1-0.7 Wheel] ---> 09-2026 [H5278 Probe] ---> 11-2026 [H8028 Pack]
     ```
   - **Research read:** Documents dataset provenance and ruling history (e.g. D5 recut).
   - **Learner read:** Shows how the reading pack evolved from raw plates to verified lessons.
   - **Effort:** S

---

## 4. ACL-Anthology Method Crosswalk

| Method | Linked ACL Paper(s) | Committed Dataset | Enables | Nearest Repo Equivalent (Gap Delta) |
| :--- | :--- | :--- | :--- | :--- |
| **SaCTI (4-class binary)** | [Krishna et al., WSSANLP 2016 (W16-3701)](https://aclanthology.org/W16-3701/) | `top1000` Drumam compounds | SC-H2, Confusion Matrix | H5278 58-way probe (no 4-class macro rollup or feature ablation) |
| **Neural Feature-vs-End2End** | [Sandhan et al., ISCLS 2019 (W19-7503)](https://aclanthology.org/W19-7503/) | `top1000` + `drumam/` priors | SC-H2 | ADR 0006 `--prior` flag (not yet benchmarked against neural baseline) |
| **DepNeCTI (Nested Compounds)** | [Sandhan et al., EMNLP 2023 Findings](https://aclanthology.org/2023.findings-emnlp.914/) | `example_pack_manifest.json` (19 approved) | SC-H1, Depth Viz | `klammerdiagramm/*.json` trees (no automated DepNeCTI parser eval) |
| **SanskritShala Toolkit** | [Sandhan et al., ACL 2023 Demo](https://aclanthology.org/2023.acl-demo.10/) | `klammerdiagramm/` + `docs/route/` | Pedagogical UI | `docs/index.html` wheel (no live neural compound splitter) |
| **Word Segmentation Dataset** | [Krishna et al., SIGHUM 2017 (W17-2214)](https://aclanthology.org/W17-2214/) | `teaching-pack/` | Boundary F0.5 (SC-H7) | `check_example_pack.py` (checks render parity, not split F0.5) |

**What to adopt first and why:** Adopt **DepNeCTI** ([Sandhan et al., 2023](https://aclanthology.org/2023.findings-emnlp.914/)) and **span-level P/R/F0.5** first on the 19 approved compounds in `example_pack_manifest.json`. It applies directly to committed data now, bridges the gap between flat 58-way subtype probes and *SamasaChakram*'s hierarchical *Klammerdiagramm* trees, and gives an immediate ACL-comparable baseline.

---

## 5. New Sections Mining Additional Layers

1. **Withheld & Superseded Readings Gallery**
   - **Surfaces:** `withheld` examples (e.g., `uddama-plate-historical` superseded by MG vote D5).
   - **Reuse asset + join key:** `teaching-pack/example_pack_manifest.json` (`id` + `withheld_reason`).
   - **Chain:** `Claim (D5 recut improves structural fidelity) -> Evidence (historical vs. Leitan JSON) -> Source (klammerdiagramm-uddama-plate-historical.json)`.
   - **Boundary:** Owned by `SamasaChakram`.
   - **Research / Learner read:** Documents editorial adjudication transparently / teaches learners why naive right-branching fails.

2. **Lexicon-to-Corpus Density Crosswalk**
   - **Surfaces:** Whether `top1000` DCS compounds appear as headwords in Cologne dictionaries.
   - **Reuse asset + join key:** `csl-orig` / kosha headword exports (SLP1 lemma join).
   - **Chain:** `Claim (most nested compounds are compositional, not lexicalized) -> Evidence (headword match rate) -> Source (docs/chastotnosti/ + csl-orig)`.
   - **Boundary:** Read-only consumption of Cologne headword exports; no `csl-orig` mutation.
   - **Research / Learner read:** Quantifies lexicalization vs. productivity / tells learners when to look up a compound vs. parse it.

---

## 6. Prioritised Build Backlog

> **Next Implementation Plan (16-12-2026):** See [`docs/plans/2026-12-16-samasachakram-next-implementation-plan.md`](plans/2026-12-16-samasachakram-next-implementation-plan.md) for the ordered Track A (agent-executable A1–A6) and Track B (human-gated) queue after SC-H1/SC-H2/SC-H6/W3.1–W3.3 landed.

> **15-12-2026 Ground-Truth Delta:** Since 10-12-2026, W0.1–W0.3 (`check_scharf_receipt.py`, dvigu Q-A–Q-D, ADR-0004 `main` links), W1.1–W1.2 (`CANONICAL_DB` +43 Leitan examples, `ask_bv_role` hint), and baseline scripts [`eval_cross_family_kappa.py`](https://github.com/gasyoun/SamasaChakram/blob/main/scripts/eval_cross_family_kappa.py), [`eval_prior_ablation.py`](https://github.com/gasyoun/SamasaChakram/blob/main/scripts/eval_prior_ablation.py), and [`eval_sandhi_split.py`](https://github.com/gasyoun/SamasaChakram/blob/main/scripts/eval_sandhi_split.py) have landed, alongside [`reports/DRUMAM_HINT_COVERAGE_15-12-2026.md`](https://github.com/gasyoun/SamasaChakram/blob/main/reports/DRUMAM_HINT_COVERAGE_15-12-2026.md), [`reports/DRUMAM_SEMANTIC_SIGNALS_15-12-2026.md`](https://github.com/gasyoun/SamasaChakram/blob/main/reports/DRUMAM_SEMANTIC_SIGNALS_15-12-2026.md), and [`reports/LEITAN_COVERAGE_AUDIT_15-12-2026.md`](https://github.com/gasyoun/SamasaChakram/blob/main/reports/LEITAN_COVERAGE_AUDIT_15-12-2026.md).

| Rank | Item | Leverage | Effort | Dependencies | Owning Repo | Tier | Starter Line |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | SC-H1 Depth-Stratified Eval + Span F0.5 | High | S | `eval_samasachakram.py` | `SamasaChakram` | Sonnet 5 (`claude-sonnet-5`) | **Executed 16-12-2026 (`CONFIRMED`):** 4-family depth decay ($\rho = 0.3401\text{–}0.5289$), 4-class macro confusion (`nemotron-3.5` `0.8889`), and DepNeCTI-aligned bracket-span baselines over `N=19` approved *Klammerdiagramm* ASTs (`right_branching` `0.0816` vs. `left_branching` `0.5714` internal USS, `0.0000` EM for both on `n>=4`); [`SC_H1_DEPTH_AND_SPAN_EVAL_2026-12-16.md`](https://github.com/gasyoun/SamasaChakram/blob/main/reports/SC_H1_DEPTH_AND_SPAN_EVAL_2026-12-16.md) |
| 2 | SC-H3 Exact-Word Wheel Coverage Funnel | High | S | `eval_samasachakram.py` | `SamasaChakram` | Sonnet 5 (`claude-sonnet-5`) | `Read ~/Documents/GitHub/Uprava/handoffs/H###-Sonnet5_SamasaChakram_coverage_funnel_DD.MM.YY.md and execute it.` |
| 3 | SC-H5 Corpus Gini & Pareto Viz | Medium | M | `docs/chastotnosti/` | `SamasaChakram` | Fable 5 (`claude-fable-5`) | `Read ~/Documents/GitHub/Uprava/handoffs/H###-Fable5_SamasaChakram_corpus_gini_DD.MM.YY.md and execute it.` |
| 4 | SC-H6 Cross-Family Subtype Agreement | Medium | M | H5278 probe JSON | `SamasaChakram` | Opus 4.8 (`claude-opus-4-8`) | **Executed 15-12-2026 (CONFIRMED):** 4 families (`jev-1.13.0`, `deepseek-flash`, `qwen4-35b`, `nemotron-3.5`); all 6 `model×model` pairs $\kappa < 0.65$ on non-*tatpuruṣa* (`0.1176–0.6250`, 4-rater $\alpha = 0.3664$); [`SC_H6_CROSS_FAMILY_AGREEMENT_2026-12-15.md`](https://github.com/gasyoun/SamasaChakram/blob/main/reports/SC_H6_CROSS_FAMILY_AGREEMENT_2026-12-15.md) |
| 5 | SC-H2 Type-Order Prior Ablation | Medium | M | 100-item gold sample | `SamasaChakram` | Fable 5 (`claude-fable-5`) | **Executed 16-12-2026 (`DEFER`):** frozen `N=100` [`sc_h2_frozen_gold.tsv`](https://github.com/gasyoun/SamasaChakram/blob/main/samasacakra/top1000/data/sc_h2_frozen_gold.tsv) + `N=725` cross-genre pool; `norm_s1_s2` passes 80/20 (`93.22% @ 40.7%`, `+0.3672 F0.5`) yet fails OOD (`Gita -> Non-Gita` `79.17%`, `1 gain < 5 harms`) & canonical sim (`2 < 4`); [`SC_H2_MULTISOURCE_PRIOR_ABLATION_2026-12-16.md`](https://github.com/gasyoun/SamasaChakram/blob/main/reports/SC_H2_MULTISOURCE_PRIOR_ABLATION_2026-12-16.md) |

---

## 7. Deferred / Out-of-Scope Appendix

- **TEI / OntoLex compound serialization** — routed to `csl-standards` (boundary rule).
- **Full DCS corpus-wide compound extraction** — routed to `VisualDCS` (boundary rule); `SamasaChakram` consumes `top1000` downstream only.
- **Unverified external assets:** Any *Amarakoṣa* or *Aṣṭādhyāyī* sūtra-mapping table not yet present in `SamasaChakram` or kosha manifests is marked *unverified* and deferred until a committed join key is confirmed.

_Dr. Mārcis Gasūns_
