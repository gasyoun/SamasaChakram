"""Unit tests for scripts/eval_sandhi_split.py (SC-H7)."""

from __future__ import annotations

from pathlib import Path

from scripts.eval_sandhi_split import (
    _gold_boundaries,
    _load_dcs_conllu,
    evaluate_bench,
    evaluate_sandhied_items,
    member_boundaries,
    parse_dharmamitra_raw,
)

SAMPLE_CONLLU = """\
# text = tapaḥsvādhyāyanirataṃ tapasvī caiśvaryavibhraṣṭāḥ
1-3\ttapaḥsvādhyāyanirataṃ\t_\t_\t_\t_\t_\t_\t_\t_
1\ttapas\ttapas\tNOUN\t_\tCase=Cpd\t_\t_\t_\t_
2\tsvādhyāya\tsvādhyāya\tNOUN\t_\tCase=Cpd\t_\t_\t_\t_
3\tniratam\tniram\tVERB\t_\tCase=Acc\t_\t_\t_\t_
4\ttapasvī\ttapasvin\tNOUN\t_\tCase=Nom\t_\t_\t_\t_
5-7\tcaiśvaryavibhraṣṭāḥ\t_\t_\t_\t_\t_\t_\t_\t_
5\tca\tca\tCONJ\t_\t_\t_\t_\t_\t_
6\taiśvarya\taiśvarya\tNOUN\t_\tCase=Cpd\t_\t_\t_\t_
7\tvibhraṣṭāḥ\tvibhraṃś\tVERB\t_\tCase=Nom\t_\t_\t_\t_
"""


def test_load_dcs_conllu_extracts_cpd_span_and_excludes_clitics(tmp_path: Path) -> None:
    conllu = tmp_path / "sample.conllu"
    conllu.write_text(SAMPLE_CONLLU, encoding="utf-8")

    items = _load_dcs_conllu(conllu, limit=10)
    assert len(items) == 1
    assert items[0]["surface"] == "tapaḥsvādhyāyanirataṃ"
    assert items[0]["gold_members"] == ["tapas", "svādhyāya", "niratam"]
    assert items[0]["source_text"] == "tapas-svādhyāya-niratam"

    n_members, offsets = _gold_boundaries(items[0]["source_text"])
    assert n_members == 3
    assert offsets == {5, 14}


def test_parse_dharmamitra_raw_rejects_junk_and_truncations() -> None:
    assert parse_dharmamitra_raw("____________") == ([], False)
    assert parse_dharmamitra_raw("R_") == ([], False)
    assert parse_dharmamitra_raw("9 satya_śīlān_") == ([], False)
    assert parse_dharmamitra_raw("R deva_mahā_ṛṣi_juṣṭe_") == ([], False)
    assert parse_dharmamitra_raw("rāja_putraḥ_") == (["rāja", "putraḥ"], True)
    assert parse_dharmamitra_raw("a_brāhmaṇaḥ_") == (["a", "brāhmaṇaḥ"], True)


def test_evaluate_sandhied_items_stratifies_and_tracks_harm() -> None:
    items = [
        {"id": "1", "m_count": 2, "surface": "rājaputraḥ", "gold_members": ["rāja", "putraḥ"]},
        {"id": "2", "m_count": 4, "surface": "śakrapratima...", "gold_members": ["śakra", "pratima", "bala", "ānvitāḥ"]},
    ]
    preds = {
        "1": ["rāja", "putra"],  # boundary + EM match (final ḥ folded)
        "2": ["śakra", "prati", "mabala", "ānvitāḥ"],  # boundaries {5, 10, 16} vs gold {5, 12, 16} -> tp=2, fp=1, fn=1
    }
    assert member_boundaries(["rāja", "putraḥ"]) == {4}
    res = evaluate_sandhied_items(items, preds)
    assert res["m_eq_2"]["f05"] == 1.0
    assert res["m_eq_2"]["em"] == 1.0
    assert res["m_eq_2"]["harm_rate"] == 0.0
    assert res["m_ge_4"]["tp"] == 2
    assert res["m_ge_4"]["fp"] == 1
    assert res["m_ge_4"]["fn"] == 1
    assert res["m_ge_4"]["harm_rate"] == 1.0


def test_evaluate_bench_offline_smoke() -> None:
    report = evaluate_bench()
    assert report["n_total"] == 200
    assert set(report["models"]) == {
        "uniform2",
        "drumam_once",
        "drumam_rec",
        "dharmamitra_e2e",
        "dharmamitra_valid",
    }
    assert report["models"]["drumam_once"]["m_eq_2"]["f05"] > report["models"]["uniform2"]["m_eq_2"]["f05"]
    assert report["models"]["dharmamitra_valid"]["all"]["n"] > 100
