# SC-H5 Corpus Gini & Pareto — Corpus Population Lens (2026-12-16)

_Created: 16-12-2026 via plan unit A3 ([docs/plans/2026-12-16-samasachakram-next-implementation-plan.md](../docs/plans/2026-12-16-samasachakram-next-implementation-plan.md), revised by PR #178) · Owner: `gasyoun/SamasaChakram`_

Recomputable via:

```bash
python scripts/build_corpus_population.py --check   # aggregates vs the gitignored mirror
python samasacakra/build_frequency.py               # page rebuild (byte-parity canary)
python samasacakra/check_frequency.py               # 113 checks incl. corpus parse-back
python samasacakra/check_frequency.py --selftest    # 6 mutations, all refused
```

## What replaced the placeholder

Pre-A3 `evaluate_corpus_gini()` padded `10` pilot_data entries with `48` zeros and
computed the Gini over that padding — the number measured the placeholder, not the
corpus. Now:

1. **Leaf-level (certified/uncertified split):** the Gini runs over the
   **certified paper-table shares only** (`kind=share`, ADR 0002 exact-match
   discipline); the uncertified leaves are reported as `uncertified_leaves`
   and are **not folded in as zeros** (`gini_certified_shares`,
   `gini_scope_note`).
2. **Corpus population lens (new, unit A3):** the committed
   [`samasacakra/corpus_population.json`](../../samasacakra/corpus_population.json)
   carries the corpus compound-population aggregates, recomputable by
   [`scripts/build_corpus_population.py`](../../scripts/build_corpus_population.py)
   (`--check` parity) from the license-gated mirror.

## Corpus population (Kompozity names.csv — proper-name compounds)

| Indicator | Value |
|---|---:|
| Distinct rows / deduped forms | 168,880 / 168,481 |
| Total corpus occurrences (DCS) | 285,526 |
| Form-frequency Gini (Lorenz) | 0.3794 |
| Top-decile share of occurrences | 41.67% |
| Hapax forms (1 occurrence) | 137,432 (81.4%) |
| Most frequent form | 863 |

Member-count histogram (rows): 2-member 118,212 (70.0%) · 3-member 34,663
(20.5%) · 4+ 16,003 (9.5%) · 1-member 2 (labeling artifact, disclosed).

Provenance: kosha row `dcs-compound-dictionary` (tier=public, CC BY-SA 4.0);
mirror = VisualDCS backup branch `backup/pre-filter-repo-H5884-2026-10-04`
(pre-H5884 filter-repo; the file is absent from the current default branch),
sha256 in the committed JSON; gitignored `.cache/kompozity/names.csv`
(90,495,149 bytes).

## Explicit limits (pre-registered)

1. **Proper-name scope.** names.csv is the *proper-name* compound table
   (kosha: "DCS proper-name compound splits with frequency vectors"). The
   *general* compound frequency table does not exist upstream: cmps.csv
   (401,478 splits, tracked on the default branch) carries splits without
   frequencies. The corpus Gini therefore describes the proper-name
   population — it is **not** a 58-leaf occurrence distribution.
2. **Per-leaf corpus occurrence mapping stays blocked** by two fences: no
   general frequency table upstream, and leaf typing is bound by the top1000
   legacy gate (0/1000 zero-shot deterministic coverage) — an LLM typing
   program over corpus forms is a separate decision, not part of this unit.
3. The classifier-derived top1000 counts are not mixed in anywhere (ADR
   0002/0003 separation): the population lens is corpus-attested only.
4. `names.csv` rows are upstream dumps ("builder: unknown (pre-2026 dump)"):
   the 2 single-member rows and 399 duplicate surfaces are disclosed, not
   corrected.

## Verification evidence (run 2026-12-16)

- `check_frequency.py`: **113/113 checks pass** (new: corpus section present,
  N re-parses, total occurrences re-parse, form gini re-parses, scope note
  verbatim).
- `--selftest`: **6 mutations, 6 controls PASS** — a mutated corpus N is
  refused by the new parse-back check.
- `build_corpus_population.py --check`: committed aggregates match the fresh
  recomputation from the mirror.
- Unit tests: `scripts/test_eval_samasachakram.py` 8/8 (new: certified/
  uncertified split without zero-padding; committed-store reader).
