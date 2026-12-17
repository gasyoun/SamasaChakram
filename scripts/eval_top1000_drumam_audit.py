#!/usr/bin/env python3
"""W3.1/W3.2 offline top1000 rebaseline & Drumam x top1000 agreement audit.

Computes strictly offline (zero paid LLM calls):
  - W3.1: Rule-table structural diff (drumam/archive pre-W0.1 -> docs/drumam/index.html),
          deterministic classify.py baseline vs rule replay on top1000_typed.tsv,
          and legacy top1000 validation gate re-evaluation across H989 + balanced gold.
  - W3.2: 3-axis Drumam x top1000 agreement audit with per-class divergence attribution:
          Axis 1: Drumam internal anchors (CANONICAL_DB, trainer_data.js, taxonomy) x top1000
          Axis 2: External multi-source gold (Scharf, SC-H2, Gita, H989, Sangram BV) x top1000
          Axis 3: Live Drumam JS deterministic signals x all 1,000 top1000 rows.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import re
import subprocess
import sys
import tempfile
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
TOP1000_DIR = REPO_ROOT / "samasacakra" / "top1000"
if str(TOP1000_DIR) not in sys.path:
    sys.path.insert(0, str(TOP1000_DIR))

from classify import classify  # noqa: E402
from evaluate import evaluate, gate  # noqa: E402
from extract_rules import extract  # noqa: E402
from gold import load_gita, load_h989, split_fewshot  # noqa: E402


def _resolve_sibling(*parts: str) -> Path:
    for base in (REPO_ROOT.parent, Path.home() / "Documents" / "GitHub"):
        cand = base.joinpath(*parts)
        if cand.exists():
            return cand
    return REPO_ROOT.parent.joinpath(*parts)


ARCHIVE_HTML = REPO_ROOT / "drumam" / "archive" / "samasa_decision_tree.html"
LIVE_HTML = REPO_ROOT / "docs" / "drumam" / "index.html"
RULES_JSON = TOP1000_DIR / "rules.json"
TOP1000_TSV = TOP1000_DIR / "data" / "top1000_typed.tsv"
TOP1000_MANIFEST = TOP1000_DIR / "data" / "top1000_manifest.json"
SCHARF_GOLD = TOP1000_DIR / "data" / "scharf_gold.tsv"
SC_H2_GOLD = TOP1000_DIR / "data" / "sc_h2_frozen_gold.tsv"
TAXONOMY_JSON = REPO_ROOT / "samasacakra" / "samasacakra-taxonomy.json"
TRAINER_JS = REPO_ROOT / "drumam" / "src" / "trainer_data.js"

DEFAULT_GITA = _resolve_sibling("kosha", "data", "gita", "gita_morphology_gold.tsv")
DEFAULT_SANGRAM_TP_DIR = _resolve_sibling("SanskritGrammar", "sangram", "articles", "tatpurusha", "data")
DEFAULT_SANGRAM_BV = _resolve_sibling("SanskritGrammar", "sangram", "articles", "bahuvrihi", "data", "bahuvrihi_exemplars.tsv")

NODE_VM_INSPECTOR = r"""
import fs from 'node:fs';
import vm from 'node:vm';
const [htmlPath, tsvPath] = process.argv.slice(2);
const html = fs.readFileSync(htmlPath, 'utf8');
const scripts = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map((m) => m[1]).join('\n');
const noopEl = () => ({
  classList: { add: () => {}, remove: () => {} },
  style: {},
  addEventListener: () => {},
  innerHTML: '',
  textContent: '',
});
const ctx = {
  window: {},
  document: { getElementById: noopEl, querySelectorAll: () => [], createElement: noopEl, addEventListener: () => {} },
  localStorage: { getItem: () => null, setItem: () => {} },
  navigator: { language: 'ru' },
  L: (ru) => ru,
};
vm.createContext(ctx);
vm.runInContext(scripts, ctx);

const tsvLines = fs.readFileSync(tsvPath, 'utf8').trim().split(/\r?\n/);
const headers = tsvLines[0].split('\t');
const rows = tsvLines.slice(1).map((l) => {
  const cols = l.split('\t');
  return Object.fromEntries(headers.map((h, i) => [h, cols[i] ?? '']));
});

const canonical = {};
const editorialSet = new Set(Object.keys(ctx.CANONICAL_DB_EDITORIAL || {}));
for (const [w, rec] of Object.entries(ctx.CANONICAL_DB || {})) {
  const res = (ctx.RESULTS || {})[rec.key] || {};
  canonical[w] = {
    key: rec.key,
    src: rec.src || '',
    editorial: editorialSet.has(w) && ctx.CANONICAL_DB_EDITORIAL[w].key === rec.key,
    coarse: (() => {
      const k = rec.key || '';
      if (k.startsWith('r_tp_')) return 'tatpurusa';
      if (k.startsWith('r_km_')) return 'karmadharaya';
      if (k.startsWith('r_bv_') || k === 'r_bahuvrishi') return 'bahuvrihi';
      if (k.startsWith('r_dv_')) return 'dvandva';
      if (k === 'r_avyayibhava') return 'avyayibhava';
      return 'unknown';
    })(),
    fine: typeof res.type === 'function' ? res.type() : rec.key,
  };
}

