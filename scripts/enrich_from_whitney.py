#!/usr/bin/env python3
"""Cross-reference verbal roots (√...) in drumam/src/trainer_data.js against
../WhitneyRoots/crosswalk/roots.csv and emit data/whitney_root_links.json.
"""

import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TRAINER_DATA = ROOT / "drumam" / "src" / "trainer_data.js"
WHITNEY_ROOTS_CSV = ROOT.parent / "WhitneyRoots" / "crosswalk" / "roots.csv"
OUT_PATH = ROOT / "data" / "whitney_root_links.json"


def main() -> None:
    if not WHITNEY_ROOTS_CSV.exists():
        raise SystemExit(f"Missing {WHITNEY_ROOTS_CSV}")

    whitney = {}
    with WHITNEY_ROOTS_CSV.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            iast = (row.get("root_iast") or row.get("iast") or row.get("root") or "").strip()
            if iast:
                whitney[iast] = row

    text = TRAINER_DATA.read_text(encoding="utf-8")
    roots_found = sorted(set(re.findall(r"√([a-zA-Zāīūṛṝḷḹēōṃḥṅñṭḍṇśṣ]+)", text)))
    links = []
    for r in roots_found:
        match = whitney.get(r)
        links.append({
            "root": r,
            "whitney_matched": bool(match),
            "whitney_id": (match.get("id") or match.get("root_id") or "") if match else "",
        })

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps({"total_roots": len(links), "links": links}, ensure_ascii=False, indent=2), encoding="utf-8")
    matched = sum(1 for x in links if x["whitney_matched"])
    print(f"WhitneyRoots cross-ref: {matched}/{len(links)} roots matched -> {OUT_PATH}")


if __name__ == "__main__":
    main()
