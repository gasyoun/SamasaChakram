#!/usr/bin/env python3
"""Build docs/konspekt/index.html — the reference-methodological conspectus
page (Issue #37, M2.3) rendered strictly from docs/SAMASA_Leitan_COMPLETE.docx.

Zero AI-authored prose is inserted into E. Z. Leitan's text (ROADMAP non-goal):
headings, paragraphs, tables and the § 13 diagram reference are emitted verbatim
from the primary DOCX in document order. Editorial navigation (bidirectional
§ <-> taxonomy links, explicit overview/no-example markers, the 6 export-only
leaves and source discrepancies) comes strictly from
samasacakra/para_subtype_map.json and sits in visually separated <aside> blocks.

    python samasacakra/build_conspectus.py
    python samasacakra/build_conspectus.py --check

Stdlib + python-docx (already in requirements-test.txt).
"""

from __future__ import annotations

import argparse
import html
import json
import os
import re
import sys
from topnav import TOPNAV_CSS, render_topnav

sys.stdout.reconfigure(encoding="utf-8")

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DOCS = os.path.join(ROOT, "docs")
DOCX = os.path.join(DOCS, "SAMASA_Leitan_COMPLETE.docx")
PAGES = "https://gasyoun.github.io/SamasaChakram/"
BLOB = "https://github.com/gasyoun/SamasaChakram/blob/main/"
OUT_PATH = os.path.join(DOCS, "konspekt", "index.html")


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def para_id(num: str) -> str:
    return "p-" + num.replace(".", "-")


def export_anchor(leaf_id: str) -> str:
    return "export-" + leaf_id.split("--")[-1]


def load_data() -> tuple[dict, dict, dict, dict, dict]:
    tax = json.load(open(os.path.join(HERE, "samasacakra-taxonomy.json"), encoding="utf-8"))
    pilot = json.load(open(os.path.join(HERE, "pilot_data.json"), encoding="utf-8"))
    pmap = json.load(open(os.path.join(HERE, "para_subtype_map.json"), encoding="utf-8"))

    leaves: dict[str, dict] = {}
    n = 0
    for c in tax["classes"]:
        for f in c["families"]:
            for lf in f["leaves"]:
                n += 1
                lid = f'{c["id"]}--{f["id"]}--{lf["id"]}'
                leaves[lid] = {
                    "n": n,
                    "term": lf["term"],
                    "class_name": c["name"],
                    "family_name": f["name"],
                    "ex": lf["ex"],
                }
    leaves["kevala"] = {
        "n": None,
        "term": pilot["kevala"]["title"],
        "class_name": "вне четырёх классов",
        "family_name": "",
        "ex": pilot["kevala"]["card"]["ex"],
    }

    lessons_by_para: dict[str, list[dict]] = {}
    for l in pilot["lessons"]:
        for p in l["paras"]:
            lessons_by_para.setdefault(p, []).append(l)

    return tax, pilot, pmap, leaves, lessons_by_para


_CYR_MAP = str.maketrans({
    "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "е": "e", "ё": "yo",
    "ж": "zh", "з": "z", "и": "i", "й": "y", "к": "k", "л": "l", "м": "m",
    "н": "n", "о": "o", "п": "p", "р": "r", "с": "s", "т": "t", "у": "u",
    "ф": "f", "х": "kh", "ц": "ts", "ч": "ch", "ш": "sh", "щ": "shch",
    "ъ": "", "ы": "y", "ь": "", "э": "e", "ю": "yu", "я": "ya",
})


def _slugify_heading(heading: str, seen_ids: set[str]) -> str:
    base = re.sub(r"[^a-z0-9]+", "-", heading.lower().translate(_CYR_MAP)).strip("-")[:40].strip("-")
    if not base:
        base = f"heading-{len(seen_ids) + 1}"
    slug = f"sec-{base}"
    if slug in seen_ids:
        i = 2
        while f"{slug}-{i}" in seen_ids:
            i += 1
        slug = f"{slug}-{i}"
    seen_ids.add(slug)
    return slug


def _leaf_label(lid: str, leaves: dict[str, dict]) -> str:
    info = leaves[lid]
    if info["n"] is None:
        return f"{info['term']} (отдельный вход)"
    return f"№ {info['n']} · {info['term']}"


