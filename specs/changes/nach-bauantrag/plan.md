---
feature: nach-bauantrag
title: "Plan: Umbau nach dem abgelehnten Bauantrag"
status: applying
order: 4
created: 2026-12-26
edited: 2026-12-26
---
# Plan: Umbau nach dem abgelehnten Bauantrag

## Steps

- [x] [python] North balconies out, a Verschlag in each of the four OG north doors
  - Test first: `tests/test_bauantrag.py` › `test_north_balconies_gone_doors_kept`, `test_verschlag_in_every_og_north_door` — fail before: the balconies exist, `OG_Verschlag` does not
  - Verify: `.venv/bin/python -m pytest -q tests/test_bauantrag.py -k "north or verschlag"` → green
- [x] [python] The annex ends flush with the west wall
  - Test first: `tests/test_bauantrag.py` › `test_annex_ends_with_the_west_wall`; `tests/test_plans.py` › the annex chain tests — fail before: x0 is -1.64
  - Verify: `.venv/bin/python -m pytest -q tests/test_bauantrag.py tests/test_plans.py -k annex` → green
- [x] [python] Gravel instead of the south terrace and the EG balcony
  - Test first: `tests/test_bauantrag.py` › `test_gravel_replaces_south_terrace_and_eg_balcony` — fails before: granite lies south of the house
  - Verify: `.venv/bin/python -m pytest -q tests/test_bauantrag.py -k gravel` → green
- [x] [python] Everything else keeps its geometry and `rnd`
  - Test first: a one-time comparison of every object's vertices and `rnd` (the paving part by part) with the core of the snapshot 2026-12-25, run from the scratch directory and not committed (it would fail at the next change of the house); lasting guard: the pinned `rnd` values and hash in `tests/test_core.py` › `test_umbau_61_keeps_the_rnd_of_untouched_parts`, `test_gaestebad_door_is_a_swinging_leaf`
  - Verify: the comparison lists no changed object besides the replaced ones; `.venv/bin/python -m pytest -q tests/test_core.py -k "keeps_the_rnd or gaestebad_door"` → green
- [ ] [web] The viewer's e2e tests name the balconies that are left
  - Test first: `web/e2e/ui.spec.js` › the cutaway test — fails after step 1: `Balkon_OG_Nord` is missing
  - Verify: `cd web && npx playwright test e2e/ui.spec.js` → green
- [x] [docs] Plan sheets re-exported, README and CLAUDE.md updated
  - Test first: none — generated output and text
  - Verify: `.venv/bin/python -m pytest -q tests/test_plans.py` → green

System docs are updated at `/spec:archive`.
