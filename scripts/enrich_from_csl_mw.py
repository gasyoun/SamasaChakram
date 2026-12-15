#!/usr/bin/env python3
"""Cross-reference compounds in drumam/src/trainer_data.js against
../csl-orig/v02/mw/mw.txt headwords (<k1>, <L>) and emit data/csl_mw_headwords.json.
"""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TRAINER_DATA = ROOT / "drumam" / "src" / "trainer_data.js"
MW_TXT = ROOT.parent / "csl-orig" / "v02" / "mw" / "mw.txt"
OUT_PATH = ROOT / "data" / "csl_mw_headwords.json"

from _sanskrit_util import to_slp1


def load_mw_index(path: Path) -> dict[str, str]:
    index = {}
    with path.open(encoding="utf-8", errors="ignore") as f:
        for line in f:
            if line.startswith("<L>"):
                l_m = re.search(r"<L>([^<]+)", line)
                k1_m = re.search(r"<k1>([^<]+)", line)
                if l_m and k1_m:
                    k1 = k1_m.group(1).strip()
                    if k1 not in index:
                        index[k1] = l_m.group(1).strip()
    return index


def main() -> None:
    if not MW_TXT.exists():
        raise SystemExit(f"Missing {MW_TXT}")

    mw_idx = load_mw_index(MW_TXT)
    text = TRAINER_DATA.read_text(encoding="utf-8")
    compounds = re.findall(r"compound\s*:\s*'([^']+)'", text)

    results = []
    matched = 0
    for cpd in compounds:
        slp = to_slp1(cpd)
        candidates = [slp, re.sub(r"[Hm]$", "", slp), re.sub(r"aH$", "a", slp)]
        hit_k1 = next((c for c in candidates if c in mw_idx), None)
        if hit_k1:
            matched += 1
        results.append({
            "compound": cpd,
            "slp1": slp,
            "mw_k1": hit_k1 or "",
            "mw_L": mw_idx[hit_k1] if hit_k1 else "",
        })

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(
        json.dumps({"total": len(results), "matched": matched, "entries": results}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"csl-orig MW cross-ref: {matched}/{len(results)} compounds matched -> {OUT_PATH}")


if __name__ == "__main__":
    main()
