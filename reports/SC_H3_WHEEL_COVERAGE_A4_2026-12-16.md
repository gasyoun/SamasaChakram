# SC-H3 Wheel Coverage Funnel + 9 Leaf Plates (2026-12-16)

_Created: 16-12-2026 via plan unit A4 ([docs/plans/2026-12-16-samasachakram-next-implementation-plan.md](../docs/plans/2026-12-16-samasachakram-next-implementation-plan.md), revised by PR #178) · Owner: `gasyoun/SamasaChakram`_

## Funnel (acceptance met)

| Funnel stage | Value |
|---|---:|
| Taxonomy leaves (manifest denominator) | 58 |
| Leaves with a diagram link | **26** |
| Family-illustration proxy links (`taxonomy_link_audit` & `scope.coverage`) | **0** |
| Leaves with an exact-word plate | **26** |
| Precision (`evaluate_wheel_coverage`) | **1.0000** |
| Recall (`evaluate_wheel_coverage`) | **0.4483** ≥ 25/58 = 0.4310 |
| F0.5 / F1 (`evaluate_wheel_coverage`) | **0.8025** / **0.6190** |

The funnel is surfaced on [docs/samasa-indexes.html](../docs/samasa-indexes.html)
(header line «Покрытие пластинами (SC-H3, юнит A4): воронка 58 листьев → 26 со ссылкой → 26 с точной пластиной своего слова…» + per-leaf «◆ пластина» chips,
rendered by `build_samasa_indexes.py` from the taxonomy diagram links and manifest audit — the
committed page is generator output, guarded by `test_indexes_page.py`), and the 26 leaf SVGs are embedded into the live wheel ([docs/index.html](../docs/index.html), rebuilt via `samasacakra/build_samasacakra.py`).

## The 9 plates (unit A4)

Every plate renders the leaf's **own conspekt example word** (`ex` + vigraha
from `samasacakra-taxonomy.json` — the same word the wheel card carries; the
taxonomy-link soft audit therefore passes). All nine are two-member,
uncontested right-branching pairs; configs commit the analysis
(`II_START=1`, `trailing_hyphen: false` — complete finite forms), renders are
builder outputs (svg/html + headless-Edge png), label_x auto-placed off the
rendered band geometry (head member's left bracket + 6, calibrated against
the committed abhijñāna plate).

| Leaf | ex | vigraha | plate |
|---|---|---|---|
| dvitīyā-tatpuruṣa | grāmagataḥ | grāmaṃ gataḥ | [svg](../klammerdiagramm/klammerdiagramm-gramagata-example.svg) |
| tṛtīyā-tatpuruṣa | vākkalahaḥ | vāgbhiḥ kalahaḥ | [svg](../klammerdiagramm/klammerdiagramm-vakkalaha-example.svg) |
| caturthī-tatpuruṣa | yūpadāruḥ | yūpāya dāruḥ | [svg](../klammerdiagramm/klammerdiagramm-yupadaru-example.svg) |
| pañcamī-tatpuruṣa | caurabhayam | caurād bhayam | [svg](../klammerdiagramm/klammerdiagramm-caurabhaya-example.svg) |
| saptamī-tatpuruṣa | vanavāsaḥ | vane vāsaḥ | [svg](../klammerdiagramm/klammerdiagramm-vanavasa-example.svg) |
| nañ-tatpuruṣa | abrāhmaṇaḥ | na brāhmaṇaḥ | [svg](../klammerdiagramm/klammerdiagramm-nanabrahmana-example.svg) |
| aluk-coṭu | yudhiṣṭhiraḥ | yudhi sthiraḥ | [svg](../klammerdiagramm/klammerdiagramm-yudhisthira-example.svg) |
| upamāna-pūrvapada | meghaśyāmaḥ | megha iva śyāmaḥ | [svg](../klammerdiagramm/klammerdiagramm-meghasyama-example.svg) |
| taddhitārthe | pañcakapālaḥ | pañcasu kapāleṣu saṃskṛtaḥ | [svg](../klammerdiagramm/klammerdiagramm-pancakapala-example.svg) |

Generators (committed, idempotent): `scripts/build_a4_plates.py` (configs +
renders), `scripts/wire_a4_metadata.py` (taxonomy links + manifest rows +
coverage counters).

## Pack status and Q1 closeout

- **Withheld exact-word leaf entries (18):** the 9 Unit A4 entries (`grāmagataḥ` … `pañcakapālaḥ`) plus the 9 PR #95 exact-word leaf entries (`pūrvakāyaḥ`, `rājaputraḥ`, `kumbhakāraḥ`, `puruṣavyāghraḥ`, `saṃsārārṇavaḥ`, `pītāmbaraḥ`, `cakrapāṇiḥ`, `rāgādayaḥ`, `rāmakṛṣṇau`) are all registered in `teaching-pack/example_pack_manifest.json` as **withheld** awaiting MG pack review (`scope.coverage.rendered_examples = 38`: 19 approved + 19 withheld including `uddama-plate-historical`; `taxonomy_leaves_with_diagram_link = 26`).
- **Q1 & `evaluate_wheel_coverage()` resolved:** all 9 leaves previously listed in `taxonomy_link_audit.family_illustration_links` (`prathama`, `sasthi`, `upapada`, `madhyamapadalopin`, `upamita`, `rupaka`, `sasthyartha`, `adi`, `itaretara`) already carry exact-word SVGs in `samasacakra/samasacakra-taxonomy.json` since PR #95 (`madhyamapadalopin` keeps `abhijnanasakuntalam` as a secondary gallery plate alongside its primary exact-word `sakapriyaparthivah` plate). `taxonomy_link_audit.family_illustration_links` is reconciled to `[]` (`0` remaining), `unresolved.Q1` is marked resolved, `teaching-pack/EXAMPLE_PACK.md` is regenerated via `--render-md`, `evaluate_wheel_coverage()` now reads `max(len(taxonomy_link_audit.family_illustration_links), scope.coverage.family_illustration_links)` (tested in `scripts/test_eval_samasachakram.py`), and `scripts/check_example_pack.py` passes (`0` failures, `0` findings).
