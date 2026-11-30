---
feature: 65-kueche-ins-eck
title: "Plan: Küche ins Eck Heizraum/Terrasse"
status: applied
order: 4
created: 2026-11-30
edited: 2026-11-30
---
# Plan: Küche ins Eck Heizraum/Terrasse

Old tests that pin the removed layout are rewritten to the new fact (issue #65) and serve as the step's red
test; removed things get a "gone" assertion.

## Steps

- [x] [python] Speis: drywall to y 3.73 with an opening 80 centred, sliding leaf `EG_Speistuer` (open west,
  `SLIDE`, `LEAVES`, rail), shelves left/right of the middle aisle, stocked; B's back and the east door gone;
  lamp 13 gone, lamp 14 in the middle of the wall piece east of the door
  - Test first: `tests/test_core.py` › `test_speis_v6`, `test_speis_trockenwand`, `test_speis_essen` (door part),
    `test_speis_shelves_stocked`, `test_one_eg_layout`, `test_wandlampen_eg_placements`, `test_eg_lamps_clear`,
    slide asserts; `tests/test_plans.py` docstring — fail today: shelves A/B, east door, lamp 13
  - Verify: `.venv/bin/python -m pytest -q tests/test_core.py -k "speis or lamp or slide or eg_layout"` → green
- [x] [python] Old Küche gone except the Besenschrank (furniture, `house_core.besenschrank()`) and the Abzug
  (house_core); `ofen.wamsler` removed; kitchen L in `kueche.py` (`KUECHE_AT` = SW corner); sub-model dims
  - Test first: `test_kueche_submodel`, `test_kueche_l` (new), `test_old_kueche_gone` (replaces the Wamsler
    tests), `test_kueche_muldenluefter`, `test_kueche_sink_and_tap_in_steel`, `test_kueche_without_wall_cabinets`,
    `test_kueche_and_speis_fronts_after_mallnitz`, `test_fires_…`, `test_kuechentuer_as_built`;
    `tests/test_gltf.py` › `test_kueche_export`; `tests/test_show.py` › `test_kueche_page` — fail today: the
    NE kitchen
  - Verify: `.venv/bin/python -m pytest -q tests/test_core.py tests/test_gltf.py tests/test_show.py -k "kueche or wamsler or fire or besen"` → green
- [x] [python] Bauernschrank on the Stube wall, lamp 8 beside it; table + chairs +0.70
  - Test first: `test_speis_essen` (Bauernschrank), `test_esstisch_after_tisch_briol`, `test_wandlampen_eg_placements`
    — fail today: west wall, x 5.055
  - Verify: `.venv/bin/python -m pytest -q tests/test_core.py -k "essen or esstisch or lamp"` → green
- [x] [python] Rundgang and Standpunkte: the Speis seen through its door from the Essen, the Küche spot onto
  the L; Küche room anchor at the L; goldens regenerated
  - Test first: `tests/test_tour.py` › clearance tests against the new Küche / Speis / Bauernschrank —
    fail today: routes end in the old Küche looking at a closed wall
  - Verify: `.venv/bin/python -m pytest -q tests/test_tour.py` → green
- [x] [web] Küche page: `kueche.js` views/walls/grid for the SW corner, e2e dims
  - Test first: `web/e2e/kueche.spec.js` › dims list — fails today: old labels
  - Verify: `cd web && npx playwright test e2e/kueche.spec.js` → green; screenshot read
- [x] [docs] Vorlagen (sketch + drawing), README, CLAUDE.md, plan sheets
  - Test first: `tests/test_vorlagen.py` — fails today: `kueche_skizze.png` unassigned
  - Verify: `.venv/bin/python -m pytest -q tests/test_vorlagen.py` and `python3 code/export_plans.py plans/` then `bash scripts/check.sh full` → green

System docs are updated at `/spec:archive`.
