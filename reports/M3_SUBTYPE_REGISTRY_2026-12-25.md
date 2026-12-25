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
- **`yatha` (`yathāśakti`):** coordinate with the withheld/reconciled `yatha` 9-member gallery compound noted in `.ai_state.md` before locking primary vs. advanced items.
- **Provenance requirement:** none of the 16 existing `trainer_data.js` entries carry full M3 citation metadata yet (edition, exact locus, URL, quotation scope, sandhi boundaries, and reviewer sign-off date). Every entry promoted into the M3 bank must follow [`drumam/src/m3_workflow_schema.json`](../drumam/src/m3_workflow_schema.json).

## 4. Next Steps (Days 4–10)

1. Source and verify **48 additional Sanskrit items** (prioritizing `vipsa` (8), `sasthyartha` (7), `loc-bv` (7), `yatha` (7), `dvitiya` (6), `samahara-dv` (6), `itaretara` (4), `sasthi` (3)).
2. Partition each subtype into `train` (4), `next_day_review` (2), and `held_out_control` (2).
3. Wire the 4-step workflow UI into `drumam/src/samasa_trainer.template.html` backed by the new `M3_WORKFLOW_TASKS` schema, keeping existing `TYPE_QUESTIONS` and `drumam/tests/trainer.test.mjs` green.
