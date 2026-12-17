# W1.2 Policy & W1.3 Dvigu Verification — MG Review Sheet (unit A6, 2026-12-17)

_Created: 17-12-2026 via plan unit A6 ([docs/plans/2026-12-16-samasachakram-next-implementation-plan.md](../docs/plans/2026-12-16-samasachakram-next-implementation-plan.md)) · Companion to [W1_1_A6_REVIEW_SHEET_2026-12-16.md](W1_1_A6_REVIEW_SHEET_2026-12-16.md) · Verdicts below are **MG's** `@DECIDE` calls; the agent prepares evidence only._

Sources: [`docs/DRUMAM_SEMANTIC_HINT_POLICY_17-12-2026.md`](../docs/DRUMAM_SEMANTIC_HINT_POLICY_17-12-2026.md), [`docs/DRUMAM_DVIGU_LOGIC_08-12-2026.md`](../docs/DRUMAM_DVIGU_LOGIC_08-12-2026.md), [`docs/ROADMAP_2026_2027.md`](../docs/ROADMAP_2026_2027.md), [`drumam/src/drumam.js`](../drumam/src/drumam.js), [`drumam/src/trainer_data.js`](../drumam/src/trainer_data.js), [`drumam/tests/trainer.test.mjs`](../drumam/tests/trainer.test.mjs), [`samasacakra/samasacakra-taxonomy.json`](../samasacakra/samasacakra-taxonomy.json).

---

## 1. W1.2 verification — semantic hint policy (`D-6`)

Written policy landed in [`docs/DRUMAM_SEMANTIC_HINT_POLICY_17-12-2026.md`](../docs/DRUMAM_SEMANTIC_HINT_POLICY_17-12-2026.md). Live numbers on `origin/main` (`204` `CANONICAL_DB` entries, verified via `clickthrough.test.mjs` and `hint_coverage_dashboard.mjs --check`):

- Overall dashboard: `14` nodes, `1,354` steps, `940` hinted (`69.4%`), `850` agree, `78` ambiguous, `12` benign other, `0` harmful across all `3,060` reachable states.
- `ask_bv_role`: `41/174` (`23.6%`) hinted (`No` via `aluk`/`uttarapada`), `133` silent.
- `ask_same_case`: `45/145` (`31.0%`) hinted (`41` `No` via `aluk`/`uttarapada` + `4` `Yes` via exact `detectNumeral` for *dvigu*), `100` silent.
- `ask_dvandva_or_ubhaya`: `0/16` (`0.0%`) hinted — lacks POS lexicon for both members.
- `check_avyayi`: `0/14` (`0.0%`) hinted on shortest paths — **important caveat:** `100.0% Yes` in [`DRUMAM_SEMANTIC_SIGNALS_15-12-2026.md`](DRUMAM_SEMANTIC_SIGNALS_15-12-2026.md) is a shortest-path BFS artifact; on reachable paths `13` *prādi* entries (`11` `r_tp_pradi` + `2` `r_bv_pradi`, including `-am` forms `anumānam`, `vijñānam`) enter `check_avyayi` with true answer `No`.

**@DECIDE-F (`D-6`, MG):** confirm [`docs/DRUMAM_SEMANTIC_HINT_POLICY_17-12-2026.md`](../docs/DRUMAM_SEMANTIC_HINT_POLICY_17-12-2026.md) — keep `D-6` strict (`100%` on `CANONICAL_DB` + `0` harmful across all reachable states; otherwise only formal disconfirmers, `"неоднозначно"`, or silence) and defer affirmative semantic hints on the 4 nodes until gender/POS/adverbial data sources exist.

---

## 2. W1.3 verification — *dvigu* tree, cards, taxonomy, and trainer (`D-2`–`D-4`)

### What is verified live on `origin/main`

