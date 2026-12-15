#!/usr/bin/env python3
"""Cross-family subtype agreement (Cohen's kappa & Krippendorff's alpha) for SC-H6.

Compares H5278 probe predictions (samasacakra/jev-subtype-choice-results.json)
against either:
  - a second-family prediction JSON (--other <path> with items[].{stem, predicted}), or
  - the gold curator labels (default human x model baseline).
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parent.parent
PROBE_PATH = REPO_ROOT / "samasacakra" / "jev-subtype-choice-results.json"

NON_TATPURUSA_PREFIXES = ("bv", "dv", "yatha", "samipa", "asamprati", "vipsa", "samrddhi", "vyrddhi", "arthabhava", "pascat", "saha", "adi")


def cohens_kappa(a: list[str], b: list[str]) -> float:
    n = len(a)
    if n == 0:
        return 0.0
    po = sum(1 for x, y in zip(a, b) if x == y) / n
    ca = Counter(a)
    cb = Counter(b)
    pe = sum((ca[k] / n) * (cb[k] / n) for k in set(a) | set(b))
    if pe >= 1.0:
        return 1.0 if po == 1.0 else 0.0
    return (po - pe) / (1.0 - pe)


def krippendorff_alpha_nominal(a: list[str], b: list[str]) -> float:
    """Nominal Krippendorff's alpha for 2 raters with no missing values."""
    n = len(a)
    if n == 0:
        return 0.0
    do = sum(1 for x, y in zip(a, b) if x != y) / n
    counts = Counter(a) + Counter(b)
    total = 2 * n
    de = 1.0 - sum(c * (c - 1) for c in counts.values()) / (total * (total - 1))
    if de == 0.0:
        return 1.0 if do == 0.0 else 0.0
    return 1.0 - (do / de)


def _is_non_tatpurusa(label: str) -> bool:
    return any(tok in label for tok in NON_TATPURUSA_PREFIXES)


def main() -> None:
    parser = argparse.ArgumentParser(description="SC-H6 cross-family agreement.")
    parser.add_argument("--other", type=Path, default=None, help="Second-family results JSON.")
    args = parser.parse_args()

    probe = json.loads(PROBE_PATH.read_text(encoding="utf-8"))
    items = probe.get("items", [])

    if args.other is not None:
        other_data = json.loads(args.other.read_text(encoding="utf-8"))
        other_map = {x["stem"]: x["predicted"] for x in other_data.get("items", [])}
        a = [x["predicted"] for x in items if x["stem"] in other_map]
        b = [other_map[x["stem"]] for x in items if x["stem"] in other_map]
        gold = [x["gold"] for x in items if x["stem"] in other_map]
        mode = f"model x model ({args.other.name})"
    else:
        a = [x["gold"] for x in items]
        b = [x["predicted"] for x in items]
        gold = a
        mode = "human (gold) x model (H5278 baseline)"

    non_tp_idx = [i for i, g in enumerate(gold) if _is_non_tatpurusa(g)]
    a_nt = [a[i] for i in non_tp_idx]
    b_nt = [b[i] for i in non_tp_idx]

    print(f"# SC-H6 Agreement: {mode}")
    print(f"All items (n={len(a)}): Cohen's kappa = {cohens_kappa(a, b):.4f} | Krippendorff's alpha = {krippendorff_alpha_nominal(a, b):.4f}")
    print(f"Non-tatpurusa (n={len(a_nt)}): Cohen's kappa = {cohens_kappa(a_nt, b_nt):.4f} | Krippendorff's alpha = {krippendorff_alpha_nominal(a_nt, b_nt):.4f}")


if __name__ == "__main__":
    main()
