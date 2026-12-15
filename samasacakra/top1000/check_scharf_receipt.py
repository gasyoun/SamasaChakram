#!/usr/bin/env python3
"""H8602 / W3.3 fail-closed guard on the Scharf rights fork (ADR-free, stdlib only).

The card has two branches and no third (H4234 lock):

* blocked branch — ``data/scharf_rights_receipt.md`` carries exactly three
  fields (``edition``, ``access``, ``permission verdict``) and **zero** extracted
  rows, i.e. ``data/scharf_gold.tsv`` must not exist;
* cleared branch — a permission verdict that starts with ``granted`` (a
  documented basis), after which ``data/scharf_gold.tsv`` must exist, be
  non-empty, carry all required provenance columns, and have unique IDs.

Usage:
    python samasacakra/top1000/check_scharf_receipt.py [--selftest] [--root PATH]
"""

from __future__ import annotations

import argparse
import csv
import sys
import tempfile
from pathlib import Path

FIELDS = ("edition", "access", "permission verdict")
REQUIRED_TSV_COLS = (
    "id",
    "form",
    "type_fine",
    "vigraha",
    "page_or_section",
    "source_id",
    "provenance",
    "confidence",
)
NON_EMPTY_TSV_COLS = (
    "id",
    "form",
    "type_fine",
    "page_or_section",
    "source_id",
    "provenance",
    "confidence",
)
RECEIPT_REL = Path("samasacakra/top1000/data/scharf_rights_receipt.md")
TSV_REL = Path("samasacakra/top1000/data/scharf_gold.tsv")
REPORT_GLOB = "SCHARF_RIGHTS_AND_DEDUP_*.md"


def parse_fields(text: str) -> dict:
    """Return every `key | value` row of the receipt, keyed by field name.

    Markdown table header rows (the row followed by a ``|---|`` separator) are
    skipped, so a header cannot masquerade as a fourth field.
    """
    rows = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped.startswith("|"):
            continue
        cells = [c.strip() for c in stripped.strip("|").split("|")]
        rows.append(cells)

    def is_sep(cells) -> bool:
        return bool(cells) and all(c and set(c) <= set("-: ") for c in cells)

    out: dict = {}
    for i, cells in enumerate(rows):
        nxt = rows[i + 1] if i + 1 < len(rows) else []
        if len(nxt) == len(cells) and is_sep(nxt):
            continue  # header row
        if len(cells) != 2:
            continue
        key = cells[0].strip("`* ").strip()
        if not key or is_sep([key]):
            continue
        out[key] = cells[1]
    return out


def _validate_cleared_tsv(tsv: Path) -> list[str]:
    problems: list[str] = []
    with tsv.open(encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh, delimiter="\t")
        fieldnames = tuple(reader.fieldnames or ())
        missing_cols = [c for c in REQUIRED_TSV_COLS if c not in fieldnames]
        if missing_cols:
            problems.append(f"scharf_gold.tsv missing required columns: {missing_cols}")
            return problems
        rows = list(reader)
    if not rows:
        problems.append("permission verdict is `granted` but data/scharf_gold.tsv has 0 rows")
        return problems
    seen_ids: set[str] = set()
    for idx, row in enumerate(rows, 1):
        for col in NON_EMPTY_TSV_COLS:
            if not (row.get(col) or "").strip():
                problems.append(f"scharf_gold.tsv row {idx} has empty `{col}`")
        rid = (row.get("id") or "").strip()
        if rid in seen_ids:
            problems.append(f"scharf_gold.tsv duplicate id `{rid}`")
        seen_ids.add(rid)
    return problems


