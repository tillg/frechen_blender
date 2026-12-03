---
feature: 134-master-bad
title: "Review: Master-Bad umgeplant"
status: applied
order: 5
created: 2026-12-03
edited: 2026-12-03
---
# Review: Master-Bad umgeplant

**Scope:** working-tree diff on `issue/134-master-bad` against `main` (`28f4fa7`), plans excluded · **Reviewed:** 2026-12-03

## Defects

- [HIGH] `web/e2e/elternbad.spec.js:20` still expects the #33 labels (`Duschen 90`, `Durchgang 60`, `Waschbecken 60`, `Spiegel 80 × 85`) · Risk: the full check is red · Fix: the new labels. **Fixed.**
- [LOW] `web/src/elternbad.js:3-5` comment describes the old room · **Fixed.**
- [LOW] `bidet()`: the pedestal's top (z + 0.34) coplanar with the bowl floor's top · Fix: pedestal to z + 0.30. **Fixed.**
- [LOW] the Standpunkt "Bad Nadine & Till" can be blocked by the leaf while it slides closed in Eingerichtet · accepted (the slide runs back; the Rundgang keeps it parked).

Checked clean: leaf in both SLIDE ends against lining, tiles, fixtures; nothing above 1.70 on the north wall but the Oberlicht and the glass ends on its mullions; rnd of every object outside the Bad unchanged; sub-model = house parts.

## Standards

- `DECISIONS.md` run-2026-12-03-0816-2 says the leaf parks over 1.58 .. 2.62; it parks at 1.59 .. 2.56 · **fixed** (Consequences line).
- Judgement calls, accepted: `bidet(rng=None)` unused parameter; bare `1.4` for a dimension line's y; duplicated `hc.shower()` calls; short local names in `tuer()`; the moved Standpunkt target (traces to the new room: the old target is bare plaster now).

## Spec

- All five points of the issue are built. Milchglas 2 × 4 fields instead of the Windfang's 2 × 2: accepted (a narrower leaf, the same style).
- `test_elternbad_sliding_door`'s last line passes trivially when `sub.doors` is empty · **fixed** (asserts the door list holds no Elternbad door).
- The house Blueprint carries `slide` (the leaf animates in the house too): wanted, as the back hall's doors swing in the house.

## Verdict

Defects: 4 (worst HIGH, fixed). Standards: 1 breach (fixed) + judgement calls accepted. Spec: 1 test gap (fixed), no missing requirement.
