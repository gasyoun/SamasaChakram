# SamasaChakram — колесо санскритских композитов

_Created: 11-07-2026 · Last updated: 23-12-2026_

[![License: Apache 2.0](https://img.shields.io/badge/license-Apache--2.0-blue?style=flat-square)](https://github.com/gasyoun/SamasaChakram/blob/main/LICENSE)
[![Pages: live](https://img.shields.io/badge/pages-live-2ea44f?style=flat-square)](https://gasyoun.github.io/SamasaChakram/)
[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/gasyoun/SamasaChakram/badge)](https://scorecard.dev/viewer/?uri=github.com/gasyoun/SamasaChakram)

![SamasaChakram — колесо сложных слов с разбором по виграхе](https://github.com/gasyoun/SamasaChakram/blob/main/assets/readme/hero.svg)

> **Живой проект.** Программа samāsa собрана здесь 16-07-2026 (H1010): система рисования
> Klammerdiagramm, галерея разобранных примеров, общий метод чтения справа налево и
> сличение с конспектом Э. З. Лейтан.

**Первый шаг:** [откройте колесо](https://gasyoun.github.io/SamasaChakram/) — поверните его,
нажмите на лепесток и сразу увидите виграху и русский глосс. Кнопка «Квиз» в легенде
проверяет те же 58 подтипов; переключатель IAST ⇄ деванагари и светлая/тёмная тема
работают без перезагрузки.

![samāsa-cakra — колесо санскритских композитов](https://github.com/gasyoun/SamasaChakram/blob/main/samasacakra/samasacakra-wheel.png)

## Что это

*Samāsa cakra* («колесо композитов») — традиционное учебное средство: схема в форме
колеса, на которой изучают классификацию и разбор (*vigraha*) санскритских сложных слов —
*tatpuruṣa* (включая *karmadhāraya* и *dvigu*), *bahuvrīhi*, *dvandva*, *avyayībhāva*.

Этот репозиторий — цифровое воплощение: колесо, полностью воспроизводимое из
одного файла таксономии, плюс система bracket-диаграмм Klammerdiagramm, метод чтения
справа налево и научное сличение, на котором всё построено. Таксономия содержит
**4 класса, 9 семейств и 58 подтипов**; канонический пример каждого подтипа взят из
конспекта Лейтан. У **58 лепестков** (все 58/58) есть собственная exact-word bracket-диаграмма (59 адресов SVG —
у одного лепестка две); подробный аудит — в [EXAMPLE_PACK.md](https://github.com/gasyoun/SamasaChakram/blob/main/teaching-pack/EXAMPLE_PACK.md).

## Что можно делать прямо сейчас

- **[Колесо](https://gasyoun.github.io/SamasaChakram/)** — вращение, клик по лепестку,
  стабильные номера по часовой стрелке, переключение шрифтов и тем, ссылки вида `#k=<id>`
  прямо на лепесток. Квиз работает на той же таксономии, без второго банка вопросов.
  Подписи идут тремя рядами — классы, семейства, лепестки (20/19/18 px); при загрузке
  лепесток № 1 стоит на левом экваторе, при этом его подпись и слово в центре читаются
  прямо. Курсив подлинный; деванагари в карточке идёт под русским переводом, а не в строке с IAST.
- **[Пять уроков](https://gasyoun.github.io/SamasaChakram/uroki/)** — rāja-bhāryā,
  вложенный dvandva, rāmeśvaraḥ, prathamā / ekadeśin, kevala-samāsa. Каждый сразу
  показывает виграху и учебную схему, формальные диаграммы свёрнуты и подписаны
  моделью и источником, а в конце — упражнение в Drumam с обратной связью.
- **[Указатель параграфов](https://gasyoun.github.io/SamasaChakram/paragrafy/)** и
  **[справочный конспект](https://gasyoun.github.io/SamasaChakram/konspekt/)** —
  67 §§ конспекта Лейтан с постоянными якорями (`#p-4-1-1`), двусторонними ссылками
  `§ ↔ подтипы колеса/индекса` и явной пометкой обзорных/справочных разделов без примера
  одного подтипа (6 подтипов без `§` в `COMPLETE.docx` привязаны к строкам экспорта `leitan/`).
- **[Дерево решений Drumam](https://gasyoun.github.io/SamasaChakram/drumam/) и
  [тренажёр](https://gasyoun.github.io/SamasaChakram/drumam/samasa_trainer.html)** —
  классификация по шагам и тренировка.
## Хаб знаний

[Архитектура учебного атласа](docs/SAMASA_LEARNING_ARCHITECTURE.md) описывает общую модель примеров, проверку признаков, подключение корпусов, пересборку страниц и порядок преподавательской сверки.

[Приглашение к научной редактуре](docs/LEITAN_EDITOR_README.md) — одна карточка на первый запрос и три в резерве: 12 решений, каждое с нашим черновым ответом и с указанием, что меняет ответ преподавателя.

[Вёрстка и приёмы разбора в раздатках Лейтана](docs/LEITAN_VISUAL_ANNOTATION.md) — модель источника и начальная таксономия занятия 66.1: буквальные табы, три формы скобок, цвет с подписями без цвета, комментаторский слой Маллинатхи; сигналы корпуса отделены от подтверждённых тенденций.

[Указатель активов по samaсам во всём поместье](docs/SAMASA_KNOWLEDGE_HUB.md) — где лежит
золото с меткой типа (Gita-gold, Sangram P4), частотные композиты DCS/Kompozity,
кёльнские словарные данные, практика в kosha/csl-guides и какие есть ограничения.
Это указатель, а не копия данных: этот репозиторий остаётся педагогическим ядром.

## Корпусный слой: измеренное и оценённое

Слой корпусных долей имеет **одну легенду и три взаимозаменяемые кодировки** — светофор,
штриховку и контур — с пятью состояниями: ≥ 20 %, 10–< 20 %, 5–< 10 %, 1–< 5 % и «нет
сопоставимой доли». Полоса < 1 % убрана: ни один измеренный тег туда не попадает.

- **Измеренные доли** — пять значений из таблицы 5 работы Kulkarni & Kumar (2013),
  выборка ≈ 64 000 двучленных композитов: ṣaṣṭhī 40,56 %, viśeṣaṇapūrvapada 12,29 %,
  ṣaṣṭhyartha-bv 6,39 %, nañ- 5,9 %, upapada 4,32 %. Границы полос и отказ от чужой
  зелёно-красной палитры зафиксированы в
  [ADR 0003](https://github.com/gasyoun/SamasaChakram/blob/main/docs/adr/0003-corpus-share-band-scale.md):
  слой использует более интенсивный оттенок базового цвета класса. Каждая карточка
  указывает ранг и поясняет, что ранжируются именно пять измеренных меток, а не все 58
  подтипов.
- **Оценки § 14 конспекта** (`~1,6 %`, `~9 %`, `~3 %`, `< 1 %`, `~2,0 %` для группы)
  остаются примечаниями карточек: без цвета, без ранга, никогда не в виде доли.
- Доля приписывается подтипу **только при точном совпадении корпусной метки**
  ([ADR 0002](https://github.com/gasyoun/SamasaChakram/blob/main/docs/adr/0002-corpus-frequency-and-wheel-labels.md));
  `kevala-samāsa` не имеет лепестка и показывается отдельной карточкой рядом с колесом.

## Как это собрано

Один источник → генератор → артефакты:

- [samasacakra/samasacakra-taxonomy.json](https://github.com/gasyoun/SamasaChakram/blob/main/samasacakra/samasacakra-taxonomy.json)
  + [samasacakra/build_samasacakra.py](https://github.com/gasyoun/SamasaChakram/blob/main/samasacakra/build_samasacakra.py)
  → интерактивная HTML-страница колеса, SVG и PNG; встроенный квиз строится из
  того же `META`, что и карточки.
- [samasacakra/pilot_data.json](https://github.com/gasyoun/SamasaChakram/blob/main/samasacakra/pilot_data.json)
  + [samasacakra/build_pilot.py](https://github.com/gasyoun/SamasaChakram/blob/main/samasacakra/build_pilot.py)
  → пять уроков и указатель параграфов; исходник — DOCX конспекта.
- Приёмка fail-closed: [samasacakra/check_pilot.py](https://github.com/gasyoun/SamasaChakram/blob/main/samasacakra/check_pilot.py)
  (267 проверок), [samasacakra/check_quiz.py](https://github.com/gasyoun/SamasaChakram/blob/main/samasacakra/check_quiz.py)
  (7 маркеров в двух страницах, 58+ ответов),
  [scripts/check_example_pack.py](https://github.com/gasyoun/SamasaChakram/blob/main/scripts/check_example_pack.py)
  (70 примеров: 69 approved / 1 withheld, 0 жёстких ошибок) и
  [scripts/check_repo_truth.py](https://github.com/gasyoun/SamasaChakram/blob/main/scripts/check_repo_truth.py)
  (сверка ручных чисел и локальных ссылок).

### Быстрый старт для разработчика

Нужны Python 3, `python-docx` и `indic-transliteration`: генераторы читают DOCX и
транслитерируют IAST. Отдельного файла зависимостей в репозитории нет. Из корня клона:

```bash
python samasacakra/build_samasacakra.py   # колесо и страница Pages
python samasacakra/build_pilot.py         # уроки и указатель (67 §§)
python samasacakra/check_pilot.py         # 267/267 — exit 0
python samasacakra/check_quiz.py          # QUIZ CHECK: PASS
python scripts/check_example_pack.py      # PASS — 0 hard failures
python scripts/check_repo_truth.py        # REPO TRUTH CHECK: PASS
```

## Карта репозитория

| Путь | Что там |
|---|---|
| [samasacakra/](https://github.com/gasyoun/SamasaChakram/tree/main/samasacakra) | таксономия, генератор, колесо (SVG/HTML/PNG), страницы Pages, подмножество Klammer Deva, [DATASHEET.md](https://github.com/gasyoun/SamasaChakram/blob/main/samasacakra/DATASHEET.md) |
| [klammerdiagramm/](https://github.com/gasyoun/SamasaChakram/tree/main/klammerdiagramm) | [генератор](https://github.com/gasyoun/SamasaChakram/blob/main/klammerdiagramm/build_klammerdiagramm.py), 73 SVG-пластины, 74 конфигурации JSON, подмножество Charis и его лицензия |
| [klammerdiagramm-worked-examples.md](https://github.com/gasyoun/SamasaChakram/blob/main/klammerdiagramm-worked-examples.md) | галерея: 11 разобранных разделов, от пары лемм до итогового примера со всеми пятью видами |
| [sanskrit-right-to-left-reading.md](https://github.com/gasyoun/SamasaChakram/blob/main/sanskrit-right-to-left-reading.md) | канонический метод чтения справа налево (head last) и все решения MG о направлении; общий источник для навыков `/sanskrit-parse`, `/klammeruebersetzung`, `/klammerdiagramm` |
| [KLAMMERDIAGRAMM_LEITAN_SAMASA_COMPARISON.md](https://github.com/gasyoun/SamasaChakram/blob/main/KLAMMERDIAGRAMM_LEITAN_SAMASA_COMPARISON.md) | сличение системы рисунка с конспектом Лейтан, шесть голосований D1–D6 |
| [leitan/](https://github.com/gasyoun/SamasaChakram/tree/main/leitan) | текстовая вычитка конспекта и [письмо-запрос рецензии](https://github.com/gasyoun/SamasaChakram/blob/main/leitan/LEITAN_REVIEW_REQUEST_DRAFT_16.07.26.md), отправленное 16-07-2026 |
| [docs/](https://github.com/gasyoun/SamasaChakram/tree/main/docs) | источник Pages: [index.html](https://github.com/gasyoun/SamasaChakram/blob/main/docs/index.html), [samasa-indexes.html](https://github.com/gasyoun/SamasaChakram/blob/main/docs/samasa-indexes.html) (указатели классификации и материалов, H8638), [llms.txt](https://github.com/gasyoun/SamasaChakram/blob/main/docs/llms.txt), уроки, указатель §§, два DOCX конспекта и приложения |
| [docs/adr/](https://github.com/gasyoun/SamasaChakram/tree/main/docs/adr) | [0001](https://github.com/gasyoun/SamasaChakram/blob/main/docs/adr/0001-leitan-source-and-editorial-differences.md) — конспект как главный источник; [0002](https://github.com/gasyoun/SamasaChakram/blob/main/docs/adr/0002-corpus-frequency-and-wheel-labels.md) — корпусная доля только по точной метке; [0003](https://github.com/gasyoun/SamasaChakram/blob/main/docs/adr/0003-corpus-share-band-scale.md) — полосы 20/10/5/1 % и цвет класса; [0004](https://github.com/gasyoun/SamasaChakram/blob/main/docs/adr/0004-compound-forms-and-attestations.md) — общая форма и разбор употребления; [0005](https://github.com/gasyoun/SamasaChakram/blob/main/docs/adr/0005-static-lessons-and-corpus-indexes.md) — статические уроки и индексы; [0006](https://github.com/gasyoun/SamasaChakram/blob/main/docs/adr/0006-type-order-priors.md) — качественный порядок типов; [0007](https://github.com/gasyoun/SamasaChakram/blob/main/docs/adr/0007-semantic-hint-zero-harm-policy.md) — нулевой вред подсказок (`D-6`); [0008](https://github.com/gasyoun/SamasaChakram/blob/main/docs/adr/0008-canonical-db-anchor-and-sublist.md) — якорь Лейтан и редакторский суб-список (`D-5`) |
| `papers/` *(приватный архив `A75`)* | черновик статьи ACL/EMNLP перенесён из публичного репо в `Uprava/papers/A75_samasachakram/` (`A75`, `#234`, `Uprava PR #10022`) |
| [docs/ROADMAP_2026_2027.md](https://github.com/gasyoun/SamasaChakram/blob/main/docs/ROADMAP_2026_2027.md) | живая дорожная карта: закрытые волны декабря 2026, `#198`, атлас M2 (`v2.0.0`), тренажёр M3 (`v2.1.0`), линия `W5` и внешние ожидания |
| [drumam/](https://github.com/gasyoun/SamasaChakram/tree/main/drumam) и [docs/drumam/](https://github.com/gasyoun/SamasaChakram/tree/main/docs/drumam) | исходник дерева решений, данные, архив версий; [диаграммы](https://github.com/gasyoun/SamasaChakram/tree/main/docs/drumam/diagrams) |
| [teaching-pack/](https://github.com/gasyoun/SamasaChakram/tree/main/teaching-pack) | [EXAMPLE_PACK.md](https://github.com/gasyoun/SamasaChakram/blob/main/teaching-pack/EXAMPLE_PACK.md), манифест, проверочные canary и печатные/браузерные доказательства |
| [reports/](https://github.com/gasyoun/SamasaChakram/tree/main/reports) | аудиты и отчёты, в т.ч. [LEITAN_COVERAGE_AUDIT_15-12-2026.md](https://github.com/gasyoun/SamasaChakram/blob/main/reports/LEITAN_COVERAGE_AUDIT_15-12-2026.md), [DRUMAM_HINT_COVERAGE_23-12-2026.md](https://github.com/gasyoun/SamasaChakram/blob/main/reports/DRUMAM_HINT_COVERAGE_23-12-2026.md), [SC_H7_DHARMAMITRA_CONTEXT_2026-12-23.md](https://github.com/gasyoun/SamasaChakram/blob/main/reports/SC_H7_DHARMAMITRA_CONTEXT_2026-12-23.md), [SC_H1_DEPNECTI_BLOCKED_2026-12-23.md](https://github.com/gasyoun/SamasaChakram/blob/main/reports/SC_H1_DEPNECTI_BLOCKED_2026-12-23.md) |
| [CONTEXT.md](https://github.com/gasyoun/SamasaChakram/blob/main/CONTEXT.md) | глоссарий предметной области (samāsa, vigraha, pradhāna, класс/семейство/лепесток, сравнительный атлас, учебный пример/цитата, вредная подсказка, измеренная доля/оценка) |
| [CHANGELOG.md](https://github.com/gasyoun/SamasaChakram/blob/main/CHANGELOG.md), [changelog_queue/](https://github.com/gasyoun/SamasaChakram/tree/main/changelog_queue), [SECURITY.md](https://github.com/gasyoun/SamasaChakram/blob/main/SECURITY.md), [.ai_state.md](https://github.com/gasyoun/SamasaChakram/blob/main/.ai_state.md), [AGENTS.md](https://github.com/gasyoun/SamasaChakram/blob/main/AGENTS.md) | release-notes, очередь записей, политика безопасности, журнал сессий и инструкции для агентов |

## Происхождение и правила

- **Таксономия**: Э. З. Лейтан, «Сложные слова в санскрите» (конспект программы вебинара MG);
  сличение — в [KLAMMERDIAGRAMM_LEITAN_SAMASA_COMPARISON.md](https://github.com/gasyoun/SamasaChakram/blob/main/KLAMMERDIAGRAMM_LEITAN_SAMASA_COMPARISON.md).
  При расхождениях главный источник — конспект; интерпретации проекта фиксируются явно
  ([ADR 0001](https://github.com/gasyoun/SamasaChakram/blob/main/docs/adr/0001-leitan-source-and-editorial-differences.md)).
- **Структурные решения (MG)**: каждый samāsa связывается справа налево (глава — последний
  член); экзоцентричность bahuvrīhi и выделенность первого члена avyayībhāva — семантика, а не
  направление скобок; плоский только dvandva; шесть голосований D1–D6 применены повсюду.
- **Шрифты**: Klammer Serif (подмножество Charis 7.000) и Klammer Deva (подмножество Noto
  Serif Devanagari) переименованы по правилам OFL Reserved Font Name; лицензии лежат рядом,
  сценарии сборки зафиксированы.
- Три навыка, которые **потребляют** этот материал (`/sanskrit-parse`, `/klammeruebersetzung`,
  `/klammerdiagramm`), живут в [claude-config](https://github.com/gasyoun/claude-config);
  репозиторий записан в [Uprava/PROJECT_INTERLINKS.md](https://github.com/gasyoun/Uprava/blob/main/PROJECT_INTERLINKS.md)
  как источник, который следует использовать, а не воссоздавать.

## Статус

Жив с 16-07-2026: консолидация H1010 → колесо H1016 → деванагари H1017 → постер H1021 →
Pages H1036 → пилот H8573 → встроенный квиз #40 → релиз **`v1.0.0`** (#207) →
волны Astra 6.3 (`#218`–`#224`: `SC-H5` Lorenz SVG, контекстный DharmaMitra `SC-H7`,
сверка §§ Лейтана `51+16+8=75`, MW-лексикон W1.2 с `71.0%` покрытием и `0` вреда, truth pass
`W4.2`, черновик статьи — позже вынесен в приватный карантин `#234`) → релиз **`v1.1.0`** (`#231`) и фиксы
OOD/CodeQL/Scorecard (`#232`) → пакет **M2** (`58/58` точных пластин, `70` примеров: `69 approved / 1 withheld`, **`58` одобренных якорей атласа / `174` направленных выбора**, словарный слой `M2.4`: `47/58` целых статей + `11/58` составных основ, `20` сохранённых расхождений `MW`/`PW`/`PWG`/`AP90`). Дорожная карта
обновлена 25-12-2026 ([ROADMAP_2026_2027.md](https://github.com/gasyoun/SamasaChakram/blob/main/docs/ROADMAP_2026_2027.md)):
следующие шаги — решение МГ по тегу **`v2.0.0`** (внешняя сверка `W2.2`/`W0.4`) → тренажёр Drumam M3 (**`v2.1.0`**); параллельно
линия `W5` (харнессы Sitting A/B, подготовка подачи статьи, `DepNeCTI` `BLOCKED`).
Текущие релизы — в
[CHANGELOG.md](https://github.com/gasyoun/SamasaChakram/blob/main/CHANGELOG.md) и на
[странице релизов](https://github.com/gasyoun/SamasaChakram/releases).

**@WAITING**: письмо Э. З. Лейтан отправлено 16-07-2026 (внутренние пилотные решения МГ по 12 пунктам зафиксированы отдельно в [LEITAN_EDITOR_DECISIONS.md](https://github.com/gasyoun/SamasaChakram/blob/main/docs/LEITAN_EDITOR_DECISIONS.md)); его правки пойдут в
[samasacakra/samasacakra-taxonomy.json](https://github.com/gasyoun/SamasaChakram/blob/main/samasacakra/samasacakra-taxonomy.json)
(одна пересборка обновит колесо и сайт), а его слово о копии конспекта — окончательное.
Журнал сессий: [.ai_state.md](https://github.com/gasyoun/SamasaChakram/blob/main/.ai_state.md).

## Сборка и проверка

- `drumam/src/*` → `node scripts/build_drumam.mjs` → `docs/drumam/index.html` (не редактировать вручную).
- `drumam/src/samasa_trainer.template.html` + `drumam/src/trainer_data.js` → `node scripts/build_drumam.mjs` (второй TARGET; отдельный `scripts/build_trainer.mjs` упразднён, GTD ZLP) → `docs/drumam/samasa_trainer.html` (не редактировать вручную).
- `drumam/src/mw_slot_mates.js` (генерируется `scripts/leitan_mw_exchange.py` из `.cache/mwderivations.sqlite` + VisualDCS summary — не редактировать вручную) → встраивается `build_drumam.mjs` в `docs/drumam/index.html`.
- `drumam/src/attested_splits.js` (генерируется `scripts/build_attested_splits.py`) и `drumam/src/w12_mw_lexicon.js` (генерируется `scripts/build_w12_mw_lexicon.py` из `csl-orig/v02/mw/mw.txt`) → встраиваются `build_drumam.mjs` в `docs/drumam/index.html`.
- `samasacakra/build_frequency.py` → `docs/chastotnosti/index.html` (включая `#lorenz-58` SVG).
- `samasacakra/build_samasa_indexes.py` → `docs/samasa-indexes.html` (не редактировать вручную).
- Локальная проверка всех 22 ворот CI: `just check` (`scripts/run_all_checks.py` — единый список ворот локально и в CI).

## ARR Responsible NLP Section E (Q E1) — AI-Use Disclosure

AI assistants (Anthropic Claude, OpenAI Codex/GPT, and open-weight models routed via OpenCode/ZCode including GLM-5.3-Flash, plus evaluated probe models logged in `docs/REPRO_EVAL_CARD.md`) were used solely as software-engineering, verification, drafting, and experimental-probe tools — never as authors. No AI system invented citations, fabricated human annotations (`W5.1` Sitting A/B remain `PENDING_HUMAN_DATA`), or made final linguistic rulings; all claims and editorial decisions were reviewed by Dr. Mārcis Gasūns. Companion artifacts: [docs/REPRO_EVAL_CARD.md](https://github.com/gasyoun/SamasaChakram/blob/main/docs/REPRO_EVAL_CARD.md) · [samasacakra/croissant.json](https://github.com/gasyoun/SamasaChakram/blob/main/samasacakra/croissant.json) · [samasacakra/DATASHEET.md](https://github.com/gasyoun/SamasaChakram/blob/main/samasacakra/DATASHEET.md).

## Лицензия

[Apache License 2.0](https://github.com/gasyoun/SamasaChakram/blob/main/LICENSE).

_Dr. Mārcis Gasūns_
