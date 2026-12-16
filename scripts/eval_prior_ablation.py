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
stems. Same seed, same gate grid, same PASS bar as v1. The parallel
multi-source suite (#168, `--probe-multisource`) is complementary:
stem1+stem2 backoff, OOD regime, frozen-100 CV — both verdicts DEFER.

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
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

def _resolve_sibling(*parts: str) -> Path:
    for base in (REPO_ROOT.parent, Path.home() / "Documents" / "GitHub"):
        cand = base.joinpath(*parts)
        if cand.exists():
            return cand
    return REPO_ROOT.parent.joinpath(*parts)


REPO_ROOT = Path(__file__).resolve().parent.parent
PRIOR_TSV = REPO_ROOT / "samasacakra" / "top1000" / "data" / "base_productivity.tsv"
FROZEN_GOLD_PATH = REPO_ROOT / "samasacakra" / "top1000" / "data" / "sc_h2_frozen_gold.tsv"
SCHARF_GOLD_PATH = REPO_ROOT / "samasacakra" / "top1000" / "data" / "scharf_gold.tsv"
DEFAULT_GITA = _resolve_sibling("kosha", "data", "gita", "gita_morphology_gold.tsv")
DEFAULT_SANGRAM_TP_DIR = _resolve_sibling("SanskritGrammar", "sangram", "articles", "tatpurusha", "data")
DEFAULT_SANGRAM_BV_PATH = _resolve_sibling("SanskritGrammar", "sangram", "articles", "bahuvrihi", "data", "bahuvrihi_exemplars.tsv")
DRUMAM_JS = REPO_ROOT / "drumam" / "src" / "drumam.js"
ATTESTED_JS = REPO_ROOT / "drumam" / "src" / "attested_splits.js"
SEED = 20261215
BINARY = ("tatpurusa", "bahuvrihi")

STEM_NORM_MAP: dict[str, str] = {
    "a": "a_neg", "an": "a_neg",
    "mahā": "mahat", "maha": "mahat", "mahat": "mahat",
    "dur": "dus", "duḥ": "dus", "duṣ": "dus", "duś": "dus", "dus": "dus",
    "nir": "nis", "niḥ": "nis", "niṣ": "nis", "niś": "nis", "nis": "nis",
    "sat": "sat", "sad": "sat", "san": "sat",
    "catuḥ": "catur", "catur": "catur", "catvāraḥ": "catur", "catuṣ": "catur",
    "sa": "sa_with", "saha": "sa_with",
}

SCHARF_UNHYPHENATED_SPLITS: dict[str, tuple[str, str]] = {
    "maharṣi": ("mahā", "ṛṣi"),
    "brahmarṣi": ("brahman", "ṛṣi"),
    "trikūṭa": ("tri", "kūṭa"),
    "dharmajña": ("dharma", "jña"),
    "anṛta": ("an", "ṛta"),
    "purohita": ("puras", "hita"),
    "prapitāmaha": ("pra", "pitāmaha"),
    "mūḍhabuddhi": ("mūḍha", "buddhi"),
    "sumadhyamā": ("su", "madhyamā"),
    "rāmādi": ("rāma", "ādi"),
    "dūṣaṇānuja": ("dūṣaṇa", "anuja"),
    "dūṣaṇāvaraja": ("dūṣaṇa", "avaraja"),
    "rāvaṇānuga": ("rāvaṇa", "anuga"),
    "amitrakarṣaṇa": ("amitra", "karṣaṇa"),
    "śatasahasra": ("śata", "sahasra"),
    "koṭiśatasahasra": ("koṭi", "sahasra"),
    "caturdaśasahasrāṇi": ("caturdaśa", "sahasra"),
    "tridaśa": ("tri", "daśan"),
}


def normalize_stem(stem: str) -> str:
    """Normalize sandhi/allomorph variants (a/an, mahā/mahat, dus/dur, nis/nir) cleanly."""
    s = unicodedata.normalize("NFC", stem.strip().lower())
    if len(s) > 2 and s.endswith(("ḥ", "ṃ", "m")) and not s.endswith(("niḥ", "duḥ", "catuḥ")):
        s = s[:-1]
    return STEM_NORM_MAP.get(s, s)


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

    stems: dict[str, tuple[str, str]] = {}
    for word, first, second in re_finditer_pairs(block("var KNOWN_SPLITS = {")):
        stems[word] = (first, second)
    if ATTESTED_JS.exists():
        for word, first, second in re_finditer_pairs(ATTESTED_JS.read_text(encoding="utf-8")):
            stems.setdefault(word, (first, second))

    out = []
    for word, key in re.findall(r"'([^']+)'\s*:\s*\{key:\s*'([^']+)'", block("var CANONICAL_DB = {")):
        if key.startswith("r_bv"):
            gold = "bahuvrihi"
        elif key.startswith("r_tp") or key.startswith("r_km"):
            gold = "tatpurusa"  # TP/KD side answers No at ask_bv_role
        else:
            continue
        pair = stems.get(word)
        if pair:
            s1 = pair[0].strip().lower()
            s2 = pair[1].strip().lower()
            out.append({
                "id": f"canon#{word}",
                "source": "drumam_canon",
                "lemma": word,
                "stem1": s1,
                "stem2": s2,
                "stem1_norm": normalize_stem(s1),
                "stem2_norm": normalize_stem(s2),
                "gold": gold,
            })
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


# ── Multi-source gold assembly, normalization, and F0.5 / gate evaluation ──

FROZEN_GOLD_COLUMNS = [
    "id", "source", "compound", "stem1", "stem2",
    "stem1_norm", "stem2_norm", "gold_class", "coarse_orig", "provenance",
]


def _make_record(
    *,
    rec_id: str,
    source: str,
    compound: str,
    stem1: str,
    stem2: str,
    gold: str,
    coarse_orig: str,
    provenance: str,
) -> dict[str, str]:
    s1 = stem1.strip().lower()
    s2 = stem2.strip().lower()
    return {
        "id": rec_id,
        "source": source,
        "compound": compound.strip().lower(),
        "lemma": compound.strip().lower(),
        "stem1": s1,
        "stem2": s2,
        "stem1_norm": normalize_stem(s1),
        "stem2_norm": normalize_stem(s2),
        "gold": gold,
        "gold_class": gold,
        "coarse_orig": coarse_orig,
        "provenance": provenance,
    }


def load_multisource_pool(
    *,
    gita_path: Path = DEFAULT_GITA,
    scharf_path: Path = SCHARF_GOLD_PATH,
    sangram_tp_dir: Path = DEFAULT_SANGRAM_TP_DIR,
    sangram_bv_path: Path = DEFAULT_SANGRAM_BV_PATH,
) -> tuple[list[dict[str, str]], dict]:
    """Load deduplicated binary (TP/KD vs BV) records from all 4 available sources."""
    pool: list[dict[str, str]] = []
    source_counts: Counter[str] = Counter()
    scharf_skipped_verbs = 0

    # 1. Gita (kosha)
    by_lem: dict[str, Counter[str]] = defaultdict(Counter)
    with gita_path.open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            cls = (r.get("compound") or "").strip().lower()
            lem = (r.get("lemma") or "").strip()
            if cls in ("tatpurusa", "karmadharaya", "bahuvrihi") and "-" in lem:
                by_lem[lem]["bahuvrihi" if cls == "bahuvrihi" else "tatpurusa"] += 1
    for lem, cnt in sorted(by_lem.items()):
        if len(cnt) != 1:
            continue
        parts = [p.strip().lower() for p in lem.split("-") if p.strip()]
        if len(parts) < 2:
            continue
        gold = next(iter(cnt))
        pool.append(_make_record(
            rec_id=f"gita#{lem}", source="gita", compound=lem,
            stem1=parts[0], stem2=parts[-1], gold=gold,
            coarse_orig=gold, provenance="kosha gita_morphology_gold.tsv",
        ))
        source_counts["gita"] += 1

    # 2. Sangram P4 (SanskritGrammar)
    ann_path = sangram_tp_dir / "annotations_full.tsv"
    vs_path = sangram_tp_dir / "validation_sample.tsv"
    vs = {
        r["cpd_token_id"]: r
        for r in csv.DictReader(vs_path.open(encoding="utf-8", newline=""), delimiter="\t")
    }
    by_id: dict[str, Counter[str]] = defaultdict(Counter)
    orig_coarse: dict[str, str] = {}
    for r in csv.DictReader(ann_path.open(encoding="utf-8", newline=""), delimiter="\t"):
        c = (r.get("coarse") or "").strip().lower()
        if c in ("tatpurusa", "karmadharaya", "bahuvrihi"):
            cid = r["cpd_token_id"]
            by_id[cid]["bahuvrihi" if c == "bahuvrihi" else "tatpurusa"] += 1
            orig_coarse.setdefault(cid, c)
    for cid, cnt in sorted(by_id.items()):
        if len(cnt) != 1 or cid not in vs:
            continue
        r = vs[cid]
        gold = next(iter(cnt))
        s1 = r.get("member1_lemma") or r.get("member1_unsandhied") or ""
        s2 = r.get("head_lemma") or r.get("head_unsandhied") or ""
        pool.append(_make_record(
            rec_id=f"sangram_p4#{cid}", source="sangram_p4",
            compound=r["compound_reconstructed"], stem1=s1, stem2=s2,
            gold=gold, coarse_orig=orig_coarse[cid],
            provenance=f"Sangram P4 cpd_token_id={cid} ({r['locus']})",
        ))
        source_counts["sangram_p4"] += 1

    # 3. Sangram Bahuvrihi exemplars
    for r in csv.DictReader(sangram_bv_path.open(encoding="utf-8", newline=""), delimiter="\t"):
        m1 = r["first_member_form"].strip().lower()
        toks = re.split(r"[\s\-]+", r["vigraha"].strip())
        s2 = toks[1].lower() if len(toks) >= 2 else ""
        if not s2:
            continue
        cid = r["cpd_token_id"]
        pool.append(_make_record(
            rec_id=f"sangram_bv#{cid}", source="sangram_bv",
            compound=f"{m1}-{s2}", stem1=m1, stem2=s2,
            gold="bahuvrihi", coarse_orig="bahuvrihi",
            provenance=f"Sangram BV cpd_token_id={cid} ({r['ref']})",
        ))
        source_counts["sangram_bv"] += 1

    # 4. Scharf Rāmopākhyāna cleared gold (samasacakra/top1000/data/scharf_gold.tsv)
    for r in csv.DictReader(scharf_path.open(encoding="utf-8", newline=""), delimiter="\t"):
        c = (r.get("coarse") or "").strip().lower()
        if c not in ("tatpurusa", "karmadharaya", "bahuvrihi"):
            continue
        form = r["form"].strip().lower()
        gold = "bahuvrihi" if c == "bahuvrihi" else "tatpurusa"
        if "-" in form:
            parts = [p.strip() for p in form.split("-") if p.strip()]
            s1, s2 = parts[0], parts[-1]
        elif form in SCHARF_UNHYPHENATED_SPLITS:
            s1, s2 = SCHARF_UNHYPHENATED_SPLITS[form]
        else:
            scharf_skipped_verbs += 1
            continue
        pool.append(_make_record(
            rec_id=r["id"], source="scharf", compound=form,
            stem1=s1, stem2=s2, gold=gold, coarse_orig=c,
            provenance=r["provenance"],
        ))
        source_counts["scharf"] += 1

    meta = {
        "pool_total": len(pool),
        "source_counts": dict(source_counts),
        "class_counts": dict(Counter(r["gold"] for r in pool)),
        "scharf_skipped_non_nominal": scharf_skipped_verbs,
    }
    return pool, meta


def build_frozen_gold(
    pool: list[dict[str, str]],
    out_path: Path = FROZEN_GOLD_PATH,
    seed: int = SEED,
) -> list[dict[str, str]]:
    """Create deterministic 100-item stratified cross-genre TSV and write it cleanly."""
    targets = {
        ("gita", "tatpurusa"): 25,
        ("gita", "bahuvrihi"): 25,
        ("sangram_p4", "tatpurusa"): 18,
        ("sangram_p4", "bahuvrihi"): 8,
        ("scharf", "tatpurusa"): 10,
        ("scharf", "bahuvrihi"): 4,
        ("sangram_bv", "bahuvrihi"): 10,
    }
    rng = random.Random(seed)
    frozen: list[dict[str, str]] = []
    for (src, cls), k in targets.items():
        bucket = sorted(
            [r for r in pool if r["source"] == src and r["gold"] == cls],
            key=lambda x: x["id"],
        )
        if len(bucket) < k:
            raise ValueError(f"insufficient rows for {(src, cls)}: need {k}, have {len(bucket)}")
        rng.shuffle(bucket)
        frozen.extend(bucket[:k])
    frozen.sort(key=lambda x: (x["source"], x["gold"], x["id"]))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FROZEN_GOLD_COLUMNS, delimiter="\t", lineterminator="\n")
        w.writeheader()
        for r in frozen:
            w.writerow({col: r[col] for col in FROZEN_GOLD_COLUMNS})
    return frozen


