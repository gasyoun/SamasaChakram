# Reviewed reading example pack (H8028)

_Generated from `example_pack_manifest.json` — do not hand-edit; run `python scripts/check_example_pack.py --render-md`._

**Version** 0.1.0 · **created** 2026-11-11 · **spec** Uprava handoff H8028 (class: data, gate: none) — source-linked reviewed compound teaching pack for the first reading pilot

## Scope & coverage

- **Includes**: All 70 registered klammerdiagramm render configs (config + SVG + HTML, plus PNG where rendered) as the rendered reading subset, cross-linked to their samasacakra-taxonomy.json leaves where the leaf example matches the rendered compound.
- **Coverage**: rendered_examples = 70 · taxonomy_leaves = 58 · taxonomy_leaves_with_diagram_link = 58 · family_illustration_links = 0 · correction_canaries = 3
- **No quota**: No example count, lesson count or effectiveness threshold is invented here; coverage is exactly what the repository renders (70) and what the wheel carries (58 leaves).

- **Excluded**: 0 taxonomy leaves without a rendered diagram — wheel examples only, not yet drawn; not part of the rendered reading subset.
- **Excluded**: klammerdiagramm-uddama-plate-historical — superseded reading (MG vote D5, 16-07-2026); retained as geometry-calibration reference, withheld from the lesson subset.
- **Excluded**: Taxonomy diagram links whose linked render does not contain the leaf's example word (family/type illustrations) — audited under `taxonomy_link_audit`, not treated as example provenance (0 remaining after Q1 resolution).

## Examples

