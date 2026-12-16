# SC-H12 Lexicon-to-Corpus Compound Density (2026-12-16)

_Created: 16-12-2026 via plan unit A5 ([docs/plans/2026-12-16-samasachakram-next-implementation-plan.md](../docs/plans/2026-12-16-samasachakram-next-implementation-plan.md), revised by PR #178) · Owner: `gasyoun/SamasaChakram`_

Recomputable from committed + local registered inputs via:

```bash
python scripts/eval_lexicon_density.py --json reports/SC_H12_LEXICON_DENSITY_2026-12-16.json
```

(Graceful `SKIPPED` when the sibling repos are absent — the eval never gates on local paths.)

## Question (pre-registered in the script docstring)

What share of the frozen `top1000_typed.tsv` compounds is **compositional-proxy** — absent as a standalone headword form from the Cologne MW/PWG unique-key exports — stratified by member count? The `>65%` figure is a **registered hypothesis** with the linkset coverage as baseline, never an acceptance goal.

## Result (live run 2026-12-16)

| Stratum | N | listed MW | listed PWG | listed union | compositional (absent) | share absent |
|---|---:|---:|---:|---:|---:|---:|
| 2 members | 719 | 324 | 212 | 326 | 393 | 0.5466 |
| 3 members | 223 | 2 | 0 | 2 | 221 | 0.9910 |
| 4+ members | 58 | 0 | 0 | 0 | 58 | 1.0000 |
| **all** | **1000** | **326** | **212** | **328** | **672** | **0.6720** |

**Hypothesis verdict: SUPPORTED** — compositional share `0.672` > threshold `0.65`, but by a hair; the honest headline is the **length gradient**: two-member compounds are roughly half dictionary-listed (54.7% absent), three-member compounds are almost never headwords (99.1% absent), four-plus never (100%).

Secondary lens (consumed, not re-derived): the registered [DCS↔CDSL crosswalk](https://github.com/sanskrit-lexicon/csl-apidev/blob/main/simple-search/dcs_xref/dcs_cdsl_xref.tsv) form-matches `71/1000` top1000 forms, and **all 71** carry the crosswalk's own `in_cdsl=1` — consistent with the primary membership check; no new join was derived (REUSE_INDEX bars that).

## Provenance (sha256, full values in the JSON sidecar)

| Input | File | sha256 (head) | Size |
|---|---|---|---:|
| Frozen classifier table (committed) | `samasacakra/top1000/data/top1000_typed.tsv` | `d34cfbd3ac1d9016…` | 1000 rows |
| Registered crosswalk | `csl-apidev/simple-search/dcs_xref/dcs_cdsl_xref.tsv` @ `ec569682` (2026-07-03) | `208a62862b852077…` | 15,902 rows |
| MW unique-key1 | `HeadwordLists/now-2026/MW-unique-key1-194084.txt` | `fa9190b911f5e020…` | 194,084 lines |
| MW unique-key2 | `MW-unique-key2-198489.txt` | `9c72d96e61d86f7c…` | 198,489 lines |
| PWG unique-key1 | `PWG-unique-key1-106082.txt` | `fac06647a6171872…` | 106,082 lines |
| PWG unique-key2 | `PWG-unique-key2-110438.txt` | `06298cc55f97cbe2…` | 110,438 lines |

Read-only consumption: no sibling file was mutated; keys matched in SLP1 via the shared `scripts/_sanskrit_util.py` loader (diphthong convention `ai→E`, `au→O`, pinned by test).

## Caveats (pre-registered, in order of impact)

1. **Exact-form membership only.** Vṛddhi/ablaut first members (`goṣpada`-type) are not chased; some "absent" compounds exist in MW under a variant form, so `0.672` is a **floor** on lexeme-level compositional density — a tiered variant chase belongs to `/crosswalk-build`, deliberately out of scope here.
2. **Sampling artifact disclosed:** a rank-ordered scan of the first 120 rows shows `119/120` MW-listed — the top of the frequency list is dictionary-friendly; the compositional mass lives in the tail. Do not quote per-rank-head numbers.
3. The frozen `top1000_typed.tsv` members column is classifier output (legacy-schema fence, 0/1000 zero-shot deterministic coverage); stratification uses it as-is, no de-artifacting.
4. `members`-derived strata count classifier-declared members; repeated-member artifacts are not corrected.

## Pedagogy note (verdict_pedagogy, pending MG)

The gradient is the teaching-relevant fact: high-frequency two-member compounds are dictionary-anchored (look-up-friendly), while 3+-member compounds must be parsed compositionally — the trainer/drumam path is not optional for them. Formal verdict rows stay with MG.
