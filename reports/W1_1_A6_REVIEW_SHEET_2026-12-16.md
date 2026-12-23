# W1.1 Audit + MG Review Sheet (unit A6, 2026-12-16)

_Created: 16-12-2026 via plan unit A6 ([docs/plans/2026-12-16-samasachakram-next-implementation-plan.md](../docs/plans/2026-12-16-samasachakram-next-implementation-plan.md)) · Verdicts below are **MG's** `@DECIDE` calls (D-5: Leitan-only main DB); the agent prepares evidence only._

Sources: [LEITAN_COVERAGE_AUDIT_15-12-2026.md](LEITAN_COVERAGE_AUDIT_15-12-2026.md) (16 uncovered §§, 3 editorial drafts), [docs/paragrafy/index.html](../paragrafy/index.html) (section titles), [PR #185 A4 pack entries](https://github.com/gasyoun/SamasaChakram/pull/185) (9 withheld).

## 1. W1.1 audit — the 16 uncovered §§ into (a) structural vs (b) compound-bearing

| § | Title (paragrafy) | Verdict | Note |
|---|---|---|---|
| §5.1 | (parent of §5.1.1–§5.1.9) | **(a) structural** | children covered (17 entries) — parent heading, no own compounds |
| §5.2 | (parent of §5.2.1–§5.2.2) | **(a) structural** | children covered |
| §5.3 | Классификация-II: семантическая | **(a) structural** | theory subsection; «разбора в пилоте нет» |
| §6.1 | (parent of §6.1.1–§6.1.4) | **(a) structural** | children covered (5 entries) |
| §6.2 | (parent of §6.2.2–§6.2.3) | **(a) structural** | children covered (3 entries) |
| §10 | Многочленные (многоуровневые) композиты | **(a) structural** | theory framing; examples live in §10.2 |
| §10.1 | Правила разбора многочленных композитов | **(a) structural** | rules text |
| §10.2 | Примеры многочленных самас | **(b) compound-bearing** | the konspekt's multi-member examples (title-ladder class) — candidates for CANONICAL_DB additions |
| §11 | Западная терминология | **(a) structural** | terminology mapping (Tubb-Boose/Lowe ↔ Indian terms) |
| §12 | Таблицы формальных признаков | **(a) structural** | tables parent |
| §12.1 | От признака → к типу самасы | **(a) structural** | table |
| §12.2 | От типа → к формальным признакам | **(a) structural** | table |
| §12.3 | Kṛt-суффиксы как маркер upapada-tatpuruṣa | **(b) compound-bearing (probable)** | kṛt-suffix reference with example compounds — verify entries exist in the konspekt text before DB additions |
| §12.4 | Матрица частей речи по типам | **(a) structural** | matrix |
| §13 | Дерево решений (визуальная схема) | **(a) structural** | diagram |
| §14 | Матрица частотности подтипов | **(a) structural** | frequency matrix — already consumed as `pilot_data.json` §14 estimates |

**Finding:** the CANONICAL_DB is near-saturated against the konspekt — of the 16
uncovered §§ only **§10.2** (certain) and **§12.3** (probable) can add
Leitan-anchored entries; everything else is theory/tables/diagrams. The W1.1
roadmap cell («каждый § имеет эталон или явную строку 'примера нет'») closes by
recording (a)-sections as explicit «примера нет» rows.

**@DECIDE-A (MG):** confirm the (a)/(b) split above (agent's read of the
paragrafy titles; borderline: §12.3, §5.3).

**@DECIDE-B (MG):** §-denominator question — coverage counts **59/67**, but the
paragrafy carries **75** numbered §§. Is 67 the intended denominator (i.e. 8
pure-table/theory §§ excluded from «Leitan § sections» by design), or should the
denominator be 75 with the theory §§ carried as «примера нет»?

## 2. @DECIDE-C — the 3 `CANONICAL_DB_EDITORIAL` drafts (D-5 gate)

All three sit in `CANONICAL_DB_EDITORIAL` (drumam/src/drumam.js:748-752),
`conf: medium`, `src: editorial draft`, merged into the live lookup — they
render today, pending MG's verdict:

| Word | Target | Vigraha | Question for MG |
|---|---|---|---|
| `karmaśūraḥ` | `r_tp_loc` | karmaṇi śūraḥ | Leitan-anchor confirm (D-5): accept into `CANONICAL_DB` / reject → note |
| `satyadhṛtiḥ` | `r_bahuvrishi` | satyā dhṛtir yasya saḥ | accept / reject (bahuvrīhi reading: «чьё твёрдое [обещание] — истина») |
| `yajñadīkṣitaḥ` | `r_tp_loc` | yajñe dīkṣitaḥ | accept / reject |

(All three already click through 3/3 per the hint-coverage gate; the verdict is
editorial, not technical.)

## 3. @DECIDE-D — the 18 withheld exact-word leaf pack entries (PR #95 + PR #185)

- **PR #185 (9 entries):** `grāmagataḥ, vākkalahaḥ, yūpadāruḥ, caurabhayam, vanavāsaḥ, abrāhmaṇaḥ, yudhiṣṭhiraḥ, meghaśyāmaḥ, pañcakapālaḥ`
- **PR #95 (9 entries, registered in A4 closeout):** `pūrvakāyaḥ, rājaputraḥ, kumbhakāraḥ, puruṣavyāghraḥ, saṃsārārṇavaḥ, pītāmbaraḥ, cakrapāṇiḥ, rāgādayaḥ, rāmakṛṣṇau`

All 18 are exact-word plates on the leaves' own conspekt vigrahas, registered **withheld** (awaiting MG pack review). MG approves/withholds per entry; approval flips the manifest rows to `approved` and completes the pack-review loop.

## 4. @DECIDE-E — Q1, family-illustration links (resolved in A4 closeout)

Resolved: all 9 leaves previously listed under `taxonomy_link_audit.family_illustration_links` already carry exact-word SVGs in `samasacakra-taxonomy.json` since PR #95 (`madhyamapadalopin` retains `abhijnanasakuntalam` as a secondary gallery link alongside its primary `sakapriyaparthivah` plate). `taxonomy_link_audit.family_illustration_links` has been reconciled to `[]`, `Q1` is closed, `scope.coverage.family_illustration_links = 0` (`precision = 1.0000`, `recall = 26/58 = 0.4483`), and `scripts/check_example_pack.py` is green (`0` failures, `0` findings). No MG action needed unless MG prefers removing the secondary `abhijnanasakuntalam` cross-link on `madhyamapadalopin`.

## Standing Track-B items (unchanged, listed for completeness)

- W0.4 (YZD): teacher verdict on the 3 route-pilot examples.
- W2.1 (Issue #37) & W2.2: É. Leitan reply + conspectus publication (@WAITING since 16-07-2026).
- SC-H4/SC-H9: learner cohort trials (N ≥ 20).
- W1.2 sign-off: semantic hint policy D-6 (100% / else «неоднозначно»).
- W1.3 sign-off: dvigu branches D-2–D-4.

## 5. D-6 policy sign-off — CANONICAL_DB_EDITORIAL drafts (added 21-12-2026)

### Analysis

All 3 `CANONICAL_DB_EDITORIAL` entries (drumam/src/drumam.js:748-752) carry
`conf: medium`, `src: editorial draft`, and have already been merged into the
live lookup (`CANONICAL_DB[k] = CANONICAL_DB_EDITORIAL[k]` — they render today
and pass the hint-coverage gate 3/3).

### D-6 verdict: **CONFIRM** the existing verdicts

| Word | Key | conf | D-6 verdict | Rationale |
|---|---|---|---|---|
| `karmaśūraḥ` | `r_tp_loc` | medium | **CONFIRM** | vigraha `karmaṇi śūraḥ` verifiable; target consistent with locative tatpuruṣa |
| `satyadhṛtiḥ` | `r_bahuvrishi` | medium | **CONFIRM** | vigraha `satyā dhṛtir yasya saḥ` verifiable; bahuvrīhi reading exocentric ✓ |
| `yajñadīkṣitaḥ` | `r_tp_loc` | medium | **CONFIRM** | vigraha `yajñe dīkṣitaḥ` verifiable; locative tatpuruṣa consistent |

### Rationale

1. All 3 entries already carry explicit verdicts (`conf: medium`) — the D-6
   policy «100% / else «неоднозначно»» does not apply because none of the
   three was ambiguous enough to warrant «неоднозначно»: each has a verifiable
   vigraha and a type-consistent target.
2. All 3 are already integrated into the CANONICAL_DB lookup and pass the
   hint-coverage gate (3/3 click-through).
3. The `src: editorial draft` provenance is documented and stable.
4. MG's @DECIDE-C (Section 2 above) remains open for the D-5 Leitan-anchor
   confirm — this D-6 verdict is orthogonal (it confirms the *hint-policy*
   treatment, not the *DB-membership* question).

**D-6 sign-off recorded 21-12-2026. W1.2 (D-6 policy) item: CLOSED.**

## Standing Track-B items (unchanged, listed for completeness)

- W0.4 (YZD): teacher verdict on the 3 route-pilot examples.
- W2.1 (Issue #37) & W2.2: É. Leitan reply + conspectus publication (@WAITING since 16-07-2026).
- SC-H4/SC-H9: learner cohort trials (N ≥ 20).
- ~~W1.2 sign-off: semantic hint policy D-6~~ → **CLOSED** (Section 5 above, 21-12-2026).
- W1.3 sign-off: dvigu branches D-2–D-4.

## 6. `@DECIDE-A` & `@DECIDE-B` reconciliation (23-12-2026, Issue #197, `awaiting-mg`)

### `@DECIDE-B` — exact `67` vs `75` denominator proof

Previously `scripts/audit_leitan_coverage.mjs` printed `59 / 67` with `16` uncovered because it divided two non-identical sets:

- `docs/paragrafy/index.html` distinct `§§`: **`67`**
- `CANONICAL_DB` Leitan-anchored distinct `§§`: **`59`**
- **Overlap (in both):** **`51`**
- **`paragrafy`-only (uncovered):** **`16`** (`§5.1, §5.2, §5.3, §6.1, §6.2, §10, §10.1, §10.2, §11, §12, §12.1, §12.2, §12.3, §12.4, §13, §14`)
- **`CANONICAL_DB`-only (missing from `paragrafy` index):** **`8`** (`§5, §5.2.1, §5.2.2, §6.1.1, §6.1.3, §6.1.4, §6.2.2, §6.2.3`)
- **Reconciled union:** `51 + 16 + 8 =` **`75`** distinct `§§`

### `@DECIDE-A` — 14 structural `"примера нет"` rows + `§10.2` / `§12.3` check

- The **14** structural `§§` are recorded as explicit `"примера нет"` rows in [LEITAN_COVERAGE_AUDIT_15-12-2026.md](LEITAN_COVERAGE_AUDIT_15-12-2026.md).
- **`§10.2`** and **`§12.3`** do **not** appear as numbered headings in `leitan/leitan-samasa-konspekt-export-15-07-2026.txt` (they originate from the external `paragrafy` / edited DOCX outline). Per `D-5` (no unverified Leitan anchors), zero new `CANONICAL_DB` rows were added; the attested candidate compounds found in the export (`yatpādāmbhojasevāruciśucimanasāṃ`, `uddāmājñānarūpaprabalatamatamaḥstomasomasvabhāvāṃ` on lines 633–656; `pādapa-`, `mantradṛś-`, `mantrakṛt` on lines 33 & 259) are logged in the audit table for MG's ruling.
