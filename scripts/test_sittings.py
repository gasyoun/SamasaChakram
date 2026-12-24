"""Unit tests for W5.1 Sitting A & Sitting B offline harnesses.

All synthetic annotator/learner rows live strictly in pytest tmp_path.
Committed research/sittings/*.tsv artifacts are verified to remain blank.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

from scripts import build_sitting_packs, score_sittings

ROOT = Path(__file__).resolve().parent.parent
SITTINGS = ROOT / "research" / "sittings"


def _read_tsv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as fh:
        return [dict(r) for r in csv.DictReader(fh, delimiter="\t")]


def test_sitting_packs_byte_parity_and_counts() -> None:
    assert build_sitting_packs.main(["--check"]) == 0
    manifest = json.loads((SITTINGS / "MANIFEST.json").read_text(encoding="utf-8"))
    assert manifest["status"] == "PENDING_HUMAN_DATA"
    assert manifest["human_responses_present"] is False
    c = manifest["counts"]
    assert c["sitting_a_sc_h8"] == 20
    assert c["sitting_a_sc_h10"] == 15
    assert c["sitting_a_hh_50"] == 50
    assert c["sitting_b_sc_h4_items"] == 12
    assert c["sitting_b_sc_h4_template_rows"] == 0
    assert c["sitting_b_sc_h9_items"] == 12
    assert c["sitting_b_sc_h9_template_rows"] == 0


def test_zero_fabricated_responses_and_blind_sheets() -> None:
    h8 = _read_tsv(SITTINGS / "sitting_a_sc_h8_pack.tsv")
    assert len({r["item_id"] for r in h8}) == 20
    for r in h8:
        assert r["rater_id"] == ""
        assert r["alignment_preserved"] == ""
        assert r["case_role_fidelity"] == ""

    h10 = _read_tsv(SITTINGS / "sitting_a_sc_h10_pack.tsv")
    assert len({r["item_id"] for r in h10}) == 15
    # Blind sheet must not leak reference ghost/II_START flags
    assert "ref_has_ghost" not in h10[0]
    assert "ref_ii_start" not in h10[0]
    for r in h10:
        assert r["rater_id"] == ""
        assert r["binary_brackets"] == ""
        assert r["ghost_member"] == ""
        assert r["ii_start_pos"] == ""

    hh = _read_tsv(SITTINGS / "sitting_a_hh_50_pack.tsv")
    assert len({r["item_id"] for r in hh}) == 50
    assert "ref_class_id" not in hh[0]
    assert "ref_leaf_id" not in hh[0]
    for r in hh:
        assert r["rater_id"] == ""
        assert r["class_id"] == ""
        assert r["leaf_id"] == ""

    assert _read_tsv(SITTINGS / "sitting_b_sc_h4_responses.template.tsv") == []
    assert _read_tsv(SITTINGS / "sitting_b_sc_h9_responses.template.tsv") == []


def test_empty_sheets_return_pending_status() -> None:
    h8 = _read_tsv(SITTINGS / "sitting_a_sc_h8_pack.tsv")
    assert score_sittings.score_sc_h8(h8, h8)["status"] == "PENDING_HUMAN_DATA"
    h10 = _read_tsv(SITTINGS / "sitting_a_sc_h10_pack.tsv")
    assert score_sittings.score_sc_h10(h10, h10)["status"] == "PENDING_HUMAN_DATA"
    hh = _read_tsv(SITTINGS / "sitting_a_hh_50_pack.tsv")
    assert score_sittings.score_hh_50(hh, hh)["status"] == "PENDING_HUMAN_DATA"
    assert score_sittings.score_sc_h4([])["status"] == "PENDING_HUMAN_DATA"
    assert score_sittings.score_sc_h9([])["status"] == "PENDING_HUMAN_DATA"
    assert score_sittings.main(["score-h8", "--rater-a", str(SITTINGS / "sitting_a_sc_h8_pack.tsv"), "--rater-b", str(SITTINGS / "sitting_a_sc_h8_pack.tsv")]) == 2


def test_score_sc_h8_and_h10_synthetic() -> None:
    # Synthetic unit-test fixtures only (in-memory, never committed as human data)
    a = [{"item_id": f"H8-{i:02d}", "alignment_preserved": "yes" if i <= 5 else "no", "case_role_fidelity": "1" if i % 2 == 0 else "0"} for i in range(1, 11)]
    b = [{"item_id": f"H8-{i:02d}", "alignment_preserved": "yes" if i <= 5 else "no", "case_role_fidelity": "1" if i % 2 == 0 else "0"} for i in range(1, 11)]
    res = score_sittings.score_sc_h8(a, b)
    assert res["status"] == "SCORED"
    assert res["channel"] == "human×human"
    assert res["layers"]["alignment_preserved"]["kappa"] == 1.0
    assert res["layers"]["alignment_preserved"]["meets_target"] is True

    h10_a = [
        {"item_id": f"H10-{i:02d}", "binary_brackets": "L" if i <= 5 else "R", "ghost_member": "yes" if i <= 5 else "no", "ii_start_pos": "2" if i <= 5 else "3"}
        for i in range(1, 11)
    ]
    h10_b = [
        {"item_id": f"H10-{i:02d}", "binary_brackets": "L" if i <= 5 else "R", "ghost_member": "no" if i <= 5 else "yes", "ii_start_pos": "2" if i <= 5 else "3"}
        for i in range(1, 11)
    ]
    r10 = score_sittings.score_sc_h10(h10_a, h10_b)
    assert r10["layers"]["binary_brackets"]["kappa"] == 1.0
    assert r10["layers"]["binary_brackets"]["meets_stability_target"] is True
    assert r10["layers"]["ghost_member"]["kappa"] == -1.0
    assert r10["layers"]["ghost_member"]["below_instability_cutoff"] is True


def test_score_hh50_and_sitting_b_synthetic() -> None:
    a = [
        {"item_id": "HH-01", "class_id": "tatpurusa", "leaf_id": "sasthi"},
        {"item_id": "HH-02", "class_id": "bahuvrihi", "leaf_id": "sasthyartha"},
        {"item_id": "HH-03", "class_id": "dvandva", "leaf_id": "itaretara"},
        {"item_id": "HH-04", "class_id": "avyayibhava", "leaf_id": "yatha"},
    ]
    rhh = score_sittings.score_hh_50(a, a)
    assert rhh["status"] == "SCORED"
    assert rhh["meets_min_n"] is False
    assert rhh["fine_leaf"]["kappa"] == 1.0
    assert rhh["coarse_4class"]["kappa"] == 1.0
    assert rhh["non_tatpurusa"]["n"] == 3

    h4_rows = [
        {"participant_id": "P1", "arm": "bracketed", "item_id": "H4-01", "case_role_acc": "1", "time_sec": "10"},
        {"participant_id": "P1", "arm": "linear", "item_id": "H4-02", "case_role_acc": "0", "time_sec": "20"},
        {"participant_id": "P2", "arm": "bracketed", "item_id": "H4-01", "case_role_acc": "1", "time_sec": "12"},
        {"participant_id": "P2", "arm": "linear", "item_id": "H4-02", "case_role_acc": "0.0", "time_sec": "24"},
        {"participant_id": "P3", "arm": "bracketed", "item_id": "H4-01", "case_role_acc": "1", "time_sec": "14"},
        {"participant_id": "P3", "arm": "linear", "item_id": "H4-02", "case_role_acc": "1", "time_sec": "26"},
    ]
    r4 = score_sittings.score_sc_h4(h4_rows)
    assert r4["status"] == "SCORED"
    assert r4["n_paired"] == 3
    assert r4["paired_cohens_d_acc"] is not None and r4["paired_cohens_d_acc"] > 1.0
    assert r4["median_time_sec_m_ge_4"]["bracketed"] == 12.0
    assert r4["median_time_sec_m_ge_4"]["linear"] == 24.0

    h9_rows = [
        {"participant_id": "P1", "arm": "route", "item_id": "H9-01", "completed": "1", "error_count": "0"},
        {"participant_id": "P2", "arm": "route", "item_id": "H9-01", "completed": "1", "error_count": "1"},
        {"participant_id": "P3", "arm": "control", "item_id": "H9-01", "completed": "0", "error_count": "3"},
        {"participant_id": "P4", "arm": "control", "item_id": "H9-01", "completed": "1", "error_count": "2"},
    ]
    r9 = score_sittings.score_sc_h9(h9_rows)
    assert r9["status"] == "SCORED"
    assert r9["completion_rate"]["route"]["k"] == 2
    assert r9["completion_rate"]["control"]["k"] == 1
    assert r9["mean_error_per_item"]["cohens_d_route_minus_control"] is not None
    assert r9["mean_error_per_item"]["cohens_d_route_minus_control"] < 0.0
