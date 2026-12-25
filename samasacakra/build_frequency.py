#!/usr/bin/env python3
"""Build the H8606 standalone compound-frequency page.

    python samasacakra/build_frequency.py

Inputs (never hand-edited HTML):
  samasacakra/pilot_data.json      the five measured table-5 shares, the § 14
                                   estimates, the bands and this page's config
  docs/SAMASA_KNOWLEDGE_HUB.md     the other sources, their limits and evidence

Output:
  docs/chastotnosti/index.html     published at /chastotnosti/ on Pages

The page carries no number bank of its own: every share, count and estimate is
read from pilot_data.json, and every "other source" row is read out of the hub.
check_frequency.py re-renders in memory and refuses a byte drift.
"""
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
PAGE = os.path.join(DOCS, "chastotnosti", "index.html")
HUB = os.path.join(DOCS, "SAMASA_KNOWLEDGE_HUB.md")
ADR2 = "adr/0002-corpus-frequency-and-wheel-labels.md"
ADR3 = "adr/0003-corpus-share-band-scale.md"
PILOT_SOURCE = "https://github.com/gasyoun/SamasaChakram/blob/main/samasacakra/pilot_data.json"

from build_pilot import CSS, PAGES, esc

PILOT = json.load(open(os.path.join(HERE, "pilot_data.json"), encoding="utf-8"))
TAX = json.load(open(os.path.join(HERE, "samasacakra-taxonomy.json"), encoding="utf-8"))
FREQ = PILOT["frequency"]
CFG = FREQ["page"]
ENTRIES = FREQ["entries"]
CORPUS = json.load(open(os.path.join(HERE, "corpus_population.json"), encoding="utf-8"))
LEAF_IDS = {f'{c["id"]}--{f["id"]}--{l["id"]}'
            for c in TAX["classes"] for f in c["families"] for l in f["leaves"]}

EXTRA_CSS = """
h2{border-top:2px solid var(--line);padding-top:.8em;margin-top:2em}
table{border-collapse:collapse;width:100%;font-size:.92rem;margin:0 0 14px}
caption{text-align:left;color:var(--ink2);font-size:.86rem;padding:0 0 6px}
th,td{border-bottom:1px solid var(--line);padding:7px 8px;text-align:left;vertical-align:top}
th{font-weight:normal;color:var(--ink2);border-bottom:1px solid var(--ink2)}
td.num{font-variant-numeric:tabular-nums;white-space:nowrap}
td.src,td.lim{color:var(--ink2);font-size:.86rem}
.band{white-space:nowrap}
.no-type{color:var(--ink2)}
code{font-family:'Cascadia Mono',Consolas,'DejaVu Sans Mono',monospace;font-size:.9em}
.lorenz-fig{margin:18px 0 14px;padding:12px 14px;border:1px solid var(--line);border-radius:6px;background:var(--bg,#fff)}
.lorenz-fig svg{display:block;width:100%;height:auto;max-width:680px;font-family:inherit}
.lorenz-fig figcaption{margin-top:8px;color:var(--ink2);font-size:.86rem;line-height:1.45}
"""


def fmt_count(n):
    return f"{n:,}".replace(",", " ")


def fmt_pct(p):
    return f"{p:.2f}".rstrip("0").rstrip(".").replace(".", ",")


def band_label(bid):
    return next((b["label"] for b in FREQ["bands"] if b["id"] == bid), bid)


def inline(md):
    """Render inline Markdown from the hub (links, code, bold) as HTML."""
    out, pos = [], 0
    for m in re.finditer(r"\[([^\]]+)\]\(([^)]+)\)", md):
        out.append(html.escape(md[pos:m.start()], quote=False))
        out.append(f'<a href="{html.escape(m.group(2), quote=True)}">'
                   f'{html.escape(m.group(1), quote=False)}</a>')
        pos = m.end()
    out.append(html.escape(md[pos:], quote=False))
    s = "".join(out)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", s)
    return s


