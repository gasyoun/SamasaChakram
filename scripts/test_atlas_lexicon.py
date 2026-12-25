"""Offline contract for M2.4 cross-dictionary lexical links (atlas_lexicon.json)."""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TAXONOMY = ROOT / "samasacakra" / "samasacakra-taxonomy.json"
LEX_JSON = ROOT / "samasacakra" / "atlas_lexicon.json"
REPORT = ROOT / "reports" / "M2_4_DICTIONARY_DISAGREEMENTS_2026-12-25.md"
ALLOWED_URL_RE = re.compile(
    r"^https://www\.sanskrit-lexicon\.uni-koeln\.de/scans/(MW|PW|PWG|AP90)Scan/2020/web/webtc/indexcaller\.php\?input=slp1&output=SktDevaUnicode&key=[^&\s]+$"
)


def _json_decl(html: str, name: str) -> dict:
    marker = f"const {name} = "
    assert html.count(marker) == 1, f"expected single {name} declaration"
    return json.JSONDecoder().raw_decode(html.split(marker, 1)[1])[0]


def test_atlas_lexicon_covers_all_58_leaves_and_valid_urls() -> None:
    tax = json.loads(TAXONOMY.read_text(encoding="utf-8"))
    leaf_ids = {
        f"{c['id']}--{f['id']}--{lf['id']}"
        for c in tax["classes"]
        for f in c["families"]
        for lf in f["leaves"]
    }
    assert len(leaf_ids) == 58
    data = json.loads(LEX_JSON.read_text(encoding="utf-8"))
    entries = data["entries"]
    assert set(entries) == leaf_ids
    assert data["stats"]["total_leaves"] == 58
    assert data["stats"]["whole_word"] + data["stats"]["constituents_only"] == 58

    whole_word = 0
    constituents_only = 0
    disputes = 0
    for lid, entry in entries.items():
        if entry["status"] == "whole-word":
            whole_word += 1
            assert entry["dicts"], f"{lid}: whole-word entry has no dict hits"
            for code, hit in entry["dicts"].items():
                assert code in {"mw", "pw", "pwg", "ap90"}
                assert ALLOWED_URL_RE.match(hit["url"]), f"bad url for {lid}/{code}: {hit['url']}"
                assert hit["L"] and hit["k1"] and hit["lemma"]
            if entry["dispute_flag"]:
                disputes += 1
                assert entry["dispute_kinds"] and entry["disagreement_note"]
        else:
            constituents_only += 1
            assert entry["status"] == "constituents-only"
            assert len(entry["constituents"]) >= 2, f"{lid}: need >=2 constituent stems"
            for part in entry["constituents"]:
                assert part["dicts"], f"{lid}/{part['stem']}: no dict hits"
                for code, hit in part["dicts"].items():
                    assert ALLOWED_URL_RE.match(hit["url"]), hit["url"]

    assert whole_word == data["stats"]["whole_word"]
    assert constituents_only == data["stats"]["constituents_only"]
    assert disputes == data["stats"]["with_disagreement"]
    assert REPORT.is_file()


def test_known_homonym_and_pos_disagreements_are_preserved() -> None:
    entries = json.loads(LEX_JSON.read_text(encoding="utf-8"))["entries"]
    rp = entries["tatpurusa--vibhakti--sasthi"]
    assert rp["dispute_flag"] is True
    assert "homonym_split" in rp["dispute_kinds"]
    assert rp["dicts"]["pw"]["homonym_pos"], "PW must preserve rājaputrá (m.) vs rā́japutra (mfn.)"

    nm = entries["avyayibhava--av--arthabhava"]
    assert nm["dispute_flag"] is True
    assert "cross_dict_pos" in nm["dispute_kinds"]
    assert "ind" in nm["dicts"]["mw"]["pos"]
    assert "n" in nm["dicts"]["pw"]["pos"]

    # Pure m/f/n vs mfn notation must not trigger a false disagreement.
    pr = entries["bahuvrihi--samanadhikarana--dvitiyartha"]
    assert pr["dispute_flag"] is False


def test_both_wheel_pages_embed_atlas_lex_safely() -> None:
    data = json.loads(LEX_JSON.read_text(encoding="utf-8"))
    for rel in ("samasacakra/samasacakra-wheel.html", "docs/index.html"):
        html = (ROOT / rel).read_text(encoding="utf-8")
        embedded = _json_decl(html, "ATLAS_LEX")
        assert set(embedded["entries"]) == set(data["entries"])
        assert embedded["policy_note"] == data["policy_note"]
        assert "function mountLexicon(" in html
        assert "lexblock" in html
