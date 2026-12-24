# Список 32 пластин M2 на внешнюю сверку Э. З. Лейтан (2027)

_Created: 24-12-2026 · Связано с `W2.2` / `D-7` и [ROADMAP_2026_2027.md](ROADMAP_2026_2027.md)_

**Статус:** все `32` пластины (`17` `M2-B1` + `15` `M2-B2`) **одобрены МГ 24-12-2026 для пилотного выпуска M2** (`69 approved / 1 withheld`, где единственной удержанной остаётся историческая геометрия `uddama-plate-historical`, заменённая голосованием D5). Этот реестр сохраняет полный перечень для последующей внешней научной сверки Э. З. Лейтан в 2027 году.

## Сопутствующие вопросы для сверки

1. **Опечатки исходного экспорта (`leitan/leitan-samasa-konspekt-export-15-07-2026.txt`):**
   - `krsnasarpa-m2b1` (L322): в экспорте `kraṣṇasarpaḥ` (нормализовано к `kṛṣṇa-sarpaḥ`).
   - `uddhrtaudana-m2b2` (L449): в экспорте `uddhṛtaudanāḥ` (нормализовано к `uddhṛta-odanā`).
2. **Конвенция `yasya saḥ` против краткой формы `yasya` в *bahuvrīhi*:**
   - На данный момент в репозитории сосуществуют две нормы (точный срез `origin/main` `ddb8aa7`, только записи с относительными местоимениями `yam/yena/yasmai/yasya/yasyāḥ/yasmin/yasmāt/yayoḥ/yeṣām`):
     - `samasacakra/samasacakra-taxonomy.json` (*bahuvrīhi*): **`0` с `saḥ/sā/tat` · `15` без демонстратива**.
     - `teaching-pack/example_pack_manifest.json`: **`2` с `saḥ` (`pancagavadhana`, `janmarogamaranadi`) · `15` без демонстратива**.
     - `docs/drumam/index.html` (строки `key:'r_*'`): **`15` с `saḥ/sā/tat` · `1` без (`puraḥphalaḥ`)**.
   - Подробные аргументы за **краткую форму без `saḥ`** и расширенный корпус примеров — в разделе ниже. МГ оставил `saḥ` в `pancagavadhana` (решение 24-12-2026); единую редакционную норму рекомендуется утвердить при внешней сверке 2027 г.
3. **Пластина `yatha` (`yathasaktidattannapanadanapunyaphalabhagi`, `approved`):**
   - По решению МГ 24-12-2026 существующий 9-членный пример сохранён как единственная пластина лепестка `yatha`.

## Аргументы в пользу краткой *bahuvrīhi*-виграхи (без `saḥ`)

Традиционная *laukika-vigraha* (бытовое развёртывание в грамматиках и комментариях) часто завершается относительным местоимением (`yasya`, `yena`, `yasyāḥ`, `yasmai`, `yasmin`, `yam`) **без** коррелятива `saḥ`/`sā`/`tat`. Аргументы в пользу такой краткой записи:

1. **Традиционная комментаторская экономия (*lāghava*):** в классических *vṛtti* и *ṭīkā* демонстратив `saḥ` опускается как избыточный — само падежно-родовое окончание композита в тексте уже указывает на внешний референт (*anyapadārtha*).
2. **Не фиксирует лишнюю форму им. п. ед. ч. м. р.:** добавление `saḥ` неявно закрепляет форму `mas. nom. sg.`, хотя сам *bahuvrīhi* склоняется в контексте (например, *pītāmbaram* в вин. п., *cakrapāṇeḥ* в род. п., *abhāryāḥ* во мн. ч., *dharma-parām* в ж. р.). Краткая формула `pītam ambaraṃ yasya` нейтральнее при переносе из словаря в фразу.
3. **Работает с любым родом и одушевлённостью без подстановки `[grāmaḥ]`/`[sthālī]`:** для неодушевлённых и женских референтов (`dharmapara-m2b1`, `uddhrtaudana-m2b2`, `virapurusa-m2b2`, `praptodaka-m2b2`) в `saḥ`-записи приходится либо менять `saḥ` → `sā`/`tat`, либо искусственно вводить конкретное определяемое слово в квадратных скобках (`[sthālī]`, `[grāmaḥ]`). Остановка на `yasyāḥ` / `yasmin` / `yam` не смешивает лексическую схему композита с единичным контекстным существительным.
4. **Единообразие с уже опубликованной таксономией и пакетом пластин:** краткая форма уже доминирует в `samasacakra-taxonomy.json` (`15/15`) и в `example_pack_manifest.json` (`15/17`), а также внутри вложенных разборов (ср. `cakrapanicaranakamalasevaphalam`: `cakraṃ pāṇau yasya` — без `saḥ`, потому что внутри более длинного слова внешний референт ещё не стоит в им. п.).
5. **Меньше визуального шума в схемах *Klammerdiagramm* и карточках колеса:** на компактных SVG-пластинах и в узком боковом окне колеса дополнительное `saḥ` не несёт новой морфологической информации о внутренней связи членов, но удлиняет строку виграхи.

