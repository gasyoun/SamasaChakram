#!/usr/bin/env python3
"""Build the H8813 assessed-pilot page and teacher readout template.

    python samasacakra/build_assessment.py

Inputs (never hand-edited):
  samasacakra/assessment_data.json   items 1.0.0, rubric 1.0.0, readout template,
                                     teacher-time record, gates
  samasacakra/pilot_data.json        the frequency denominators and the five lessons
  samasacakra/samasacakra-taxonomy.json   the leaf ids every accepted analysis names

Outputs:
  docs/ocenka/index.html            published at /ocenka/ on Pages
  docs/ocenka/readout_template.csv  the teacher's per-attempt ledger (header only —
                                    attempts themselves live in Systema, never here)

check_assessment.py re-renders both in memory and refuses a byte drift.
"""
import json
import os
import sys
from topnav import TOPNAV_CSS, render_topnav

sys.stdout.reconfigure(encoding="utf-8")

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DOCS = os.path.join(ROOT, "docs")
OUT_DIR = os.path.join(DOCS, "ocenka")
PAGE = os.path.join(OUT_DIR, "index.html")
CSV = os.path.join(OUT_DIR, "readout_template.csv")

from build_pilot import CSS, esc

DATA = json.load(open(os.path.join(HERE, "assessment_data.json"), encoding="utf-8"))
META = DATA["meta"]
RUBRIC = DATA["rubric"]
ITEMS = DATA["items"]
READOUT = DATA["teacher_readout"]
TIME = DATA["teacher_time"]
GATES = DATA["gates"]

TIER_RU = {i["tier"]: i["tier_ru"] for i in ITEMS}

EXTRA_CSS = """
.assess{max-width:1080px;margin:0 auto;padding:0 18px 60px}
.verline{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0 22px}
.verline .chip{border:1px solid #c9bda6;border-radius:999px;padding:3px 11px;font-size:.86rem}
table.grid{border-collapse:collapse;width:100%;margin:10px 0 22px;font-size:.94rem}
table.grid th,table.grid td{border:1px solid #d8cfbe;padding:6px 9px;vertical-align:top;text-align:left}
table.grid th{background:#f3eee2}
.item{border:1px solid #d8cfbe;border-radius:10px;padding:16px 18px;margin:0 0 22px;background:#fffdf8}
.item h3{margin:.2em 0 .1em}
.item .sub{color:#6b5f4b;font-size:.9rem;margin-bottom:10px}
.pin{font-family:ui-monospace,Menlo,monospace;font-size:.85rem;background:#f3eee2;padding:2px 6px;border-radius:5px}
.tier{display:inline-block;border-radius:5px;padding:1px 7px;font-size:.8rem;background:#e8e0cf}
.freq{border-left:3px solid #a58b57;padding:4px 10px;margin:8px 0;background:#faf6ec;font-size:.92rem}
.freq.na{border-left-color:#b8543f;background:#fdf1ee}
.crit td:first-child{width:56px;text-align:center;font-weight:700}
.gate td:first-child{font-family:ui-monospace,Menlo,monospace;font-size:.86rem}
.status-unconfirmed{color:#b8543f;font-weight:700}
.warn{border-left:4px solid #b8543f;background:#fdf1ee;padding:10px 14px;border-radius:6px;margin:16px 0}
"""


def head(title):
    return (
        "<!doctype html>\n<html lang=\"ru\">\n<head>\n<meta charset=\"utf-8\">\n"
        "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        f"<title>{esc(title)}</title>\n<style>{CSS}{EXTRA_CSS}{TOPNAV_CSS}</style>\n</head>\n<body>\n"
        f"{render_topnav('../', 'ocenka')}\n"
        "<nav class=\"crumb\"><a href=\"../index.html\">← колесо</a>"
        " · <a href=\"../uroki/index.html\">пять уроков</a>"
        " · <a href=\"../samasa-indexes.html\">указатели</a>"
        " · <a href=\"../chastotnosti/index.html\">частотность</a></nav>\n"
    )


