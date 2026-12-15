"""Offline unit tests for SC-H6 cross-family agreement and probe prompt hygiene."""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[3]
SCRIPTS_DIR = REPO_ROOT / "scripts"
SAMASACAKRA_DIR = REPO_ROOT / "samasacakra"


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


kappa_mod = _load_module("eval_cross_family_kappa", SCRIPTS_DIR / "eval_cross_family_kappa.py")
probe_mod = _load_module("sc_h6_cross_family_probe", SAMASACAKRA_DIR / "sc_h6_cross_family_probe.py")


def test_kappa_and_alpha_known_fixtures() -> None:
    perfect = ["a", "b", "c", "a", "b"]
    assert kappa_mod.cohens_kappa(perfect, perfect) == pytest.approx(1.0)
    assert kappa_mod.krippendorff_alpha_nominal(perfect, perfect) == pytest.approx(1.0)
    assert kappa_mod.multi_rater_alpha_nominal([perfect, perfect, perfect]) == pytest.approx(1.0)

    # Complete symmetrical disagreement -> negative chance-corrected agreement.
    a = ["x", "y", "x", "y"]
    b = ["y", "x", "y", "x"]
    assert kappa_mod.cohens_kappa(a, b) < 0.0
    assert kappa_mod.krippendorff_alpha_nominal(a, b) < 0.0


def test_taxonomy_non_tatpurusa_regression_fixed() -> None:
    """Ensure substring bug ('dv' in 'samahare-dvigu', missing itaretara/sasthyartha) stays dead."""
    class_map = kappa_mod.load_class_map()
    assert not kappa_mod.is_non_tatpurusa("samahare-dvigu", class_map)
    assert not kappa_mod.is_non_tatpurusa("uttarapade", class_map)
    assert not kappa_mod.is_non_tatpurusa("ekadesin", class_map)  # legacy alias for prathama
    assert kappa_mod.is_non_tatpurusa("itaretara", class_map)
    assert kappa_mod.is_non_tatpurusa("samahara-dv", class_map)
    assert kappa_mod.is_non_tatpurusa("sasthyartha", class_map)
    assert kappa_mod.is_non_tatpurusa("loc-bv", class_map)
    assert kappa_mod.is_non_tatpurusa("adi", class_map)
    assert kappa_mod.is_non_tatpurusa("yatha", class_map)


def test_baseline_human_x_model_counts_match_taxonomy() -> None:
    report = kappa_mod.compute_report()
    assert report["n_gold"] == 18
    jev = report["human_x_model"]["jev-1.13.0"]
    assert jev["all"]["n"] == 18
    assert jev["all"]["agree"] == 11
    # True non-tatpurusa count on the 18 gallery compounds is 6 (3 bv + 2 dv + 1 av), not 5.
    assert jev["non_tatpurusa"]["n"] == 6
    assert jev["tatpurusa"]["n"] == 12
    assert jev["coarse_4class"]["n"] == 18


def test_probe_states_cover_gold_and_stay_leak_free() -> None:
    base = probe_mod.load_base_probe()
    leaves = base.load_leaves(SAMASACAKRA_DIR / "samasacakra-taxonomy.json")
    assert len(leaves) == 58
    assert set(base.GOLD.keys()) == set(base.STATES.keys())
    assert len(base.GOLD) == 18

    forbidden = ("tatpuruṣa", "tatpurusa", "bahuvrīhi", "bahuvrihi", "dvandva", "avyayībhāva", "avyayibhava")
    for stem in base.GOLD:
        state_text = base.build_state(stem).lower()
        for bad in forbidden:
            assert bad not in state_text, f"structural leak {bad!r} in state for {stem}"


def test_parse_choice_response_handles_fences_and_rejects_invalid() -> None:
    valid = {"sasthi", "loc-bv", "itaretara"}
    choice, conf = probe_mod.parse_choice_response(
        '```json\n{"choice": "itaretara", "confidence": 0.85}\n```', valid
    )
    assert choice == "itaretara"
    assert conf == pytest.approx(0.85)

    with pytest.raises(ValueError):
        probe_mod.parse_choice_response('{"choice": "nonexistent", "confidence": 0.5}', valid)


def test_committed_sc_h6_sidecars_valid() -> None:
    base = probe_mod.load_base_probe()
    leaves = {lf["id"] for lf in base.load_leaves(SAMASACAKRA_DIR / "samasacakra-taxonomy.json")}
    sidecars = sorted(SAMASACAKRA_DIR.glob("sc_h6_*_results.json"))
    for path in sidecars:
        data = json.loads(path.read_text(encoding="utf-8"))
        items = data.get("items", [])
        assert len(items) == 18, f"{path.name}: expected 18 items"
        assert {it["stem"] for it in items} == set(base.GOLD.keys())
        for it in items:
            assert it["predicted"] in leaves, f"{path.name}: invalid predicted leaf {it['predicted']!r}"
            assert 0.0 <= float(it["confidence"]) <= 1.0
