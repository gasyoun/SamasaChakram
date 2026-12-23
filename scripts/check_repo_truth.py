#!/usr/bin/env python3
"""Parity / truth gate for core SamasaChakram docs (W4.2, Issue #198).

Verifies that manual headline counts and local relative links in:
  - README.md
  - samasacakra/DATASHEET.md
  - docs/SAMASA_KNOWLEDGE_HUB.md
  - docs/ROADMAP_2026_2027.md
  - docs/SAMASACHAKRAM_RESEARCH_AGENDA.md
match the live generated/canonical artifacts in this repository.

Stdlib only, fast (<0.5s), exit 0 on pass / exit 1 listing every mismatch.
"""

from __future__ import annotations

import ast
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

CORE_DOCS = [
    "README.md",
    "samasacakra/DATASHEET.md",
    "docs/SAMASA_KNOWLEDGE_HUB.md",
    "docs/ROADMAP_2026_2027.md",
    "docs/SAMASACHAKRAM_RESEARCH_AGENDA.md",
]


def load_live_facts() -> dict[str, object]:
    tax = json.loads((ROOT / "samasacakra/samasacakra-taxonomy.json").read_text(encoding="utf-8"))
    classes = tax.get("classes", [])
    families = [f for c in classes for f in c.get("families", [])]
    leaves = [lf for f in families for lf in f["leaves"]]
    linked = [lf for lf in leaves if lf.get("diagram") or lf.get("diagrams")]

    pack = json.loads((ROOT / "teaching-pack/example_pack_manifest.json").read_text(encoding="utf-8"))
    examples = pack["examples"]
    approved = sum(1 for e in examples if e.get("review_status") == "approved")
    withheld = sum(1 for e in examples if e.get("review_status") == "withheld")

    rac_tree = ast.parse((ROOT / "scripts/run_all_checks.py").read_text(encoding="utf-8"))
    n_gates = 0
    for node in rac_tree.body:
        if isinstance(node, ast.AnnAssign) and getattr(node.target, "id", None) == "GATES":
            n_gates = len(node.value.elts)  # type: ignore[attr-defined]
        elif isinstance(node, ast.Assign):
            for t in node.targets:
                if getattr(t, "id", None) == "GATES":
                    n_gates = len(node.value.elts)  # type: ignore[attr-defined]

    hc_files = sorted((ROOT / "reports").glob("DRUMAM_HINT_COVERAGE_*.md"))
    hc_pct = None
    if len(hc_files) == 1:
        m = re.search(r"^\|\s*\*\*Total\*\*.*?\|\s*\*\*(\d+\.\d+%)\*\*\s*\|$", hc_files[0].read_text(encoding="utf-8"), re.M)
        if m:
            hc_pct = m.group(1)
    else:
        raise RuntimeError(
            f"expected exactly 1 reports/DRUMAM_HINT_COVERAGE_*.md file, found {len(hc_files)}: "
            f"{[p.name for p in hc_files]}"
        )
    if hc_pct is None:
        raise RuntimeError(f"could not parse Total coverage percentage from {hc_files[0].name}")

    svg_count = len(list((ROOT / "klammerdiagramm").glob("*.svg")))
    json_count = len(list((ROOT / "klammerdiagramm").glob("*.json")))

    return {
        "classes": len(classes),
        "families": len(families),
        "leaves": len(leaves),
        "linked": len(linked),
        "pack_total": len(examples),
        "pack_approved": approved,
        "pack_withheld": withheld,
        "ci_gates": n_gates,
        "hint_cov_pct": hc_pct,
        "kd_svg": svg_count,
        "kd_json": json_count,
    }


def check_links(errors: list[str]) -> int:
    link_re = re.compile(r"\]\(([^)#]+)(?:#[^)]*)?\)")
    checked = 0
    for rel in CORE_DOCS:
        doc = ROOT / rel
        txt = doc.read_text(encoding="utf-8")
        for m in link_re.finditer(txt):
            raw = m.group(1).strip()
            if raw.startswith(("http://", "https://", "mailto:")):
                continue
            checked += 1
            if raw.startswith("/c/") or re.match(r"^[A-Za-z]:/", raw):
                errors.append(f"{rel}: local absolute link forbidden: {raw}")
                continue
            target = (doc.parent / raw).resolve()
            if not target.exists():
                errors.append(f"{rel}: broken relative link: {raw}")
    return checked


def check_contains(rel: str, pattern: str, label: str, errors: list[str]) -> None:
    txt = (ROOT / rel).read_text(encoding="utf-8")
    if not re.search(pattern, txt):
        errors.append(f"{rel}: missing/stale {label} (expected pattern: {pattern})")


