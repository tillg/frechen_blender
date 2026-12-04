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
  `aus` for Aus) and `readEbenen(q, list)` reads it; `sun=1` is read directly. `LAYERS` (the four switches) is
  removed, `VIEW_KEYS` gains `ebenen`. Unknown layer keys or looks in `ebenen=` are ignored, `cleanView` drops
  malformed pairs as before. **No old links** (owner's review, below): `legacy()`, `p` and the old layer keys are
  gone; a stored view or link with them opens the defaults.

```mermaid
flowchart TD
    A["scene.extras.layers"] --> B["layerList (+ fallback)"]
    Q["URL ebenen= sun="] --> R["readEbenen"]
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
  toggles (`.fl-layers`) and its CSS go. Sub-model pages: see "Owner's review" below (this was D148 5, overruled).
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
  `p=4`; `--p n` stays as a command-line shorthand that writes `ebenen=` (it is not read by the viewer).

## Owner's review 2026-12-04

Answers given in person, so they live here and not in DECISIONS.md. They overrule D148 3 (old links) and D148 5
(sub-model pages keep Darstellung).

**A. "Auf alte Links brauchen wir keine Rücksicht zu nehmen."** Removed: `legacy()`, `OLD_LAYER_KEYS`, the `p` view key and its
validation in `viewstate.js`, and the reading in `main.js` (`sun` is read from `sun=` directly; no table). The tests of the
`p=` table and of the old keys go with it (the `legacy` unit tests, the e2e "old p= link maps to looks", which becomes a
test that `ebenen=…&sun=1` opens the same picture and that a `p=` link is ignored). **Not** removed: the fallback layer list for
plan versions (`?v=`, `.glb` without `extras.layers` / `extras.layer` / `drains`): that is not a link. `show.py --p n` stays, a
shorthand on the command line that writes `ebenen=`.

**B. "Die Teilmodelle werden auch auf Ebenen umgestellt."** The nine sub-model pages (`submodel.js`) lose Darstellung
(Drahtmodell / Masse / Gerendert, `look=`) and get the house's Ebenen menu. Owner's choices: on these pages **Skizze is today's
Drahtmodell, Massenmodell today's Masse, Detail today's Gerendert**, and the dimension lines get a switch **Maße Aus / An**,
independent of the layers.

- **Data (core).** `house_core.sub_layers()` is spread into every `build_*` sub-model Blueprint: `layers` (object -> layer; a
  sub-model object `<Page>_<rest>` is Möbel when `EG_<rest>` / `OG_<rest>` is in `FURNITURE`, else `layer_of` as in the house),
  `drains` and `layer_list` = the `LAYERS` entries present among its objects, in `LAYERS` order (Wasser only when it has drains).
  `export_gltf.py` already writes `scene.extras.layers`, `scene.extras.drains` and node `extras.layer` from these. **Defaults
  (decided here):** every layer Skizze (the page's first impression stays today's wire drawing), Wasser Aus (it was not there),
  Maße An. The list's `default` field carries them, the viewer reads no page-specific defaults.
- **Per-layer looks in `submodel.js`.** Today one global `setLook(name)` switches `meshes[].material` between `surface`
  (the wire look) and the real materials `mats`, and toggles `lines`, `fine`/`coarse`, `floor`, `walls` and `fire` as a whole.
  After: `looks = {layer: look}` as on the house (`layers.js`, `viewstate.js` are shared, no new state code).
  - *Surfaces.* Per mesh, by its object's layer look: Skizze -> `surface` (translucent white, no depth write, no shadow), Massenmodell
    -> clay set, Detail -> real set. The two sets come from `makeMaterials(defs, LOOK_UNIFORMS[look])` (the house's per-look sets,
    step 3; today's `uDetail` 0 / 1 = Massenmodell / Detail), built lazily; `castShadow = !transparent` per assigned material.
    Aus: `mesh.visible = false` (and its lines).
  - *Lines.* `lines` is one group today; it becomes one group per layer (`lineGroups[layer]`) and every object's edge
    `LineSegments` (and the slide / swing / lift `inner` groups of the animated leaves) go into their layer's group. A group
    shows iff its layer is Skizze. Unlike the house, Massenmodell has **no** ink on these pages (today's Masse had none).
  - *Page-wide things follow the Haus layer's look,* as the house's garden and sky do: floor grid `fine`/`coarse` shown iff Haus
    is Skizze; `floor` and the room walls (`wallLine` in Skizze, `wallSolid` otherwise; the Bad and Gäste-WC walls are objects
    of layer Haus and take their look like any object, the planes of the other pages are the page-wide ones) shown iff Haus is
    Massenmodell or Detail; Haus Aus hides grid, floor, walls and plane walls. The fire is visible iff Einbauten is Detail
    (Ofen) and the layer exists.
  - *Cutaway* (#110, `applyCut`): the triangles of a room's walls are culled for the objects that draw solid
    (Massenmodell / Detail), as in today's solid looks; Skizze objects are not cut (as the wire look was not).
  - *Wasser.* The drain dots of `drains.js` are reused: shown iff Wasser Ein, no depth test, as on the house.
- **UI.** `createToolbar` for a sub-model page gets `layers` (the page's `layer_list`) instead of `levels`: the same Ebenen
  button and accordion as the house, `data-layer` / `data-look`; a switch "Maße" (`Aus | An`, `FLAGS`-style: `dim`, default
  An on these pages) beside it. Reset = defaults.
- **URL.** `?cam=&at=&ebenen=<layer>.<look>,…&dim=0` replaces `&look=`: `ebenen=` only for non-defaults, `dim=0` only when Maße
  is off; a bare URL is the default view. `look=` is no longer read or written (`VIEW_KEYS`, `VALID`). `show.py --page …` writes
  `&ebenen=haus.detail,einbauten.detail,moebel.detail` instead of `&look=full` (the rendered look it opened before).
  `window.__fl`-style page hooks (`__ofen`, …) replace `setLook(name)` / `look()` by `setLook(layer, look)`, `setLooks(map)`,
  `looks()`, `dims` keeps counting the lines.
- **Risks.** Skizze objects next to Detail ones on one page draw translucent white over real materials: check by eye in a shot.
  The cutaway test per object is needed because the layers can now mix.

## Tradeoffs

| Choice | Alternative | Why |
|---|---|---|
| Look = a material set | One material with per-object uniforms | Fixed uniforms keep the TSL graphs unchanged; the cost is memory and compile time, paid lazily. |
| No blend | Animate between looks | Decided (D148); a blend would need per-object uniforms. |
| Old keys dropped | Read `p=` and the old layer keys | Owner's review: no consideration for old links. Plan versions still load (fallback layer list, not a link feature). |
| `LAYERS` in the core | List in the viewer | The owner asked for data-only extension (ADR-001-XEWL: one place). |

System docs are updated at `/spec:archive`.
