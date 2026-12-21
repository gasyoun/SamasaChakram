import importlib.util
import json
import re
from collections import Counter
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[3]


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_m1_cyrillic_section_slugs_unique_and_nonempty():
    mod = _load_module("build_pilot", ROOT / "samasacakra" / "build_pilot.py")
    seen = set()
    s1 = mod._slugify_heading("Введение", seen)
    s2 = mod._slugify_heading("Библиография", seen)
    s3 = mod._slugify_heading("Введение", seen)
    s4 = mod._slugify_heading("???", seen)
    assert s1 != "sec-" and s2 != "sec-" and s4 != "sec-"
    assert len({s1, s2, s3, s4}) == 4

    html = (ROOT / "docs" / "paragrafy" / "index.html").read_text(encoding="utf-8")
    sec_ids = re.findall(r'id="(sec-[^"]*)"', html)
    assert sec_ids, "expected sec-* ids in docs/paragrafy/index.html"
    assert "sec-" not in sec_ids
    assert [k for k, v in Counter(sec_ids).items() if v > 1] == []


def test_m2_unmapped_glyph_raises_clear_value_error():
    pytest.importorskip("brotli")
    mod = _load_module("build_klammerdiagramm", ROOT / "klammerdiagramm" / "build_klammerdiagramm.py")
    with pytest.raises(ValueError, match="Unmapped glyph"):
        mod._measure("śītǎn", 20)


@pytest.mark.parametrize("extra", [{}, {"cx": [100, 200]}])
def test_m3_ii_start_out_of_range_raises_value_error(extra):
    if "cx" not in extra:
        pytest.importorskip("brotli")
    mod = _load_module("build_klammerdiagramm", ROOT / "klammerdiagramm" / "build_klammerdiagramm.py")
    cfg = {
        "tokens": ["rāja", "putra"],
        "nodes": [["A", 0, 1, 150]],
        "II_START": 2,
        **extra,
    }
    with pytest.raises(ValueError, match="II_START"):
        mod.build_svg(cfg)


def test_m4_chunk_is_idempotent_and_assemble_rejects_duplicates(tmp_path, monkeypatch):
    import chunked

    monkeypatch.setattr(chunked, "D", tmp_path)
    monkeypatch.setattr(chunked, "load_rules", dict)
    (tmp_path / "fewshot.json").write_text("[]", encoding="utf-8")
    (tmp_path / "ranked.json").write_text(json.dumps([
        {"rank": 1, "compound": "rājaputra", "members": ["rājan", "putra"], "freq": 10},
        {"rank": 2, "compound": "mahārāja", "members": ["mahat", "rājan"], "freq": 5},
    ]), encoding="utf-8")
    (tmp_path / "validation.json").write_text(json.dumps({"publish": True}), encoding="utf-8")

    calls = iter([
        [
            {"type": "tatpurusa", "fine": "sasthi", "path": ["start", "a"]},
            {"type": "tatpurusa", "fine": "visesanapurvapada", "path": ["start", "c"]},
        ],
        [
            {"type": "tatpurusa", "fine": "karmadharaya", "path": ["start", "b"]},
            {"type": "tatpurusa", "fine": "visesanapurvapada", "path": ["start", "c"]},
        ],
    ])
    monkeypatch.setattr(chunked, "classify_items", lambda *a, **kw: next(calls))

    args = SimpleNamespace(chunk=0, run=False, max_cost=0.0)
    chunked.chunk(args)
    chunked.chunk(args)

    lines = [l for l in (tmp_path / "predictions.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    assert len(lines) == 2
    assert json.loads(lines[0])["pred"]["fine"] == "karmadharaya"

    # Corrupt predictions.jsonl with a duplicate rank -> assemble must fail loudly.
    (tmp_path / "predictions.jsonl").write_text(lines[0] + "\n" + lines[0] + "\n", encoding="utf-8")
    with pytest.raises(SystemExit, match="duplicate ranks"):
        chunked.assemble(SimpleNamespace())


def test_l4_wheel_route_guards_malformed_hash():
    src = (ROOT / "samasacakra" / "build_samasacakra.py").read_text(encoding="utf-8")
    assert "try { h = decodeURIComponent(h); } catch" in src


def test_l1_chunked_prepare_requires_flags_clear_error(capsys):
    import chunked

    # prepare without --gold-base/--lemma-freq: clean argparse error (exit 2), not raw TypeError.
    with pytest.raises(SystemExit) as e1:
        chunked.main(["prepare"])
    assert e1.value.code == 2
    assert "--gold-base" in capsys.readouterr().err

    with pytest.raises(SystemExit) as e2:
        chunked.main(["validate"])
    assert e2.value.code == 2
    assert "--gold-base" in capsys.readouterr().err


def test_l2_tangential_label_single_rot_assignment():
    src = (ROOT / "samasacakra" / "build_samasacakra.py").read_text(encoding="utf-8")
    body = src.split("def tangential_label", 1)[1].split("\ndef ", 1)[0]
    assert body.count("rot =") == 1, "dead first rot assignment must stay removed"


def test_l3_kevala_para_anchor_normalized():
    src = (ROOT / "samasacakra" / "build_samasacakra.py").read_text(encoding="utf-8")
    assert '#p-{K["para"].replace(".", "-")}' in src
    assert src.count('#p-{K["para"]}\'') == 0
