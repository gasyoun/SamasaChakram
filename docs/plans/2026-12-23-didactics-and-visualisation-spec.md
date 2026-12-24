# Unified Didactics & Visualisation Spec (Wheel → Atlas → Drumam)

_Created: 23-12-2026 · Status: design spec + working Core 8 prototype (`docs/didactics-proto/index.html`) · Aligned via `/grill-me` (8 decisions) · Base: `origin/main` `be9ea98`_

## 1. Context & Empirical Motivation

Three repository findings directly shape how Sanskrit compound (*samāsa*) pedagogy and visualisation must work together:

1. **Multi-member compounds are compositional, not dictionary lookups (`SC-H12`):** Across `top1000_typed.tsv` (`N=1,000`), exact-form absence from Cologne MW/PWG jumps from `0.5466` (`2`-member) to **`0.9910`** (`3`-member) and **`1.0000`** (`4+`-member). Intermediate readers cannot rely on glossaries past 2 members; they need visual bracket unpacking.
2. **Right-to-left reading ≠ right-branching constituency (`SC-H1`):** Over `N=19` approved *Klammerdiagramm* ASTs, pure `right_branching` recovers only `4/47` (`8.5%`) internal spans on `n>=3`, and **both** monotonic baselines score `0/10` EM on `n>=4`. Diagrams must reveal true nested/flat grouping rather than flattening left-to-right or blindly chaining right-to-left.
3. **Zero-harm & honest-frequency invariants (`ADR 0002`, `0003`, `0007`, `0008`):** Only `5/58` leaves carry certified Table-5 shares (`T6`, `K1`, `Bs6`, `Tn`, `U`; Kulkarni & Kumar 2013, `≈64k` binary compounds); semantic hints in live `Drumam` require `0` harmful hints across all `3,060` reachable states (`71.0%` coverage on 23-12-2026); `CANONICAL_DB` stays anchored to Leitan (`51+16+8=75` §§ reconciliation).

This spec aligns existing quick wins ([`DIDACTICS_BACKLOG.md`](../DIDACTICS_BACKLOG.md)), the **Month-2 Comparative Atlas** ([`2026-12-19-atlas-month-2.md`](2026-12-19-atlas-month-2.md)), and the **Month-3 *Drumam* Trainer** ([`2026-12-18-drumam-month-2.md`](2026-12-18-drumam-month-2.md)) around one unified learner loop.

---

## 2. Eight Locked Design Decisions (`/grill-me`, 23-12-2026)

| # | Axis | Decision | Consequence |
|---:|---|---|---|
| 1 | **Scope & horizon** | Unify the learner loop across **Wheel → Atlas → Drumam** | Single data contract linking taxonomy leaf, layered plate, contrast neighbors, and Socratic drill. |
| 2 | **Primary persona** | **Intermediate Sanskrit students** (know cases & basic sandhi; unpacking `2–4+` member compounds in real texts) | Skip elementary declension tables; emphasize constituent boundaries, syntactic relation, *vigraha* case choice, and ambiguity. |
| 3 | **Visual model** | **Layered interactive SVG** (*Klammerdiagramm*) | Static print/monochrome base plate + clickable numbered step-reveal (brackets **above**, *vigraha* slots **below**, R→L focus highlight). |
| 4 | **Hint & contrast rhythm** | **Direct question-only Socratic mode** | **Zero Yes/No spoilers** by default. Only diagnostic questions appear until the learner explicitly requests the full solution. |
| 5 | **Curriculum progression** | **Tiered 3-ring "reading route" overlay** | Ring 1: **Core 8** → Ring 2: **High-yield measured 5 + common 2-member** → Ring 3: **Rare & nested 3–4+ member**, preserving ADR 0002/0003 honesty. |
| 6 | **Script & accessibility** | **Dual-script toggle** (IAST default + Devanāgarī on hover/toggle, preserving step state) + **numbered monochrome badges** + **dashed ambiguity markers** | Switching script never resets progress; color never carries meaning alone (`①②③` + border style + text labels). |
| 7 | **Deliverable** | **This spec + working standalone prototype** for the **Core 8** subtypes | Prototype lives in [`docs/didactics-proto/index.html`](../didactics-proto/index.html) using real taxonomy and `atlas_comparisons.json` entries. |
| 8 | **CI gate coexistence** | **Standalone prototype now; toggleable Socratic UI in Month 3** | Zero churn to live `Drumam` gates (`clickthrough.test.mjs`, `hint_coverage_dashboard.mjs`). Month 3 adds `?hints=socratic\|yesno` so `yesno` remains the CI/teacher `ADR 0007` verification path. |

---

## 3. Unified Learner Loop (Wheel → Atlas → Drumam)

