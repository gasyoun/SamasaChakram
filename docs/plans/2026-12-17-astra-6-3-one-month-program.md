# SamasaChakram — Astra 6.3 1-Month Execution Program (Re-baselined 23-12-2026)

_Created: 17-12-2026 · Re-baselined: 23-12-2026 (`1bbc9fb`) · Executor: **Astra 6.3** (`Codex Astra`) · Horizon: 1 month (`4` weekly issue slices) · Registry: [ISSUE_REGISTRY_PILOT.md](../ISSUE_REGISTRY_PILOT.md) (`H8832`, zero Uprava commits)_

> **23-12-2026 Status Reconcile (post-`#230`, `W4.1`/`W4.3` PR):**
> - **Landed (`PR #218`–`#230`):** `#195` closed (`PR #220` DharmaMitra sentence-context `SC-H7`, `PR #221` `SC-H5` Lorenz SVG + `DepNeCTI` `BLOCKED` report); `#196` closed partial (`PR #218` `H9109` residuals `ZSN`/`ZSW`, `PR #219` `17` exact-word leaf plates → `43/58` + `14` atlas anchors); `#197` closed (`PR #222` `W1.1` `51+16+8=75` + `W1.2` MW lexicon strict hints at `71.0%` coverage / `0` harm + `W2.4` trainer sync); `#198` auto-closed by `PR #224` (`W4.2` truth pass `#223` + `papers/` draft `#224`, updated to 12 pp. with CIs/p-values and OOD eval in `#230`; `21` CI gates post-`#229`).
> - **Carried forward (do NOT treat as closed with `#196`):** **Sitting A/B** offline harnesses → [`ROADMAP_2026_2027.md`](../ROADMAP_2026_2027.md) `W5.1`; **Issue `#37`** reference-methodological conspectus draft → `M2.3` (days 18–21 of Month-2 Atlas).
> - **Prepared in `awaiting-mg` PR (no `--auto`, tag pending MG):** `W4.1` `v1.1.0` freeze (`CHANGELOG.md` promoted from `20` queue fragments + `#200`–`#203`/`#214`–`#216`/`#219` backfill, all `7` generators byte-identical) and `W4.3` year retro + `H8832` pilot review (`PROVEN WITH GUARDRAILS`) + M2 handoff ([`reports/W4_3_YEAR_RETRO_AND_M2_HANDOFF_2026-12-23.md`](../../reports/W4_3_YEAR_RETRO_AND_M2_HANDOFF_2026-12-23.md)).

> **23-12-2026 Re-baseline (`PR #200`–`#216`):**
> - **Already landed (do NOT re-execute):** `SC-H5` (`Unit A3`) `lorenz_curve_58leaves()` + `corpus_lorenz` (`PR #183`, `#208`, `#209`); `D-6` policy sign-off (`PR #206`); all 26 MG `@DECIDE` rulings (`PR #211`: 18 `withheld` pack entries approved → `37 approved + 1 withheld`, 3 `CANONICAL_DB_EDITORIAL` drafts promoted to `MG-approved`, `D-2`–`D-4` *dvigu* rulings applied, `trilokaḥ` & `saptarṣayaḥ` added to `trainer_data.js` + `LABEL_TO_RESULT['dvigu']`); `v1.0.0` tagged & `[1.0.0]` changelog backfilled (`PR #207`); bughunt `L1–L3` & `L5` `top1000` provenance closed (`PR #212`, `#213`).
> - **Post-program sequencing (`PR #202`, `#203`):** Month 2 after Astra 6.3 is the **58-subtype Comparative Atlas** ([2026-12-19-atlas-month-2.md](2026-12-19-atlas-month-2.md), pilot 1 in `samasacakra/atlas_comparisons.json`), and **Month 3 is Drumam** ([2026-12-18-drumam-month-2.md](2026-12-18-drumam-month-2.md), gated on `58/58` atlas cards). Astra's Week-2 wheel plates (`26 -> 40+/58`) feed directly into the Month-2 atlas.

## 0. Mandate, Boundaries & Merge Rules

