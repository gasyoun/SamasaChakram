#!/usr/bin/env python3
"""Build offline cross-dictionary lexical links for all 58 wheel leaves (M2.4).

Reads (read-only; override root with CSL_ORIG_DIR env var or --csl-dir):
  - samasacakra/samasacakra-taxonomy.json  (58 canonical leaf examples)
  - ../csl-orig/v02/mw/mw.txt              (Monier-Williams 1899)
  - ../csl-orig/v02/pw/pw.txt              (Böhtlingk shorter PW 1879-89)
  - ../csl-orig/v02/pwg/pwg.txt            (Böhtlingk & Roth PWG 1855-75)
  - ../csl-orig/v02/ap90/ap90.txt          (Apte 1890)

Outputs (committed so CI stays 100% offline-deterministic):
  - samasacakra/atlas_lexicon.json
  - reports/M2_4_DICTIONARY_DISAGREEMENTS_2026-12-25.md

Rules (docs/plans/2026-12-19-atlas-month-2.md):
  - Record attested base form (k1), normalized POS/gender tags, Cologne L locator,
    and canonical sanskrit-lexicon.uni-koeln.de link for every dictionary hit.
  - Preserve homonym splits (e.g., PW rājaputrá m. vs rā́japutra adj.) and genuine
    cross-dictionary POS/gender disagreements side by side with their sources.
  - Normalize pure notation variants (Adj. == mfn, Adv. == ind) before flagging
    disagreements so the review queue lists only substantive grammatical splits.
  - Never compute a samāsa class from dictionary POS tags alone.
  - For compounds absent as top-level <k1> headwords, link attested constituent
    stems explicitly (never pretend a whole-word entry exists).

Stdlib only, LF writes.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
from collections import defaultdict
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from build_w12_mw_lexicon import iast_to_slp1, parse_info_lex, parse_lex_tag  # noqa: E402

TAXONOMY = ROOT / "samasacakra" / "samasacakra-taxonomy.json"
OUT_JSON = ROOT / "samasacakra" / "atlas_lexicon.json"
OUT_REPORT = ROOT / "reports" / "M2_4_DICTIONARY_DISAGREEMENTS_2026-12-25.md"
DEFAULT_CSL_DIR = Path(os.environ.get("CSL_ORIG_DIR") or (ROOT.parent / "csl-orig" / "v02"))

DICTS: tuple[tuple[str, str, str], ...] = (
    ("mw", "MW", "https://www.sanskrit-lexicon.uni-koeln.de/scans/MWScan/2020/web/webtc/indexcaller.php"),
    ("pw", "PW", "https://www.sanskrit-lexicon.uni-koeln.de/scans/PWScan/2020/web/webtc/indexcaller.php"),
    ("pwg", "PWG", "https://www.sanskrit-lexicon.uni-koeln.de/scans/PWGScan/2020/web/webtc/indexcaller.php"),
    ("ap90", "AP90", "https://www.sanskrit-lexicon.uni-koeln.de/scans/AP90Scan/2020/web/webtc/indexcaller.php"),
)

# Curated constituent stems for compounds missing top-level <k1> entries.
CURATED_CONSTITUENTS: dict[str, list[str]] = {
    "avyayibhava--av--samipa": ["upa", "gaṅgā"],
    "tatpurusa--vibhakti--pancami": ["caura", "bhaya"],
    "tatpurusa--karmadharaya--sambhavana": ["guṇa", "buddhi"],
    "tatpurusa--karmadharaya--visesyapurvapada": ["gopāla", "bāla"],
    "bahuvrihi--samanadhikarana--caturthyartha": ["upahata", "paśu"],
    "bahuvrihi--samanadhikarana--pancamyartha": ["uddhṛta", "odana"],
    "bahuvrihi--bv-special--adi": ["rāga", "ādi"],
    "bahuvrihi--bv-special--kim": ["kim", "lakṣaṇa"],
    "bahuvrihi--bv-special--matra": ["deha", "mātra"],
    "bahuvrihi--bv-special--vibhakti-bv": ["bhava", "netra", "janman"],
    "dvandva--dv--samahara-dv": ["pāṇi", "pāda", "mukha"],
}

# Pure SLP1 -> IAST conversion (stdlib only).
SLP1_TO_IAST = {
    "a": "a", "A": "ā", "i": "i", "I": "ī", "u": "u", "U": "ū",
    "f": "ṛ", "F": "ṝ", "x": "ḷ", "X": "ḹ",
    "e": "e", "E": "ai", "o": "o", "O": "au",
    "M": "ṃ", "H": "ḥ",
    "k": "k", "K": "kh", "g": "g", "G": "gh", "N": "ṅ",
    "c": "c", "C": "ch", "j": "j", "J": "jh", "Y": "ñ",
    "w": "ṭ", "W": "ṭh", "q": "ḍ", "Q": "ḍh", "R": "ṇ",
    "t": "t", "T": "th", "d": "d", "D": "dh", "n": "n",
    "p": "p", "P": "ph", "b": "b", "B": "bh", "m": "m",
    "y": "y", "r": "r", "l": "l", "v": "v",
    "S": "ś", "z": "ṣ", "s": "s", "h": "h",
}

TAG_ORDER = {"ind": 0, "mfn": 1, "m": 2, "f": 3, "n": 4}
TAG_LABEL = {"ind": "ind.", "mfn": "mfn.", "m": "m.", "f": "f.", "n": "n."}


def slp1_to_iast(s: str) -> str:
    return "".join(SLP1_TO_IAST.get(ch, ch) for ch in s)


def dict_url(base: str, k1: str) -> str:
    return f"{base}?input=slp1&output=SktDevaUnicode&key={quote(k1, safe='')}"


def stem_candidates(iast: str) -> list[str]:
    clean = re.sub(r"-\[[^\]]+\]-", "", iast).strip().replace("-", "")
    slp = iast_to_slp1(clean)
    cands = [slp]
    for suf, repl in [
        ("H", ""),
        ("am", "a"),
        ("aM", "a"),
        ("AH", "a"),
        ("aH", "a"),
        ("O", "a"),
        ("m", ""),
        ("M", ""),
        ("A", "a"),
        ("mA", "man"),
        ("I", "in"),
        ("e", "a"),
    ]:
        if slp.endswith(suf) and len(slp) > len(suf) + 1:
            cands.append(slp[: -len(suf)] + repl)
    if slp.endswith("AH") and len(slp) > 3:
        cands.append(slp[:-1])  # fem plural -āḥ -> -ā
    if slp.endswith("mA"):
        cands.append(slp[:-1] + "an")
    # Preserve order, drop duplicates.
    return list(dict.fromkeys(c for c in cands if c))


def norm_non_mw_lex(raw: str) -> str | None:
    t = re.sub(r"<[^>]+>", "", raw)
    t = re.sub(r"\s+", "", t).lower()
    if t in {"adv.", "adv", "ind.", "ind", "indecl.", "indecl"} or "adv." in t:
        return "ind"
    if t in {"adj.", "adj", "mfn.", "mfn", "a.", "a"} or "adj." in t or "mfn" in t:
        return "mfn"
    return parse_lex_tag(raw)


def extract_tags_mw(lines: list[str]) -> list[str]:
    info_re = re.compile(r'<info\s+lex="([^"]+)"')
    lex_re = re.compile(r'<lex(?:\s+type="([^"]+)")?[^>]*>(.*?)</lex>')
    info_tags: set[str] = set()
    for ln in lines:
        for val in info_re.findall(ln):
            info_tags.update(parse_info_lex(val))
    if info_tags:
        return sorted(info_tags, key=lambda x: TAG_ORDER.get(x, 9))
    tags: set[str] = set()
    for ln in lines:
        for ltype, lraw in lex_re.findall(ln):
            if ltype in {"hwifc", "nhw", "hwalt", "hwinfo", "phw"}:
                continue
            p = parse_lex_tag(lraw)
            if p:
                tags.add(p)
    return sorted(tags, key=lambda x: TAG_ORDER.get(x, 9))


LEX_OPEN_RE = re.compile(r"<lex[^>]*>(.*?)</lex>")


def extract_tags_other(lines: list[str]) -> list[str]:
    text = " ".join(lines)
    tags: set[str] = set()
    for m in LEX_OPEN_RE.finditer(text):
        prev = text[max(0, m.start() - 18) : m.start()]
        # Skip derivative-suffix annotations like `(-tā f.)` or `°ka f.`.
        if re.search(r"-[^\s]{1,10}\s*$", prev) or "°" in prev or "˚" in prev:
            continue
        p = norm_non_mw_lex(m.group(1))
        if p:
            tags.add(p)
    return sorted(tags, key=lambda x: TAG_ORDER.get(x, 9))


def load_dict(dict_path: Path, is_mw: bool, want_keys: set[str]) -> dict[str, list[dict]]:
    k1_re = re.compile(r"<k1>([^<]+)")
    l_re = re.compile(r"<L>([^<]+)")
    pc_re = re.compile(r"<pc>([^<]+)")
    h_re = re.compile(r"<h>([^<]+)")
    index: dict[str, list[dict]] = defaultdict(list)
    cur_hdr: tuple[str, str, str, str] | None = None
    buf: list[str] = []
    with dict_path.open("r", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if line.startswith("<L>"):
                m_k = k1_re.search(line)
                k1 = m_k.group(1) if m_k else ""
                if k1 in want_keys:
                    m_l = l_re.search(line)
                    m_p = pc_re.search(line)
                    m_h = h_re.search(line)
                    cur_hdr = (
                        k1,
                        m_l.group(1) if m_l else "",
                        m_p.group(1) if m_p else "",
                        m_h.group(1) if m_h else "",
                    )
                    buf = []
                else:
                    cur_hdr = None
            elif line.startswith("<LEND>") and cur_hdr:
                k1, lnum, pc, hom = cur_hdr
                tags = extract_tags_mw(buf) if is_mw else extract_tags_other(buf)
                index[k1].append({"L": lnum, "pc": pc, "hom": hom, "tags": tags})
                cur_hdr = None
            elif cur_hdr is not None:
                buf.append(line.strip())
    return index


def sha256_prefix(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:12]


def resolve_word(word_iast: str, indices: dict[str, dict[str, list[dict]]]) -> dict[str, dict]:
    cands = stem_candidates(word_iast)
    hits: dict[str, dict] = {}
    for code, label, base_url in DICTS:
        idx = indices[code]
        for c in cands:
            if c in idx:
                recs = idx[c]
                all_tags = sorted({t for r in recs for t in r["tags"]}, key=lambda x: TAG_ORDER.get(x, 9))
                hom_tags = [sorted(set(r["tags"]), key=lambda x: TAG_ORDER.get(x, 9)) for r in recs if r["tags"]]
                unique_homs = []
                seen_ht = set()
                for ht in hom_tags:
                    key = tuple(ht)
                    if key not in seen_ht:
                        seen_ht.add(key)
                        unique_homs.append(ht)
                hits[code] = {
                    "dict": label,
                    "k1": c,
                    "lemma": slp1_to_iast(c),
                    "L": recs[0]["L"],
                    "pc": recs[0]["pc"],
                    "n_records": len(recs),
                    "pos": all_tags,
                    "homonym_pos": unique_homs if len(unique_homs) > 1 else [],
                    "url": dict_url(base_url, c),
                }
                break
    return hits


def collapse_mfn(tags: list[str]) -> tuple[str, ...]:
    s = set(tags)
    if {"m", "f", "n"} <= s:
        s -= {"m", "f", "n"}
        s.add("mfn")
    return tuple(sorted(s, key=lambda x: TAG_ORDER.get(x, 9)))


def analyze_disagreement(hits: dict[str, dict]) -> tuple[bool, list[str], str]:
    kinds: list[str] = []
    notes: list[str] = []
    # 1. Within-dictionary homonym POS split (e.g. PW rājaputrá m. vs rā́japutra mfn.).
    hom_parts = []
    for code, _, _ in DICTS:
        h = hits.get(code)
        if h and h["homonym_pos"]:
            norm_grps = []
            seen_g = set()
            for grp in h["homonym_pos"]:
                cg = collapse_mfn(grp)
                if cg not in seen_g:
                    seen_g.add(cg)
                    norm_grps.append(cg)
            if len(norm_grps) > 1:
                rendered = " | ".join("/".join(TAG_LABEL.get(t, t) for t in grp) for grp in norm_grps)
                hom_parts.append(f"{h['dict']} ({rendered})")
    if hom_parts:
        kinds.append("homonym_split")
        notes.append("омонимы/двойная разметка внутри словаря: " + "; ".join(hom_parts))

    # 2. Cross-dictionary POS/gender disagreement (normalized sets, m/f/n == mfn).
    pos_map = {
        hits[code]["dict"]: collapse_mfn(hits[code]["pos"])
        for code, _, _ in DICTS
        if code in hits and hits[code]["pos"]
    }
    if len(set(pos_map.values())) > 1:
        kinds.append("cross_dict_pos")
        rendered = "; ".join(f"{dn}: {'/'.join(TAG_LABEL.get(t, t) for t in ts)}" for dn, ts in pos_map.items())
        notes.append("расхождение помет между словарями: " + rendered)

    return bool(kinds), kinds, " · ".join(notes)


def write_report(payload: dict) -> None:
    stats = payload["stats"]
    lines = [
        "# M2.4 — Словарные ссылки и очередь расхождений источников (25-12-2026)",
        "",
        f"_Источник: `csl-orig/v02` (`mw`, `pw`, `pwg`, `ap90`) · Данные: [`samasacakra/atlas_lexicon.json`](../samasacakra/atlas_lexicon.json)_",
        "",
        "## Сводка покрытия (`58` лепестков колеса)",
        "",
        "| Метрика | Значение |",
        "|---|---:|",
        f"| Целое слово найдено как `<k1>` хотя бы в одном словаре | **{stats['whole_word']} / 58** |",
        f"| `MW` (`MWScan/2020`) | {stats['by_dict']['mw']} / 58 |",
        f"| `PW` (`PWScan/2020`) | {stats['by_dict']['pw']} / 58 |",
        f"| `PWG` (`PWGScan/2020`) | {stats['by_dict']['pwg']} / 58 |",
        f"| `AP90` (`AP90Scan/2020`) | {stats['by_dict']['ap90']} / 58 |",
        f"| Только составные основы (целого `<k1>` нет, `SC-H12`) | **{stats['constituents_only']} / 58** |",
        f"| Записей с омонимией / расхождением помет (сохранены рядом) | **{stats['with_disagreement']} / 58** |",
        "",
        "> Нормализация нотации перед сравнением: `Adj.` → `mfn.`, `Adv.` → `ind.`, `{m., f., n.}` → `mfn.`; чисто типографические различия не считаются расхождением. Словарный тег **никогда** не используется для вычисления класса самасы.",
        "",
        "## Расхождения и омонимы источников (сохранены на карточках)",
        "",
        "| Лепесток | Пример | MW | PW | PWG | AP90 | Замечание |",
        "|---|---|---|---|---|---|---|",
    ]
    for lid, entry in sorted(payload["entries"].items()):
        if not entry["dispute_flag"]:
            continue
        def fmt(code: str) -> str:
            h = entry["dicts"].get(code)
            if not h:
                return "—"
            tags = "/".join(TAG_LABEL.get(t, t) for t in h["pos"]) or "без пометы"
            return f"[{h['lemma']}]({h['url']}) `{tags}` (`L{h['L']}`)"
        lines.append(
            f"| `{lid}` | *{entry['example']}* | {fmt('mw')} | {fmt('pw')} | {fmt('pwg')} | {fmt('ap90')} | {entry['disagreement_note']} |"
        )

    lines.extend([
        "",
        "## Лепестки без целой словарной статьи (`constituents-only`)",
        "",
        "| Лепесток | Пример | Составные основы (ссылки в `MW` / `PW`) |",
        "|---|---|---|",
    ])
    for lid, entry in sorted(payload["entries"].items()):
        if entry["status"] != "constituents-only":
            continue
        parts = []
        for c in entry["constituents"]:
            links = ", ".join(f"[{h['dict']}]({h['url']})" for h in c["dicts"].values())
            parts.append(f"*{c['stem']}* ({links or 'не найдено'})")
        lines.append(f"| `{lid}` | *{entry['example']}* | {'; '.join(parts)} |")

    lines.extend([
        "",
        "## Очередь решений перед тегом `v2.0.0`",
        "",
        "- Словарный слой `M2.4` построен и подключён к карточкам колеса без скрытого выбора одного источника.",
        "- Открытые внешние/авторские пункты (остаются за МГ и Э. З. Лейтан — агент не проставляет релизный тег `v2.0.0` и не закрывает чужие решения):",
        "  1. Внешняя сверка `32` пластин `M2-B1`/`M2-B2` и нормы `yasya` vs `yasya saḥ` (`docs/LEITAN_2027_M2_PLATE_REVIEW.md`, `W2.2`/`D-7`).",
        "  2. Проверка 3 эталонов пилота маршрута (`W0.4`/`YZD`).",
        "  3. Решение о выпуске и тегировании `v2.0.0` (открывает старт `M3` Drumam).",
        "",
        "_Dr. Mārcis Gasūns_",
        "",
    ])
    OUT_REPORT.write_text("\n".join(lines), encoding="utf-8", newline="\n")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--csl-dir", type=Path, default=DEFAULT_CSL_DIR)
    args = ap.parse_args()
    csl_dir: Path = args.csl_dir

    tax = json.loads(TAXONOMY.read_text(encoding="utf-8"))
    want_keys: set[str] = set()
    for cls in tax["classes"]:
        for fam in cls["families"]:
            for leaf in fam["leaves"]:
                want_keys.update(stem_candidates(leaf["ex"]))
    for stems in CURATED_CONSTITUENTS.values():
        for st in stems:
            want_keys.update(stem_candidates(st))

    indices: dict[str, dict[str, list[dict]]] = {}
    source_hashes: dict[str, str] = {}
    for code, _, _ in DICTS:
        p = csl_dir / code / f"{code}.txt"
        if not p.is_file():
            raise SystemExit(f"missing dictionary source: {p}")
        indices[code] = load_dict(p, is_mw=(code == "mw"), want_keys=want_keys)
        source_hashes[code] = sha256_prefix(p)
        print(f"loaded {code}: {len(indices[code])} matched headwords ({source_hashes[code]})")

    entries: dict[str, dict] = {}
    by_dict = {code: 0 for code, _, _ in DICTS}
    whole_word = 0
    constituents_only = 0
    with_disagreement = 0

    for cls in tax["classes"]:
        for fam in cls["families"]:
            for leaf in fam["leaves"]:
                lid = f"{cls['id']}--{fam['id']}--{leaf['id']}"
                ex = leaf["ex"]
                hits = resolve_word(ex, indices)
                if hits:
                    status = "whole-word"
                    whole_word += 1
                    for code in hits:
                        by_dict[code] += 1
                    flag, kinds, note = analyze_disagreement(hits)
                    if flag:
                        with_disagreement += 1
                    constituents: list[dict] = []
                else:
                    status = "constituents-only"
                    constituents_only += 1
                    flag, kinds, note = False, [], ""
                    stems = CURATED_CONSTITUENTS.get(lid, [])
                    if not stems:
                        raise RuntimeError(f"Missing CURATED_CONSTITUENTS for {lid} ({ex})")
                    constituents = [
                        {"stem": st, "dicts": resolve_word(st, indices)}
                        for st in stems
                    ]
                entries[lid] = {
                    "example": ex,
                    "status": status,
                    "dicts": hits,
                    "constituents": constituents,
                    "dispute_flag": flag,
                    "dispute_kinds": kinds,
                    "disagreement_note": note,
                }

    payload = {
        "schema_version": 1,
        "generated_by": "scripts/build_atlas_lexicon.py",
        "source_hashes_sha256_12": source_hashes,
        "policy_note": "Словарные признаки не определяют класс самасы сами по себе.",
        "stats": {
            "total_leaves": len(entries),
            "whole_word": whole_word,
            "constituents_only": constituents_only,
            "with_disagreement": with_disagreement,
            "by_dict": by_dict,
        },
        "entries": entries,
    }
    OUT_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    write_report(payload)
    print(f"wrote {OUT_JSON.relative_to(ROOT)}: {whole_word}/58 whole-word, {constituents_only}/58 constituents-only, {with_disagreement}/58 disagreements")
    print(f"wrote {OUT_REPORT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