def hub_rows(text):
    """All Markdown table rows of the hub, as lists of cells."""
    rows, cur = [], []
    for line in text.splitlines() + [""]:
        if line.lstrip().startswith("|"):
            cur.append(line)
            continue
        if len(cur) >= 2:
            for ln in cur:
                cells = [c.strip() for c in ln.strip().strip("|").split("|")]
                if all(re.fullmatch(r":?-{2,}:?", c) for c in cells):
                    continue
                rows.append(cells)
        cur = []
    return rows


def hub_bullet(lines, needle):
    """The whole bullet/numbered item containing `needle`, without its marker."""
    for i, line in enumerate(lines):
        if needle not in line:
            continue
        start = i
        while start > 0 and not re.match(r"^(?:\d+\.|- )", lines[start]):
            start -= 1
        end = i + 1
        while (end < len(lines) and lines[end].strip()
               and not re.match(r"^(?:\d+\.|- |#{1,3} )", lines[end])):
            end += 1
        block = " ".join(x.strip() for x in lines[start:end])
        return re.sub(r"^(?:\d+\.|- )\s*", "", block)
    raise SystemExit(f"HUB_NEEDLE_MISSING: {needle}")


def other_source_rows(hub_text):
    lines = hub_text.splitlines()
    rows = hub_rows(hub_text)
    out = []
    for src in CFG["other_sources"]:
        if src["kind"] == "row":
            match = [r for r in rows if r and r[0] == src["hub_row"]]
            if not match:
                raise SystemExit(f"HUB_ROW_MISSING: {src['hub_row']}")
            cells = match[0]
            gives = cells[1] if len(cells) > 1 else ""
            limit = cells[2] if len(cells) > 2 else ""
            evidence = cells[3] if len(cells) > 3 else ""
            if src.get("hub_anchor") and src["hub_anchor"] not in gives:
                raise SystemExit(f"HUB_ANCHOR_DRIFT: {src['id']} {src['hub_anchor']}")
        else:
            gives = hub_bullet(lines, src["hub_needle"])
            limit = ""
            evidence = ""
        tag = ("метка типа есть" if src["type_label"]
               else '<span class="no-type">метки типа нет</span>')
        out.append(
            f'<tr><td>{inline(src["label"])}</td>'
            f'<td>{inline(gives)}'
            f'{("<br><span class=src>Ограничение: " + inline(limit) + "</span>") if limit else ""}</td>'
            f'<td>{tag}</td><td class="src">{inline(evidence) if evidence else "—"}</td></tr>')
    return "\n".join(out)


def _gini_values(values):
    """Exact Gini coefficient over positive values (matches eval_samasachakram._gini)."""
    n = len(values)
    total = sum(values)
    if n == 0 or total == 0:
        return 0.0
    s = sorted(values)
    weighted = sum((i + 1) * v for i, v in enumerate(s))
    return (2.0 * weighted) / (n * total) - (n + 1) / n


