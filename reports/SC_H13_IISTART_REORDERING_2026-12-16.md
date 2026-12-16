# SC-H13 II_START Reordering Eval — Regression Baseline (2026-12-16)

_Created: 16-12-2026 via plan unit A1 ([docs/plans/2026-12-16-samasachakram-next-implementation-plan.md](../docs/plans/2026-12-16-samasachakram-next-implementation-plan.md)) · Owner: `gasyoun/SamasaChakram`_

Recomputable from committed data via:

```bash
python scripts/eval_iistart_reordering.py
```

## Result (committed manifest, 2026-12-16)

```
# SC-H13: II_START Position vs. Translation Reordering (Kendall's tau)
Non-final head (II_START < len-1): n=6 | mean tau = 1.0000
Final head     (II_START == len-1): n=6 | mean tau = 1.0000
```

| Stratum | N | mean Kendall τ |
|---|---:|---:|
| Non-final head (`II_START < len-1`) | 6 | 1.0000 |
| Final head / right-branching (`II_START == len-1`) | 6 | 1.0000 |

Denominators: `N=12` approved examples carrying both a `config` (`II_START`, `tokens`) and an `aligned_translation` (`teaching-pack/example_pack_manifest.json`, 2026-12-16 snapshot).

## Honest verdict: metric at ceiling, no discriminating signal yet

Both strata saturate at `τ = 1.0000` on the current `N=12`: the approximate
substring-position matcher always finds each token's gloss in translation
order, so the two head positions are indistinguishable. This is a **metric
ceiling, not a linguistic finding** — it does not support (and does not
refute) the SC-H13 reordering hypothesis.

Caveats, in order of impact:

1. The gloss-position matcher (`_token_gloss_order`) finds stems by substring;
   aligned translations follow token order by construction, biasing every item
   toward `τ = 1.0`.
2. Unmatched glosses fall to a shared `10**6` tail (token-id-ordered), which
   reads as concordance rather than as missing data.
3. `N=12` (6 vs 6) is far below any strata-level stability; no CI is computed.

The eval is regression-tested (`scripts/test_eval_iistart_reordering.py`,
Gate 1) so any future matcher or data change that moves these numbers is
caught; a discriminating matcher (word-aligned, tail-as-missing) is the
follow-up if SC-H13 stays on the research agenda.