def load_frozen_gold(path: Path = FROZEN_GOLD_PATH) -> list[dict[str, str]]:
    """Read frozen SC-H2 TSV into uniform record dicts."""
    rows: list[dict[str, str]] = []
    with path.open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            rows.append({
                "id": r["id"],
                "source": r["source"],
                "compound": r["compound"],
                "lemma": r["compound"],
                "stem1": r["stem1"],
                "stem2": r["stem2"],
                "stem1_norm": r["stem1_norm"],
                "stem2_norm": r["stem2_norm"],
                "gold": r["gold_class"],
                "gold_class": r["gold_class"],
                "coarse_orig": r.get("coarse_orig", ""),
                "provenance": r.get("provenance", ""),
            })
    return rows


def macro_f05(y_true: list[str], y_pred: list[str]) -> float:
    """Macro-averaged F0.5 over BINARY classes."""
    scores: list[float] = []
    b2 = 0.25
    for cls in BINARY:
        tp = sum(1 for t, p in zip(y_true, y_pred) if t == cls and p == cls)
        fp = sum(1 for t, p in zip(y_true, y_pred) if t != cls and p == cls)
        fn = sum(1 for t, p in zip(y_true, y_pred) if t == cls and p != cls)
        prec = tp / (tp + fp) if (tp + fp) else 0.0
        rec = tp / (tp + fn) if (tp + fn) else 0.0
        denom = b2 * prec + rec
        scores.append(((1.0 + b2) * prec * rec / denom) if denom else 0.0)
    return sum(scores) / len(scores)


