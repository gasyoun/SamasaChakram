#!/usr/bin/env python3
"""Cross-reference compounds in drumam/src/trainer_data.js against
../kosha/app/segmenter.py and emit data/kosha_links.json.
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TRAINER_DATA = ROOT / "drumam" / "src" / "trainer_data.js"
KOSHA_ROOT = ROOT.parent / "kosha"
OUT_PATH = ROOT / "data" / "kosha_links.json"

sys.path.insert(0, str(KOSHA_ROOT))
from _sanskrit_util import to_slp1
from app import segmenter


def main() -> None:
    if not segmenter.available():
        raise SystemExit("kosha segmenter data not available")

    text = TRAINER_DATA.read_text(encoding="utf-8")
    compounds = re.findall(r"compound\s*:\s*'([^']+)'", text)

    results = []
    segmented = 0
    for cpd in compounds:
        slp = to_slp1(cpd)
        seg = segmenter.segment(slp)
        if seg:
            segmented += 1
        results.append({
            "compound": cpd,
            "slp1": slp,
            "kosha_segments": seg if isinstance(seg, list) else (list(seg) if seg else []),
        })

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(
        json.dumps({"total": len(results), "segmented": segmented, "entries": results}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"kosha segmenter: {segmented}/{len(results)} compounds segmented -> {OUT_PATH}")


if __name__ == "__main__":
    main()
