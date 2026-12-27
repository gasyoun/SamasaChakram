"""Stdlib-only statistical helpers for SamasaChakram evaluations.

Provides deterministic, dependency-free uncertainty intervals and exact/paired
significance tests:
  - wilson_ci(k, n): 95% Wilson score interval (Wilson 1927)
  - mcnemar_exact_p(b, c): two-sided exact binomial McNemar test
  - spearman_permutation_p(xs, ys): seeded two-sided permutation test
  - bootstrap_ci(items, stat_fn): seeded percentile bootstrap interval
  - norm_cdf(z) / norm_ppf(p): standard normal CDF and inverse CDF
  - mde_proportion / mde_two_proportions / mde_paired_mcnemar / mde_spearman / mde_paired_d:
    Minimum Detectable Effects (Card et al., EMNLP 2020, 2020.emnlp-main.745)
  - clustered_se / cluster_bootstrap_ci: finite-cluster sandwich SE and
    cluster-level bootstrap CI (Miller 2024, arXiv:2411.00640)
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


def norm_cdf(z: float) -> float:
    """Standard normal cumulative distribution function."""
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


def norm_ppf(p: float) -> float:
    """Inverse standard normal CDF via bisection (stdlib-only, accurate <1e-10)."""
    if not (0.0 < p < 1.0):
        raise ValueError(f"p must be in (0, 1), got {p}")
    lo, hi = -12.0, 12.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if norm_cdf(mid) < p:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def mde_proportion(
    n: int,
    p0: float = 0.5,
    alpha: float = 0.05,
    power: float = 0.80,
) -> float | None:
    """Two-sided minimum detectable delta |p1 - p0| for a single proportion."""
    if n <= 0 or not (0.0 < p0 < 1.0):
        return None
    z_a = norm_ppf(1.0 - alpha / 2.0)
    z_b = norm_ppf(power)
    sign = 1.0 if p0 <= 0.5 else -1.0
    max_delta = (1.0 - p0) if sign > 0 else p0
    # Check whether even the boundary achieves target power
    se0 = math.sqrt(p0 * (1.0 - p0) / n)
    if max_delta <= z_a * se0:
        return None
    lo, hi = 0.0, max_delta
    for _ in range(60):
        d = 0.5 * (lo + hi)
        p1 = p0 + sign * d
        se1 = math.sqrt(max(0.0, p1 * (1.0 - p1)) / n)
        if d >= z_a * se0 + z_b * se1:
            hi = d
        else:
            lo = d
    return round(hi, 4)


def mde_two_proportions(
    n1: int,
    n2: int,
    p0: float = 0.5,
    alpha: float = 0.05,
    power: float = 0.80,
) -> float | None:
    """Two-sided MDE |p1 - p0| for two independent samples (unpooled SE)."""
    if n1 <= 0 or n2 <= 0 or not (0.0 < p0 < 1.0):
        return None
    z_a = norm_ppf(1.0 - alpha / 2.0)
    z_b = norm_ppf(power)
    sign = 1.0 if p0 <= 0.5 else -1.0
    max_delta = (1.0 - p0) if sign > 0 else p0
    lo, hi = 0.0, max_delta
    for _ in range(60):
        d = 0.5 * (lo + hi)
        p1 = p0 + sign * d
        p_bar = (n1 * p0 + n2 * p1) / (n1 + n2)
        se0 = math.sqrt(p_bar * (1.0 - p_bar) * (1.0 / n1 + 1.0 / n2))
        se1 = math.sqrt(p0 * (1.0 - p0) / n1 + max(0.0, p1 * (1.0 - p1)) / n2)
        if d >= z_a * se0 + z_b * se1:
            hi = d
        else:
            lo = d
    if hi >= max_delta - 1e-6:
        p1_b = p0 + sign * max_delta
        p_bar = (n1 * p0 + n2 * p1_b) / (n1 + n2)
        se0 = math.sqrt(p_bar * (1.0 - p_bar) * (1.0 / n1 + 1.0 / n2))
        se1 = math.sqrt(p0 * (1.0 - p0) / n1)
        if max_delta < z_a * se0 + z_b * se1:
            return None
    return round(hi, 4)


def mde_paired_mcnemar(
    n: int,
    p_disc: float,
    alpha: float = 0.05,
    power: float = 0.80,
) -> float | None:
    """Two-sided normal-approx MDE in paired proportion difference given p_disc.

    Returns None when no difference reaches the target power: the paired difference
    cannot exceed the discordant proportion.
    """
    if n <= 0 or not (0.0 < p_disc <= 1.0):
        return None
    z_a = norm_ppf(1.0 - alpha / 2.0)
    z_b = norm_ppf(power)
    val = (z_a + z_b) * math.sqrt(p_disc / n)
    if val > p_disc:
        return None
    return round(val, 4)


def mde_spearman(
    n: int,
    alpha: float = 0.05,
    power: float = 0.80,
) -> float | None:
    """Two-sided minimum detectable |rho| (Bonett-Wright Fisher-z approx)."""
    if n <= 3:
        return None
    z_a = norm_ppf(1.0 - alpha / 2.0)
    z_b = norm_ppf(power)
    z_mde = (z_a + z_b) * math.sqrt(1.06 / (n - 3.0))
    return round(math.tanh(z_mde), 4)


def mde_paired_d(
    n: int,
    alpha: float = 0.05,
    power: float = 0.80,
) -> float | None:
    """Two-sided paired Cohen's d MDE (normal-z with small-sample df adjustment)."""
    if n < 4:
        return None
    z_a = norm_ppf(1.0 - alpha / 2.0)
    z_b = norm_ppf(power)
    # Textbook paired-t approximation: exact noncentral-t matches within ~0.01-0.03 for n >= 10.
    d = ((z_a + z_b) / math.sqrt(n)) * math.sqrt((n - 1.0) / (n - 2.0))
    return round(d, 4)


