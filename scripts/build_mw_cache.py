#!/usr/bin/env python3
"""Build a local gitignored SQLite cache from gasyoun/MWderivations.

Usage:
    python scripts/build_mw_cache.py --mw-dir ../MWderivations
"""
from __future__ import annotations

import argparse
import csv
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_OUT = ROOT / ".cache" / "mwderivations.sqlite"


def normalize_mw_child(child: str, parent: str) -> str:
    s = (parent + child[1:]) if child.startswith("+") else child
    return s.replace("—", "").replace("-", "").replace("@", "")


def build_cache(mw_dir: Path, out_path: Path) -> dict[str, int]:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if out_path.exists():
        out_path.unlink()

    conn = sqlite3.connect(out_path)
    cur = conn.cursor()
    cur.executescript(
        """
        CREATE TABLE compounds (
            parent TEXT NOT NULL,
            raw_child TEXT NOT NULL,
            norm_child TEXT NOT NULL
        );
        CREATE TABLE reverse_classified (
            uttarapada TEXT PRIMARY KEY,
            n_left_members INTEGER NOT NULL,
            class TEXT NOT NULL
        );
        CREATE TABLE both_sides (
            word TEXT PRIMARY KEY,
            as_left INTEGER NOT NULL,
            as_right INTEGER NOT NULL
        );
        """
    )

    comp_rows = []
    with (mw_dir / "compounds" / "compounds.txt").open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or ":" not in line:
                continue
            parts = line.split(":", 2)
            if len(parts) < 3:
                continue
            _, parent, children_str = parts
            for child in children_str.split():
                comp_rows.append((parent, child, normalize_mw_child(child, parent)))
    cur.executemany("INSERT INTO compounds VALUES (?, ?, ?)", comp_rows)

    rev_rows = []
    with (mw_dir / "issue15" / "compounds_reverse_classified.tsv").open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            rev_rows.append((r["uttarapada"], int(r["n_left_members"]), r["class"]))
    cur.executemany("INSERT INTO reverse_classified VALUES (?, ?, ?)", rev_rows)

    bs_rows = []
    with (mw_dir / "issue15" / "compounds_both_sides.tsv").open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            bs_rows.append((r["word"], int(r["as_left"]), int(r["as_right"])))
    cur.executemany("INSERT INTO both_sides VALUES (?, ?, ?)", bs_rows)

    cur.executescript(
        """
        CREATE INDEX idx_compounds_norm ON compounds(norm_child);
        CREATE INDEX idx_compounds_parent ON compounds(parent);
        """
    )
    conn.commit()
    conn.close()
    return {
        "compounds": len(comp_rows),
        "reverse_classified": len(rev_rows),
        "both_sides": len(bs_rows),
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--mw-dir", required=True, type=Path, help="Path to local MWderivations clone")
    ap.add_argument("--out", default=DEFAULT_OUT, type=Path, help="Output SQLite path")
    args = ap.parse_args()
    counts = build_cache(args.mw_dir, args.out)
    print(f"Built {args.out}: {counts}")


if __name__ == "__main__":
    main()