def render_lorenz_figure(shares):
    """Render deterministic SC-H5 Pareto/Lorenz step-curve SVG over all 58 leaves.

    Reads only certified Table-5 shares from `pilot_data.json` (never
    `top1000_typed.tsv` subtype labels and never measured tag codes outside
    the `#measured` table — keeping check_frequency.py's scope canary green).
    The 53 uncertified leaves are shaded explicitly as unmeasured mass
    (ADR 0002), NOT padded as zeros inside the Gini calculation.
    """
    total_leaves = len(LEAF_IDS)
    ordered = sorted(shares, key=lambda e: (-e["count"], e["rank"]))
    counts = [float(e["count"]) for e in ordered]
    total_count = int(sum(counts))
    certified = len(ordered)
    uncertified = max(0, total_leaves - certified)
    gini = _gini_values(counts)

    # SVG plot geometry (viewBox 680x270)
    w, h = 680, 270
    ml, mr, mt, mb = 52, 20, 26, 46
    pw = w - ml - mr
    ph = h - mt - mb

    def x_pos(rank):
        return ml + (rank / total_leaves) * pw

    def y_pos(frac):
        return mt + (1.0 - frac) * ph

    step_w = pw / total_leaves
    parts = [
        (
            f'<svg viewBox="0 0 {w} {h}" role="img" '
            f'aria-label="Кривая концентрации (Парето / Лоренц) по {total_leaves} листьям: '
            f'{certified} сертифицированных долей таблицы 5 (N = {fmt_count(total_count)}), '
            f'{uncertified} без сертифицированной доли">'
        ),
        # Shaded uncertified tail (ranks 6..58)
        (
            f'<rect x="{x_pos(certified):.1f}" y="{mt}" '
            f'width="{pw - (x_pos(certified) - ml):.1f}" height="{ph}" '
            'fill="var(--line)" fill-opacity="0.28"/>'
        ),
        # Horizontal gridlines at 0%, 25%, 50%, 75%, 100%
    ]
    for pct in (0, 25, 50, 75, 100):
        yy = y_pos(pct / 100.0)
        dash = ' stroke-dasharray="3 3"' if 0 < pct < 100 else ""
        parts.append(
            f'<line x1="{ml}" y1="{yy:.1f}" x2="{ml + pw}" y2="{yy:.1f}" '
            f'stroke="var(--line)" stroke-width="1"{dash}/>'
        )
        parts.append(
            f'<text x="{ml - 8}" y="{yy + 4:.1f}" text-anchor="end" '
            f'font-size="11" fill="var(--ink2)">{pct}%</text>'
        )

    # Individual-share Pareto bars + cumulative step curve for certified leaves
    cum = 0.0
    curve_pts = [f"{ml:.1f},{y_pos(0.0):.1f}"]
    dots = []
    for i, e in enumerate(ordered, start=1):
        frac = e["count"] / total_count
        cum += frac
        bx = x_pos(i - 1)
        by = y_pos(frac)
        bh = mt + ph - by
        parts.append(
            f'<rect x="{bx + 0.6:.1f}" y="{by:.1f}" width="{max(step_w - 1.2, 2.0):.1f}" '
            f'height="{bh:.1f}" fill="var(--ink2)" fill-opacity="0.38">'
            f'<title>Ранг {i}: {fmt_count(e["count"])} '
            f'({fmt_pct(frac * 100)}% от сертифицированных; '
            f'накоплено {fmt_pct(cum * 100)}%)</title></rect>'
        )
        cx_left = x_pos(i - 1)
        cx_right = x_pos(i)
        cy = y_pos(cum)
        curve_pts.append(f"{cx_left:.1f},{cy:.1f}")
        curve_pts.append(f"{cx_right:.1f},{cy:.1f}")
        dots.append(
            f'<circle cx="{cx_right:.1f}" cy="{cy:.1f}" r="3.2" fill="var(--ink)">'
            f'<title>Ранг {i}: накоплено {fmt_pct(cum * 100)}%</title></circle>'
        )

    # Certified solid step-curve + uncertified dashed plateau at 100%
    parts.append(
        f'<polyline points="{" ".join(curve_pts)}" fill="none" '
        'stroke="var(--ink)" stroke-width="2.2" stroke-linejoin="round"/>'
    )
    parts.append(
        f'<line x1="{x_pos(certified):.1f}" y1="{y_pos(1.0):.1f}" '
        f'x2="{x_pos(total_leaves):.1f}" y2="{y_pos(1.0):.1f}" '
        'stroke="var(--ink2)" stroke-width="1.8" stroke-dasharray="6 4"/>'
    )
    parts.append(
        f'<line x1="{x_pos(certified):.1f}" y1="{mt}" '
        f'x2="{x_pos(certified):.1f}" y2="{mt + ph}" '
        'stroke="var(--ink2)" stroke-width="1" stroke-dasharray="3 3"/>'
    )
    parts.extend(dots)

    # X-axis ticks (1, 5, 10, 20, 30, 40, 50, 58)
    for rk in (1, 5, 10, 20, 30, 40, 50, total_leaves):
        xx = x_pos(rk)
        parts.append(
            f'<line x1="{xx:.1f}" y1="{mt + ph}" x2="{xx:.1f}" y2="{mt + ph + 5}" '
            'stroke="var(--ink2)" stroke-width="1"/>'
        )
        parts.append(
            f'<text x="{xx:.1f}" y="{mt + ph + 19}" text-anchor="middle" '
            f'font-size="11" fill="var(--ink2)">{rk}</text>'
        )

    # Annotations (no measured tag codes — scope canary safe)
    mid_tail = (x_pos(certified) + x_pos(total_leaves)) / 2.0
    parts.append(
        f'<text x="{mid_tail:.1f}" y="{mt + ph * 0.48:.1f}" text-anchor="middle" '
        f'font-size="12" fill="var(--ink2)">{uncertified} листьев без сертифицированной доли</text>'
    )
    parts.append(
        f'<text x="{mid_tail:.1f}" y="{mt + ph * 0.57:.1f}" text-anchor="middle" '
        'font-size="11" fill="var(--ink2)">плато 100% (ADR 0002 — не нули в Gini)</text>'
    )
    parts.append(
        f'<text x="{x_pos(certified) + 6:.1f}" y="{mt + 16}" text-anchor="start" '
        f'font-size="11" fill="var(--ink)">ранги 1–{certified}: 100% '
        f'(N = {fmt_count(total_count)})</text>'
    )
    parts.append(
        f'<text x="{ml + pw / 2.0:.1f}" y="{h - 8}" text-anchor="middle" '
        f'font-size="11" fill="var(--ink2)">Ранг листа колеса самас (1–{total_leaves})</text>'
    )
    parts.append(
        f'<text x="{ml}" y="15" text-anchor="start" font-size="11" '
        'fill="var(--ink2)">Столбцы: доля листа · линия: накопленная доля (Парето / Лоренц)</text>'
    )
    parts.append("</svg>")

    gini_ru = f"{gini:.4f}".replace(".", ",")
    report_url = (
        "https://github.com/gasyoun/SamasaChakram/blob/main/"
        "reports/SC_H5_CORPUS_GINI_PARETO_2026-12-16.md"
    )
    return (
        '<figure id="lorenz-58" class="lorenz-fig">'
        + "".join(parts)
        + f'<figcaption><b>Кривая концентрации (Парето / Лоренц) по {total_leaves} листьям:</b> '
        f'{certified}/{total_leaves} сертифицированных долей таблицы 5 '
        f'(<code>N = {fmt_count(total_count)}</code>, '
        f'<code>G = {gini_ru}</code> только над сертифицированными долями без zero-padding; '
        f'{uncertified} листьев без измеренной доли удерживают плато 100% по '
        f'<a href="../adr/0002-corpus-frequency-and-wheel-labels.md">ADR 0002</a>). '
        f'Метки из <code>top1000_typed.tsv</code> не используются. '
        f'Подробный отчёт: <a href="{report_url}">SC_H5_CORPUS_GINI_PARETO_2026-12-16.md</a>.'
        '</figcaption></figure>'
    )


