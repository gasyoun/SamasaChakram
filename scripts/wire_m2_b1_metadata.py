#!/usr/bin/env python3
"""Month-2 Atlas Batch 1 (M2-B1): wire 17 new exact-word leaf plates.

- adds `diagram` links (klammerdiagramm-<slug>-example.svg) to the 17 leaves
  in samasacakra/samasacakra-taxonomy.json;
- appends 17 `withheld` entries to teaching-pack/example_pack_manifest.json
  awaiting MG specialist review (per Month-2 plan: do not count unreviewed cards
  as approved);
- updates scope.coverage, scope.includes, scope.exclusions, scope.no_quota, and
  taxonomy_link_audit.method from the actual file contents.

Idempotent: re-running makes no further edits.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TAX = ROOT / "samasacakra" / "samasacakra-taxonomy.json"
MAN = ROOT / "teaching-pack" / "example_pack_manifest.json"

sys.path.insert(0, str(ROOT / "scripts"))
from build_m2_b1_plates import PLATES  # noqa: E402


def wire_taxonomy(tax: dict) -> int:
    links = {leaf_id: f"klammerdiagramm-{slug}-example.svg" for leaf_id, slug, _, _, _ in PLATES}
    added = 0
    for cls in tax["classes"]:
        for fam in cls["families"]:
            for leaf in fam["leaves"]:
                if leaf["id"] in links and not leaf.get("diagram"):
                    leaf["diagram"] = links[leaf["id"]]
                    added += 1
    return added


def wire_manifest(man: dict, tax: dict) -> int:
    leaves = {}
    for cls in tax["classes"]:
        for fam in cls["families"]:
            for leaf in fam["leaves"]:
                leaves[leaf["id"]] = leaf

    existing = {e["id"] for e in man["examples"]}
    added = 0
    for leaf_id, slug, tokens, line_no, label_note in PLATES:
        eid = f"{slug}-m2b1"
        if eid in existing:
            continue
        leaf = leaves[leaf_id]
        hyph = "-".join(tokens)
        vigraha = leaf["vigraha"]
        ru = leaf["ru"]
        man["examples"].append({
            "id": eid,
            "source_text": hyph,
            "source_anchor": (
                f"leitan/leitan-samasa-konspekt-export-15-07-2026.txt L{line_no}; "
                f"samasacakra-taxonomy.json leaf `{leaf_id}` ({label_note})"
            ),
            "constituent_groups": [f"A = {hyph} (two-member {leaf_id} pair, right-branching)"],
            "category": f"{leaf_id} — two-member exact-word plate",
            "analytical_expansion": f"{vigraha} ({hyph} = «{ru}»)",
            "aligned_translation": {
                "lang": "ru",
                "text": ru,
                "source": "samasacakra-taxonomy.json leaf ru field (conspekt gloss)",
            },
            "provenance": {
                "config": f"klammerdiagramm/klammerdiagramm-{slug}.json",
                "renders": {
                    "svg": f"klammerdiagramm/klammerdiagramm-{slug}-example.svg",
                    "html": f"klammerdiagramm/klammerdiagramm-{slug}-example.html",
                    "png": f"klammerdiagramm/klammerdiagramm-{slug}-example.png",
                },
            },
            "review_status": "withheld",
            "withheld_reason": (
                "Month-2 Atlas batch M2-B1 — awaiting MG pack review "
                "(exact-word plate grounded in Leitan conspectus; MG decides approve/withhold per entry)"
            ),
            "reviewer_provenance": "pending MG pack review (Month-2 Atlas M2-B1, 23-12-2026)",
        })
        added += 1

    total_leaves = 0
    linked_leaves = 0
    for cls in tax["classes"]:
        for fam in cls["families"]:
            for leaf in fam["leaves"]:
                total_leaves += 1
                if leaf.get("diagram"):
                    linked_leaves += 1
    unlinked = total_leaves - linked_leaves
    n_examples = len(man["examples"])

    sc = man["scope"]
    sc["coverage"]["rendered_examples"] = n_examples
    sc["coverage"]["taxonomy_leaves"] = total_leaves
    sc["coverage"]["taxonomy_leaves_with_diagram_link"] = linked_leaves
    sc["includes"] = (
        f"All {n_examples} registered klammerdiagramm render configs (config + SVG + HTML, plus PNG where rendered) "
        "as the rendered reading subset, cross-linked to their samasacakra-taxonomy.json leaves where the leaf "
        "example matches the rendered compound."
    )
    sc["exclusions"][0] = (
        f"{unlinked} taxonomy leaves without a rendered diagram — wheel examples only, not yet drawn; "
        "not part of the rendered reading subset."
    )
    sc["no_quota"] = (
        "No example count, lesson count or effectiveness threshold is invented here; coverage is exactly "
        f"what the repository renders ({n_examples}) and what the wheel carries ({total_leaves} leaves)."
    )
    man["taxonomy_link_audit"]["method"] = (
        f"For each of the {linked_leaves} samasacakra-taxonomy.json leaves carrying a `diagram` link: "
        "file must exist (hard check); every linked leaf must carry an exact-word render matching its "
        "conspekt example (PR #95 replaced the 9 original family-illustration pointers; madhyamapadalopin "
        "retains abhijnanasakuntalam as a secondary gallery plate alongside its primary exact-word "
        "sakapriyaparthivah plate)."
    )
    return added


def main() -> int:
    tax = json.loads(TAX.read_text(encoding="utf-8"))
    n_links = wire_taxonomy(tax)
    TAX.write_text(json.dumps(tax, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"taxonomy: {n_links} diagram links added")

    man = json.loads(MAN.read_text(encoding="utf-8"))
    n_added = wire_manifest(man, tax)
    MAN.write_text(json.dumps(man, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    cov = man["scope"]["coverage"]
    print(
        f"manifest: {n_added} entries added; "
        f"rendered_examples={cov['rendered_examples']}, "
        f"with_diagram_link={cov['taxonomy_leaves_with_diagram_link']}/{cov['taxonomy_leaves']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
