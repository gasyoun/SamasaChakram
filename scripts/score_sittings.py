#!/usr/bin/env python3
"""Offline scorer for Sitting A & Sitting B human evaluation packs (W5.1).

Reuses repository stdlib metrics:
  - scripts/eval_cross_family_kappa.py (cohens_kappa, multi_rater_alpha_nominal, load_class_map)
  - scripts/_stats.py (bootstrap_ci, wilson_ci)

Never fabricates human responses: blank or header-only sheets report
PENDING_HUMAN_DATA cleanly.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import statistics
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

try:
    from scripts._stats import bootstrap_ci, wilson_ci
    from scripts.eval_cross_family_kappa import (
        cohens_kappa,
        load_class_map,
        multi_rater_alpha_nominal,
        normalize_label,
    )
except ModuleNotFoundError:  # pragma: no cover
    from _stats import bootstrap_ci, wilson_ci
    from eval_cross_family_kappa import (
        cohens_kappa,
        load_class_map,
        multi_rater_alpha_nominal,
        normalize_label,
    )

ROOT = Path(__file__).resolve().parent.parent
SITTINGS_DIR = ROOT / "research" / "sittings"


def _read_tsv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as fh:
        return [dict(row) for row in csv.DictReader(fh, delimiter="\t")]


def _align_pair(
    rows_a: list[dict[str, str]],
    rows_b: list[dict[str, str]],
    key: str = "item_id",
) -> list[tuple[dict[str, str], dict[str, str]]]:
    map_a = {r[key].strip(): r for r in rows_a if r.get(key, "").strip()}
    map_b = {r[key].strip(): r for r in rows_b if r.get(key, "").strip()}
    shared = sorted(set(map_a) & set(map_b))
    return [(map_a[k], map_b[k]) for k in shared]


def _kappa_summary(labels_a: list[str], labels_b: list[str], seed: int = 20261224) -> dict[str, Any]:
    n = len(labels_a)
    if n == 0:
        return {"status": "PENDING_HUMAN_DATA", "n": 0}
    k_val = cohens_kappa(labels_a, labels_b)
    a_val = multi_rater_alpha_nominal([labels_a, labels_b])
    agree = sum(1 for x, y in zip(labels_a, labels_b) if x == y)
    pairs = list(zip(labels_a, labels_b))
    ci_lo, ci_hi = bootstrap_ci(
        pairs,
        lambda ps: cohens_kappa([p[0] for p in ps], [p[1] for p in ps]),
        n_boot=1000,
        seed=seed,
    )
    return {
        "status": "SCORED",
        "channel": "human×human",
        "n": n,
        "exact_agree": f"{agree}/{n}",
        "kappa": round(k_val, 4),
        "kappa_ci95": [ci_lo, ci_hi],
        "alpha": round(a_val, 4),
    }


def _paired_cohens_d(diffs: list[float]) -> float | None:
    if len(diffs) < 2:
        return None
    sd = statistics.stdev(diffs)
    if sd == 0.0:
        return None
    return round(statistics.mean(diffs) / sd, 4)


def _independent_cohens_d(xs: list[float], ys: list[float]) -> float | None:
    if len(xs) < 2 or len(ys) < 2:
        return None
    vx = statistics.variance(xs)
    vy = statistics.variance(ys)
    pooled_var = ((len(xs) - 1) * vx + (len(ys) - 1) * vy) / (len(xs) + len(ys) - 2)
    if pooled_var <= 0.0:
        return None
    return round((statistics.mean(xs) - statistics.mean(ys)) / math.sqrt(pooled_var), 4)


def _parse_bool01(val: str) -> int | None:
    v = val.strip().lower()
    if v in {"1", "1.0", "yes", "true", "y", "ok"}:
        return 1
    if v in {"0", "0.0", "no", "false", "n"}:
        return 0
    return None


def score_sc_h8(rows_a: list[dict[str, str]], rows_b: list[dict[str, str]]) -> dict[str, Any]:
    """Score SC-H8 double annotation (target Cohen's kappa >= 0.80)."""
    aligned = _align_pair(rows_a, rows_b)
    out: dict[str, Any] = {"hypothesis": "SC-H8", "channel": "human×human", "target_kappa": 0.80}
    layers: dict[str, Any] = {}
    for col in ("alignment_preserved", "case_role_fidelity"):
        la, lb = [], []
        for ra, rb in aligned:
            va = ra.get(col, "").strip()
            vb = rb.get(col, "").strip()
            if va and vb:
                la.append(va)
                lb.append(vb)
        res = _kappa_summary(la, lb)
        if res["status"] == "SCORED":
            res["meets_target"] = res["kappa"] >= 0.80
        layers[col] = res
    if all(v["status"] == "PENDING_HUMAN_DATA" for v in layers.values()):
        out["status"] = "PENDING_HUMAN_DATA"
    else:
        out["status"] = "SCORED"
    out["layers"] = layers
    return out


def score_sc_h10(rows_a: list[dict[str, str]], rows_b: list[dict[str, str]]) -> dict[str, Any]:
    """Score SC-H10 visual-annotation stability per layer."""
    aligned = _align_pair(rows_a, rows_b)
    out: dict[str, Any] = {
        "hypothesis": "SC-H10",
        "channel": "human×human",
        "targets": {"binary_brackets_min": 0.80, "instability_threshold_max": 0.65},
    }
    layers: dict[str, Any] = {}
    for col in ("binary_brackets", "ghost_member", "ii_start_pos"):
        la, lb = [], []
        for ra, rb in aligned:
            va = ra.get(col, "").strip()
            vb = rb.get(col, "").strip()
            if va and vb:
                la.append(va)
                lb.append(vb)
        res = _kappa_summary(la, lb)
        if res["status"] == "SCORED":
            if col == "binary_brackets":
                res["meets_stability_target"] = res["kappa"] >= 0.80
            else:
                res["below_instability_cutoff"] = res["kappa"] < 0.65
        layers[col] = res
    out["status"] = "PENDING_HUMAN_DATA" if all(v["status"] == "PENDING_HUMAN_DATA" for v in layers.values()) else "SCORED"
    out["layers"] = layers
    return out


def score_hh_50(rows_a: list[dict[str, str]], rows_b: list[dict[str, str]]) -> dict[str, Any]:
    """Score DATASHEET §6 human×human double-annotation seed (N >= 50 target)."""
    class_map = load_class_map()
    aligned = _align_pair(rows_a, rows_b)
    fine_a, fine_b, coarse_a, coarse_b, nontp_a, nontp_b = [], [], [], [], [], []
    for ra, rb in aligned:
        la = normalize_label(ra.get("leaf_id", "").strip())
        lb = normalize_label(rb.get("leaf_id", "").strip())
        if not la or not lb:
            continue
        ca = ra.get("class_id", "").strip() or class_map.get(la, "")
        cb = rb.get("class_id", "").strip() or class_map.get(lb, "")
        fine_a.append(la)
        fine_b.append(lb)
        coarse_a.append(ca)
        coarse_b.append(cb)
        if ca != "tatpurusa" or cb != "tatpurusa":
            nontp_a.append(la)
            nontp_b.append(lb)
    if not fine_a:
        return {"artifact": "DATASHEET_S6_HH50", "status": "PENDING_HUMAN_DATA", "channel": "human×human", "n": 0}
    return {
        "artifact": "DATASHEET_S6_HH50",
        "status": "SCORED",
        "channel": "human×human",
        "n": len(fine_a),
        "meets_min_n": len(fine_a) >= 50,
        "fine_leaf": _kappa_summary(fine_a, fine_b),
        "coarse_4class": _kappa_summary(coarse_a, coarse_b),
        "non_tatpurusa": _kappa_summary(nontp_a, nontp_b),
    }


def score_sc_h4(rows: list[dict[str, str]], items_rows: list[dict[str, str]] | None = None) -> dict[str, Any]:
    """Score SC-H4 two-arm crossover trial (Cohen's d on paired case_role_acc + median m>=4 time)."""
    nonempty = [r for r in rows if r.get("participant_id", "").strip() and r.get("arm", "").strip()]
    if not nonempty:
        return {"hypothesis": "SC-H4", "status": "PENDING_HUMAN_DATA", "n_participants": 0}

    m4_ids: set[str] = set()
    if items_rows:
        m4_ids = {r["item_id"].strip() for r in items_rows if r.get("is_m_ge_4", "").strip().lower() == "yes"}

    by_p_arm: dict[str, dict[str, list[float]]] = defaultdict(lambda: {"bracketed": [], "linear": []})
    times_m4: dict[str, list[float]] = {"bracketed": [], "linear": []}
    acc_counts: dict[str, list[int]] = {"bracketed": [0, 0], "linear": [0, 0]}

    for r in nonempty:
        pid = r["participant_id"].strip()
        arm = r["arm"].strip().lower()
        if arm not in {"bracketed", "linear"}:
            continue
        acc = _parse_bool01(r.get("case_role_acc", ""))
        if acc is not None:
            by_p_arm[pid][arm].append(float(acc))
            acc_counts[arm][0] += acc
            acc_counts[arm][1] += 1
        t_raw = r.get("time_sec", "").strip()
        if t_raw:
            iid = r.get("item_id", "").strip()
            if not m4_ids or iid in m4_ids:
                times_m4[arm].append(float(t_raw))

    diffs: list[float] = []
    for pid in sorted(by_p_arm):
        b_vals = by_p_arm[pid]["bracketed"]
        l_vals = by_p_arm[pid]["linear"]
        if b_vals and l_vals:
            diffs.append(statistics.mean(b_vals) - statistics.mean(l_vals))

    return {
        "hypothesis": "SC-H4",
        "status": "SCORED",
        "n_participants_total": len(by_p_arm),
        "n_paired": len(diffs),
        "meets_min_n": len(diffs) >= 20,
        "paired_cohens_d_acc": _paired_cohens_d(diffs),
        "accuracy": {
            arm: {
                "k": k,
                "n": n,
                "rate": round(k / n, 4) if n else None,
                "wilson_ci95": list(wilson_ci(k, n)) if n else None,
            }
            for arm, (k, n) in acc_counts.items()
        },
        "median_time_sec_m_ge_4": {
            arm: round(statistics.median(ts), 2) if ts else None
            for arm, ts in times_m4.items()
        },
    }


def score_sc_h9(rows: list[dict[str, str]]) -> dict[str, Any]:
    """Score SC-H9 two-arm reading-route pilot (error rate & completion rate)."""
    nonempty = [r for r in rows if r.get("participant_id", "").strip() and r.get("arm", "").strip()]
    if not nonempty:
        return {"hypothesis": "SC-H9", "status": "PENDING_HUMAN_DATA", "n_participants": 0}

    comp_counts: dict[str, list[int]] = {"route": [0, 0], "control": [0, 0]}
    err_by_p: dict[str, dict[str, list[float]]] = {"route": defaultdict(list), "control": defaultdict(list)}

    for r in nonempty:
        pid = r["participant_id"].strip()
        arm = r["arm"].strip().lower()
        if arm not in {"route", "control"}:
            continue
        comp = _parse_bool01(r.get("completed", ""))
        if comp is not None:
            comp_counts[arm][0] += comp
            comp_counts[arm][1] += 1
        err_raw = r.get("error_count", "").strip()
        if err_raw:
            err_by_p[arm][pid].append(float(err_raw))

    route_means = [statistics.mean(vs) for vs in err_by_p["route"].values() if vs]
    ctrl_means = [statistics.mean(vs) for vs in err_by_p["control"].values() if vs]
    n_p = len(set(err_by_p["route"]) | set(err_by_p["control"]))

    return {
        "hypothesis": "SC-H9",
        "status": "SCORED",
        "n_participants": n_p,
        "meets_min_n": n_p >= 20,
        "completion_rate": {
            arm: {
                "k": k,
                "n": n,
                "rate": round(k / n, 4) if n else None,
                "wilson_ci95": list(wilson_ci(k, n)) if n else None,
            }
            for arm, (k, n) in comp_counts.items()
        },
        "mean_error_per_item": {
            "route": round(statistics.mean(route_means), 4) if route_means else None,
            "control": round(statistics.mean(ctrl_means), 4) if ctrl_means else None,
            "cohens_d_route_minus_control": _independent_cohens_d(route_means, ctrl_means),
        },
    }


def _emit(payload: dict[str, Any]) -> int:
    print(json.dumps(payload, indent=2, ensure_ascii=False))
    return 2 if payload.get("status") == "PENDING_HUMAN_DATA" else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Score W5.1 Sitting A/B evaluation sheets.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("status", help="Report readiness status of research/sittings/ (zero fabricated metrics).")

    p_h8 = sub.add_parser("score-h8")
    p_h8.add_argument("--rater-a", type=Path, required=True)
    p_h8.add_argument("--rater-b", type=Path, required=True)

    p_h10 = sub.add_parser("score-h10")
    p_h10.add_argument("--rater-a", type=Path, required=True)
    p_h10.add_argument("--rater-b", type=Path, required=True)

    p_hh = sub.add_parser("score-hh50")
    p_hh.add_argument("--rater-a", type=Path, required=True)
    p_hh.add_argument("--rater-b", type=Path, required=True)

    p_h4 = sub.add_parser("score-h4")
    p_h4.add_argument("--responses", type=Path, required=True)
    p_h4.add_argument("--items", type=Path, default=SITTINGS_DIR / "sitting_b_sc_h4_items.tsv")

    p_h9 = sub.add_parser("score-h9")
    p_h9.add_argument("--responses", type=Path, required=True)

    args = parser.parse_args(argv)

    if args.cmd == "status":
        manifest_path = SITTINGS_DIR / "MANIFEST.json"
        if not manifest_path.is_file():
            print(json.dumps({"status": "MISSING_MANIFEST"}, indent=2))
            return 1
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        print(json.dumps({
            "work_unit": manifest.get("work_unit"),
            "status": manifest.get("status"),
            "human_responses_present": manifest.get("human_responses_present"),
            "counts": manifest.get("counts"),
            "strata": manifest.get("strata"),
        }, indent=2, ensure_ascii=False))
        return 0

    if args.cmd == "score-h8":
        return _emit(score_sc_h8(_read_tsv(args.rater_a), _read_tsv(args.rater_b)))
    if args.cmd == "score-h10":
        return _emit(score_sc_h10(_read_tsv(args.rater_a), _read_tsv(args.rater_b)))
    if args.cmd == "score-hh50":
        return _emit(score_hh_50(_read_tsv(args.rater_a), _read_tsv(args.rater_b)))
    if args.cmd == "score-h4":
        items = _read_tsv(args.items) if args.items.is_file() else None
        return _emit(score_sc_h4(_read_tsv(args.responses), items))
    if args.cmd == "score-h9":
        return _emit(score_sc_h9(_read_tsv(args.responses)))
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
