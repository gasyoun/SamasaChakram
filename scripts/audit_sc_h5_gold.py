"""Read-only audit of the pinned SC-H5 source ledgers (not corpus frequency)."""
import argparse
from collections import Counter
import csv
import hashlib
import io
import json
from pathlib import Path
import re

BLOBS = {
    "gita": "2e422def28de7d8db47f454cd2931aea89dda3b7",
    "p4_sample": "063c238202ea1f204ea630e196f25642f0e0afa6",
    "p4_annotations": "a055d5152cfa5fd50506a8289be3b1295f02283a",
    "p4_verdicts": "82694ac4bb22f63f5c7d01ed7d82272b85d7bee8",
    "bv": "792e321cda2eb16a671200cdc1e124fe6307cc62",
    "scharf": "adc2e9b62ff219a97428a6f408632cad8278367d",
    "taxonomy": "0201c6775e73e932b96ae961a408fc3b6e8743db",
}
P4_LEAF = {
    "tat-dvitiya": "dvitiya", "tat-trtiya": "trtiya", "tat-caturthi": "caturthi",
    "tat-pancami": "pancami", "tat-sasthi": "sasthi", "tat-saptami": "saptami",
    "upapada": "upapada",
}
SCHARF_LEAF = {
    "itaretara-dvandva": "itaretara", "samāhāra-dvandva": "samahara-dv",
    "samāhāra-dvigu": "samahare-dvigu", "gati-tatpuruṣa": "gati",
    "nañ-tatpuruṣa": "nan-tp", "prādi-tatpuruṣa": "pradi-tp",
    "tṛtīyā-tatpuruṣa": "trtiya", "upapada-tatpuruṣa": "upapada",
    "ṣaṣṭhī-tatpuruṣa": "sasthi",
}


def verified(path, pin):
    data = path.read_bytes()
    blob = hashlib.sha1(f"blob {len(data)}\0".encode("ascii") + data).hexdigest()
    if blob != pin:
        raise ValueError(f"{path.name}: expected Git blob {pin}; got {blob}")
    return data.decode("utf-8")


def rows(text):
    return list(csv.DictReader(io.StringIO(text, newline=""), delimiter="\t"))


def unique(records, key):
    keys = {tuple(row[field] for field in key) for row in records}
    if len(keys) != len(records):
        raise ValueError(f"duplicate source key: {key}")
    return keys


def summarize(inputs):
    gita, sample, annotations, verdicts, bv, scharf = (
        rows(inputs[k]) for k in ("gita", "p4_sample", "p4_annotations", "p4_verdicts", "bv", "scharf")
    )
    unique(gita, ("verse", "widx"))
    unique(scharf, ("id",))
    sample_ids = unique(sample, ("cpd_token_id",))
    if unique(verdicts, ("cpd_token_id",)) != sample_ids:
        raise ValueError("P4 verdict/sample identity mismatch")
    paired = unique(annotations, ("cpd_token_id", "pass"))
    if paired != {(cid, side) for (cid,) in sample_ids for side in ("A", "B")}:
        raise ValueError("P4 annotations are not exactly paired")
    annotations_by_key = {(r["cpd_token_id"], r["pass"]): r for r in annotations}
    p4, p4_leaves = Counter(), Counter()
    agree_bv = set()
    for row in verdicts:
        cid = row["cpd_token_id"]
        for side in ("A", "B"):
            for field in ("coarse", "fine"):
                if row[f"{field}_{side}"] != annotations_by_key[cid, side][field]:
                    raise ValueError("P4 verdict/annotation label mismatch")
        a, b = row["coarse_A"], row["coarse_B"]
        if a != b:
            p4["coarse_conflict"] += 1
        elif a == "unclear":
            p4["unclear"] += 1
        elif a in {"bahuvrihi", "dvandva"}:
            p4["coarse_only"] += 1
            if a == "bahuvrihi":
                agree_bv.add((cid,))
        elif row["fine_A"] != row["fine_B"]:
            p4["fine_conflict_coarse_known"] += 1
        elif row["fine_A"] in P4_LEAF:
            p4["exact_leaf"] += 1
            p4_leaves[P4_LEAF[row["fine_A"]]] += 1
        elif row["fine_A"] in {"dvigu", "karmadharaya"}:
            p4["family_only"] += 1
        else:
            p4["unmapped"] += 1
    bv_ids = unique(bv, ("cpd_token_id",))
    s_count, s_leaves = Counter(), Counter()
    for row in scharf:
        tag = row["type_fine"]
        if row["ambiguous"].casefold() == "true" or re.search(r"alt\.|Kaiyata ṣaṣṭhī", row["provenance"]):
            s_count["alternative_withheld"] += 1
        elif tag in SCHARF_LEAF:
            s_count["exact_leaf"] += 1
            s_leaves[SCHARF_LEAF[tag]] += 1
        elif tag in {"bahuvrīhi", "karmadhāraya", "upamāna-karmadhāraya", "dvigu"}:
            s_count["non_leaf"] += 1
        else:
            s_count["unmapped"] += 1
    leaf_ids = {
        leaf["id"] for c in json.loads(inputs["taxonomy"])["classes"]
        for family in c["families"] for leaf in family["leaves"]
    }
    if not (set(P4_LEAF.values()) | set(SCHARF_LEAF.values())) <= leaf_ids:
        raise ValueError("controlled crosswalk has a nonexistent taxonomy leaf")
    tags = Counter(r["compound"] for r in gita)
    return {
        "gita": {"token_rows": len(gita), "compound_tags": tags,
                 "tagged": len(gita) - tags[""], "slash_alternatives": sum(n for t, n in tags.items() if "/" in t)},
        "p4": {"ids": len(sample_ids), "pass_rows": len(annotations), "resolution": p4, "leaf_counts": p4_leaves},
        "bv": {"exemplars": len(bv_ids), "overlap_with_p4_agreed_bv": len(bv_ids & agree_bv)},
        "scharf": {"examples": len(scharf), "resolution": s_count, "leaf_counts": s_leaves},
        "taxonomy_leaf_count": len(leaf_ids),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in BLOBS:
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    try:
        inputs = {k: verified(getattr(args, k), v) for k, v in BLOBS.items()}
        print(json.dumps(summarize(inputs), ensure_ascii=False, indent=2, sort_keys=True))
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(1, f"audit refused: {exc}\n")


if __name__ == "__main__":
    main()