> **Контраргумент (почему `Drumam` сейчас держит `saḥ`):** в тренажёре для русскоязычных учеников `yasya saḥ` («**тот**, чьё…») нагляднее маркирует экзоцентричность (*anyapadārtha*) и сдвиг рода (напр., *dhana-* ср. р. vs. *pañca-gava-dhanaḥ* м. р., *bāhu-* м. р. vs. *dīrghabāhuḥ*). Компромисс для сверки 2027 г.: краткая форма `yasya` как словарно-таксономическая норма (`taxonomy`, `EXAMPLE_PACK`, SVG) и опциональное `(saḥ)` в скобках в учебных подсказках.

### Сравнительная таблица примеров из репозитория

| Подтип / падеж | Композит | Краткая форма (без `saḥ`) | Полная форма (с `saḥ`/`sā`) | Где в репо |
|---|---|---|---|---|
| `dvitīyārtha` (`yam`) | *prāpta-udakaḥ* | `prāptam udakaṃ yam` | `prāptam udakaṃ yaṃ [sa grāmaḥ]` | `praptodaka-m2b2` (L440) |
| `tṛtīyārtha` (`yena`) | *ūḍha-rathaḥ* | `ūḍho ratho yena` | `ūḍho ratho yena saḥ` | `udharatha-m2b2` (L442) |
| `caturthyartha` (`yasmai`) | *upahata-paśuḥ* | `upahataḥ paśur yasmai` | `upahataḥ paśur yasmai saḥ` | `upahatapasu-m2b2` (L446) |
| `pañcamyartha` (`yasyāḥ`, ж. р.) | *uddhṛta-odanā* | `uddhṛta odano yasyāḥ` | `uddhṛta odano yasyāḥ sā [sthālī]` | `uddhrtaudana-m2b2` (L449) |
| `ṣaṣṭhyartha` (`yasya`) | *pīta-ambaraḥ* | `pītam ambaraṃ yasya` | `pītam ambaraṃ yasya saḥ` | `pitambara-pr95` / `Drumam` |
| `saptamyartha` (`yasmin`) | *vīra-puruṣaḥ* | `vīrāḥ puruṣā yasmin` | `vīrāḥ puruṣā yasmin sa [grāmaḥ]` | `virapurusa-m2b2` (L455) |
| `vyadhikaraṇa` loc. (`yasya`) | *cakra-pāṇiḥ* | `cakraṃ pāṇau yasya` | `cakraṃ pāṇau yasya saḥ` | `cakrapani-pr95` / `Drumam` |
| `vyadhikaraṇa` gen. (`yasya`) | *candra-kāntiḥ* | `candrasyeva kāntir yasya` | `candrasyeva kāntir yasya saḥ` | `candrakanti-m2b2` (L496) |
| `nañ-bahuvrīhi` (`yasya`) | *a-bhāryaḥ* | `avidyamānā bhāryā yasya` | `avidyamānā bhāryā yasya saḥ` | `abharya-m2b1` (L461) |
| `prādi-bahuvrīhi` (`yena`) | *pra-añjaliḥ* | `prabaddho ñjalir yena` | `prabaddho ñjalir yena saḥ` | `pranjali-m2b2` (L471) |
| `X-para` (ж. р., `yasyāḥ`) | *dharma-parā* | `dharmaḥ paraṃ yasyāḥ` | `dharmaḥ paraṃ yasyāḥ sā` | `dharmapara-m2b1` (L612) |
| `āhitāgnyādi` (`yena`) | *āhita-agniḥ* | `āhito gnir yena` | `āhito gnir yena saḥ` | `ahitagni-m2b2` (L577) |
| `vibhakti-bahuvrīhi` (`yasya`) | *bhava-netra-janmā* | `bhavasya netrāj janma yasya` | `bhavasya netrāj janma yasya saḥ` | `bhavanetrajanma-m2b2` (L585) |
| `kiṃ-bahuvrīhi` (`yasya`) | *kiṃ-lakṣaṇaḥ* | `kiṃ lakṣaṇaṃ yasya` | `kiṃ lakṣaṇaṃ yasya saḥ` | `kimlaksana-m2b2` (L596) |
| `uttarapade` (`yasya`) | *pañca-gava-dhanaḥ* | `pañca gāvo dhanaṃ yasya` | `pañca gāvo dhanaṃ yasya saḥ` | `pancagavadhana` (`approved`, сохранено `saḥ`) |
| `ādi`-вложение (`yasya`) | *janma-roga-maraṇa-ādiḥ* | `janma ca rogaś ca maraṇaṃ ca ādayaḥ yasya` | `... yasya sa bhāvaḥ` | `janmarogamaranadi` (`approved`) |
| вложенный `bv` внутри длинного слова | *cakra-pāṇi-caraṇa-…* | `cakraṃ pāṇau yasya` (внутри `caraṇa-kamala-…`) | *(в составе не употребляется с `saḥ`)* | `cakrapanicaranakamalasevaphalam` |
| `puraḥphalaḥ` (`Drumam` исключение) | *puraḥ-phalaḥ* | `pratyāsannāni phalāni yasya` | `pratyāsannāni phalāni yasya saḥ` | `docs/drumam/index.html` |

