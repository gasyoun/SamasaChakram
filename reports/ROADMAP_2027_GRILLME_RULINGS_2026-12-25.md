# SamasaChakram · Решения `/grillme` по дорожной карте 2027 (25-12-2026)

_Created: 25-12-2026 · База: `origin/main` `de59f36` (post-PR `#251`) · Режим: интерактивное голосование (7 вопросов, 7 решений МГ)_

Документ фиксирует результаты аудита [`docs/ROADMAP_2026_2027.md`](../docs/ROADMAP_2026_2027.md) и семь интерактивных решений МГ от `25-12-2026`.

## Что было устаревшим в дорожной карте на `de59f36`

1. Дата/снимок оставались `24-12-2026` и помечали P3 (вес `docs/index.html` `606 KB`, единая навигация) как открытый, хотя `PR #245` урезал `docs/index.html` `585 KB → 229 KB` (`-61%`) и внедрил `samasacakra/topnav.py` на 11 страницах.
2. Раздел `M3` не отражал раннюю подготовку из `PR #247` (`M3_SUBTYPE_REGISTRY_2026-12-25.md`, `16` готовых кандидатов vs `48` недостающих, 4-шаговая схема, прототип `#t6`).
3. Провенанс обрывался на `6f8155e` (`24-12-2026`) — не были отражены `PR #241`–`#251` и два открытых инфраструктурных дефекта (`#3` защита ветки `main`, `#6` пин `actions/checkout` в шаблоне `Uprava`).
4. Не имели строки на карте: ратификация пилота реестра задач (`16/16`, `PROVEN WITH GUARDRAILS`), два старых остатка GTD (`ZSN`, `ZSW` от `17-12-2026`), `DIDACTICS_BACKLOG.md` `#1/#3/#4/#5`, `sanskrit-util`-перенос и устаревшая пометка `yatha` как `withheld` в `reports/M3_SUBTYPE_REGISTRY_2026-12-25.md`.

## 7 принятых решений

| # | Тема | Источник | Принятое решение МГ | Действие |
|---:|---|---|---|---|
| 1 | Ворота тега `v2.0.0` (`M2`) | `ROADMAP_2026_2027.md` `M2.4`, `M2_4_DICTIONARY_DISAGREEMENTS_2026-12-25.md` | **Поставить тег `v2.0.0` сейчас как пилотный релиз**; внешние `W2.2` и `W0.4` отслеживать как патчи 2027 (`v2.0.1`). | МГ ставит тег `v2.0.0` на merge-коммит в `main` после слияния этого PR (команда ниже). |
| 2 | Правило входа в `M3` | `ROADMAP_2026_2027.md` `M3`, `PR #247`, `M3_SUBTYPE_REGISTRY_2026-12-25.md` | Записать `PR #247` как **pre-M3 подготовку**, сохранить `v2.0.0` как ворота для PR интерфейса/банка `M3`, стартовать дни 4–30 сразу после тега `v2.0.0`. | Отражено в `M3` и принципах дорожной карты. |
| 3 | Источник `48` недостающих заданий `M3` | `M3_SUBTYPE_REGISTRY_2026-12-25.md`, `SAMASA_KNOWLEDGE_HUB.md` §4 | **Добывать `48` кандидатов сначала из проверенного золота поместья** (`Gita` 759, `Sangram P4` 120, `Scharf` 32, `MW`/`PW`); при нехватке проверенных локусов выпускать с явной меткой дефицита. | Отражено в `M3.1` и `M3_SUBTYPE_REGISTRY_2026-12-25.md`. |
| 4 | Норма `yasya` vs `yasya saḥ` и пометка `yatha` | `LEITAN_2027_M2_PLATE_REVIEW.md`, `M3_SUBTYPE_REGISTRY_2026-12-25.md` L34 | **Принять краткую форму `yasya` как каноническую** (`taxonomy`/`manifest`/SVG) с опциональной подсказкой `(saḥ)` в UI `Drumam`; **исправить устаревшую пометку `yatha`** в `M3_SUBTYPE_REGISTRY_2026-12-25.md`. | Пометка `yatha` исправлена этим PR; унификация строк `Drumam` — в рамках `M3`. |
| 5 | Управление: пилот задач и дефекты `#3`/`#6` | `W4_3_YEAR_RETRO_AND_M2_HANDOFF_2026-12-23.md` §3, `INFRA_DEFECTS_ANALYSIS_2026-12-25.md` | **Ратифицировать пилот реестра задач** с 3 правилами (`Part of #N`, `queued → claimed` + `assignee`, кросс-репо остаётся в `Uprava`) и вынести дефекты `#3` (required checks на `main`) + `#6` (пин в `Uprava`) в короткий pre-M3 трек гигиены. | Добавлен трек pre-M3 гигиены в `ROADMAP_2026_2027.md`. |
| 6 | Остатки GTD (`ZSN`/`ZSW`), `DIDACTICS_BACKLOG`, `CROSS_REPO_REUSE` | `Uprava/GTD_NEXT_ACTIONS.md`, `DIDACTICS_BACKLOG.md`, `CROSS_REPO_REUSE.md` | **Включить `ZSN`, `ZSW`, `?hints=socratic|yesno` и `DIDACTICS_BACKLOG` `#1`/`#3` в `M3` (`v2.1.0`)**; перенос на `sanskrit-util` и ссылки `klammerdiagramm → drumam` отложить в **`v2.2`/`2028`**. | Отражено в `M3` и разделе «Отложено на `v2.2`/2028». |
| 7 | Расписание `W5.1` Sitting A/B и `W5.2` `A75` | `ROADMAP_2026_2027.md` `W5.1`/`W5.2`, `PR #248` | **Немедленно проверить дедлайн `WSC 2027` (`1 янв` vs `1 фев`)**; `Sitting A` (`human×human` `N=50`, `SC-H8`, `SC-H10`) поставить на **январь–февраль 2027**, `Sitting B` (`SC-H4`, `SC-H9`) — **после `M3` `v2.1.0`**. | Отражено в `W5.1` и `W5.2`. |

