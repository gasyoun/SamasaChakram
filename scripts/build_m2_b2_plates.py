#!/usr/bin/env python3
"""Month-2 Atlas Batch 2 (M2-B2): build the final 15 exact-word Klammerdiagramm leaf plates.

Lifts taxonomy wheel plate coverage from 43/58 (74.1%) to 58/58 (100.0%),
completing the remaining tatpuruṣa (gati), karmadhāraya (viśeṣyapūrvapada),
and all 13 remaining bahuvrīhi leaves (incl. nested 3-member bhavanetrajanmā).

Every plate is grounded verbatim in leitan/leitan-samasa-konspekt-export-15-07-2026.txt
and samasacakra/samasacakra-taxonomy.json. All SVG/HTML outputs are normalized to LF.
Pass --png to render 1100x760 PNGs (Playwright Chromium or system Chrome/Edge/Chromium).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KD = ROOT / "klammerdiagramm"
BUILDER = KD / "build_klammerdiagramm.py"
TAXONOMY = ROOT / "samasacakra" / "samasacakra-taxonomy.json"


def _find_browser() -> Path | None:
    env_bin = os.environ.get("CHROME_BIN")
    if env_bin and Path(env_bin).is_file():
        return Path(env_bin)
    for name in ("google-chrome", "chromium", "chromium-browser", "chrome", "msedge"):
        found = shutil.which(name)
        if found:
            return Path(found)
    for fallback in (
        Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
        Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
        Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"),
    ):
        if fallback.is_file():
            return fallback
    return None


BROWSER = _find_browser()

# (leaf_id, slug, tokens, leitan_line, label_note, ii_start, nested_mode)
# nested_mode=False -> single 2-member node ["A", 0, 1, label_x]
# nested_mode=True  -> 3-member left-branching A=(0,1), B=("A",2)
PLATES: list[tuple[str, str, list[str], int, str, int, bool]] = [
    ("gati", "puraskara", ["puras", "kāraḥ"], 246, "gati-tatpuruṣa", 1, False),
    ("visesyapurvapada", "gopalabala", ["gopāla", "bālaḥ"], 342, "viśeṣya-pūrvapada-karmadhāraya", 1, False),
    ("dvitiyartha", "praptodaka", ["prāpta", "udakaḥ"], 440, "dvitīyārtha-bahuvrīhi (sandhi a+u→o)", 1, False),
    ("trtiyartha", "udharatha", ["ūḍha", "rathaḥ"], 442, "tṛtīyārtha-bahuvrīhi", 1, False),
    ("caturthyartha", "upahatapasu", ["upahata", "paśuḥ"], 446, "caturthyartha-bahuvrīhi", 1, False),
    ("pancamyartha", "uddhrtaudana", ["uddhṛta", "odanā"], 449, "pañcamyartha-bahuvrīhi (sandhi a+o→au; export L449 typo uddhṛtaudanāḥ)", 1, False),
    ("saptamyartha", "virapurusa", ["vīra", "puruṣaḥ"], 455, "saptamyartha-bahuvrīhi", 1, False),
    ("gen-bv", "candrakanti", ["candra", "kāntiḥ"], 496, "vyadhikaraṇa-bahuvrīhi (genitive left)", 1, False),
    ("pradi-bv", "pranjali", ["pra", "añjaliḥ"], 471, "prādi-bahuvrīhi (sandhi a+a→ā)", 1, False),
    ("sankhya", "dvitra", ["dvi", "trāḥ"], 548, "saṃkhyā-bahuvrīhi (dvau vā trayo vā)", 1, False),
    ("dig", "daksinapurva", ["dakṣiṇa", "pūrvā"], 557, "dig-bahuvrīhi", 1, False),
    ("adverbial", "kesakesi", ["keśā", "keśi"], 561, "vyatihāra/adverbial bahuvrīhi (lengthened -ā- junction)", 1, False),
    ("ahitagni", "ahitagni", ["āhita", "agniḥ"], 577, "āhitāgnyādi-bahuvrīhi (sandhi a+a→ā; also L572)", 1, False),
    ("vibhakti-bv", "bhavanetrajanma", ["bhava", "netra", "janmā"], 585, "vibhakti-bahuvrīhi (Kumārasambhava 3.75 via Mallinātha; left-branching)", 2, True),
    ("kim", "kimlaksana", ["kiṃ", "lakṣaṇaḥ"], 596, "kiṃ-bahuvrīhi", 1, False),
]


def load_leaves() -> dict[str, dict]:
    tax = json.loads(TAXONOMY.read_text(encoding="utf-8"))
    out: dict[str, dict] = {}
    for cls in tax["classes"]:
        for fam in cls["families"]:
            for leaf in fam["leaves"]:
                out[leaf["id"]] = leaf
    return out


def render(config: Path, out_base: Path) -> None:
    subprocess.run(
        [sys.executable, str(BUILDER), "--config", str(config), "--out", str(out_base)],
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    for ext in (".svg", ".html"):
        p = out_base.with_suffix(ext)
        p.write_text(p.read_text(encoding="utf-8").replace("\r\n", "\n"), encoding="utf-8", newline="\n")


def arrow_xs(svg_text: str) -> list[float]:
    """Member-arrow x positions from the generated SVG."""
    return [float(m) for m in re.findall(r'<path d="M(\d+(?:\.\d+)?) 146 L', svg_text)]


def screenshot_png(html_path: Path, png_path: Path) -> None:
    if BROWSER is None:
        raise RuntimeError("No browser binary found")
    url = html_path.resolve().as_uri()
    with tempfile.TemporaryDirectory() as profile:
        subprocess.run(
            [
                str(BROWSER),
                "--headless=new",
                "--disable-gpu",
                "--disable-extensions",
                "--no-first-run",
                "--hide-scrollbars",
                f"--user-data-dir={profile}",
                "--window-size=1100,760",
                f"--screenshot={png_path.resolve()}",
                url,
            ],
            check=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=30,
        )


def render_pngs_playwright(pairs: list[tuple[Path, Path]]) -> None:
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        launch_kwargs = {"headless": True}
        if BROWSER is not None and BROWSER.is_file():
            launch_kwargs["executable_path"] = str(BROWSER)
        browser = p.chromium.launch(**launch_kwargs)
        page = browser.new_page(viewport={"width": 1100, "height": 760})
        for html_path, png_path in pairs:
            page.goto(html_path.resolve().as_uri(), wait_until="load")
            page.evaluate("() => document.fonts ? document.fonts.ready : Promise.resolve()")
            page.screenshot(path=str(png_path.resolve()))
        browser.close()


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--png", action="store_true", help="also render 1100x760 PNG screenshots")
    args = ap.parse_args(argv)

    leaves = load_leaves()
    png_pairs: list[tuple[Path, Path]] = []
    for leaf_id, slug, tokens, line_no, label_note, ii_start, nested in PLATES:
        leaf = leaves[leaf_id]
        surface = leaf["ex"]
        vigraha = leaf["vigraha"]
        ru = leaf["ru"]
        base = KD / f"klammerdiagramm-{slug}-example"
        nodes: list[list] = (
            [["A", 0, 1, 0, 0], ["B", "A", 2, 0, 1]]
            if nested
            else [["A", 0, 1, 0]]
        )
        cfg = {
            "tokens": tokens,
            "II_START": ii_start,
            "trailing_hyphen": False,
            "style": {"FS": 46},
            "nodes": nodes,
            "title": f"Klammerdiagramm — {surface}",
            "desc": (
                f"Exact-word Klammerdiagramm for {surface} ({vigraha}, '{ru}') — "
                f"{label_note} (Month-2 Atlas batch M2-B2). Analysis source: "
                f"leitan/leitan-samasa-konspekt-export-15-07-2026.txt L{line_no} "
                f"and samasacakra-taxonomy.json leaf {leaf_id}."
            ),
        }
        cfg_path = KD / f"klammerdiagramm-{slug}.json"
        cfg_path.write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
        render(cfg_path, base)
        svg = base.with_suffix(".svg").read_text(encoding="utf-8")
        xs = arrow_xs(svg)
        if nested:
            # 2 arrows per member: member 1 starts at xs[2], member 2 starts at xs[4]
            cfg["nodes"][0][3] = round((xs[2] + 6.0) if len(xs) >= 3 else 180.0)
            cfg["nodes"][1][3] = round((xs[4] + 6.0) if len(xs) >= 5 else 340.0)
        else:
            cfg["nodes"][0][3] = round((xs[2] + 6.0) if len(xs) >= 3 else 166.0)
        cfg_path.write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
        render(cfg_path, base)
        png_pairs.append((base.with_suffix(".html"), base.with_suffix(".png")))
        print(f"ok  {leaf_id:20s} {surface:18s} slug={slug:16s} nodes={cfg['nodes']}")

    if args.png:
        try:
            render_pngs_playwright(png_pairs)
            print(f"ok  rendered {len(png_pairs)} PNGs via Playwright Chromium")
        except ImportError:
            if BROWSER is None or not BROWSER.is_file():
                print("FAIL: neither Playwright nor headless browser found (set CHROME_BIN or install Chrome/Edge/Chromium)", file=sys.stderr)
                return 1
            for html_path, png_path in png_pairs:
                screenshot_png(html_path, png_path)
            print(f"ok  rendered {len(png_pairs)} PNGs via {BROWSER.name}")

    print(f"\n{len(PLATES)} plates built")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
