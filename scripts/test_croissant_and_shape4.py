"""Verification tests for Shape 4 ACL/ARR companion artifacts (Croissant, ReproEvalCard, canary)."""

from __future__ import annotations

import json
from pathlib import Path

from scripts import build_croissant as bc

REPO_ROOT = Path(__file__).resolve().parent.parent
CANARY = "SAMASACHAKRAM_CANARY_2026_12_25:7f4c9a2e-3b1d-4e8a-9c5f-a1b2c3d4e5f6"


def test_croissant_matches_fresh_build_and_digests() -> None:
    croissant_path = REPO_ROOT / "samasacakra" / "croissant.json"
    assert croissant_path.exists()
    committed = json.loads(croissant_path.read_text(encoding="utf-8"))
    fresh = bc.build_croissant(REPO_ROOT)
    assert committed == fresh
    assert committed["conformsTo"] == "http://mlcommons.org/croissant/1.0"
    assert len(committed["distribution"]) == len(bc.DISTRIBUTIONS)
    assert CANARY in committed["description"]


def test_repro_eval_card_and_readme_disclosure() -> None:
    card = (REPO_ROOT / "docs" / "REPRO_EVAL_CARD.md").read_text(encoding="utf-8")
    readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
    sittings = (REPO_ROOT / "research" / "sittings" / "README.md").read_text(encoding="utf-8")
    datasheet = (REPO_ROOT / "samasacakra" / "DATASHEET.md").read_text(encoding="utf-8")

    assert CANARY in card
    assert CANARY in sittings
    assert CANARY in datasheet
    assert "primary = **EMNLP 2027**" in card
    assert "public-text exposure unverified" in card
    assert "ARR Responsible NLP Section E" in card
    assert "ARR Responsible NLP Section E" in readme
    assert "docs/REPRO_EVAL_CARD.md" in readme
    assert "samasacakra/croissant.json" in readme
