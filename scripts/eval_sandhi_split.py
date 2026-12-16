#!/usr/bin/env python3
"""Compound-boundary (sandhi-split) segmentation eval for SC-H7.

Supports two complementary evaluation surfaces:
  1. Legacy/Gate-2 committed manifest mode (no args or `--baseline uniform2`):
     Scores hyphenated `source_text` in `teaching-pack/example_pack_manifest.json`
     for deterministic CI regression parity (`uniform2` non-oracle controller).
  2. Re-scoped true-surface sandhi mode (`--bench`, or `--dcs-conllu`):
     Evaluates unsplit, sandhied compound surface forms (`m=2`, `m=3`, `m>=4`)
     against gold unsandhied member sequences from `dcs-conllu` across:
       - `uniform2`: midpoint split on the surface string
       - `drumam_once`: in-house `splitCompound()` binary heuristic (`drumam/src/drumam.js`)
       - `drumam_rec`: greedy recursive `splitCompound()` up to depth 8
       - `dharmamitra_e2e` / `dharmamitra_valid`: external DharmaMitra ByT5 (`unsandhied`)
         from a committed snapshot JSON (offline/reproducible in CI).
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import subprocess
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = REPO_ROOT / "teaching-pack" / "example_pack_manifest.json"
DEFAULT_BENCH_PATH = REPO_ROOT / "samasacakra" / "top1000" / "data" / "sc_h7_dcs_sandhi_bench.tsv"
DEFAULT_SNAPSHOT_PATH = REPO_ROOT / "samasacakra" / "top1000" / "data" / "sc_h7_dharmamitra_snapshot.json"
DRUMAM_JS_PATH = REPO_ROOT / "drumam" / "src" / "drumam.js"

_JUNK_RE = re.compile(r"[+/0-9]")


def _f05(p: float, r: float) -> float:
    denom = 0.25 * p + r
    return (1.25 * p * r / denom) if denom > 0 else 0.0


def _gold_boundaries(source_text: str) -> tuple[int, set[int]]:
    """Return (member_count, set_of_split_char_offsets) from hyphenated source_text."""
    clean = re.sub(r"\s*\(.*?\)\s*", "", source_text).strip().rstrip("-")
    parts = [p for p in clean.split("-") if p]
    offsets: set[int] = set()
    pos = 0
    for part in parts[:-1]:
        pos += len(part)
        offsets.add(pos)
    return len(parts), offsets


def _load_dcs_conllu(path: Path, limit: int) -> list[dict]:
    """Extract pure compound tokens (all non-final members carry Case=Cpd) from CoNLL-U."""
    files = [path] if path.is_file() else sorted(path.rglob("*.conllu"))
    items: list[dict] = []
    for f in files:
        lines = f.read_text(encoding="utf-8").splitlines()
        i = 0
        while i < len(lines) and len(items) < limit:
            line = lines[i]
            if line and not line.startswith("#"):
                cols = line.split("\t")
                if len(cols) >= 6 and "-" in cols[0]:
                    start, end = (int(x) for x in cols[0].split("-", 1))
                    span_len = end - start + 1
                    if span_len >= 2 and i + span_len < len(lines):
                        mem = [lines[i + j].split("\t") for j in range(1, span_len + 1)]
                        if (
                            all(len(m) >= 6 for m in mem)
                            and all("Case=Cpd" in m[5] for m in mem[:-1])
                            and "Case=Cpd" not in mem[-1][5]
                        ):
                            surf = cols[1].strip()
                            members = [m[1].strip() for m in mem]
                            items.append({
                                "id": f"{f.stem}:{cols[0]}:{surf}",
                                "file": f.name,
                                "m_count": span_len,
                                "surface": surf,
                                "gold_members": members,
                                "source_text": "-".join(members),
                            })
                    i += span_len + 1
                    continue
            i += 1
        if len(items) >= limit:
            break
    return items


def load_sandhi_bench(bench_path: Path = DEFAULT_BENCH_PATH) -> list[dict]:
    """Load frozen SC-H7 sandhied compound benchmark TSV."""
    items: list[dict] = []
    with bench_path.open("r", encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh, delimiter="\t")
        for row in reader:
            members = [m.strip() for m in row["gold_members"].split("|") if m.strip()]
            items.append({
                "id": row["id"],
                "file": row["file"],
                "m_count": int(row["m_count"]),
                "surface": row["surface"].strip(),
                "gold_members": members,
            })
    return items


def parse_dharmamitra_raw(raw: str | None) -> tuple[list[str], bool]:
    """Parse DharmaMitra `unsandhied` output and reject truncated/junk responses.

    Returns (tokens, is_valid). Invalid responses (empty underscores, digits/tags,
    or stray single-char tokens other than privative `a`) yield ([], False).
    """
    tokens = [t for t in (raw or "").replace("_", " ").split() if t]
    if not tokens:
        return [], False
    for tok in tokens:
        if _JUNK_RE.search(tok):
            return [], False
        if any("A" <= ch <= "Z" for ch in tok):
            return [], False
        if len(tok) <= 1 and tok.lower() != "a":
            return [], False
    return tokens, True


def run_drumam_split_compound(
    surfaces: list[str], drumam_js_path: Path = DRUMAM_JS_PATH
) -> dict[str, dict[str, list[str]]]:
    """Invoke `splitCompound()` from `drumam/src/drumam.js` cleanly via Node.

    Uses only `FIRST_MEMBERS` + `splitCompound()` (no `KNOWN_SPLITS` /
    `ATTESTED_SPLITS` lookup) so there is zero dictionary-table leakage.
    """
    node_script = r"""
