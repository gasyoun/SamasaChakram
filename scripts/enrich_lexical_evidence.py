#!/usr/bin/env python3
"""Enrich teaching-pack examples with CDSL/csl-apidev lexical frequency evidence.

Reads `teaching-pack/example_pack_manifest.json` (approved examples), extracts
compound members, converts them to SLP1 via `sanskrit_util.to_slp1` (with
`indic_transliteration` fallback), and looks up attested frequencies in
`../csl-apidev/simple-search/wf0/word_frequency_norm.txt` when available.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = REPO_ROOT / "teaching-pack" / "example_pack_manifest.json"
DEFAULT_WF0 = REPO_ROOT.parent / "csl-apidev" / "simple-search" / "wf0" / "word_frequency_norm.txt"
DEFAULT_MW = REPO_ROOT.parent / "csl-orig" / "v02" / "mw" / "mw.txt"

from _sanskrit_util import to_slp1 as _to_slp1


def _load_wf0(path: Path) -> dict[str, int]:
    freq: dict[str, int] = {}
    if not path.is_file():
        return freq
    with path.open(encoding="utf-8-sig") as fh:
        for line in fh:
            parts = line.split()
            if len(parts) >= 2:
                try:
                    freq[parts[0]] = int(parts[1])
                except ValueError:
                    continue
    return freq


def _extract_members(source_text: str) -> list[str]:
    clean = re.sub(r"\s*\(.*?\)\s*", "", source_text).strip().rstrip("-")
    return [p.strip() for p in clean.split("-") if p.strip()]


def _load_mw_headwords(path: Path) -> set[str]:
    headwords: set[str] = set()
    if not path.is_file():
        return headwords
    k1_re = re.compile(r"<k1>([^<]+)")
    with path.open(encoding="utf-8", errors="ignore") as fh:
        for line in fh:
            if line.startswith("<L>"):
                m = k1_re.search(line)
                if m:
                    headwords.add(m.group(1))
    return headwords


def _lookup_wf0(slp1: str, freq: dict[str, int]) -> tuple[str, int]:
    """Look up SLP1 form in wf0, falling back to simple sandhi/stem normalizations."""
    if slp1 in freq:
        return slp1, freq[slp1]
    candidates = [
        slp1.rstrip("HM"),
        re.sub(r"[HM]$", "a", slp1),
        re.sub(r"o$", "as", slp1),
        re.sub(r"r$", "s", slp1),
    ]
    for cand in candidates:
        if cand and cand in freq:
            return cand, freq[cand]
    return slp1, 0


def main() -> None:
    parser = argparse.ArgumentParser(description="Enrich teaching-pack examples with CDSL lexical evidence.")
    parser.add_argument("--wf0", type=Path, default=DEFAULT_WF0, help="Path to word_frequency_norm.txt.")
    parser.add_argument("--mw", type=Path, default=DEFAULT_MW, help="Path to csl-orig mw.txt.")
    parser.add_argument("--out", type=Path, default=None, help="Optional output JSON path.")
    args = parser.parse_args()

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    approved = [e for e in manifest.get("examples", []) if e.get("review_status") == "approved"]
    freq = _load_wf0(args.wf0)
    mw_k1 = _load_mw_headwords(args.mw)

    records = []
    total_members = 0
    wf0_attested = 0
    mw_attested = 0
    for ex in approved:
        members = _extract_members(ex["source_text"])
        ev = []
        for m in members:
            slp1 = _to_slp1(m)
            matched_slp1, f = _lookup_wf0(slp1, freq)
            total_members += 1
            if f > 0:
                wf0_attested += 1
                source = "csl-apidev/wf0"
            elif slp1 in mw_k1 or matched_slp1 in mw_k1:
                mw_attested += 1
                source = "csl-orig/mw"
            else:
                source = "unattested"
            ev.append({
                "surface_iast": m,
                "lemma_slp1": matched_slp1,
                "csl_wf0_freq": f,
                "source": source,
            })
        records.append({"id": ex["id"], "members": ev})

    if args.out is not None:
        args.out.write_text(json.dumps({"examples": records}, ensure_ascii=False, indent=2), encoding="utf-8")

    total_attested = wf0_attested + mw_attested
    print(f"Enriched {len(records)} approved examples ({total_attested}/{total_members} attested: {wf0_attested} wf0, {mw_attested} mw)")


if __name__ == "__main__":
    main()
