# SamasaChakram infrastructure defects: analysis and fix briefs

_Created: 25-12-2026 · Last updated: 25-12-2026 · Author: Claude Opus 5.6 (`claude-opus-5-6`)_

Measured on `origin/main` at `92ea122`; defects 1, 3, 4 and 6 were rechecked in the files at `a476e4f`. CI was green and all 21 local gates passed. The defects below are what those checks do not catch.

**Status, 25-12-2026:** defect 5 was fixed in [#249](https://github.com/gasyoun/SamasaChakram/pull/249). Defects 1, 2 and 4 were fixed in [#250](https://github.com/gasyoun/SamasaChakram/pull/250). Defect 3 is **verified enabled** (`gh api` 25-12-2026: `strict: true`, 6 required checks incl. CodeQL Python/JS, `scan`, and both changelog checks; `Hub Frequency Gate` excluded). Defect 6 was fixed in [Uprava PR #10056](https://github.com/gasyoun/Uprava/pull/10056) and [#254](https://github.com/gasyoun/SamasaChakram/pull/254), which installs the updated template here. The table and briefs below describe the state before the fixes.

## Defects, in fix order

| # | Defect | Evidence |
|---|---|---|
| 1 | Split table is contaminated and stale | 11 of 1031 `ATTESTED_SPLITS` entries carry commentary inside a member, e.g. `безродный` → `родный — «не имеющий рода»`. The same 11 are in `docs/drumam/index.html`. Re-running the generator changes the table, and no gate reports it. |
| 2 | Four generated files have no freshness check | Junk text added to `docs/index.html`, `docs/uroki/index.html`, `docs/paragrafy/index.html` and `samasacakra/samasacakra-wheel.html` passed the full suite. The control, `docs/samasa-indexes.html`, was caught by `test_indexes_page.py`. |
| 3 | Dependabot merges with CodeQL failing | #204: CodeQL failed 05:15:11Z, merged 05:18:45Z (21-12-2026). #90: merged 05:24:28Z, CodeQL failed 05:39:31Z (14-12-2026). The only required check is `Run Python tests`. |
| 4 | Pre-commit misses a Drumam source file | With a changed `drumam/src/w12_mw_lexicon.js` staged, `.githooks/pre-commit` returned 0 while `build_drumam.mjs --check` returned 1. |
| 5 | Local checks take about 2 minutes, against about 8 s in CI | `check_example_pack.py` starts one Python process per plate: 94.6 s for 70. In one process: 4.3 s, 70 of 70 SVGs identical. |
| 6 | Secret-scan action updates get undone | Dependabot #89 moved `actions/checkout` to v7.0.1; #92 put v4.2.2 back the same day from the Uprava template. The repo's gate is 1.12.0; the template is 1.13.0. |

## Fix briefs

Every fix needs a test that fails before the change and passes after it. Work in a claimed worktree off `origin/main`; the shared checkout changes branch under concurrent sessions.

### 1. Split table

- Fix `clean_part` in `scripts/build_attested_splits.py` before regenerating. Regenerating first adds a new bad entry, `aṅgiras— два семейства риши`.
- Strip the ` — …` commentary from the whole `comp` string before splitting on `+`. Some commentary contains a `+` (`прилагательное+существительное`).
- Then regenerate the table and rebuild with `node scripts/build_drumam.mjs`.
- The new check compares the table, not the manifest's input hashes. The manifest hashes `drumam.js`, so a hash check would fail on every edit to that file.
- Acceptance: no member contains `—`; the committed table equals a fresh build.

### 2. Generated files

- Add the checks to the existing pytest gate. A 22nd gate means updating the count in `AGENTS.md`, `README.md`, `samasacakra/DATASHEET.md` and `docs/ROADMAP_2026_2027.md`.
- `samasacakra/build_samasacakra.py` writes its files at module level. Give it a separate output folder for the test: gates run concurrently and must not write into the tree.
- CI uses `indic_transliteration` instead of `sanskrit_util`. With `sanskrit_util` blocked, `build_samasacakra.py` and `build_pilot.py` produced no difference from the committed files.
- Acceptance: junk text in each of the four files fails the suite.

### 3. Dependabot and required checks

- First group the `github/codeql-action/*` updates in `.github/dependabot.yml`. `init` and `analyze` arrive as separate PRs, and CodeQL rejects mixed versions.
- Only then make `Analyze (python)`, `Analyze (javascript-typescript)`, `scan` and both changelog checks required on `main`. In the reverse order, split CodeQL updates block each other.
- Never require the Hub Frequency Gate. It is path-filtered, so PRs that do not touch its path would wait forever.
- Rollback: restore the required list to `Run Python tests`.

### 4. Pre-commit

- Match everything under `drumam/src/`, and add `scripts/build_w12_mw_lexicon.py`.
- Remove the duplicate Drumam check at the end of the hook. It is only reached on commits that touch the frequency hub, its page or its data.

### 5. Slow gate

- Call the renderer in-process from `scripts/check_example_pack.py`.
- Acceptance: a changed committed SVG still fails; all 70 plates are still compared.

### 6. Secret scan

- Fix the pins in Uprava `tools/secret_gate/secret-scan.workflow.yml` and redeploy with its installer. A fix made only in this repo is overwritten by the next deploy.

## Lower priority

- ~~29 of the 70 plate HTML files in `klammerdiagramm/` differ from a fresh render by one blank line. `check_example_pack.py` compares only the SVGs.~~ — **fixed 25-12-2026:** all 70 plates regenerated through the builder (29 changed by the missing blank line), and `check_example_pack.py` now compares both the SVG and the HTML render (70 + 70 pairs; negative control in `test_check_example_pack.py`). See [TECH_DEBT_SWEEP_2026-12-25.md](TECH_DEBT_SWEEP_2026-12-25.md) §2.1.
- `.pre-commit-config.yaml` never runs: `core.hooksPath` is `.githooks`, and CI does not call it. — **accepted 25-12-2026:** org-wide baseline deployed by Uprava `cologne_batch_deploy.py` / `cologne_repo_hygiene.py` (deleting it is undone by the next deploy); the enforced surface is `.githooks/pre-commit` + `.githooks/pre-push` and `scripts/run_all_checks.py`.
- 40 remote branches besides `main` remain. Ten have no commits missing from `main`; the other 30 need review before any deletion. — **re-measured 25-12-2026:** the 10 merged branches were already gone on origin; origin had 18 heads (main + 1 open-PR branch `feat/acl-uplift-power-cluster-fertility` (#260) + 17 unmerged branches: 5 pre-consolidation with no common ancestor, 7 recent single-commit, 5 older Nov). No bulk delete (contributor work / archive verdict belongs to MG); residual GTD `@DO` row minted. Note: the local clone's `remote.origin.fetch` is single-branch, so `git branch -r` shows stale refs.
- ~~The open code-scanning alerts need triage.~~ — **done 25-12-2026:** 8 open → 0 open, per-alert justification recorded on the alert; see [TECH_DEBT_SWEEP_2026-12-25.md](TECH_DEBT_SWEEP_2026-12-25.md) §2.2.

## Suggested delivery

1. One PR for defects 1, 2 and 4.
2. One PR for defect 5.
3. One PR for defect 3, followed by the branch protection change.
4. A separate Uprava PR for defect 6.

_Dr. Mārcis Gasūns_