def _qualified_vote(counter: Counter[str] | None, support_min: int, majority_min: float) -> str | None:
    if not counter:
        return None
    support = sum(counter.values())
    top_cls, top_n = counter.most_common(1)[0]
    if support < support_min or (top_n / support) < majority_min:
        return None
    return top_cls


def _fit_stem_tables(train: list[dict[str, str]]) -> tuple[dict[str, Counter[str]], dict[str, Counter[str]], dict[str, Counter[str]]]:
    c1_raw: dict[str, Counter[str]] = defaultdict(Counter)
    c1_norm: dict[str, Counter[str]] = defaultdict(Counter)
    c2_norm: dict[str, Counter[str]] = defaultdict(Counter)
    for r in train:
        c1_raw[r["stem1"]][r["gold"]] += 1
        c1_norm[r["stem1_norm"]][r["gold"]] += 1
        c2_norm[r["stem2_norm"]][r["gold"]] += 1
    return c1_raw, c1_norm, c2_norm


def _predict_row(
    row: dict[str, str],
    tables: tuple[dict[str, Counter[str]], dict[str, Counter[str]], dict[str, Counter[str]]],
    feature_mode: str,
    support_min: int,
    majority_min: float,
) -> str | None:
    c1_raw, c1_norm, c2_norm = tables
    if feature_mode == "raw_s1":
        return _qualified_vote(c1_raw.get(row["stem1"]), support_min, majority_min)
    if feature_mode == "norm_s1":
        return _qualified_vote(c1_norm.get(row["stem1_norm"]), support_min, majority_min)
    if feature_mode == "norm_s1_s2":
        v1 = _qualified_vote(c1_norm.get(row["stem1_norm"]), support_min, majority_min)
        v2 = _qualified_vote(c2_norm.get(row["stem2_norm"]), support_min, majority_min)
        return None if (v1 and v2 and v1 != v2) else (v1 or v2)
    raise ValueError(f"unknown feature_mode: {feature_mode!r}")


