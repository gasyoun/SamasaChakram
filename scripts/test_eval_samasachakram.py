"""Unit tests for scripts/eval_samasachakram.py (SC-H1, confusion matrix & DepNeCTI spans)."""

from __future__ import annotations

from scripts.eval_samasachakram import (
    MACRO_CLASSES,
    _f_beta,
    _spearman_rho,
    evaluate,
    evaluate_bracket_spans,
    extract_bracket_spans,
    left_branch_spans,
    right_branch_spans,
)


def test_extract_bracket_spans_nested_and_flat_dvandva() -> None:
    # Block {0,1}+2 joined with right-branching tail 3+(4+5)
    nested_cfg = {
        "tokens": ["a", "b", "c", "d", "e", "f"],
        "nodes": [
            ["A", 4, 5, 0, 0],
            ["P", 0, 1, 0, 0],
            ["B", 3, "A", 0, 1],
            ["Q", "P", 2, 0, 1],
            ["R", "Q", "B", 0, 2],
        ],
    }
    assert extract_bracket_spans(nested_cfg) == {
        (0, 1),
        (0, 2),
        (4, 5),
        (3, 5),
        (0, 5),
    }

    # Flat 3-member dvandva band + head + blocks-of-blocks
    dvandva_cfg = {
        "tokens": ["t0", "t1", "t2", "t3", "t4"],
        "nodes": [
            ["A", [0, 1], None, 0, 0],
            ["B", [2, 3], None, 0, 0],
            ["C", ["A", "B"], None, 0, 1],
            ["D", "C", 4, 0, 2],
        ],
    }
    assert extract_bracket_spans(dvandva_cfg) == {
        (0, 1),
        (2, 3),
        (0, 3),
        (0, 4),
    }


def test_branching_baselines_and_f_beta() -> None:
    assert right_branch_spans(2) == {(0, 1)}
    assert left_branch_spans(2) == {(0, 1)}
    assert right_branch_spans(4) == {(2, 3), (1, 3), (0, 3)}
    assert left_branch_spans(4) == {(0, 1), (0, 2), (0, 3)}
    assert _f_beta(0.0, 0.0, 0.5) == 0.0
    assert round(_f_beta(1.0, 0.5, 0.5), 4) == 0.8333


def test_spearman_rho_monotonic_and_constant() -> None:
    assert round(_spearman_rho([1.0, 2.0, 3.0], [10.0, 20.0, 30.0]) or 0.0, 4) == 1.0
    assert _spearman_rho([1.0, 2.0], [5.0, 5.0]) is None


def test_committed_evaluate_and_bracket_spans() -> None:
    res = evaluate()
    assert res["n_matched"] == 18
    assert res["unmatched_stems"] == []
    assert res["spearman_rho_depth_vs_error"] is not None
    assert res["spearman_rho_depth_vs_error"] > 0.0

    mc = res["macro_4class"]
    assert mc["n"] == 18
    cm = mc["confusion_matrix"]
    total = sum(cm[g][p] for g in MACRO_CLASSES for p in MACRO_CLASSES)
    assert total == 18
    assert mc["hits"] == sum(cm[c][c] for c in MACRO_CLASSES)

    spans = evaluate_bracket_spans()
    assert spans["n_approved"] == 19
    rb = spans["baselines"]["right_branching"]
    lb = spans["baselines"]["left_branching"]
    assert rb["n_eq_2"]["all_spans"]["em"] == 1.0
    assert rb["n_ge_3"]["all_spans"]["em"] == 0.0
    assert lb["n_ge_4"]["all_spans"]["em"] == 0.0
