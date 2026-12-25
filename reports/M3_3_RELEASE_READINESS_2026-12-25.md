# M3.3 · Готовность к выпуску `v2.1.0` — Drumam Trainer (25-12-2026)

_Created: 25-12-2026 · Branch: `feat/m3-3-advanced-zsn-zsw-2026-12-25` (base `origin/main` `5271b68`)_

Пакет готовности волны **M3** (`M3.1` → `M3.2` → `M3.3`) к выпуску **`v2.1.0`**. Фактический выпуск (`cut_release.py`, перевод карточек `mined_awaiting_review → approved`, тег **`v2.1.0`**) остаётся **за человеком (МГ)** согласно [дорожной карте](../docs/ROADMAP_2026_2027.md).

## 1. Состав волны M3

| Этап | PR / ветка | Итог |
|---|---|---|
| **M3.1** | [`PR #257`](https://github.com/gasyoun/SamasaChakram/pull/257) (`7496eff`) | `64/64` первичных заданий (`8 × 8`: `32 train + 16 next_day_review + 16 held_out_control`, дефицит `0`), `gṛhajātaḥ` вынесен в `advanced_candidates`, краткая норма `yasya`, `scripts/mine_m3_core8.py` + `scripts/test_m3_core8_bank.py` ([отчёт](M3_1_CORE8_MINING_2026-12-25.md)). |
| **M3.2** | [`PR #258`](https://github.com/gasyoun/SamasaChakram/pull/258) (`5271b68`) | 4-шаговый UI (`256` шагов), поэтапные скобки, Day 0/1/7 SRS в `localStorage` (`samasa_m3_srs_v1`), `?hints=socratic|yesno` (дефолт `socratic`), `CONTRAST_VIGRAHA` (`7` классов, `DIDACTICS_BACKLOG #1/#3`), фикс `sūryacandrou → sūryacandrau` в `trainer_data.js`, новый гейт `drumam/tests/m3_workflow.test.mjs` (`22` ворот CI). |
| **M3.3** | `feat/m3-3-advanced-zsn-zsw-2026-12-25` | Отделённый **Продвинутый режим** (`1` карантин + `6` сравнительных карточек без записи в основной SRS), видимая строка **«Издание и место»** (+ Cologne MW/PW ссылки через `m3SafeHref`) рядом с переводом-пропуском на всех `64/64` карточках, верификация закрытия **`ZSN`** и **`ZSW`**, пакет готовности к `v2.1.0`. |

## 2. Изоляция Продвинутого режима (`M3.3`)

Основной зачёт (`M3_CORE8_TASKS`, `64` задания: `32 + 16 + 16`) полностью отделён от вкладки **«Продвинутый · спорные (7)»** (`role === 'advanced'`):

- **Карантин (вне 64 заданий):** `m3-adv-dvitiya-001` (`gṛhajātaḥ`, спорный `acc.` vs `loc.`, `Yājñ. 2.181/182`, `MW L66552 / PW L36222`, Zaliznyak §193).
- **Сравнение альтернативных трактовок (6 ссылок без штрафа в основном зачёте):**
  1. `m3-dvitiya-004` (`aśvārūḍhaḥ`) — локативная альтернатива `aśve ārūḍhaḥ`.
  2. `m3-sasthi-003` (`agnivarṇaḥ`) — *bahuvrīhi*-чтение `mf(ā)n.` (`MW L1048`).
  3. `m3-sasthi-008` (`gajānīkam`) — омоним муж. рода *bahuvrīhi* `Gajānīka` (`MW L62427 / PW L34128`, `MBh. 7.7011`).
  4. `m3-itaretara-002` (`hastyaśvāḥ`) — форма *samāhāra* `hastyaśvam` (`R.`, `VarBṛS.`, `MW L262456 / PW L134334`).
  5. `m3-samahara-dv-006` (`aharniśam`) — адвербиальное употребление.
  6. `m3-yatha-006` (`yathābhāgam`) — раздельная запись `yathā bhāgam` в `BG 1.11`.
- **Гарантия изоляции:** ветка `if (role === 'advanced')` не вызывает `m3ScheduleReview` / `m3SaveSrs` (проверено автотестом в `drumam/tests/m3_workflow.test.mjs`). Из «Научного комментария» на основной карточке с альтернативами добавлен прямой переход **«Сравнить в Продвинутом режиме»** (после раскрытия комментария, без спойлера до ответа).

## 3. Цитаты, издание и место (`64/64`)

- `scripts/build_drumam.mjs` пробрасывает `edition`, `quote_scope` и `url` в `M3_CORE8_TASKS`.
- На всех `64/64` карточках в `docs/drumam/samasa_trainer.html` прямо под строкой **«Перевод с пропуском»** отображается строка **«Издание и место: `<edition>` · `<locus>`»** с безопасными ссылками `MW`/`PW` через `m3SafeHref`.
- Проверено автотестом: `0/64` пустых `edition`, `locus` или `ru_translation_with_blank`; `0` небезопасных URL вне `https://www.sanskrit-lexicon.uni-koeln.de/`.

## 4. Статус остатков GTD `ZSN` и `ZSW`

Оба остатка **закрыты ранее (`23-12-2026`, `CHANGELOG.md` `[1.1.0]`) и повторно подтверждены на `origin/main` `5271b68`**:

- **`ZSN` (`NUMERAL_BV_BODY_PARTS`):** в `drumam/src/drumam.js` (стр. 2163–2182) список расширен на `parṇa/parṇā`, `śṛṅga/śṛṅgā`, `ratha/rathā` (`ekaparṇā`, `triśṛṅga`, `daśarathaḥ`) с `firstMemberOf`-гардом против FP на `daśarathaputraḥ`.
- **`ZSW` (`scripts/hint_coverage_dashboard.mjs`):** хардкод `15-12-2026` убран; дата выводится из `git log -1` или `--date DD-MM-YYYY`, а `--check` проверяет единственный файл отчёта по байтам. Живой прогон: `hint-coverage gate: reports/DRUMAM_HINT_COVERAGE_23-12-2026.md byte-current (14 nodes, 1354 steps, 71.0% coverage)`.

## 5. Размеры и проверки (`M3.3`)

- `docs/drumam/index.html`: **`467,987` UTF-8 B** (лимит `500,000`).
- `docs/drumam/samasa_trainer.html`: **`291,333` UTF-8 B** (лимит `500,000`).
- `drumam/tests/m3_workflow.test.mjs`: `64 tasks, 256 steps, 7 advanced [1 quarantined + 6 comparison], 64/64 edition+locus, SRS Day 0/1/7, socratic/yesno, 7 contrast vigrahas`.
- `drumam/tests/trainer.test.mjs`: `94 entries, trainer integrity: OK`.
- `drumam/tests/clickthrough.test.mjs`: `201/201` Leitan-anchored + `3/3` editorial, **`0` harmful of `819` hinted** (`3,060` states, `204` words).
- `scripts/hint_coverage_dashboard.mjs --check`: `byte-current (14 nodes, 1354 steps, 71.0% coverage)`.
- `scripts/run_all_checks.py` + `scripts/check_repo_truth.py`: `21/22` в параллельном прогоне + `[22/22] check_repo_truth.py` `PASS` сразу после создания этого отчёта (`148 passed` pytest, `201/201` clickthrough, `0` harmful hints, `94` trainer entries, `1032` attested splits, `256/256` M3 steps, `118 local links OK`).

## 6. Открытые хвосты и чек-лист МГ до тега `v2.1.0`

- **Отложенный технический хвост (`v2.1.1`):** в `drumam/src/drumam.js` (стр. 472, 531, 1468) и связанных экспортах (`data/csl_mw_headwords.json`, `data/systema_samasa_pack.json`, `reports/leitan_mw_exchange_report.*`) ещё сохраняется историческая опечатка `sūryacandrou` (в `trainer_data.js` исправлена в M3.2). Также в `scripts/mine_m3_core8.py` стр. 807 остаётся пометка о M3.2. Не менялось в M3.3, чтобы не затрагивать канонические экспорты за рамками тренажёра.
- **Чек-лист МГ для выпуска `v2.1.0`:**
  1. [ ] Научно-редакторское одобрение **`64`** карточек (`review.status`: `mined_awaiting_review → approved`) — особое внимание к `agnivarṇaḥ`, `gajānīkam`, `hastyaśvāḥ`, `aśvārūḍhaḥ`, `aharniśam`, `yathābhāgam` и статусу карантина `gṛhajātaḥ`.
  2. [ ] Технический или учебный прогон дней 21–22 / 28–29 плана M3 (фиксация первых попыток и помощи без смешения с отложенным контролем).
  3. [ ] Выпуск через `cut_release.py` (перенос `changelog_queue/` в `[2.1.0]`) и простановка тега **`v2.1.0`**.

_Dr. Mārcis Gasūns_
