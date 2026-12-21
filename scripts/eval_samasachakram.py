#!/usr/bin/env python3
"""Depth-stratified, confusion-matrix, and DepNeCTI span evaluation for SamasaChakram (SC-H1).

Reads:
  - teaching-pack/example_pack_manifest.json (19 approved compounds + klammerdiagramm ASTs)
  - samasacakra/jev-subtype-choice-results.json (H5278 probe predictions, or --probe / --all-probes)
  - samasacakra/samasacakra-taxonomy.json (58-leaf -> 4-class macro mapping)

Computes exact-leaf accuracy, macro-F1, F0.5, Spearman rho between constituent-group
depth and error rate, 4x4 macro-class confusion matrices, and DepNeCTI-aligned
Unlabeled Span Score (USS F1/F0.5) & Exact Match (EM) for branching baselines.
"""

from __future__ import annotations

import argparse
import json
import math
from collections import defaultdict
from collections.abc import Callable
from pathlib import Path

try:
    from scripts.eval_cross_family_kappa import load_class_map, normalize_label
except ModuleNotFoundError:  # pragma: no cover - direct script invocation
    from eval_cross_family_kappa import load_class_map, normalize_label

REPO_ROOT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = REPO_ROOT / "teaching-pack" / "example_pack_manifest.json"
PROBE_PATH = REPO_ROOT / "samasacakra" / "jev-subtype-choice-results.json"
ALL_PROBE_PATHS: tuple[Path, ...] = (
    PROBE_PATH,
    REPO_ROOT / "samasacakra" / "sc_h6_deepseek_flash_results.json",
    REPO_ROOT / "samasacakra" / "sc_h6_qwen4_35b_results.json",
    REPO_ROOT / "samasacakra" / "sc_h6_nemotron_3_5_results.json",
)
TAXONOMY_PATH = REPO_ROOT / "samasacakra" / "samasacakra-taxonomy.json"
PILOT_DATA_PATH = REPO_ROOT / "samasacakra" / "pilot_data.json"
CORPUS_POPULATION_PATH = REPO_ROOT / "samasacakra" / "corpus_population.json"
MACRO_CLASSES: tuple[str, ...] = ("avyayibhava", "tatpurusa", "bahuvrihi", "dvandva")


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


