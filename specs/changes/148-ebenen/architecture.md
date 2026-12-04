---
feature: 148-ebenen
title: "Architecture: layers with looks, data from the glTF"
status: proposed
order: 3
created: 2026-12-04
edited: 2026-12-04
---
# Architecture: layers with looks, data from the glTF

**This change supersedes [ADR-006-QVMH](../../architecture/adr-006-qvmh-layers-beside-stages.md)** ("layers beside
the stages"): the stages go, every layer gets a look. Its drains-as-points decision stays. The new ADR is written at
`/spec:archive` (ADR-006 then moves to `architecture/archive/` as superseded). Choices cite
[`run-2026-12-04-0808-4`](../../../DECISIONS.md#run-2026-12-04-0808-4) as D148.

## Data (Python, ADR-001-XEWL)

- `house_core.LAYERS`: ordered list of `{key, title, default, looks}`; Haus / Einbauten / Möbel looks
  `["skizze", "massen", "detail"]` plus Aus implicit, Wasser `["ein"]`; defaults Skizze, Skizze, Aus, Aus (D148 6, 7).
  `layer_of()` stays the rule per object; a test pins that every value it returns is a `LAYERS` key.
- `Blueprint` carries it (house only); `export_gltf.py` writes `scene.extras.layers` (the list, JSON) next to the
  existing node `extras.layer` and `scene.extras.drains`. Sub-model blueprints have none.
- Adding a layer = one `LAYERS` entry + a `layer_of` rule; the viewer needs no change (the menu, the URL and the
  state are built from the list).

## Viewer state (no three.js, unit-tested)

- `layers.js`: `layerList(extras, nodes)` = `extras.layers`, else the fallback for an old plan version (Haus, plus
  Möbel when nodes carry `furniture`; ADR-005-JXWL: every listed version must load); `lookOf(layer, looks)`;
  `shown(look)` = not Aus; `inkShown(look)` = Skizze or Massenmodell (as p = 0..1 drew ink); `envLook(looks)` = the Haus
  look (garden, sky, paper); `furnished(looks)` = Möbel not Aus.
- `viewstate.js`: `ebenenQuery(looks, list)` writes `&ebenen=haus.detail,moebel.massen` (only non-defaults, token
  `aus` for Aus) and `readEbenen(q, list)` reads it; `legacy(q)` maps `p`, `haus`/`einbauten`/`moebel`/`wasser`, `sun`
  to looks (table in domain.md; fractional `p` rounds to the nearest stage, D148 3). `LAYERS` (the four switches) is
  removed, `VIEW_KEYS` gains `ebenen`; `p` and the old keys stay as *read* keys. Unknown layer keys or looks in
  `ebenen=` are ignored, `cleanView` drops malformed pairs as before. Saved views from before keep working through `legacy`.

```mermaid
flowchart TD
    A["scene.extras.layers"] --> B["layerList (+ fallback)"]
    Q["URL ebenen= / old p= haus= ..."] --> R["readEbenen / legacy"]
    B --> R --> ST["looks {layer: look}, sun"]
    ST --> MAT["material set per look"]
    ST --> VIS["applyVisibility / lines"]
    ST --> ENV["garden, sky, fire, dusk"]
    ST --> BHV["swings, swap, room dims (Möbel on)"]
    ST --> URL["ebenenQuery -> URL, saved view"]
    A --> MENU["Ebenen menu"] --> ST
```

## Rendering

- **A material set per look** (`materials.js`): `makeMaterials(defs, opts)` already takes the uniforms; one call per
  look with fixed `uPaper`/`uDetail` (Skizze 1/0, Massenmodell 0/0, Detail 0/1), built lazily on first use
  (compile cost). `updateStage` becomes per set: glass writes depth except in Detail's set. `setReflections` runs on
  every set. `applyVisibility` assigns `o.material = sets[look][name]` per object by its layer's look and hides Aus.
  `uDusk` stays one global uniform (Licht).
- **Ink** (`ink.js`): groups are already per collection/level/layer; one fixed-opacity material, a group shows iff its
  layer's `inkShown`; `addFurniture()` when Möbel is Skizze/Massenmodell. The `uInk` fade is gone (no blend). SMOOTH
  objects still get no ink.
- **Environment** (D148 8): garden (`garden.update(w)` gets the Haus look as a one-hot weight), sky/paper and shadows
  follow the Haus look; Haus Aus hides the garden (assumption, not in D148: nothing to stand in). Fire visible iff
  Einbauten is Detail (and the cutaway level); `lights.setDusk(1)` iff Licht is Abend and Haus is Detail (D148 1);
  Licht is enabled iff Haus is Detail. Wasser dots: visible iff Wasser Ein, top shown storey only, as today.
- **Furnished behaviours** (D148 8): `moving` (slides, swings, lifts) = Möbel not Aus and not touring; `features.update`
  gets `furnished` instead of `stage` (`roomdims.js` `placementKey`); the table swap works wherever its objects are
  visible (Möbel on), unchanged.
- Risk: Skizze surfaces still cast shadows onto Detail objects of another layer (and an Aus layer casts none);
  check by eye in the e2e shot. Material sets are 3x the node materials: lazily built, watch load time.

## UI

- `toolbar.js`: on the house page the Darstellung drop-down is replaced by **Ebenen**: a button opening a list with a
  row per layer (title and current look); a row opens a second list with Aus / Skizze / Massenmodell / Detail (only
  the layer's looks), `aria` roles, `data-layer` / `data-look`, keyboard like `dropdown()`. The second row of layer
  toggles (`.fl-layers`) and its CSS go. Sub-model pages call `createToolbar` with `levels` as before and keep
  Darstellung (D148 5).
- **Plan sheets** (D148 4): the Modell menu gets a group "Pläne" (six sheets). On the house page choosing one sets
  `plan`; elsewhere it opens `./?plan=<key>` (which already opens Ganzes Haus). `ui.js` loses `STAGE_ITEMS`,
  `levelItems` plan group, `stageAt`; `body.dataset.stage` is replaced by `body.dataset.ebenen` (the written value).
- `main.js`: `setProgress`, `progress`, `weights` and `stages.js` are removed; one `setLook(layer, look)` and
  `applyState()` do materials, visibility, lines, environment, `saveView()`. Reset = defaults + Tag. The flush
  compares with the standard view without `ebenen`/`sun`. `window.__fl` gets `looks`, `setLook(layer, look)`,
  `setLooks(map)`; `progress`/`setProgress` go.
- **Rundgang** (D148 2): `onStart` stores the looks and Licht, sets every layer's `detail` look except Wasser (no
  Detail: unchanged) and Möbel on, and Abend; `onEnd` restores them unless the user changed a layer during the route.
- **`show.py`** (D148 consequences): writes `ebenen=haus.detail,einbauten.detail,moebel.detail&sun=1` instead of
  `p=4`; `--p n` stays as shorthand for the table in domain.md.

## Tradeoffs

| Choice | Alternative | Why |
|---|---|---|
| Look = a material set | One material with per-object uniforms | Fixed uniforms keep the TSL graphs unchanged; the cost is memory and compile time, paid lazily. |
| No blend | Animate between looks | Decided (D148); a blend would need per-object uniforms. |
| Legacy keys read, not written | Keep writing `p=` | The owner's menu has no stage; `p=` still opens old links, saved views and plan versions' links. |
| `LAYERS` in the core | List in the viewer | The owner asked for data-only extension (ADR-001-XEWL: one place). |

System docs are updated at `/spec:archive`.
