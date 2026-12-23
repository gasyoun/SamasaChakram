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
         on bare surfaces from a committed snapshot JSON (offline/reproducible in CI).
       - `dharmamitra_context_e2e` / `dharmamitra_context_valid_sent` /
         `dharmamitra_context_valid_slice`: external DharmaMitra ByT5 (`unsandhied`)
         on full DCS sentence context (`# text`), sliced via a deterministic
         non-oracle semi-global aligner (offline/reproducible in CI).
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import subprocess
from collections.abc import Callable
from pathlib import Path

try:
    from scripts._stats import mcnemar_exact_p, wilson_ci
except ModuleNotFoundError:  # pragma: no cover
    from _stats import mcnemar_exact_p, wilson_ci

REPO_ROOT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = REPO_ROOT / "teaching-pack" / "example_pack_manifest.json"
DEFAULT_BENCH_PATH = REPO_ROOT / "samasacakra" / "top1000" / "data" / "sc_h7_dcs_sandhi_bench.tsv"
DEFAULT_SNAPSHOT_PATH = REPO_ROOT / "samasacakra" / "top1000" / "data" / "sc_h7_dharmamitra_snapshot.json"
DEFAULT_CONTEXT_SNAPSHOT_PATH = (
    REPO_ROOT / "samasacakra" / "top1000" / "data" / "sc_h7_dharmamitra_context_snapshot.json"
)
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


def _align_skel(s: str) -> str:
    """Sandhi-tolerant lowercase skeleton for non-oracle surface<->unsandhied alignment."""
    s = s.lower()
    s = re.sub(r"[ḥśṣs]", "s", s)
    s = re.sub(r"[ṃṅñṇnm]", "m", s)
    s = re.sub(r"[tdṭḍ]", "t", s)
    s = re.sub(r"[pb]", "p", s)
    s = re.sub(r"[kg]", "k", s)
    s = re.sub(r"[cj]", "c", s)
    s = s.replace("ā", "a").replace("ī", "i").replace("ū", "u")
    s = s.replace("ṛ", "r").replace("ṝ", "r")
    s = s.replace("ai", "e").replace("au", "o")
    return s


def _levenshtein(a: str, b: str) -> int:
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def align_target_tokens(
    surface_tokens: list[str],
    tok_pos: int,
    pred_tokens: list[str],
) -> tuple[list[str], float]:
    """Deterministically align `pred_tokens` to `surface_tokens[tok_pos]` (non-oracle).

    Uses semi-global Levenshtein DP (free leading/trailing gaps over `surface_tokens`)
    so dropped leading/trailing words in API output do not shift the target slice.
    Never reads `gold_members`. Returns (aligned_tokens, normalized_similarity).
    """
    if not pred_tokens or not surface_tokens or not (0 <= tok_pos < len(surface_tokens)):
        return [], 0.0
    if len(surface_tokens) == 1:
        target = _align_skel(surface_tokens[0])
        joined = _align_skel("".join(pred_tokens))
        sim = 1.0 - (_levenshtein(target, joined) / max(len(target), len(joined), 1))
        return list(pred_tokens), round(sim, 4)

    surf_chars: list[str] = []
    surf_owner: list[int] = []
    for idx, tok in enumerate(surface_tokens):
        sk = _align_skel(tok)
        surf_chars.extend(sk)
        surf_owner.extend([idx] * len(sk))

    pred_chars: list[str] = []
    pred_owner: list[int] = []
    for idx, tok in enumerate(pred_tokens):
        sk = _align_skel(tok)
        pred_chars.extend(sk)
        pred_owner.extend([idx] * len(sk))

    n, m = len(surf_chars), len(pred_chars)
    if n == 0 or m == 0:
        return [], 0.0

    dp = [[0] * (m + 1) for _ in range(n + 1)]
    bt = [[0] * (m + 1) for _ in range(n + 1)]  # 1=diag, 2=up(surf), 3=left(pred)
    for j in range(1, m + 1):
        dp[0][j] = j
        bt[0][j] = 3
    for i in range(1, n + 1):
        dp[i][0] = 0
        bt[i][0] = 2

    for i in range(1, n + 1):
        sc = surf_chars[i - 1]
        for j in range(1, m + 1):
            cost = 0 if sc == pred_chars[j - 1] else 1
            best = dp[i - 1][j - 1] + cost
            move = 1
            if dp[i - 1][j] + 1 < best:
                best = dp[i - 1][j] + 1
                move = 2
            if dp[i][j - 1] + 1 < best:
                best = dp[i][j - 1] + 1
                move = 3
            dp[i][j] = best
            bt[i][j] = move

    end_i = min(range(n + 1), key=lambda idx: dp[idx][m])
    i, j = end_i, m
    votes: list[dict[int, int]] = [{} for _ in range(len(pred_tokens))]
    while j > 0:
        if i == 0:
            j -= 1
            continue
        mv = bt[i][j]
        if mv == 1:
            so = surf_owner[i - 1]
            po = pred_owner[j - 1]
            votes[po][so] = votes[po].get(so, 0) + 1
            i -= 1
            j -= 1
        elif mv == 2:
            i -= 1
        else:
            j -= 1

    selected: list[int] = []
    for po, vd in enumerate(votes):
        if not vd:
            continue
        best_so = max(vd.items(), key=lambda kv: (kv[1], -abs(kv[0] - tok_pos)))[0]
        if best_so == tok_pos:
            selected.append(po)

    if not selected:
        return [], 0.0
    chosen = pred_tokens[min(selected) : max(selected) + 1]
    target_sk = _align_skel(surface_tokens[tok_pos])
    chosen_sk = _align_skel("".join(chosen))
    sim = 1.0 - (_levenshtein(target_sk, chosen_sk) / max(len(target_sk), len(chosen_sk), 1))
    return chosen, round(sim, 4)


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


