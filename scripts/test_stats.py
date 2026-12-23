"""Unit tests for scripts/_stats.py."""

from __future__ import annotations

import math

from scripts._stats import (
    bootstrap_ci,
    mcnemar_exact_p,
    spearman_permutation_p,
    spearman_rho,
    wilson_ci,
)


def test_wilson_ci_known_values() -> None:
    assert wilson_ci(0, 0) == (0.0, 0.0)
    lo, hi = wilson_ci(11, 14)
    assert math.isclose(lo, 0.5241, abs_tol=1e-4)
    assert math.isclose(hi, 0.9243, abs_tol=1e-4)
    assert wilson_ci(0, 10)[0] == 0.0
    assert wilson_ci(10, 10)[1] == 1.0


def test_mcnemar_exact_p() -> None:
    assert mcnemar_exact_p(0, 0) == 1.0
    assert mcnemar_exact_p(5, 5) == 1.0
    # 10 vs 0: 2 * (1/2)^10 = 2/1024 = 0.001953
    assert math.isclose(mcnemar_exact_p(10, 0), 0.001953, abs_tol=1e-6)
    # Large counts stay finite without overflow
    assert mcnemar_exact_p(500, 500) == 1.0
    assert mcnemar_exact_p(600, 400) < 1e-5


def test_spearman_and_permutation_p() -> None:
    xs = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0]
    ys = [2.0, 4.0, 6.0, 8.0, 10.0, 12.0, 14.0, 16.0]
    assert math.isclose(spearman_rho(xs, ys) or 0.0, 1.0, abs_tol=1e-9)
    p = spearman_permutation_p(xs, ys, n_perm=1000, seed=42)
    assert p is not None and p < 0.01
    assert spearman_permutation_p([1.0, 1.0], [2.0, 3.0], n_perm=100) is None


def test_bootstrap_ci_deterministic() -> None:
    data = [1, 1, 1, 0, 1, 0, 1, 1, 0, 1]
    a = bootstrap_ci(data, lambda xs: sum(xs) / len(xs), n_boot=500, seed=7)
    b = bootstrap_ci(data, lambda xs: sum(xs) / len(xs), n_boot=500, seed=7)
    assert a == b
    assert 0.0 <= a[0] <= 0.7 <= a[1] <= 1.0
