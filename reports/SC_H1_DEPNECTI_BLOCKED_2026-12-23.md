# SC-H1 / Issue #195: Neural DepNeCTI Nested-AST Eval — `BLOCKED` (2026-12-23)

_Created: 23-12-2026 · Closes the DepNeCTI tracking line in Issue [#195](https://github.com/gasyoun/SamasaChakram/issues/195) per Astra 6.3 §2 Fail / Escalation Rules · Owner: `gasyoun/SamasaChakram`_

## Status: `BLOCKED` (missing local neural runtime & model weights)

Per [`docs/plans/2026-12-17-astra-6-3-one-month-program.md`](../docs/plans/2026-12-17-astra-6-3-one-month-program.md) §2, neural DepNeCTI evaluation over the `N=19` approved *Klammerdiagramm* ASTs is recorded as **`BLOCKED`** without fabricating metrics because the local execution environment lacks PyTorch, HuggingFace `transformers`, and DepNeCTI weights.

### Probe evidence (23-12-2026)

```text
python: 3.12.10
torch: ModuleNotFoundError: No module named 'torch'
transformers: ModuleNotFoundError: No module named 'transformers'
datasets: ModuleNotFoundError: No module named 'datasets'
stanza: ModuleNotFoundError: No module named 'stanza'
dharmamitra_sanskrit_grammar: ModuleNotFoundError: No module named 'dharmamitra_sanskrit_grammar'
```

- Sibling checkout check (`C:\Users\COMPUTER\Documents\GitHub\*`): no local `DepNeCTI` / `NeCTIS` repository or checkpoint present.
- Local cache check (`%USERPROFILE%\.cache\`): no HuggingFace (`huggingface/`) weight cache present.
- Decision (MG, 23-12-2026): do **not** install `torch`/`transformers` locally for this run; close Issue `#195` with the shipped Week-1 deliverables below.

## Landed Baseline & Remaining Week-1 Deliverables

- **Monotonic baselines (`N=19` approved ASTs):** already committed in [`reports/SC_H1_DEPTH_AND_SPAN_EVAL_2026-12-16.md`](SC_H1_DEPTH_AND_SPAN_EVAL_2026-12-16.md) (PR `#174`: `right_branching` `0.0816` internal USS / `0/10` EM on `n>=4`; `left_branching` `0.5714` internal USS / `0/10` EM on `n>=4`).
- **DharmaMitra sentence-context `SC-H7` (`N=200`):** shipped & merged in PR `#220` ([SC_H7_DHARMAMITRA_CONTEXT_2026-12-23.md](SC_H7_DHARMAMITRA_CONTEXT_2026-12-23.md)).
- **`SC-H5` Lorenz/Pareto data + SVG chart (`docs/chastotnosti/index.html`):** data landed in PR `#183` / `#208` / `#209`; SVG chart shipped in this PR via `samasacakra/build_frequency.py`.

## Unblock path (optional future work)

Run DepNeCTI in a GPU/PyTorch environment containing `torch` + `transformers` and the published DepNeCTI checkpoint over the `N=19` approved `klammerdiagramm/*.json` surfaces, freeze raw predictions as a JSON snapshot under `samasacakra/`, and score them offline via `scripts/eval_samasachakram.py`.
