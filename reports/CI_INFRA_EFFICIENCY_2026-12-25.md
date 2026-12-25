# CI and infrastructure efficiency audit

_Created: 25-12-2026 · Measured on `origin/main` (`63ffa1e`) and last 100 GitHub Actions runs_

Companion to [INFRA_DEFECTS_ANALYSIS_2026-12-25.md](INFRA_DEFECTS_ANALYSIS_2026-12-25.md) (which tracked `#249`, `#250`, `#254`, and the 6 required checks on `main`). This report focuses on **compute waste** and **remaining structural CI gaps**.

## Measured baseline (last 100 workflow runs)

On Linux CI (`run 51795400144`), all 22 gates in `scripts/run_all_checks.py` finish in **4.6 s**, `secret-scan` spends **~1 s** scanning, and `changelog-lint` runs two sub-second stdlib scripts. Nearly all of the **~5,142 s (~86 min)** wall time across the last 100 runs went to VM spin-up, duplicate triggers, uncached installs, and legacy Pages rebuilds:

| Workflow | Event(s) | Runs | Total wall time | Avg |
| --- | --- | ---: | ---: | ---: |
| `CodeQL` | `pull_request` + `push` | 16 | 1,492 s | 89–98 s |
| `secret-scan` | `push` + `pull_request` | 25 | 815 s | 27–43 s |
| `Changelog lint` | `pull_request` + `push` | 16 | 732 s | 44–49 s |
| `Python tests` | `pull_request` + `push` | 16 | 723 s | 42–50 s |
| `pages-build-deployment` | `dynamic` (legacy) | 7 | 660 s | 94 s |
| `test-manifest (H8766)` | `push` + `pull_request` | 8 | 595 s | 69–84 s |
| `Dependabot Updates` / `auto-merge` / `Hub Frequency` | misc | 12 | 125 s | — |

## Branch protection constraint (`main`)

Verified via `gh api repos/gasyoun/SamasaChakram/branches/main/protection` (`strict: true`):

- `Run Python tests`
- `Analyze (python)`
- `Analyze (javascript-typescript)`
- `scan`
- `Changelog — no duplicated entries`
- `Changelog — released headings are append-only`

Any workflow rename, job merge, or `paths-ignore` touching one of those six contexts must be coordinated with branch protection or PRs will stall waiting for the missing check.

## Fixed in this PR (repo-owned workflows)

| File | Change | Why |
| --- | --- | --- |
| `.github/workflows/pytest.yml` | Added `concurrency` (`cancel-in-progress` on non-`main`) and `cache: pip` keyed on `requirements-test.txt` | Stops superseded PR pushes from running to completion; avoids re-downloading the 715-line / 62 KB hash-pinned lockfile (install took 7 s vs 5 s for all 22 gates) |
| `.github/workflows/hub-frequency-gate.yml` | Added `concurrency` and removed `pip install -r requirements-test.txt` | `build_frequency.py` and `check_frequency.py` are stdlib-only (`build_pilot.py` imports `python-docx` lazily, H8752) |
| `.github/workflows/codeql.yml` | Added `concurrency` (`cancel-in-progress` on `pull_request` only) + comment documenting why `paths-ignore` is omitted | Cancels superseded PR scans without risking `main`/schedule runs or stalling docs-only PRs on required checks |
| `.github/workflows/test-manifest.yml` | Scoped `push` to `branches: [main]`, added `pull_request` branch filter, `workflow_dispatch`, `concurrency`, and pinned `actions/checkout` by full SHA | Eliminates duplicate `push` + `pull_request` runs on every PR push and matches repo SHA-pinning policy |

## Already fixed on `origin/main`

- `#249` — `scripts/check_example_pack.py` renders in-process instead of spawning 70 Python subprocesses (was 79.6 s locally on Windows; 0.4 s on Linux CI).
- `#250` — `.githooks/pre-commit` now matches `drumam/src/.*` and `scripts/build_w12_mw_lexicon.py`, and drops the duplicate trailing `build_drumam.mjs --check`.
- `#254` — `secret-scan.yml` action pins updated from the `Uprava` template (gate 1.13.0).

## Intentionally not changed here (upstream / settings follow-ups)

1. **`tools/test_manifest_gate.py` blind spot (H8766)** — shared single-file cross-repo gate. Its `DISCOVERY_GLOBS` (`tests/**/test_*.py`, `tools/test_*.py`, `test_*.py`) miss this repo's real test locations, so `.test-manifest.json` registers only **1 of 39** test modules (`tools/test_manifest_gate.py` itself, `"unreviewed"`), ignoring **19** in `samasacakra/top1000/tests/`, **14** in `scripts/`, and **5** in `drumam/tests/`. Fix upstream in the H8766 canonical template (or allow per-repo discovery globs), then re-bootstrap `.test-manifest.json`.
2. **`changelog-lint.yml` two-VM overhead** — managed by `Uprava/tools/cologne_batch_deploy.py` (`github-spine/changelog_guard/`). Merging both jobs into one `fetch-depth: 0` checkout cuts VM boots in half (~350 s saved per 16 runs), but **both** current job names are required status checks on `main`, so branch protection must be updated in lockstep.
3. **`secret-scan.yml` duplicate `push` + `pull_request` runs & uncached gitleaks** — managed by `Uprava/tools/secret_gate/install_secret_gate.py`. It intentionally keeps `cancel-in-progress: false` to prevent range gaps. Scoping `push` to `main` (if direct non-PR branch pushes are not part of the threat model) and caching the pinned `gitleaks` binary must be done in the `Uprava` template.
4. **GitHub Pages legacy → Actions workflow** — Pages is currently `build_type: legacy` (`main`, `/docs`), so every merge to `main` (even workflow-only PRs like `#254`) triggers a ~94 s `pages-build-deployment`. Switching to an Actions Pages workflow with `paths: ['docs/**']` requires flipping the repo Pages setting (`build_type: workflow`).
5. **`codeql.yml` `paths-ignore`** — largest single compute consumer (1,492 s across 16 runs), but blocked by required checks `Analyze (python)` and `Analyze (javascript-typescript)`. Enabling path skipping requires either removing them from strict required checks or adding a lightweight pass-through job.
6. **`requirements-test.txt` weight** — pulls `pydantic`, `pydantic_core`, `typer`, `rich`, `fonttools`, `brotli`, and `lxml` largely as transitive dependencies of `indic-transliteration` (fallback when `sanskrit-util` is absent) and `python-docx`. Splitting CI test deps from optional/doc deps is a possible follow-up once `pip` caching is measured.
7. **`dependabot-auto-merge.yml` skipped noise** — runs on every `pull_request` (8 of 9 recent runs skipped) because GitHub Actions has no workflow-level `if:`; minimal compute impact, cosmetic only.

_Dr. Mārcis Gasūns_
