# Cross-Repo Reuse Map for SamasaChakram

_Created: 15-12-2026_

This document records concrete components, data sources, and tooling in sibling repositories that `SamasaChakram` should reuse instead of reimplementing locally.

## 1. `sanskrit-util` — Transliteration, Normalization, and Repo Hygiene

- **Repository:** `../sanskrit-util`
- **Python module:** `py/sanskrit_util/__init__.py` (`to_slp1`, `from_slp1`, `to_roman`, `form_key`)
- **JS module:** `js/index.mjs` and `js/sanskrit-util.global.js` (behaviour-identical port verified against `vectors/vectors.json`)
- **Where `SamasaChakram` can reuse it:**
  - Replace `indic_transliteration.sanscript` in `samasacakra/build_samasacakra.py`, `samasacakra/make_deva_subset.py`, and `samasacakra/top1000/build_top1000.py` to avoid maintaining a separate transliteration dependency (`requirements-test.txt` currently pins `indic-transliteration==2.3.82`).
  - Use `js/index.mjs` / `js/sanskrit-util.global.js` in `drumam/src/*` so Python build scripts and browser UI share identical SLP1/IAST/Devanāgarī conversion.
  - Consolidate `scripts/changelog_duplicate_bullets.py` and `scripts/changelog_released_headings.py`, which are currently duplicated between `SamasaChakram/scripts/` and `sanskrit-util/scripts/`.

## 2. `dcs-conllu` — Corpus Attestations and Compound-Split Evaluation

- **Repository:** `../dcs-conllu`
- **What to reuse:** CoNLL-U annotated Sanskrit corpus sentences, lemma/morphological tags, and compound boundaries.
- **Where `SamasaChakram` can reuse it:**
  - `samasacakra/top1000/` (`build_top1000.py`, `build_base_productivity.py`, `emit_leaf_attestations.py`) for attested compound frequencies and base-productivity counts.
  - `scripts/eval_sandhi_split.py` for evaluating compound-boundary segmentation against attested corpus splits.

## 3. `csl-orig` & `csl-apidev` — Lexical Glosses and Dictionary Evidence

- **Repositories:** `../csl-orig`, `../csl-apidev`
- **What to reuse:** Cologne Digital Sanskrit Lexicon (CDSL) headword data and lookup APIs.
- **Where `SamasaChakram` can reuse it:**
  - Grounding `samasacakra` leaf examples, `klammerdiagramm` worked examples, and `teaching-pack/` entries with attested dictionary glosses and headword citations.

## 4. `kosha` — Segmentation, Evidence Linking, and Sense Alignment

- **Repository:** `../kosha`
- **What to reuse:** `app/segmenter.py`, `app/evidence.py`, and `app/sense_align.py`.
- **Where `SamasaChakram` can reuse it:**
  - Structuring provenance/evidence links for compound analyses and aligning compound-member glosses with dictionary senses.

## 5. `WhitneyRoots` & `SanskritGrammar` — Roots and Grammatical Rules

- **Repositories:** `../WhitneyRoots`, `../SanskritGrammar`
- **What to reuse:** Verbal root/stem inventories (`WhitneyRoots`) and grammar-rule/errata/claim patterns (`SanskritGrammar`).
- **Where `SamasaChakram` can reuse it:**
  - Supporting `drumam/` morphological hints and `teaching-pack/` grammatical explanations.

## 6. `Systema-Sanscriticum` — Interactive Drill & SRS Delivery

- **Repository:** `../Systema-Sanscriticum`
- **What to reuse:** Interactive drill, quiz, and spaced-repetition (SRS) delivery patterns.
- **Where `SamasaChakram` can reuse it:**
  - Surfacing `samasacakra` and `drumam` compound-analysis exercises to learners.

## 7. `paired-eval` — Comparative Evaluation Harness

- **Repository:** `../paired-eval`
- **What to reuse:** `paired_eval/` runner and analysis utilities.
- **Where `SamasaChakram` can reuse it:**
  - Running controlled A/B comparisons for `scripts/eval_samasachakram.py`, `scripts/eval_sandhi_split.py`, and `scripts/eval_prior_ablation.py`.