def _render_apparatus(num: str, pmap: dict, leaves: dict[str, dict], lessons_by_para: dict[str, list[dict]]) -> str:
    entry = pmap["sections"].get(num)
    if entry is None:
        raise ValueError(f"para_subtype_map.json missing section § {num}")

    kind = entry["kind"]
    badges = []
    links = []

    if kind == "subtype":
        badges.append('<span class="badge badge-subtype">подтип колеса</span>')
        for lid in entry.get("leaves", []):
            lbl = _leaf_label(lid, leaves)
            links.append(f'<a class="chip" href="../#k={esc(lid)}">колесо: {esc(lbl)}</a>')
            links.append(f'<a class="chip chip-sub" href="../samasa-indexes.html#tp-{esc(lid)}">индекс: {esc(leaves[lid]["term"])}</a>')
    else:
        status_label = entry.get("status_label", "обзорный § — примера одного подтипа нет")
        badge_cls = "badge-ref" if kind == "reference" else "badge-overview"
        badges.append(f'<span class="badge {badge_cls}">{esc(status_label)}</span>')
        if entry.get("family"):
            fid = entry["family"]
            links.append(f'<a class="chip chip-sub" href="../#k={esc(fid)}">семейство на колесе</a>')
            links.append(f'<a class="chip chip-sub" href="../samasa-indexes.html#tp-{esc(fid)}">семейство в индексе</a>')
        elif entry.get("class"):
            cid = entry["class"]
            links.append(f'<a class="chip chip-sub" href="../#k={esc(cid)}">класс на колесе</a>')
            links.append(f'<a class="chip chip-sub" href="../samasa-indexes.html#tp-{esc(cid)}">класс в индексе</a>')
        for lid in entry.get("related_leaves", []):
            lbl = _leaf_label(lid, leaves)
            links.append(f'<a class="chip chip-sub" href="../#k={esc(lid)}">связано: {esc(lbl)}</a>')
        ext = entry.get("external_page")
        if ext:
            ext_label = "частотная страница" if "chastotnosti" in ext else "дерево Drumam"
            links.append(f'<a class="chip chip-sub" href="../{esc(ext)}">{esc(ext_label)} →</a>')

    for l in lessons_by_para.get(num, []):
        links.append(f'<a class="chip chip-lesson" href="../uroki/{esc(l["slug"])}.html">урок {l["n"]}</a>')

    links.append(f'<a class="chip chip-idx" href="../paragrafy/#{para_id(num)}">в указателе §§</a>')

    note_html = ""
    if entry.get("note"):
        note_html = f'<p class="ed-note">Справочная заметка проекта: {esc(entry["note"])}</p>'

    return (
        f'<aside class="apparatus" data-para="{esc(num)}" aria-label="Навигация к § {esc(num)}">'
        f'<div class="app-row">{"".join(badges)}{"".join(links)}</div>'
        f'{note_html}</aside>'
    )


def _render_paragraph_inline(p) -> str:
    """Preserve basic bold/italic emphasis from DOCX runs without altering text."""
    parts = []
    for run in p.runs:
        txt = run.text
        if not txt:
            continue
        seg = esc(txt)
        if run.bold and run.italic:
            seg = f"<strong><em>{seg}</em></strong>"
        elif run.bold:
            seg = f"<strong>{seg}</strong>"
        elif run.italic:
            seg = f"<em>{seg}</em>"
        parts.append(seg)
    return "".join(parts) if parts else esc(p.text)


def _render_table(tbl) -> str:
    rows_html = []
    for ri, row in enumerate(tbl.rows):
        tag = "th" if ri == 0 else "td"
        cells = []
        for cell in row.cells:
            ctext = esc(cell.text.strip()).replace("\n", "<br>")
            cells.append(f"<{tag}>{ctext}</{tag}>")
        rows_html.append("<tr>" + "".join(cells) + "</tr>")
    thead = f"<thead>{rows_html[0]}</thead>" if rows_html else ""
    tbody = f"<tbody>{''.join(rows_html[1:])}</tbody>" if len(rows_html) > 1 else ""
    return f'<div class="tbl-wrap"><table>{thead}{tbody}</table></div>'


