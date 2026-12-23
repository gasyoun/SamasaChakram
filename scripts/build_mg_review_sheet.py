#!/usr/bin/env python3
"""Unit A6: build the consolidated MG interactive review sheet.

One self-contained HTML page carrying every open @DECIDE call on
SamasaChakram as of 21-12-2026: D-6 policy (F), dvigu forks D-2–D-4 (G–I),
trainer sync (J), the 3 CANONICAL_DB_EDITORIAL drafts (C), and the 18 withheld
pack entries (D). Emits via csl-pyutil.render_review_sheet (the house emitter).

Status: historical ballot generator — all 26 @DECIDE rulings were applied in
PR #211 (commit a6e99c3, 21-12-2026). The generated HTML is not committed.
"""

import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from csl_pyutil import render_review_sheet

OUT = Path(__file__).resolve().parent.parent / "reports" / "MG_CONSOLIDATED_REVIEW_SHEET_2026-12-21.html"

items = []

# --- @DECIDE-F: D-6 policy confirmation --------------------------------------
items.append({
    "id": "decide-f-d6-policy",
    "filt": "policy",
    "title": "@DECIDE-F — D-6 semantic hint policy (confirm strict)",
    "badges": ["W1.2", "policy"],
    "question": (
        "Подтвердить <b>D-6 strict</b>: 100% на CANONICAL_DB + 0 harmful на всех "
        "3 060 состояниях; иначе только формальные дизконфирмеры, «неоднозначно» "
        "или молчание. Отложить affirmative semantic hints на 4 узлах "
        "(ask_bv_role, ask_same_case, ask_dvandva_or_ubhaya, check_avyayi) до "
        "появления gender/POS/adverbial источников."
    ),
    "panels": [
        ("Live numbers (origin/main)", (
            "204 CANONICAL_DB entries · 1,354 steps · 940 hinted (69.4%) · "
            "850 agree · 78 ambiguous · 12 benign other · <b>0 harmful</b>."
        )),
        ("Per-node", (
            "ask_bv_role 41/174 (23.6%) · ask_same_case 45/145 (31.0%) · "
            "ask_dvandva_or_ubhaya 0/16 (0.0%) · check_avyayi 0/14 (0.0% — "
            "shortest-path BFS artifact; 13 prādi entries with true answer No on reachable paths)."
        )),
        ("Written policy", (
            "<a href='DRUMAM_SEMANTIC_HINT_POLICY_17-12-2026.html'>"
            "docs/DRUMAM_SEMANTIC_HINT_POLICY_17-12-2026.md</a> — landed."
        )),
    ],
})

# --- @DECIDE-G: D-2 / Q-B wording --------------------------------------------
items.append({
    "id": "decide-g-d2-wording",
    "filt": "dvigu",
    "title": "@DECIDE-G — D-2 / Q-B: формулировка dvigu-вопроса (ask_tp_numeral)",
    "badges": ["W1.3", "dvigu"],
    "question": (
        "ask_tp_numeral спрашивает «совокупность или цену (dvigu)», но "
        "r_km_dvigu.def упоминает «совокупность (samāhāra) <i>или значение "
        "таддхиты</i>». Какую формулировку принять?"
    ),
    "panels": [
        ("Вариант 1", "Оставить текущую «совокупность или цену» (без таддхиты)."),
        ("Вариант 2", "Добавить «или значение таддхиты» (выравнивание с r_km_dvigu.def)."),
        ("Вариант 3", "Подождать решения D-4 (@DECIDE-I) — тогда сформулировать оба вопроса согласованно."),
    ],
})

# --- @DECIDE-H: D-3 / Q-C uttarapade ------------------------------------------
items.append({
    "id": "decide-h-d3-uttarapade",
    "filt": "dvigu",
    "title": "@DECIDE-H — D-3 / Q-C: uttarapade (pañcagavadhanaḥ)",
    "badges": ["W1.3", "dvigu"],
    "question": (
        "pañcagavadhanaḥ маршрутизируется в r_bahuvrishi (ask_bv_role = Yes); "
        "отдельного dvigu-листа в Drumam нет. Куда?"
    ),
    "panels": [
        ("Вариант 1 (рекомендовано структурой дерева)",
         "Оставить в r_bahuvrishi + пометка «dvigu — левая часть» на карточке."),
        ("Вариант 2", "Добавить отдельный dvigu-лист в Drumam."),
    ],
})

