def test_gate_blocks_low_coverage_abstention_hack():
    from evaluate import gate

    res = gate({"coarse_accuracy": 1.0, "coverage": 0.10})
    assert res["publish"] is False
    assert res["min_coverage"] == 0.80

    ok = gate({"coarse_accuracy": 0.75, "coverage": 0.85})
    assert ok["publish"] is True


def test_evaluate_skewed_classes_macro_f1_and_baseline():
    from evaluate import evaluate

    preds = [
        {"type": "tatpurusa"},
        {"type": "tatpurusa"},
        {"type": "tatpurusa"},
        {"type": "tatpurusa"},
        {"type": "tatpurusa"},  # misses dvandva
    ]
    gold = [
        {"coarse": "tatpurusa"},
        {"coarse": "tatpurusa"},
        {"coarse": "tatpurusa"},
        {"coarse": "tatpurusa"},
        {"coarse": "dvandva"},
    ]
    m = evaluate(preds, gold)
    assert m["overall_accuracy"] == 0.8
    assert m["majority_baseline_accuracy"] == 0.8
    assert m["per_class"]["dvandva"]["f1"] == 0.0
    assert m["per_class"]["dvandva"]["support"] == 1
    assert round(m["macro_f1"], 4) == round((8 / 9) / 2, 4)
    lo, hi = m["overall_accuracy_ci95"]
    assert 0.0 <= lo <= m["overall_accuracy"] <= hi <= 1.0


def test_evaluate_confusion_matrix_tracks_unknown():
    from evaluate import evaluate

    m = evaluate(
        [{"type": "tatpurusa"}, {"type": "unknown"}],
        [{"coarse": "tatpurusa"}, {"coarse": "bahuvrihi"}],
    )
    assert m["overall_accuracy"] == 0.5
    assert m["coarse_accuracy"] == 1.0
    assert m["confusion_matrix"]["bahuvrihi"]["unknown"] == 1


def test_evaluate_empty_inputs():
    from evaluate import evaluate

    m = evaluate([], [])
    assert m["n"] == 0
    assert m["overall_accuracy"] == 0.0
    assert m["overall_accuracy_ci95"] == [0.0, 0.0]
    assert m["macro_f1"] == 0.0
    assert m["majority_baseline_accuracy"] == 0.0
