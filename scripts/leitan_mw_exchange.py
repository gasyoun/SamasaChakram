#!/usr/bin/env python3
"""Extract examples from drumam/src/trainer_data.js (trainer TYPE_QUESTIONS)
and drumam/src/drumam.js (KNOWN_SPLITS word -> [first, second] pairs),
map them to (purvapada, uttarapada) stems, and query .cache/mwderivations.sqlite
for ranked slot-mates (top 8 per side, prioritizing reverse_classified=1).
Trainer entries win on compound collisions; KNOWN_SPLITS-only words are
added with comp = "first + second". Canonical words with neither a
trainer entry nor a KNOWN_SPLITS pair stay unmapped until attested-split
tables land (dataset-reuse ch.1).
"""

import html
import json
import re
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TRAINER_DATA = ROOT / "drumam" / "src" / "trainer_data.js"
DRUMAM_JS = ROOT / "drumam" / "src" / "drumam.js"
OVERRIDES_PATH = ROOT / "data" / "leitan_stem_overrides.json"
SQLITE_PATH = ROOT / ".cache" / "mwderivations.sqlite"
DCS_SUMMARY_PATH = ROOT.parent / "VisualDCS" / "dcs_lemma_summary.json"
REPORT_JSON = ROOT / "reports" / "leitan_mw_exchange_report.json"
REPORT_HTML = ROOT / "reports" / "leitan_mw_exchange_report.html"
DRUMAM_MATES_JS = ROOT / "drumam" / "src" / "mw_slot_mates.js"

CAP_PER_SIDE = 8
SUFFIX_BLOCKLIST = {"vat", "tas", "tā", "maya", "tva", "tvam", "ka", "in", "īya", "tara", "tama"}


def parse_trainer_examples(path: Path) -> list[dict]:
    text = path.read_text(encoding="utf-8")
    # Match objects in TYPE_QUESTIONS
    blocks = re.findall(r"\{[^{}]*?compound\s*:\s*'([^']+)'[^{}]*?\}", text, re.DOTALL)
    examples = []
    # Better: iterate over each {...} block containing compound:
    for m in re.finditer(r"\{([^{}]*?compound\s*:\s*'[^']+'[^{}]*?)\}", text, re.DOTALL):
        body = m.group(1)
        comp_m = re.search(r"compound\s*:\s*'([^']+)'", body)
        split_m = re.search(r"comp\s*:\s*'([^']+)'", body)
        type_m = re.search(r"type\s*:\s*'([^']+)'", body)
        para_m = re.search(r"para\s*:\s*'([^']+)'", body)
        if not comp_m or not split_m:
            continue
        examples.append({
            "compound": comp_m.group(1),
            "comp": split_m.group(1),
            "type": type_m.group(1) if type_m else "",
            "para": para_m.group(1) if para_m else "",
        })
    return examples


def parse_known_splits(path: Path) -> list[dict]:
    """KNOWN_SPLITS entries in drumam.js: 'word':['first','second'] pairs."""
    text = path.read_text(encoding="utf-8")
    start = text.find("var KNOWN_SPLITS = {")
    if start < 0:
        return []
    end = text.find("\n};", start)
    block = text[start:end] if end > 0 else text[start:]
    examples = []
    for m in re.finditer(r"'([^']+)'\s*:\s*\[\s*'([^']*)'\s*,\s*'([^']*)'\s*\]", block):
        compound, first, second = m.group(1), m.group(2), m.group(3)
        examples.append({
            "compound": compound,
            "comp": f"{first} + {second}",
            "type": "known-split",
            "para": "",
        })
    return examples


def extract_stems(compound: str, comp_str: str, overrides: dict[str, list[str]]) -> tuple[str, str] | None:
    if compound in overrides:
        pair = overrides[compound]
        return pair[0], pair[1]
    parts = [p.strip() for p in comp_str.split("+")]
    if len(parts) < 2:
        return None
    # Strip parenthetical glosses like "rājan (царь)" -> "rājan"
    clean = []
    for p in parts:
        stem = re.sub(r"\s*\([^)]*\)", "", p).strip()
        stem = stem.strip("-").strip()
        if stem:
            clean.append(stem)
    if len(clean) < 2:
        return None
    return clean[0], clean[-1]