1. **Scope (remaining open items across all 4 pillars):**
   - **Pillar 1 (Research & Benchmarks):** Neural **DepNeCTI** nested-AST evaluation (`N=19` *Klammerdiagramm* ASTs), local HF / sentence-context **DharmaMitra** on `sc_h7_dcs_sandhi_bench.tsv` (`N=200`), optional Lorenz/Pareto chart SVG in `docs/chastotnosti/index.html` (`build_frequency.py` — `SC-H5` data/JSON already landed in `#209`), and wheel plate expansion (`26/58 -> 40+/58` exact-word plates feeding Month-2 Atlas).
   - **Pillar 2 (Remaining W1–W2 & Study Harnesses):** Close `W1.1` remaining uncovered `§§` (`@DECIDE-A`/`B`: `14` structural `"примера нет"` rows, `§10.2`/`§12.3` Leitan-anchored candidates if attested in `leitan/`, `67` vs `75` denominator reconciliation), build **Sitting A** (`N>=50` double-annotation + `SC-H8` `N=20` + `SC-H10` `N=15`) and **Sitting B** (`SC-H4` + `SC-H9`) offline scoring/pack harnesses, and draft **Issue #37** reference-methodological conspectus (`W2.1`).
   - **Pillar 3 (Drumam Linguistic Lexicons & `H9109` Residuals):** Verified offline POS, gender, and adverbial lexicons unlocking `W1.2` semantic hints (`ask_bv_role`, `ask_dvandva_or_ubhaya`, `ask_same_case`, `check_avyayi`) under confirmed `D-6` (`0` harmful across all reachable states), close `H9109` code residuals (`NUMERAL_BV_BODY_PARTS` widening for `ekaparṇā`/`triśṛṅga`/`daśarathaḥ`, un-hardcode `15-12-2026` stamp in `hint_coverage_dashboard.mjs`), and keep `trainer_data.js` synced (`W2.4`) after any new `W1.1`/Week-2 entries.
   - **Pillar 4 (W4 Consolidation & ACL Paper Draft):** Full repo truth pass (`W4.2`), full **LaTeX + BibTeX** ACL/EMNLP-style system+eval manuscript inside `SamasaChakram/papers/`, next milestone release cut (`v1.1.0` / post-program taxonomy freeze via `/cut-release`, since `v1.0.0` is already tagged), and `W4.3` retro + Month-2 Atlas handoff.
2. **Compute & Cross-Repo Reads:** Read-only access to sibling repos (`..\MWderivations`, `..\VisualDCS`, `..\kosha`, `..\SanskritGrammar`, `..\csl-apidev`, `..\csl-orig`) and local/API DepNeCTI & DharmaMitra inference is authorized. **Every external model or corpus result MUST be frozen as a committed snapshot / JSON sidecar** so all CI gates (`python scripts/run_all_checks.py`) remain 100% offline-deterministic.
3. **Locked Fences (do not violate):**
   - `SC-H2` unigram stem priors remain **`DEFER`** (never wire into `drumam/`).
   - Never use `top1000_typed.tsv` subtype labels for `SC-H5` (`W3.1/W3.2` invalidated).
   - Never invent compound splits (`ADR 0004` + `attested_splits.js` / `KNOWN_SPLITS` only).
   - Never hand-edit generated pages (`docs/index.html`, `docs/drumam/index.html`, `docs/drumam/samasa_trainer.html`, `docs/samasa-indexes.html`, `docs/chastotnosti/`, `reports/DRUMAM_HINT_COVERAGE_*.md`).
   - Always work from fresh worktrees off `origin/main` outside `GitHub/`; never touch the shared tree.
4. **Two-Lane PR & Merge Discipline:**
   - **Autonomous PRs** (Week 1 benchmarks & optional `chastotnosti/` Lorenz SVG, Week 2 offline lexicons / wheel plates / Sitting A–B harnesses / Issue `#37` draft, Week 4 `W4.2` truth pass & `papers/` LaTeX draft): `gh pr create` + `gh pr merge --auto --squash` once `python scripts/run_all_checks.py` is green.
   - **Human-Gated / Release PRs** (Week 3 `W1.1` `§10.2`/`§12.3` + `@DECIDE-A`/`B` & `W1.2` lexicon-hint wiring PRs, and Week 4 `v1.1.0` post-program release freeze): open **WITHOUT `--auto`** and add label **`awaiting-mg`** so MG reviews and merges explicitly.
   - Zero bookkeeping commits to `Uprava` `main` (Issue Registry Pilot contract, `Closes #N` in each PR body).

