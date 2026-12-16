"""Unit tests for scripts/eval_lexicon_density.py (SC-H12, offline fixtures only)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from scripts._sanskrit_util import to_slp1
from scripts.eval_lexicon_density import (
    evaluate,
    load_headwords,
    load_top1000,
    load_xref,
    main,
)

TOP1000_HEADER = "rank\tcompound\tmembers\tfreq\ttype_coarse\ttype_fine\tconfidence\tdecision_path\tsource\tgold_agree\tlicense\n"
XREF_HEADER = "dcs_id\tdcs_lemma_iast\tslp1\tnormkey\tin_cdsl\ttoken_count\tgrammar\n"


def _fixture(
    tmp_path: Path,
    top1000_rows: list[str],
    xref_rows: list[str],
    mw_key1: list[str],
    mw_key2: list[str],
    pwg_key1: list[str],
    pwg_key2: list[str],
):
    tsv = tmp_path / "top1000_typed.tsv"
    tsv.write_text(TOP1000_HEADER + "".join(r + "\n" for r in top1000_rows), encoding="utf-8")
    xref = tmp_path / "dcs_cdsl_xref.tsv"
    xref.write_text(XREF_HEADER + "".join(r + "\n" for r in xref_rows), encoding="utf-8")
    hw = tmp_path / "now-2026"
    hw.mkdir()
    (hw / "MW-unique-key1-3.txt").write_text("\n".join(mw_key1) + "\n", encoding="utf-8")
    (hw / "MW-unique-key2-2.txt").write_text("\n".join(mw_key2) + "\n", encoding="utf-8")
    (hw / "PWG-unique-key1-2.txt").write_text("\n".join(pwg_key1) + "\n", encoding="utf-8")
    (hw / "PWG-unique-key2-1.txt").write_text("\n".join(pwg_key2) + "\n", encoding="utf-8")
    return tsv, xref, hw


def test_load_headwords_unions_key1_and_key2(tmp_path: Path) -> None:
    hw = tmp_path / "now-2026"
    hw.mkdir()
    (hw / "MW-unique-key1-2.txt").write_text("deva\nAGNI\n", encoding="utf-8")
    (hw / "MW-unique-key2-1.txt").write_text("vana\n", encoding="utf-8")
    assert load_headwords(hw, "MW") == {"deva", "AGNI", "vana"}
    assert load_headwords(hw, "PWG") == set()


def test_load_xref_first_occurrence_wins(tmp_path: Path) -> None:
    xref = tmp_path / "x.tsv"
    xref.write_text(
        XREF_HEADER + "1\tdeva\tdeva\tdeva\t0\t5\tm.\n" + "2\tdeva\tdeva\tdeva\t1\t7\tm.\n",
        encoding="utf-8",
    )
    assert load_xref(xref) == {"deva": 0}


def test_evaluate_stratified_exact_numbers(tmp_path: Path) -> None:
    # ramavana: 2 members, MW-listed. suvara: 2 members, absent. 3-member in PWG only.
    # 4-member absent entirely. xref lens: ramavana anchored, suvara unanchored, trilokam missing.
    # (Fixture forms avoid ai/au: SLP1 maps them to E/O — pinned in test_to_slp1.)
    tsv, xref, hw = _fixture(
        tmp_path,
        top1000_rows=[
            "1\tramavana\trama vana\t10\ttatpurusa\tX\t\tp\tC\t\t",
            "2\tsuvara\tsu vara\t5\ttatpurusa\tX\t\tp\tC\t\t",
            "3\ttrilokam\ttri loka kam\t5\ttatpurusa\tX\t\tp\tC\t\t",
            "4\tcaturlalanam\tcatu rala lana nam\t1\ttatpurusa\tX\t\tp\tC\t\t",
        ],
        xref_rows=[
            "1\tramavana\tramavana\tramavana\t1\t9\tm.",
            "2\tsuvara\tsuvara\tsuvara\t0\t3\tm.",
        ],
        mw_key1=["ramavana"],
        mw_key2=[],
        pwg_key1=["trilokam"],
        pwg_key2=[],
    )
    rows = load_top1000(tsv)
    res = evaluate(rows, load_headwords(hw, "MW"), load_headwords(hw, "PWG"), load_xref(xref))
    assert res["n"] == 4
    b2 = res["by_member_count"]["2"]
    assert b2 == {"n": 2, "listed_mw": 1, "listed_pwg": 0, "listed_union": 1, "compositional": 1, "compositional_share": 0.5}
    assert res["by_member_count"]["3"]["compositional_share"] == 0.0
    assert res["by_member_count"]["4+"]["compositional_share"] == 1.0
    assert res["listed_union"] == 2 and res["compositional"] == 2
    assert res["compositional_share"] == 0.5
    xl = res["xref_secondary_lens"]
    assert (xl["forms_matched"], xl["in_cdsl_anchored"], xl["in_cdsl_unanchored"]) == (2, 1, 1)


def test_to_slp1_iast_path_shared_loader() -> None:
    assert to_slp1("deva") == "deva"
    assert to_slp1("mahādeva") == "mahAdeva"
    # SLP1 diphthong convention (ai→E, au→O) — the exports and the xref use it too.
    assert to_slp1("devau") == "devO"
    assert to_slp1("vaiyākaraṇa") == "vEyAkaraRa"


def test_main_graceful_skip_when_siblings_absent(tmp_path, monkeypatch, capsys) -> None:
    monkeypatch.setattr("scripts.eval_lexicon_density.XREF_PATH", tmp_path / "missing" / "x.tsv")
    monkeypatch.setattr("scripts.eval_lexicon_density.HEADWORD_DIR", tmp_path / "missing" / "hw")
    assert main([]) == 0
    assert "SKIPPED" in capsys.readouterr().out


def test_main_json_sidecar(tmp_path, monkeypatch, capsys) -> None:
    tsv, xref, hw = _fixture(
        tmp_path,
        top1000_rows=["1\tramavana\trama vana\t10\ttatpurusa\tX\t\tp\tC\t\t"],
        xref_rows=["1\tramavana\tramavana\tramavana\t1\t9\tm."],
        mw_key1=["ramavana"],
        mw_key2=[],
        pwg_key1=[],
        pwg_key2=[],
    )
    monkeypatch.setattr("scripts.eval_lexicon_density.TOP1000_PATH", tsv)
    monkeypatch.setattr("scripts.eval_lexicon_density.XREF_PATH", xref)
    monkeypatch.setattr("scripts.eval_lexicon_density.HEADWORD_DIR", hw)
    sidecar = tmp_path / "out.json"
    assert main(["--json", str(sidecar)]) == 0
    data = json.loads(sidecar.read_text(encoding="utf-8"))
    assert data["listed_union"] == 1 and data["compositional_share"] == 0.0
    assert "SKIPPED" not in capsys.readouterr().out