def query_slot_mates(
    conn: sqlite3.Connection, a: str, b: str, rev_set: set[str], dcs_lemmas: dict[str, dict]
) -> dict:
    def dcs_info(norm_child: str) -> tuple[int, int]:
        entry = dcs_lemmas.get(norm_child)
        if not entry:
            return 0, 0
        cnt = entry.get("count") or entry.get("total") or 1
        return 1, int(cnt) if isinstance(cnt, (int, float)) else 1

    # Uttarapada swaps: A + B' where parent = A
    rows_b = conn.execute(
        "SELECT raw_child, norm_child FROM compounds WHERE parent = ?", (a,)
    ).fetchall()
    b_mates = []
    seen_b = set()
    for raw_child, norm_child in rows_b:
        mate = raw_child.lstrip("+")
        if mate == b or mate in seen_b or mate in SUFFIX_BLOCKLIST or "—" in mate:
            continue
        if norm_child not in rev_set:
            continue
        seen_b.add(mate)
        dcs_att, dcs_cnt = dcs_info(norm_child)
        b_mates.append({
            "stem": mate,
            "compound": norm_child,
            "reverse_classified": 1,
            "dcs_attested": dcs_att,
            "dcs_count": dcs_cnt,
        })
    b_mates.sort(key=lambda x: (-x["dcs_attested"], -x["dcs_count"], len(x["stem"]), x["stem"]))

    # Purvapada swaps: A' + B where raw_child = '+' + B
    rows_a = conn.execute(
        "SELECT parent, norm_child FROM compounds WHERE raw_child = ?", (f"+{b}",)
    ).fetchall()
    a_mates = []
    seen_a = set()
    for parent, norm_child in rows_a:
        if parent == a or parent in seen_a or parent in SUFFIX_BLOCKLIST or "—" in parent:
            continue
        if norm_child not in rev_set:
            continue
        seen_a.add(parent)
        dcs_att, dcs_cnt = dcs_info(norm_child)
        a_mates.append({
            "stem": parent,
            "compound": norm_child,
            "reverse_classified": 1,
            "dcs_attested": dcs_att,
            "dcs_count": dcs_cnt,
        })
    a_mates.sort(key=lambda x: (-x["dcs_attested"], -x["dcs_count"], len(x["stem"]), x["stem"]))

    return {
        "purvapada_mates": a_mates[:CAP_PER_SIDE],
        "uttarapada_mates": b_mates[:CAP_PER_SIDE],
        "total_purvapada_mates": len(a_mates),
        "total_uttarapada_mates": len(b_mates),
    }


