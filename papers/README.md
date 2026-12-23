# SamasaChakram ACL/EMNLP Manuscript (`papers/`)

Draft ACL/EMNLP-style system and evaluation manuscript compiling `samasacakra/DATASHEET.md`, the `SC-H1`–`SC-H13` empirical ledger, and the Astra 6.3 Week 1–3 audit results inside `SamasaChakram/papers/`.

## Contents

- `samasachakram.tex` — main two-column XeLaTeX manuscript (`Charis SIL` with serif fallbacks for full IAST diacritics).
- `references.bib` — live-verified BibTeX entries (ACL Anthology IDs, DOIs, venues, page ranges).
- `samasachakram.pdf` — compiled camera-style draft PDF (`xelatex` + `bibtex` + `xelatex` × 2).

> **Bibliographic verification note (23-12-2026):** `references.bib` cites Nehrdich et al. (2024, *ByT5-Sanskrit*) under its verified ACL Anthology ID `2024.findings-emnlp.805` (pp. 13742–13751), correcting the stale `.820` reference present in `docs/SAMASACHAKRAM_RESEARCH_AGENDA.md`.

## Build

Run from `papers/`:

```bash
xelatex -interaction=nonstopmode -halt-on-error samasachakram.tex
bibtex samasachakram
xelatex -interaction=nonstopmode -halt-on-error samasachakram.tex
xelatex -interaction=nonstopmode -halt-on-error samasachakram.tex
```

The wheel figure in Appendix B references `../samasacakra/samasacakra-wheel.png` directly (no duplicated binary copy). Figures 1 and 2 are native `pgfplots`/`tikz` vector plots compiled from the verified JSON/report values.

## Scope & Integrity Notes

- Every empirical claim carries its explicit `N=` denominator and primary repository artifact path.
- Unexecuted human evaluation protocols (`Sitting A`: `SC-H8`, `SC-H10`, `human×human` `DATASHEET §6`; `Sitting B`: `SC-H4`, `SC-H9`) are explicitly marked pending/not yet executed.
- Neural `DepNeCTI` evaluation over the `N=19` approved *Klammerdiagramm* ASTs is explicitly marked `BLOCKED` (missing local PyTorch/`transformers` runtime and weights).
