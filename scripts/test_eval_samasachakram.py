"""Unit tests for scripts/eval_samasachakram.py (SC-H1, confusion matrix & DepNeCTI spans)."""

from __future__ import annotations

import json

from scripts.eval_samasachakram import (
    MACRO_CLASSES,
    _f_beta,
    _spearman_rho,
    evaluate,
    evaluate_bracket_spans,
    evaluate_corpus_gini,
    evaluate_corpus_population,
    extract_bracket_spans,
    left_branch_spans,
    right_branch_spans,
)


def test_corpus_gini_no_zero_padding_artifact(tmp_path) -> None:
    pilot = {"frequency": {"entries": [
        {"kind": "share", "count": 100},
        {"kind": "share", "count": 50},
        {"kind": "estimate", "count": 999},  # estimates are excluded from the certified set
    ]}}
    p = tmp_path / "pilot.json"
    p.write_text(json.dumps(pilot), encoding="utf-8")
    res = evaluate_corpus_gini(pilot_path=p, total_leaves=58)
    assert res["n_mapped_entries"] == 2
    assert res["uncertified_leaves"] == 56
    # Gini over the certified [50, 100] only: 0.1667 — the 56 unmapped leaves are NOT zeros.
    assert res["gini_certified_shares"] == 0.1667
    assert "NOT" in res["gini_scope_note"] and "zeros" in res["gini_scope_note"]


def test_corpus_population_reader_reads_committed_aggregates() -> None:
    res = evaluate_corpus_population()
    assert res["kosha_id"] == "dcs-compound-dictionary"
    assert res["population"]["n_distinct"] == 168880
    assert "proper-name" in res["source_dataset"]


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


def test_corpus_gini_certified_vs_uncertified_split(tmp_path) -> None:
    from scripts.eval_samasachakram import evaluate_corpus_gini

    pilot = tmp_path / "pilot.json"
    pilot.write_text(json.dumps({
        "frequency": {"entries": [
            {"tag": "T6", "kind": "share", "count": 26097, "pct": 40.56},
            {"tag": "T1", "kind": "share", "count": 3000, "pct": 4.67},
            {"tag": "E1", "kind": "estimate", "count": 999, "pct": 9.0},
        ]}
    }), encoding="utf-8")
    res = evaluate_corpus_gini(pilot_path=pilot, total_leaves=58)
    # Only kind=share entries count; estimates are excluded.
    assert res["n_mapped_entries"] == 2
    assert res["uncertified_leaves"] == 56
    assert res["total_count"] == 26097 + 3000
    # The Gini runs over the certified shares only — no zero-padding artifact.
    # G([3000, 26097]) = (2*(1*3000 + 2*26097))/(2*29097) - 3/2 = 0.397 (0.3969 rounded).
    assert res["gini_certified_shares"] == 0.3969
    assert "padding artifact removed" in res["gini_scope_note"]


def test_corpus_population_reader_reads_committed_store() -> None:
    from scripts.eval_samasachakram import evaluate_corpus_population, CORPUS_POPULATION_PATH

    res = evaluate_corpus_population()
    assert res["kosha_id"] == "dcs-compound-dictionary"
    assert res["population"]["n_distinct"] == 168880
    assert res["population"]["total_occurrences"] > 0
    assert 0.0 <= res["population"]["form_gini"] < 1.0
    assert CORPUS_POPULATION_PATH.is_file()
