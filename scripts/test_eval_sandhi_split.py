"""Unit tests for scripts/eval_sandhi_split.py."""

from __future__ import annotations

from pathlib import Path

from scripts.eval_sandhi_split import _gold_boundaries, _load_dcs_conllu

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