const fs = require('fs');
const jsPath = process.argv[1];
const js = fs.readFileSync(jsPath, 'utf8');
const fmMatch = js.match(/var FIRST_MEMBERS_LIST = \[.*?\];\s*var FIRST_MEMBERS = new Set\(FIRST_MEMBERS_LIST\);/s);
const scMatch = js.match(/function splitCompound\(word\) \{[\s\S]*?\n\}/);
if (!fmMatch || !scMatch) {
  throw new Error('Could not locate FIRST_MEMBERS or splitCompound in ' + jsPath);
}
eval(fmMatch[0] + '\n' + scMatch[0]);
const inputs = JSON.parse(fs.readFileSync(0, 'utf8'));
function splitRec(w, maxDepth=8) {
  let cur = w;
  const parts = [];
  for (let d = 0; d < maxDepth; d++) {
    const sp = splitCompound(cur);
    if (!sp || !sp[0]) { parts.push(cur); break; }
    parts.push(sp[0].first);
    cur = sp[0].second;
  }
  return parts;
}
const out = {};
for (const w of inputs) {
  const sp1 = splitCompound(w);
  out[w] = {
    once: sp1 && sp1[0] ? [sp1[0].first, sp1[0].second] : [w],
    rec: splitRec(w),
  };
}
process.stdout.write(JSON.stringify(out));
"""
    proc = subprocess.run(
        ["node", "-e", node_script, str(drumam_js_path)],
        input=json.dumps(surfaces, ensure_ascii=False),
        text=True,
        capture_output=True,
        encoding="utf-8",
        check=True,
    )
    return json.loads(proc.stdout)


def _norm_internal(tok: str) -> str:
    return tok.strip().lower()


def _norm_final(tok: str) -> str:
    # `splitCompound` strips trailing `[ḥṃ]$`, whereas DCS FORM uses `-m`/`-ḥ`.
    return re.sub(r"[ḥṃm]$", "", tok.strip().lower())


def member_boundaries(members: list[str]) -> set[int]:
    """Internal split character offsets along the joined unsandhied member sequence."""
    if len(members) <= 1:
        return set()
    offsets: set[int] = set()
    pos = 0
    for mem in members[:-1]:
        pos += len(_norm_internal(mem))
        offsets.add(pos)
    return offsets


def exact_members_match(pred: list[str], gold: list[str]) -> bool:
    """True when every predicted member matches gold (final [ḥṃm] folded)."""
    if len(pred) != len(gold) or not pred:
        return False
    for p, g in zip(pred[:-1], gold[:-1]):
        if _norm_internal(p) != _norm_internal(g):
            return False
    return _norm_final(pred[-1]) == _norm_final(gold[-1])


def first_member_match(pred: list[str], gold: list[str]) -> bool:
    """True when the predictor emits >=2 members and gets the first member right."""
    if len(pred) <= 1 or not gold:
        return False
    return _norm_internal(pred[0]) == _norm_internal(gold[0])


def _naive_uniform_boundaries(source_text: str) -> tuple[int, set[int]]:
    """Deterministic non-oracle controller (offline, no local-data dependency).

    Ignores the gold hyphens entirely and predicts the modal 2-member split at
    the midpoint of the hyphen-stripped text.
    """
    clean = re.sub(r"\s*\(.*?\)\s*", "", source_text).strip().rstrip("-")
    core = clean.replace("-", "")
    if len(core) < 2:
        return 1, set()
    mid = len(core) // 2
    seen = 0
    for i, ch in enumerate(clean):
        if seen >= mid:
            return 2, {i}
        if ch != "-":
            seen += 1
    return 2, {len(clean)}


def evaluate_items(
    items: list[dict], preds_map: dict[str, list[int]] | None = None, baseline: str | None = None
) -> dict[str, dict]:
    """Score boundary P/R/F0.5 over `items` in buckets all / m_eq_2 / m_ge_4."""
    buckets: dict[str, list[tuple[set[int], set[int]]]] = {"all": [], "m_eq_2": [], "m_ge_4": []}
    for ex in items:
        n_members, gold = _gold_boundaries(ex["source_text"])
        if preds_map is not None:
            pred = set(preds_map.get(ex["id"], []))
        elif baseline == "uniform2":
            pred = _naive_uniform_boundaries(ex["source_text"])[1]
        else:
            pred = set(gold)
        buckets["all"].append((gold, pred))
        if n_members == 2:
            buckets["m_eq_2"].append((gold, pred))
        elif n_members >= 4:
            buckets["m_ge_4"].append((gold, pred))
    out: dict[str, dict] = {}
    for name, pairs in buckets.items():
        tp = sum(len(g & p) for g, p in pairs)
        fp = sum(len(p - g) for g, p in pairs)
        fn = sum(len(g - p) for g, p in pairs)
        p = tp / (tp + fp) if (tp + fp) else 0.0
        r = tp / (tp + fn) if (tp + fn) else 0.0
        out[name] = {"n": len(pairs), "p": p, "r": r, "f05": _f05(p, r)}
    return out


def evaluate_sandhied_items(
    items: list[dict],
    preds_by_id: dict[str, list[str]],
) -> dict[str, dict]:
    """Score sandhied-form member predictions across all / m_eq_2 / m_eq_3 / m_ge_4."""
    buckets = {
        "all": items,
        "m_eq_2": [x for x in items if x["m_count"] == 2],
        "m_eq_3": [x for x in items if x["m_count"] == 3],
        "m_ge_4": [x for x in items if x["m_count"] >= 4],
    }
    out: dict[str, dict] = {}
    for name, subset in buckets.items():
        tp = fp = fn = em = first_ok = non_abstain = harm = 0
        for item in subset:
            gold_mem = item["gold_members"]
            pred_mem = preds_by_id.get(item["id"], [])
            gold_b = member_boundaries(gold_mem)
            pred_b = member_boundaries(pred_mem)
            tp += len(gold_b & pred_b)
            fp += len(pred_b - gold_b)
            fn += len(gold_b - pred_b)
            if pred_b:
                non_abstain += 1
                if pred_b - gold_b:
                    harm += 1
            if exact_members_match(pred_mem, gold_mem):
                em += 1
            if first_member_match(pred_mem, gold_mem):
                first_ok += 1
        n = len(subset)
        p = tp / (tp + fp) if (tp + fp) else 0.0
        r = tp / (tp + fn) if (tp + fn) else 0.0
        out[name] = {
            "n": n,
            "cov": round(non_abstain / n, 4) if n else 0.0,
            "tp": tp,
            "fp": fp,
            "fn": fn,
            "p": round(p, 4),
            "r": round(r, 4),
            "f05": round(_f05(p, r), 4),
            "em": round(em / n, 4) if n else 0.0,
            "first_acc": round(first_ok / n, 4) if n else 0.0,
            "harm_rate": round(harm / n, 4) if n else 0.0,
        }
    return out


def evaluate_bench(
    bench_path: Path = DEFAULT_BENCH_PATH,
    snapshot_path: Path = DEFAULT_SNAPSHOT_PATH,
    drumam_js_path: Path = DRUMAM_JS_PATH,
) -> dict:
    """Run all offline predictors (uniform2, drumam_once, drumam_rec, dharmamitra) on bench."""
    items = load_sandhi_bench(bench_path)
    surfaces = [x["surface"] for x in items]
    drumam_map = run_drumam_split_compound(surfaces, drumam_js_path=drumam_js_path)

    uniform2_preds = {
        x["id"]: [x["surface"][: len(x["surface"]) // 2], x["surface"][len(x["surface"]) // 2 :]]
        for x in items
    }
    drumam_once_preds = {x["id"]: drumam_map[x["surface"]]["once"] for x in items}
    drumam_rec_preds = {x["id"]: drumam_map[x["surface"]]["rec"] for x in items}

    results: dict[str, dict] = {
        "uniform2": evaluate_sandhied_items(items, uniform2_preds),
        "drumam_once": evaluate_sandhied_items(items, drumam_once_preds),
        "drumam_rec": evaluate_sandhied_items(items, drumam_rec_preds),
    }

    if snapshot_path.exists():
        snap = json.loads(snapshot_path.read_text(encoding="utf-8"))
        raw_by_id = {row["id"]: row.get("raw", "") for row in snap.get("items", [])}
        dm_e2e_preds: dict[str, list[str]] = {}
        valid_items: list[dict] = []
        for x in items:
            toks, ok = parse_dharmamitra_raw(raw_by_id.get(x["id"]))
            dm_e2e_preds[x["id"]] = toks
            if ok:
                valid_items.append(x)
        results["dharmamitra_e2e"] = evaluate_sandhied_items(items, dm_e2e_preds)
        results["dharmamitra_valid"] = evaluate_sandhied_items(valid_items, dm_e2e_preds)

    return {
        "bench_path": str(bench_path),
        "n_total": len(items),
        "models": results,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="SC-H7 compound-boundary eval.")
    parser.add_argument("--bench", type=Path, nargs="?", const=DEFAULT_BENCH_PATH, default=None, help="Evaluate true-surface sandhied compound benchmark TSV.")
    parser.add_argument("--snapshot", type=Path, default=DEFAULT_SNAPSHOT_PATH, help="DharmaMitra snapshot JSON for --bench mode.")
    parser.add_argument("--json", type=Path, default=None, help="Optional JSON output path in --bench mode.")
    parser.add_argument("--preds", type=Path, default=None, help="Optional predictions JSON.")
    parser.add_argument("--dcs-conllu", type=Path, default=None, help="Optional dcs-conllu file or directory (local-only; never gates in CI).")
    parser.add_argument("--limit", type=int, default=200, help="Max compounds to sample from dcs-conllu.")
    parser.add_argument("--baseline", choices=["uniform2"], default=None, help="Deterministic offline non-oracle controller (committed-manifest mode only).")
    args = parser.parse_args()

    if args.bench is not None:
        report = evaluate_bench(bench_path=args.bench, snapshot_path=args.snapshot)
        if args.json is not None:
            args.json.parent.mkdir(parents=True, exist_ok=True)
            args.json.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"# SC-H7 Sandhied Surface Compound-Boundary Eval (N={report['n_total']})")
        for mname, strata in report["models"].items():
            print(f"\n## {mname}")
            print("| Stratum | N | Cov | P | R | F0.5 | EM | FirstAcc | Harm |")
            print("|---|---:|---:|---:|---:|---:|---:|---:|---:|")
            for bname in ("all", "m_eq_2", "m_eq_3", "m_ge_4"):
                m = strata[bname]
                print(
                    f"| {bname} | {m['n']} | {m['cov']:.3f} | {m['p']:.4f} | {m['r']:.4f} "
                    f"| {m['f05']:.4f} | {m['em']:.4f} | {m['first_acc']:.4f} | {m['harm_rate']:.4f} |"
                )
        return

    if args.dcs_conllu is not None:
        approved = _load_dcs_conllu(args.dcs_conllu, args.limit)
    else:
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        approved = [e for e in manifest.get("examples", []) if e.get("review_status") == "approved"]

    preds_map: dict[str, list[int]] | None = None
    if args.preds is not None:
        preds_data = json.loads(args.preds.read_text(encoding="utf-8"))
        preds_map = {x["id"]: x["predicted_splits"] for x in preds_data.get("items", [])}

    metrics = evaluate_items(approved, preds_map=preds_map, baseline=args.baseline)
    if args.preds:
        mode = args.preds.name
    elif args.baseline:
        mode = f"non-oracle controller: {args.baseline} (offline)"
    else:
        mode = "gold-oracle sanity check"
    print(f"# SC-H7 Compound-Boundary Eval ({mode})")
    print("| Stratum | N | P | R | F0.5 |")
    print("|---|---:|---:|---:|---:|")
    for name in ("all", "m_eq_2", "m_ge_4"):
        m = metrics[name]
        print(f"| {name} | {m['n']} | {m['p']:.4f} | {m['r']:.4f} | {m['f05']:.4f} |")


if __name__ == "__main__":
    main()
