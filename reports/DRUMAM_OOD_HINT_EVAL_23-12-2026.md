# Drumam OOD Hint-Coverage & Harm Evaluation

_Generated: 23-12-2026 via `scripts/eval_drumam_ood_hints.py` from `docs/drumam/index.html` vs `samasacakra/top1000/data/sc_h2_frozen_gold.tsv`_

## Why this separates in-sample from OOD

`scripts/build_w12_mw_lexicon.py` extracts Monier-Williams tags strictly for the `204` words in `CANONICAL_DB` / `CANONICAL_DB_EDITORIAL` (`13` `ind` entries) and `KNOWN_SPLITS` stems (`232` `pos` entries). Therefore the headline `71.0%` coverage / `0` harmful figure (`reports/DRUMAM_HINT_COVERAGE_23-12-2026.md`) is **in-sample** on those same `204` words.

Testing on `samasacakra/top1000/data/sc_h2_frozen_gold.tsv` (`N=100`, `0` `CANONICAL_DB` overlaps excluded → **`N=100` strictly unseen compounds**: `53` TP/KD, `47` BV) across the 3 binary nodes whose truth follows unambiguously from `gold_class` (`300` compound×node checks):

## Per-Node OOD Results (95% Wilson CIs)

| Node | N | Hinted | Cov [95% CI] | Agree | Ambig | Harmful | Harm / N [95% CI] | No Suggestion |
|---|---:|---:|---|---:|---:|---:|---|---:|
| `ask_bv_role` | 100 | 2 | 2.0% [0.005, 0.070] | 2 | 0 | 0 | 0.0% [0.000, 0.037] | 98 |
| `check_avyayi` | 100 | 0 | 0.0% [0.000, 0.037] | 0 | 0 | 0 | 0.0% [0.000, 0.037] | 100 |
| `ask_dvandva` | 100 | 100 | 100.0% [0.963, 1.000] | 89 | 9 | 2 | 2.0% [0.005, 0.070] | 0 |
| **Total** | **300** | **102** | **34.0% [0.289, 0.395]** | **91** | **9** | **2** | **0.7% [0.002, 0.024]** | **198** |

## `W12_MW_LEXICON` & `KNOWN_SPLITS` Generalization on OOD Compounds

- Exact `KNOWN_SPLITS` hits: **`0/100`**
- `W12_MW_LEXICON.ind` hits: **`0/100`**
- `W12_MW_LEXICON.pos` hits: stem1 `26/100`, stem2 `33/100`, both stems **`14/100`**

## Harmful Hint Examples (OOD)

| Node | ID | Compound | Gold Class | Expected | Suggested |
|---|---|---|---|---|---|
| `ask_dvandva` | `sangram_p4#230412` | `huta-bhāgāḥ` | `bahuvrihi` | `no` | `yes` |
| `ask_dvandva` | `sangram_p4#3069815` | `anyonya-prayojakāḥ` | `tatpurusa` | `no` | `yes` |
