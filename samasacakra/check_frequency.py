#!/usr/bin/env python3
"""Acceptance checks for the H8606 compound-frequency page.

    python samasacakra/check_frequency.py            # exit 0 = all checks pass
    python samasacakra/check_frequency.py -v         # print every check

Fail-closed: any FAIL exits 1. The checks re-derive every number on the page
from pilot_data.json and the hub, verify the page agrees with the wheel's
frequency layer, verify the links, and re-render in memory to prove a byte
identical canary (no hand-edited number can survive).
"""
import os
import re
import sys
import json
import html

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
    m = re.search(rf'<section id="{name}">(.*?)</section>', text, re.S)
    return m.group(1) if m else ""


def body_rows(text):
    m = re.search(r"<tbody>(.*?)</tbody>", text, re.S)
    return re.findall(r"<tr>(.*?)</tr>", m.group(1) if m else "", re.S)


def cells(row):
    return [html.unescape(re.sub(r"<[^>]+>", "", c)).strip()
            for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", row, re.S)]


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


def main():
    verbose = "-v" in sys.argv
    page = read(PAGE)
    hub = read(HUB)
    page_u = html.unescape(page)
    shares = [e for e in ENTRIES if e["kind"] == "share"]
    estimates = [e for e in ENTRIES if e["kind"] == "estimate"]
    ranked = sorted(shares, key=lambda e: -e["pct"])

    check("page: exists and is a full document",
          page.startswith("<!doctype html>") and "</html>" in page)
    check("page: four named sections",
          all(section(page, s) for s in ("measured", "estimates", "sources", "unknown")))

    # ---- the five measured numbers, all re-derived from pilot_data.json
    check("shares: exactly five measured entries", len(shares) == 5, str(len(shares)))
    measured = section(page, "measured")
    measured_u = html.unescape(measured)
    measured_table = html.unescape(" ".join(body_rows(measured)))
    rows = {cells(r)[0]: cells(r) for r in body_rows(measured) if cells(r)}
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
    check("shares: bands table lists all four bands plus the absence state",
          all(BANDS[b] in measured_u for b in BANDS))

    # ---- § 14 estimates: present, separated, never coloured or ranked
    est = section(page, "estimates")
    est_body = re.search(r"<tbody>(.*?)</tbody>", est, re.S)
    est_body = est_body.group(1) if est_body else ""
    est_text = html.unescape(est_body)
    for e in estimates:
        check(f'estimate {e["tag"]}: value {e["value_text"]} shown',
              e["value_text"] in est_text)
        check(f'estimate {e["tag"]}: marked as not a measured share',
              "не измеренная доля" in e["note"] and e["note"] in est_text)
        check(f'estimate {e["tag"]}: absent from the measured table',
              e["value_text"] not in measured_table and e["tag"] not in rows)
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

    # ---- page and wheel must not diverge
    wheel = read(WHEEL)
    segs = re.findall(r'<path d="[^"]*" class="seg c-[\w-]+ ring3" '
                      r'data-id="([^"]+)" data-n="(\d+)" data-band="(\w+)"/>', wheel)
    bands = {s[0]: s[2] for s in segs}
    check("wheel: 58 leaf segments parsed", len(segs) == 58, str(len(segs)))
    banded = [lid for lid, b in bands.items() if b != "none"]
    check("wheel: exactly the five measured shares are banded", len(banded) == 5,
          ", ".join(banded))
    check("wheel ↔ page: every share carries the wheel's band",
          all(bands.get(e["target"]) == e["band"] for e in shares),
          ", ".join(f'{e["tag"]}:{bands.get(e["target"])}!={e["band"]}' for e in shares))
    check("wheel ↔ page: banded leaves are exactly the five share targets",
          set(banded) == {e["target"] for e in shares})

    # ---- links resolve on the Pages path
    for rel in ("adr/0002-corpus-frequency-and-wheel-labels.md",
                "adr/0003-corpus-share-band-scale.md", "SAMASA_KNOWLEDGE_HUB.md"):
        check(f'link: {rel} exists', os.path.isfile(os.path.join(DOCS, rel)))
    bad = []
    for href in re.findall(r'href="([^"]+)"', page):
        if href.startswith(("http", "#", "mailto:")) or href.startswith("https:"):
            continue
        target = href.split("#")[0]
        if not target:
            continue
        resolved = os.path.normpath(os.path.join(DOCS, "chastotnosti", target))
        if not os.path.exists(resolved):
            bad.append(href)
    check("links: every relative href resolves", not bad, "; ".join(bad[:5]))

    # ---- canary: an in-memory rerun must be byte identical
    sys.path.insert(0, HERE)
    import build_frequency
    check("canary: generator rerun is byte identical", build_frequency.render_page() == page)

    fails = [r for r in RESULTS if not r[1]]
    for name, ok, detail in RESULTS:
        if verbose or not ok:
            print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  [{detail}]" if detail and not ok else ""))
    print(f"\n{len(RESULTS) - len(fails)}/{len(RESULTS)} frequency checks pass")
    if fails:
        print("FAILED:")
        for name, _, detail in fails:
            print(f"  - {name}  [{detail}]")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