def _finalize_ablation_metrics(
    *,
    feature_mode: str,
    support_min: int,
    majority_min: float,
    y_true: list[str],
    y_sys: list[str],
    answered: int,
    correct: int,
    gains: int,
    harms: int,
) -> dict:
    n = len(y_true)
    base_f05 = macro_f05(y_true, ["tatpurusa"] * n)
    sys_f05 = macro_f05(y_true, y_sys)
    cov = answered / n if n else 0.0
    acc_ans = correct / answered if answered else 0.0
    sys_acc = sum(1 for t, p in zip(y_true, y_sys) if t == p) / n if n else 0.0
    return {
        "feature_mode": feature_mode,
        "support_min": support_min,
        "majority_min": majority_min,
        "answered": answered,
        "n_test": n,
        "coverage": round(cov, 4),
        "accuracy_answered": round(acc_ans, 4),
        "system_accuracy": round(sys_acc, 4),
        "baseline_macro_f05": round(base_f05, 4),
        "system_macro_f05": round(sys_f05, 4),
        "f05_delta": round(sys_f05 - base_f05, 4),
        "gains": gains,
        "harms": harms,
        "mcnemar_chi2": round(mcnemar_chi2(harms, gains), 4),
        "passes_bar": (
            support_min >= 3
            and majority_min >= 0.7
            and cov >= 0.30
            and acc_ans >= 0.90
            and gains > harms
        ),
    }


