# SC-H3 Wheel Coverage Funnel + 9 Leaf Plates (2026-12-16)

_Created: 16-12-2026 via plan unit A4 ([docs/plans/2026-12-16-samasachakram-next-implementation-plan.md](../docs/plans/2026-12-16-samasachakram-next-implementation-plan.md), revised by PR #178) · Owner: `gasyoun/SamasaChakram`_

## Funnel (acceptance met)

| Funnel stage | Value |
|---|---:|
| Taxonomy leaves (manifest denominator) | 58 |
| Leaves with an exact-word plate | **26** |
| Recall (`evaluate_wheel_coverage`) | **0.4483** ≥ 25/58 = 0.4310 |
| Family-illustration proxy links added by A4 | **0** |

The funnel is surfaced on [docs/samasa-indexes.html](../samasa-indexes.html)
(header line «Покрытие пластинами: 26 из 58» + per-leaf «◆ пластина» chips,
rendered by `build_samasa_indexes.py` from the taxonomy diagram links — the
committed page is generator output, guarded by `test_indexes_page.py`).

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

## Pack status and the open editorial question

The 9 manifest entries are registered **withheld** — "awaiting MG pack
review" (the analyses are the leaves' own conspekt vigrahas, already shipped
via the W1.1 wave; MG approves/withholds per entry — these 9 join the A6
review sheet). `scope.coverage`: rendered_examples 29 = 29 manifest rows,
taxonomy_leaves_with_diagram_link 26.

**Pre-existing red (not this unit):** `scripts/check_example_pack.py`
currently fails on pristine `main` too — `taxonomy_link_audit` records 9
family-illustration links while `scope.coverage.family_illustration_links`
says 0 (manifest «Recorded, not corrected — editorial question for MG»,
unresolved Q1). This PR does not change either number. The eval's
precision == 1.0000 rests on the manifest counters as they stand; if MG
rules the 9 stale pointers are family illustrations, the counter moves to 9
and the wheel precision recomputes to (26−9)/26 — MG's Q1 call, parked for
the A6 review sheet.
