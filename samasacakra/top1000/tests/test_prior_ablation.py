"""Standalone offline tests for SC-H2 multi-source frozen gold and prior ablation."""

from __future__ import annotations

import importlib.util
import json
import sys
from collections import Counter
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[3]
SCRIPTS_DIR = REPO_ROOT / "scripts"
DATA_DIR = REPO_ROOT / "samasacakra" / "top1000" / "data"
REPORTS_DIR = REPO_ROOT / "reports"


def _load_epa():
    spec = importlib.util.spec_from_file_location("eval_prior_ablation", SCRIPTS_DIR / "eval_prior_ablation.py")
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules["eval_prior_ablation"] = mod
    spec.loader.exec_module(mod)
    return mod


epa = _load_epa()


def test_normalize_stem_maps_known_allomorphs() -> None:
    assert epa.normalize_stem("a") == "a_neg"
    assert epa.normalize_stem("an") == "a_neg"
    assert epa.normalize_stem("mahā") == "mahat"
    assert epa.normalize_stem("mahat") == "mahat"
    assert epa.normalize_stem("dur") == "dus"
    assert epa.normalize_stem("duḥ") == "dus"
    assert epa.normalize_stem("nir") == "nis"
    assert epa.normalize_stem("dharmaḥ") == "dharma"


def test_norm_s1_s2_abstains_on_conflict_and_backs_off() -> None:
    train = [
        {"stem1": "mahā", "stem2": "rāja", "stem1_norm": "mahat", "stem2_norm": "rāja", "gold": "tatpurusa"},
        {"stem1": "mahā", "stem2": "deva", "stem1_norm": "mahat", "stem2_norm": "deva", "gold": "tatpurusa"},
        {"stem1": "mahā", "stem2": "kavi", "stem1_norm": "mahat", "stem2_norm": "kavi", "gold": "tatpurusa"},
        {"stem1": "su", "stem2": "bāhu", "stem1_norm": "su", "stem2_norm": "bāhu", "gold": "bahuvrihi"},
        {"stem1": "pīta", "stem2": "bāhu", "stem1_norm": "pīta", "stem2_norm": "bāhu", "gold": "bahuvrihi"},
        {"stem1": "dīrgha", "stem2": "bāhu", "stem1_norm": "dīrgha", "stem2_norm": "bāhu", "gold": "bahuvrihi"},
    ]
    tables = epa._fit_stem_tables(train)
    # Conflict: mahat -> tatpurusa vs bāhu -> bahuvrihi must abstain (None).
    conflict_row = {"stem1": "mahat", "stem2": "bāhu", "stem1_norm": "mahat", "stem2_norm": "bāhu"}
    assert epa._predict_row(conflict_row, tables, "norm_s1_s2", support_min=3, majority_min=0.7) is None
    # Unseen stem1 backed off to stem2_norm -> bahuvrihi.
    backoff_row = {"stem1": "cakra", "stem2": "bāhu", "stem1_norm": "cakra", "stem2_norm": "bāhu"}
    assert epa._predict_row(backoff_row, tables, "norm_s1_s2", support_min=3, majority_min=0.7) == "bahuvrihi"


def test_frozen_gold_tsv_integrity_and_standalone_eval() -> None:
    frozen_path = DATA_DIR / "sc_h2_frozen_gold.tsv"
    assert frozen_path.exists()
    rows = epa.load_frozen_gold(frozen_path)
    assert len(rows) == 100
    assert len({r["id"] for r in rows}) == 100
    sources = Counter(r["source"] for r in rows)
    assert sources == {"gita": 50, "sangram_p4": 26, "scharf": 14, "sangram_bv": 10}
    classes = Counter(r["gold_class"] for r in rows)
    assert classes == {"tatpurusa": 53, "bahuvrihi": 47}
    for r in rows:
        assert r["stem1"] and r["stem2"]
        assert r["stem1_norm"] == epa.normalize_stem(r["stem1"])
        assert r["stem2_norm"] == epa.normalize_stem(r["stem2"])

    res = epa.probe_frozen_gold(frozen_path)
    assert res["n"] == 100
    assert len(res["cv_results"]) == 12


def test_committed_sc_h2_sidecar_consistent() -> None:
    sidecar = REPORTS_DIR / "sc_h2_multisource_prior_2026-12-16.json"
    assert sidecar.exists()
    data = json.loads(sidecar.read_text(encoding="utf-8"))
    assert data["meta"]["pool_total"] == 725
    assert data["meta"]["frozen_n"] == 100
    assert data["verdict"] == "DEFER"
    assert data["ood_passing"] == []
    assert any(r["passes_bar"] for r in data["cross_genre_passing"])
