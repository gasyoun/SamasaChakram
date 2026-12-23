"""Unit tests for scripts/eval_sandhi_split.py (SC-H7)."""

from __future__ import annotations

from pathlib import Path

from scripts.eval_sandhi_split import (
    _gold_boundaries,
    _load_dcs_conllu,
    align_target_tokens,
    evaluate_bench,
    evaluate_sandhied_items,
    evaluate_sandhied_items_by_key,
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


def test_align_target_tokens_non_oracle_handles_sandhi_and_truncation() -> None:
    # Sandhi expansion in neighboring words does not shift target slice
    aligned, sim = align_target_tokens(
        ["mahendra", "iva", "vasudheva", "kṣamānvitaḥ"],
        3,
        ["mahā", "indraḥ", "iva", "vasudhā", "iva", "kṣamā", "anvitaḥ"],
    )
    assert aligned == ["kṣamā", "anvitaḥ"]
    assert sim >= 0.85

    # Prefix truncation drops earlier words without losing the target
    aligned_trunc, sim_trunc = align_target_tokens(
        ["vimāne", "bhāsvare", "tiṣṭhan", "haṃsayukte", "yaśaskare"],
        3,
        ["tiṣṭhan", "haṃsa", "yukte", "yaśaskare"],
    )
    assert aligned_trunc == ["haṃsa", "yukte"]
    assert sim_trunc >= 0.85

    # Missing target in truncated prefix abstains cleanly instead of misaligning
    aligned_miss, sim_miss = align_target_tokens(
        ["ijyādhyayanadānāni", "tapaḥ", "satyaṃ", "kṣamā", "damaḥ"],
        0,
        ["tapaḥ", "satyam", "kṣamā", "damaḥ"],
    )
    assert aligned_miss == []
    assert sim_miss == 0.0

    # Single-word sentence returns all predicted tokens
    aligned_one, sim_one = align_target_tokens(
        ["rājaputraḥ"],
        0,
        ["rāja", "putraḥ"],
    )
    assert aligned_one == ["rāja", "putraḥ"]
    assert sim_one == 1.0


def test_evaluate_sandhied_items_by_key_avoids_duplicate_id_collision() -> None:
    items = [
        {"id": "dup:1-2", "m_count": 2, "surface": "rājaputraḥ", "gold_members": ["rāja", "putraḥ"]},
        {"id": "dup:1-2", "m_count": 2, "surface": "devadattaḥ", "gold_members": ["deva", "dattaḥ"]},
    ]
    preds = {
        ("dup:1-2", "rājaputraḥ"): ["rāja", "putraḥ"],
        ("dup:1-2", "devadattaḥ"): ["deva", "dattaḥ"],
    }
    res = evaluate_sandhied_items_by_key(items, preds)
    assert res["all"]["n"] == 2
    assert res["all"]["em"] == 1.0
    assert res["all"]["harm_rate"] == 0.0


def test_evaluate_bench_offline_smoke() -> None:
    report = evaluate_bench()
    assert report["n_total"] == 200
    assert report["duplicate_bench_ids"] == 6
    assert report["keying"] == "(id, surface)"
    assert set(report["models"]) == {
        "uniform2",
        "drumam_once",
        "drumam_rec",
        "dharmamitra_e2e",
        "dharmamitra_valid",
        "dharmamitra_context_e2e",
        "dharmamitra_context_valid_sent",
        "dharmamitra_context_valid_slice",
    }
    assert report["models"]["drumam_once"]["m_eq_2"]["f05"] > report["models"]["uniform2"]["m_eq_2"]["f05"]
    assert report["models"]["dharmamitra_valid"]["all"]["n"] == 169
    assert report["context_diagnostics"]["valid_sent"] == 194
    assert report["context_diagnostics"]["alignment_abstentions"] == 3
    assert report["models"]["dharmamitra_context_e2e"]["all"]["cov"] > report["models"]["dharmamitra_e2e"]["all"]["cov"]
    assert report["models"]["dharmamitra_context_e2e"]["all"]["em"] > report["models"]["dharmamitra_e2e"]["all"]["em"]
    assert report["models"]["dharmamitra_context_e2e"]["m_ge_4"]["harm_rate"] < report["models"]["dharmamitra_e2e"]["m_ge_4"]["harm_rate"]
