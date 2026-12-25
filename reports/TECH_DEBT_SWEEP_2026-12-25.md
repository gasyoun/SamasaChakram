# Tech-debt sweep — SamasaChakram, 25-12-2026

_Created: 25-12-2026 · Last updated: 25-12-2026_

Sweep over the residue left open after the M3 wave and the 25-12 infra-fix PRs
(`#249`–`#254`, `#263`), measured on `origin/main` `2c4a5c1`.

## 1. Already closed on `origin/main` (verified in code, not re-fixed)

| Source | Item | Evidence on `2c4a5c1` |
|---|---|---|
| `BUGHUNT-FINDINGS-SamasaChakram-28.11.2026.md` | M1 Cyrillic heading slugs collapse to `id="sec-"` | `samasacakra/build_pilot.py` L201 `_CYR_MAP` + L210 `_slugify_heading()` transliterates + guarantee of unique `seen_ids` |
| | M2 `_measure` raw `KeyError` on unmapped glyph | `klammerdiagramm/build_klammerdiagramm.py` L136-141 raises `ValueError` naming the glyph, codepoint and token |
| | M3 `II_START == len(tokens)` raw `IndexError` | `build_klammerdiagramm.py` L384-388 validates `II_START` is an int in `0..n-1` (or falsy) with a clear `ValueError` |
| | M4 chunk re-run overwrites predictions silently | `samasacakra/top1000/chunked.py` L82-86 refuses duplicate ranks (`duplicate ranks in predictions.jsonl`) |
| | L1 `chunked.py prepare/validate` raw `TypeError` | `chunked.py` L132 `REQUIRED_FLAGS` guard + `main(argv)` L135 |
| | L3 kevala `§` anchor without `.`→`-` normalisation | normalised on main (21-12 tech-debt close, `.ai_state.md`) |
| | L4 `route()` dies on malformed hash | `samasacakra/build_samasacakra.py` L1221 `try { h = decodeURIComponent(h); } catch (_) {}` |
| | L6 answer validation mismatch (`next` ids vs labels) | `samasacakra/top1000/semantics.py` L31-32 accepts `by_next` and `by_label` |
| `reports/M3_3_RELEASE_READINESS_2026-12-25.md` §6 | `sūryacandrou` tail + `mine_m3_core8.py` note + `deva()` X placeholder | closed `PR #262` (`63ffa1e`) |
| `reports/INFRA_DEFECTS_ANALYSIS_2026-12-25.md` | Defects 1–6 | closed `#249`, `#250`, `#254`, `#251`, Uprava `#10056`, `#263` |

## 2. Fixed in this sweep

### 2.1 Plate HTML drift + HTML parity gate

- **Finding (confirmed):** 29 of the 70 committed `klammerdiagramm/*-example.html`
  plates lacked the single blank line the builder emits between `</svg>` and
  `</main>` (`+1` byte/newline in the fresh render); `scripts/check_example_pack.py`
  `check_parity()` compared only the SVG renders.
- **Fix:** all 70 plates re-rendered in-process through the committed
  `klammerdiagramm/build_klammerdiagramm.py` — `29` rewritten (+1 blank line),
  `41` byte-identical; `scripts/check_example_pack.py` `check_parity()` now
  compares **both** the committed SVG and the committed HTML for every manifest
  example carrying an `html` render (`70` SVG pairs + `70` HTML pairs), failing
  with `HTML drift — regen differs from committed <path>` on any mismatch;
  `scripts/test_check_example_pack.py` copies the HTML render in `_one_plate`,
  adds the negative control `test_changed_committed_html_is_reported`, and
  supplies both renders in `test_every_expected_plate_is_compared`.
- **Evidence:**
  - before regen: `python scripts/check_example_pack.py` → exit `1`, `29 × FAIL … HTML drift`;
  - after regen: `RESULT: PASS — 0 hard failures, 0 recorded finding(s)`;
  - `python -m pytest scripts/test_check_example_pack.py -q` → `7 passed`;
  - `python scripts/run_all_checks.py` → `all 22 gates green` (Gate 1: `149 passed`).

### 2.2 Code-scanning alerts triage (8 open → 0 open)

All 8 open alerts dismissed through the code-scanning API with a per-alert
justification (comment on the alert itself):

