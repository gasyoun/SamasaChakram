# SamasaChakram — Next Implementation Plan (Post-16-12-2026 Wave)

> **Superseded (23-12-2026):** All Track A units, `@DECIDE-A..J` (`PR #206`, `#211`, `#222`), `W1.1` reconciliation (`51+16+8=75`), and `W4.2` (`16` gates, `check_repo_truth.py`, `PR #223`) are complete. See the active plan in [`docs/ROADMAP_2026_2027.md`](../ROADMAP_2026_2027.md). Figures below (`15` gates, `59/67 §§`) preserve the 16–21-12-2026 historical snapshot.

_Created: 16-12-2026 · Anchor: `main` (`4b6e310`, updated at `e3da191`) · Roadmap: [`docs/ROADMAP_2026_2027.md`](../ROADMAP_2026_2027.md) · Research Agenda: [`docs/SAMASACHAKRAM_RESEARCH_AGENDA.md`](../SAMASACHAKRAM_RESEARCH_AGENDA.md)_
_Revised: 16-12-2026 (critique pass + research-agenda re-baseline): A1/A2/A5 marked DONE (`#179`, `#180`, `#181`); A3 re-targeted onto validated `N=725` gold + Kulkarni & Kumar 2013 Table 5 (no unvalidated `top1000_typed` labels); A4 updated to the true `9` `taxonomy_link_audit` proxy links (`8/17 = 0.4706` baseline) + `evaluate_wheel_coverage()` bug fix._
_Revised: 21-12-2026 (truth pass): Track A is drained — A3 marked DONE (`#183` population lens + no-zero-padding Gini; `#208` restored its report section; `#209` implemented `lorenz_curve_58leaves()` / `corpus_lorenz`), A4 DONE (`#185`), A6 DONE (`#178`, `#194`, `#206`) with its `@DECIDE-A..E` items still awaiting MG. Track B is human-gated; nothing agent-executable remains in this plan._

## 0. Verified Baseline & Locked Fences