def foot():
    return (
        "<footer class=\"foot\">Источник страницы — "
        "<code>samasacakra/assessment_data.json</code>; сборка "
        "<code>python samasacakra/build_assessment.py</code>, приёмка "
        "<code>python samasacakra/check_assessment.py</code>. "
        "Ручная правка HTML запрещена.</footer>\n</body>\n</html>\n"
    )


def render_rubric():
    out = ["<h2>Рублика <span class=\"pin\">%s@%s</span></h2>" % (esc(RUBRIC["id"]), esc(RUBRIC["version"]))]
    out.append(f"<p>{esc(RUBRIC['partial_credit'])}</p>")
    out.append(f"<p>{esc(RUBRIC['alternate_analysis_rule'])}</p>")
    out.append(f"<p>{esc(RUBRIC['classifier_rule'])}</p>")
    for skill in RUBRIC["skills"]:
        out.append(f"<h3>{esc(skill['ru'])} · 0–{skill['max']}</h3>")
        out.append('<table class="grid crit"><thead><tr><th>Балл</th><th>Что должно быть в ответе</th></tr></thead><tbody>')
        for c in skill["criteria"]:
            out.append(f"<tr><td>{c['points']}</td><td>{esc(c['desc'])}</td></tr>")
        out.append("</tbody></table>")
    out.append(f"<p><strong>Всего</strong> — {RUBRIC['total_max']} баллов, две шкалы не сворачиваются в один балл.</p>")
    out.append(f"<h3>Рулинги</h3><p>{esc(RUBRIC['ruling_path'])}</p>")
    out.append(f"<p>{esc(RUBRIC['transfer_rule'])}</p>")
    return "\n".join(out)


def render_frequency(fr):
    if fr.get("available"):
        head_txt = f"{esc(fr['corpus'])} · тег <span class=\"pin\">{esc(str(fr['tag']))}</span> · {esc(fr['label'])}"
        if fr.get("kind") == "share":
            body = (f"<strong>{fr['count']:,}</strong> · <strong>{fr['pct']}%</strong>"
                    .replace(",", " "))
        else:
            body = f"<strong>{esc(fr['value_text'])}</strong> — оценка, не измеренная доля"
        extra = ""
        if fr.get("covers"):
            extra = f"<div><em>{esc(fr['covers'])}</em></div>"
        return (f"<div class=\"freq\"><div>{head_txt}</div><div>{body}</div>"
                f"<div>Знаменатель: {esc(fr['denominator'])}</div>{extra}</div>")
    return (f"<div class=\"freq na\"><div>{esc(fr['label'])} — <strong>сопоставимой доли нет</strong></div>"
            f"<div>{esc(fr['denominator'])}</div></div>")