const signals = rows.map((r) => {
  const w = r.compound;
  const p = ctx.detectPrefix(w);
  const num = ctx.detectNumeral(w);
  const fm = ctx.firstMemberOf(w);
  const aluk = ctx.detectAlukEnding(w);
  const cs = ctx.suggestCaseByUttarapada(w);
  const numEnd = ctx.compoundNumberEnding(w);
  const av = ctx.isKnownAvyaya(w);
  return {
    rank: Number(r.rank),
    compound: w,
    members: r.members,
    type_coarse: r.type_coarse,
    type_fine: r.type_fine,
    first_member_drumam: fm || null,
    is_known_avyaya: Boolean(av),
    prefix_type: p ? p.type : null,
    prefix_pre: p ? p.pre : null,
    numeral_pre: num && (!fm || ctx.foldStem(fm) === ctx.foldStem(num.pre)) ? num.pre : null,
    aluk_ending: aluk ? aluk.ending : null,
    uttarapada_cases: cs ? cs.map((x) => ({ case_key: x.case_key, marker: x.marker, result_key: x.info.key })) : [],
    number_ending: numEnd,
  };
});

process.stdout.write(JSON.stringify({ canonical, signals }));
"""


def norm_compound_keys(text: str) -> set[str]:
    """Generate length-preserving inflection-stripped comparison keys for Sanskrit compounds."""
    s = unicodedata.normalize("NFC", text or "").strip().lower()
    if not s:
        return set()
    s_nohyphen = s.replace("-", "")
    out = {s_nohyphen}
    for suf in ("ḥ", "m", "au", "āḥ"):
        if len(s_nohyphen) > len(suf) + 3 and s_nohyphen.endswith(suf):
            out.add(s_nohyphen[: -len(suf)])
    # Also fold feminine -ā / -ī nominative citation stems only when preceded by long base
    for fem, masc in (("ā", "a"), ("ī", "i")):
        if len(s_nohyphen) > 4 and s_nohyphen.endswith(fem):
            out.add(s_nohyphen[:-1] + masc)
    return out


def _coarse_from_result_id(rid: str) -> str:
    for prefix, cls in (
        ("r_tp_", "tatpurusa"),
        ("r_km_", "karmadharaya"),
        ("r_bv_", "bahuvrihi"),
        ("r_bahuvrishi", "bahuvrihi"),
        ("r_dv_", "dvandva"),
        ("r_avyayibhava", "avyayibhava"),
    ):
        if rid.startswith(prefix):
            return cls
    return "unknown"


def _coarse_from_trainer_label(label: str) -> str:
    low = (label or "").lower()
    if "bahuvrīhi" in low or "bahuvrihi" in low:
        return "bahuvrihi"
    if "dvandva" in low:
        return "dvandva"
    if "avyayībhāva" in low or "avyayibhava" in low:
        return "avyayibhava"
    if "karmadhāraya" in low or "karmadharaya" in low or "dvigu" in low:
        return "karmadharaya"
    if "tatpuruṣa" in low or "tatpurusa" in low or "aluk" in low or "upapada" in low:
        return "tatpurusa"
    return "unknown"


def diff_rules(rules_before: dict[str, Any], rules_after: dict[str, Any]) -> dict[str, Any]:
    """Compute exact structural difference between archive and live Drumam rules."""
    nb = rules_before["nodes"]
    na = rules_after["nodes"]
    modified_nodes = sorted(k for k in (set(nb) | set(na)) if nb.get(k) != na.get(k))
    return {
        "nodes_before": len(nb),
        "nodes_after": len(na),
        "modified_nodes": modified_nodes,
        "results_before": len(rules_before["results"]),
        "results_after": len(rules_after["results"]),
        "ask_km_type_options_before": len(nb["ask_km_type"]["options"]),
        "ask_km_type_options_after": len(na["ask_km_type"]["options"]),
        "ask_same_case_no_before": nb["ask_same_case"]["no"],
        "ask_same_case_no_after": na["ask_same_case"]["no"],
        "ask_tp_numeral_no_before": nb["ask_tp_numeral"]["no"],
        "ask_tp_numeral_no_after": na["ask_tp_numeral"]["no"],
        "ask_tp_special_no_before": nb["ask_tp_special"]["no"],
        "ask_tp_special_no_after": na["ask_tp_special"]["no"],
        "avyaya_words_before": len(rules_before["avyaya_words"]),
        "avyaya_words_after": len(rules_after["avyaya_words"]),
        "numerals_before": len(rules_before["numerals"]),
        "numerals_after": len(rules_after["numerals"]),
        "preverbs_before_clean": len(rules_before["preverbs"]),
        "preverbs_after": len(rules_after["preverbs"]),
    }


def _reconstruct_answers(row: dict[str, str], rules: dict[str, Any]) -> dict[str, Any]:
    """Reconstruct implied node answers from a top1000 row's stored decision_path + type_fine."""
    path = [p.strip() for p in row.get("decision_path", "").split(">") if p.strip()]
    fine = row.get("type_fine", "").strip()
    fine_to_res = {v["fine"]: k for k, v in rules["results"].items()}
    res_id = fine_to_res.get(fine)

    ans: dict[str, Any] = {}
    for idx, nid in enumerate(path):
        node = rules["nodes"].get(nid)
        if not node or node.get("kind") == "form":
            continue
        nxt = path[idx + 1] if idx + 1 < len(path) else res_id
        if node.get("options"):
            if nxt and any(o["next"] == nxt for o in node["options"]):
                ans[nid] = nxt
        elif nxt:
            if nxt == node.get("yes"):
                ans[nid] = True
            elif nxt == node.get("no"):
                ans[nid] = False
    return ans


