# Drumam: политика семантических подсказок по узлам (W1.2)

_Created: 17-12-2026 · Anchor: `origin/main` (`e082642`) · Связано: [DRUMAM_CASE_MARKER_DECISIONS_08-12-2026.md](DRUMAM_CASE_MARKER_DECISIONS_08-12-2026.md), [DRUMAM_SEMANTIC_SIGNALS_15-12-2026.md](../reports/DRUMAM_SEMANTIC_SIGNALS_15-12-2026.md), [DRUMAM_HINT_COVERAGE_23-12-2026.md](../reports/DRUMAM_HINT_COVERAGE_23-12-2026.md), [SC_H2_MULTISOURCE_PRIOR_ABLATION_2026-12-16.md](../reports/SC_H2_MULTISOURCE_PRIOR_ABLATION_2026-12-16.md)_

Этот документ задаёт письменную политику для четырёх узлов волны **W1.2** (`ask_bv_role`, `ask_dvandva_or_ubhaya`, `ask_same_case`, `check_avyayi`) в рамках развилки **D-6** из [ROADMAP_2026_2027.md](ROADMAP_2026_2027.md): утвердительная подсказка (`yes`/`no`) допустима **только при 100% точности на `CANONICAL_DB` и `0` вреда во всех достижимых состояниях**; при невыполнении этого условия узел даёт лишь формальный контр-сигнал, «неоднозначно» или молчит.

## 1. Общие инварианты (D-6 + SC-H2)

1. **Запрет корпусных униграммных априоров:** эксперимент `SC-H2` ([отчёт](../reports/SC_H2_MULTISOURCE_PRIOR_ABLATION_2026-12-16.md)) перевёл priors-по-основам (`norm_s1_s2`) в статус **`DEFER`** (провал OOD `79.17%`, `1 gain < 5 harms` и каноническая симуляция `2 < 4`). Частотные priors основ из `top1000`/DCS не встраиваются в `getAutoSuggestion()`.
2. **Запрет мажоритарных угадываний:** на всех четырёх узлах базовые классы перекошены (`80–100%`), но утверждение majority-класса без морфологического свидетельства немедленно нарушает порог `0` вреда на меньшинстве (`29` yes в `ask_bv_role`, `2` yes в `ask_dvandva_or_ubhaya`, `29` yes в `ask_same_case`).
3. **Разделение формальных контр-сигналов и семантики:** формальные детекторы (`detectAlukEnding`, `suggestCaseByUttarapada`, `detectNumeral` с точным совпадением основы) уже работают на этих узлах с `0` вреда. Семантические подсказки подключаются только после появления лексического/контекстного источника, проходящего гейт `0` вреда во всех состояниях (`3,060` состояний по `204` словам `CANONICAL_DB`).
4. **Примечание к замеру 15-12-2026:** [`reports/DRUMAM_SEMANTIC_SIGNALS_15-12-2026.md`](../reports/DRUMAM_SEMANTIC_SIGNALS_15-12-2026.md) был снят до W1.1 rescue (`166`/`142`/`10`). Живые числа на `204` эталонах приведены в §2 (сверяются с [`reports/DRUMAM_HINT_COVERAGE_23-12-2026.md`](../reports/DRUMAM_HINT_COVERAGE_23-12-2026.md)).

## 2. Политика по каждому узлу (W1.2)