def render_item(item):
    out = [f"<section class=\"item\" id=\"{esc(item['id'].lower())}\">"]
    out.append(f"<h3>{esc(item['code'])}. {esc(item['title'])}</h3>")
    out.append(f"<div class=\"sub\"><span class=\"tier\">{esc(item['tier_ru'])}</span> · "
               f"<span class=\"vig\">{esc(item['form'])}</span> · {esc(item['deva'])}</div>")
    out.append("<table class=\"grid\"><tbody>")
    out.append(f"<tr><th>Источник и редакция</th><td>{esc(item['source']['edition'])}</td></tr>")
    out.append(f"<tr><th>Точное место</th><td>{esc(item['source']['locator'])}</td></tr>")
    out.append(f"<tr><th>Идентификатор употребления</th><td><span class=\"pin\">{esc(item['source']['occurrence_id'])}</span></td></tr>")
    out.append(f"<tr><th>Зафиксировано в</th><td><span class=\"pin\">{esc(item['source']['pinned_in'])}</span></td></tr>")
    out.append(f"<tr><th>Ссылка Systema</th><td><span class=\"pin\">{esc(item['systema_ref'])}</span></td></tr>")
    out.append(f"<tr><th>Контекст ({esc(item['context']['kind'])})</th><td>{esc(item['context']['text'])}<div><em>{esc(item['context']['note'])}</em></div></td></tr>")
    if item.get("lesson"):
        out.append(f"<tr><th>Урок</th><td><a href=\"../uroki/{esc(item['lesson_slug'])}.html\">урок {item['lesson']}</a></td></tr>")
    out.append("</tbody></table>")

    out.append("<h4>Принятые разборы</h4>")
    out.append("<table class=\"grid\"><thead><tr><th>id</th><th>Класс</th><th>Виграха</th><th>Формула и её источник</th><th>Узел</th></tr></thead><tbody>")
    for a in item["accepted"]:
        formula = esc(a["formula"])
        if a.get("formula_ref"):
            formula += f"<div><em>{esc(a['formula_ref'])}</em></div>"
        note = f"<div><em>{esc(a['note'])}</em></div>" if a.get("note") else ""
        out.append(f"<tr><td><span class=\"pin\">{esc(a['id'])}</span></td>"
                   f"<td>{esc(a['class_label'])}<div><span class=\"pin\">{esc(a['class_leaf'])}</span></div></td>"
                   f"<td><span class=\"vig\">{esc(a['vigraha'])}</span><div>«{esc(a['gloss'])}»</div></td>"
                   f"<td>{formula}</td><td>{esc(a['node'])}{note}</td></tr>")
    out.append("</tbody></table>")
    if item.get("alternates"):
        out.append("<h4>Альтернативы, ждущие рулинга</h4><ul>")
        for alt in item["alternates"]:
            out.append(f"<li>{esc(alt)}</li>")
        out.append("</ul>")
    out.append("<h4>Частотная справка (необязательна, до сдачи)</h4>")
    out.append(render_frequency(item["frequency"]))
    out.append("</section>")
    return "\n".join(out)


def render_readout():
    out = ["<h2>Протокол преподавателя <span class=\"pin\">%s@%s</span></h2>" % (esc(READOUT["version"]), esc(META["version"]))]
    out.append(f"<p>{esc(READOUT['purpose'])}</p>")
    out.append('<table class="grid"><thead><tr><th>Поле</th><th>Что записывается</th></tr></thead><tbody>')
    for c in READOUT["columns"]:
        out.append(f"<tr><td><span class=\"pin\">{esc(c['id'])}</span></td><td>{esc(c['ru'])}</td></tr>")
    out.append("</tbody></table>")
    out.append(f"<p>{esc(READOUT['preserved'])} {esc(READOUT['deidentified'])}</p>")
    out.append("<p>Пустой бланк: <a href=\"readout_template.csv\"><code>readout_template.csv</code></a> — "
               "только заголовок; попытки ведутся в Systema, не здесь.</p>")
    return "\n".join(out)


def render_time():
    state = "НЕ ПОДТВЕРЖДЕНО" if TIME["status"] != "confirmed" else "подтверждено"
    out = ["<h2>Время преподавателя <span class=\"pin\">%s@%s</span></h2>" % (esc(TIME["version"]), esc(META["version"]))]
    out.append(f"<p class=\"status-unconfirmed\">Статус: {esc(state)}</p>")
    out.append(f"<p>{esc(TIME['rule'])}</p>")
    out.append("<table class=\"grid\"><thead><tr><th>Вид работы</th><th>План, ч</th><th>Факт, ч</th><th>Подтверждено</th></tr></thead><tbody>")
    for f in TIME["fields"]:
        plan = "—" if f["planned_h"] is None else str(f["planned_h"])
        used = "—" if f["used_h"] is None else str(f["used_h"])
        conf = "да" if f["confirmed"] else "нет"
        out.append(f"<tr><td>{esc(f['ru'])}</td><td>{esc(plan)}</td><td>{esc(used)}</td><td>{esc(conf)}</td></tr>")
    out.append("</tbody></table>")
    return "\n".join(out)


