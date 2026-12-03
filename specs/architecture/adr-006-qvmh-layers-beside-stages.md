---
type: ADR
id: ADR-006-QVMH
title: "Layers beside the stages; drains as points, not geometry"
description: The house page gets four layers (Haus, Einbauten, Möbel, Wasser) that switch on and off beside the five stages and override the stage only for their layer; every object carries its layer in the Blueprint and the glTF, and drains are a registry of points (DRAINS) exported in scene.extras, not Parts.
status: accepted
date: 2026-12-03
supersedes: []
superseded_by: []
---
# ADR-006-QVMH: Layers beside the stages; drains as points, not geometry

## Context

Issue #148 asks for a layer logic on the house page: the house, the fixed interiors, the furniture and a test
layer "Vassa" with a dot at every drain; later a look per layer (house as a grid, furniture rendered). The
Rundgang, the film, the Standpunkte, the `p=` links and most e2e tests hang on the five stages (Skizze …
Eingerichtet), the plan sheets and the tour clearance on the geometry. Decided in the unattended run of
2026-12-03 and confirmed: [DECISIONS.md](../../DECISIONS.md#run-2026-12-03-0816-7).

## Decision

- **Layers are added, the stages stay.** With no layer key in the URL every view renders as the stage alone
  makes it; a layer switch overrides the stage for its layer only. The layers are **Haus**, **Einbauten**
  (sanitary, kitchen, stoves, Speis, Garderobe, built-in cupboards, Wandlampen), **Möbel** (exactly today's
  `FURNITURE`) and **Wasser** ("Vassa"). Möbel is three-state (no URL key: the stage decides); Wasser is off by
  default. The surroundings and the grass belong to no layer. House page only.
- **The layer is a property of the object.** `house_core.layer_of(name, collection)` gives it, `Blueprint.layers`
  holds it, the glTF node carries `extras.layer`. A plan version without it falls back (furniture → Möbel, the
  rest → Haus), so every listed version stays loadable (ADR-005-JXWL).
- **Drains are points, not Parts.** `DRAINS` (a registry like `FIRES`, filled by `drain()` in the fixture
  builders) goes to `scene.extras.drains`; the viewer draws a dot per drain over everything, only the topmost
  shown storey's. A version without drains has Wasser disabled.

## Alternatives considered

- **Replace the stage slider by layers:** breaks the Rundgang, the film and every saved link; asked on #148,
  built with the recommended answer (add) until the owner answers.
- **Drains as small Parts:** would draw `rnd` (shifting every later part), show up in the plan sheets and enter the
  tour clearance checks.

## Consequences

- Stages and layers combine freely, so tests cover both (a layer test per stage that matters); the viewer's
  visibility is one rule, `layerShown()`, applied to nodes, ink lines and fire.
- Möbel is a layer and a stage feature at once; "Möbel on" below Eingerichtet needs the furniture's Skizze
  lines, built on demand.
- A new fixture must register its drain on purpose (the drain counts are pinned in tests).
- Not built: a look per layer (house as a grid, furniture rendered): per-layer materials and uniforms, about a
  day, open question on #148.
