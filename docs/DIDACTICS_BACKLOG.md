# Didactics Backlog

Actionable pedagogical improvements across `drumam/`, `samasacakra/`, and `klammerdiagramm/`.

1. **Two-stage hints in `drumam`** (`getAutoSuggestion` in `drumam/src/drumam.js`)
   - Offer a first-click **nudge** (e.g. *"Check the case/role of the first member"* or *"Test whether the whole compound functions as an adjective"*) before revealing the full Yes/No suggestion.

2. **Diagnostic "why you missed" at `findWrongStep`** (`drumam/src/drumam.js`)
   - Surface a 1-sentence contrast at the exact node where the learner diverged from the canonical path (e.g., *bahuvrīhi* exocentricity vs. *karmadhāraya* apposition).

3. **Contrastive *vigraha* on result cards** (`drumam/src/drumam.js`)
   - Pair the canonical *vigraha* with a brief "near-miss" *vigraha* showing what the compound would mean if it belonged to the rival class.

4. **Frequency-ordered difficulty curve** (`samasacakra/check_frequency.py`, `samasacakra/top1000/`)
   - Order trainer/example sets from high-frequency, prototypical *tatpuruṣa* / *dvandva* / *bahuvrīhi* compounds toward rare *aluk* / *upapada* edge cases.

5. **Cross-link `klammerdiagramm` nodes to `drumam` steps** (`klammerdiagramm/`, `drumam/`)
   - Link each binary bracket node (`A..G`) in `klammerdiagramm` to the corresponding `drumam` decision node to connect visual compound parsing with step-by-step classification.

## Implementation Plan

1. **Two-stage hints**: Extend `getAutoSuggestion(nodeId, word)` in `drumam/src/drumam.js` with an optional `nudge` string; update `render()` to show the nudge on first click and the full `Yes/No` suggestion on second click. Verify with `node scripts/build_drumam.mjs` and `node drumam/tests/clickthrough.test.mjs`.
2. **Diagnostic `findWrongStep` contrast**: Add a `nodeId`-keyed `contrast` map (RU/EN) and render it in `renderResult()` when `findWrongStep()` flags a divergence.
3. **Contrastive *vigraha***: Add an optional `contrastVigraha` field to canonical/example entries and render it as a secondary line on result cards in `renderResult()`.
4. **Frequency-ordered difficulty curve**: Tag/sort trainer and example sets using `samasacakra/check_frequency.py` / `top1000` frequency tiers. Verify with `node drumam/tests/trainer.test.mjs`.
5. **`klammerdiagramm` → `drumam` links**: Add optional `drumam_node` metadata to `klammerdiagramm` node configs and render links to `docs/drumam/index.html`. Verify with `python klammerdiagramm/check_historical_plate.py`.