def evaluate_regime(
    train: list[dict[str, str]],
    test: list[dict[str, str]],
    feature_mode: str,
    support_min: int,
    majority_min: float,
) -> dict:
    """Evaluate `raw_s1`, `norm_s1`, or `norm_s1_s2` (conflict-abstaining backoff)."""
    tables = _fit_stem_tables(train)
    y_true = [r["gold"] for r in test]
    y_sys: list[str] = []
    answered = correct = gains = harms = 0

    for r in test:
        pred = _predict_row(r, tables, feature_mode, support_min, majority_min)
        if pred is None:
            y_sys.append("tatpurusa")
            continue
        y_sys.append(pred)
        answered += 1
        ok_prior = pred == r["gold"]
        ok_base = r["gold"] == "tatpurusa"
        correct += int(ok_prior)
        gains += int(ok_prior and not ok_base)
        harms += int(ok_base and not ok_prior)

    return _finalize_ablation_metrics(
        feature_mode=feature_mode,
        support_min=support_min,
        majority_min=majority_min,
        y_true=y_true,
        y_sys=y_sys,
        answered=answered,
        correct=correct,
        gains=gains,
        harms=harms,
    )


def evaluate_kfold_cv(
    rows: list[dict[str, str]],
    feature_mode: str,
    support_min: int,
    majority_min: float,
    k: int = 5,
    seed: int = SEED,
) -> dict:
    """Stratified k-fold CV collecting out-of-fold predictions cleanly."""
    rng = random.Random(seed)
    folds: list[list[dict[str, str]]] = [[] for _ in range(k)]
    for cls in BINARY:
        bucket = sorted([r for r in rows if r["gold"] == cls], key=lambda x: x["id"])
        rng.shuffle(bucket)
        for idx, item in enumerate(bucket):
            folds[idx % k].append(item)

    y_true_all: list[str] = []
    y_sys_all: list[str] = []
    answered = correct = gains = harms = 0
    for f_idx in range(k):
        test_fold = folds[f_idx]
        train_fold = [r for i, fld in enumerate(folds) if i != f_idx for r in fld]
        tables = _fit_stem_tables(train_fold)
        for r in test_fold:
            pred = _predict_row(r, tables, feature_mode, support_min, majority_min)
            y_true_all.append(r["gold"])
            if pred is None:
                y_sys_all.append("tatpurusa")
                continue
            y_sys_all.append(pred)
            answered += 1
            ok_prior = pred == r["gold"]
            ok_base = r["gold"] == "tatpurusa"
            correct += int(ok_prior)
            gains += int(ok_prior and not ok_base)
            harms += int(ok_base and not ok_prior)

    return _finalize_ablation_metrics(
        feature_mode=feature_mode,
        support_min=support_min,
        majority_min=majority_min,
        y_true=y_true_all,
        y_sys=y_sys_all,
        answered=answered,
        correct=correct,
        gains=gains,
        harms=harms,
    )


