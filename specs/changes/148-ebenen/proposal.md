---
feature: 148-ebenen
title: "Proposal: Ebenen replace the stages on the house page"
status: proposed
order: 1
created: 2026-12-04
edited: 2026-12-04
---
# Proposal: Ebenen replace the stages on the house page

**Issue:** [#148](https://github.com/tillg/frechen_blender/issues/148)

## Why

The owner's answer on #148 (2026-12-03): rebuild the layers so that they are dynamic (new ones come from the data,
no program change), every layer is Aus or Ein with one of the looks Skizze / Massenmodell / Detail, operated by a
top-level button "Ebenen" whose sub-menu lists all layers, each opening a sub-menu of its looks. The menu
"Darstellung" goes away on the house page. Today the look is global: five stages blended by one progress `p`, four
hard-coded layer switches beside them (ADR-006-QVMH). The choices for the points the answer leaves open are made and
binding: [DECISIONS.md `run-2026-12-04-0808-4`](../../../DECISIONS.md#run-2026-12-04-0808-4).

## What changes

- **Data:** the core has a `LAYERS` list (key, title, default look, looks); the glTF carries it in
  `scene.extras.layers`; nodes keep `extras.layer`. A new layer is a core entry plus a `layer_of` rule, no viewer change.
- **Viewer:** each layer has its own look; Haus in Skizze and Möbel in Detail show in one frame. A look is a
  material set with fixed uniforms; ink lines per layer follow its look. A look switches at once (no blend).
- **UI:** the house toolbar's Darstellung drop-down and the Ebenen row are replaced by one button "Ebenen" with a
  nested menu. The plan sheets move to the Modell menu. The sub-model pages get the same menu (owner's review, below).
- **URL:** `ebenen=<key>.<look>,…` (only non-defaults). Old links are not read any more (owner's review, below):
  `p=0..4` and `haus=`, `einbauten=`, `moebel=`, `wasser=` are gone; plan versions (`?v=`) still load.
- **Environment and behaviours:** garden, sky and paper follow the Haus look; dusk only from the Licht switch; door
  swings, table swap and room-dimension placement act "as furnished" while Möbel is on; the Rundgang sets every layer
  to Detail and Abend and restores the user's state at its end; `show.py` writes `ebenen=`.

```mermaid
flowchart LR
    subgraph before
      P["p 0..4 (stage)"] --> G1[one global look]
      S["4 layer switches"] --> V1[visibility only]
    end
    subgraph after
      C["core LAYERS"] --> X["extras.layers"] --> M["Ebenen menu"]
      M --> L["look per layer"] --> MS["material set per look"]
      L --> I["ink per layer"]
      L --> E["garden / sky follow Haus"]
    end
```

## Added by the owner's review (2026-12-04)

- **A. No old links:** "Auf alte Links brauchen wir keine Rücksicht zu nehmen". The reading of `p=`, `haus=`, `einbauten=`,
  `moebel=`, `wasser=` goes (with its tests). Plan versions are not old links and still load.
- **B. Sub-models on layers:** "Die Teilmodelle werden auch auf Ebenen umgestellt". The nine sub-model pages lose their
  Darstellung menu (Drahtmodell / Masse / Gerendert, `look=`) and get the Ebenen menu: each layer present on the page with
  Aus / Skizze / Massenmodell / Detail (Wasser Aus / Ein). Skizze is today's Drahtmodell, Massenmodell today's Masse,
  Detail today's Gerendert. The dimension lines get a switch Maße Aus / An. Details in architecture.md.

## Out of scope

- Animated blends between looks (decided: none). A look for Wasser (its dots have no look: Aus / Ein only).
- The plan sheets themselves.
- The dormant Blender backend; the film capture pipeline (it only seeks the Rundgang).
- System docs and the new ADR: written at `/spec:archive` (ADR-006-QVMH is superseded there).

## Expected outcome

The start view looks as today (Haus and Einbauten Skizze, Möbel and Wasser Aus), the Rundgang and the film look as
today (all Detail + Abend), the sub-model pages open in Skizze as they did in Drahtmodell. The e2e tests of the removed stages and
the Darstellung menu (house and sub-models) are rewritten to the layer menu, at the owner's request.