```text
Wheel (3-ring route, ADR 0002/0003 bands)
  └─> Layered Klammerdiagramm SVG (static base + numbered step reveal, R→L focus)
        └─> Socratic 4-Step Card (question-only: Split → Relation → Vigraha → Class)
              ├─> [Explicit "Reveal full solution"]
              │     ├─> Brackets + numbered vigraha slots + gloss + scholarly toggle
              │     └─> Contrastive Neighbor Drawer (Month-2 Atlas: 3 near-miss rivals)
              └─> Spaced Repetition Queue (Month-3 Drumam: Day 0 / Day 1 / Day 7)
```

### 3.1 Three-Ring Reading Route Overlay (Wheel)

Leaves stay at their canonical Leitan wheel positions (no coordinate churn). An optional ring overlay filters/highlights study order:

| Ring | Composition | Empirical / Pedagogical Basis |
|---|---|---|
| **Ring 1 — Core 8** | `dvitiya` (*grāmagataḥ*), `sasthi` (*rājaputraḥ*), `sasthyartha` (*pītāmbaraḥ*), `loc-bv` (*cakrapāṇiḥ*), `itaretara` (*rāmakṛṣṇau*), `samahara-dv` (*pāṇipādamukham*), `yatha` (*yathāśakti*), `vipsa` (*pratigrāmam*) | Covers all 4 classes; matches Month-3 *Drumam* target set (`64` tasks = `8 × 8`). |
| **Ring 2 — High-yield** | Remaining certified Table-5 tags (`K1`, `Tn`, `U`; `T6` already in Ring 1, `Bs6` already in Ring 1) + dictionary-anchored common `2`-member leaves | `SC-H5` (`44,702` certified tokens) + `SC-H12` (`45.3%` of `2`-member listed in MW/PWG). |
| **Ring 3 — Rare & nested** | Remaining `3–4+` member, *aluk*, *upapada*, *madhyamapadalopin*, and exocentric/suffixal leaves | `SC-H12` (`99.1%–100%` absent from MW/PWG) + `SC-H1` (`d >= 3` depth decay). |

> **ADR 0002/0003 guard:** Ring membership is a **pedagogical order**, never a corpus-share claim. Certified share badges (`≥20%`, `10–<20%`, `5–<10%`, `1–<5%`) appear **only** on the `5` exact-match Table-5 leaves; all other `53` leaves explicitly display `"нет сопоставимой доли"`.

### 3.2 Layered Interactive SVG Contract (`Klammerdiagramm`)

Every interactive plate extends the static SVG geometry with four additive layers (readable with JS disabled or printed monochrome):

1. **Base layer (always visible):** Compound tokens separated cleanly, IAST or Devanāgarī, zero spoiler labels.
2. **Boundary layer (Step 1):** Vertical split markers and top horizontal brackets spanning exact constituent groups; **solid** stroke for uncontested splits (including canonical flat 3-member *samāhāra dvandva* such as *pāṇipādamukham*), **dashed** stroke with text tag `"неоднозначно"` strictly where competing grammatical analyses exist (e.g., *pītāmbaraḥ* `karmadhāraya` vs. `bahuvrīhi`). Packaging notes (e.g., *yathāśakti* standalone vs. nested 9-token plate) live in `note`, not as ambiguity warnings.
3. **4-mode *pradhāna* layer (Step 2, revealed only after "Показать полный разбор"):** Before reveal, Step 2 displays a neutral diagnostic prompt (zero head-box spoiler). After reveal, renders exact Sanskrit headedness: `tp` → right member (*uttarapada*), `av` → left member (*pūrvapada / avyaya*, reading right → left), `bv` → dashed external badge **outside** the word (*anyapadārtha: yasya*), `dv` → **no** head box (*ubhayapada*, equal constituents).
4. **Linked *vigraha* layer (post-Reveal):** Brackets **above** the word, numbered *vigraha* slots **below** it (`① ② ③`), duplicating class colors via circular badges so monochrome print and colorblind readers lose zero information. Where traditional *vigraha* order reverses surface order (*yathāśakti*: `śaktim anatikramya`; *pratigrāmam*: `grāmaṃ grāmaṃ prati`), show an explicit `⇄` order note.
5. **Prototype scope note (23-12-2026):** `docs/didactics-proto/index.html` currently renders 1-level (pair / flat) diagrams only, with safe DOM construction (`textContent` / `replaceChildren`, zero `innerHTML`) and strict offline CSP; nested 3–4+ member SVG generation and alignment with the house hatched `klammerdiagramm` plates move to the Month-2 (`atlas`) generator.

### 3.3 Direct Question-Only Socratic Mode vs. Live `Drumam` Gates

