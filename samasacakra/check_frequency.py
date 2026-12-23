#!/usr/bin/env python3
"""Acceptance checks for the H8606 compound-frequency page.

    python samasacakra/check_frequency.py            # exit 0 = all checks pass
    python samasacakra/check_frequency.py -v         # print every check
    python samasacakra/check_frequency.py --selftest # mutations must be rejected

Fail-closed: any FAIL exits 1. The checks re-derive every number on the page
from pilot_data.json and the hub, verify the page agrees with the wheel's
frequency layer, verify the links, and re-render in memory to prove a byte
identical canary (no hand-edited number can survive).

H8752 adds the structural frequency canary: the measured table is parsed back
into `tag -> (count, share, source, denominator)` rows, the tag set must equal
pilot_data.json exactly (no missing, no extra, no duplicate), every displayed
number must re-parse to the pilot_data number (thin spaces, decimal comma and
`%` are the display format, not a second number bank), a measured tag may not
be displayed outside its own row, estimates stay a separate set with no band
and no rank, and two on-disk generator runs must produce a byte-identical page.
`--selftest` replays the checks over mutated pages (wrong share, extra row,
missing row, estimate carrying a band) and over an unmutated control: every
mutation must be refused, the control must pass.
"""
import html
import json
import os
import re
import shutil
import sys
import tempfile
from decimal import Decimal
from urllib.parse import unquote, urlsplit

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DOCS = os.path.join(ROOT, "docs")
PAGE = os.path.join(DOCS, "chastotnosti", "index.html")
HUB = os.path.join(DOCS, "SAMASA_KNOWLEDGE_HUB.md")
WHEEL = os.path.join(DOCS, "index.html")

PILOT = json.load(open(os.path.join(HERE, "pilot_data.json"), encoding="utf-8"))
TAX = json.load(open(os.path.join(HERE, "samasacakra-taxonomy.json"), encoding="utf-8"))
FREQ = PILOT["frequency"]
CFG = FREQ["page"]
ENTRIES = FREQ["entries"]
BANDS = {b["id"]: b["label"] for b in FREQ["bands"]}
LEAF_IDS = {f'{c["id"]}--{f["id"]}--{l["id"]}'
            for c in TAX["classes"] for f in c["families"] for l in f["leaves"]}

sys.path.insert(0, HERE)
import build_frequency

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok), detail))
    return ok


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def fmt_count(n):
    return f"{n:,}".replace(",", " ")


def fmt_pct(p):
    return f"{p:.2f}".rstrip("0").rstrip(".").replace(".", ",")


def section(text, name):
    m = re.search(rf'<section id="{name}">(.*?)</section>', text, re.DOTALL)
    return m.group(1) if m else ""


def body_rows(text):
    m = re.search(r"<tbody>(.*?)</tbody>", text, re.DOTALL)
    return re.findall(r"<tr>(.*?)</tr>", m.group(1) if m else "", re.DOTALL)


