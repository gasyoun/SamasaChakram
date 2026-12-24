#!/usr/bin/env python3
"""Build deterministic, blind offline Sitting A & Sitting B annotation packs (W5.1).

Reuses real committed records only:
  - teaching-pack/example_pack_manifest.json
  - samasacakra/samasacakra-taxonomy.json
  - klammerdiagramm/*.json
  - docs/route/h8620_route_data.json

Zero human responses are generated or pre-filled. All annotator/participant
columns remain blank until real Sitting A / Sitting B sessions are run.

Usage:
    python scripts/build_sitting_packs.py           # write research/sittings/*
    python scripts/build_sitting_packs.py --check   # verify byte-identical parity
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import random
import sys
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "research" / "sittings"
SEED = 20261224


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _tsv_bytes(headers: list[str], rows: list[dict[str, Any]]) -> bytes:
    buf = io.StringIO(newline="")
    writer = csv.DictWriter(
        buf,
        fieldnames=headers,
        delimiter="\t",
        lineterminator="\n",
        extrasaction="ignore",
    )
    writer.writeheader()
    for row in rows:
        writer.writerow({h: "" if row.get(h) is None else row.get(h) for h in headers})
    return buf.getvalue().encode("utf-8")


def _load_sources() -> dict[str, Any]:
    pack = json.loads((ROOT / "teaching-pack" / "example_pack_manifest.json").read_text(encoding="utf-8"))
    tax = json.loads((ROOT / "samasacakra" / "samasacakra-taxonomy.json").read_text(encoding="utf-8"))
    route = json.loads((ROOT / "docs" / "route" / "h8620_route_data.json").read_text(encoding="utf-8"))
    pack_by_id = {e["id"]: e for e in pack["examples"]}

    kd_by_path: dict[str, dict[str, Any]] = {}
    for p in sorted((ROOT / "klammerdiagramm").glob("*.json")):
        rel = p.relative_to(ROOT).as_posix()
        kd_by_path[rel] = json.loads(p.read_text(encoding="utf-8"))

    # Map diagram svg/config path -> taxonomy (class_id, family_id, leaf_id)
    leaf_rows: list[dict[str, Any]] = []
    config_to_leaf: dict[str, tuple[str, str, str]] = {}
    svg_to_leaf: dict[str, tuple[str, str, str]] = {}
    for cls in tax["classes"]:
        cid = cls["id"]
        for fam in cls["families"]:
            fid = fam["id"]
            for lf in fam["leaves"]:
                lid = lf["id"]
                leaf_rows.append({"class_id": cid, "family_id": fid, "leaf_id": lid, "leaf": lf})
                d_ref = lf.get("diagram")
                if isinstance(d_ref, str):
                    svg_to_leaf[Path(d_ref).name] = (cid, fid, lid)
                elif isinstance(d_ref, list):
                    for x in d_ref:
                        svg_to_leaf[Path(x).name] = (cid, fid, lid)
                for x in lf.get("diagrams") or []:
                    if isinstance(x, str):
                        svg_to_leaf[Path(x).name] = (cid, fid, lid)

    # Link pack entries to taxonomy leaves via renders.svg basename
    leaf_to_pack: dict[str, dict[str, Any]] = {}
    for e in pack["examples"]:
        renders = (e.get("provenance") or {}).get("renders") or {}
        cfg = (e.get("provenance") or {}).get("config")
        svg = renders.get("svg")
        svg_key = Path(svg).name if svg else None
        if svg_key and svg_key in svg_to_leaf:
            cid, fid, lid = svg_to_leaf[svg_key]
            if cfg:
                config_to_leaf[cfg] = (cid, fid, lid)
            # Prefer approved entries if multiple share a leaf
            prev = leaf_to_pack.get(lid)
            if prev is None or (prev.get("review_status") != "approved" and e.get("review_status") == "approved"):
                leaf_to_pack[lid] = e

    return {
        "pack": pack,
        "pack_by_id": pack_by_id,
        "tax": tax,
        "leaf_rows": leaf_rows,
        "leaf_to_pack": leaf_to_pack,
        "config_to_leaf": config_to_leaf,
        "kd_by_path": kd_by_path,
        "route": route,
    }


def _tokens_str(kd: dict[str, Any] | None) -> tuple[str, int]:
    if not kd:
        return ("", 0)
    raw = kd.get("tokens") or []
    parts: list[str] = []
    for tok in raw:
        if isinstance(tok, dict):
            parts.append(str(tok.get("text") or tok.get("label") or tok.get("w") or ""))
        else:
            parts.append(str(tok))
    parts = [p for p in parts if p]
    return (" - ".join(parts), len(parts))


def _has_ghost(kd: dict[str, Any] | None) -> bool:
    if not kd:
        return False
    return "ghost" in json.dumps(kd, ensure_ascii=False).lower()


def _item_ntok(e: dict[str, Any], kd_by_path: dict[str, dict[str, Any]]) -> tuple[str, int, dict[str, Any] | None]:
    cfg = (e.get("provenance") or {}).get("config")
    kd = kd_by_path.get(cfg) if cfg else None
    tstr, ntok = _tokens_str(kd)
    if ntok == 0:
        ntok = len([p for p in str(e.get("source_text", "")).split("-") if p.strip()])
    return (tstr, ntok, kd)


def _select_sc_h8(src: dict[str, Any], rng: random.Random) -> list[dict[str, Any]]:
    """Select N=20 stratified compounds for SC-H8 (Klammerübersetzung gloss alignment)."""
    candidates = [
        e for e in src["pack"]["examples"]
        if (e.get("aligned_translation") or {}).get("lang") == "ru"
        and (e.get("aligned_translation") or {}).get("text")
        and e.get("review_status") == "approved"
    ]
    # Bucket by token length so 2-, 3-, and 4+-member compounds are all represented
    b2, b3, b4 = [], [], []
    for e in sorted(candidates, key=lambda x: x["id"]):
        _, ntok, _ = _item_ntok(e, src["kd_by_path"])
        if ntok >= 4:
            b4.append(e)
        elif ntok == 3:
            b3.append(e)
        else:
            b2.append(e)
    rng.shuffle(b2)
    rng.shuffle(b3)
    rng.shuffle(b4)

    picked: list[dict[str, Any]] = []
    # Aim for balanced 4+ / 3 / 2-member representation totaling exactly 20
    for pool, quota in ((b4, 7), (b3, 4), (b2, 9)):
        for e in pool[:quota]:
            if len(picked) < 20 and e not in picked:
                picked.append(e)
    # Fill remaining deterministically if any bucket was smaller
    if len(picked) < 20:
        rest = [e for e in sorted(candidates, key=lambda x: x["id"]) if e not in picked]
        rng.shuffle(rest)
        picked.extend(rest[: 20 - len(picked)])
    picked = sorted(picked[:20], key=lambda x: x["id"])

    rows: list[dict[str, Any]] = []
    for i, e in enumerate(picked, start=1):
        _, ntok, _ = _item_ntok(e, src["kd_by_path"])
        ru_text = (e.get("aligned_translation") or {}).get("text", "")
        rows.append({
            "item_id": f"H8-{i:02d}",
            "pack_id": e["id"],
            "compound": e["source_text"],
            "ntok": ntok,
            "category": e.get("category", ""),
            "analytical_expansion": e.get("analytical_expansion", ""),
            "aligned_translation_ru": ru_text,
            "source_anchor": e.get("source_anchor", ""),
            "review_status": e.get("review_status", ""),
            "rater_id": "",
            "alignment_preserved": "",
            "case_role_fidelity": "",
            "notes": "",
        })
    return rows


def _select_sc_h10(src: dict[str, Any], rng: random.Random) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Select N=15 stratified compounds for SC-H10 (blind sheet + separate ref key)."""
    pack_by_id = src["pack_by_id"]
    kd_by_path = src["kd_by_path"]

    # Map pack examples with valid klammerdiagramm JSON
    linked: list[tuple[dict[str, Any], str, dict[str, Any], int, bool]] = []
    for e in sorted(pack_by_id.values(), key=lambda x: x["id"]):
        if e.get("id") == "uddama-plate-historical":
            continue  # superseded reading kept out of active blind sample
        cfg = (e.get("provenance") or {}).get("config")
        kd = kd_by_path.get(cfg) if cfg else None
        if not kd:
            continue
        _, ntok = _tokens_str(kd)
        linked.append((e, cfg, kd, ntok, _has_ghost(kd)))

    # Pin the ghost-member canary and D5 II_START canary, then stratify ntok>=3 / ntok==2
    pinned_ids = ["uddama-leitan"]
    picked_tuples: list[tuple[dict[str, Any], str, dict[str, Any], int, bool]] = []
    used_ids: set[str] = set()
    for t in linked:
        if t[0]["id"] in pinned_ids or t[4]:
            picked_tuples.append(t)
            used_ids.add(t[0]["id"])

    multi = [t for t in linked if t[0]["id"] not in used_ids and t[3] >= 3]
    binary_ii = [t for t in linked if t[0]["id"] not in used_ids and t[3] < 3 and t[2].get("II_START") is not None]
    binary_no_ii = [t for t in linked if t[0]["id"] not in used_ids and t[3] < 3 and t[2].get("II_START") is None]
    rng.shuffle(multi)
    rng.shuffle(binary_ii)
    rng.shuffle(binary_no_ii)

    for pool, quota in ((multi, 9), (binary_ii, 2), (binary_no_ii, 3)):
        for t in pool[:quota]:
            if len(picked_tuples) < 15 and t[0]["id"] not in used_ids:
                picked_tuples.append(t)
                used_ids.add(t[0]["id"])
    if len(picked_tuples) < 15:
        rest = [t for t in linked if t[0]["id"] not in used_ids]
        rng.shuffle(rest)
        picked_tuples.extend(rest[: 15 - len(picked_tuples)])

    picked_tuples = sorted(picked_tuples[:15], key=lambda t: t[0]["id"])
    blind_rows: list[dict[str, Any]] = []
    key_rows: list[dict[str, Any]] = []
    for i, (e, cfg, kd, ntok, has_ghost) in enumerate(picked_tuples, start=1):
        tstr, _ = _tokens_str(kd)
        item_id = f"H10-{i:02d}"
        blind_rows.append({
            "item_id": item_id,
            "compound": e["source_text"],
            "tokens_joined": tstr,
            "ntok": ntok,
            "rater_id": "",
            "binary_brackets": "",
            "ghost_member": "",
            "ii_start_pos": "",
            "notes": "",
        })
        key_rows.append({
            "item_id": item_id,
            "pack_id": e["id"],
            "config_path": cfg,
            "ref_has_ghost": "yes" if has_ghost else "no",
            "ref_ii_start": "" if kd.get("II_START") is None else str(kd.get("II_START")),
            "review_status": e.get("review_status", ""),
        })
    return blind_rows, key_rows


