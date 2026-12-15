#!/usr/bin/env python3
"""Mine verified TYPE_QUESTIONS candidates by joining MWderivations/compounds/compounds.txt
with samasacakra/top1000/data/top1000_typed.tsv, excluding compounds already in
drumam/src/trainer_data.js.

Usage:
    python scripts/mine_trainer_candidates.py --compounds <path>/MWderivations/compounds/compounds.txt
"""
from __future__ import annotations

import argparse
import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_TYPED = ROOT / "samasacakra" / "top1000" / "data" / "top1000_typed.tsv"
DEFAULT_TRAINER = ROOT / "drumam" / "src" / "trainer_data.js"


def load_existing_compounds(trainer_js: Path) -> set[str]:
    text = trainer_js.read_text(encoding="utf-8")
    return set(re.findall(r"compound:\s*'([^']+)'", text))


def load_typed(typed_tsv: Path) -> dict[str, dict[str, str]]:
    with typed_tsv.open(encoding="utf-8", newline="") as f:
        return {row["compound"]: row for row in csv.DictReader(f, delimiter="\t")}


def load_reverse_classified(path: Path) -> dict[str, str]:
    """Map uttarapada -> class from MWderivations/issue15/compounds_reverse_classified.tsv."""
    with path.open(encoding="utf-8", newline="") as f:
        return {row["uttarapada"]: row["class"] for row in csv.DictReader(f, delimiter="\t")}


def load_both_sides(path: Path) -> dict[str, tuple[int, int]]:
    """Map word -> (as_left, as_right) from MWderivations/issue15/compounds_both_sides.tsv."""
    with path.open(encoding="utf-8", newline="") as f:
        return {
            row["word"]: (int(row["as_left"]), int(row["as_right"]))
            for row in csv.DictReader(f, delimiter="\t")
        }


def normalize_mw_child(child: str, parent: str) -> str:
    """Normalize MWderivations child token (e.g. '+deva', 'su—kara') to plain IAST."""
    s = (parent + child[1:]) if child.startswith("+") else child
    return s.replace("—", "").replace("-", "").replace("@", "")


def mine(
    compounds_path: Path,
    typed_tsv: Path,
    trainer_js: Path,
    limit: int,
    reverse_classes: dict[str, str] | None = None,
    both_sides: dict[str, tuple[int, int]] | None = None,
    exclude_taddhita: bool = False,
) -> list[dict[str, object]]:
    existing = load_existing_compounds(trainer_js)
    typed = load_typed(typed_tsv)
    seen: set[str] = set()
    candidates: list[dict[str, object]] = []

    with compounds_path.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or ":" not in line:
                continue
            parts = line.split(":", 2)
            if len(parts) < 3:
                continue
            _, parent, children_str = parts
            for child in children_str.split():
                norm = normalize_mw_child(child, parent)
                if norm in existing or norm in seen or norm not in typed:
                    continue
                row = typed[norm]
                if not row.get("type_fine"):
                    continue
                uttarapada = infer_uttarapada(norm, parent, row.get("members", ""))
                utt_class = reverse_classes.get(uttarapada, "") if reverse_classes else ""
                if exclude_taddhita and utt_class.startswith("TADDHITA_SUFFIX"):
                    continue
                seen.add(norm)
                item: dict[str, object] = {
                    "compound": norm,
                    "parent": parent,
                    "members": row.get("members", ""),
                    "type_coarse": row.get("type_coarse", ""),
                    "type_fine": row["type_fine"],
                }
                if reverse_classes is not None:
                    item["uttarapada_class"] = utt_class
                if both_sides is not None:
                    l_cnt, r_cnt = both_sides.get(parent, (0, 0))
                    item["parent_as_left"] = l_cnt
                    item["parent_as_right"] = r_cnt
                candidates.append(item)
                if limit and len(candidates) >= limit:
                    return candidates
    return candidates


def infer_uttarapada(child: str, parent: str, members: str) -> str:
    if members:
        parts = members.split()
        if len(parts) >= 2:
            return parts[-1]
    if parent and child.startswith(parent) and len(child) > len(parent):
        return child[len(parent):]
    return ""


def mine_contrast_pairs(compounds_path: Path, typed_tsv: Path, limit: int) -> list[dict[str, object]]:
    typed = load_typed(typed_tsv)
    by_key: dict[tuple[str, str], list[dict[str, str]]] = {}
    seen_pairs: set[tuple[str, str, str]] = set()

    with compounds_path.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or ":" not in line:
                continue
            parts = line.split(":", 2)
            if len(parts) < 3:
                continue
            _, parent, children_str = parts
            for child in children_str.split():
                norm = normalize_mw_child(child, parent)
                row = typed.get(norm, {})
                members = row.get("members", "")
                uttarapada = infer_uttarapada(norm, parent, members)
                item = {
                    "compound": norm,
                    "purvapada": parent,
                    "uttarapada": uttarapada,
                    "members": members,
                    "type_coarse": row.get("type_coarse", ""),
                    "type_fine": row.get("type_fine", ""),
                }
                for role, key in (("purvapada", parent), ("uttarapada", uttarapada)):
                    if not key or (role, key, norm) in seen_pairs:
                        continue
                    seen_pairs.add((role, key, norm))
                    by_key.setdefault((role, key), []).append(item)

    groups = []
    for (role, key), items in by_key.items():
        if len(items) < 2:
            continue
        types = sorted({it["type_coarse"] or it["type_fine"] for it in items if it["type_coarse"] or it["type_fine"]})
        groups.append({"role": role, "base": key, "types": types, "items": items})

    groups.sort(key=lambda g: (-len(g["types"]), -len(g["items"]), g["role"], g["base"]))
    return groups[:limit] if limit else groups


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--compounds", required=True, type=Path, help="Path to MWderivations/compounds/compounds.txt")
    ap.add_argument("--typed", default=DEFAULT_TYPED, type=Path)
    ap.add_argument("--trainer", default=DEFAULT_TRAINER, type=Path)
    ap.add_argument("--reverse-classified", type=Path, help="Path to MWderivations/issue15/compounds_reverse_classified.tsv")
    ap.add_argument("--both-sides", type=Path, help="Path to MWderivations/issue15/compounds_both_sides.tsv")
    ap.add_argument("--exclude-taddhita", action="store_true", help="Exclude compounds whose uttarapada is TADDHITA_SUFFIX*")
    ap.add_argument("--contrast-pairs", action="store_true", help="Group by pūrvapada with >=2 distinct samāsa types")
    ap.add_argument("--limit", default=50, type=int, help="Max candidates/groups to emit (0 = unlimited)")
    args = ap.parse_args()

    reverse_classes = load_reverse_classified(args.reverse_classified) if args.reverse_classified else None
    both_sides = load_both_sides(args.both_sides) if args.both_sides else None

    results = (
        mine_contrast_pairs(args.compounds, args.typed, args.limit)
        if args.contrast_pairs
        else mine(
            args.compounds,
            args.typed,
            args.trainer,
            args.limit,
            reverse_classes=reverse_classes,
            both_sides=both_sides,
            exclude_taddhita=args.exclude_taddhita,
        )
    )
    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