- **Current State (`main` @ `e3da191`):**
  - `15` CI/local gates green via `python scripts/run_all_checks.py` (`AGENTS.md` gate-count assert enforced).
  - `CANONICAL_DB`: `204` entries (`201/201` click-through, `0` harmful hints across `3,060` reachable states — hint-parity gate; see [`changelog_queue/2026-12-16-080856-w1-rescue-examples.md`](../../changelog_queue/2026-12-16-080856-w1-rescue-examples.md) and `.ai_state.md` 16-12 entry; the hint dashboard's walk-steps column sums to `1,354`, not `3,060`) + `3` `CANONICAL_DB_EDITORIAL` drafts; `59/67` Leitan `§§` covered ([`LEITAN_COVERAGE_AUDIT_15-12-2026.md`](../../reports/LEITAN_COVERAGE_AUDIT_15-12-2026.md)).
  - Completed ACL uplifts & evaluations: `samasacakra/DATASHEET.md` (PR #158), `SC-H6` cross-family agreement (PR #167), `SC-H2` multi-source prior ablation (`DEFER`, PR #168 & #170), `W3.1/W3.2` offline `top1000` × Drumam audit (PR #171), `W3.3` Scharf cleared gold (`32` rows, PR #164), `SC-H1` + `SC-H11` + DepNeCTI bracket-span evaluation (PR #174), Unit A1 (`SC-H1`/`SC-H7`/`SC-H13` Gate 1 parity, PR #179), Unit A2 (`W3.2` `atharvāṅgirasaḥ` trainer fix, PR #180), and Unit A5 (`SC-H12` lexicon-density crosswalk, `SUPPORTED` `0.672`, PR #181).
- **Locked / Refuted Fences (do not re-litigate without new ruling):**
  - `SC-H2` type-order priors remain **`DEFER`** (fail OOD `79.17%` and canonical simulation `2 < 4`; do not wire into `drumam/`).
  - `SC-H13` (`II_START` reordering) is **pruned / deferred** (underpowered `N=12` and cross-script substring ceiling $\tau=1.0000$ in `SC_H13_IISTART_REORDERING_2026-12-16.md`; `eval_iistart_reordering.py` stays in Gate 1 as a retired diagnostic only).
  - `samasacakra/top1000/data/top1000_typed.tsv` remains frozen under its legacy schema gate (`0/1000` zero-shot deterministic coverage; `816/1000` collapsed into `ṣaṣṭhī`/`dvitīyā`).
  - `uddama-plate-historical` remains `withheld` per MG vote D5 (`uddama-leitan` is the approved constituency).
  - Never hand-edit generated pages (`docs/index.html`, `docs/drumam/index.html`, `docs/drumam/samasa_trainer.html`, `docs/samasa-indexes.html`, `docs/chastotnosti/`, `reports/DRUMAM_HINT_COVERAGE_15-12-2026.md`).

---

## Track A — Agent-Executable Units (Unblocked, Ordered by Dependency & Leverage)

### Unit A1 — CI & Eval Hygiene (`SC-H1` / `SC-H7` / `SC-H13` Parity) — **DONE (PR #179)**
- Landed `scripts/test_eval_iistart_reordering.py`, `reports/SC_H13_IISTART_REORDERING_2026-12-16.md`, offline `uniform2` controller in `scripts/eval_sandhi_split.py`, and Gate 1 `pytest` wiring (`len(GATES) == 15`).

### Unit A2 — `W3.2` Trainer Circular-Contamination Cleanup — **DONE (PR #180)**
- Landed `atharvāṅgirasaḥ` relabeled as `itaretara-dvandva` in `drumam/src/trainer_data.js` without circular `top1000_typed` attribution, and rebuilt `docs/drumam/samasa_trainer.html`.

### Unit A3 — `SC-H5` Corpus Gini & Pareto Visualization — **DONE (`#183`, `#208`, `#209`)**
- **Goal:** Map validated subtype-annotated compound counts across all `58` taxonomy leaves (replacing the `10`-entry `pilot_data.json` placeholder in `evaluate_corpus_gini()`) and publish a Lorenz/Pareto visualization in `docs/chastotnosti/`.
- **Valid corpus sources (16-12-2026 re-baseline):** Do **not** use unvalidated `top1000_typed.tsv` subtype labels (invalidated by `W3.1/W3.2`); map the validated `N=725` 4-source gold pool (`Gita`, `Sangram P4`, `Scharf`, `Sangram BV`) and Kulkarni & Kumar (2013) Table 5 (`~64k` contextual two-member compounds cited in `pilot_data.json`) / SaCTI/NeCTI gold distributions separately, each with explicit `N=` denominators per ADR 0002/0003.
- **Files:**
  - Modify: [`scripts/eval_samasachakram.py`](../../scripts/eval_samasachakram.py) (`evaluate_corpus_gini` reading explicit validated distributions with clear source separation per ADR 0002/0003).
  - Modify: `samasacakra/build_frequency.py` → regenerate `docs/chastotnosti/index.html` + update `samasacakra/check_frequency.py` canary expectations if page bytes change intentionally.
  - Create: `reports/SC_H5_CORPUS_GINI_PARETO_YYYY-MM-DD.md` (with `verify_uplift.py` check: explicit `N=` denominators + source caveats).
- **Acceptance:** `python samasacakra/check_frequency.py`, `python samasacakra/check_frequency.py --selftest`, `python scripts/run_all_checks.py` green.

### Unit A4 — `SC-H3` Wheel Coverage Funnel Viz & High-Yield Leaf Diagrams (`W2.3`)
- **Goal:** Fix `evaluate_wheel_coverage()` in [`scripts/eval_samasachakram.py`](../../scripts/eval_samasachakram.py) (which currently reads `scope.coverage.family_illustration_links = 0` instead of the `9` recorded proxy links in `taxonomy_link_audit`, falsely reporting `precision = 1.0`), surface the true `58 -> 17 -> 8 exact-word` (`0.4706` precision, `0.1379` recall) funnel on `docs/samasa-indexes.html`, resolve manifest `Q1` by replacing all `9` family-illustration proxy links (`prathama`, `sasthi`, `upapada`, `madhyamapadalopin`, `upamita`, `rupaka`, `sasthyartha`, `adi`, `itaretara`) with exact-word *Klammerdiagramm* renders, and push coverage to `25+` exact-word leaves.
- **Files:**
  - Modify: [`scripts/eval_samasachakram.py`](../../scripts/eval_samasachakram.py) (`evaluate_wheel_coverage` reading `taxonomy_link_audit.family_illustration_links`).
  - Modify: `samasacakra/build_samasa_indexes.py` → regenerate `docs/samasa-indexes.html`.
  - Add `/klammerdiagramm` trios (`klammerdiagramm/*.json`, `.svg`, `.html`, `.png`) + register in `teaching-pack/example_pack_manifest.json` (close `Q1` and update `scope.coverage`) and `samasacakra/samasacakra-taxonomy.json`; split grounds per [ADR 0004](../adr/0004-compound-forms-and-attestations.md) + `drumam/src/attested_splits.js` — no invented splits.
- **Acceptance:** `python scripts/check_example_pack.py`, `python samasacakra/check_quiz.py`, `python scripts/run_all_checks.py` green; `evaluate_wheel_coverage()` recall ≥ `25/58` = `0.4310` (≥`25` leaves plated — binds the stated `17 → 25+` goal, not merely `> 0.2931`) with `precision == 1.0000` (`0` family-illustration proxy links in `taxonomy_link_audit`).

### Unit A5 — `SC-H12` Lexicon-to-Corpus Density Crosswalk (Read-Only, Reuse-First) — **DONE (PR #181)**
- Landed `scripts/eval_lexicon_density.py`, `scripts/test_eval_lexicon_density.py`, and `reports/SC_H12_LEXICON_DENSITY_2026-12-16.md` (`SUPPORTED`: `672/1000 = 0.6720` absent overall; `2`-member `0.5466`, `3`-member `0.9910`, `4+` `1.0000`; `dcs_cdsl_xref.tsv` secondary lens `71/1000` all `in_cdsl=1`).

### Unit A6 — `W1.1` / `W1.2` / `W1.3` Drumam Audit & Policy Prep — **DONE (`#178`, `#194`, `#206`); `@DECIDE-A..E` await MG** — **PREP DONE (PR #187 + W1.2/W1.3 packet)**
- **`W1.1` (`PR #187`):** Landed `reports/W1_1_A6_REVIEW_SHEET_2026-12-16.md` (`16` uncovered `§§` classified into `14` structural + `2` compound-bearing, `3` `CANONICAL_DB_EDITORIAL` drafts `@DECIDE-C`, `18` withheld A4/PR #95 pack entries `@DECIDE-D`, `Q1` resolved `@DECIDE-E`).
- **`W1.2` + `W1.3` (17-12-2026):** Landed written per-node semantic hint policy [`docs/DRUMAM_SEMANTIC_HINT_POLICY_17-12-2026.md`](../DRUMAM_SEMANTIC_HINT_POLICY_17-12-2026.md) (live `204`-entry counts, `SC-H2` prior fence, `check_avyayi` BFS-vs-reachable caveat under `D-6`) and [`reports/W1_2_3_A6_DVIGU_AND_POLICY_REVIEW_2026-12-17.md`](../../reports/W1_2_3_A6_DVIGU_AND_POLICY_REVIEW_2026-12-17.md) (verified `ask_tp_numeral`/`r_km_dvigu`/`trainer.test.mjs` `0` *dvigu* items, reconciled `ROADMAP_2026_2027.md` `W0.1`/`W1.3`, packaged `@DECIDE-F`..`J`). Code changes remain gated on Track B #5 MG sign-off.

### Unit A7 (Follow-Up) — Re-scoped `SC-H7` Sandhi-Split Eval on Sandhied Surface Forms — **DONE**
- Landed frozen `N=200` `dcs-conllu` sandhied bench (`samasacakra/top1000/data/sc_h7_dcs_sandhi_bench.tsv`), DharmaMitra `unsandhied` snapshot (`sc_h7_dharmamitra_snapshot.json`), extended `scripts/eval_sandhi_split.py --bench`, offline unit tests in `scripts/test_eval_sandhi_split.py`, and `reports/SC_H7_SANDHI_SPLIT_2026-12-16.md` (`MIXED`: `drumam_once` drops `0.8376 -> 0.5644` F0.5, while DharmaMitra valid-only holds `0.9170 -> 0.9152` F0.5 with doubled `m>=4` harm `4.6% -> 9.3%` and `16.0%` bare-token API errors).

---

## Track B — Human-Gated (`@DECIDE` / `@WAITING`) Units

These items require human rulings, double-annotation, or external replies before code/publication changes can land:

1. **`W0.4` (`YZD`):** Teacher verdict on the 3 route-pilot examples (`docs/route/`).
2. **Sitting A — Expert Double-Annotation (`DATASHEET.md §6` + `SC-H8` + `SC-H10`):** Second human annotator pass over a stratified `N >= 50` compound seed to compute `human×human` $\kappa/\alpha$, paired with `SC-H8` gloss-alignment ($N=20$) and `SC-H10` visual-annotation stability ($N=15$).
3. **`W2.1` (Issue #37) & `W2.2`:** É. Leitan reply (`@WAITING` since `16-07-2026`) on the 12 editorial decisions in [`docs/LEITAN_EDITOR_README.md`](../LEITAN_EDITOR_README.md) and publication of the reference-methodological conspectus.
4. **Sitting B — Learner Cohort Trials (`SC-H4` & `SC-H9`):** Learner cohort trials ($N \ge 20$, [`docs/LEITAN_66_1_LEARNER_TRIAL.md`](../LEITAN_66_1_LEARNER_TRIAL.md) and `docs/route/`).
5. **`W1.1` / `W1.2` / `W1.3` Sign-Off:** MG ruling on [`W1_1_A6_REVIEW_SHEET_2026-12-16.md`](../../reports/W1_1_A6_REVIEW_SHEET_2026-12-16.md) (`@DECIDE-A`..`E`) and [`W1_2_3_A6_DVIGU_AND_POLICY_REVIEW_2026-12-17.md`](../../reports/W1_2_3_A6_DVIGU_AND_POLICY_REVIEW_2026-12-17.md) (`@DECIDE-F`..`J`: semantic-hint policy `D-6` and remaining *dvigu* branches `D-2`–`D-4`).

---

## Track C — Consolidation (`W4`, After Tracks A & B)

1. **`W4.1`:** Freeze taxonomy `v1.0`, rebuild all generated pages, cut release via `/cut-release`.
2. **`W4.2`:** Full truth pass across `README.md`, `docs/SAMASA_KNOWLEDGE_HUB.md`, `samasacakra/DATASHEET.md`, and `reports/` (zero stale manual counts).
3. **`W4.3`:** Year retro & 2028 roadmap fork list.

> **1-Month Astra 6.3 Execution Program (17-12-2026):** All remaining Track A/B/C deliverables above are bundled into [`docs/plans/2026-12-17-astra-6-3-one-month-program.md`](2026-12-17-astra-6-3-one-month-program.md) across 4 weekly GitHub Issues ([#195](https://github.com/gasyoun/SamasaChakram/issues/195)–[#198](https://github.com/gasyoun/SamasaChakram/issues/198)).

---

## Execution Protocol (Per Unit)

```bash
git fetch origin
git worktree add ../GitHub-worktrees/SamasaChakram/<unit-slug> -b <type>/<unit-slug> origin/main
# ... implement unit, run unit tests + python scripts/run_all_checks.py ...
# ... update changelog_queue/ + relevant docs/reports ...
git push -u origin <type>/<unit-slug>
gh pr create --head <type>/<unit-slug> --base main ...
gh pr merge --auto --squash <type>/<unit-slug>
```
