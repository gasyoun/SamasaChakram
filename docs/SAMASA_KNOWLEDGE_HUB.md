# Хаб знаний по samaсам — указатель активов поместья

_Создан: 25-11-2026 · Last updated: 23-12-2026 · Статус: указатель, не копия данных_

_к.ф.н. М.Ю. Гасунс_

Этот документ отвечает на вопрос «где у нас всё по самасам?». **SamasaChakram —
педагогическое ядро** (таксономия, метод чтения, тренажёры, конспект Лейтана), а не
агрегатор всех репозиториев: кёльнские словари, корпус частот и литература живут в
своих репо. Ссылки ниже — на канонические файлы; при расхождениях главный источник
всегда конспект Лейтана ([ADR 0001](adr/0001-leitan-source-and-editorial-differences.md)).

## 1. Педагогическое ядро (этот репозиторий)

| Актив | Где |
|---|---|
| Таксономия: 4 класса / 9 семейств / 58 подтипов | [`samasacakra/samasacakra-taxonomy.json`](../samasacakra/samasacakra-taxonomy.json) |
| Указатели: классификация ↔ материалы (публичная страница) | [`docs/samasa-indexes.html`](samasa-indexes.html) ← [`samasacakra/build_samasa_indexes.py`](../samasacakra/build_samasa_indexes.py), гейт `test_indexes_page.py` (H8638) |
| Колесо + встроенный квиз + Pages | [`samasacakra/build_samasacakra.py`](../samasacakra/build_samasacakra.py) → [`samasacakra-wheel.html`](../samasacakra/samasacakra-wheel.html), [`docs/index.html`](index.html) |
| Метод чтения справа налево, все решения MG | [`sanskrit-right-to-left-reading.md`](../sanskrit-right-to-left-reading.md) |
| Кроссуок с конспектом, голосования D1–D6 | [`KLAMMERDIAGRAMM_LEITAN_SAMASA_COMPARISON.md`](../KLAMMERDIAGRAMM_LEITAN_SAMASA_COMPARISON.md) |
| Галерея Klammerdiagramm и атлас (58/58 листьев, 70 пластин: 69 approved / 1 withheld; 58 якорей атласа / 174 направленных выбора; словарный слой `M2.4`: 47/58 целых, 11/58 составных, 20 расхождений) | [`klammerdiagramm-worked-examples.md`](../klammerdiagramm-worked-examples.md), [`klammerdiagramm/`](../klammerdiagramm), [`EXAMPLE_PACK.md`](../teaching-pack/EXAMPLE_PACK.md), [`atlas_comparisons.json`](../samasacakra/atlas_comparisons.json), [`atlas_lexicon.json`](../samasacakra/atlas_lexicon.json), [`M2_4_DICTIONARY_DISAGREEMENTS_2026-12-25.md`](../reports/M2_4_DICTIONARY_DISAGREEMENTS_2026-12-25.md) |
| Дерево решений Drumam + тренажёр (`204` `CANONICAL_DB`, `71.0%` подсказок, `0` вреда; `94` заданий тренажёра) | [`drumam/`](../drumam), [/drumam/](drumam/index.html), [тренажёр](drumam/samasa_trainer.html), [политика подсказок W1.2](DRUMAM_SEMANTIC_HINT_POLICY_17-12-2026.md), [дашборд](../reports/DRUMAM_HINT_COVERAGE_23-12-2026.md), [сверка §§ Лейтана](../reports/LEITAN_COVERAGE_AUDIT_15-12-2026.md), [пакет W1.2/W1.3](../reports/W1_2_3_A6_DVIGU_AND_POLICY_REVIEW_2026-12-17.md) |
| Пять уроков, указатель 67 §§ (union с `CANONICAL_DB`: `51+16+8=75`), справочный конспект (`#37`, двусторонняя связка `§ ↔ подтипы`) | [/uroki/](uroki/index.html), [/paragrafy/](paragrafy/index.html), [/konspekt/](konspekt/index.html) ← [`para_subtype_map.json`](../samasacakra/para_subtype_map.json) |
| Частотная страница — **сгенерированное представление** (хаб держит source-context, страница — показ): 5 измеренных долей, полосы, `#lorenz-58` SVG (`PR #221`), оценки § 14 и лакуны | [/chastotnosti/](chastotnosti/index.html) ← [`samasacakra/build_frequency.py`](../samasacakra/build_frequency.py), гейт [`check_frequency.py`](../samasacakra/check_frequency.py) (H8606) |
| Конспект Лейтана и приложения | [`leitan/`](../leitan), [`docs/SAMASA_Leitan_COMPLETE.docx`](SAMASA_Leitan_COMPLETE.docx), [`docs/samasa_additions.docx`](samasa_additions.docx), [`docs/samasa_checklists.docx`](samasa_checklists.docx), [`docs/samasa_formal_features.docx`](samasa_formal_features.docx) |
| Приёмка и datasheet | [`check_pilot.py`](../samasacakra/check_pilot.py) (`--metrics`), [`check_quiz.py`](../samasacakra/check_quiz.py), [`check_example_pack.py`](../scripts/check_example_pack.py), [`check_repo_truth.py`](../scripts/check_repo_truth.py), [`eval_samasachakram.py`](../scripts/eval_samasachakram.py), [`DATASHEET.md`](../samasacakra/DATASHEET.md), [`SC_H1_DEPTH_AND_SPAN_EVAL_2026-12-16.md`](../reports/SC_H1_DEPTH_AND_SPAN_EVAL_2026-12-16.md), [`SC_H1_DEPNECTI_BLOCKED_2026-12-23.md`](../reports/SC_H1_DEPNECTI_BLOCKED_2026-12-23.md), [`SC_H3_WHEEL_COVERAGE_A4_2026-12-16.md`](../reports/SC_H3_WHEEL_COVERAGE_A4_2026-12-16.md), [`SC_H6_CROSS_FAMILY_AGREEMENT_2026-12-15.md`](../reports/SC_H6_CROSS_FAMILY_AGREEMENT_2026-12-15.md), [`SC_H2_MULTISOURCE_PRIOR_ABLATION_2026-12-16.md`](../reports/SC_H2_MULTISOURCE_PRIOR_ABLATION_2026-12-16.md), [`SC_H7_DHARMAMITRA_CONTEXT_2026-12-23.md`](../reports/SC_H7_DHARMAMITRA_CONTEXT_2026-12-23.md), [`TOP1000_PROVENANCE_2026-12-21.md`](../reports/TOP1000_PROVENANCE_2026-12-21.md), [`W3_1_2_TOP1000_DRUMAM_AUDIT_2026-12-17.md`](../reports/W3_1_2_TOP1000_DRUMAM_AUDIT_2026-12-17.md) |
| Продуктивность основ: какие ещё композиты образуют основы 58 примеров | [`samasacakra/top1000/data/base_productivity.tsv`](../samasacakra/top1000/data/base_productivity.tsv), сборщик [`build_base_productivity.py`](../samasacakra/top1000/build_base_productivity.py), пересчёт [`check_base_productivity.py`](../scripts/check_base_productivity.py), отчёт [`BASE_PRODUCTIVITY_26-11-2026.md`](../reports/BASE_PRODUCTIVITY_26-11-2026.md) |
| Глоссарий | [`CONTEXT.md`](../CONTEXT.md) |

