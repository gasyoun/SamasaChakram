# H8813 — SamasaChakram assessed compound and vigraha transfer pilot: delivery receipt

_Created: 07-12-2026 · Last updated: 07-12-2026_

**Handoff:** [H8813](https://github.com/gasyoun/Uprava/blob/main/handoffs/H8813-DeepSeek_SamasaChakram_december-assessed-compound-transfer-pilot_04.12.26.md) · **Set version** 1.0.0 · **Rubric** `vigraha-rubric@1.0.0` · **Readout** 1.0.0

**Status:** prepared and gated — ready for one existing-group pilot; **not** live, because teacher time is unconfirmed (handoff fail condition).

_Dr. Mārcis Gasūns_

## What exists now

| Artifact | Path | Role |
|---|---|---|
| Item set + rubric + readout + time record (single source) | `samasacakra/assessment_data.json` | versioned data; everything else is generated from it |
| Generator | `samasacakra/build_assessment.py` | renders the page and the CSV blank (stdlib, deterministic) |
| Acceptance gate | `samasacakra/check_assessment.py` | 68 checks: contract + positive/negative controls + byte-identical re-render |
| Published page | `docs/ocenka/index.html` | the item set, both rubric scales, readout template, teacher time, open gates |
| Readout blank | `docs/ocenka/readout_template.csv` | header only — attempts live in Systema, never here |
| Local contract | `docs/SAMASA_LEARNING_ARCHITECTURE.md` § «Оцениваемый пилот: местный контракт» | the four rules the pilot must not break |

## Changed

- New versioned assessment set 1.0.0 with **four** items: three from the approved five-lesson scope (simple, nested, context-dependent) plus **one unseen transfer item**, all scored by the same rubric.
  - **A · rāja-bhāryā** — simple; `Lowe 2015, § 7, e98, (44)–(45)`; occurrence `lowe2015-s7-e98-44-45`; ṣaṣṭhī-tatpuruṣa, `rājño bhāryā`; frequency T6 = 26 097 · 40.56 %.
  - **B · adhara-vicaraṇa- / daśana-darśane** — nested; `Lowe 2015, § 7, e98, (46)–(48)`; occurrence `lowe2015-s7-e98-46-48`; itaretara-dvandva over two ṣaṣṭhī-tatpuruṣas; two defensible records of the same analysis accepted (B1, B2); frequency Di ≈ 9 % (conspectus § 14 estimate, explicitly not a measured share).
  - **C · rāmeśvaraḥ** — context-dependent; conspectus §§ 4.1.6 / 5.1.5 / 9 + the ISCLS 2026 pair; occurrence `iscls2026-ramesvara-pair`; **two** approved analyses (C1 ṣaṣṭhī-tatpuruṣa, C2 bahuvrīhi) accepted with equal standing when the learner names the context; frequency Bs6 = 4 113 · 6.39 % (covers C2 only — stated on the page).
  - **D · śītoṣṇam** — unseen transfer; `teaching-pack/example_pack_manifest.json` entry `sitosna` (MG vote D6), occurrence `leitan-ubhayapada-sitosna`; viśeṣaṇobhayapada-karmadhāraya with the `ca…ca` vigraha idiom; **frequency explicitly unavailable** (no Table-5 tag for `ubhayapada`; K1 is `viśeṣaṇapūrvapada` and does not transfer).
- Rubric `vigraha-rubric@1.0.0`: two 0–3 scales — **членение и класс** and **виграха: формула и её применение к узлу** — never collapsed into one score; partial credit at each level; alternate-analysis acceptance rule; versioned ruling path (attempt preserved, ruling added with evidence, applied to equivalent attempts); classifier-may-not-score rule.
- Teacher readout template with a de-identified `learner_code`, per-attempt rows, `frequency_opened` recorded on every item including the unseen one, and a `ruling_id` column for post-review acceptances.
- Teacher-time record with three separate rows — подготовка / занятие / проверка — planned and used, each with its own confirmation flag.
- Open gates rendered on the page: `teacher-time` (unconfirmed), `teacher-approval` (pending), `systema-lesson-id` (proposed; the reference scheme `systema://sanskrit-syntax/66.1/assessment/1.0.0/ITEM-x` is fixed, the Systema id is assigned by the teacher).
- Owning-contract update in `docs/SAMASA_LEARNING_ARCHITECTURE.md` (the portfolio package changes the local contract): rubric/analysis versioned separately, attempts never rewritten, classifier never scores, attempts stay in Systema, teacher time gate, rebuild/acceptance commands.

## Unchanged

- `samasacakra/pilot_data.json`, `samasacakra/samasacakra-taxonomy.json`, all five lessons, the wheel, the frequency page and `teaching-pack/` — the assessed set reads them and adds nothing to them.
- No learner data, no attempt data, no personal identifiers: the CSV ships a header only.
- No pricing, no second session, no paid workshop (Q197/Q199 stay out of scope until measured transfer).

## Checks

```
python3 samasacakra/check_assessment.py      → 68/68 checks passed · RESULT: PASS
python3 samasacakra/check_pilot.py           → 267/267 checks pass
python3 samasacakra/check_quiz.py            → QUIZ CHECK: PASS (7 markers, 2 pages, 58+ leaves)
python3 scripts/check_example_pack.py        → RESULT: PASS — 0 hard failures
python3 samasacakra/build_assessment.py      → page + CSV re-render byte for byte
```

**Positive control:** the committed data validates clean against every contract rule, and every taxonomy leaf, frequency number and denominator is re-derived from `pilot_data.json` / `samasacakra-taxonomy.json` rather than trusted.

**Negative controls (the gate must refuse, and does — 12 mutations, each refused):** missing source locator · unknown taxonomy leaf · classifier assigns a score · percentage on the item declared unavailable · drifted measured frequency count · unseen item copied from a taught lesson · gate claiming confirmed time the record calls unconfirmed · time confirmed without per-field confirmation · rubric total out of step with its skills · readout losing the `frequency_opened` column · classifier allowed to score in the rubric text · two skills collapsed into one.

**Manual break-and-restore probe:** a deliberately wrong leaf in ITEM-C turned the gate to `65/68 · RESULT: FAIL` with the exact locator; restoring the file returned `68/68 · RESULT: PASS`.

## Risks

- **Teaching content is not yet teacher-approved.** Every class label, vigraha and formula is copied from an already-shipped, already-reviewed source (lessons 1–3; example pack MG vote D6), but the *selection* of these four items and the two 0–3 scales are new and wait for the teacher's ruling. Until then the page presents a set, not an active scale.
- **Context supply is thin for A and B.** Lowe's (44)–(48) are syntactic examples, not running text; the page says so in each item's context block instead of inventing a sentence. C's two contexts are constructed teaching contexts over a real ISCLS pair. D's head «вода» is an editorial reconstruction in brackets. If the teacher wants textual occurrences only, A and B must be re-pinned to a text passage before the pilot — that is a deliberate, visible gap, not a silent one.
- **Systema reference scheme is proposed, not live.** `systema://sanskrit-syntax/66.1/assessment/1.0.0/ITEM-x` carries lesson, occurrence and rubric version (Q196), but the Systema lesson id does not exist yet; progress tracking cannot be wired until the teacher creates it.
- **Teacher time unconfirmed** — the one handoff fail condition still open. Preparation, instruction and marking hours are blank by design.
- **Rollback:** delete `docs/ocenka/`, `samasacakra/assessment_data.json`, `build_assessment.py`, `check_assessment.py` and the architecture-doc section. Nothing else references them, so the removal is inert.

## Inspect

Open `docs/ocenka/index.html` first: version chips → the four items with their pins and accepted analyses → both rubric scales → readout template → teacher-time table (red, unconfirmed) → open gates → next review trigger.

## Landing

- **PR:** [#66](https://github.com/gasyoun/SamasaChakram/pull/66) — merged 07-12-2026 by `gasyoun`; merge commit `b4ea533`.
- **CI on the PR (all green):** CodeQL `Analyze (python)` · `Run Python tests` · secret-scan `scan` ×2 · changelog lint ×2 — run [47773359129](https://github.com/gasyoun/SamasaChakram/actions/runs/47773359129), [47773359147](https://github.com/gasyoun/SamasaChakram/actions/runs/47773359147), [47773359123](https://github.com/gasyoun/SamasaChakram/actions/runs/47773359123).
- **Re-run at the merged commit** (`b4ea533`): `check_assessment.py` 68/68 PASS (exit 0) · `check_pilot.py` 267/267 · `check_quiz.py` PASS · `check_example_pack.py` 0 hard failures · `build_assessment.py` re-render byte-identical (empty `git status`).
- **CHANGELOG:** bullet queued as [`changelog_queue/2026-12-07-120000-h8813-assessed-pilot.md`](../changelog_queue/2026-12-07-120000-h8813-assessed-pilot.md); lands in `[Unreleased]` at the next release cut.

## Residual — open gates, not claimed as done

- **Teacher capacity/time unconfirmed.** Preparation, instruction and marking hours are blank; the live pilot must not run until the teacher fills `teacher_time.fields`. Owner: the teacher; lane: this receipt § Risks.
- **Teacher approval of the four-item selection and the two 0–3 scales.** Until the ruling, the page presents a set, not an active scale.
- **Systema lesson id** — the `systema://…` scheme is fixed, the id is not created yet, so progress tracking cannot be wired.

These three are the handoff's own fail condition, kept open on purpose; the closed part is the *prepared* assessment and readout, not a live measurement.
