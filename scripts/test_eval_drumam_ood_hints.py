"""Regression tests for scripts/eval_drumam_ood_hints.py."""

from __future__ import annotations

from scripts.eval_drumam_ood_hints import evaluate


def test_ood_eval_reads_const_lexicon_and_reports_zero_overlap() -> None:
    res = evaluate()
    assert res["n_gold_total"] == 100
    assert res["n_canon_overlap"] == 0
    assert res["n_ood"] == 100
    assert res["w12_lexicon"]["ind_entries"] > 0
    assert res["w12_lexicon"]["pos_entries"] > 0
    assert res["w12_lexicon"]["ood_ind_hits"] == 0
    assert res["total"]["n_checks"] == 300
    # Verify Wilson CI bounds are valid probabilities bracketing the point estimate.
    cov_lo, cov_hi = res["total"]["cov_ci95"]
    assert 0.0 <= cov_lo <= res["total"]["cov"] <= cov_hi <= 1.0
    harm_lo, harm_hi = res["total"]["harm_ci95"]
    assert 0.0 <= harm_lo <= res["total"]["harm_rate"] <= harm_hi <= 1.0
