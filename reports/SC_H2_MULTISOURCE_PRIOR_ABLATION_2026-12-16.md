# SC-H2 Multi-Source Gold Growth, Stem Normalisation & Prior Ablation Report

_Date: 16-12-2026 · Repo: `gasyoun/SamasaChakram` · Script: `scripts/eval_prior_ablation.py --probe-multisource` · Sidecar: [`reports/sc_h2_multisource_prior_2026-12-16.json`](sc_h2_multisource_prior_2026-12-16.json) · Frozen Gold: [`samasacakra/top1000/data/sc_h2_frozen_gold.tsv`](../samasacakra/top1000/data/sc_h2_frozen_gold.tsv)_

## 1. Verdict & Key Findings

- **Wiring Verdict: `DEFER`.** Extending `SC-H2` from Gita poetry alone (`N=580`) to a **4-source cross-genre pool (`N=725`, zero cross-source `form_key` overlaps)** and testing deterministic Sanskrit stem normalisation (`a`/`an`, `mahā`/`mahat`, `dur`/`dus`, `nir`/`nis`, `sat`/`sad`, `sa`/`saha`) plus conflict-abstaining `stem1_norm + stem2_norm` backoff surfaces an **in-distribution vs. out-of-domain divergence**:
  - **In-distribution Cross-Genre 80/20 (`N=145` test):** `norm_s1_s2 (support>=3, majority>=0.7)` clears the predeclared wiring bar (`cov = 40.7%`, `acc_answered = 93.22%`, `gains = 20 > harms = 4`, macro-$F_{0.5}$ `0.6998` / `+0.3672` vs. always-*tatpuruṣa* baseline).
  - **Out-of-Domain (`Gita 574 -> Non-Gita 151`):** Every gate fails. `norm_s1_s2 (3, 0.7)` drops to `cov = 15.9%`, `acc_answered = 79.17%`, **`gains = 1 < harms = 5`**. Worse, sandhi normalisation (`mahā` $\leftrightarrow$ `mahat`, `a` $\leftrightarrow$ `an`) **reduces** OOD accuracy (`raw_s1 85.71% / 2 harms` $\to$ `norm_s1 70.59% / 5 harms`) because Gita's epithet-heavy *bahuvrīhi* prior on `mahā-` (`5 BV : 2 TP`) transfers onto Sangram medical/epic `mahat` *karmadhāraya*s (`mahā-bhūmau`, `mahā-vyādhi`).
  - **Canonical Drumam Simulation (`pool=725 -> CANONICAL_DB 152`):** `norm_s1_s2 (3, 0.7)` reaches `cov = 20.4% (31/152)`, `acc = 87.10%`, **`gains = 2 < harms = 4`**; only sparse `raw_s1 (3, 0.7)` achieves 0 canonical harms (`100%` on `19/152 = 12.5%`).
- **Missing In-Tree `--gold` Dataset Resolved:** Froze and committed [`samasacakra/top1000/data/sc_h2_frozen_gold.tsv`](../samasacakra/top1000/data/sc_h2_frozen_gold.tsv) (`N=100`: `50` Gita + `26` Sangram P4 + `14` Scharf cleared + `10` Sangram BV = `53` TP/KD + `47` BV, `sha256: d5913365b5f8...`), enabling standalone 5-fold CV without sibling clones (`python scripts/eval_prior_ablation.py --gold samasacakra/top1000/data/sc_h2_frozen_gold.tsv`).

---

## 2. Multi-Source Pool (`N=725`) & Frozen Gold (`N=100`)

| Source | Pool Count (`TP/KD` · `BV`) | Frozen TSV (`N=100`) | Provenance / Rights |
|---|---:|---:|---|
| `gita` | `574` (`333` · `241`) | `50` (`25` · `25`) | `kosha/data/gita/gita_morphology_gold.tsv` (DCS CC BY 4.0) |
| `sangram_p4` | `111` (`94` · `17`) | `26` (`18` · `8`) | `SanskritGrammar` P4 (`annotations_full.tsv` $\bowtie$ `validation_sample.tsv`) |
| `scharf` | `23` (`19` · `4`) | `14` (`10` · `4`) | [`scharf_gold.tsv`](../samasacakra/top1000/data/scharf_gold.tsv) (`granted`, W3.3/Z67; `5` unhyphenated verbs/`cvi` skipped) |
| `sangram_bv` | `17` (`0` · `17`) | `10` (`0` · `10`) | `SanskritGrammar` `bahuvrihi_exemplars.tsv` |
| **Total** | **`725` (`446` · `279`)** | **`100` (`53` · `47`)** | `0` cross-source `form_key` overlaps across all 6 source pairs |

---

## 3. Ablation Results (`raw_s1` vs. `norm_s1` vs. `norm_s1_s2`)

