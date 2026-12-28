"""Tests for the M3.1 Core-8 Drumam candidate bank (scripts/mine_m3_core8.py)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import mine_m3_core8  # noqa: E402


def test_bank_passes_full_offline_validation() -> None:
    assert mine_m3_core8.validate_bank() == []


def test_bank_counts_and_advanced_quarantine() -> None:
    bank = json.loads(mine_m3_core8.BANK_JSON_PATH.read_text(encoding="utf-8"))
    summary = bank["summary"]
    assert summary["primary_total"] == 64
    assert summary["existing_clean_primary"] == 15
    assert summary["mined_fresh_primary"] == 49
    assert summary["remaining_deficit"] == 0
    assert summary["advanced_deferred"] == 1
    assert {a["lemma_iast"] for a in bank["advanced_candidates"]} == {"gṛhajāta"}
    for key in mine_m3_core8.CORE8_ORDER:
        sub = summary["by_subtype"][key]
        assert (sub["total"], sub["train"], sub["next_day_review"], sub["held_out_control"], sub["deficit"]) == (8, 4, 2, 2, 0)
    statuses = {"mined_awaiting_review", "approved", "rejected"}
    assert all(t["review"]["status"] in statuses for t in bank["tasks"])
