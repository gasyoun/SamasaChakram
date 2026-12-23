#!/usr/bin/env python3
"""Build compact offline Monier-Williams POS/indeclinable lexicon for Drumam W1.2.

Reads:
  - drumam/src/drumam.js  (CANONICAL_DB + KNOWN_SPLITS keys/members)
  - ../csl-orig/v02/mw/mw.txt (read-only; optional override via --mw)

Outputs (committed so CI stays 100% offline-deterministic):
  - drumam/src/w12_mw_lexicon.js
  - drumam/src/w12_mw_lexicon_manifest.json

Strict D-6 extraction rules:
  - Parses both <lex>...</lex> (excluding hwifc/nhw/hwalt/hwinfo) and
    colon-separated <info lex="..."/> values (e.g. f#A:n -> f, n).
  - Emits `ind` ONLY for CANONICAL_DB surface words whose resolved MW
    headword carries `ind` (and Drumam itself further gates check_avyayi
    on a known preverb/avyaya first member so nañ/bv entries like akāraṇam
    and daṇḍādaṇḍi cannot trigger).
  - Emits `pos` ONLY for stems referenced in KNOWN_SPLITS / CANONICAL_DB
    dvandva/ubhayapada lookups, preserving full sorted tag sets so callers
    can distinguish strict non-mfn nominals from mfn-ambiguous stems.

Stdlib only, LF writes.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DRUMAM_JS = ROOT / "drumam" / "src" / "drumam.js"
DEFAULT_MW = Path(os.environ.get("CSL_ORIG_MW") or (ROOT.parent / "csl-orig" / "v02" / "mw" / "mw.txt"))
OUT_JS = ROOT / "drumam" / "src" / "w12_mw_lexicon.js"
OUT_MANIFEST = ROOT / "drumam" / "src" / "w12_mw_lexicon_manifest.json"

MULTI = [
    ("kh", "K"), ("gh", "G"), ("ch", "C"), ("jh", "J"),
    ("ṭh", "W"), ("ḍh", "Q"), ("th", "T"), ("dh", "D"),
    ("ph", "P"), ("bh", "B"), ("ai", "E"), ("au", "O"),
    ("ṝ", "F"), ("ḹ", "X"),
]
SINGLE = {
    "a": "a", "ā": "A", "i": "i", "ī": "I", "u": "u", "ū": "U",
    "ṛ": "f", "ḷ": "x", "e": "e", "o": "o",
    "ṃ": "M", "ṁ": "M", "ḥ": "H",
    "k": "k", "g": "g", "ṅ": "N",
    "c": "c", "j": "j", "ñ": "Y",
    "ṭ": "w", "ḍ": "q", "ṇ": "R",
    "t": "t", "d": "d", "n": "n",
    "p": "p", "b": "b", "m": "m",
    "y": "y", "r": "r", "l": "l", "v": "v",
    "ś": "S", "ṣ": "z", "s": "s", "h": "h",
}


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git_head(repo_dir: Path) -> str:
    try:
        out = subprocess.check_output(
            ["git", "-C", str(repo_dir), "rev-parse", "--short", "HEAD"],
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
        return out or "unknown"
    except Exception:
        return "unknown"


def iast_to_slp1(s: str) -> str:
    s = s.strip().lower()
    out: list[str] = []
    i = 0
    while i < len(s):
        two = s[i : i + 2]
        hit = False
        for k, v in MULTI:
            if two == k:
                out.append(v)
                i += 2
                hit = True
                break
        if hit:
            continue
        out.append(SINGLE.get(s[i], s[i]))
        i += 1
    return "".join(out)


def lemma_candidates(word: str) -> list[str]:
    w = iast_to_slp1(word)
    cands = [w]
    if w.endswith("H"):
        st = w[:-1]
        cands.extend([st, st + "s", st + "r"])
        if st.endswith("i"):
            cands.append(st[:-1] + "in")
    for suf, rep in [
        ("am", "a"),
        ("aM", "a"),
        ("m", ""),
        ("M", ""),
        ("A", "a"),
        ("I", "in"),
        ("O", "a"),
    ]:
        if w.endswith(suf):
            cands.append(w[: -len(suf)] + rep)
    seen: set[str] = set()
    res: list[str] = []
    for c in cands:
        if c and c not in seen:
            seen.add(c)
            res.append(c)
    return res


def parse_info_lex(val: str) -> list[str]:
    out: list[str] = []
    for part in val.strip().lower().split(":"):
        part = part.strip()
        if not part or part in {"inh", "hwifc"}:
            continue
        if part == "ind":
            out.append("ind")
        elif part == "mfn" or part.startswith("mfn"):
            out.append("mfn")
        elif part in {"m", "f", "n"} or part.startswith(("m#", "f#", "n#")):
            out.append(part[0])
    return out


def parse_lex_tag(raw: str) -> str | None:
    t = re.sub(r"<[^>]+>", "", raw)
    t = re.sub(r"\[[^\]]*\]", "", t)
    t = re.sub(r"\s+", "", t).lower()
    if "ind." in t or t == "ind":
        return "ind"
    if "mfn" in t or re.search(r"mf\([^)]*\)n", t):
        return "mfn"
    if re.search(r"^m\.?(\b|pl\.|du\.|sg\.)", t):
        return "m"
    if re.search(r"^f\.?(\b|\([^)]*\)|pl\.|du\.|sg\.)", t):
        return "f"
    if re.search(r"^n\.?(\b|pl\.|du\.|sg\.)", t):
        return "n"
    return None


def extract_block(js_text: str, marker: str) -> str:
    start = js_text.find(marker)
    if start < 0:
        return ""
    end = js_text.find("\n};", start)
    return js_text[start:end] if end > 0 else js_text[start:]


def extract_drumam_targets(js_text: str) -> tuple[list[str], list[str]]:
    canon_block = extract_block(js_text, "var CANONICAL_DB = {")
    ed_block = extract_block(js_text, "var CANONICAL_DB_EDITORIAL = {")
    canon_words = sorted(
        set(re.findall(r"^\s*'([^']+)'\s*:\s*\{", canon_block + "\n" + ed_block, re.M))
    )
    split_block = extract_block(js_text, "var KNOWN_SPLITS = {")
    stems: set[str] = set()
    for m in re.finditer(r"^\s*'([^']+)'\s*:\s*\[\s*'([^']+)'\s*,\s*'([^']+)'\s*\]", split_block, re.M):
        stems.add(m.group(2).strip().lower())
        for part in m.group(3).split("+"):
            p = part.strip().lower()
            if p:
                stems.add(p)
    return canon_words, sorted(stems)


def load_mw_tags(mw_path: Path) -> dict[str, set[str]]:
    mw_tags: dict[str, set[str]] = defaultdict(set)
    k1_re = re.compile(r"<k1>([^<]+)<k2>")
    lex_re = re.compile(r'<lex(?:\s+type="([^"]+)")?[^>]*>(.*?)</lex>')
    info_lex_re = re.compile(r'<info\s+lex="([^"]+)"')
    cur_k1: str | None = None
    with mw_path.open("r", encoding="utf-8") as f:
        for line in f:
            if line.startswith("<L>"):
                m = k1_re.search(line)
                cur_k1 = m.group(1) if m else None
            elif line.startswith("<LEND>"):
                cur_k1 = None
            if cur_k1:
                for ltype, lraw in lex_re.findall(line):
                    if ltype in {"hwifc", "nhw", "hwalt", "hwinfo"}:
                        continue
                    tag = parse_lex_tag(lraw)
                    if tag:
                        mw_tags[cur_k1].add(tag)
                for iv in info_lex_re.findall(line):
                    for tag in parse_info_lex(iv):
                        mw_tags[cur_k1].add(tag)
    return mw_tags


def lookup(mw_tags: dict[str, set[str]], word: str) -> tuple[str | None, list[str]]:
    for cand in lemma_candidates(word):
        if cand in mw_tags:
            return cand, sorted(mw_tags[cand])
    return None, []


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mw", type=Path, default=DEFAULT_MW, help="Path to csl-orig v02/mw/mw.txt")
    args = ap.parse_args(argv)

    if not args.mw.is_file():
        print(f"ERROR: MW source not found: {args.mw}", file=sys.stderr)
        return 1

    js_text = DRUMAM_JS.read_text(encoding="utf-8")
    canon_words, split_stems = extract_drumam_targets(js_text)
    mw_tags = load_mw_tags(args.mw)

    ind_map: dict[str, str] = {}
    for w in canon_words:
        base = re.sub(r"\s*\[.*$", "", w).strip().lower()
        k1, tags = lookup(mw_tags, base)
        if k1 and "ind" in tags:
            ind_map[base] = k1

    pos_map: dict[str, list[str]] = {}
    for st in split_stems:
        k1, tags = lookup(mw_tags, st)
        if k1 and tags:
            pos_map[st] = tags

    payload = {"ind": dict(sorted(ind_map.items())), "pos": dict(sorted(pos_map.items()))}
    csl_sha = git_head(args.mw.parent.parent.parent)
    header = (
        "// Auto-generated by scripts/build_w12_mw_lexicon.py — do not hand-edit\n"
        f"// Source: csl-orig v02/mw/mw.txt (commit {csl_sha}); manifest: drumam/src/w12_mw_lexicon_manifest.json\n"
    )
    OUT_JS.write_text(
        header + f"const W12_MW_LEXICON = {json.dumps(payload, ensure_ascii=False, sort_keys=True)};\n",
        encoding="utf-8",
        newline="\n",
    )

    manifest = {
        "generated_by": "scripts/build_w12_mw_lexicon.py",
        "outputs": {"drumam/src/w12_mw_lexicon.js": sha256_file(OUT_JS)},
        "inputs": {
            "drumam/src/drumam.js": sha256_file(DRUMAM_JS),
            "csl-orig/v02/mw/mw.txt": {
                "commit": csl_sha,
                "sha256": sha256_file(args.mw),
            },
        },
        "counts": {
            "mw_headwords_with_lex": len(mw_tags),
            "canonical_words_scanned": len(canon_words),
            "ind_entries": len(ind_map),
            "split_stems_scanned": len(split_stems),
            "pos_entries": len(pos_map),
            "output_bytes": OUT_JS.stat().st_size,
        },
    }
    OUT_MANIFEST.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(json.dumps(manifest["counts"], ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
