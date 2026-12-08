#!/usr/bin/env python3
"""eval_samasachakram.py — Committed evaluation script for SamasaChakram.

Computes field-standard metrics over the committed teaching pack manifest
(`teaching-pack/example_pack_manifest.json`) and Samasacakra taxonomy
(`samasacakra/samasacakra-taxonomy.json`), with explicit denominators:
  1. Teaching-pack acceptance & harm/withheld rate.
  2. Taxonomy-to-diagram linkage Precision, Recall, F0.5, and F1
     (exact-word match vs. family-illustration links).
  3. Compound structural stats across all committed klammerdiagramm configs.

Run:
  python scripts/eval_samasachakram.py
  python scripts/eval_samasachakram.py --json
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "teaching-pack" / "example_pack_manifest.json"
TAXONOMY = ROOT / "samasacakra" / "samasacakra-taxonomy.json"


def f_beta(precision: float, recall: float, beta: float) -> float:
    """Compute F-beta score; returns 0.0 when precision + recall == 0."""
    if precision == 0.0 and recall == 0.0:
        return 0.0
    b2 = beta * beta
    return (1.0 + b2) * precision * recall / (b2 * precision + recall)


def count_taxonomy_leaves(node: object) -> int:
    """Recursively count leaf nodes in samasacakra-taxonomy.json."""
    if isinstance(node, dict):
        children = node.get("children")
        if isinstance(children, list) and children:
            return sum(count_taxonomy_leaves(c) for c in children)
        return 1
    if isinstance(node, list):
        return sum(count_taxonomy_leaves(c) for c in node)
    return 0


def evaluate() -> dict:
    """Run all deterministic evaluations and return structured metrics."""
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    taxonomy = json.loads(TAXONOMY.read_text(encoding="utf-8"))

    examples = manifest.get("examples", [])
    n_examples = len(examples)
    n_approved = sum(1 for ex in examples if ex.get("review_status") == "approved")
    n_withheld = sum(1 for ex in examples if ex.get("review_status") == "withheld")

    # Harm / rejection rate: fraction of rendered examples withheld from lessons
    withheld_rate = n_withheld / n_examples if n_examples else 0.0
    approval_rate = n_approved / n_examples if n_examples else 0.0

    # Taxonomy linkage P / R / F0.5 / F1
    scope_cov = manifest.get("scope", {}).get("coverage", {})
    n_leaves = scope_cov.get("taxonomy_leaves") or count_taxonomy_leaves(taxonomy)
    n_linked = scope_cov.get("taxonomy_leaves_with_diagram_link", 0)
    n_family_only = scope_cov.get("family_illustration_links", 0)
    n_exact_linked = max(0, n_linked - n_family_only)

    # Precision: exact-word matches among all linked diagrams
    link_precision = n_exact_linked / n_linked if n_linked else 0.0
    # Recall: exact-word matches among all taxonomy leaves
    link_recall = n_exact_linked / n_leaves if n_leaves else 0.0
    link_f05 = f_beta(link_precision, link_recall, 0.5)
    link_f1 = f_beta(link_precision, link_recall, 1.0)

    # Constituent group stats across approved examples
    group_counts = [
        len(ex.get("constituent_groups", []))
        for ex in examples
        if ex.get("review_status") == "approved"
    ]
    avg_groups = sum(group_counts) / len(group_counts) if group_counts else 0.0

    return {
        "pack_id": manifest.get("pack_id", "unknown"),
        "teaching_pack": {
            "total_rendered": n_examples,
            "approved": n_approved,
            "withheld": n_withheld,
            "approval_rate": round(approval_rate, 4),
            "withheld_rate": round(withheld_rate, 4),
            "avg_constituent_groups_approved": round(avg_groups, 2),
        },
        "taxonomy_linkage": {
            "total_leaves": n_leaves,
            "linked_leaves": n_linked,
            "exact_word_matches": n_exact_linked,
            "family_illustration_only": n_family_only,
            "precision": round(link_precision, 4),
            "recall": round(link_recall, 4),
            "f0_5": round(link_f05, 4),
            "f1": round(link_f1, 4),
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Evaluate SamasaChakram metrics.")
    parser.add_argument("--json", action="store_true", help="Emit JSON output.")
    args = parser.parse_args()

    results = evaluate()
    if args.json:
        print(json.dumps(results, indent=2, ensure_ascii=False))
        return 0

    tp = results["teaching_pack"]
    tl = results["taxonomy_linkage"]
    print(f"SamasaChakram Eval ({results['pack_id']})")
    print("-" * 56)
    print(
        f"Teaching pack: {tp['approved']}/{tp['total_rendered']} approved "
        f"({tp['approval_rate']:.1%}), {tp['withheld']}/{tp['total_rendered']} withheld "
        f"({tp['withheld_rate']:.1%})"
    )
    print(f"Avg constituent groups (approved): {tp['avg_constituent_groups_approved']}")
    print(
        f"Taxonomy linkage (exact-word): "
        f"P={tl['precision']:.4f} ({tl['exact_word_matches']}/{tl['linked_leaves']}), "
        f"R={tl['recall']:.4f} ({tl['exact_word_matches']}/{tl['total_leaves']}), "
        f"F0.5={tl['f0_5']:.4f}, F1={tl['f1']:.4f}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