def render_html(results: list[dict], summary: dict) -> str:
    rows_html = []
    for r in results:
        a_chips = " ".join(
            f"<span class='chip {'rev' if m['reverse_classified'] else ''}'>{html.escape(m['stem'])} <small>({html.escape(m['compound'])})</small></span>"
            for m in r["purvapada_mates"]
        ) or "<span class='none'>—</span>"
        b_chips = " ".join(
            f"<span class='chip {'rev' if m['reverse_classified'] else ''}'>{html.escape(m['stem'])} <small>({html.escape(m['compound'])})</small></span>"
            for m in r["uttarapada_mates"]
        ) or "<span class='none'>—</span>"
        rows_html.append(
            f"<tr>"
            f"<td><b>{html.escape(r['compound'])}</b><br><small>{html.escape(r['type'])} {html.escape(r['para'])}</small></td>"
            f"<td><code>{html.escape(r['purvapada'])}</code> + <code>{html.escape(r['uttarapada'])}</code></td>"
            f"<td>{a_chips}</td>"
            f"<td>{b_chips}</td>"
            f"</tr>"
        )
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Leitan ↔ MWderivations Exchange Report</title>
<style>
  body {{ font-family: system-ui, sans-serif; margin: 24px; color: #1f2937; }}
  .summary {{ background: #f3f4f6; padding: 12px 16px; border-radius: 8px; margin-bottom: 20px; }}
  table {{ border-collapse: collapse; width: 100%; font-size: 14px; }}
  th, td {{ border: 1px solid #e5e7eb; padding: 8px 10px; text-align: left; vertical-align: top; }}
  th {{ background: #f9fafb; }}
  .chip {{ display: inline-block; background: #e5e7eb; border-radius: 4px; padding: 2px 6px; margin: 2px; font-size: 12px; }}
  .chip.rev {{ background: #d1fae5; border: 1px solid #10b981; }}
  .none {{ color: #9ca3af; }}
</style>
</head>
<body>
<h1>Leitan ↔ MWderivations Exchange Report</h1>
<div class="summary">
  <b>Total examples:</b> {summary['total_examples']} ·
  <b>Mapped stems:</b> {summary['mapped_stems']} ·
  <b>With pūrvapada mates:</b> {summary['with_purvapada_mates']} ·
  <b>With uttarapada mates:</b> {summary['with_uttarapada_mates']}
</div>
<table>
  <thead>
    <tr><th>Compound</th><th>Stems (A + B)</th><th>Pūrvapada mates (A' + B)</th><th>Uttarapada mates (A + B')</th></tr>
  </thead>
  <tbody>
    {''.join(rows_html)}
  </tbody>
</table>
</body>
</html>"""


def main() -> None:
    overrides = json.loads(OVERRIDES_PATH.read_text(encoding="utf-8")) if OVERRIDES_PATH.exists() else {}
    dcs_lemmas = {}
    if DCS_SUMMARY_PATH.exists():
        dcs_lemmas = json.loads(DCS_SUMMARY_PATH.read_text(encoding="utf-8")).get("lemmas", {})
    trainer_examples = parse_trainer_examples(TRAINER_DATA)
    seen = {ex["compound"] for ex in trainer_examples}
    known_added = [ex for ex in parse_known_splits(DRUMAM_JS) if ex["compound"] not in seen]
    examples = trainer_examples + known_added

    conn = sqlite3.connect(SQLITE_PATH)
    # Check reverse_classified schema/column
    rev_cols = [r[1] for r in conn.execute("PRAGMA table_info(reverse_classified)").fetchall()]
    rev_col = "norm_child" if "norm_child" in rev_cols else rev_cols[0]
    rev_set = {r[0] for r in conn.execute(f"SELECT {rev_col} FROM reverse_classified").fetchall()}

    results = []
    unmapped = []
    for ex in examples:
        stems = extract_stems(ex["compound"], ex["comp"], overrides)
        if not stems:
            unmapped.append(ex["compound"])
            continue
        a, b = stems
        mates = query_slot_mates(conn, a, b, rev_set, dcs_lemmas)
        results.append({
            **ex,
            "purvapada": a,
            "uttarapada": b,
            **mates,
        })
    conn.close()

    summary = {
        "trainer_examples": len(trainer_examples),
        "known_split_added": len(known_added),
        "total_examples": len(examples),
        "mapped_stems": len(results),
        "unmapped_count": len(unmapped),
        "unmapped": unmapped,
        "with_purvapada_mates": sum(1 for r in results if r["purvapada_mates"]),
        "with_uttarapada_mates": sum(1 for r in results if r["uttarapada_mates"]),
    }

    REPORT_JSON.parent.mkdir(parents=True, exist_ok=True)
    REPORT_JSON.write_text(json.dumps({"summary": summary, "results": results}, ensure_ascii=False, indent=2), encoding="utf-8", newline="\n")
    REPORT_HTML.write_text(render_html(results, summary), encoding="utf-8", newline="\n")

    mates_map = {}
    for r in results:
        if r["purvapada_mates"] or r["uttarapada_mates"]:
            mates_map[r["compound"]] = {
                "a": [[m["stem"], m["compound"]] for m in r["purvapada_mates"]],
                "b": [[m["stem"], m["compound"]] for m in r["uttarapada_mates"]],
            }
    DRUMAM_MATES_JS.write_text(
        "// Auto-generated by scripts/leitan_mw_exchange.py — do not hand-edit\n"
        f"const MW_SLOT_MATES = {json.dumps(mates_map, ensure_ascii=False)};\n",
        encoding="utf-8",
        newline="\n",
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