def check(root: Path) -> list:
    problems: list = []
    receipt = root / RECEIPT_REL
    tsv = root / TSV_REL
    reports = sorted((root / "reports").glob(REPORT_GLOB))
    if not receipt.exists():
        return [f"missing receipt: {RECEIPT_REL}"]
    fields = parse_fields(receipt.read_text(encoding="utf-8"))
    if tuple(fields) != FIELDS:
        problems.append(
            f"receipt must carry exactly {FIELDS}, got {tuple(fields) or 'nothing'}"
        )
    for name in FIELDS:
        if name in fields and not fields[name].strip():
            problems.append(f"field `{name}` is empty")
    verdict = fields.get("permission verdict", "").strip("` ").lower()
    if verdict.startswith("granted"):
        if not tsv.exists():
            problems.append("permission verdict is `granted` but data/scharf_gold.tsv is missing")
        else:
            problems.extend(_validate_cleared_tsv(tsv))
    elif tsv.exists():
        problems.append(
            "permission verdict is not `granted` but data/scharf_gold.tsv exists — "
            "the blocked branch must extract zero rows"
        )
    if not reports:
        problems.append(f"no dated report reports/{REPORT_GLOB}")
    return problems


def _selftest() -> int:
    blocked_receipt = "\n".join(
        [
            "# receipt",
            "| field | value |",
            "|---|---|",
            "| `edition` | scharf-fragment |",
            "| `access` | available — probe |",
            "| `permission verdict` | `unknown` — no basis |",
        ]
    )
    granted_receipt = blocked_receipt.replace("`unknown` — no basis", "`granted` — MG ruling")
    good_tsv = "\t".join(REQUIRED_TSV_COLS) + "\n" + "\t".join(
        [
            "scharf-ramopakhyana-2003-compounds#p12.1",
            "rāma-lakṣmaṇa-śatrughna",
            "itaretara-dvandva",
            "rāmaḥ ca lakṣmaṇaḥ ca śatrughnaḥ ca",
            "p.48 (PDF p.12)",
            "scharf-ramopakhyana-2003-compounds#p12.1",
            "Ramopakhyana 258.7",
            "high",
        ]
    ) + "\n"
    cases = []
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / RECEIPT_REL).parent.mkdir(parents=True)
        (root / "reports").mkdir()
        (root / "reports" / "SCHARF_RIGHTS_AND_DEDUP_2026-12-05.md").write_text("x", encoding="utf-8")
        (root / RECEIPT_REL).write_text(blocked_receipt, encoding="utf-8")
        cases.append(("positive: blocked receipt + zero rows + report", check(root), 0))
        (root / TSV_REL).write_text("id\n1\n", encoding="utf-8")
        cases.append(("negative: TSV while permission unknown", check(root), 1))
        (root / RECEIPT_REL).write_text(granted_receipt, encoding="utf-8")
        (root / TSV_REL).write_text(good_tsv, encoding="utf-8")
        cases.append(("positive: granted receipt + valid TSV + report", check(root), 0))
        (root / TSV_REL).unlink()
        cases.append(("negative: granted receipt but missing TSV", check(root), 1))
        (root / RECEIPT_REL).write_text(blocked_receipt + "\n| `notes` | extra field |\n", encoding="utf-8")
        cases.append(("negative: a fourth field", check(root), 1))
        (root / RECEIPT_REL).write_text(blocked_receipt, encoding="utf-8")
        (root / "reports" / "SCHARF_RIGHTS_AND_DEDUP_2026-12-05.md").unlink()
        cases.append(("negative: report missing", check(root), 1))
    failed = 0
    for label, problems, want_fail in cases:
        got_fail = 1 if problems else 0
        ok = got_fail == want_fail
        failed += not ok
        print(f"{'PASS' if ok else 'FAIL'} {label} -> {problems or 'clean'}")
    print(f"selftest: {len(cases) - failed}/{len(cases)} cases as expected")
    return 1 if failed else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--selftest", action="store_true", help="run the built-in positive/negative fixtures")
    ap.add_argument("--root", default=str(Path(__file__).resolve().parents[2]))
    args = ap.parse_args()
    if args.selftest:
        return _selftest()
    problems = check(Path(args.root))
    if problems:
        for p in problems:
            print("REFUSED:", p)
        return 1
    tsv = Path(args.root) / TSV_REL
    if tsv.exists():
        n_rows = sum(1 for _ in tsv.open(encoding="utf-8")) - 1
        print(f"OK: receipt granted, {n_rows} rows in {TSV_REL}, dated report present")
    else:
        print("OK: receipt carries exactly the three fields, zero extracted rows, dated report present")
    return 0


if __name__ == "__main__":
    sys.exit(main())