# --- @DECIDE-I: D-4 / Q-D taddhitārthe ----------------------------------------
items.append({
    "id": "decide-i-d4-taddhitarthe",
    "filt": "dvigu",
    "title": "@DECIDE-I — D-4 / Q-D: taddhitārthe (pañcakapālaḥ)",
    "badges": ["W1.3", "dvigu"],
    "question": (
        "Локативная виграха (pañcasu kapāleṣu) при буквальном ответе уходит в "
        "r_tp_loc. Куда определить taddhitārthe?"
    ),
    "panels": [
        ("Вариант 1", (
         "Добавить отдельный лист r_km_dvigu_taddhita (требует правки "
         "ask_tp_numeral / ask_km_type формулировки + добавления pañcakapālaḥ в CANONICAL_DB).")),
        ("Вариант 2", (
         "Оставить единственный r_km_dvigu с пометкой taddhitārthe в def; "
         "pañcakapālaḥ добавлять только если D-4 маршрутит туда.")),
    ],
})

# --- @DECIDE-J: trainer sync ---------------------------------------------------
items.append({
    "id": "decide-j-trainer-sync",
    "filt": "dvigu",
    "title": "@DECIDE-J — trainer sync: 0 dvigu-карточек в trainer_data.js",
    "badges": ["W1.3", "trainer"],
    "question": (
        "92 trainer-карточки, 0 dvigu; LABEL_TO_RESULT в trainer.test.mjs не мапит "
        "'dvigu'. Добавлять dvigu-карточки после решения D-2–D-4?"
    ),
    "panels": [
        ("План", (
            "После рулингов D-2–D-4: добавить trilokaḥ / saptarṣayaḥ "
            "(и pañcakapālaḥ если D-4 маршрутит) в trainer_data.js + "
            "мап 'dvigu': 'r_km_dvigu' в LABEL_TO_RESULT (W2.4 / W1.3)."
        )),
    ],
})

# --- @DECIDE-C: the 3 editorial drafts (D-5 gate) ------------------------------
for word, target, vigraha, note in [
    ("karmaśūraḥ", "r_tp_loc", "karmaṇi śūraḥ",
     "locative tatpuruṣa consistent"),
    ("satyadhṛtiḥ", "r_bahuvrishi", "satyā dhṛtir yasya saḥ",
     "bahuvrīhi reading exocentric: «чьё твёрдое [обещание] — истина»"),
    ("yajñadīkṣitaḥ", "r_tp_loc", "yajñe dīkṣitaḥ",
     "locative tatpuruṣa consistent"),
]:
    items.append({
        "id": f"decide-c-{word}",
        "filt": "editorial",
        "title": f"@DECIDE-C — {word} (D-5 Leitan-anchor)",
        "badges": ["D-5", "editorial"],
        "question": (
            f"Accept <b>{word}</b> → <code>{target}</code> в CANONICAL_DB "
            f"(D-5 Leitan-only) / reject → note? Виграха: <i>{vigraha}</i>. {note}. "
            "Все три проходят hint-coverage 3/3 (click-through), вердикт — "
            "редакционный, не технический. D-6 виза уже пройдена (CONFIRM, PR #206)."
        ),
        "panels": [
            ("Статус", "CANONICAL_DB_EDITORIAL, conf: medium, src: editorial draft."),
        ],
    })

# --- @DECIDE-D: 18 withheld pack entries ---------------------------------------
PACK_PR185 = ["grāmagataḥ", "vākkalahaḥ", "yūpadāruḥ", "caurabhayam", "vanavāsaḥ",
              "abrāhmaṇaḥ", "yudhiṣṭhiraḥ", "meghaśyāmaḥ", "pañcakapālaḥ"]
PACK_PR95 = ["pūrvakāyaḥ", "rājaputraḥ", "kumbhakāraḥ", "puruṣavyāghraḥ", "saṃsārārṇavaḥ",
             "pītāmbaraḥ", "cakrapāṇiḥ", "rāgādayaḥ", "rāmakṛṣṇau"]
for word in PACK_PR185:
    items.append({
        "id": f"decide-d-{word}",
        "filt": "pack",
        "title": f"@DECIDE-D — pack: {word} (PR #185, withheld)",
        "badges": ["pack", "withheld"],
        "question": f"Approve <b>{word}</b> exact-word plate в pack (flips to approved) / withhold?",
        "panels": [("Plate", f"<a href='../klammerdiagramm/klammerdiagramm-{word.lower().replace('ś','s').replace('ṣ','s').replace('ā','a').replace('ṛ','r').replace('ī','i').replace('ū','u')}-example.svg'>render</a> — генератор output, leaf-conspekt vigraha.")],
    })