def run_ablation_suite(train: list[dict[str, str]], test: list[dict[str, str]]) -> list[dict]:
    out = []
    for feature_mode in ("raw_s1", "norm_s1", "norm_s1_s2"):
        for s_min, m_min in [(1, 0.0), (1, 0.7), (3, 0.7), (5, 0.7)]:
            out.append(evaluate_regime(train, test, feature_mode, s_min, m_min))
    return out


def probe_frozen_gold(path: Path) -> dict:
    """Standalone k-fold CV evaluation on sc_h2_frozen_gold.tsv (no sibling clones)."""
    rows = load_frozen_gold(path)
    results = []
    for feature_mode in ("raw_s1", "norm_s1", "norm_s1_s2"):
        for s_min, m_min in [(1, 0.0), (1, 0.7), (3, 0.7), (5, 0.7)]:
            results.append(evaluate_kfold_cv(rows, feature_mode, s_min, m_min))
    canon = canonical_words()
    canon_res = [evaluate_regime(rows, canon, fm, 3, 0.7) for fm in ("raw_s1", "norm_s1", "norm_s1_s2")] if canon else []
    print(f"# SC-H2 Standalone Frozen Gold 5-Fold CV (n={len(rows)}, sha={hashlib.sha256(path.read_bytes()).hexdigest()[:12]})")
    for r in results:
        if (r["support_min"], r["majority_min"]) in ((1, 0.0), (3, 0.7)):
            print(
                f"  {r['feature_mode']:10s} (s>={r['support_min']},m>={r['majority_min']}): "
                f"cov={r['coverage']:.3f} ({r['answered']}/{r['n_test']}) acc={r['accuracy_answered']:.4f} "
                f"sys_f05={r['system_macro_f05']:.4f} (delta={r['f05_delta']:+.4f}) "
                f"g={r['gains']} h={r['harms']} bar={r['passes_bar']}"
            )
    return {"n": len(rows), "cv_results": results, "canonical_sim_3_07": canon_res}


