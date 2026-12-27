# W5.1 — Sitting A & Sitting B Offline Harnesses

_Created: 24-12-2026 · Status: **`PENDING_HUMAN_DATA`** (`human_responses_present: false`)_

Детерминированные офлайн-пакеты и скрипты подсчёта для двух человеческих проверок из [SAMASACHAKRAM_RESEARCH_AGENDA.md](../../docs/SAMASACHAKRAM_RESEARCH_AGENDA.md) §3B и [DATASHEET.md](../../samasacakra/DATASHEET.md) §6. **Человеческие ответы не сфабрикованы**: все колонки разметчиков и участников оставлены пустыми до реального проведения сессий.

## Пакеты (seed `20261224`, проверка: `python scripts/build_sitting_packs.py --check`)

| Файл | Сессия | Назначение и слепота | N |
|---|---|---|---:|
| `sitting_a_sc_h8_pack.tsv` | Sitting A | `SC-H8`: сохранение выравнивания и падежных ролей в *Klammerübersetzung* (цель κ ≥ 0.80) | 20 |
| `sitting_a_sc_h10_pack.tsv` | Sitting A | `SC-H10`: слепой лист для разметки скобок, `ghost_member` и `II_START` (скобки ≥ 0.80, нестабильные слои < 0.65) | 15 |
| `sitting_a_sc_h10_ref_anchors.tsv` | Sitting A | Справочные якоря `SC-H10` (**не показывать разметчикам**) | 15 |
| `sitting_a_hh_50_pack.tsv` | Sitting A | `DATASHEET §6`: слепой стратифицированный пакет по 4 классам для `human×human` κ/α | 50 |
| `sitting_a_hh_50_ref_anchors.tsv` | Sitting A | Опора куратора (`single_curator_reference`, **не показывать разметчикам**) | 50 |
| `sitting_b_sc_h4_items.tsv` + `sitting_b_sc_h4_responses.template.tsv` | Sitting B | `SC-H4`: каталог `m≥3`/`m≥4` для перекрёстной пробы (N ≥ 20 участников) + пустой шаблон | 12 / 0 |
| `sitting_b_sc_h9_items.tsv` + `sitting_b_sc_h9_responses.template.tsv` | Sitting B | `SC-H9`: маршрут `docs/route/` против алфавитного порядка (N ≥ 20 участников) + пустой шаблон | 12 / 0 |

Контрольные суммы и страты лежат в [`MANIFEST.json`](MANIFEST.json).

## Как запускать подсчёт

```bash
# Статус готовности (exit 0, без вымышленных метрик)
python scripts/score_sittings.py status

# Sitting A (после заполнения копий разметчиками A и B; пустые листы возвращают exit 2)
python scripts/score_sittings.py score-h8 --rater-a a_h8.tsv --rater-b b_h8.tsv
python scripts/score_sittings.py score-h10 --rater-a a_h10.tsv --rater-b b_h10.tsv
python scripts/score_sittings.py score-hh50 --rater-a a_hh50.tsv --rater-b b_hh50.tsv

# Sitting B (после заполнения шаблонов ответами участников)
python scripts/score_sittings.py score-h4 --responses h4_filled.tsv
python scripts/score_sittings.py score-h9 --responses h9_filled.tsv
```

Все коэффициенты κ/α считаются через `scripts/eval_cross_family_kappa.py`, доверительные интервалы — через `scripts/_stats.py` (`bootstrap_ci`, `wilson_ci`). Канал согласия явно маркируется как `human×human`.

## Benchmark Canary String (anti-contamination)

`SAMASACHAKRAM_CANARY_2026_12_25:7f4c9a2e-3b1d-4e8a-9c5f-a1b2c3d4e5f6`

_Dr. Mārcis Gasūns_
