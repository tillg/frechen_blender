---
feature: 66-bad-umgestellt-kueche-u
title: "Plan: Bad Oma & Opa umgestellt, Küche als U, Speistür wieder Ost"
status: applied
order: 4
created: 2026-12-01
edited: 2026-12-01
---
# Plan: Bad Oma & Opa umgestellt, Küche als U, Speistür wieder Ost

Old tests that pin the removed layout are rewritten to the new fact (issue #66) and serve as the step's red test.

## Steps

- [x] [python] Bad: niche swapped (shower west, head south, limestone round the WC window; toilet east, tiles south +
  east), front wall closed with a door 86 at its east end (hinged east, 90° north), no sliding leaf; basin 60, mirror
  80 × 85, two lamps on the front wall; Schrank NW, Kommode under the north window; west window 148.5; lamps 29 / 30
  - Test first: `tests/test_core.py` › `test_bad_submodel`, `test_bad_built_into_the_grosseltern`, `test_bad_windows`,
    `test_wandlampen_eg_placements` rewritten — fail today: sliding leaf, old positions
  - Verify: `.venv/bin/python -m pytest -q tests/test_core.py -k "bad or wandlampen"` → green
- [x] [python] Speis: east door 90 (hinged south), drywall closed, shelves along the Flur wall and the drywall,
  stocked; no Speistür leaf, no Bauernschrank
  - Test first: `tests/test_core.py` › `test_speis_v6`, `test_speis_trockenwand`, `test_speis_shelves_stocked`,
    `test_speis_essen` rewritten, `test_speistuer_slides_west_on_the_essen_side` → gone-assertion — fail today
  - Verify: `.venv/bin/python -m pytest -q tests/test_core.py -k "speis"` → green
- [x] [python] Küche as U (north leg along the drywall, placeholder doors, Westzeile to the drywall), table on the U
  axis + 20 cm east, Wandlampen 4 / 4 / 2 / 3, lamps 8 and 14 gone
  - Test first: `tests/test_core.py` › `test_kueche_l_in_the_corner_heizraum_terrasse` (→ U), `test_kueche_submodel`,
    `test_esstisch_after_tisch_briol`, `test_wandlampen_eg_placements` — fail today
  - Verify: `.venv/bin/python -m pytest -q tests/test_core.py -k "kueche or esstisch or wandlampen or lamps"` → green
- [x] [python] Everything else that pins the old state: glTF, plans, tour, show; plan sheets re-exported; README
  - Test first: `tests/test_gltf.py` (Bad slide), `tests/test_plans.py`, `tests/test_tour.py` as they fail after the
    steps above
  - Verify: `bash scripts/check.sh quick` → green; `python3 code/export_plans.py plans/`
- [x] [web] e2e specs that pin the Bad's / Speis's sliding leaves rewritten to the new fact; Show of Bad and Küche
  - Test first: `web/e2e/bad.spec.js` and the slide specs as they fail after the core change
  - Verify: `bash scripts/check.sh full` → green; Show screenshots read at 1×

System docs are updated at `/spec:archive`.
