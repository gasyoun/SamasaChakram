# SC-H7 Addendum: DharmaMitra Full-Sentence Context & `id`-Collision Fix (2026-12-23)

_Created: 23-12-2026 · Part of Issue [#195](https://github.com/gasyoun/SamasaChakram/issues/195) (Astra 6.3 Week 1) · Extends [SC_H7_SANDHI_SPLIT_2026-12-16.md](SC_H7_SANDHI_SPLIT_2026-12-16.md) · Owner: `gasyoun/SamasaChakram`_

Recomputable 100% offline from committed benchmark and snapshot inputs via:

```bash
python scripts/eval_sandhi_split.py --bench --json reports/sc_h7_sandhi_split_context_2026-12-23.json
```

---

## 1. Two Findings in One Pass

1. **Full-sentence context eliminates most remote API truncation failures (`15.5%` → `3.0%` invalid sentences):**
   Every one of the `N=200` compounds in [`sc_h7_dcs_sandhi_bench.tsv`](../samasacakra/top1000/data/sc_h7_dcs_sandhi_bench.tsv) was matched (`200/200`, `0` missing, `200` unique sentences, exact `# text` vs. surface-token match `200/200`) against local `dcs-conllu` (`files/`). All `200` sentences were queried in polite batches of `10` against `https://dharmamitra.org/api/tagging/` (`mode="unsandhied"`, `input_encoding="iast"`, `human_readable_tags=False`, model `chronbmm/sanskrit5-multitask`, `errors=0`) and frozen verbatim in [`sc_h7_dharmamitra_context_snapshot.json`](../samasacakra/top1000/data/sc_h7_dharmamitra_context_snapshot.json).
   Target compounds are extracted deterministically via a **non-oracle semi-global Levenshtein aligner** (`align_target_tokens()` in [`scripts/eval_sandhi_split.py`](../scripts/eval_sandhi_split.py)) that never reads `gold_members`.
2. **Pre-existing duplicate-`id` collision bug fixed in `scripts/eval_sandhi_split.py`:**
   `sc_h7_dcs_sandhi_bench.tsv` (`N=200`) contains **`6` duplicate `id` strings** (`12` rows sharing the same CoNLL-U `span_id` across two distinct sentences in the same file, e.g., `Mahābhārata-0299-MBh, 3, 2-2455:1-3` for `avidyākarmatṛṣṇābhir` and `ijyādhyayanadānāni`), with **`0` duplicate `(id, surface)` pairs**. Previously, `evaluate_bench()` keyed `raw_by_id`, `dm_e2e_preds`, `drumam_once_preds`, `drumam_rec_preds`, and `uniform2_preds` by `id` alone, silently overwriting `6` rows with their twins. Re-keying by `(id, surface)` fixes all predictors — and reveals that **more than half of the `2026-12-16` reported bare-token `m>=4` harm (`7/75 = 9.33%` → `3/74 = 4.05%`) was an `id`-collision artifact.**

---

## 2. Bare-Token vs. Full-Sentence Validity (`N=200`)

| Stratum | `N` | Bare-token valid (`2026-12-16`, fixed key) | Context valid sentence (`2026-12-23`) | Context non-oracle aligned (`sim >= 0.5`) |
|---|---:|---:|---:|---:|
| `all` | 200 | 169 (`84.5%`) | **194 (`97.0%`)** | **191 (`95.5%`)** |
| `m_eq_2` | 80 | 65 (`81.2%`) | 78 (`97.5%`) | 77 (`96.2%`) |
| `m_eq_3` | 40 | 30 (`75.0%`) | 40 (`100.0%`) | 39 (`97.5%`) |
| `m_ge_4` | 80 | 74 (`92.5%`) | 76 (`95.0%`) | 75 (`93.8%`) |

Invalid sentence-context responses (`6/200 = 3.0%`): `5` all-underscore blank outputs (`haṃsayukte`, `rājaguṇaiḥ`, `bhinnabherīsamasvanam`, `padmapattraviśālākṣau`, `rugṇagajavājirathadhvajām`) and `1` leading numeric tag prefix (`92 vara_iṣu_cāpa_asi_dharau_...`). Prefix-truncated sentences where `align_target_tokens()` cleanly abstained (`sim=0.0`, `3/200 = 1.5%`): `vānarapuṃgavam`, `ijyādhyayanadānāni`, `kādambakāraṇḍavahaṃsajuṣṭāḥ`.

---

## 3. Recomputed `SC-H7` Results (Keyed by `(id, surface)`, `N=200`)

### 3.1 Baselines & Bare-Token DharmaMitra (collision-fixed)

| Predictor | Stratum | `N` | Cov | P | R | F0.5 | EM | FirstAcc | Harm |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `uniform2` | `all` | 200 | 1.000 | 0.2650 | 0.1265 | 0.2174 | 0.0600 | 0.0800 | 0.7350 |
| `drumam_once` | `all` | 200 | 0.965 | 0.8601 | 0.3962 | 0.6969 | 0.2300 | 0.7750 | 0.1350 |
| `drumam_once` | `m_eq_2` | 80 | 0.963 | 0.8442 | 0.8125 | 0.8376 | 0.5750 | 0.8000 | 0.1500 |
| `drumam_once` | `m_eq_3` | 40 | 1.000 | 0.8750 | 0.4375 | 0.7292 | 0.0000 | 0.8000 | 0.1250 |
| `drumam_once` | `m_ge_4` | 80 | 0.950 | 0.8684 | 0.2548 | 0.5861 | 0.0000 | 0.7375 | 0.1250 |
| `drumam_rec` | `all` | 200 | 0.965 | 0.7367 | 0.7613 | 0.7415 | 0.2250 | 0.7750 | 0.4700 |
| `dharmamitra_e2e` (bare) | `all` | 200 | 0.780 | 0.9650 | 0.7900 | 0.9241 | 0.6550 | 0.7100 | 0.0350 |
| `dharmamitra_e2e` (bare) | `m_eq_2` | 80 | 0.700 | 0.9464 | 0.6625 | 0.8717 | 0.6000 | 0.6500 | 0.0375 |
| `dharmamitra_e2e` (bare) | `m_eq_3` | 40 | 0.700 | 0.9818 | 0.6750 | 0.9000 | 0.6000 | 0.6250 | 0.0250 |
| `dharmamitra_e2e` (bare) | `m_ge_4` | 80 | 0.900 | 0.9655 | 0.8649 | 0.9436 | 0.7375 | 0.8125 | 0.0375 |
| `dharmamitra_valid` (bare) | `all` | 169 | 0.923 | 0.9650 | 0.9068 | 0.9528 | 0.7751 | 0.8402 | 0.0414 |
| `dharmamitra_valid` (bare) | `m_ge_4` | 74 | 0.973 | 0.9655 | 0.9333 | 0.9589 | 0.7973 | 0.8784 | 0.0405 |

### 3.2 Full-Sentence Context DharmaMitra (new)

| Predictor | Stratum | `N` | Cov | P | R | F0.5 | EM | FirstAcc | Harm |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `dharmamitra_context_e2e` | `all` | 200 | **0.945** | **0.9975** | **0.9403** | **0.9855** | **0.8650** | **0.9100** | **0.0050** |
| `dharmamitra_context_e2e` | `m_eq_2` | 80 | 0.938 | 1.0000 | 0.9375 | 0.9868 | 0.8875 | 0.9250 | **0.0000** |
| `dharmamitra_context_e2e` | `m_eq_3` | 40 | 0.975 | 1.0000 | 0.9750 | 0.9949 | 0.9500 | 0.9500 | **0.0000** |
| `dharmamitra_context_e2e` | `m_ge_4` | 80 | 0.938 | 0.9959 | 0.9305 | 0.9821 | 0.8000 | 0.8750 | **0.0125** |
| `dharmamitra_context_valid_sent` | `all` | 194 | 0.974 | 0.9975 | 0.9777 | 0.9934 | 0.8918 | 0.9381 | 0.0052 |
| `dharmamitra_context_valid_sent` | `m_ge_4` | 76 | 0.987 | 0.9959 | 0.9837 | 0.9934 | 0.8421 | 0.9211 | 0.0132 |
| `dharmamitra_context_valid_slice` | `all` | 191 | 0.990 | 0.9975 | 0.9924 | 0.9965 | 0.9058 | 0.9529 | 0.0052 |
| `dharmamitra_context_valid_slice` | `m_ge_4` | 75 | 1.000 | 0.9959 | 0.9959 | 0.9959 | 0.8533 | 0.9333 | 0.0133 |

### 3.3 Paired Delta (`bare_e2e` → `context_e2e`, same `N=200`, `(id, surface)`-keyed)

- **Coverage (`all`):** `0.780` → `0.945` (`+0.165`)
- **F0.5 (`all`):** `0.9241` → `0.9855` (`+0.0614`)
- **Exact Match (`all`):** `0.6550` (`131/200`) → `0.8650` (`173/200`, **`+42` compounds, `+21.0 pp`**)
- **First-Member Acc (`all`):** `0.7100` → `0.9100` (`+0.2000`)
- **Harm (`all`):** `0.0350` (`7/200`) → `0.0050` (`1/200`, **`7x` lower**)
- **Harm (`m>=4`):** `0.0375` (`3/80`) → `0.0125` (`1/80`, **`3x` lower**)

---

## 4. Complete Error Audit (`N=200` Sentence-Context)

Every single non-exact valid prediction (`17/191`) was inspected:

1. **The only boundary `Harm` case (`1/200`):** `savṛṣṇibhojāndhakayodhamukhyā` (`m=5`).
   - DCS gold: `savṛṣṇi|bhoja|andhaka|yodha|mukhyā`
   - DharmaMitra: `sa|vṛṣṇi|bhoja|andhaka|yodha|mukhyā` (comitative `sa-` granularity disagreement, not an erroneous internal split).
2. **The only `2` unsplit valid predictions (`2/200`):** lexicalized proper/title compounds `daṇḍadhārasya` (`m=2`, epithet of Yama) and `ajātaśatrus` (`m=2`, Yudhiṣṭhira).
3. **The `14` boundary-exact, `EM=False` cases:**
   - `8/14` `-as/-us` vs. `-aḥ/-uḥ` visarga normalization (`tapas/tapaḥ`, `medas/medaḥ`, `śiras/śiraḥ`, `manas/manaḥ`, `dhanus/dhanuḥ`).
   - `4/14` DCS gold/surface divergences (`kurupravīra` vs. `kurupravīraiḥ`, `pārśvasthān` vs. `pārśvasthāt`, `mahānubhāva` vs. `mahānubhāvaiḥ`, `pakvatālaphalastanī` vs. `stanā`).
   - `2/14` stem-vowel diffs (`kadalī/kadala`, `karmā/karma`).

---

## 5. Caveats & Remaining `#195` Scope

- **Potential DCS train/test overlap:** `chronbmm/sanskrit5-multitask` (DharmaMitra ByT5) is trained on Sanskrit corpora including DCS epics (Mahābhārata / Rāmāyaṇa). Absolute `F0.5=0.9855` / `EM=0.8650` must therefore **not** be read as an out-of-distribution benchmark score; the controlled scientific result is the **paired bare-token vs. sentence-context improvement** (`+12.5 pp` valid responses, `+21.0 pp` EM, `7x` lower harm) on the exact same frozen `N=200` items and remote API.
- **Remote API quirk persists on full sentences:** `5/200` full DCS sentences still returned all-underscore blank strings (`____...`), and `3/200` dropped the leading word(s). Spot-checking `vimāne bhāsvare tiṣṭhan haṃsayukte yaśaskare` showed adding a trailing daṇḍa (`।`) turned an all-underscore blank into a prefix-truncated parse (`tiṣṭhan_haṃsa_yukte_yaśaskare_`). Pinned local HuggingFace inference (`chronbmm/sanskrit5-multitask`) remains the route to eliminate remote API truncation entirely.
- **Local neural weights note:** `torch` and `transformers` are not installed in the current environment, so local HF DharmaMitra weights and neural **DepNeCTI** (`N=19` *Klammerdiagramm* ASTs in Issue `#195`) remain open follow-ups.
