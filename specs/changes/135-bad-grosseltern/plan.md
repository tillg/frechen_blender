---
feature: 135-bad-grosseltern
title: "Plan: Bad der Großeltern umgestaltet"
status: proposed
order: 2
created: 2026-12-03
edited: 2026-12-03
---
# Plan: Bad der Großeltern umgestaltet

## Steps

- [x] [python] Tests for the new layout; rewrite the #66 assertions (niche wall and door, basin on the wall, Schrank, Kommode, north window)
  - Test first: `tests/test_core.py` › `test_bad_submodel`, `test_bad_windows`, `test_bad_built_into_the_grosseltern`, `test_wandlampen_eg_placements`; `tests/test_room_dims.py`, `tests/test_plans.py`, `tests/test_tour.py`, `tests/test_gltf.py`
  - Verify: `.venv/bin/python -m pytest -q tests/test_core.py -k bad` → green
- [x] [python] bad.py (no front wall, west basin and mirror, Schrankwand, narrower west window, no north window), house_core (north wall, PLAN_ROOMS, build_bad), restream
  - Verify: rnd diff of every object against the old build: same draws (final state equal), no new rnd value outside the Bad
- [x] [python] Rundgang clearance (route unchanged, comments only)
  - Verify: `.venv/bin/python -m pytest -q tests/test_tour.py` → green
- [x] [python] plan sheets: `python3 code/export_plans.py plans/`
  - Verify: `bash scripts/check.sh quick` → green
- [x] [web] e2e labels of the Bad page (`web/e2e/bad.spec.js`, `web/e2e-preview`)
  - Verify: `cd web && npx playwright test e2e/bad.spec.js` → green
- [x] [web] Show: from above, eye height towards the basin, north facade (screenshots in tmp/web/)
- [x] README.md and CLAUDE.md Bad Großeltern entries