def _evaluate_sandhied_lookup(
    items: list[dict],
    get_pred: Callable[[dict], list[str]],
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
            pred_mem = get_pred(item)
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
            "em_ci95": list(wilson_ci(em, n)),
            "first_acc": round(first_ok / n, 4) if n else 0.0,
            "first_acc_ci95": list(wilson_ci(first_ok, n)),
            "harm_rate": round(harm / n, 4) if n else 0.0,
            "harm_ci95": list(wilson_ci(harm, n)),
        }
    return out


def evaluate_sandhied_items(
    items: list[dict],
    preds_by_id: dict[str, list[str]],
) -> dict[str, dict]:
    """Score sandhied-form member predictions keyed by item `id`."""
    return _evaluate_sandhied_lookup(items, lambda item: preds_by_id.get(item["id"], []))


def evaluate_sandhied_items_by_key(
    items: list[dict],
    preds_by_key: dict[tuple[str, str], list[str]],
) -> dict[str, dict]:
    """Score sandhied-form member predictions keyed by `(id, surface)`.

    Required on `sc_h7_dcs_sandhi_bench.tsv` because 6 CoNLL-U `span_id` keys
    repeat across distinct sentences inside the same file (0 `(id, surface)` collisions).
    """
    return _evaluate_sandhied_lookup(
        items, lambda item: preds_by_key.get((item["id"], item["surface"]), [])
    )


