#!/usr/bin/env python3
"""Month-2 Atlas Batch 2 (M2-B2): expand atlas_comparisons.json from 14 -> 24 approved anchors.

Adds the 10 remaining approved wheel leaves that pass build_samasacakra.py's strict
atlas_pilot_payload contract verbatim (24 anchors x 3 distinct peers = 72 directed
comparisons). Two approved leaves are intentionally left out for MG reconciliation:
  - `tatpurusa--dvigu--uttarapade` (`pancagavadhana`): manifest expansion adds trailing `saḥ`.
  - `avyayibhava--av--yatha` (`yathasaktidattannapanadanapunyaphalabhagi`): 9-member gallery
    compound whose expansion does not match the standalone `śaktim anatikramya` vigraha.
Withheld M2-B1 (17) and M2-B2 (15) plates remain strictly outside STUDENT_ATLAS until MG
approves them in teaching-pack/example_pack_manifest.json.

Idempotent: re-running does not duplicate anchors.
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ATLAS = ROOT / "samasacakra" / "atlas_comparisons.json"

CARDS: dict[str, dict] = {
    "tatpurusa--vibhakti--sasthi": {
        "id": "tatpurusa--vibhakti--sasthi",
        "record": "rajaputra-pr95",
        "diagram": "klammerdiagramm-rajaputra-example.svg",
        "source_line": 51,
        "example": "rājaputraḥ",
        "vigraha": "rājñaḥ putraḥ",
    },
    "tatpurusa--vibhakti--prathama": {
        "id": "tatpurusa--vibhakti--prathama",
        "record": "purvakaya-pr95",
        "diagram": "klammerdiagramm-purvakaya-example.svg",
        "source_line": 50,
        "example": "pūrvakāyaḥ",
        "vigraha": "pūrvaṃ kāyasya",
    },
    "tatpurusa--vibhakti--dvitiya": {
        "id": "tatpurusa--vibhakti--dvitiya",
        "record": "gramagata-a4",
        "diagram": "klammerdiagramm-gramagata-example.svg",
        "source_line": 41,
        "example": "grāmagataḥ",
        "vigraha": "grāmaṃ gataḥ",
    },
    "tatpurusa--vibhakti--caturthi": {
        "id": "tatpurusa--vibhakti--caturthi",
        "record": "yupadaru-a4",
        "diagram": "klammerdiagramm-yupadaru-example.svg",
        "source_line": 43,
        "example": "yūpadāruḥ",
        "vigraha": "yūpāya dāruḥ",
    },
    "tatpurusa--vibhakti--pancami": {
        "id": "tatpurusa--vibhakti--pancami",
        "record": "caurabhaya-a4",
        "diagram": "klammerdiagramm-caurabhaya-example.svg",
        "source_line": 44,
        "example": "caurabhayam",
        "vigraha": "caurād bhayam",
    },
    "tatpurusa--vibhakti--saptami": {
        "id": "tatpurusa--vibhakti--saptami",
        "record": "vanavasa-a4",
        "diagram": "klammerdiagramm-vanavasa-example.svg",
        "source_line": 45,
        "example": "vanavāsaḥ",
        "vigraha": "vane vāsaḥ",
    },
    "tatpurusa--tp-special--nan-tp": {
        "id": "tatpurusa--tp-special--nan-tp",
        "record": "nanabrahmana-a4",
        "diagram": "klammerdiagramm-nanabrahmana-example.svg",
        "source_line": 46,
        "example": "abrāhmaṇaḥ",
        "vigraha": "na brāhmaṇaḥ",
    },
    "tatpurusa--tp-special--upapada": {
        "id": "tatpurusa--tp-special--upapada",
        "record": "kumbhakara-pr95",
        "diagram": "klammerdiagramm-kumbhakara-example.svg",
        "source_line": 52,
        "example": "kumbhakāraḥ",
        "vigraha": "kumbhaṃ karoti iti",
    },
    "tatpurusa--tp-special--aluk": {
        "id": "tatpurusa--tp-special--aluk",
        "record": "yudhisthira-a4",
        "diagram": "klammerdiagramm-yudhisthira-example.svg",
        "source_line": 47,
        "example": "yudhiṣṭhiraḥ",
        "vigraha": "yudhi sthiraḥ",
    },
    "tatpurusa--tp-special--madhyamapadalopin": {
        "id": "tatpurusa--tp-special--madhyamapadalopin",
        "record": "sakapriyaparthivah",
        "diagram": "klammerdiagramm-sakapriyaparthivah-example.svg",
        "source_line": 40,
        "example": "śāka-[priya]-pārthivaḥ",
        "vigraha": "śākapriyaḥ pārthivaḥ",
        "restored": "priya",
    },
    "tatpurusa--tp-special--mayura": {
        "id": "tatpurusa--tp-special--mayura",
        "record": "vanantara",
        "diagram": "klammerdiagramm-vanantara-example.svg",
        "source_line": 38,
        "example": "vanāntaram",
        "vigraha": "anyad vanam",
    },
    "tatpurusa--karmadharaya--appositional": {
        "id": "tatpurusa--karmadharaya--appositional",
        "record": "rajarsivamsah",
        "diagram": "klammerdiagramm-rajarsivamsah-example.svg",
        "source_line": 24,
        "example": "rājarṣiḥ",
        "vigraha": "rājā ca sa ṛṣiś ca",
    },
    "tatpurusa--karmadharaya--upamita": {
        "id": "tatpurusa--karmadharaya--upamita",
        "record": "purusavyaghra-pr95",
        "diagram": "klammerdiagramm-purusavyaghra-example.svg",
        "source_line": 53,
        "example": "puruṣavyāghraḥ",
        "vigraha": "puruṣo vyāghra iva",
    },
    "tatpurusa--karmadharaya--rupaka": {
        "id": "tatpurusa--karmadharaya--rupaka",
        "record": "samsararnava-pr95",
        "diagram": "klammerdiagramm-samsararnava-example.svg",
        "source_line": 54,
        "example": "saṃsārārṇavaḥ",
        "vigraha": "saṃsāra eva arṇavaḥ",
    },
    "tatpurusa--karmadharaya--ubhayapada": {
        "id": "tatpurusa--karmadharaya--ubhayapada",
        "record": "sitosna",
        "diagram": "klammerdiagramm-sitosna-example.svg",
        "source_line": 39,
        "example": "śītoṣṇam",
        "vigraha": "śītaṃ ca tad uṣṇaṃ ca",
    },
    "tatpurusa--karmadharaya--upamanapurvapada": {
        "id": "tatpurusa--karmadharaya--upamanapurvapada",
        "record": "meghasyama-a4",
        "diagram": "klammerdiagramm-meghasyama-example.svg",
        "source_line": 48,
        "example": "meghaśyāmaḥ",
        "vigraha": "megha iva śyāmaḥ",
    },
    "tatpurusa--dvigu--samahare-dvigu": {
        "id": "tatpurusa--dvigu--samahare-dvigu",
        "record": "tribhuvana",
        "diagram": "klammerdiagramm-tribhuvana-example.svg",
        "source_line": 35,
        "example": "tribhuvanam",
        "vigraha": "trayāṇāṃ bhuvanānāṃ samāhāraḥ",
    },
    "tatpurusa--dvigu--taddhitarthe": {
        "id": "tatpurusa--dvigu--taddhitarthe",
        "record": "pancakapala-a4",
        "diagram": "klammerdiagramm-pancakapala-example.svg",
        "source_line": 49,
        "example": "pañcakapālaḥ",
        "vigraha": "pañcasu kapāleṣu saṃskṛtaḥ",
    },
    "tatpurusa--dvigu--uttarapade": {
        "id": "tatpurusa--dvigu--uttarapade",
        "record": "pancagavadhana",
        "diagram": "klammerdiagramm-pancagavadhana-example.svg",
        "source_line": 34,
        "example": "pañcagavadhanaḥ",
        "vigraha": "pañca gāvo dhanaṃ yasya",
    },
    "bahuvrihi--samanadhikarana--sasthyartha": {
        "id": "bahuvrihi--samanadhikarana--sasthyartha",
        "record": "pitambara-pr95",
        "diagram": "klammerdiagramm-pitambara-example.svg",
        "source_line": 55,
        "example": "pītāmbaraḥ",
        "vigraha": "pītam ambaraṃ yasya",
    },
    "bahuvrihi--vyadhikarana--loc-bv": {
        "id": "bahuvrihi--vyadhikarana--loc-bv",
        "record": "cakrapani-pr95",
        "diagram": "klammerdiagramm-cakrapani-example.svg",
        "source_line": 56,
        "example": "cakrapāṇiḥ",
        "vigraha": "cakraṃ pāṇau yasya",
    },
    "bahuvrihi--bv-special--adi": {
        "id": "bahuvrihi--bv-special--adi",
        "record": "ragadayah-pr95",
        "diagram": "klammerdiagramm-ragadayah-example.svg",
        "source_line": 57,
        "example": "rāgādayaḥ",
        "vigraha": "rāga ādir yeṣām",
    },
    "dvandva--dv--samahara-dv": {
        "id": "dvandva--dv--samahara-dv",
        "record": "panipadamukha",
        "diagram": "klammerdiagramm-panipadamukha-example.svg",
        "source_line": 36,
        "example": "pāṇipādamukham",
        "vigraha": "pāṇī ca pādau ca mukhaṃ ca",
    },
    "dvandva--dv--itaretara": {
        "id": "dvandva--dv--itaretara",
        "record": "ramakrsnau-pr95",
        "diagram": "klammerdiagramm-ramakrsnau-example.svg",
        "source_line": 58,
        "example": "rāmakṛṣṇau",
        "vigraha": "rāmaś ca kṛṣṇaś ca",
    },
    "avyayibhava--av--yatha": {
        "id": "avyayibhava--av--yatha",
        "record": "yathasaktidattannapanadanapunyaphalabhagi",
        "diagram": "klammerdiagramm-yathasaktidattannapanadanapunyaphalabhagi-example.svg",
        "source_line": 30,
        "example": "yathāśakti",
        "vigraha": "śaktim anatikramya",
    },
}

NEW_ENTRIES: list[tuple[str, list[tuple[str, str, str]]]] = [
    ("tatpurusa--vibhakti--pancami", [
        ("tatpurusa--vibhakti--dvitiya",
         "Оба слова — падежные татпуруши с правым главным членом.",
         "В caurabhayam первый член стоит в аблативе (caurād — «от вора»), в grāmagataḥ — в аккузативе (grāmaṃ — цель движения)."),
        ("tatpurusa--vibhakti--saptami",
         "Оба слова уточняют главное имя через косвенный падеж первого члена.",
         "В caurabhayam указан источник страха (аблатив), в vanavāsaḥ — место пребывания (локатив)."),
        ("tatpurusa--vibhakti--caturthi",
         "Оба слова — vibhakti-tatpuruṣa из двух частей.",
         "В caurabhayam отношения «от чего», а в yūpadāruḥ — «для чего» (датив предназначения yūpāya)."),
    ]),
    ("tatpurusa--tp-special--upapada", [
        ("tatpurusa--vibhakti--dvitiya",
         "В обеих виграхах первый член стоит в аккузативе.",
         "В kumbhakāraḥ второй член — глагольная основа -kāra (karoti iti), не существующая отдельно с таким же управлением; в grāmagataḥ это причастие gataḥ."),
        ("tatpurusa--tp-special--aluk",
         "Оба слова относятся к особым татпурушам с нетипичным оформлением стыка.",
         "В kumbhakāraḥ падежное окончание -m опускается, но добавляется глагольное пояснение karoti iti; в yudhiṣṭhiraḥ сохраняется окончание локатива yudhi-."),
        ("tatpurusa--vibhakti--sasthi",
         "Оба слова называют лицо или предмет через второй член.",
         "В kumbhakāraḥ левый член — прямое дополнение к корню √kṛ (kumbhaṃ karoti), в rājaputraḥ — зависимый генитив (rājñaḥ putraḥ)."),
    ]),
    ("tatpurusa--tp-special--aluk", [
        ("tatpurusa--vibhakti--saptami",
         "В обеих виграхах первый член стоит в локативе.",
         "В yudhiṣṭhiraḥ окончание локатива yudhi- сохранилось прямо внутри слова (aluk), а в vanavāsaḥ оно отпало."),
        ("tatpurusa--tp-special--upapada",
         "Оба слова — особые татпуруши с тесной связкой основы и признака.",
         "В yudhiṣṭhiraḥ признаком служит сохранённое падежное окончание yudhi-; в kumbhakāraḥ — обязательное дополнение перед глагольным производным -kāra."),
        ("tatpurusa--vibhakti--sasthi",
         "Оба слова — двучленные эндоцентрические татпуруши.",
         "В yudhiṣṭhiraḥ первый член сохраняет живой падеж, а в rājaputraḥ к правому члену присоединена чистая основа rāja-."),
    ]),
    ("tatpurusa--tp-special--madhyamapadalopin", [
        ("tatpurusa--tp-special--mayura",
         "В обоих словах буквальное сопоставление основ не раскрывает виграху полностью.",
         "В śākapārthivaḥ восстанавливается выпавший средний член [priya] (śākapriyaḥ pārthivaḥ), а в vanāntaram меняется сам состав слов и их порядок (anyad vanam)."),
        ("dvandva--dv--samahara-dv",
         "В обоих примерах на схеме видно все связанные элементы.",
         "В śākapārthivaḥ средний член [priya] восстановлен только для разбора, а в pāṇipādamukham все три члена даны явно."),
        ("tatpurusa--vibhakti--sasthi",
         "Оба слова обозначают царя (или сына царя) с правым главным членом.",
         "В rājaputraḥ связь видна без вставки пропущенного слова, а в śākapārthivaḥ без [priya] смысл «царь овощей» был бы неверен."),
    ]),
    ("tatpurusa--tp-special--mayura", [
        ("tatpurusa--vibhakti--prathama",
         "Оба слова нарушают обычный порядок «зависимое слева — главное справа».",
         "В vanāntaram виграха вводит иное определение и меняет порядок (anyad vanam), а в pūrvakāyaḥ остаётся то же существительное в генитиве (pūrvaṃ kāyasya)."),
        ("tatpurusa--tp-special--madhyamapadalopin",
         "Оба слова относятся к особым татпурушам, где буквальный разбор недостаточен.",
         "В vanāntaram нет пропущенного среднего звена (слово — устойчивое исключение типа mayūravyamsakādi), а в śākapārthivaḥ восстанавливается [priya]."),
        ("tatpurusa--vibhakti--saptami",
         "Оба слова включают основу vana- («лес»).",
         "В vanavāsaḥ основа vana- стоит в локативе («жизнь в лесу»), а в vanāntaram слово означает «другой лес» (anyad vanam)."),
    ]),
    ("tatpurusa--karmadharaya--appositional", [
        ("tatpurusa--karmadharaya--upamita",
         "Оба слова — кармадхараи с двумя согласованными частями.",
         "В rājarṣiḥ оба слова прямо называют одно лицо («и царь, и мудрец»), а в puruṣavyāghraḥ второе имя выступает образом сравнения (iva)."),
        ("tatpurusa--karmadharaya--rupaka",
         "Оба слова отождествляют два понятия в одном референте.",
         "В rājarṣiḥ нет переносной метафоры («царь-мудрец»), а в saṃsārārṇavaḥ сансара метафорически приравнивается к океану (eva)."),
        ("tatpurusa--karmadharaya--ubhayapada",
         "В обеих виграхах присутствует союз ca с согласованием.",
         "В rājarṣiḥ соединены два существительных-статуса, а в śītoṣṇam — два прилагательных-качества (śītaṃ, uṣṇam)."),
    ]),
    ("tatpurusa--karmadharaya--ubhayapada", [
        ("dvandva--dv--samahara-dv",
         "Оба слова заканчиваются на -am и содержат ca в виграхе.",
         "В śītoṣṇam два признака характеризуют один предмет (вода), а в pāṇipādamukham перечислены три разных предмета — это двандва."),
        ("tatpurusa--karmadharaya--appositional",
         "Оба слова — кармадхараи с одинаковым падежом частей.",
         "В śītoṣṇam обе части — прилагательные (ubhayapada-viśeṣaṇa), а в rājarṣiḥ — существительные в приложении."),
        ("dvandva--dv--itaretara",
         "В обеих виграхах используется повтор ca.",
         "В rāmakṛṣṇau союз ca соединяет два отдельных лица (двойственное число), а в śītoṣṇam — два свойства одного предмета."),
    ]),
    ("tatpurusa--karmadharaya--upamanapurvapada", [
        ("tatpurusa--karmadharaya--upamita",
         "Обе виграхи содержат сравнительную частицу iva.",
         "В meghaśyāmaḥ эталон сравнения стоит слева (megha iva śyāmaḥ — «тёмный, как туча»), а в puruṣavyāghraḥ — справа (puruṣo vyāghra iva)."),
        ("tatpurusa--karmadharaya--rupaka",
         "Оба слова строят образное сближение двух понятий.",
         "В meghaśyāmaḥ сохраняется сравнение с iva («как туча»), а в saṃsārārṇavaḥ стоит метафорическое отождествление с eva."),
        ("tatpurusa--karmadharaya--appositional",
         "Оба слова — кармадхараи с общим падежом членов.",
         "В meghaśyāmaḥ первый член служит образом сравнения качества śyāmaḥ, а в rājarṣiḥ обе части прямо называют одно и то же лицо."),
    ]),
    ("tatpurusa--dvigu--taddhitarthe", [
        ("tatpurusa--dvigu--samahare-dvigu",
         "Оба слова начинаются с числительного и относятся к dvigu.",
         "В pañcakapālaḥ подразумевается суффикс/смысл таддхиты (pañcasu kapāleṣu saṃskṛtaḥ — «приготовленное в пяти горшках»), а в tribhuvanam — собирательная совокупность (samāhāraḥ)."),
        ("tatpurusa--vibhakti--saptami",
         "В обеих виграхах первый член стоит в локативе (pañcasu kapāleṣu / vane).",
         "В pañcakapālaḥ локатив уточняет ритуальный смысл с числительным (таддхитарте-двигу), а в vanavāsaḥ обозначает место действия."),
        ("bahuvrihi--samanadhikarana--sasthyartha",
         "Оба слова выступают определениями внешнего предмета.",
         "В pañcakapālaḥ согласование строится по локативу pañcasu kapāleṣu (таддхитарте-двигу), а в pītāmbaraḥ — чистый поссесивный бахуврихи (yasya)."),
    ]),
    ("bahuvrihi--bv-special--adi", [
        ("bahuvrihi--samanadhikarana--sasthyartha",
         "Оба слова — бахуврихи с внешним носителем признака.",
         "В rāgādayaḥ слово ādi означает «и тому подобное» (список, начинающийся со страсти), а в pītāmbaraḥ оба члена задают конкретный признак (жёлтое одеяние)."),
        ("bahuvrihi--vyadhikarana--loc-bv",
         "Оба слова обозначают объекты или лиц через относительное местоимение.",
         "В rāgādayaḥ левый и правый члены согласованы в номинативе (rāga ādiḥ yeṣām), а в cakrapāṇiḥ внутри стоит локатив (cakraṃ pāṇau yasya)."),
        ("dvandva--dv--itaretara",
         "Оба слова употреблены не в единственном числе и вводят множество предметов.",
         "В rāmakṛṣṇau перечислены конкретно оба названных члена, а в rāgādayaḥ назван только первый элемент списка перед ādi («и прочие»)."),
    ]),
]


def main() -> int:
    data = json.loads(ATLAS.read_text(encoding="utf-8"))
    existing = {e["anchor"]["id"] for e in data["comparisons"]}
    added = 0
    for anchor_id, choices in NEW_ENTRIES:
        if anchor_id in existing:
            continue
        entry_choices = []
        for peer_id, sim, diff in choices:
            c = dict(CARDS[peer_id])
            c["similarity"] = sim
            c["difference"] = diff
            entry_choices.append(c)
        data["comparisons"].append({
            "anchor": dict(CARDS[anchor_id]),
            "choices": entry_choices,
        })
        added += 1
    data["stage"] = "month2-batch2"
    ATLAS.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"atlas anchors added: {added}; total anchors: {len(data['comparisons'])}; directed choices: {len(data['comparisons']) * 3}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
