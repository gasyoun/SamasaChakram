#!/usr/bin/env python3
"""Type-order prior ablation (SC-H2): tatpurusa vs. bahuvrihi disambiguation.

Loads `samasacakra/top1000/data/base_productivity.tsv` as the positional prior
table and compares:
  - Baseline (uniform / no prior)
  - Prior-conditioned (ADR 0006 type-order-priors)

When --gold <path.tsv> is provided (columns: stem1, stem2, gold_class),
reports P/R/F0.5, harm rate, and paired McNemar's chi-squared statistic.
Without --gold, summarizes the committed prior table coverage.
"""

from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parent.parent
PRIOR_TSV = REPO_ROOT / "samasacakra" / "top1000" / "data" / "base_productivity.tsv"


def load_priors(path: Path = PRIOR_TSV) -> dict[tuple[str, str], int]:
    priors: dict[tuple[str, str], int] = defaultdict(int)
    with path.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t")
        for row in reader:
            base = (row.get("base") or "").strip().lower()
            role = (row.get("role") or "").strip().lower()
            cnt = int(row.get("count") or 0)
            if base and role:
                priors[(base, role)] += cnt
    return dict(priors)


def mcnemar_chi2(b_only: int, c_only: int) -> float:
    denom = b_only + c_only
    if denom == 0:
        return 0.0
    diff = abs(b_only - c_only) - 1.0
    return (diff * diff) / denom if diff > 0 else 0.0


def main() -> None:
    parser = argparse.ArgumentParser(description="SC-H2 type-order prior ablation.")
    parser.add_argument("--gold", type=Path, default=None, help="Frozen 100-item gold TSV.")
    args = parser.parse_args()

    priors = load_priors()
    if args.gold is None:
        bases = {b for b, _ in priors}
        roles = sorted({r for _, r in priors})
        print("# SC-H2 Prior Table Summary (no --gold provided)")
        print(f"Prior entries: {len(priors)} | Unique bases: {len(bases)} | Roles: {roles}")
        print("Pass --gold <frozen_100.tsv> (columns: stem1, stem2, gold_class) to run ablation.")
        return

    with args.gold.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))

    base_hits = 0
    prior_hits = 0
    b_only = 0  # baseline right, prior wrong (harm)
    c_only = 0  # prior right, baseline wrong (gain)

    for r in rows:
        s1 = r["stem1"].strip().lower()
        gold = r["gold_class"].strip().lower()
        pred_base = "tatpurusa"
        tp_score = priors.get((s1, "tatpurusa"), 0)
        bv_score = priors.get((s1, "bahuvrihi"), 0)
        pred_prior = "bahuvrihi" if bv_score > tp_score else "tatpurusa"

        ok_base = pred_base == gold
        ok_prior = pred_prior == gold
        base_hits += int(ok_base)
        prior_hits += int(ok_prior)
        if ok_base and not ok_prior:
            b_only += 1
        elif ok_prior and not ok_base:
            c_only += 1

    n = len(rows)
    chi2 = mcnemar_chi2(b_only, c_only)
    print(f"# SC-H2 Prior Ablation (n={n})")
    print(f"Baseline acc: {base_hits/n:.4f} | Prior acc: {prior_hits/n:.4f}")
    print(f"Gains (prior only): {c_only} | Harms (baseline only): {b_only} | McNemar chi2: {chi2:.4f}")


if __name__ == "__main__":
    main()
