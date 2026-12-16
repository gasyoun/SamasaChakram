"""Unit tests for scripts/eval_sandhi_split.py."""

from __future__ import annotations

from pathlib import Path

from scripts.eval_sandhi_split import (
    _gold_boundaries,
    _load_dcs_conllu,
    _naive_uniform_boundaries,
    evaluate_items,
)

SAMPLE_CONLLU = """\
# text = tapaḥsvādhyāyanirataṃ tapasvī
1-3\ttapaḥsvādhyāyanirataṃ\t_\t_\t_\t_\t_\t_\t_\t_
1\ttapas\ttapas\tNOUN\t_\tCase=Cpd\t_\t_\t_\t_
2\tsvādhyāya\tsvādhyāya\tNOUN\t_\tCase=Cpd\t_\t_\t_\t_
3\tniratam\tniram\tVERB\t_\tCase=Acc\t_\t_\t_\t_
4\ttapasvī\ttapasvin\tNOUN\t_\tCase=Nom\t_\t_\t_\t_
"""


def test_load_dcs_conllu_extracts_cpd_span(tmp_path: Path) -> None:
    conllu = tmp_path / "sample.conllu"
    conllu.write_text(SAMPLE_CONLLU, encoding="utf-8")

    items = _load_dcs_conllu(conllu, limit=10)
    assert len(items) == 1
    assert items[0]["source_text"] == "tapas-svādhyāya-niratam"

    n_members, offsets = _gold_boundaries(items[0]["source_text"])
    assert n_members == 3
    assert offsets == {5, 14}


def test_naive_uniform_controller_is_deterministic_and_hyphen_blind() -> None:
    # 4-char core -> midpoint offset 2 lands exactly on the gold boundary.
    assert _naive_uniform_boundaries("ab-cd") == (2, {2})
    # Gold hyphens are ignored: prediction is the midpoint of the stripped text.
    assert _naive_uniform_boundaries("ab-cd-ef-gh") == (2, {5})
    # Parenthetical glosses strip like the gold encoder does.
    assert _naive_uniform_boundaries("ab (x) -cd") == (2, {2})
    # Even a hyphen-less string gets the midpoint split: the controller never
    # reads gold hyphens at all, it always assumes the modal 2-member split.
    assert _naive_uniform_boundaries("abcd") == (2, {2})


def test_evaluate_items_uniform2_baseline_exact_numbers() -> None:
    items = [
        {"id": "a", "source_text": "ab-cd"},
        {"id": "b", "source_text": "ab-cd-ef-gh"},
    ]
    res = evaluate_items(items, baseline="uniform2")
    # "a": pred {2} == gold {2} -> perfect; "b": pred {5} vs gold {2,4,6} -> 0 tp.
    assert res["all"]["n"] == 2
    assert res["all"]["p"] == 0.5 and res["all"]["r"] == 0.25
    assert round(res["all"]["f05"], 4) == 0.4167
    assert res["m_eq_2"] == {"n": 1, "p": 1.0, "r": 1.0, "f05": 1.0}
    assert res["m_ge_4"] == {"n": 1, "p": 0.0, "r": 0.0, "f05": 0.0}


def test_evaluate_items_oracle_sanity_and_explicit_preds() -> None:
    items = [{"id": "a", "source_text": "ab-cd"}]
    # No preds, no baseline -> historical gold-oracle sanity check.
    res = evaluate_items(items)
    assert res["all"]["f05"] == 1.0
    # Explicit empty predictions -> zero floor.
    res = evaluate_items(items, preds_map={"a": []})
    assert res["all"]["p"] == 0.0 and res["all"]["r"] == 0.0
