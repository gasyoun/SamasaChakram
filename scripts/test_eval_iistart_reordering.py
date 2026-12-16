"""Unit tests for scripts/eval_iistart_reordering.py (SC-H13, Kendall's tau)."""

from __future__ import annotations

import json

from scripts.eval_iistart_reordering import (
    MANIFEST_PATH,
    _kendall_tau,
    _token_gloss_order,
    main,
)


def test_kendall_tau_known_orders() -> None:
    assert _kendall_tau([0, 1, 2]) == 1.0
    assert _kendall_tau([2, 1, 0]) == -1.0
    assert _kendall_tau([0]) == 1.0  # n < 2
    assert _kendall_tau([]) == 1.0
    # 6 pairs, 1 discordant -> (5-1)/6 = 0.6667
    assert round(_kendall_tau([0, 2, 1, 3]), 4) == 0.6667


def test_token_gloss_order_uses_first_match_then_id_order() -> None:
    # Both stems found, positions increase with token index.
    assert _token_gloss_order(["agni", "śikhā"], "agni's flame (śikhā)") == [0, 1]
    # Order flips when translation mentions the last token first.
    assert _token_gloss_order(["śikhā", "agni"], "agni's flame (śikhā)") == [1, 0]
    # Missing glosses fall to the 10**6 tail, keeping token-id order.
    assert _token_gloss_order(["foo", "bar"], "nothing matches here") == [0, 1]


def test_main_reports_stratified_tau(tmp_path, monkeypatch, capsys) -> None:
    cfg_path = tmp_path / "cfg.json"
    cfg = {"tokens": ["agni", "śikhā"], "II_START": 0}
    cfg_path.write_text(json.dumps(cfg), encoding="utf-8")
    manifest = {
        "examples": [
            {
                "review_status": "approved",
                "provenance": {"config": str(cfg_path)},
                "aligned_translation": {"text": "agni's flame (śikhā)"},
            },
            {
                "review_status": "draft",  # filtered out
                "provenance": {"config": str(cfg_path)},
                "aligned_translation": {"text": "x"},
            },
            {
                "review_status": "approved",
                "provenance": {"config": ""},  # skipped: no config
            },
        ]
    }
    manifest_path = tmp_path / "manifest.json"
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    monkeypatch.setattr("scripts.eval_iistart_reordering.MANIFEST_PATH", manifest_path)

    main()
    out = capsys.readouterr().out
    # II_START=0 < len(tokens)-1=1 -> non-final head bucket.
    assert "Non-final head (II_START < len-1): n=1 | mean tau = 1.0000" in out
    assert "Final head     (II_START == len-1): n=0 | mean tau = 0.0000" in out
    assert MANIFEST_PATH is not manifest_path  # module attribute restored by monkeypatch
