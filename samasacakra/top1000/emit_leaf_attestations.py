"""Emit per-leaf DCS attestation summary JSON from a top1000 classified JSONL."""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path


def emit_summary(rows: list[dict], top_n: int = 5) -> dict[str, dict]:
    """Aggregate classified compound rows into {leaf_id: {count, top_examples}}."""
    buckets: dict[str, list[tuple[int, str]]] = defaultdict(list)
    for r in rows:
        leaf = r.get("leaf_id") or r.get("leaf") or r.get("class")
        word = r.get("compound") or r.get("word") or r.get("iast")
        freq = int(r.get("freq") or r.get("count") or 1)
        if leaf and word:
            buckets[str(leaf)].append((freq, str(word)))
    out: dict[str, dict] = {}
    for leaf in sorted(buckets):
        items = sorted(buckets[leaf], key=lambda x: (-x[0], x[1]))
        out[leaf] = {
            "count": len(items),
            "top_examples": [w for _, w in items[:top_n]],
        }
    return out


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input", type=Path, required=True, help="Classified top1000 JSONL")
    p.add_argument(
        "--out",
        type=Path,
        default=Path(__file__).resolve().parent / "leaf_attestations.json",
    )
    p.add_argument("--top-n", type=int, default=5)
    args = p.parse_args()
    rows = [
        json.loads(line)
        for line in args.input.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    summary = emit_summary(rows, top_n=args.top_n)
    args.out.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {args.out} ({len(summary)} leaves)")


if __name__ == "__main__":
    main()