def cells(row):
    return [html.unescape(re.sub(r"<[^>]+>", "", c)).strip()
            for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", row, re.DOTALL)]


def hub_rows(text):
    rows, cur = [], []
    for line in text.splitlines() + [""]:
        if line.lstrip().startswith("|"):
            cur.append(line)
            continue
        if len(cur) >= 2:
            for ln in cur:
                cs = [c.strip() for c in ln.strip().strip("|").split("|")]
                if all(re.fullmatch(r":?-{2,}:?", c) for c in cs):
                    continue
                rows.append(cs)
        cur = []
    return rows


# --------------------------------------------------------------------------
# display-format parsing: the page prints, the canary re-parses
# --------------------------------------------------------------------------
# U+00A0 NBSP, U+2007 figure space, U+2009 thin space, U+202F narrow NBSP.

SPACE_RE = re.compile(r"[\s\u00a0\u2007\u2009\u202f]+")


def norm_space(text):
    return SPACE_RE.sub(" ", text).strip()


def parse_count(text):
    """'26 097' -> 26097. Refuses anything that is not an integer."""
    s = re.sub(r"[\s\u00a0\u2007\u2009\u202f]", "", norm_space(text))
    if not re.fullmatch(r"\d+", s):
        raise ValueError(f"count is not an integer: {text!r}")
    return int(s)


def parse_share(text):
    """'40,56%' -> Decimal('40.56'). Decimal comma and '%' are display format."""
    s = norm_space(text)
    if not s.endswith("%"):
        raise ValueError(f"share has no %: {text!r}")
    s = re.sub(r"[\s\u00a0\u2007\u2009\u202f]", "", s[:-1]).replace(",", ".")
    if not re.fullmatch(r"\d+(?:\.\d+)?", s):
        raise ValueError(f"share is not a number: {text!r}")
    return Decimal(s)


def parse_denominator(text):
    """'примерно 64 тыс. двучленных композитов' -> 64000 (thousands are a scale word)."""
    m = re.search(r"(\d[\d\s\u00a0\u2007\u2009\u202f]*)\s*(тыс|thousand)", text)
    if m:
        return int(re.sub(r"\D", "", m.group(1))) * 1000
    m = re.search(r"(\d[\d\s\u00a0\u2007\u2009\u202f]*)", text)
    if not m:
        raise ValueError(f"no denominator number in {text[:60]!r}")
    return int(re.sub(r"\D", "", m.group(1)))


def tag_re(tag):
    """Whole-token match: 'U' must not match inside 'UoHyd'."""
    return re.compile(r"(?<![0-9A-Za-z])" + re.escape(tag) + r"(?![0-9A-Za-z])")


def measured_rows(page):
    """The measured table as [{tag, label, count, share, band, rank, src}] (raw cells)."""
    rows = [cells(r) for r in body_rows(section(page, "measured")) if cells(r)]
    out = []
    for c in rows:
        if len(c) < 7:
            out.append({"tag": c[0] if c else "", "raw": c, "bad": True})
            continue
        out.append({"tag": c[0], "label": c[1], "count": c[2], "share": c[3],
                    "band": c[4], "rank": c[5], "src": c[6], "raw": c, "bad": False})
    return out


def estimate_rows(page):
    rows = [cells(r) for r in body_rows(section(page, "estimates")) if cells(r)]
    return [{"tag": c[0] if c else "", "raw": c, "bad": len(c) != 4} for c in rows]


# --------------------------------------------------------------------------
# the checks
# --------------------------------------------------------------------------
def run_checks(page, deep=True):
    RESULTS.clear()
    hub = read(HUB)
    page_u = html.unescape(page)
    shares = [e for e in ENTRIES if e["kind"] == "share"]
    estimates = [e for e in ENTRIES if e["kind"] == "estimate"]
    ranked = sorted(shares, key=lambda e: -e["pct"])

    check("page: exists and is a full document",
          page.startswith("<!doctype html>") and "</html>" in page)
    check("page: five named sections",
          all(section(page, s) for s in ("measured", "corpus-population", "estimates", "sources", "unknown")))

    # ---- the five measured numbers, all re-derived from pilot_data.json
    check("shares: exactly five measured entries", len(shares) == 5, str(len(shares)))
    mrows = measured_rows(page)
    rows = {r["tag"]: r["raw"] for r in mrows if r["tag"]}

    # structural: the displayed measured table IS the pilot_data share set
    parsed_tags = [r["tag"] for r in mrows]
    check("structure: measured table parses into 7-cell rows",
          all(not r["bad"] for r in mrows),
          ", ".join(r["tag"] or "?" for r in mrows if r["bad"]))
    check("structure: measured tag set equals pilot_data exactly (no missing, extra, duplicate)",
          sorted(parsed_tags) == sorted(e["tag"] for e in shares)
          and len(parsed_tags) == len(set(parsed_tags)) == len(shares),
          f"page={sorted(parsed_tags)} pilot={sorted(e['tag'] for e in shares)}")

    for e in shares:
        tag = e["tag"]
        row = rows.get(tag, [])
        check(f'{tag}: count {fmt_count(e["count"])} matches pilot_data.json',
              fmt_count(e["count"]) in page and any(fmt_count(e["count"]) == c for c in row))
        check(f'{tag}: share {fmt_pct(e["pct"])}% matches pilot_data.json',
              fmt_pct(e["pct"]) + "%" in page and any(fmt_pct(e["pct"]) + "%" == c for c in row))
        check(f'{tag}: label and provenance shown',
              e["label"] in page_u and e["source_text"] in page_u)
        check(f'{tag}: band {BANDS[e["band"]]} shown',
              BANDS[e["band"]] in row and BANDS[e["band"]] in page_u)
        check(f'{tag}: rank {e["rank"]} of 5 shown',
              f'{e["rank"]} из {len(ranked)}' in row)
        check(f'{tag}: resolve link to the wheel is exact',
              f'#k={e["target"]}' in page and e["target"] in LEAF_IDS)

    # numeric: the DISPLAYED string re-parses to the pilot_data number
    bad_count, bad_share, bad_rank = [], [], []
    for e in shares:
        r = next((x for x in mrows if x["tag"] == e["tag"]), None)
        if r is None or r["bad"]:
            bad_count.append(f'{e["tag"]}:row missing')
            continue
        try:
            if parse_count(r["count"]) != e["count"]:
                bad_count.append(f'{e["tag"]}:{r["count"]}!={e["count"]}')
        except ValueError as exc:
            bad_count.append(str(exc))
        try:
            got = parse_share(r["share"])
            if got != Decimal(str(e["pct"])):
                bad_share.append(f'{e["tag"]}:{got}!={e["pct"]}')
        except ValueError as exc:
            bad_share.append(str(exc))
        want_rank = f'{e["rank"]} из {len(ranked)}'
        if r["rank"] != want_rank:
            bad_rank.append(f'{e["tag"]}:{r["rank"]}!={want_rank}')
    check("numeric: every displayed count re-parses to the pilot_data count",
          not bad_count, "; ".join(bad_count))
    check("numeric: every displayed share re-parses to the pilot_data pct (thin space, comma, %)",
          not bad_share, "; ".join(bad_share))
    check("numeric: every displayed rank re-derives from the pct order",
          not bad_rank, "; ".join(bad_rank))

    # denominator: the measured sample size the shares are computed over
    lede = html.unescape(section(page, "measured"))
    try:
        got_denom = parse_denominator(lede)
        want_denom = parse_denominator(FREQ["denominator"])
        denom_ok = got_denom == want_denom
        denom_detail = f"page={got_denom} pilot={want_denom}"
    except ValueError as exc:
        denom_ok, denom_detail = False, str(exc)
    check("denominator: the page's measured sample size re-parses to the pilot_data denominator",
          denom_ok, denom_detail)

    # scope: a measured tag is displayed in its own row only
    tb = re.search(r"<tbody>(.*?)</tbody>", section(page, "measured"), re.DOTALL)
    measured_body = tb.group(1) if tb else ""
    row_html = {}
    for r in re.findall(r"<tr>.*?</tr>", measured_body, re.DOTALL):
        cs = cells(r)
        if cs:
            row_html[cs[0]] = r
    elsewhere = {s: section(page, s) for s in ("estimates", "sources", "unknown")}
    scope_bad = []
    for e in shares:
        rx = tag_re(e["tag"])
        in_body = len(rx.findall(measured_body))
        in_own = len(rx.findall(row_html.get(e["tag"], "")))
        if in_body != in_own:
            scope_bad.append(f'{e["tag"]}: {in_body} in table, {in_own} in its row')
        for name, text in elsewhere.items():
            if rx.search(text):
                scope_bad.append(f'{e["tag"]} leaks into §{name}')
    check("scope: each measured tag is displayed in its own row and nowhere else",
          not scope_bad, "; ".join(scope_bad))

    check("shares: bands table lists all four bands plus the absence state",
          all(BANDS[b] in html.unescape(section(page, "measured")) for b in BANDS))

    # ---- § 14 estimates: a separate set, never coloured, banded or ranked
    est = section(page, "estimates")
    est_body = re.search(r"<tbody>(.*?)</tbody>", est, re.DOTALL)
    est_body = est_body.group(1) if est_body else ""
    est_text = html.unescape(est_body)
    est_rows = estimate_rows(page)
    check("estimates: estimate tag set equals pilot_data exactly (no missing, extra, duplicate)",
          sorted(r["tag"] for r in est_rows) == sorted(e["tag"] for e in estimates)
          and len(est_rows) == len(set(r["tag"] for r in est_rows)) == len(estimates),
          f"page={[r['tag'] for r in est_rows]}")
    check("estimates: no estimate tag is also a measured tag",
          not (set(r["tag"] for r in est_rows) & set(parsed_tags)),
          ", ".join(sorted(set(r["tag"] for r in est_rows) & set(parsed_tags))))
    banded = [r["tag"] for r in est_rows
              if any(b in " ".join(r["raw"]) for b in BANDS.values())
              or any('band' in c for c in r["raw"])]
    check("estimates: no row carries a band label or band cell",
          not banded, ", ".join(banded))
    for e in estimates:
        check(f'estimate {e["tag"]}: value {e["value_text"]} shown',
              e["value_text"] in est_text)
        check(f'estimate {e["tag"]}: marked as not a measured share',
              "не измеренная доля" in e["note"] and e["note"] in est_text)
        check(f'estimate {e["tag"]}: absent from the measured table',
              e["value_text"] not in measured_body and e["tag"] not in rows)
    check("estimates: no band label in the estimate table",
          not any(BANDS[b] in est_text for b in BANDS), est_text[:80])
    check("estimates: no rank in the estimate table",
          "ранг" not in est_body.lower())
    check("estimates: no band colour class in the estimate table",
          'class="band"' not in est_body)

    # ---- other sources: numbers come from the hub, not a second bank
    src_rows = hub_rows(hub)
    src_section = section(page, "sources")
    for src in CFG["other_sources"]:
        label = src["label"]
        check(f'source {src["id"]}: label on the page', label in src_section)
        if src["kind"] == "row":
            match = [r for r in src_rows if r and r[0] == src["hub_row"]]
            check(f'source {src["id"]}: hub row found', bool(match), src["hub_row"])
            gives = match[0][1] if match and len(match[0]) > 1 else ""
            anchor = src["hub_anchor"]
            check(f'source {src["id"]}: {anchor} present in the hub', anchor in gives)
            check(f'source {src["id"]}: {anchor} present on the page', anchor in src_section)
        else:
            needle = src["hub_needle"]
            check(f'source {src["id"]}: hub needle present', needle in hub)
            check(f'source {src["id"]}: hub text carried onto the page', needle in src_section)
        want = "метка типа есть" if src["type_label"] else "метки типа нет"
        check(f'source {src["id"]}: type-label state {want}', want in src_section)
    dis = CFG["dissertation"]["hub_needle"]
    check("dissertation: status read from the hub and shown",
          dis in hub and dis in src_section)
    check("sources: no type label is invented for DCS",
          "метки типа нет" in src_section)

    unknown = section(page, "unknown")
    check("unknown: explicit block with every configured gap",
          all(t in unknown for t in CFG["unknown"]), f"{len(CFG['unknown'])} gaps")

    # ---- SC-H5 corpus population (unit A3): the section re-parses to corpus_population.json
    def _int_or_none(text):
        try:
            return parse_count(text)
        except ValueError:
            return None

    csec = section(page, "corpus-population")
    check("corpus: population section present", bool(csec))
    cnum = {}
    for rr in (cells(x) for x in body_rows(csec) if cells(x)):
        if len(rr) == 2:
            cnum[rr[0]] = rr[1]
    cp = build_frequency.CORPUS["population"]
    check("corpus: n_distinct re-parses to corpus_population.json",
          _int_or_none(cnum.get("Различных форм (строк файла)", "")) == cp["n_distinct"],
          f"page={cnum.get('Различных форм (строк файла)')} json={cp['n_distinct']}")
    check("corpus: total occurrences re-parses to corpus_population.json",
          _int_or_none(cnum.get("Суммарная корпусная встречаемость", "")) == cp["total_occurrences"],
          f"page={cnum.get('Суммарная корпусная встречаемость')} json={cp['total_occurrences']}")
    g = re.search(r"G = ([0-9.]+)", html.unescape(csec or ""))
    check("corpus: form gini re-parses to corpus_population.json",
          bool(g) and abs(float(g.group(1)) - cp["form_gini"]) < 5e-5,
          f"page={g.group(1) if g else None} json={cp['form_gini']}")
    check("corpus: scope note carried verbatim",
          html.unescape(build_frequency.CORPUS["scope_note"]) in html.unescape(csec or ""))
    lfig = re.search(r'<figure id="lorenz-58".*?</figure>', csec or "", re.DOTALL)
    lfig_html = lfig.group(0) if lfig else ""
    shares_sum = sum(e["count"] for e in shares)
    gini_val = build_frequency._gini_values([float(e["count"]) for e in shares])
    gini_ru = f"{gini_val:.4f}".replace(".", ",")
    check("corpus: lorenz-58 SVG figure present",
          bool(lfig) and "<svg " in lfig_html and "</svg>" in lfig_html)
    check("corpus: lorenz-58 cites explicit N=total_count and certified Gini",
          f"N = {fmt_count(shares_sum)}" in lfig_html and f"G = {gini_ru}" in lfig_html
          and f"{len(shares)}/{len(build_frequency.LEAF_IDS)}" in lfig_html,
          f"want N={fmt_count(shares_sum)}, G={gini_ru}, {len(shares)}/{len(build_frequency.LEAF_IDS)}")
    check("corpus: lorenz-58 leaks no measured tag outside #measured",
          not any(tag_re(e["tag"]).search(lfig_html) for e in shares))

    # ---- SC-H5 corpus population (unit A3): the section re-parses to corpus_population.json
    csec = section(page, "corpus-population")
    check("corpus: population section present", bool(csec))
    cnum = {}
    for rr in (cells(x) for x in body_rows(csec) if cells(x)):
        if len(rr) == 2:
            cnum[rr[0]] = rr[1]
    cp = build_frequency.CORPUS["population"]
    check("corpus: n_distinct re-parses to corpus_population.json",
          parse_count(cnum.get("Различных форм (строк файла)", "")) == cp["n_distinct"],
          f"page={cnum.get('Различных форм (строк файла)')} json={cp['n_distinct']}")
    check("corpus: total occurrences re-parses to corpus_population.json",
          parse_count(cnum.get("Суммарная корпусная встречаемость", "")) == cp["total_occurrences"])
    g = re.search(r"G = ([0-9.]+)", html.unescape(csec or ""))
    check("corpus: form gini re-parses to corpus_population.json",
          bool(g) and abs(float(g.group(1)) - cp["form_gini"]) < 5e-5)
    check("corpus: scope note carried verbatim",
          html.unescape(build_frequency.CORPUS["scope_note"]) in html.unescape(csec or ""))

    # ---- page and wheel must not diverge
    wheel = read(WHEEL)
    segs = re.findall(r'<path d="[^"]*" class="seg c-[\w-]+ ring3" '
                      r'data-id="([^"]+)" data-n="(\d+)" data-band="(\w+)"/>', wheel)
    bands = {s[0]: s[2] for s in segs}
    check("wheel: 58 leaf segments parsed", len(segs) == 58, str(len(segs)))
    banded_leaves = [lid for lid, b in bands.items() if b != "none"]
    check("wheel: exactly the five measured shares are banded", len(banded_leaves) == 5,
          ", ".join(banded_leaves))
    check("wheel ↔ page: every share carries the wheel's band",
          all(bands.get(e["target"]) == e["band"] for e in shares),
          ", ".join(f'{e["tag"]}:{bands.get(e["target"])}!={e["band"]}' for e in shares))
    check("wheel ↔ page: banded leaves are exactly the five share targets",
          set(banded_leaves) == {e["target"] for e in shares})

    # ---- SC-H5 corpus population (unit A3): the section re-parses to corpus_population.json
    cpop = build_frequency.CORPUS["population"]
    csec = section(page, "corpus-population")
    check("corpus: population section present", bool(csec))
    m_n = re.search(r"Различных форм \(строк файла\)</td><td class=\"num\">([^<]+)</td>", csec or "")
    m_occ = re.search(r"Суммарная корпусная встречаемость</td><td class=\"num\">([^<]+)</td>", csec or "")
    check("corpus: population N re-parses to corpus_population.json",
          bool(m_n) and parse_count(m_n.group(1)) == cpop["n_distinct"],
          f"page={m_n.group(1) if m_n else None} json={cpop['n_distinct']}")
    check("corpus: total occurrences re-parse to corpus_population.json",
          bool(m_occ) and parse_count(m_occ.group(1)) == cpop["total_occurrences"],
          f"page={m_occ.group(1) if m_occ else None} json={cpop['total_occurrences']}")

    # ---- links resolve on the Pages path
    for rel in ("adr/0002-corpus-frequency-and-wheel-labels.md",
                "adr/0003-corpus-share-band-scale.md", "SAMASA_KNOWLEDGE_HUB.md"):
        check(f'link: {rel} exists', os.path.isfile(os.path.join(DOCS, rel)))
    bad = []
    for href in re.findall(r'href="([^"]+)"', page):
        target = urlsplit(href)
        if target.scheme or target.netloc or not target.path:
            continue
        resolved = os.path.normpath(os.path.join(DOCS, "chastotnosti", unquote(target.path)))
        # A file can exist in the checkout but be outside the published /docs tree.
        if os.path.commonpath([DOCS, resolved]) != DOCS or not os.path.exists(resolved):
            bad.append(href)
    check("links: every relative href resolves under the Pages root", not bad, "; ".join(bad[:5]))

    # ---- canary: an in-memory rerun and two on-disk reruns must be byte identical
    check("canary: generator rerun is byte identical", build_frequency.render_page() == page)
    if deep:
        byte_stability_canary()
    return RESULTS


def byte_stability_canary():
    """Two on-disk generator runs: empty byte-diff between them and vs the page."""
    tmp = tempfile.mkdtemp(prefix="freq-canary-")
    saved = build_frequency.PAGE
    runs = []
    try:
        import contextlib
        import io
        for i in (1, 2):
            build_frequency.PAGE = os.path.join(tmp, f"run{i}.html")
            with contextlib.redirect_stdout(io.StringIO()):
                build_frequency.main()
            with open(build_frequency.PAGE, "rb") as fh:
                runs.append(fh.read())
    finally:
        build_frequency.PAGE = saved
        shutil.rmtree(tmp, ignore_errors=True)
    with open(PAGE, "rb") as fh:
        committed = fh.read()
    check("canary: two on-disk generator runs have an empty byte-diff",
          runs[0] == runs[1], f"{len(runs[0])}B vs {len(runs[1])}B")
    check("canary: generator output equals the committed page byte for byte",
          runs[0] == committed, f"{len(runs[0])}B vs {len(committed)}B")


# --------------------------------------------------------------------------
# --selftest: every mutation must be refused, the control must pass
# --------------------------------------------------------------------------
def _replace_measured(page, mutate):
    m = re.search(r'(<section id="measured">.*?<tbody>)(.*?)(</tbody>)', page, re.DOTALL)
    if not m:
        raise SystemExit("selftest: measured tbody not found")
    rows = re.findall(r"<tr>.*?</tr>", m.group(2), re.DOTALL)
    return page[:m.start(2)] + mutate(rows) + page[m.end(2):]


def selftest():
    page = read(PAGE)
    baseline = run_checks(page, deep=False)
    base_fails = [n for n, ok, _ in baseline if not ok]
    ok_base = not base_fails
    print(f"{'PASS' if ok_base else 'FAIL'}  control: unmutated page passes every check"
          + ("" if ok_base else f"  [{base_fails}]"))

    def wrong_share(p):
        return p.replace(">40,56%<", ">40,65%<", 1)

    def extra_row(rows):
        return "".join(rows) + rows[0]

    def missing_row(rows):
        kept = [r for r in rows if ">U</b>" not in r]
        if len(kept) == len(rows):
            raise SystemExit("selftest: the U row was not found")
        return "".join(kept)

    def estimate_with_band(p):
        m = re.search(r'(<section id="estimates">.*?<tbody>.*?<tr>)(.*?)(</tr>)', p, re.DOTALL)
        if not m:
            raise SystemExit("selftest: estimate row not found")
        return p[:m.end(2)] + '<td class="band">≥ 20%</td>' + p[m.end(2):]

    def wrong_denominator(p):
        return p.replace("64 тыс.", "46 тыс.", 1)

    def wrong_corpus_n(p):
        shown = build_frequency.fmt_count(build_frequency.CORPUS["population"]["n_distinct"])
        return p.replace(f'<td class="num">{shown}</td>', '<td class="num">160 000</td>', 1)

    def wrong_corpus_n(p):
        import build_frequency
        shown = build_frequency.fmt_count(build_frequency.CORPUS["population"]["n_distinct"])
        return p.replace(f'<td class="num">{shown}</td>', '<td class="num">160 000</td>', 1)

    mutations = [
        ("wrong share (40,56% -> 40,65%)", wrong_share(page),
         "numeric: every displayed share re-parses"),
        ("extra measured row (T6 duplicated)", _replace_measured(page, extra_row),
         "structure: measured tag set equals pilot_data"),
        ("missing measured row (U dropped)", _replace_measured(page, missing_row),
         "structure: measured tag set equals pilot_data"),
        ("estimate carrying a band", estimate_with_band(page),
         "estimates: no row carries a band label"),
        ("wrong denominator (64 тыс. -> 46 тыс.)", wrong_denominator(page),
         "denominator: the page's measured sample size re-parses"),
        ("wrong corpus N (N -> 160 000)", wrong_corpus_n(page),
         "corpus: population N re-parses"),
        ("source link escapes the Pages root",
         page.replace(f'href="{build_frequency.PILOT_SOURCE}"',
                      'href="../../samasacakra/pilot_data.json"', 1),
         "links: every relative href resolves under the Pages root"),
        ("lorenz-58 SVG figure dropped",
         re.sub(r'<figure id="lorenz-58".*?</figure>', "", page, count=1, flags=re.DOTALL),
         "corpus: lorenz-58 SVG figure present"),
    ]

    ok_all = ok_base
    for label, mutated, expected in mutations:
        if mutated == page:
            print(f"FAIL  mutation not applied: {label}")
            ok_all = False
            continue
        fails = [n for n, ok, _ in run_checks(mutated, deep=False) if not ok]
        hit = any(expected in n for n in fails)
        print(f"{'PASS' if hit else 'FAIL'}  refused: {label}"
              + (f"  [{len(fails)} checks fail]" if hit else f"  [survived; fails={fails}]"))
        ok_all = ok_all and hit

    print(f"\nselftest: {'PASS' if ok_all else 'FAIL'} "
          f"— {len(mutations)} mutations, {sum(1 for m in mutations)} controls")
    return 0 if ok_all else 1


def main():
    verbose = "-v" in sys.argv
    if "--selftest" in sys.argv:
        return selftest()
    results = run_checks(read(PAGE))
    fails = [r for r in results if not r[1]]
    for name, ok, detail in results:
        if verbose or not ok:
            print(f"{'PASS' if ok else 'FAIL'}  {name}"
                  + (f"  [{detail}]" if detail and not ok else ""))
    print(f"\n{len(results) - len(fails)}/{len(results)} frequency checks pass")
    if fails:
        print("FAILED:")
        for name, _, detail in fails:
            print(f"  - {name}  [{detail}]")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