def evaluate_bench(
    bench_path: Path = DEFAULT_BENCH_PATH,
    snapshot_path: Path = DEFAULT_SNAPSHOT_PATH,
    context_snapshot_path: Path = DEFAULT_CONTEXT_SNAPSHOT_PATH,
    drumam_js_path: Path = DRUMAM_JS_PATH,
) -> dict:
    """Run all offline predictors (uniform2, drumam_once, drumam_rec, dharmamitra) on bench."""
    items = load_sandhi_bench(bench_path)
    surfaces = [x["surface"] for x in items]
    drumam_map = run_drumam_split_compound(surfaces, drumam_js_path=drumam_js_path)

    seen_ids: dict[str, int] = {}
    for x in items:
        seen_ids[x["id"]] = seen_ids.get(x["id"], 0) + 1
    duplicate_ids = sum(1 for c in seen_ids.values() if c > 1)

    uniform2_preds = {
        (x["id"], x["surface"]): [x["surface"][: len(x["surface"]) // 2], x["surface"][len(x["surface"]) // 2 :]]
        for x in items
    }
    drumam_once_preds = {(x["id"], x["surface"]): drumam_map[x["surface"]]["once"] for x in items}
    drumam_rec_preds = {(x["id"], x["surface"]): drumam_map[x["surface"]]["rec"] for x in items}

    results: dict[str, dict] = {
        "uniform2": evaluate_sandhied_items_by_key(items, uniform2_preds),
        "drumam_once": evaluate_sandhied_items_by_key(items, drumam_once_preds),
        "drumam_rec": evaluate_sandhied_items_by_key(items, drumam_rec_preds),
    }

    if snapshot_path.exists():
        snap = json.loads(snapshot_path.read_text(encoding="utf-8"))
        raw_by_key = {(row["id"], row.get("surface", "")): row.get("raw", "") for row in snap.get("items", [])}
        dm_e2e_preds: dict[tuple[str, str], list[str]] = {}
        valid_items: list[dict] = []
        for x in items:
            key = (x["id"], x["surface"])
            toks, ok = parse_dharmamitra_raw(raw_by_key.get(key))
            dm_e2e_preds[key] = toks
            if ok:
                valid_items.append(x)
        results["dharmamitra_e2e"] = evaluate_sandhied_items_by_key(items, dm_e2e_preds)
        results["dharmamitra_valid"] = evaluate_sandhied_items_by_key(valid_items, dm_e2e_preds)

    context_diag: dict[str, int] | None = None
    if context_snapshot_path.exists():
        ctx_snap = json.loads(context_snapshot_path.read_text(encoding="utf-8"))
        ctx_by_key = {(row["id"], row.get("surface", "")): row for row in ctx_snap.get("items", [])}
        ctx_e2e_preds: dict[tuple[str, str], list[str]] = {}
        valid_sent_items: list[dict] = []
        valid_slice_items: list[dict] = []
        aligned_nonempty = 0
        align_abstentions = 0
        for x in items:
            key = (x["id"], x["surface"])
            rec = ctx_by_key.get(key)
            if rec is None:
                ctx_e2e_preds[key] = []
                continue
            sent_toks, ok = parse_dharmamitra_raw(rec.get("sent_raw"))
            if not ok:
                ctx_e2e_preds[key] = []
                continue
            valid_sent_items.append(x)
            aligned, sim = align_target_tokens(
                rec.get("surface_tokens", []), int(rec.get("tok_pos", -1)), sent_toks
            )
            ctx_e2e_preds[key] = aligned
            if aligned:
                aligned_nonempty += 1
            else:
                align_abstentions += 1
            if aligned and sim >= 0.5:
                valid_slice_items.append(x)
        results["dharmamitra_context_e2e"] = evaluate_sandhied_items_by_key(items, ctx_e2e_preds)
        results["dharmamitra_context_valid_sent"] = evaluate_sandhied_items_by_key(
            valid_sent_items, ctx_e2e_preds
        )
        results["dharmamitra_context_valid_slice"] = evaluate_sandhied_items_by_key(
            valid_slice_items, ctx_e2e_preds
        )
        context_diag = {
            "valid_sent": len(valid_sent_items),
            "invalid_sent": len(items) - len(valid_sent_items),
            "aligned_nonempty": aligned_nonempty,
            "aligned_sim_ge_05": len(valid_slice_items),
            "alignment_abstentions": align_abstentions,
        }

    report: dict = {
        "bench_path": str(bench_path),
        "n_total": len(items),
        "duplicate_bench_ids": duplicate_ids,
        "keying": "(id, surface)",
        "models": results,
    }
    if context_diag is not None:
        report["context_diagnostics"] = context_diag
    if "dharmamitra_e2e" in results and "dharmamitra_context_e2e" in results:
        em_b = em_c = h_b = h_c = 0
        for x in items:
            key = (x["id"], x["surface"])
            g = x["gold_members"]
            gb = member_boundaries(g)
            p_bare = dm_e2e_preds[key]
            p_ctx = ctx_e2e_preds[key]
            bare_em = exact_members_match(p_bare, g)
            ctx_em = exact_members_match(p_ctx, g)
            if bare_em and not ctx_em:
                em_b += 1
            elif ctx_em and not bare_em:
                em_c += 1
            bare_harm = bool(member_boundaries(p_bare) - gb)
            ctx_harm = bool(member_boundaries(p_ctx) - gb)
            if bare_harm and not ctx_harm:
                h_b += 1
            elif ctx_harm and not bare_harm:
                h_c += 1
        report["paired_bare_vs_context"] = {
            "n": len(items),
            "em_delta": round(results["dharmamitra_context_e2e"]["all"]["em"] - results["dharmamitra_e2e"]["all"]["em"], 4),
            "em_discordant_bare_only_vs_ctx_only": [em_b, em_c],
            "em_mcnemar_p": mcnemar_exact_p(em_b, em_c),
            "harm_delta": round(results["dharmamitra_context_e2e"]["all"]["harm_rate"] - results["dharmamitra_e2e"]["all"]["harm_rate"], 4),
            "harm_discordant_bare_only_vs_ctx_only": [h_b, h_c],
            "harm_mcnemar_p": mcnemar_exact_p(h_b, h_c),
        }
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="SC-H7 compound-boundary eval.")
    parser.add_argument("--bench", type=Path, nargs="?", const=DEFAULT_BENCH_PATH, default=None, help="Evaluate true-surface sandhied compound benchmark TSV.")
    parser.add_argument("--snapshot", type=Path, default=DEFAULT_SNAPSHOT_PATH, help="Bare-token DharmaMitra snapshot JSON for --bench mode.")
    parser.add_argument("--context-snapshot", type=Path, default=DEFAULT_CONTEXT_SNAPSHOT_PATH, help="Full-sentence DharmaMitra snapshot JSON for --bench mode.")
    parser.add_argument("--json", type=Path, default=None, help="Optional JSON output path in --bench mode.")
    parser.add_argument("--preds", type=Path, default=None, help="Optional predictions JSON.")
    parser.add_argument("--dcs-conllu", type=Path, default=None, help="Optional dcs-conllu file or directory (local-only; never gates in CI).")
    parser.add_argument("--limit", type=int, default=200, help="Max compounds to sample from dcs-conllu.")
    parser.add_argument("--baseline", choices=["uniform2"], default=None, help="Deterministic offline non-oracle controller (committed-manifest mode only).")
    args = parser.parse_args()

    if args.bench is not None:
        report = evaluate_bench(
            bench_path=args.bench,
            snapshot_path=args.snapshot,
            context_snapshot_path=args.context_snapshot,
        )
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
