# SC-H7 Compound-Boundary (Sandhi-Split) Evaluation (2026-12-16)

_Created: 16-12-2026 via re-scoped `SC-H7` ([docs/SAMASACHAKRAM_RESEARCH_AGENDA.md](../docs/SAMASACHAKRAM_RESEARCH_AGENDA.md)) · Owner: `gasyoun/SamasaChakram`_

Recomputable offline from committed benchmark & snapshot inputs via:

```bash
python scripts/eval_sandhi_split.py --bench --json reports/sc_h7_sandhi_split_2026-12-16.json
```

---

## 1. Benchmark & Re-Scoping Rationale

Stripping hyphens from `teaching-pack/example_pack_manifest.json` (`source_text.replace("-", "")`) yields un-sandhied hiatus rather than true internal sandhi. To test `SC-H7` faithfully on sandhied surface forms, we froze a stratified **`N=200`** pure-compound sample from local `dcs-conllu` (`Mahābhārata` + `Rāmāyaṇa`, 557 CoNLL-U files, seed `20261216`) in [`samasacakra/top1000/data/sc_h7_dcs_sandhi_bench.tsv`](../samasacakra/top1000/data/sc_h7_dcs_sandhi_bench.tsv):

- **Pure-compound filter:** every non-final member carries `Case=Cpd` and the final member does not (excluding clitic-fused spans like `ca + aiśvarya-vibhraṣṭāḥ`); alphabetic surface forms only (`len >= 5`), `0` overlap with `drumam/src/drumam.js` `KNOWN_SPLITS`.
- **Strata:** `m=2` (`N=80`), `m=3` (`N=40`), `m>=4` (`N=80`).
- **Predictors compared:**
  1. `uniform2`: midpoint split on the sandhied surface string (floor baseline).
  2. `drumam_once`: in-house `splitCompound()` binary heuristic (`drumam/src/drumam.js`, pure `FIRST_MEMBERS` + `a+ā→ā`, `a+i→e`, `a+u→o`, **no** `KNOWN_SPLITS` / `ATTESTED_SPLITS` lookup).
  3. `drumam_rec`: greedy recursive `splitCompound()` applied left-to-right up to depth 8.
  4. `dharmamitra_e2e` / `dharmamitra_valid`: external DharmaMitra ByT5 (`chronbmm/sanskrit5-multitask`, `mode="unsandhied"`, `https://dharmamitra.org/api/tagging/`), cached in [`samasacakra/top1000/data/sc_h7_dharmamitra_snapshot.json`](../samasacakra/top1000/data/sc_h7_dharmamitra_snapshot.json).

---

## 2. Results (`N=200`, Sandhied Surfaces)

| Predictor | Stratum | `N` | Cov | P | R | F0.5 | EM | FirstAcc | Harm |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `uniform2` | `all` | 200 | 1.000 | 0.2650 | 0.1265 | 0.2174 | 0.0600 | 0.0800 | 0.7350 |
| `uniform2` | `m_eq_2` | 80 | 1.000 | 0.2625 | 0.2625 | 0.2625 | 0.1500 | 0.2000 | 0.7375 |
| `uniform2` | `m_ge_4` | 80 | 1.000 | 0.3250 | 0.1004 | 0.2245 | 0.0000 | 0.0000 | 0.6750 |
| `drumam_once` | `all` | 200 | 0.970 | 0.8402 | 0.3890 | 0.6820 | 0.2300 | 0.7600 | 0.1550 |
| `drumam_once` | `m_eq_2` | 80 | 0.963 | 0.8442 | 0.8125 | **0.8376** | 0.5750 | 0.8000 | 0.1500 |
| `drumam_once` | `m_eq_3` | 40 | 1.000 | 0.8500 | 0.4250 | 0.7083 | 0.0000 | 0.7750 | 0.1500 |
| `drumam_once` | `m_ge_4` | 80 | 0.963 | 0.8312 | 0.2471 | **0.5644** | 0.0000 | 0.7125 | 0.1625 |
| `drumam_rec` | `all` | 200 | 0.970 | 0.7094 | 0.7399 | 0.7153 | 0.2250 | 0.7600 | **0.4950** |
| `drumam_rec` | `m_eq_2` | 80 | 0.963 | 0.5948 | 0.8625 | 0.6342 | 0.2750 | 0.8000 | 0.5375 |
| `drumam_rec` | `m_eq_3` | 40 | 1.000 | 0.7065 | 0.8125 | 0.7254 | 0.2500 | 0.7750 | 0.6000 |
| `drumam_rec` | `m_ge_4` | 80 | 0.963 | 0.7686 | 0.6795 | 0.7489 | 0.1625 | 0.7125 | 0.4000 |
| `dharmamitra_e2e` | `all` | 200 | 0.775 | 0.9331 | 0.7661 | 0.8942 | 0.6350 | 0.6900 | 0.0550 |
| `dharmamitra_e2e` | `m_eq_2` | 80 | 0.700 | 0.9464 | 0.6625 | **0.8717** | 0.6000 | 0.6500 | 0.0375 |
| `dharmamitra_e2e` | `m_eq_3` | 40 | 0.650 | 0.9804 | 0.6250 | 0.8803 | 0.5500 | 0.5750 | 0.0250 |
| `dharmamitra_e2e` | `m_ge_4` | 80 | 0.912 | 0.9198 | 0.8417 | **0.9031** | 0.7125 | 0.7875 | 0.0875 |
| `dharmamitra_valid` | `all` | 168 | 0.923 | 0.9331 | 0.8819 | 0.9224 | 0.7560 | 0.8214 | 0.0655 |
| `dharmamitra_valid` | `m_eq_2` | 65 | 0.862 | 0.9464 | 0.8154 | **0.9170** | 0.7385 | 0.8000 | **0.0462** |
| `dharmamitra_valid` | `m_eq_3` | 28 | 0.929 | 0.9804 | 0.8929 | 0.9615 | 0.7857 | 0.8214 | 0.0357 |
| `dharmamitra_valid` | `m_ge_4` | 75 | 0.973 | 0.9198 | 0.8971 | **0.9152** | 0.7600 | 0.8400 | **0.0933** |

