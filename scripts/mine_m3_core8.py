#!/usr/bin/env python3
"""M3.1 reproducible Core-8 Sanskrit task miner & offline validator.

Sources (live --mine mode, sibling repos under parent/~/Documents/GitHub):
  - kosha/data/gita/gita_morphology_gold.tsv
  - SanskritGrammar/sangram/articles/tatpurusha/data/{annotations_full,validation_sample}.tsv
  - SanskritGrammar/sangram/articles/bahuvrihi/data/bahuvrihi_exemplars.tsv
  - samasacakra/top1000/data/scharf_gold.tsv (in-repo)
  - csl-orig/v02/mw/mw.txt (MWScan/2020)
  - csl-orig/v02/pw/pw.txt (PWScan/2020)

Outputs:
  - samasacakra/top1000/data/m3_core8_mined_candidates.tsv
  - drumam/src/m3_core8_bank.json  (conforms to drumam/src/m3_workflow_schema.json)

Offline CI mode (--check, default):
  Verifies schema conformance, exact 8x8=64 counts (4 train + 2 next_day_review
  + 2 held_out_control per subtype), zero duplicates, zero held-out leakage into
  trainer_data.js or training/review hints, canonical short-form bahuvrihi
  `yasya` norm (Ruling #4, 25-12-2026), and TSV<->JSON parity without needing
  external sibling repos.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCHEMA_PATH = REPO_ROOT / "drumam" / "src" / "m3_workflow_schema.json"
BANK_JSON_PATH = REPO_ROOT / "drumam" / "src" / "m3_core8_bank.json"
CANDIDATES_TSV_PATH = REPO_ROOT / "samasacakra" / "top1000" / "data" / "m3_core8_mined_candidates.tsv"
TRAINER_DATA_PATH = REPO_ROOT / "drumam" / "src" / "trainer_data.js"
SCHARF_GOLD_PATH = REPO_ROOT / "samasacakra" / "top1000" / "data" / "scharf_gold.tsv"

MW_URL_TMPL = "https://www.sanskrit-lexicon.uni-koeln.de/scans/MWScan/2020/web/webtc/indexcaller.php?input=slp1&output=SktDevaUnicode&key={key}"
PW_URL_TMPL = "https://www.sanskrit-lexicon.uni-koeln.de/scans/PWScan/2020/web/webtc/indexcaller.php?input=slp1&output=SktDevaUnicode&key={key}"

CORE8_ORDER = [
    "dvitiya",
    "sasthi",
    "sasthyartha",
    "loc-bv",
    "itaretara",
    "samahara-dv",
    "yatha",
    "vipsa",
]

SUBTYPE_CLASS = {
    "dvitiya": "tatpurusa",
    "sasthi": "tatpurusa",
    "sasthyartha": "bahuvrihi",
    "loc-bv": "bahuvrihi",
    "itaretara": "dvandva",
    "samahara-dv": "dvandva",
    "yatha": "avyayibhava",
    "vipsa": "avyayibhava",
}

TSV_COLUMNS = [
    "id",
    "taxonomy_key",
    "compound_class",
    "mode",
    "split_role",
    "origin_status",
    "surface_form",
    "lemma_iast",
    "devanagari",
    "slp1_key",
    "parts",
    "vigraha_canonical",
    "vigraha_optional_pronoun",
    "translation_ru",
    "source_pool",
    "source_ref",
    "mw_l",
    "pw_l",
    "url",
    "citation_note",
    "review_status",
]


def _resolve_sibling(*parts: str) -> Path:
    for base in (REPO_ROOT.parent, Path.home() / "Documents" / "GitHub"):
        cand = base.joinpath(*parts)
        if cand.exists():
            return cand
    return REPO_ROOT.parent.joinpath(*parts)


def _norm_iast(text: str) -> str:
    s = unicodedata.normalize("NFC", text).lower()
    s = re.sub(r"\[[^\]]*\]", "", s)
    s = re.sub(r"[\s\-]+", "", s)
    s = s.replace("ṁ", "ṃ")
    # Fold homorganic nasal before stop for corpus spelling variants (e.g., dvaṃdvātīta / dvandvātīta)
    s = re.sub(r"ṃ(?=[tdn])", "n", s)
    return s.strip()


def _clean_csl_snippet(raw: str) -> str:
    s = re.sub(r"<[^>]+>", " ", raw)
    s = re.sub(r"\{#([^#]+)#\}", r"\1", s)
    s = re.sub(r"\{%([^%]+)%\}", r"\1", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s[:220]


# Curated 64 primary Core-8 items + 1 disputed advanced candidate (gṛhajātaḥ).
# Every corpus ref and SLP1 key is cross-verified against live estate files in --mine mode.
# Bahuvrihi vigraha strictly follows Ruling #4 (25-12-2026): short canonical `yasya` (etc.),
# optional `(saḥ)`/`(sā)`/`(te)` stored in `vigraha_optional_pronoun`.
CURATED_PRIMARY: list[dict] = [
    # ════════════════════════════════════════════════════════════════════════
    # 1. tatpuruṣa · dvitīyā (anchor: grāmagataḥ) — 1 existing + 7 mined = 8
    #    (gṛhajātaḥ moved to ADVANCED_CANDIDATES per M3_SUBTYPE_REGISTRY)
    # ════════════════════════════════════════════════════════════════════════
    dict(
        id="m3-dvitiya-001", key="dvitiya", role="train", origin="existing_trainer",
        surface="grāmagataḥ", lemma="grāmagata", devan="ग्रामगतः", slp1="grAmagata",
        parts=["grāma-", "gataḥ"], vigraha=["grāmam", "gataḥ"], opt_pron=None,
        rel_key="acc_goal",
        rel_q="На какой падежный вопрос отвечает grāma- по отношению к gataḥ?",
        rel_opts=[
            ("acc_goal", "Первая часть обозначает цель движения («в деревню»)."),
            ("loc_place", "Первая часть обозначает место пребывания («в деревне»)."),
            ("gen_poss", "Первая часть обозначает принадлежность («чьей деревни»)."),
        ],
        distractors={"grāme": "При глаголе движения √gam нужен не локатив, а направление — куда?", "grāmasya": "gataḥ управляет винительным падежом цели, не родительным."},
        trans_ru="пошедший в деревню",
        blank_ru="___ (пошедший в деревню)",
        source_pool="MW+PW/Pāṇini", source_ref="Pāṇ. 2.1.24 (Kāśikā)",
        gita_verse=None, sangram_id=None, scharf_id=None,
        note_ru="Эталонный пример dvitīyā-tatpuruṣa с ktānta gata- (Pāṇ. 2.1.24).",
        sutras=["Pāṇ. 2.1.24"], alts=[],
    ),
    dict(
        id="m3-dvitiya-002", key="dvitiya", role="train", origin="mined_sangram_gita",
        surface="antagatam", lemma="antagata", devan="अन्तगतम्", slp1="antagata",
        parts=["anta-", "gatam"], vigraha=["antam", "gatam"], opt_pron=None,
        rel_key="acc_goal",
        rel_q="Куда «дошло» действие (pāpam) в anta-gatam?",
        rel_opts=[
            ("acc_goal", "Первая часть обозначает предел/цель движения («до конца»)."),
            ("ins_means", "Первая часть обозначает орудие («концом»)."),
            ("abl_source", "Первая часть обозначает источник («от конца»)."),
        ],
        distractors={"ante": "В сандхи с gata- по Pāṇ. 2.1.24 стоит аккузатив предела antam.", "antasya": "Здесь не родительный принадлежности, а предел, к которому пришло действие."},
        trans_ru="дошедшее до конца (иссякшее)",
        blank_ru="У тех, чьё зло ___ (дошло до конца)",
        source_pool="SangramP4+Gita+MW+PW", source_ref="MBh. 6 / BG 7.28",
        gita_verse="7.28", sangram_id="2577022", scharf_id=None,
        note_ru="Оба прохода Sangram P4 (A и B) единогласно размечают tat-dvitiya как прямую параллель к grāmagataḥ.",
        sutras=["Pāṇ. 2.1.24"], alts=[],
    ),
    dict(
        id="m3-dvitiya-003", key="dvitiya", role="train", origin="mined_mw_pw",
        surface="śaraṇāgataḥ", lemma="śaraṇāgata", devan="शरणागतः", slp1="SaraRAgata",
        parts=["śaraṇa-", "āgataḥ"], vigraha=["śaraṇam", "āgataḥ"], opt_pron=None,
        rel_key="acc_goal",
        rel_q="Какую роль играет śaraṇa- («прибежище») при āgataḥ («пришедший»)?",
        rel_opts=[
            ("acc_goal", "Цель прихода — «пришедший к прибежищу / за защитой»."),
            ("gen_poss", "Принадлежность — «чьё прибежище»."),
            ("adj_same", "Оба слова описывают один предмет."),
        ],
        distractors={"śaraṇāt": "Здесь направление к убежищу, а не бегство от него.", "śaraṇe": "С причастием движения āgataḥ по Pāṇ. 2.1.24 ожидается винительный падеж цели."},
        trans_ru="пришедший за прибежищем (беженец)",
        blank_ru="Всякий, ___ (пришедший под защиту)",
        source_pool="MW+PW", source_ref="Mn. / MBh. (MW; PW)",
        gita_verse=None, sangram_id=None, scharf_id=None,
        note_ru="Классический пример с ā-gata- (причастие движения с аккузативом цели).",
        sutras=["Pāṇ. 2.1.24"], alts=[],
    ),
    dict(
        id="m3-dvitiya-004", key="dvitiya", role="train", origin="mined_mw_pw",
        surface="aśvārūḍhaḥ", lemma="aśvārūḍha", devan="अश्वारूढः", slp1="aSvArUQa",
        parts=["aśva-", "ārūḍhaḥ"], vigraha=["aśvam", "ārūḍhaḥ"], opt_pron=None,
        rel_key="acc_goal",
        rel_q="Какой падеж требует ārūḍhaḥ («взобравшийся, севший верхом»)?",
        rel_opts=[
            ("acc_goal", "Винительный: «взобравшийся на коня»."),
            ("ins_means", "Творительный: «посредством коня»."),
            ("gen_poss", "Родительный: «коня»."),
        ],
        distractors={"aśvena": "Глагол ā-√ruh («садиться верхом на») управляет аккузативом объекта.", "aśvasya": "aśva- здесь прямой объект глагола ā-√ruh, не обладатель."},
        trans_ru="севший верхом на коня (всадник)",
        blank_ru="Царский гонец, ___ (верхом на коне)",
        source_pool="MW+PW", source_ref="Kathās. (MW; PW)",
        gita_verse=None, sangram_id=None, scharf_id=None,
        note_ru="Типичный dvitīyā-tatpuruṣa с переходным причастием ā-rūḍha- (глагол ā-√ruh + acc.).",
        sutras=["Pāṇ. 2.1.24"], alts=["В некоторых учебниках допускается локатив aśve ārūḍhaḥ по смыслу «на коне»."],
    ),
    dict(
        id="m3-dvitiya-005", key="dvitiya", role="next_day_review", origin="mined_gita",
        surface="guṇātītaḥ", lemma="guṇātīta", devan="गुणातीतः", slp1="guRAtIta",
        parts=["guṇa-", "atītaḥ"], vigraha=["guṇān", "atītaḥ"], opt_pron=None,
        rel_key="acc_goal",
        rel_q="Что означает связь guṇa- и atītaḥ («перешедший за»)?",
        rel_opts=[
            ("acc_goal", "Преодоление границы (acc.): «вышедший за пределы гун»."),
            ("abl_source", "Удаление от точки (abl.)."),
            ("adj_same", "Согласованное определение."),
        ],
        distractors={"guṇebhyaḥ": "atīta- входит в список Pāṇ. 2.1.24 (śritātīta-...) и управляет аккузативом.", "guṇāḥ": "Первая часть — зависимый член, не подлежащее."},
        trans_ru="вышедший за пределы гун",
        blank_ru="По каким признакам узнаётся тот, кто ___ (вышел за пределы гун)?",
        source_pool="Gita+MW", source_ref="BG 14.25",
        gita_verse="14.25", sangram_id=None, scharf_id=None,
        note_ru="Прямо подпадает под правило Pāṇ. 2.1.24 (atīta- с аккузативом множественного числа guṇān).",
        sutras=["Pāṇ. 2.1.24"], alts=[],
    ),
    dict(
        id="m3-dvitiya-006", key="dvitiya", role="next_day_review", origin="mined_gita",
        surface="yogārūḍhaḥ", lemma="yogārūḍha", devan="योगारूढः", slp1="yogArUQa",
        parts=["yoga-", "ārūḍhaḥ"], vigraha=["yogam", "ārūḍhaḥ"], opt_pron=None,
        rel_key="acc_goal",
        rel_q="Какая связь между yoga- и ārūḍhaḥ («взошедший на»)?",
        rel_opts=[
            ("acc_goal", "Аккузатив цели/объекта: «взошедший на (вершину) йоги»."),
            ("gen_poss", "Родительный принадлежности."),
            ("dv_pair", "Два равноправных члена."),
        ],
        distractors={"yogena": "ā-√ruh в значении «восходить на» требует винительного падежа.", "yoge": "В строгой виграхе при ārūḍha- ставится аккузатив yogam."},
        trans_ru="достигший ступени йоги",
        blank_ru="Для мудреца, ___ (взошедшего на йогу)",
        source_pool="Gita+MW", source_ref="BG 6.03",
        gita_verse="6.03", sangram_id=None, scharf_id=None,
        note_ru="Параллель к aśvārūḍhaḥ в переносном значении восхождения к практике йоги.",
        sutras=["Pāṇ. 2.1.24"], alts=[],
    ),
    dict(
        id="m3-dvitiya-007", key="dvitiya", role="held_out_control", origin="mined_gita",
        surface="dvandvātītaḥ", lemma="dvandvātīta", devan="द्वन्द्वातीतः", slp1="dvaMdvAtIta",
        parts=["dvandva-", "atītaḥ"], vigraha=["dvandvān", "atītaḥ"], opt_pron=None,
        rel_key="acc_goal",
        rel_q="Какую падежную связь выражает -atītaḥ («вышедший за»)?",
        rel_opts=[
            ("acc_goal", "Аккузатив преодолеваемого: «перешедший за противоположности»."),
            ("loc_place", "Локатив места."),
            ("bv_poss", "Признак третьего лица («у кого есть противоположности»)."),
        ],
        distractors={"dvandvebhyaḥ": "По Pāṇ. 2.1.24 при atīta- ставится винительный падеж (dvandvān).", "dvandvam": "Обычно употребляется мн. ч. dvandvān (пары противоположностей)."},
        trans_ru="преодолевший противоположности",
        blank_ru="Свободный от зависти и ___ (вышедший за пределы двойственности)",
        source_pool="Gita+MW", source_ref="BG 4.22",
        gita_verse="4.22", sangram_id=None, scharf_id=None,
        note_ru="Отложенный контроль; параллель к Pāṇ. 2.1.24 (atīta-).",
        sutras=["Pāṇ. 2.1.24"], alts=[],
    ),
    dict(
        id="m3-dvitiya-008", key="dvitiya", role="held_out_control", origin="mined_mw_pw",
        surface="kālātītaḥ", lemma="kālātīta", devan="कालातीतः", slp1="kAlAtIta",
        parts=["kāla-", "atītaḥ"], vigraha=["kālam", "atītaḥ"], opt_pron=None,
        rel_key="acc_goal",
        rel_q="Как связана первая основа kāla- («время/срок») с atītaḥ («истёкший/вышедший за»)?",
        rel_opts=[
            ("acc_goal", "Аккузатив предела: «вышедший за отведённый срок»."),
            ("gen_poss", "Родительный принадлежности: «времени»."),
            ("dv_pair", "Сочинительное соединение «время и прошедшее»."),
        ],
        distractors={"kālāt": "atīta- по Pāṇ. 2.1.24 регулярно образует dvitīyā-tatpuruṣa.", "kāle": "Речь не о событии внутри срока, а о выходе за него."},
        trans_ru="просроченный, вышедший за срок",
        blank_ru="Речь, ставшая ___ (несвоевременной, просроченной)",
        source_pool="MW+PW", source_ref="MBh. 12 / R. 4.28.16",
        gita_verse=None, sangram_id=None, scharf_id=None,
        note_ru="Отложенный контроль; подтверждён в обоих словарях (MW + PW) и эпосе.",
        sutras=["Pāṇ. 2.1.24"], alts=[],
    ),

    # ════════════════════════════════════════════════════════════════════════
    # 2. tatpuruṣa · ṣaṣṭhī (anchor: rājaputraḥ) — 5 existing + 3 mined = 8
    # ════════════════════════════════════════════════════════════════════════
    dict(
        id="m3-sasthi-001", key="sasthi", role="train", origin="existing_trainer",
        surface="rājasevakaḥ", lemma="rājasevaka", devan="राजसेवकः", slp1="rAjasevaka",
        parts=["rāja-", "sevakaḥ"], vigraha=["rājñaḥ", "sevakaḥ"], opt_pron=None,
        rel_key="gen_poss",
        rel_q="На какой падежный вопрос отвечает rāja- по отношению к sevakaḥ?",
        rel_opts=[
            ("gen_poss", "Родительный принадлежности: «чей слуга? — царя»."),
            ("ins_means", "Творительный деятеля: «кем служим?»."),
            ("adj_same", "Согласованное определение: «царь-слуга»."),
        ],
        distractors={"rājā": "В виграхе зависимый член должен стоять в косвенном падеже, не в именительном.", "sevakam": "Главный член sevakaḥ остаётся в именительном падеже."},
        trans_ru="слуга царя",
        blank_ru="___ (слуга царя) исполнил приказ.",
        source_pool="MW+PW", source_ref="Kathās. / BhP.",
        gita_verse=None, sangram_id=None, scharf_id=None,
        note_ru="Учебный эталон ṣaṣṭhī-tatpuruṣa (40,56 % по Kulkarni & Kumar).",
        sutras=["Pāṇ. 2.2.8"], alts=[],
    ),
    dict(
        id="m3-sasthi-002", key="sasthi", role="train", origin="existing_trainer",
        surface="himālayaḥ", lemma="himālaya", devan="हिमालयः", slp1="himAlaya",
        parts=["hima-", "ālayaḥ"], vigraha=["himasya", "ālayaḥ"], opt_pron=None,
        rel_key="gen_poss",
        rel_q="Какое отношение связывает hima- («снег») и ālayaḥ («обитель»)?",
        rel_opts=[
            ("gen_poss", "Родительный: «обитель снега»."),
            ("loc_place", "Локатив: «обитель в снегу»."),
            ("bv_poss", "«Тот, у кого есть обитель снега»."),
        ],
        distractors={"hime": "aalaya- означает «место чего», поэтому требует генитива.", "himāḥ": "Первая часть — не множественное число подлежащего."},
        trans_ru="обитель снега (Гималаи)",
        blank_ru="Среди неподвижных — я ___ (обитель снега)",
        source_pool="Gita+MW+PW", source_ref="BG 10.25",
        gita_verse="10.25", sangram_id=None, scharf_id=None,
        note_ru="Зафиксирован в Гите (10.25) как имя собственное горного хребта.",
        sutras=["Pāṇ. 2.2.8"], alts=[],
    ),
    dict(
        id="m3-sasthi-003", key="sasthi", role="train", origin="existing_trainer",
        surface="agnivarṇaḥ", lemma="agnivarṇa", devan="अग्निवर्णः", slp1="agnivarRa",
        parts=["agni-", "varṇaḥ"], vigraha=["agneḥ", "varṇaḥ"], opt_pron=None,
        rel_key="gen_poss",
        rel_q="Какой вопрос ставится от varṇaḥ («цвет») к agni- («огонь»)?",
        rel_opts=[
            ("gen_poss", "«Цвет чего? — огня» (ṣaṣṭhī-tatpuruṣa)."),
            ("abl_source", "«Цвет от огня» (pañcamī)."),
            ("dv_pair", "«Огонь и цвет» (dvandva)."),
        ],
        distractors={"agnau": "varṇa- требует определения по обладателю («цвет огня»), не локатива.", "agniḥ": "Первый член стоит в родительном падеже agneḥ."},
        trans_ru="цвет огня",
        blank_ru="___ (цвет огня) осветил свод.",
        source_pool="MW+PW", source_ref="MW L1048 / PW L624",
        gita_verse=None, sangram_id=None, scharf_id=None,
        note_ru="Внимание для редакции M3.3: MW/PW также фиксируют адъективное (bahuvrīhi) употребление «цвета огня» (mf(ā)n.).",
        sutras=["Pāṇ. 2.2.8"], alts=["В адъективном употреблении (MW L1048: mf(ā)n. 'having the colour of fire') трактуется как bahuvrīhi (agneḥ varṇaḥ iva varṇaḥ yasya)."],
    ),
    dict(
        id="m3-sasthi-004", key="sasthi", role="train", origin="existing_trainer",
        surface="agniśikhā", lemma="agniśikhā", devan="अग्निशिखा", slp1="agniSiKA",
        parts=["agni-", "śikhā"], vigraha=["agneḥ", "śikhā"], opt_pron=None,
        rel_key="gen_poss",
        rel_q="Какую связь выражает agni- перед śikhā («язык, гребень пламени»)?",
        rel_opts=[
            ("gen_poss", "«Язык чего? — огня» (родительный)."),
            ("ins_means", "«Язык с помощью огня»."),
            ("adj_same", "«Огненный-язык» как два имени."),
        ],
        distractors={"agninā": "Здесь отношение части к целому, не орудия.", "agnau": "śikhā принадлежит огню (gen.), а не просто находится в нём."},
        trans_ru="язык огня (пламя)",
        blank_ru="Вспыхнувший ___ (язык пламени)",
        source_pool="MW+PW", source_ref="ŚBr. (MW; PW)",
        gita_verse=None, sangram_id=None, scharf_id=None,
        note_ru="Классический ṣaṣṭhī-tatpuruṣa, засвидетельствованный начиная с Śatapatha-Brāhmaṇa.",
        sutras=["Pāṇ. 2.2.8"], alts=[],
    ),
    dict(
        id="m3-sasthi-005", key="sasthi", role="next_day_review", origin="existing_trainer",
        surface="nṛpatiḥ", lemma="nṛpati", devan="नृपतिः", slp1="nfpati",
        parts=["nṛ-", "patiḥ"], vigraha=["nṛṇām", "patiḥ"], opt_pron=None,
        rel_key="gen_poss",
        rel_q="Какую роль выполняет nṛ- («люди/мужи») при patiḥ («владыка»)?",
        rel_opts=[
            ("gen_poss", "Родительный мн. ч.: «владыка людей»."),
            ("dat_purpose", "Дательный цели: «владыка для людей»."),
            ("dv_pair", "«Человек и владыка»."),
        ],
        distractors={"nṛbhiḥ": "Слова типа patiḥ («владыка кого») требуют генитива nṛṇām.", "nṛṣu": "В RV встречается и nṛṇāṃ patiḥ — канонический генитив."},
        trans_ru="владыка людей (царь)",
        blank_ru="По велению ___ (владыки людей)",
        source_pool="MW+PW", source_ref="RV. (MW; PW)",
        gita_verse=None, sangram_id=None, scharf_id=None,
        note_ru="Ведийский прототип (в RV сохраняется даже раздельное nṛṇām patiḥ).",
        sutras=["Pāṇ. 2.2.8"], alts=[],
    ),
    dict(
        id="m3-sasthi-006", key="sasthi", role="next_day_review", origin="mined_scharf",
        surface="munigaṇaḥ", lemma="munigaṇa", devan="मुनिगणः", slp1="munigaRa",
        parts=["muni-", "gaṇaḥ"], vigraha=["munīnām", "gaṇaḥ"], opt_pron=None,
        rel_key="gen_poss",
        rel_q="Какая связь между muni- («мудрец») и gaṇaḥ («множество, сонм»)?",
        rel_opts=[
            ("gen_poss", "Родительный мн. ч.: «сонм мудрецов»."),
            ("adj_same", "Одинаковый падеж обоих слов."),
            ("loc_place", "«Сонм среди мудрецов»."),
        ],
        distractors={"munaye": "Собирательное gaṇaḥ отвечает на вопрос «чей/кого» (gen. pl.).", "munayaḥ": "В виграхе зависимое слово стоит в родительном падеже, не в именительном."},
        trans_ru="сонм мудрецов",
        blank_ru="Окружённый великим ___ (сонмом мудрецов)",
        source_pool="Scharf", source_ref="Rāmopākhyāna 257.2 (Scharf p.50)",
        gita_verse=None, sangram_id=None, scharf_id="scharf-ramopakhyana-2003-compounds#p14.2",
        note_ru="Выгружено из cleared-ветки Scharf (2003), с. 50 §IID3eva.",
        sutras=["Pāṇ. 2.2.8"], alts=[],
    ),
    dict(
        id="m3-sasthi-007", key="sasthi", role="held_out_control", origin="mined_sangram",
        surface="nārīkulam", lemma="nārīkula", devan="नारीकुलम्", slp1="nArIkula",
        parts=["nārī-", "kulam"], vigraha=["nārīṇām", "kulam"], opt_pron=None,
        rel_key="gen_poss",
        rel_q="На какой вопрос отвечает nārī- по отношению к kulam («множество, род»)?",
        rel_opts=[
            ("gen_poss", "Родительный мн. ч.: «сонм/род женщин»."),
            ("acc_goal", "Винительный цели."),
            ("bv_poss", "Посессивное определение."),
        ],
        distractors={"nārīṣu": "kulam как собирательное имя требует родительного падежа.", "nāryāḥ": "Обычно подразумевается множество женщин (nārīṇām)."},
        trans_ru="собрание (множество) женщин",
        blank_ru="Все, как ___ (сонм женщин)",
        source_pool="SangramP4", source_ref="LiPur 1.29 s23",
        gita_verse=None, sangram_id="1968519", scharf_id=None,
        note_ru="Отложенный контроль; оба прохода Sangram P4 (A и B) единогласно размечают tat-sasthi.",
        sutras=["Pāṇ. 2.2.8"], alts=[],
    ),
    dict(
        id="m3-sasthi-008", key="sasthi", role="held_out_control", origin="mined_sangram",
        surface="gajānīkam", lemma="gajānīka", devan="गजानीकम्", slp1="gajAnIka",
        parts=["gaja-", "anīkam"], vigraha=["gajānām", "anīkam"], opt_pron=None,
        rel_key="gen_poss",
        rel_q="Какое отношение связывает gaja- («слон») и anīkam («войско, отряд», ср. р.)?",
        rel_opts=[
            ("gen_poss", "Родительный мн. ч.: «войско слонов»."),
            ("ins_means", "Творительный: «войско посредством слонов»."),
            ("bv_poss", "Бахуврихи муж. р. («обладающий войском слонов»)."),
        ],
        distractors={"gajān": "anīkam — имя существительное, не причастие движения.", "gajaiḥ": "В контексте MBh 9.24.52 (n. sg.) это родительный состава."},
        trans_ru="войско слонов (слоновий отряд)",
        blank_ru="Прорвав мощное ___ (войско слонов)",
        source_pool="SangramP4+MW+PW", source_ref="MBh. 9.24 s52",
        gita_verse=None, sangram_id="2826845", scharf_id=None,
        note_ru="Отложенный контроль; оба прохода Sangram P4 согласны (tat-sasthi, ср. р. sg.).",
        sutras=["Pāṇ. 2.2.8"], alts=["В мужском роде MW L62427/PW L34128 фиксируют bahuvrīhi-омоним Gajānīka (имя собственное, MBh. 7.7011)."],
    ),

    # ════════════════════════════════════════════════════════════════════════
    # 3. bahuvrīhi · ṣaṣṭhyartha (anchor: pītāmbaraḥ) — 1 existing + 7 mined = 8
    #    Ruling #4: canonical short `yasya` (etc.), optional `(saḥ)` in opt_pron
    # ════════════════════════════════════════════════════════════════════════
    dict(
        id="m3-sasthyartha-001", key="sasthyartha", role="train", origin="existing_trainer",
        surface="pītāmbaraḥ", lemma="pītāmbara", devan="पीताम्बरः", slp1="pItAmbara",
        parts=["pīta-", "ambaraḥ"], vigraha=["pītam", "ambaram", "yasya"], opt_pron="(saḥ)",
        rel_key="bv_poss",
        rel_q="Кого описывает слово pītāmbaraḥ (муж. р., тогда как ambara- — ср. р.)?",
        rel_opts=[
            ("bv_poss", "Внешнее лицо (Вишну/Кришна): «тот, у кого жёлтая одежда»."),
            ("adj_same", "Саму одежду: «жёлтая одежда» (karmadhāraya)."),
            ("gen_poss", "Родительный принадлежности: «одежда жёлтого»."),
        ],
        distractors={"ambaraḥ": "Сама основа ambara- среднего рода: в виграхе должно быть ambaram.", "saḥ": "По норме (решение 25-12-2026) каноническая виграха обрывается на yasya; (saḥ) — опциональная подсказка."},
        trans_ru="тот, у кого жёлтая одежда (о Вишну/Кришне)",
        blank_ru="К нему явился ___ (облачённый в жёлтые одежды)",
        source_pool="MW+PW", source_ref="MW L124842 / PW L67376",
        gita_verse=None, sangram_id=None, scharf_id=None,
        note_ru="Учебный эталон ṣaṣṭhyartha-bahuvrīhi; смена рода (ср. р. → муж. р.) сразу выдаёт экзоцентричность.",
        sutras=["Pāṇ. 2.2.24"], alts=[],
    ),
    dict(
        id="m3-sasthyartha-002", key="sasthyartha", role="train", origin="mined_gita",
        surface="sthitaprajñaḥ", lemma="sthitaprajña", devan="स्थितप्रज्ञः", slp1="sTitaprajYa",
        parts=["sthita-", "prajñaḥ"], vigraha=["sthitā", "prajñā", "yasya"], opt_pron="(saḥ)",
        rel_key="bv_poss",
        rel_q="Кого характеризует мужской род sthitaprajñaḥ при женской основе prajñā?",
        rel_opts=[
            ("bv_poss", "Человека: «тот, у кого устойчива мудрость»."),
            ("adj_same", "Саму мудрость: «устойчивая мудрость»."),
            ("loc_inside", "Место внутри мудрости."),
        ],
        distractors={"sthitaḥ": "Внутри виграхи sthita- согласуется с женским родом prajñā → sthitā.", "prajñaḥ": "Исходная основа — женского рода prajñā."},
        trans_ru="тот, у кого устойчива мудрость",
        blank_ru="Его называют ___ (твердым в мудрости)",
        source_pool="Gita+MW+PW", source_ref="BG 2.55",
        gita_verse="2.55", sangram_id=None, scharf_id=None,
        note_ru="Один из самых известных ṣaṣṭhyartha-bahuvrīhi Бхагавадгиты (праджня ж. р. → эпитет муж. р.).",
        sutras=["Pāṇ. 2.2.24"], alts=[],
    ),
    dict(
        id="m3-sasthyartha-003", key="sasthyartha", role="train", origin="mined_scharf",
        surface="mūḍhabuddhiḥ", lemma="mūḍhabuddhi", devan="मूढबुद्धिः", slp1="mUQabudDi",
        parts=["mūḍha-", "buddhiḥ"], vigraha=["mūḍhā", "buddhiḥ", "yasya"], opt_pron="(saḥ)",
        rel_key="bv_poss",
        rel_q="Что указывает на bahuvrīhi в слове mūḍhabuddhiḥ (муж. р., buddhi- — ж. р.)?",
        rel_opts=[
            ("bv_poss", "Эпитет человека: «тот, у кого помрачён разум»."),
            ("adj_same", "Просто именное словосочетание «помрачённый разум»."),
            ("dv_pair", "«Омрачённое и разум»."),
        ],
        distractors={"mūḍhaḥ": "С основой женского рода buddhiḥ причастие согласуется в ж. р.: mūḍhā.", "yena": "Здесь отношение обладания признаком (yasya), не агенса действия."},
        trans_ru="тот, у кого помрачён разум",
        blank_ru="___ (помрачённый разумом) не внял совету.",
        source_pool="Scharf+MW+PW", source_ref="Rāmopākhyāna 257.7 (Scharf p.53)",
        gita_verse=None, sangram_id=None, scharf_id="scharf-ramopakhyana-2003-compounds#p17.5",
        note_ru="Выгружено из cleared-ветки Scharf (2003), с. 53; подтверждён в MW и PW.",
        sutras=["Pāṇ. 2.2.24"], alts=[],
    ),
    dict(
        id="m3-sasthyartha-004", key="sasthyartha", role="train", origin="mined_sangram",
        surface="priyayaśāḥ", lemma="priyayaśas", devan="प्रिययशाः", slp1="priyayaSas",
        parts=["priya-", "yaśāḥ"], vigraha=["priyam", "yaśaḥ", "yasya"], opt_pron="(saḥ)",
        rel_key="bv_poss",
        rel_q="Почему yaśas («слава», ср. р.) даёт форму муж. р. priyayaśāḥ?",
        rel_opts=[
            ("bv_poss", "Экзоцентрический эпитет: «тот, кому дорога слава / чья слава мила»."),
            ("adj_same", "Сама «милая слава»."),
            ("gen_poss", "«Слава милого»."),
        ],
        distractors={"priyaḥ": "Внутри виграхи прилагательное согласуется с yaśaḥ (ср. р.) → priyam.", "yasya": "Проверить нужно форму обоих согласованных членов."},
        trans_ru="тот, чья слава мила (славный)",
        blank_ru="Правитель, ___ (слава которого дорога всем)",
        source_pool="SangramP4", source_ref="SaundĀ 8 s57",
        gita_verse=None, sangram_id="4295984", scharf_id=None,
        note_ru="Оба прохода Sangram P4 (A и B) единогласно размечают bahuvrīhi (priyaṃ yaśo yasya).",
        sutras=["Pāṇ. 2.2.24"], alts=[],
    ),
    dict(
        id="m3-sasthyartha-005", key="sasthyartha", role="next_day_review", origin="mined_sangram",
        surface="kṣatadehaḥ", lemma="kṣatadeha", devan="क्षतदेहः", slp1="kzatadeha",
        parts=["kṣata-", "dehaḥ"], vigraha=["kṣataḥ", "dehaḥ", "yasya"], opt_pron="(saḥ)",
        rel_key="bv_poss",
        rel_q="Кого определяет kṣatadehaḥ (муж. р. при deha- муж. р.) в контексте?",
        rel_opts=[
            ("bv_poss", "Раненого героя: «тот, чьё тело изранено»."),
            ("gen_poss", "«Тело раны»."),
            ("dv_pair", "«Рана и тело»."),
        ],
        distractors={"kṣatam": "dehaḥ — мужского рода, поэтому внутри виграхи стоит kṣataḥ.", "deham": "Подлежащее придаточной виграхи — dehaḥ в именительном падеже."},
        trans_ru="тот, чьё тело изранено",
        blank_ru="Они подняли воина, ___ (чьё тело было изранено)",
        source_pool="SangramP4", source_ref="KSS 1.7 s96",
        gita_verse=None, sangram_id="1526107", scharf_id=None,
        note_ru="Оба прохода Sangram P4 согласны (bahuvrīhi). Показывает, что при совпадении рода решает синтаксис и контекст.",
        sutras=["Pāṇ. 2.2.24"], alts=[],
    ),
    dict(
        id="m3-sasthyartha-006", key="sasthyartha", role="next_day_review", origin="mined_sangram",
        surface="viṣaṇṇavadanaḥ", lemma="viṣaṇṇavadana", devan="विषण्णवदनः", slp1="vizaRRavadana",
        parts=["viṣaṇṇa-", "vadanaḥ"], vigraha=["viṣaṇṇam", "vadanam", "yasya"], opt_pron="(saḥ)",
        rel_key="bv_poss",
        rel_q="Какой признак сразу отличает viṣaṇṇavadanaḥ (муж. р.) от karmadhāraya?",
        rel_opts=[
            ("bv_poss", "Род: vadana- (ср. р.) переходит в муж. р., описывая человека с печальным лицом."),
            ("adj_same", "Означает само «печальное лицо»."),
            ("loc_inside", "Указывает место на лице."),
        ],
        distractors={"viṣaṇṇaḥ": "vadana- среднего рода, поэтому внутри виграхи стоит viṣaṇṇam.", "vadanaḥ": "Исходная основа vadana- среднего рода → vadanam."},
        trans_ru="тот, у кого печальное лицо",
        blank_ru="Придя, ___ (с опечаленным лицом)",
        source_pool="SangramP4", source_ref="Rām. Bā. 61 s3",
        gita_verse=None, sangram_id="4005952", scharf_id=None,
        note_ru="Оба прохода Sangram P4 единогласно размечают bahuvrīhi.",
        sutras=["Pāṇ. 2.2.24"], alts=[],
    ),
    dict(
        id="m3-sasthyartha-007", key="sasthyartha", role="held_out_control", origin="mined_gita",
        surface="sthitadhīḥ", lemma="sthitadhī", devan="स्थितधीः", slp1="sTitaDI",
        parts=["sthita-", "dhīḥ"], vigraha=["sthitā", "dhīḥ", "yasya"], opt_pron="(saḥ)",
        rel_key="bv_poss",
        rel_q="Кого называет слово sthitadhīḥ (эпитет мудреца)?",
        rel_opts=[
            ("bv_poss", "Человека: «тот, у кого твёрд ум/рассудок»."),
            ("adj_same", "Саму «твёрдую мысль»."),
            ("gen_poss", "«Мысль твёрдого»."),
        ],
        distractors={"sthitaḥ": "dhīḥ — женского рода, поэтому внутри виграхи согласуется sthitā.", "yasyāḥ": "Эпитет относится к мужчине (muniḥ), поэтому yasya."},
        trans_ru="тот, у кого твёрдый ум",
        blank_ru="Он зовётся мудрецом ___ (с непоколебимым умом)",
        source_pool="Gita+MW+PW", source_ref="BG 2.54",
        gita_verse="2.54", sangram_id=None, scharf_id=None,
        note_ru="Отложенный контроль; параллелен sthitaprajñaḥ (соседняя шлока BG 2.54–55).",
        sutras=["Pāṇ. 2.2.24"], alts=[],
    ),
    dict(
        id="m3-sasthyartha-008", key="sasthyartha", role="held_out_control", origin="mined_scharf",
        surface="sumadhyamā", lemma="sumadhyamā", devan="सुमध्यमा", slp1="sumaDyamA",
        parts=["su-", "madhyamā"], vigraha=["śobhanam", "madhyamam", "yasyāḥ"], opt_pron="(sā)",
        rel_key="bv_poss",
        rel_q="Почему местоимение в виграхе sumadhyamā — женского рода yasyāḥ?",
        rel_opts=[
            ("bv_poss", "Слово описывает женщину: «та, у кого прекрасная талия»."),
            ("adj_same", "Слово обозначает саму талию."),
            ("av_indecl", "Это наречие (avyayībhāva)."),
        ],
        distractors={"yasya": "sumadhyamā (ж. р.) относится к женщине, поэтому форма yasyāḥ.", "śobhanaḥ": "madhyamam («талия/середина») — среднего рода → śobhanam."},
        trans_ru="прекрасностанная (та, у кого красивая талия)",
        blank_ru="Увидев ту ___ (красавицу со стройной талией)",
        source_pool="Scharf+MW", source_ref="Rāmopākhyāna 259.5 (Scharf p.54)",
        gita_verse=None, sangram_id=None, scharf_id="scharf-ramopakhyana-2003-compounds#p18.1",
        note_ru="Отложенный контроль; проверяет женское согласование yasyāḥ (опц. (sā)).",
        sutras=["Pāṇ. 2.2.24"], alts=[],
    ),

    # ════════════════════════════════════════════════════════════════════════
    # 4. bahuvrīhi · loc-bv (anchor: cakrapāṇiḥ) — 1 existing + 7 mined = 8
    #    Vyadhikaraṇa-bahuvrīhi: second member in locative, canonical `yasya`
    # ════════════════════════════════════════════════════════════════════════
    dict(
        id="m3-loc-bv-001", key="loc-bv", role="train", origin="existing_trainer",
        surface="cakrapāṇiḥ", lemma="cakrapāṇi", devan="चक्रपाणिः", slp1="cakrapARi",
        parts=["cakra-", "pāṇiḥ"], vigraha=["cakram", "pāṇau", "yasya"], opt_pron="(saḥ)",
        rel_key="bv_loc",
        rel_q="Где находится диск (cakra-) и кого обозначает вся самаса?",
        rel_opts=[
            ("bv_loc", "Диск в руке (loc.), слово называет того, кто его держит (Вишну)."),
            ("adj_same", "Диск сам является рукой."),
            ("gen_poss", "«Рука диска»."),
        ],
        distractors={"pāṇiḥ": "Во втором члене выдхикарана-бахуврихи стоит локатив: pāṇau («в руке»).", "cakraḥ": "cakra- среднего рода → cakram."},
        trans_ru="тот, у кого диск в руке (Вишну)",
        blank_ru="Перед ним предстал ___ (с диском в руке)",
        source_pool="MW+PW", source_ref="ṢaḍvBr. 5.10 / MBh. 6.1900",
        gita_verse=None, sangram_id=None, scharf_id=None,
        note_ru="Эталон vyadhikaraṇa-bahuvrīhi (локатив справа + краткая yasya).",
        sutras=["Pāṇ. 2.2.24"], alts=[],
    ),
    dict(
        id="m3-loc-bv-002", key="loc-bv", role="train", origin="mined_gita",
        surface="śastrapāṇiḥ", lemma="śastrapāṇi", devan="शस्त्रपाणिः", slp1="SastrapARi",
        parts=["śastra-", "pāṇiḥ"], vigraha=["śastram", "pāṇau", "yasya"], opt_pron="(saḥ)",
        rel_key="bv_loc",
        rel_q="Какая падежная форма нужна для pāṇi- в виграхе śastrapāṇiḥ?",
        rel_opts=[
            ("bv_loc", "Локатив pāṇau: «тот, у кого оружие в руке»."),
            ("gen_poss", "Генитив pāṇeḥ: «оружие руки»."),
            ("dv_pair", "Двандва: «оружие и рука»."),
        ],
        distractors={"pāṇiḥ": "В vyadhikaraṇa-bahuvrīhi локатив выражает место: «в руке» → pāṇau.", "śastraḥ": "śastra- среднего рода → śastram."},
        trans_ru="вооружённый (с оружием в руке)",
        blank_ru="Если воины, ___ (с оружием в руках), убьют меня",
        source_pool="Gita+MW+PW", source_ref="BG 1.46 (pl. śastrapāṇayaḥ)",
        gita_verse="1.46", sangram_id=None, scharf_id=None,
        note_ru="В BG 1.46 стоит в мн. ч. śastrapāṇayaḥ (śastrāṇi pāṇiṣu yeṣām); здесь дана словарная форма ед. ч.",
        sutras=["Pāṇ. 2.2.24"], alts=[],
    ),
    dict(
        id="m3-loc-bv-003", key="loc-bv", role="train", origin="mined_mw_pw",
        surface="candraśekharaḥ", lemma="candraśekhara", devan="चन्द्रशेखरः", slp1="candraSeKara",
        parts=["candra-", "śekharaḥ"], vigraha=["candraḥ", "śekhare", "yasya"], opt_pron="(saḥ)",
        rel_key="bv_loc",
        rel_q="Где расположен месяц (candra-) в эпитете Шивы candraśekharaḥ?",
        rel_opts=[
            ("bv_loc", "На голове/в диадеме (loc.): «тот, у кого месяц в венце»."),
            ("adj_same", "«Лунный венец» (сам венец)."),
            ("gen_poss", "«Венец луны»."),
        ],
        distractors={"śekharaḥ": "Для передачи «в/на венце» нужен локатив śekhare.", "candram": "candra- мужского рода → candraḥ."},
        trans_ru="увенчанный месяцем (Шива)",
        blank_ru="Они воспели ___ (носящего месяц на челе)",
        source_pool="MW+PW", source_ref="Hariv. 14838 / Kum. 5.58",
        gita_verse=None, sangram_id=None, scharf_id=None,
        note_ru="Важен для разнообразия правых основ loc-bv (не только -pāṇi).",
        sutras=["Pāṇ. 2.2.24"], alts=[],
    ),
    dict(
        id="m3-loc-bv-004", key="loc-bv", role="train", origin="mined_mw_pw",
        surface="daṇḍapāṇiḥ", lemma="daṇḍapāṇi", devan="दण्डपाणिः", slp1="daRqapARi",
        parts=["daṇḍa-", "pāṇiḥ"], vigraha=["daṇḍaḥ", "pāṇau", "yasya"], opt_pron="(saḥ)",
        rel_key="bv_loc",
        rel_q="Какое отношение связывает daṇḍa- («посох») и pāṇi- («рука»)?",
        rel_opts=[
            ("bv_loc", "«Тот, у кого посох в руке» (vyadhikaraṇa-bahuvrīhi)."),
            ("gen_poss", "«Рука посоха»."),
            ("dv_pair", "«Посох и рука»."),
        ],
        distractors={"pāṇiḥ": "Место посоха обозначается локативом pāṇau.", "daṇḍam": "daṇḍa- мужского рода → daṇḍaḥ."},
        trans_ru="с посохом в руке (Яма / аскет)",
        blank_ru="К воротам подошёл страж ___ (с посохом в руке)",
        source_pool="MW+PW", source_ref="ŚBr. 11 / Kathās. 54",
        gita_verse=None, sangram_id=None, scharf_id=None,
        note_ru="Зафиксирован с Śatapatha-Brāhmaṇa; классический пример Pāṇ. gaṇa āhitāgnyādi.",
        sutras=["Pāṇ. 2.2.24"], alts=[],
    ),
    dict(
        id="m3-loc-bv-005", key="loc-bv", role="next_day_review", origin="mined_sangram",
        surface="ayaḥhastaiḥ", lemma="ayaḥhasta", devan="अयःहस्तैः", slp1="ayaHhasta",
        parts=["ayas-", "hastaiḥ"], vigraha=["ayaḥ", "haste", "yeṣām"], opt_pron="(te)",
        rel_key="bv_loc",
        rel_q="Почему воинов называют ayaḥhastaiḥ («с железом в руках»)?",
        rel_opts=[
            ("bv_loc", "Локативное отношение: «те, у кого железо (меч) в руке»."),
            ("adj_same", "«Железная рука» как предмет."),
            ("gen_poss", "«Рука железа»."),
        ],
        distractors={"hastaḥ": "Для значения «в руке» нужен локатив haste.", "yasya": "В тексте речь о многих воинах (инстр. мн. ч. -hastaiḥ) → yeṣām."},
        trans_ru="с железом (оружием) в руках",
        blank_ru="Поражённый воинами ___ (с железом в руках)",
        source_pool="SangramP4", source_ref="MBh. 7.97 s39",
        gita_verse=None, sangram_id="2694673", scharf_id=None,
        note_ru="Аттестованная форма из Sangram P4 (оба прохода — bahuvrīhi); даёт основу -hasta и мн. ч. yeṣām.",
        sutras=["Pāṇ. 2.2.24"], alts=[],
    ),
    dict(
        id="m3-loc-bv-006", key="loc-bv", role="next_day_review", origin="mined_mw_pw",
        surface="vajrapāṇiḥ", lemma="vajrapāṇi", devan="वज्रपाणिः", slp1="vajrapARi",
        parts=["vajra-", "pāṇiḥ"], vigraha=["vajraḥ", "pāṇau", "yasya"], opt_pron="(saḥ)",
        rel_key="bv_loc",
        rel_q="Кого называет эпитет vajrapāṇiḥ?",
        rel_opts=[
            ("bv_loc", "Индру: «тот, у кого ваджра (перун) в руке»."),
            ("gen_poss", "«Рука перуна»."),
            ("dv_pair", "«Перун и рука»."),
        ],
        distractors={"pāṇiḥ": "Место перуна передаётся локативом pāṇau.", "vajrasya": "vajra- выступает подлежащим внутри виграхи: vajraḥ pāṇau yasya."},
        trans_ru="держащий ваджру в руке (Индра)",
        blank_ru="Громовержец ___ (с ваджрой в руке)",
        source_pool="MW+PW", source_ref="MW L184937 / PW L97475",
        gita_verse=None, sangram_id=None, scharf_id=None,
        note_ru="Известнейший эпитет Индры; подтверждён в обоих словарях (MW и PW).",
        sutras=["Pāṇ. 2.2.24"], alts=[],
    ),
    dict(
        id="m3-loc-bv-007", key="loc-bv", role="held_out_control", origin="mined_mw_pw",
        surface="candracūḍaḥ", lemma="candracūḍa", devan="चन्द्रचूडः", slp1="candracUqa",
        parts=["candra-", "cūḍaḥ"], vigraha=["candraḥ", "cūḍāyām", "yasya"], opt_pron="(saḥ)",
        rel_key="bv_loc",
        rel_q="Где находится полумесяц (candra-) в эпитете candracūḍaḥ?",
        rel_opts=[
            ("bv_loc", "В пучке волос на макушке (loc. ж. р. cūḍāyām)."),
            ("adj_same", "Означает саму прядь волос."),
            ("gen_poss", "«Пучок волос луны»."),
        ],
        distractors={"cūḍā": "Основа cūḍā («хохолок/пучок волос») — ж. р., в локативе даёт cūḍāyām.", "cūḍe": "Женское склонение на -ā образует локатив на -āyām."},
        trans_ru="с месяцем в пучке волос (Шива)",
        blank_ru="Почитай ___ (носящего месяц в волосах)",
        source_pool="MW+PW", source_ref="Bhartṛ. / Kathās.",
        gita_verse=None, sangram_id=None, scharf_id=None,
        note_ru="Отложенный контроль; проверяет редкую локативную форму ж. р. cūḍāyām.",
        sutras=["Pāṇ. 2.2.24"], alts=[],
    ),
    dict(
        id="m3-loc-bv-008", key="loc-bv", role="held_out_control", origin="mined_mw_pw",
        surface="śūlapāṇiḥ", lemma="śūlapāṇi", devan="शूलपाणिः", slp1="SUlapARi",
        parts=["śūla-", "pāṇiḥ"], vigraha=["śūlam", "pāṇau", "yasya"], opt_pron="(saḥ)",
        rel_key="bv_loc",
        rel_q="Кого описывает śūlapāṇiḥ («трезубец в руке»)?",
        rel_opts=[
            ("bv_loc", "Шиву: «тот, у кого трезубец в руке»."),
            ("dv_pair", "«Трезубец и рука»."),
            ("gen_poss", "«Рука трезубца»."),
        ],
        distractors={"pāṇiḥ": "Поставьте второе слово в локатив: pāṇau.", "śūlaḥ": "śūla- среднего рода → śūlam."},
        trans_ru="с трезубцем в руке (Шива)",
        blank_ru="Явился сам ___ (держащий трезубец в руке)",
        source_pool="MW+PW", source_ref="BhP. (MW; PW)",
        gita_verse=None, sangram_id=None, scharf_id=None,
        note_ru="Отложенный контроль; параллель к cakrapāṇiḥ и vajrapāṇiḥ.",
        sutras=["Pāṇ. 2.2.24"], alts=[],
    ),

    # ════════════════════════════════════════════════════════════════════════
    # 5. dvandva · itaretara (anchor: rāmakṛṣṇau) — 4 existing + 4 mined = 8
    # ════════════════════════════════════════════════════════════════════════
    dict(
        id="m3-itaretara-001", key="itaretara", role="train", origin="existing_trainer",
        surface="rāmakṛṣṇau", lemma="rāmakṛṣṇa", devan="रामकृष्णौ", slp1="rAmakfzRa",
        parts=["rāma-", "kṛṣṇau"], vigraha=["rāmaḥ", "ca", "kṛṣṇaḥ", "ca"], opt_pron=None,
        rel_key="dv_iter",
        rel_q="Как выражено число участников в rāmakṛṣṇau?",
        rel_opts=[
            ("dv_iter", "Двойственным числом (-au): два отдельных имени через ca."),
            ("dv_sam", "Средним родом ед. ч. как совокупность."),
            ("gen_poss", "«Кришна Рамы»."),
        ],
        distractors={"rāmakṛṣṇam": "Имена двух людей образуют itaretara-dvandva в двойственном числе.", "kṛṣṇasya": "Оба имени равноправны — каждое в именительном падеже с ca."},
        trans_ru="Рама и Кришна",
        blank_ru="Вошли ___ (Рама и Кришна).",
        source_pool="MW+PW", source_ref="MW L177317 / PW L93864",
        gita_verse=None, sangram_id=None, scharf_id=None,
        note_ru="Классический учебный эталон itaretara-dvandva в двойственном числе.",
        sutras=["Pāṇ. 2.2.29"], alts=[],
    ),
    dict(
        id="m3-itaretara-002", key="itaretara", role="train", origin="existing_trainer",
        surface="hastyaśvāḥ", lemma="hastyaśva", devan="हस्त्यश्वाः", slp1="hastyaSva",
        parts=["hasti-", "aśvāḥ"], vigraha=["hastinaḥ", "ca", "aśvāḥ", "ca"], opt_pron=None,
        rel_key="dv_iter",
        rel_q="Почему hastyaśvāḥ стоит во множественном числе мужского рода?",
        rel_opts=[
            ("dv_iter", "Itaretara-dvandva: «слоны и лошади» как множество особей."),
            ("dv_sam", "Samāhāra-dvandva (всегда sg. n.)."),
            ("gen_poss", "«Лошади слона»."),
        ],
        distractors={"hastī": "У Зализняка §192 оба вида представлены во мн. ч.: hastinaḥ ca aśvāḥ ca.", "aśvam": "Вторичное окончание -āḥ задаёт род/число множественного числа."},
        trans_ru="слоны и лошади",
        blank_ru="По дороге шли ___ (слоны и лошади).",
        source_pool="MW+PW/Zaliznyak", source_ref="Zaliznyak §192; MW L262456",
        gita_verse=None, sangram_id=None, scharf_id=None,
        note_ru="Важное различие: Зализняк §192 даёт pl. itaretara (hastyaśvāḥ), тогда как R./VarBṛS. (MW L262456) знают и sg.n. samāhāra (hastyaśvam).",
        sutras=["Pāṇ. 2.2.29", "Pāṇ. 2.4.2"], alts=["В R. и VarBṛS. (MW L262456, PW L134334) засвидетельствована и форма samāhāra n. sg. hastyaśvam."],
    ),
    dict(
        id="m3-itaretara-003", key="itaretara", role="train", origin="existing_trainer",
        surface="sūryacandrau", lemma="sūryacandra", devan="सूर्यचन्द्रौ", slp1="sUryacandra",
        parts=["sūrya-", "candrau"], vigraha=["sūryaḥ", "ca", "candraḥ", "ca"], opt_pron=None,
        rel_key="dv_iter",
        rel_q="Что показывает двойственное число в sūryacandrau?",
        rel_opts=[
            ("dv_iter", "Два светила соединены сочинительно: «солнце и луна»."),
            ("dv_sam", "Обобщённая совокупность среднего рода."),
            ("adj_same", "«Солнечная луна»."),
        ],
        distractors={"sūryam": "В виграхе itaretara-dvandva оба члена стоят в именительном падеже.", "candraḥ_only": "Нужно соединить оба слова частицей ca."},
        trans_ru="солнце и луна",
        blank_ru="Сияют ___ (солнце и луна).",
        source_pool="MW+PW/Zaliznyak", source_ref="Zaliznyak §192; Ruppel p.141",
        gita_verse=None, sangram_id=None, scharf_id=None,
        note_ru="Внимание: в текущем trainer_data.js зафиксирована опечатка «sūryacandrou» (нужно исправить на sūryacandrau в M3.2).",
        sutras=["Pāṇ. 2.2.29"], alts=[],
    ),
    dict(
        id="m3-itaretara-004", key="itaretara", role="train", origin="mined_mw_pw",
        surface="devāsurāḥ", lemma="devāsura", devan="देवासुराः", slp1="devAsura",
        parts=["deva-", "asurāḥ"], vigraha=["devāḥ", "ca", "asurāḥ", "ca"], opt_pron=None,
        rel_key="dv_iter",
        rel_q="Какую пару групп соединяет devāsurāḥ?",
        rel_opts=[
            ("dv_iter", "«Боги и асуры» (два множества, pl. m.)."),
            ("gen_poss", "«Асуры богов»."),
            ("bv_poss", "«Тот, у кого есть боги и асуры»."),
        ],
        distractors={"devaḥ": "Речь идёт о двух целых классах существ: devāḥ ca asurāḥ ca.", "asurasya": "Члены сочинительной самасы равноправны."},
        trans_ru="боги и асуры",
        blank_ru="Сражались ___ (боги и асуры).",
        source_pool="MW+PW", source_ref="ŚBr. / MBh. / R.",
        gita_verse=None, sangram_id=None, scharf_id=None,
        note_ru="Высокочастотный эпический itaretara-dvandva во множественном числе.",
        sutras=["Pāṇ. 2.2.29"], alts=[],
    ),
    dict(
        id="m3-itaretara-005", key="itaretara", role="next_day_review", origin="existing_trainer",
        surface="atharvāṅgirasaḥ", lemma="atharvāṅgiras", devan="अथर्वाङ्गिरसः", slp1="aTarvANgiras",
        parts=["atharvan-", "aṅgirasaḥ"], vigraha=["atharvāṇaḥ", "ca", "aṅgirasaḥ", "ca"], opt_pron=None,
        rel_key="dv_iter",
        rel_q="Какая связь между atharvan- и aṅgiras- в atharvāṅgirasaḥ?",
        rel_opts=[
            ("dv_iter", "Два рода мудрецов: «Атхарваны и Ангирасы»."),
            ("gen_poss", "«Ангирасы Атхарвана»."),
            ("adj_same", "Единое имя собственное."),
        ],
        distractors={"atharvaṇaḥ": "В значении двух родов риши используется множественное число atharvāṇaḥ.", "aṅgirasam": "Оба члена равноправны (ном. мн. ч. с ca)."},
        trans_ru="Атхарваны и Ангирасы",
        blank_ru="Гимны ___ (Атхарванов и Ангирасов)",
        source_pool="MW+PW", source_ref="MW L3563 / PW L2380",
        gita_verse=None, sangram_id=None, scharf_id=None,
        note_ru="Закрывает ошибку «ṣaṣṭhī-tp» из более раннего аудита (W3.2).",
        sutras=["Pāṇ. 2.2.29"], alts=[],
    ),
    dict(
        id="m3-itaretara-006", key="itaretara", role="next_day_review", origin="mined_sangram",
        surface="patnīyajamānau", lemma="patnīyajamāna", devan="पत्नीयजमानौ", slp1="patnIyajamAna",
        parts=["patnī-", "yajamānau"], vigraha=["patnī", "ca", "yajamānaḥ", "ca"], opt_pron=None,
        rel_key="dv_iter",
        rel_q="Почему при женском первом члене patnī самаса стоит в муж. р. дв. ч. (-au)?",
        rel_opts=[
            ("dv_iter", "В itaretara-dvandva род задаётся последним членом (yajamānaḥ, m.)."),
            ("dv_sam", "Всегда средний род."),
            ("bv_poss", "Бахуврихи."),
        ],
        distractors={"patnyāḥ": "Оба участника обряда равноправны: patnī ca yajamānaḥ ca.", "yajamānam": "Оба имени ставятся в именительном падеже."},
        trans_ru="супруга и жертвователь",
        blank_ru="В обряде участвуют ___ (жена и жертвователь).",
        source_pool="SangramP4", source_ref="BaudhDhS 1.13 s5",
        gita_verse=None, sangram_id="437787", scharf_id=None,
        note_ru="Оба прохода Sangram P4 согласны (dvandva, du. m.); учит правилу рода по правому члену (Pāṇ. 2.4.26).",
        sutras=["Pāṇ. 2.2.29", "Pāṇ. 2.4.26"], alts=[],
    ),
    dict(
        id="m3-itaretara-007", key="itaretara", role="held_out_control", origin="mined_mw_pw",
        surface="mitrāvaruṇau", lemma="mitrāvaruṇa", devan="मित्रावरुणौ", slp1="mitrAvaruRa",
        parts=["mitrā-", "varuṇau"], vigraha=["mitraḥ", "ca", "varuṇaḥ", "ca"], opt_pron=None,
        rel_key="dv_iter",
        rel_q="Что представляет собой ведийское двойственное mitrāvaruṇau?",
        rel_opts=[
            ("dv_iter", "Двух богов, названных вместе: «Митра и Варуна» (devatā-dvandva)."),
            ("gen_poss", "«Варуна Митры»."),
            ("dv_sam", "Средний род совокупности."),
        ],
        distractors={"mitrā": "Удлинённое -ā- — архаическая черта devatā-dvandva; в классической виграхе пишется mitraḥ ca varuṇaḥ ca.", "varuṇasya": "Божественная пара равноправна."},
        trans_ru="Митра и Варуна",
        blank_ru="Гимн обращён к ___ (Митре и Варуне).",
        source_pool="MW+PW", source_ref="RV. (MW; PW)",
        gita_verse=None, sangram_id=None, scharf_id=None,
        note_ru="Отложенный контроль; классический ведийский devatā-dvandva (удлинённое ā — Pāṇ. 6.3.26).",
        sutras=["Pāṇ. 2.2.29", "Pāṇ. 6.3.26"], alts=[],
    ),
    dict(
        id="m3-itaretara-008", key="itaretara", role="held_out_control", origin="mined_sangram",
        surface="devarakṣasām", lemma="devarakṣas", devan="देवरक्षसाम्", slp1="devarakzas",
        parts=["deva-", "rakṣasām"], vigraha=["devāḥ", "ca", "rakṣāṃsi", "ca"], opt_pron=None,
        rel_key="dv_iter",
        rel_q="Какое объединение выражено в форме gen. pl. devarakṣasām?",
        rel_opts=[
            ("dv_iter", "Itaretara-dvandva: «(битва) богов и ракшасов»."),
            ("gen_poss", "«Ракшасы богов»."),
            ("bv_poss", "«У кого есть боги и ракшасы»."),
        ],
        distractors={"devaḥ": "Оба класса названы во множественном числе.", "rakṣaḥ": "rakṣas — ср. р., в мн. ч. образует форму rakṣāṃsi."},
        trans_ru="богов и ракшасов",
        blank_ru="Великое столкновение ___ (богов и ракшасов)",
        source_pool="SangramP4", source_ref="Rām. Utt. 28 s9",
        gita_verse=None, sangram_id="4222726", scharf_id=None,
        note_ru="Отложенный контроль; оба прохода Sangram P4 согласны (dvandva); тренирует ср. р. pl. rakṣāṃsi.",
        sutras=["Pāṇ. 2.2.29"], alts=[],
    ),

    # ════════════════════════════════════════════════════════════════════════
    # 6. dvandva · samahara-dv (anchor: pāṇipādamukham) — 2 existing + 6 mined = 8
    #    (śītoṣṇam already elsewhere in trainer_data.js, excluded here!)
    # ════════════════════════════════════════════════════════════════════════
    dict(
        id="m3-samahara-dv-001", key="samahara-dv", role="train", origin="existing_trainer",
        surface="pāṇipādamukham", lemma="pāṇipādamukha", devan="पाणिपादमुखम्", slp1="pARipAdamuKa",
        parts=["pāṇi-", "pāda-", "mukham"], vigraha=["pāṇī", "ca", "pādau", "ca", "mukham", "ca"], opt_pron=None,
        rel_key="dv_sam",
        rel_q="Почему три части тела объединены в форму среднего рода ед. ч. (-mukham)?",
        rel_opts=[
            ("dv_sam", "Совокупность частей тела — samāhāra-dvandva (Pāṇ. 2.4.2)."),
            ("dv_iter", "Перечисление во множественном числе."),
            ("gen_poss", "«Лицо руки и ноги»."),
        ],
        distractors={"pāṇiḥ": "У человека две руки → дв. ч. pāṇī.", "pādāḥ": "Две ноги → дв. ч. pādau."},
        trans_ru="руки, ноги и лицо (как единое целое)",
        blank_ru="Омыв ___ (руки, ноги и лицо)",
        source_pool="ExamplePack+MW/PW-constituent", source_ref="Pāṇ. 2.4.2; plate panipadamukha (cf. pāṇipāda MW L121479 / PW L65587)",
        gita_verse=None, sangram_id=None, scharf_id=None,
        example_pack_id="panipadamukha",
        note_ru="Учебный эталон samāhāra-dvandva (sg. n., части тела).",
        sutras=["Pāṇ. 2.4.2"], alts=[],
    ),
    dict(
        id="m3-samahara-dv-002", key="samahara-dv", role="train", origin="existing_trainer",
        surface="candratārakam", lemma="candratāraka", devan="चन्द्रतारकम्", slp1="candratAraka",
        parts=["candra-", "tārakam"], vigraha=["candraḥ", "ca", "tārakāḥ", "ca"], opt_pron=None,
        rel_key="dv_sam",
        rel_q="На что указывает окончание -am (sg. n.) в candratārakam?",
        rel_opts=[
            ("dv_sam", "Единая совокупность небесных тел (samāhāra-dvandva)."),
            ("dv_iter", "Двойственное число двух светил."),
            ("adj_same", "«Лунная звезда»."),
        ],
        distractors={"candram": "Оба имени в виграхе ставятся в именительном падеже.", "tārakam": "Звёзды обычно перечисляются во мн. ч. tārakāḥ."},
        trans_ru="луна и звёзды (совокупность)",
        blank_ru="В небе сияют ___ (луна и звёзды).",
        source_pool="MW+PW/Zaliznyak", source_ref="ŚBr. 14.6.7.13; Зализняк §192",
        gita_verse=None, sangram_id=None, scharf_id=None,
        note_ru="Зафиксирован в Śatapatha-Brāhmaṇa как n. sg. (MW L71690, PW L38966).",
        sutras=["Pāṇ. 2.4.2"], alts=[],
    ),
    dict(
        id="m3-samahara-dv-003", key="samahara-dv", role="train", origin="mined_sangram",
        surface="sadasat", lemma="sadasat", devan="सदसत्", slp1="sadasat",
        parts=["sat-", "asat"], vigraha=["sat", "ca", "asat", "ca"], opt_pron=None,
        rel_key="dv_sam",
        rel_q="Как объединены противоположности sat («сущее») и asat («несущее») в sadasat?",
        rel_opts=[
            ("dv_sam", "Совокупность пары противоположностей в sg. n. (samāhāra-dvandva)."),
            ("dv_iter", "Двойственное число двух лиц."),
            ("gen_poss", "«Несущее сущего»."),
        ],
        distractors={"saḥ": "Формы среднего рода причастия √as: sat и asat.", "asataḥ": "Оба члена стоят в именительном падеже."},
        trans_ru="сущее и несущее",
        blank_ru="Всё ___ (сущее и несущее)",
        source_pool="SangramP4+MW", source_ref="VaiśSū 9 s2",
        gita_verse=None, sangram_id="4852385", scharf_id=None,
        note_ru="Оба прохода Sangram P4 согласны (dvandva, sg. n. — «sac ca asac ca»).",
        sutras=["Pāṇ. 2.2.29", "Pāṇ. 2.4.12"], alts=[],
    ),
    dict(
        id="m3-samahara-dv-004", key="samahara-dv", role="train", origin="mined_mw_pw",
        surface="śirogrīvam", lemma="śirogrīva", devan="शिरोग्रीवम्", slp1="SirogrIva",
        parts=["śiras-", "grīvam"], vigraha=["śiraḥ", "ca", "grīvā", "ca"], opt_pron=None,
        rel_key="dv_sam",
        rel_q="Почему śirogrīvam («голова и шея») стоит в ед. ч. среднего рода?",
        rel_opts=[
            ("dv_sam", "Совокупность частей тела — samāhāra-dvandva (Pāṇ. 2.4.2)."),
            ("gen_poss", "«Шея головы»."),
            ("dv_iter", "Два отдельных предмета в дв. ч."),
        ],
        distractors={"śirasā": "Оба члена стоят в именительном падеже.", "grīvam": "Самостоятельная основа grīvā — женского рода."},
        trans_ru="голова и шея (совокупность)",
        blank_ru="Держа прямо ___ (голову и шею)",
        source_pool="MW+PW", source_ref="MaitrS. / AitBr. (MW; PW)",
        gita_verse=None, sangram_id=None, scharf_id=None,
        note_ru="Подтверждён в ведийской прозе (MaitrS., AitBr.) как n. sg.; не повторяет pāṇipāda-.",
        sutras=["Pāṇ. 2.4.2"], alts=[],
    ),
    dict(
        id="m3-samahara-dv-005", key="samahara-dv", role="next_day_review", origin="mined_sangram",
        surface="tīkṣṇoṣṇam", lemma="tīkṣṇoṣṇa", devan="तीक्ष्णोष्णम्", slp1="tIkzRozRa",
        parts=["tīkṣṇa-", "uṣṇam"], vigraha=["tīkṣṇam", "ca", "uṣṇam", "ca"], opt_pron=None,
        rel_key="dv_sam",
        rel_q="Какую связь выражает пара качеств tīkṣṇoṣṇam (sg. n.)?",
        rel_opts=[
            ("dv_sam", "Совокупность двух свойств (острое и горячее, sg. n.)."),
            ("adj_same", "Одно уточняет другое («остро-горячий»)."),
            ("bv_poss", "«Тот, у кого есть острое и горячее»."),
        ],
        distractors={"tīkṣṇaḥ": "В Suśruta это существительное ср. р., поэтому tīkṣṇam.", "uṣṇāḥ": "Форма стоит в sg. n. (совокупность)."},
        trans_ru="острое и горячее (совокупность)",
        blank_ru="Свойство вещества — ___ (острое и горячее)",
        source_pool="SangramP4", source_ref="Su. Sū. 46 s195",
        gita_verse=None, sangram_id="4494697", scharf_id=None,
        note_ru="Оба прохода Sangram P4 согласны (dvandva, sg. n. — «tīkṣṇaṃ ca uṣṇaṃ ca»).",
        sutras=["Pāṇ. 2.2.29", "Pāṇ. 2.4.12"], alts=[],
    ),
    dict(
        id="m3-samahara-dv-006", key="samahara-dv", role="next_day_review", origin="mined_mw_pw",
        surface="aharniśam", lemma="aharniśa", devan="अहर्निशम्", slp1="aharniSa",
        parts=["ahar-", "niśam"], vigraha=["ahaḥ", "ca", "niśā", "ca"], opt_pron=None,
        rel_key="dv_sam",
        rel_q="Что образуют день (ahas) и ночь (niśā) в форме aharniśam (sg. n.)?",
        rel_opts=[
            ("dv_sam", "Целые сутки как единая совокупность (samāhāra-dvandva)."),
            ("av_indecl", "Предложное наречие со значением «после ночи»."),
            ("gen_poss", "«Ночь дня»."),
        ],
        distractors={"ahni": "Оба члена в виграхе стоят в именительном падеже.", "niśam": "Самостоятельная основа niśā — женского рода."},
        trans_ru="день и ночь (сутки)",
        blank_ru="Продолжается ___ (день и ночь).",
        source_pool="MW+PW", source_ref="Mn. 1.74; 4.97",
        gita_verse=None, sangram_id=None, scharf_id=None,
        note_ru="Подтверждён в Manusmṛti (1.74; 4.97) как n. sg. (сутки).",
        sutras=["Pāṇ. 2.4.12"], alts=["В функции наречия времени aharniśam также употребляется адвербиально («денно и нощно»)."],
    ),
    dict(
        id="m3-samahara-dv-007", key="samahara-dv", role="held_out_control", origin="mined_mw_pw",
        surface="gavāśvam", lemma="gavāśva", devan="गवाश्वम्", slp1="gavASva",
        parts=["go-", "aśvam"], vigraha=["gāvaḥ", "ca", "aśvāḥ", "ca"], opt_pron=None,
        rel_key="dv_sam",
        rel_q="Почему скот и лошади объединены в форму среднего рода ед. ч. gavāśvam?",
        rel_opts=[
            ("dv_sam", "Совокупность домашнего скота — samāhāra-dvandva (Pāṇ. 2.4.2/12)."),
            ("gen_poss", "«Конь коровы»."),
            ("dv_iter", "Двойственное число двух животных."),
        ],
        distractors={"goḥ": "В виграхе перечисляются два рода животных в им. падеже мн. ч.", "aśvaḥ": "Речь идёт о множестве скота и лошадей, объединённых в одно целое."},
        trans_ru="скот и лошади (как имущество)",
        blank_ru="Он раздал ___ (коров и лошадей).",
        source_pool="MW+PW", source_ref="MBh. 1, 3 / R. 1.6.7",
        gita_verse=None, sangram_id=None, scharf_id=None,
        note_ru="Отложенный контроль; классический samāhāra-dvandva n. sg. в эпосе.",
        sutras=["Pāṇ. 2.4.12"], alts=[],
    ),
    dict(
        id="m3-samahara-dv-008", key="samahara-dv", role="held_out_control", origin="mined_mw_pw",
        surface="dārasutam", lemma="dārasuta", devan="दारसुतम्", slp1="dArasuta",
        parts=["dāra-", "sutam"], vigraha=["dārāḥ", "ca", "sutāḥ", "ca"], opt_pron=None,
        rel_key="dv_sam",
        rel_q="Какую структуру имеет форма среднего рода ед. ч. dārasutam?",
        rel_opts=[
            ("dv_sam", "Совокупность членов семьи: «жена и дети» (samāhāra-dvandva)."),
            ("gen_poss", "«Сын жены»."),
            ("adj_same", "Согласованное определение."),
        ],
        distractors={"dāraḥ": "Слово dārāḥ («жена/супруги») — всегда муж. р. мн. ч. (pl. tantum).", "dārasya": "Члены пары сочинены равноправно."},
        trans_ru="жена и дети (семья)",
        blank_ru="Заботиться о ___ (жене и детях)",
        source_pool="MW+PW", source_ref="Yājñ. 2.175",
        gita_verse=None, sangram_id=None, scharf_id=None,
        note_ru="Отложенный контроль; учит pl. tantum dārāḥ и сведению в n. sg. (MW L91678, PW L49796).",
        sutras=["Pāṇ. 2.4.12"], alts=[],
    ),

    # ════════════════════════════════════════════════════════════════════════
    # 7. avyayībhāva · yatha (anchor: yathāśakti) — 1 existing + 7 mined = 8
    # ════════════════════════════════════════════════════════════════════════
    dict(
        id="m3-yatha-001", key="yatha", role="train", origin="existing_trainer",
        surface="yathāśakti", lemma="yathāśakti", devan="यथाशक्ति", slp1="yaTASakti",
        parts=["yathā-", "śakti"], vigraha=["śaktim", "anatikramya"], opt_pron=None,
        rel_key="av_yatha",
        rel_q="Что задаёт yathā- в наречии yathāśakti?",
        rel_opts=[
            ("av_yatha", "Предел/меру действия: «не превышая сил, по силам» (anatikrama)."),
            ("gen_poss", "Принадлежность: «сила кого»."),
            ("bv_poss", "«Тот, у кого такая сила»."),
        ],
        distractors={"śaktiḥ": "В канонической виграхе с anatikramya объект стоит в аккузативе: śaktim.", "śaktyā": "Помните формулу yathā = anatikramya + acc."},
        trans_ru="по силам, насколько хватает сил",
        blank_ru="Он помог ___ (по мере сил).",
        source_pool="MW+PW", source_ref="GṛŚrS. / MBh. (MW; PW)",
        gita_verse=None, sangram_id=None, scharf_id=None,
        note_ru="Короткий учебный эталон yathā-avyayībhāva (отдельно от одобренной 9-членной пластины M2).",
        sutras=["Pāṇ. 2.1.6"], alts=[],
    ),
    dict(
        id="m3-yatha-002", key="yatha", role="train", origin="mined_mw_pw",
        surface="yathāvidhi", lemma="yathāvidhi", devan="यथाविधि", slp1="yaTAviDi",
        parts=["yathā-", "vidhi"], vigraha=["vidhim", "anatikramya"], opt_pron=None,
        rel_key="av_yatha",
        rel_q="Какой смысл выражает yathāvidhi («согласно предписанию»)?",
        rel_opts=[
            ("av_yatha", "Соответствие мере/правилу (avyayībhāva, неизменяемое наречие)."),
            ("dv_pair", "«Как и предписание»."),
            ("adj_same", "Имя существительное муж. р."),
        ],
        distractors={"vidhiḥ": "Деепричастие anatikramya требует аккузатива vidhim.", "vidhinā": "Каноническая виграха yathā = anatikramya строится с аккузативом."},
        trans_ru="по правилу, согласно ритуалу",
        blank_ru="Обряд совершили ___ (по всем правилам).",
        source_pool="MW+PW", source_ref="Kauś. / Mn. (MW; PW)",
        gita_verse=None, sangram_id=None, scharf_id=None,
        note_ru="Частотнейший ритуальный yathā-avyayībhāva в дхармашастре и эпосе.",
        sutras=["Pāṇ. 2.1.6"], alts=[],
    ),
    dict(
        id="m3-yatha-003", key="yatha", role="train", origin="mined_mw_pw",
        surface="yathākāmam", lemma="yathākāmam", devan="यथाकामम्", slp1="yaTAkAmam",
        parts=["yathā-", "kāmam"], vigraha=["kāmam", "anatikramya"], opt_pron=None,
        rel_key="av_yatha",
        rel_q="Как перевести неизменяемую форму yathākāmam?",
        rel_opts=[
            ("av_yatha", "«По желанию, как угодно» (не выходя за рамки желания)."),
            ("gen_poss", "«Желание чего»."),
            ("bv_poss", "«Тот, у кого есть желание»."),
        ],
        distractors={"kāmaḥ": "С anatikramya требуется аккузатив kāmam.", "kāmena": "Формула yathā-avyayībhāva использует аккузатив."},
        trans_ru="по желанию, как угодно",
        blank_ru="Он живёт ___ (как пожелает).",
        source_pool="MW+PW", source_ref="RV. / ŚBr. (MW; PW)",
        gita_verse=None, sangram_id=None, scharf_id=None,
        note_ru="Ведийский образец (RV., ŚBr.), оканчивается на -am (ind.).",
        sutras=["Pāṇ. 2.1.6"], alts=[],
    ),
    dict(
        id="m3-yatha-004", key="yatha", role="train", origin="mined_mw_pw",
        surface="yathābalam", lemma="yathābalam", devan="यथाबलम्", slp1="yaTAbalam",
        parts=["yathā-", "balam"], vigraha=["balam", "anatikramya"], opt_pron=None,
        rel_key="av_yatha",
        rel_q="Что ограничивает действие в yathābalam?",
        rel_opts=[
            ("av_yatha", "Собственная сила: «в меру сил, со всей мощью»."),
            ("ins_means", "Орудийный творительный."),
            ("dv_pair", "Два существительных."),
        ],
        distractors={"balaḥ": "Основа bala- среднего рода; с anatikramya — аккузатив balam.", "balāt": "Здесь не аблатив причины, а предел (acc. + anatikramya)."},
        trans_ru="в меру сил, насколько хватает мощи",
        blank_ru="Двигайтесь ___ (в меру сил).",
        source_pool="MW+PW", source_ref="AV. / MBh. (MW; PW)",
        gita_verse=None, sangram_id=None, scharf_id=None,
        note_ru="Синонимичная пара к yathāśakti, с окончанием -am (ind.).",
        sutras=["Pāṇ. 2.1.6"], alts=[],
    ),
    dict(
        id="m3-yatha-005", key="yatha", role="next_day_review", origin="mined_mw_pw",
        surface="yathānyāyam", lemma="yathānyāyam", devan="यथान्यायम्", slp1="yaTAnyAyam",
        parts=["yathā-", "nyāyam"], vigraha=["nyāyam", "anatikramya"], opt_pron=None,
        rel_key="av_yatha",
        rel_q="Какой класс образует неизменяемая форма yathānyāyam?",
        rel_opts=[
            ("av_yatha", "Avyayībhāva (yathā + nyāya): «по справедливости / как полагается»."),
            ("gen_poss", "Ṣaṣṭhī-tatpuruṣa."),
            ("dv_sam", "Samāhāra-dvandva."),
        ],
        distractors={"nyāyaḥ": "После anatikramya ставится винительный падеж nyāyam.", "nyāye": "Это не локативная конструкция."},
        trans_ru="по справедливости, как должно",
        blank_ru="Спор разрешён ___ (по справедливости).",
        source_pool="MW+PW", source_ref="GṛŚrS. / Mn. / MBh.",
        gita_verse=None, sangram_id=None, scharf_id=None,
        note_ru="Двойная словарная верификация (MW + PW) с ранними сутрами и эпосом.",
        sutras=["Pāṇ. 2.1.6"], alts=[],
    ),
    dict(
        id="m3-yatha-006", key="yatha", role="next_day_review", origin="mined_mw_pw",
        surface="yathābhāgam", lemma="yathābhāgam", devan="यथाभागम्", slp1="yaTABAgam",
        parts=["yathā-", "bhāgam"], vigraha=["bhāgam", "anatikramya"], opt_pron=None,
        rel_key="av_yatha",
        rel_q="Как связана yathā- с bhāga- («доля, часть») в yathābhāgam?",
        rel_opts=[
            ("av_yatha", "Распределение по долям: «каждому согласно его доле»."),
            ("bv_poss", "«Тот, у кого есть доля»."),
            ("dv_pair", "«Как и доля»."),
        ],
        distractors={"bhāgaḥ": "В формуле с anatikramya нужен аккузатив bhāgam.", "bhāgasya": "Первый член неизменяемое наречие yathā, а не существительное."},
        trans_ru="согласно доле, по частям",
        blank_ru="Дары разделили ___ (сообразно долям).",
        source_pool="MW+PW", source_ref="AV. / VS. (MW; PW)",
        gita_verse=None, sangram_id=None, scharf_id=None,
        note_ru="Древневедийская аттестация (AV., VS.); кстати, родственно выражению yathā bhāgam в BG 1.11.",
        sutras=["Pāṇ. 2.1.6"], alts=["В BG 1.11 встречается раздельная запись yathā bhāgam."],
    ),
    dict(
        id="m3-yatha-007", key="yatha", role="held_out_control", origin="mined_mw_pw",
        surface="yathāruci", lemma="yathāruci", devan="यथारुचि", slp1="yaTAruci",
        parts=["yathā-", "ruci"], vigraha=["rucim", "anatikramya"], opt_pron=None,
        rel_key="av_yatha",
        rel_q="Почему слово yathāruci оканчивается на -i без окончания -m?",
        rel_opts=[
            ("av_yatha", "Основы на -i в avyayībhāva остаются неизменяемыми (как yathāśakti)."),
            ("dv_pair", "Это множественное число."),
            ("loc_place", "Это форма локатива."),
        ],
        distractors={"ruciḥ": "В виграхе с anatikramya ставится аккузатив rucim.", "rucyā": "Помните формулу yathā = anatikramya + acc."},
        trans_ru="по вкусу, как нравится",
        blank_ru="Угощайтесь ___ (по своему вкусу).",
        source_pool="MW+PW", source_ref="BhP. / Sāh. / Kathās.",
        gita_verse=None, sangram_id=None, scharf_id=None,
        note_ru="Отложенный контроль; параллель по типу основы на -i к yathāśakti.",
        sutras=["Pāṇ. 2.1.6"], alts=[],
    ),
    dict(
        id="m3-yatha-008", key="yatha", role="held_out_control", origin="mined_mw_pw",
        surface="yathāvayas", lemma="yathāvayas", devan="यथावयस्", slp1="yaTAvayas",
        parts=["yathā-", "vayas"], vigraha=["vayaḥ", "anatikramya"], opt_pron=None,
        rel_key="av_yatha",
        rel_q="Что задаёт предел в наречии yathāvayas («по возрасту»)?",
        rel_opts=[
            ("av_yatha", "Возраст (s-основа ср. р., acc. sg. vayaḥ): «сообразно возрасту»."),
            ("gen_poss", "«Возраст кого»."),
            ("bv_poss", "«Тот, у кого есть возраст»."),
        ],
        distractors={"vayasi": "Это не локатив, а неизменяемый avyayībhāva с аккузативом vayaḥ.", "vayasā": "Каноническая виграха yathā использует аккузатив."},
        trans_ru="по возрасту, сообразно летам",
        blank_ru="Почти их ___ (сообразно возрасту).",
        source_pool="MW+PW", source_ref="MBh. / Hariv. / R. / BhP.",
        gita_verse=None, sangram_id=None, scharf_id=None,
        note_ru="Отложенный контроль; проверяет редкую согласную основу на -as (vayas → acc. vayaḥ).",
        sutras=["Pāṇ. 2.1.6"], alts=[],
    ),

    # ════════════════════════════════════════════════════════════════════════
    # 8. avyayībhāva · vipsa (anchor: pratigrāmam) — 0 existing + 8 mined = 8
    # ════════════════════════════════════════════════════════════════════════
    dict(
        id="m3-vipsa-001", key="vipsa", role="train", origin="mined_mw_pw",
        surface="pratigrāmam", lemma="pratigrāmam", devan="प्रतिग्रामम्", slp1="pratigrAmam",
        parts=["prati-", "grāmam"], vigraha=["grāme", "grāme", "iti"], opt_pron=None,
        rel_key="av_vipsa",
        rel_q="Как выражена распределительность (vīpsā) в слове pratigrāmam?",
        rel_opts=[
            ("av_vipsa", "Приставка prati- заменяет повтор: «в каждой деревне» (grāme grāme)."),
            ("acc_goal", "Однократное движение в деревню."),
            ("gen_poss", "«Деревня против»."),
        ],
        distractors={"grāmam": "В канонической виграхе vīpsā существительное удваивается: grāme grāme iti.", "grāmāḥ": "Удвоение передаёт «каждый по отдельности»."},
        trans_ru="в каждой деревне, по деревням",
        blank_ru="Весть разнеслась ___ (по каждой деревне).",
        source_pool="MW+PW", source_ref="Rājat. (MW; PW)",
        gita_verse=None, sangram_id=None, scharf_id=None,
        note_ru="Опорное слово таксономии (пластина pratigramam-m2b1 одобрена в M2.1).",
        sutras=["Pāṇ. 2.1.6"], alts=[],
    ),
    dict(
        id="m3-vipsa-002", key="vipsa", role="train", origin="mined_mw_pw",
        surface="pratidinam", lemma="pratidinam", devan="प्रतिदिनम्", slp1="pratidinam",
        parts=["prati-", "dinam"], vigraha=["dine", "dine", "iti"], opt_pron=None,
        rel_key="av_vipsa",
        rel_q="Какой смысл вносит prati- в pratidinam?",
        rel_opts=[
            ("av_vipsa", "Повторяемость каждого дня (vīpsā): «каждый день, ежедневно»."),
            ("gen_poss", "«День напротив»."),
            ("dv_pair", "«Против и день»."),
        ],
        distractors={"dinam": "Для виграхи vīpsā нужен повтор локатива: dine dine iti.", "dināt": "Здесь распределительность, а не исходная точка."},
        trans_ru="каждый день, ежедневно",
        blank_ru="Ученик читает ___ (каждый день).",
        source_pool="MW+PW", source_ref="Kāv. / Var. / Pañcat.",
        gita_verse=None, sangram_id=None, scharf_id=None,
        note_ru="Самый употребительный временной vīpsā-avyayībhāva в классическом санскрите.",
        sutras=["Pāṇ. 2.1.6"], alts=[],
    ),
    dict(
        id="m3-vipsa-003", key="vipsa", role="train", origin="mined_mw_pw",
        surface="pratigṛham", lemma="pratigṛham", devan="प्रतिगृहम्", slp1="pratigfham",
        parts=["prati-", "gṛham"], vigraha=["gṛhe", "gṛhe", "iti"], opt_pron=None,
        rel_key="av_vipsa",
        rel_q="Какая виграха соответствует распределительному наречию pratigṛham?",
        rel_opts=[
            ("av_vipsa", "Удвоение локатива: «в каждом доме» (gṛhe gṛhe iti)."),
            ("adj_same", "Имя существительное «пристройка»."),
            ("acc_goal", "«В один дом»."),
        ],
        distractors={"gṛham": "Vīpsā раскрывается удвоенным локативом gṛhe gṛhe iti.", "gṛhāt": "Здесь охват каждого дома, не выход из него."},
        trans_ru="в каждом доме",
        blank_ru="Зажгли огни ___ (в каждом доме).",
        source_pool="MW+PW", source_ref="KātyŚr. (MW; PW)",
        gita_verse=None, sangram_id=None, scharf_id=None,
        note_ru="Зафиксирован в Kātyāyana-Śrautasūtra (MW L131474, PW L70958).",
        sutras=["Pāṇ. 2.1.6"], alts=[],
    ),
    dict(
        id="m3-vipsa-004", key="vipsa", role="train", origin="mined_mw_pw",
        surface="pratikṣaṇam", lemma="pratikṣaṇam", devan="प्रतिक्षणम्", slp1="pratikzaRam",
        parts=["prati-", "kṣaṇam"], vigraha=["kṣaṇe", "kṣaṇe", "iti"], opt_pron=None,
        rel_key="av_vipsa",
        rel_q="Что показывает prati- перед kṣaṇa- («мгновение»)?",
        rel_opts=[
            ("av_vipsa", "Непрерывное повторение: «каждое мгновение»."),
            ("dv_pair", "Два понятия через ca."),
            ("bv_poss", "«Тот, у кого есть мгновение»."),
        ],
        distractors={"kṣaṇam": "В виграхе vīpsā используется удвоение: kṣaṇe kṣaṇe iti.", "kṣaṇasya": "avyayībhāva не является генитивным определением."},
        trans_ru="каждое мгновение, поминутно",
        blank_ru="Мир меняется ___ (каждое мгновение).",
        source_pool="MW+PW", source_ref="Kālid. / Rājat.",
        gita_verse=None, sangram_id=None, scharf_id=None,
        note_ru="Подтверждён у Калидасы и в Раджатарангини (MW L131456, PW L70934).",
        sutras=["Pāṇ. 2.1.6"], alts=[],
    ),
    dict(
        id="m3-vipsa-005", key="vipsa", role="next_day_review", origin="mined_mw_pw",
        surface="pratidiśam", lemma="pratidiśam", devan="प्रतिदिशम्", slp1="pratidiSam",
        parts=["prati-", "diśam"], vigraha=["diśi", "diśi", "iti"], opt_pron=None,
        rel_key="av_vipsa",
        rel_q="Какую падежную форму нужно удвоить для diś- (ж. р. согл. скл.) в виграхе pratidiśam?",
        rel_opts=[
            ("av_vipsa", "Локатив diśi: diśi diśi iti («в каждой стороне света»)."),
            ("adj_same", "Именительный dik."),
            ("gen_poss", "Генитив diśaḥ."),
        ],
        distractors={"diśam": "Нужен удвоенный локатив основы diś- → diśi diśi iti.", "diśe": "Основы на согласный образуют локатив на -i (diśi), не на -e."},
        trans_ru="в каждой стороне света, повсюду",
        blank_ru="Слава разошлась ___ (по всем сторонам света).",
        source_pool="MW+PW", source_ref="GṛŚrS. / Megh.",
        gita_verse=None, sangram_id=None, scharf_id=None,
        note_ru="Закрепляет согласное склонение diś → loc. diśi в виграхе vīpsā.",
        sutras=["Pāṇ. 2.1.6"], alts=[],
    ),
    dict(
        id="m3-vipsa-006", key="vipsa", role="next_day_review", origin="mined_mw_pw",
        surface="pratipadam", lemma="pratipadam", devan="प्रतिपदम्", slp1="pratipadam",
        parts=["prati-", "padam"], vigraha=["pade", "pade", "iti"], opt_pron=None,
        rel_key="av_vipsa",
        rel_q="Какой смысл выражает неизменяемое pratipadam?",
        rel_opts=[
            ("av_vipsa", "Распределительность: «на каждом шагу / при каждом слове»."),
            ("gen_poss", "«Шаг против»."),
            ("bv_poss", "«Тот, у кого есть шаг»."),
        ],
        distractors={"padam": "Раскройте vīpsā удвоением локатива: pade pade iti.", "padasya": "prati- здесь не управляет генитивом."},
        trans_ru="на каждом шагу, повсюду",
        blank_ru="Препятствия ждут ___ (на каждом шагу).",
        source_pool="MW+PW", source_ref="Kāv. (MW; PW)",
        gita_verse=None, sangram_id=None, scharf_id=None,
        note_ru="Подтверждён в обоих словарях (MW L131587, PW L71166.1).",
        sutras=["Pāṇ. 2.1.6"], alts=[],
    ),
    dict(
        id="m3-vipsa-007", key="vipsa", role="held_out_control", origin="mined_mw_pw",
        surface="prativanam", lemma="prativanam", devan="प्रतिवनम्", slp1="prativanam",
        parts=["prati-", "vanam"], vigraha=["vane", "vane", "iti"], opt_pron=None,
        rel_key="av_vipsa",
        rel_q="Как раскрывается vīpsā в неизменяемом слове prativanam?",
        rel_opts=[
            ("av_vipsa", "Удвоение локатива: «в каждом лесу» (vane vane iti)."),
            ("acc_goal", "Однократное движение в лес."),
            ("dv_pair", "Два слова через ca."),
        ],
        distractors={"vanam": "Недостаточно одиночного аккузатива — нужен удвоенный локатив.", "vanāt": "Здесь распределительность, а не исходное место."},
        trans_ru="в каждом лесу, по лесам",
        blank_ru="Эхо звучит ___ (в каждом лесу).",
        source_pool="MW+PW", source_ref="Bhartṛ. (MW; PW)",
        gita_verse=None, sangram_id=None, scharf_id=None,
        note_ru="Отложенный контроль; подтверждён у Бхартрихари (MW L131801, PW L71436).",
        sutras=["Pāṇ. 2.1.6"], alts=[],
    ),
    dict(
        id="m3-vipsa-008", key="vipsa", role="held_out_control", origin="mined_mw_pw",
        surface="pratirātram", lemma="pratirātram", devan="प्रतिरात्रम्", slp1="pratirAtram",
        parts=["prati-", "rātram"], vigraha=["rātrau", "rātrau", "iti"], opt_pron=None,
        rel_key="av_vipsa",
        rel_q="Какой локатив от rātri- (ж. р. на -i) нужно удвоить для pratirātram?",
        rel_opts=[
            ("av_vipsa", "rātrau rātrau iti («каждую ночь, еженощно»)."),
            ("adj_same", "rātriḥ rātriḥ."),
            ("gen_poss", "rātreḥ rātreḥ."),
        ],
        distractors={"rātre": "Основы женского рода на -i образуют локатив на -au (rātrau).", "rātram": "Суффикс -a в конце самасы — маркер avyayībhāva (Pāṇ. 5.4.87), но в виграхе — rātrau."},
        trans_ru="каждую ночь, еженощно",
        blank_ru="Стражи бодрствуют ___ (каждую ночь).",
        source_pool="MW+PW", source_ref="Hit. (MW; PW)",
        gita_verse=None, sangram_id=None, scharf_id=None,
        note_ru="Отложенный контроль; учит samāsānta -a (Pāṇ. 5.4.87) и локативу rātrau.",
        sutras=["Pāṇ. 2.1.6", "Pāṇ. 5.4.87"], alts=[],
    ),
]

ADVANCED_CANDIDATES: list[dict] = [
    {
        "id": "m3-adv-dvitiya-001",
        "taxonomy_key": "dvitiya",
        "compound_class": "tatpurusa",
        "surface_form": "gṛhajātaḥ",
        "lemma_iast": "gṛhajāta",
        "devanagari": "गृहजातः",
        "slp1_key": "gfhajAta",
        "reason_deferred": "Disputed acc. vs. loc. in trainer_data.js (Zaliznyak §193 lists dvitīyā, while gṛhe jātaḥ reads as saptamī). Reserved for M3.3 advanced mode.",
        "source_ref": "Yājñ. 2.181/182 (MW L66552; PW L36222); Zaliznyak §193",
    },
]


def _index_csl(path: Path, targets: set[str]) -> dict[str, tuple[str, str]]:
    found: dict[str, tuple[str, str]] = {}
    lines = path.read_text(encoding="utf-8").splitlines()
    for i, line in enumerate(lines):
        if not line.startswith("<L>"):
            continue
        m_k = re.search(r"<k1>([^<]+)", line)
        if not m_k or m_k.group(1) not in targets:
            continue
        k1 = m_k.group(1)
        if k1 in found:
            continue
        m_l = re.search(r"<L>([^<]+)", line)
        lid = m_l.group(1) if m_l else ""
        body = []
        j = i + 1
        while j < len(lines) and not lines[j].startswith("<LEND>"):
            body.append(lines[j])
            j += 1
        found[k1] = (lid, _clean_csl_snippet(" ".join(body)))
    return found


def _load_gita_by_verse(path: Path) -> dict[tuple[str, str], dict]:
    by_vf: dict[tuple[str, str], dict] = {}
    with path.open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            verse = (r.get("verse") or "").strip()
            lem = _norm_iast(r.get("lemma") or "")
            frm = _norm_iast(r.get("form") or "")
            if verse:
                if lem:
                    by_vf.setdefault((verse, lem), r)
                if frm:
                    by_vf.setdefault((verse, frm), r)
    return by_vf


def _load_sangram(tp_dir: Path) -> tuple[dict[str, dict], dict[str, list[dict]]]:
    with (tp_dir / "validation_sample.tsv").open(encoding="utf-8", newline="") as f:
        vs = {r["cpd_token_id"]: r for r in csv.DictReader(f, delimiter="\t")}
    ann: dict[str, list[dict]] = defaultdict(list)
    with (tp_dir / "annotations_full.tsv").open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            ann[r["cpd_token_id"]].append(r)
    return vs, ann


def _load_scharf(path: Path) -> dict[str, dict]:
    with path.open(encoding="utf-8", newline="") as f:
        return {r["id"]: r for r in csv.DictReader(f, delimiter="\t")}


def _build_token_bank(vigraha: list[str], distractors: dict[str, str]) -> list[str]:
    seen: list[str] = []
    for tok in [*vigraha, *distractors.keys()]:
        if tok not in seen:
            seen.append(tok)
    return sorted(seen)


def _extract_trainer_compounds(trainer_js: str) -> tuple[set[str], str]:
    raw_compounds = re.findall(r"compound:'([^']+)'", trainer_js)
    normed = {_norm_iast(c) for c in raw_compounds}
    return normed, trainer_js


def _mine_all() -> dict:
    gita_path = _resolve_sibling("kosha", "data", "gita", "gita_morphology_gold.tsv")
    tp_dir = _resolve_sibling("SanskritGrammar", "sangram", "articles", "tatpurusha", "data")
    mw_path = _resolve_sibling("csl-orig", "v02", "mw", "mw.txt")
    pw_path = _resolve_sibling("csl-orig", "v02", "pw", "pw.txt")

    for req in (gita_path, tp_dir / "annotations_full.tsv", mw_path, pw_path, SCHARF_GOLD_PATH):
        if not req.exists():
            raise FileNotFoundError(f"Required live source missing for --mine: {req}")

    slp1_targets = {item["slp1"] for item in CURATED_PRIMARY} | {a["slp1_key"] for a in ADVANCED_CANDIDATES}
    mw_idx = _index_csl(mw_path, slp1_targets)
    pw_idx = _index_csl(pw_path, slp1_targets)
    gita_idx = _load_gita_by_verse(gita_path)
    sangram_vs, sangram_ann = _load_sangram(tp_dir)
    scharf_idx = _load_scharf(SCHARF_GOLD_PATH)

    tasks: list[dict] = []
    source_stats: Counter[str] = Counter()
    errors: list[str] = []

    for it in CURATED_PRIMARY:
        slp1 = it["slp1"]
        mw_hit = mw_idx.get(slp1)
        pw_hit = pw_idx.get(slp1)
        mw_l = mw_hit[0] if mw_hit else None
        pw_l = pw_hit[0] if pw_hit else None
        mw_snip = mw_hit[1] if mw_hit else None
        pw_snip = pw_hit[1] if pw_hit else None

        evidence_parts: list[str] = []
        quote_scope: str | None = None
        citation_url: str | None = (
            MW_URL_TMPL.format(key=slp1) if mw_l else (PW_URL_TMPL.format(key=slp1) if pw_l else None)
        )

        # Verify corpus anchors live
        if it["gita_verse"]:
            v = it["gita_verse"]
            norm_l = _norm_iast(it["lemma"])
            norm_s = _norm_iast(it["surface"])
            gh = gita_idx.get((v, norm_l)) or gita_idx.get((v, norm_s))
            if not gh:
                # Special case: BG 1.46 has plural śastrapāṇayaḥ for lemma śastrapāṇi
                gh = next(
                    (row for (rv, rl), row in gita_idx.items() if rv == v and rl.startswith(norm_l[:-1])),
                    None,
                )
            if not gh:
                errors.append(f"{it['id']}: Gita BG {v} miss for {it['lemma']} / {it['surface']}")
            else:
                evidence_parts.append(f"Gita BG {v} form={gh['form']} lemma={gh['lemma']} cpd={gh['compound']}")
                quote_scope = quote_scope or f"Bhagavadgītā {v}"

        if it["sangram_id"]:
            cid = it["sangram_id"]
            vs_row = sangram_vs.get(cid)
            ann_rows = sangram_ann.get(cid, [])
            if not vs_row or not ann_rows:
                errors.append(f"{it['id']}: Sangram P4 cpd_token_id={cid} missing")
            else:
                agrees = len({r["coarse"] for r in ann_rows}) == 1
                if not agrees:
                    errors.append(f"{it['id']}: Sangram P4 cpd_token_id={cid} pass A/B disagree on coarse!")
                evidence_parts.append(
                    f"Sangram P4 #{cid} ({vs_row['locus']}): {ann_rows[0]['coarse']}/{ann_rows[0]['fine']} | vigraha={ann_rows[0]['vigraha']}"
                )
                quote_scope = vs_row["sentence_text"][:220] if vs_row.get("sentence_text") else vs_row["locus"]

        if it["scharf_id"]:
            sid = it["scharf_id"]
            sr = scharf_idx.get(sid)
            if not sr:
                errors.append(f"{it['id']}: Scharf id={sid} missing")
            else:
                evidence_parts.append(f"Scharf {sid}: {sr['type_fine']} | {sr['provenance']}")
                quote_scope = quote_scope or sr["provenance"]

        if it.get("example_pack_id"):
            ep_path = REPO_ROOT / "teaching-pack" / "example_pack_manifest.json"
            ep_ids = {e["id"] for e in json.loads(ep_path.read_text(encoding="utf-8"))["examples"]}
            if it["example_pack_id"] not in ep_ids:
                errors.append(f"{it['id']}: example_pack_id={it['example_pack_id']} missing")
            else:
                evidence_parts.append(f"ExamplePack approved plate #{it['example_pack_id']} (constituent MW/PW pāṇipāda)")
                quote_scope = quote_scope or f"example_pack_manifest.json#{it['example_pack_id']}"

        if mw_l:
            evidence_parts.append(f"MW L{mw_l}: {mw_snip}")
        if pw_l:
            evidence_parts.append(f"PW L{pw_l}: {pw_snip}")

        if not evidence_parts:
            errors.append(f"{it['id']}: zero live attestations found!")

        vig_list = it["vigraha"]
        vig_canon = " ".join(vig_list)
        cls = SUBTYPE_CLASS[it["key"]]
        source_stats[it["origin"]] += 1

        task = {
            "id": it["id"],
            "mode": "primary",
            "split_role": it["role"],
            "taxonomy_key": it["key"],
            "compound_class": cls,
            "origin_status": it["origin"],
            "surface_form": it["surface"],
            "lemma_iast": it["lemma"],
            "devanagari": it["devan"],
            "slp1_key": slp1,
            "citation": {
                "status": "attested_source_verified",
                "source_pool": it["source_pool"],
                "edition": it["source_pool"],
                "locus": it["source_ref"],
                "url": citation_url,
                "mw_l": mw_l,
                "pw_l": pw_l,
                "mw_url": MW_URL_TMPL.format(key=slp1) if mw_l else None,
                "pw_url": PW_URL_TMPL.format(key=slp1) if pw_l else None,
                "sangram_cpd_token_id": it["sangram_id"],
                "gita_verse": it["gita_verse"],
                "scharf_id": it["scharf_id"],
                "example_pack_id": it.get("example_pack_id"),
                "quote_scope": quote_scope,
                "ru_translation_with_blank": it["blank_ru"],
            },
            "steps": {
                "1_split": {
                    "prompt_ru": f"Выделите компоненты самасы {it['surface']}.",
                    "expected": it["parts"],
                    "guiding_question_ru": "Где проходит граница между основами композита?",
                },
                "2_relation": {
                    "prompt_ru": "Объясните связь между компонентами.",
                    "expected_key": it["rel_key"],
                    "options": [{"key": k, "label_ru": lbl} for k, lbl in it["rel_opts"]],
                    "guiding_question_ru": it["rel_q"],
                },
                "3_vigraha": {
                    "prompt_ru": "Соберите виграху из предложенных словоформ.",
                    "token_bank": _build_token_bank(vig_list, it["distractors"]),
                    "accepted_sequences": [vig_list],
                    "vigraha_canonical": vig_canon,
                    "vigraha_optional_pronoun": it["opt_pron"],
                    "distractor_feedback": it["distractors"],
                },
                "4_classify": {
                    "prompt_ru": "Определите класс и подтип самасы.",
                    "expected_class": cls,
                    "expected_subtype": it["key"],
                    "guiding_question_ru": "Какую конструкцию показала собранная виграха?",
                },
            },
            "full_analysis": {
                "brackets": [
                    {"index": idx + 1, "surface": p, "gloss_ru": ""}
                    for idx, p in enumerate(it["parts"])
                ],
                "vigraha_canonical": vig_canon,
                "vigraha_optional_pronoun": it["opt_pron"],
                "translation_ru": it["trans_ru"],
            },
            "scientific_commentary": {
                "text_evidence": " | ".join(evidence_parts),
                "pedagogical_note_ru": it["note_ru"],
                "panini_sutras": it["sutras"],
                "alternatives": it["alts"],
            },
            "review": {
                "status": "mined_awaiting_review",
                "reviewer": None,
                "reviewed_at": None,
            },
        }
        tasks.append(task)

    if errors:
        raise RuntimeError("Live mining verification failed:\n  - " + "\n  - ".join(errors))

    adv_out = []
    for a in ADVANCED_CANDIDATES:
        mw_hit = mw_idx.get(a["slp1_key"])
        pw_hit = pw_idx.get(a["slp1_key"])
        adv_out.append({
            **a,
            "mw_l": mw_hit[0] if mw_hit else None,
            "pw_l": pw_hit[0] if pw_hit else None,
        })

    per_subtype = {}
    for k in CORE8_ORDER:
        sub_tasks = [t for t in tasks if t["taxonomy_key"] == k]
        roles = Counter(t["split_role"] for t in sub_tasks)
        per_subtype[k] = {
            "total": len(sub_tasks),
            "target": 8,
            "deficit": 8 - len(sub_tasks),
            "train": roles["train"],
            "next_day_review": roles["next_day_review"],
            "held_out_control": roles["held_out_control"],
        }

    bank = {
        "schema_version": "0.1.0",
        "bank_id": "m3-core8-primary-v1",
        "created": "2026-12-25",
        "bahuvrihi_vigraha_norm": "short_yasya_canonical (Ruling #4, 25-12-2026; optional (saḥ)/(sā)/(te) in UI)",
        "sources": [
            "drumam/src/trainer_data.js (existing clean primary items)",
            "kosha/data/gita/gita_morphology_gold.tsv",
            "SanskritGrammar/sangram/articles/tatpurusha/data/{annotations_full,validation_sample}.tsv",
            "samasacakra/top1000/data/scharf_gold.tsv",
            "csl-orig/v02/mw/mw.txt (MWScan/2020)",
            "csl-orig/v02/pw/pw.txt (PWScan/2020)",
        ],
        "summary": {
            "primary_total": len(tasks),
            "existing_clean_primary": sum(1 for t in tasks if t["origin_status"] == "existing_trainer"),
            "mined_fresh_primary": sum(1 for t in tasks if t["origin_status"] != "existing_trainer"),
            "advanced_deferred": len(adv_out),
            "remaining_deficit": sum(v["deficit"] for v in per_subtype.values()),
            "by_origin": dict(sorted(source_stats.items())),
            "by_subtype": per_subtype,
        },
        "tasks": tasks,
        "advanced_candidates": adv_out,
    }
    return bank


def _write_outputs(bank: dict) -> None:
    BANK_JSON_PATH.write_text(
        json.dumps(bank, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    CANDIDATES_TSV_PATH.parent.mkdir(parents=True, exist_ok=True)
    with CANDIDATES_TSV_PATH.open("w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=TSV_COLUMNS, delimiter="\t", lineterminator="\n")
        w.writeheader()
        for t in bank["tasks"]:
            c = t["citation"]
            s3 = t["steps"]["3_vigraha"]
            w.writerow({
                "id": t["id"],
                "taxonomy_key": t["taxonomy_key"],
                "compound_class": t["compound_class"],
                "mode": t["mode"],
                "split_role": t["split_role"],
                "origin_status": t["origin_status"],
                "surface_form": t["surface_form"],
                "lemma_iast": t["lemma_iast"],
                "devanagari": t["devanagari"],
                "slp1_key": t["slp1_key"],
                "parts": " + ".join(t["steps"]["1_split"]["expected"]),
                "vigraha_canonical": s3["vigraha_canonical"],
                "vigraha_optional_pronoun": s3["vigraha_optional_pronoun"] or "",
                "translation_ru": t["full_analysis"]["translation_ru"],
                "source_pool": c["source_pool"],
                "source_ref": c["locus"],
                "mw_l": c["mw_l"] or "",
                "pw_l": c["pw_l"] or "",
                "url": c["url"] or "",
                "citation_note": t["scientific_commentary"]["pedagogical_note_ru"],
                "review_status": t["review"]["status"],
            })


def validate_bank() -> list[str]:
    errors: list[str] = []
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    bank = json.loads(BANK_JSON_PATH.read_text(encoding="utf-8"))
    trainer_js = TRAINER_DATA_PATH.read_text(encoding="utf-8")
    trainer_compounds, _ = _extract_trainer_compounds(trainer_js)

    tasks = bank.get("tasks", [])
    if len(tasks) != 64:
        errors.append(f"Expected 64 primary tasks, got {len(tasks)}")

    req_fields = schema["required_fields"]
    valid_modes = set(schema["enums"]["mode"])
    valid_roles = set(schema["enums"]["split_role"])
    valid_keys = set(schema["enums"]["taxonomy_key"])

    seen_ids: set[str] = set()
    seen_lemmas: set[str] = set()
    seen_surfaces: set[str] = set()
    per_sub_roles: dict[str, Counter[str]] = defaultdict(Counter)
    held_out: list[dict] = []
    non_held_out_text: list[tuple[str, str]] = []

    bv_rel_re = re.compile(r"\b(yasya|yasyāḥ|yeṣām|yayoḥ|yāsām|yasmin)\b")
    bv_trailing_pron_re = re.compile(r"\b(saḥ|sā|te|tau|tāḥ|tat)$")

    for t in tasks:
        tid = t.get("id", "<missing>")
        missing = [f for f in req_fields if f not in t]
        if missing:
            errors.append(f"{tid}: missing required fields {missing}")
            continue

        if tid in seen_ids:
            errors.append(f"Duplicate task id: {tid}")
        seen_ids.add(tid)

        nl = _norm_iast(t["lemma_iast"])
        ns = _norm_iast(t["surface_form"])
        if nl in seen_lemmas:
            errors.append(f"{tid}: duplicate lemma_iast '{t['lemma_iast']}'")
        seen_lemmas.add(nl)
        if ns in seen_surfaces:
            errors.append(f"{tid}: duplicate surface_form '{t['surface_form']}'")
        seen_surfaces.add(ns)

        if t["mode"] != "primary" or t["mode"] not in valid_modes:
            errors.append(f"{tid}: invalid mode {t['mode']!r}")
        if t["split_role"] not in valid_roles:
            errors.append(f"{tid}: invalid split_role {t['split_role']!r}")
        if t["taxonomy_key"] not in valid_keys:
            errors.append(f"{tid}: invalid taxonomy_key {t['taxonomy_key']!r}")
        if t["compound_class"] != SUBTYPE_CLASS.get(t["taxonomy_key"]):
            errors.append(f"{tid}: class {t['compound_class']} does not match {t['taxonomy_key']}")

        per_sub_roles[t["taxonomy_key"]][t["split_role"]] += 1

        # 4-step integrity
        steps = t["steps"]
        for sk in ("1_split", "2_relation", "3_vigraha", "4_classify"):
            if sk not in steps:
                errors.append(f"{tid}: missing step {sk}")
        s2 = steps["2_relation"]
        if s2["expected_key"] not in {o["key"] for o in s2["options"]}:
            errors.append(f"{tid}: step 2 expected_key not in options")
        s3 = steps["3_vigraha"]
        accepted_flat = {tok for seq in s3["accepted_sequences"] for tok in seq}
        bank_set = set(s3["token_bank"])
        if not accepted_flat.issubset(bank_set):
            errors.append(f"{tid}: accepted vigraha tokens missing from token_bank")
        s4 = steps["4_classify"]
        if s4["expected_class"] != t["compound_class"] or s4["expected_subtype"] != t["taxonomy_key"]:
            errors.append(f"{tid}: step 4 expected class/subtype mismatch")

        # Canonical short yasya norm (Ruling #4)
        if t["compound_class"] == "bahuvrihi":
            vc = s3["vigraha_canonical"].strip()
            if not bv_rel_re.search(vc):
                errors.append(f"{tid}: bahuvrihi canonical vigraha missing relative pronoun (yasya/yasyāḥ/yeṣām): {vc!r}")
            if bv_trailing_pron_re.search(vc):
                errors.append(f"{tid}: bahuvrihi canonical vigraha violates Ruling #4 short-yasya norm (trailing pronoun): {vc!r}")

        # Track citation attestation
        c = t["citation"]
        if not c.get("locus") or (
            not c.get("mw_l")
            and not c.get("pw_l")
            and not c.get("sangram_cpd_token_id")
            and not c.get("gita_verse")
            and not c.get("scharf_id")
            and not c.get("example_pack_id")
        ):
            errors.append(f"{tid}: missing verifiable citation locus/ID")

        if t["split_role"] == "held_out_control":
            held_out.append(t)
        else:
            non_held_out_text.append((
                tid,
                json.dumps(
                    {
                        "steps": steps,
                        "note": t["scientific_commentary"]["pedagogical_note_ru"],
                        "alts": t["scientific_commentary"]["alternatives"],
                    },
                    ensure_ascii=False,
                ).lower(),
            ))

    # Exact 4 / 2 / 2 distribution per subtype
    for k in CORE8_ORDER:
        rc = per_sub_roles[k]
        if rc["train"] != 4 or rc["next_day_review"] != 2 or rc["held_out_control"] != 2:
            errors.append(
                f"Subtype {k} split mismatch: train={rc['train']} review={rc['next_day_review']} held_out={rc['held_out_control']} (expected 4/2/2)"
            )

    # Zero held_out_control leakage into trainer_data.js or non-held-out tasks
    trainer_lower = trainer_js.lower()
    for ht in held_out:
        surf_l = ht["surface_form"].lower()
        lem_l = ht["lemma_iast"].lower()
        if _norm_iast(surf_l) in trainer_compounds or _norm_iast(lem_l) in trainer_compounds:
            errors.append(f"LEAKAGE: held_out_control {ht['id']} ({ht['surface_form']}) already in trainer_data.js compounds!")
        if surf_l in trainer_lower or lem_l in trainer_lower:
            errors.append(f"LEAKAGE: held_out_control {ht['id']} ({ht['surface_form']}) appears in trainer_data.js text/hints!")
        for tid, blob in non_held_out_text:
            if surf_l in blob or lem_l in blob:
                errors.append(f"LEAKAGE: held_out_control {ht['id']} ({ht['surface_form']}) appears inside {tid}!")

    # Advanced candidate separation check
    for adv in bank.get("advanced_candidates", []):
        if _norm_iast(adv["lemma_iast"]) in seen_lemmas:
            errors.append(f"ADVANCED OVERLAP: {adv['lemma_iast']} also appears in primary tasks!")

    # TSV <-> JSON parity
    with CANDIDATES_TSV_PATH.open(encoding="utf-8", newline="") as f:
        tsv_rows = list(csv.DictReader(f, delimiter="\t"))
    if len(tsv_rows) != len(tasks):
        errors.append(f"TSV row count {len(tsv_rows)} != JSON tasks {len(tasks)}")
    else:
        for row, t in zip(tsv_rows, tasks):
            if row["id"] != t["id"] or row["surface_form"] != t["surface_form"] or row["split_role"] != t["split_role"] or row["vigraha_canonical"] != t["steps"]["3_vigraha"]["vigraha_canonical"]:
                errors.append(f"TSV<->JSON parity mismatch at {t['id']}")

    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Mine and validate M3.1 Core-8 Drumam task bank.")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--mine", action="store_true", help="Re-mine from live estate gold repos + CSL MW/PW and write JSON/TSV.")
    mode.add_argument("--check", action="store_true", help="Offline validate committed JSON/TSV (default).")
    args = parser.parse_args(argv)

    if args.mine:
        bank = _mine_all()
        _write_outputs(bank)
        print(f"Wrote {BANK_JSON_PATH.relative_to(REPO_ROOT)} ({bank['summary']['primary_total']} primary, {bank['summary']['advanced_deferred']} advanced)")
        print(f"Wrote {CANDIDATES_TSV_PATH.relative_to(REPO_ROOT)}")

    errs = validate_bank()
    if errs:
        print(f"FAIL ({len(errs)} error(s)):", file=sys.stderr)
        for e in errs:
            print(f"  - {e}", file=sys.stderr)
        return 1

    bank = json.loads(BANK_JSON_PATH.read_text(encoding="utf-8"))
    s = bank["summary"]
    print(
        f"OK: {s['primary_total']}/64 primary Core-8 tasks verified "
        f"(existing_clean={s['existing_clean_primary']}, mined_fresh={s['mined_fresh_primary']}, "
        f"advanced_deferred={s['advanced_deferred']}, remaining_deficit={s['remaining_deficit']}, "
        f"held_out_leakage=0, ruling4_yasya_norm=16/16)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
