---
type: ADR
id: ADR-006-QVMH
title: "Layers with a look each replace the stages; the layer list is data; drains as points, not geometry"
description: Every viewer page (house and the nine sub-models) shows its objects in layers (Haus, Einbauten, Möbel, Wasser) listed in the core (LAYERS, scene.extras.layers), each layer Aus or one look of Skizze / Massenmodell / Detail from a material set of its own; the five stages and the Darstellung menu are gone, old links are not read; drains are a registry of points (DRAINS) exported in scene.extras, not Parts.
status: accepted
date: 2026-12-03
supersedes: []
superseded_by: []
---
# ADR-006-QVMH: Layers with a look each replace the stages; the layer list is data; drains as points, not geometry

## Context

Issue #148 asked for a layer logic on the house page: the house, the fixed interiors, the furniture and a test
layer "Vassa" with a dot at every drain. First built (2026-12-03, [DECISIONS.md](../../DECISIONS.md#run-2026-12-03-0816-7))
as four switches **beside** the five stages (Skizze … Eingerichtet, one global look blended by `p`). The owner's answer
on #148 then asked for the real thing: layers that are dynamic (new ones come from the data), each Aus or one of the
looks, a top-level button "Ebenen", the "Darstellung" menu gone. This ADR was rewritten for that (same id, the
beside-the-stages decision is dropped): [DECISIONS.md](../../DECISIONS.md#run-2026-12-04-0808-4) and
[`-5`](../../DECISIONS.md#run-2026-12-04-0808-5), confirmed by the owner, who added in review that old links need
no consideration and that the sub-model pages go to layers too.

## Decision

- **The layer list is data.** `house_core.LAYERS` (key, title, default look, looks) is the one list: **Haus**,
  **Einbauten** (sanitary, kitchen, stoves, Speis, Garderobe, built-in cupboards, Wandlampen), **Möbel** (exactly
  `FURNITURE`) and **Wasser** (looks: only Ein). `layer_of(name, collection)` gives an object's layer (the
  surroundings, collection `Umgebung`, have none), `Blueprint.layers` holds it, the glTF carries it as node
  `extras.layer` and the list as `scene.extras.layers`. The menu, the URL and the state are built from that list: a
  new layer is a `LAYERS` entry plus a `layer_of` rule, no viewer change. The sub-model builds get theirs from
  `house_core.sub_layers()` (the layers present among their objects, defaults all Skizze, Wasser Aus).
- **A look per layer, from a material set.** Looks are Aus, Skizze (ink on paper), Massenmodell (clay), Detail (real
  materials); one material set per look with fixed uniforms (`LOOK_UNIFORMS`, built lazily, one texture per image
  shared by all sets), so layers differ within one frame; a look switches at once, no blend. The stages, `p` and
  the Darstellung menu (house: five stages; sub-models: Drahtmodell / Masse / Gerendert) are gone. On a sub-model
  page Skizze is the former Drahtmodell, Massenmodell the former Masse (no ink), Detail the former Gerendert.
- **State in the URL.** `ebenen=<key>.<look>,…` (only non-defaults), `sun=1` for Abend, `dim=0` for Maße off on a
  sub-model page. **Old links are not read** (`p=`, `haus=`, `einbauten=`, `moebel=`, `wasser=`, `look=`).
  Plan versions (`?v=`) are not links and still load: a `.glb` without `extras.layers` / `extras.layer` / `drains`
  gets a fallback list (Haus, plus Möbel when nodes are furniture; Wasser disabled), ADR-005-JXWL.
- **Environment follows Haus.** Garden, sky and paper follow the Haus look (a page without Haus: its first layer);
  dusk only from the Licht switch and only while Haus is Detail; what "Eingerichtet" meant (doors swing, table swaps,
  room dimensions place around furniture) acts while Möbel is not Aus; the Rundgang sets every layer to Detail and
  Abend and gives back what the user did not change.
- **Drains are points, not Parts.** `DRAINS` (a registry like `FIRES`, filled by `drain()` in the fixture builders)
  goes to `scene.extras.drains`; the viewer draws a dot per drain over everything, only the topmost shown storey's,
  while Wasser is Ein.

## Alternatives considered

- **Layers beside the stages** (the first version of this ADR): kept the Rundgang, film and links stable but left one
  global look, which the owner did not want.
- **One material with per-object uniforms** instead of a set per look: no extra memory, but the TSL graphs and every
  blend would change; the cost of sets (memory, compile time) is paid lazily.
- **Animated blends between looks:** needs per-object uniforms; decided against.
- **A layer list in the viewer:** the owner asked for data-only extension, and ADR-001-XEWL keeps model facts in the core.
- **Drains as small Parts:** would draw `rnd` (shifting every later part), show up in the plan sheets and enter the
  tour clearance checks.

## Consequences

- Skizze surfaces next to Detail ones draw translucent white over real materials, and an Aus layer casts no
  shadow: check mixed looks by eye.
- The e2e tests of the stages and the Darstellung menus were rewritten to the layer menu, at the owner's request.
- A new fixture must register its drain on purpose (the drain counts are pinned in tests).
- A sub-model page without a Haus layer (the Ofen) takes grid, floor and plane walls from its first non-Wasser layer
  ([`run-2026-12-04-1224-2`](../../DECISIONS.md#run-2026-12-04-1224-2), open).
- Not built: a look for Wasser (Aus / Ein only).
