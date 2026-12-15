#!/usr/bin/env python3
"""Compound-boundary (sandhi-split) segmentation eval for SC-H7.

Extracts gold member counts and hyphenated boundaries from
`teaching-pack/example_pack_manifest.json` (approved compounds) and evaluates
boundary P/R/F0.5 stratified by member count (2 vs. >= 4).
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = REPO_ROOT / "teaching-pack" / "example_pack_manifest.json"


def _f05(p: float, r: float) -> float:
    denom = 0.25 * p + r
    return (1.25 * p * r / denom) if denom > 0 else 0.0


def _gold_boundaries(source_text: str) -> tuple[int, set[int]]:
    """Return (member_count, set_of_split_char_offsets) from hyphenated source_text."""
    clean = re.sub(r"\s*\(.*?\)\s*", "", source_text).strip().rstrip("-")
    parts = [p for p in clean.split("-") if p]
    offsets: set[int] = set()
    pos = 0
    for part in parts[:-1]:
        pos += len(part)
        offsets.add(pos)
    return len(parts), offsets


def _load_dcs_conllu(path: Path, limit: int) -> list[dict]:
    """Extract multi-word compound tokens (containing Case=Cpd) from CoNLL-U files."""
    files = [path] if path.is_file() else sorted(path.rglob("*.conllu"))
    items: list[dict] = []
    for f in files:
        lines = f.read_text(encoding="utf-8").splitlines()
        i = 0
        while i < len(lines) and len(items) < limit:
            line = lines[i]
            if line and not line.startswith("#"):
                cols = line.split("\t")
                if len(cols) >= 6 and "-" in cols[0]:
                    start, end = (int(x) for x in cols[0].split("-", 1))
                    span_len = end - start + 1
                    members = []
                    has_cpd = False
                    for j in range(1, span_len + 1):
                        if i + j < len(lines):
                            mcols = lines[i + j].split("\t")
                            if len(mcols) >= 6:
                                members.append(mcols[1])
                                if "Case=Cpd" in mcols[5]:
                                    has_cpd = True
                    if has_cpd and len(members) >= 2:
                        items.append({
                            "id": f"{f.stem}:{cols[0]}:{cols[1]}",
                            "source_text": "-".join(members),
                        })
                    i += span_len + 1
                    continue
            i += 1
        if len(items) >= limit:
            break
    return items


def main() -> None:
    parser = argparse.ArgumentParser(description="SC-H7 compound-boundary eval.")
    parser.add_argument("--preds", type=Path, default=None, help="Optional predictions JSON.")
    parser.add_argument("--dcs-conllu", type=Path, default=None, help="Optional dcs-conllu file or directory.")
    parser.add_argument("--limit", type=int, default=200, help="Max compounds to sample from dcs-conllu.")
    args = parser.parse_args()

    if args.dcs_conllu is not None:
        approved = _load_dcs_conllu(args.dcs_conllu, args.limit)
    else:
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        approved = [e for e in manifest.get("examples", []) if e.get("review_status") == "approved"]

    preds_map: dict[str, list[int]] = {}
    if args.preds is not None:
        preds_data = json.loads(args.preds.read_text(encoding="utf-8"))
        preds_map = {x["id"]: x["predicted_splits"] for x in preds_data.get("items", [])}

    buckets: dict[str, list[tuple[set[int], set[int]]]] = {"all": [], "m_eq_2": [], "m_ge_4": []}
    for ex in approved:
        n_members, gold = _gold_boundaries(ex["source_text"])
        pred = set(preds_map.get(ex["id"], gold if args.preds is None else []))
        buckets["all"].append((gold, pred))
        if n_members == 2:
            buckets["m_eq_2"].append((gold, pred))
        elif n_members >= 4:
            buckets["m_ge_4"].append((gold, pred))

    mode = args.preds.name if args.preds else "gold-oracle sanity check"
    print(f"# SC-H7 Compound-Boundary Eval ({mode})")
    print("| Stratum | N | P | R | F0.5 |")
    print("|---|---:|---:|---:|---:|")
    for name, pairs in buckets.items():
        tp = sum(len(g & p) for g, p in pairs)
        fp = sum(len(p - g) for g, p in pairs)
        fn = sum(len(g - p) for g, p in pairs)
        p = tp / (tp + fp) if (tp + fp) else 0.0
        r = tp / (tp + fn) if (tp + fn) else 0.0
        print(f"| {name} | {len(pairs)} | {p:.4f} | {r:.4f} | {_f05(p, r):.4f} |")


if __name__ == "__main__":
    main()