---

## 1. Four-Week Decomposition (Child GitHub Issues)

| Week | Child Issue | Remaining Mission Summary (Post-`#216`) | Merge Mode | Hard Stop / Acceptance Gate |
|---|---|---|---|---|
| **Week 1** | [#195](https://github.com/gasyoun/SamasaChakram/issues/195) | **`DONE` (`PR #220`, `#221`):** DharmaMitra sentence-context `SC-H7` (`N=200`, `97.0%` valid), `SC-H5` `#lorenz-58` SVG; neural **DepNeCTI** (`N=19` ASTs) recorded `BLOCKED` (missing local `torch`/weights) | Closed | `SC_H7_DHARMAMITRA_CONTEXT_2026-12-23.md`, `SC_H1_DEPNECTI_BLOCKED_2026-12-23.md`, `check_frequency.py` green |
| **Week 2** | [#196](https://github.com/gasyoun/SamasaChakram/issues/196) | **`PARTIAL — CLOSED` (`PR #218`, `#219`):** `H9109` residuals (`ZSN`/`ZSW`) and `43/58` wheel plates + `14` atlas anchors landed. **Carried forward:** Sitting A/B harnesses → `ROADMAP` `W5.1`; Issue `#37` conspectus draft → `ROADMAP` `M2.3` | Closed (2 items carried forward) | `clickthrough.test.mjs` (`0` harmful), `check_example_pack.py` green (`43/58`); Sitting A/B + `#37` tracked in `ROADMAP_2026_2027.md` |
| **Week 3** | [#197](https://github.com/gasyoun/SamasaChakram/issues/197) | **`DONE` (`PR #222`):** `W1.1` (`@DECIDE-A`/`B`, `51+16+8=75`), `W1.2` MW lexicon strict hints (`71.0%` cov, `0` harm across `3060` states; [ADR 0007](../adr/0007-semantic-hint-zero-harm-policy.md), [ADR 0008](../adr/0008-canonical-db-anchor-and-sublist.md)), `W2.4` trainer sync (`94` entries) | Closed | `clickthrough.test.mjs` (`0` harmful), `trainer.test.mjs`, `hint_coverage_dashboard.mjs --check`, `run_all_checks.py` green |
| **Week 4** | [#198](https://github.com/gasyoun/SamasaChakram/issues/198) | **`AWAITING-MG` (`#198` auto-closed by `PR #224`):** `W4.2` (`PR #223`), `papers/` (`PR #224`, `#230`), `21` CI gates (`PR #229`) **DONE**; `W4.1` `v1.1.0` freeze + `W4.3` retro & M2 handoff prepared in `awaiting-mg` PR | `v1.1.0` freeze **`awaiting-mg`** (**no `--auto`**) | All `7` generators byte-equal; `run_all_checks.py` (`21/21`) green; MG merges & tags `v1.1.0` |

---

## 2. Fail / Escalation Rules for Astra 6.3

- If a sibling dataset or model weight/API (`DepNeCTI` or local HF `DharmaMitra`) is missing/blocked on the machine after 2 concrete attempts, **stop that sub-experiment**, document the exact blocker (command, exit code, missing asset) in the PR/report, mark the sub-check `BLOCKED` (never fabricate metrics), and complete all remaining deliverables in the week's issue.
- If any Week-1 or Week-2 lexicon/hint raises `ALL_STATES_HINT_HARM_BASELINE > 0` in `clickthrough.test.mjs`, either tighten its lexical guard or fall back to `"неоднозначно"` / silence per [`DRUMAM_SEMANTIC_HINT_POLICY_17-12-2026.md`](../DRUMAM_SEMANTIC_HINT_POLICY_17-12-2026.md) — never relax the zero-harm baseline.

_Dr. Mārcis Gasūns_
