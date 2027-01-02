---
title: "Architecture: Frechenlehen house model"
created: 2026-10-08
edited: 2026-12-28
---

# Architecture: Frechenlehen house model

## Overview

The house is described once, in a **pure-Python core** (`code/house_core.py` plus the sub-model modules
`code/ofen.py` (stoves), `code/desk.py` (Büro desk), `code/bad.py` (Bad Großeltern),
`code/kueche.py` (Küche), `code/gaeste_wc.py` (Duschbad, sub-model Gäste-WC), `code/garderobe.py` (Flur Garderobe, house only), `code/regal.py` (Schrank im Büro), `code/schrankbett.py` (Schrankbett), `code/gaestebad.py` (Gästebad), `code/elternbad.py` (Bad Nadine & Till) and `code/waschkueche.py` (basin of the Waschküche, house only), no `bpy`). Three
**backends** turn its **Blueprint** into output
([ADR-001-XEWL](../architecture/adr-001-xewl-shared-python-core.md)):

- `build_house.py` builds the Blender scene, from which Blender rendered the stills and the film.
  **Dormant** since issue #35: kept and compiled by `tests/test_blender_scripts.py`, but not
  run or maintained; `frechenlehen.blend` is frozen at `7805879` (last parity-green full check).
  Re-enabling: `CLAUDE.md` › Running › Blender backend.
- `export_gltf.py` writes a `.glb` for the three.js **viewer** in `web/`. GitHub Pages
  publishes the viewer.
- `export_plans.py` writes the six **plan sheets** for the architect to `plans/` (committed).

Details on running the scripts and on pitfalls are in `CLAUDE.md`. The script table is in
`README.md`.

```mermaid
flowchart TB
    subgraph inp["input/"]
        PDF["plans PDF/PNG"]
        PH["detail photos"]
    end
    subgraph py["code/ — Python"]
        CORE["house_core.py<br/>pure Python, no bpy"]
        OF["ofen.py<br/>stoves, part of the core"]
        DK["desk.py<br/>desk, part of the core"]
        MO["mesh_ops.py<br/>triangulate · orient"]
        BH["build_house.py<br/>Blender backend"]
        EX["export_gltf.py<br/>glTF backend"]
        EP["export_plans.py<br/>plan-sheet backend"]
        PA["paint.py"]
        WR["windrose.py"]
        GA["garden.py"]
        FI["film.py"]
        TO["tour.py<br/>routes, Standpunkte → camera keys"]
        SH["show.py<br/>view URL on objects"]
    end
    subgraph blender["Blender 5.2 (dormant)"]
        SC[("scene in frechenlehen.blend")]
        EV["EEVEE renderer"]
    end
    subgraph web["web/ — Vite + three.js"]
        GLB[("public/frechenlehen.glb<br/>generated")]
        APP["viewer<br/>WebGPURenderer + TSL"]
    end
    PDF -. measured by hand .-> CORE
    PH -. modelled by hand .-> CORE
    OF & DK <--> CORE
    CORE --> BH & EX & EP
    CORE --> PA & WR & GA & FI
    CORE --> TO --> FI & EX
    MO --> EX & EP
    EP --> PLANS[("plans/*.svg<br/>committed")]
    PLANS -->|npm run blueprint copies| APP
    EP -->|re-exported in Actions| PAGES
    BH & PA & WR & GA & FI --> SC
    SC --> EV --> OUT["tmp/film/*.png → mp4,<br/>docs/images/*.png"]
    EX -->|npm run blueprint| GLB --> APP
    CORE --> SH -->|opens view URL| APP
    APP -->|vite build · Actions| PAGES[("GitHub Pages")]
```

## Technology stack

