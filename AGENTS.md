# AGENTS.md — SamasaChakram

_Created: 13-09-2026 · Last updated: 07-12-2026_

## Tool manifest

- Purpose: Sanskrit poetics / reading aids — `klammerdiagramm/`,
  `leitan/`, `samasacakra/`, worked examples and comparison notes.
- Harnesses: Claude Code / Codex / OpenCode / Grok (this AGENTS.md) — org
  default all four.
- CI: [pytest.yml](https://github.com/gasyoun/SamasaChakram/blob/main/.github/workflows/pytest.yml)
  ("Run Python tests" — runs `scripts/run_all_checks.py`, the same 14 gates as
  local `just check`), [codeql.yml](https://github.com/gasyoun/SamasaChakram/blob/main/.github/workflows/codeql.yml),
  [secret-scan.yml](https://github.com/gasyoun/SamasaChakram/blob/main/.github/workflows/secret-scan.yml),
  [changelog-lint.yml](https://github.com/gasyoun/SamasaChakram/blob/main/.github/workflows/changelog-lint.yml),
  [hub-frequency-gate.yml](https://github.com/gasyoun/SamasaChakram/blob/main/.github/workflows/hub-frequency-gate.yml),
  [scorecard-weekly.yml](https://github.com/gasyoun/SamasaChakram/blob/main/.github/workflows/scorecard-weekly.yml),
  [dependabot-auto-merge.yml](https://github.com/gasyoun/SamasaChakram/blob/main/.github/workflows/dependabot-auto-merge.yml)
  (auto-merge of Dependabot PRs only).
- Repo-level MCP: none carried (no `.mcp.json`).
- Landing route: PR + auto-merge (gasyoun-owned, H4086 allowlist v2).
- Census: tracked by [module-spread census v2](https://github.com/gasyoun/Uprava/blob/main/data/module_spread_census_v2.json)
  (`mcp_config` marker, H4525).

## Generated files & local verification

- `drumam/src/*` → `node scripts/build_drumam.mjs` → `docs/drumam/index.html` (do not hand-edit `docs/drumam/index.html`).
- `drumam/src/samasa_trainer.template.html` + `drumam/src/trainer_data.js` → `node scripts/build_trainer.mjs` → `docs/drumam/samasa_trainer.html` (do not hand-edit `docs/drumam/samasa_trainer.html`).
- `samasacakra/build_samasa_indexes.py` → `docs/samasa-indexes.html` (do not hand-edit `docs/samasa-indexes.html`).
- `..\MWderivations` → `just mw-cache` → `.cache/mwderivations.sqlite` (gitignored) → `just mine-candidates`.
- Run all CI verification gates locally with `just check`.

## Memory store

This repo keeps a committed memory store at [`.claude/projects/SamasaChakram/memory/`](https://github.com/gasyoun/SamasaChakram/tree/main/.claude/projects/SamasaChakram/memory) per the org Memory-routing rule ([`/danger-memory`](https://github.com/gasyoun/claude-config/blob/main/commands/danger-memory.md)) — write dangerous/durable facts there and index each in its `MEMORY.md` (H4547).

## Task intake — issues (pilot since 07-12-2026)

- A task for this repository may be a GitHub Issue instead of a Uprava handoff: label `task` + `queued`, body from [the task template](https://github.com/gasyoun/SamasaChakram/blob/main/.github/ISSUE_TEMPLATE/task.md).
- Claim = assignee + label `claimed`; done = a pull request whose body says `Closes #N`. No bookkeeping commit reaches Uprava `main` (H8832).
- Contract, what the handoff registry keeps that issues do not, and the exit criteria: [docs/ISSUE_REGISTRY_PILOT.md](https://github.com/gasyoun/SamasaChakram/blob/main/docs/ISSUE_REGISTRY_PILOT.md).

_Dr. Mārcis Gasūns_