- **Default learner mode (`socratic`):** On every step (`1. Границы`, `2. Связь`, `3. Виграха`, `4. Класс и подтип`), the UI displays **diagnostic questions only** — never `Yes/No`, never a class button highlight, never class marks/leaf IDs/share tags (`T6`, `Bs6`, `A1`, `· D`) on pills or bracket badges, and never an unmasked rival *vigraha*. Learners unlock the answer only by clicking **"Показать полный разбор"** (`R` shortcut), which simultaneously logs help usage in Month-3 local telemetry.
- **Editor / CI parity mode (`yesno`):** Existing `drumam/src/drumam.js::getAutoSuggestion()` stays untouched under `ADR 0007` (`ALL_STATES_HINT_HARM_BASELINE = 0`, `3,060` reachable states). In Month 3, `?hints=yesno` (or a dedicated editor toggle) keeps automated `clickthrough.test.mjs` and `hint_coverage_dashboard.mjs --check` passing verbatim while students experience `socratic` by default.

### 3.4 Contrastive Neighbor Drawer (Month-2 Atlas Reuse)

After **"Показать полный разбор"**, the card unlocks up to `3` near-miss rivals directly from `samasacakra/atlas_comparisons.json` (`174` directed choices once `58/58` complete):
- Shows both compounds **paired vertically/side-by-side** with matching bracket geometry (brackets above, *vigraha* below).
- Prints **similarity** (why learners confuse them) and **decisive difference** (the single grammatical test that separates them).
- Keeps unreviewed prototype pairings explicitly tagged `"черновик прототипа (ждёт сверки M2)"` (`yatha`, `vipsa`).

---

## 4. Accessibility, Script & Print Checklist

- **Dual-script state preservation:** Toggling IAST ⇄ Devanāgarī (`S` key or header button) updates every token, *vigraha* slot, and contrast card **in place** without resetting step index, Socratic notes, or reveal state. Hovering the main word previews the paired script.
- **Keyboard map:** `1`–`8` switch Core 8 items; `←` / `→` step backward/forward through layers; `S` toggles IAST/Devanāgarī; `R` reveals/hides full solution; `T` toggles light/dark theme.
- **Monochrome / Print (`@media print`):** Forces white background, black text, high-contrast solid vs. dashed bracket strokes, visible `①②③` numbers, and prints the full analysis + Socratic prompts cleanly on one sheet.
- **Screen-reader hygiene:** Hidden spoiler elements use `hidden` / `aria-hidden="true"` until explicitly revealed (matching Month-3 decision #12).

---

## 5. Rollout Sequencing & Acceptance Gates

| Phase | Deliverable | Gate / Proof |
|---|---|---|
| **Now (this PR)** | Unified spec (this file) + standalone Core 8 prototype [`docs/didactics-proto/index.html`](../didactics-proto/index.html) | Offline-clean HTML (zero CDNs), visual check (light/dark, IAST/Deva, print), all `16` repo CI gates green. |
| **Month 2 (`atlas`)** | Extend layered SVG contract + `atlas_comparisons.json` from `24` → `58` anchors (incl. `yatha`, `vipsa` pairs; MG ruled 24-12-2026 to keep the existing 9-token compound as the sole `yatha` plate). | `58/58` cards verified, `174` directed choices, `test_atlas_comparisons.py` green. |
| **Month 3 (`drumam`)** | Add `?hints=socratic\|yesno` flag (default `socratic`) in `drumam/src/drumam.js`, wire 4-step *vigraha* assembly + Day 0/1/7 queue for Core 8 (`64` items). | `clickthrough.test.mjs` (`0` harmful in `yesno` mode), `trainer.test.mjs`, `hint_coverage_dashboard.mjs --check`, `run_all_checks.py`. |
| **Sitting B (`SC-H4/H9`)** | Evaluate Socratic layered-SVG vs. static linear reading on learners (`N >= 20`). | Pre-registered protocol in [`SAMASACHAKRAM_RESEARCH_AGENDA.md`](../SAMASACHAKRAM_RESEARCH_AGENDA.md) §3B (no efficacy claims before trial!). |

---

## 6. Deferred Research Visualisations (Separate Scope)

Keep diagnostic/paper visualisations separate from the learner loop so learner screens stay uncluttered:
- `SC-H1`/`SC-H11` depth-decay & ECE bar chart (rendered as vector TikZ in `samasachakram.tex` Fig. 1, moved to private quarantine `Uprava/papers/_quarantine/gasyoun__SamasaChakram/papers/` per `#234`).
- `SC-H5` Lorenz step curve (live in `docs/chastotnosti/index.html` `#lorenz-58` and Fig. 2 in the quarantined manuscript).
- Optional future `docs/reports/` interactive 4×4 cross-family confusion matrix (`SC-H1`/`SC-H6`).

_Dr. Mārcis Gasūns_