| Part | Role |
|---|---|
| Python 3 | The core, `mesh_ops` and the glTF backend use only the standard library and run with the system `python3`. The Blender scripts run on Blender's own Python with `bpy`, `bmesh`, `mathutils`. |
| Blender 5.2 | Scene, materials (shader node trees), Geometry Nodes (grass), EEVEE render, AgX view transform. |
| Blender MCP server | How the agent runs code in the open Blender (`execute_blender_code`). |
| three.js 0.187 | Viewer: `WebGPURenderer` with TSL node materials. It falls back to WebGL2 automatically ([ADR-003-SKGB](../architecture/adr-003-skgb-webgpu-tsl.md)). |
| Vite 8 | Bundler and dev server for `web/`; vanilla JS, no framework. |
| pytest · Vitest · Playwright | Python tests, web unit tests, browser e2e (headless Chromium on the real GPU via `web/gpu.js`: ANGLE on Metal, on Linux on Vulkan; WebGL2 path). pytest runs from a repo-local `.venv` (`requirements-dev.txt`); `pytest.ini` registers the marker `slow` (plan-sheet determinism and currency) with `--strict-markers`. Playwright starts no server of its own: project `dev` tests `/`, project `preview` the build under `/frechen_blender/` (setup project `build` runs `npm run build` first), both on the one dev server on 5377; tests tagged `@eye` are left out unless `@eye` is on the command line. `scripts/check.sh quick\|full` runs and times the two check tiers. |
| GitHub Actions + Pages | Builds the `.glb`, the plan sheets (`export_plans.py`, so Pages never serves stale `plans/`) and the viewer on push to `main` and publishes `web/dist`. |
| ffmpeg | Encodes the film frames to H.264 MP4. |
| YouTube (`~/.claude/skills/youtube/yt`) | Hosts the Rundgang film, unlisted; the README links the newest upload (`just film-publish`, issue #80). |

## Components

### `house_core.py` — the core

```mermaid
flowchart LR
    C["constants<br/>W_OUT, Z_OG, RIDGE_Z, ST_*…"] --> B
    B["builders<br/>build_eg, build_og, build_stairs,<br/>build_roof, build_cladding,<br/>build_cross_boards, …"] --> PR["primitives<br/>add, box, lbox, sweep, column,<br/>prism, boards, wall, frame"]
    PR --> GEO[("GEO, PARTS<br/>+ SMOOTH, PIVOT,<br/>OPENINGS, LEAVES")]
    MD[("MAT_DEF, PAINT,<br/>ROOM_LIGHTS, ROOM_LIGHT_H")]
    GL["garden_layout()"]
    GEO & MD & GL --> BP[("build() → Blueprint")]
```

- **Stoves.** `code/ofen.py` holds the Ofen sub-model (`ofen_neu()`: a triangular stove in the NW corner, legs `OFEN_A` = 1.00 along
  the Flur and west wall, its front on the hypotenuse; benches from `BANK_AT`, a straight bed `OFEN_BED_W` × `OFEN_BED_L` = 0.70 × 1.90), its placement in the Stube
  (`ofen_im_haus()`: in the house the bed `BED_PARTS` stands `BED_OFF` = 1.5 cm further off the Flur wall, clear of the Stube door's casing, #150; the page is unchanged) and `werkstattofen()`; `house_core` imports it and calls them, `build_ofen()`
  stays in `house_core`. `ofen.py` uses the primitives and `GEO`/`PARTS` through `house_core` (the two
  modules import each other). Its materials are entries of `MAT_DEF`.
- **Desk.** `code/desk.py` the same way: the plain table builder `desk()` (OG laundry table),
  `desk_neu(c, x0, y0)` (the Büro desk: cherry top 190 × 100 (`DESK_W`/`DESK_D`) on the cast-iron
  crank frame, two monitors, MacBook, keyboard, trackpad, built straight into collection `c`: `EG`
  at `DESK_AT`, or `Desk` at the origin) and `stuhl()` (the wooden country chair, #127: object `<c>_Holzstuhl`, in
  `FURNITURE`, at `CHAIR`; materials `TeakX`/`TeakZ`, cushion `Boucle`; one `rnd` for the whole chair, the one
  global draw the board chair took there, so no later part shifts); `build_desk()` stays in `house_core`. The
  static frame is furniture in `<c>_Moebel`; the lifted parts (top, top bars, spindles) are
  `<c>_Schreibtisch`, the hand wheel `<c>_Handrad` (`PIVOT` at the hub). `LIFT` (object → metres
  up, `LIFT_DZ` = 0.30) holds `_Schreibtisch`, `_Geraete`, `_Bildschirm_L/R`; `CRANK` (object →
  axis, degrees) turns `_Handrad` 4 × 360° per stroke. Frame and wheel draw `rnd` from their own
  `random.Random(18)` (the top and spindles take the old table's five global draws), the devices
  from `random.Random(3)`, so no later part shifts. Each screen pane is an object with a `PIVOT` (lower-left corner) and a `TURN` (yaw);
  its material carries `image` (path under `web/public/`) and `size` (w, h in metres), mapped in
  object space by both backends (`local()` stores the mesh unturned).
- **Bad Großeltern.** `code/bad.py` the same way: `bad_neu(c, x0, y0, walls=False)` builds the bathroom (`walls=True`, the sub-model, #99: also its four walls via `waende()`, the shutter cross boards built by `build_bad()`; its viewer page has no wall planes any more) into
  collection `c` with the room's inner SW corner at (x0, y0) (`EG` at `BAD_AT`, or `Bad` at the
  origin), after `input/2026-11-08 input/grosseltern_v4.svg`, variant B of `input/2026-11-28 input/bad_grosseltern_optionen.svg` and, since #66, `input/2026-12-01 input/bad_grosseltern_v3.svg` and, since #135, the sketch in issue #135: no wall of its own any more (the 12 cm front wall and its door are gone; the east opening to the bedroom is closed by two glass sliding leaves, `schiebetueren()`, below). `NICHE` 1.42 is where that wall's north face stood: the stone floor, the shower's and WC's depth (`YI`) and the east wall's tile run end there. The room is one: the walk-in shower 90 × 142 in the west (`XS`, no tray, limestone via `house_core.limestone()` to `CLAD` round the WC window `WCF`, which stays free; head on the south wall; glass `GL` 75 from the south wall on its east side, entry 67), east of it the toilet (`TX`) + WC tiles (`toilet()`, `wainscot()`, south and east wall). On the west wall the Waschbecken doppelt 120 × 47 (`waschbecken(…, taps=2)`; `BS` its south end 10.10, `BW`, `BD`; the north part stands in front of the window's lower part) and, on the wall piece south of the window, a wood-framed mirror 50 × 85 (`MW`, `MH`, `MF`, `MZ`) over the southern mixer with two `wandlampe()` at `WANDLAMPE_SPIEGEL_H`; along the north wall from the west wall to the shaft (`SCHACHT_X`, 5 mm clear) one `schrankwand()` `SWW` 172.5 × `SD` 60 × `SH` 2.385 (pine, two bays of two doors with raised panels and knobs, object `<c>_Moebel`, furniture, sides from z 0.014). `schiebetueren(c, dx, dy)` (#135 variant B): two sliding leaves as the objects `<c>_Schiebetuer_1` / `_2` (pine, Milchglas 2 × 4, as `elternbad.tuer()`), east faces `FACE` 2.5 / 9 cm off the wall face (x 2.358; the pull bar and the other leaf's plate pass 6 mm apart), each on a Metall rail + brackets in `<c>_Innentueren` (the outer rail 3 cm higher), `LW` wide closing `OPEN_Y` (10.076 .. 12.12) with `OVER` 4 cm overlap; built open stacked south (north edge `STACK` 10.08), `SLIDE` = the travel to closed, in `LEAVES` and `SLIDING`, not `DOORS`; own `random.Random(135)`, no global draws. `WESTFENSTER` (111.4 wide, house y 10.656 .. 11.77: 25 % off the #66 window's south end, sill 0.75 to the ceiling, with larch cladding trims) is built by `build_eg()`; the north window is gone (`build_eg()` closes the wall and burns that `wall()`'s one draw). Own `random.Random(5)`; the global stream is set back and the former bathroom's draws burnt (`OLD_DRAWS`, `hc.restream()`). Its floor too, last
  and from its own `random.Random(7)` (`floor()`: limestone to `NICHE` and a strip along the west wall, oak elsewhere, a `Fuge` base in
  `_Boden`, laid with `tiles(…, rng)`); the house leaves the room (`BAD_EG`) out of the EG's
  `floor_cover()`. The outer walls and the bedroom wall stay in `build_eg()`. `PLAN_ROOMS` has the one room "Bad Großeltern" (the architect's "WC Großeltern" is part of it).
- **Küche.** `code/kueche.py` the same way: `kueche_neu(c, x0, y0)` builds the U in the Essen's SW corner after
  `input/2026-12-02 input/kueche_v3.svg` (earlier `kueche_u_v2.svg`, `kueche_optionen.svg`; generators beside them) straight into
  collection `c` with the room's inner SW corner (Heizraum wall × terrace wall) at (x0, y0) (`EG` at `KUECHE_AT`
  (2.772, 0.415), or `Kueche` at the origin, so the sub-model lies at x, y ≥ 0): fronts 60 from the walls (`XF`, `YF`, `YN`),
  granite 62; the Westzeile to the Speis's drywall (`YB`: drawers, the cooktop 90 `KOCHFELD` on its unit `WK` in the
  run's middle under the steel hood `haube()` (object `<c>_Haube`, `HAUBE` = depth, lower edge; einbauten; own `random.Random(102)`); drawers, the blind
  corner), the Südzeile to `SUED_END` (blind corner, drawers), then the Wamsler (`HERD`, x from, to) partly under the south
  window `FENSTER`, and the Nordzeile along the drywall to `NORD_END` (the dishwasher, the sink at `SPUELE`, drawers); no wall cabinets. Positions are written in house coordinates and shifted; own
  `random.Random(14)`. `wamsler(c, x1, yw, zc, rng)` builds the wood range (object `<c>_Herd`, not furniture,
  its fire in `FIRES`) facing north, its back to a wall at y = yw, its flue at zc into that wall; `kueche_neu()` calls it with
  `random.Random(131)`, so it is on the sub-model page too. `kamin()` (house only, own `random.Random(1231)`) builds its
  chimney outside, one object per storey (`EG_Kamin`, `OG_Kamin`, `Dach_Kamin`; axis `KAMIN_X`, `KAMIN_Y`, breakthrough `KAMIN_Z`). `hochschraenke(c)` (house only, object `<c>_Hochschrank_Kueche`, own
  `random.Random(1230)`) builds the tall cabinet with the oven at `Z_OVEN` and the fridge to `Z_FRIDGE` with a cabinet over it
  on the Flur wall against the Stube wall, round the Abzug, as one Bauernschrank like the Besenschrank (after `input/2027-01-01 input/bauernschrank.png`, materials `AltkieferZ` / `AltkieferX`; `house_core.bauernfront()`: a framed door, panels of boards, small hinges, the key; `bauernrahmen()`: cornice `KRANZ`, foot board, bun feet, its mouldings mitred by `leiste()`; a post `HP` on its west side; `HOCH`, `YH`; both to `ZH` 2.385, under `room_parts`' ceiling test, so they divide no room). `house_core` keeps the
  old kitchen's Besenschrank (`besenschrank()`, `BESEN`, furniture in `EG_Moebel`) and the Abzug (`ABZUG`, `EG_Waende`). The room's walls, the kitchen door and the Speis stay
  in `house_core`: `speis()` (own `random.Random(9)`: the shelves `SPEIS_REGALE` A along the Flur wall and B on the
  drywall, both along x from the Heizraum wall to the Küche wall, the aisle 92 between them, stocked by `vorrat()`), `speis_essen()` (own `random.Random(25)`: the closed drywall
  `TROCKENWAND` as the Speis's south wall, one plastered box in `EG_Waende`) and the Speistür `SPEISTUER` (90, y 4.349 .. 5.249, over the aisle): a door entry of the Speis/Küche wall's
  `interior()`, hinged south, open flat into the old Küche. The dining table and its chairs stand 20 cm south of the
  U's axis (`kueche.YF`, `kueche.YN`); `table(…, ax="y", name=…)` and `chair(…, name)` build its variant north-south
  (`ESSTISCH_GROSS`, objects `EG_Tisch_Gross`, `EG_Stuehle_Gross`, furniture) between `random.getstate()` and
  `restream(st, 0)`, so it draws nothing. `SWAP` (object → (group, alternative?)) → `Blueprint.swap` → glTF node
  extras `swap`/`swap_alt`; the viewer shows one side (`web/src/swap.js`).
- **Duschbad (sub-model Gäste-WC).** `code/gaeste_wc.py` the same way: `gaeste_wc_neu(c, x0, y0, walls=False)` builds the
  Duschbad by the back hall (one room, the north wall at `YN`/`YF`) into collection `c` with the room's inner SW
  corner at (x0, y0) (`EG` at `WC_AT`, or `GaesteWC` at the origin), after
  `input/2026-11-27 input/hintereingang_optionen.svg` (variant B); positions in house coordinates and shifted. Its
  walls: (sub-model, `walls=True`, #99: also the south, west, east and the hall's north wall via `waende()`, no wall planes
  on its viewer page) the north wall (`interior()` with the door `DA`..`DB`, hinged east, outward). Walk-in shower in the east
  (`XS`, glass `GL` from the south wall, `hc.shower()` + `hc.limestone()`), toilet (`TX`) and WC tiles
  (`toilet()`, `wainscot()`), the basin (`waschbecken()`, einzeln 40 × 28, `tile=WC_TILE_T`) on the west wall at `BM`
  under a `wood_mirror()` 40 × 60, and in the back hall the shoe rack (`schuhregal()`: `_Schuhregal`, `SHOE_Z` nine levels
  up to 2 m, and `SHOE_PAIRS` pairs of shoes in `_Kleidung`, both in `FURNITURE`, shoes from `random.Random(27)`); own
  `random.Random(12)`, the north wall, the toilet and the shower from the global stream, which is then set back
  (`OLD_DRAWS`, `restream()`). It also builds the back hall's other two doors: `back_door(c, dx, dy)` and the
  glazed Windfang door (`panel_door(…, leaf=)`; the long wall keeps an open passage there). The
  three leaves are objects of their own (`_Hintertuer`, `_WC_Tuer`, `_Windfangtuer`) with a
  `PIVOT` at the hinge and a `SWING`. The floor stays the core's limestone (`GAESTE_WC_EG`).
- **Garderobe.** `code/garderobe.py` (house only, no sub-model): `garderobe_neu(c)` builds on the big Flur's south wall
  (`YW`, x `GA` .. `GB`) the hook board (`FichteZ`, 1.35–2.00), `N_HOOKS` iron hooks in two staggered rows (`HOOK_Z`), the hat
  shelf on four brackets (`SHELF_Z`; board, shelf, hooks in `EG_Garderobe`, a built-in), six coats (`maentel()`, `EG_Kleidung`,
  furniture) and under them the bench (`bank()`, `BANK`, `EG_Garderobenbank`, furniture: `HolzX` plank, `Gruen` legs, after the
  user's photo); own `random.Random(61)`, no global draw. The Flur's two Wandlampen 18, 19 hang over the shelf at `LAMPE_H` 2.20.
- **Sub-model floors (#99).** Every `build_<page>()` lays its page's floor with `house_core.room_floor(c, rects, limestone,
  seed)`: a `<c>_Boden` base (`Fuge`) and `<c>_Bodenbelag` pieces from `tiles()` (limestone slabs in the Gästebad and the
  Duschbad incl. its back hall, oak planks elsewhere: Ofen `ofen.ROOM`, desk `desk.ROOM`, Küche, Regal, Schrankbett), the
  page's own `random.Random(seed)` (71 .. 77), so only the joints differ from the house, whose floors, walls and `rnd` stay
  bit-identical. Bad and Elternbad keep the floor they lay in their own builder. Door openings of a page's own walls
  (#152): `room_floor()` pages add rects through them, and `schwelle(c, x0, x1, y0, y1, limestone, seed)` lays one solid
  `<c>_Schwelle` (limestone 1.8 cm, oak 1.4 cm, own `random.Random(seed)`) from the room's edge to the wall's outer face where the
  house has the next room's floor (Bad: the east opening to the bedroom, seed 78; Elternbad: the sliding door's opening).
- **Later additions (2026-12-30), no global draw.** `yogamatten()` lays `OG_Yogamatten` (in `FURNITURE`, fixed `rnd`) before the Yoga
  room's west window (`schrankbett.FENSTER`). `build_furniture()` puts two `armchair()`s (the Stube's builder, `name=`) in front of
  the Tafel as the object `EG_Sessel_Buero` (in `FURNITURE`; the stream set back with `restream(st, 0)`), and beside the Schlafzimmer's bed two
  `wandlampe()`s at `NACHTLAMPE_H` 0.95 on the low wall (x 11.63), so their `WALL_LIGHTS` come last and no other site's index moves.
- **Tafel.** `house_core.tafel(c)` (#156, `EG`, own `random.Random(156)`, no global draw) builds the Bibliothek's blackboard on the
  south wall (`TAFEL_X` = (10.15, 12.65), `TAFEL_Z` = (0.65, 2.00) since 2026-12-03, `TAFEL_FRAME` 0.03): the spruce frame, chalk tray and three chalks in
  `EG_Tafelrahmen` (a built-in: layer Einbauten) and a 9 mm pane `EG_Tafel` (`Tafel` material, `image` `textures/tafel.jpg`, `size`) with a `PIVOT` at the
  lower corner of its east edge and a `TURN` of 180°, so the image reads left to right from the room (the same image mapping as the desk's screens).
  Over it hang 4 Wandlampen evenly (`TAFEL_LAMPEN`, each centred on its quarter, at `WANDLAMPE_SPIEGEL_H`; 21 and 22 beside it are gone).
- **Schrank im Büro.** `code/regal.py` the same way: `regal_neu(c, x0, y0, walls=False)` builds the
  Tegernsee bookcase around the Bibliothek's east window into collection `c` with the room's inner
  SE corner at (x0, y0) (`EG` at `REGAL_AT` into `EG_Moebel`, i.e. furniture; or `Regal` at the
  origin), after `input/2026-11-11 input/buero_regal_v2.svg`: two 94 columns, the middle 94 split
  into a base under the window and a bridge over it, one stepped cornice, books; own
  `random.Random(14)`; `vitrine(c)` the set's 52 vitrine in the NW corner (`VITRINE_AT`, house only,
  `random.Random(15)`). The openings around it are defined once there (`FENSTER`, `BALKONTUER`,
  `TUER`, the Büro door moved `SHIFT` = 0.50 m west) and `build_eg()` passes them to its
  `wall()` / `interior()` calls; `walls=True` (the sub-model) adds the pieces of those three walls
  (`waende()`, global random stream). `tuer(c)` gives the Büro door's leaf an object of its own
  (`<c>_Buerotuer`) with a `PIVOT` at the hinge and a `SWING`.
- **Schrankbett.** `code/schrankbett.py` the same way: `schrankbett_neu(c, x0, y0, z=0, walls=False)` builds
  the Yoga room's wall bed into collection `c` with the room's inner NW corner (west wall × north wall,
  since 2026-11-25) at (x0, y0) on floor z (`OG` at `SCHRANKBETT_AT` = (0.31, 12.485), case into `OG_Moebel`;
  or `Schrankbett` at the origin, the room at y < 0, `walls=True` adding the west wall (plain since its
  window merged into the room's other one) and the north wall via `waende()`). Written in local coordinates (y from the north wall into the room) and
  mirrored into the house (y0 − y). (`input/2026-11-13 input/schrankbett_v1.svg` and its generator
  `schrankbett_svg.py` show the former south-wall version and no longer run against the module.) Case:
  back, two sides to the front (`D`), hinge fittings, the 1.46 niche (`NW`, width `W` = 1.498), top board and
  Blende from `BLENDE` = 2.10 to `TOP`. The bed (`BW` = 1.44) is built folded down, `<c>_Klappbett`
  (underside: board, frame 8 mm proud, six raised fields; side rails, head and foot boards, slatted base,
  one mattress, two pillows, duvet) with `PIVOT` on its hinge axis (`A` = 0.20 from the head end, `DU` = 0.08
  above the underside, `ZU` = 0.16 above the floor) and `CRANK` ((1, 0, 0), −90: towards the north wall);
  folded up its underside is flush with the case's front (`D` = 0.45) and the swing peaks at 2.08, under
  the Blende. Its feet `<c>_Klappfuesse` share pivot and crank and carry a `FOLD` (hinge at the underside,
  (1, 0, 0), +90): they fold onto the underside meanwhile.
  The viewer's `liftingNodes().update(t, on, touring)` keeps both folded up during the Rundgang and the film.
  Furniture (`OG_Klappbett`, `OG_Klappfuesse` in `FURNITURE`). Own `random.Random(16)`; it replaces the
  Yoga room's `bed()`.
- **Gästebad.** `code/gaestebad.py` the same way: `gaestebad_neu(c, x0, y0, z=0, walls=False)` builds the
  OG Bad at the end of the Flur into collection `c` with the room's inner SW corner at (x0, y0) on floor
  z (`OG` at `GAESTEBAD_AT` = (0.31, 5.46), called from `build_sanitary()`; or `Gaestebad` at the
  origin, `walls=True` adding the pieces of its four walls via `waende()`). Along the back (west) wall:
  the walk-in shower in the SW corner to `SN` = 6.865 (`hc.shower(tray=False)`; `hc.limestone()` to
  `CLAD` 2.0 on the west wall, above the small window's sill `WS` only beside it, and on the south wall
  to the glass; the head on the slabs), a glass wall on `PA` = 1.319 from the south wall to `YG` = 6.34, a glass pane at `SN` from the west wall's
  slabs to `GX`; north of it `wanne()`, the freestanding slipper tub (`TL` × `TW` = 1.65 × 0.75 from `YT`,
  3.5 cm off the west wall): 48 closed 8-vertex wall segments and as many rolled-rim segments (`hc.add`)
  round a superellipse that narrows to the bottom, the rim rising from `FOOT` 0.60 (north) to `HEAD`
  0.74 (south, to the shower; both under the window's 0.75 sill), an inner floor prism, four turned claw
  feet, the chrome tap with spout and hand shower on the west wall at `TAP` (foot end), own
  `random.Random(32)`. East of the glass the open WC (toilet centred on `TX`, `wainscot(sides="se")`).
  On the north wall the Waschbecken einzeln 60 at `BX` = 1.46, above it `wood_mirror()` 80 × 85 from
  1.17. The Flur door (`TUER`) is defined here; `build_og()` uses it. `tuer(c, dy)` is its `interior()` entry (#190): hinged south, built open flat in the room, its leaf the object `<c>_Gaestebadtuer` with `SWING` ±180° (through the room) and its `PIVOT` (`panel_door(leaf=)`); `build_gaestebad()` passes the swing. Own `random.Random(18)` for
  mirror and shower limestone. The floor stays the core's limestone (`BATHS_OG`: north of `YG` one
  rectangle, south of it shower and WC apart, the slabs ending under the glass). It returns its
  dimension lines.
- **Bad Nadine & Till.** `code/elternbad.py` the same way: `elternbad_neu(c, x0, y0, z=0, walls=False)`
  builds the OG Bad between Waschküche and Schlafzimmer into collection `c` with the room's inner SW
  corner at (x0, y0) on floor z (`OG` at `ELTERNBAD_AT` = (5.59, 0.40), called last in `build_sanitary()`
  so the other Wandlampen keep their order in `WALL_LIGHTS`; or `Elternbad` at the origin, `walls=True`
  adding the pieces of its four walls, the window with its shutters and the limestone floor via
  `waende()`). Rebuilt in #134. The opening `TUER` = (0.65, 1.58) at the south end of the east wall, the room `ROOM` and the
  south window `FENSTER` are defined here; `build_og()` (bare opening, then burns `OLD_DOOR_DRAWS` = 7) and `BATHS_OG` use them.
  The door is a sliding leaf: `tuer()` builds the lining, casing (7 × 1.5 cm) and a rail over the east wall (`<c>_Innentueren`,
  one rnd) and the leaf as the object `<c>_Schiebetuer` (pine stiles and rails, Milchglas in 2 × 4 fields, flush pulls, two
  hangers; built open, parked north over the wall, 1 cm past the opening) with `SLIDE` = `SLIDE_BY` (negative y: rolls
  south over the opening); in `LEAVES` and `SLIDING` (the plan sheets' symbol), not in `DOORS` (no swing); `build_elternbad()`
  passes `slide`, `main.js` / `submodel.js` animate it while Möbel is on through `slides.js` like the SWING doors. Along the north
  wall from the east wall: the toilet at `TX` = `WO` − 0.40 facing south, the bidet (`hc.bidet()`, `BIX` = `TX` − 0.60, 36 wide: floor-standing, the
  toilet's foot and pedestal, an open oval bowl, a deck mixer, no cistern; own `random.Random(17)`), `wainscot` behind both
  (north and east wall, `sides="ne"`), then the walk-in double shower to the west wall (2026-12-25; `hc.shower(…, tray=False)` twice, one call per
  place, `SD` = 0.90 deep from the north wall, the floor runs through, drain and glass on its 0.018 top): one glass `GE` (20 clear
  of the bidet), none at its middle `GM` (the west place's `glass=[]`), both heads on the north wall, each over its
  drain (2026-12-30); their risers are the only things on the north wall above
  `SILL`, 12 mm clear of its face (the slabs end at `SILL`); `limestone()` on the west wall (`CLAD` 2.0) and the north wall to `SILL` = 1.70: the north wall is the Waschküche
  partition with the Oberlicht above. On the south wall west of the window the `hc.waschbecken(taps=2)` doppelt `BW` 100 (15 cm clear of the
  reveal) at `BX` under a `wood_mirror()` 100 × 85 (`MZ` 1.17) with two Wandlampen, one more left of the window (`LX`). Own
  `random.Random(3)` for mirror and cladding, `random.Random(134)` for the door,
  `random.Random(4)` for the sub-model floor; the fixtures of #33 drew 22 global values, burnt (`OLD_DRAWS`, `hc.restream()`).
  It returns its dimension lines (Raumbreite, Raumtiefe, …). The Oberlicht: `OBERLICHT` =
  (`WI` + 0.10, `WO` − 0.10), `PFOSTEN` = (`GM`, `GE`) (the shower's middle, its glass line); `build_og()` and `waende()` both cut the north wall with a `wall()`
  kind `I` op from `SILL` to the ceiling (one random draw, as the plain wall; the Oberlicht half a metre high under the 2.20 room height) and call `oberlicht(c, dx, dy, z0, z1)`:
  a pine (`Innentuer`) lining of the full wall depth (sill and jambs 5 cm, mullions 6 cm, a 7 cm head board under the
  ceiling), Milchglas 8 mm in the wall's middle, beads 2 × 2 cm on both sides, one rnd (`random.Random(30)`), in
  `<c>_Innentueren`: for the plans a built-in, whose head board, cut at `ROOM_CUT` 2.15, parts Bad and Waschküche
  (frames in `_Fenster_Tueren` are skipped there). The four Waschküche table lamps in `WANDLAMPEN_OG` hang at
  `waschkueche.LAMPE_H` = 1.515, their top 10 cm under its edge.
- **Waschküche.** `code/waschkueche.py` (house only, no sub-model): `waschkueche_neu(c, z)`, called last in
  `build_sanitary()`, builds the basin of the OG Waschküche (x 5.59 .. 8.59, y 2.79 .. 6.06); the room's floor is the core's
  limestone (`ROOM` = (5.59, 8.59, 2.79, 6.06) in `BATHS_OG`, issue #28: the whole Waschküche tiled like the OG baths, none under
  its walls, top at the bathroom floors' 0.018). Since #136 `basket_cupboard(…, n)` (baskets per shelf, width ≤ 0.66) is half as
  long, y 3.612 .. 4.781 near the table, two baskets per shelf (`build_furniture()`), and the washer + dryer tower
  (`machine(…, face=1)`: front east; `face` default −1 keeps the old signature) stands in the NW corner behind the room door, x 5.592 .. 6.21,
  y 5.44 .. 6.058 (62 × 62, 2 mm off the walls); the room door opens 90° (`flat=False`, leaf at x 7.15). The
  draws of a removed shower cabin are burnt here (`SHOWER_DRAWS`) and the cupboard's old count (103, `restream(st, 103)` kept) in `build_furniture()`. On the east wall the Briol sink (`briol()`: deep ceramic sink 60 × 45 after `waschbecken-briol.jpeg`, rim 0.85, 30 high, lip all round, hung on the tiles, waste pipe to the wall, two wall taps with cross handles 24 cm over the rim) on `BY` = 4.70 (tiles 3 cm; it stayed where it was when the tower left the east wall) on `wainscot(sides="e")` tiles 12 cm wider each side, `wood_mirror()` 80 × 85 above; its Wandlampe
  is the `WANDLAMPEN_OG` entry (an entry may carry a 5th value, its height: here `WANDLAMPE_SPIEGEL_H`). Nothing on
  the south wall above 1.70 (the Bad's Oberlicht). Own `random.Random(29)`.
- **Limestone cladding.** `limestone(coll, along_x, face, n, ua, ub, z0, top, rng, dx, dy)` clads a
  shower wall in `<coll>_Fliesen`: a `Fuge` backing 2 mm off the wall, `Kalkstein` slabs 6..12 mm proud,
  rows of about 0.5 m, slabs 0.4..0.8 long from `rng`, joints 4 mm. Used by `bad.stone()` and
  `elternbad.py`. `shower(…, tray=True)` builds a ceramic tray; `tray=False` a walk-in shower on the floor.
- **Waschbecken.** `waschbecken(coll, wx, wy, fx, fy, w, d, taps, z, tile, rng)` builds one
  washbasin into `<coll>_Sanitaer` in the wall frame of `at_wall()`: the hollow `Keramik` basin
  (top z + 0.85, 17 cm high, `taps` mixers), the `Metall` Waschbeckenständer and the bottle trap;
  `tile` puts it in front of WC tiles. Every Part shares one `rnd` from `rng`, else a new
  `random.Random(16)` per call. Callers: `build_sanitary()` (OG WC with
  `wc_mirror()`; the OG Flur's basin on its Waschtisch went on 2026-11-25 for `bauernschrank()`, furniture
  from `build_furniture()`, own `random.Random(25)`), `wood_mirror()` for the back hall's mirror in
  `gaeste_wc.py` and the mirrors in `gaestebad.py` and `elternbad.py`, each with its own `rng`,
  `gaestebad.py`, `elternbad.py`, `gaeste_wc.py` and `bad.py`.
- **Schreibplatz (#44).** `schreibplatz(c, z)` (from `build_furniture()`) builds the Schlafzimmer's small
  country desk and its ladder-back chair into object `<c>_Schreibplatz` (in `FURNITURE`) at `SCHREIBPLATZ`
  (the top's x/y range, west of the low wall at the bed's head); `Innentuer` pine, top and seat in
  `KieferY` (the same pine, grain along y); own `random.Random(44)`, an explicit `rnd` on every part (one for the desk, one for the chair), so no other
  object's shading shifts. `schreibplatz(c, z, rect, at, o, seed)` builds the same desk turned against a wall
  along x (`at` = (wx, wy), sitter south, `rect` local, grain `KieferX`): the OG Flur's at the Bichlach wall
  (2026-11-25), into `OG_Moebel`, `random.Random(45)`. `sofa(c, cx, cy, face, n=3, z=0)`: the Stube's
  three-seater, or with `n=2` the Bichlach's two-seater.
- **Sub-models.** `build_ofen()` / `build_desk()` / `build_bad()` / `build_kueche()` /
  `build_gaeste_wc()` / `build_regal()` / `build_schrankbett()` / `build_gaestebad()` / `build_elternbad()` return a Blueprint of the sub-model alone (`garden=None`, its dimension lines
  in `dims`) for `web/ofen.html` / `web/desk.html` / `web/bad.html` / `web/kueche.html` /
  `web/gaeste_wc.html` / `web/regal.html` / `web/schrankbett.html` / `web/gaestebad.html` / `web/elternbad.html`. A dimension label containing "angenommen" is an assumed
  measure (shown in italics).
- **Geometry accumulator.** Builders append vertices, faces, material names and an `rnd`
  value per face to `GEO[(collection, object)]`. Faces are polygons (quads or n-gons, may be
  concave) with no consistent winding. Each `add()` call is one **Part** (a closed solid,
  except the two open lamp cones); `PARTS` records its face range.
- **Local wall frames.** `frame(ax)` returns `P(u, t, z)`, so wall, door and cladding code
  works for walls along x and along y.
- **`MAT_DEF`** is a pure data table of the `FL_*` materials: `rgba`, `wood`, `speck`,
  `bump`, `alpha`, `emit`. **`PAINT`** holds the RAL overrides for the plain materials (`FL_Front`:
  the painted kitchen and Speis cabinet fronts, built by `mallnitz_front()` in the core).
- **Shutter cross boards** (`build_cross_boards()`) are computed from the shutter Parts, per
  storey (`Laeden_Querbretter`, `OG_Laeden_Querbretter`). Each board keeps its shutter's
  `rnd`. `build_cross_boards(colls)` takes the collections (house: EG, OG); the Regal and
  Elternbad pages call it for theirs (`Regal_Laeden_Querbretter`, `Elternbad_Laeden_Querbretter`, #99).
- **Outside** (`build_outside()`): `balcony()` (OG east and south) and `verschlag()` (`OG_Verschlag`, in the reveals of
  `OG_NORTH_DOORS`, top at `OG_SILL`) share the board work in `railing()` (`cut`, `slot`, `rim`, `joints`: the Verschlag's wider, taller cut-outs between slimmer boards); `verschlag_glas()` builds the variant `OG_Verschlag_Glas` in the same reveals (no draws); `build_terrace()` lays the east paving,
  `gravel()` a Kiesfläche with its Kiessaum (`Kies_*`, `Kiessaum_*`), `build_path()` the paved path `Weg` from the back door, `build_annex()` the annex on `ANNEX` (x0 = 0, the
  west wall). New parts draw from their own `random.Random`; the draws of the removed ones are burnt.
- **Garden layout** (`garden_layout()`): ground, no-grass rectangles computed from `GEO`,
  windrose rectangles, density field, the grass clump and the shrub placements.
- **Room lights.** `ROOM_LIGHTS` (x, y, floor z) plus `ROOM_LIGHT_H`, the light height above
  the floor: only the Speis.
- **Bordüre.** `borduere()` (after `build_wandlampen()`) paints the border of `input/2027-01-01 input/borduere.jpg` under the ceiling of
  Küche / Essen and Stube: the runs `BORDUERE` (axis, wall face, from, to, side), from `BORDUERE_Z` 2.262 up, pitch `BORDUERE_P` 7.5 cm stretched to
  fit each run; `Laden` and `Ochsenblut`, flat open faces 2 mm off the plaster wound towards the room, one Part per run and colour, in
  `SMOOTH` (no ink lines), layer haus, not on the plan sheets. House only.
- **Wandlampen.** `wandlampe(coll, wx, wy, fx, fy, z, obj=None)` builds one lamp into
  `obj` (default `<coll>_Wandlampen`; one fixed `rnd`, no draws, in `SMOOTH`) and appends its light
  to `WALL_LIGHTS` (50 cm out from the wall, 5 cm under the rosette; cleared in every `build*()`).
  `build_wandlampen()` (from `build_sanitary()`) builds `WANDLAMPEN_OG` and `WANDLAMPEN_EG` (wall
  point, facing, height; the EG list after `input/2026-11-14 input/lampen_eg_v1.svg`, drawn from
  it by `lampen_eg_svg.py`, without its lamps 8, 11, 12, 13 and 14, whose places the Küche U's 13 lamps take: 4 on the drywall `TROCKENWAND`
  and 2 on the Heizraum wall (one each side of the hood, in the middle of the free wall), 2 beside the south window, 1 on the
  Stube wall in the middle between the Stube passage and the Hochschränke; 7 on the Flur wall of the old Küche stays; 4 over the Tafel (`TAFEL_LAMPEN`, #156, 2026-12-03; 21, 22 gone); 18, 19 over the Garderobe's hat shelf; the Duschbad's 32, 35) into `OG_Wandlampen` and `EG_Wandlampen`. Over mirrors: `bad.py` (its own two; 29 is gone), `gaestebad.py`, `elternbad.py`, the Waschküche's in `WANDLAMPEN_OG`;
  over the Ofen bed: `ofen.py` (its light moved with the Ofen by `ofen_im_haus()`). The sub-model pages show the lamps of
  their room from the same lists (#99): `wandlampen_der(list, coll, origin, rect)` builds those whose spot lies in `rect`,
  shifted by the page's origin (Küche: the 6 of the U on its walls, without the one on the Stube wall; Bad: the cistern's;
  Gäste-WC: 32, 35 and the back hall's (#147); Schrankbett: the Yoga room's north wall lamp; the page's `wall_lights` carry their lights). "Wandlampen" in `PLAN["skip_words"]`
  keeps them off the Grundriss (the Ansichten show them through openings).
- **Randomness.** `build()` clears every registry and seeds `random` with 22, so builds are
  repeatable and both backends get the same `rnd` values. The clump uses
  `random.Random(5)` and the shrubs `random.Random(6)`. A rebuilt or removed builder that drew from the global stream keeps its
  count: it saves `random.getstate()` and `restream(state, n)` sets the stream back and draws `n` (`OLD_DRAWS` of the
  stove and the Duschbad, `EG_FLOOR_DRAWS`, `OLD_WARDROBE_DRAWS`, `SHOWER_DRAWS`), so every later part keeps its `rnd`.

`build()` returns the **Blueprint**: `geo`, `parts`, `smooth`, `pivot`, `mat_def`, `paint`,
`room_lights`, `wall_lights`, `garden`, `furniture` (the objects of the viewer layer Möbel),
`dims` (sub-models only), `turn` (`TURN`: object → yaw in degrees about its pivot), `slide`
(`SLIDE`: object → (dx, dy, dz) to its other end of travel; the house's one sliding leaf since #134 is the Bad Nadine & Till's `_Schiebetuer`, and older plan versions carry others; glTF node `extras.slide`), `sliding` (`SLIDING`: the plan symbol of each sliding leaf, storey, parked leaf rectangle and closing travel `by`, #143) and `french` (`FRENCH`: every french door leaf of `wall()` kind `FD`, storey, hinge, width, closed / open direction, #142; both for `export_plans.py`), `swing` (`SWING`: object → degrees about its pivot from
as built to its other state; the back hall's three door leaves; glTF node `extras.swing` in
radians about y), `lift` (`LIFT`: object → metres straight up to its other state; glTF
`extras.lift`) and `crank` (`CRANK`: object → (axis, degrees) turned about its pivot while the
lift moves; glTF `extras.crank` = [glTF axis, radians]), `fold` (`FOLD`: object → (hinge, axis,
degrees) about its own hinge in its turning frame meanwhile; glTF `extras.fold` = [hinge relative to
the pivot, glTF axis, radians]). `panel_door(…, leaf=)` puts a single leaf opened at 90° (or, #190, lying flat: the Gästebad's `_Gaestebadtuer`, `SWING` ±180° through the room, `PIVOT` midway between its open and closed hinge) into its own object,
hinged at the lining's corner, with the `SWING` that closes it; `gap=` (#153: the Windfang leaf 3 cm) stands the open leaf that far off the wall,
so its levers clear it, and moves the `PIVOT` to the point the `SWING` turn maps the open hinge onto the lining's corner (the closed leaf is unchanged). `swap` (`SWAP`, house only: object → (group,
alternative?); glTF node `extras.swap`, `extras.swap_alt`) names objects of which the viewer shows one side; the plan sheets skip the alternatives (`export_plans.not_drawn()`).
`variants` (`VARIANTS`, house only: `[{group, title, sides}]`; `scene.extras.variants`) lists the swap groups chosen in a menu, not by a click.
`openable` (`OPENABLE`, house only: the leaves a click opens, recorded by `wall()`, `glazed_door()`, `panel_door()`, `entrance_door()` and `build_annex()`).
`layers` (#148: `{name: layer_of(name, collection)}`, `"haus"` | `"einbauten"` | `"moebel"`, `None` = outside the layers; glTF node
`extras.layer`), `layer_list` (the layer list: `LAYERS` = `[{key, title, default, looks}]` in order, haus / einbauten / moebel with looks
`skizze`, `massen`, `detail` and defaults `skizze`, `skizze`, `aus`; wasser with looks `["ein"]`, default `aus`; glTF `scene.extras.layers`;
adding a layer = one `LAYERS` entry plus a `layer_of` rule, the viewer needs no change) and `drains` (`DRAINS`: dict(kind, at = (x, y, z), level = `"EG"` | `"OG"`); glTF `scene.extras.drains`).
The sub-model builds (`build_ofen()` … `build_elternbad()`) spread `sub_layers()` into their Blueprint: `layers` for every object (a sub-model
object `<Page>_<rest>` is `moebel` when `EG_<rest>` or `OG_<rest>` is in `FURNITURE`, wider than the page's own furniture set, else `layer_of`),
`drains` and `layer_list` = the `LAYERS` entries present among its objects, in `LAYERS` order (`wasser` only when `DRAINS` is not empty), every
`default` `skizze` (the pages' former wire look; `wasser` `aus`).
`layer_of(name, collection)`: `moebel` = exactly `FURNITURE`; the collection `Umgebung` none; `einbauten` by name suffix
(`_Sanitaer`, `_Kueche`, `_Herd`, `_Speis`, `_Wandlampen`), `Ofen` / `Werkstattofen` in the name, `EG_Garderobe` and `EG_Tafel*`;
`haus` the rest. `DRAINS` is a registry like `FIRES`, filled by `drain(kind, x, y, z)` (level `OG` when z > `Z_OG` − 0.3) from
the fixture builders (toilet, bidet, basin (one per bowl, `taps=2` is one bowl), walk-in shower, tub, Briol sink, kitchen sink, the washer
`waschmaschine` low on its back; the dishwasher has none; 20 in the house) and cleared in every `build*()`: points, not Parts, so they
draw no `rnd`, add nothing to `GEO` and never reach the plan sheets or the tour's clearance.
`room_dims` (house only) is `room_dims(GEO, PARTS, FURNITURE)`: per `PLAN_ROOMS` room an E-W and an N-S line
(storey, p0, p1, cm text), wall face to wall face through its label point, measured with rays on the section of
`room_parts()` (the plan sheets' walls and ceiling-high parts) at `ROOM_CUT`, openings closed as the plan's room
regions close them; then one line along x per `ROOM_DIMS_EXTRA` entry (room, storey, x, y); `room_dims_rooms()`
gives each line's room (glTF `extras.room_dims_room`). A room whose anchor sees no wall raises `ValueError`.

### `build_house.py` — Blender backend (dormant)

It keeps only what needs Blender: `make_materials` (MAT_DEF → Principled BSDF node trees;
wood is noise stretched along the grain → ramp → hue/value by `rnd` → bump; all texture
coordinates in object space), `reset_collections`, `flush_geometry` (one mesh per GEO entry,
`rnd` face attribute, normals recalculated with bmesh, `SMOOTH`, origins at `PIVOT`, z rotation
from `TURN`; image materials map the picture through Texture Coordinate › Object),
`build_room_names` (font curves), `build_references` and `setup_scene` (sun, world, camera).

### `mesh_ops.py` and `export_gltf.py` — glTF backend

Standard library only ([ADR-002-MLQS](../architecture/adr-002-mlqs-gltf-own-writer.md)):
`python3 code/export_gltf.py web/public/frechenlehen.glb` (`--ofen` / `--desk` / `--bad` / `--kueche` / `--gaeste-wc` / `--regal` / `--schrankbett` / `--gaestebad` / `--elternbad`: the sub-model's
`.glb` instead).

- `mesh_ops` does what bmesh does in Blender:
  - **triangulates** n-gons by ear clipping on the dominant plane of the Newell normal;
  - **orients** each Part outward: flood-filled consistent winding, flipped if the signed
    volume is negative. Open Parts keep their winding and are marked open.
- **One node per GEO object.** The name is the object name, `translation` is the pivot,
  `rotation` the `TURN` yaw.
  `extras.collection` holds the collection; `extras.smooth` marks `SMOOTH` objects,
  `extras.furniture` the `FURNITURE` objects, `extras.layer` the viewer layer (house and sub-models; omitted for `None`, the
  surroundings).
- **One primitive per material**, with `POSITION`, `NORMAL` (flat, or averaged within a
  Part for smooth objects), `_RND` and uint32 indices. Accessor `min`/`max` are the stored
  float32 values.
- **Materials** `FL_<name>`: a `pbrMetallicRoughness` approximation. The full `MAT_DEF` entry,
  `kind` and paint go in `extras`. Materials of open Parts are `doubleSided`.
- **`scene.extras`:** `room_lights`, `ROOM_LIGHT_H`, `wall_lights`, `outside_lights`, `Z_OG`, `W_OUT`, `D_OUT`, `RIDGE_Z`,
  the garden layout, `layers` (the layer list, house and sub-models; a version without it falls back in the viewer), `drains` (the `DRAINS` points, omitted when empty; sub-models too) and (house only, not the Ofen) `tour = {fps, frames}`, the camera keys of
  `tour.build_tour()` as JSON, `routes = [{name, frames}]` (the viewer's shorter routes, i.e.
  `ROUTES[1:]`) and `spots = [{name, group, entries, cam, at, fov}]` (`SPOTS`).
- **Hidden node `GA_Grasbuschel`:** the grass clump, with `_H` (0 at the root … 1 at the tip).
- **Axes:** z-up model → y-up glTF as `(x, z, -y)`, so north is −Z in three.js.

### `export_plans.py` — plan-sheet backend

Standard library only, no Blender: `python3 code/export_plans.py plans/` calls
`house_core.build()`
and writes `eg.svg`, `og.svg` (Grundrisse) and `nord.svg`, `ost.svg`, `sued.svg`, `west.svg`
(Ansichten). It knows only how to draw; what an object is comes from the core:

- **Core records** (no geometry, no `random` draws): `DOORS` (every hinged leaf: storey, hinge,
  width, closed / open direction, the leaf's plan box as built incl. levers; recorded by
  `panel_door`, `entrance_door`, `back_door`), `PLAN_ROOMS` (the architect's room names with
  storey and anchor), `PLAN` (object classes: wall suffix and material, frames, skip words for
  floors and ceilings, ground, extra collections and objects such as the balconies and the west
  cladding, `stair_objects`) and `STAIRS` (each stair: storeys, plan box, risers, walking line,
  rise, run). The Blueprint carries them as `doors`, `plan_rooms`, `plan`, `stairs`.
- **Section (Grundriss).** Every closed Part of the storey is sliced at its cut height (`CUT`: EG
  1.80, OG 1.55 above `Z_OG`; a test asserts every opening spans it). Wall loops are hatched and
  get one heavy outline, the union boundary (no seams between abutting boxes); other cut Parts a
  thin outline. Loose furniture (`FURNITURE`), door leaves as built (their `DOORS` and `SLIDING` box; a sliding leaf is
  no wall cut) and the `PLAN` stair objects are neither cut nor projected.
- **Projection.** One hidden-line routine for plans (from the cut height down) and elevations (one
  facade, all non-furniture house geometry, no ground): faces oriented outward per Part
  (`mesh_ops`), back faces culled, painted far to near as white-filled polygons with a thin
  stroke (glass opaque), a 2 cm occupancy raster drops covered faces, coplanar same-material edges
  are not stroked.
- **Annotation.** Door swings: the conventional 90° leaf and quarter arc from `DOORS` (`<g id="doors">`, stroke 0.18);
  the french doors' leaves from `FRENCH` the same way, thinner (`<g id="french">`, 0.13, #142; their sectors also
  count for the dimension scan's door arcs); the sliding door as `<g id="sliding">` (`sliding_symbols()`, #143): from `SLIDING` the leaf as parked,
  a thin white-filled rectangle, and an arrow in its plane from its near end by the closing travel `by`. `DOORS`, `FRENCH` and
  `SLIDING` are part of the sheet's model-state hash. The stair
  as in the architect's plan, in every storey it serves (`STAIRS`): outline, a line at each riser,
  the walking line from a circle at the bottom step to an arrow at the top, in its bottom storey
  "15 STG 18.0/25.5". Room labels from `PLAN_ROOMS` with the net area of the region round the
  anchor in a section just below the ceiling (`ROOM_CUT`, openings closed by their lintels).
  Dimension chains on all four sides scanned from the section (openings, walls and rooms,
  overall; rounded cumulatively so they sum up; the EG's south side has one more, `annex_chains()`: the annex's width and the rest of the house, #78). Elevations: level marks (±0,00, OK FFB OG,
  eaves, ridge) and the overall width.
- **Sheet.** A3 landscape, `viewBox="0 0 420 297"` in mm (1 m = 10 mm), frame, the heading
  "Frechenlehen" top left (Georgia, set like the viewer's title), title block with
  the model state (a hash of every plan input, no date; `--generated`, passed only by the Pages
  workflow, adds "generiert: <day>. <Monat> <year> <HH:MM> Uhr" in Berlin time in its top row), scale bar, north arrow on the floor
  plans; fixed decimals and a stable element order, so the output is byte-identical across runs.
  `tests/test_plans.py` (its currency test `slow`) fails when `plans/` is older than the model.

### `tour.py` — routes and Standpunkte

A second pure-Python module beside the core (ADR-001-XEWL): it imports `HOUSE_C`, `Z_OG` from
`house_core`; the core never imports it. It holds `ROUTE` (orbit / path / turn / stair / hold
segments, the helpers `turn()` and `peek()`, the variables `EYE`, `TURN`, `PAUSE`), `ROUTES`
(ordered `(name, segments)`; the first is `("Um und durch das Haus", ROUTE)`, the film's, the rest
are viewer-only closed walks), `SPOTS` (the house Standpunkte: `(name, group, entries, cam, at,
fov)`, the first of an entry is its standard; inside spots sit at `EYE` above their floor) and
`build_tour(route=ROUTE)`, which bakes a route into one smoothed camera key per frame at 25 fps
`(x, y, z, yaw, pitch, lens)`. When the last raw frame equals the first, it smooths cyclically
(the window wraps, yaw offset by the full turn), so the last key equals the first and the route
loops without a seam. `tests/golden/tour.json` pins the keys (`UPDATE_TOUR_GOLDEN=1` after a
deliberate route change). The film bakes only `ROUTE`.

### `vorlagen.py` — the reference pictures by Bereich

A third pure-Python module beside the core (ADR-001-XEWL): it imports `house_core` (for `Z_OG`);
the core never imports it. `BEREICHE` lists per Bereich its `key`, `title`, the `PLAN_ROOMS` room
it lies in, the marker `at` (house coordinates, `None` for Pläne) and its `fotos` (`src` under
`input/`, copy `file`, `caption`). `--copy` writes the downsized copies with macOS `sips` (longest
side ≤ `MAX_PX` 1600, JPEG 80) to `web/public/vorlagen/<key>/` (committed: CI has no `sips`);
`vorlagen.py <out.json>` writes the manifest for the pages (`npm run blueprint` →
`web/public/vorlagen.json`, git-ignored). `export_gltf.py` writes the anchored Bereiche to
`scene.extras.vorlagen` and the wall objects (`PLAN` wall suffix and `wall_objects`) to
`vorlagen_walls`. `tests/test_vorlagen.py` checks that every raster image of `input/` is assigned
exactly once and copied, and that every anchor stands in free air in its room (no wall Part between
it and the room's `PLAN_ROOMS` anchor). No geometry: plan sheets, goldens and route are untouched.

### `versionen.py` — plan versions

Pure Python + git, stdlib only ([ADR-005-JXWL](../architecture/adr-005-jxwl-plan-versions-source-snapshots.md)).
A version is a frozen plan state: id = date `YYYY-MM-DD` (unique), a name, and the snapshot
`versionen/<id>.tar.gz` = `git archive HEAD code plans`, listed in `versionen/versionen.json` (sorted
by id). `freeze(repo, name, id)` (`just version "<name>"`, id = today) refuses uncommitted
`code/`/`plans/`, a used id and a non-date id. `build(repo, public, cache)` (the last command of
`npm run blueprint`, so also CI) refuses a non-date id in the list, unpacks each snapshot (tar
filter `data`, Python ≥ 3.11.4) and runs **its own** `code/export_gltf.py`; the result
(`frechenlehen.glb` + the snapshot's `plans/*.svg`) is cached in `tmp/versionen/<id>-<sha12 of the
tar.gz>/` and copied to `web/public/v/<id>/` only when it differs; unlisted version directories are
removed. It writes `web/public/versionen.json` (`[{id, name}]`, newest first). The export is
byte-identical across runs and Python versions, so a version's offline cache keeps its name across
deploys. `tests/test_versionen.py` (the build test is `slow`). A committed snapshot never changes;
the viewer must load every listed version (`web/e2e/versions.spec.js`).

### Other Blender scripts (dormant)

Each one imports the core with `sys.path` + `importlib.reload(house_core)`, so a
long-running Blender session picks up core edits. The path is `code/` next to the open `.blend`
(`bpy.data.filepath`), so each clone's Blender builds its own core; with no `.blend` open (a
headless build; the removed parity driver `tests/blender/snapshot.py`, at `7805879`, did this) the
caller's `PROJECT` gives it.

| Script | Responsibility | Depends on |
|---|---|---|
| `paint.py` | Overwrites the base colour of plain materials with `PAINT`. | `FL_*` materials from `build_house` |
| `windrose.py` | Compass rose at `WINDROSE_CENTER`/`WINDROSE_R`, in its own collection. | core |
| `garden.py` | Meadow: a Geometry Nodes scatter of grass clumps over an emitter grid built from the garden layout (no grass on `no_grass` or `windrose`). Leafy shrubs at the layout's shrub placements. | core, `Beet_*` objects |
| `film.py` | Keys `FL_Kamera_Rundgang` with `tour.build_tour()` (frame range = key count), fill lights (`Innenlicht`) at `ROOM_LIGHTS` + `ROOM_LIGHT_H` and a small one at each wall light, opens `EG_Haustuer`. | core, `tour.py`, `EG_Haustuer` pivot |

### `web/` — the viewer

```mermaid
sequenceDiagram
    participant M as main.js
    participant L as blueprint.js
    participant Ma as materials.js
    participant Li as lighting.js
    participant U as toolbar.js
    participant Ly as layers.js
    participant V as viewstate.js
    M->>M: versionen.json, ?v= (versions.js)
    M->>L: load BASE_URL [+ v/<id>/] + frechenlehen.glb
    L-->>M: {root, objects, byName, extras}
    M->>Ly: layerList(extras.layers, nodes) (fallback for an old version)
    M->>V: readEbenen(URL ebenen=, sun=) -> looks {layer: look}
    M->>Ma: lookSets(material extras): a TSL material set per look, built on first use
    M->>M: ink.js lines, garden.js grass and shrubs
    M->>Li: sun, hemisphere, sky, light pool (or per-site lights with hires)
    M->>Li: prewarm(compileAsync), before the first frame
    U->>M: Ebenen menu: setLook(layer, look)
    M->>Ly: layerOf(node), shown(look), inkShown(look), environment(looks, sun) per node and ink group
    Ly-->>M: per node: its look's material set or hidden; ink groups; garden, fire, dusk, Licht enabled
    M->>Ly: createDrains(extras.drains)
    Ly-->>M: Wasser dots (blue, over everything), shown iff Wasser is Ein
    M->>V: ebenenQuery(looks, list) -> URL and saved view
    M->>Li: before each draw: update(camera, indoors)
```

- **`layers.js`** (#148, [ADR-006-QVMH](../architecture/adr-006-qvmh-layers-beside-stages.md); `stages.js` and the stage blend are gone). No three.js
  except `createDrains`. `layerOf(userData)` = `extras.layer`, else (a
  plan version without it) `Umgebung` → `null`, furniture → `moebel`, the rest → `haus`; `layerList(extras, nodes)` = `extras.layers`, else the
  fallback (Haus, plus Möbel when nodes carry `furniture`); `lookOf(layer, looks)`; `shown(look)` = not Aus; `inkShown(look)` = Skizze or Massenmodell;
  `envLook(looks)` = the Haus look; `furnished(looks)` = Möbel not Aus; `environment(looks, sun)` = `{garden` (one-hot weight of the Haus look,
  `null` when Haus is Aus), `fire` (Einbauten Detail), `dusk` (Abend and Haus Detail), `light` (Licht enabled iff Haus Detail)`}`;
  `tourLooks(list, looks)` = every layer with a Detail look at Detail. `drainDots(drains)` maps the
  `scene.extras.drains` points to y-up dots with their cutaway level; `createDrains(drains)` builds one `THREE.Group` `Wasser` of
  `MeshBasicMaterial` spheres (r 7 cm, `0x1e88e5`, `depthTest` off, `renderOrder` 10, no shadow, no clicks), hidden by default;
  `available` is false for a version without drains. Pure parts are Vitest-tested.
- **`materials.js`.** One `MeshStandardNodeMaterial` per `FL_*` material, built from the
  extras: plain, wood (noise along the grain, ramp, `_rnd` variation), speck, bump, alpha,
  emit, image (`texture()` over `positionLocal` / `size`, loaded in the background; a missing
  file is logged). The colour is `mix(paper, clay, …)` → `mix(clay, detail, uDetail)`. **A material set per look**
  (`LOOK_UNIFORMS`: Skizze `uPaper` 1 / `uDetail` 0, Massenmodell 0 / 0, Detail 0 / 1; `makeLookSet(defs, look, opts)`;
  `lookSets(defs, opts)` builds a set on first use and caches it): the uniforms are fixed per set, so layers can
  differ in one frame and a look switches at once (no blend). A texture is loaded once per image and shared by every set (one
  `textures` map per `lookSets`). Glass writes depth except in Detail's set. `uDusk` is one uniform shared by every set. In Skizze the
  surfaces are paper and write depth, so the ink lines are hidden-line.
- **`roomdims.js`** + **`dimlines.js`** + **`occlusion.js`** (Maße). The `dim` entry of `main.js`' `features`
  table (`viewstate.js` `FLAGS`, default off on the house; a sub-model page has its own `dim` switch for its `dims`, default An): per `scene.extras.room_dims` line a line group drawn twice (solid,
  depth-tested; faint, without depth test) and a label (`data-room` from `room_dims_room`, else `i >> 1`); a label
  takes the first visible point of 10 … 90 % along its line (preferred 30 % E-W / 70 % N-S, raised by `RAISED_BY`
  2.2 m when none on the floor), tested against triangles baked from the core's `room_dims_occluders`
  (`occlusion.js`, without the leaves that a click has opened; a swinging door by the Raycaster); placed only when camera, layer look, cutaway, switch, window or a
  door changed. Labels yield to the Vorlagen links, the toolbar, the title box and the Rundgang bar.
- **`swap.js`** (#131). `swapGroups(objects)`: per `extras.swap` group which side shows (`shown(o)` feeds
  `applyVisibility`); `main.js` swaps a group on a click (press and release within 6 px and 500 ms) whose first
  visible ray hit belongs to it. The groups of `scene.extras.variants` do not answer to a click: `ui.js` gives each a
  drop-down in the title box (disabled on a plan sheet, absent where the file has no variants), `viewstate.js` the URL key
  `variante=<group>,…` (the groups on their second side; global like the switches: read at the start, kept by Reset).
- **`openable.js`** (windows and doors on a click). `scene.extras.openable` lists the leaves (node, opening, hinge in the node's
  frame, `turn` in radians, `shut`), a primitive's `extras.leaves` their index ranges `[leaf, first, count]`. At its first click a
  leaf is cut out of its merged mesh (own index over the shared attributes; the range in the merged index becomes
  degenerate) and out of the baked ink lines (`ink.cutLeaf`), then turns about its hinge. `pick()` also takes an open
  leaf's closed place, so a click through an open window shuts it. `slides.js` `createClicks()` holds the clicked state, also of the doors with a clock
  (`toggle()`, `release()`), whose ink lines follow them (`ink.follow()`). A version without `openable` has only those doors.
- **`markers.js`** (Vorlagen). One `<a target="_blank">` per anchored Bereich of
  `scene.extras.vorlagen`, placed by a CSS transform at its projected anchor; `update(camera, state)`
  runs right before each `renderer.render` (so after every view change, resize, cutaway or layer look
  switch), `hide()` when a plan sheet opens. It is the `fotos` entry of `main.js`' `features` table (switch via `viewstate.js` `FLAGS`, default on;
  `flagQuery` writes only values that differ from the default; `update` gets `on`). `markerVisible()` (pure, Vitest) decides by storey,
  distance, cutaway, route, `hires` and plan; then one `Raycaster` ray from the camera to the anchor
  against the visible `vorlagen_walls` objects hides it behind a wall. `vorlagen.js` +
  `vorlagen-data.js` render `vorlagen.html` from `public/vorlagen.json` (index or `?b=<key>`).
- **`ink.js`.** `EdgesGeometry` (30°) per mesh except `SMOOTH` and furniture objects, merged into one
  `LineSegments` per collection; a swinging or sliding door has its own (`Ink_<object>`), so has a leaf once clicked (`Ink_leaf_<n>`).
- **`lighting.js`.** Day: sun from Blender's angle, hemisphere, sky. Dusk: low warm sun,
  deep-blue sky, warm room and outside-lamp lights. `createLighting(…, { hires })`:
  - **Fast mode** (default): a **light pool** of `ROOM_N` = 6 `PointLight`s and `OUTSIDE_N` = 2
    `SpotLight`s (targets 1 m below), created once. `setDusk(v)` sets `visible = v > 0` on the
    pool. `update(cameraPos, inside)` (called by `main.js` right before each `renderer.render`;
    a no-op by day) ranks each kind's sites by site distance (`hypot(dx, dy, 3·dz)` while
    `indoors()`), moves pooled light *k* to the *k*-th nearest site and sets
    `intensity = base · v · clamp((d_cut − d) / FADE, 0, 1)` (`base` 9 fill / 2 wall light / 14 outside,
    `FADE` 1.0 m). `prewarm(compile)` makes the pool visible, awaits
    `renderer.compileAsync`, catches a failure, and restores the day/dusk visibility; `main.js`
    awaits it after `renderer.init()`.
  - **`hires`**: one light per site (1 fill + 59 wall + 8 outside), always in the render list, intensity
    `base · v`.
- **`hires`.** `main.js` reads `?hires=on` once; it also sets the pixel ratio (full vs. ≤ 1.5)
  and whether the grass is hidden while `indoors()` (fast mode only, Rundgang included), and
  `saveView()` keeps it in the URL.
- **`garden.js`.**
  - **Grass:** an `InstancedMesh` of the clump, scattered per 25 cm cell, outside
    `no_grass`, within 30 m of the house, at 25 % of Blender's density.
  - **Shrubs:** an ink circle in Skizze, a clay blob in Massenmodell, a leaf cloud in
    Detail. The leaves grow about a per-instance centre, an
    `InstancedBufferAttribute`.
- **Visibility and looks** (house, `main.js`). The state is `looks` (`{layer: look}`) and `sun`; one `setLook(layer, look)` and
  `applyState()` do materials, visibility, ink, environment and `saveView()` (no `setProgress`, no weights). `applyVisibility()` (on
  look and cutaway changes) shows an object iff the cutaway does not hide it and its layer's look is not Aus, and assigns
  `o.material` from the set of that look (`lookSets`), so Haus Skizze and Möbel Detail share a frame. The garden, sky, paper and
  shadows follow the Haus look (`environment()`); the fire follows Einbauten Detail; dusk and the Licht switch need Haus Detail; the
  Wasser dots show iff Wasser is Ein and the version has drains, only those of the topmost shown storey (`cut=eg`: `base`, else
  `og`). The ink lines (`ink.js`) are grouped by collection, level and layer (`Ink_EG_base`; a swap alternative's lines a group of
  its own, filtered by `swaps.shown`), one fixed-opacity material, a group shows iff its layer's `inkShown` (no ink fade); the
  furniture's lines are built when Möbel is Skizze or Massenmodell (`ink.addFurniture()`). Behaviours that were "Eingerichtet"
  (`moving`: slides, swings, lifts; table swap; `roomdims.js` placement) act on `furnished(looks)` and not while touring. The
  Rundgang sets `tourLooks` and Abend at its start and restores the looks the user did not change at Beenden. Looks and Licht are read once
  from the URL at start; switching between house entries keeps them.
- **`toolbar.js`.** The one navigation panel of every page (house and sub-models): custom
  drop-downs (button + `role="listbox"`, always open below; keys ↑ ↓ Enter Esc), Reset and, on
  the house, the light switch (Tag | Abend, `aria-pressed` on the current half, enabled while Haus is Detail). The **Ebenen** menu
  (every page, `ebenenMenu(api)`; replaces Darstellung) is a drop-down captioned "Ansicht" whose layer rows (title and current look) open
  their looks inline (an accordion, so it works on a phone), `data-layer` / `data-look`, only the layer's looks plus Aus; it stays open after
  a choice, Escape or an outside click closes it; the list is `layerList()` (house) or the page's `scene.extras.layers` (sub-model). Modell
  (house entries Ganzes Haus / Erdgeschoss / 1. Stock, a separator, the sub-model pages grouped by storey under the headings Erdgeschoss and
  1. Stock: `PAGES` entries carry `eg` / `og`; then the group **Pläne**, the six plan sheets: on the house page `plan`, elsewhere it opens
  `./?plan=<key>`) and Standpunkt (group headings; "Eigene Ansicht" appears after a camera move). A page passes its entries, `ebenen` api, spots,
  routes and callbacks. The house entries switch the cutaway in place (`all` / `eg` / `noroof`, URL `cut=` kept); a sub-model entry navigates
  to its page (relative URLs). Beside it the on/off switches of `FLAGS`: Maße and Fotos on the house, Maße (`dim`, default An) on a sub-model page.
- **`ui.js`.** The house page's title and its toolbar wiring (the Ebenen menu, light switch
  enabled while Haus is Detail). `body.dataset.ebenen` (the written `ebenen=` value) and `cutaway` mirror the state. With a non-empty version
  list the title box holds the drop-down **Version** (`toolbar.js` `dropdown()`: Aktuell, then the
  versions as "<id> <name>"; the button stays inside the box: a long name is cut with an ellipsis and carries a `title` tooltip, #158); a frozen version adds `fl-frozen` (tinted box). Choosing navigates
  (`main.js` flushes the view, then `versionHref`).
- **`versions.js`.** Pure, no three.js: `loadVersions(base)` (`versionen.json`, `[]` when missing),
  `pick(list, search)` (the `?v=` entry, else `null` = Aktuell, also for an unknown id),
  `dataBase(base, v)` (`base` or `base + 'v/<id>/'`: the house `.glb` and `createPlanView` read from
  it; textures stay at `base`), `versionHref(search, id)` (sets or drops `v`, keeps the other pairs
  raw), `versionLabel(v)`.
- **`viewstate.js`.** Pure, no three.js. Saved views in `localStorage` under
  `frechenlehen:<page>:<entry>` (prefix: GitHub Pages shares its origin with other repos), value =
  the query string the URL carries; `initialQuery(search, storage, key)`: the URL's view wins, else
  the stored one, else the default; reads and writes tolerate a missing or throwing storage.
  `cleanView(search)` drops malformed view keys (cam/at not three finite numbers, fov
  outside 10…90, a broken %-escape) before use and before saving. An entry's default view is
  never stored; Reset removes the entry's key. `VIEW_KEYS` = `cam`, `at`, `cut`, `fov`, `sun`, `ebenen` and the `FLAGS` keys; the old keys
  (`p`, `haus`, `einbauten`, `moebel`, `wasser`, `look`) are no view keys: **no old links** (owner's review 2026-12-04), a stored or shared view
  with them opens the defaults. `ebenenQuery(looks, list)` writes `&ebenen=haus.detail,moebel.aus` (only layers that differ from their
  default; token `aus`) and `readEbenen(q, list, base)` reads it on top of `base` (default: every layer's default), ignoring unknown layers
  and looks; `sun=1` is read directly. `FLAGS` = `[key, caption, default]` (`dim` Maße, `fotos` Fotos on), `flagQuery` writes only differing
  values. The house also stores the last-used entry (`frechenlehen:index:last`), which a bare URL opens.
- **Standpunkte.** On the house, `main.js` lists `extras.spots` (filtered by entry) as the
  Standpunkte and `extras.tour` (first, labelled "Um und durch das Haus" in `main.js`) plus `extras.routes`
  as the Routen group. An outside spot restores orbiting; an inside spot (eye level inside the house footprint
  and below a storey's ceiling) uses the paused-route look-around: orbit target `LOOK` (5 cm)
  ahead, `maxPolarAngle` π, zoom and pan off; an inside spot's look-at target is a point in its room, not inside a
  wall Part (`test_interior_spots_look_at_a_point_in_the_room`, #151). A house entry with nothing saved opens at its
  standard Standpunkt and keeps the current layer looks.
- **`tour.js`.** The Rundgang: `createTour` takes the list of routes and plays the chosen one (it
  has no start button; the toolbar's Routen group calls `enter(i)`); it builds its own tour bar
  (play/pause, scrubber, "Endlos", "Beenden"), the only bar of the page. A playing route is not
  saved and not written to the URL; `main.js` stores the looks and Licht at its start and puts back at
  its end each one the user did not change during the route. Playback is time-based at `SPEED = 0.75`: `step(t, dt, T, loop)` advances
  (dt clamped) and wraps or clamps, `poseAt(frames, fps, t)` lerps between keys (yaw unwrapped),
  `fovFor(lens, aspect)` turns the lens into a vertical fov (`2·atan(18/lens/aspect)` landscape,
  `2·atan(18/lens)` portrait, as Blender's sensor fit AUTO), re-applied on resize. Orientation:
  direction `(cos p·cos y, cos p·sin y, sin p)` through `yup` and `camera.lookAt`. While playing,
  OrbitControls are off; on pause their target sits 5 cm ahead of the camera. Start: every
  layer with a Detail look at Detail, Möbel on, Abend, cutaway Ganzes Haus, `EG_Haustuer` rotated 90°. Beenden: door closed, previous
  camera, target and fov restored. `drawDue` caps drawing at 30 fps while the tour is on; the
  sun stays anchored to a fixed copy of the start target.
- **Sub-model pages.** `submodel.js` draws a sub-model page (views, layers with looks, walls, grid, sun, dimension lines from `dims`); `ofen.js`, `desk.js`, `bad.js`,
  `kueche.js`, `gaeste_wc.js`, `regal.js`, `schrankbett.js`, `gaestebad.js` and `elternbad.js` only configure it. Nodes with `extras.slide` roll there and back,
  edge lines included (`slides.js`: every 4 s one, picked at random, in 2 s, eased); nodes with
  `extras.swing` turn about their origin (the hinge) to their other state and back, their edge
  lines in a group turned about the hinge (`swingingNodes()`: every 3 s one, in 3 s; the Büro door
  `*_Buerotuer` on a clock of its own: 2 s swing, 4 s rest; the Gästebad door `*_Gaestebadtuer` (#190) one random clock of its own like the sliding doors: waits 4–6 s, swings in 3 s; `*_Pendeltuer_*` nodes, as only a frozen version has,
  on one of their own, so they take no slot of the back hall's doors); nodes with `extras.lift` rise and
  sink together on one clock (`liftingNodes()`: 3 s up, 4 s rest, 3 s down, 4 s rest), nodes with
  `extras.crank` turning with them (also without a lift: the Schrankbett), nodes with `extras.fold`
  folding about their own hinge in that turning frame (its feet). `main.js`
  moves them too, while Möbel is on and outside the Rundgang (else as built), and draws while
  they move and their travel is in view, throttled like a fire. `submodel.js` builds the same
  `toolbar.js` panel on every sub-model page: the page config `views` (`{key: [label, cam, at]}`)
  are its Standpunkte. A lamp piece
  cut down to no triangle is set invisible, not drawn with 0 indices (#159; the hook's `empty()` lists meshes drawn with nothing in them).
- **Layers on the sub-model pages** (#148, owner's review 2026-12-04; `submodel-looks.js`, pure, Vitest-tested). The page's layers are
  its `scene.extras.layers` (from `sub_layers()`), the state `looks = {layer: look}` as on the house (`layers.js` and `viewstate.js` are
  shared); the old global `setLook(name)` (Drahtmodell / Masse / Gerendert, `look=`) is gone. `objectDraw(look)` gives per object `{visible
  (not Aus), set ('surface' | 'massen' | 'detail'), lines (Skizze only), solid (Massenmodell, Detail)}`; this differs from the house on purpose:
  **Massenmodell has no ink here** (the old Masse had none; the house's `inkShown` has it).
  - *Surfaces.* Per mesh by its layer's look: Skizze → `surface` (translucent white, no depth write, no shadow, the old wire look), Massenmodell /
    Detail → the set of that look from `lookSets(defs, …)` (`materials.js`, lazy; the shared texture per image: `textures` counts the loads);
    Aus → `mesh.visible = false` with its lines; `castShadow` only for a non-transparent material.
  - *Lines.* One group per layer (`lineGroups[layer]`), every object's edge lines and the slide / swing / lift inner groups in their layer's
    group; a group shows iff its layer is Skizze.
  - *Page-wide things* (`pageDraw(looks, list)`, from `backdropLook`): the Haus look, a page without Haus (the Ofen) its first non-Wasser layer
    ([`run-2026-12-04-1224-2`](../../DECISIONS.md#run-2026-12-04-1224-2)). Grid `fine` / `coarse` iff Skizze; `floor` iff Massenmodell or
    Detail; the room's plane walls `line` in Skizze, `solid` otherwise, hidden when Aus; the fire iff Einbauten is Detail. Objects of the page
    (the Bad's and Gäste-WC's walls, layer Haus) take their look like any object.
  - *Cutaway* (#110, `applyCut`): the triangles of a room's walls are culled per object for those that draw solid; Skizze objects are not cut.
  - *Wasser:* the drain dots (`createDrains()` of `layers.js`, reused) iff Wasser is Ein, no depth test. *Maße:* the dimension lines have their own switch
    (`dim`, default An), independent of the layers. *Reset* = every layer at its default and Maße An.
  - Page hooks `window.__ofen`, … replaced `setLook(name)` / `look()` by `setLook(layer, look)`, `setLooks(map)` and `looks()`; `dims` counts the lines.
- **View in the URL.** `main.js` and `submodel.js` read `?cam=&at=` (model coordinates) plus
  `ebenen`, `sun`, `cut` (house; `plan`, `hires` and `v` kept beside the view) or `ebenen`, `dim` (sub-models) on load (`viewstate.initialQuery`) and write them back
  with `history.replaceState`, debounced to 300 ms, on every controls change, layer look or cutaway
  change, and into the saved view. Not while a route plays. `look=`, `p=` and the other old keys are not read.
- **`blueprint-watch.js`** (Vite plugin, dev server only, off under Vitest): watches `code/*.py`;
  a save runs `npm run blueprint` (debounced, one export at a time, again if saved meanwhile)
  and then sends a full reload; a failed export is logged and does not reload. `export_gltf.py`
  writes the `.glb` atomically (temp file + `os.replace`), so a page never reads a half-written
  file.
- **`serve-build.js`** (Vite plugin, dev server only): serves the production build `web/dist/`
  under `/frechen_blender/`, the GitHub Pages path, so the one dev server shows source and build.
- **Offline-App** ([ADR-004-CTPY](../architecture/adr-004-ctpy-offline-precache-service-worker.md)):
  `offline-build.js` (Vite plugin, build only, `closeBundle`) walks `web/dist` and writes
  `dist/sw.js` = `src/precache.js` `buildWorker()`: `CACHES` = `cacheGroups()`, `{cache name: [files]}`
  (URL-encoded as the browser requests them, `sw.js` left out): the live build in
  `frechenlehen-<hash of its files and the worker body>`, each plan version's `v/<id>/…` in
  `frechenlehen-v-<id>-<hash of its files>`, in front of the worker body `src/sw.js`. On install the
  worker fetches every file not yet in its cache (`cache: 'reload'`, four at a time; a version kept
  from an earlier deploy costs nothing), posting `offline-progress` / `offline-failed` to every
  window; on activate it drops the `frechenlehen-*` caches not in `CACHES` (shared origin), takes
  control and posts `offline-ready`; it answers GETs in its scope from the cache of the URL's group
  (`v/<id>/` → that version's, else the live one), query ignored, a directory URL as its
  `index.html`; the rest (the film, copied after the
  build; Range requests) goes to the network. `src/offline.js`, imported by `main.js`,
  `submodel.js` and `vorlagen.js`, registers it in production builds only, asks for persistent
  storage and draws the badge (`.fl-offline`) and the button "Update laden" (`.fl-update`, bottom
  right: `registration.update()`, a new worker installing → reload on its `offline-ready` /
  `controllerchange`; a `controllerchange` the page did not ask for while it was already controlled marks
  it stale, "Update bereit – neu laden"). `index.html` links `public/manifest.webmanifest`
  and `icon-180.png` (192 and 512 in the manifest). The Playwright project `preview` blocks
  service workers except in `e2e-preview/offline.spec.js`.
- **Test hook.** `window.__fl` (`setLook(layer, look)`, `setLooks(map)`, `setCutaway`, `setSurfaces`, `lookFrom`,
  `project`, state getters incl. `lights` (visible room / outside lights), `looks` (`{layer: look}`; `progress` / `setProgress` are gone), `drains()` (the visible dots), `hires`, `pixelRatio`,
  `tour`, `tourKey`, `slides`, `doors`), only outside production builds; `window.__ofen`
  / `window.__desk` / `window.__bad` / `window.__kueche` / `window.__gaeste_wc` / `window.__regal` / `window.__schrankbett` / `window.__gaestebad` / `window.__elternbad` on the sub-model pages.

### Checks and Show — `scripts/check.sh`, `code/show.py`, `web/shot.js`

```mermaid
flowchart LR
    S[change / plan step] --> T[its own test]
    T --> Q["check.sh quick<br/>pytest -m 'not slow' · vitest"]
    Q --> SH["show.py objects → view URL"]
    SH --> SHOT["shot.js URL → tmp/web/*.png<br/>(the agent reads it)"]
    SHOT -->|hidden| SH
    SHOT --> BR["show.py opens the URL in the browser"]
    BR -->|last step| F["check.sh full<br/>all pytest · npm test · playwright"]
```

- **`scripts/check.sh quick|full`** (bash): runs the tier's parts with `.venv/bin/python`, times
  each, prints a table, tees to `tmp/check-<ts>.log`, warns when quick exceeds 60 s, exits 1 when
  any part failed (2 on a wrong argument).
- **`code/show.py`** (pure Python, no bpy) reads the Blueprint (`build()`, or `build_ofen()` /
  `build_desk()` / `build_bad()` / `build_kueche()` / `build_gaeste_wc()` / `build_regal()` / `build_schrankbett()` / `build_gaestebad()` / `build_elternbad()` for `--page`), so the view comes from the geometry the viewer
  draws:
  - `bbox(bp, names)`: min/max over the GEO vertices of the objects whose name starts with a
    given prefix (all objects without names; `--at` frames a 1 m box around a point).
  - `view(bp, box, side)` → `(cam, at, p, cut)`: `at` = box centre; distance so the bounding
    sphere × 1.15 fits the vertical field of view (28° house, 35° sub-model). A box within
    `EDGE` = 0.2 m of the footprint `W_OUT × D_OUT` or beyond it is outside: nearest facade, 20° up,
    `cut=all`. Otherwise inside: SE diagonal, 55° up, `cut=eg` below `Z_EG_TOP`, `noroof` below
    `Z_OG_TOP`, else `all`, by the box centre. Sub-model (`bp.garden is None`): SE, 30° up (Küche: N, its open side; Gäste-WC: N, from the back hall; Schrank im Büro: W, from the room; Schrankbett: S, from the room; Gästebad and Bad Nadine & Till: `top`, since their four walls stand full height; `FACING`).
    `side` (`--from`) picks n/e/s/w (or `top`, 85° up from the south). `p = 4` unless `--p`
    (house only).
  - `url()` writes the viewer's format (`+n.toFixed(3)`, ties away from zero); `server_is_ours()`
    compares the cwd of the process listening on 5377 (`lsof`) with this repo's `web/`; the CLI
    refuses with exit 2 otherwise, else `open`s the URL and prints it.
- **`web/shot.js <url> <png>`** (Node, `@playwright/test`'s Chromium with the config's GPU flags,
  1280×720 at 1×): waits for `__fl` / `__ofen` / `__desk` / `__bad` `ready` (on the desk page also
  for its two screen textures), 500 ms more, then saves the screenshot. Tested by
  `e2e/shot.spec.js`.

## Key decisions

ADRs: [ADR-001-XEWL](../architecture/adr-001-xewl-shared-python-core.md) (shared core),
[ADR-002-MLQS](../architecture/adr-002-mlqs-gltf-own-writer.md) (own glTF writer),
[ADR-003-SKGB](../architecture/adr-003-skgb-webgpu-tsl.md) (WebGPURenderer + TSL),
[ADR-004-CTPY](../architecture/adr-004-ctpy-offline-precache-service-worker.md) (offline web app),
[ADR-005-JXWL](../architecture/adr-005-jxwl-plan-versions-source-snapshots.md) (plan versions),
[ADR-006-QVMH](../architecture/adr-006-qvmh-layers-beside-stages.md) (layers with a look each, replacing the stages).

| Decision | Alternatives considered | Why |
|---|---|---|
| The core's output is called **Blueprint** | "Model" | "Model" means the whole 3D house (scene, `.blend`). |
| The **parity test** pinned the Blender build to `tests/golden/blender_snapshot.json` (per object: counts, bbox, materials, `rnd` hash) and checked the saved `.blend`; removed with the Blender backend going dormant (below), last green at `7805879` | Visual checks only | Moving code between core and backends can change the output silently. Deliberate changes regenerated the golden. |
| The **Blender backend is dormant** (issue #35): scripts kept, compiled by `tests/test_blender_scripts.py`; no rebuild, save, still or parity test; `frechenlehen.blend` frozen at `7805879` | Keep maintaining both outputs; delete the Blender scripts | Faster dev cycles (no Blender rebuild per change, two Blender starts less per full check); kept code makes re-enabling cheap. The compile check catches only syntax rot, not API drift against the core; the Blender BVH camera-clearance check is dormant too ([decision](../../DECISIONS.md#run-2026-11-15-1633-4)). |
| A look switches **at once** (no blend between looks; a material set per look) | A crossfade of the five stages (the old way); one material with per-object uniforms; a construction build-up | Fixed uniforms per set keep the TSL graphs unchanged and let layers differ in one frame; the cost (memory, compile time) is paid lazily. |
| A sub-model may bring **its own walls** (`gaeste_wc.py`: the Duschbad's north wall; `bad.py` did with the niche front wall until #135 removed it) | Walls in `build_eg()`, only fixtures in the module | The sub-model page must show them; one place describes the room (ADR-001-XEWL). Outer walls stay in `build_eg()`. |
| Speis shelves and drywall are **built-ins** (`EG_Speis`, `EG_Waende`, layer Einbauten / Haus); the OG's Bauernschränke are **furniture** (`EG_Moebel`, layer Möbel) | All built-ins | The shelves and the drywall are floor-to-ceiling joinery of the house like the kitchen; a freestanding wooden cupboard is movable. |
| The house's **one sliding leaf** is the Bad Nadine & Till's door (#134): `<c>_Schiebetuer` built parked open, `SLIDE` / `Blueprint.slide` / `slides.js` roll it shut in the viewer; its plan sign is `SLIDING` (no swing in `DOORS`, no wall cut). The Speistür is a hinged `interior()` door. The Besenschrank is **furniture** in `house_core`, the Abzug a wall in `EG_Waende` | A hinged leaf (all other doors); a swing symbol | Frosted-glass leaf after the Windfang doors that must not swing into the Bad's fixtures; built open so the Rundgang walks through; the viewer keeps animating the slides of frozen versions (`versionen/`). The Besenschrank belongs to the furnishing and the Abzug is a wall of the old Küche, far from the U. |
| The Bad Großeltern's north wall is one **`schrankwand()`** (172.5 × 60 × 2.385, two bays, 5 mm clear of the shaft) with the north window closed; the opening to the bedroom gets two glass sliding leaves (#135 B) | Keep Schrank and Kommode; `hc.bauernschrank()` | The sketch of #135 wants one closed run of cupboard from the west wall to the shaft; its sliding door is an open question. |
| **Layers with a look each replace the stages**, on the house and the nine sub-model pages; the layer list is data (`LAYERS`, `scene.extras.layers`); **no old links** (`p=`, `haus=`, `look=`, …); drains as points, not Parts ([ADR-006-QVMH](../architecture/adr-006-qvmh-layers-beside-stages.md), #148; [`run-2026-12-04-0808-4`](../../DECISIONS.md#run-2026-12-04-0808-4), [`-5`](../../DECISIONS.md#run-2026-12-04-0808-5)) | Layers beside the stages (the first version); a layer list in the viewer; keep reading old links; drains as small Parts | The owner asked for a look per layer, a data-driven list and no Darstellung menu, and for no consideration of old links (plan versions still load via a fallback list). Points draw no `rnd` and never reach the plan sheets or the tour clearance. |
| Sub-model pages: **Skizze = the old Drahtmodell, Massenmodell = Masse (no ink), Detail = Gerendert**; page-wide grid, floor and plane walls follow Haus (a page without Haus: its first non-Wasser layer); the dimension lines a separate switch Maße (default An) | The house's Massenmodell with ink; the Ofen's backdrop always on; Maße as a layer | Keeps the old pictures (a baseline comparison against the deployed pages showed no difference); no page-specific data ([`run-2026-12-04-1224-2`](../../DECISIONS.md#run-2026-12-04-1224-2), open). |
| The Küche's lamps sit evenly over each wall's run, on the Heizraum wall one each side of the hood (`WANDLAMPEN_EG`, 2027-01-02) | Four, the inner two 13 cm beside the cooktop (till the hood came) | The inner two would hang 3.5 cm beside the hood. |
| The Rundgang and the Standpunkte Küche / Speis enter the U north of the table and see the Speis from the old Küche through its east door; the Bad is entered from the bedroom through the bare opening (since #135 one room: no niche wall, no leaf; the route looks at the Schrankwand) | Keep the old route | The old one looked through the now closed drywall and walked through the open Bad door's leaf. |
| One **navigation panel** (`toolbar.js`: Modell, Ebenen, Standpunkt, Reset) on every page | Per-page buttons; a link per sub-model | The same controls at the same place everywhere; one page list in one place. |
| Routes are a **group inside the Standpunkt drop-down** | A 4th "Routen" drop-down | Three drop-downs everywhere. |
| The **cutaway is the house entries** of the Modell drop-down (Ganzes Haus `all`, Erdgeschoss `eg`, 1. Stock `noroof`) | Separate cut buttons | Today's `cut=` values stay, so `show.py`, `shot.js` and every URL stay valid. |
| **Custom drop-downs** (button + `role="listbox"`) that always open below | Native `<select>`; `appearance: base-select` | A native macOS select opens over the chosen entry, i.e. upwards far down the list; `base-select` is Chrome-only. e2e tests click `role=button`, then `role=option`. |
| The **URL wins over `localStorage`**, which holds the same query string, one saved view per model entry | Storage wins; a JSON state; one view per page | `show.py`, `shot.js`, the blueprint-watch reload and shared links all open `?cam=…`: one format, one parser. Each house entry opens at its own view. |
| **Standpunkte and routes live in `tour.py`**, exported in `scene.extras` | JS literals in `main.js` | ADR-001-XEWL: model facts once in the core; the golden and pytest machinery is there. Sub-model views stay in the page config (not used anywhere else). |
| **Inside spots use the look-around of the paused route** | Plain orbit around a room point | An orbit target in the room swings the camera through walls. |
| Starting a route sets every layer to Detail + Abend and Ganzes Haus; the Ebenen menu stays usable; another Standpunkt or Modell ends it; **a route is not saved** | Keep the chosen looks; save the route time | Matches the film. Beenden restores the layers the user did not touch; a half-played route on reopening would surprise. |
| **Short routes must be closed** (`build_tour` smooths cyclically, `step()` wraps with `% T`) | Jump back on loop | A seamless Endlos; a pytest enforces it. |
| Leaves are modelled **open** (kitchen door 90° into the Küche) | Closed | The Rundgang walks through the kitchen door and looks into the Speis aisle. |
| The back hall's three doors **swing in the viewer** (`SWING`), the film keeps them as built | Static doors; animate in the film too | They show where the doors get in each other's way; the film camera and its clearance stay fixed. Moving only while Möbel is on, as the Bad's leaves: the Skizze lines don't follow. |
| The desk lifts by **own registries `LIFT` + `CRANK` on one shared clock** | Reuse `SLIDE` with a dz | `slides.js` moves one random slide node at a time: top and devices would part. The spindles ride with the top, inside the solid housings when low. |
| The Schrankbett folds by **`CRANK` without a `LIFT`, its feet by `FOLD`** on the lift clock | A new fold registry for the bed; an axis on `SWING`; parenting the feet to the bed | `CRANK` already carries axis + angle through core → glTF → `slides.js`; `FOLD` composes one hinge turn in the node's turning frame (a few lines in `liftingNodes`) without node hierarchies. The bed folds in step with the Büro desk in the house. |
| Back door and Windfang door are **built by the Gäste-WC (Duschbad) sub-model** | Only the Duschbad door in the module | The page shows all three swinging doors; one builder for house and page. |
| **GitHub Pages**, public and indexable; deploys on push to `main` | Local only; password; `noindex` | Family and friends need a link; the film is already public. The viewer names the rooms (Standpunkte). |
| **Desktop browsers** only; **German UI**, English code and specs | Mobile too; one language | Keeps light, shadow and line budgets free of mobile limits; matches the README and the code base. The iPad gets the same build as an offline home-screen app, not tuned for it. |
| Offline worker is **cache-first, query ignored** | Network-first | Offline works with deep links; online loads don't re-download ~60 MB. |
| **Update:** new live cache per build hash, old `frechenlehen-*` caches dropped on activate, `skipWaiting` + `clients.claim` | Ask the user to reload | Simplest; a deploy shows one load late. A tab opened before it is served from the new store (the viewer fetches its `.glb` once at start, so accepted). |
| **Badge** only while storing, "Offline bereit" for 4 s, a failure stays | No indicator; always shown | The user must know when the store is complete; nothing on screen afterwards. |
| Preview tests **block service workers** except the offline spec | Every preview test stores the build | The other specs count responses and must not race a 60 MB download. |
| **One offline cache per plan version**, named by its files' hash and kept across deploys | One cache for the whole build | A deploy would re-download ~43 MB per version. |
| Switching the version **reloads the page** (`?v=` set, view kept) | Swap the `.glb` in place | The page is built around one Blueprint at load; a reload frees GPU memory; the view lives in the URL. |
| Version id = **date**, unique | Date + slug | Short URLs; `freeze --id` allows another id. |
| The **Version drop-down sits in the title box**, house page only | In the toolbar; on every page | Sub-models are not versioned; the toolbar is full on the iPad; the title box says what is shown. |
| Vorlagen markers open in the **same window in a home-screen app** (`navigator.standalone`, `display-mode: standalone`) | Always the same window | Desktop keeps its new tab; a new window would leave the offline store. |
| The Flur **Garderobe has its own module** `garderobe.py`, not part of the Duschbad's | In `house_core` or `gaeste_wc.py` | It stands in the Flur, not in the Duschbad; `house_core` is already large. |
| The **Verschlag stands inside the door's reveal**, its top at the OG window sill (0.92 above the floor) | In front of the wall; the balcony's 0.95 | Nothing projects from the facade, the shutters still close; the owner asked for the window height. |
| The **annex roof ends 3 cm in front of the west cladding** | A 30 cm overhang | The refused Bauantrag: the annex must not stand out beyond the wall. |
| **Kiesfläche = the speckled `Kies` plate with 15 stones per m²** | The pebble strip's 260 per m² | Tens of MB of pebbles in the `.glb` otherwise. |
| **Chromium's graphics flags by platform** in `web/gpu.js` (Playwright, `shot.js`, `film.mjs`) | Metal only | The tests and pictures run on the Mac and on Linux; the Mac's flags are unchanged. |
| Removed or rebuilt parts' **random draws are burnt** with `restream()` | Let later `rnd` shift | Untouched parts keep their look, so a change shows only where it was made. |
| Look: **same palette, recognisably the same house** as the Blender renders | Pixel parity | A starting point, tuned in later iterations. |
| The core holds the **garden layout**; each backend scatters and grows plants itself | Core computes every instance; web-only garden | Shared layout without forcing Geometry Nodes or `mathutils.noise` into pure Python. Blades and leaves differ in detail, by design. |
| Browser grass at **25 %** of Blender's density, within 30 m | Full density | ~4 M triangles is too heavy; 25 % still reads as a meadow. |
| **Cross boards** in the core, **per storey** | In `paint.py` from mesh islands; one EG object | Both backends show them; per storey so the Erdgeschoss entry hides the OG boards. |
| Windrose area = star square + four letter squares (`WR_LABEL_HALF` 0.6 m); the viewer ignores it | Blender font bounding boxes | The letters' real extent needs Blender font metrics. The viewer draws no rose, so grass grows there. |
| **Skizze is hidden-line**; no lines for `SMOOTH` objects | X-ray lines; lines everywhere | Interior parts and ~1,600 pebbles would be ink noise. |
| Garden by Haus look: circles → clay blobs → grass and leaves | Edge lines for every leaf | ~1,400 leaves per shrub would be ink noise. |
| The **cutaway hides whole collections**; `Verschalung_West` goes with `Dach` | Section planes with caps | Simplest; section cuts are a later candidate. |
| The page **opens at Skizze** (Haus and Einbauten Skizze, with no saved view); the light switch is enabled only while Haus is Detail | Autoplay | Starting from the first line is the point of "Vom Strich zum Haus". |
| **Room-light height** `ROOM_LIGHT_H` is a core fact read by `film.py` and the viewer | A height per backend | One source of truth (ADR-001-XEWL). |
| Shrub leaves grow about a **per-instance centre** attribute | `positionLocal.mul(uDetail)` | In three.js 0.187 `positionLocal` is already instance-transformed when `positionNode` runs. `instancedBufferAttribute(typedArray, 'vec3')` drops the instanced flag, so a real `InstancedBufferAttribute` is needed. |
| e2e runs headless Chromium on the real GPU (`web/gpu.js`: `--use-angle=metal`, on Linux `vulkan`; WebGL2 path) | SwiftShader | SwiftShader took 1.6 s per frame; headless Chromium has no WebGPU. The WebGPU path is checked by hand. |
| **Open Parts** (lamp cones) are exported double-sided | Guess an orientation | An open surface has no well-defined outward side. |
| The route lives in its own module **`code/tour.py`**, not in the Blueprint | `ROUTE` in `house_core.py` or `film.py` | The route can be edited apart from house and film. |
| The `.glb` carries the **baked, smoothed camera keys** as JSON in `scene.extras.tour` | Export the segments and re-implement the baking in JS; binary accessor | One implementation of the route math (ADR-001-XEWL); JSON is small and matches room lights and garden. |
| `tour.js` builds its own bar; the toolbar's Routen group starts it | Tour controls in `toolbar.js` | Keeps the tour separable. |
| The viewer plays at **0.75×**; the film keeps its pace | Lower `WALK` in `tour.py` | The slower pace was asked for the browser only. |
| Screen images mapped in **object space around the pane's pivot** | UVs through accumulator, `mesh_ops` and writer | The project already maps textures in object space; no new vertex attribute in three code paths. |
| Screenshots downscaled once (`sips`) and **committed as JPEG** under `web/public/textures/` | Embed the PNGs in the `.glb`; convert at build time | CI is Ubuntu + stdlib (no `sips`, no Pillow); the house page should not load 8.6 MB more. |
| The **route is closed** in `tour.py`, for the film too | A viewer-only return leg | One route (ADR-001-XEWL); the viewer can loop it. |
| Viewer dusk lights are a **fixed light pool** moved to the sites nearest the camera | Keep one light per site and toggle `visible` on the nearest N | three.js 0.187 hashes the id of every light in the render list into each material's cache key; a changing set would recompile every material while the camera moves. |
| Separate pools: **6 room lights, 2 outside lamps**, cut-off fade 1.0 m | 4 + 2 with a 1.5 m fade; one ranking over all 31 sites | Point and spot lights can't share a pooled object, and from outside the lamps would starve the rooms. With 4 the last light was nearly always faded (sites lie centimetres apart in distance). 8 lights instead of 31. |
| Rank sites by distance to the **camera**; indoors the height difference counts **3×** | Distance to the orbit target; plain 3D distance everywhere | The camera is where the viewer stands. Plain 3D fills slots with rooms through floor or ceiling, whose light only leaks (no shadows); outside, a vertical penalty would darken the EG windows in the overview. |
| By day the pool is **out of the render list** (`visible = false`); the dusk variant is **prewarmed** at load | Intensity 0 by day (no recompile ever); accept the stall | Day lighting costs nothing per fragment. Without the prewarm the first dusk (e.g. the Rundgang start) stalled ~0.8 s; one compile at load is cheaper. |
| **Two check tiers**: quick after every step (own test + `pytest -m "not slow"` + Vitest, no e2e suite), full once at the end of a change and at archive | The full suite after every step | A `[web]` step cost ≥ 7 min of waiting; the step's own test covers the change, the Show covers the look, the final full run catches regressions. |
| Core changes are checked by a **Show** per step (Blender stills dormant with the backend) | A Blender still per step | The browser shows the same core; bpy-only changes aren't visible in the browser. |
| The **view is computed in Python from the Blueprint** (`show.py`) | A viewer `?focus=` parameter; hand-written URLs | No viewer change; the bounding boxes come from the core (ADR-001-XEWL); testable with pytest. |
| Framing rule: outside → nearest facade, inside → from above with the storeys above cut away; `--from` to override | Named views per room; ray-casting for occlusion | Simple and predictable; covers doors, windows, facades and rooms. |
| The storey cut follows the **box centre height**, not the collection | The viewer's `cutLevel` by collection | `view()` gets only a box, and `--at` points have no collection; no object is cut by its own level today. |
| `show.py` **refuses** when 5377 runs from another clone | Restart the server here; a second server | One dev server (CLAUDE.md); showing another clone's code would be a false check. |
| **`web/shot.js`** for the agent's own look | Only the Playwright MCP; the full e2e run | The MCP can be down; one shot takes seconds. |
| **`@eye`** tests out of the default e2e run; `playwright.config.js` drops `grepInvert` when an argument contains `@eye` | Keep them (66 s every run); an env var to opt in | They assert nothing a human doesn't check. A config `grepInvert` also applies under `--grep @eye` and a CLI `--grep-invert` doesn't override it. |
| Repo-local **`.venv`** with pinned pytest | pytest into the Homebrew Python; pyenv | Reproducible, leaves the system Python alone, works in non-interactive shells. |
| One URL switch **`hires=on`** for full quality (all lights, full pixel ratio, grass indoors); speed shortcuts apply in the Rundgang too | Shortcuts off whenever the tour runs; a capture-only flag | The browser Rundgang should be fast; the film capture asks for full quality by name. The capture script forces it. |
| Plan sheets from a **third stdlib backend** reading the Blueprint | Blender Freestyle SVG; an export in the viewer | ADR-001-XEWL: facts once in the core. Headless, fast, testable, deterministic; Freestyle needs Blender and is hard to control and diff. |
| Grundriss = **exact section of the closed Parts + projection below**, without loose furniture | A symbolic plan from `wall()` records; all geometry | Every model change (Bad walls, Küche, partitions) shows without a second description; the sheets show the building and its built-ins. |
| **Cut height per storey** (EG 1.80, OG 1.55), asserted against all openings | DIN 1.00–1.20 with high windows dashed | At 1.20 the WC windows (sill 1.57) would not show. |
| **Painter's algorithm** with opaque fills and a raster cull | Exact hidden-line removal; a raster image | Vector output the architect can read; ~3 s and 0.5 MB per elevation. |
| Dimension chains **scanned from the section**, rounded cumulatively | Chains typed per facade | They follow every model change and always sum to the overall length. |
| **`PLAN_ROOMS`** with the architect's names; areas computed | Reusing `ROOM_NAMES` (the family's names) | The sheets are for the architect; areas are never typed. |
| **`DOORS`, `STAIRS`, `PLAN`** recorded in the core | Deriving arcs from `LEAVES`; name rules in the exporter | `LEAVES` has no hinge or width; what an object is, is a model fact (ADR-001-XEWL). Records keep `GEO` and the random sequence unchanged. |
| Doors as the **conventional 90° symbol**, stairs as the **architect's symbol** (risers, walking line, arrow up) | The leaf at its built angle; the cut and projected treads | The architect reads the standard symbols; nothing shows twice. |
| **`plans/*.svg` committed**, a test that they equal a fresh export | Generated and git-ignored like the `.glb` | Ready to send; `git diff plans/` shows what a change did to the drawings. Every core change re-exports them. |
| **One basin builder `waschbecken()`** in the core for all six washbasins, with its own `random.Random(16)` per call (`bad.py` passes one drawn from its stream) | A sub-model module; one builder per kind; the global stream | One design in six places is one function. Basin edits shift no other part's `rnd`. |
| Waschbeckenständer in **`Metall`** (metal 1.0) | `Stahl` | Chrome is a mirror metal; the viewer lights metal ≥ 0.5 with an env map, so it renders bright. |
| **`Keramik` neutral white** (0.95, 0.95, 0.95) | The former slightly warm (0.90, 0.90, 0.88) | The basins should be "strahlend weiß". The warm look in the house at Abend is the evening light, which stays. |
| **Vorlagen manifest** in `code/vorlagen.py`, exported to glb extras and a small JSON; one page `vorlagen.html?b=<key>` | A list in the web page; the pages parsing the 39 MB glb; one HTML per Bereich | One source (ADR-001-XEWL); the pages stay light; a new Bereich needs no new file. |
| Vorlagen **markers as DOM links** over the canvas, hidden by a ray against the wall objects | Sprites in the scene | Real links (href, new tab, cursor, testable in the production build), no click-vs-orbit handling; furniture does not hide a marker. |
| **Every raster image of `input/` assigned**, copies ≤ 1600 px committed | An exclusion list; originals; Pillow at build | "Alle Fotos" without a list to maintain; the originals sum to ~150 MB; CI has no `sips`. |
| **A3, 1:100**, one view per sheet, mm `viewBox`; **model-state hash**, no date | The architect's 1:128 sheet; a date or git SHA | True scale at 100 %; a date breaks determinism, the SHA is unknown before the commit. |
| **Room dimensions measured with rays on the plan's room section** (`room_parts`, `ROOM_CUT`), 3 cm over the floor | Bounding boxes of wall Parts; floor + 1 cm | Non-box walls and L-shaped rooms; one wall definition shared with the plan sheets; the floor coverings end at 1.8 cm. |
| Maße labels: **baked-triangle occlusion** (`occlusion.js`), placed only on change; the switch **global**, read at page load | three.js `Raycaster` per frame; per-entry state like the light | 0.7 … 2 ms instead of 80 … 600 ms per placement; changing the Modell entry never flips it. |
| **Tall kitchen cabinets end 1.5 cm under the ceiling** (`kueche.ZH` 2.385) | To the ceiling face | A Part reaching `CEIL − 0.01` divides rooms in `room_parts`; the Küche's room and its dimensions would split. |
| Openable leaves are **index ranges cut out at the first click** | A GEO object and glTF node per leaf | 76 leaves × 2–3 materials would cost some 200 draw calls in every frame; objects, plans and `rnd` stay |
| **Swap groups** (`SWAP`) for a variant shown by a click, the alternative built with **no global draws** | A plan version per variant; a second house | One house, one film; every other Part keeps its `rnd`; the plans see the base side. |
| The **parapet variant is chosen in the title box**, not by a click | A click on the parapet; a switch in the toolbar | A click there means the door behind it; the toolbar is full at 1280 px; the title box already says which house is shown. |

## Data

- **Source of truth:** the core. The constants and builder calls in `code/house_core.py` are
  the model's data; the backends and the viewer repeat none of them.
- **Generated, committed:** `frechenlehen.blend` (frozen at `7805879`, Blender dormant), `docs/images/*.png`,
  `plans/*.svg` (must equal a fresh export).
- **Committed snapshots:** `versionen/<id>.tar.gz` + `versionen/versionen.json` (plan versions, never changed once committed).
- **Generated, git-ignored:** `web/public/frechenlehen.glb`, `web/public/v/`, `web/public/versionen.json` (`npm run blueprint`, run before
  `dev`, `build` and `test`, and by the dev server after each saved `code/*.py`), `web/dist/`,
  the test environment `.venv/`.
- **Scratch:** `tmp/` (git-ignored): film frames, detail stills, web screenshots, logs.

## System boundaries and external systems

- **Input:** `input/` (PDFs, rendered plan PNGs, colour swatches, photos).
- **Output:** the MP4, the plan sheets, the README images and the viewer page.
- **External tools:** ffmpeg, Node/npm (three.js, Vite and
  the test tools from npm), GitHub Actions and Pages; Blender and its MCP add-on only once the
  Blender backend is re-enabled.

## Infrastructure

Model work runs locally on the owner's Mac (arm64). A headless Blender film render (dormant) is
`Blender -b frechenlehen.blend -a`, at about 1 s per frame, one frame per camera key. The MP4 is
linked raw from GitHub. `.github/workflows/pages.yml` builds on `ubuntu-latest`
(Python 3.13, Node 24) and deploys `web/dist` to `https://tillg.github.io/frechen_blender/`
(base path `/frechen_blender/`). It runs `python3 code/export_plans.py plans/ --generated` before `npm run build`. Only the deploy job holds `pages: write`/`id-token: write`.