| Узел | Живой срез `CANONICAL_DB` (204 слова) | Текущее покрытие (`getAutoSuggestion`) | Достаточный сигнал (данные) | Политика при отсутствии данных (D-6) | Статус реализации |
|---|---|---|---|---|---|
| `ask_bv_role` | `174` кратч. путей: `29` Yes (`16.7%`) / `145` No (`83.3%`) | **`41/174` (`23.6%`)** — все `41` `No` (`agree=41, other=0, none=133`) через `detectAlukEnding` и `suggestCaseByUttarapada` ([`drumam.js`](../drumam/src/drumam.js)) | Таблица родов правой основы + род/число определяемого слова (критерий Ruppel p.141: род композита ≠ род `uttarapada`) | Утверждать `No` только по формальным `aluk`/`uttarapada`-маркерам; MW-несовпадение родов на омонимах дало лишь `1/29` recall (оставлено выключенным по `D-6`) | Формальная часть заведена; MW-проверка родов отложена (`23-12-2026`, `#197`) |
| `ask_dvandva_or_ubhaya` | `16` кратч. путей: `2` Yes (`12.5%`) / `14` No (`87.5%`) | **`10/16` (`62.5%`)** — `4` `No` (strict non-`mfn` noun+noun) + `6` `ambiguous` (`mfn`-both), `other=0, none=6` (MW `W12_MW_LEXICON.pos`) | Частеречный словарь (POS) для обоих членов разбиения из MW (`csl-orig/v02/mw/mw.txt` @ `6fc1ae9`) | `No` только если **все** части в MW строго не-`mfn` существительные; `ambiguous` если **все** части имеют `mfn.`; иначе молчать | Подключено по `D-6` (`23-12-2026`, `#197`, `0` вреда) |
| `ask_same_case` | `145` кратч. путей: `29` Yes (`20.0%`) / `116` No (`80.0%`) | **`45/145` (`31.0%`)** — `41` `No` (`aluk`/`uttarapada`) + `4` `Yes` (`detectNumeral` с точным совпадением основы для `dvigu`: `trilokaḥ`, `saptarṣayaḥ`, `pañcagavam`, `trilokī`) | Инвентарь падежей виграхи / грамматические отношения между членами | Утверждать `No` по `aluk`/`uttarapada` и `Yes` по точному `dvigu`-числительному; MW left-POS (`mfn`: `KM=14, TP=43`; strict noun: `KM=13, TP=58`) не разделяет классы, поэтому для остальных `100` слов молчать | Формальная часть заведена; MW left-POS отклонён по `D-6` (`23-12-2026`, `#197`) |
| `check_avyayi` | `14` кратч. путей: `14` Yes (`100.0%`), но **`13` `prādi`-эталонов** (`11` `r_tp_pradi` + `2` `r_bv_pradi`) на достижимых путях требуют `No` | **`11/14` (`78.6%`)** — `agree=11, other=0, none=3` (MW `W12_MW_LEXICON.ind` **и** подтверждённый преверб/avyaya) | Лемма отмечена в MW как `ind.` **и** первый член — преверб/avyaya (исключает `akāraṇam`, `daṇḍādaṇḍi`) | `Yes` (`likely`) только при одновременном `MW ind.` + `preverb/avyaya` (с оговоркой о контексте `nirmakṣikam`); не-`ind.` оставлять без утверждения (напр. `upakṛṣṇam` в MW `mfn.`) | Подключено по `D-6` (`23-12-2026`, `#197`, `0` вреда) |

## 3. Ловушка BFS в замере `check_avyayi`

В [`reports/DRUMAM_SEMANTIC_SIGNALS_15-12-2026.md`](../reports/DRUMAM_SEMANTIC_SIGNALS_15-12-2026.md) у `check_avyayi` показано `100.0% Yes`, потому что скрипт [`scripts/measure_semantic_signals.mjs`](../scripts/measure_semantic_signals.mjs) обходит граф **кратчайшим путём**: для `prādi-tatpuruṣa` и `prādi-bahuvrīhi` ветка `start → No → ask_dvandva → ask_bv_role` на один шаг короче, чем `start → Yes → check_avyayi → No → ask_dvandva_2 → ask_bv_role`.

На реальном пути ученика (который на шаге `start` честно отвечает «Да», видя преверб) в `CANONICAL_DB` **13** `prādi`-эталонов (`anumānam`, `vijñānam`, `pravātaḥ`, `prācāryaḥ` и др.) попадают в `check_avyayi` с правильным ответом **`No`**. Поскольку тест `drumam/tests/clickthrough.test.mjs` проверяет вред по **всем `3,060` достижимым состояниям**, утверждающая подсказка `Yes` на `check_avyayi` немедленно создаст вредные подсказки. Поэтому узел `check_avyayi` обязан либо молчать, либо давать максимум «неоднозначно» при наличии контекста/окончания `-am`.

## 4. Условие приёмки любых будущих правок W1.2

Любая новая семантическая подсказка на узлах W1.2 принимается только при одновременном выполнении:
1. Рулинг МГ по развилке **`D-6`** зафиксирован (подтверждение порога `100%` / `0` вреда или иной политики для «неоднозначно»).
2. `node drumam/tests/clickthrough.test.mjs` фиксирует `0 HARMFUL` на кратчайших путях и `0 harmful` по всем достижимым состояниям (`ALL_STATES_HINT_HARM_BASELINE = 0`).
3. `node scripts/hint_coverage_dashboard.mjs` перегенерирован и синхронизирован с `docs/drumam/index.html` (`--check` зелёный в `python scripts/run_all_checks.py`).

_Dr. Mārcis Gasūns_
