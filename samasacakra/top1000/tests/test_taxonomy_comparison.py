"""Sanity validator for docs/TAXONOMY_COMPARISON.md."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DOC = ROOT / "docs" / "TAXONOMY_COMPARISON.md"


def test_taxonomy_comparison_has_required_sections():
    text = DOC.read_text(encoding="utf-8")
    for heading in (
        "# Samāsa Taxonomy Comparison",
        "## Worked Example Classification",
        "## Structural Differences",
        "## Edge-Case & Subtype Divergence Matrix",
        "## Verification & Empirical Anchors",
    ):
        assert heading in text, f"missing heading: {heading}"
    for tradition in ("Kochergina", "Bühler", "Zaliznyak", "Knauer", "Pāṇini", "Leitan"):
        assert tradition in text, f"missing tradition: {tradition}"


def test_didactics_backlog_has_plan():
    backlog = (ROOT / "docs" / "DIDACTICS_BACKLOG.md").read_text(encoding="utf-8")
    assert "# Didactics Backlog" in backlog
    assert "## Implementation Plan" in backlog


def test_samasacakra_taxonomy_has_classes():
    import json

    data = json.loads((ROOT / "samasacakra" / "samasacakra-taxonomy.json").read_text(encoding="utf-8"))
    assert len(data.get("classes", [])) >= 4


