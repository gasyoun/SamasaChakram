# SamasaChakram — Astra 6.3 1-Month Execution Program

_Created: 17-12-2026 · Anchor: `origin/main` (`7b69991`) · Executor: **Astra 6.3** (`Codex Astra`) · Horizon: 1 month (`4` weekly issue slices) · Registry: [ISSUE_REGISTRY_PILOT.md](../ISSUE_REGISTRY_PILOT.md) (`H8832`, zero Uprava commits)_

## 0. Mandate, Boundaries & Merge Rules

1. **Scope (all 4 pillars):**
   - **Pillar 1 (Research & Benchmarks):** `SC-H5` (`Unit A3` validated 58-leaf gold Gini + `docs/chastotnosti/` Lorenz/Pareto), neural **DepNeCTI** nested-AST evaluation (`N=19` *Klammerdiagramm* ASTs), local HF / sentence-context **DharmaMitra** on `sc_h7_dcs_sandhi_bench.tsv` (`N=200`), and wheel plate expansion (`26/58 -> 40+/58`).
   - **Pillar 2 (W1–W2 Code & Study Harnesses):** Recommended defaults for `@DECIDE-A..J` (`W1.1`–`W1.3`), **Sitting A** (`N>=50` double-annotation + `SC-H8` `N=20` + `SC-H10` `N=15`) and **Sitting B** (`SC-H4` + `SC-H9`) offline scoring/pack harnesses, plus **Issue #37** reference-methodological conspectus (`W2.1`).
   - **Pillar 3 (Drumam Linguistic Lexicons & Trainer Sync):** Verified offline POS, gender, and adverbial lexicons unlocking `W1.2` semantic hints (`ask_bv_role`, `ask_dvandva_or_ubhaya`, `ask_same_case`, `check_avyayi`) at `0` harmful across all reachable states, plus `W2.4` trainer bank sync & `LABEL_TO_RESULT` *dvigu* coverage.
   - **Pillar 4 (W4 Consolidation & ACL Paper Draft):** Full repo truth pass (`W4.2`), full **LaTeX + BibTeX** ACL/EMNLP-style system+eval manuscript inside `SamasaChakram/papers/`, `W4.1` `v1.0` taxonomy freeze & release cut, and `W4.3` year retro.
2. **Compute & Cross-Repo Reads:** Read-only access to sibling repos (`..\MWderivations`, `..\VisualDCS`, `..\kosha`, `..\SanskritGrammar`, `..\csl-apidev`, `..\csl-orig`) and local/API DepNeCTI & DharmaMitra inference is authorized. **Every external model or corpus result MUST be frozen as a committed snapshot / JSON sidecar** so all CI gates (`python scripts/run_all_checks.py`) remain 100% offline-deterministic.
3. **Locked Fences (do not violate):**
   - `SC-H2` unigram stem priors remain **`DEFER`** (never wire into `drumam/`).
   - Never use `top1000_typed.tsv` subtype labels for `SC-H5` (`W3.1/W3.2` invalidated).
   - Never invent compound splits (`ADR 0004` + `attested_splits.js` / `KNOWN_SPLITS` only).
   - Never hand-edit generated pages (`docs/index.html`, `docs/drumam/index.html`, `docs/drumam/samasa_trainer.html`, `docs/samasa-indexes.html`, `docs/chastotnosti/`, `reports/DRUMAM_HINT_COVERAGE_15-12-2026.md`).
   - Always work from fresh worktrees off `origin/main` outside `GitHub/`; never touch the shared tree.
4. **Two-Lane PR & Merge Discipline:**
   - **Autonomous PRs** (Week 1 benchmarks, Week 2 lexicons / wheel plates / Sitting A–B harnesses / Issue `#37` draft, Week 4 `W4.2` truth pass & `papers/` LaTeX draft): `gh pr create` + `gh pr merge --auto --squash` once `python scripts/run_all_checks.py` is green.
   - **`@DECIDE`-Default & Release PRs** (Week 3 `@DECIDE-A..J` implementation PRs for `W1.1`–`W1.3` / `W1.2` / `W2.4`, and Week 4 `W4.1` `v1.0` freeze): open **WITHOUT `--auto`** and add label **`awaiting-mg`** so MG reviews and merges explicitly.
   - Zero bookkeeping commits to `Uprava` `main` (Issue Registry Pilot contract, `Closes #N` in each PR body).

