# top1000 — provenance of the committed dataset

_Input homes, hashes and the re-derivation recipe for
`samasacakra/top1000/data/top1000_typed.tsv` (L5, bughunt 28-11-2026).
All inputs live OUTSIDE this repo by design (regenerable/derived bulk stays
out of git); this file makes the chain re-derivable and auditable._

## Inputs

| file | canonical home | license | sha256 (as of 21-12-2026) |
|---|---|---|---|
| `cmps.csv` | [VisualDCS `derived-data/Kompozity/cmps.csv`](https://github.com/gasyoun/VisualDCS/blob/main/derived-data/Kompozity/cmps.csv) (git blob `217ae1ff`, 15 230 683 B; extracted on demand, never materialized here) | CC BY-SA 4.0 ([kosha dataset `dcs-compound-dictionary`](https://github.com/gasyoun/kosha/blob/main/data/manifest/datasets.json)) | `68d542bf…0a94b53` |
| `word_frequency_norm.txt` | [sanskrit-lexicon/csl-apidev `simple-search/wf0/word_frequency_norm.txt`](https://github.com/sanskrit-lexicon/csl-apidev/blob/main/simple-search/wf0/word_frequency_norm.txt) — SLP1 token frequency (same file named in `build_top1000.rank_from_wordfreq`) | CC BY 4.0 | `7a260bf4…825280d` |
| `lemma_frequency.tsv` | [kosha `data/frequency/lemma_frequency.tsv`](https://github.com/gasyoun/kosha/blob/main/data/frequency/lemma_frequency.tsv) (registered kosha dataset, release asset) | CC BY 4.0 | `c07f6a02…5ceccef` |
| H989 gold base | [SanskritGrammar `sangram/articles/tatpurusha/data/`](https://github.com/gasyoun/SanskritGrammar/blob/main/sangram/articles/tatpurusha/data/) (`annotations_full.tsv` `da248184…`, `validation_sample.tsv` `948416b1…`) | Sangram P4 dual-annotator gold (pass A) | dir-pinned in the probe report |

Full hashes: [`reports/TOP1000_PROVENANCE_2026-12-21.json`](../../reports/TOP1000_PROVENANCE_2026-12-21.json).

## Intermediates — what regenerates and what does not

| artifact | status |
|---|---|
| `fewshot.json`, `ranked.json` | deterministic (seed `20260715`, `n=60`); regenerable offline; NOT committed (regenerable bulk out of git) |
| `validation.json`, `predictions.jsonl` | **live-JEV artifacts** (paid batched classification); NOT re-derivable offline; their provenance lives in the published TSV's `decision_path` column + the manifest sha256 pin |

## Recipe

```bash
# verification probe (offline): re-derives the ranking prefix and compares
# it against the published TSV; writes a dated report
python scripts/verify_top1000_provenance.py          # exit 0 = VERIFIED

# full pipeline (the --run tail costs money: live JEV calls)
python samasacakra/top1000/run_pipeline.py \
  --cmps   <extracted VisualDCS cmps.csv> \
  --freq   ../csl-apidev/simple-search/wf0/word_frequency_norm.txt \
  --lemma-freq ../kosha/data/frequency/lemma_frequency.tsv \
  --gold-base ../SanskritGrammar/sangram/articles
```

`cmps.csv` extraction (one command, to a temp dir):

```bash
git -C ../VisualDCS cat-file blob HEAD:derived-data/Kompozity/cmps.csv > "$TMPDIR/cmps.csv"
```

## Verification evidence (21-12-2026)

`scripts/verify_top1000_provenance.py` → **VERIFIED**: derived ranking prefix
matches the published TSV **1000/1000** rows (rank, compound, members, freq);
manifest sha256 pin OK; derived basis split `348 measured / 652 lemma_proxy`
== published `top1000_manifest.json`. Report:
[`reports/TOP1000_PROVENANCE_2026-12-21.md`](../../reports/TOP1000_PROVENANCE_2026-12-21.md).

## Honest caveats

- Input hashes are as-of-today. The original run (late 11-2026) predates
  input-hash recording, so byte-identity of the inputs used THEN is not
  independently provable — but the derivation matching the published
  artifact 1000/1000 pins the whole chain end-to-end NOW; any future input
  drift will flip the probe to `DRIFTED` instead of failing silently.
- The probe is a dated evidence tool, not a CI gate: it never blocks, it
  reports. Re-run it after touching any upstream input.
- `word_frequency_norm.txt` carries a UTF-8 BOM; readers must use
  `utf-8-sig` (as `rank_from_wordfreq` does).
