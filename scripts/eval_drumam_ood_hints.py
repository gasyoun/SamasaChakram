#!/usr/bin/env python3
"""Evaluate Drumam getAutoSuggestion() and W12_MW_LEXICON on OOD compounds.

Why this script exists:
  scripts/build_w12_mw_lexicon.py extracts MW `ind`/`pos` tags ONLY for the
  204 words in CANONICAL_DB and 239 stems in KNOWN_SPLITS, and
  scripts/hint_coverage_dashboard.mjs measures coverage on those same 204
  in-sample words (71.0%, 0 harmful). This script measures Drumam's REAL
  out-of-distribution hint coverage, agreement, ambiguity, and harm rate on
  unseen cross-genre compounds from samasacakra/top1000/data/sc_h2_frozen_gold.tsv
  (zero CANONICAL_DB overlap) across the 3 binary nodes whose truth follows
  unambiguously from `gold_class` (`tatpurusa` vs `bahuvrihi`):
    - ask_bv_role  : 'no' for tatpurusa, 'yes' for bahuvrihi
    - check_avyayi : 'no' for all binary TP/KD and BV compounds
    - ask_dvandva  : 'no' for all binary TP/KD and BV compounds

Stdlib + Node only (100% offline/deterministic).
"""

from __future__ import annotations

import argparse
import csv
import json
import subprocess
import sys
from pathlib import Path

try:
    from scripts._stats import wilson_ci
except ModuleNotFoundError:  # pragma: no cover
    from _stats import wilson_ci

ROOT = Path(__file__).resolve().parent.parent
DRUMAM_HTML = ROOT / "docs" / "drumam" / "index.html"
OOD_GOLD = ROOT / "samasacakra" / "top1000" / "data" / "sc_h2_frozen_gold.tsv"
DEFAULT_REPORT = ROOT / "reports" / "DRUMAM_OOD_HINT_EVAL_23-12-2026.md"
DEFAULT_JSON = ROOT / "reports" / "drumam_ood_hint_eval_2026-12-23.json"

TARGET_NODES = ("ask_bv_role", "check_avyayi", "ask_dvandva")


