#!/usr/bin/env python3
"""Build the interactive HTML editorial review sheet for M3 Core-8 (64 primary + 1 quarantined).

Uses the org-standard emitter ``csl_pyutil.render_review_sheet`` (0.25.0+) with
Russian chrome, explicit Approve/Reject/Defer consequences on every card,
H1649 screening metadata, and an EvidenceManifest (V9).

Output (non-generic filename per standing naming rule):
    reports/samasachakram-m3_core8-64_review.html  (local/hub; NOT committed to SamasaChakram)
Expected decisions download:
    samasachakram-m3_core8-64_decisions.json
Consumer:
    python scripts/apply_m3_core8_review_decisions.py <decisions.json> [--apply]
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
BANK_PATH = REPO_ROOT / "drumam" / "src" / "m3_core8_bank.json"
DEFAULT_OUT = REPO_ROOT / "reports" / "samasachakram-m3_core8-64_review.html"

SHEET_ID = "samasachakram-m3_core8-64-25-12-2026"
GENERATED_DATE = "25-12-2026"

SUBTYPE_RU = {
    "dvitiya": "tatpuruṣa · dvitīyā",
    "sasthi": "tatpuruṣa · ṣaṣṭhī",
    "sasthyartha": "bahuvrīhi · ṣaṣṭhyartha",
    "loc-bv": "bahuvrīhi · loc-bv",
    "itaretara": "dvandva · itaretara",
    "samahara-dv": "dvandva · samāhāra",
    "yatha": "avyayībhāva · yathā",
    "vipsa": "avyayībhāva · vīpsā",
}

ROLE_RU = {
    "train": "обучающий (train)",
    "next_day_review": "повтор (next_day_review)",
    "held_out_control": "контроль (held_out_control)",
}


def _esc(val: object) -> str:
    return html.escape("" if val is None else str(val), quote=True)


_SLP1_DIGRAPH = {
    "k": "k", "K": "kh", "g": "g", "G": "gh", "N": "ṅ",
    "c": "c", "C": "ch", "j": "j", "J": "jh", "Y": "ñ",
    "w": "ṭ", "W": "ṭh", "q": "ḍ", "Q": "ḍh", "R": "ṇ",
    "t": "t", "T": "th", "d": "d", "D": "dh", "n": "n",
    "p": "p", "P": "ph", "b": "b", "B": "bh", "m": "m",
    "y": "y", "r": "r", "l": "l", "v": "v",
    "S": "ś", "z": "ṣ", "s": "s", "h": "h",
    "a": "a", "A": "ā", "i": "i", "I": "ī", "u": "u", "U": "ū",
    "f": "ṛ", "F": "ṝ", "x": "ḷ", "X": "ḹ",
    "e": "e", "E": "ai", "o": "o", "O": "au",
    "M": "ṃ", "H": "ḥ", "'": "'",
}


def _slp1_to_iast(tok: str) -> str:
    cleaned = tok.replace("/", "").replace("^", "").replace("\\", "").replace("—", "-")
    return "".join(_SLP1_DIGRAPH.get(ch, ch) for ch in cleaned)


_BODY_SLP1_REPLACEMENTS = (
    ("nfRAm", "nṛṇām"),
    ("mUQaDI", "mūḍhadhī"),
    ("= -DI", "= -dhī"),
    ("= -muKa", "= -mukha"),
    ("aTarvA Ngirasas", "atharvāṅgirasas"),
    ("mEtrAvaruRa", "maitrāvaruṇa"),
    ("mitrAvaruRayorayanam", "mitrāvaruṇayorayanam"),
    ("saMyojanam", "saṃyojanam"),
    ("go-aSva/", "go-aśva"),
    ("go-'Sva/", "go-'śva"),
    ("-kA/mam", "-kāmam"),
    ("-kAma/m", "-kāmam"),
)


def _humanize_evidence(text: str | None) -> str:
    """Convert SLP1 headwords in MW/PW snippets (before ¦) and known body tokens to readable IAST."""
    if not text:
        return "—"
    parts = [p.strip() for p in text.split(" | ")]
    out: list[str] = []
    for p in parts:
        m = re.match(r"^((?:MW|PW)\s+L\d+(?:\.\d+)?:\s*)([^¦]+)(¦.*)$", p)
        if m:
            prefix, hw, rest = m.groups()
            # Keep parenthetical bibliographic refs like (MBh.), (Ind. St.) verbatim
            segs = re.split(r"(\([^)]*\))", hw.strip())
            hw_human = "".join(
                seg if seg.startswith("(") else re.sub(r"[A-Za-z'—/\\^]+", lambda mm: _slp1_to_iast(mm.group(0)), seg)
                for seg in segs
            ).strip()
            # Also convert SLP1 gaṇa tokens inside "( g. ... )"
            rest = re.sub(
                r"\(\s*g\.\s*([^)]+?)\s*\)",
                lambda gm: f"(g. {_slp1_to_iast(gm.group(1))})",
                rest,
            )
            # Convert PW degree-prefixed SLP1 Sanskrit compounds (e.g. ˚BAwwAcArya)
            rest = re.sub(
                r"˚([A-Za-z'—/\\^]+)",
                lambda dm: f"˚{_slp1_to_iast(dm.group(1))}",
                rest,
            )
            # Convert MW "(also with ...)" SLP1 Sanskrit suffix lists
            rest = re.sub(
                r"(\(also with\s+)([^)]+?)(\))",
                lambda am: am.group(1) + re.sub(r"[A-Za-z'—/\\^]+", lambda w: _slp1_to_iast(w.group(0)), am.group(2)) + am.group(3),
                rest,
            )
            line = f"{prefix}{hw_human} {rest}"
            for src_tok, dst_tok in _BODY_SLP1_REPLACEMENTS:
                line = line.replace(src_tok, dst_tok)
            out.append(line)
        else:
            out.append(p)
    return " | ".join(out)


def _safe_cologne_link(url: str | None, label: str) -> str:
    if not url or not url.startswith("https://www.sanskrit-lexicon.uni-koeln.de/"):
        return ""
    return f'<a href="{_esc(url)}" target="_blank" rel="noopener noreferrer">{_esc(label)}</a>'


def _build_primary_item(task: dict) -> dict:
    tid = task["id"]
    sub = task["taxonomy_key"]
    role = task["split_role"]
    cit = task["citation"]
    s1 = task["steps"]["1_split"]
    s2 = task["steps"]["2_relation"]
    s3 = task["steps"]["3_vigraha"]
    fa = task["full_analysis"]
    sci = task["scientific_commentary"]
    alts = sci.get("alternatives") or []
    is_disputed = len(alts) > 0

    filt = "disputed" if is_disputed else role
    badges = [SUBTYPE_RU.get(sub, sub), role]
    if is_disputed:
        badges.append("альтернатива")
    if task.get("origin_status") == "existing_trainer":
        badges.append("trainer_data.js")
    else:
        badges.append(cit.get("source_pool") or "mined")

    mw_link = _safe_cologne_link(cit.get("mw_url"), f"MW L{cit.get('mw_l')}") if cit.get("mw_l") else ""
    pw_link = _safe_cologne_link(cit.get("pw_url"), f"PW L{cit.get('pw_l')}") if cit.get("pw_l") else ""
    dict_links = " · ".join(x for x in (mw_link, pw_link) if x) or "—"

    opt_pron = f" <span style='opacity:.7'>{_esc(s3['vigraha_optional_pronoun'])}</span>" if s3.get("vigraha_optional_pronoun") else ""
    split_str = " + ".join(s1["expected"])
    expected_rel = next((o["label_ru"] for o in s2["options"] if o["key"] == s2["expected_key"]), s2["expected_key"])

    alt_block = ""
    if is_disputed:
        li = "".join(f"<li>{_esc(a)}</li>" for a in alts)
        alt_block = f"<div style='margin-top:6px'><b>Альтернативная трактовка:</b><ul style='margin:4px 0 0 18px'>{li}</ul></div>"

    question = (
        f"<div><b>Что это:</b> <i>{_esc(task['surface_form'])}</i> ({_esc(task['devanagari'])}) — "
        f"{_esc(SUBTYPE_RU.get(sub, sub))}, очередь: {_esc(ROLE_RU.get(role, role))}.</div>"
        f"<div style='margin-top:4px'><b>Разбор:</b> <code>{_esc(split_str)}</code> → "
        f"<i>{_esc(s3['vigraha_canonical'])}</i>{opt_pron} → «{_esc(fa['translation_ru'])}».</div>"
        f"<div style='margin-top:4px'><b>Источник:</b> {_esc(cit.get('edition') or cit.get('source_pool'))} · "
        f"{_esc(cit.get('locus'))} ({dict_links}).</div>"
        f"{alt_block}"
        f"<div style='margin-top:8px;font-size:12px;opacity:.9'>"
        f"<b>✓ Одобрить:</b> <code>review.status</code> → <code>approved</code> (карточка входит в релиз <code>v2.1.0</code>).<br>"
        f"<b>✕ Отклонить:</b> карточка исключается из основного пула 64 (требуется замена до релиза).<br>"
        f"<b>⏸ Отложить:</b> остаётся <code>mined_awaiting_review</code> (до доработки / переноса в продвинутый режим)."
        f"</div>"
    )

    panels: list[tuple[str, str]] = [
        (
            "Свидетельство текста и перевод с пропуском",
            (
                f"<div><b>Словарная/текстовая запись:</b> {_esc(_humanize_evidence(sci.get('text_evidence')))}</div>"
                f"<div style='margin-top:4px'><b>Перевод с пропуском:</b> <i>{_esc(cit.get('ru_translation_with_blank'))}</i></div>"
                f"<div style='margin-top:4px'><b>Панини:</b> {_esc(', '.join(sci.get('panini_sutras') or []) or '—')}</div>"
            ),
        ),
        (
            "Учебная карточка (4 шага и заметка)",
            (
                f"<div><b>Шаг 2 (связь):</b> {_esc(expected_rel)}</div>"
                f"<div style='margin-top:4px'><b>Банк форм (Шаг 3):</b> {_esc(', '.join(s3['token_bank']))}</div>"
                f"<div style='margin-top:4px'><b>Заметка:</b> {_esc(sci.get('pedagogical_note_ru') or '—')}</div>"
            ),
        ),
    ]

    return {
        "id": tid,
        "filt": filt,
        "title": f"{task['surface_form']} — одобрить карточку {tid} ({sub})?",
        "badges": badges,
        "question": question,
        "panels": panels,
        "note_placeholder": "Правка виграхи, перевода, локуса или причина отклонения…",
    }


def _build_quarantined_item(adv: dict) -> dict:
    aid = adv["id"]
    slp1 = adv.get("slp1_key") or ""
    mw_url = (
        f"https://www.sanskrit-lexicon.uni-koeln.de/scans/MWScan/2020/web/webtc/indexcaller.php"
        f"?input=slp1&output=SktDevaUnicode&key={slp1}"
        if slp1
        else None
    )
    pw_url = (
        f"https://www.sanskrit-lexicon.uni-koeln.de/scans/PWScan/2020/web/webtc/indexcaller.php"
        f"?input=slp1&output=SktDevaUnicode&key={slp1}"
        if slp1
        else None
    )
    dict_links = " · ".join(
        x for x in (
            _safe_cologne_link(mw_url, f"MW L{adv.get('mw_l')}") if adv.get("mw_l") else "",
            _safe_cologne_link(pw_url, f"PW L{adv.get('pw_l')}") if adv.get("pw_l") else "",
        )
        if x
    ) or "—"

    question = (
        f"<div><b>Что это:</b> <i>{_esc(adv['surface_form'])}</i> ({_esc(adv['devanagari'])}) — "
        f"кандидат в карантине (вне основного пула 64 заданий).</div>"
        f"<div style='margin-top:4px'><b>Спор:</b> {_esc(adv.get('reason_deferred'))}</div>"
        f"<div style='margin-top:4px'><b>Источник:</b> {_esc(adv.get('source_ref'))} ({dict_links}).</div>"
        f"<div style='margin-top:8px;font-size:12px;opacity:.9'>"
        f"<b>✓ Одобрить:</b> оставить <i>gṛhajātaḥ</i> в карантине «Продвинутого режима» (вне 64 основных).<br>"
        f"<b>✕ Отклонить:</b> полностью убрать из банка <code>m3_core8_bank.json</code>.<br>"
        f"<b>⏸ Отложить:</b> оставить на решение после сверки текста (укажите в заметке, если нужно перевести в <i>saptamī</i> или <i>dvitīyā</i>)."
        f"</div>"
    )
    return {
        "id": aid,
        "filt": "quarantined",
        "title": f"{adv['surface_form']} — оставить в карантине Продвинутого режима ({aid})?",
        "badges": ["карантин", "dvitiya vs saptami", "вне 64"],
        "question": question,
        "panels": [],
        "note_placeholder": "Например: перевести в saptamī / оставить в Продвинутом / убрать…",
    }


def build_sheet(out_path: Path = DEFAULT_OUT) -> Path:
    from csl_pyutil import RU_UI_STRINGS, render_review_sheet
    from csl_pyutil.evidence import EvidenceManifest

    bank = json.loads(BANK_PATH.read_text(encoding="utf-8"))
    tasks = bank["tasks"]
    advs = bank.get("advanced_candidates") or []

    items = [_build_primary_item(t) for t in tasks] + [_build_quarantined_item(a) for a in advs]
    n_disputed = sum(1 for t in tasks if t["scientific_commentary"].get("alternatives"))
    n_train = sum(1 for t in tasks if t["split_role"] == "train" and not t["scientific_commentary"].get("alternatives"))
    n_rev = sum(1 for t in tasks if t["split_role"] == "next_day_review" and not t["scientific_commentary"].get("alternatives"))
    n_ctrl = sum(1 for t in tasks if t["split_role"] == "held_out_control" and not t["scientific_commentary"].get("alternatives"))

    ui = dict(RU_UI_STRINGS)
    ui["save_banner"] = (
        "Автосохранение в браузере (localStorage). По окончании нажмите «Скачать decisions.json» — "
        "сохраните файл как <code>samasachakram-m3_core8-64_decisions.json</code>."
    )

    manifest = EvidenceManifest(
        sheet_id=SHEET_ID,
        row_ids=[it["id"] for it in items],
        repo_root=str(REPO_ROOT),
    )
    manifest.declare_joined(
        "drumam/src/m3_core8_bank.json",
        ["surface_form", "devanagari", "citation", "steps", "full_analysis", "scientific_commentary", "review"],
    )
    manifest.declare_joined(
        "samasacakra/top1000/data/m3_core8_mined_candidates.tsv",
        ["id", "locus", "mw_l", "pw_l", "mw_url", "pedagogical_note_ru"],
    )
    manifest.declare_omitted(
        "held_out_isolation_policy",
        "Карточки held_out_control показаны редактору для научной приёмки, но не смешиваются с train/review в тренажёре.",
    )
    manifest.declare_omitted(
        "external_leitan_review_2027",
        "Внешняя сверка Э. З. Лейтан (W2.2) идёт отдельным циклом 2027 г. и не блокирует внутренний пилот M3.",
    )
    for it in items:
        manifest.add_card(it["id"], ["citation", "vigraha", "translation_ru", "taxonomy_key"])

    screening = {
        "deterministic": 0,
        "lookup": 0,
        "agent": 0,
        "human": len(items),
        "evidence_path": "reports/M3_3_RELEASE_READINESS_2026-12-25.md",
        "rules": [
            "все 64 карточки имеют review.status=mined_awaiting_review (требуется научная виза МГ до тега v2.1.0)",
            "1 спорная карточка (gṛhajātaḥ) вынесена в карантин для решения о статусе",
            "механическая целостность (256/256 шагов, 64/64 edition+locus, 0 утечек held-out) уже проверена m3_workflow.test.mjs",
        ],
    }

    id_labels = {t["id"]: t["surface_form"] for t in tasks}
    for a in advs:
        id_labels[a["id"]] = a["surface_form"]

    config = {
        "sheet_id": SHEET_ID,
        "title": "SamasaChakram · M3 Core-8 — научная приёмка 64 карточек (+1 карантин)",
        "subtitle": (
            f"64 основных задания (8 подтипов × 8: 32 train + 16 next_day_review + 16 held_out_control) "
            f"и 1 карточка в карантине (gṛhajātaḥ). Внимание к {n_disputed} карточкам с альтернативной трактовкой "
            f"(фильтр «Спорные»)."
        ),
        "footer": (
            "Применение: <code>python scripts/apply_m3_core8_review_decisions.py "
            "samasachakram-m3_core8-64_decisions.json --apply</code> → "
            "затем <code>node scripts/build_drumam.mjs</code> и выпуск <code>v2.1.0</code>."
        ),
        "approve_label": "Одобрить",
        "reject_label": "Отклонить",
        "generated": GENERATED_DATE,
        "filters": [
            ("all", f"Все ({len(items)})"),
            ("disputed", f"Спорные ({n_disputed})"),
            ("quarantined", f"Карантин ({len(advs)})"),
            ("train", f"Обучающие ({n_train})"),
            ("next_day_review", f"Повтор ({n_rev})"),
            ("held_out_control", f"Контроль ({n_ctrl})"),
        ],
        "ui_strings": ui,
        "context": {
            "repo": "gasyoun/SamasaChakram",
            "milestone": "M3 / v2.1.0",
            "source": "drumam/src/m3_core8_bank.json",
            "apply_with": "python scripts/apply_m3_core8_review_decisions.py samasachakram-m3_core8-64_decisions.json --apply",
            "decisions_filename": "samasachakram-m3_core8-64_decisions.json",
        },
        "identity_gate": {
            "patterns": [r"\bm3-(?:adv-)?[a-z-]+-\d{3}\b"],
            "labels": id_labels,
        },
        "preflight": {
            "skip_prior_art": True,
            "allow_slp1_tokens": [
                "AitBr", "BaudhDhS", "BhP", "BhaGī", "Kāś", "Kathās", "MBh", "MaitrS", "Mn", "Pāṇ", "Rājat", "VarBṛS", "Yājñ",
                "Scharf", "mfn", "comfortably",
                "Dorfe", "Feuerflamme", "Kampf", "Kopf", "Opfer", "Pferde", "Platze", "Schutz", "feuerfarbig", "scharf",
            ],
        },
    }

    doc = render_review_sheet(items, config, extras=True, screening=screening, manifest=manifest)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(doc, encoding="utf-8")
    return out_path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT, help="Output HTML path")
    args = parser.parse_args(argv)
    out = build_sheet(args.out)
    print(f"Wrote {out} ({out.stat().st_size:,} bytes, 64 primary + 1 quarantined = 65 cards)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