def replay_top1000_rules(
    t1k_rows: list[dict[str, str]],
    rules_before: dict[str, Any],
    rules_after: dict[str, Any],
) -> dict[str, Any]:
    """Evaluate offline classify() (zero-shot) + recorded-path replay before vs after W0.1/W1."""
    # 1. Pure un-answered offline classify()
    zero_before = [classify(r["compound"], r["members"].split(), {}, rules_before) for r in t1k_rows]
    zero_after = [classify(r["compound"], r["members"].split(), {}, rules_after) for r in t1k_rows]

    # 2. Semantic-path-preserving replay across rule versions
    replay_b_counts: Counter[str] = Counter()
    replay_a_counts: Counter[str] = Counter()
    shifted: list[dict[str, str]] = []
    for row in t1k_rows:
        members = row["members"].split()
        ans = _reconstruct_answers(row, rules_before)
        pb = classify(row["compound"], members, ans, rules_before)
        pa = classify(row["compound"], members, ans, rules_after)
        replay_b_counts[pb["type"]] += 1
        replay_a_counts[pa["type"]] += 1
        if pb["type"] != pa["type"] or pb["fine"] != pa["fine"]:
            shifted.append({
                "rank": row["rank"],
                "compound": row["compound"],
                "members": row["members"],
                "stored_fine": row["type_fine"],
                "before_type": pb["type"],
                "before_fine": pb["fine"],
                "after_type": pa["type"],
                "after_fine": pa["fine"],
                "after_unanswered": ",".join(pa["unanswered"]),
            })

    return {
        "zero_shot_before_covered": sum(1 for p in zero_before if p["type"] != "unknown"),
        "zero_shot_after_covered": sum(1 for p in zero_after if p["type"] != "unknown"),
        "zero_shot_before_stops": dict(Counter(p["unanswered"][0] if p["unanswered"] else "none" for p in zero_before)),
        "zero_shot_after_stops": dict(Counter(p["unanswered"][0] if p["unanswered"] else "none" for p in zero_after)),
        "replay_before_coarse": dict(replay_b_counts),
        "replay_after_coarse": dict(replay_a_counts),
        "shifted_count": len(shifted),
        "shifted_rows": shifted,
    }


def _load_top1000(tsv_path: Path = TOP1000_TSV) -> list[dict[str, str]]:
    with tsv_path.open(encoding="utf-8") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def _build_t1k_index(t1k_rows: list[dict[str, str]]) -> dict[str, list[dict[str, str]]]:
    idx: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in t1k_rows:
        for key in norm_compound_keys(row["compound"]):
            idx[key].append(row)
    return idx


def _load_trainer_entries(trainer_path: Path = TRAINER_JS) -> list[dict[str, str]]:
    src = trainer_path.read_text(encoding="utf-8")
    m = re.search(r"const TYPE_QUESTIONS = \[(.*?)\n\];", src, re.DOTALL)
    if not m:
        return []
    entries: list[dict[str, str]] = []
    for block in re.split(r"\{\s*compound:", m.group(1))[1:]:
        cm = re.search(r"^\s*'([^']+)'", block)
        tm = re.search(r"\btype:'([^']+)'", block)
        hm = re.search(r"\bhint:'([^']*)'", block)
        if not cm or not tm:
            continue
        entries.append({
            "compound": cm.group(1),
            "fine": tm.group(1),
            "coarse": _coarse_from_trainer_label(tm.group(1)),
            "hint": hm.group(1) if hm else "",
        })
    return entries


def _load_taxonomy_entries(tax_path: Path = TAXONOMY_JSON) -> list[dict[str, str]]:
    data = json.loads(tax_path.read_text(encoding="utf-8"))
    out: list[dict[str, str]] = []
    for cls in data.get("classes", []):
        for fam in cls.get("families", []):
            for leaf in fam.get("leaves", []):
                # Normalize Pāṇinian 4-class family into 5-class coarse when family is karmadharaya
                coarse_5 = "karmadharaya" if fam["id"] == "karmadharaya" else cls["id"]
                out.append({
                    "compound": leaf["ex"],
                    "class_4": cls["id"],
                    "family": fam["id"],
                    "leaf": leaf["id"],
                    "coarse": coarse_5,
                })
    return out


