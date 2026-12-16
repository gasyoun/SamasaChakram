# SamasaChakram — Next Implementation Plan (Post-16-12-2026 Wave)

_Created: 16-12-2026 · Anchor: `main` (`4b6e310`) · Roadmap: [`docs/ROADMAP_2026_2027.md`](../ROADMAP_2026_2027.md) · Research Agenda: [`docs/SAMASACHAKRAM_RESEARCH_AGENDA.md`](../SAMASACHAKRAM_RESEARCH_AGENDA.md)_
_Revised: 16-12-2026 (critique pass): A5 switched to consuming the registered DCS↔CDSL crosswalk (no re-derived join); A1 baseline made CI-deterministic; A4 acceptance bound to the `25+` goal; A2/A3/A6 source & fence pinning._

## 0. Verified Baseline & Locked Fences

- **Current State (`main` @ `4b6e310`):**
  - `15` CI/local gates green via `python scripts/run_all_checks.py` (`AGENTS.md` gate-count assert enforced).
  - `CANONICAL_DB`: `204` entries (`201/201` click-through, `0` harmful hints across `3,060` reachable states — hint-parity gate; see [`changelog_queue/2026-12-16-080856-w1-rescue-examples.md`](../../changelog_queue/2026-12-16-080856-w1-rescue-examples.md) and `.ai_state.md` 16-12 entry; the hint dashboard's walk-steps column sums to `1,354`, not `3,060`) + `3` `CANONICAL_DB_EDITORIAL` drafts; `59/67` Leitan `§§` covered ([`LEITAN_COVERAGE_AUDIT_15-12-2026.md`](../../reports/LEITAN_COVERAGE_AUDIT_15-12-2026.md)).
  - Completed ACL uplifts & evaluations: `samasacakra/DATASHEET.md` (PR #158), `SC-H6` cross-family agreement (PR #167), `SC-H2` multi-source prior ablation (`DEFER`, PR #168 & #170), `W3.1/W3.2` offline `top1000` × Drumam audit (PR #171), `W3.3` Scharf cleared gold (`32` rows, PR #164), and `SC-H1` + DepNeCTI bracket-span evaluation (PR #174).
- **Locked / Refuted Fences (do not re-litigate without new ruling):**
  - `SC-H2` type-order priors remain **`DEFER`** (fail OOD `79.17%` and canonical simulation `2 < 4`; do not wire into `drumam/`).
  - `samasacakra/top1000/data/top1000_typed.tsv` remains frozen under its legacy schema gate (`0/1000` zero-shot deterministic coverage).
  - `uddama-plate-historical` remains `withheld` per MG vote D5 (`uddama-leitan` is the approved constituency).
  - Never hand-edit generated pages (`docs/index.html`, `docs/drumam/index.html`, `docs/drumam/samasa_trainer.html`, `docs/samasa-indexes.html`, `docs/chastotnosti/`, `reports/DRUMAM_HINT_COVERAGE_15-12-2026.md`).

---

## Track A — Agent-Executable Units (Unblocked, Ordered by Dependency & Leverage)

### Unit A1 — CI & Eval Hygiene (`SC-H1` / `SC-H7` / `SC-H13` Parity)
- **Goal:** Ensure every committed evaluation script has regression tests wired into the single-source CI runner and a persisted baseline report.
- **Files:**
  - Modify: [`scripts/run_all_checks.py`](../../scripts/run_all_checks.py) (add `scripts/test_eval_samasachakram.py` and new eval tests to Gate 1 pytest list; note: adding to the existing Gate 1 pytest argv keeps `len(GATES) == 15`, or if a new gate row is added, update `AGENTS.md` `"same N gates"` in the same commit).
  - Create: `scripts/test_eval_iistart_reordering.py` + `reports/SC_H13_IISTART_REORDERING_2026-12-16.md` (from [`scripts/eval_iistart_reordering.py`](../../scripts/eval_iistart_reordering.py)).
  - Extend: [`scripts/eval_sandhi_split.py`](../../scripts/eval_sandhi_split.py) / [`scripts/test_eval_sandhi_split.py`](../../scripts/test_eval_sandhi_split.py) with a deterministic **offline** non-oracle baseline from a committed synthetic fixture (naive-uniform controller) so `SC-H7` tests more than the `1.0000` gold-oracle sanity check; a `dcs-conllu`-sampled baseline is a separate local-only report and must NOT gate in CI — Gate 1 must contain no local-path conditionals (GitHub Actions has no local DCS; a conditional baseline is a flaky red).
- **Acceptance:** `python scripts/run_all_checks.py` passes (`100%` gates green), `pytest` covers `eval_samasachakram.py`, `eval_sandhi_split.py`, and `eval_iistart_reordering.py`; no gate reads a sibling-repo or local-data path without a committed offline fallback.

### Unit A2 — `W3.2` Trainer Circular-Contamination Cleanup
- **Goal:** Remove the circular `top1000_typed` import flagged in [`W3_1_2_TOP1000_DRUMAM_AUDIT_2026-12-16.md`](../../reports/W3_1_2_TOP1000_DRUMAM_AUDIT_2026-12-16.md).
- **Files:**
  - Modify: [`drumam/src/trainer_data.js`](../../drumam/src/trainer_data.js) (`atharvāṅgirasaḥ`, `#L78-L82`, currently citing `top1000_typed` as `ṣaṣṭhī-tatpuruṣa` despite being a *dvandva* — relabel as *dvandva* and move the card out of the `tp` group; the card's source is MWderivations + `top1000`, **not** Leitan — do not claim a Leitan anchor unless Leitan actually illustrates this word; pin the § anchor to Leitan's dvandva section as pedagogical context and keep the real source note).
  - Rebuild: `node scripts/build_drumam.mjs` → `docs/drumam/samasa_trainer.html`.
- **Acceptance:** `node scripts/build_drumam.mjs --check`, `node drumam/tests/trainer.test.mjs`, and `python scripts/run_all_checks.py` pass; `grep -c top1000_typed drumam/src/trainer_data.js` returns `0` (no card cites the classifier table as its source).

### Unit A3 — `SC-H5` Corpus Gini & Pareto Visualization
- **Goal:** Map attested/corpus compound counts across all `58` taxonomy leaves (replacing the `10`-entry `pilot_data.json` placeholder in `evaluate_corpus_gini()`) and publish a Lorenz/Pareto visualization in `docs/chastotnosti/`.
- **Depends on:** A5's linkset/key infrastructure — execute **after** A5 (both units consume the same corpus counts; the Track-A numbering below is by leverage, not execution order). Corpus-mapped distribution = compound-occurrence counts over the DCS 2026 full corpus database (kosha manifest); the per-lemma sidecar `kosha-lemma-frequency` counts lemmas, not compounds, and is not sufficient. The report carries explicit `N=` per distribution and keeps classifier-derived (`top1000`) vs corpus-attested counts separated per ADR 0002/0003.
- **Files:**
  - Modify: [`scripts/eval_samasachakram.py`](../../scripts/eval_samasachakram.py) (`evaluate_corpus_gini` reading explicit corpus-mapped distribution with clear separation from `top1000` classifier-derived counts per ADR 0002/0003).
  - Modify: `samasacakra/build_frequency.py` → regenerate `docs/chastotnosti/index.html` + update `samasacakra/check_frequency.py` canary expectations if page bytes change intentionally.
  - Create: `reports/SC_H5_CORPUS_GINI_PARETO_YYYY-MM-DD.md` (with `verify_uplift.py` check: explicit `N=` denominators + unvalidated-classifier caveats).
- **Acceptance:** `python samasacakra/check_frequency.py`, `python samasacakra/check_frequency.py --selftest`, `python scripts/run_all_checks.py` green.

### Unit A4 — `SC-H3` Wheel Coverage Funnel Viz & High-Yield Leaf Diagrams (`W2.3`)
- **Goal:** Surface the `58 -> 17` exact-word coverage funnel on `docs/samasa-indexes.html` and prioritize closing the `41`-leaf diagram gap (`W2.3`: `17 -> 25+` plates) starting with the highest-frequency uncovered leaves from `pilot_data.json` / `top1000`.
- **Files:**
  - Modify: `samasacakra/build_samasa_indexes.py` → regenerate `docs/samasa-indexes.html`.
  - Add `/klammerdiagramm` trios (`klammerdiagramm/*.json`, `.svg`, `.html`, `.png`) + register in `teaching-pack/example_pack_manifest.json` and `samasacakra/samasacakra-taxonomy.json`; split grounds per [ADR 0004](../adr/0004-compound-forms-and-attestations.md) (compound forms & attestations) + `drumam/src/attested_splits.js` — no invented splits.
- **Acceptance:** `python scripts/check_example_pack.py`, `python samasacakra/check_quiz.py`, `python scripts/run_all_checks.py` green; `evaluate_wheel_coverage()` recall ≥ `25/58` = `0.4310` (≥`25` leaves plated — binds the stated `17 → 25+` goal, not merely `> 0.2931`) with `precision == 1.0000` (`0` family-illustration proxy links).

### Unit A5 — `SC-H12` Lexicon-to-Corpus Density Crosswalk (Read-Only, Reuse-First)
- **Goal:** Test whether `> 65%` of `top1000` DCS compounds are compositional (absent as standalone headwords in Cologne MW/PWG), stratified by compound length. **Reuse-first:** consume the registered [DCS↔CDSL crosswalk](https://github.com/sanskrit-lexicon/csl-apidev/blob/main/simple-search/dcs_xref/dcs_cdsl_xref.tsv) (`dcs_cdsl_xref.tsv`, `12,946` rows, `81.4%` linked — [REUSE_INDEX](https://github.com/gasyoun/Uprava/blob/main/REUSE_INDEX.md) bars re-deriving DCS↔CDSL joins) + `sanskrit-util` `norm`/`form_key` for SLP1 key normalization; do NOT build a fresh headword join. The `> 65%` threshold is a registered hypothesis (baseline = linkset coverage), not an acceptance goal.
- **Constraints:** Strictly read-only (no `csl-orig`/kosha mutation): mirror the linkset + headword exports into a gitignored cache, record source URL/commit, row count, `% linked` and sha256 in the report; graceful skip when the linkset or sibling exports are absent in CI (live run is local, same as before).
- **Files:**
  - Create: `scripts/eval_lexicon_density.py`, `scripts/test_eval_lexicon_density.py`, `reports/SC_H12_LEXICON_DENSITY_YYYY-MM-DD.md`.
- **Acceptance:** Unit tests pass offline on synthetic fixtures; live run persists the stratified headword-match table with `N=` denominators and full linkset provenance.

### Unit A6 — `W1.1` / `W1.2` / `W1.3` Drumam Audit & Policy Prep
- **Goal:** Prepare MG-ready diffs/specs for the remaining `W1` wave items without crossing linguistic `@DECIDE` lines:
  1. **`W1.1`:** Audit the `16` uncovered `§§` in `reports/LEITAN_COVERAGE_AUDIT_15-12-2026.md` (`§5.1–§5.3`, `§6.1–§6.2`, `§10–§14`) into (a) structural meta-headings with no standalone compound vs. (b) compound-bearing `§§` ready for `CANONICAL_DB` additions, plus prepare an MG review-sheet for the `3` `CANONICAL_DB_EDITORIAL` drafts (`karmaśūraḥ`, `satyadhṛtiḥ`, `yajñadīkṣitaḥ`) from the audit's `Editorial Drafts` section — accept-into-`CANONICAL_DB`/reject verdicts are MG's `@DECIDE` calls under D-5 (Leitan-only main DB); the agent prepares evidence, never self-adjudicates.
  2. **`W1.2`:** Draft the written per-node semantic hint policy (`ask_bv_role`, `ask_dvandva_or_ubhaya`, `ask_same_case`, `check_avyayi`) grounded in `reports/DRUMAM_SEMANTIC_SIGNALS_15-12-2026.md` under Roadmap ruling `D-6` (`100%` on `CANONICAL_DB` + `0` harm across all states, otherwise `"неоднозначно"`).
  3. **`W1.3`:** Verify remaining *dvigu* card/tree items (`D-2`–`D-4` in `ROADMAP_2026_2027.md`) against `docs/DRUMAM_DVIGU_LOGIC_08-12-2026.md` and `trainer.test.mjs`.

---

## Track B — Human-Gated (`@DECIDE` / `@WAITING`) Units

These items require human rulings, double-annotation, or external replies before code/publication changes can land:

1. **`W0.4` (`YZD`):** Teacher verdict on the 3 route-pilot examples (`docs/route/`).
2. **`DATASHEET.md` §6 (`human×human`):** Second human annotator pass over a stratified `N >= 50` compound seed to compute `human×human` $\kappa/\alpha$ (alongside `SC-H8` gloss-alignment and `SC-H10` visual-annotation stability passes).
3. **`W2.1` (Issue #37) & `W2.2`:** É. Leitan reply (`@WAITING` since `16-07-2026`) on the 12 editorial decisions in [`docs/LEITAN_EDITOR_README.md`](../LEITAN_EDITOR_README.md) and publication of the reference-methodological conspectus.
4. **`SC-H4` & `SC-H9`:** Learner cohort trials (`N >= 20`, [`docs/LEITAN_66_1_LEARNER_TRIAL.md`](../LEITAN_66_1_LEARNER_TRIAL.md) and `docs/route/`).
5. **`W1.2` / `W1.3` Sign-Off:** MG ruling on semantic-hint policy (`D-6`) and remaining *dvigu* branches (`D-2`–`D-4`).

---

## Track C — Consolidation (`W4`, After Tracks A & B)

1. **`W4.1`:** Freeze taxonomy `v1.0`, rebuild all generated pages, cut release via `/cut-release`.
2. **`W4.2`:** Full truth pass across `README.md`, `docs/SAMASA_KNOWLEDGE_HUB.md`, `samasacakra/DATASHEET.md`, and `reports/` (zero stale manual counts).
3. **`W4.3`:** Year retro & 2028 roadmap fork list.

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