---

## 1. Four-Week Decomposition (Child GitHub Issues)

| Week | Child Issue | Mission Summary | Merge Mode | Hard Stop / Acceptance Gate |
|---|---|---|---|---|
| **Week 1** | [#195](https://github.com/gasyoun/SamasaChakram/issues/195) | `SC-H5` 58-leaf gold Gini + `chastotnosti/` Lorenz/Pareto (`Unit A3`), neural DepNeCTI AST eval (`N=19`), local/sentence DharmaMitra `SC-H7` (`N=200`) with committed snapshots | Autonomous PR(s) (`--auto --squash`) | `run_all_checks.py` green; `check_frequency.py` + `--selftest` green; explicit `N=` denominators (`ADR 0002/0003`); snapshots offline-reproducible |
| **Week 2** | [#196](https://github.com/gasyoun/SamasaChakram/issues/196) | Offline POS/gender/adverbial lexicons for `W1.2`, wheel plates `26 -> 40+/58` (`ADR 0004` attested splits), Sitting A/B annotation & learner-trial harnesses, Issue `#37` conspectus draft | Autonomous PR(s) (`--auto --squash`) | `0` harmful across all reachable states (`clickthrough.test.mjs`); `check_example_pack.py` green (`precision == 1.0000`, `recall >= 40/58 = 0.6897`); deterministic harness selftests |
| **Week 3** | [#197](https://github.com/gasyoun/SamasaChakram/issues/197) | Implement `@DECIDE-A..J` recommended defaults (`W1.1` `§10.2`/`§12.3` + editorial drafts, `W1.2` `D-6` lexicon hints, `W1.3` `D-2`–`D-4` *dvigu* splits, `W2.4` `trainer_data.js` + `LABEL_TO_RESULT` *dvigu* sync) | **`awaiting-mg`** PR(s) (**no `--auto`**) | `clickthrough.test.mjs` (`0` harmful), `trainer.test.mjs` (incl. `dvigu` cross-check), `hint_coverage_dashboard.mjs --check`, `run_all_checks.py` green |
| **Week 4** | [#198](https://github.com/gasyoun/SamasaChakram/issues/198) | `W4.2` repo truth pass (`README`, `SAMASA_KNOWLEDGE_HUB`, `DATASHEET`), full LaTeX+BibTeX ACL/EMNLP manuscript in `papers/`, `W4.1` `v1.0` freeze + `W4.3` retro | `W4.2` + `papers/` `--auto`; `W4.1` `v1.0` **`awaiting-mg`** (**no `--auto`**) | Zero stale manual counts; `papers/` compiles cleanly (`xelatex`/`pdflatex` + `bibtex`, `0` undefined refs); all generated pages byte-equal; `run_all_checks.py` green |

---

## 2. Fail / Escalation Rules for Astra 6.3

- If a sibling dataset or model weight/API (`DepNeCTI` or local HF `DharmaMitra`) is missing/blocked on the machine after 2 concrete attempts, **stop that sub-experiment**, document the exact blocker (command, exit code, missing asset) in the PR/report, mark the sub-check `BLOCKED` (never fabricate metrics), and complete all remaining deliverables in the week's issue.
- If any Week-1 or Week-2 lexicon/hint raises `ALL_STATES_HINT_HARM_BASELINE > 0` in `clickthrough.test.mjs`, either tighten its lexical guard or fall back to `"неоднозначно"` / silence per [`DRUMAM_SEMANTIC_HINT_POLICY_17-12-2026.md`](../DRUMAM_SEMANTIC_HINT_POLICY_17-12-2026.md) — never relax the zero-harm baseline.

_Dr. Mārcis Gasūns_