## Batch `M2-B1` (17 пластин)

| # | Pack ID | Leaf | Compound | Виграха / глосса | Якорь |
|---:|---|---|---|---|---|
| 1 | `prapitamaha-m2b1` | `pradi-tp` | *pra-pitāmahaḥ* | `pragataḥ pitāmahaḥ` («прадед») | L239 |
| 2 | `krsnasarpa-m2b1` | `visesanapurvapada` | *kṛṣṇa-sarpaḥ* | `kṛṣṇaś cāsau sarpaś ca` («чёрная змея»; опечатка экспорта `kraṣṇasarpaḥ`) | L322 |
| 3 | `gunabuddhi-m2b1` | `sambhavana` | *guṇa-buddhiḥ* | `guṇa iti buddhiḥ` («представление «качество»») | L389 |
| 4 | `abharya-m2b1` | `nan-bv` | *a-bhāryaḥ* | `avidyamānā bhāryā yasya` («неженатый») | L461 |
| 5 | `saputra-m2b1` | `saha` | *sa-putraḥ* | `saha putreṇa` («вместе с сыном») | L477 |
| 6 | `dharmapara-m2b1` | `para` | *dharma-parā* | `dharmaḥ paraṃ yasyāḥ` («преданная Дхарме», Rām. 5.4.16) | L612 |
| 7 | `dehamatram-m2b1` | `matra` | *deha-mātram* | `deha eva` («всего лишь тело») | L296 |
| 8 | `adhihari-m2b1` | `vibhakti-av` | *adhi-hari* | `harau iti` («касательно Хари») | L708 |
| 9 | `upagangam-m2b1` | `samipa` | *upa-gaṅgam* | `gaṅgāyāḥ samīpam` («близ Ганги») | L723 |
| 10 | `sumagadham-m2b1` | `samrddhi` | *su-magadham* | `magadhānāṃ samṛddhiḥ` («процветание Магадхи») | L728 |
| 11 | `duryavanam-m2b1` | `vyrddhi` | *dur-yavanam* | `yavanānāṃ vyṛddhiḥ` («нужда варваров») | L735 |
| 12 | `nirmaksikam-m2b1` | `arthabhava` | *nir-makṣikam* | `makṣikāṇām abhāvaḥ` («безмушно») | L742 |
| 13 | `atihimam-m2b1` | `atyaya` | *ati-himam* | `himasya atyayaḥ` («конец мороза») | L756 |
| 14 | `atinidram-m2b1` | `asamprati` | *ati-nidram* | `nidrāṃ samprati na yujyate` («не ко сну») | L765 |
| 15 | `itihari-m2b1` | `sabda` | *iti-hari* | `hari-śabdasya prādurbhāvaḥ` («выговаривание «Хари»») | L773 |
| 16 | `anuratham-m2b1` | `pascat` | *anu-ratham* | `rathasya paścāt` («вслед за повозкой») | L780 |
| 17 | `pratigramam-m2b1` | `vipsa` | *prati-grāmam* | `grāmaṃ grāmaṃ prati` («в каждой деревне») | L790 |