for word in PACK_PR95:
    items.append({
        "id": f"decide-d-{word}",
        "filt": "pack",
        "title": f"@DECIDE-D — pack: {word} (PR #95, withheld)",
        "badges": ["pack", "withheld"],
        "question": f"Approve <b>{word}</b> exact-word plate в pack (flips to approved) / withhold?",
        "panels": [("Plate", "render из PR #95 (A4 closeout).")],
    })

config = {
    "sheet_id": "samasa-mg-consolidated-2026-12-21",
    "title": "SamasaChakram — MG Consolidated Review Sheet",
    "subtitle": (
        "Все открытые @DECIDE на одну страницу: D-6 policy (F), dvigu D-2–D-4 "
        "(G–I), trainer sync (J), 3 editorial drafts (C), 18 withheld pack entries (D). "
        "Голосуй approve/reject/defer — результат сохраняется в decisions.json."
    ),
    "footer": "SamasaChakram · сгенерировано scripts/build_mg_review_sheet.py · 21-12-2026",
    "approve_label": "Approve",
    "reject_label": "Reject",
    "generated": "21-12-2026",
    "identity_gate": {
        "patterns": [
            r"karmaśūraḥ", r"satyadhṛtiḥ", r"yajñadīkṣitaḥ",
            r"grāmagataḥ", r"vākkalahaḥ", r"yūpadāruḥ", r"caurabhayam",
            r"vanavāsaḥ", r"abrāhmaṇaḥ", r"yudhiṣṭhiraḥ", r"meghaśyāmaḥ",
            r"pañcakapālaḥ", r"pūrvakāyaḥ", r"rājaputraḥ", r"kumbhakāraḥ",
            r"puruṣavyāghraḥ", r"saṃsārārṇavaḥ", r"pītāmbaraḥ", r"cakrapāṇiḥ",
            r"rāgādayaḥ", r"rāmakṛṣṇau",
        ],
        "labels": {
            w: w for w in [
                "karmaśūraḥ", "satyadhṛtiḥ", "yajñadīkṣitaḥ",
                "grāmagataḥ", "vākkalahaḥ", "yūpadāruḥ", "caurabhayam",
                "vanavāsaḥ", "abrāhmaṇaḥ", "yudhiṣṭhiraḥ", "meghaśyāmaḥ",
                "pañcakapālaḥ", "pūrvakāyaḥ", "rājaputraḥ", "kumbhakāraḥ",
                "puruṣavyāghraḥ", "saṃsārārṇavaḥ", "pītāmbaraḥ", "cakrapāṇiḥ",
                "rāgādayaḥ", "rāmakṛṣṇau",
            ]
        },
    },
    "filters": [
        {"label": "Все", "value": "all"},
        {"label": "Policy (D-6)", "value": "policy"},
        {"label": "Dvigu (D-2–D-4)", "value": "dvigu"},
        {"label": "Editorial drafts", "value": "editorial"},
        {"label": "Pack entries", "value": "pack"},
    ],
}

screening = {
    "deterministic": 0,
    "lookup": 0,
    "agent": len(items),
    "human": len(items),
    "evidence_path": "reports/W1_1_A6_REVIEW_SHEET_2026-12-16.md + reports/W1_2_3_A6_DVIGU_AND_POLICY_REVIEW_2026-12-17.md",
    "rules": [
        "All items agent-evidence-prepared (A6 units + W1_2_3 verification by OxAlpha/GLM per H9112).",
        "Zero auto-resolved: every row is an editorial @DECIDE requiring MG's human ruling under D-5/D-6 policy.",
        "Editorial drafts (C) carry D-6 sign-off CONFIRM (PR #206) — orthogonal to the D-5 Leitan-anchor question.",
        "Pack entries (D) are exact-word plates on the leaves' own conspekt vigrahas (no invented splits).",
    ],
}

html = render_review_sheet(items, config, screening=screening)
OUT.write_text(html, encoding="utf-8")
print(f"written: {OUT.relative_to(OUT.parent.parent)}")
print(f"items: {len(items)}; bytes: {len(html.encode('utf-8'))}")
