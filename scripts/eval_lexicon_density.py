#!/usr/bin/env python3
"""SC-H12: lexicon-to-corpus compound-density eval (plan unit A5, reuse-first).

Question (pre-registered): what share of the frozen `top1000_typed.tsv`
compounds is COMPOSITIONAL-proxy, i.e. ABSENT as a standalone headword form
from the Cologne MW/PWG unique-key exports (now-2026)?  Stratified by compound
member count (2 / 3 / 4+).

Reuse-first (REUSE_INDEX bars re-deriving DCS↔CDSL joins):
- the registered DCS↔CDSL crosswalk
  (`csl-apidev/simple-search/dcs_xref/dcs_cdsl_xref.tsv`, 12,946→15,902 rows,
  81.4% linked) is consumed as a SECONDARY lens only: for top1000 forms that
  form-match an xref `slp1` row we report the xref's own `in_cdsl` verdict;
  no new join is derived.
- standalone-headword membership is a set-membership check against the
  registered `SanskritLexicography/HeadwordLists/now-2026/
  {MW,PWG}-unique-key{1,2}-*.txt` exports (SLP1 keys).

Matching is EXACT-FORM ONLY (pre-registered): IAST→SLP1 via the shared
`scripts/_sanskrit_util.py` loader; no sandhi/vṛddhi variant chasing, no
fuzzy tiering.  "Absent as form" ≠ "absent as lexeme" — the report carries
this caveat; a tiered variant chase belongs to /crosswalk-build, not here.

All three inputs live in SIBLING repos and are READ-ONLY.  When a sibling is
absent (e.g. GitHub Actions), the script SKIPS gracefully (exit 0, explicit
message) — it must never gate on local paths.  The pytest coverage uses
offline synthetic fixtures only.

The ">65% compositional" figure is a registered HYPOTHESIS with the linkset
coverage as its baseline — never an acceptance goal.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))
from scripts._sanskrit_util import to_slp1  # noqa: E402  (house loader)

TOP1000_PATH = REPO_ROOT / "samasacakra" / "top1000" / "data" / "top1000_typed.tsv"


def _resolve_sibling(*rel: str) -> Path:
    """Resolve a sibling-repo path from the repo's ancestors.

    Works both from the main checkout (`REPO_ROOT.parent` = the workspace root)
    and from a git worktree (climb to the real workspace); if nothing is found,
    returns the `REPO_ROOT.parent` default so the caller's graceful skip fires
    (CI-safe: the eval never gates on local paths).
    """
    for base in (REPO_ROOT.parent, *REPO_ROOT.parents[1:]):
        cand = base.joinpath(*rel)
        if cand.exists():
            return cand
    return REPO_ROOT.parent.joinpath(*rel)


XREF_PATH = _resolve_sibling("csl-apidev", "simple-search", "dcs_xref", "dcs_cdsl_xref.tsv")
HEADWORD_DIR = _resolve_sibling("SanskritLexicography", "HeadwordLists", "now-2026")


def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


def load_top1000(path: Path) -> list[dict]:
    """Frozen classifier table; members column is used as-is (no de-artifacting)."""
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def member_count(row: dict) -> int:
    return len(row["members"].split())


def load_xref(path: Path) -> dict[str, int]:
    """slp1 → in_cdsl from the registered DCS↔CDSL crosswalk (consumed, not re-derived)."""
    out: dict[str, int] = {}
    with path.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t")
        for row in reader:
            slp1 = row["slp1"]
            if slp1 not in out:  # first occurrence wins; duplicates disclosed via len()
                out[slp1] = int(row["in_cdsl"])
    return out


def load_headwords(directory: Path, prefix: str) -> set[str]:
    """Union of unique-key1 + unique-key2 lines for one dictionary prefix (SLP1 keys)."""
    keys: set[str] = set()
    for keyno in (1, 2):
        for p in sorted(directory.glob(f"{prefix}-unique-key{keyno}-*.txt")):
            keys |= {ln.strip() for ln in p.read_text(encoding="utf-8-sig").splitlines() if ln.strip()}
    return keys


def _stratum(n_members: int) -> str:
    return "2" if n_members == 2 else ("3" if n_members == 3 else "4+")


def evaluate(
    rows: list[dict], mw: set[str], pwg: set[str], xref: dict[str, int]
) -> dict:
    """Pre-registered scoring: compositional-proxy = absent from MW ∪ PWG key exports (exact form)."""
    strata = ("2", "3", "4+")
    agg = {s: {"n": 0, "listed_union": 0, "listed_mw": 0, "listed_pwg": 0} for s in strata}
    total = {"n": 0, "listed_union": 0, "listed_mw": 0, "listed_pwg": 0}
    xref_matched = xref_anchored = xref_unanchored = 0

    for row in rows:
        form = to_slp1(row["compound"])
        s = _stratum(member_count(row))
        in_mw = form in mw
        in_pwg = form in pwg
        listed = in_mw or in_pwg
        total["n"] += 1
        total["listed_union"] += listed
        total["listed_mw"] += in_mw
        total["listed_pwg"] += in_pwg
        agg[s]["n"] += 1
        agg[s]["listed_union"] += listed
        agg[s]["listed_mw"] += in_mw
        agg[s]["listed_pwg"] += in_pwg
        if form in xref:
            xref_matched += 1
            if xref[form] == 1:
                xref_anchored += 1
            else:
                xref_unanchored += 1

    by_stratum = {}
    for s in strata:
        n = agg[s]["n"]
        by_stratum[s] = {
            "n": n,
            "listed_mw": agg[s]["listed_mw"],
            "listed_pwg": agg[s]["listed_pwg"],
            "listed_union": agg[s]["listed_union"],
            "compositional": n - agg[s]["listed_union"],
            "compositional_share": round((n - agg[s]["listed_union"]) / n, 4) if n else None,
        }
    n = total["n"]
    return {
        "n": n,
        "listed_mw": total["listed_mw"],
        "listed_pwg": total["listed_pwg"],
        "listed_union": total["listed_union"],
        "compositional": n - total["listed_union"],
        "compositional_share": round((n - total["listed_union"]) / n, 4) if n else None,
        "by_member_count": by_stratum,
        "xref_secondary_lens": {
            "forms_matched": xref_matched,
            "in_cdsl_anchored": xref_anchored,
            "in_cdsl_unanchored": xref_unanchored,
            "note": "DCS lemma forms form-matching the registered crosswalk; in_cdsl is the crosswalk's own verdict (consumed, not re-derived).",
        },
        "hypothesis": {
            "claim": ">65% of top1000 DCS compounds are compositional (absent as standalone MW/PWG headword forms)",
            "threshold_share": 0.65,
        },
    }


def provenance() -> dict:
    out: dict = {"top1000": {"path": "samasacakra/top1000/data/top1000_typed.tsv", "sha256": sha256_of(TOP1000_PATH), "rows": len(load_top1000(TOP1000_PATH))}}
    if XREF_PATH.is_file():
        out["xref"] = {"path": "csl-apidev/simple-search/dcs_xref/dcs_cdsl_xref.tsv", "sha256": sha256_of(XREF_PATH), "rows": sum(1 for _ in XREF_PATH.open(encoding="utf-8")) - 1, "recorded_commit": "ec569682e6cdb01cd4f911bd2016a90f23f17e30 (2026-07-03)"}
    if HEADWORD_DIR.is_dir():
        files = {}
        for prefix in ("MW", "PWG"):
            for keyno in (1, 2):
                for p in sorted(HEADWORD_DIR.glob(f"{prefix}-unique-key{keyno}-*.txt")):
                    files[p.name] = {"sha256": sha256_of(p), "lines": sum(1 for _ in p.open(encoding="utf-8-sig"))}
        out["headword_exports"] = files
    return out


def siblings_present() -> bool:
    return XREF_PATH.is_file() and HEADWORD_DIR.is_dir()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="SC-H12 lexicon-density eval (read-only siblings; graceful skip in CI).")
    parser.add_argument("--json", type=Path, default=None, help="Write the result JSON sidecar to this path.")
    args = parser.parse_args(argv)

    if not siblings_present():
        print("SKIPPED: sibling inputs absent (csl-apidev xref / HeadwordLists now-2026) — eval never gates on local paths (CI-safe).")
        return 0

    rows = load_top1000(TOP1000_PATH)
    mw = load_headwords(HEADWORD_DIR, "MW")
    pwg = load_headwords(HEADWORD_DIR, "PWG")
    xref = load_xref(XREF_PATH)
    result = evaluate(rows, mw, pwg, xref)
    result["provenance"] = provenance()

    print("# SC-H12 Lexicon-to-Corpus Compound Density (exact-form membership)")
    print("| Stratum | N | listed MW | listed PWG | listed union | compositional (absent) | share absent |")
    print("|---|---:|---:|---:|---:|---:|---:|")
    for s in ("2", "3", "4+"):
        b = result["by_member_count"][s]
        print(f"| {s} members | {b['n']} | {b['listed_mw']} | {b['listed_pwg']} | {b['listed_union']} | {b['compositional']} | {b['compositional_share']} |")
    print(f"| all | {result['n']} | {result['listed_mw']} | {result['listed_pwg']} | {result['listed_union']} | {result['compositional']} | {result['compositional_share']} |")
    xl = result["xref_secondary_lens"]
    print(f"\nSecondary lens (registered DCS↔CDSL crosswalk): forms matched {xl['forms_matched']}, in_cdsl=1 {xl['in_cdsl_anchored']}, in_cdsl=0 {xl['in_cdsl_unanchored']}.")
    h = result["hypothesis"]
    verdict = "SUPPORTED" if (result["compositional_share"] or 0) > h["threshold_share"] else "REFUTED"
    print(f"Hypothesis '{h['claim']}': compositional share = {result['compositional_share']} → {verdict} vs threshold {h['threshold_share']}.")

    if args.json:
        args.json.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"\nJSON sidecar written: {args.json}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
