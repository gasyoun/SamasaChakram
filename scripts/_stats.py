"""Stdlib-only statistical helpers for SamasaChakram evaluations.

Provides deterministic, dependency-free uncertainty intervals and exact/paired
significance tests:
  - wilson_ci(k, n): 95% Wilson score interval (Wilson 1927)
  - mcnemar_exact_p(b, c): two-sided exact binomial McNemar test
  - spearman_permutation_p(xs, ys): seeded two-sided permutation test
  - bootstrap_ci(items, stat_fn): seeded percentile bootstrap interval
"""

from __future__ import annotations

import math
import random
from collections.abc import Callable, Sequence
from typing import TypeVar

T = TypeVar("T")

Z_95 = 1.959963984540054


def wilson_ci(k: int, n: int, z: float = Z_95) -> tuple[float, float]:
    """Return rounded (lo, hi) Wilson score interval for k successes out of n."""
    if n <= 0:
        return (0.0, 0.0)
    k = max(0, min(k, n))
    p = k / n
    z2 = z * z
    denom = 1.0 + z2 / n
    center = (p + z2 / (2.0 * n)) / denom
    margin = (z * math.sqrt((p * (1.0 - p) + z2 / (4.0 * n)) / n)) / denom
    return (round(max(0.0, center - margin), 4), round(min(1.0, center + margin), 4))


def mcnemar_exact_p(b: int, c: int) -> float:
    """Two-sided exact McNemar p-value from discordant counts (b, c).

    Uses log-space binomial probabilities so arbitrary totals never overflow.
    """
    n = b + c
    if n <= 0:
        return 1.0
    m = min(b, c)
    log_half_n = -n * math.log(2.0)
    log_fact_n = math.lgamma(n + 1)
    tail = 0.0
    for i in range(m + 1):
        log_p = log_fact_n - math.lgamma(i + 1) - math.lgamma(n - i + 1) + log_half_n
        tail += math.exp(log_p)
    return round(min(1.0, 2.0 * tail), 6)


def _rank_average(values: Sequence[float]) -> list[float]:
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


def _pearson(xs: Sequence[float], ys: Sequence[float]) -> float | None:
    n = len(xs)
    if n < 2 or n != len(ys):
        return None
    mx = sum(xs) / n
    my = sum(ys) / n
    num = sum((a - mx) * (b - my) for a, b in zip(xs, ys))
    dx = math.sqrt(sum((a - mx) ** 2 for a in xs))
    dy = math.sqrt(sum((b - my) ** 2 for b in ys))
    if dx == 0.0 or dy == 0.0:
        return None
    return num / (dx * dy)


def spearman_rho(xs: Sequence[float], ys: Sequence[float]) -> float | None:
    """Tie-averaged Spearman rank correlation."""
    if len(xs) < 2 or len(xs) != len(ys):
        return None
    return _pearson(_rank_average(xs), _rank_average(ys))


def spearman_permutation_p(
    xs: Sequence[float],
    ys: Sequence[float],
    n_perm: int = 20000,
    seed: int = 20261223,
) -> float | None:
    """Seeded two-sided permutation p-value for Spearman rho."""
    rx = _rank_average(xs)
    ry = _rank_average(ys)
    obs = _pearson(rx, ry)
    if obs is None:
        return None
    obs_abs = abs(obs) - 1e-12
    rng = random.Random(seed)
    ry_copy = list(ry)
    exceed = 0
    for _ in range(n_perm):
        rng.shuffle(ry_copy)
        r = _pearson(rx, ry_copy)
        if r is not None and abs(r) >= obs_abs:
            exceed += 1
    return round((exceed + 1) / (n_perm + 1), 4)


def bootstrap_ci(
    items: Sequence[T],
    stat_fn: Callable[[list[T]], float],
    n_boot: int = 2000,
    seed: int = 20261223,
    alpha: float = 0.05,
) -> tuple[float, float]:
    """Deterministic percentile bootstrap CI for stat_fn over items."""
    n = len(items)
    if n == 0:
        return (0.0, 0.0)
    rng = random.Random(seed)
    vals: list[float] = []
    for _ in range(n_boot):
        sample = [items[rng.randrange(n)] for _ in range(n)]
        vals.append(float(stat_fn(sample)))
    vals.sort()
    lo_idx = max(0, min(len(vals) - 1, int(math.floor((alpha / 2.0) * (len(vals) - 1)))))
    hi_idx = max(0, min(len(vals) - 1, int(math.ceil((1.0 - alpha / 2.0) * (len(vals) - 1)))))
    return (round(vals[lo_idx], 4), round(vals[hi_idx], 4))
