---
feature: 134-master-bad
title: "Plan: Master-Bad umgeplant"
status: proposed
order: 4
created: 2026-12-03
edited: 2026-12-03
---
# Plan: Master-Bad umgeplant

## Steps

- [x] [python] Tests for the new layout (WC, bidet, showers, double basin, sliding door, Oberlicht mullions, rnd stability); rewrite the #33 assertions
  - Test first: `tests/test_core.py` › `test_elternbad_layout`, `test_elternbad_sliding_door`, `test_oberlicht_bad_waschkueche`, `test_elternbad_submodel` — fail today: old layout
  - Verify: `.venv/bin/python -m pytest -q tests/test_core.py -k "elternbad or oberlicht or waschbecken_og"` → green
- [x] [python] `bidet()`, `shower(head=None)` in house_core; elternbad.py new room; build_og bare door opening; SLIDE in Blueprint of the sub-model; restream
  - Verify: as above
- [x] [python] Rundgang clearance, tour golden if the route changes
  - Verify: `.venv/bin/python -m pytest -q tests/test_tour.py` → green
- [x] [python] plan sheets: `python3 code/export_plans.py plans/`
  - Verify: `bash scripts/check.sh quick` → green
- [x] [web] Show: from above, toward the north wall, toward the double basin (screenshots in tmp/web/)
- [x] README.md and CLAUDE.md Elternbad bullet
