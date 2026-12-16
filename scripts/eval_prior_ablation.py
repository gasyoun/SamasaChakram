#!/usr/bin/env python3
"""Type-order prior ablation (SC-H2): tatpurusa vs. bahuvrihi disambiguation.

Legacy modes (kept for reproducibility): without --gold, summarizes
`base_productivity.tsv` - VACUOUS since 15-12-2026 (counts are positional
pūrvapada/uttarapada, the TP/BV scoring looks up class roles; the table carries
no type label by ADR 0002). With --gold <tsv> (stem1, stem2, gold_class), compares
an always-tatpurusa baseline against that same vacuous prior.

Current probe (dataset-reuse ch.2): `--probe-gita [PATH]` runs a seeded
stratified holdout on kosha `gita_morphology_gold.tsv`, predicting the
ask_bv_role branch (yes=Bahuvrihi, no=TP/KD side) from per-stem1 class counts,
with an abstention grid (support >= S, majority >= T) and a canonical
clickthrough simulation (drumam.js CANONICAL_DB + KNOWN_SPLITS/ATTESTED_SPLITS)
as the circularity/harm guard. `--out-json PATH` writes the sidecar.

ZM7 additions (16-12-2026, reports/TYPE_PRIOR_PROBE_16-12-2026.md):
`--with-extra-gold` merges every typed TP/BV source left in the estate (Scharf
Ramopakhyana gold, trainer entries, Systema pack); DCS cannot supply typed
bahuvrīhis today (dcs-conllu is morphology-only, the Kompozity pool has no
verified type). `--stem-norm` (default) applies ONE stem1 key to both sides;
`--no-stem-norm` reproduces the 15-12-2026 numbers exactly.

Predeclared PASS bar for wiring (issue #161): a gate variant with support>=3,
majority>=0.7, coverage>=30% of test rows, answered accuracy>=90%, gains>harms.
Anything else is DEFER.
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
TRAINER_JS = REPO_ROOT / "drumam" / "src" / "trainer_data.js"
SYSTEMA_PACK = REPO_ROOT / "data" / "systema_samasa_pack.json"
SCHARF_GOLD = REPO_ROOT / "samasacakra" / "top1000" / "data" / "scharf_gold.tsv"
SEED = 20261215
BINARY = ("tatpurusa", "bahuvrihi")


def norm_stem1(stem: str) -> str:
    """ONE stem1 key for both sides of the prior (GTD ZM7).

    The Gita gold takes stem1 from the hyphenated compound lemma ('rāja-…',
    'ātma-…'), while KNOWN_SPLITS/ATTESTED_SPLITS store citation stems
    ('rājan', 'ātman', 'deva(pūjaka)'). Without alignment the same first
    member lands in two different buckets. Rules, in order:
      1. lowercase, strip;
      2. drop parenthetical glosses   deva(pūjaka) -> deva;
      3. drop visarga/anusvāra residue;
      4. nañ before a vowel 'an' -> 'a' (the negative particle is one member);
      5. elide a stem-final nasal after a vowel when >3 chars remain
         rājan -> rāja, ātman -> ātma (but man stays man: at length 3 the
         merge cost more canonical harms than it recovered answers - measured
         16-12-2026, variant sweep A-D, see the ZM7 report).
    The probe reports gains/harms so every merge is measured, never assumed
    harmless.
    """
    s = (stem or "").strip().lower()
    s = re.sub(r"\([^)]*\)", "", s).strip()
    s = s.rstrip("ḥṃ")
    if s == "an":
        return "a"
    if len(s) > 3 and s[-1] in "nm" and s[-2] in "aāiīuūeo":
        s = s[:-1]
    return s


def _compound_key(lemma: str) -> str:
    """Letter-only key to dedupe a compound across sources ('rājasevakaḥ' ==
    'rāja-sevaka')."""
    s = re.sub(r"[^A-Za-zāīūṛṝḷḹēōṃḥśṣṭḍṇñṅĀĪŪṚḸĒŌ]", "", lemma or "").lower()
    return s.rstrip("ḥṃ")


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

def load_gita_compounds(path: Path, stem_norm: bool = True) -> tuple[list[dict], dict]:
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
        stem1 = lemma.split("-")[0].strip().lower()
        compounds.append({"lemma": lemma, "stem1": norm_stem1(stem1) if stem_norm else stem1,
                          "gold": gold, "source": "gita"})
    meta = {"gold_rows_total": n_rows, "gold_compounds": len(compounds), "ambiguous_lemmas_dropped": ambiguous}
    return compounds, meta


def _first_member(text: str) -> str:
    """First member out of a teaching 'comp' string: 'rājan (царь) + sevaka'."""
    first = (text or "").split("+")[0]
    return re.sub(r"\([^)]*\)", "", first).strip()


def load_extra_gold(stem_norm: bool = True) -> list[dict]:
    """Typed TP/BV compounds from every machine-readable source beyond the Gita.

    Sources (all committed in this repo):
      - samasacakra/top1000/data/scharf_gold.tsv - Scharf 2003 Ramopakhyana
        compound analysis (coarse type + hyphenated form).
      - drumam/src/trainer_data.js TYPE_QUESTIONS - curated teaching entries
        (type + member glosses).
      - data/systema_samasa_pack.json - the Systema teaching pack items.
    Only rows whose type maps cleanly onto the probe's binary (tatpurusa /
    bahuvrihi) are taken; karmadhāraya, dvandva, avyayībhāva rows are skipped
    because ask_bv_role is a TP-vs-BV branch, not a four-way classifier.
    """
    out: list[dict] = []

    def add(lemma: str, stem_raw: str, type_label: str, source: str, group: str = "") -> None:
        # 'en'/'ru' rows are English/Russian teaching parallels, not Sanskrit gold.
        if (group or "").lower() in {"en", "ru"}:
            return
        t = (type_label or "").lower()
        if "bahuvr" in t:
            gold = "bahuvrihi"
        elif "tatpuru" in t:
            gold = "tatpurusa"
        else:
            return
        stem1 = stem_raw.strip().lower()
        lemma = re.sub(r"\[[^]]*\]", "", lemma or "").strip()
        if not lemma or not stem1:
            return
        out.append({"lemma": lemma, "stem1": norm_stem1(stem1) if stem_norm else stem1,
                    "gold": gold, "source": source})

    if SCHARF_GOLD.exists():
        with SCHARF_GOLD.open(encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f, delimiter="\t"):
                form = (row.get("form") or "").strip()
                if "-" not in form:
                    continue
                add(form, form.split("-")[0], row.get("coarse") or "", "scharf")

    trainer_src = TRAINER_JS.read_text(encoding="utf-8") if TRAINER_JS.exists() else ""
    for m in re.finditer(
            r"\{\s*compound:'([^']+)'.*?comp:'([^']+)'.*?type:'([^']+)'.*?group:'([^']+)'",
            trainer_src, re.S):
        add(m.group(1), _first_member(m.group(2)), m.group(3), "trainer", m.group(4))

    if SYSTEMA_PACK.exists():
        pack = json.loads(SYSTEMA_PACK.read_text(encoding="utf-8"))
        for item in pack.get("items") or []:
            add(item.get("compound") or "", _first_member(item.get("comp") or ""),
                item.get("type") or "", "systema-pack", item.get("group") or "")
    return out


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


def canonical_words(stem_norm: bool = True) -> list[dict]:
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
            stem1 = stem1.strip().lower()
            out.append({"lemma": word, "stem1": norm_stem1(stem1) if stem_norm else stem1,
                        "gold": gold})
    return out


def re_finditer_pairs(text: str):
    return re.findall(r"'([^']+)'\s*:\s*\[\s*'([^']*)'\s*,\s*'([^']*)'\s*\]", text)


def probe_gita(path: Path, out_json: Path | None, stem_norm: bool = True,
               with_extra: bool = False) -> dict:
    compounds, meta = load_gita_compounds(path, stem_norm)
    meta["gita_compounds"] = len(compounds)
    extra = load_extra_gold(stem_norm) if with_extra else []
    extra_deduped = 0
    if extra:
        seen = {_compound_key(c["lemma"]) for c in compounds}
        for item in extra:
            key = _compound_key(item["lemma"])
            if key in seen:
                extra_deduped += 1
                continue
            seen.add(key)
            compounds.append(item)
        compounds.sort(key=lambda c: c["lemma"])
    meta["gold_compounds"] = len(compounds)
    meta["stem_norm"] = stem_norm
    meta["extra_gold"] = {
        "requested": bool(with_extra),
        "by_source": dict(Counter(e["source"] for e in extra)),
        "deduped_against_gita": extra_deduped,
        "added": sum(1 for c in compounds if c.get("source") != "gita"),
    }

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

    full_counts = stem_counts(compounds)
    canon = canonical_words(stem_norm)
    canon_ungated = evaluate(full_counts, canon, support_min=1, majority_min=0.0) if canon else None
    canon_gated = evaluate(full_counts, canon, support_min=3, majority_min=0.7) if canon else None

    transfer = None
    extra_rows = [c for c in compounds if c.get("source") != "gita"]
    if extra_rows:
        gita_only = [c for c in compounds if c.get("source") == "gita"]
        transfer = evaluate(stem_counts(gita_only), extra_rows, support_min=3, majority_min=0.7)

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
        "extra_gold_transfer": transfer,
    }

    print("# SC-H2 Type-Prior Probe on Gita Gold (per-stem1 prior, holdout)")
    if with_extra:
        print(f"extra gold: added={result['meta']['extra_gold']['added']} "
              f"deduped={extra_deduped} by_source={result['meta']['extra_gold']['by_source']}")
    print(f"compounds={meta['gold_compounds']} (ambiguous dropped={meta['ambiguous_lemmas_dropped']}) "
          f"stem_norm={stem_norm} train={len(train)} test={len(test)} baseline_acc={base_acc:.4f}")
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
    if transfer:
        print(f"transfer (Gita prior -> extra gold, gate 3/0.7): answered={transfer['answered']} "
              f"coverage={transfer['coverage']:.3f} acc={transfer['accuracy_answered']:.4f} "
              f"gains={transfer['gains']} harms={transfer['harms']}")
    print(f"VERDICT vs predeclared bar: {'PASS' if passing else 'DEFER'}")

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
    parser.add_argument("--out-json", type=Path, default=None, help="Write probe JSON sidecar to this path.")
    parser.add_argument("--with-extra-gold", action="store_true",
                        help="Merge the typed TP/BV gold from the other committed sources (Scharf, trainer, Systema pack) - GTD ZM7.")
    parser.add_argument("--stem-norm", dest="stem_norm", action="store_true", default=True,
                        help="One stem1 key on both sides of the prior (default since GTD ZM7).")
    parser.add_argument("--no-stem-norm", dest="stem_norm", action="store_false",
                        help="Reproduce the 15-12-2026 numbers exactly (raw stem1 keys).")
    args = parser.parse_args()

    if args.probe_gita is not None:
        if not args.probe_gita.exists():
            parser.error(f"gita gold not found: {args.probe_gita} (pass --probe-gita <path>)")
        probe_gita(args.probe_gita, args.out_json, stem_norm=args.stem_norm,
                   with_extra=args.with_extra_gold)
        return
    if args.gold is None:
        legacy_summary()
        return
    legacy_gold(args.gold)


if __name__ == "__main__":
    main()
