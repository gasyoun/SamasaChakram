#!/usr/bin/env python3
"""Month-2 Atlas Batch 1 (M2-B1): build 17 exact-word Klammerdiagramm leaf plates.

Lifts taxonomy wheel plate coverage from 26/58 (44.8%) to 43/58 (74.1%),
completing all 11/11 avyayībhāva leaves plus 3 tatpuruṣa/karmadhāraya and
4 bahuvrīhi uncontested two-member leaves.

Every leaf in PLATES has:
  - an exact, verbatim vigraha match in leitan/leitan-samasa-konspekt-export-15-07-2026.txt
  - zero fused internal sandhi ("".join(tokens) == taxonomy leaf["ex"])
  - an uncontested two-member right-branching pair (II_START = 1) per /klammerdiagramm

SVG and HTML outputs are normalised to LF to match repo .gitattributes and
scripts/check_example_pack.py parity checks. Pass --png to render 1100x760 PNGs
with Microsoft Edge headless (matching unit A4 plates).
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

# (leaf_id, slug, tokens, leitan_line, extra_note)
PLATES: list[tuple[str, str, list[str], int, str]] = [
    ("pradi-tp", "prapitamaha", ["pra", "pitāmahaḥ"], 239, "prādi-tatpuruṣa"),
    ("visesanapurvapada", "krsnasarpa", ["kṛṣṇa", "sarpaḥ"], 322, "viśeṣaṇapūrvapada-karmadhāraya (export typo kraṣṇasarpaḥ on L322)"),
    ("sambhavana", "gunabuddhi", ["guṇa", "buddhiḥ"], 389, "sambhāvanāpūrvapada-karmadhāraya"),
    ("nan-bv", "abharya", ["a", "bhāryaḥ"], 461, "nañ-bahuvrīhi"),
    ("saha", "saputra", ["sa", "putraḥ"], 477, "saha-bahuvrīhi"),
    ("para", "dharmapara", ["dharma", "parā"], 612, "X-para bahuvrīhi (Rāmāyaṇa 5.4.16 crit. ed.)"),
    ("matra", "dehamatram", ["deha", "mātram"], 296, "X-mātra compound"),
    ("vibhakti-av", "adhihari", ["adhi", "hari"], 708, "avyayībhāva (vibhakti)"),
    ("samipa", "upagangam", ["upa", "gaṅgam"], 723, "avyayībhāva (samīpa; also L698)"),
    ("samrddhi", "sumagadham", ["su", "magadham"], 728, "avyayībhāva (samṛddhi)"),
    ("vyrddhi", "duryavanam", ["dur", "yavanam"], 735, "avyayībhāva (vyṛddhi)"),
    ("arthabhava", "nirmaksikam", ["nir", "makṣikam"], 742, "avyayībhāva (arthābhāva)"),
    ("atyaya", "atihimam", ["ati", "himam"], 756, "avyayībhāva (atyaya)"),
    ("asamprati", "atinidram", ["ati", "nidram"], 765, "avyayībhāva (asamprati)"),
    ("sabda", "itihari", ["iti", "hari"], 773, "avyayībhāva (śabda-prādurbhāva)"),
    ("pascat", "anuratham", ["anu", "ratham"], 780, "avyayībhāva (paścāt)"),
    ("vipsa", "pratigramam", ["prati", "grāmam"], 790, "avyayībhāva (vīpsā)"),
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


def band_label_x(svg_text: str) -> float:
    """Third member-arrow x (the second member's left bracket) + house offset 6."""
    xs = [float(m) for m in re.findall(r'<path d="M(\d+(?:\.\d+)?) 146 L', svg_text)]
    return xs[2] + 6.0 if len(xs) >= 3 else 287.0


def screenshot_png(html_path: Path, png_path: Path) -> None:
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
    """Render all 1100x760 PNG screenshots in one Chromium session via Playwright."""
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
    for leaf_id, slug, tokens, line_no, label_note in PLATES:
        leaf = leaves[leaf_id]
        surface = leaf["ex"]
        vigraha = leaf["vigraha"]
        ru = leaf["ru"]
        if "".join(tokens) != surface:
            raise ValueError(f"{leaf_id}: tokens {tokens} join to {''.join(tokens)!r}, expected {surface!r}")
        base = KD / f"klammerdiagramm-{slug}-example"
        cfg = {
            "tokens": tokens,
            "II_START": 1,
            "trailing_hyphen": False,
            "nodes": [["A", 0, 1, 0]],
            "title": f"Klammerdiagramm — {surface}",
            "desc": (
                f"Exact-word Klammerdiagramm for {surface} ({vigraha}, '{ru}') — "
                f"{label_note} (Month-2 Atlas batch M2-B1). Analysis source: "
                f"leitan/leitan-samasa-konspekt-export-15-07-2026.txt L{line_no} "
                f"and samasacakra-taxonomy.json leaf {leaf_id}."
            ),
        }
        cfg_path = KD / f"klammerdiagramm-{slug}.json"
        cfg_path.write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
        render(cfg_path, base)
        svg = base.with_suffix(".svg").read_text(encoding="utf-8")
        cfg["nodes"][0][3] = round(band_label_x(svg))
        cfg_path.write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
        render(cfg_path, base)
        png_pairs.append((base.with_suffix(".html"), base.with_suffix(".png")))
        print(f"ok  {leaf_id:20s} {surface:16s} slug={slug:14s} label_x={cfg['nodes'][0][3]}")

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
