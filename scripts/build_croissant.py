#!/usr/bin/env python3
"""Generate and verify MLCommons Croissant 1.0 JSON-LD for SamasaChakram.

Records real committed datasets with exact SHA-256 digests and byte sizes
(no fabricated digests, no missing LFS blobs, no mutable generated HTML pages).

Usage:
  python scripts/build_croissant.py --write
  python scripts/build_croissant.py --check
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_OUT = REPO_ROOT / "samasacakra" / "croissant.json"
RAW_BASE = "https://raw.githubusercontent.com/gasyoun/SamasaChakram/main/"
CANARY = "SAMASACHAKRAM_CANARY_2026_12_25:7f4c9a2e-3b1d-4e8a-9c5f-a1b2c3d4e5f6"

DISTRIBUTIONS: list[dict[str, str]] = [
    {
        "id": "samasacakra-taxonomy",
        "name": "samasacakra-taxonomy.json",
        "path": "samasacakra/samasacakra-taxonomy.json",
        "encodingFormat": "application/json",
        "description": "4-class / 9-family / 58-leaf Sanskrit compound (samāsa) taxonomy anchored to E. Z. Leitan.",
    },
    {
        "id": "pilot-data",
        "name": "pilot_data.json",
        "path": "samasacakra/pilot_data.json",
        "encodingFormat": "application/json",
        "description": "5-lesson reading pilot, 2 legacy aliases, and 10 ADR 0002/0003 frequency entries.",
    },
    {
        "id": "assessment-data",
        "name": "assessment_data.json",
        "path": "samasacakra/assessment_data.json",
        "encodingFormat": "application/json",
        "description": "4-item assessed learner pilot with 2-skill rubric and 3 readiness gates.",
    },
    {
        "id": "corpus-population",
        "name": "corpus_population.json",
        "path": "samasacakra/corpus_population.json",
        "encodingFormat": "application/json",
        "description": "Offline summary of proper-name compound population (Kompozity names.csv, CC BY-SA 4.0).",
    },
    {
        "id": "sc-h2-frozen-gold",
        "name": "sc_h2_frozen_gold.tsv",
        "path": "samasacakra/top1000/data/sc_h2_frozen_gold.tsv",
        "encodingFormat": "text/tab-separated-values",
        "description": "Frozen N=100 stratified cross-genre binary compound gold (53 TP/KD, 47 BV; seed 20261215).",
    },
    {
        "id": "sc-h7-dcs-sandhi-bench",
        "name": "sc_h7_dcs_sandhi_bench.tsv",
        "path": "samasacakra/top1000/data/sc_h7_dcs_sandhi_bench.tsv",
        "encodingFormat": "text/tab-separated-values",
        "description": "Frozen N=200 pure sandhied DCS compound segmentation benchmark (MBh + Rām; seed 20261216).",
    },
    {
        "id": "sc-h7-dharmamitra-bare",
        "name": "sc_h7_dharmamitra_snapshot.json",
        "path": "samasacakra/top1000/data/sc_h7_dharmamitra_snapshot.json",
        "encodingFormat": "application/json",
        "description": "Frozen 2026-12-16 bare-token DharmaMitra unsandhied API snapshot (N=200).",
    },
    {
        "id": "sc-h7-dharmamitra-context",
        "name": "sc_h7_dharmamitra_context_snapshot.json",
        "path": "samasacakra/top1000/data/sc_h7_dharmamitra_context_snapshot.json",
        "encodingFormat": "application/json",
        "description": "Frozen 2026-12-23 full-sentence DCS context DharmaMitra snapshot (chronbmm/sanskrit5-multitask, N=200).",
    },
    {
        "id": "scharf-gold",
        "name": "scharf_gold.tsv",
        "path": "samasacakra/top1000/data/scharf_gold.tsv",
        "encodingFormat": "text/tab-separated-values",
        "description": "Cleared N=32 excerpt from Scharf (2003) Rāmopākhyāna glossary (pp. 38-59); rights receipt granted.",
    },
    {
        "id": "top1000-typed",
        "name": "top1000_typed.tsv",
        "path": "samasacakra/top1000/data/top1000_typed.tsv",
        "encodingFormat": "text/tab-separated-values",
        "description": "Legacy N=1000 DCS compound classifier outputs (mode=live; NOT human gold annotations).",
    },
    {
        "id": "base-productivity",
        "name": "base_productivity.tsv",
        "path": "samasacakra/top1000/data/base_productivity.tsv",
        "encodingFormat": "text/tab-separated-values",
        "description": "48,791 distinct-compound productivity rows across 99 bases (DCS CC BY 4.0 + MWderivations PD).",
    },
    {
        "id": "probe-jev-1-13-0",
        "name": "jev-subtype-choice-results.json",
        "path": "samasacakra/jev-subtype-choice-results.json",
        "encodingFormat": "application/json",
        "description": "H5278 58-way subtype choice probe outputs for jev-1.13.0 (N=18, human×model channel).",
    },
    {
        "id": "probe-deepseek-flash",
        "name": "sc_h6_deepseek_flash_results.json",
        "path": "samasacakra/sc_h6_deepseek_flash_results.json",
        "encodingFormat": "application/json",
        "description": "SC-H6 58-way subtype probe outputs for deepseek-flash (N=18, temp=0, prior OFF).",
    },
    {
        "id": "probe-qwen4-35b",
        "name": "sc_h6_qwen4_35b_results.json",
        "path": "samasacakra/sc_h6_qwen4_35b_results.json",
        "encodingFormat": "application/json",
        "description": "SC-H6 58-way subtype probe outputs for qwen/qwen4-35b-a3b (N=18, temp=0, prior OFF).",
    },
    {
        "id": "probe-nemotron-3-5",
        "name": "sc_h6_nemotron_3_5_results.json",
        "path": "samasacakra/sc_h6_nemotron_3_5_results.json",
        "encodingFormat": "application/json",
        "description": "SC-H6 58-way subtype probe outputs for nvidia/nemotron-3.5-lightning-30b-a3b (N=18, temp=0, prior OFF).",
    },
]


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def build_croissant(repo_root: Path = REPO_ROOT) -> dict[str, Any]:
    distribution: list[dict[str, Any]] = []
    for entry in DISTRIBUTIONS:
        fpath = repo_root / entry["path"]
        if not fpath.exists():
            raise FileNotFoundError(f"Missing distribution blob: {entry['path']}")
        distribution.append({
            "@type": "cr:FileObject",
            "@id": entry["id"],
            "name": entry["name"],
            "description": entry["description"],
            "contentUrl": RAW_BASE + entry["path"],
            "encodingFormat": entry["encodingFormat"],
            "sha256": _sha256(fpath),
            "contentSize": str(fpath.stat().st_size),
        })

    return {
        "@context": {
            "@language": "en",
            "@vocab": "https://schema.org/",
            "citeAs": "cr:citeAs",
            "column": "cr:column",
            "conformsTo": "dct:conformsTo",
            "cr": "http://mlcommons.org/croissant/",
            "rai": "http://mlcommons.org/croissant/RAI/",
            "data": {"@id": "cr:data", "@type": "@json"},
            "dataType": {"@id": "cr:dataType", "@type": "@vocab"},
            "dct": "http://purl.org/dc/terms/",
            "equivalentProperty": "cr:equivalentProperty",
            "examples": {"@id": "cr:examples", "@type": "@json"},
            "extract": "cr:extract",
            "field": "cr:field",
            "fileObject": "cr:fileObject",
            "fileProperty": "cr:fileProperty",
            "fileSet": "cr:fileSet",
            "format": "cr:format",
            "includes": "cr:includes",
            "isLiveDataset": "cr:isLiveDataset",
            "jsonPath": "cr:jsonPath",
            "key": "cr:key",
            "md5": "cr:md5",
            "parentField": "cr:parentField",
            "path": "cr:path",
            "recordSet": "cr:recordSet",
            "references": "cr:references",
            "regex": "cr:regex",
            "repeated": "cr:repeated",
            "replace": "cr:replace",
            "samplingRate": "cr:samplingRate",
            "sc": "https://schema.org/",
            "separator": "cr:separator",
            "source": "cr:source",
            "subField": "cr:subField",
            "transform": "cr:transform",
        },
        "@type": "sc:Dataset",
        "conformsTo": "http://mlcommons.org/croissant/1.0",
        "name": "SamasaChakram",
        "description": (
            "Pedagogical framework, 58-leaf Sanskrit compound (samāsa) taxonomy, "
            "frozen cross-genre evaluation slices, and diagnostic probe snapshots "
            "for compound segmentation and typing. Canary: " + CANARY
        ),
        "url": "https://github.com/gasyoun/SamasaChakram",
        "version": "2.1.0",
        "license": "https://www.apache.org/licenses/LICENSE-2.0",
        "datePublished": "2026-12-25",
        "citeAs": (
            "@misc{gasuns-2026-samasachakram, "
            "author = {Gasūns, Mārcis}, "
            "title = {SamasaChakram: A Fail-Closed Pedagogical Framework and Empirical Diagnostic Suite for Sanskrit Compound Analysis}, "
            "year = {2026}, "
            "howpublished = {\\url{https://github.com/gasyoun/SamasaChakram}}}"
        ),
        "creator": {
            "@type": "sc:Person",
            "name": "Mārcis Gasūns",
            "url": "https://github.com/gasyoun",
        },
        "keywords": [
            "Sanskrit",
            "samasa",
            "compound analysis",
            "pedagogy",
            "computational linguistics",
            "digital humanities",
        ],
        "distribution": distribution,
        "recordSet": [
            {
                "@type": "cr:RecordSet",
                "@id": "sc_h7_dcs_sandhi_bench_records",
                "name": "sc_h7_dcs_sandhi_bench",
                "description": "Frozen N=200 pure sandhied DCS compound segmentation benchmark.",
                "field": [
                    {
                        "@type": "cr:Field",
                        "@id": "sc_h7/id",
                        "name": "id",
                        "dataType": "sc:Text",
                        "source": {"fileObject": {"@id": "sc-h7-dcs-sandhi-bench"}, "extract": {"column": "id"}},
                    },
                    {
                        "@type": "cr:Field",
                        "@id": "sc_h7/file",
                        "name": "file",
                        "dataType": "sc:Text",
                        "source": {"fileObject": {"@id": "sc-h7-dcs-sandhi-bench"}, "extract": {"column": "file"}},
                    },
                    {
                        "@type": "cr:Field",
                        "@id": "sc_h7/m_count",
                        "name": "m_count",
                        "dataType": "sc:Integer",
                        "source": {"fileObject": {"@id": "sc-h7-dcs-sandhi-bench"}, "extract": {"column": "m_count"}},
                    },
                    {
                        "@type": "cr:Field",
                        "@id": "sc_h7/surface",
                        "name": "surface",
                        "dataType": "sc:Text",
                        "source": {"fileObject": {"@id": "sc-h7-dcs-sandhi-bench"}, "extract": {"column": "surface"}},
                    },
                    {
                        "@type": "cr:Field",
                        "@id": "sc_h7/gold_members",
                        "name": "gold_members",
                        "dataType": "sc:Text",
                        "source": {"fileObject": {"@id": "sc-h7-dcs-sandhi-bench"}, "extract": {"column": "gold_members"}},
                    },
                ],
            },
            {
                "@type": "cr:RecordSet",
                "@id": "sc_h2_frozen_gold_records",
                "name": "sc_h2_frozen_gold",
                "description": "Frozen N=100 stratified cross-genre binary compound gold (TP/KD vs BV).",
                "field": [
                    {
                        "@type": "cr:Field",
                        "@id": "sc_h2/id",
                        "name": "id",
                        "dataType": "sc:Text",
                        "source": {"fileObject": {"@id": "sc-h2-frozen-gold"}, "extract": {"column": "id"}},
                    },
                    {
                        "@type": "cr:Field",
                        "@id": "sc_h2/source",
                        "name": "source",
                        "dataType": "sc:Text",
                        "source": {"fileObject": {"@id": "sc-h2-frozen-gold"}, "extract": {"column": "source"}},
                    },
                    {
                        "@type": "cr:Field",
                        "@id": "sc_h2/compound",
                        "name": "compound",
                        "dataType": "sc:Text",
                        "source": {"fileObject": {"@id": "sc-h2-frozen-gold"}, "extract": {"column": "compound"}},
                    },
                    {
                        "@type": "cr:Field",
                        "@id": "sc_h2/gold_class",
                        "name": "gold_class",
                        "dataType": "sc:Text",
                        "source": {"fileObject": {"@id": "sc-h2-frozen-gold"}, "extract": {"column": "gold_class"}},
                    },
                ],
            },
        ],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build or verify samasacakra/croissant.json.")
    parser.add_argument("--write", action="store_true", help="Write croissant.json.")
    parser.add_argument("--check", action="store_true", help="Fail if committed croissant.json drifts.")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args(argv)

    rendered = json.dumps(build_croissant(), ensure_ascii=False, indent=2) + "\n"
    if args.check:
        if not args.out.exists():
            print(f"MISSING: {args.out}", file=sys.stderr)
            return 1
        current = args.out.read_text(encoding="utf-8")
        if current != rendered:
            print(f"STALE: {args.out} differs from fresh build; run scripts/build_croissant.py --write", file=sys.stderr)
            return 1
        print(f"OK: {args.out.relative_to(REPO_ROOT)} is up to date ({len(DISTRIBUTIONS)} blobs verified)")
        return 0
    if args.write:
        args.out.write_text(rendered, encoding="utf-8", newline="\n")
        print(f"Wrote {args.out.relative_to(REPO_ROOT)} ({len(DISTRIBUTIONS)} blobs)")
        return 0
    sys.stdout.reconfigure(encoding="utf-8")
    print(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