| id | status | category | translation (lang) | provenance | reviewer |
|---|---|---|---|---|---|
| `uddama-leitan` | ✅ approved | mixed | ru: природа которой подобна [природе] Луны для массы тьмы, котор… | klammerdiagramm-uddama-leitan.json | MG vote D5, 16-07-2026 (H997); gallery §1 (klammerdiagramm-worked-exam |
| `uddama-plate-historical` | 🚫 withheld | pure right-branching chain (superseded by D5) | ru: (same strophe as uddama-leitan — translation rides on the ca… | klammerdiagramm-uddama-plate-historical.json | plate reading signed off 15-07-2026; historical render is an editable  |
| `abhijnanasakuntalam` | ✅ approved | tatpuruṣa title compound (first member = dvandva) | ru: узнавание и Шакунтала («Абхиджняна-Шакунтала»)… | klammerdiagramm-abhijnanasakuntalam.json | gallery §2 (asked — degenerate but confirmed); case-label correction d |
| `rajarsivamsah` | ✅ approved | karmadhāraya (appositional) inside tatpuruṣa | ru: царь-провидец… | klammerdiagramm-rajarsivamsah.json | gallery §3 (nesting ASKED and confirmed); taxonomy leaf appositional |
| `hastyasvarathaghosah` | ✅ approved | dvandva block + tatpuruṣa head | en: the din of elephants, horses and chariots… | klammerdiagramm-hastyasvarathaghosah.json | gallery §4 (II часть asked — a valid answer); MG dvandva law 15-07-202 |
| `sitosnasukhaduhkhadah` | ✅ approved | dvandva of dvandvas + upapada-tatpuruṣa head | en: giving cold-and-heat, pleasure-and-pain… | klammerdiagramm-sitosnasukhaduhkhadah.json | gallery §5 (asked; flat four-member alternative recorded) |
| `cakrapanicaranakamalasevaphalam` | ✅ approved | bahuvrīhi (locative vyadhikaraṇa) + karmadhāraya + tatpuruṣa spine | ru: с диском в руке (Вишну) — [плод] служения лотос-стопам… | klammerdiagramm-cakrapanicaranakamalasevaphalam.json | gallery §6 (nesting ASKED); taxonomy leaf loc-bv |
| `sankhacakragadapanicaranakamalaseva` | ✅ approved | dvandva + bahuvrīhi + karmadhāraya + tatpuruṣa in one word | en: service to the lotus-feet of the Conch-Discus-Mace-Handed… | klammerdiagramm-sankhacakragadapanicaranakamalaseva.json | gallery §7 (nesting ASKED) |
| `sankhabherinadahastyasvaghosapurnanagaram` | ✅ approved | two dvandva blocks + dvandva-of-tatpuruṣas + tatpuruṣa chain | en: the city filled with the sound of conches-and-kettledrums an… | klammerdiagramm-sankhabherinadahastyasvaghosapurnanagaram.json | gallery §8 (nesting ASKED) |
| `yathasaktidattannapanadanapunyaphalabhagi` | ✅ approved | avyayībhāva + dvandva + karmadhāraya + tatpuruṣa + upapada head | ru: по силам… | klammerdiagramm-yathasaktidattannapanadanapunyaphalabhagi.json | gallery §9 (nesting and II часть ASKED); MG avyayībhāva ruling 15-07-2 |
| `yathavidhigandhapuspanilakanthapadapadmapujaphalam` | ✅ approved | all five samāsa kinds | en: the fruit of the worship, performed according to rule with i… | klammerdiagramm-yathavidhigandhapuspanilakanthapadapadmapujaphalam.json | gallery §10 (nesting and II часть ASKED per contract) |
| `yatpadambhojasevarucisucimanasam` | ✅ approved | upamita pair inside a right-branching chain (bahuvrīhi protasis, yat-) | ru: за счёт светa служения стопам-лотосам которой чистотой восси… | klammerdiagramm-yatpadambhojasevarucisucimanasam.json | comparison §3.3 (II часть asked); source strophe pinned in the Leitan  |
| `janmarogamaranadi` | ✅ approved | X-ādi bahuvrīhi over a dvandva block | ru: такое бытие, начальные элементы которого — это рождение, бол… | klammerdiagramm-janmarogamaranadi.json | comparison §3.1 (II часть asked); Leitan conspectus vigraha + RU trans |
| `pancagavadhana` | ✅ approved | dvigu (karmadhāraya subtype) inside tatpuruṣa | ru: чьё богатство — пять коров… | klammerdiagramm-pancagavadhana.json | MG vote D1, 16-07-2026 (H997); comparison §3.2; gallery §3.2 |
| `tribhuvana` | ✅ approved | dvigu samāhāre (collective) | ru: троемирье… | klammerdiagramm-tribhuvana.json | MG vote D1, 16-07-2026 (H997); taxonomy leaf samahare-dvigu |
| `panipadamukha` | ✅ approved | samāhāra-dvandva (collective) | ru: руки, ноги и лицо (вместе)… | klammerdiagramm-panipadamukha.json | MG vote D2, 16-07-2026 (H997); taxonomy leaf samahara-dv |
| `rajadanta` | ✅ approved | ekadeśin / prathamā-tatpuruṣa | ru: передний зуб… | klammerdiagramm-rajadanta.json | MG vote D3, 16-07-2026 (H997); taxonomy leaf prathama (formerly ekades |
| `vanantara` | ✅ approved | mayūravyaṃsakādi / X-antara bahuvrīhi | ru: другой лес… | klammerdiagramm-vanantara.json | MG vote D3, 16-07-2026 (H997); taxonomy leaf mayura |
| `sitosna` | ✅ approved | viśeṣaṇobhayapada-karmadhāraya | ru: тепло-холодная [вода]… | klammerdiagramm-sitosna.json | MG vote D6, 16-07-2026 (H997); taxonomy leaf ubhayapada |
| `sakapriyaparthivah` | ✅ approved | tatpuruṣa · madhyamapadalopin (elided middle member) | ru: царь-любитель овощей… | klammerdiagramm-sakapriyaparthivah.json | MG vote D4, 16-07-2026 (H997, corrected same day); gallery §11 |
| `gramagata-a4` | ✅ approved | dvitiya | ru: пошедший в деревню… | klammerdiagramm-gramagata.json | MG @DECIDE-D approved 21-12-2026 (consolidated review sheet, PR #185 + |
| `vakkalaha-a4` | ✅ approved | trtiya | ru: словесный спор… | klammerdiagramm-vakkalaha.json | MG @DECIDE-D approved 21-12-2026 (consolidated review sheet, PR #185 + |
| `yupadaru-a4` | ✅ approved | caturthi | ru: древесина для жертвенного столба… | klammerdiagramm-yupadaru.json | MG @DECIDE-D approved 21-12-2026 (consolidated review sheet, PR #185 + |
| `caurabhaya-a4` | ✅ approved | pancami | ru: страх перед вором… | klammerdiagramm-caurabhaya.json | MG @DECIDE-D approved 21-12-2026 (consolidated review sheet, PR #185 + |
| `vanavasa-a4` | ✅ approved | saptami | ru: проживание в лесу… | klammerdiagramm-vanavasa.json | MG @DECIDE-D approved 21-12-2026 (consolidated review sheet, PR #185 + |
| `nanabrahmana-a4` | ✅ approved | nan-tp | ru: не-брахман… | klammerdiagramm-nanabrahmana.json | MG @DECIDE-D approved 21-12-2026 (consolidated review sheet, PR #185 + |
| `yudhisthira-a4` | ✅ approved | aluk | ru: стойкий в битве… | klammerdiagramm-yudhisthira.json | MG @DECIDE-D approved 21-12-2026 (consolidated review sheet, PR #185 + |
| `meghasyama-a4` | ✅ approved | upamanapurvapada | ru: тёмный, как туча… | klammerdiagramm-meghasyama.json | MG @DECIDE-D approved 21-12-2026 (consolidated review sheet, PR #185 + |
| `pancakapala-a4` | ✅ approved | taddhitarthe | ru: пятигоршечное [приношение]… | klammerdiagramm-pancakapala.json | MG @DECIDE-D approved 21-12-2026 (consolidated review sheet, PR #185 + |
| `purvakaya-pr95` | ✅ approved | prathama | ru: передняя [часть] тела… | klammerdiagramm-purvakaya.json | MG @DECIDE-D approved 21-12-2026 (consolidated review sheet, PR #95 ba |
| `rajaputra-pr95` | ✅ approved | sasthi | ru: сын царя… | klammerdiagramm-rajaputra.json | MG @DECIDE-D approved 21-12-2026 (consolidated review sheet, PR #95 ba |
| `kumbhakara-pr95` | ✅ approved | upapada | ru: горшечник… | klammerdiagramm-kumbhakara.json | MG @DECIDE-D approved 21-12-2026 (consolidated review sheet, PR #95 ba |
| `purusavyaghra-pr95` | ✅ approved | upamita | ru: человек-тигр… | klammerdiagramm-purusavyaghra.json | MG @DECIDE-D approved 21-12-2026 (consolidated review sheet, PR #95 ba |
| `samsararnava-pr95` | ✅ approved | rupaka | ru: океан — круговерть бытия… | klammerdiagramm-samsararnava.json | MG @DECIDE-D approved 21-12-2026 (consolidated review sheet, PR #95 ba |
| `pitambara-pr95` | ✅ approved | sasthyartha | ru: жёлтоодеждный (Хари)… | klammerdiagramm-pitambara.json | MG @DECIDE-D approved 21-12-2026 (consolidated review sheet, PR #95 ba |
| `cakrapani-pr95` | ✅ approved | loc-bv | ru: с диском в руке (Вишну)… | klammerdiagramm-cakrapani.json | MG @DECIDE-D approved 21-12-2026 (consolidated review sheet, PR #95 ba |
| `ragadayah-pr95` | ✅ approved | adi | ru: страсть и так далее… | klammerdiagramm-ragadayah.json | MG @DECIDE-D approved 21-12-2026 (consolidated review sheet, PR #95 ba |
| `ramakrsnau-pr95` | ✅ approved | itaretara | ru: Рама и Кришна… | klammerdiagramm-ramakrsnau.json | MG @DECIDE-D approved 21-12-2026 (consolidated review sheet, PR #95 ba |
| `prapitamaha-m2b1` | 🚫 withheld | pradi-tp | ru: прадед… | klammerdiagramm-prapitamaha.json | pending MG pack review (Month-2 Atlas M2-B1, 23-12-2026) |
| `krsnasarpa-m2b1` | 🚫 withheld | visesanapurvapada | ru: чёрная змея… | klammerdiagramm-krsnasarpa.json | pending MG pack review (Month-2 Atlas M2-B1, 23-12-2026) |
| `gunabuddhi-m2b1` | 🚫 withheld | sambhavana | ru: представление «качество»… | klammerdiagramm-gunabuddhi.json | pending MG pack review (Month-2 Atlas M2-B1, 23-12-2026) |
| `abharya-m2b1` | 🚫 withheld | nan-bv | ru: неженатый… | klammerdiagramm-abharya.json | pending MG pack review (Month-2 Atlas M2-B1, 23-12-2026) |
| `saputra-m2b1` | 🚫 withheld | saha | ru: вместе с сыном… | klammerdiagramm-saputra.json | pending MG pack review (Month-2 Atlas M2-B1, 23-12-2026) |
| `dharmapara-m2b1` | 🚫 withheld | para | ru: преданная Дхарме… | klammerdiagramm-dharmapara.json | pending MG pack review (Month-2 Atlas M2-B1, 23-12-2026) |
| `dehamatram-m2b1` | 🚫 withheld | matra | ru: всего лишь тело… | klammerdiagramm-dehamatram.json | pending MG pack review (Month-2 Atlas M2-B1, 23-12-2026) |
| `adhihari-m2b1` | 🚫 withheld | vibhakti-av | ru: касательно Хари… | klammerdiagramm-adhihari.json | pending MG pack review (Month-2 Atlas M2-B1, 23-12-2026) |
| `upagangam-m2b1` | 🚫 withheld | samipa | ru: близ Ганги… | klammerdiagramm-upagangam.json | pending MG pack review (Month-2 Atlas M2-B1, 23-12-2026) |
| `sumagadham-m2b1` | 🚫 withheld | samrddhi | ru: процветание Магадхи… | klammerdiagramm-sumagadham.json | pending MG pack review (Month-2 Atlas M2-B1, 23-12-2026) |
| `duryavanam-m2b1` | 🚫 withheld | vyrddhi | ru: нужда варваров… | klammerdiagramm-duryavanam.json | pending MG pack review (Month-2 Atlas M2-B1, 23-12-2026) |
| `nirmaksikam-m2b1` | 🚫 withheld | arthabhava | ru: безмушно… | klammerdiagramm-nirmaksikam.json | pending MG pack review (Month-2 Atlas M2-B1, 23-12-2026) |
| `atihimam-m2b1` | 🚫 withheld | atyaya | ru: конец мороза… | klammerdiagramm-atihimam.json | pending MG pack review (Month-2 Atlas M2-B1, 23-12-2026) |
| `atinidram-m2b1` | 🚫 withheld | asamprati | ru: не ко сну… | klammerdiagramm-atinidram.json | pending MG pack review (Month-2 Atlas M2-B1, 23-12-2026) |
| `itihari-m2b1` | 🚫 withheld | sabda | ru: выговаривание «Хари»… | klammerdiagramm-itihari.json | pending MG pack review (Month-2 Atlas M2-B1, 23-12-2026) |
| `anuratham-m2b1` | 🚫 withheld | pascat | ru: вслед за повозкой… | klammerdiagramm-anuratham.json | pending MG pack review (Month-2 Atlas M2-B1, 23-12-2026) |
| `pratigramam-m2b1` | 🚫 withheld | vipsa | ru: в каждой деревне… | klammerdiagramm-pratigramam.json | pending MG pack review (Month-2 Atlas M2-B1, 23-12-2026) |
| `puraskara-m2b2` | 🚫 withheld | gati | ru: почитание, поставление вперёд… | klammerdiagramm-puraskara.json | pending MG pack review (Month-2 Atlas M2-B2, 23-12-2026) |
| `gopalabala-m2b2` | 🚫 withheld | visesyapurvapada | ru: мальчик-пастушок… | klammerdiagramm-gopalabala.json | pending MG pack review (Month-2 Atlas M2-B2, 23-12-2026) |
| `praptodaka-m2b2` | 🚫 withheld | dvitiyartha | ru: деревня, до которой дошла вода… | klammerdiagramm-praptodaka.json | pending MG pack review (Month-2 Atlas M2-B2, 23-12-2026) |
| `udharatha-m2b2` | 🚫 withheld | trtiyartha | ru: бык, тянущий повозку… | klammerdiagramm-udharatha.json | pending MG pack review (Month-2 Atlas M2-B2, 23-12-2026) |
| `upahatapasu-m2b2` | 🚫 withheld | caturthyartha | ru: Рудра, которому забивают скот… | klammerdiagramm-upahatapasu.json | pending MG pack review (Month-2 Atlas M2-B2, 23-12-2026) |
| `uddhrtaudana-m2b2` | 🚫 withheld | pancamyartha | ru: кастрюля, из которой вычерпана каша… | klammerdiagramm-uddhrtaudana.json | pending MG pack review (Month-2 Atlas M2-B2, 23-12-2026) |
| `virapurusa-m2b2` | 🚫 withheld | saptamyartha | ru: деревня героев… | klammerdiagramm-virapurusa.json | pending MG pack review (Month-2 Atlas M2-B2, 23-12-2026) |
| `candrakanti-m2b2` | 🚫 withheld | gen-bv | ru: лунной красоты (Рама)… | klammerdiagramm-candrakanti.json | pending MG pack review (Month-2 Atlas M2-B2, 23-12-2026) |
| `pranjali-m2b2` | 🚫 withheld | pradi-bv | ru: со сложенными ладонями… | klammerdiagramm-pranjali.json | pending MG pack review (Month-2 Atlas M2-B2, 23-12-2026) |
| `dvitra-m2b2` | 🚫 withheld | sankhya | ru: два-три… | klammerdiagramm-dvitra.json | pending MG pack review (Month-2 Atlas M2-B2, 23-12-2026) |
| `daksinapurva-m2b2` | 🚫 withheld | dig | ru: юго-восток… | klammerdiagramm-daksinapurva.json | pending MG pack review (Month-2 Atlas M2-B2, 23-12-2026) |
| `kesakesi-m2b2` | 🚫 withheld | adverbial | ru: волос-к-волосу… | klammerdiagramm-kesakesi.json | pending MG pack review (Month-2 Atlas M2-B2, 23-12-2026) |
| `ahitagni-m2b2` | 🚫 withheld | ahitagni | ru: разложивший [ритуальный] огонь… | klammerdiagramm-ahitagni.json | pending MG pack review (Month-2 Atlas M2-B2, 23-12-2026) |
| `bhavanetrajanma-m2b2` | 🚫 withheld | vibhakti-bv | ru: рождённый из ока Бхавы… | klammerdiagramm-bhavanetrajanma.json | pending MG pack review (Month-2 Atlas M2-B2, 23-12-2026) |
| `kimlaksana-m2b2` | 🚫 withheld | kim | ru: какова характеристика?… | klammerdiagramm-kimlaksana.json | pending MG pack review (Month-2 Atlas M2-B2, 23-12-2026) |

### Withheld

- **`uddama-plate-historical`** — superseded constituency (D5) — geometry reference only, not an approved lesson example (reviewer: plate reading signed off 15-07-2026; historical render is an editable scan-fitted reconstruction (not pixel-exact — H8424 18-11-2026); superseded by MG vote D5, 16-07-2026 (H997))
- **`prapitamaha-m2b1`** — Month-2 Atlas batch M2-B1 — awaiting MG pack review (exact-word plate grounded in Leitan conspectus; MG decides approve/withhold per entry) (reviewer: pending MG pack review (Month-2 Atlas M2-B1, 23-12-2026))
- **`krsnasarpa-m2b1`** — Month-2 Atlas batch M2-B1 — awaiting MG pack review (exact-word plate grounded in Leitan conspectus; MG decides approve/withhold per entry) (reviewer: pending MG pack review (Month-2 Atlas M2-B1, 23-12-2026))
- **`gunabuddhi-m2b1`** — Month-2 Atlas batch M2-B1 — awaiting MG pack review (exact-word plate grounded in Leitan conspectus; MG decides approve/withhold per entry) (reviewer: pending MG pack review (Month-2 Atlas M2-B1, 23-12-2026))
- **`abharya-m2b1`** — Month-2 Atlas batch M2-B1 — awaiting MG pack review (exact-word plate grounded in Leitan conspectus; MG decides approve/withhold per entry) (reviewer: pending MG pack review (Month-2 Atlas M2-B1, 23-12-2026))
- **`saputra-m2b1`** — Month-2 Atlas batch M2-B1 — awaiting MG pack review (exact-word plate grounded in Leitan conspectus; MG decides approve/withhold per entry) (reviewer: pending MG pack review (Month-2 Atlas M2-B1, 23-12-2026))
- **`dharmapara-m2b1`** — Month-2 Atlas batch M2-B1 — awaiting MG pack review (exact-word plate grounded in Leitan conspectus; MG decides approve/withhold per entry) (reviewer: pending MG pack review (Month-2 Atlas M2-B1, 23-12-2026))
- **`dehamatram-m2b1`** — Month-2 Atlas batch M2-B1 — awaiting MG pack review (exact-word plate grounded in Leitan conspectus; MG decides approve/withhold per entry) (reviewer: pending MG pack review (Month-2 Atlas M2-B1, 23-12-2026))
- **`adhihari-m2b1`** — Month-2 Atlas batch M2-B1 — awaiting MG pack review (exact-word plate grounded in Leitan conspectus; MG decides approve/withhold per entry) (reviewer: pending MG pack review (Month-2 Atlas M2-B1, 23-12-2026))
- **`upagangam-m2b1`** — Month-2 Atlas batch M2-B1 — awaiting MG pack review (exact-word plate grounded in Leitan conspectus; MG decides approve/withhold per entry) (reviewer: pending MG pack review (Month-2 Atlas M2-B1, 23-12-2026))
- **`sumagadham-m2b1`** — Month-2 Atlas batch M2-B1 — awaiting MG pack review (exact-word plate grounded in Leitan conspectus; MG decides approve/withhold per entry) (reviewer: pending MG pack review (Month-2 Atlas M2-B1, 23-12-2026))
- **`duryavanam-m2b1`** — Month-2 Atlas batch M2-B1 — awaiting MG pack review (exact-word plate grounded in Leitan conspectus; MG decides approve/withhold per entry) (reviewer: pending MG pack review (Month-2 Atlas M2-B1, 23-12-2026))
- **`nirmaksikam-m2b1`** — Month-2 Atlas batch M2-B1 — awaiting MG pack review (exact-word plate grounded in Leitan conspectus; MG decides approve/withhold per entry) (reviewer: pending MG pack review (Month-2 Atlas M2-B1, 23-12-2026))
- **`atihimam-m2b1`** — Month-2 Atlas batch M2-B1 — awaiting MG pack review (exact-word plate grounded in Leitan conspectus; MG decides approve/withhold per entry) (reviewer: pending MG pack review (Month-2 Atlas M2-B1, 23-12-2026))
- **`atinidram-m2b1`** — Month-2 Atlas batch M2-B1 — awaiting MG pack review (exact-word plate grounded in Leitan conspectus; MG decides approve/withhold per entry) (reviewer: pending MG pack review (Month-2 Atlas M2-B1, 23-12-2026))
- **`itihari-m2b1`** — Month-2 Atlas batch M2-B1 — awaiting MG pack review (exact-word plate grounded in Leitan conspectus; MG decides approve/withhold per entry) (reviewer: pending MG pack review (Month-2 Atlas M2-B1, 23-12-2026))
- **`anuratham-m2b1`** — Month-2 Atlas batch M2-B1 — awaiting MG pack review (exact-word plate grounded in Leitan conspectus; MG decides approve/withhold per entry) (reviewer: pending MG pack review (Month-2 Atlas M2-B1, 23-12-2026))
- **`pratigramam-m2b1`** — Month-2 Atlas batch M2-B1 — awaiting MG pack review (exact-word plate grounded in Leitan conspectus; MG decides approve/withhold per entry) (reviewer: pending MG pack review (Month-2 Atlas M2-B1, 23-12-2026))
- **`puraskara-m2b2`** — Month-2 Atlas batch M2-B2 — awaiting MG pack review (exact-word plate grounded in Leitan conspectus; MG decides approve/withhold per entry) (reviewer: pending MG pack review (Month-2 Atlas M2-B2, 23-12-2026))
- **`gopalabala-m2b2`** — Month-2 Atlas batch M2-B2 — awaiting MG pack review (exact-word plate grounded in Leitan conspectus; MG decides approve/withhold per entry) (reviewer: pending MG pack review (Month-2 Atlas M2-B2, 23-12-2026))
- **`praptodaka-m2b2`** — Month-2 Atlas batch M2-B2 — awaiting MG pack review (exact-word plate grounded in Leitan conspectus; MG decides approve/withhold per entry) (reviewer: pending MG pack review (Month-2 Atlas M2-B2, 23-12-2026))
- **`udharatha-m2b2`** — Month-2 Atlas batch M2-B2 — awaiting MG pack review (exact-word plate grounded in Leitan conspectus; MG decides approve/withhold per entry) (reviewer: pending MG pack review (Month-2 Atlas M2-B2, 23-12-2026))
- **`upahatapasu-m2b2`** — Month-2 Atlas batch M2-B2 — awaiting MG pack review (exact-word plate grounded in Leitan conspectus; MG decides approve/withhold per entry) (reviewer: pending MG pack review (Month-2 Atlas M2-B2, 23-12-2026))
- **`uddhrtaudana-m2b2`** — Month-2 Atlas batch M2-B2 — awaiting MG pack review (exact-word plate grounded in Leitan conspectus; MG decides approve/withhold per entry) (reviewer: pending MG pack review (Month-2 Atlas M2-B2, 23-12-2026))
- **`virapurusa-m2b2`** — Month-2 Atlas batch M2-B2 — awaiting MG pack review (exact-word plate grounded in Leitan conspectus; MG decides approve/withhold per entry) (reviewer: pending MG pack review (Month-2 Atlas M2-B2, 23-12-2026))
- **`candrakanti-m2b2`** — Month-2 Atlas batch M2-B2 — awaiting MG pack review (exact-word plate grounded in Leitan conspectus; MG decides approve/withhold per entry) (reviewer: pending MG pack review (Month-2 Atlas M2-B2, 23-12-2026))
- **`pranjali-m2b2`** — Month-2 Atlas batch M2-B2 — awaiting MG pack review (exact-word plate grounded in Leitan conspectus; MG decides approve/withhold per entry) (reviewer: pending MG pack review (Month-2 Atlas M2-B2, 23-12-2026))
- **`dvitra-m2b2`** — Month-2 Atlas batch M2-B2 — awaiting MG pack review (exact-word plate grounded in Leitan conspectus; MG decides approve/withhold per entry) (reviewer: pending MG pack review (Month-2 Atlas M2-B2, 23-12-2026))
- **`daksinapurva-m2b2`** — Month-2 Atlas batch M2-B2 — awaiting MG pack review (exact-word plate grounded in Leitan conspectus; MG decides approve/withhold per entry) (reviewer: pending MG pack review (Month-2 Atlas M2-B2, 23-12-2026))
- **`kesakesi-m2b2`** — Month-2 Atlas batch M2-B2 — awaiting MG pack review (exact-word plate grounded in Leitan conspectus; MG decides approve/withhold per entry) (reviewer: pending MG pack review (Month-2 Atlas M2-B2, 23-12-2026))
- **`ahitagni-m2b2`** — Month-2 Atlas batch M2-B2 — awaiting MG pack review (exact-word plate grounded in Leitan conspectus; MG decides approve/withhold per entry) (reviewer: pending MG pack review (Month-2 Atlas M2-B2, 23-12-2026))
- **`bhavanetrajanma-m2b2`** — Month-2 Atlas batch M2-B2 — awaiting MG pack review (exact-word plate grounded in Leitan conspectus; MG decides approve/withhold per entry) (reviewer: pending MG pack review (Month-2 Atlas M2-B2, 23-12-2026))
- **`kimlaksana-m2b2`** — Month-2 Atlas batch M2-B2 — awaiting MG pack review (exact-word plate grounded in Leitan conspectus; MG decides approve/withhold per entry) (reviewer: pending MG pack review (Month-2 Atlas M2-B2, 23-12-2026))

## Correction canaries

### C-D4-ghost
**Assertion**: The supplied [priya] of D4 is visibly editorial: rendered in square brackets in the word line, measured into the run, with no bar, no arrows and no node index — not an ordinary constituent, not footnote-only.
**Ruling**: D4 (MG 16-07-2026, H997)
**Targets**: `klammerdiagramm/klammerdiagramm-sakapriyaparthivah.json`, `klammerdiagramm/klammerdiagramm-sakapriyaparthivah-example.svg`, `klammerdiagramm/klammerdiagramm-sakapriyaparthivah-example.html`

### C-D5-uddama
**Assertion**: The canonical uddama grouping is Leitan's {uddāma-ajñāna-rūpa} block + tail with the ‖-mark/II-часть before svabhāvā; the signed-off plate reading stays reproducible as klammerdiagramm-uddama-plate-historical.
**Ruling**: D5 (MG 16-07-2026, H997)
**Targets**: `klammerdiagramm/klammerdiagramm-uddama-leitan.json`, `klammerdiagramm/klammerdiagramm-uddama-example.svg`, `klammerdiagramm/klammerdiagramm-uddama-plate-historical.json`, `klammerdiagramm/klammerdiagramm-uddama-plate-historical.svg`

### C-ACCDUAL
**Assertion**: The -e dual of the worked sentence (abhijñānaśākuntale) is labelled Acc. dual (Nom./Acc.), never locative — the documented correction in sanskrit-right-to-left-reading.md §Discipline — and the label survives browser and print rendering of the canary.
**Ruling**: documented correction, sanskrit-right-to-left-reading.md §Discipline (updated 05-09-2026)
**Targets**: `sanskrit-right-to-left-reading.md`, `teaching-pack/canaries/acc-dual-canary.html`

## Audit findings & unresolved questions

- **Taxonomy link audit**: Resolved (SC-H3 / unit A4, 16-12-2026): all 9 previously flagged family-illustration links (prathama, sasthi, upapada, madhyamapadalopin, upamita, rupaka, sasthyartha, adi, itaretara) now carry exact-word plates in samasacakra-taxonomy.json; 0 family-illustration proxies remain. (0 family-illustration links recorded).
- **Corrections applied**: 2 — the D4 ghost, D5 recut and Acc. dual corrections were already in place at claim time (verified, not re-applied); stale render metadata was regenerated (see list below).

- **R1** `klammerdiagramm/klammerdiagramm-uddama-example.{svg,html}` — stale render metadata — the committed SVG/HTML carried the pre-D5 generic <desc> while klammerdiagramm-uddama-leitan.json carried the post-D5 Leitan description; geometry was already correct (metadata-only drift, caught by scripts/check_example_pack.py parity). _regenerated from klammerdiagramm-uddama-leitan.json with the committed builder, CRLF->LF normalised to the repo's .gitattributes policy; PNG untouched (desc/title are not painted)._
- **R2** `klammerdiagramm/klammerdiagramm-uddama-plate-historical.{svg,html}` — stale render metadata — the committed render carried the generic default description while klammerdiagramm-uddama-plate-historical.json carried the HISTORICAL/superseded-reading provenance description. _regenerated from klammerdiagramm-uddama-plate-historical.json the same way; geometry unchanged._

**Q1** — Are the 9 taxonomy `diagram` links whose render does not contain the leaf's own example word deliberate family/type illustrations, or stale pointers? (taxonomy_link_audit.family_illustration_links)
- status: resolved (PR #95 + unit A4, 16-12-2026) — all 9 flagged leaves now carry exact-word plates in samasacakra-taxonomy.json (family_illustration_links = 0) · route: closed in SC-H3 / unit A4 closeout; MG pack-review status tracked per withheld entry

**Q2** — aligned_translation language mix: 6 approved examples currently carry an EN gloss (gallery-sourced) rather than a RU translation — hastyasvarathaghosah, sitosnasukhaduhkhadah, sankhabheri, sankhacakragada, yathavidhi, abhijnanasakuntalam (partial RU). Is EN acceptable for the pilot lessons, or must every approved example be RU-aligned first?
- status: open — no language quota invented (H8028: no invented quota) · route: methodolog/pilot decision before lesson publication

**Q3** — The H1298 attested gold ladder (30 corpus-attested compounds, SanskritGrammar) is not yet cross-linked into this pack — reuse requires a provenance-mapped join (gold-ladder id ↔ pack example id), not a copy.
- status: open — pending the SanskritGrammar-side registry (H1298 archive) · route: follow-up handoff; do not copy gold rows without provenance

