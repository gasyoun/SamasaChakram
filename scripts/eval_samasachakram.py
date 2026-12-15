#!/usr/bin/env python3
"""Depth-stratified evaluation and F0.5/F1 reporting for SamasaChakram (SC-H1).

Reads:
  - teaching-pack/example_pack_manifest.json (approved compounds + constituent_groups)
  - samasacakra/jev-subtype-choice-results.json (H5278 probe predictions)

Computes exact-leaf accuracy, macro-F1, F0.5, and Spearman rho between
constituent-group depth and error rate.
"""

from __future__ import annotations

import argparse
import json
import math
from collections import defaultdict
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = REPO_ROOT / "teaching-pack" / "example_pack_manifest.json"
PROBE_PATH = REPO_ROOT / "samasacakra" / "jev-subtype-choice-results.json"
TAXONOMY_PATH = REPO_ROOT / "samasacakra" / "samasacakra-taxonomy.json"
PILOT_DATA_PATH = REPO_ROOT / "samasacakra" / "pilot_data.json"


def _f_beta(precision: float, recall: float, beta: float) -> float:
    if precision + recall == 0:
        return 0.0
    b2 = beta * beta
    denom = b2 * precision + recall
    return (1.0 + b2) * precision * recall / denom if denom > 0 else 0.0


def _macro_f1(items: list[dict]) -> float:
    labels = sorted({x["gold"] for x in items} | {x["predicted"] for x in items})
    if not labels:
        return 0.0
    f1s: list[float] = []
    for label in labels:
        tp = sum(1 for x in items if x["gold"] == label and x["predicted"] == label)
        fp = sum(1 for x in items if x["gold"] != label and x["predicted"] == label)
        fn = sum(1 for x in items if x["gold"] == label and x["predicted"] != label)
        p = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        r = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f1s.append(_f_beta(p, r, 1.0))
    return sum(f1s) / len(f1s)


def _rank_average(values: list[float]) -> list[float]:
    indexed = sorted(enumerate(values), key=lambda pair: pair[1])
    ranks = [0.0] * len(values)
    i = 0
    while i < len(indexed):
        j = i + 1
        while j < len(indexed) and indexed[j][1] == indexed[i][1]:
            j += 1
        avg_rank = (i + j - 1) / 2.0 + 1.0
        for k in range(i, j):
            ranks[indexed[k][0]] = avg_rank
        i = j
    return ranks