## Очередь задач по итогам решений

| ID | Тип | Дата | Задача | Где |
|---|---|---|---|---|
| R27-1 | `@DO` (МГ) | 25-12-2026 | Поставить релизный тег `v2.0.0` на merge-коммит в `main` после слияния этого PR | `SamasaChakram` |
| R27-2 | `@DO` | 25-12-2026 | **Срочно (до 01-01-2027):** проверить дедлайн `WSC 2027 Sec. 19` (`1 янв` vs `1 фев`) для `A75` | `Uprava/papers/A75_samasachakram/` |
| R27-3 | `@DO` (pre-M3) | 25-12-2026 | Включить required checks на `main` (инфра-дефект `#3`: `Analyze (python)`, `Analyze (javascript-typescript)`, `scan`, changelog checks — не `Hub Frequency Gate`) | `SamasaChakram` branch protection |
| R27-4 | `@DO` (pre-M3, cross-repo) | 25-12-2026 | Поправить пины `actions/checkout` в `Uprava` `tools/secret_gate/secret-scan.workflow.yml` и переразвернуть (дефект `#6`) | `Uprava` (отдельный PR) |
| R27-5 | `@DO` (`M3` / `v2.1.0`) | 25-12-2026 | После тега `v2.0.0`: добрать `48` заданий из `Gita`/`Sangram P4`/`Scharf`/`MW`/`PW`, унифицировать краткую `yasya` (+ опц. `(saḥ)`), внедрить `?hints=socratic|yesno`, `DIDACTICS_BACKLOG #1/#3`, закрыть `ZSN` и `ZSW` | `SamasaChakram` Issues (пилот с 3 правилами) |
| R27-6 | `@WAITING` (`v2.0.1`) | 25-12-2026 | Внешняя сверка `W2.2`/`D-7` (Э. З. Лейтан) и `W0.4`/`YZD` (3 эталона с преподавателем) | внешние ревьюеры |
| R27-7 | `@DO` (Q1 2027) | 25-12-2026 | Провести `Sitting A` (янв–фев 2027) и `Sitting B` (после `v2.1.0`) для заполнения `tab:post-sitting-slots` в `A75` | `research/sittings/` + `Uprava` `A75` |

## Команда для тега `v2.0.0` (после слияния PR)

```bash
git fetch --tags --prune origin
git checkout --detach origin/main
git tag -l "v2.0.0"   # должно быть пусто
git tag -a v2.0.0 -m "SamasaChakram v2.0.0 — M2 Comparative Atlas pilot (58/58 plates, 174 choices, conspectus, dictionary links)"
git push origin v2.0.0
gh release create v2.0.0 --repo gasyoun/SamasaChakram --title "v2.0.0" --notes-file reports/ROADMAP_2027_GRILLME_RULINGS_2026-12-25.md
```

_Dr. Mārcis Gasūns_
