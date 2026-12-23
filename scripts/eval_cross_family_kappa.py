#!/usr/bin/env python3
"""Cross-family subtype agreement (Cohen's kappa & Krippendorff's alpha) for SC-H6.

Compares H5278 probe predictions (samasacakra/jev-subtype-choice-results.json)
against curator gold labels and/or one or more second-family model result JSONs
(--other <path>, repeatable). Class membership (tatpurusa vs. non-tatpurusa and
4-class coarse rollup) is derived directly from samasacakra-taxonomy.json rather
than substring matching so merged leaves (e.g. prathama / ekadesin) and
non-substring leaves (e.g. itaretara, sasthyartha) are classified accurately.
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from typing import Any

try:
    from scripts._stats import bootstrap_ci, wilson_ci
except ModuleNotFoundError:  # pragma: no cover
    from _stats import bootstrap_ci, wilson_ci

REPO_ROOT = Path(__file__).resolve().parent.parent
PROBE_PATH = REPO_ROOT / "samasacakra" / "jev-subtype-choice-results.json"
TAXONOMY_PATH = REPO_ROOT / "samasacakra" / "samasacakra-taxonomy.json"

# Historical H8573 leaf merge: older Jev probe output uses `ekadesin`, which
# merged into `prathama` ("prathamā / ekadeśin") in samasacakra-taxonomy.json.
LEGACY_ALIASES: dict[str, str] = {"ekadesin": "prathama"}


def normalize_label(label: str) -> str:
    """Map retired legacy leaf aliases onto current taxonomy leaf IDs."""
    return LEGACY_ALIASES.get(label, label)


def load_class_map(taxonomy_path: Path = TAXONOMY_PATH) -> dict[str, str]:
    """Return {leaf_id -> coarse_class_id} directly from taxonomy JSON."""
    tax = json.loads(taxonomy_path.read_text(encoding="utf-8"))
    class_map: dict[str, str] = {}
    for cls in tax.get("classes", []):
        cls_id = cls["id"]
        for fam in cls.get("families", []):
            for leaf in fam.get("leaves", []):
                class_map[leaf["id"]] = cls_id
    for alias, target in LEGACY_ALIASES.items():
        if target in class_map and alias not in class_map:
            class_map[alias] = class_map[target]
    return class_map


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
    return multi_rater_alpha_nominal([a, b])


def multi_rater_alpha_nominal(raters: list[list[str]]) -> float:
    """Nominal Krippendorff's alpha for >=2 complete raters (equal item count)."""
    if len(raters) < 2 or not raters[0]:
        return 0.0
    n_items = len(raters[0])
    if any(len(r) != n_items for r in raters):
        raise ValueError("all rater sequences must have equal length")
    m = len(raters)
    pair_disagreements = 0
    total_pairs = n_items * m * (m - 1)
    counts: Counter[str] = Counter()
    for idx in range(n_items):
        col = [r[idx] for r in raters]
        counts.update(col)
        for i in range(m):
            for j in range(m):
                if i != j and col[i] != col[j]:
                    pair_disagreements += 1
    do = pair_disagreements / total_pairs
    total_units = n_items * m
    de = 1.0 - sum(c * (c - 1) for c in counts.values()) / (total_units * (total_units - 1))
    if de == 0.0:
        return 1.0 if do == 0.0 else 0.0
    return 1.0 - (do / de)


def is_non_tatpurusa(label: str, class_map: dict[str, str]) -> bool:
    cls = class_map.get(normalize_label(label))
    if cls is None:
        raise KeyError(f"unknown taxonomy leaf id: {label!r}")
    return cls != "tatpurusa"


def _agreement_block(a: list[str], b: list[str]) -> dict[str, Any]:
    n = len(a)
    agree = sum(1 for x, y in zip(a, b) if x == y)
    pairs = list(zip(a, b))
    return {
        "n": n,
        "agree": agree,
        "agreement_rate": round(agree / n, 4) if n else 0.0,
        "agreement_ci95": list(wilson_ci(agree, n)),
        "kappa": round(cohens_kappa(a, b), 4),
        "kappa_ci95": list(
            bootstrap_ci(pairs, lambda ps: cohens_kappa([x for x, _ in ps], [y for _, y in ps]))
        ) if n else [0.0, 0.0],
        "alpha": round(krippendorff_alpha_nominal(a, b), 4),
        "alpha_ci95": list(
            bootstrap_ci(pairs, lambda ps: krippendorff_alpha_nominal([x for x, _ in ps], [y for _, y in ps]))
        ) if n else [0.0, 0.0],
    }


def summarize_pair(
    a: list[str],
    b: list[str],
    gold: list[str],
    class_map: dict[str, str],
) -> dict[str, Any]:
    """Compute fine, tatpurusa/non-tatpurusa, and 4-class coarse agreement."""
    non_tp_idx = [i for i, g in enumerate(gold) if is_non_tatpurusa(g, class_map)]
    tp_idx = [i for i, g in enumerate(gold) if not is_non_tatpurusa(g, class_map)]
    a_coarse = [class_map[x] for x in a]
    b_coarse = [class_map[x] for x in b]
    return {
        "all": _agreement_block(a, b),
        "non_tatpurusa": _agreement_block([a[i] for i in non_tp_idx], [b[i] for i in non_tp_idx]),
        "tatpurusa": _agreement_block([a[i] for i in tp_idx], [b[i] for i in tp_idx]),
        "coarse_4class": _agreement_block(a_coarse, b_coarse),
    }


