#!/usr/bin/env python3
"""Build `samasacakra/corpus_population.json` — corpus compound-population aggregates.

Source (license-gated ingest, tier=public CC BY-SA 4.0, kosha row
`dcs-compound-dictionary`): VisualDCS `derived-data/Kompozity/names.csv` —
DCS **proper-name** compound splits with frequency vectors
(`surfaceForm; splitIntoParts; partCount; totalFrequency; freq_period_1; …`,
schema per the Kompozity README).  The file is NOT tracked in the current
VisualDCS default branch (H5884 pre-filter-repo backup branch carries it);
the one-time mirror lives in the gitignored `.cache/kompozity/names.csv`.

The committed aggregate JSON is small and deterministic: it is the STORE;
this script plus the cached CSV is the recomputation path (`--check` mode
compares the committed file against a fresh recomputation).

Read-only: the cache file is never modified.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
OUT_PATH = REPO_ROOT / "samasacakra" / "corpus_population.json"


def _resolve_cache() -> Path:
    """The one-time mirror lives gitignored; resolve it from this checkout or the main one.

    A git worktree's REPO_ROOT has no `.cache/`; the main checkout (a sibling
    directory named `SamasaChakram` under an ancestor) does.  Both locations
    are read-only for this script.
    """
    candidates = [REPO_ROOT / ".cache" / "kompozity" / "names.csv"]
    candidates += [base / "SamasaChakram" / ".cache" / "kompozity" / "names.csv" for base in REPO_ROOT.parents]
    for cand in candidates:
        if cand.is_file():
            return cand
    return candidates[0]


CACHE_PATH = _resolve_cache()

SOURCE = {
    "dataset": "VisualDCS Kompozity names.csv — DCS proper-name compound splits with frequency vectors",
    "kosha_id": "dcs-compound-dictionary",
    "kosha_tier": "public",
    "license": "CC BY-SA 4.0",
    "url": "https://raw.githubusercontent.com/gasyoun/VisualDCS/backup%2Fpre-filter-repo-H5884-2026-10-04/derived-data/Kompozity/names.csv",
    "ref": "backup/pre-filter-repo-H5884-2026-10-04 (pre-H5884 filter-repo backup branch)",
    "cache_path": ".cache/kompozity/names.csv (gitignored)",
}

SCOPE_NOTE = (
    "proper-name compounds (Kompozity names.csv) — NOT the general compound population: "
    "cmps.csv (401,478 splits, tracked on the default branch) carries no frequency vector. "
    "Per-leaf corpus occurrence mapping for all 58 wheel leaves remains blocked: the general "
    "frequency table is absent upstream and leaf typing is fence-bound (top1000 legacy gate, "
    "0/1000 zero-shot deterministic coverage)."
)


def _gini(values: list[float]) -> float:
    n = len(values)
    total = sum(values)
    if n == 0 or total == 0:
        return 0.0
    s = sorted(values)
    weighted = sum((i + 1) * v for i, v in enumerate(s))
    return (2.0 * weighted) / (n * total) - (n + 1) / n


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def compute(names_csv: Path) -> dict:
    """Stream the semicolon-delimited rows and aggregate. Read-only."""
    totals: list[int] = []
    hist = {"1": 0, "2": 0, "3": 0, "4_plus": 0}
    forms = set()
    for raw in names_csv.open(encoding="utf-8"):
        line = raw.rstrip("\n")
        if not line:
            continue
        fields = line.split(";")
        if len(fields) < 4:
            continue
        form = fields[0].strip()
        forms.add(form)
        try:
            part_count = int(fields[2])
            total_freq = int(fields[3])
        except ValueError:
            continue
        key = str(part_count) if part_count < 4 else "4_plus"
        hist[key] += 1
        totals.append(total_freq)
    totals.sort()
    n = len(totals)
    total_occ = sum(totals)
    top_decile = sum(totals[int(n * 0.9):]) if n else 0
    return {
        "population": {
            "n_distinct": n,
            "distinct_forms_deduped": len(forms),
            "total_occurrences": total_occ,
            "member_count_histogram": hist,
            "form_gini": round(_gini([float(t) for t in totals]), 4),
            "top_decile_share_pct": round(top_decile / total_occ * 100.0, 2) if total_occ else 0.0,
            "top_form": {"count": totals[-1] if totals else 0},
            "forms_with_single_occurrence": sum(1 for t in totals if t == 1),
        },
        "scope_note": SCOPE_NOTE,
    }


def build_doc(names_csv: Path) -> dict:
    doc = {"generated": "2026-12-16", "source": dict(SOURCE)}
    doc["source"]["sha256"] = _sha256(names_csv)
    doc["source"]["bytes"] = names_csv.stat().st_size
    doc.update(compute(names_csv))
    return doc


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build/verify corpus_population.json from the Kompozity names.csv cache.")
    parser.add_argument("--check", action="store_true", help="Compare the committed JSON against a fresh recomputation instead of writing.")
    args = parser.parse_args(argv)

    if not CACHE_PATH.is_file():
        print("SKIPPED: .cache/kompozity/names.csv absent — the committed corpus_population.json stays authoritative; recomputation needs the one-time mirror.")
        return 0 if not args.check else 1

    fresh = build_doc(CACHE_PATH)
    if args.check:
        committed = json.loads(OUT_PATH.read_text(encoding="utf-8"))
        if committed == fresh:
            print("OK: committed corpus_population.json matches the fresh recomputation.")
            return 0
        print("FAIL: committed corpus_population.json drifted from the recomputation.")
        return 1
    OUT_PATH.write_text(json.dumps(fresh, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    p = fresh["population"]
    print(f"written: {OUT_PATH.relative_to(REPO_ROOT)}")
    print(f"  n_distinct={p['n_distinct']}  total_occurrences={p['total_occurrences']:,}  form_gini={p['form_gini']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