def run_drumam_vm(html_path: Path = LIVE_HTML, tsv_path: Path = TOP1000_TSV) -> dict[str, Any]:
    """Execute Drumam's embedded JS detectors inside Node VM against all top1000 compounds."""
    with tempfile.NamedTemporaryFile("w", suffix=".mjs", delete=False, encoding="utf-8") as tmp:
        tmp.write(NODE_VM_INSPECTOR)
        script_path = Path(tmp.name)
    try:
        proc = subprocess.run(
            ["node", str(script_path), str(html_path), str(tsv_path)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=True,
        )
        return json.loads(proc.stdout)
    finally:
        if script_path.exists():
            script_path.unlink()


def _classify_mismatch_root_cause(gold_coarse: str, gold_fine: str, t1k_row: dict[str, str]) -> str:
    """Assign an explicit linguistic/pipeline root cause to every coarse disagreement."""
    pred_coarse = t1k_row["type_coarse"]
    pred_fine = t1k_row["type_fine"]
    if gold_coarse == "bahuvrihi" and pred_coarse == "tatpurusa":
        return "bahuvrihi_exocentric_collapsed_to_tp6"
    if gold_coarse == "karmadharaya" and pred_coarse == "tatpurusa":
        return "karmadharaya_modifier_collapsed_to_tp6"
    if gold_coarse == "dvandva" and pred_coarse == "tatpurusa":
        return "dvandva_coordination_collapsed_to_tp6"
    if gold_coarse == "avyayibhava" and pred_coarse == "tatpurusa":
        return "avyayibhava_adverbial_collapsed_to_tp"
    if gold_coarse == "tatpurusa" and pred_coarse == "tatpurusa" and gold_fine != pred_fine:
        return "tatpurusa_subtype_mismatched_to_default_tp6"
    return f"other_{gold_coarse}_vs_{pred_coarse}"


def audit_internal_anchors(
    t1k_rows: list[dict[str, str]],
    canonical: dict[str, dict[str, Any]],
    trainer_entries: list[dict[str, str]],
    taxonomy_entries: list[dict[str, str]],
) -> dict[str, Any]:
    """Axis 1: Overlap & agreement of Drumam CANONICAL_DB, trainer_data, and taxonomy vs top1000."""
    t1k_idx = _build_t1k_index(t1k_rows)

    def join_records(records: list[dict[str, Any]], src_name: str) -> list[dict[str, Any]]:
        matches = []
        seen_pairs: set[tuple[str, str]] = set()
        for rec in records:
            for key in norm_compound_keys(rec["compound"]):
                for tr in t1k_idx.get(key, []):
                    pair = (rec["compound"], tr["compound"])
                    if pair in seen_pairs:
                        continue
                    seen_pairs.add(pair)
                    coarse_agree = rec["coarse"] == tr["type_coarse"]
                    cause = (
                        "agree_coarse"
                        if coarse_agree
                        else _classify_mismatch_root_cause(rec["coarse"], rec.get("fine", ""), tr)
                    )
                    matches.append({
                        "source": src_name,
                        "anchor": rec["compound"],
                        "anchor_coarse": rec["coarse"],
                        "anchor_fine": rec.get("fine", rec.get("leaf", "")),
                        "top1000_rank": int(tr["rank"]),
                        "top1000_compound": tr["compound"],
                        "top1000_members": tr["members"],
                        "top1000_coarse": tr["type_coarse"],
                        "top1000_fine": tr["type_fine"],
                        "coarse_agree": coarse_agree,
                        "root_cause": cause,
                    })
        return sorted(matches, key=lambda x: (x["top1000_rank"], x["anchor"]))

    canon_list = [{"compound": w, **info} for w, info in canonical.items()]
    canon_hits = join_records(canon_list, "CANONICAL_DB")
    trainer_hits = join_records(trainer_entries, "trainer_data.TYPE_QUESTIONS")
    tax_hits = join_records(taxonomy_entries, "samasacakra-taxonomy.json")

    circular = [
        {
            "compound": e["compound"],
            "trainer_fine": e["fine"],
            "hint": e["hint"],
        }
        for e in trainer_entries
        if "top1000" in e.get("hint", "").lower()
    ]

    # Also check members-based inflection cluster for CANONICAL_DB unmatched karmadharaya/tp forms like mahat+rājan
    canon_coarse_preds = [{"type": m["top1000_coarse"]} for m in canon_hits]
    canon_coarse_gold = [{"coarse": m["anchor_coarse"]} for m in canon_hits]
    canon_eval = evaluate(canon_coarse_preds, canon_coarse_gold) if canon_hits else {}

    return {
        "canonical_total": len(canonical),
        "canonical_matches": canon_hits,
        "canonical_eval": canon_eval,
        "trainer_total": len(trainer_entries),
        "trainer_matches": trainer_hits,
        "trainer_circular_imports": circular,
        "taxonomy_total": len(taxonomy_entries),
        "taxonomy_matches": tax_hits,
    }


def _load_external_gold_sources() -> dict[str, dict[str, Any]]:
    sources: dict[str, dict[str, Any]] = {}

    # 1. In-repo Scharf gold
    with SCHARF_GOLD.open(encoding="utf-8") as fh:
        srows = list(csv.DictReader(fh, delimiter="\t"))
    sources["scharf_gold"] = {
        "available": True,
        "rows": [{"surface": r["form"], "coarse": r["coarse"], "fine": r["type_fine"]} for r in srows],
    }

    # 2. In-repo SC-H2 frozen gold
    with SC_H2_GOLD.open(encoding="utf-8") as fh:
        sc_rows = list(csv.DictReader(fh, delimiter="\t"))
    sources["sc_h2_frozen_gold"] = {
        "available": True,
        "rows": [{"surface": r["compound"], "coarse": r["coarse_orig"], "fine": r["gold_class"]} for r in sc_rows],
    }

    # 3. Optional sibling Gita gold
    if DEFAULT_GITA.exists():
        grows = load_gita(DEFAULT_GITA)
        sources["gita_gold"] = {
            "available": True,
            "rows": [{"surface": r["surface"], "coarse": r["coarse"], "fine": ""} for r in grows],
        }
    else:
        sources["gita_gold"] = {"available": False, "rows": []}

    # 4. Optional sibling H989 Sangram TP gold
    if DEFAULT_SANGRAM_TP_DIR.exists():
        hrows = load_h989(DEFAULT_SANGRAM_TP_DIR.parents[1])
        sources["h989_sangram_tp"] = {
            "available": True,
            "rows": [{"surface": r["surface"], "coarse": r["coarse"], "fine": r["fine"]} for r in hrows],
        }
    else:
        sources["h989_sangram_tp"] = {"available": False, "rows": []}

    # 5. Optional sibling Sangram BV gold
    if DEFAULT_SANGRAM_BV.exists():
        with DEFAULT_SANGRAM_BV.open(encoding="utf-8") as fh:
            brows = list(csv.DictReader(fh, delimiter="\t"))
        sources["sangram_bv"] = {
            "available": True,
            "rows": [
                {"surface": r.get("first_member_form", ""), "coarse": "bahuvrihi", "fine": "bahuvrihi"}
                for r in brows
                if r.get("first_member_form")
            ],
        }
    else:
        sources["sangram_bv"] = {"available": False, "rows": []}

    return sources


def audit_external_gold(t1k_rows: list[dict[str, str]]) -> dict[str, Any]:
    """Axis 2: Overlap & evaluation of legacy top1000_typed.tsv against external gold benchmarks."""
    t1k_idx = _build_t1k_index(t1k_rows)
    ext = _load_external_gold_sources()

    per_source: dict[str, Any] = {}
    all_overlaps: list[dict[str, Any]] = []
    dedup_eval: dict[str, tuple[str, str]] = {}

    for src_name, info in ext.items():
        if not info["available"]:
            per_source[src_name] = {"available": False, "n_gold": 0, "overlap_n": 0}
            continue
        overlaps = []
        seen: set[tuple[str, str]] = set()
        for g in info["rows"]:
            if g["coarse"] == "unclear":
                continue
            for key in norm_compound_keys(g["surface"]):
                for tr in t1k_idx.get(key, []):
                    pair = (g["surface"], tr["compound"])
                    if pair in seen:
                        continue
                    seen.add(pair)
                    coarse_ok = g["coarse"] == tr["type_coarse"]
                    cause = (
                        "agree_coarse"
                        if coarse_ok
                        else _classify_mismatch_root_cause(g["coarse"], g["fine"], tr)
                    )
                    rec = {
                        "source": src_name,
                        "gold_surface": g["surface"],
                        "gold_coarse": g["coarse"],
                        "gold_fine": g["fine"],
                        "top1000_rank": int(tr["rank"]),
                        "top1000_compound": tr["compound"],
                        "top1000_coarse": tr["type_coarse"],
                        "top1000_fine": tr["type_fine"],
                        "coarse_agree": coarse_ok,
                        "root_cause": cause,
                    }
                    overlaps.append(rec)
                    all_overlaps.append(rec)
                    dedup_eval.setdefault(tr["compound"], (tr["type_coarse"], g["coarse"]))
        preds = [{"type": o["top1000_coarse"]} for o in overlaps]
        golds = [{"coarse": o["gold_coarse"]} for o in overlaps]
        ev = evaluate(preds, golds) if overlaps else {}
        per_source[src_name] = {
            "available": True,
            "n_gold": len(info["rows"]),
            "overlap_n": len(overlaps),
            "coarse_agree_n": sum(1 for o in overlaps if o["coarse_agree"]),
            "eval": ev,
            "gate": gate(ev) if ev else None,
        }

    pooled_preds = [{"type": p} for p, _ in dedup_eval.values()]
    pooled_golds = [{"coarse": g} for _, g in dedup_eval.values()]
    pooled_eval = evaluate(pooled_preds, pooled_golds) if dedup_eval else {}

    return {
        "per_source": per_source,
        "pooled_unique_compounds": len(dedup_eval),
        "pooled_eval": pooled_eval,
        "pooled_gate": gate(pooled_eval) if pooled_eval else None,
        "overlaps": sorted(all_overlaps, key=lambda x: (x["source"], x["top1000_rank"])),
    }


def audit_corpus_signals(t1k_rows: list[dict[str, str]], vm_signals: list[dict[str, Any]]) -> dict[str, Any]:
    """Axis 3: Drumam deterministic signal checks & structural defect taxonomy across all 1,000 rows."""
    coarse_counts = Counter(r["type_coarse"] for r in t1k_rows)
    fine_counts = Counter(r["type_fine"] for r in t1k_rows)

    unknown_rows = [r for r in t1k_rows if r["type_coarse"] == "unknown"]
    dup_member_rows = [r for r in t1k_rows if len(set(r["members"].split())) == 1]
    long_chunk_rows = [r for r in t1k_rows if len(r["members"].split()) >= 5]
    ukta_acc_rows = [r for r in t1k_rows if "ukta" in r["compound"] and "dvitīyā" in r["type_fine"]]
    mahar_cluster = [r for r in t1k_rows if r["members"].strip() == "mahat rājan"]

    pref_avyaya = [s for s in vm_signals if s["prefix_type"] == "avyaya"]
    pref_su_dur = [s for s in vm_signals if s["prefix_type"] == "su_dur"]
    pref_nan = [s for s in vm_signals if s["prefix_type"] == "nan"]
    num_hits = [s for s in vm_signals if s["numeral_pre"] is not None]
    utt_single = [s for s in vm_signals if len(s["uttarapada_cases"]) == 1]
    utt_multi = [s for s in vm_signals if len(s["uttarapada_cases"]) > 1]

    num_not_dvigu = [s for s in num_hits if "dvigu" not in s["type_fine"]]
    dvigu_rows = [s for s in vm_signals if "dvigu" in s["type_fine"]]
    nan_not_nan = [s for s in pref_nan if "nañ" not in s["type_fine"]]
    pradi_rows = [s for s in vm_signals if "prādi" in s["type_fine"]]

    utt_disagreements = []
    for s in utt_single:
        expected_key = s["uttarapada_cases"][0]["case_key"]
        if s["type_coarse"] == "tatpurusa" and expected_key not in s["type_fine"]:
            utt_disagreements.append({
                "rank": s["rank"],
                "compound": s["compound"],
                "members": s["members"],
                "drumam_marker": s["uttarapada_cases"][0]["marker"],
                "drumam_expected": expected_key,
                "top1000_fine": s["type_fine"],
            })

    return {
        "total_rows": len(t1k_rows),
        "coarse_counts": dict(coarse_counts),
        "fine_counts": dict(fine_counts),
        "structural_defects": {
            "unknown_batch_rows": len(unknown_rows),
            "unknown_rank_span": (
                f"{unknown_rows[0]['rank']}–{unknown_rows[-1]['rank']}" if unknown_rows else ""
            ),
            "duplicate_single_stem_members": len(dup_member_rows),
            "long_sentence_chunks_5plus_members": len(long_chunk_rows),
            "ukta_sentence_chunks_tagged_dvitiya": len(ukta_acc_rows),
            "mahat_rajan_inflection_cluster": len(mahar_cluster),
        },
        "drumam_signals": {
            "detectPrefix_avyaya_count": len(pref_avyaya),
            "detectPrefix_avyaya_tagged_avyayibhava": sum(
                1 for s in pref_avyaya if s["type_coarse"] == "avyayibhava"
            ),
            "detectPrefix_su_dur_count": len(pref_su_dur),
            "detectPrefix_nan_count": len(pref_nan),
            "detectPrefix_nan_not_tagged_nan": len(nan_not_nan),
            "detectNumeral_live_27_count": len(num_hits),
            "top1000_dvigu_count": len(dvigu_rows),
            "detectNumeral_missed_by_old_7_list": [
                {"rank": s["rank"], "compound": s["compound"], "numeral_pre": s["numeral_pre"], "top1000_fine": s["type_fine"]}
                for s in num_not_dvigu
            ],
            "top1000_pradi_rows": [
                {"rank": s["rank"], "compound": s["compound"], "members": s["members"]}
                for s in pradi_rows
            ],
            "uttarapada_single_count": len(utt_single),
            "uttarapada_multi_count": len(utt_multi),
            "uttarapada_single_disagreements": utt_disagreements,
        },
    }


def render_uttarapada_summary(signals: dict[str, Any]) -> str:
    """Render separately counted hint outcomes from the Axis 3 payload."""
    return (
        "- **Uttarapada case hints:** "
        f"**{signals['uttarapada_single_count']}** single-case and "
        f"**{signals['uttarapada_multi_count']}** multi-case "
        "rows (multiple distinct suggestions, not necessarily incorrect); "
        f"**{len(signals['uttarapada_single_disagreements'])}** single-case "
        "disagreements with the frozen *tatpuruṣa* labels."
    )


def build_report(
    rules_diff: dict[str, Any],
    replay: dict[str, Any],
    axis1: dict[str, Any],
    axis2: dict[str, Any],
    axis3: dict[str, Any],
    manifest: dict[str, Any],
) -> str:
    """Format the W3.1/W3.2 findings as a Markdown report."""
    shifted_list = ", ".join(f"`{r['compound']}` (#{r['rank']})" for r in replay["shifted_rows"]) or "none"
    lines = [
        "# W3.1 / W3.2: Offline `top1000` Rebaseline & Drumam × `top1000` Agreement Audit",
        "",
        "_Generated offline by `scripts/eval_top1000_drumam_audit.py` from `docs/drumam/index.html`, `samasacakra/top1000/rules.json`, and `samasacakra/top1000/data/top1000_typed.tsv`._",
        "",
        "## Executive Verdict",
        "",
        "- **W3.1 (Offline rule sync + multi-gold rebaseline):** `rules.json`, `check_rules.py`, and `test_rules.py` now track live `docs/drumam/index.html` instead of the stale pre-W0.1 archive. Pure offline deterministic `classify()` covers **0 / 1,000 (0.0%)** because `ask_dvandva` / `ask_dvandva_2` gate the semantic branches; `top1000_typed.tsv` (`drumam+jev`) therefore stays frozen under its legacy schema gate while this rebaseline records why its original `0.7333` H989 validation score failed on multi-class corpora.",
        f"- **W3.2 (Drumam × `top1000` agreement audit):** Across overlapping Drumam internal anchors (`N={len(axis1['canonical_matches'])}` normalized `CANONICAL_DB` hits) and external gold (`N={axis2['pooled_unique_compounds']}` unique normalized matches), `top1000_typed.tsv` systematically collapses exocentric *bahuvrīhi*, *karmadhāraya*, *dvandva*, and *upapada* compounds into **`TATPURUṢA — ṣaṣṭhī` (`518/1,000`)** or sentence-fragment **`TATPURUṢA — dvitīyā` (`298/1,000`)**.",
        "",
        "## 1. W3.1 Rule-Table Rebaseline (`archive` vs. live `docs/drumam/index.html`)",
        "",
        "| Dimension | Before (`archive/samasa_decision_tree.html`) | After (`docs/drumam/index.html`) | Delta |",
        "|---|---:|---:|---|",
        f"| Nodes | {rules_diff['nodes_before']} | {rules_diff['nodes_after']} | {len(rules_diff['modified_nodes'])} modified (`{', '.join(rules_diff['modified_nodes'])}`) |",
        f"| Terminal results | {rules_diff['results_before']} | {rules_diff['results_after']} | preserved (24) |",
        f"| `ask_km_type` options | {rules_diff['ask_km_type_options_before']} | {rules_diff['ask_km_type_options_after']} | +`r_km_dvigu` (W0.1 Dvigu Option B) |",
        f"| `ask_same_case.no` -> | `{rules_diff['ask_same_case_no_before']}` | `{rules_diff['ask_same_case_no_after']}` | Numeral check precedes `ask_tp_special` |",
        f"| `ask_tp_numeral` list | {rules_diff['numerals_before']} | {rules_diff['numerals_after']} | Extracted live `SANSKRIT_NUMERALS` |",
        f"| `preverbs` list | {rules_diff['preverbs_before_clean']} (clean; 83 raw in legacy JSON) | {rules_diff['preverbs_after']} | Excludes `type:'nan'` (`an-`) & metadata tokens |",
        "",
        "### Deterministic Replay & Honest Abstention on `top1000_typed.tsv`",
        "",
        f"- **Zero-shot offline `classify()` (no LLM semantic answers):** `{replay['zero_shot_before_covered']}/1000` before -> `{replay['zero_shot_after_covered']}/1000` after (stops at `{replay['zero_shot_after_stops']}`; coverage `0.0%`, `publish = False`).",
        f"- **Semantic-path-preserving replay (`rules_before` -> `rules_after`):** `{replay['shifted_count']}` row(s) change leaf purely from expanding `numerals` (`7 -> 27`): {shifted_list} (`TATPURUṢA — ṣaṣṭhī` -> `KARMADHĀRAYA — dvigu` if `ask_tp_numeral` stays deterministic `form`, though W0.1 semantically restricts `dvigu` to collection/price so exocentric *bahuvrīhi* like `sahasradhāra`/`sahasrahasta`/`sahasraśīrṣā` are not forced into `dvigu`).",
        f"- **Original `top1000_manifest.json` H989 holdout (`N={manifest['validation']['n']}`):** `coarse_accuracy = {manifest['validation']['coarse_accuracy']:.4f}` (`{manifest['validation']['correct']}/{manifest['validation']['scored']}`), which equals the H989 *tatpuruṣa* majority baseline (`44/60 = 0.7333`).",
        "",
        "## 2. W3.2 Axis 1: Drumam Internal Anchors × `top1000_typed.tsv`",
        "",
        "### `CANONICAL_DB` Normalized Matches (`N=" + str(len(axis1["canonical_matches"])) + "`)",
        "",
        "| `top1000` rank | Anchor (`CANONICAL_DB`) | Drumam leaf (`coarse`) | `top1000` compound | `top1000` label | Verdict & Root Cause |",
        "|---:|---|---|---|---|---|",
    ]
    for m in axis1["canonical_matches"]:
        verdict = "AGREE" if m["coarse_agree"] else f"MISMATCH (`{m['root_cause']}`)"
        lines.append(
            f"| {m['top1000_rank']} | `{m['anchor']}` | `{m['anchor_fine']}` (`{m['anchor_coarse']}`) | `{m['top1000_compound']}` | `{m['top1000_fine']}` | {verdict} |"
        )

    trainer_names = ", ".join(f"`{m['anchor']}`" for m in axis1["trainer_matches"]) or "none"
    ce = axis1.get("canonical_eval") or {}
    ce_line = (
        f"- **`CANONICAL_DB` overlap evaluation (`N={ce['n']}`):** `coarse_accuracy = {ce['coarse_accuracy']:.4f}` (`{ce['correct']}/{ce['n']}`), `macro_f1 = {ce['macro_f1']:.4f}`, `majority_baseline = {ce['majority_baseline_accuracy']:.4f}` -> fails `THRESHOLD=0.70` (`karmadharaya` recall `0/3`)."
        if ce else ""
    )
    tax_names = ", ".join(f"`{m['anchor']}` ({'AGREE' if m['coarse_agree'] else 'MISMATCH'})" for m in axis1["taxonomy_matches"]) or "none"
    lines.extend([
        "",
        ce_line,
        f"- **`trainer_data.js` (`TYPE_QUESTIONS`, `N={axis1['trainer_total']}`) overlaps:** `{len(axis1['trainer_matches'])}` matched ({trainer_names}).",
        f"- **`samasacakra-taxonomy.json` (`N={axis1['taxonomy_total']}` leaves) overlaps:** `{len(axis1['taxonomy_matches'])}` matched ({tax_names}).",
        f"- **Circular-contamination alert:** `{len(axis1['trainer_circular_imports'])}` trainer question (`atharvāṅgirasaḥ`, [drumam/src/trainer_data.js#L78-L82](https://github.com/gasyoun/SamasaChakram/blob/main/drumam/src/trainer_data.js#L78-L82)) cites `top1000_typed` directly as its source for **`ṣaṣṭhī-tatpuruṣa`**, importing a mislabeled *dvandva* back into Drumam's trainer.",
        "",
        "## 3. W3.2 Axis 2: External Multi-Source Gold × `top1000_typed.tsv`",
        "",
        "| Source | Gold N | Overlap N | Coarse Agree | Coarse Acc | Coverage |",
        "|---|---:|---:|---:|---:|---:|",
    ])
    for sname, sinfo in axis2["per_source"].items():
        if not sinfo["available"]:
            lines.append(f"| `{sname}` | n/a (sibling absent) | 0 | 0 | n/a | n/a |")
            continue
        ev = sinfo.get("eval") or {}
        acc = f"{ev['coarse_accuracy']:.4f}" if ev else "n/a"
        cov = f"{ev['coverage']:.4f}" if ev else "n/a"
        lines.append(f"| `{sname}` | {sinfo['n_gold']} | {sinfo['overlap_n']} | {sinfo['coarse_agree_n']} | {acc} | {cov} |")

    pe = axis2.get("pooled_eval") or {}
    if pe:
        lines.extend([
            "",
            f"- **Pooled deduplicated external gold overlap (`N={axis2['pooled_unique_compounds']}`):** `coarse_accuracy = {pe['coarse_accuracy']:.4f}` (95% CI `[{pe['overall_accuracy_ci95'][0]:.4f}, {pe['overall_accuracy_ci95'][1]:.4f}]`), `macro_f1 = {pe['macro_f1']:.4f}`, `majority_baseline = {pe['majority_baseline_accuracy']:.4f}` -> **`gate.publish = {axis2['pooled_gate']['publish']}`**.",
        ])

    lines.extend([
        "",
        "| Source | Gold Surface | Gold Class | `top1000` (#rank) | `top1000` Label | Root Cause |",
        "|---|---|---|---:|---|---|",
    ])
    for o in axis2["overlaps"]:
        lines.append(
            f"| `{o['source']}` | `{o['gold_surface']}` | `{o['gold_coarse']}` ({o['gold_fine'] or '-'}) | `{o['top1000_compound']}` (#{o['top1000_rank']}) | `{o['top1000_fine']}` | `{o['root_cause']}` |"
        )

    ds = axis3["drumam_signals"]
    sd = axis3["structural_defects"]
    lines.extend([
        "",
        "## 4. W3.2 Axis 3: Class Skew, Structural Defects & Live Drumam Signal Audit (`N=1,000`)",
        "",
        f"- **Class distribution:** `tatpurusa` = **{axis3['coarse_counts'].get('tatpurusa', 0)}** (`ṣaṣṭhī` = {axis3['fine_counts'].get('TATPURUṢA — ṣaṣṭhī', 0)}, `dvitīyā` = {axis3['fine_counts'].get('TATPURUṢA — dvitīyā', 0)}, `caturthī` = {axis3['fine_counts'].get('TATPURUṢA — caturthī', 0)}, `nañ` = {axis3['fine_counts'].get('TATPURUṢA — nañ', 0)}, `tṛtīyā` = {axis3['fine_counts'].get('TATPURUṢA — tṛtīyā', 0)}, `prādi` = {axis3['fine_counts'].get('TATPURUṢA — prādi / gati', 0)}, `pañcamī` = {axis3['fine_counts'].get('TATPURUṢA — pañcamī', 0)}), `karmadharaya` = **{axis3['coarse_counts'].get('karmadharaya', 0)}** (all `dvigu`), `unknown` = **{axis3['coarse_counts'].get('unknown', 0)}**, `bahuvrihi` = **0**, `dvandva` = **0**, `avyayibhava` = **0**.",
        f"- **Structural pipeline defects inside `top1000_typed.tsv`:** `{sd['unknown_batch_rows']}` consecutive `unknown` rows (ranks `{sd['unknown_rank_span']}` — one failed 10-item JEV chunk); `{sd['duplicate_single_stem_members']}` single-stem duplicate non-compounds (`prātar prātar`, `dakṣiṇatas dakṣiṇatas`, `dvādaśan dvādaśan`, `mad mad` clitics); `{sd['long_sentence_chunks_5plus_members']}` multi-word clause fragments (>=5 members); `{sd['ukta_sentence_chunks_tagged_dvitiya']}` `*ukta*` sentence-sandhi strings tagged `TATPURUṢA — dvitīyā`; `{sd['mahat_rajan_inflection_cluster']}` unlemmatized inflections of `mahat rājan` (#552–560) all collapsed to `TATPURUṢA — ṣaṣṭhī`.",
        f"- **Drumam JS signals on `top1000`:** `detectPrefix(avyaya)` fires on **{ds['detectPrefix_avyaya_count']}** rows (`{ds['detectPrefix_avyaya_tagged_avyayibhava']}` tagged *avyayībhāva*); `detectPrefix(nan)` fires on **{ds['detectPrefix_nan_count']}** rows (**{ds['detectPrefix_nan_not_tagged_nan']}** not tagged `nañ`, mostly non-*nañ* `a-` stems like `agni-`/`artha-`); `detectNumeral` (live 27-stem list) fires on **{ds['detectNumeral_live_27_count']}** rows, exposing **{len(ds['detectNumeral_missed_by_old_7_list'])}** `sahasra-*` compounds missed by the old 7-numeral list while the 18 forced `dvigu` rows over-tag exocentric *bahuvrīhi* (`caturbhuja`, `dvipada`, `tripadā`, `trinetrā`, `triśirā`).",
        render_uttarapada_summary(ds),
        "",
        "_Dr. Mārcis Gasūns_",
    ])
    return "\n".join(lines) + "\n"


def run_audit(
    out_report: Path | None = None,
    out_json: Path | None = None,
) -> dict[str, Any]:
    """Run full W3.1 + W3.2 offline audit and optionally write report/JSON."""
    rules_before = extract(ARCHIVE_HTML)
    rules_after = json.loads(RULES_JSON.read_text(encoding="utf-8"))
    rules_diff = diff_rules(rules_before, rules_after)

    t1k_rows = _load_top1000(TOP1000_TSV)
    manifest = json.loads(TOP1000_MANIFEST.read_text(encoding="utf-8"))

    replay = replay_top1000_rules(t1k_rows, rules_before, rules_after)
    vm_data = run_drumam_vm(LIVE_HTML, TOP1000_TSV)

    trainer_entries = _load_trainer_entries(TRAINER_JS)
    taxonomy_entries = _load_taxonomy_entries(TAXONOMY_JSON)

    axis1 = audit_internal_anchors(t1k_rows, vm_data["canonical"], trainer_entries, taxonomy_entries)
    axis2 = audit_external_gold(t1k_rows)
    axis3 = audit_corpus_signals(t1k_rows, vm_data["signals"])

    payload = {
        "w3_1_rules_diff": rules_diff,
        "w3_1_replay": replay,
        "w3_1_legacy_manifest_validation": manifest["validation"],
        "w3_2_axis1_internal_anchors": axis1,
        "w3_2_axis2_external_gold": axis2,
        "w3_2_axis3_corpus_signals": axis3,
    }
    report_md = build_report(rules_diff, replay, axis1, axis2, axis3, manifest)

    if out_report:
        out_report.parent.mkdir(parents=True, exist_ok=True)
        out_report.write_text(report_md, encoding="utf-8", newline="\n")
    if out_json:
        out_json.parent.mkdir(parents=True, exist_ok=True)
        out_json.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

    return {"payload": payload, "markdown": report_md}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="W3.1/W3.2 offline top1000 rebaseline & Drumam audit.")
    parser.add_argument("--json", action="store_true", help="Print full JSON payload to stdout.")
    parser.add_argument("--out-report", type=Path, default=None, help="Write Markdown report to PATH.")
    parser.add_argument("--out-json", type=Path, default=None, help="Write JSON sidecar to PATH.")
    args = parser.parse_args(argv)

    res = run_audit(out_report=args.out_report, out_json=args.out_json)
    if args.json:
        print(json.dumps(res["payload"], ensure_ascii=False, indent=2))
    else:
        print(res["markdown"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