---

## 3. Verdict & Key Takeaways

**Hypothesis verdict: `MIXED / ARCHITECTURE-DEPENDENT`:**

1. **In-house `drumam_once` (`splitCompound`) — `CONFIRMED` (`m=2` `0.8376` $\to$ `m>=4` `0.5644` F0.5):** As a binary first-member splitter, `splitCompound` is high-precision (`P=0.8402`, `FirstAcc=76.0%`, `Harm=15.5%`) and competitive on 2-member compounds, but single-split output inevitably loses recall (`0.8125` $\to$ `0.2471`) and exact match (`0.5750` $\to$ `0.0000`) on `m>=4`.
2. **Greedy `drumam_rec` — over-splits (`49.5%` harm, `EM` drops `0.2750` $\to$ `0.1625`):** Naively chaining `splitCompound` raises recall (`0.7399`) at the cost of splitting inside ordinary stems (`Harm=53.8%` on `m=2`, `40.0%` on `m>=4`). Do **not** wire recursive `splitCompound` into `drumam/` hints.
3. **External neural splitter (`DharmaMitra ByT5 unsandhied`, remote API) — `REFUTED` on F0.5 (`0.8717` on `m=2` $\to$ `0.9031` on `m>=4` e2e; `0.9170` $\to$ `0.9152` valid-only), while `Harm` doubles (`4.6%` $\to$ `9.3%`):**
   - **Bare-token API failure mode reproduced (`32/200 = 16.0%` invalid):** Without sentence context, the remote `dharmamitra.org/api/tagging/` endpoint emits empty underscores (`____`), stray tag tokens (`R`, `9`), or truncated junk (`18.8%` on `m=2`, `30.0%` on `m=3`, vs. only `6.2%` on `m>=4`) — matching the remote bare-compound caveat documented in `csl-atlas/docs/DHARMAMITRA_INTEGRATION.md`.
   - Once valid parses are isolated (`N=168`), ByT5 maintains ~`0.915–0.917` boundary F0.5 across `m=2` and `m>=4` (`EM=73.9%–76.0%`), though boundary precision dips (`0.9464` $\to$ `0.9198`) and harm rate doubles (`4.62%` $\to$ `9.33%`) on `m>=4`.

## 4. Caveats

- Remote `dharmamitra.org/api/tagging/` receives isolated compound surfaces without verse context; full-sentence ByT5 or local pinned HuggingFace inference (`chronbmm/sanskrit5-multitask`) would eliminate API truncation (`____`/`R`/`9`) and could raise `m=2`/`m=3` coverage.
- Boundary offsets evaluate cumulative character lengths over unsandhied member sequences; final-member `[ḥṃm]` differences are folded for `EM`, while internal sandhi normalization (`as -> o`, `d -> j`) is scored strictly against gold `dcs-conllu` `FORM` tokens.
