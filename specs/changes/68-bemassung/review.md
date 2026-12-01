---
feature: 68-bemassung
title: "Review: Bemaßung der Räume"
status: applied
order: 5
created: 2026-12-01
edited: 2026-12-01
---
# Review: Bemaßung der Räume

**Scope:** working tree vs `main` (uncommitted) · **Reviewed:** 2026-12-01

## Defects

- [MEDIUM] Stale labels: the placement key left out the stage and moving leaves, and the loop returns early when nothing is dirty. `web/src/roomdims.js`, `main.js`. Fixed: `placementKey` (camera, projection, switch, cutaway, stage, window size) and a new key every frame while a door or leaf moves (`motion`); Vitest on the key.
- [MEDIUM] Cost: the Raycaster search measured 80 … 600 ms per placement. Fixed: `occlusion.js` (baked triangles in boxes, any-hit); now 0.7 … 2 ms per search, run only after a change (dev hook `__fl.dimsCost`).
- [MEDIUM] Duplicated closure of exterior openings and rect test in `house_core.room_dims` and `export_plans.room_regions`. Fixed: `axis_box`, `opening_closures` in the core, used by both; plan sheets byte-identical, room values unchanged.
- [MEDIUM] `ValueError` for an unresolvable label point breaks every build. Accepted: decided to fail loudly; stated in the docstring.
- [LOW] Weak tests (formula re-implemented; endpoints on any wall coordinate). Fixed: literal texts for known rooms; each end on a face of a wall Part spanning the line's other coordinate.
- [LOW] `room_parts` includes balconies and the west cladding. Accepted, stated in the docstring: the same Parts as the plan's room regions, on purpose; they do not reach a room's section.
- [LOW] `dim=1` kept on an unavailable switch (old version). Fixed: the flag stays off when the feature is unavailable; Playwright asserts no `dim=` in the URL.

## Standards

- ADR-001-XEWL: object names hard-coded in the viewer. Fixed: the core names the occluders (`room_dim_occluders` → `scene.extras.room_dims_occluders`, read with a default); test in `test_gltf.py`.
- The switch not generic (`dim` named by hand in `main.js`). Fixed: a `features` table keyed by flag; #69 needs one `FLAGS` entry and one `features` entry. Left for #69: the feature module itself and, if it has a label, nothing in the toolbar. Stale comment in `viewstate.js` fixed.
- Duplicated region logic: see Defects.
- Smell, Mysterious Name (`px`, `mate`, `LIFT`; `reach`, `g_`, `S`): renamed `toScreen`, `partner`, `RAISED_BY`; `distance`, `section`, `west/east/south/north`.
- Smell, Data Clump (`{on, touring, hires, plan, cut}`): accepted; it is the state `markers.js` takes too, and a shared type would touch markers.
- Smell, Divergent Change in `roomdims.js` (rule, placement, DOM): accepted at this size; the ray part lives in `occlusion.js`, the drawing in `dimlines.js`.

## Spec

- Placement (candidates, spacing, raised fallback) was not in the architecture. Fixed: key decisions rewritten to the built behaviour.
- Contradiction "like `sun`, in the saved view" vs "global, read at page load only". Fixed: one row says what is built.
- Proposal said "every stage and cutaway". Fixed: follows the storey cutaway.
- `versions.spec.js` was not run in the final check. Fixed: run with `dims.spec.js` and `vorlagen.spec.js`, and in the full check.
- Test-first gaps: the occluder test, the unavailable-flag assertion and the placement-key test were written together with their code, not seen failing first. Accepted and reported.

## Verdict

- Defects: 7 findings, worst MEDIUM; 5 fixed, 2 accepted (fail loudly, extras in `room_parts`).
- Standards: 5 findings, worst a hard-coded-name breach; 3 fixed, 2 smells accepted.
- Spec: 5 findings; 4 fixed, 1 accepted (test-first order).
