#!/usr/bin/env python3
"""Unit A4 batch: build the 9 SC-H3 leaf plates (configs -> svg/html -> png).

Each target leaf carries its conspekt `ex` + vigraha in
samasacakra/samasacakra-taxonomy.json; the plate renders THAT word (soft
taxonomy-link audit requirement).  All nine are two-member, uncontested
right-branching pairs (the trivial case per the /klammerdiagramm skill).

label_x is auto-placed: render once with a placeholder, parse the rightmost
member-arrow x from the SVG, place the node label just right of the band
(the committed abhijñāna plate shows the house offset ~+105), re-render.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KD = ROOT / "klammerdiagramm"
BUILDER = KD / "build_klammerdiagramm.py"

# leaf id -> (tokens, RU gloss, vigraha, title form)
PLATES = {
    "dvitiya": (["grāma", "gataḥ"], "пошедший в деревню", "grāmaṃ gataḥ", "grāmagataḥ"),
    "trtiya": (["vāk", "kalahaḥ"], "словесный спор", "vāgbhiḥ kalahaḥ", "vākkalahaḥ"),
    "caturthi": (["yūpa", "dāruḥ"], "древесина для жертвенного столба", "yūpāya dāruḥ", "yūpadāruḥ"),
    "pancami": (["caura", "bhayam"], "страх перед вором", "caurād bhayam", "caurabhayam"),
    "saptami": (["vana", "vāsaḥ"], "проживание в лесу", "vane vāsaḥ", "vanavāsaḥ"),
    "nan-tp": (["a", "brāhmaṇaḥ"], "не-брахман", "na brāhmaṇaḥ", "abrāhmaṇaḥ"),
    "aluk": (["yudhi", "ṣṭhiraḥ"], "стойкий в битве", "yudhi sthiraḥ", "yudhiṣṭhiraḥ"),
    "upamanapurvapada": (["megha", "śyāmaḥ"], "тёмный, как туча", "megha iva śyāmaḥ", "meghaśyāmaḥ"),
    "taddhitarthe": (["pañca", "kapālaḥ"], "пятигоршечное [приношение]", "pañcasu kapāleṣu saṃskṛtaḥ", "pañcakapālaḥ"),
}


def slug(leaf: str) -> str:
    return leaf.replace("nan-tp", "nanabrahmana").replace("upamanapurvapada", "meghasyama").replace("taddhitarthe", "pancakapala").replace("aluk", "yudhisthira").replace("dvitiya", "gramagata").replace("trtiya", "vakkalaha").replace("caturthi", "yupadaru").replace("pancami", "caurabhaya").replace("saptami", "vanavasa")


def render(config: Path, out_base: Path) -> None:
    subprocess.run([sys.executable, str(BUILDER), "--config", str(config), "--out", str(out_base)],
                   check=True, capture_output=True, text=True, encoding="utf-8")


def band_label_x(svg_text: str) -> float:
    """Third member-arrow x (the head member's left bracket) + the house offset 6.

    Measured off the committed abhijñāna plate: arrows at 84/176/281/373,
    label_x = 287 = 281 + 6.
    """
    xs = [float(m) for m in re.findall(r'<path d="M(\d+(?:\.\d+)?) 146 L', svg_text)]
    return xs[2] + 6.0 if len(xs) >= 3 else 287.0


def main() -> int:
    made = []
    for leaf, (tokens, ru, vigraha, surface) in PLATES.items():
        base = KD / f"klammerdiagramm-{slug(leaf)}-example"
        cfg = {
            "tokens": tokens,
            "II_START": 1,
            "trailing_hyphen": False,  # complete finite forms (grāmagataḥ), not cut stems
            "nodes": [["A", 0, 1, 0]],  # placeholder, fixed after measuring the band
            "title": f"Klammerdiagramm — {surface}",
            "desc": (f"Exact-word Klammerdiagramm for {surface} ({vigraha}, '{ru}') — "
                     f"{leaf} (SC-H3, unit A4). Analysis source: the leaf's conspekt vigraha "
                     "(samasacakra-taxonomy.json), same word as the wheel card."),
        }
        cfg_path = KD / f"klammerdiagramm-{slug(leaf)}.json"
        cfg_path.write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        render(cfg_path, base)
        svg = base.with_suffix(".svg").read_text(encoding="utf-8")
        cfg["nodes"][0][3] = round(band_label_x(svg))
        cfg_path.write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        render(cfg_path, base)
        made.append((leaf, surface, cfg["nodes"][0][3]))
        print(f"ok  {leaf:20s} {surface:16s} label_x={cfg['nodes'][0][3]}")
    print(f"\n{len(made)} plates built")
    return 0


if __name__ == "__main__":
    sys.exit(main())
