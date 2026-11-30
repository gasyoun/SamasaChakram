# Changelog — SamasaChakram

Dates are `DD-MM-YYYY` per the house convention.

_Created: 16-07-2026 · Last updated: 30-11-2026_

## [Unreleased]
<!-- entries land in changelog_queue/ -- appended via tools/changelog_queue_consume.py, consumed by cut_release.py at release-cut (H3355); direct bullets here are hook-blocked -->

## [0.7.6] - 2026-11-30

- H8573: five-lesson pilot (rāja-bhāryā, nested dvandva, rāmeśvaraḥ, prathamā / ekadeśin, kevala-samāsa) + web paragraph index with permanent § anchors, generated from pilot_data.json; wheel gains stable clockwise leaf numbers in their own layer, a one-legend corpus-share layer (traffic-light / hatch / outline, bands ≥5% · 1–<5% · <1% · no comparable share) published only on exact Table-5 tag matches, a separate kevala-samāsa entry beside the wheel, and stable-id card routing (#k=<id>, legacy ekadeśin resolved); automated acceptance in samasacakra/check_pilot.py (223 checks). [Evidence](../reports/H8573_PILOT_DELIVERY.md).
- Embedded samāsa quiz in the wheel: the «Квиз» legend button opens a modal self-check built from the same generated `META` as the wheel cards — mode «определи класс» (example + RU gloss → one of four classes) and mode «виграха → пример» (vigraha → the matching compound, distractors from other classes), four shuffled options, immediate verdict, score, and a `#k=<id>` link that jumps to the answered leaf. No second question bank; taxonomy and quiz cannot drift. Generated into both `samasacakra/samasacakra-wheel.html` and `docs/index.html` by `build_samasacakra.py`; fail-closed acceptance in `samasacakra/check_quiz.py` (markers in both pages, 58+ playable leaves, unique examples, every answer id resolving to a wheel segment); browser smoke: open, answer, switch mode, reveal leaf, next question — 0 console errors.
- README переписан на русском как главная страница: правдивые числа (4 класса, 9 семейств, 58 подтипов, 17 лепестков с диаграммами при 18 адресах SVG, 260 проверок), новый порядок «сначала преподаватель и ученик, затем разработчик», три проверяемых бейджа и SVG-заголовок `assets/readme/hero.svg` с мотивом колеса; добавлены глоссарий `CONTEXT.md` и перенесённые с ветки `design/drumam-wheel` ADR 0001/0002. Приёмка: `check_pilot.py` 260/260, `check_quiz.py` PASS, `check_example_pack.py` 0 hard failures, все 39 внутренних ссылок разрешаются.
- Колесо: текстовый блок переехал из верхней части страницы в правую панель под карточку; добавлена ссылка на репозиторий иконкой GitHub. Все подписи классов и семейств стали радиальными единого кегля, длинные названия переносятся (`vyadhi-`/`karaṇa` и др.); внешнее кольцо удлинено до R3b=500, чтобы `upamāna-pūrvapada` влезало без уменьшения шрифта; dvandva и avyayībhāva получили родственную тёплую палитру. Корпусный слой окрашивается интенсивным оттенком базового цвета класса, а шкала пересмотрена: ≥20% / 10–<20% / 5–<10% / 1–<5% вместо ≥5% / 1–<5% / <1%; пустая полоса <1% убрана, решение записано в ADR 0003. Приёмка: `check_pilot.py` 260/260, `check_quiz.py` PASS, `check_example_pack.py` 0 hard failures; визуальная проверка в браузере: панель справа, светофор показывает насыщенные оттенки базовых цветов, пять состояний легенды.
- Колесо: три ряда подписей получили имена и разрядность по ряду — классы 20 px, семейства 19 px, лепестки 18 px; внутри ряда кегль один, исключений для отдельных примеров нет (dvandva-лепестки снова 18 px, как остальные 56). Подпись `dvandva` убрана из ближайшего к центру ряда (дуга двух лепестков слишком узкая), но класс по-прежнему назван в ряду семейств — там же, где «значения по Пан. 2.1.6»; сегмент и карточка остались. Слоговые переносы подписей семейств по дуге (из предыдущих правок) сохранены. Начальный наклон колеса: лепесток № 1 `prathamā / ekadeśin` лежит на левом экваторе (`rotate(-93.1034 560 560)`); двойной клик возвращает к этому наклону, а не к нулю. Курсив стал настоящим: добавлен поднабор Charis 7.000 Italic (`charis-klammer-italic-subset.woff2`, тот же OFL и то же переименование в «Klammer Serif»), встроенный в колесо, страницу Pages и постер; `<em>`, `.vig`, `.note.est`, `.fam` больше не получают синтетический наклон. Проверки: `check_pilot.py` 264/264 (новые маркеры кегля, наклона и italic-начертания), `check_quiz.py` PASS, `check_example_pack.py` 0 отказов; визуальная проверка в браузере: № 1 слева на экваторе, курсив в карточке семейства `avyayībhāva` — подлинный.
- Исправления по отзыву: подписи классов и семейств идут по дуге ободка через `textPath` (13 невидимых дуг, 26 текстов IAST + деванагари), единый кегль сохранён; правило `svg { width:100% }` сужено до `#wheelbox svg`, поэтому иконка GitHub в панели больше не растягивается и горизонтальный скролл ушёл; колесо ограничено `max-width:calc(100vh - 40px)` и полностью влезает в экран. Приёмка: `check_pilot.py` 260/260, `check_quiz.py` PASS.
- Кегль лепестков по рядам: `prathamā / ekadeśin` (tatpuruṣa/vibhakti) и «особые татпуруши» (tatpurusa/tp-special) увеличен с 14.5 до 18; все лепестки avyayībhāva — вдвое, до 29, с слоговыми переносами для `arthābhāva` и `śabda-prādurbhāva`, чтобы не выходить за обод. Узкие семейства `vyadhikaraṇa` и `dvandva` получили дуговые подписи по слогам (`vya/adhi/karana`, `dvan/dva`). Приёмка: `check_pilot.py` 260/260, `check_quiz.py` PASS, визуальная проверка: горизонтального скролла нет.
- Отменены рядовые кегли лепестков: все 58 подписей внешнего кольца теперь одного размера 18 (вместо 14.5 / 18 / 29 по рядам). Слоговые переносы `vyadhikaraṇa` → vya/adhi/karana и `dvandva` → dvan/dva на дуговых подписях семейств сохранены. Приёмка: `check_pilot.py` 260/260, `check_quiz.py` PASS; в браузере у всех 58 видимых лепестков Computed fontSize = 18px, горизонтального скролла нет.
- Подписи семейств перенесены по слогам на дуги: «значения / по Пан. 2.1.6», `vibhakti / -tatpuruṣa`, «особые / татпуруши», `samānādhi / -karaṇa`, `vya- / dhi- / karaṇa`, «особые / бахуврихи», `dvan / -dva`. Первая строка теперь наружная (у dvandva `dvan` на радиусе 248.6, `-dva` на 231.4). Листья dvandva — 19 px, между заголовком dvandva (20) и rūpaka (18); остальные 56 листьев — 18 px. Приёмка: `check_pilot.py` 260/260, `check_quiz.py` PASS.
- Порядок строк дуговых подписей зависит от половины колеса: на нижней половине первая строка идёт по внутренней дуге (vyadhikaraṇa: 222.75 → 240 → 257.25), на верхней — по внешней (dvandva: `dvan` 248.625, `-dva` 231.375). Так любые переносы читаются сверху вниз, а не «сзади». Приёмка: `check_pilot.py` 260/260, `check_quiz.py` PASS.
- Колесо: начальный наклон запечён в геометрию (`eff()` внутри `pol()`), а не в поворот группы `<g id="wheel">`. Из-за прежнего group-transform подпись лепестка № 1 `prathamā / ekadeśin` и слово `samāsa cakra` в центре лежали на боку; теперь подписи переориентированы в новых позициях и читаются прямо, центр остаётся горизонтальным, двойной клик возвращает к исходному положению после перетаскивания. Угол чтения дуговых подписей (`arc_label_path`, `emit_arc_label`) и радиальных подписей/номеров считается от эффективного угла — двойного сдвига нет. Карточки: деванагари больше не перемешано с транслитериацией — сначала IAST-пример, IAST-виграха и русский перевод, затем `पूर्वकायः` / `पूर्वं कायस्य` отдельным блоком под переводом; то же во всех карточках и в квизе (деванагари на отдельной строке). Приёмка: `check_pilot.py` 265/265 (проверка угла первой дуги, прямого центра, порядка карточки), `check_quiz.py` PASS, `check_top1000.py` PASS; визуальная проверка в браузере: подпись № 1 `rotate(0.0 …)`, у центра и группы нет transform, в карточке № 1 деванагари идёт после «передняя [часть] тела».
- Карточка: деванагари примеров и виграхи выведена в одну строку через « / » под русским переводом и увеличена вдвое (1.8rem вместо .92rem); в квизе деванагари остаётся на отдельной строке. Вместо «право-налево» везде в таксономии, пилоте и страницах пишется «справа-налево» (по согласованию с MG). Печатный постер A2 временно убран: удалены `samasacakra-poster.html/.pdf/-preview.png`, секция POSTER EXPORT генератора и ссылки на постер в README/.ai_state; исторические записи CHANGELOG и отчёта пилота остаются как история. Приёмка: `check_pilot.py` 267/267 (новые маркеры строки деванагари, кегля и направления), `check_quiz.py` PASS, `check_top1000.py` PASS; в браузере: строка `पूर्वकायः / पूर्वं कायस्य` шириной 214 px в панели 325 px, направление «справа-налево».
- OpenSSF Scorecard hardening: top-level workflow token permissions are now read-only in `dependabot-auto-merge.yml` (the two write scopes moved to the job), and both previously unpinned third-party actions are pinned to full commit SHAs (`dependabot/fetch-metadata` v3, the reusable `gasyoun/.github` scorecard workflow). Added `codeql.yml` (Python CodeQL on push/PR/weekly) for the SAST check and `pytest.yml` ("Run Python tests", pinned pytest 9.1.1 + indic-transliteration 2.3.82) so every PR carries a named test check-run. Local acceptance: all 27 committed tests pass, all workflow YAML parses, every pinned SHA resolves on GitHub; a first CI run exposed the unpinned `indic_transliteration` import and it is now pinned too. Added `CONTRIBUTING.md` (English + RU) documenting the PR process, required checks and contribution requirements, and `docs/CII_BADGE_EVIDENCE.md` — a criterion-by-criterion evidence worksheet for the OpenSSF Best Practices passing badge.
- OpenSSF Scorecard Pinned-Dependencies (7 → 10 target): the pytest check-run now installs from `requirements-test.txt` with `--require-hashes` instead of plain version pins. The lock covers the full transitive closure (23 packages, every PyPI SHA-256) and was verified with `pip install --dry-run --require-hashes --ignore-installed` plus the 27-test suite.
# H8638 — публичная страница «Указатели: классификация и материалы»
- Новая генерируемая страница `docs/samasa-indexes.html`
  (`samasacakra/build_samasa_indexes.py`, stdlib, детерминированная): два
  равноправных указателя — классификация (ровно 4 класса / 9 семейств /
  58 лепестков из `samasacakra-taxonomy.json` + kevala вне счёта) и 13
  опубликованных материалов (колесо, 5 уроков, §§, галерея, дерево и тренажёр
  Drumam, drills kosha, конспект DOCX, метод справа-налево).
- Каждый тип ↔ материал связан двусторонним чипом из одной модели улик (59
  связей): «◆ пример» — доказана конкретным примером подтипа (урок, §
  конспекта, пластина из поля `diagram` таксономии), «◇ уровень класса» —
  покрытие класса целиком по письменному источнику; отношение D1
  (двигу ↔ кармадхараи) показано на обоих семействах как семейство-уровневое,
  отдельно от примеров подтипов.
- Колесо: в панель добавлен вход «Указатели» (`#indexchip`) рядом с
  kevala-чипом, все существующие элементы навигации сохранены; выходы
  пересобраны генератором (SVG/HTML + `docs/index.html`).
- Гейт `samasacakra/top1000/tests/test_indexes_page.py` (16 тестов): канарка
  «страница == свежий рендер», уникальность якорей и разрешимость всех
  внутренних ссылок, полнота таксономии 4/9/58, взаимность всех связей в обе
  стороны по data-атрибутам чипов, allowlist опубликованных целей (§-якоря
  на paragrafy, файлы пластин и уроков на диске, data-id паритет с колесом),
  сохранность навигации колеса.
- Правдивость: из указателей убита мёртвая ссылка на «квиз csl-guides» —
  страница 404 и контента `samasa` в `sanskrit-lexicon/csl-guides` нет
  (проверено 27-11-2026); строка в `docs/SAMASA_KNOWLEDGE_HUB.md` §2
  помечена удалённой с датой; `docs/llms.txt` исправлен («10 families» →
  «9 families»); страница добавлена в оба `llms.txt` и карту README.
# Nightly bug hunt 28-11-2026 (report-only, no HIGH)
- Ночной багхант всей кодовой базы на `origin/main` @ `72fce6f`: 0 HIGH,
  4 MEDIUM, 6 LOW — отчёт [BUGHUNT-FINDINGS-SamasaChakram-28.11.2026.md](../BUGHUNT-FINDINGS-SamasaChakram-28.11.2026.md). Главное: 8 чисто кириллических заголовков конспекта схлопываются в дублирующий пустой якорь `id="sec-"` на опубликованном указателе § (`build_pilot.py`); `_measure` и валидация `II_START` в `build_klammerdiagramm.py` падают сырым `KeyError`/`IndexError` на краевых конфигах; перезапуск чанка `top1000/chunked.py` молча перезаписывает предсказания (append + last-wins). Автофикс не запускался — по регламенту правятся только HIGH. Приёмка зелёная: pytest 43/43, check_pilot 267/267, check_quiz PASS, check_example_pack 0 отказов, check_historical_plate PASS, check_top1000/check_rules PASS, перегенерация трёх билдеров байт-в-байт.
# H8606 — отдельная страница по частотности сложных слов
- Новая публичная страница [/chastotnosti/](../docs/chastotnosti/index.html) и детерминированный генератор `samasacakra/build_frequency.py`: пять измеренных долей таблицы 5 Kulkarni & Kumar (26 097 / 40,56 %, 7 909 / 12,29 %, 4 113 / 6,39 %, 3 801 / 5,9 %, 2 782 / 4,32 %, выборка ≈64 000) с полосами ≥20 / 10–<20 / 5–<10 / 1–<5 % по ADR 0003 и правилом точного совпадения метки по ADR 0002; оценки § 14 вынесены в отдельный блок без полосы, цвета и ранга; другие источники (DCS 401 478 пар без метки типа, UoHyd ≈32 000, `compounds.txt` 12 609 строк, Гита 759 / Sangram 120, диссертация найдена, но без токенной разметки) и их ограничения читаются из [`docs/SAMASA_KNOWLEDGE_HUB.md`](../docs/SAMASA_KNOWLEDGE_HUB.md); явный блок «чего мы не знаем». Нового банка чисел нет: конфигурация страницы лежит в `pilot_data.json`, ручная правка HTML запрещена.Fail-closed приёмка `samasacakra/check_frequency.py` 88/88: все пять чисел и оценки сверены с `pilot_data.json`, полосы страницы сверены с сегментами колеса, ссылки ADR/хаб/resolve разрешаются, повторный прогон генератора байт-в-байт; `check_pilot.py` 267/267. Хаб получил ссылку на страницу.
## [0.7.4] - 2026-11-18
### Added — 24-09-2026 · H5278 Jev choice probe over the samāsa subtypes

- `samasacakra/samasa_subtype_jev_choice_probe.py` — choice probe of all 58
  taxonomy leaf subtypes on the 18 gold gallery compounds (state = leak-free
  compound + glosses + context; one question per compound; dry-run default,
  live `--run`, ×3 retry; transport reused from Uprava `jev_probe.py`,
  H5275).
- `samasacakra/jev-subtype-choice-results.json` — raw per-compound
  predictions, confidences, probabilities, usage and cost ($0.0034 total).
- `JEV_SAMASA_SUBTYPE_CHOICE_PROBE_24-09-2026.md` — dated note: 61.1 %
  leaf accuracy at n = 18 → DEFER verdict; perfect confidence separation
  (all hits conf ≥ 0.60, all misses < 0.60) recorded as a gated-classifier
  lead; full per-subtype confusion table.

## [0.7.3] - 2026-07-16

### Fixed — 16-07-2026 · the published wheel was inert: no rotation, no click

- **Click did nothing.** `pointerdown` called `svg.setPointerCapture(ev.pointerId)`, and a
  captured pointer makes the browser retarget the compatibility mouse events — `click`
  included — to the capture element. The click handler read `ev.target.closest('.seg')`,
  which from the `<svg>` itself is always `null`, so every real click bailed out one line in.
  The segment is now remembered at `pointerdown` (before capture can retarget anything) and
  the panel is filled on `pointerup`; the `click` listener is gone.
- **Drag did not rotate.** `pointermove`/`pointerup` were bound to the `<svg>` and so depended
  on capture-on-an-SVG-element delivering moves — which it does not do everywhere. Both are
  now bound to `window`, so the drag survives a failed or unsupported capture and a pointer
  that leaves the wheel; `setPointerCapture` is wrapped in `try/catch` and `pointercancel`
  releases the drag.
- Tap-vs-drag is now measured in pixels travelled (≤4 px = tap) instead of degrees swept,
  which near the hub crossed the old 3° threshold on an ordinary click.

## [0.7.2] - 2026-07-16

### Changed — 16-07-2026 · README brought current

- The stale 11-07 placeholder bottom half («that work has not started yet», empty-repo
  contents table, "no .ai_state") replaced with the live state: provenance & rulings
  section, the H1010→H1036 status chain, the @WAITING-on-Leitan note, and corrected
  counts (19 drawn plates, 18 diagram-bearing leaves, poster + Pages rows).

## [0.7.1] - 2026-07-16

### Added / Fixed — 16-07-2026 · H1025 · exact-match plates for the D-vote leaves

- The four resolved D-vote leaves still without a diagram now get a **purpose-drawn** plate
  from their own vigraha (new files under `klammerdiagramm/`, svg + html + png + json):
  **D1** `samāhāre` (dvigu) → `tribhuvanam`, **D3** `ekadeśin` → `rājadantaḥ` and
  `X-antara` → `vanāntaram`, **D6** `viśeṣaṇobhayapada` → `śītoṣṇam` — three exceptionless /
  class-wins directed pairs and one numeral-first pair.
- **Fixed:** the `samāhāra`-dvandva leaf still pointed at `sitosnasukhaduhkhadah` (a 5-member
  itaretara-dvandva-of-dvandvas — the wrong construction for a *samāhāra* leaf), replaced with
  its own `pāṇipādamukham` (one flat collective band). Every D-vote leaf now shows its **own**
  example; the multi-diagram `madhyamapadalopin` panel (v0.6.0) and the Pages page (v0.7.0)
  pick the plates up on rebuild.

## [0.7.0] - 2026-07-16

### Added — 16-07-2026 · H1036 · the wheel live on GitHub Pages

- **[gasyoun.github.io/SamasaChakram](https://gasyoun.github.io/SamasaChakram/)** — the
  interactive wheel published; the generator now also emits `docs/index.html` (the same
  self-contained page + SEO/OG head, RU) and `docs/.nojekyll`, so every rebuild refreshes
  the live page on push. Pages source: `main:/docs`.

## [0.6.0] - 2026-07-16

### Added — 16-07-2026 · H1030 · the remaining gallery compounds wired into wheel leaves

- Five more placements, construction-matched: **ṣaṣṭhyartha-bahuvrīhi** → *uddāma…svabhāvā-*
  (the flagship: «чья природа — Луна…», the same whose-X-is-Y build as pītāmbaraḥ);
  **ṣaṣṭhī-tatpuruṣa** → *śaṅkha-bherī-nāda-…-nagaram* (its nāda/ghoṣa genitive binds);
  **upamita** → *śaṅkha-cakra-gadā-pāṇi-caraṇa-kamala-sevā* (caraṇa-kamala inside);
  **rūpaka** → *yathā-vidhi-…-pāda-padma-pūjā-phalam* (pāda-padma inside);
  **madhyamapadalopin** gains *abhijñāna-śākuntalam* as a SECOND diagram (the title's
  conventional analysis: abhijñāna-[smṛtā]-śākuntala) — panels now support diagram lists.
  13 diagram-bearing leaves; **all 12 drawn gallery compounds are reachable from the wheel.**

## [0.5.0] - 2026-07-16

### Added — 16-07-2026 · H1026 · per-leaf gallery links (the last v2-queue item)

- Eight more leaves embed their Klammerdiagramm in the click panel via the H1020
  mechanism (inline currentColor SVG, theme-aware): appositional → *rāja-ṛṣi-vaṃśaḥ*,
  loc-bahuvrīhi → *cakrapāṇi…phalam*, dvigu-uttarapade → *pañca-gava-dhanaḥ*, yathā →
  *yathā-śakti…bhāgī*, X-ādi → *janma-roga-maraṇa-ādiḥ*, itaretara →
  *hasti-aśva-ratha-ghoṣaḥ*, samāhāra + upapada → *śīta-uṣṇa-sukha-duḥkha-dāḥ* —
  nine diagram-bearing leaves total with H1020's ghost-member. Every leaf panel now also
  carries a «Галерея разобранных композитов →» link to
  [klammerdiagramm-worked-examples.md](https://github.com/gasyoun/SamasaChakram/blob/main/klammerdiagramm-worked-examples.md).
  The wheel-v2 queue is now empty.

## [0.4.0] - 2026-07-16

### Added — 16-07-2026 · H1021 · print/poster export (A2 single sheet)

- [`samasacakra/samasacakra-poster.pdf`](https://github.com/gasyoun/SamasaChakram/blob/main/samasacakra/samasacakra-poster.pdf)
  (+ source `samasacakra-poster.html`, PNG preview) — A2 portrait (420×594 mm), one sheet,
  emitted by the same generator from the same taxonomy: dual-script title, the IAST wheel
  full-width, four class columns (pradhāna + MG structure rule per class, family subheads)
  carrying the complete 58-subtype index — term, example in IAST **and** Devanāgarī, RU
  gloss. `@page`-pinned size, fonts embedded from the two OFL-renamed subsets, printed via
  headless Edge `--print-to-pdf` (house single-sheet pattern). First cut spilled to two
  pages and mis-flowed the index across class headers — both fixed before shipping
  (overflow clamp; per-class columns instead of free column flow).

## [0.3.1] - 2026-07-16

### Added — 16-07-2026 · H1020 · Klammerdiagramm in the wheel's detail panel

- The [samāsa-cakra wheel](https://github.com/gasyoun/SamasaChakram/blob/main/samasacakra/samasacakra-wheel.html)
  detail panel can now show a leaf's **Klammerdiagramm** below its text. A leaf carries an
  optional `"diagram"` field naming a plate SVG in `../klammerdiagramm/`; the generator inlines
  it (the plates are fully `currentColor`, so they inherit the panel's theme ink, and the page
  already embeds Klammer Serif). **Piloted on `madhyamapadalopin`** — clicking it now shows the
  D4 ghost-member notation `śāka-[priya]-pārthivaḥ` as a bracket diagram, where the elided
  `[priya]` visibly carries no bar. Composes with the v0.3.0 Devanāgarī layer (panel shows the
  Devanāgarī twin above the diagram). Verified light + dark. The static
  `samasacakra-wheel.svg`/`.png` are unchanged (the diagram lives only in the interactive panel).

## [0.3.0] - 2026-07-16

### Added — 16-07-2026 · H1017 · Devanāgarī label layer on the wheel

- **IAST ⇄ देवनागरी toggle**: every Sanskrit label on the wheel (hub, classes, families,
  all 58 leaves) carries a Devanāgarī twin, generated by `indic_transliteration` at build
  time; Russian/mixed labels stay as-is; the click panel now shows the example compound in
  both scripts. Embedded font: [`samasacakra/noto-deva-klammer-subset.woff2`](https://github.com/gasyoun/SamasaChakram/blob/main/samasacakra/noto-deva-klammer-subset.woff2)
  (26.8 KB subset of Noto Serif Devanagari, wght 400 instanced, full shaping features
  kept — conjuncts verified in render; family renamed "Klammer Deva" per the OFL recipe,
  licence bundled as [`OFL-NotoSerifDevanagari.txt`](https://github.com/gasyoun/SamasaChakram/blob/main/samasacakra/OFL-NotoSerifDevanagari.txt),
  provenance [`make_deva_subset.py`](https://github.com/gasyoun/SamasaChakram/blob/main/samasacakra/make_deva_subset.py)).
  Standalone SVG stays IAST-default with the Devanāgarī layer present but hidden.

## [0.2.1] - 2026-07-16

### Fixed — 16-07-2026 · D4 crosswalk-table consistency

- [`KLAMMERDIAGRAMM_LEITAN_SAMASA_COMPARISON.md`](https://github.com/gasyoun/SamasaChakram/blob/main/KLAMMERDIAGRAMM_LEITAN_SAMASA_COMPARISON.md)
  §2 coverage crosswalk still carried the pre-vote `🟨` snapshot for D1–D4, contradicting §4
  where all six are resolved. Flipped the five stale rows to ✅ and, for **D4**, corrected the
  substance: it framed the vote as "elided member has no bar" (the rejected footnote-only
  reading), whereas the actual **reject** («одной только сноски недостаточно») *restores* the
  elided member as an editorial ghost `śāka-[priya]-pārthivaḥ` (word line, no bar) — the
  `"ghosts"` generator key, gallery §11. The ghost-member notation itself was already built
  and migrated (claude-config v0.1.31 → v0.1.0 here); this only aligns the §2 table + bottom line.

## [0.2.0] - 2026-07-16

### Added — 16-07-2026 · H1016 · the samāsa-cakra wheel itself

- [`samasacakra/`](https://github.com/gasyoun/SamasaChakram/tree/main/samasacakra) — the
  repo's eponymous deliverable: a rotatable radial classification chart of the compound
  system. 4 classes (validated 4-hue categorical palette, light+dark both
  script-validated) · 10 families · 58 leaf subtypes, each with a canonical example from
  the Leitan conspectus; MG rulings annotated (right-to-left law, dvandva flat, D1–D6).
  Interactive HTML: embedded Klammer Serif, drag-to-rotate, click → vigraha + RU gloss
  panel, hover highlight, theme-aware. Generator + taxonomy JSON committed; PNG raster in
  the README.

## [0.1.0] - 2026-07-16

### Added — 16-07-2026 · H1010 · the samāsa programme consolidated here

- Migrated from claude-config (v0.1.31 state): the `/klammerdiagramm` generator with the
  OFL-renamed Charis 7.000 subset and the printed reference plate; the eleven-compound
  illustrated gallery; the shared right-to-left reading method with all MG rulings
  (samāsa direction · dvandva flat · avyayībhāva · D1–D6 of the Leitan crosswalk incl.
  the corrected D4 ghost-member notation); the H982 Leitan comparison report; and the
  pinned Leitan conspectus export (publication authorized by MG 16-07-2026). The three
  skills remain in claude-config and now point here.

_Dr. Mārcis Gasūns_
