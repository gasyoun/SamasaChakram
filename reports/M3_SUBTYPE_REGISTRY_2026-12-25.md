# M3 · Drumam Trainer (`v2.1.0`) — 8-Subtype Audit & Gap Registry

_Created: 25-12-2026 · Source plan: [`docs/plans/2026-12-18-drumam-month-2.md`](../docs/plans/2026-12-18-drumam-month-2.md)_

## 1. M2 Precondition Check (`example_pack_manifest.json`)

- **Total manifest entries:** `70` (`69 approved`, `1 withheld`: `uddama-plate-historical`).
- **All 8/8 M3 anchor subtypes have at least one `approved` manifest entry.**

## 2. Live Inventory vs. 64-Task Target (`8 subtypes × 8`)

Target split per subtype (Decision #7 & «Научная выборка»):
**4 training + 2 next-day review + 2 held-out control = 8** (`32 + 16 + 16 = 64` total).

Source baseline scanned from [`drumam/src/trainer_data.js`](../drumam/src/trainer_data.js)
(`TYPE_QUESTIONS`: 70, `VIGRAHA_QUESTIONS`: 15, `LONG_QUESTIONS`: 5, `CONTEXT_QUESTIONS`: 4).
Russian analogies (`маслозавод`, `хлеб-соль`, `купля-продажа`) are excluded from Sanskrit counts.

| Class | Taxonomy key | Anchor word | Approved manifest match(es) | Existing Sanskrit items in `trainer_data.js` | Count | Deficit to 8 |
|---|---|---|---|---|---:|---:|
| *tatpuruṣa* | `dvitiya` | `grāmagataḥ` | `gramagata-a4`, `praptodaka-m2b2` | `grāmagataḥ`, `gṛhajātaḥ` | 2 | 6 |
| *tatpuruṣa* | `sasthi` | `rājaputraḥ` | `rajaputra-pr95`, `sankhabherinadahastyasvaghosapurnanagaram` | `rājasevakaḥ`, `himālayaḥ`, `agnivarṇaḥ`, `agniśikhā`, `nṛpatiḥ` | 5 | 3 |
| *bahuvrīhi* | `sasthyartha` | `pītāmbaraḥ` | `pitambara-pr95` | `pītāmbaraḥ [hariḥ]` | 1 | 7 |
| *bahuvrīhi* | `loc-bv` | `cakrapāṇiḥ` | `cakrapani-pr95`, `cakrapanicaranakamalasevaphalam` | `cakrapāṇiḥ [hariḥ]` | 1 | 7 |
| *dvandva* | `itaretara` | `rāmakṛṣṇau` | `ramakrsnau-pr95`, `panipadamukha` | `rāmakṛṣṇau`, `hastyaśvāḥ`, `sūryacandrou`, `atharvāṅgirasaḥ` | 4 | 4 |
| *dvandva* | `samahara-dv` | `pāṇipādamukham` | `panipadamukha` | `pāṇipādamukham`, `candratārakam` | 2 | 6 |
| *avyayībhāva* | `yatha` | `yathāśakti` | `yathasaktidattannapanadanapunyaphalabhagi`, `yathavidhigandhapuspanilakanthapadapadmapujaphalam` | `yathāśakti` | 1 | 7 |
| *avyayībhāva* | `vipsa` | `pratigrāmam` | `pratigramam-m2b1` | *(none)* | 0 | 8 |
| **Total** | | | **8/8 covered** | **16 existing candidates** | **16** | **48** |

## 3. Notes & Disputed Cases for Advanced Mode (Decision #5)

- **`gṛhajātaḥ` (`dvitiya`):** `trainer_data.js` explicitly notes the `acc.` vs. `loc.` ambiguity (*Zaliznyak §193* lists *dvitīyā* while *gṛhe jātaḥ* reads as *loc.*). Candidate for advanced mode rather than primary 64-task pool.
- **`yatha` (`yathāśakti`):** the 9-member gallery compound (`yathasaktidattannapanadanapunyaphalabhagi`) was **approved by MG on 24-12-2026** as the sole `yatha` plate in `example_pack_manifest.json` (`69 approved / 1 withheld`). It is no longer withheld; keep the shorter `yathāśakti` form for beginner main-mode drills while citing the approved 9-member plate where relevant.
- **`bahuvrīhi` *vigraha* norm (`/grillme` 25-12-2026):** use the short form `yasya` as canonical (`taxonomy`/`manifest`/SVG) with an optional `(saḥ)` hint in Drumam learner UI ([`ROADMAP_2027_GRILLME_RULINGS_2026-12-25.md`](ROADMAP_2027_GRILLME_RULINGS_2026-12-25.md), Ruling #4).
- **Provenance requirement:** none of the 16 existing `trainer_data.js` entries carry full M3 citation metadata yet (edition, exact locus, URL, quotation scope, sandhi boundaries, and reviewer sign-off date). Every entry promoted into the M3 bank must follow [`drumam/src/m3_workflow_schema.json`](../drumam/src/m3_workflow_schema.json).

## 4. Next Steps (Days 4–10)

> **Update (25-12-2026, M3.1):** Steps 1–2 below are now drafted and live-verified in [`drumam/src/m3_core8_bank.json`](../drumam/src/m3_core8_bank.json) and [`samasacakra/top1000/data/m3_core8_mined_candidates.tsv`](../samasacakra/top1000/data/m3_core8_mined_candidates.tsv) (`64/64` primary: `15` existing clean + `49` mined fresh, `0` remaining deficit, `gṛhajātaḥ` moved to `advanced_candidates`, `0/16` held-out leakage, `16/16` canonical short `yasya` norm; `review.status = mined_awaiting_review`). See [`M3_1_CORE8_MINING_2026-12-25.md`](M3_1_CORE8_MINING_2026-12-25.md).

1. Source and verify **48 additional Sanskrit items** — **starting from existing attested estate golds** (`Gita` 759, `Sangram P4` 120, `Scharf` 32, `MW`/`PW`) and shipping with an explicit deficit badge if any subtype lacks verified loci (prioritizing `vipsa` (8), `sasthyartha` (7), `loc-bv` (7), `yatha` (7), `dvitiya` (6), `samahara-dv` (6), `itaretara` (4), `sasthi` (3)).
2. Partition each subtype into `train` (4), `next_day_review` (2), and `held_out_control` (2).
3. Wire the 4-step workflow UI into `drumam/src/samasa_trainer.template.html` backed by the new `M3_WORKFLOW_TASKS` schema, keeping existing `TYPE_QUESTIONS` and `drumam/tests/trainer.test.mjs` green.
