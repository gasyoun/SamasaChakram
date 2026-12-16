#!/usr/bin/env python3
"""Unit A4: wire the 9 new leaf plates into taxonomy + example-pack manifest.

- adds `diagram` links (klammerdiagramm-<slug>-example.svg) to the 9 leaves;
- appends 9 example entries (withheld: awaiting MG pack review; the analyses
  are the leaves' own conspekt vigrahas, already shipped via the W1.1 wave);
- updates scope.coverage counters: rendered_examples 20->29,
  taxonomy_leaves_with_diagram_link 17->26.
Idempotent: re-running makes no further changes.
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TAX = ROOT / "samasacakra" / "samasacakra-taxonomy.json"
MAN = ROOT / "teaching-pack" / "example_pack_manifest.json"

LINKS = {
    "dvitiya": "klammerdiagramm-gramagata-example.svg",
    "trtiya": "klammerdiagramm-vakkalaha-example.svg",
    "caturthi": "klammerdiagramm-yupadaru-example.svg",
    "pancami": "klammerdiagramm-caurabhaya-example.svg",
    "saptami": "klammerdiagramm-vanavasa-example.svg",
    "nan-tp": "klammerdiagramm-nanabrahmana-example.svg",
    "aluk": "klammerdiagramm-yudhisthira-example.svg",
    "upamanapurvapada": "klammerdiagramm-meghasyama-example.svg",
    "taddhitarthe": "klammerdiagramm-pancakapala-example.svg",
}

ENTRIES = {
    "dvitiya": ("grāma-gataḥ", "grāmagataḥ", "grāmaṃ gataḥ", "пошедший в деревню", "Leitan § 4.1.2 (wheel leaf ex; trainer card, W1.1 wave)"),
    "trtiya": ("vāk-kalahaḥ", "vākkalahaḥ", "vāgbhiḥ kalahaḥ", "словесный спор", "Leitan § 4.1.3 (wheel leaf ex; trainer card, W1.1 wave)"),
    "caturthi": ("yūpa-dāruḥ", "yūpadāruḥ", "yūpāya dāruḥ", "древесина для жертвенного столба", "Leitan § 4.1.4 (wheel leaf ex; trainer card, W1.1 wave)"),
    "pancami": ("caura-bhayam", "caurabhayam", "caurād bhayam", "страх перед вором", "Leitan § 4.1.5 (wheel leaf ex; trainer card, W1.1 wave)"),
    "saptami": ("vana-vāsaḥ", "vanavāsaḥ", "vane vāsaḥ", "проживание в лесу", "Leitan § 4.1.7 (wheel leaf ex; trainer card, W1.1 wave)"),
    "nan-tp": ("a-brāhmaṇaḥ", "abrāhmaṇaḥ", "na brāhmaṇaḥ", "не-брахман", "Leitan § 4.1.8 (wheel leaf ex; trainer card, W1.1 wave)"),
    "aluk": ("yudhi-ṣṭhiraḥ", "yudhiṣṭhiraḥ", "yudhi sthiraḥ", "стойкий в битве", "aluk-coṭu (wheel leaf ex; W1.1 rescue -asmai/aluk wave)"),
    "upamanapurvapada": ("megha-śyāmaḥ", "meghaśyāmaḥ", "megha iva śyāmaḥ", "тёмный, как туча", "upamāna-pūrvapada karmadhāraya (wheel leaf ex; trainer card, W1.1 wave)"),
    "taddhitarthe": ("pañca-kapālaḥ", "pañcakapālaḥ", "pañcasu kapāleṣu saṃskṛtaḥ", "пятигоршечное [приношение]", "taddhitārthe (wheel leaf ex)"),
}

SLUG = {leaf: Path(svg).name.replace("klammerdiagramm-", "").replace("-example.svg", "") for leaf, svg in LINKS.items()}


def wire_taxonomy(tax: dict) -> int:
    n = 0

    def walk(node):
        nonlocal n
        if isinstance(node, dict):
            if node.get("id") in LINKS and not node.get("diagram"):
                node["diagram"] = LINKS[node["id"]]
                n += 1
            for v in node.values():
                walk(v)
        elif isinstance(node, list):
            for x in node:
                walk(x)

    walk(tax)
    return n


def wire_manifest(man: dict) -> int:
    existing = {e["id"] for e in man["examples"]}
    added = 0
    for leaf, svg in LINKS.items():
        eid = f"{SLUG[leaf]}-a4"
        if eid in existing:
            continue
        hyph, surface, vigraha, ru, anchor = ENTRIES[leaf]
        man["examples"].append({
            "id": eid,
            "source_text": hyph,
            "source_anchor": f"samasacakra-taxonomy.json leaf `{leaf}` — conspekt vigraha; {anchor}",
            "constituent_groups": [f"A = {hyph} (two-member {leaf} pair, right-branching)"],
            "category": f"{leaf} — two-member exact-word plate",
            "analytical_expansion": f"{hyph} = «{ru}» ({vigraha})",
            "aligned_translation": {
                "lang": "ru",
                "text": ru,
                "source": "samasacakra-taxonomy.json leaf ru field (conspekt gloss)",
            },
            "provenance": {
                "config": f"klammerdiagramm/klammerdiagramm-{SLUG[leaf]}.json",
                "renders": {
                    "svg": f"klammerdiagramm/klammerdiagramm-{SLUG[leaf]}-example.svg",
                    "html": f"klammerdiagramm/klammerdiagramm-{SLUG[leaf]}-example.html",
                    "png": f"klammerdiagramm/klammerdiagramm-{SLUG[leaf]}-example.png",
                },
            },
            "review_status": "withheld",
            "withheld_reason": "unit A4 batch — awaiting MG pack review (analysis = the leaf's own conspekt vigraha, already shipped via the W1.1 wave; MG decides approve/withhold per entry, cf. A6 review-sheet)",
            "reviewer_provenance": "pending MG pack review (unit A4, 16-12-2026)",
        })
        added += 1
    cov = man["scope"]["coverage"]
    cov["rendered_examples"] = len(man["examples"])
    with_link = 0

    def walk(node):
        nonlocal with_link
        if isinstance(node, dict):
            if "id" in node and node.get("diagram") and not (node.get("children") or node.get("subtypes") or node.get("leaves")):
                with_link += 1
            for v in node.values():
                walk(v)
        elif isinstance(node, list):
            for x in node:
                walk(x)

    tax = json.loads(TAX.read_text(encoding="utf-8"))
    walk(tax)
    cov["taxonomy_leaves_with_diagram_link"] = with_link
    return added


def main() -> int:
    tax = json.loads(TAX.read_text(encoding="utf-8"))
    n = wire_taxonomy(tax)
    TAX.write_text(json.dumps(tax, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"taxonomy: {n} diagram links added")

    man = json.loads(MAN.read_text(encoding="utf-8"))
    a = wire_manifest(man)
    MAN.write_text(json.dumps(man, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    cov = man["scope"]["coverage"]
    print(f"manifest: {a} entries added; rendered_examples={cov['rendered_examples']}, with_diagram_link={cov['taxonomy_leaves_with_diagram_link']}")
    return 0


if __name__ == "__main__":
    main()
