---
feature: 148-layer
title: "Proposal: Layer logic (Haus, Einbauten, Möbel, Wasser)"
status: proposed
order: 1
created: 2026-12-03
edited: 2026-12-03
---
# Proposal: Layer logic

## What

Issue #148: next to the stages (Skizze … Eingerichtet) the house page gets layers that switch on and off:
Haus, Einbauten (fixed interiors: sanitary, kitchen, stoves, Speis, Garderobe, Wandlampen), Möbel (the loose furnishings) and,
as a test layer, Wasser: a blue dot at every drain (toilets, bidet, basins, showers, tub, Briol sink, kitchen sink, washer);
the pipes come later on this layer.

## Decisions (nobody to ask)

- Layers add to the stages, they do not replace them. No layer in the URL: every view is the stage's own (furniture from p=4).
  Möbel is tri-state (null = the stage decides); Möbel on below Eingerichtet shows furniture, off hides it in Eingerichtet.
- Möbel = exactly `FURNITURE` (untouched). Einbauten by name suffix in `house_core.layer_of()`. Collection `Umgebung` and the grass
  belong to no layer (always shown, also with Haus off).
- Drains are `DRAINS` (like `FIRES`), not GEO parts: no `rnd`, nothing on the plan sheets. Basin with `taps=2` is one bowl, one drain.
  The washer gets one, the dishwasher none (noticed, left out).
- Export: node `extras.layer`, `scene.extras.drains`. Old plan versions: furniture -> Möbel, else Haus; no drains -> Wasser disabled.
- Dots are drawn over the walls (no depth test), like a plan layer; the OG's follow the cutaway. Default off.
- Toolbar: one "Ebenen" group of four toggles, a second row under the toolbar from 1280 px (the title box keeps its room).
- Per-layer look (grid vs rendered) not built: see the estimate in the report (needs per-layer wire material, ink for furniture, uniforms per layer).

## Expected outcome

Tests in tests/test_core.py, tests/test_gltf.py, web/src/layers.test.js, viewstate.test.js, web/e2e/layers.spec.js; plan sheets byte-identical; rnd of every object unchanged.