def clustered_se(
    values: Sequence[float],
    cluster_ids: Sequence[str],
    z: float = Z_95,
) -> dict:
    """Naive vs. finite-cluster-corrected sandwich SE (Miller 2024, arXiv:2411.00640).

    When every cluster has size 1 (G == N), clustered_se equals naive_se identically.
    """
    n = len(values)
    if n == 0 or n != len(cluster_ids):
        raise ValueError("values and cluster_ids must be non-empty and equal length")
    mean = sum(values) / n
    if n < 2:
        return {
            "mean": round(mean, 4),
            "n": n,
            "n_clusters": len(set(cluster_ids)),
            "naive_se": None,
            "clustered_se": None,
            "deff": None,
            "ci95_naive": [round(mean, 4), round(mean, 4)],
            "ci95_clustered": None,
        }
    s2 = sum((v - mean) ** 2 for v in values) / (n - 1)
    naive_se = math.sqrt(s2 / n)

    sums: dict[str, float] = {}
    counts: dict[str, int] = {}
    for v, cid in zip(values, cluster_ids):
        sums[cid] = sums.get(cid, 0.0) + v
        counts[cid] = counts.get(cid, 0) + 1
    g = len(sums)
    if g < 2:
        c_se: float | None = None
        deff: float | None = None
        c_ci: list[float] | None = None
    else:
        var_c = (g / (g - 1.0)) * sum((sums[cid] - counts[cid] * mean) ** 2 for cid in sums) / (n * n)
        c_se = math.sqrt(var_c)
        deff = round((c_se / naive_se) ** 2, 3) if naive_se > 0 else 1.0
        c_ci = [round(mean - z * c_se, 4), round(mean + z * c_se, 4)]

    return {
        "mean": round(mean, 4),
        "n": n,
        "n_clusters": g,
        "naive_se": round(naive_se, 4),
        "clustered_se": round(c_se, 4) if c_se is not None else None,
        "deff": deff,
        "ci95_naive": [round(mean - z * naive_se, 4), round(mean + z * naive_se, 4)],
        "ci95_clustered": c_ci,
    }


def cluster_bootstrap_ci(
    values: Sequence[float],
    cluster_ids: Sequence[str],
    n_boot: int = 2000,
    seed: int = 20261225,
    alpha: float = 0.05,
) -> tuple[float, float]:
    """Seeded cluster-level percentile bootstrap 95% CI for the pooled mean."""
    n = len(values)
    if n == 0 or n != len(cluster_ids):
        return (0.0, 0.0)
    groups: dict[str, tuple[float, int]] = {}
    for v, cid in zip(values, cluster_ids):
        s, c = groups.get(cid, (0.0, 0))
        groups[cid] = (s + v, c + 1)
    clusters = list(groups.values())
    g = len(clusters)
    if g < 2:
        m = sum(values) / n
        return (round(m, 4), round(m, 4))
    rng = random.Random(seed)
    boot_means: list[float] = []
    for _ in range(n_boot):
        tot_s = 0.0
        tot_c = 0
        for _ in range(g):
            cs, cc = clusters[rng.randrange(g)]
            tot_s += cs
            tot_c += cc
        boot_means.append(tot_s / tot_c if tot_c else 0.0)
    boot_means.sort()
    lo_idx = max(0, min(len(boot_means) - 1, int(math.floor((alpha / 2.0) * (len(boot_means) - 1)))))
    hi_idx = max(0, min(len(boot_means) - 1, int(math.ceil((1.0 - alpha / 2.0) * (len(boot_means) - 1)))))
    return (round(boot_means[lo_idx], 4), round(boot_means[hi_idx], 4))