| # | Rule | Tool | Location | Verdict | Why |
|---:|---|---|---|---|---|
| 14 | `py/clear-text-logging-sensitive-data` | CodeQL | `.githooks/secret_gate.py:65` | `false positive` | Logs the ignore-file **path** (`SECRET_GATE_IGNORE` env var) + `OSError` text when the config cannot be read — never a secret value. Managed block left untouched so secret-gate deploys stay byte-identical. |
| 40 | `js/incomplete-multi-character-sanitization` | CodeQL | `drumam/archive/samasa_decision_tree.html:1743` | `won't fix` | Historical archive snapshot from PR #39, outside `docs/`, not served by Pages; live trainer uses `escHtml()` (PR #229). |
| 16 | `TokenPermissionsID` | Scorecard | `.github/workflows/hub-frequency-gate.yml:1` | `won't fix` | Already fixed on main after the scan (`9d36fe9`): top-level `permissions: contents: read` present (PR #229 / audit #16). Stale alert on the pre-fix commit. |
| 15 | `TokenPermissionsID` | Scorecard | `.github/workflows/dependabot-auto-merge.yml:23` | `won't fix` | Intentional: top level `contents: read`; job-level `contents`+`pull-requests` write is needed by `gh pr merge` (audit #15 kept intentionally). |
| 2 | `TokenPermissionsID` | Scorecard | `.github/workflows/scorecard-weekly.yml:23` | `won't fix` | Required by the reusable scorecard workflow: top level `read-all`; job-level `security-events: write` + `id-token: write` is the scorecard-action restriction. |
| 9 | `CIIBestPracticesID` | Scorecard | — | `won't fix` | Informational OSSF check: an OpenSSF Best Practices badge is an external registration at bestpractices.dev, not a repo code change. |
| 8 | `CodeReviewID` | Scorecard | — | `won't fix` | Single-maintainer repo with 0-approval branch protection (PRs merge via required checks); Code Review score stays 0 by design. |
| 7 | `FuzzingID` | Scorecard | — | `won't fix` | Static HTML/SVG generators + stdlib Python data scripts; no fuzz target warranted. |

Verified after triage: `gh api repos/gasyoun/SamasaChakram/code-scanning/alerts?state=open` → `0`.

### 2.3 `.test-manifest.json` missing the ACL diagnostics test (red gate on main after `#260`/`#266`)

- **Finding:** after `#260` (`ad8a80c`) merged and `#266` (`a2145a3`) rolled out the
  test-manifest gate, `python tools/test_manifest_gate.py --check` failed on
  `main`: `UNREGISTERED test module not in .test-manifest.json:
  scripts/test_eval_acl_diagnostics.py — run --bootstrap and review the new row`.
- **Fix:** `python tools/test_manifest_gate.py --bootstrap` adds the reviewed
  module `scripts/test_eval_acl_diagnostics.py` (`unreviewed`, 40 rows total;
  it is the unit/parity test file for `scripts/eval_acl_diagnostics.py`) and
  refreshes `generated_utc`.
- **Evidence:** `python tools/test_manifest_gate.py --check` → `OK  40 test module(s), all registered`;
  CI `test-manifest gate` → pass.

## 3. Accepted / documented (no repo change)

- **`.pre-commit-config.yaml` never runs** (`core.hooksPath = .githooks`):
  accepted as org-wide baseline. Uprava `tools/cologne_batch_deploy.py` /
  `tools/cologne_repo_hygiene.py` deploy and upgrade this file across repos;
  deleting it would be undone by the next org deploy. The enforced hook surface
  here is `.githooks/pre-commit` + `.githooks/pre-push` (Drumam freshness gate,
  origin/main freshness, repo block), and CI runs `scripts/run_all_checks.py`.
- **Remote branches:** origin had **18 heads** at sweep end (`git ls-remote --heads`):
  `main`, 1 open-PR branch (`feat/acl-uplift-power-cluster-fertility`, PR #260),
  and 17 unmerged branches. Breakdown of the 17: 5 pre-consolidation branches
  with **no common ancestor** with `main` (`design/drumam-wheel`, `h8424-drain`,
  `h8424-plate-75379`, `klammer-gallery-render-11020`, `klammer-ladder-design-20120`),
  7 one/two-commit recent branches whose content is absent from or superseded on
  main (`chore/agent-text-ablation`, 4 `dot/*` branches, `feat/sc-h5-gold-gini`,
  `paper-priv-sweep/delete-2026-12-24`), and 5 older Nov branches
  (`h8606-frequency-checked-1126`, `h8607-base-productivity`,
  `h8620-editor-decisions-1126`, `salvage/SamasaChakram-h8620-pr51-66674`, plus
  the pre-consolidation group already counted). No bulk deletion: several branch
  contents are contributor work (Anatoly Artemenko) or pre-consolidation
  history, so the verdict belongs to MG — residual GTD `@DO` row minted.
  The 10 merged remote branches listed by `git branch -r --merged` were already
  gone on origin (stale local remote-tracking refs).
- **Local clone footgun (not changed):** `remote.origin.fetch` in this clone is
  single-branch (`+refs/heads/main:refs/remotes/origin/main`), so `git fetch`
  never refreshes or prunes the other `origin/*` remote-tracking refs. Use
  `git fetch origin '+refs/heads/*:refs/remotes/origin/*' --prune` before
  relying on `git branch -r`.

## 4. Acceptance

- `python scripts/run_all_checks.py` → **all 22 gates green** (Gate 1 `149 passed`).
- `python scripts/check_example_pack.py` → `RESULT: PASS — 0 hard failures`.
- `python tools/test_manifest_gate.py --check` → `OK  40 test module(s), all registered`.
- `gh api repos/gasyoun/SamasaChakram/code-scanning/alerts?state=open` → `0`.
- Committed plates: `git diff --stat` = 29 HTML plates (+1 line each),
  `scripts/check_example_pack.py`, `scripts/test_check_example_pack.py`, this
  report, `changelog_queue/`, `.ai_state.md`, `reports/INFRA_DEFECTS_ANALYSIS_2026-12-25.md`.

_Dr. Mārcis Gasūns_