## Batch `M2-B2` (15 пластин)

| # | Pack ID | Leaf | Compound | Виграха / глосса | Якорь |
|---:|---|---|---|---|---|
| 1 | `puraskara-m2b2` | `gati` | *puras-kāraḥ* | `puras + √kṛ` («почитание, поставление вперёд») | L246 |
| 2 | `gopalabala-m2b2` | `visesyapurvapada` | *gopāla-bālaḥ* | `gopālaś cāsau bālaś ca` («мальчик-пастушок») | L342 |
| 3 | `praptodaka-m2b2` | `dvitiyartha` | *prāpta-udakaḥ* | `prāptam udakaṃ yam [grāmaḥ]` («деревня, до которой дошла вода») | L440 |
| 4 | `udharatha-m2b2` | `trtiyartha` | *ūḍha-rathaḥ* | `ūḍho ratho yena` («бык, тянущий повозку») | L442 |
| 5 | `upahatapasu-m2b2` | `caturthyartha` | *upahata-paśuḥ* | `upahataḥ paśur yasmai` («Рудра, которому забивают скот») | L446 |
| 6 | `uddhrtaudana-m2b2` | `pancamyartha` | *uddhṛta-odanā* | `uddhṛta odano yasyāḥ [sthālī]` («кастрюля...»; опечатка экспорта `uddhṛtaudanāḥ`) | L449 |
| 7 | `virapurusa-m2b2` | `saptamyartha` | *vīra-puruṣaḥ* | `vīrāḥ puruṣā yasmin [grāmaḥ]` («деревня героев») | L455 |
| 8 | `candrakanti-m2b2` | `gen-bv` | *candra-kāntiḥ* | `candrasyeva kāntir yasya` («лунной красоты (Рама)») | L496 |
| 9 | `pranjali-m2b2` | `pradi-bv` | *pra-añjaliḥ* | `prabaddho ñjalir yena` («со сложенными ладонями») | L471 |
| 10 | `dvitra-m2b2` | `sankhya` | *dvi-trāḥ* | `dvau vā trayo vā` («два-три») | L548 |
| 11 | `daksinapurva-m2b2` | `dig` | *dakṣiṇa-pūrvā* | `dakṣiṇasyāḥ pūrvasyāś ca diśor antarālam` («юго-восток») | L557 |
| 12 | `kesakesi-m2b2` | `adverbial` | *keśā-keśi* | `keśeṣu keśeṣu gṛhītvā` («волос-к-волосу») | L561 |
| 13 | `ahitagni-m2b2` | `ahitagni` | *āhita-agniḥ* | `āhito gnir yena` («разложивший [ритуальный] огонь») | L577 |
| 14 | `bhavanetrajanma-m2b2` | `vibhakti-bv` | *bhava-netra-janmā* | `bhavasya netrāj janma yasya` (Kumārasambhava 3.75 via Mallinātha) | L585 |
| 15 | `kimlaksana-m2b2` | `kim` | *kiṃ-lakṣaṇaḥ* | `kiṃ lakṣaṇaṃ yasya` («какова характеристика?») | L596 |

_Dr. Mārcis Gasūns_