def probe_multisource(build_frozen: bool, out_json: Path | None) -> dict:
    """Run full cross-genre, OOD (Gita -> Non-Gita), frozen CV, and canonical Drumam checks."""
    pool, meta = load_multisource_pool()
    if build_frozen or not FROZEN_GOLD_PATH.exists():
        frozen = build_frozen_gold(pool, FROZEN_GOLD_PATH)
    else:
        frozen = load_frozen_gold(FROZEN_GOLD_PATH)

    # 1. Cross-genre stratified 80/20 on full pool
    rng = random.Random(SEED)
    pool_tr, pool_te = [], []
    for cls in BINARY:
        bucket = sorted([r for r in pool if r["gold"] == cls], key=lambda x: (x["source"], x["id"]))
        rng.shuffle(bucket)
        k = max(1, round(len(bucket) * 0.2))
        pool_te.extend(bucket[:k])
        pool_tr.extend(bucket[k:])
    cross_genre = run_ablation_suite(pool_tr, pool_te)

    # 2. Out-of-domain: Gita -> Non-Gita
    gita_rows = [r for r in pool if r["source"] == "gita"]
    non_gita_rows = [r for r in pool if r["source"] != "gita"]
    ood = run_ablation_suite(gita_rows, non_gita_rows)

    # 3. Standalone 5-fold CV on frozen N=100 gold
    frozen_cv = [
        evaluate_kfold_cv(frozen, fm, s_min, m_min)
        for fm in ("raw_s1", "norm_s1", "norm_s1_s2")
        for s_min, m_min in [(1, 0.0), (1, 0.7), (3, 0.7), (5, 0.7)]
    ]

    # 4. Canonical Drumam simulation (full pool vs Gita-only)
    canon = canonical_words()
    canon_full = run_ablation_suite(pool, canon) if canon else []

    ood_pass = [r for r in ood if r["passes_bar"]]
    cross_pass = [r for r in cross_genre if r["passes_bar"]]
    canon_zero_harm = [r for r in canon_full if r["passes_bar"] and r["harms"] == 0]
    overall_verdict = "PASS" if (ood_pass and canon_zero_harm) else "DEFER"

    payload = {
        "meta": {
            **meta,
            "seed": SEED,
            "frozen_n": len(frozen),
            "frozen_sha256": hashlib.sha256(FROZEN_GOLD_PATH.read_bytes()).hexdigest(),
            "canonical_n_stemmed": len(canon),
        },
        "cross_genre_80_20": cross_genre,
        "ood_gita_to_non_gita": ood,
        "frozen_100_cv": frozen_cv,
        "canonical_sim_full_pool": canon_full,
        "verdict": overall_verdict,
        "cross_genre_passing": cross_pass,
        "ood_passing": ood_pass,
    }

    print(f"# SC-H2 Multi-Source Prior Ablation (pool={len(pool)}, frozen={len(frozen)}, verdict={overall_verdict})")
    for title, block in [
        ("Cross-Genre 80/20", cross_genre),
        ("OOD (Gita -> Non-Gita)", ood),
        ("Frozen 100 (5-fold CV)", frozen_cv),
        ("Canonical Drumam Sim", canon_full),
    ]:
        print(f"\n## {title}")
        for r in block:
            if (r["support_min"], r["majority_min"]) in ((1, 0.0), (3, 0.7)):
                print(
                    f"  {r['feature_mode']:10s} (s>={r['support_min']},m>={r['majority_min']}): "
                    f"cov={r['coverage']:.3f} ({r['answered']:3d}/{r['n_test']}) acc={r['accuracy_answered']:.4f} "
                    f"f05={r['system_macro_f05']:.4f} ({r['f05_delta']:+.4f}) "
                    f"g={r['gains']:2d} h={r['harms']:2d} bar={r['passes_bar']}"
                )

    if out_json:
        out_json.parent.mkdir(parents=True, exist_ok=True)
        out_json.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
        print(f"\nwrote {out_json}")
    return payload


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
    parser.add_argument("--gold", type=Path, default=None, help="Frozen gold TSV (standalone 5-fold CV or legacy 3-col).")
    parser.add_argument("--legacy-gold", action="store_true", help="Force legacy base_productivity scoring on --gold.")
    parser.add_argument("--probe-gita", type=Path, nargs="?", const=DEFAULT_GITA, default=None,
                        help="Run the gita-gold holdout probe (default path: ../kosha/data/gita/gita_morphology_gold.tsv).")
    parser.add_argument("--probe-multisource", action="store_true",
                        help="Run multi-source + OOD + frozen-100 + canonical Drumam suite.")
    parser.add_argument("--build-frozen", action="store_true",
                        help="Regenerate samasacakra/top1000/data/sc_h2_frozen_gold.tsv during --probe-multisource.")
    parser.add_argument("--probe-grown", action="store_true",
                        help="Run probe v2 (ZM7): grown Gita+Sangram gold, normalised stems, same bar.")
    parser.add_argument("--out-json", type=Path, default=None, help="Write probe JSON sidecar to this path.")
    args = parser.parse_args()

    if args.probe_multisource:
        probe_multisource(args.build_frozen, args.out_json)
        return
    if args.probe_grown:
        needed = [DEFAULT_GITA, SANGRAM_TP_DATA / "annotations_full.tsv",
                  SANGRAM_TP_DATA / "validation_sample.tsv", SANGRAM_BV_EXEMPLARS]
        missing = [pp for pp in needed if not pp.exists()]
        if missing:
            parser.error("probe-grown inputs not found: " + ", ".join(str(pp) for pp in missing))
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
    if args.legacy_gold:
        legacy_gold(args.gold)
        return
    with args.gold.open(encoding="utf-8", newline="") as f:
        header = csv.DictReader(f, delimiter="\t").fieldnames or []
    if "stem1_norm" in header and "gold_class" in header:
        probe_frozen_gold(args.gold)
    else:
        legacy_gold(args.gold)


if __name__ == "__main__":
    main()
