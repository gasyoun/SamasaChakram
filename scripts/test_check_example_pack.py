"""The example-pack parity gate renders in-process; it must still report every bad plate."""
from __future__ import annotations

import json

import pytest

import check_example_pack as gate


@pytest.fixture(autouse=True)
def fresh_failures(monkeypatch):
    monkeypatch.setattr(gate, "FAILURES", [])


def _manifest():
    return json.loads(gate.MANIFEST.read_text(encoding="utf-8"))


def _one_plate(tmp_path, config_edit=None, svg_edit="", html_edit=""):
    """Manifest holding one real plate, its config and SVG/HTML copied to tmp_path."""
    ex = _manifest()["examples"][0]
    prov = ex["provenance"]
    cfg = json.loads((gate.ROOT / prov["config"]).read_text(encoding="utf-8"))
    cfg.update(config_edit or {})
    (tmp_path / "plate.json").write_text(json.dumps(cfg), encoding="utf-8")
    svg = (gate.ROOT / prov["renders"]["svg"]).read_text(encoding="utf-8")
    (tmp_path / "plate.svg").write_text(svg + svg_edit, encoding="utf-8")
    renders = {"svg": str(tmp_path / "plate.svg")}
    if prov["renders"].get("html"):
        html = (gate.ROOT / prov["renders"]["html"]).read_text(encoding="utf-8")
        (tmp_path / "plate.html").write_text(html + html_edit, encoding="utf-8")
        renders["html"] = str(tmp_path / "plate.html")
    ex["provenance"] = {"config": str(tmp_path / "plate.json"), "renders": renders}
    return {"examples": [ex]}


def test_changed_committed_svg_is_reported(tmp_path):
    pytest.importorskip("brotli")
    m = _one_plate(tmp_path, svg_edit="<!-- tampered -->")
    gate.check_parity(m)
    assert len(gate.FAILURES) == 1
    assert m["examples"][0]["id"] in gate.FAILURES[0] and "drift" in gate.FAILURES[0]


def test_changed_committed_html_is_reported(tmp_path):
    pytest.importorskip("brotli")
    m = _one_plate(tmp_path, html_edit="<!-- tampered -->")
    gate.check_parity(m)
    assert len(gate.FAILURES) == 1
    assert m["examples"][0]["id"] in gate.FAILURES[0] and "HTML drift" in gate.FAILURES[0]


def test_rejected_config_is_reported(tmp_path, capsys):
    pytest.importorskip("brotli")
    m = _one_plate(tmp_path, config_edit={"II_START": 999})
    gate.check_parity(m)
    assert gate.FAILURES == [f"{m['examples'][0]['id']}: builder failed on {tmp_path / 'plate.json'}"]
    assert "ValueError: II_START=999" in capsys.readouterr().out


@pytest.mark.parametrize("code", [2, "boom", 0])
def test_builder_system_exit_does_not_end_the_run(tmp_path, monkeypatch, code):
    def exit_builder(argv):
        raise SystemExit(code)

    monkeypatch.setattr(gate.load_builder(), "main", exit_builder)
    gate.check_parity(_one_plate(tmp_path))
    # even exit 0 is a failed plate when no SVG was written
    assert len(gate.FAILURES) == 1


def test_every_expected_plate_is_compared(monkeypatch, capsys):
    m = _manifest()
    committed = {
        gate.ROOT / ex["provenance"]["config"]: (
            gate.norm((gate.ROOT / ex["provenance"]["renders"]["svg"]).read_text(encoding="utf-8")),
            gate.norm((gate.ROOT / ex["provenance"]["renders"]["html"]).read_text(encoding="utf-8")),
        )
        for ex in m["examples"]
    }
    monkeypatch.setattr(gate, "regen", lambda cfg: committed[cfg])
    gate.check_parity(m)
    want = m["scope"]["coverage"]["rendered_examples"]
    assert gate.FAILURES == []
    assert f"parity: {want} config->committed-SVG pairs + {want} HTML pairs compared" in capsys.readouterr().out