def evaluate(
    manifest_path: Path = MANIFEST_PATH,
    probe_path: Path = PROBE_PATH,
    taxonomy_path: Path = TAXONOMY_PATH,
) -> dict:
    depths_by_stem = _load_manifest_depths(manifest_path)
    class_map = load_class_map(taxonomy_path)
    probe = json.loads(probe_path.read_text(encoding="utf-8"))
    items = probe.get("items", [])

    enriched: list[dict] = []
    unmatched: list[str] = []
    macro_confusion: dict[str, dict[str, int]] = {
        g: {p: 0 for p in MACRO_CLASSES} for g in MACRO_CLASSES
    }
    macro_items: list[dict] = []
    for item in items:
        stem = item["stem"]
        depth = depths_by_stem.get(stem)
        if depth is None:
            unmatched.append(stem)
            continue
        gold = normalize_label(item["gold"])
        pred = normalize_label(item["predicted"])
        gold_cls = class_map[gold]
        pred_cls = class_map[pred]
        macro_confusion[gold_cls][pred_cls] += 1
        macro_items.append({"gold": gold_cls, "predicted": pred_cls})
        hit = gold == pred
        enriched.append({
            "stem": stem,
            "depth": depth,
            "gold": gold,
            "predicted": pred,
            "gold_class": gold_cls,
            "pred_class": pred_cls,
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
        "d_eq_1": _summarize([x for x in enriched if x["depth"] == 1]),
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
    macro_hits = sum(macro_confusion[c][c] for c in MACRO_CLASSES)
    n_matched = len(enriched)

    return {
        "probe": probe.get("probe", "unknown"),
        "model": probe.get("model", "unknown"),
        "n_matched": n_matched,
        "unmatched_stems": unmatched,
        "spearman_rho_depth_vs_error": round(rho, 4) if rho is not None else None,
        "strata": strata,
        "by_exact_depth": exact_depths,
        "macro_4class": {
            "n": n_matched,
            "hits": macro_hits,
            "accuracy": round(macro_hits / n_matched, 4) if n_matched else 0.0,
            "macro_f1": round(_macro_f1(macro_items), 4),
            "confusion_matrix": macro_confusion,
        },
    }


def extract_bracket_spans(cfg: dict) -> set[tuple[int, int]]:
    """Extract constituent token-index spans (lo, hi) from a klammerdiagramm JSON AST."""
    spans_by_label: dict[str, tuple[int, int]] = {}
    all_spans: set[tuple[int, int]] = set()
    for node in cfg.get("nodes", []):
        lbl, left, right = node[0], node[1], node[2]
        children: list[int | str] = []
        if isinstance(left, list):
            children.extend(left)
            if right is not None:
                children.append(right)
        else:
            if left is not None:
                children.append(left)
            if right is not None:
                children.append(right)
        resolved = [
            (c, c) if isinstance(c, int) else spans_by_label[c] for c in children
        ]
        span = (min(s[0] for s in resolved), max(s[1] for s in resolved))
        spans_by_label[lbl] = span
        all_spans.add(span)
    return all_spans


def right_branch_spans(n_tokens: int) -> set[tuple[int, int]]:
    """Deterministic right-branching constituency spans for n_tokens >= 2."""
    return {(i, n_tokens - 1) for i in range(n_tokens - 2, -1, -1)} if n_tokens >= 2 else set()


def left_branch_spans(n_tokens: int) -> set[tuple[int, int]]:
    """Deterministic left-branching constituency spans for n_tokens >= 2."""
    return {(0, i) for i in range(1, n_tokens)} if n_tokens >= 2 else set()


def _score_span_set(
    items: list[dict],
    pred_fn: Callable[[int], set[tuple[int, int]]],
    internal_only: bool = False,
) -> dict:
    tp = fp = fn = exact_matches = 0
    for item in items:
        n_tok = item["n_tokens"]
        root = (0, n_tok - 1)
        gold = {s for s in item["gold_spans"] if not internal_only or s != root}
        pred = {s for s in pred_fn(n_tok) if not internal_only or s != root}
        tp += len(gold & pred)
        fp += len(pred - gold)
        fn += len(gold - pred)
        if gold == pred:
            exact_matches += 1
    p = tp / (tp + fp) if (tp + fp) else 0.0
    r = tp / (tp + fn) if (tp + fn) else 0.0
    n_items = len(items)
    return {
        "n_compounds": n_items,
        "gold_spans": tp + fn,
        "pred_spans": tp + fp,
        "tp": tp,
        "precision": round(p, 4),
        "recall": round(r, 4),
        "f05": round(_f_beta(p, r, 0.5), 4),
        "uss_f1": round(_f_beta(p, r, 1.0), 4),
        "em": round(exact_matches / n_items, 4) if n_items else 0.0,
    }


def evaluate_bracket_spans(manifest_path: Path = MANIFEST_PATH) -> dict:
    """Evaluate DepNeCTI-style bracket spans over approved teaching-pack compounds."""
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    root_dir = manifest_path.resolve().parent.parent
    items: list[dict] = []
    for ex in manifest.get("examples", []):
        if ex.get("review_status") != "approved":
            continue
        cfg_rel = ex.get("provenance", {}).get("config", "")
        if not cfg_rel:
            continue
        cfg = json.loads((root_dir / cfg_rel).read_text(encoding="utf-8"))
        items.append({
            "id": ex["id"],
            "n_tokens": len(cfg.get("tokens", [])),
            "gold_spans": extract_bracket_spans(cfg),
        })

    strata_defs = {
        "all": items,
        "n_eq_2": [x for x in items if x["n_tokens"] == 2],
        "n_ge_3": [x for x in items if x["n_tokens"] >= 3],
        "n_ge_4": [x for x in items if x["n_tokens"] >= 4],
    }
    baselines: dict[str, dict] = {}
    for bname, bfn in (("right_branching", right_branch_spans), ("left_branching", left_branch_spans)):
        baselines[bname] = {
            sname: {
                "all_spans": _score_span_set(sub, bfn, internal_only=False),
                "internal_spans": _score_span_set(sub, bfn, internal_only=True),
            }
            for sname, sub in strata_defs.items()
        }
    return {"n_approved": len(items), "baselines": baselines}


def evaluate_corpus_population(json_path: Path = CORPUS_POPULATION_PATH) -> dict:
    """Read the committed corpus compound-population aggregates (SC-H5 corpus lens).

    The aggregates are computed once by `scripts/build_corpus_population.py`
    from the Kompozity names.csv mirror (proper-name compounds; gitignored
    cache) and committed as `samasacakra/corpus_population.json` — the eval
    reads the committed store, so this stays offline/CI-safe.
    """
    data = json.loads(json_path.read_text(encoding="utf-8"))
    return {
        "source_dataset": data["source"]["dataset"],
        "kosha_id": data["source"]["kosha_id"],
        "license": data["source"]["license"],
        "source_sha256_head": data["source"]["sha256"][:16],
        "population": data["population"],
        "scope_note": data["scope_note"],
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
            if "id" in node and not any(
                k in node for k in ("classes", "families", "leaves", "children", "subtypes")
            ):
                leaves.append(node)
            for v in node.values():
                _walk(v)
        elif isinstance(node, list):
            for x in node:
                _walk(x)

    _walk(tax)
    total_leaves = cov.get("taxonomy_leaves", len(leaves))
    linked = sum(1 for l in leaves if l.get("diagram"))
    audit_links = manifest.get("taxonomy_link_audit", {}).get("family_illustration_links")
    audit_count = len(audit_links) if isinstance(audit_links, list) else 0
    cov_count = int(cov.get("family_illustration_links", 0) or 0)
    family_links = max(audit_count, cov_count)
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


def lorenz_curve_58leaves(counts: list[float], total_leaves: int = 58) -> dict:
    """Compute Lorenz curve data for 58-wheel leaves given certified share counts.

    Only the certified leaves (those with measured Table-5 shares) contribute to the
    Gini; uncertified leaves are excluded per ADR 0002 (not folded in as zeros).
    Returns x/y arrays for the step-function Lorenz curve and summary stats.
    """
    n = total_leaves
    # Sort counts descending (already done by caller if needed)
    sorted_counts = sorted(counts, reverse=True)
    certified = len(sorted_counts)
    # Total measured corpus share
    total_measured = sum(sorted_counts)
    # Build cumulative shares: after each of the certified leaves, and then flat for the rest
    cum_shares = []
    cumulative = 0.0
    for i in range(n):
        if i < certified:
            cumulative += sorted_counts[i] / total_measured if total_measured else 0.0
        cum_shares.append(cumulative)
    # x values: leaf rank proportion (1/n, 2/n, ..., 1.0)
    x_vals = [(i + 1) / n for i in range(n)]
    # The Lorenz curve points: (0,0) start, then (x, cum) for each leaf
    # We prepend (0, 0)
    lorenz_x = [0.0] + x_vals
    lorenz_y = [0.0] + cum_shares
    # Compute Gini from the certified shares only
    gini = round(_gini(sorted_counts), 4) if certified > 0 else 0.0
    # Top-pct calculations
    top5_pct = round(sum(sorted_counts[:5]) / total_measured * 100.0, 2) if total_measured else 0.0
    top10_pct = round(sum(sorted_counts[:10]) / total_measured * 100.0, 2) if total_measured else 0.0
    top15_pct = round(sum(sorted_counts[:15]) / total_measured * 100.0, 2) if total_measured else 0.0
    return {
        "lorenz_x": lorenz_x,
        "lorenz_y": lorenz_y,
        "n_leaves": n,
        "n_certified": certified,
        "n_uncertified": n - certified,
        "total_measured": int(total_measured),
        "gini_certified_shares": gini,
        "top5_pct": top5_pct,
        "top10_pct": top10_pct,
        "top15_pct": top15_pct,
        "certified_leaves_note": (
            f"{certified} leaves have measured Table-5 corpus shares; "
            f"{n - certified} leaves are uncertified (ADR 0002: not folded in as zeros)."
        ),
    }


def evaluate_corpus_gini(
    pilot_path: Path = PILOT_DATA_PATH,
    total_leaves: int = 58,
) -> dict:
    """Compute SC-H5 Gini over the CERTIFIED corpus-share leaves (no zero-padding artifact).

    Pre-A3 the 10 certified paper-table shares were padded with 48 zeros as if
    the unmapped leaves measured zero — the Gini then measured the padding, not
    the corpus.  The certified/uncertified split is now explicit: the Gini runs
    over the certified shares only, and the uncertified leaf count is reported
    instead of being folded in as zeros.
    """
    data = json.loads(pilot_path.read_text(encoding="utf-8"))
    entries = [e for e in data.get("frequency", {}).get("entries", []) if e.get("kind") == "share"]
    counts = sorted([float(e.get("count", 0)) for e in entries], reverse=True)
    certified = len(counts)
    uncertified = max(0, total_leaves - certified)
    total_count = sum(counts)
    top5_pct = (sum(counts[:5]) / total_count * 100.0) if total_count else 0.0
    top10_pct = (sum(counts[:10]) / total_count * 100.0) if total_count else 0.0
    top15_pct = (sum(counts[:15]) / total_count * 100.0) if total_count else 0.0
    return {
        "n_mapped_entries": certified,
        "uncertified_leaves": uncertified,
        "gini_scope_note": (
            f"Gini over the {certified} certified paper-table shares only; {uncertified} leaves "
            "have no certified corpus share (ADR 0002 exact-match discipline) and are NOT "
            "folded in as zeros (pre-A3 padding artifact removed)."
        ),
        "total_leaves": total_leaves,
        "total_count": int(total_count),
        "gini_certified_shares": round(_gini(counts), 4),
        "top5_pct": round(top5_pct, 2),
        "top10_pct": round(top10_pct, 2),
        "top15_pct": round(top15_pct, 2),
    }


def _print_probe_section(result: dict) -> None:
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

    mc = result["macro_4class"]
    print(f"\n## 4-Class Macro Confusion Matrix (Acc={mc['accuracy']:.4f}, Macro-F1={mc['macro_f1']:.4f}, N={mc['n']})")
    print("| Gold \\ Pred | avyayibhava | tatpurusa | bahuvrihi | dvandva |")
    print("|---|---:|---:|---:|---:|")
    for g in MACRO_CLASSES:
        row = mc["confusion_matrix"][g]
        print(f"| {g} | {row['avyayibhava']} | {row['tatpurusa']} | {row['bahuvrihi']} | {row['dvandva']} |")


def _print_shared_sections(shared: dict) -> None:
    bs = shared["bracket_spans"]
    print(f"\n## DepNeCTI-Aligned Bracket-Span Baselines (approved N={bs['n_approved']})")
    print("| Baseline | Stratum | Scope | N | Spans (TP/Gold) | P | R | F0.5 | USS (F1) | EM |")
    print("|---|---|---|---:|---:|---:|---:|---:|---:|---:|")
    for bname, strata in bs["baselines"].items():
        for sname, scopes in strata.items():
            for scope_name in ("all_spans", "internal_spans"):
                sc = scopes[scope_name]
                print(
                    f"| {bname} | {sname} | {scope_name} | {sc['n_compounds']} | "
                    f"{sc['tp']}/{sc['gold_spans']} | {sc['precision']:.4f} | {sc['recall']:.4f} | "
                    f"{sc['f05']:.4f} | {sc['uss_f1']:.4f} | {sc['em']:.4f} |"
                )

    print("\n## SC-H3 Wheel Coverage Funnel")
    wc = shared["wheel_coverage"]
    print(
        f"Leaves: {wc['total_leaves']} | Linked: {wc['linked_leaves']} | "
        f"Exact-Word: {wc['exact_word_links']} (Family-Illustration: {wc['family_illustration_links']})"
    )
    print(
        f"Precision: {wc['precision']:.4f} | Recall: {wc['recall']:.4f} | "
        f"F0.5: {wc['f05']:.4f} | F1: {wc['f1']:.4f}"
    )
    print("\n## SC-H5 Corpus Frequency vs. 58-Leaf Wheel")
    cg = shared["corpus_gini"]
    print(
        f"Certified shares: {cg['n_mapped_entries']} / {cg['total_leaves']} leaves "
        f"(uncertified: {cg['uncertified_leaves']}) | "
        f"Total count: {cg['total_count']} | Gini (certified): {cg['gini_certified_shares']:.4f}"
    )
    print(
        f"Cumulative share: Top 5 = {cg['top5_pct']:.2f}% | "
        f"Top 10 = {cg['top10_pct']:.2f}% | Top 15 = {cg['top15_pct']:.2f}%"
    )


def _print_report(result: dict) -> None:
    if "probes" in result:
        for idx, probe_res in enumerate(result["probes"]):
            if idx:
                print()
            _print_probe_section(probe_res)
        _print_shared_sections(result)
    else:
        _print_probe_section(result)
        _print_shared_sections(result)
    # SC-H5 Lorenz curve section
    lor = result.get("corpus_lorenz")
    if lor:
        print("\n## SC-H5 Corpus Lorenz Curve (58 leaves, certified shares only)")
        print(
            f"Certified leaves: {lor['n_certified']} | Uncertified: {lor['n_uncertified']} "
            f"(ADR 0002: not folded as zeros) | Gini (certified shares): {lor['gini_certified_shares']:.4f}"
        )
        print(
            f"Top 5 share: {lor['top5_pct']:.2f}% | Top 10 share: {lor['top10_pct']:.2f}% | Top 15 share: {lor['top15_pct']:.2f}%"
        )
        print()
        print("| Leaf rank | Cumulative share |")
        print("|---|---:|")
        for i, (x, y) in enumerate(zip(lor["lorenz_x"], lor["lorenz_y"])):
            print(f"| {i+1} | {y:.4f} |")
        print()
        print(lor["certified_leaves_note"])


def main() -> None:
    parser = argparse.ArgumentParser(description="SC-H1, DepNeCTI span, SC-H3 & SC-H5 evaluation.")
    parser.add_argument("--probe", type=Path, default=PROBE_PATH, help="Probe results JSON path.")
    parser.add_argument("--all-probes", action="store_true", help="Evaluate all 4 committed cross-family probes.")
    parser.add_argument("--json", action="store_true", help="Emit JSON instead of Markdown.")
    args = parser.parse_args()
    wc = evaluate_wheel_coverage()
    cg = evaluate_corpus_gini(total_leaves=wc["total_leaves"])
    lor = lorenz_curve_58leaves([float(e["count"]) for e in
        json.load(open("samasacakra/pilot_data.json", encoding="utf-8"))["frequency"]["entries"]
        if e.get("kind") == "share"], wc["total_leaves"])
    shared = {
        "bracket_spans": evaluate_bracket_spans(),
        "wheel_coverage": wc,
        "corpus_gini": cg,
        "corpus_lorenz": lor,
        "corpus_population": evaluate_corpus_population(),
    }
    if args.all_probes:
        result = {"probes": [evaluate(probe_path=p) for p in ALL_PROBE_PATHS], **shared}
    else:
        result = {**evaluate(probe_path=args.probe), **shared}
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        _print_report(result)


if __name__ == "__main__":
    main()