def render_page():
    hub_text = open(HUB, encoding="utf-8").read()
    shares = [e for e in ENTRIES if e["kind"] == "share"]
    estimates = [e for e in ENTRIES if e["kind"] == "estimate"]
    ranked = sorted(shares, key=lambda e: -e["pct"])

    nav = (f'<nav><a href="{PAGES}">← колесо</a>'
           f'<a href="../adr/0002-corpus-frequency-and-wheel-labels.md">ADR 0002 · точная метка</a>'
           f'<a href="../adr/0003-corpus-share-band-scale.md">ADR 0003 · полосы</a>'
           f'<a href="../SAMASA_KNOWLEDGE_HUB.md">хаб знаний</a>'
           f'<a href="../paragrafy/">указатель §</a>'
           f'<a href="../uroki/">пять уроков</a></nav>')

    share_rows = "\n".join(
        f'<tr><td><b>{esc(e["tag"])}</b></td><td>{esc(e["label"])}</td>'
        f'<td class="num">{fmt_count(e["count"])}</td>'
        f'<td class="num">{fmt_pct(e["pct"])}%</td>'
        f'<td class="band">{esc(band_label(e["band"]))}</td>'
        f'<td class="num">{e["rank"]} из {len(ranked)}</td>'
        f'<td><a href="{PAGES}#k={e["target"]}">карточка на колесе</a>'
        f'<br><span class="src">{esc(e["source_text"])}</span></td></tr>'
        for e in ranked)

    band_rows = "\n".join(
        f'<tr><td class="band">{esc(b["label"])}</td><td>{esc(b["test"])}</td></tr>'
        for b in FREQ["bands"])

    est_rows = "\n".join(
        f'<tr><td><b>{esc(e["tag"])}</b></td><td>{esc(e["label"])}</td>'
        f'<td class="num">{esc(e["value_text"])}</td>'
        f'<td class="src">{esc(e["source_text"])}<br>{esc(e["note"])}</td></tr>'
        for e in estimates)

    dis = hub_bullet(hub_text.splitlines(), CFG["dissertation"]["hub_needle"])
    unknown = "\n".join(f'<li>{esc(t)}</li>' for t in CFG["unknown"])

    cp = CORPUS["population"]
    hist = cp["member_count_histogram"]
    hist_rows = "\n".join(
        f'<tr><td>{esc(label)}</td><td class="num">{fmt_count(hist[key])}</td>'
        f'<td class="num">{fmt_pct(hist[key] / cp["n_distinct"] * 100.0)}%</td></tr>'
        for key, label in (("1", "1 член"), ("2", "2 члена"), ("3", "3 члена"), ("4_plus", "4+ членов")))
    corpus_rows = "\n".join([
        f'<tr><td>Различных форм (строк файла)</td><td class="num">{fmt_count(cp["n_distinct"])}</td></tr>',
        f'<tr><td>Различных форм после дедупликации поверхности</td><td class="num">{fmt_count(cp["distinct_forms_deduped"])}</td></tr>',
        f'<tr><td>Суммарная корпусная встречаемость</td><td class="num">{fmt_count(cp["total_occurrences"])}</td></tr>',
        f'<tr><td>Джини по формам (Лоренц популяции)</td><td class="num">{fmt_pct(cp["form_gini"] * 100.0)}% <span class="src">(G = {cp["form_gini"]})</span></td></tr>',
        f'<tr><td>Доля топ-дециля форм по встречаемости</td><td class="num">{fmt_pct(cp["top_decile_share_pct"])}%</td></tr>',
        f'<tr><td>Гапаксы (форма встречается 1 раз)</td><td class="num">{fmt_count(cp["forms_with_single_occurrence"])} <span class="src">({fmt_pct(cp["forms_with_single_occurrence"] / cp["n_distinct"] * 100.0)}%)</span></td></tr>',
        f'<tr><td>Самая частотная форма</td><td class="num">{fmt_count(cp["top_form"]["count"])}</td></tr>',
    ])

    return f"""<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(CFG["title"])} — SamasaChakram</title>
<meta name="description" content="Отдельная страница по частотности сложных слов: измеренные доли таблицы 5, полосы ADR 0003, оценки § 14 и честный перечень лакун.">
<style>{CSS}{EXTRA_CSS}{TOPNAV_CSS}</style>
</head>
<body>
{render_topnav("../", "chastotnosti")}
<main>
{nav}
<h1>{esc(CFG["title"])}</h1>
<p class="sub">Всё, что в поместье измерено по частотности самас, и явная граница измеренного.
Числа не набраны рукой: доли, счётчики и оценки читаются из
<a href="{PILOT_SOURCE}">pilot_data.json</a>, другие источники — из
<a href="../SAMASA_KNOWLEDGE_HUB.md">хаба знаний</a>.</p>

<section id="measured">
<h2>Измеренные доли — таблица 5 Kulkarni &amp; Kumar</h2>
<p class="lede">{esc(FREQ["denominator"])}</p>
<table>
<caption>Пять меток с измеренной долей. Ранг — место среди этих пяти меток, не среди 58 подтипов.</caption>
<thead><tr><th>Метка</th><th>Тип</th><th>Счётчик</th><th>Доля</th><th>Полоса</th><th>Ранг</th><th>Источник и карточка</th></tr></thead>
<tbody>
{share_rows}
</tbody>
</table>
<p>{esc(FREQ["band_note"])}</p>
<table>
<caption>Полосы частотной шкалы — {esc(band_label("gte20"))} … {esc(band_label("none"))}.</caption>
<thead><tr><th>Полоса</th><th>Условие</th></tr></thead>
<tbody>
{band_rows}
</tbody>
</table>
<p class="src">Правило точного совпадения метки с лепестком:
<a href="../adr/0002-corpus-frequency-and-wheel-labels.md">ADR 0002</a>.
Четыре полосы вместо прежней шкалы:
<a href="../adr/0003-corpus-share-band-scale.md">ADR 0003</a>.
Колесо и эта страница сверяются одним чеком
(<code>samasacakra/check_frequency.py</code>).</p>
</section>

<section id="corpus-population">
<h2>Корпусная популяция компаундов — Лоренц/Парето (SC-H5, юнит A3)</h2>
<p class="lede">{esc(CORPUS["source"]["dataset"])} — источник из реестра kosha
(<code>{esc(CORPUS["source"]["kosha_id"])}</code>, {esc(CORPUS["source"]["license"])}).
Это популяция компаундов-имён собственных: общая таблица встречаемости компаундов
отсутствует вверх по потоку (cmps.csv даёт 401 478 разборов без частот), а
полепестковое отображение всех 58 листьев держит фенс классификации
(0/1000 zero-shot) — обе границы записаны явно, нулями они не заполняются.</p>
<table>
<caption>Агрегаты пересчитываются скриптом <code>scripts/build_corpus_population.py</code> из
gitignored-зеркала; sha256 источника: <code>{esc(CORPUS["source"]["sha256"][:16])}…</code></caption>
<thead><tr><th>Показатель</th><th>Значение</th></tr></thead>
<tbody>
{corpus_rows}
</tbody>
</table>
<table>
<caption>Гистограмма по числу членов (рядов файла; строка может дублировать поверхность —
дедупликация выше).</caption>
<thead><tr><th>Членов</th><th>Рядов</th><th>Доля рядов</th></tr></thead>
<tbody>
{hist_rows}
</tbody>
</table>
<p class="src">{esc(CORPUS["scope_note"])}</p>
{render_lorenz_figure(shares)}
</section>

<section id="estimates">
<h2>Оценки конспекта § 14 — отдельно и без полосы</h2>
<p class="lede">{esc(FREQ["second_source"])} {esc(FREQ["estimate_note"])}</p>
<table>
<caption>Оценки источника. Не измеренные доли: полоса, цвет и корпусный ранг к ним не применяются.</caption>
<thead><tr><th>Метка</th><th>Тип</th><th>Оценка</th><th>Что напечатано в источнике</th></tr></thead>
<tbody>
{est_rows}
</tbody>
</table>
</section>

<section id="sources">
<h2>Другие источники и их ограничения</h2>
<p class="lede">Строки ниже прочитаны из таблиц и пунктов
<a href="../SAMASA_KNOWLEDGE_HUB.md">хаба знаний</a>: число без метки типа
не превращается в долю типа.</p>
<table>
<caption>Что у нас есть, чем это ограничено и есть ли метка типа самасы.</caption>
<thead><tr><th>Источник</th><th>Что даёт и ограничение</th><th>Метка типа</th><th>Доказательство</th></tr></thead>
<tbody>
{other_source_rows(hub_text)}
<tr><td>Диссертация Preeti Patel</td><td>{inline(dis)}</td>
<td><span class="no-type">метки типа для колеса нет</span></td><td class="src">—</td></tr>
</tbody>
</table>
</section>

<section id="unknown">
<h2>Чего мы НЕ знаем</h2>
<ul>
{unknown}
</ul>
</section>

<div class="foot">Страница H8606 · собрано <code>samasacakra/build_frequency.py</code>
из <code>pilot_data.json</code> и <code>docs/SAMASA_KNOWLEDGE_HUB.md</code> —
правьте данные, а не этот файл.</div>
</main>
</body>
</html>
"""


def main():
    text = render_page()
    os.makedirs(os.path.dirname(PAGE), exist_ok=True)
    with open(PAGE, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    shares = [e for e in ENTRIES if e["kind"] == "share"]
    print(f"wrote docs/chastotnosti/index.html — {len(shares)} shares, "
          f"{len([e for e in ENTRIES if e['kind'] == 'estimate'])} estimates, "
          f"{len(CFG['other_sources'])} other sources")
    return 0


if __name__ == "__main__":
    sys.exit(main())
