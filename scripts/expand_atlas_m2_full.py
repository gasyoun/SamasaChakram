#!/usr/bin/env python3
"""Month-2 Atlas Full Expansion (M2.2): expand atlas_comparisons.json 24 -> 58 anchors.

Adds the remaining 34 approved wheel leaves (58 anchors x 3 distinct peers = 174
directed choices). Card metadata (record ID, diagram SVG filename, source_line,
example, vigraha) is resolved directly from live META, teaching-pack manifest,
and EXAMPLE_PACK.md so locators stay exact.

Two MG-ruled records (24-12-2026, docs/LEITAN_2027_M2_PLATE_REVIEW.md) keep explicit
`source_expansion` + `expansion_note` annotations rather than altering approved text:
  - `tatpurusa--dvigu--uttarapade` (`pancagavadhana`): manifest keeps trailing `saḥ`.
  - `avyayibhava--av--yatha` (`yathasaktidattannapanadanapunyaphalabhagi`): 9-member
    gallery compound kept as the sole plate of leaf `yatha`.

Idempotent: re-running does not duplicate anchors.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ATLAS = ROOT / "samasacakra" / "atlas_comparisons.json"
PACK = ROOT / "teaching-pack" / "example_pack_manifest.json"
PACK_MD = ROOT / "teaching-pack" / "EXAMPLE_PACK.md"
WHEEL = ROOT / "samasacakra" / "samasacakra-wheel.html"

M2_REV = "ddb8aa7b8e8fde6792d77c764ea4fe9ac617fbd5"

# Explicit MG-ruled expansion annotations (exact match against manifest required).
SPECIAL_EXPANSIONS: dict[str, str] = {
    "tatpurusa--dvigu--uttarapade": (
        "Вариант записи источника (решение МГ 24-12-2026 — сохранено saḥ):"
    ),
    "avyayibhava--av--yatha": (
        "Пластина иллюстрирует 9-членный композит с yathāśakti (решение МГ 24-12-2026):"
    ),
}

NEW_ENTRIES: list[tuple[str, list[tuple[str, str, str]]]] = [
    ("avyayibhava--av--vibhakti-av", [
        ("avyayibhava--av--samipa",
         "Оба слова — авьяйибхавы с неизменяемым первым членом.",
         "В adhihari выражено падежное отношение локатива (harau iti), а в upagaṅgam — пространственная близость (samīpam)."),
        ("avyayibhava--av--sabda",
         "Обе авьяйибхавы построены с одной и той же основой hari-.",
         "adhihari относится к самому Хари («касательно Хари»), а itihari обозначает произнесение слова hari (hari-śabdasya prādurbhāvaḥ)."),
        ("tatpurusa--vibhakti--saptami",
         "В обеих виграхах присутствует локатив (harau / vane).",
         "adhihari — неизменяемая авьяйибхава с главным левым членом, а vanavāsaḥ — склоняемая татпуруша с главным правым."),
    ]),
    ("avyayibhava--av--samipa", [
        ("avyayibhava--av--pascat",
         "Обе авьяйибхавы описывают положение в пространстве через генитив.",
         "upagaṅgam указывает близость (gaṅgāyāḥ samīpam), а anuratham — следование позади (rathasya paścāt)."),
        ("avyayibhava--av--arthabhava",
         "Оба слова — авьяйибхавы на -am с генитивом в виграхе.",
         "upagaṅgam выражает пространственную близость (samīpam), а nirmakṣikam — полное отсутствие (abhāvaḥ)."),
        ("tatpurusa--vibhakti--sasthi",
         "В обеих виграхах стоит зависимый генитив (gaṅgāyāḥ / rājñaḥ).",
         "upagaṅgam — неизменяемая авьяйибхава (доминирует upa-), а rājaputraḥ — склоняемая татпуруша (доминирует putraḥ)."),
    ]),
    ("avyayibhava--av--samrddhi", [
        ("avyayibhava--av--vyrddhi",
         "Прямая антонимическая пара авьяйибхав с генитивом мн. ч.",
         "su- в sumagadham означает процветание (samṛddhiḥ), а dur- в duryavanam — упадок и нужду (vyṛddhiḥ)."),
        ("avyayibhava--av--arthabhava",
         "Обе авьяйибхавы оценивают множество в генитиве мн. ч.",
         "sumagadham отмечает избыток и благоденствие (magadhānāṃ samṛddhiḥ), а nirmakṣikam — отсутствие (makṣikāṇām abhāvaḥ)."),
        ("tatpurusa--tp-special--pradi-tp",
         "Оба слова начинаются с приставки/преверба (su- / pra-).",
         "sumagadham — неизменяемая авьяйибхава среднего рода, а prapitāmahaḥ — склоняемая татпуруша мужского рода."),
    ]),
    ("avyayibhava--av--vyrddhi", [
        ("avyayibhava--av--samrddhi",
         "Прямая антонимическая пара авьяйибхав с генитивом мн. ч.",
         "dur- в duryavanam означает нужду и упадок (vyṛddhiḥ), а su- в sumagadham — процветание (samṛddhiḥ)."),
        ("avyayibhava--av--arthabhava",
         "Обе авьяйибхавы передают отрицательную оценку с генитивом мн. ч.",
         "duryavanam обозначает бедственное состояние (vyṛddhiḥ), а nirmakṣikam — полное отсутствие (abhāvaḥ)."),
        ("avyayibhava--av--atyaya",
         "Обе авьяйибхавы связаны с утратой или неблагополучием.",
         "duryavanam (dur-) указывает на упадок, а atihimam (ati-) — на истечение и конец времени (himasya atyayaḥ)."),
    ]),
    ("avyayibhava--av--arthabhava", [
        ("avyayibhava--av--vyrddhi",
         "Обе отрицательные авьяйибхавы строятся с генитивом мн. ч.",
         "nir- в nirmakṣikam выражает полное отсутствие (abhāvaḥ), а dur- в duryavanam — упадок (vyṛddhiḥ)."),
        ("bahuvrihi--bv-special--nan-bv",
         "Оба слова передают значение «без X».",
         "nirmakṣikam — неизменяемая авьяйибхава обстоятельства, а abhāryaḥ — прилагательное бахуврихи о человеке."),
        ("tatpurusa--tp-special--nan-tp",
         "Оба слова содержат отрицание при втором компоненте.",
         "nirmakṣikam — авьяйибхава (makṣikāṇām abhāvaḥ), а abrāhmaṇaḥ — склоняемая татпуруша (na brāhmaṇaḥ)."),
    ]),
    ("avyayibhava--av--atyaya", [
        ("avyayibhava--av--asamprati",
         "Минимальная пара авьяйибхав на ati-.",
         "atihimam обозначает конец явления (himasya atyayaḥ, генитив), а atinidram — неуместность сейчас (nidrāṃ samprati na yujyate, аккузатив)."),
        ("avyayibhava--av--pascat",
         "Обе авьяйибхавы выражают следование/прохождение с генитивом.",
         "atihimam — временной уход мороза (atyayaḥ), а anuratham — положение позади повозки (paścāt)."),
        ("avyayibhava--av--vyrddhi",
         "Оба слова указывают на убыль или нежелательное состояние.",
         "atihimam (ati-) говорит об окончании сезона, а duryavanam (dur-) — о бедственном положении."),
    ]),
    ("avyayibhava--av--asamprati", [
        ("avyayibhava--av--atyaya",
         "Минимальная пара авьяйибхав на ati-.",
         "atinidram отрицает уместность действия (asamprati), а atihimam обозначает истечение времени (atyayaḥ)."),
        ("avyayibhava--av--vipsa",
         "Обе авьяйибхавы раскрываются с аккузативом в виграхе.",
         "atinidram выражает несвоевременность (nidrāṃ samprati na yujyate), а pratigrāmam — распределение (grāmaṃ grāmaṃ prati)."),
        ("avyayibhava--av--arthabhava",
         "Оба слова исключают наличие или уместность названного.",
         "atinidram означает «не время для сна», а nirmakṣikam — фактическое отсутствие мух (abhāvaḥ)."),
    ]),
    ("avyayibhava--av--sabda", [
        ("avyayibhava--av--vibhakti-av",
         "Минимальная пара авьяйибхав с одной основой hari-.",
         "itihari говорит о появлении самого слова hari (śabdasya prādurbhāvaḥ), а adhihari — о предмете речи («касательно Хари»)."),
        ("tatpurusa--karmadharaya--sambhavana",
         "В обеих виграхах употреблена цитирующая частица iti.",
         "В itihari частица iti входит прямо в композит (авьяйибхава), а в guṇabuddhiḥ появляется только при развёртывании (кармадхарая)."),
        ("avyayibhava--av--vipsa",
         "Обе авьяйибхавы образуют абстрактное или распределительное значение с неизменяемым левым членом.",
         "itihari сохраняет исход на -i и указывает на слово-знак, а pratigrāmam оформлено наречным -am и задаёт повтор по деревням."),
    ]),
    ("avyayibhava--av--pascat", [
        ("avyayibhava--av--samipa",
         "Обе пространственные авьяйибхавы с генитивом ед. ч.",
         "anuratham означает «позади/вслед» (paścāt), а upagaṅgam — «рядом» (samīpam)."),
        ("avyayibhava--av--vipsa",
         "Обе пространственные авьяйибхавы с исходом на -am.",
         "anuratham задаёт следование за одним объектом, а pratigrāmam — охват каждого объекта (grāmaṃ grāmaṃ prati)."),
        ("avyayibhava--av--atyaya",
         "В обеих виграхах стоит генитив ед. ч. (rathasya / himasya).",
         "anuratham выражает пространственное следование (paścāt), а atihimam — временное окончание (atyayaḥ)."),
    ]),
    ("avyayibhava--av--yatha", [
        ("avyayibhava--av--vipsa",
         "Обе авьяйибхавы по Пан. 2.1.6 с аккузативом в виграхе.",
         "yathāśakti задаёт предел/соответствие (anatikramya), а pratigrāmam — распределение через повтор (vīpsā)."),
        ("avyayibhava--av--asamprati",
         "Обе виграхи сочетают аккузатив с глагольной формой.",
         "yathāśakti сохраняет основу на -i (мера возможностей), а atinidram получает -am и отрицает уместность (na yujyate)."),
        ("tatpurusa--vibhakti--dvitiya",
         "В обеих виграхах первый член стоит в аккузативе (śaktim / grāmaṃ).",
         "yathāśakti — неизменяемая авьяйибхава (пластина показывает 9-членный композит), а grāmagataḥ — склоняемая татпуруша."),
    ]),
    ("avyayibhava--av--vipsa", [
        ("avyayibhava--av--yatha",
         "Обе авьяйибхавы по Пан. 2.1.6 раскрываются через аккузатив.",
         "pratigrāmam повторяет имя для дистрибуции (vīpsā), а yathāśakti ограничивает действие мерой (anatikramya)."),
        ("avyayibhava--av--pascat",
         "Обе пространственные авьяйибхавы оканчиваются на -am.",
         "pratigrāmam относится к каждой деревне по отдельности, а anuratham — к движению вслед за повозкой."),
        ("bahuvrihi--bv-special--adverbial",
         "Оба слова функционируют как наречия с повтором имени в виграхе.",
         "pratigrāmam — авьяйибхава с prati- (аккузатив), а keśākeśi — взаимный бахуврихи (локатив keśeṣu keśeṣu gṛhītvā)."),
    ]),
    ("tatpurusa--tp-special--pradi-tp", [
        ("tatpurusa--tp-special--gati",
         "Обе особые татпуруши присоединяют неизменяемый элемент слева.",
         "В prapitāmahaḥ преверб pra- сочетается с существительным (pragataḥ pitāmahaḥ), а в puraskāraḥ gati-наречие puras — с корнем √kṛ."),
        ("bahuvrihi--bv-special--pradi-bv",
         "Прямая пара композитов, начинающихся с pra-.",
         "prapitāmahaḥ — эндоцентрическая татпуруша (сам прадед), а prāñjaliḥ — экзоцентрический бахуврихи (человек со сложенными ладонями)."),
        ("avyayibhava--av--samrddhi",
         "Оба слова начинаются с приставки/преверба (pra- / su-).",
         "prapitāmahaḥ — склоняемая татпуруша (главное справа), а sumagadham — неизменяемая авьяйибхава (главное слева)."),
    ]),
    ("tatpurusa--tp-special--gati", [
        ("tatpurusa--tp-special--pradi-tp",
         "Обе особые татпуруши с неизменяемым первым членом.",
         "puraskāraḥ соединяет gati-элемент puras с глагольным производным от √kṛ, а prapitāmahaḥ — преверб pra- с именем."),
        ("tatpurusa--tp-special--upapada",
         "Минимальная пара со вторым членом -kāraḥ (√kṛ).",
         "В puraskāraḥ слева стоит неизменяемое gati (puras), а в kumbhakāraḥ — прямое дополнение в аккузативе (kumbhaṃ)."),
        ("tatpurusa--tp-special--aluk",
         "Обе особые татпуруши сохраняют нетипичное оформление стыка.",
         "В puraskāraḥ сохраняется сандхи -s- (puras-), а в yudhiṣṭhiraḥ — само окончание локатива yudhi-."),
    ]),
    ("tatpurusa--karmadharaya--visesanapurvapada", [
        ("tatpurusa--karmadharaya--visesyapurvapada",
         "Прямая пара кармадхарай, различающихся порядком членов.",
         "В kṛṣṇasarpaḥ определение стоит слева (kṛṣṇa-), а в gopālabālaḥ сначала названо определяемое имя (gopāla-)."),
        ("tatpurusa--karmadharaya--appositional",
         "Обе кармадхараи согласуют обе части в одном падеже.",
         "kṛṣṇasarpaḥ сочетает прилагательное и существительное, а rājarṣiḥ — два существительных-статуса одного лица."),
        ("bahuvrihi--samanadhikarana--sasthyartha",
         "Оба слова имеют внешнюю форму «прилагательное + существительное».",
         "kṛṣṇasarpaḥ называет саму змею (эндоцентрически), а pītāmbaraḥ — носителя одеяния (экзоцентрически, yasya)."),
    ]),
    ("tatpurusa--karmadharaya--visesyapurvapada", [
        ("tatpurusa--karmadharaya--visesanapurvapada",
         "Прямая пара кармадхарай с обратным порядком определения.",
         "В gopālabālaḥ первым стоит опорное имя (gopāla- + bāla-), а в kṛṣṇasarpaḥ — прилагательное (kṛṣṇa-)."),
        ("tatpurusa--karmadharaya--appositional",
         "Обе кармадхараи соединяют два согласованных имени для одного лица.",
         "gopālabālaḥ выделен как viśeṣya-pūrvapada (основное имя слева), а rājarṣiḥ — типовое приложение (rājā ca sa ṛṣiś ca)."),
        ("tatpurusa--vibhakti--sasthi",
         "Оба двучленных слова называют лицо через второй компонент.",
         "В gopālabālaḥ части согласованы в одном падеже («пастух, который мальчик»), а в rājaputraḥ первая стоит в генитиве («сын царя»)."),
    ]),
    ("tatpurusa--karmadharaya--sambhavana", [
        ("tatpurusa--karmadharaya--rupaka",
         "Обе кармадхараи вводят поясняющую частицу в виграхе.",
         "В guṇabuddhiḥ используется iti (отождествление понятия), а в saṃsārārṇavaḥ — eva (метафора)."),
        ("tatpurusa--karmadharaya--upamita",
         "Оба слова сближают два существительных через служебную частицу.",
         "guṇabuddhiḥ раскрывается через iti («представление «качество»»), а puruṣavyāghraḥ — через iva («как тигр»)."),
        ("avyayibhava--av--sabda",
         "Обе виграхи содержат цитирующую частицу iti.",
         "guṇabuddhiḥ — склоняемая кармадхарая, где iti есть только в разборе; itihari — авьяйибхава с iti- внутри самого слова."),
    ]),
    ("tatpurusa--dvigu--uttarapade", [
        ("tatpurusa--dvigu--samahare-dvigu",
         "Оба слова начинаются с числительного и относятся на колесе к dvigu.",
         "pañcagavadhanaḥ встраивает двигу в трёхчленный поссесив (uttarapade), а tribhuvanam образует собирательное ср. р. ед. ч."),
        ("tatpurusa--dvigu--taddhitarthe",
         "Минимальная пара с числительным pañca-.",
         "pañcagavadhanaḥ содержит внешний третий член -dhanaḥ, а pañcakapālaḥ — двучленный двигу с подразумеваемым суффиксом таддхиты."),
        ("bahuvrihi--samanadhikarana--sasthyartha",
         "Оба слова раскрываются через yasya как экзоцентрические определения.",
         "pañcagavadhanaḥ включает числительную группу pañca gāvaḥ внутри себя, а pītāmbaraḥ — простой двучленный бахуврихи."),
    ]),
    ("bahuvrihi--samanadhikarana--dvitiyartha", [
        ("bahuvrihi--samanadhikarana--trtiyartha",
         "Оба слова — samānādhikaraṇa-бахуврихи с причастием на -ta слева.",
         "prāptodakaḥ связывает внешний референт через аккузатив yam (цель), а ūḍharathaḥ — через инструментал yena (деятель)."),
        ("bahuvrihi--samanadhikarana--saptamyartha",
         "Оба примера обычно характеризуют [grāmaḥ] («деревня»).",
         "В prāptodakaḥ отношение выражено аккузативом yam («к которой пришла вода»), а в vīrapuruṣaḥ — локативом yasmin («в которой герои»)."),
        ("tatpurusa--vibhakti--dvitiya",
         "В обеих виграхах действует аккузатив при глагольном значении прибытия.",
         "prāptodakaḥ — экзоцентрический бахуврихи (yam), а grāmagataḥ — эндоцентрическая татпуруша (grāmaṃ gataḥ)."),
    ]),
    ("bahuvrihi--samanadhikarana--trtiyartha", [
        ("bahuvrihi--samanadhikarana--dvitiyartha",
         "Оба бахуврихи начинаются с причастия прошедшего времени на -ta.",
         "ūḍharathaḥ маркирует внешний референт как деятеля (yena), а prāptodakaḥ — как цель движения (yam)."),
        ("bahuvrihi--samanadhikarana--caturthyartha",
         "Оба примера строятся по схеме «причастие на -ta + имя».",
         "В ūḍharathaḥ местоимение стоит в инструментале (yena), а в upahatapaśuḥ — в дативе получателя (yasmai)."),
        ("bahuvrihi--bv-special--ahitagni",
         "Оба бахуврихи раскрываются через инструментал деятеля yena.",
         "ūḍharathaḥ — регулярный тип с причастием слева, а āhitāgniḥ относится к особому списку āhitāgnyādi."),
    ]),
    ("bahuvrihi--samanadhikarana--caturthyartha", [
        ("bahuvrihi--samanadhikarana--trtiyartha",
         "Оба samānādhikaraṇa-бахуврихи открываются причастием на -ta.",
         "upahatapaśuḥ указывает получателя (yasmai, датив), а ūḍharathaḥ — производителя действия (yena, инструментал)."),
        ("bahuvrihi--samanadhikarana--pancamyartha",
         "Обе конструкции описывают внешний объект через действие -ta.",
         "upahatapaśuḥ использует датив (yasmai, Рудра), а uddhṛtaudanā — аблатив источника жен. р. (yasyāḥ, кастрюля)."),
        ("tatpurusa--vibhakti--caturthi",
         "Оба слова кодируют отношение предназначения (датив).",
         "upahatapaśuḥ — экзоцентрический бахуврихи (yasmai), а yūpadāruḥ — эндоцентрическая татпуруша (yūpāya dāruḥ)."),
    ]),
    ("bahuvrihi--samanadhikarana--pancamyartha", [
        ("bahuvrihi--samanadhikarana--caturthyartha",
         "Оба samānādhikaraṇa-бахуврихи с причастием на -ta.",
         "uddhṛtaudanā выражает исходный пункт (yasyāḥ, аблатив), а upahatapaśuḥ — адресата жертвы (yasmai, датив)."),
        ("bahuvrihi--samanadhikarana--sasthyartha",
         "Оба слова соединяют определение и имя в одном внутреннем падеже.",
         "uddhṛtaudanā опирается на аблатив yasyāḥ (откуда вычерпано), а pītāmbaraḥ — на посессивный генитив yasya."),
        ("tatpurusa--vibhakti--pancami",
         "Обе виграхи включают аблатив («от / из»).",
         "В uddhṛtaudanā аблатив стоит на внешнем местоимении yasyāḥ (бахуврихи), а в caurabhayam — на первом члене caurād (татпуруша)."),
    ]),
    ("bahuvrihi--samanadhikarana--saptamyartha", [
        ("bahuvrihi--samanadhikarana--dvitiyartha",
         "Оба примера иллюстрируют определение слова [grāmaḥ].",
         "vīrapuruṣaḥ вводит локатив yasmin («в которой живут герои»), а prāptodakaḥ — аккузатив yam («до которой дошла вода»)."),
        ("bahuvrihi--vyadhikarana--loc-bv",
         "Оба бахуврихи содержат локатив в виграхе.",
         "В vīrapuruṣaḥ локатив стоит на внешнем yasmin (samānādhikaraṇa), а в cakrapāṇiḥ — внутри на pāṇau (vyadhikaraṇa)."),
        ("tatpurusa--vibhakti--saptami",
         "Оба слова кодируют пространственное отношение локатива.",
         "vīrapuruṣaḥ — экзоцентрический бахуврихи (сама деревня), а vanavāsaḥ — эндоцентрическая татпуруша (проживание)."),
    ]),
    ("bahuvrihi--vyadhikarana--gen-bv", [
        ("bahuvrihi--vyadhikarana--loc-bv",
         "Оба слова — vyadhikaraṇa-бахуврихи с разными внутренними падежами.",
         "candrakāntiḥ ставит первый член в генитив (candrasyeva), а cakrapāṇiḥ — второй член в локатив (pāṇau)."),
        ("tatpurusa--karmadharaya--upamanapurvapada",
         "В обеих виграхах сравнение с образом природы выражено частицей iva.",
         "candrakāntiḥ — экзоцентрический бахуврихи (yasya, Рама), а meghaśyāmaḥ — эндоцентрическая кармадхарая."),
        ("bahuvrihi--samanadhikarana--sasthyartha",
         "Обе виграхи завершаются посессивным yasya.",
         "candrakāntiḥ имеет несовпадающие падежи внутри (vyadhikaraṇa), а pītāmbaraḥ — согласованные (samānādhikaraṇa)."),
    ]),
    ("bahuvrihi--bv-special--nan-bv", [
        ("tatpurusa--tp-special--nan-tp",
         "Прямая пара слов с отрицательной приставкой a-.",
         "abhāryaḥ — экзоцентрический бахуврихи («не имеющий жены»), а abrāhmaṇaḥ — эндоцентрическая татпуруша («не-брахман»)."),
        ("bahuvrihi--bv-special--saha",
         "Прямая антонимическая пара особых бахуврихи с терминами родства.",
         "a- в abhāryaḥ выражает отсутствие (avidyamānā bhāryā), а sa- в saputraḥ — совместность (saha putreṇa)."),
        ("avyayibhava--av--arthabhava",
         "Оба слова обозначают отсутствие чего-либо.",
         "abhāryaḥ — склоняемое прилагательное бахуврихи, а nirmakṣikam — неизменяемая авьяйибхава."),
    ]),
    ("bahuvrihi--bv-special--saha", [
        ("bahuvrihi--bv-special--nan-bv",
         "Прямая антонимическая пара особых бахуврихи.",
         "sa- в saputraḥ означает совместность (saha putreṇa), а a- в abhāryaḥ — отсутствие (avidyamānā bhāryā yasya)."),
        ("bahuvrihi--bv-special--pradi-bv",
         "Оба особых бахуврихи открываются короткой приставкой (sa- / pra-).",
         "saputraḥ передаёт saha с инструменталом существительного (putreṇa), а prāñjaliḥ использует преверб pra-."),
        ("bahuvrihi--samanadhikarana--trtiyartha",
         "Обе виграхи опираются на инструментал.",
         "В saputraḥ инструментал стоит на самом имени (saha putreṇa), а в ūḍharathaḥ — на относительном местоимении yena."),
    ]),
    ("bahuvrihi--bv-special--pradi-bv", [
        ("tatpurusa--tp-special--pradi-tp",
         "Прямая пара композитов с превербом pra-.",
         "prāñjaliḥ — экзоцентрический бахуврихи (человек со сложенными ладонями), а prapitāmahaḥ — эндоцентрическая татпуруша (прадед)."),
        ("bahuvrihi--bv-special--saha",
         "Оба особых бахуврихи характеризуют состояние через приставку слева.",
         "prāñjaliḥ строится с превербом pra- (prabaddho ñjaliḥ), а saputraḥ — с комитативным sa- (saha putreṇa)."),
        ("bahuvrihi--samanadhikarana--trtiyartha",
         "Обе виграхи раскрываются через yena.",
         "В prāñjaliḥ глагольное причастие опущено в композите (pra- + añjaliḥ), а в ūḍharathaḥ причастие ūḍha- сохранено явно."),
    ]),
    ("bahuvrihi--bv-special--sankhya", [
        ("tatpurusa--dvigu--samahare-dvigu",
         "Оба слова начинаются с числительного.",
         "dvitrāḥ соединяет два числительных разделительно (dvau vā trayo vā, мн. ч.), а tribhuvanam образует собирательное единство (ср. р. ед. ч.)."),
        ("bahuvrihi--bv-special--dig",
         "Оба особых бахуврихи объединяют пару соседних элементов замкнутой шкалы.",
         "dvitrāḥ — пара числительных через vā («или»), а dakṣiṇapūrvā — пара сторон света через ca («между»)."),
        ("dvandva--dv--itaretara",
         "Оба слова стоят не в ед. ч. и связывают два однородных элемента.",
         "dvitrāḥ выражает выбор (vā — saṃkhyā-bahuvrīhi), а rāmakṛṣṇau — одновременную пару (ca — двандва)."),
    ]),
    ("bahuvrihi--bv-special--dig", [
        ("bahuvrihi--bv-special--sankhya",
         "Оба особых бахуврихи сцепляют два смежных элемента ряда.",
         "dakṣiṇapūrvā обозначает промежуточное направление (стороны света), а dvitrāḥ — приблизительное число (два или три)."),
        ("dvandva--dv--itaretara",
         "Обе виграхи соединяют две основы союзом ca.",
         "dakṣiṇapūrvā называет третье — промежуток antarālam (ж. р. ед. ч.), а rāmakṛṣṇau — обоих участников (дв. ч.)."),
        ("tatpurusa--karmadharaya--ubhayapada",
         "Оба слова соединяют пару прилагательных с союзом ca.",
         "dakṣiṇapūrvā порождает новую сторону света (экзоцентрически), а śītoṣṇam описывает один объект с обоими качествами."),
    ]),
    ("bahuvrihi--bv-special--adverbial", [
        ("avyayibhava--av--vipsa",
         "Оба слова работают наречно и повторяют имя в виграхе.",
         "keśākeśi — взаимный vyatihāra-бахуврихи (локатив keśeṣu keśeṣu gṛhītvā), а pratigrāmam — авьяйибхава с prati-."),
        ("avyayibhava--av--vibhakti-av",
         "Оба слова неизменяемы, оканчиваются на -i и связаны с локативом.",
         "keśākeśi удваивает существительное для взаимного действия, а adhihari присоединяет предлог adhi-."),
        ("bahuvrihi--bv-special--ahitagni",
         "Оба слова вынесены в особый разряд бахуврихи вне основной таблицы падежей.",
         "keśākeśi застыло как наречие образа действия, а āhitāgniḥ склоняется и обозначает человека."),
    ]),
    ("bahuvrihi--bv-special--ahitagni", [
        ("bahuvrihi--samanadhikarana--trtiyartha",
         "Оба бахуврихи строятся из причастия на -ta и имени с yena.",
         "āhitāgniḥ закреплён в списке āhitāgnyādi (где встречается и обратный порядок частей), а ūḍharathaḥ — регулярный тип."),
        ("bahuvrihi--bv-special--vibhakti-bv",
         "Оба примера относятся к особым ритуально-мифологическим бахуврихи.",
         "āhitāgniḥ использует деятеля yena, а bhavanetrajanmā вкладывает генитив и аблатив (bhavasya netrāt) с yasya."),
        ("bahuvrihi--bv-special--adverbial",
         "Оба особых бахуврихи представляют устойчивые исключения традиции.",
         "āhitāgniḥ — склоняемое обозначение жреца, а keśākeśi — неизменяемое наречие (gṛhītvā)."),
    ]),
    ("bahuvrihi--bv-special--vibhakti-bv", [
        ("bahuvrihi--vyadhikarana--gen-bv",
         "Обе виграхи содержат генитив и местоимение yasya.",
         "bhavanetrajanmā — трёхчленное слово с генитивом и аблативом (bhavasya netrāt), а candrakāntiḥ — двучленное."),
        ("bahuvrihi--vyadhikarana--loc-bv",
         "Оба мифологических эпитета с разными внутренними падежами и yasya.",
         "bhavanetrajanmā передаёт происхождение через аблатив (netrāt), а cakrapāṇiḥ — место через локатив (pāṇau)."),
        ("tatpurusa--vibhakti--pancami",
         "В обеих виграхах присутствует аблатив (netrāt / caurād).",
         "bhavanetrajanmā — экзоцентрический бахуврихи (yasya, рождённый из ока), а caurabhayam — эндоцентрическая татпуруша."),
    ]),
    ("bahuvrihi--bv-special--kim", [
        ("bahuvrihi--samanadhikarana--sasthyartha",
         "Обе виграхи строятся по одной схеме «X Y yasya».",
         "В kiṃlakṣaṇaḥ первый член — вопросительное местоимение kiṃ, а в pītāmbaraḥ — прилагательное pītam."),
        ("bahuvrihi--bv-special--matra",
         "Обе модели относятся к особым формально-маркированным бахуврихи.",
         "kiṃlakṣaṇaḥ задаёт вопрос с kiṃ- в начале, а dehamātram ограничивает смысл частицей -mātra в конце."),
        ("bahuvrihi--bv-special--para",
         "Оба особых бахуврихи оформляют абстрактный признак через yasya/yasyāḥ.",
         "kiṃlakṣaṇaḥ запрашивает отличительную черту, а dharmaparā указывает высшую преданность (paraṃ)."),
    ]),
    ("bahuvrihi--bv-special--para", [
        ("bahuvrihi--samanadhikarana--sasthyartha",
         "Оба примера имеют структуру «X Y yasya/yasyāḥ».",
         "В dharmaparā второй элемент -para специализируется в значении «преданная X», а в pītāmbaraḥ описан буквальный цвет одежды."),
        ("bahuvrihi--bv-special--adi",
         "Обе продуктивные модели особых бахуврихи на -X.",
         "dharmaparā (X-para) выделяет главное стремление, а rāgādayaḥ (X-ādi) открывает незамкнутый перечень."),
        ("bahuvrihi--bv-special--matra",
         "Оба слова сужают фокус вокруг одного существительного.",
         "dharmaparā согласовано с женским референтом (yasyāḥ), а dehamātram фиксировано в ср. р. («всего лишь тело», eva)."),
    ]),
    ("bahuvrihi--bv-special--matra", [
        ("bahuvrihi--bv-special--para",
         "Обе продуктивные модели особых бахуврихи с закреплённым вторым элементом.",
         "dehamātram ограничивает предмет до него самого (eva), а dharmaparā указывает высшую цель (paraṃ)."),
        ("bahuvrihi--bv-special--adi",
         "Противоположные полюса моделей на -X.",
         "dehamātram замыкает множество на одном X («только тело»), а rāgādayaḥ открывает список («страсть и прочие»)."),
        ("tatpurusa--karmadharaya--rupaka",
         "В обеих виграхах ключевую роль играет частица eva.",
         "В dehamātram она выражает ограничение («лишь тело»), а в saṃsārārṇavaḥ — метафорическое тождество («сансара — океан»)."),
    ]),
]


def build_card_index(existing_cards: dict[str, dict]) -> dict[str, dict]:
    wheel = WHEEL.read_text(encoding="utf-8")
    meta = json.JSONDecoder().raw_decode(wheel.split("const META = ", 1)[1])[0]
    pack = json.loads(PACK.read_text(encoding="utf-8"))
    pack_lines = PACK_MD.read_text(encoding="utf-8").splitlines()
    line_of: dict[str, int] = {}
    for idx, line in enumerate(pack_lines, 1):
        m = re.match(r"\| `([^`]+)` \| ([^|]+) \|", line)
        if m and "approved" in m.group(2):
            line_of[m.group(1)] = idx

    cards: dict[str, dict] = {k: dict(v) for k, v in existing_cards.items()}
    for lid, card in meta.items():
        if card.get("kind") != "leaf" or lid in cards:
            continue
        matched = []
        for rec in pack["examples"]:
            if rec.get("review_status") != "approved":
                continue
            svg_rel = rec["provenance"]["renders"]["svg"]
            svg_path = ROOT / svg_rel
            if svg_path.exists() and f'<div class="dwrap">{svg_path.read_text(encoding="utf-8")}</div>' in card["diagram"]:
                matched.append((rec, Path(svg_rel).name))
        if len(matched) != 1:
            raise RuntimeError(f"Expected 1 approved pack record for {lid}, got {len(matched)}")
        rec, diag_name = matched[0]
        sl = line_of.get(rec["id"])
        if sl is None:
            raise RuntimeError(f"Approved record {rec['id']} missing from EXAMPLE_PACK.md")
        row = {
            "id": lid,
            "record": rec["id"],
            "diagram": diag_name,
            "source_line": sl,
            "example": card["ex"],
            "vigraha": card["vigraha"],
        }
        if lid in SPECIAL_EXPANSIONS:
            row["source_expansion"] = rec["analytical_expansion"]
            row["expansion_note"] = SPECIAL_EXPANSIONS[lid]
        cards[lid] = row
    return cards


def main() -> int:
    data = json.loads(ATLAS.read_text(encoding="utf-8"))
    existing_cards: dict[str, dict] = {}
    for entry in data["comparisons"]:
        for row in [entry["anchor"], *entry["choices"]]:
            rid = row["id"]
            if rid not in existing_cards:
                existing_cards[rid] = {k: v for k, v in row.items() if k not in ("similarity", "difference")}
    cards = build_card_index(existing_cards)
    existing = {e["anchor"]["id"] for e in data["comparisons"]}
    added = 0
    for anchor_id, choices in NEW_ENTRIES:
        if anchor_id in existing:
            continue
        if len(choices) != 3 or len({anchor_id, *(c[0] for c in choices)}) != 4:
            raise ValueError(f"Invalid choice triple for {anchor_id}")
        entry_choices = []
        for peer_id, sim, diff in choices:
            c = dict(cards[peer_id])
            c["similarity"] = sim
            c["difference"] = diff
            entry_choices.append(c)
        data["comparisons"].append({
            "anchor": dict(cards[anchor_id]),
            "choices": entry_choices,
        })
        existing.add(anchor_id)
        added += 1

    # Sanity check: every wheel leaf is anchored exactly once
    missing = sorted(set(cards) - existing)
    if missing:
        raise RuntimeError(f"Unanchored leaves remain: {missing}")

    data["stage"] = "month2-complete"
    data["source_revision"] = M2_REV
    ATLAS.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"atlas anchors added: {added}; total anchors: {len(data['comparisons'])}; directed choices: {len(data['comparisons']) * 3}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