def render_gates():
    out = ["<h2>Открытые условия</h2>"]
    out.append('<table class="grid gate"><thead><tr><th>id</th><th>Условие</th><th>Статус</th><th>Что блокирует</th><th>Следующий шаг</th></tr></thead><tbody>')
    for g in GATES:
        out.append(f"<tr><td>{esc(g['id'])}</td><td>{esc(g['ru'])}</td><td>{esc(g['status'])}</td>"
                   f"<td>{esc(g['blocks'])}</td><td>{esc(g['next_step'])}</td></tr>")
    out.append("</tbody></table>")
    out.append(f"<p><strong>Следующий повод сверить:</strong> {esc(DATA['next_review_trigger'])}</p>")
    return "\n".join(out)


def build():
    title = "Оцениваемый пилот: разбор и виграха — набор %s" % META["version"]
    parts = [head(title)]
    parts.append("<main class=\"assess\">")
    parts.append("<h1>Оцениваемый пилот: разбор самасы и виграха</h1>")
    parts.append("<div class=\"verline\">"
                 f"<span class=\"chip\">набор {esc(META['version'])}</span>"
                 f"<span class=\"chip\">рублика {esc(RUBRIC['version'])}</span>"
                 f"<span class=\"chip\">протокол {esc(READOUT['version'])}</span>"
                 f"<span class=\"chip\">создано {esc(META['created'])}</span>"
                 f"<span class=\"chip\">{esc(META['handoff'])}</span>"
                 "</div>")
    parts.append(f"<div class=\"warn\"><strong>Статус:</strong> {esc(META['status'])}. "
                 f"Оценки выставляет только преподаватель по утверждённому эталону; "
                 f"пока эталон и время не подтверждены, страница — не действующая шкала, а предъявленный набор.</div>")
    parts.append(f"<p>{esc(META['owner_split'])}</p>")
    parts.append("<h2>Состав</h2><p>Три задания из утверждённого объёма пяти уроков — простой, вложенный и "
                 "зависящий от контекста случай — и одно невиданное задание на перенос той же рубликой. "
                 "Рубрика общая: членение/класс и виграха считаются раздельно, с частичным баллом.</p>")
    parts.append("<table class=\"grid\"><thead><tr><th>Задание</th><th>Тип</th><th>Форма</th><th>Класс</th><th>Частотность</th></tr></thead><tbody>")
    for it in ITEMS:
        cls = "; ".join(a["class_label"] for a in it["accepted"])
        fr = it["frequency"]
        frtxt = f"{fr['tag']} · {fr['pct']}%" if fr.get("available") and fr.get("kind") == "share" else (
            f"{fr['tag']} · {fr['value_text']}" if fr.get("available") else "нет сопоставимой доли")
        parts.append(f"<tr><td><a href=\"#{esc(it['id'].lower())}\">{esc(it['code'])}</a></td>"
                     f"<td>{esc(it['tier_ru'])}</td><td><span class=\"vig\">{esc(it['form'])}</span></td>"
                     f"<td>{esc(cls)}</td><td>{esc(frtxt)}</td></tr>")
    parts.append("</tbody></table>")
    parts.append("<h2>Задания</h2>")
    for it in ITEMS:
        parts.append(render_item(it))
    parts.append(render_rubric())
    parts.append(render_readout())
    parts.append(render_time())
    parts.append(render_gates())
    parts.append("</main>")
    parts.append(foot())
    return "\n".join(parts)


def build_csv():
    header = [c["id"] for c in READOUT["columns"]]
    return ",".join(header) + "\n"


def write_all():
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(PAGE, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(build())
    with open(CSV, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(build_csv())


if __name__ == "__main__":
    write_all()
    print("written:", os.path.relpath(PAGE, ROOT), os.path.relpath(CSV, ROOT))
