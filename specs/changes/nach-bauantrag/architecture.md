---
feature: nach-bauantrag
title: "Architecture: Umbau nach dem abgelehnten Bauantrag"
status: proposed
order: 3
created: 2026-12-26
edited: 2026-12-26
---
# Architecture: Umbau nach dem abgelehnten Bauantrag

## Approach

Everything happens in `code/house_core.py`; the viewer and the plan sheets follow from the Blueprint. The balcony's
board work moves out of `balcony()` into `railing()`, which `verschlag()` uses too. `gravel()` lays a Kiesfläche with
its Kiessaum.

```mermaid
flowchart LR
    railing --> balcony
    railing --> verschlag
    build_outside --> balcony
    build_outside --> verschlag
    build_outside --> gravel
    build_outside --> build_terrace
    build_outside --> build_annex
```

## Impact

- **Build scripts:** `ANNEX`, `build_outside()`, `build_terrace()` (east only), `build_annex()`, `balcony()`,
  `NO_GRASS`, `PLAN["ground"]`, two Wandlampen and two `PLAN_ROOMS` anchors of the annex; `export_plans.annex_chains()`.
- **Materials:** none new (`Laerche`, `Kies`, `Kiesel`).
- **Garden / film:** `NO_GRASS` as above; route unchanged.
- **Web viewer:** none; `OG_Verschlag` lies in collection `OG`, so the EG cutaway hides it.
- **Render / output:** `plans/` re-exported.

## Key decisions

| Decision | Alternatives considered | Why |
|---|---|---|
| The Verschlag stands inside the door's reveal | in front of the wall | nothing projects from the facade, and the shutters still close |
| Its top is the OG window sill, z 3.62 (0.92 above the floor) | the balcony's 0.95 | the user: "bis zur normalen Fensterhöhe" |
| The annex roof ends 3 cm in front of the west cladding | the old 30 cm overhang | the annex must not stand out beyond the wall |
| Gravel = the speckled `Kies` plate with 15 stones per m² | the pebble strip's 260 per m² | tens of MB of pebbles in the `.glb` otherwise |
| Removed parts' draws are burnt (`restream`), new parts have their own `random.Random` | let the stream shift | later parts keep their `rnd` |

No ADR needed.

## Integration points

Obeys ADR-001-XEWL and ADR-005-JXWL. Tests that pin the old state and change with it (user's permission, 2026-12-26):
`tests/fixtures/garden_blender.json` (rects), `test_wandlampen_eg_placements` (two annex lamps),
`test_gaestebad_door_is_a_swinging_leaf` (hash over every `rnd` of the house), the annex chain tests in
`tests/test_plans.py`, `web/e2e/ui.spec.js` (balcony names).
