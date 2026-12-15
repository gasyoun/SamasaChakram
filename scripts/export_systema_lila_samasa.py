#!/usr/bin/env python3
"""Export drumam/src/trainer_data.js TYPE_QUESTIONS into a Systema-Sanscriticum
lila-compatible JSON pack (data/systema_samasa_pack.json).
"""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TRAINER_DATA = ROOT / "drumam" / "src" / "trainer_data.js"
OUT_PATH = ROOT / "data" / "systema_samasa_pack.json"


def main() -> None:
    text = TRAINER_DATA.read_text(encoding="utf-8")
    items = []
    for m in re.finditer(r"\{([^{}]*?compound\s*:\s*'[^']+'[^{}]*?)\}", text, re.DOTALL):
        body = m.group(1)
        def grab(key: str) -> str:
            km = re.search(rf"{key}\s*:\s*'([^']*)'", body)
            return km.group(1) if km else ""

        items.append({
            "compound": grab("compound"),
            "devan": grab("devan"),
            "comp": grab("comp"),
            "type": grab("type"),
            "label": grab("label"),
            "hint": grab("hint"),
            "para": grab("para"),
            "group": grab("group"),
        })

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(
        json.dumps({"source": "SamasaChakram", "count": len(items), "items": items}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"Exported {len(items)} items -> {OUT_PATH}")


if __name__ == "__main__":
    main()
