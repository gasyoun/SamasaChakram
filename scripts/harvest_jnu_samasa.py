#!/usr/bin/env python3
"""Harvest samāsa examples (Devanagari + vigraha + class) from JNU e-learning
into data/samasa_external_lists.json.
"""

import json
import re
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_PATH = ROOT / "data" / "samasa_external_lists.json"
JNU_URL = "https://sanskrit.jnu.ac.in/elearning/samasa.html"


def fetch_jnu_examples() -> list[dict]:
    html = urllib.request.urlopen(JNU_URL, timeout=15).read().decode("utf-8", "ignore")
    text = re.sub(r"<[^>]+>", " ", html)
    text = re.sub(r"\s+", " ", text)

    # Match patterns like "नृणाम् पतिः=नृपतिः"
    pairs_eq = re.findall(r"([\u0900-\u097F\s]+?)\s*=\s*([\u0900-\u097F]+)", text)
    # Also match parenthetical vigraha/glosses like "अधिहरि (हरौ इति)" or "उपगङ्गम् (गङ्गायाः समीपम्)"
    pairs_paren = re.findall(r"([\u0900-\u097F]+)\s*\(([\u0900-\u097F\sःं]+?)\)", text)
    # Also match dash-separated like "राजपुरुषः - राज्ञः पुरुषः"
    pairs_dash = re.findall(r"([\u0900-\u097F]+)\s*[-–—]\s*([\u0900-\u097F\sःं]+?)(?=[।,.]|$)", text)

    items = []
    seen = set()
    today = date.today().isoformat()

    def add_item(devan: str, vigraha: str) -> None:
        vigraha = vigraha.strip(" ।,.-:")
        devan = devan.strip(" ।,.-:")
        if not vigraha or not devan or devan in seen or len(devan) < 2:
            return
        seen.add(devan)
        items.append({
            "source": "JNU",
            "url": JNU_URL,
            "fetched_at": today,
            "devan": devan,
            "vigraha": vigraha,
            "compound": "",
            "class": "",
        })

    for vigraha, devan in pairs_eq:
        add_item(devan, vigraha)
    for devan, vigraha in pairs_paren:
        add_item(devan, vigraha)
    for devan, vigraha in pairs_dash:
        add_item(devan, vigraha)
    return items


def main() -> None:
    items = fetch_jnu_examples()
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Harvested {len(items)} items from JNU into {OUT_PATH}")
    for it in items[:10]:
        print(f"  {it['devan']}  <=  {it['vigraha']}")


if __name__ == "__main__":
    main()