def _load_model_map(path: Path) -> tuple[str, dict[str, str]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    model_name = str(data.get("model") or path.stem)
    preds = {x["stem"]: normalize_label(x["predicted"]) for x in data.get("items", [])}
    return model_name, preds


def compute_report(
    probe_path: Path = PROBE_PATH,
    other_paths: list[Path] | None = None,
    taxonomy_path: Path = TAXONOMY_PATH,
) -> dict[str, Any]:
    class_map = load_class_map(taxonomy_path)
    probe = json.loads(probe_path.read_text(encoding="utf-8"))
    items = probe.get("items", [])
    stems = [x["stem"] for x in items]
    gold = [normalize_label(x["gold"]) for x in items]
    base_name = str(probe.get("model") or "baseline")
    base_preds = {x["stem"]: normalize_label(x["predicted"]) for x in items}

    models: list[tuple[str, dict[str, str]]] = [(base_name, base_preds)]
    for path in other_paths or []:
        models.append(_load_model_map(path))

    human_vs_model: dict[str, Any] = {}
    for name, preds in models:
        aligned = [preds[s] for s in stems if s in preds]
        aligned_gold = [gold[i] for i, s in enumerate(stems) if s in preds]
        human_vs_model[name] = summarize_pair(aligned_gold, aligned, aligned_gold, class_map)

    model_vs_model: dict[str, Any] = {}
    for i in range(len(models)):
        for j in range(i + 1, len(models)):
            n1, p1 = models[i]
            n2, p2 = models[j]
            common = [k for k, s in enumerate(stems) if s in p1 and s in p2]
            a = [p1[stems[k]] for k in common]
            b = [p2[stems[k]] for k in common]
            g = [gold[k] for k in common]
            model_vs_model[f"{n1} x {n2}"] = summarize_pair(a, b, g, class_map)

    all_common_idx = [k for k, s in enumerate(stems) if all(s in preds for _, preds in models)]
    multi_rater: dict[str, Any] | None = None
    if len(models) >= 2 and all_common_idx:
        rater_lists = [[preds[stems[k]] for k in all_common_idx] for _, preds in models]
        nt_idx = [pos for pos, k in enumerate(all_common_idx) if is_non_tatpurusa(gold[k], class_map)]
        coarse_lists = [[class_map[val] for val in seq] for seq in rater_lists]
        multi_rater = {
            "n_models": len(models),
            "models": [name for name, _ in models],
            "n_items": len(all_common_idx),
            "alpha_all": round(multi_rater_alpha_nominal(rater_lists), 4),
            "alpha_non_tatpurusa": round(
                multi_rater_alpha_nominal([[seq[p] for p in nt_idx] for seq in rater_lists]), 4
            ),
            "alpha_coarse_4class": round(multi_rater_alpha_nominal(coarse_lists), 4),
        }

    return {
        "n_gold": len(stems),
        "human_x_model": human_vs_model,
        "model_x_model": model_vs_model,
        "multi_rater": multi_rater,
    }


def _fmt_block(label: str, blk: dict[str, Any]) -> str:
    return (
        f"  {label:15s} (n={blk['n']:2d}): agree={blk['agree']}/{blk['n']} "
        f"({blk['agreement_rate']:.1%} [{blk['agreement_ci95'][0]:.3f},{blk['agreement_ci95'][1]:.3f}]) "
        f"| kappa={blk['kappa']:.4f} [{blk['kappa_ci95'][0]:.3f},{blk['kappa_ci95'][1]:.3f}] "
        f"| alpha={blk['alpha']:.4f} [{blk['alpha_ci95'][0]:.3f},{blk['alpha_ci95'][1]:.3f}]"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="SC-H6 cross-family agreement.")
    parser.add_argument("--probe", type=Path, default=PROBE_PATH, help="Baseline probe results JSON.")
    parser.add_argument("--other", type=Path, action="append", default=[], help="Additional model results JSON (repeatable).")
    parser.add_argument("--taxonomy", type=Path, default=TAXONOMY_PATH, help="Taxonomy JSON path.")
    parser.add_argument("--json", action="store_true", help="Emit JSON report.")
    args = parser.parse_args()

    report = compute_report(args.probe, args.other, args.taxonomy)
    if args.json:
        print(json.dumps(report, indent=2))
        return

    print("# SC-H6 Cross-Family Agreement (channels strictly separated)")
    for name, summary in report["human_x_model"].items():
        print(f"\n[human x model] gold x {name}")
        for key in ("all", "non_tatpurusa", "tatpurusa", "coarse_4class"):
            print(_fmt_block(key, summary[key]))

    for pair_name, summary in report["model_x_model"].items():
        print(f"\n[model x model] {pair_name}")
        for key in ("all", "non_tatpurusa", "tatpurusa", "coarse_4class"):
            print(_fmt_block(key, summary[key]))

    mr = report.get("multi_rater")
    if mr and mr["n_models"] >= 2:
        print(
            f"\n[multi-rater model alpha] {mr['n_models']} models ({', '.join(mr['models'])}, n={mr['n_items']}): "
            f"all={mr['alpha_all']:.4f} | non_tatpurusa={mr['alpha_non_tatpurusa']:.4f} | coarse_4class={mr['alpha_coarse_4class']:.4f}"
        )


if __name__ == "__main__":
    main()
