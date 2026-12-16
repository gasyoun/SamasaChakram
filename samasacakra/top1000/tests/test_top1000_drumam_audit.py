"""Offline unit tests for W3.1/W3.2 top1000 rebaseline and Drumam agreement audit."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]


def _load_audit_module():
    path = REPO_ROOT / "scripts" / "eval_top1000_drumam_audit.py"
    spec = importlib.util.spec_from_file_location("eval_top1000_drumam_audit", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_extract_rules_live_clean_labels_and_excludes_nan():
    from extract_rules import extract

    live = extract(REPO_ROOT / "docs" / "drumam" / "index.html")
    tp_case_labels = [o["label"] for o in live["nodes"]["ask_tp_case"]["options"]]
    assert all(not lbl.endswith("(") for lbl in tp_case_labels)
    assert any("ṣaṣṭhī-tp" in lbl and "sya" in lbl for lbl in tp_case_labels)
    assert "an" not in live["preverbs"]
    assert "sahasra" in live["numerals"]


def test_diff_rules_captures_w0_1_changes():
    mod = _load_audit_module()
    from extract_rules import extract

    before = extract(REPO_ROOT / "drumam" / "archive" / "samasa_decision_tree.html")
    after = json.loads((REPO_ROOT / "samasacakra" / "top1000" / "rules.json").read_text(encoding="utf-8"))
    d = mod.diff_rules(before, after)

    assert d["ask_km_type_options_before"] == 7
    assert d["ask_km_type_options_after"] == 8
    assert d["ask_same_case_no_before"] == "ask_tp_special"
    assert d["ask_same_case_no_after"] == "ask_tp_numeral"
    assert d["numerals_before"] == 7
    assert d["numerals_after"] >= 25


def test_replay_top1000_detects_numeral_expansion_and_honest_zeroshot():
    mod = _load_audit_module()
    from extract_rules import extract

    before = extract(REPO_ROOT / "drumam" / "archive" / "samasa_decision_tree.html")
    after = json.loads((REPO_ROOT / "samasacakra" / "top1000" / "rules.json").read_text(encoding="utf-8"))
    rows = [
        {
            "rank": "316",
            "compound": "sahasradhāra",
            "members": "sahasra dhārā",
            "type_coarse": "tatpurusa",
            "type_fine": "TATPURUṢA — ṣaṣṭhī",
            "decision_path": "start > ask_dvandva > ask_bv_role > ask_same_case > ask_tp_special > ask_tp_numeral > ask_tp_prefix > ask_tp_aluk > ask_tp_case",
        }
    ]
    res = mod.replay_top1000_rules(rows, before, after)
    assert res["zero_shot_before_covered"] == 0
    assert res["zero_shot_after_covered"] == 0
    assert res["shifted_count"] == 1
    assert res["shifted_rows"][0]["after_fine"] == "KARMADHĀRAYA — dvigu"


def test_norm_compound_keys_and_internal_anchor_join():
    mod = _load_audit_module()
    assert "kṛṣṇasarpa" in mod.norm_compound_keys("kṛṣṇasarpaḥ")
    assert "mahārāja" in mod.norm_compound_keys("mahārājā")

    t1k = [
        {
            "rank": "46",
            "compound": "kṛṣṇasarpa",
            "members": "kṛṣṇa sarpa",
            "type_coarse": "tatpurusa",
            "type_fine": "TATPURUṢA — ṣaṣṭhī",
        }
    ]
    canon = {"kṛṣṇasarpaḥ": {"key": "r_km_adj", "coarse": "karmadharaya", "fine": "KARMADHĀRAYA — viśeṣaṇapūrvapada"}}
    ax1 = mod.audit_internal_anchors(t1k, canon, [], [])
    assert len(ax1["canonical_matches"]) == 1
    assert ax1["canonical_matches"][0]["coarse_agree"] is False
    assert ax1["canonical_matches"][0]["root_cause"] == "karmadharaya_modifier_collapsed_to_tp6"


def test_external_gold_handles_missing_sibling_repos(monkeypatch, tmp_path):
    mod = _load_audit_module()
    monkeypatch.setattr(mod, "DEFAULT_GITA", tmp_path / "missing_gita.tsv")
    monkeypatch.setattr(mod, "DEFAULT_SANGRAM_TP_DIR", tmp_path / "missing_tp")
    monkeypatch.setattr(mod, "DEFAULT_SANGRAM_BV", tmp_path / "missing_bv.tsv")
    t1k = [
        {
            "rank": "4",
            "compound": "dvādaśa",
            "members": "dvādaśan dvādaśan",
            "type_coarse": "tatpurusa",
            "type_fine": "TATPURUṢA — ṣaṣṭhī",
        }
    ]
    ax2 = mod.audit_external_gold(t1k)
    assert ax2["per_source"]["scharf_gold"]["available"] is True
    assert ax2["per_source"]["scharf_gold"]["overlap_n"] == 1
    assert ax2["per_source"]["gita_gold"]["available"] is False
