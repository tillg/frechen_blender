---
feature: 148-layer
title: "Plan: Layer logic"
status: applied
order: 2
created: 2026-12-03
edited: 2026-12-03
---
# Plan: Layer logic

## Steps

- [x] [python] Tests first: one drain per fixture, layers per object, export extras
  - Test first: `tests/test_core.py` › `test_drains_*`, `test_layers_*`; `tests/test_gltf.py` › `test_layers_and_drains_in_the_house_export`
  - Verify: `.venv/bin/python -m pytest -q tests/test_core.py tests/test_gltf.py -k "drains or layers"` → green
- [x] [python] `DRAINS`, `drain()`, `layer_of()`, Blueprint `layers`/`drains`, export
  - Verify: `python3 code/export_plans.py plans/` leaves `plans/` unchanged; rnd of every GEO object equals HEAD's
- [x] [web] Tests first: `layers.test.js`, `viewstate.test.js`, `e2e/layers.spec.js` (incl. old versions)
  - Verify: `cd web && npx vitest run && npx playwright test e2e/layers.spec.js --project=dev` → green
- [x] [web] `layers.js`, `LAYERS` in viewstate, toolbar group, `applyVisibility()`, ink per layer (furniture's lines on demand), drain dots
  - Verify: `cd web && npx vitest run && npx playwright test e2e/layers.spec.js e2e/toolbar-narrow.spec.js --project=dev` → green
- [x] [web] Show: Wasser from above (EG, OG), Möbel at p=0/1, Haus off (screenshots in tmp/web/148_*.png)
  - Verify: looked at each at 1x
- [x] README.md, CLAUDE.md (specs/system: digested at archive)
