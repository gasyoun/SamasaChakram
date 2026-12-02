"""Evaluation metrics and publication kill-gate for SamasaChakram classifiers.

Implements the two-gates principle:
- Shipping gate (`gate`): preserves the conditional `coarse_accuracy >= 0.70`
  check while also guarding against selective-abstention inflation via
  `min_coverage` (`>= 0.80` when `coverage` is reported).
- Field-standard research metrics (`evaluate`): end-to-end `overall_accuracy`
  (counting `unknown` as wrong), Wilson 95% confidence interval, `macro_f1`,
  per-class precision/recall/F1/support, confusion matrix, and
  `majority_baseline_accuracy` for skewed compound distributions.
"""

from collections import Counter, defaultdict
import math

THRESHOLD = 0.70
MIN_COVERAGE = 0.80


def _wilson_ci95(k: int, n: int, z: float = 1.959963984540054) -> list[float]:
    """95% Wilson score confidence interval for binomial proportion k/n."""
    if n <= 0:
        return [0.0, 0.0]
    p = k / n
    z2 = z * z
    denom = 1.0 + z2 / n
    center = (p + z2 / (2.0 * n)) / denom
    half = (z / denom) * math.sqrt((p * (1.0 - p) + z2 / (4.0 * n)) / n)
    return [round(max(0.0, center - half), 4), round(min(1.0, center + half), 4)]


def _per_class_stats(pairs: list[tuple[str, str]], classes: list[str]) -> tuple[dict, float]:
    """Compute per-class P/R/F1/support and macro-F1 over `classes`."""
    tp: Counter[str] = Counter()
    fp: Counter[str] = Counter()
    fn: Counter[str] = Counter()
    support: Counter[str] = Counter()
    for pred, gold in pairs:
        support[gold] += 1
        if pred == gold:
            tp[gold] += 1
        else:
            fn[gold] += 1
            fp[pred] += 1

    per_class = {}
    f1s = []
    for cls in classes:
        t = tp[cls]
        p_denom = t + fp[cls]
        r_denom = t + fn[cls]
        prec = t / p_denom if p_denom else 0.0
        rec = t / r_denom if r_denom else 0.0
        f1 = (2.0 * prec * rec / (prec + rec)) if (prec + rec) else 0.0
        per_class[cls] = {
            "precision": round(prec, 4),
            "recall": round(rec, 4),
            "f1": round(f1, 4),
            "support": support[cls],
        }
        f1s.append(f1)
    macro_f1 = sum(f1s) / len(f1s) if f1s else 0.0
    return per_class, macro_f1


def gate(metrics: dict, min_coverage: float = MIN_COVERAGE) -> dict:
    """Two-part shipping gate: accuracy >= THRESHOLD and coverage >= min_coverage."""
    acc = metrics["coarse_accuracy"]
    cov = metrics.get("coverage", 1.0)
    publish = (acc >= THRESHOLD) and (cov >= min_coverage)
    return {
        "publish": publish,
        "threshold": THRESHOLD,
        "min_coverage": min_coverage,
        "measured": acc,
        "measured_coverage": cov,
    }


def evaluate(predictions: list[dict], gold: list[dict]) -> dict:
    """Compute conditional gate metrics + unconditional ACL-grade metrics."""
    pairs = [(p["type"], g["coarse"]) for p, g in zip(predictions, gold)]
    scored_pairs = [(pred, g) for pred, g in pairs if pred != "unknown"]

    n = len(gold)
    total = max(n, 1)
    correct = sum(pred == g for pred, g in scored_pairs)
    coverage = len(scored_pairs) / total
    coarse_accuracy = correct / max(len(scored_pairs), 1)
    overall_accuracy = correct / total

    gold_classes = sorted({g for _, g in pairs})
    per_class, macro_f1 = _per_class_stats(pairs, gold_classes)
    _, scored_macro_f1 = _per_class_stats(scored_pairs, gold_classes)

    confusion: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    gold_counts: Counter[str] = Counter()
    for pred, g in pairs:
        confusion[g][pred] += 1
        gold_counts[g] += 1
    majority_baseline = (max(gold_counts.values()) / n) if n else 0.0

    return {
        "n": n,
        "coverage": coverage,
        "coarse_accuracy": coarse_accuracy,
        "overall_accuracy": overall_accuracy,
        "overall_accuracy_ci95": _wilson_ci95(correct, n),
        "macro_f1": round(macro_f1, 4),
        "scored_macro_f1": round(scored_macro_f1, 4),
        "majority_baseline_accuracy": round(majority_baseline, 4),
        "unknown_rate": 1.0 - coverage,
        "correct": correct,
        "scored": len(scored_pairs),
        "per_class": per_class,
        "confusion_matrix": {g: dict(preds) for g, preds in sorted(confusion.items())},
    }