All runs measure prediction vs. always-`tatpurusa` (`ask_bv_role = No`) baseline; `sys_f05` scores system-wide macro-$F_{0.5}$ with `tatpurusa` fallback on abstentions. Predeclared wiring bar: `support >= 3`, `majority >= 0.7`, `coverage >= 30%`, `acc_answered >= 90%`, `gains > harms`.

| Evaluation Regime | Feature Mode | Gate | Cov (`n/N`) | Acc Answered | Sys Macro-$F_{0.5}$ ($\Delta$) | Gains / Harms | Bar |
|---|---|---|---:|---:|---:|---:|---|
| **Cross-Genre 80/20** | `raw_s1` | `(1, 0.0)` | `58.6%` (`85/145`) | `84.71%` | `0.7387` (`+0.4061`) | `24 / 4` | `False` |
| **Cross-Genre 80/20** | `raw_s1` | `(3, 0.7)` | `23.4%` (`34/145`) | `97.06%` | `0.5554` (`+0.2229`) | `7 / 0` | `False` |
| **Cross-Genre 80/20** | `norm_s1` | `(3, 0.7)` | `23.4%` (`34/145`) | `97.06%` | `0.5554` (`+0.2229`) | `7 / 0` | `False` |
| **Cross-Genre 80/20** | `norm_s1_s2` | `(1, 0.0)` | `73.1%` (`106/145`) | `91.51%` | `0.8436` (`+0.5110`) | `36 / 3` | `False` |
| **Cross-Genre 80/20** | **`norm_s1_s2`** | **`(3, 0.7)`** | **`40.7%` (`59/145`)** | **`93.22%`** | **`0.6998` (`+0.3672`)** | **`20 / 4`** | **`True`** |
| **OOD (`Gita -> Non-Gita`)** | `raw_s1` | `(3, 0.7)` | `9.3%` (`14/151`) | `85.71%` | `0.3914` (`-0.0026`) | `0 / 2` | `False` |
| **OOD (`Gita -> Non-Gita`)** | `norm_s1` | `(3, 0.7)` | `11.3%` (`17/151`) | `70.59%` | `0.3874` (`-0.0066`) | `0 / 5` | `False` |
| **OOD (`Gita -> Non-Gita`)** | `norm_s1_s2` | `(1, 0.0)` | `45.0%` (`68/151`) | `72.06%` | `0.5589` (`+0.1649`) | `8 / 13` | `False` |
| **OOD (`Gita -> Non-Gita`)** | `norm_s1_s2` | `(3, 0.7)` | `15.9%` (`24/151`) | `79.17%` | `0.4299` (`+0.0359`) | `1 / 5` | `False` |
| **Frozen 100 (5-fold CV)** | `raw_s1` | `(1, 0.0)` | `14.0%` (`14/100`) | `71.43%` | `0.5386` (`+0.2461`) | `8 / 2` | `False` |
| **Frozen 100 (5-fold CV)** | `norm_s1_s2` | `(1, 0.0)` | `37.0%` (`37/100`) | `75.68%` | `0.6562` (`+0.3637`) | `18 / 5` | `False` |
| **Canonical Drumam Sim** | `raw_s1` | `(3, 0.7)` | `12.5%` (`19/152`) | `100.00%` | `0.9266` (`+0.4452`) | `4 / 0` | `False` |
| **Canonical Drumam Sim** | `norm_s1` | `(3, 0.7)` | `13.8%` (`21/152`) | `90.48%` | `0.8130` (`+0.3316`) | `4 / 2` | `False` |
| **Canonical Drumam Sim** | `norm_s1_s2` | `(3, 0.7)` | `20.4%` (`31/152`) | `87.10%` | `0.6448` (`+0.1634`) | `2 / 4` | `False` |

---

## 4. Conclusion & Next Step

1. Keep `ask_bv_role` free of ungrammatical lexical priors in `drumam/src/drumam.js` (**0-harm invariant preserved**).
2. Unigram stem statistics conflate register (*Gita* verse epithets vs. medical/narrative prose) across `mahā`/`a` even when normalized with `stem2` conflict abstention. Any future non-`DEFER` probe on `ask_bv_role` must use **grammatical signals** (head noun vs. adjective gender/number agreement against governing noun, `W1.2`) rather than unigram corpus stem priors, OR evaluate ADR 0006 `type_prior.json` option ordering cleanly via `sc_h6_cross_family_probe.py --prior`.

## 5. Reproduction

```bash
python scripts/eval_prior_ablation.py --gold samasacakra/top1000/data/sc_h2_frozen_gold.tsv
python scripts/eval_prior_ablation.py --probe-multisource --out-json reports/sc_h2_multisource_prior_2026-12-16.json
python -m pytest samasacakra/top1000/tests/test_prior_ablation.py -v
```

_Dr. Mārcis Gasūns_