def load_ood_items(gold_path: Path = OOD_GOLD) -> list[dict[str, str]]:
    with gold_path.open("r", encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def run_node_probe(items: list[dict[str, str]], html_path: Path = DRUMAM_HTML) -> dict:
    """Execute docs/drumam/index.html scripts in Node vm and query OOD hints."""
    js_driver = r"""
const fs = require('node:fs');
const vm = require('node:vm');
const htmlPath = process.argv[1];
const items = JSON.parse(fs.readFileSync(0, 'utf8'));
const html = fs.readFileSync(htmlPath, 'utf8');
const scripts = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map((m) => m[1]).join('\n');
const noopEl = () => ({
  classList: { add() {}, remove() {}, toggle() {} },
  style: {},
  addEventListener() {},
  innerHTML: '',
  textContent: '',
  value: '',
});
const ctx = {
  window: {},
  document: {
    getElementById: noopEl,
    querySelector: noopEl,
    querySelectorAll: () => [],
    createElement: noopEl,
    addEventListener() {},
    activeElement: null,
  },
  localStorage: { getItem: () => null, setItem() {} },
  location: { href: 'https://example.test/', search: '' },
  history: { replaceState() {} },
  navigator: { language: 'ru' },
  L: (ru) => ru,
  URL,
  URLSearchParams,
  Date,
  Math,
  JSON,
  Set,
  Object,
  Array,
  String,
  Number,
  Boolean,
  RegExp,
  console,
  setTimeout: () => 0,
  clearTimeout() {},
};
vm.runInNewContext(scripts, ctx);

const canonKeys = new Set([
  ...Object.keys(ctx.CANONICAL_DB || {}).map((k) => k.toLowerCase()),
  ...Object.keys(ctx.CANONICAL_DB_EDITORIAL || {}).map((k) => k.toLowerCase()),
]);
// W12_MW_LEXICON and KNOWN_SPLITS may be declared with const/let (lexical scope
// in vm); read them from inside the vm context rather than via ctx properties.
const lexMeta = vm.runInNewContext(
  `({
    ind: (typeof W12_MW_LEXICON !== 'undefined' && W12_MW_LEXICON.ind) || {},
    pos: (typeof W12_MW_LEXICON !== 'undefined' && W12_MW_LEXICON.pos) || {},
    ks: (typeof KNOWN_SPLITS !== 'undefined' && KNOWN_SPLITS) || {},
  })`,
  ctx,
);
const w12Ind = lexMeta.ind;
const w12Pos = lexMeta.pos;
const knownSplits = lexMeta.ks;

const results = items.map((row) => {
  const surface = row.compound.replace(/-/g, '').trim().toLowerCase();
  const inCanon = canonKeys.has(surface);
  const inKnownSplit = Boolean(knownSplits[surface]);
  const s1 = (row.stem1 || '').trim().toLowerCase();
  const s2 = (row.stem2 || '').trim().toLowerCase();
  const hints = {};
  for (const node of ['ask_bv_role', 'check_avyayi', 'ask_dvandva']) {
    const sug = ctx.getAutoSuggestion(node, surface);
    hints[node] = sug ? { suggest: sug.suggest || 'other', certainty: sug.certainty || '' } : null;
  }
  return {
    id: row.id,
    source: row.source,
    compound: row.compound,
    surface,
    gold_class: row.gold_class,
    in_canon: inCanon,
    in_known_splits: inKnownSplit,
    w12_ind_hit: Boolean(w12Ind[surface]),
    w12_stem1_hit: Boolean(w12Pos[s1]),
    w12_stem2_hit: Boolean(w12Pos[s2]),
    hints,
  };
});

process.stdout.write(JSON.stringify({
  canon_size: canonKeys.size,
  w12_ind_size: Object.keys(w12Ind).length,
  w12_pos_size: Object.keys(w12Pos).length,
  results,
}));
"""
    proc = subprocess.run(
        ["node", "-e", js_driver, str(html_path)],
        input=json.dumps(items, ensure_ascii=False),
        text=True,
        encoding="utf-8",
        capture_output=True,
        check=True,
    )
    return json.loads(proc.stdout)


def evaluate(gold_path: Path = OOD_GOLD, html_path: Path = DRUMAM_HTML) -> dict:
    items = load_ood_items(gold_path)
    raw = run_node_probe(items, html_path=html_path)
    rows = raw["results"]
    overlaps = [r for r in rows if r["in_canon"]]
    ood = [r for r in rows if not r["in_canon"]]

    by_node: dict[str, dict] = {}
    harm_examples: list[dict] = []
    tot_n = tot_hinted = tot_agree = tot_ambig = tot_harm = tot_other = tot_none = 0

    for node in TARGET_NODES:
        n = hinted = agree = ambig = harm = other = none = 0
        for r in ood:
            n += 1
            expected = (
                ("yes" if r["gold_class"] == "bahuvrihi" else "no")
                if node == "ask_bv_role"
                else "no"
            )
            h = r["hints"][node]
            if h is None:
                none += 1
                continue
            hinted += 1
            sug = h["suggest"]
            if sug == "ambiguous":
                ambig += 1
            elif sug == expected:
                agree += 1
            elif sug in ("yes", "no"):
                harm += 1
                harm_examples.append({
                    "node": node,
                    "id": r["id"],
                    "compound": r["compound"],
                    "gold_class": r["gold_class"],
                    "expected": expected,
                    "suggested": sug,
                })
            else:
                other += 1
        by_node[node] = {
            "n": n,
            "hinted": hinted,
            "cov": round(hinted / n, 4) if n else 0.0,
            "cov_ci95": list(wilson_ci(hinted, n)),
            "agree": agree,
            "ambiguous": ambig,
            "harmful": harm,
            "harm_rate": round(harm / n, 4) if n else 0.0,
            "harm_ci95": list(wilson_ci(harm, n)),
            "harm_among_hinted": round(harm / hinted, 4) if hinted else 0.0,
            "other": other,
            "no_suggestion": none,
        }
        tot_n += n
        tot_hinted += hinted
        tot_agree += agree
        tot_ambig += ambig
        tot_harm += harm
        tot_other += other
        tot_none += none

    stem1_hits = sum(1 for r in ood if r["w12_stem1_hit"])
    stem2_hits = sum(1 for r in ood if r["w12_stem2_hit"])
    both_stem_hits = sum(1 for r in ood if r["w12_stem1_hit"] and r["w12_stem2_hit"])
    known_split_hits = sum(1 for r in ood if r["in_known_splits"])
    w12_ind_hits = sum(1 for r in ood if r["w12_ind_hit"])

    return {
        "source_gold": str(gold_path.relative_to(ROOT)).replace("\\", "/"),
        "n_gold_total": len(rows),
        "n_canon_overlap": len(overlaps),
        "overlap_ids": [r["id"] for r in overlaps],
        "n_ood": len(ood),
        "n_ood_tp": sum(1 for r in ood if r["gold_class"] != "bahuvrihi"),
        "n_ood_bv": sum(1 for r in ood if r["gold_class"] == "bahuvrihi"),
        "canon_size": raw["canon_size"],
        "w12_lexicon": {
            "ind_entries": raw["w12_ind_size"],
            "pos_entries": raw["w12_pos_size"],
            "ood_ind_hits": w12_ind_hits,
            "ood_known_splits_hits": known_split_hits,
            "ood_stem1_hits": stem1_hits,
            "ood_stem2_hits": stem2_hits,
            "ood_both_stems_hits": both_stem_hits,
        },
        "by_node": by_node,
        "total": {
            "n_checks": tot_n,
            "hinted": tot_hinted,
            "cov": round(tot_hinted / tot_n, 4) if tot_n else 0.0,
            "cov_ci95": list(wilson_ci(tot_hinted, tot_n)),
            "agree": tot_agree,
            "ambiguous": tot_ambig,
            "harmful": tot_harm,
            "harm_rate": round(tot_harm / tot_n, 4) if tot_n else 0.0,
            "harm_ci95": list(wilson_ci(tot_harm, tot_n)),
            "harm_among_hinted": round(tot_harm / tot_hinted, 4) if tot_hinted else 0.0,
            "other": tot_other,
            "no_suggestion": tot_none,
        },
        "harm_examples": harm_examples,
    }


def render_markdown(res: dict) -> str:
    w = res["w12_lexicon"]
    tot = res["total"]
    lines = [
        "# Drumam OOD Hint-Coverage & Harm Evaluation",
        "",
        f"_Generated: 23-12-2026 via `scripts/eval_drumam_ood_hints.py` from `docs/drumam/index.html` vs `{res['source_gold']}`_",
        "",
        "## Why this separates in-sample from OOD",
        "",
        f"`scripts/build_w12_mw_lexicon.py` extracts Monier-Williams tags strictly for the `{res['canon_size']}` words in `CANONICAL_DB` / `CANONICAL_DB_EDITORIAL` (`{w['ind_entries']}` `ind` entries) and `KNOWN_SPLITS` stems (`{w['pos_entries']}` `pos` entries). Therefore the headline `71.0%` coverage / `0` harmful figure (`reports/DRUMAM_HINT_COVERAGE_23-12-2026.md`) is **in-sample** on those same `{res['canon_size']}` words.",
        "",
        f"Testing on `{res['source_gold']}` (`N={res['n_gold_total']}`, `{res['n_canon_overlap']}` `CANONICAL_DB` overlaps excluded → **`N={res['n_ood']}` strictly unseen compounds**: `{res['n_ood_tp']}` TP/KD, `{res['n_ood_bv']}` BV) across the 3 binary nodes whose truth follows unambiguously from `gold_class` (`{tot['n_checks']}` compound×node checks):",
        "",
        "## Per-Node OOD Results (95% Wilson CIs)",
        "",
        "| Node | N | Hinted | Cov [95% CI] | Agree | Ambig | Harmful | Harm / N [95% CI] | No Suggestion |",
        "|---|---:|---:|---|---:|---:|---:|---|---:|",
    ]
    for node in TARGET_NODES:
        b = res["by_node"][node]
        lines.append(
            f"| `{node}` | {b['n']} | {b['hinted']} | {b['cov']:.1%} [{b['cov_ci95'][0]:.3f}, {b['cov_ci95'][1]:.3f}] "
            f"| {b['agree']} | {b['ambiguous']} | {b['harmful']} | {b['harm_rate']:.1%} [{b['harm_ci95'][0]:.3f}, {b['harm_ci95'][1]:.3f}] | {b['no_suggestion']} |"
        )
    lines.append(
        f"| **Total** | **{tot['n_checks']}** | **{tot['hinted']}** | **{tot['cov']:.1%} [{tot['cov_ci95'][0]:.3f}, {tot['cov_ci95'][1]:.3f}]** "
        f"| **{tot['agree']}** | **{tot['ambiguous']}** | **{tot['harmful']}** | **{tot['harm_rate']:.1%} [{tot['harm_ci95'][0]:.3f}, {tot['harm_ci95'][1]:.3f}]** | **{tot['no_suggestion']}** |"
    )
    lines.extend([
        "",
        "## `W12_MW_LEXICON` & `KNOWN_SPLITS` Generalization on OOD Compounds",
        "",
        f"- Exact `KNOWN_SPLITS` hits: **`{w['ood_known_splits_hits']}/{res['n_ood']}`**",
        f"- `W12_MW_LEXICON.ind` hits: **`{w['ood_ind_hits']}/{res['n_ood']}`**",
        f"- `W12_MW_LEXICON.pos` hits: stem1 `{w['ood_stem1_hits']}/{res['n_ood']}`, stem2 `{w['ood_stem2_hits']}/{res['n_ood']}`, both stems **`{w['ood_both_stems_hits']}/{res['n_ood']}`**",
        "",
        "## Harmful Hint Examples (OOD)",
        "",
    ])
    if res["harm_examples"]:
        lines.append("| Node | ID | Compound | Gold Class | Expected | Suggested |")
        lines.append("|---|---|---|---|---|---|")
        for ex in res["harm_examples"]:
            lines.append(
                f"| `{ex['node']}` | `{ex['id']}` | `{ex['compound']}` | `{ex['gold_class']}` | `{ex['expected']}` | `{ex['suggested']}` |"
            )
    else:
        lines.append("Zero harmful binary hints observed on these `N=" + str(res["n_ood"]) + "` unseen compounds across `ask_bv_role`, `check_avyayi`, and `ask_dvandva` (upper 95% Wilson bound: `" + f"{tot['harm_ci95'][1]:.3f}" + "` per check).")
    if res["overlap_ids"]:
        lines.extend(["", f"_Excluded `CANONICAL_DB` overlaps ({res['n_canon_overlap']}): {', '.join(f'`{i}`' for i in res['overlap_ids'])}._"])
    lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--gold", type=Path, default=OOD_GOLD)
    ap.add_argument("--write", action="store_true", help="Write markdown report + JSON sidecar.")
    ap.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    ap.add_argument("--json-out", type=Path, default=DEFAULT_JSON)
    args = ap.parse_args(argv)

    res = evaluate(args.gold)
    md = render_markdown(res)
    if args.write:
        args.report.write_text(md, encoding="utf-8", newline="\n")
        args.json_out.write_text(json.dumps(res, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    sys.stdout.write(md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
