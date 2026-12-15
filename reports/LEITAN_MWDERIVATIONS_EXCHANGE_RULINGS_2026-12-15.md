# Leitan ↔ MWderivations Exchange Rulings

_Date: 2026-12-15 · Source: `/grillme` interactive pass (4/4 rulings)_

## Locked Decisions

1. **Scope**: Use the 189 canonical Leitan-anchored examples already in `drumam` (`drumam/src/` + `docs/TAXONOMY_COMPARISON.md`).
2. **Exchange definition**: Attested slot-mates in `MWderivations.compounds` (`.cache/mwderivations.sqlite`): for compound `A + B`, show `B'` where `A + B'` exists (uttarapada swaps) and `A'` where `A' + B` exists (pūrvapada swaps), capped/ranked by frequency or `reverse_classified`.
3. **Delivery surface**: Build a Python script + JSON/HTML report first, then wire it into `drumam/` (e.g. clickable pūrvapada/uttarapada slot-mates) once verified.
4. **Stem & sandhi mapping**: Automatic split/stem lookup against `MWderivations` + a small manual override table for sandhi/inflection edge cases (e.g. `mahārājaḥ` → `mahā + rāja`).

## Next Steps

- [ ] Write `scripts/leitan_mw_exchange.py` to extract the 189 `drumam` examples, map them to `(pūrvapada, uttarapada)` stems, and query `.cache/mwderivations.sqlite` for ranked slot-mates.
- [ ] Emit a JSON/HTML verification report in `reports/` and spot-check sandhi/inflection overrides.
- [ ] Wire verified slot-mates into `drumam/src/` and rebuild `docs/drumam/index.html` via `node scripts/build_drumam.mjs`.