def main() -> int:
    facts = load_live_facts()
    errors: list[str] = []

    linked = facts["linked"]
    leaves = facts["leaves"]
    ptotal = facts["pack_total"]
    papp = facts["pack_approved"]
    pwh = facts["pack_withheld"]
    gates = facts["ci_gates"]
    hc = facts["hint_cov_pct"]
    kd_svg = facts["kd_svg"]
    kd_json = facts["kd_json"]

    # Wheel exact-word coverage across all 5 core docs
    check_contains("README.md", rf"\b{linked}\s+лепестк", f"linked leaves ({linked})", errors)
    check_contains("README.md", rf"\b{kd_svg}\s+SVG-пластин", f"klammerdiagramm SVG count ({kd_svg})", errors)
    check_contains("README.md", rf"\b{kd_json}\s+конфигурац", f"klammerdiagramm JSON count ({kd_json})", errors)
    check_contains("README.md", rf"\b{gates}\s+(?:ворот|gates)", f"CI gate count ({gates})", errors)

    check_contains("samasacakra/DATASHEET.md", rf"N={ptotal}`?\s+rendered", f"pack total ({ptotal})", errors)
    check_contains("samasacakra/DATASHEET.md", rf"`{papp}`\s+approved", f"pack approved ({papp})", errors)
    check_contains("samasacakra/DATASHEET.md", rf"`{pwh}`\s+withheld", f"pack withheld ({pwh})", errors)
    check_contains("samasacakra/DATASHEET.md", rf"`{linked}/{leaves}`", f"wheel linked/leaves ({linked}/{leaves})", errors)
    check_contains("samasacakra/DATASHEET.md", rf"\b{gates}\s+gates\b", f"CI gate count ({gates})", errors)

    check_contains("docs/SAMASA_KNOWLEDGE_HUB.md", rf"{linked}/{leaves}\s+листьев", f"wheel coverage ({linked}/{leaves})", errors)
    check_contains("docs/SAMASA_KNOWLEDGE_HUB.md", rf"{ptotal}\s+пластин", f"pack total ({ptotal})", errors)
    check_contains("docs/SAMASA_KNOWLEDGE_HUB.md", rf"{papp}\s+approved\s*/\s*{pwh}\s+withheld", f"pack split ({papp}/{pwh})", errors)
    if hc:
        check_contains("docs/SAMASA_KNOWLEDGE_HUB.md", re.escape(str(hc)), f"hint coverage ({hc})", errors)
        check_contains("docs/ROADMAP_2026_2027.md", re.escape(str(hc)), f"hint coverage ({hc})", errors)

    check_contains("docs/ROADMAP_2026_2027.md", rf"{linked}/{leaves}", f"wheel coverage ({linked}/{leaves})", errors)
    check_contains("docs/ROADMAP_2026_2027.md", rf"`{gates}`\s+ворот\s+CI", f"CI gate count ({gates})", errors)
    roadmap_txt = (ROOT / "docs/ROADMAP_2026_2027.md").read_text(encoding="utf-8")
    if "Kalammerdiagramm" in roadmap_txt:
        errors.append("docs/ROADMAP_2026_2027.md: typo 'Kalammerdiagramm' (use 'Klammerdiagramm')")
    check_contains("docs/SAMASACHAKRAM_RESEARCH_AGENDA.md", rf"{linked}/{leaves}", f"wheel coverage ({linked}/{leaves})", errors)
    check_contains("papers/samasachakram.tex", rf"\b{gates}\b.*(?:CI gates|unified offline CI)", f"papers CI gate count ({gates})", errors)
    if not (ROOT / "docs/didactics-proto/index.html").is_file():
        errors.append("docs/didactics-proto/index.html: missing")

    # AGENTS.md and llms.txt parity
    check_contains("AGENTS.md", rf"\b{gates}\s+gates\b", f"CI gate count ({gates})", errors)
    check_contains("AGENTS.md", r"w12_mw_lexicon\.js", "w12_mw_lexicon.js entry", errors)
    check_contains("AGENTS.md", r"check_repo_truth\.py", "check_repo_truth.py entry", errors)

    root_llms = (ROOT / "llms.txt").read_text(encoding="utf-8")
    docs_llms = (ROOT / "docs/llms.txt").read_text(encoding="utf-8")
    if root_llms != docs_llms:
        errors.append("llms.txt != docs/llms.txt (keep both byte-identical)")
    for token in ("/chastotnosti/", "/ocenka/", "/route/", "papers/"):
        if token not in root_llms:
            errors.append(f"llms.txt: missing entry {token}")

    # Every numbered ADR file must be listed in README.md
    readme_txt = (ROOT / "README.md").read_text(encoding="utf-8")
    for adr in sorted((ROOT / "docs/adr").glob("[0-9][0-9][0-9][0-9]-*.md")):
        if adr.name not in readme_txt:
            errors.append(f"README.md: missing link to {adr.name}")

    links_checked = check_links(errors)

    if errors:
        print("REPO TRUTH CHECK: FAIL", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1

    print(
        f"REPO TRUTH CHECK: PASS ({linked}/{leaves} wheel leaves, {ptotal} pack [{papp}/{pwh}], "
        f"{gates} CI gates, hint cov {hc}, {kd_svg} svg / {kd_json} json, {links_checked} local links OK)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
