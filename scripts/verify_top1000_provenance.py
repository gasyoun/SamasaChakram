"""Verify the committed top-1000 dataset's provenance chain (L5, bughunt 28-11-2026).

Offline, deterministic prefix of the pipeline: re-derive the fewshot/holdout
split and the combined ranked list from the documented canonical inputs and
compare them against the published samasacakra/top1000/data/top1000_typed.tsv
(rank, compound, members, freq). The live-JEV tail (type predictions,
validation kill-gate) is NOT re-derivable offline - its provenance lives in
the TSV's decision_path column and the manifest sha256 pin.

Inputs (canonical homes, see samasacakra/top1000/PROVENANCE.md):
  cmps.csv      VisualDCS @ HEAD:derived-data/Kompozity/cmps.csv (git blob,
                extracted to a temp dir - never materialized in this repo)
  freq          csl-apidev simple-search/wf0/word_frequency_norm.txt (SLP1)
  lemma_freq    kosha data/frequency/lemma_frequency.tsv
  gold_base     SanskritGrammar sangram/articles (tatpurusha/data/...)

Exit codes: 0 = chain verified, 2 = drift detected (report still written),
1 = infrastructure failure (missing inputs etc).
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOP = ROOT / "samasacakra" / "top1000"
ESTATE_ROOTS = [ROOT.parent] + ([Path(os.environ["ESTATE_ROOT"])] if os.environ.get("ESTATE_ROOT") else [])


def _resolve(*candidates: Path) -> Path:
    for c in candidates:
        if c.exists():
            return c
    raise SystemExit(f"1 none of the candidate paths exists: {candidates}")


def _estate(rel: str) -> Path:
    return _resolve(*[r / rel for r in ESTATE_ROOTS])


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def extract_cmps_from_git(repo: Path, blob: str, dest_dir: Path) -> Path:
    out = dest_dir / "cmps.csv"
    with out.open("wb") as fh:
        rc = subprocess.call(["git", "-C", str(repo), "cat-file", "blob", blob], stdout=fh)
    if rc != 0 or out.stat().st_size == 0:
        raise SystemExit(f"1 git cat-file failed for {blob} in {repo}")
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--cmps-repo", default=str(_estate("VisualDCS")))
    ap.add_argument("--cmps-blob", default="HEAD:derived-data/Kompozity/cmps.csv")
    ap.add_argument("--freq", default=str(_estate("csl-apidev/simple-search/wf0/word_frequency_norm.txt")))
    ap.add_argument("--lemma-freq", default=str(_estate("kosha/data/frequency/lemma_frequency.tsv")))
    ap.add_argument("--gold-base", default=str(_estate("SanskritGrammar/sangram/articles")))
    ap.add_argument("--report-dir", default=str(ROOT / "reports"))
    args = ap.parse_args()

    sys.path.insert(0, str(TOP))
    from build_top1000 import combine_rankings, rank_from_lemma_proxy, rank_from_wordfreq
    from gold import load_h989, split_fewshot

    tsv_path = TOP / "data" / "top1000_typed.tsv"
    manifest = json.loads((TOP / "data" / "top1000_manifest.json").read_text(encoding="utf-8"))
    rules = json.loads((TOP / "rules.json").read_text(encoding="utf-8"))

    with tempfile.TemporaryDirectory(prefix="top1000-provenance-") as tmp:
        cmps = extract_cmps_from_git(Path(args.cmps_repo), args.cmps_blob, Path(tmp))
        inputs = {"cmps.csv": cmps, "word_frequency_norm.txt": Path(args.freq),
                  "lemma_frequency.tsv": Path(args.lemma_freq)}
        input_hashes = {name: sha256(p) for name, p in inputs.items()}
        input_hashes["gold_base"] = "dir:" + ",".join(
            f"{p.name}={sha256(p)}" for p in sorted((Path(args.gold_base) / "tatpurusha" / "data").glob("*.tsv")))

        gold = load_h989(Path(args.gold_base))
        fewshot, holdout = split_fewshot(gold, n=60, seed=20260715)
        measured = rank_from_wordfreq(cmps, inputs["word_frequency_norm.txt"], cap=1000,
                                      extra_stop=rules["avyaya_words"])
        proxy = rank_from_lemma_proxy(cmps, inputs["lemma_frequency.tsv"], cap=1000,
                                      extra_stop=rules["avyaya_words"])
        ranked = combine_rankings(measured, proxy, cap=1000)

    tsv_sha = sha256(tsv_path)
    tsv_rows = {}
    with tsv_path.open(encoding="utf-8") as fh:
        header = fh.readline().rstrip("\n").split("\t")
        assert header[:4] == ["rank", "compound", "members", "freq"], header
        for line in fh:
            p = line.rstrip("\n").split("\t")
            tsv_rows[int(p[0])] = (p[1], p[2], p[3])

    mismatches, matched = [], 0
    for r in ranked:
        want = (r["compound"], " ".join(r["members"]), str(r["freq"]))
        got = tsv_rows.get(r["rank"])
        if got == want:
            matched += 1
        elif len(mismatches) < 5:
            mismatches.append({"rank": r["rank"], "derived": want, "published": got})

    extra_published = sorted(set(tsv_rows) - {r["rank"] for r in ranked})
    manifest_ok = manifest.get("sha256") == tsv_sha
    basis_counts = {b: sum(r.get("basis") == b for r in ranked) for b in ("measured", "lemma_proxy")}

    verdict = "VERIFIED" if (matched == len(ranked) == len(tsv_rows) and not extra_published
                             and manifest_ok) else "DRIFTED"
    result = {
        "date": date.today().isoformat(),
        "verdict": verdict,
        "manifest_sha256_ok": manifest_ok,
        "published_rows": len(tsv_rows),
        "derived_rows": len(ranked),
        "matched": matched,
        "mismatches_first5": mismatches,
        "published_only_ranks": extra_published[:5],
        "basis_counts": basis_counts,
        "fewshot_n": len(fewshot), "holdout_n": len(holdout), "gold_n": len(gold),
        "inputs": input_hashes,
    }

    report_dir = Path(args.report_dir)
    report_dir.mkdir(parents=True, exist_ok=True)
    stem = f"TOP1000_PROVENANCE_{date.today().isoformat()}"
    (report_dir / f"{stem}.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    lines = [
        f"# Top-1000 provenance verification - {date.today().isoformat()}",
        "",
        f"Verdict: **{verdict}** · manifest sha256 pin: {'OK' if manifest_ok else 'MISMATCH'}",
        "",
        "| metric | value |", "|---|---|",
        f"| published rows (TSV) | {len(tsv_rows)} |",
        f"| derived rows (deterministic prefix) | {len(ranked)} |",
        f"| matched rank/compound/members/freq | {matched} |",
        f"| published-only ranks | {extra_published[:5] or 'none'} |",
        f"| basis counts derived | measured={basis_counts['measured']} lemma_proxy={basis_counts['lemma_proxy']} |",
        f"| gold/fewshot/holdout | {len(gold)}/{len(fewshot)}/{len(holdout)} |",
        "",
        "The live-JEV tail (type predictions, validation kill-gate) is not",
        "re-derivable offline; see samasacakra/top1000/PROVENANCE.md.",
        "",
        "```json", json.dumps(input_hashes, ensure_ascii=False, indent=2), "```",
    ]
    (report_dir / f"{stem}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps({k: result[k] for k in ("verdict", "matched", "derived_rows", "published_rows")},
                     ensure_ascii=False))
    return 0 if verdict == "VERIFIED" else 2


if __name__ == "__main__":
    sys.exit(main())