1. **Variant B (`D-1` / `Q-A`) is implemented and green:**
   - `ask_km_type` ([`drumam.js:1282`](../drumam/src/drumam.js#L1282)) offers option 8 (`r_km_dvigu`); `ask_tp_numeral` ([`drumam.js:1258-1267`](../drumam/src/drumam.js#L1258-L1267)) was added in PR `#97` after `ask_same_case = No`, routing `Yes -> r_km_dvigu` and `No -> ask_tp_special`.
   - `ask_tp_numeral` hints `116/116` (`100.0%`, `0` harmful), and PR `#192` (`numeralPointsBahuvrihi`) guards exocentric numeral+body-part compounds (`caturānanaḥ` etc.) away from `dvigu`.
   - `CANONICAL_DB` contains `4` `r_km_dvigu` entries (`trilokaḥ`, `saptarṣayaḥ`, `pañcagavam`, `trilokī`), all clicking through (`201/201`).
   - `clickthrough.test.mjs` ([lines 431–467](../drumam/tests/clickthrough.test.mjs#L431-L467)) explicitly tests `trilokaḥ` through `ask_tp_numeral` (`Step 5`) and `jumpTo('ask_km_type')`.
2. **Open gaps vs. `docs/DRUMAM_DVIGU_LOGIC_08-12-2026.md` and `samasacakra-taxonomy.json`:**
   - **Roadmap tracker mismatch resolved:** [`ROADMAP_2026_2027.md`](../docs/ROADMAP_2026_2027.md) row `W0.1` stated `рулинги Q-A–Q-D приняты, вариант B реализован (PR #97)`, even though PR `#97` only implemented `ask_tp_numeral` (`Q-A` / `D-1`) and `D-2`–`D-4` remained open in `Открытые развилки` + `W1.3`. Reconciled in `ROADMAP_2026_2027.md` so `W0.1` credits `D-1` / Variant B accurately and `W1.3` tracks `D-2`–`D-4`.
   - **Single card vs. 3 taxonomy leaves (`D-3`, `D-4`):** [`samasacakra-taxonomy.json`](../samasacakra/samasacakra-taxonomy.json#L215-L244) has `3` *dvigu* leaves (`taddhitarthe`: `pañcakapālaḥ`; `uttarapade`: `pañcagavadhanaḥ`; `samahare-dvigu`: `tribhuvanam`), while Drumam has `1` card (`r_km_dvigu`). Neither `pañcakapālaḥ` (currently `withheld` in `teaching-pack`, PR `#185`) nor `pañcagavadhanaḥ` is in `CANONICAL_DB`.
   - **Question wording (`D-2` / `Q-B`):** `ask_tp_numeral` asks `"совокупность или цену (dvigu)"`, whereas `r_km_dvigu.def` mentions `совокупность (samāhāra) или имеет значение таддхиты`.
   - **Trainer coverage gap (`trainer.test.mjs` + `trainer_data.js`):** [`drumam/src/trainer_data.js`](../drumam/src/trainer_data.js) has **`0` *dvigu* entries** across all `92` trainer items (`TYPE_QUESTIONS`, `VIGRAHA_QUESTIONS`, `LONG_QUESTIONS`, `CONTEXT_QUESTIONS`), and `LABEL_TO_RESULT` in [`drumam/tests/trainer.test.mjs`](../drumam/tests/trainer.test.mjs#L133-L146) has **`0` `dvigu` (or `karmadhāraya`) mappings**, so any future *dvigu* trainer item would bypass cross-check #3 unless `LABEL_TO_RESULT` is extended.

### MG rulings needed to close W1.3

| ID | Fork | Current state on `origin/main` | Options for MG |
|---|---|---|---|
| **@DECIDE-G (`D-2` / `Q-B`)** | Semantic wording of the *dvigu* question (`ask_tp_numeral`) | Asks `"совокупность или цену (dvigu)"` (does not mention *taddhita*) | **(1)** Keep current `"совокупность или цену"`; **(2)** Add `"или значение таддхиты"` (matching `r_km_dvigu.def`); **(3)** Wait for `D-4` first |
| **@DECIDE-H (`D-3` / `Q-C`)** | `uttarapade` (*pañcagavadhanaḥ*) | Routes to `r_bahuvrishi` (`ask_bv_role = Yes`); not a separate leaf in Drumam | **(1)** Keep in `r_bahuvrishi` and add a note `"dvigu — левая часть"` (recommended by tree structure); **(2)** Add a separate Drumam leaf under *dvigu* |
| **@DECIDE-I (`D-4` / `Q-D`)** | `taddhitārthe` (*pañcakapālaḥ*) | Locative *vigraha* (`pañcasu kapāleṣu`) goes to `r_tp_loc` if answered literally | **(1)** Add dedicated `r_km_dvigu_taddhita` leaf (requires `ask_tp_numeral` / `ask_km_type` wording + `pañcakapālaḥ` in `CANONICAL_DB`); **(2)** Keep single `r_km_dvigu` card with *taddhitārthe* noted in `def` and add `pañcakapālaḥ` only if `D-4` routes it there |
| **@DECIDE-J (Trainer sync)** | `0` *dvigu* items in `trainer_data.js` and `LABEL_TO_RESULT` | `92` trainer items, `0` *dvigu*; `trainer.test.mjs` skips `dvigu` | **(1)** Once `D-2`–`D-4` are ruled, add `trilokaḥ` / `saptarṣayaḥ` (and `pañcakapālaḥ` if `D-4` lands) to `trainer_data.js` + map `'dvigu': 'r_km_dvigu'` in `LABEL_TO_RESULT` (`W2.4` / `W1.3`) |
