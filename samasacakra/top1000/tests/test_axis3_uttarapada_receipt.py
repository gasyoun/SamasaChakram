"""Keep the active W3.2 uttarapada receipt aligned with the built Drumam page."""

from __future__ import annotations

import json

from scripts.eval_top1000_drumam_audit import (
    REPO_ROOT,
    TOP1000_TSV,
    _load_top1000,
    audit_corpus_signals,
    render_uttarapada_summary,
    run_drumam_vm,
)

# If detector behavior changes intentionally, generate a new dated receipt and
# advance these paths rather than rewriting a previously accepted snapshot.
REPORT_DIR = REPO_ROOT / "reports"
AUDIT_JSON = REPORT_DIR / "w3_1_2_top1000_drumam_audit_2026-12-17.json"
AUDIT_MD = REPORT_DIR / "W3_1_2_TOP1000_DRUMAM_AUDIT_2026-12-17.md"


def test_uttarapada_receipt_matches_frozen_corpus() -> None:
    corpus = _load_top1000(TOP1000_TSV)
    vm_signals = run_drumam_vm()["signals"]
    assert len(vm_signals) == len(corpus) == 1000
    fresh = audit_corpus_signals(corpus, vm_signals)["drumam_signals"]
    receipt = json.loads(AUDIT_JSON.read_text(encoding="utf-8"))
    saved = receipt["w3_2_axis3_corpus_signals"]["drumam_signals"]
    uttarapada_keys = (
        "uttarapada_single_count",
        "uttarapada_multi_count",
        "uttarapada_single_disagreements",
    )
    assert {key: saved[key] for key in uttarapada_keys} == {
        key: fresh[key] for key in uttarapada_keys
    }
    assert render_uttarapada_summary(fresh) in AUDIT_MD.read_text(
        encoding="utf-8"
    ).splitlines()