def _select_hh_50(src: dict[str, Any], rng: random.Random) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Select N=50 stratified compounds across all 4 classes (blind + curator ref key)."""
    by_class: dict[str, list[dict[str, Any]]] = {}
    for row in src["leaf_rows"]:
        lid = row["leaf_id"]
        e = src["leaf_to_pack"].get(lid)
        if not e:
            continue
        by_class.setdefault(row["class_id"], []).append({
            "class_id": row["class_id"],
            "family_id": row["family_id"],
            "leaf_id": lid,
            "pack": e,
        })

    # Proportional quotas totaling 50 across 58 leaves, keeping all 2 dvandva leaves
    quotas = {"dvandva": 2, "avyayibhava": 10, "bahuvrihi": 17, "tatpurusa": 21}
    picked: list[dict[str, Any]] = []
    for cid in sorted(by_class):
        pool = sorted(by_class[cid], key=lambda x: x["leaf_id"])
        rng.shuffle(pool)
        q = min(quotas.get(cid, 0), len(pool))
        picked.extend(pool[:q])

    if len(picked) < 50:
        used_lids = {x["leaf_id"] for x in picked}
        rest = [x for rows in by_class.values() for x in rows if x["leaf_id"] not in used_lids]
        rest.sort(key=lambda x: x["leaf_id"])
        rng.shuffle(rest)
        picked.extend(rest[: 50 - len(picked)])

    picked = sorted(picked[:50], key=lambda x: x["pack"]["source_text"])
    blind_rows: list[dict[str, Any]] = []
    key_rows: list[dict[str, Any]] = []
    for i, item in enumerate(picked, start=1):
        e = item["pack"]
        item_id = f"HH-{i:02d}"
        blind_rows.append({
            "item_id": item_id,
            "compound": e["source_text"],
            "source_anchor": e.get("source_anchor", ""),
            "rater_id": "",
            "class_id": "",
            "leaf_id": "",
            "confidence": "",
            "notes": "",
        })
        key_rows.append({
            "item_id": item_id,
            "pack_id": e["id"],
            "ref_class_id": item["class_id"],
            "ref_family_id": item["family_id"],
            "ref_leaf_id": item["leaf_id"],
            "review_status": e.get("review_status", ""),
            "channel": "single_curator_reference",
        })
    return blind_rows, key_rows


def _select_sc_h4_items(src: dict[str, Any], rng: random.Random) -> list[dict[str, Any]]:
    """Select N=12 multi-member (m>=3, prioritizing m>=4) items for SC-H4 crossover."""
    pool: list[tuple[dict[str, Any], int]] = []
    for e in sorted(src["pack"]["examples"], key=lambda x: x["id"]):
        if e.get("id") == "uddama-plate-historical":
            continue
        _, ntok, _ = _item_ntok(e, src["kd_by_path"])
        if ntok >= 3:
            pool.append((e, ntok))
    ge4 = [t for t in pool if t[1] >= 4]
    eq3 = [t for t in pool if t[1] == 3]
    rng.shuffle(ge4)
    rng.shuffle(eq3)
    picked = (ge4[:8] + eq3[:4])[:12]
    if len(picked) < 12:
        used = {e["id"] for e, _ in picked}
        rest = [t for t in pool if t[0]["id"] not in used]
        rng.shuffle(rest)
        picked.extend(rest[: 12 - len(picked)])
    picked = sorted(picked, key=lambda t: (-t[1], t[0]["id"]))

    rows: list[dict[str, Any]] = []
    for i, (e, ntok) in enumerate(picked, start=1):
        rows.append({
            "item_id": f"H4-{i:02d}",
            "pack_id": e["id"],
            "compound": e["source_text"],
            "ntok": ntok,
            "is_m_ge_4": "yes" if ntok >= 4 else "no",
            "crossover_block": "A" if i % 2 == 1 else "B",
            "source_anchor": e.get("source_anchor", ""),
        })
    return rows


def _select_sc_h9_items(src: dict[str, Any], h4_ids: set[str], rng: random.Random) -> list[dict[str, Any]]:
    """Build SC-H9 reading-route vs control pilot item catalog (3 route anchors + 9 targets)."""
    rows: list[dict[str, Any]] = []
    idx = 1
    for re_item in src["route"]["examples"]:
        rows.append({
            "item_id": f"H9-{idx:02d}",
            "source_kind": "route_pilot",
            "ref_id": re_item["id"],
            "compound": re_item.get("form") or re_item.get("title") or re_item["id"],
            "ntok": "",
            "route_seq": idx,
            "control_seq": "",
        })
        idx += 1

    extra = [
        e for e in sorted(src["pack"]["examples"], key=lambda x: x["id"])
        if e["id"] not in h4_ids and e["id"] != "uddama-plate-historical"
    ]
    m3, m2 = [], []
    for e in extra:
        _, ntok, _ = _item_ntok(e, src["kd_by_path"])
        if ntok >= 3:
            m3.append((e, ntok))
        elif ntok >= 2:
            m2.append((e, ntok))
    rng.shuffle(m3)
    rng.shuffle(m2)
    targets = (m3 + m2)[:9]
    for e, ntok in sorted(targets, key=lambda t: (-t[1], t[0]["id"])):
        rows.append({
            "item_id": f"H9-{idx:02d}",
            "source_kind": "unseen_target",
            "ref_id": e["id"],
            "compound": e["source_text"],
            "ntok": ntok,
            "route_seq": idx,
            "control_seq": "",
        })
        idx += 1

    # Deterministic alphabetical control ordering
    alpha_order = sorted(range(len(rows)), key=lambda i: rows[i]["compound"].casefold())
    for pos, r_i in enumerate(alpha_order, start=1):
        rows[r_i]["control_seq"] = pos
    return rows


def generate_artifacts() -> tuple[dict[str, bytes], dict[str, Any]]:
    src = _load_sources()
    rng = random.Random(SEED)

    h8_rows = _select_sc_h8(src, rng)
    h10_blind, h10_key = _select_sc_h10(src, rng)
    hh_blind, hh_key = _select_hh_50(src, rng)
    h4_items = _select_sc_h4_items(src, rng)
    h9_items = _select_sc_h9_items(src, {r["pack_id"] for r in h4_items}, rng)

    files: dict[str, bytes] = {
        "sitting_a_sc_h8_pack.tsv": _tsv_bytes(
            [
                "item_id", "pack_id", "compound", "ntok", "category",
                "analytical_expansion", "aligned_translation_ru", "source_anchor",
                "review_status", "rater_id", "alignment_preserved", "case_role_fidelity", "notes",
            ],
            h8_rows,
        ),
        "sitting_a_sc_h10_pack.tsv": _tsv_bytes(
            [
                "item_id", "compound", "tokens_joined", "ntok",
                "rater_id", "binary_brackets", "ghost_member", "ii_start_pos", "notes",
            ],
            h10_blind,
        ),
        "sitting_a_sc_h10_ref_anchors.tsv": _tsv_bytes(
            ["item_id", "pack_id", "config_path", "ref_has_ghost", "ref_ii_start", "review_status"],
            h10_key,
        ),
        "sitting_a_hh_50_pack.tsv": _tsv_bytes(
            [
                "item_id", "compound", "source_anchor",
                "rater_id", "class_id", "leaf_id", "confidence", "notes",
            ],
            hh_blind,
        ),
        "sitting_a_hh_50_ref_anchors.tsv": _tsv_bytes(
            ["item_id", "pack_id", "ref_class_id", "ref_family_id", "ref_leaf_id", "review_status", "channel"],
            hh_key,
        ),
        "sitting_b_sc_h4_items.tsv": _tsv_bytes(
            ["item_id", "pack_id", "compound", "ntok", "is_m_ge_4", "crossover_block", "source_anchor"],
            h4_items,
        ),
        "sitting_b_sc_h4_responses.template.tsv": _tsv_bytes(
            [
                "participant_id", "arm", "item_id", "case_role_acc",
                "time_sec", "open_translation_ru", "translation_rater_id",
                "translation_alignment_ok", "notes",
            ],
            [],
        ),
        "sitting_b_sc_h9_items.tsv": _tsv_bytes(
            ["item_id", "source_kind", "ref_id", "compound", "ntok", "route_seq", "control_seq"],
            h9_items,
        ),
        "sitting_b_sc_h9_responses.template.tsv": _tsv_bytes(
            ["participant_id", "arm", "item_id", "completed", "error_count", "time_sec", "notes"],
            [],
        ),
    }

    manifest: dict[str, Any] = {
        "schema_version": "1.0.0",
        "work_unit": "W5.1",
        "seed": SEED,
        "status": "PENDING_HUMAN_DATA",
        "human_responses_present": False,
        "sources": {
            "example_pack_manifest": "teaching-pack/example_pack_manifest.json",
            "taxonomy": "samasacakra/samasacakra-taxonomy.json",
            "klammerdiagramm_dir": "klammerdiagramm/",
            "route_pilot": "docs/route/h8620_route_data.json",
        },
        "counts": {
            "sitting_a_sc_h8": len(h8_rows),
            "sitting_a_sc_h10": len(h10_blind),
            "sitting_a_hh_50": len(hh_blind),
            "sitting_b_sc_h4_items": len(h4_items),
            "sitting_b_sc_h4_template_rows": 0,
            "sitting_b_sc_h9_items": len(h9_items),
            "sitting_b_sc_h9_template_rows": 0,
        },
        "strata": {
            "sc_h8_ntok": dict(sorted(Counter(
                "4+" if r["ntok"] >= 4 else str(r["ntok"]) for r in h8_rows
            ).items())),
            "sc_h10_ref_has_ghost": dict(sorted(Counter(r["ref_has_ghost"] for r in h10_key).items())),
            "sc_h10_ref_ii_start_present": sum(1 for r in h10_key if r["ref_ii_start"] != ""),
            "hh_50_ref_classes": dict(sorted(Counter(r["ref_class_id"] for r in hh_key).items())),
            "sc_h4_m_ge_4": sum(1 for r in h4_items if r["is_m_ge_4"] == "yes"),
        },
        "files": {name: _sha256_bytes(data) for name, data in sorted(files.items())},
    }
    files["MANIFEST.json"] = (json.dumps(manifest, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    return files, manifest


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build or verify W5.1 Sitting A/B offline packs.")
    parser.add_argument("--check", action="store_true", help="Verify committed research/sittings/ parity without writing.")
    args = parser.parse_args(argv)

    files, manifest = generate_artifacts()
    if args.check:
        mismatches: list[str] = []
        for name, expected in sorted(files.items()):
            path = OUT_DIR / name
            if not path.is_file():
                mismatches.append(f"missing: {path.relative_to(ROOT).as_posix()}")
            elif path.read_bytes() != expected:
                mismatches.append(f"differs: {path.relative_to(ROOT).as_posix()}")
        if mismatches:
            print("SITTING PACKS CHECK: FAIL", file=sys.stderr)
            for m in mismatches:
                print(f"  - {m}", file=sys.stderr)
            return 1
        c = manifest["counts"]
        print(
            f"SITTING PACKS CHECK: PASS "
            f"(H8={c['sitting_a_sc_h8']}, H10={c['sitting_a_sc_h10']}, HH={c['sitting_a_hh_50']}, "
            f"H4_items={c['sitting_b_sc_h4_items']}, H9_items={c['sitting_b_sc_h9_items']}, "
            f"human_responses_present=false)"
        )
        return 0

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for name, data in sorted(files.items()):
        (OUT_DIR / name).write_bytes(data)
    c = manifest["counts"]
    print(
        f"wrote {len(files)} files to {OUT_DIR.relative_to(ROOT).as_posix()}/ "
        f"(H8={c['sitting_a_sc_h8']}, H10={c['sitting_a_sc_h10']}, HH={c['sitting_a_hh_50']}, "
        f"H4_items={c['sitting_b_sc_h4_items']}, H9_items={c['sitting_b_sc_h9_items']})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