def build_html() -> tuple[str, int, int]:
    from docx import Document
    from docx.table import Table
    from docx.text.paragraph import Paragraph

    _tax, _pilot, pmap, leaves, lessons_by_para = load_data()
    doc = Document(DOCX)

    toc_items: list[tuple[str, str, str]] = []  # (num, title, kind)
    body_parts: list[str] = []
    seen_ids: set[str] = set()
    seen_paras: set[str] = set()
    current_para: str | None = None
    in_para_section = False
    table_count = 0

    def close_section() -> None:
        nonlocal in_para_section
        if in_para_section:
            body_parts.append("</section>")
            in_para_section = False

    for child in doc.element.body.iterchildren():
        local = child.tag.rsplit("}", 1)[-1]
        if local == "p":
            p = Paragraph(child, doc)
            text = p.text.strip()
            if not text:
                continue
            style = p.style.name if p.style else ""
            if style.startswith("Heading"):
                close_section()
                lvl = int(style.split()[-1])
                htag = "h2" if lvl <= 1 else "h3"
                hcls = "sec" if htag == "h2" else "sec2"
                sec_id = _slugify_heading(text, seen_ids)
                body_parts.append(f'<{htag} class="{hcls}" id="{sec_id}">{esc(text)}</{htag}>')
                current_para = None
                continue
            m = re.match(r"^§\s*(\d+(?:\.\d+)*)\.?\s*(.*)$", text)
            if m and m.group(1) not in seen_paras:
                num = m.group(1)
                title = m.group(2).strip() or "—"
                seen_paras.add(num)
                close_section()
                current_para = num
                in_para_section = True
                kind = pmap["sections"].get(num, {}).get("kind", "overview")
                toc_items.append((num, title, kind))
                pid = para_id(num)
                body_parts.append(f'<section class="para-block kind-{esc(kind)}" id="{pid}" data-para="{esc(num)}">')
                body_parts.append(
                    f'<h3 class="para-head"><a class="para-anchor" href="#{pid}">§ {esc(num)}</a> '
                    f'<span class="para-title">{esc(title)}</span></h3>'
                )
                body_parts.append(_render_apparatus(num, pmap, leaves, lessons_by_para))
                if num == "13":
                    body_parts.append(
                        '<figure class="tree-fig">'
                        '<img src="../drumam/diagrams/samasa_decision_tree_visual.svg" '
                        'alt="Визуальная схема дерева решений для типологии самас (§ 13)">'
                        '<figcaption>Рис. 1 (§ 13): визуальная схема дерева решений '
                        '(интерактивная версия: <a href="../drumam/">Drumam</a>).</figcaption>'
                        '</figure>'
                    )
                continue

            if style == "Source Code" or any(ch in text for ch in ("├", "└", "│")):
                body_parts.append(f'<pre class="tree-txt">{esc(text)}</pre>')
            elif re.match(r"^\(\d+(?:\.\d+)*(?:\.[a-z])?\)\s+", text):
                body_parts.append(f'<p class="ex-line">{_render_paragraph_inline(p)}</p>')
            else:
                body_parts.append(f'<p>{_render_paragraph_inline(p)}</p>')
        elif local == "tbl":
            table_count += 1
            t = Table(child, doc)
            body_parts.append(_render_table(t))

    close_section()

    # Editorial TOC (grouped compactly)
    toc_html_parts = []
    for num, title, kind in toc_items:
        pid = para_id(num)
        mark = "" if kind == "subtype" else ' <span class="toc-mark">обзор</span>'
        toc_html_parts.append(
            f'<li><a href="#{pid}"><b>§ {esc(num)}</b> {esc(title)}</a>{mark}</li>'
        )

    # Editorial appendix: the 6 export-only leaves (no fabricated § numbers)
    exp_rows = []
    for lid, info in pmap["export_only_leaves"].items():
        lf = leaves[lid]
        aid = export_anchor(lid)
        exp_rows.append(
            f'<li id="{esc(aid)}" data-leaf="{esc(lid)}">'
            f'<div class="exp-head"><strong>№ {lf["n"]} · {esc(lf["term"])}</strong> '
            f'<span class="badge badge-overview">без § в COMPLETE.docx</span></div>'
            f'<div class="app-row">'
            f'<a class="chip" href="../#k={esc(lid)}">колесо: № {lf["n"]} · {esc(lf["ex"])}</a>'
            f'<a class="chip chip-sub" href="../samasa-indexes.html#tp-{esc(lid)}">индекс: {esc(lf["term"])}</a>'
            f'<a class="chip chip-sub" href="{esc(BLOB + info["source_file"])}" rel="noopener">'
            f'экспорт leitan/, стр. {esc(info["lines"])} ↗</a>'
            f'</div>'
            f'<p class="ed-note">{esc(info["heading"])} — {esc(info["note"])}</p>'
            f'</li>'
        )

    disc_rows = "".join(
        f'<li><code>{esc(d["id"])}</code>: {esc(d["summary"])}</li>'
        for d in pmap.get("discrepancies", [])
    )

    # Minimal reverse lookup for place-preserving route switching (leaf -> first § / export anchor)
    leaf_to_anchor: dict[str, str] = {}
    for num, entry in pmap["sections"].items():
        for lid in entry.get("leaves", []):
            leaf_to_anchor.setdefault(lid, para_id(num))
    for lid in pmap["export_only_leaves"]:
        leaf_to_anchor.setdefault(lid, export_anchor(lid))

    para_to_leaf: dict[str, str] = {}
    for num, entry in pmap["sections"].items():
        targets = entry.get("leaves") or entry.get("related_leaves") or []
        if targets:
            para_to_leaf[para_id(num)] = targets[0]
        elif entry.get("family"):
            para_to_leaf[para_id(num)] = entry["family"]
        elif entry.get("class"):
            para_to_leaf[para_id(num)] = entry["class"]

    route_map_json = json.dumps(
        {"paraToTarget": para_to_leaf, "targetToPara": leaf_to_anchor},
        ensure_ascii=False,
    ).replace("<", r"\u003c")

    n_sub = sum(1 for _n, _t, k in toc_items if k == "subtype")
    n_ov = len(toc_items) - n_sub

    page = f"""<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Конспект по самасам — Э. З. Лейтан (справочная версия с двусторонними ссылками)</title>
<meta name="description" content="Справочно-методический конспект по санскритским самасам (Э. З. Лейтан, первоисточник docs/SAMASA_Leitan_COMPLETE.docx) с двусторонними ссылками § ↔ подтипы колеса.">
<style>
:root{{--surface:#fcfcfb;--panel:#fff;--ink:#20201d;--ink2:#5d5c55;--line:#ddd8cc;
--blue:#2a78d6;--green:#2a7d4f;--amber:#a36d00;--soft:#f4f1e8;--app:#f8f9fc}}
@media (prefers-color-scheme:dark){{:root{{--surface:#1a1a19;--panel:#232320;--ink:#f2efe6;
--ink2:#b5b2a5;--line:#3c3a33;--blue:#4f97ea;--green:#45b57c;--amber:#e2aa33;--soft:#2a2924;--app:#1f2430}}}}
*{{box-sizing:border-box}}
html,body{{margin:0;background:var(--surface);color:var(--ink);
font-family:'Charis SIL',Charis,Georgia,'Times New Roman',serif;line-height:1.58}}
main{{max-width:980px;margin:0 auto;padding:24px 18px 64px}}
a{{color:var(--blue)}}
h1{{font-size:1.85rem;font-weight:normal;margin:.2em 0 .15em;line-height:1.22}}
h2.sec{{font-size:1.3rem;font-weight:normal;margin:2.1em 0 .5em;border-top:2px solid var(--line);padding-top:.7em}}
h3.sec2{{font-size:1.08rem;font-weight:normal;margin:1.5em 0 .35em;color:var(--ink2)}}
.sub{{color:var(--ink2);font-size:.95rem;margin:0 0 1em}}
nav.top{{display:flex;gap:12px;flex-wrap:wrap;font-size:.88rem;margin:0 0 18px;
border-bottom:1px solid var(--line);padding-bottom:10px}}
nav.top a{{text-decoration:none;border-bottom:1px dotted currentColor}}
nav.top a.current{{color:var(--ink);border-bottom:2px solid var(--ink)}}
.route-box{{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:12px 15px;margin:0 0 16px}}
.route-box p{{margin:.25em 0;font-size:.92rem}}
.notice{{background:var(--soft);border-left:3px solid var(--amber);padding:10px 14px;border-radius:4px;
font-size:.9rem;margin:0 0 18px}}
.filter{{width:100%;font:inherit;padding:8px 11px;border:1px solid var(--line);border-radius:6px;
background:var(--panel);color:var(--ink);margin:0 0 12px}}
details.toc-wrap{{background:var(--panel);border:1px solid var(--line);border-radius:8px;margin:0 0 20px}}
details.toc-wrap summary{{cursor:pointer;padding:10px 14px;font-size:.96rem}}
.toc-list{{list-style:none;margin:0;padding:0 14px 12px;display:grid;
grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:4px 16px;font-size:.87rem}}
.toc-list li{{padding:2px 0;border-bottom:1px dotted var(--line)}}
.toc-list a{{text-decoration:none}}
.toc-mark{{color:var(--amber);font-size:.76rem;border:1px solid var(--amber);border-radius:999px;padding:0 5px}}
.para-block{{margin:1.25em 0;padding:10px 14px;background:var(--panel);border:1px solid var(--line);border-radius:8px}}
.para-block.kind-overview,.para-block.kind-reference,.para-block.kind-multi-compound,.para-block.kind-polysemy{{border-left:3px solid var(--amber)}}
.para-head{{margin:0 0 .45em;font-size:1.12rem;font-weight:normal;line-height:1.35}}
.para-anchor{{text-decoration:none;font-variant-numeric:tabular-nums;font-weight:bold;color:var(--ink)}}
.para-anchor:hover{{color:var(--blue)}}
.para-block:target{{outline:2px solid var(--blue);outline-offset:2px}}
.apparatus{{background:var(--app);border:1px dashed var(--line);border-radius:6px;padding:7px 10px;margin:0 0 .75em;font-size:.82rem}}
.app-row{{display:flex;flex-wrap:wrap;gap:6px;align-items:center}}
.badge{{display:inline-block;font-size:.76rem;border-radius:999px;padding:1px 8px;border:1px solid currentColor}}
.badge-subtype{{color:var(--green)}}
.badge-overview,.badge-ref{{color:var(--amber)}}
.chip{{text-decoration:none;border:1px solid var(--line);background:var(--panel);color:var(--blue);
border-radius:999px;padding:1px 8px;font-size:.79rem}}
.chip:hover{{border-color:var(--blue)}}
.chip-sub{{color:var(--ink)}}
.chip-lesson{{color:var(--green)}}
.chip-idx{{color:var(--ink2)}}
.ed-note{{margin:.45em 0 0;color:var(--ink2);font-size:.81rem}}
.ex-line{{margin:.35em 0;padding-left:12px;border-left:2px solid var(--line)}}
pre.tree-txt{{background:var(--surface);border:1px solid var(--line);border-radius:6px;padding:8px 10px;
margin:.35em 0;overflow-x:auto;font-family:'Cascadia Mono',Consolas,'DejaVu Sans Mono',monospace;font-size:.83rem;line-height:1.4}}
.tbl-wrap{{overflow-x:auto;margin:.75em 0}}
table{{border-collapse:collapse;width:100%;font-size:.86rem;background:var(--panel)}}
th,td{{border:1px solid var(--line);padding:5px 7px;text-align:left;vertical-align:top}}
th{{background:var(--soft);font-weight:bold}}
.tree-fig{{margin:.8em 0;text-align:center}}
.tree-fig img{{max-width:100%;height:auto;border:1px solid var(--line);border-radius:6px;background:#fff}}
.tree-fig figcaption{{font-size:.82rem;color:var(--ink2);margin-top:.35em}}
.appendix-list{{list-style:none;padding:0;margin:.5em 0 0;display:grid;gap:10px}}
.appendix-list > li{{background:var(--panel);border:1px solid var(--line);border-left:3px solid var(--amber);
border-radius:8px;padding:10px 14px}}
.appendix-list > li:target{{outline:2px solid var(--blue);outline-offset:2px}}
.exp-head{{margin:0 0 .45em;display:flex;gap:8px;flex-wrap:wrap;align-items:center}}
.disc-list{{font-size:.88rem;padding-left:1.25em}}
.foot{{margin-top:2.4em;border-top:1px solid var(--line);padding-top:12px;color:var(--ink2);font-size:.82rem}}
{TOPNAV_CSS}
@media print{{
  nav.top,.filter,details.toc-wrap{{display:none}}
  .para-block,.appendix-list > li{{break-inside:avoid;border-color:#999}}
  body{{background:#fff;color:#000}}
}}
</style>
</head>
<body>
{render_topnav("../", "konspekt")}
<main>
<nav class="top" aria-label="Основные разделы SamasaChakram">
  <a id="nav-wheel" href="../">← колесо (подтипы)</a>
  <a id="nav-paragrafy" href="../paragrafy/">указатель §§</a>
  <a class="current" href="./">конспект §§</a>
  <a id="nav-indexes" href="../samasa-indexes.html">индексы (4/9/58)</a>
  <a href="../uroki/">пять уроков</a>
  <a href="../drumam/samasa_trainer.html">практика Drumam</a>
  <a href="../SAMASA_Leitan_COMPLETE.docx">конспект (DOCX)</a>
</nav>

<h1>Справочно-методический конспект по санскритским самасам</h1>
<p class="sub">Автор основного текста: Э. З. Лейтан · Первоисточник: <code>docs/SAMASA_Leitan_COMPLETE.docx</code> (ADR 0001) · {len(toc_items)} §§ ({n_sub} с подтипами колеса, {n_ov} обзорных/справочных), {table_count} таблиц</p>

<div class="route-box">
  <p><b>Два равноправных маршрута:</b> сейчас открыт вход <b>по параграфам (§)</b>. Переход к <a id="switch-wheel" href="../">подтипам на колесе</a> или в <a id="switch-indexes" href="../samasa-indexes.html">указатель классификации</a> сохраняет текущий параграф (и обратно — с карточки подтипа к его §).</p>
  <p>Краткий компактный список всех якорей: <a id="switch-paragrafy" href="../paragrafy/">указатель §§</a>. Постоянная ссылка на параграф: <code>{PAGES}konspekt/#p-4-1-6</code>.</p>
</div>

<div class="notice">
  <b>Разделение текста и редакционного аппарата:</b> текст параграфов, примеры и все {table_count} таблиц перенесены генератором напрямую из <code>docs/SAMASA_Leitan_COMPLETE.docx</code> без дописывания авторского текста. Блоки «Навигация» с метками обзорных §§ и ссылками на колесо/индекс — редакционный аппарат проекта (<code>samasacakra/para_subtype_map.json</code>). Внешняя сверка и права автора ожидают ответа (<code>D-7</code>).
</div>

<input class="filter" id="q" type="search" placeholder="фильтр по номеру §, названию, слову или подтипу…">

<details class="toc-wrap" open>
  <summary>Оглавление ({len(toc_items)} §§ · обзорные разделы помечены явно)</summary>
  <ul class="toc-list" id="toc">{"".join(toc_html_parts)}</ul>
</details>

<div id="conspectus-body">
{"".join(body_parts)}
</div>

<section id="export-only-appendix" aria-labelledby="export-only-h">
  <h2 class="sec" id="export-only-h">Редакционное приложение · 6 подтипов колеса без отдельного § в COMPLETE.docx</h2>
  <p class="ed-note">Номера § для этих шести подтипов не придумываются (ADR 0001). Ниже указаны точные строки исходного экспорта <code>leitan/leitan-samasa-konspekt-export-15-07-2026.txt</code> и прямые ссылки на колесо и указатель.</p>
  <ul class="appendix-list">{"".join(exp_rows)}</ul>
</section>

<section id="source-discrepancies" aria-labelledby="disc-h">
  <h2 class="sec" id="disc-h">Зафиксированные расхождения источников (ADR 0001)</h2>
  <ul class="disc-list">{disc_rows}</ul>
</section>

<footer class="foot">
  Issue #37 (M2.3) · Сгенерировано <code>samasacakra/build_conspectus.py</code> из
  <code>docs/SAMASA_Leitan_COMPLETE.docx</code> + <code>samasacakra/para_subtype_map.json</code>
  (не править HTML вручную). Источник классификации: конспект Э. З. Лейтан (ADR 0001).
</footer>
</main>
<script>
const ROUTE_MAP = {route_map_json};
function updateRouteLinks(hashVal) {{
  const h = (hashVal || '').replace(/^#/, '');
  const navW = document.getElementById('nav-wheel');
  const navI = document.getElementById('nav-indexes');
  const navP = document.getElementById('nav-paragrafy');
  const swW = document.getElementById('switch-wheel');
  const swI = document.getElementById('switch-indexes');
  const swP = document.getElementById('switch-paragrafy');
  let target = ROUTE_MAP.paraToTarget[h] || '';
  if (!target && h.startsWith('export-')) {{
    const el = document.getElementById(h);
    if (el) target = el.dataset.leaf || '';
  }}
  const wheelHref = target ? '../#k=' + encodeURIComponent(target) : '../';
  const idxHref = target ? '../samasa-indexes.html#tp-' + encodeURIComponent(target) : '../samasa-indexes.html';
  const paraHref = h.startsWith('p-') ? '../paragrafy/#' + h : (h.startsWith('export-') ? '../paragrafy/#' + h : '../paragrafy/');
  [navW, swW].forEach(a => {{ if (a) a.href = wheelHref; }});
  [navI, swI].forEach(a => {{ if (a) a.href = idxHref; }});
  [navP, swP].forEach(a => {{ if (a) a.href = paraHref; }});
}}
function handleHash() {{
  let h = location.hash || '';
  try {{ h = decodeURIComponent(h); }} catch (_) {{ /* ignore malformed escape */ }}
  if (h.startsWith('#k=')) {{
    const key = h.slice(3);
    const mapped = ROUTE_MAP.targetToPara[key];
    if (mapped) {{
      history.replaceState(null, '', '#' + mapped);
      const dest = document.getElementById(mapped);
      if (dest) dest.scrollIntoView();
      updateRouteLinks(mapped);
      return;
    }}
  }}
  updateRouteLinks(h);
}}
window.addEventListener('hashchange', handleHash);
handleHash();

const q = document.getElementById('q');
q.addEventListener('input', () => {{
  const v = q.value.trim().toLowerCase();
  document.querySelectorAll('#toc > li').forEach(li => {{
    li.style.display = !v || li.textContent.toLowerCase().includes(v) ? '' : 'none';
  }});
  document.querySelectorAll('.para-block').forEach(sec => {{
    sec.style.display = !v || sec.textContent.toLowerCase().includes(v) ? '' : 'none';
  }});
  document.querySelectorAll('.appendix-list > li').forEach(li => {{
    li.style.display = !v || li.textContent.toLowerCase().includes(v) ? '' : 'none';
  }});
}});
</script>
</body>
</html>
"""
    return page, len(toc_items), table_count


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build docs/konspekt/index.html from COMPLETE.docx.")
    parser.add_argument("--check", action="store_true", help="verify committed HTML matches fresh build")
    args = parser.parse_args(argv)

    rendered, n_paras, n_tables = build_html()
    if args.check:
        if not os.path.exists(OUT_PATH):
            print(f"FAIL missing {OUT_PATH}", file=sys.stderr)
            return 1
        committed = open(OUT_PATH, encoding="utf-8").read()
        if committed != rendered:
            print("FAIL docs/konspekt/index.html diverged from build_conspectus.py output", file=sys.stderr)
            return 1
        print(f"OK docs/konspekt/index.html byte-identical ({len(rendered.encode('utf-8'))} B, {n_paras} §§, {n_tables} tables)")
        return 0

    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    with open(OUT_PATH, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(rendered)
    print(f"wrote docs/konspekt/index.html — {len(rendered.encode('utf-8')) // 1024} KB; {n_paras} §§, {n_tables} tables")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