Приложения DOCX содержат дополнительную литературу: Ruppel (2017), Зализняк
(§§ 192–194), Kulkarni & Kumar (2013), Krishna et al. (2016), MW-статистика
(funderburkjim). **Они пока файлами, не подключены к колесу/квизу** — это честный разрыв.

## 2. Практика и тренажёры в других репо

- **kosha** — разбор самас (identify + split, 3 865 упражнений, Anki):
  https://gasyoun.github.io/kosha/reading/samasa/drills/ · генератор
  [`scripts/build_samasa_trainer.py`](https://github.com/gasyoun/kosha/blob/main/scripts/build_samasa_trainer.py),
  данные `data/samasa/`.
- **csl-guides** — ~~квиз по 15 вопросов (Wikner, karmadhāraya и lookup)~~ —
  **запись удалена 27-11-2026 (H8638)**: страница
  `https://sanskrit-lexicon.github.io/csl-guides/docs/users/samasa-quiz` отдаёт 404,
  а в `sanskrit-lexicon/csl-guides` и форке `gasyoun/csl-guides` контента по
  `samasa` нет вовсе (поиск по коду пуст). Живой внешний тренажёр остаётся
  kosha drills (выше).

## 3. Корпус, частоты и кёльнские словари

**Правило раздела:** каждое report-derived утверждение несёт ссылку на landed-отчёт с номером
страницы/таблицы; там, где отчёта в `main` нет или источник не читается, стоит явный
placeholder. Сейчас опора — два landed-отчёта: [H8603 — полное чтение PDF Яндекс.Диска](https://github.com/gasyoun/Uprava/blob/main/reports/YANDEX_SAMASA_PDF_READ_2026-11-27.md)
и [H8604 — диссертация Кулкарни/Патель](https://github.com/gasyoun/Uprava/blob/main/reports/H8604_REPORT_KULKARNI_GITA_COMPOUNDS_2026-11-28.md).
Имена и размеры файлов — каталог, а не права: права по каждому источнику — только в колонке
disposition отчёта H8603 (§0.1).

### Яндекс.Диск

Инвентарь — rclone-каталог (`lsf -R`: только имена и размеры, тела не скачивались) от
26-11-2026 по обеим папкам «Сложные слова (samāsa) в санскрите». У обеих папок по три
подпапки. Это каталог, а не rights-вердикт: публичность папки не является разрешением на
производные, а существующая общедоступная ссылка на сами папки пока не подтверждена
([H8603 §0.1](https://github.com/gasyoun/Uprava/blob/main/reports/YANDEX_SAMASA_PDF_READ_2026-11-27.md#L32-L51)).
Публичность самого издания (статья ACL, глава учебника) — отдельный факт от публичности
папки; для Scharf, `samasa_chakram.pdf` и версий главы Щербатского права остаются `unknown`.

| Раздел | Первая папка, файлов / байт | Папка с «(2)», файлов / байт | Содержимое |
|---|---:|---:|---|
| Верхний уровень | 5 / 109 479 803 | 6 / 102 665 793 | Грамматики, издания, схема колеса `samasa_chakram.pdf` в первой папке. |
| Алгоритмы обработки сложных слов | 6 / 3 349 134 | 8 / 7 026 490 | Публикации и презентации по автоматическому разбору. Во второй папке также `compounds.html` и `compounds.txt`. |
| Главы из книг по сложным словам | 12 / 262 719 118 | 13 / 264 389 952 | Учебные главы, в том числе Ruppel, Goldman, Tubb, Зализняк. Во второй папке также `Scharf-Ramopakhyana-2003_compounds.pdf`. |
| Сторонняя литература | 8 / 366 793 513 | 9 / 395 830 260 | Словарь Apte, сравнительное словосложение и работы о санскритской литературе. |
| Всего | 31 / 742 341 568 | 36 / 769 912 495 | Объёмы относятся к отдельным папкам. |

Ключевые совпадения по имени и размеру в обеих папках: `ISCLS_PPT.pdf` (584 715 байт),
`W16-3701.pdf` (205 527 байт), `anil.pdf` (1 849 267 байт), `scti-5scls.pdf`
(240 054 байта). В папке «(2)» `compounds.txt` занимает 1 346 227 байт, а
выдержка Scharf — 1 637 447 байт. Версии главы Щербатского имеют одно имя и
различный размер (65 826 и 99 213 байт); содержание этих версий требует сверки.
Размеры и имена в этой таблице — каталог, а не разрешение: ни одна строка не выводит
право на производные из того, что файл лежит в папке или что издание напечатано.

| Источник | Что даёт | Ограничение | Доказательство |
|---|---|---|---|
| Kulkarni & Anil Kumar, `scti-5scls.pdf` | **Table 5, с. 14**: доли пяти частотных fine-grain тегов среди ≈ 64 000 двучленных композитов размеченного корпуса Консорциума (600K слов) — T6 (ṣaṣṭhī-tp) 26 097 / 40,56 %, K1 (viśeṣaṇa-pūrvapada-KD) 7 909 / 12,29 %, Bs6 (ṣaṣṭhī-bahuvrīhi) 4 113 / 6,39 %, Tn (nañ-tp) 3 801 / 5,9 %, U (upapada) 2 782 / 4,32 %. Тагсет — 56 тегов (Ramakrishnamacharyulu et al. 2012); Appendix A задаёт систему меток. Table 6, с. 15 — качество rule-based таггера по 11 тегам. | **Пять fine-grain тегов, не 58 подтипов колеса.** Год «2013» в файле не напечатан (внутренние даты ≤ 2012) — атрибуция библиографическая. Внутренние расхождения источника: K1 7 909 (Table 5) vs 7 436 (Table 6); «56» vs «55» тегов. Доли переносятся на лепестки только при точном совпадении метки. | landed [H8603 §3.1, §4 табл. 1](https://github.com/gasyoun/Uprava/blob/main/reports/YANDEX_SAMASA_PDF_READ_2026-11-27.md#L91-L162) · [Table 5, с. 14](https://sanskrit.uohyd.ac.in/faculty/amba/PUBLICATIONS/papers/scti-5scls.pdf#page=14) · [Данные пилота](../samasacakra/pilot_data.json) · [ADR 0002](adr/0002-corpus-frequency-and-wheel-labels.md) · [ADR 0003](adr/0003-corpus-share-band-scale.md) |
| UoHyd / SHMT — **исходный** размеченный набор | > 32 000 уникальных размеченных композитов: «more than 32000 unique compounds» (W16-3701, с. 6); «32000 unique labelled compounds with compound splits» (compounds.pptx, сл. 9). Классовый перекос: > 75 % татпуруш, avyayībhāva ≈ 5 % от бахуврихи. | **Исходный набор, а не эксперимент**: полного распределения по 58 подтипам в источниках нет, и его нельзя смешивать с выборкой 9 952 (ниже) — разные множества и знаменатели. | landed [H8603 §3.3–§3.5, §4 табл. 4](https://github.com/gasyoun/Uprava/blob/main/reports/YANDEX_SAMASA_PDF_READ_2026-11-27.md#L207-L292) · [W16-3701, с. 6](https://aclanthology.org/W16-3701.pdf#page=6) |
| Sandhan et al., `ISCLS_PPT.pdf` | **Слайд 11**: экспериментальная выборка **9 952** записи по четырём классам — A 239 / BV 4 271 / T 4 266 / D 1 176 (сумма сходится). Лучшая модель LSTM+FastText 77,68 acc / F 0,73. | Таблица описывает **отфильтрованную выборку** (7 957 train по W16, с. 6), а не набор > 32 000. Четыре класса, не 58 подтипов; расхождение W16 «down-sample to 4000» против 4 266 T на слайде зафиксировано как есть. | landed [H8603 §3.4](https://github.com/gasyoun/Uprava/blob/main/reports/YANDEX_SAMASA_PDF_READ_2026-11-27.md#L243-L271) · [Статья авторов](https://aclanthology.org/W19-7503/) |
| `W16-3701.pdf` (Krishna et al. 2016) | 9 952 data-points эксперимента (с. 6); статистика DCS (198 000 уникальных композитов, 373 000 вхождений в 2,5M токенов, 75 % словаря, 43 % из 66 000 лемм); правила + Амаркоша + адаптор. | Своя система меток и своя выборка: чисел 40,56/12,29/6,39/5,9/4,32 и ≈64 000 в файле нет (grep) — доли Table 5 на этот эксперимент не переносятся (ADR 0002). | landed [H8603 §3.3](https://github.com/gasyoun/Uprava/blob/main/reports/YANDEX_SAMASA_PDF_READ_2026-11-27.md#L207-L242) · [Статья](https://aclanthology.org/W16-3701/) · [ADR 0002](adr/0002-corpus-frequency-and-wheel-labels.md) |
| `anil.pdf` (Anil Kumar 2012, PhD) | Диссертационная основа частотного слоя Kulkarni & Kumar: архитектура четырёх модулей (с. 18), нормировка весов разбиения (с. 51–53), число Каталана (с. 57), частотная идентификация типа (с. 124–125). | **Вытеснено** по частотной идентификации; деванагари U+FFFD (битая CMap), 161/161 стр. открыты, ~95 % контента не верифицируемо; таблицы частот с. 126–127 не извлекаемы — **«не проверено», не «нет данных»**. | landed [H8603 §3.6](https://github.com/gasyoun/Uprava/blob/main/reports/YANDEX_SAMASA_PDF_READ_2026-11-27.md#L294-L312) |
| `compounds.txt` | 12 609 строк: размер списка, родительская основа, производные формы. | md5 `f94d9e0a86e6b0ba57b10ddfd3087071` = байт-идентична копии в MWderivations; полей метки типа и частоты нет — начальное число есть размер списка, не число употреблений. **Вытеснено.** | landed [H8603 §3.10](https://github.com/gasyoun/Uprava/blob/main/reports/YANDEX_SAMASA_PDF_READ_2026-11-27.md#L451-L468) · [Таблица MWderivations](https://github.com/gasyoun/MWderivations/blob/master/compounds/compounds.txt) · [Сверка H8607](https://github.com/gasyoun/SamasaChakram/pull/47) |
| Главы из книг: Goldman, Ruppel, Tubb, Зализняк, Knauer, MacDonell | Доктрина разбора (виграха справа налево, бинарность), правила по подтипам, примеры вне 58 листьев. **Ни одной таблицы распределения по типам** — только качественные частоты с номерами страниц. | Покрытие и качество слоя различаются по файлу (`attributed-summary-only` / `exact excerpts with documented basis`); деванагари у Goldman и Ruppel битое. «Таблицы нет» относится к просмотренным страницам, не к изданию и не к папке. | landed [H8603 §3.7–§3.9, §4, §5.1](https://github.com/gasyoun/Uprava/blob/main/reports/YANDEX_SAMASA_PDF_READ_2026-11-27.md#L314-L450) |
| P. M. Scharf 2003, выдержка Rāmopākhyāna | **401 ṣaṣṭhī-tatpuruṣa** в Rāmopākhyāna (с. 14 фрагмента = печатные с. 38–59) — единственная числовая частота; глоссарная методология vigraha-vākya, пометы cdi/cds/ck/ctp2–7. | Глоссарий даёт **только наиболее вероятный разбор**, альтернативы не маркирует (с. 18); хаба-метки § II.D.* в фрагменте не встречаются (grep 0) — «не проверено». Права на фрагмент **`granted`** по решению МГ 15-12-2026 (`W3.3`/`Z67`): 32 строки выгружены в [`scharf_gold.tsv`](../samasacakra/top1000/data/scharf_gold.tsv) с атрибуцией; полный текст PDF не коммитится. | landed [H8603 §3.2](https://github.com/gasyoun/Uprava/blob/main/reports/YANDEX_SAMASA_PDF_READ_2026-11-27.md#L164-L205) · [scharf_gold.tsv](../samasacakra/top1000/data/scharf_gold.tsv) · [SCHARF_RIGHTS_AND_DEDUP_2026-12-15.md](../reports/SCHARF_RIGHTS_AND_DEDUP_2026-12-15.md) · [электронный читатель Sanskrit Library](https://sanskritlibrary.org/reader.html) |
| `samasa_chakram.pdf` (14 стр.) | Схема колеса. | Скан без текстового слоя (Image Conversion 2017), 0/14 стр. прочитано; связь с таксономией колеса — инференс, не факт. **Placeholder:** содержимое ждёт переэкстракции. | landed [H8603 §3.11](https://github.com/gasyoun/Uprava/blob/main/reports/YANDEX_SAMASA_PDF_READ_2026-11-27.md#L469-L507) |

### Корпус и словари

- **VisualDCS / Digital Corpus of Sanskrit** (Oliver Hellwig, CC BY):
  `derived-data/Kompozity/cmps.csv` — 401 478 пар «композит → члены». Поля частоты и метки типа отсутствуют (`count` в наших слоях — продуктивность основы, не частота токенов);
  `uttarapada_dict_vs_corpus.tsv` — MW ↔ корпус по конечным членам;
  `non-derived/Zalizniak/Vyskazyvaniya/Kompozity/` — Зализняк по типам.
  [Исходная таблица членения](https://github.com/gasyoun/VisualDCS/blob/main/derived-data/Kompozity/cmps.csv).
- **kosha** — частотный рейтинг и drills: `data/samasa/samasa_curriculum.tsv`
  (759 золотых из Гиты), `reference.tsv`, `samasa_drills.json`, `drill_weights.json`.
- **MWderivations** `issue15/compounds_reverse_classified.tsv` — 19 435 конечных членов из MW
  (колонка `class` — это `UTTARAPADA` / `KRT_STEM_MEMBER` / `TADDHITA_SUFFIX`, **не тип самасы**).
- **csl-orig** — `v02/vcp/vcp.txt`, `v02/wil/wil_etymology.tsv` (compound-строки).
- **csl-guides** — [`docs/dictionaries/corpus-attestation.mdx`](https://github.com/sanskrit-lexicon/csl-guides/blob/main/docs/dictionaries/corpus-attestation.mdx).
- **SanskritLexicography** — [`FINDINGS.md` §449](https://github.com/gasyoun/SanskritLexicography/blob/master/FINDINGS.md): меток типа самасы в DCS нет;
  из 58 канонических примеров в корпусе встречаются 8 (макс. частота 147).

## 4. Золото с меткой типа (что уже размечено)

| Набор | Объём | Метки | Где |
|---|---|---|---|
| Gita morphology gold | 815 слов, из них **759 однозначных** | 458 tatpuruṣa · 298 bahuvrīhi · 2 dvandva · 1 karmadhāraya + 56 двойных (`DV/TP`, `DV/BV` и др.) | `kosha/data/gita/gita_morphology_gold.tsv`, колонка `compound` |
| Sangram P4 (H989) | **120 DCS-композитов** | coarse 4 класса + fine подтипы татпуруши; два слепых прохода, кодбук Лейтан/Пāṇini; κ = 0,93 (117/120) coarse, 0,72 (73/93) fine | `SanskritGrammar/sangram/articles/tatpurusha/data/`: `validation_sample.tsv`, `annotations_full.tsv`, `validation_verdicts.tsv`, `kappa_result.json` |
| Bahuvrīhi exemplars | набор примеров с виграхами | неявный тип = bahuvrīhi (по статьи) | `SanskritGrammar/sangram/articles/bahuvrihi/data/bahuvrihi_exemplars.tsv` |

**В кёльнских словарях структурированной метки типа нет.** В MW/AP90 тип упоминается
в тексте статьи (`<s1>Tatpuruṣa</s1> compound`, `either Tatpuruṣa or Bahuvrīhi`) — это
полезная слабая разметка для подсказок, но не поле `type` у отдельной лексемы. По решению
MG 25-11-2026 слабая разметка лучше ничего: она пригодна как weak supervision для
классификатора, но не как gold.

**P. M. Scharf, «Rāmopākhyāna» (издание 2003 года)** — дробная разметка самас:
classification + labeling, vigraha-vākya, dvandva, karmadhāraya, dvigu, dvitīyā–saptamī /
upapada / nañ / gati / prādi-tatpuruṣa, bahuvrīhi; в размеченном фрагменте — **401
ṣaṣṭhī-tatpuruṣa** (с. 14 фрагмента, landed
[H8603 §3.2](https://github.com/gasyoun/Uprava/blob/main/reports/YANDEX_SAMASA_PDF_READ_2026-11-27.md#L164-L205)).
Глоссарий даёт **только наиболее вероятный разбор** и альтернатив не маркирует (с. 18);
прежняя формулировка хаба о «явно помеченных неоднозначностях (§ II.D.2.h, II.D.3.c)»
фрагментом не подтверждена — сами пометки § II.D.* в нём не встречаются, это `не проверено`.
Полный [электронный читатель Sanskrit Library](https://sanskritlibrary.org/reader.html) содержит структурированные метки; для фрагмента 2003 г. (печатные с. 38–59) 32 разобранных примера с `vigraha` и привязкой к страницам/стихам выгружены по решению МГ 15-12-2026 (`W3.3`/`Z67`) в [`samasacakra/top1000/data/scharf_gold.tsv`](../samasacakra/top1000/data/scharf_gold.tsv) ([квитанция прав](../samasacakra/top1000/data/scharf_rights_receipt.md), [отчёт о дедупликации](../reports/SCHARF_RIGHTS_AND_DEDUP_2026-12-15.md)).
Аналогично
`csl-orig` [`COMPOUND_MARKER_TYPOGRAPHY_CENSUS_CDSL_2026.md`](https://github.com/gasyoun/SanskritLexicography/blob/master/docs/COMPOUND_MARKER_TYPOGRAPHY_CENSUS_CDSL_2026.md)
описывает типографику составных слов, не их класс. `MWderivations/issue15` размечает
**природу правого члена**, а не тип самасы. Внешние наборы, упомянутые в FINDINGS §449 —
Krishna et al. (2016, 4 класса) и идентификатор Kulkarni SCL — в поместье не лежат.

Диссертация **идентифицирована** — Patel Preeti Khimji, *E-Teaching Capsule for
Śrīmad-Bhagavad-Gītā*, University of Hyderabad, 2018 (рук. Amba P. Kulkarni); landed отчёт
[H8604, §1](https://github.com/gasyoun/Uprava/blob/main/reports/H8604_REPORT_KULKARNI_GITA_COMPOUNDS_2026-11-28.md#L5-L21),
глава 8, с. 165–186. Агрегаты: Табл. 8.1 (с. 167) — 1 514 словоформ-композитов;
**Табл. 8.3 (с. 172)**: татпуруша 759 · бахуврихи 390 · двандва 27 · авйайибхава 14
из 1 190 двучленных; татпуруша-подтипы — §8.4.1, с. 173–174 (973 тег-инстанса);
кармадхарая 207 (с. 177–179); бахуврихи 526 (с. 180–182); двандва 160, авйайибхава 23
(с. 184–185). **Вердикт — estimate-only:** числа тезиса остаются оценкой и контекстом и
не входят в частотный слой колеса — точного совпадения метки с 58 листьями нет, база
подсчёта (тег-инстанс со вложенными узлами) не равна базе gold
([H8604 §4](https://github.com/gasyoun/Uprava/blob/main/reports/H8604_REPORT_KULKARNI_GITA_COMPOUNDS_2026-11-28.md#L59-L70));
`row-level parity: UNAVAILABLE`
([§5a](https://github.com/gasyoun/Uprava/blob/main/reports/H8604_REPORT_KULKARNI_GITA_COMPOUNDS_2026-11-28.md#L76-L78)).
Числовое совпадение «759» — ложная приманка: тезисные 759 = двухкомпонентные татпуруши,
kosha-759 = все однозначные композиты, внутри которых TP всего 458
([H8604 §3](https://github.com/gasyoun/Uprava/blob/main/reports/H8604_REPORT_KULKARNI_GITA_COMPOUNDS_2026-11-28.md#L40-L57)).
[Диссертация](https://sanskrit.uohyd.ac.in/faculty/amba/PUBLICATIONS/Student_Thesis/Preeti_PhD.pdf).

## 5. Ограничения, которые важно помнить

1. В DCS **нет аннотации типа самасы** (841 052 члена композитов, 396 571 предложение):
   любой «тип» в частотном списке — результат классификатора, не ground truth
   ([FINDINGS §449](https://github.com/gasyoun/SanskritLexicography/blob/master/FINDINGS.md)).
2. **Две пары, которые нельзя сливать.** (а) Пять измеренных долей — Table 5 (с. 14)
   Kulkarni & Anil Kumar: fine-grain теги T6 / K1 / Bs6 / Tn / U среди ≈ 64 000 двучленных
   композитов размеченного корпуса Консорциума (600K); это **не** распределение по
   58 подтипам колеса — полного такого распределения нет ни в одном прочитанном PDF
   (H8603 §4). (б) > 32 000 уникальных размеченных композитов UoHyd — **исходный набор**;
   9 952 (A 239 / BV 4 271 / T 4 266 / D 1 176) — отфильтрованная экспериментальная
   выборка из него (H8603 §3.3–§3.5). Ни одна строка хаба эти пары не суммирует.
   ADR 0002 запрещает приписывать долю по неточному совпадению метки.
3. 58 канонических примеров колеса — педагогический артефакт, не корпусная выборка;
   частотный слой по ним был бы нечестным (FINDINGS §449).
4. В [топ-1000](../samasacakra/top1000/) метки получены по правилам классификации и замороженному JEV-прогону (`972` tatpuruṣa / `18` dvigu / `10` unknown; на перекрытиях `CANONICAL_DB` даёт `2/5`, на внешнем золоте `macro_f1 = 0,2933` — подробнее в [`W3_1_2_TOP1000_DRUMAM_AUDIT_2026-12-16.md`](../reports/W3_1_2_TOP1000_DRUMAM_AUDIT_2026-12-16.md)).
   Полного корпусного распределения по всем подтипам и сопоставимого знаменателя для
   дополнительных лепестков пока нет. Строки по Яндекс.Диску опираются на landed H8603
   с page-ref; нечитаемое (скан `samasa_chakram.pdf`) отмечено placeholder'ом.
5. Диссертация Патель идентифицирована (H8604); её числа — estimate-only, построчная
   сверка с kosha недоступна (`row-level parity: UNAVAILABLE`), полная сверка ждёт
   токенной разметки той же редакции.
