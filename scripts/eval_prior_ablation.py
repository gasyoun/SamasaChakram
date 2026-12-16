#!/usr/bin/env python3
"""Type-order prior ablation (SC-H2): tatpurusa vs. bahuvrihi disambiguation.

Legacy modes (kept for reproducibility of the committed probe):

  - Without --gold, summarizes the `base_productivity.tsv` prior table.
    DEFECT (recorded 15-12-2026): `load_priors` aggregates counts by
    (base, role) where role is POSITIONAL (pūrvapada/uttarapada), while
    the TP/BV scoring below looks up class roles (tatpurusa/bahuvrihi),
    so both scores are always 0 and the legacy ablation is vacuous.
    base_productivity intentionally carries no per-compound type label
    (ADR 0002), so no class prior can be recovered from that table.
  - With --gold <tsv> (stem1, stem2, gold_class), compares an
    always-tatpurusa baseline against the (vacuous, see above) prior.

Current probe (dataset-reuse ch.2, 15-12-2026):

  - `--probe-gita [PATH]`: seeded stratified holdout on kosha
    `gita_morphology_gold.tsv` (compound classes tatpurusa/bahuvrihi,
    lemma = hyphenated stems). Per-stem1 class counts from the train
    split predict the ask_bv_role branch (yes=Bahuvrihi, no=TP/KD side);
    reports ungated accuracy/gains/harms/McNemar plus an abstention
    grid (support >= S, majority >= T). Also simulates the same prior
    (trained on the full gold) on canonical clickthrough words parsed
    from drumam.js CANONICAL_DB + KNOWN_SPLITS/ATTESTED_SPLITS stems —
    the circularity/harm guard for any wiring.
    `--out-json PATH` writes the machine-readable sidecar.

Probe v2 (ZM7, issue #169): `--probe-grown` merges the Gita gold with
the Sangram pilots (SanskritGrammar sangram/articles/tatpurusha pass-A
annotations + bahuvrihi exemplars — the only BV-typed gold beyond the
Gita; DCS carries no compound-type label, EM4) and applies a
conservative stem normalisation identically to train/test/canonical
stems. Same seed, same gate grid, same PASS bar as v1.

Predeclared PASS bar for wiring (see issue #161): some gate variant
with support>=3 and majority>=0.7 reaching coverage>=30% of test rows,
answered accuracy>=90%, gains>harms. Anything else is DEFER.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import random
import re
from collections import Counter, defaultdict
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
PRIOR_TSV = REPO_ROOT / "samasacakra" / "top1000" / "data" / "base_productivity.tsv"
DEFAULT_GITA = REPO_ROOT.parent / "kosha" / "data" / "gita" / "gita_morphology_gold.tsv"
DRUMAM_JS = REPO_ROOT / "drumam" / "src" / "drumam.js"
ATTESTED_JS = REPO_ROOT / "drumam" / "src" / "attested_splits.js"
SEED = 20261215
BINARY = ("tatpurusa", "bahuvrihi")


def load_priors(path: Path = PRIOR_TSV) -> dict[tuple[str, str], int]:
    priors: dict[tuple[str, str], int] = defaultdict(int)
    with path.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t")
        for row in reader:
            base = (row.get("base") or "").strip().lower()
            role = (row.get("role") or "").strip().lower()
            cnt = int(row.get("count") or 0)
            if base and role:
                priors[(base, role)] += cnt
    return dict(priors)


def mcnemar_chi2(b_only: int, c_only: int) -> float:
    denom = b_only + c_only
    if denom == 0:
        return 0.0
    diff = abs(b_only - c_only) - 1.0
    return (diff * diff) / denom if diff > 0 else 0.0


# ── Legacy ablation (kept verbatim semantics; see defect note above) ────────

def legacy_summary() -> None:
    priors = load_priors()
    bases = {b for b, _ in priors}
    roles = sorted({r for _, r in priors})
    print("# SC-H2 Prior Table Summary (no --gold provided)")
    print(f"Prior entries: {len(priors)} | Unique bases: {len(bases)} | Roles: {roles}")
    print("Pass --gold <frozen_100.tsv> (columns: stem1, stem2, gold_class) to run ablation.")


def legacy_gold(gold_path: Path) -> None:
    priors = load_priors()
    with gold_path.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))

    base_hits = 0
    prior_hits = 0
    b_only = 0  # baseline right, prior wrong (harm)
    c_only = 0  # prior right, baseline wrong (gain)

    for r in rows:
        s1 = r["stem1"].strip().lower()
        gold = r["gold_class"].strip().lower()
        pred_base = "tatpurusa"
        tp_score = priors.get((s1, "tatpurusa"), 0)
        bv_score = priors.get((s1, "bahuvrihi"), 0)
        pred_prior = "bahuvrihi" if bv_score > tp_score else "tatpurusa"

        ok_base = pred_base == gold
        ok_prior = pred_prior == gold
        base_hits += int(ok_base)
        prior_hits += int(ok_prior)
        if ok_base and not ok_prior:
            b_only += 1
        elif ok_prior and not ok_base:
            c_only += 1

    n = len(rows)
    chi2 = mcnemar_chi2(b_only, c_only)
    print(f"# SC-H2 Prior Ablation (n={n})")
    print(f"Baseline acc: {base_hits/n:.4f} | Prior acc: {prior_hits/n:.4f}")
    print(f"Gains (prior only): {c_only} | Harms (baseline only): {b_only} | McNemar chi2: {chi2:.4f}")


# ── Current probe: per-stem1 prior on gita gold holdout ─────────────────────

def load_gita_compounds(path: Path) -> tuple[list[dict], dict]:
    """Dedupe gita gold rows to compounds with a single binary class."""
    by_lemma: dict[str, Counter] = defaultdict(Counter)
    n_rows = 0
    with path.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            n_rows += 1
            cls = (row.get("compound") or "").strip()
            lemma = (row.get("lemma") or "").strip()
            if cls in BINARY and lemma:
                by_lemma[lemma][cls] += 1
    compounds = []
    ambiguous = 0
    for lemma in sorted(by_lemma):
        classes = by_lemma[lemma]
        if len(classes) != 1:
            ambiguous += 1
            continue
        gold = next(iter(classes))
        compounds.append({"lemma": lemma, "stem1": lemma.split("-")[0].strip().lower(), "gold": gold})
    meta = {"gold_rows_total": n_rows, "gold_compounds": len(compounds), "ambiguous_lemmas_dropped": ambiguous}
    return compounds, meta


def stratified_split(compounds: list[dict], seed: int = SEED, test_frac: float = 0.2):
    rng = random.Random(seed)
    train, test = [], []
    for cls in BINARY:
        rows = sorted((c for c in compounds if c["gold"] == cls), key=lambda c: c["lemma"])
        rng.shuffle(rows)
        k = max(1, round(len(rows) * test_frac))
        test.extend(rows[:k])
        train.extend(rows[k:])
    return sorted(train, key=lambda c: c["lemma"]), sorted(test, key=lambda c: c["lemma"])


def stem_counts(rows: list[dict]) -> dict[str, Counter]:
    counts: dict[str, Counter] = defaultdict(Counter)
    for r in rows:
        counts[r["stem1"]][r["gold"]] += 1
    return dict(counts)


def evaluate(counts: dict[str, Counter], test: list[dict], support_min: int, majority_min: float) -> dict:
    answered = gains = harms = correct = 0
    for r in test:
        c = counts.get(r["stem1"])
        if not c:
            continue
        support = sum(c.values())
        top_cls, top_n = c.most_common(1)[0]
        if support < support_min or top_n / support < majority_min:
            continue
        answered += 1
        ok_prior = top_cls == r["gold"]
        ok_base = r["gold"] == "tatpurusa"
        correct += int(ok_prior)
        gains += int(ok_prior and not ok_base)
        harms += int(ok_base and not ok_prior)
    return {
        "support_min": support_min,
        "majority_min": majority_min,
        "answered": answered,
        "coverage": answered / len(test) if test else 0.0,
        "accuracy_answered": correct / answered if answered else 0.0,
        "gains": gains,
        "harms": harms,
        "mcnemar_chi2": round(mcnemar_chi2(harms, gains), 4),
    }


def canonical_words() -> list[dict]:
    """Canonical TP/BV-side words from drumam.js with a stem1 source."""
    js = DRUMAM_JS.read_text(encoding="utf-8")

    def block(name: str) -> str:
        s = js.find(name)
        e = js.find("\n};", s) if s >= 0 else -1
        return js[s:e] if s >= 0 else ""

    stems: dict[str, str] = {}
    for word, first, _second in re_finditer_pairs(block("var KNOWN_SPLITS = {")):
        stems[word] = first
    if ATTESTED_JS.exists():
        for word, first, _second in re_finditer_pairs(ATTESTED_JS.read_text(encoding="utf-8")):
            stems.setdefault(word, first)

    out = []
    for word, key in re.findall(r"'([^']+)'\s*:\s*\{key:\s*'([^']+)'", block("var CANONICAL_DB = {")):
        if key.startswith("r_bv"):
            gold = "bahuvrihi"
        elif key.startswith("r_tp") or key.startswith("r_km"):
            gold = "tatpurusa"  # TP/KD side answers No at ask_bv_role
        else:
            continue
        stem1 = stems.get(word)
        if stem1:
            out.append({"lemma": word, "stem1": stem1.strip().lower(), "gold": gold})
    return out


def re_finditer_pairs(text: str):
    return re.findall(r"'([^']+)'\s*:\s*\[\s*'([^']*)'\s*,\s*'([^']*)'\s*\]", text)


def probe_gita(path: Path, out_json: Path | None) -> dict:
    compounds, meta = load_gita_compounds(path)
    train, test = stratified_split(compounds)
    counts = stem_counts(train)

    base_acc = sum(1 for r in test if r["gold"] == "tatpurusa") / len(test)
    ungated = evaluate(counts, test, support_min=1, majority_min=0.0)
    grid = [evaluate(counts, test, s, t) for s, t in [(1, 0.6), (1, 0.7), (3, 0.6), (3, 0.7), (3, 0.8), (5, 0.7), (5, 0.8)]]
    passing = [
        g for g in grid
        if g["support_min"] >= 3 and g["majority_min"] >= 0.7
        and g["coverage"] >= 0.30 and g["accuracy_answered"] >= 0.90 and g["gains"] > g["harms"]
    ]

    canon = canonical_words()
    full_counts = stem_counts(compounds)
    canon_ungated = evaluate(full_counts, canon, support_min=1, majority_min=0.0) if canon else None
    canon_gated = evaluate(full_counts, canon, support_min=3, majority_min=0.7) if canon else None

    result = {
        "meta": {
            **meta,
            "seed": SEED,
            "gold_path": path.name,
            "gold_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "train_n": len(train),
            "test_n": len(test),
            "test_class_counts": dict(Counter(r["gold"] for r in test)),
            "baseline_accuracy_test": round(base_acc, 4),
            "canonical_n_stemmed": len(canon),
        },
        "ungated": ungated,
        "gates": grid,
        "pass_bar_met": bool(passing),
        "passing_gates": passing,
        "canonical_sim_full_train": {"ungated": canon_ungated, "support3_majority0.7": canon_gated},
    }

    print("# SC-H2 Type-Prior Probe on Gita Gold (per-stem1 prior, holdout)")
    print(f"compounds={meta['gold_compounds']} (ambiguous dropped={meta['ambiguous_lemmas_dropped']}) "
          f"train={len(train)} test={len(test)} baseline_acc={base_acc:.4f}")
    print(f"ungated: answered={ungated['answered']} acc={ungated['accuracy_answered']:.4f} "
          f"gains={ungated['gains']} harms={ungated['harms']} chi2={ungated['mcnemar_chi2']:.4f}")
    print("| support>= | majority>= | answered | coverage | acc answered | gains | harms | chi2 |")
    for g in grid:
        print(f"| {g['support_min']} | {g['majority_min']} | {g['answered']} | {g['coverage']:.3f} | "
              f"{g['accuracy_answered']:.4f} | {g['gains']} | {g['harms']} | {g['mcnemar_chi2']:.4f} |")
    if canon:
        print(f"canonical sim (n={len(canon)}): ungated acc={canon_ungated['accuracy_answered']:.4f} "
              f"gains={canon_ungated['gains']} harms={canon_ungated['harms']}; "
              f"gated(3,0.7) answered={canon_gated['answered']} acc={canon_gated['accuracy_answered']:.4f}")
    print(f"VERDICT vs predeclared bar: {'PASS' if passing else 'DEFER'}")

    if out_json:
        out_json.parent.mkdir(parents=True, exist_ok=True)
        out_json.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
        print(f"wrote {out_json}")
    return result


# ── Probe v2 (ZM7): grown gold + stem normalisation, same bar ─────────────

SANGRAM_TP_DATA = REPO_ROOT.parent / "SanskritGrammar" / "sangram" / "articles" / "tatpurusha" / "data"
SANGRAM_BV_EXEMPLARS = REPO_ROOT.parent / "SanskritGrammar" / "sangram" / "articles" / "bahuvrihi" / "data" / "bahuvrihi_exemplars.tsv"
GATE_GRID = [(1, 0.6), (1, 0.7), (3, 0.6), (3, 0.7), (3, 0.8), (5, 0.7), (5, 0.8)]


def norm_stem(s: str) -> str:
    """Conservative stem normalisation, applied identically to gold stems
    (train and test) and canonical stems: first hyphen segment; strip one
    trailing visarga/anusvara ending (-ḥ/-ṃ, or ascii -m when len>3); unify
    final vowel length (ā->a, ī->i, ū->u); nañ an->a. Matching-only map:
    collisions merge stem variants on ALL sides equally."""
    text = (s or "").strip().lower()
    if not text:
        return ""
    tok = text.split()[0].split("-")[0]
    if tok.endswith(("ḥ", "ṃ")):
        tok = tok[:-1]
    elif tok.endswith("m") and len(tok) > 3:
        tok = tok[:-1]
    if tok.endswith(("ā", "ī", "ū")):
        tok = tok[:-1] + {"ā": "a", "ī": "i", "ū": "u"}[tok[-1]]
    if tok == "an":
        tok = "a"
    return tok


def _surface_key(s: str) -> str:
    key = re.sub(r"[\s\-]", "", (s or "").lower())
    if key.endswith(("ḥ", "ṃ")):
        key = key[:-1]
    return key


def load_sangram_compounds(tp_data: Path, exemplars_path: Path) -> tuple[list[dict], dict]:
    """Sangram pilots: tatpurusha pass-A annotations (surface + vigraha)
    plus bahuvrihi exemplars (all BV; first_member_form is a clean stem)."""
    surfaces: dict[str, str] = {}
    with (tp_data / "validation_sample.tsv").open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            surfaces[row["cpd_token_id"]] = row["compound_surface"]
    out: list[dict] = []
    seen_tokens: set[str] = set()
    n_ann = 0
    with (tp_data / "annotations_full.tsv").open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            n_ann += 1
            if row.get("pass") != "A":
                continue
            cls = (row.get("coarse") or "").strip()
            tok = row.get("cpd_token_id", "")
            surf = surfaces.get(tok)
            if cls in BINARY and surf and tok not in seen_tokens:
                seen_tokens.add(tok)
                vig = (row.get("vigraha") or "").strip()
                raw_first = vig.split()[0] if vig.split() else surf
                out.append({"lemma": surf, "stem1_raw": raw_first, "gold": cls,
                            "source": "sangram-tp-pilot", "token_id": tok})
    n_ex = 0
    if exemplars_path.exists():
        with exemplars_path.open(encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f, delimiter="\t"):
                n_ex += 1
                tok = row.get("cpd_token_id", "")
                if tok in seen_tokens:
                    continue
                seen_tokens.add(tok)
                surf = surfaces.get(tok) or f"bv-exemplar-{tok}"
                out.append({"lemma": surf, "stem1_raw": (row.get("first_member_form") or ""),
                            "gold": "bahuvrihi", "source": "sangram-bv-exemplars", "token_id": tok})
    return out, {"sangram_annotations_rows": n_ann, "bahuvrihi_exemplar_rows": n_ex,
                 "sangram_compounds_loaded": len(out)}


def merge_grown(gita: list[dict], sangram: list[dict]) -> tuple[list[dict], dict]:
    merged: dict[str, dict] = {}
    conflict_keys: set[str] = set()
    drops = {"dup_same_gold": 0, "conflict_dropped": 0}

    def add(comp: dict, stem1_raw: str) -> None:
        key = _surface_key(comp["lemma"])
        if key in conflict_keys or not key:
            return
        if key in merged:
            if merged[key]["gold"] != comp["gold"]:
                del merged[key]
                conflict_keys.add(key)
                drops["conflict_dropped"] += 1
            else:
                drops["dup_same_gold"] += 1
            return
        merged[key] = {**comp, "stem1": norm_stem(stem1_raw)}

    for c in gita:
        add({**c, "source": "gita"}, c["stem1"])
    for c in sangram:
        add(c, c["stem1_raw"])
    compounds = sorted((c for c in merged.values() if c["stem1"]), key=lambda c: c["lemma"])
    return compounds, drops


def probe_grown(gita_path: Path, out_json: Path | None) -> dict:
    gita, gmeta = load_gita_compounds(gita_path)
    sangram, smeta = load_sangram_compounds(SANGRAM_TP_DATA, SANGRAM_BV_EXEMPLARS)
    compounds, drops = merge_grown(gita, sangram)
    train, test = stratified_split(compounds)
    counts = stem_counts(train)

    base_acc = sum(1 for r in test if r["gold"] == "tatpurusa") / len(test)
    ungated = evaluate(counts, test, support_min=1, majority_min=0.0)
    grid = [evaluate(counts, test, s, t) for s, t in GATE_GRID]
    passing = [
        g for g in grid
        if g["support_min"] >= 3 and g["majority_min"] >= 0.7
        and g["coverage"] >= 0.30 and g["accuracy_answered"] >= 0.90 and g["gains"] > g["harms"]
    ]

    canon = [{**c, "stem1": norm_stem(c["stem1"])} for c in canonical_words()]
    full_counts = stem_counts(compounds)
    canon_ungated = evaluate(full_counts, canon, support_min=1, majority_min=0.0) if canon else None
    canon_gated = evaluate(full_counts, canon, support_min=3, majority_min=0.7) if canon else None
    wiring_recommended = bool(
        passing and canon_gated and canon_gated["gains"] > canon_gated["harms"]
    )

    input_files = {
        "gita_gold": gita_path,
        "sangram_annotations_full": SANGRAM_TP_DATA / "annotations_full.tsv",
        "sangram_validation_sample": SANGRAM_TP_DATA / "validation_sample.tsv",
        "sangram_bahuvrihi_exemplars": SANGRAM_BV_EXEMPLARS,
    }
    result = {
        "probe": "v2-grown (ZM7)",
        "meta": {
            **gmeta,
            **smeta,
            "seed": SEED,
            "grown_compounds": len(compounds),
            "source_counts": dict(Counter(c["source"] for c in compounds)),
            "class_counts": dict(Counter(c["gold"] for c in compounds)),
            "merge_drops": drops,
            "input_sha256": {k: hashlib.sha256(p.read_bytes()).hexdigest() for k, p in input_files.items()},
            "train_n": len(train),
            "test_n": len(test),
            "test_class_counts": dict(Counter(r["gold"] for r in test)),
            "baseline_accuracy_test": round(base_acc, 4),
            "canonical_n_stemmed": len(canon),
            "norm_rules": "first hyphen segment; strip one trailing -ḥ/-ṃ (or ascii -m len>3); final ā/ī/ū -> a/i/u; an->a; applied to gold+canonical",
        },
        "ungated": ungated,
        "gates": grid,
        "pass_bar_met": bool(passing),
        "passing_gates": passing,
        "canonical_sim_full_train": {"ungated": canon_ungated, "support3_majority0.7": canon_gated},
        "wiring_recommended": wiring_recommended,
    }

    print("# SC-H2 Type-Prior Probe v2 on Grown Gold (per-stem1 prior, holdout, normalised stems)")
    print(f"grown_compounds={len(compounds)} sources={dict(Counter(c['source'] for c in compounds))} "
          f"classes={dict(Counter(c['gold'] for c in compounds))} merge_drops={drops}")
    print(f"train={len(train)} test={len(test)} baseline_acc={base_acc:.4f}")
    print(f"ungated: answered={ungated['answered']} acc={ungated['accuracy_answered']:.4f} "
          f"gains={ungated['gains']} harms={ungated['harms']} chi2={ungated['mcnemar_chi2']:.4f}")
    print("| support>= | majority>= | answered | coverage | acc answered | gains | harms | chi2 |")
    for g in grid:
        print(f"| {g['support_min']} | {g['majority_min']} | {g['answered']} | {g['coverage']:.3f} | "
              f"{g['accuracy_answered']:.4f} | {g['gains']} | {g['harms']} | {g['mcnemar_chi2']:.4f} |")
    if canon:
        print(f"canonical sim (n={len(canon)}): ungated acc={canon_ungated['accuracy_answered']:.4f} "
              f"gains={canon_ungated['gains']} harms={canon_ungated['harms']}; "
              f"gated(3,0.7) answered={canon_gated['answered']} acc={canon_gated['accuracy_answered']:.4f} "
              f"gains={canon_gated['gains']} harms={canon_gated['harms']}")
    print(f"VERDICT vs predeclared bar: {'PASS' if passing else 'DEFER'}; wiring_recommended={wiring_recommended}")

    if out_json:
        out_json.parent.mkdir(parents=True, exist_ok=True)
        out_json.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
        print(f"wrote {out_json}")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="SC-H2 type-order prior ablation.")
    parser.add_argument("--gold", type=Path, default=None, help="Frozen 100-item gold TSV (legacy mode).")
    parser.add_argument("--probe-gita", type=Path, nargs="?", const=DEFAULT_GITA, default=None,
                        help="Run the gita-gold holdout probe (default path: ../kosha/data/gita/gita_morphology_gold.tsv).")
    parser.add_argument("--probe-grown", action="store_true",
                        help="Run probe v2 (ZM7): grown Gita+Sangram gold, normalised stems, same bar.")
    parser.add_argument("--out-json", type=Path, default=None, help="Write probe JSON sidecar to this path.")
    args = parser.parse_args()

    if args.probe_grown:
        needed = [DEFAULT_GITA, SANGRAM_TP_DATA / "annotations_full.tsv",
                  SANGRAM_TP_DATA / "validation_sample.tsv", SANGRAM_BV_EXEMPLARS]
        missing = [p for p in needed if not p.exists()]
        if missing:
            parser.error("probe-grown inputs not found: " + ", ".join(str(p) for p in missing))
        probe_grown(DEFAULT_GITA, args.out_json)
        return
    if args.probe_gita is not None:
        if not args.probe_gita.exists():
            parser.error(f"gita gold not found: {args.probe_gita} (pass --probe-gita <path>)")
        probe_gita(args.probe_gita, args.out_json)
        return
    if args.gold is None:
        legacy_summary()
        return
    legacy_gold(args.gold)


if __name__ == "__main__":
    main()