def _spearman_rho(xs: list[float], ys: list[float]) -> float | None:
    if len(xs) < 2 or len(xs) != len(ys):
        return None
    rx = _rank_average(xs)
    ry = _rank_average(ys)
    mx = sum(rx) / len(rx)
    my = sum(ry) / len(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den_x = math.sqrt(sum((a - mx) ** 2 for a in rx))
    den_y = math.sqrt(sum((b - my) ** 2 for b in ry))
    if den_x == 0 or den_y == 0:
        return None
    return num / (den_x * den_y)


def _load_manifest_depths(manifest_path: Path) -> dict[str, int]:
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    depths: dict[str, int] = {}
    for ex in data.get("examples", []):
        if ex.get("review_status") != "approved":
            continue
        depth = len(ex.get("constituent_groups", []))
        ex_id = ex.get("id", "")
        if ex_id:
            depths[ex_id] = depth
        cfg = ex.get("provenance", {}).get("config", "")
        if cfg:
            stem = Path(cfg).stem.removeprefix("klammerdiagramm-")
            depths[stem] = depth
    return depths


def evaluate(manifest_path: Path = MANIFEST_PATH, probe_path: Path = PROBE_PATH) -> dict:
    depths_by_stem = _load_manifest_depths(manifest_path)
    probe = json.loads(probe_path.read_text(encoding="utf-8"))
    items = probe.get("items", [])

    enriched: list[dict] = []
    unmatched: list[str] = []
    for item in items:
        stem = item["stem"]
        depth = depths_by_stem.get(stem)
        if depth is None:
            unmatched.append(stem)
            continue
        gold = "prathama" if item["gold"] == "ekadesin" else item["gold"]
        pred = "prathama" if item["predicted"] == "ekadesin" else item["predicted"]
        hit = gold == pred
        enriched.append({
            "stem": stem,
            "depth": depth,
            "gold": gold,
            "predicted": pred,
            "confidence": float(item.get("confidence", 0.0)),
            "hit": hit,
            "error": 0.0 if hit else 1.0,
        })

    def _summarize(subset: list[dict]) -> dict:
        n = len(subset)
        hits = sum(1 for x in subset if x["hit"])
        acc = hits / n if n else 0.0
        mean_conf = sum(x["confidence"] for x in subset) / n if n else 0.0
        gated = [x for x in subset if x["confidence"] >= 0.60]
        gate_cov = len(gated) / n if n else 0.0
        gate_prec = (sum(1 for x in gated if x["hit"]) / len(gated)) if gated else 0.0
        # For single-label classification over n items, micro-P = micro-R = acc,
        # so micro-F0.5 = acc; we also report macro-F1 across present classes.
        return {
            "n": n,
            "hits": hits,
            "accuracy": round(acc, 4),
            "f05": round(_f_beta(acc, acc, 0.5), 4),
            "macro_f1": round(_macro_f1(subset), 4),
            "mean_conf": round(mean_conf, 4),
            "ece": round(abs(mean_conf - acc), 4),
            "gate_060_cov": round(gate_cov, 4),
            "gate_060_prec": round(gate_prec, 4),
        }

    strata = {
        "all": _summarize(enriched),
        "d_eq_2": _summarize([x for x in enriched if x["depth"] == 2]),
        "d_ge_3": _summarize([x for x in enriched if x["depth"] >= 3]),
    }

    by_depth: dict[int, list[dict]] = defaultdict(list)
    for x in enriched:
        by_depth[x["depth"]].append(x)
    exact_depths = {str(d): _summarize(by_depth[d]) for d in sorted(by_depth)}

    rho = _spearman_rho(
        [float(x["depth"]) for x in enriched],
        [x["error"] for x in enriched],
    )

    return {
        "probe": probe.get("probe", "unknown"),
        "model": probe.get("model", "unknown"),
        "n_matched": len(enriched),
        "unmatched_stems": unmatched,
        "spearman_rho_depth_vs_error": round(rho, 4) if rho is not None else None,
        "strata": strata,
        "by_exact_depth": exact_depths,
    }


def evaluate_wheel_coverage(
    taxonomy_path: Path = TAXONOMY_PATH,
    manifest_path: Path = MANIFEST_PATH,
) -> dict:
    """Compute SC-H3 wheel coverage funnel: total -> linked -> exact-word."""
    tax = json.loads(taxonomy_path.read_text(encoding="utf-8"))
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    cov = manifest.get("scope", {}).get("coverage", {})

    leaves: list[dict] = []

    def _walk(node: object) -> None:
        if isinstance(node, dict):
            if "id" in node and "children" not in node and "subtypes" not in node:
                leaves.append(node)
            for v in node.values():
                _walk(v)
        elif isinstance(node, list):
            for x in node:
                _walk(x)

    _walk(tax)
    total_leaves = cov.get("taxonomy_leaves", len(leaves))
    linked = sum(1 for l in leaves if l.get("diagram"))
    family_links = cov.get("family_illustration_links", 0)
    exact_word = max(0, linked - family_links)

    precision = exact_word / linked if linked else 0.0
    recall = exact_word / total_leaves if total_leaves else 0.0
    return {
        "total_leaves": total_leaves,
        "linked_leaves": linked,
        "family_illustration_links": family_links,
        "exact_word_links": exact_word,
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f05": round(_f_beta(precision, recall, 0.5), 4),
        "f1": round(_f_beta(precision, recall, 1.0), 4),
    }


def _gini(values: list[float]) -> float:
    n = len(values)
    total = sum(values)
    if n == 0 or total == 0:
        return 0.0
    sorted_vals = sorted(values)
    weighted = sum((i + 1) * v for i, v in enumerate(sorted_vals))
    return (2.0 * weighted) / (n * total) - (n + 1) / n


def evaluate_corpus_gini(
    pilot_path: Path = PILOT_DATA_PATH,
    total_leaves: int = 58,
) -> dict:
    """Compute SC-H5 Gini coefficient and cumulative coverage over the 58-leaf wheel."""
    data = json.loads(pilot_path.read_text(encoding="utf-8"))
    entries = data.get("frequency", {}).get("entries", [])
    counts = sorted([float(e.get("count", 0)) for e in entries], reverse=True)
    padded = counts + [0.0] * max(0, total_leaves - len(counts))
    total_count = sum(counts)
    top5_pct = (sum(counts[:5]) / total_count * 100.0) if total_count else 0.0
    top10_pct = (sum(counts[:10]) / total_count * 100.0) if total_count else 0.0
    top15_pct = (sum(counts[:15]) / total_count * 100.0) if total_count else 0.0
    return {
        "n_mapped_entries": len(entries),
        "total_leaves": total_leaves,
        "total_count": int(total_count),
        "gini_58_leaves": round(_gini(padded), 4),
        "top5_pct": round(top5_pct, 2),
        "top10_pct": round(top10_pct, 2),
        "top15_pct": round(top15_pct, 2),
    }


def _print_report(result: dict) -> None:
    print(f"# SamasaChakram SC-H1 Depth-Stratified Eval ({result['model']})")
    print(f"Matched items: {result['n_matched']} | Unmatched: {len(result['unmatched_stems'])}")
    print(f"Spearman rho (depth vs. error): {result['spearman_rho_depth_vs_error']}\n")
    print("| Stratum | N | Hits | Accuracy | F0.5 | Macro-F1 | Mean Conf | ECE | Gate>=0.6 Cov | Gate>=0.6 Prec |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for name, s in result["strata"].items():
        print(
            f"| {name} | {s['n']} | {s['hits']} | "
            f"{s['accuracy']:.4f} | {s['f05']:.4f} | {s['macro_f1']:.4f} | {s['mean_conf']:.4f} | "
            f"{s['ece']:.4f} | {s['gate_060_cov']:.4f} | {s['gate_060_prec']:.4f} |"
        )
    print("\n## By Exact Depth (`len(constituent_groups)`)")
    print("| Depth | N | Hits | Accuracy | F0.5 | Macro-F1 | Mean Conf |")
    print("|---:|---:|---:|---:|---:|---:|---:|")
    for d, s in result["by_exact_depth"].items():
        print(
            f"| {d} | {s['n']} | {s['hits']} | "
            f"{s['accuracy']:.4f} | {s['f05']:.4f} | {s['macro_f1']:.4f} | {s['mean_conf']:.4f} |"
        )


    print("\n## SC-H3 Wheel Coverage Funnel")
    wc = result["wheel_coverage"]
    print(
        f"Leaves: {wc['total_leaves']} | Linked: {wc['linked_leaves']} | "
        f"Exact-Word: {wc['exact_word_links']} (Family-Illustration: {wc['family_illustration_links']})"
    )
    print(
        f"Precision: {wc['precision']:.4f} | Recall: {wc['recall']:.4f} | "
        f"F0.5: {wc['f05']:.4f} | F1: {wc['f1']:.4f}"
    )
    print("\n## SC-H5 Corpus Frequency vs. 58-Leaf Wheel")
    cg = result["corpus_gini"]
    print(
        f"Mapped entries: {cg['n_mapped_entries']} / {cg['total_leaves']} leaves | "
        f"Total count: {cg['total_count']} | Gini (58 leaves): {cg['gini_58_leaves']:.4f}"
    )
    print(
        f"Cumulative share: Top 5 = {cg['top5_pct']:.2f}% | "
        f"Top 10 = {cg['top10_pct']:.2f}% | Top 15 = {cg['top15_pct']:.2f}%"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="SC-H1, SC-H3 & SC-H5 evaluation.")
    parser.add_argument("--probe", type=Path, default=PROBE_PATH, help="Probe results JSON path.")
    parser.add_argument("--json", action="store_true", help="Emit JSON instead of Markdown.")
    args = parser.parse_args()
    result = evaluate(probe_path=args.probe)
    result["wheel_coverage"] = evaluate_wheel_coverage()
    result["corpus_gini"] = evaluate_corpus_gini(
        total_leaves=result["wheel_coverage"]["total_leaves"]
    )
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        _print_report(result)


if __name__ == "__main__":
    main()
