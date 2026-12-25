#!/usr/bin/env python3
"""Apply MG decisions exported from samasachakram-m3_core8-64_review.html to m3_core8_bank.json.

Default mode is --dry-run (prints exact delta without modifying files).
Pass --apply to write drumam/src/m3_core8_bank.json.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
BANK_PATH = REPO_ROOT / "drumam" / "src" / "m3_core8_bank.json"


def _extract_decisions(payload: dict) -> dict[str, dict]:
    raw = payload.get("decisions") or payload.get("items") or {}
    out: dict[str, dict] = {}
    if isinstance(raw, list):
        for entry in raw:
            if isinstance(entry, dict) and "id" in entry:
                out[str(entry["id"])] = entry
    elif isinstance(raw, dict):
        for k, v in raw.items():
            if isinstance(v, str):
                out[str(k)] = {"decision": v, "note": ""}
            elif isinstance(v, dict):
                out[str(k)] = v
    return out


def apply_decisions(decisions_path: Path, *, apply: bool = False, reviewer: str = "MG") -> int:
    payload = json.loads(decisions_path.read_text(encoding="utf-8"))
    decisions = _extract_decisions(payload)
    bank = json.loads(BANK_PATH.read_text(encoding="utf-8"))
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    known_primary = {t["id"]: t for t in bank["tasks"]}
    known_adv = {a["id"]: a for a in bank.get("advanced_candidates") or []}
    unknown = sorted(set(decisions) - set(known_primary) - set(known_adv))
    if unknown:
        print(f"ERROR: unknown card id(s): {', '.join(unknown)}", file=sys.stderr)
        return 2

    counts = {"approved": 0, "rejected": 0, "deferred": 0, "unchanged": 0}
    for tid, task in known_primary.items():
        rec = decisions.get(tid)
        if not rec:
            counts["unchanged"] += 1
            continue
        verdict = (rec.get("decision") or rec.get("verdict") or "").lower()
        note = (rec.get("note") or "").strip()
        if verdict in {"approve", "approved"}:
            new_status = "approved"
            counts["approved"] += 1
        elif verdict in {"reject", "rejected"}:
            new_status = "rejected"
            counts["rejected"] += 1
        elif verdict in {"defer", "deferred"}:
            new_status = "mined_awaiting_review"
            counts["deferred"] += 1
        else:
            print(f"WARNING: skipping {tid} with unknown verdict {verdict!r}", file=sys.stderr)
            counts["unchanged"] += 1
            continue
        if apply:
            task["review"]["status"] = new_status
            task["review"]["reviewed_by"] = reviewer
            task["review"]["reviewed_at"] = stamp
            if note:
                task["review"]["reviewer_note"] = note
        elif new_status != task["review"]["status"] or note:
            print(f"  {tid} ({task['surface_form']}): {task['review']['status']} -> {new_status}" + (f" [note: {note}]" if note else ""))

    for aid, adv in known_adv.items():
        rec = decisions.get(aid)
        if not rec:
            continue
        verdict = (rec.get("decision") or rec.get("verdict") or "").lower()
        note = (rec.get("note") or "").strip()
        print(f"  [quarantined] {aid} ({adv['surface_form']}): verdict={verdict!r}" + (f" [note: {note}]" if note else ""))
        if apply:
            adv["review_verdict"] = verdict
            adv["reviewed_by"] = reviewer
            adv["reviewed_at"] = stamp
            if note:
                adv["reviewer_note"] = note

    mode = "APPLIED" if apply else "DRY-RUN"
    print(f"{mode}: primary approved={counts['approved']} rejected={counts['rejected']} deferred={counts['deferred']} unchanged={counts['unchanged']}")
    if apply:
        BANK_PATH.write_text(json.dumps(bank, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"Updated {BANK_PATH} — run: node scripts/build_drumam.mjs")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("decisions_json", type=Path, help="Path to exported samasachakram-m3_core8-64_decisions.json")
    parser.add_argument("--apply", action="store_true", help="Write changes to drumam/src/m3_core8_bank.json")
    parser.add_argument("--reviewer", default="MG", help="Reviewer label stored in review.reviewed_by")
    args = parser.parse_args(argv)
    return apply_decisions(args.decisions_json, apply=args.apply, reviewer=args.reviewer)


if __name__ == "__main__":
    raise SystemExit(main())
