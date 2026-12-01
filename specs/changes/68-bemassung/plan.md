---
feature: 68-bemassung
title: "Plan: Bemaßung der Räume"
status: applied
order: 4
created: 2026-12-01
edited: 2026-12-01
---
# Plan: Bemaßung der Räume

## Steps

- [x] [python] Move the plan's section definitions into the core (refactor, no behaviour change)
  - Test first: existing `tests/test_plans.py` and `tests/test_core.py` pass before and after; plan sheets unchanged (`git status plans/` clean after `python3 code/export_plans.py plans/`)
  - Verify: `.venv/bin/python -m pytest -q tests/test_plans.py tests/test_core.py` → green
- [x] [python] `Blueprint.room_dims`: two lines per room
  - Test first: `tests/test_room_dims.py` › two lines per PLAN_ROOMS room, endpoints on wall faces, none longer than the house, baths equal their sub-models, `random` state and GEO untouched — fails today: no `room_dims`
  - Verify: `.venv/bin/python -m pytest -q tests/test_room_dims.py` → green
- [x] [python] glTF: `scene.extras.room_dims` (house only)
  - Test first: `tests/test_gltf.py` › room_dims in the house glb, absent in the sub-models — fails today: key missing
  - Verify: `.venv/bin/python -m pytest -q tests/test_gltf.py` → green
- [x] [web] Generic on/off flags in the URL state
  - Test first: `web/src/viewstate.test.js` › `dim` is a view key, `0`/`1` valid, others dropped, `flagQuery` — fails today: unknown key
  - Verify: `cd web && npx vitest run src/viewstate.test.js` → green
- [x] [web] Shared dimension drawing; switch "Maße"; lines and labels in the house viewer
  - Test first: `web/e2e/dims.spec.js` › toggling shows 2 × rooms labels on the visible storeys, off hides, URL `dim=1`, reload keeps it, hidden in `hires=on`, OG hidden with `cut=eg` — fails today: no switch
  - Verify: `cd web && npx playwright test e2e/dims.spec.js` → green; screenshots read at 1×
- [x] [web] Old versions: switch disabled, no errors
  - Test first: `web/e2e/dims.spec.js` › the oldest version loads without page errors with the switch disabled — fails today: no switch
  - Verify: `cd web && npx playwright test e2e/dims.spec.js e2e/versions.spec.js` → green
- [x] [docs] README and CLAUDE.md
  - Test first: none — documentation
  - Verify: `grep -n "Maße" README.md` and `grep -n "room_dims" CLAUDE.md` match

System docs are updated at `/spec:archive`.
