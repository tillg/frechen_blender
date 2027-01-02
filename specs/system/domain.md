---
title: "Domain: Frechenlehen house model"
created: 2026-10-08
edited: 2026-12-28
---

# Domain: Frechenlehen house model

## Purpose

A 3D model of the house **Frechenlehen**: an Alpine-style family house with two storeys, a
pitched roof, larch cladding on the west and the gables, balconies, a paved entrance side and a small annex. The model is built from
the architect's plans and from detail photos. It serves the family (the owner, Till) to
see the house, walk through it on film, explore it in the browser and show it to others.
The README (German) is the user-facing description.

## Vocabulary

The code mixes German building terms (from the plans) with English code names. Kept as
the team uses them:

| Term | Meaning |
|---|---|
| **EG** (Erdgeschoss) | Ground floor, z = 0 … 2.40 m. |
| **Offline-App** | The production viewer stored on a device by its service worker: every file of one build and every plan version, so the pages open without network (iPad home screen); "Offline bereit" once complete. The next online load after a deploy fetches the new build (a stored version is kept); the button "Update laden" fetches it at once and reloads. |
| **Version** (Planversion) | A frozen plan state on one timeline: id = its date (`YYYY-MM-DD`, unique), a name, and the snapshot of the committed `code/` + `plans/` that day (`versionen/<id>.tar.gz`). Never changed after it was frozen. Covers the house (3D, Standpunkte, Rundgang, Vorlagen anchors) and the six plan sheets. |
| **Aktuell** | The live model of `main`, the viewer's default; not a version. **Einfrieren** (`just version "<name>"`) copies it into a new version. |
| **Update** | A new deploy of the web app, fetched by the button "Update laden"; not a version (an update may bring new versions). |
| **OG** (Obergeschoss) | Upper floor, z = 2.70 … 4.90 m (`Z_OG`, `Z_OG_TOP`). |
| **Dach** | Roof: ridge runs east–west at 7.67 m, ~20° pitch, wide eaves (`EAVE_OH`) and gable overhangs (`GABLE_OH`). |
| **Grundriss** | Floor plan, 1:100: the architect's input plan (`grundriss_eg.png`, `grundriss_og.png` in the folder of the current plans, see `LOG.md`) and our generated one, a horizontal section through a storey at its **cut height (Schnitthöhe)** seen from above. Parts the cut passes through are **cut** (walls hatched inside one heavy outline, other parts a thin one); parts below it are **projection** in thin lines; loose furniture and parts above the cut are left out. |
| **Ansicht** | Elevation drawing: the architect's, and our generated one, named after the facade it shows (Ansicht Süd = the south facade seen from the south), orthographic with hidden lines removed, glass opaque, a grey ground band below ±0,00. |
| **Plan sheet** (Planblatt) | One A3 SVG at 1:100 in `plans/` (`eg`, `og`, `nord`, `ost`, `sued`, `west`), sized in mm (1 m = 10 mm), with a title block (Frechenlehen, sheet, M 1:100, model state), a scale bar and, on the floor plans, a north arrow. |
| **Door swing** (Türaufschlag) | A hinged leaf's record (hinge, width, room side, its box as built); the plan draws the conventional symbol, the leaf at 90° and a quarter arc, however far the door stands open in the model. |
| **Stair symbol** | The stair in the plan as the architect draws it, in every storey it serves: outline, a line at each riser, the walking line (**Lauflinie**) from a circle at the bottom step to an arrow at the top, always pointing up; in its bottom storey the step count with rise/run ("15 STG 18.0/25.5"). |
| **Plan room** (Raumstempel) | The architect's room name and the computed net area ("Küche / 24,06 m²"): the region round its anchor in a section just below the ceiling, door openings closed by their lintels. One anchor per region. |
| **Dimension chain** (Maßkette) | A ticked row of lengths along one side; a floor plan has three per side (openings, walls and rooms, overall), summing exactly. Lengths ≥ 1 m in metres with two decimals ("2.05"), below in cm ("31"), a remaining half centimetre as a superscript 5 ("4.01⁵", "41⁵"). |
| **Level mark** (Höhenkote) | A level in metres relative to OK FFB EG (±0,00; +2,70 OK FFB OG; eaves, ridge) on the elevations. |
| **Model state** | A short hash of everything the plan sheets are drawn from, printed instead of a date so the output stays deterministic. |
| **Putz** | Plaster, the white facade (RAL 9010). |
| **Laden / Läden** | Window shutters, blue RAL 5014. |
| **Cross boards** (Querbretter) | The two white boards across every shutter, per storey (`Laeden_Querbretter`, `OG_Laeden_Querbretter`); the Regal and Elternbad pages have their own. |
| **Lärche / Lärchenschalung** | Larch wood / the larch board cladding of the west side, the east gable and the annex. |
| **Windfang** | Entrance lobby behind the east front door, with a glazed double door. |
| **Stube** | Living room with the **Ofenbett**: a plastered triangular stove in the NW corner (legs 1.00 along the Flur and west wall, glass front 1.41 on the hypotenuse facing the room) with a straight bed (70 × 190) above it and an **Ofenbank** (stove bench). The plans still label it "Kachelofen". |
| **Opening** | A hole in a wall: `W` window, `FD` french door, `WF` tall window with a fixed light below, `GD` glazed larch door, `D` solid door, `I` bare opening filled by a dedicated builder. |
| **Leaf** | An interior door leaf, normally opened flat against the wall. A **swinging leaf** is an object of its own with its origin at the hinge (`PIVOT`) and `SWING`, the yaw to its other state. |
| **Openable leaf** | A run of Parts inside a GEO object that a click in the viewer turns about a vertical hinge (`OPENABLE`, `Blueprint.openable`: object, first and last Part, hinge, degrees, opening, built shut?): a window sash, a french or terrace door leaf, an inner door leaf, the entrance and annex door. The leaves of one **opening** move together. |
| **Component** | A named building part (e.g. entrance door). The name of a reference photo in `input/` is the component it shows. |
| **Route** | A camera path in `tour.py` (`ROUTES`): orbit / path / turn / stair / hold segments; turning speed `TURN` and pause length `PAUSE` are one variable each. Each route is closed: it ends at its start pose. "Um und durch das Haus" (`ROUTE`) is the film's and the viewer's first; "Durch die Stube & Küche" is a shorter walk only the viewer plays. |
| **Camera key** | One smoothed frame of a route at 25 fps: position (x, y, z), yaw, pitch (radians, model z-up) and lens (mm, 36 mm sensor width). `tour.build_tour(route)` bakes a route into them; the film (first route) and the viewer (all routes) play them. |
| **Rundgang** (viewer) | Live playback of the chosen route's camera keys in the viewer, with every layer at Detail, Abend, the whole house and the entrance door open; it can pause (then the user looks around), be scrubbed, loop ("Endlos") and be left ("Beenden"). It is started from the Routen group of the Standpunkt drop-down. A playing route is neither saved nor written to the URL; when it ends, every layer the user did not change meanwhile (and the Licht choice) returns to what it was. |
| **Standpunkt** | A named camera pose of a model entry in `tour.py` (`SPOTS`: name, group, entries, camera, look-at point, vertical field of view). Outside Standpunkte (groups Außen, Übersicht) are orbited around their look-at point; inside ones (groups Erdgeschoss, 1. Stock) stand in the room, as a rule at eye height `EYE` in a corner (a room's first is named after it, e.g. "Bibliothek - Ecke hinten rechts"; exception: "Bibliothek - Klavierspieler", seated on the piano bench, eye 1.25 m), and the mouse looks around in place (no orbit, zoom or pan). The first Standpunkt of an entry is its standard (house: Von Südosten). Sub-models list their own views (Schräg, Von oben, …) from their page config. After the user moves the camera, the drop-down shows **Eigene Ansicht**. |
| **Collection** | Blender grouping. The house lives in `Haus` with sub-collections `FL_EG`, `FL_OG`, `FL_Dach`, `FL_Balkone`, `FL_Umgebung`, `FL_Referenz`. In the `.glb` it is `extras.collection` per node. |
| **rnd** | A random value per Part, stored per face, that varies the shade of boards and slabs. |
| **Core** (`house_core`) | The pure-Python description of the house: constants, materials as data, primitives, builders. It knows nothing about Blender or three.js. |
| **Blueprint** | What one core build returns: the GEO entries and their Parts, `SMOOTH`, `PIVOT`, `TURN`, `SLIDE`, `SWING`, `LIFT`, `CRANK`, `FOLD`, `MAT_DEF`, paint colours, room lights, wall lights (with their layout tags) and the garden layout. Not to be confused with "model", the whole 3D house. |
| **Backend** | Turns a Blueprint into output. **Blender backend** (`build_house.py`): the `.blend` scene; **dormant** since issue #35 (kept, compiled by a test, not run). **glTF backend** (`export_gltf.py`): the `.glb` file. |
| **Part** | The geometry of one `add()` call: a closed solid (box, prism, sweep, …) with one `rnd` value. The unit for normal orientation. |
| **Parity snapshot** | Per-object fingerprint of the Blender build (vertex and face counts, bounding box, materials, `rnd` hash), compared with the golden. Dormant with the Blender backend: test and golden removed in issue #35, last green at `7805879`. |
| **Dormant** | Kept in the repo, not run and not maintained, so it can be switched back on (the Blender backend, issue #35). |
| **Viewer** | The three.js web page in `web/`. |
| **Sub-model** | A piece of the house built alone at its own origin with dimension lines, on its own page reached through the viewer's "Modell" drop-down: the **Ofen** (`ofen.py`, `ofen.html`), the **Schreibtisch** (`desk.py`, `desk.html`), the **Bad Großeltern** (`bad.py`, `bad.html`; it brings walls of its own and its four room walls), the **Küche** (`kueche.py`, `kueche.html`) the **Gäste-WC** (`gaeste_wc.py`, `gaeste_wc.html`: the Duschbad; with its north wall and the back hall's three doors, and the pieces of its walls) the **Schrank im Büro** (`regal.py`, `regal.html`; the Tegernsee bookcase around the Bibliothek's east window, with pieces of the three walls around it), the **Schrankbett** (`schrankbett.py`, `schrankbett.html`; the Yoga room's wall bed, with pieces of the west and north wall) the **Gästebad** (`gaestebad.py`, `gaestebad.html`; the OG Bad at the end of the Flur, with pieces of its four walls) and the **Bad Nadine & Till** (`elternbad.py`, `elternbad.html`; with pieces of its four walls and its limestone floor). Every page lays a floor of its own (`house_core.room_floor()`, #99), also through its door openings (a **Schwelle**, `<c>_Schwelle`, from the room's edge to the wall's outer face, #152). The house places the same parts, only translated. |
| **Gästebad terms** | **Gästebad** (the OG Bad at the end of the Flur, NW; the architect's "Bad" with its "WC 2,26", now one room). Its **back wall** (hintere Wand) is the west (outer) wall opposite the Flur door: on the left the **bodengleiche Dusche** (SW corner, 101 × 141, on the room's limestone floor, back and side wall in limestone to 2.0), separated from the open WC by a **Glaswand** (88 long) and from the tub by a **Glasscheibe**, the way in (50 cm) between them; to its right the **Badewanne**, a freestanding slipper tub on claw feet (165 × 75, its raised **Kopfende** to the shower, the tap out of the outer wall at the foot end) under the big window; the **WC** east of the glass (toilet centred, Taubenblau tiles on the south and east wall); a **Waschbecken einzeln** 60 on the north wall under a **wood-framed mirror** 80 × 85. |
| **Bad Nadine & Till terms** | **Bad Nadine & Till** (module and page `elternbad`: the OG Bad between Waschküche and Schlafzimmer, S, under the south window; rebuilt in #134), its **Schiebetür** at the south end of the east wall (to the Schlafzimmer: a leaf of Milchglas in pine, built open and parked north over the east wall, rolling over the opening to close; the plan sheets draw it as a symbol, not a swing), the **Nordwand** (the Waschküche partition) with, from the door westwards, the **toilet** (Taubenblau tiles on the north and east wall), the **bidet** (floor-standing, to match the toilet), and the bodengleiche **Doppeldusche** to the west wall (one shower 162 × 90 for two, no tray: the room's limestone floor runs through; one glass pane, towards the bidet, none inside; walls clad in **Kalkstein** to 2 m like the Bad Großeltern's, on the north wall only to 1.70; two heads, each on a **Duschstange** (riser) on the north wall, their tops free in front of the Oberlicht); the **Oberlicht** in that wall: its top half metre (sill 1.70 to the ceiling) glazed with Milchglas in a pine lining, three fields between two **Pfosten**, one on the shower's glass line, one at its middle, so the Bad's daylight reaches the windowless Waschküche; on the south wall west of the window a **Waschbecken doppelt** 100 under a **wood-framed mirror** 100 × 85 with two Wandlampen (one more left of the window). |
| **Waschküche terms** | The OG **Waschküche** (module `waschkueche`, no page; rearranged in #136): the **Korbschrank** (open spruce cupboard on the west wall, half as long as before, 1.17, near the table, with two wicker baskets per shelf); the **Waschturm** (washer with the dryer stacked on it, front east) in the NW corner behind the room door; the **Briol-Becken** (the deep ceramic sink of the Briol, 60 × 45, wall-hung, two wall taps) on the east wall on Taubenblau tiles under a wood-framed mirror 80 × 85 with one Wandlampe; the whole room has the limestone **Fliesenboden** of the OG baths (issue #28); the room door opens 90°; its **south wall** (the Bad partition) is the Bad's **Oberlicht** in its top half metre; the four Wandlampen over the table hang under it. |
| **Duschbad terms** (sub-model page Gäste-WC) | **Duschbad** (the one room by the back hall, 204.8 × 129.9: the plan room "Duschbad"; door in the north wall to the back hall, leaf opening outward, hinged east), its **Dusche** in the east (walk-in, 90 × 130, **Kalkstein** to 2 m, glass 75 from the south wall, entry 55), the **toilet** on the south wall with Taubenblau tiles, the **Handwaschbecken** (Waschbecken einzeln 40/28 on its Ständer, west wall north of the window, under a wood-framed mirror 40 × 60), the **Schuhregal** in the back hall east of the door (80 × 33, 2 m high, nine levels, about half full of Schuhe; the **Kleidung** is furniture), **schwenkende Türen** (Hintertür, Duschbad-Tür, Windfangtür: in the viewer one of them swings to its other state now and then, to show where they get in each other's way). |
| **Flur-Garderobe** | The coat wall on the big EG Flur's south wall (module `garderobe`, house only): the **Hakenbrett** (old spruce, 2 m, 39 iron hooks in two staggered rows), the **Hutablage** on brackets, six **Mäntel** and the **Garderobenbank** (dark plank, splayed green legs, after the user's photo) under them; the Flur's two Wandlampen there hang over the shelf at 2.20. |
| **Küche terms** | The **Küche** is a U in the Essen's SW corner: the **Westzeile** (along the Heizraum wall to the Speis's drywall: drawers, in its middle the cooktop 90 under a steel hood (the **Haube**), drawers and the blind corner behind the Nordzeile), the **Südzeile** (along the terrace wall: blind corner, drawers, then the **Wamsler**, the wood range, partly under the south window, its **Kamin** a steel pipe up the outside of the terrace wall to 1 m over the roof) and the **Nordzeile** (along the drywall: the dishwasher, the sink, drawers); no wall cabinets. In the old kitchen in the NE stay the **Abzug** (flue box in the NE corner from 1.80 m up, the Kaminschacht), the **Besenschrank** (broom cupboard behind the open kitchen door, furniture) and on the Flur wall in the corner to the Stube wall (since 2026-12-30, brown like the Besenschrank since 2027-01-01) the **Hochschrank** to the ceiling with the oven at chest height and the **Kühlschrank** 1.80 with a cabinet over it, 60 deep. |
| **Esstisch-Variante** | The dining table's two states (a **swap group**, `SWAP`): the 2.00 table across with 8 chairs (shown, the one of film, plans and Rundgang) and the big 3.00 table north-south with 10 chairs; a click in the viewer swaps them. |
| **Bad Großeltern terms** | The Bad is **one room** (since #135 no wall between the WC / shower zone and the rest; **Nische** is only the name of the southern 1.42 m strip where the stone floor, the shower's and WC's depth and the tiles still end): the walk-in shower 90 × 142 in the west with its glass 75 from the south wall and the entry 67, east of it the WC; the **Waschbecken doppelt** 120 × 47 on the west wall, partly in front of the **Westfenster** (111.4 wide, sill 0.85 flush with the basin's top, to the ceiling), a **mirror** 50 × 85 over the southern mixer on the wall piece south of the window with two Wandlampen; the **Schrankwand** (pine, 172.5 × 60 × 2.385, two bays of two doors) along the closed north wall from the west wall to the shaft; the plan room is "Bad Großeltern" (the architect's "WC Großeltern" is part of it). The opening to the bedroom is closed by two glass **sliding leaves** on the Bad's side (#135 variant B), stacked south in front of the WC zone when open. |
| **Waschbecken einzeln / doppelt** | The house's one basin design, after `input/2026-11-12 input/waschbecken_einzeln.jpeg` / `waschbecken_doppelt.jpg`: a rectangular white ceramic basin, top 85 cm, 17 cm high, a tap deck along the wall, one bowl, one drain. *einzeln*: one mixer; *doppelt*: one long bowl with two mixers. Size per place: Bad Großeltern d 120 × 47, Duschbad e 40 × 28, OG Gästebad e 60 × 47, OG Bad Nadine & Till d 100 × 47, OG WC e 50 × 40, OG Flur e 60 × 47 (without Ständer, on the **Waschtisch**, #40: an old pine cabinet after `input/2026-11-15 input/waschtisch.avif`, its top 10 cm wider than the basin each side). |
| **Waschbeckenständer** (Ständer, Rohre) | The chrome tube frame under every Waschbecken (`waschbecken_staender.png`), more decoration than support: two front legs with collars and tapered feet, a front rail and two side rails at 52 cm running back to balls on wall rosettes, two back posts up to the basin, a bottle trap from the drain to the wall. |
| **Speis** | The pantry's built-ins: from the Flur wall south shelf A (60), a middle aisle (92) and shelf B (60) on the drywall, both open to the aisle, along x from the Heizraum wall to the Küche wall, to the ceiling. Its south wall to the Essen is the closed **Trockenwand** (thin plastered drywall, 9 cm, from the Essen's west wall to the Küche wall). The **Speistür** (opening 90) is a hinged panel door in the Küche wall over the aisle, hinged south, open flat into the old Küche. |
| **Bauernschrank** | A freestanding old-pine cupboard (`bauernschrank()`, furniture): 1.80 × 2.05 in the OG Flur, in Saschi's room and in the Schlafzimmer Nadine & Till; 1.40 wide in the Bichlach. |
| **Room dimensions** (Maße) | Per plan room its width (E-W) and depth (N-S), wall face to wall face through the room's label point (`room_dims`), plus extra lines (`ROOM_DIMS_EXTRA`); shown by the viewer's switch Maße. |
| **Lift / Crank** | A group of objects that moves straight up together to its other state and back (`LIFT`: the Büro desk top with its devices), and an object turning about its pivot while they move (`CRANK`: the desk's hand wheel; also without a lift: the Schrankbett folding up 90° about x), and one folding about a hinge of its own in its turning frame meanwhile (`FOLD`: the Schrankbett's feet folding onto its underside). All on one clock. Like slide and swing, the viewer animates them while Möbel is on, outside the Rundgang; Blender and the film keep them as built (desk low, bed down). |
| **Schrankbett terms** | **Gehäuse** (the 45 cm deep case on the Yoga room's north wall in the corner with the west wall, since 2026-11-25 without the former **Seitenschränke**: the **Nische** between its two sides, a **Blende** over it up to the ceiling), **Klappbett** (the folding bed, lying area 1.40 × 2.00, built **ausgeklappt** = folded down; **hochgeklappt** its framed, six-panel underside closes the niche flush with the case), **Klappfüße** (its feet, folding onto the underside). |
| **Kurbelgestell** | The Büro desk's cast-iron crank frame after `schreibtischgestell.jpg`, under a solid cherry (Kirschbaum) top. |
| **Bildschirm** | A monitor pane of the Schreibtisch whose material shows a screen image (a screenshot) instead of a colour or procedural texture. |
| **Look** (Darstellung of one layer) | How the viewer draws one layer: **Aus** (hidden), **Skizze** (sketch: ink lines on paper, hidden-line), **Massenmodell** (clay surfaces, soft shadows, ink lines on the house), **Detail** (real materials). Wasser offers only Aus / **Ein** (its dots have no look). Chosen per layer in the Ebenen menu, from any look to any at once (no blend); every look is a material set of its own, so layers differ within one frame. Since #148 this replaces the five stages (Skizze, Massenmodell, Detailmodell, Gebaut, Eingerichtet, the internal progress `p`) and, on a sub-model page, the Darstellung Drahtmodell / Masse / Gerendert (Skizze = the former Drahtmodell, Massenmodell = Masse, Detail = Gerendert). |
| **Modell** (drop-down) | The model-entry chooser at the top right of every viewer page: **Ganzes Haus**, **Erdgeschoss**, **1. Stock** │ the sub-models by storey, under the headings **Erdgeschoss** (Ofen, Schreibtisch, Bad Oma & Opa, Küche, Gäste-WC, Schrank im Büro) and **1. Stock** (Schrankbett, Gästebad, Bad Nadine & Till). The three house entries are the **cutaway**: roof and OG hidden or not (`cut=` `all` / `eg` / `noroof`), the ground never hidden. |
| **Layer** (Ebene) | A group of objects with one look at a time, on every viewer page (#148, [ADR-006](../architecture/adr-006-qvmh-layers-beside-stages.md)): **Haus** (the shell and everything not in another layer), **Einbauten** (the fixed interiors: sanitary, kitchen, stoves, Speis, Garderobe, built-in cupboards, the Wandlampen), **Möbel** (the loose furnishings = `FURNITURE`) and **Wasser** (the drains: Aus / Ein). The list is data (`house_core.LAYERS`: key, title, default look, looks; glTF `scene.extras.layers`), so a new layer needs no viewer change. The surroundings (collection `Umgebung`, the grass) belong to no layer and follow the Haus look. A layer is a property of an object (`house_core.layer_of()`), not geometry. A sub-model page lists the layers present among its objects (`house_core.sub_layers()`; a sub-model object `<Page>_<rest>` is Möbel when `EG_<rest>` / `OG_<rest>` is furniture; Wasser only when it has drains). |
| **Maße** (sub-model) | The sub-model page's dimension lines, a switch Aus / An independent of the layers, default An (they showed only in Drahtmodell before). On the house the switch Maße shows the room dimensions, default off. |
| **Drain** (Abfluss) | The point where a fixture's water leaves (`DRAINS`, recorded by `drain()`: toilets, bidet, basins (a double basin is one bowl, one drain), showers, tub, Briol sink, kitchen sink, the washer; 20 in the house; the dishwasher has none). A drain is a point with its storey, not a Part: no `rnd`, nothing on the plan sheets. The viewer draws it as a blue dot in the layer Wasser. |
| **Reset** | The button beside the drop-downs: forgets the current entry's saved view and returns it to its default layer looks (Maße An on a sub-model page, Licht Tag) and its standard Standpunkt. |
| **Saved view** | Per model entry, the browser (`localStorage`, key `frechenlehen:<page>:<entry>`) keeps the last layer looks and camera pose as the same query string the URL uses. The URL wins over it; a bare house URL opens the last-used house entry. An entry's default view is never stored. A view key that is malformed (cam/at not three finite numbers, fov outside 10…90) is dropped before use and before saving. |
| **Clay / Ink / Paper** | The off-white Massenmodell material / the dark Skizze line colour / the Skizze background and surface colour. Surfaces drawn in paper hide the lines behind them (**hidden-line**). |
| **Garden layout** | The shared description of the garden: ground area, no-grass areas, grass density, clump shape and shrub placements. Each backend plants from it in its own way. |
| **No-grass area** | A rectangle where no grass grows: around house walls, the east paving, gravel strip, the Kiesflächen, the path (`Weg`), beds and annex (`no_grass`). The **windrose area** (`windrose`: star square plus four letter squares) is separate: Blender keeps grass off it, the viewer ignores it. |
| **Kiesfläche** | A gravel area without grass: `Kies_Sued` along the south wall, east to the outer edge of the entrance's paving (a straight end there), `Kies_Nord` before the EG north door, `Kies_West` along the back from the SW corner to the bed. |
| **Kiessaum** | The ragged edge of a Kiesfläche (`Kiessaum_Sued`, `Kiessaum_Nord`): thinner gravel and stray stones that grass grows through. |
| **Verschlag** | The wooden parapet in the reveal of each of the four OG north doors (`OG_Verschlag`), built like a balcony's outer side but with slimmer boards and wider, taller cut-outs (half of it open), up to the sill height of the OG windows (0.92 above the floor). |
| **Variante** | One of the two sides of a swap group that the viewer offers in a menu in the title box (`VARIANTS`). There is one: **Brüstung Nord**, the four Verschläge as *Bretter* (shown first; plan sheets) or *Glas* (`OG_Verschlag_Glas`: a clear pane per door, same reveal and height, steel at the sides and on the top edge). The Esstisch-Variante is swapped by a click instead. |
| **Clump** (Grasbüschel) | One grass instance: 6 curved, tapering blades, 0.3–0.6 m tall. |
| **Shrub** (Strauch) | A rounded leafy bush in one of the beds (`Beet_Ost`, `Beet_West`), placed in groups of three with a gap. |
| **Room light** | A warm fill light at a `ROOM_LIGHTS` site (x, y, floor z), `ROOM_LIGHT_H` above the floor; only the Speis has one, every other room is lit by its Wandlampen. In Blender, one film fill light per site. In the viewer (fast mode) by day none is on; at dusk the `ROOM_N` sites nearest the camera (room and wall lights ranked together) are lit; with `hires=on` every site has its own light. |
| **Wandlampe** | The house's standard wall lamp after `input/2026-11-13 input/wandlampe.png`: brass rosette and gooseneck arm, a stepped gallery, an opal-glass bell (Ø 16, 11 high, reaching 21 from the wall). Rosette centre at `WANDLAMPE_H` (1.70) or, over a mirror and the Ofen bed, `WANDLAMPE_SPIEGEL_H` (2.10), or over the nightstands of the Schlafzimmer Nadine & Till `NACHTLAMPE_H` (0.95, on the low wall behind the bed). 31 in the OG and 30 in the EG (the Essen's two on the Trockenwand behind shelf B), each centred in a free wall span. Its **wall light** (`WALL_LIGHTS`) sits 50 cm out from the wall at the bulb's height, dimmer than a fill light; its shade glows at dusk. Not on the Grundriss. |
| **Outside lamp light** | The viewer's warm spot under an `OUTSIDE_LIGHTS` bulb (gooseneck wall lamps): off by day; at dusk the `OUTSIDE_N` nearest the camera (fast mode) or all of them (`hires=on`). |
| **Light site** | A position a light can sit at: one `ROOM_LIGHTS` entry + `ROOM_LIGHT_H`, one `WALL_LIGHTS` entry (of the layout shown), or one `OUTSIDE_LIGHTS` bulb. |
| **Light pool** | The viewer's fixed set of `ROOM_N` (6) room `PointLight`s and `OUTSIDE_N` (2) outside `SpotLight`s. Its members never change; at dusk each sits at one of the nearest sites, by day the whole pool is off (`visible = false`, out of the render list). |
| **Site distance** | How far a light site is from the camera for the ranking: `hypot(dx, dy, 3·dz)` while the camera is indoors (own storey first), else the plain 3D distance. |
| **Cut-off fade** | A pooled light's intensity factor `clamp((d_cut − d) / FADE, 0, 1)`, `d_cut` = distance of the nearest site left out, `FADE` = 1.0 m: a light leaves the pool already dark. |
| **Fast mode / Full quality (`hires`)** | The viewer's two modes, chosen per page load by the URL switch `hires`. Fast mode (default, Rundgang included): light pool, pixel ratio ≤ 1.5, no grass while the camera is indoors. `?hires=on` (film capture): none of these shortcuts. |
| **Quick check** (per-step check) | What runs after every change: the change's own new test alone, `pytest -m "not slow"` and Vitest (`scripts/check.sh quick`, ≤ 60 s), then a Show when the change is visible. |
| **Full check** (final check) | Everything: all pytest incl. slow tests, Vitest, all Playwright projects except `@eye` (`scripts/check.sh full`); once at the end of a change, at archive and on request. Known bugs in `specs/bugs/` don't count as new failures. |
| **Slow test** | A pytest test marked `slow` (plan-sheet determinism and currency: they export the sheets again); not in the quick check. |
| **`@eye` test** | A Playwright test that only makes pictures for a human (stills along the Rundgang); not in the default run, `--grep @eye` runs it. |
| **View URL** | The viewer's URL state: house `?cam=x,y,z&at=x,y,z&ebenen=<layer>.<look>,…&sun=1&cut=` `all` / `noroof` / `eg`, sub-model pages `?cam=&at=&ebenen=…&dim=0`, model coordinates (z up); `ebenen=` lists only looks that differ from the layer's default (token `aus` for Aus). Old keys (`p`, `haus`, `einbauten`, `moebel`, `wasser`, `look`) are not read. |
| **Vorlage** | A reference picture in `input/` the model was built after (photo, sketch, drawing, plan render); each belongs to exactly one Bereich, with a German caption (a picture that repeats a shown one is a **Doppel**, `DOPPELT`, and not shown), and is copied (≤ 1600 px JPEG) to `web/public/vorlagen/<key>/`. |
| **Bereich** | An area of the house the Vorlagen are sorted by (`code/vorlagen.py` `BEREICHE`): a room or room group, Außen & Garten, Ganzes Haus (elements found all over the house) or Pläne; one page each (`vorlagen.html?b=<key>`). |
| **Marker** (Vorlagen) | The link "Fotos: <Bereich>" over the house viewer at a Bereich's anchor; it opens the Bereich's page. Pläne has none. |
| **Show** | Opening the user's browser at a view URL that frames changed objects (`code/show.py`), after the agent has looked at a screenshot of the same URL (`web/shot.js`). |

## Concepts and entities

```mermaid
erDiagram
    HOUSE ||--|{ STOREY : has
    HOUSE ||--|| ROOF : has
    HOUSE ||--o{ DRAIN : "water leaves at (layer Wasser)"
    HOUSE ||--|{ LAYER : "viewer groups objects in"
    HOUSE ||--o{ BALCONY : "has (OG east and south)"
    OPENING ||--o| VERSCHLAG : "closed below by (OG north doors)"
    STOREY ||--|{ ROOM : contains
    STOREY ||--|{ WALL : contains
    WALL ||--o{ OPENING : has
    OPENING ||--o| COMPONENT : "filled by (door, window, niche)"
    ROOM ||--o{ FURNITURE : contains
    ROOM ||--o{ WASCHBECKEN : "has (six in the house)"
    WASCHBECKEN ||--|| WASCHBECKENSTAENDER : "stands on"
    ROOM ||--o{ ROOM_LIGHT : "lit by"
    WALL ||--o{ CLADDING : "covered by (west)"
    COMPONENT }o--|| MATERIAL : uses
    FURNITURE }o--|| MATERIAL : uses
    HOUSE ||--|| SURROUNDINGS : "sits in"
    SURROUNDINGS ||--o{ GARDEN : "east paving, beds, meadow"
    SURROUNDINGS ||--o{ KIESFLAECHE : "south, north"
    KIESFLAECHE ||--|| KIESSAUM : "runs out into the lawn as"
    ROUTE ||--|{ ROUTE_SEGMENT : has
    ROUTE ||--|{ CAMERA_KEY : "baked into"
    MODEL_ENTRY ||--|{ STANDPUNKT : lists
    MODEL_ENTRY ||--o{ ROUTE : "lists (Ganzes Haus only)"
    MODEL_ENTRY ||--o| SAVED_VIEW : remembers
    FILM ||--|{ CAMERA_KEY : keys
    VIEWER_RUNDGANG ||--|{ CAMERA_KEY : plays
```

```mermaid
erDiagram
    BLUEPRINT ||--|{ OBJECT_ENTRY : "GEO (collection, object)"
    OBJECT_ENTRY ||--|{ PART : "add() calls"
    PART ||--|{ FACE : "n-gons, maybe concave"
    FACE }o--|| MATERIAL_DEF : "material name"
    BLUEPRINT ||--|{ MATERIAL_DEF : MAT_DEF
    BLUEPRINT ||--o{ PAINT : "RAL overrides"
    BLUEPRINT ||--o{ ROOM_LIGHT : ROOM_LIGHTS
    BLUEPRINT ||--o{ WALL_LIGHT : "WALL_LIGHTS (+ layout tag)"
    BLUEPRINT ||--|| GARDEN_LAYOUT : garden
    OBJECT_ENTRY ||--o| PIVOT : "origin (EG_Haustuer, screens, swinging leaves)"
    OBJECT_ENTRY ||--o| SWING : "yaw to the other state (back hall doors)"
    OBJECT_ENTRY ||--o| LIFT : "rise to the other state (Büro desk top and devices)"
    OBJECT_ENTRY ||--o| CRANK : "turn while lifting (desk hand wheel, Schrankbett)"
    OBJECT_ENTRY ||--o| FOLD : "fold about own hinge meanwhile (Schrankbett feet)"
    BLUEPRINT ||--|| BLENDER_SCENE : "Blender backend"
    BLUEPRINT ||--|| GLB : "glTF backend"
    GLB ||--|| VIEWER : "loaded by"
```

- **House:** a main block of 14.885 × 12.887 m with an annex (Elektroraum, Heizung) that fills
  its SW corner and ends flush with the west wall.
- **Storeys:** EG and OG. They are joined by an open stair with 15 risers (18.0/25.5 cm) and
  a stairwell in the OG slab.
- **Rooms:** EG has Stube, Küche/Essen, Bibliothek, Speis, Oma & Opa (bedroom open to its Bad,
  WC and shower in the Bad's south strip, Schrankwand), the Windfang and, by the back hall, the Duschbad; the Garderobe hangs in the Flur. OG has
  Nadine & Till, Waschküche, Saschi, Bichlach, Jugend and Yoga, plus bathrooms and WCs.
  Their names are written on the floor (Blender only).
- **Materials:** about 35 named materials (`FL_*`). Kinds:
  - plain colour
  - procedural wood with grain along an axis
  - speckled stone
  - bumped plaster
  - glass
  - emissive: stove fire, lamp filaments

The plan sheets draw from the Blueprint and its plan records:

```mermaid
erDiagram
    BLUEPRINT ||--o{ PLAN_SHEET : "export_plans draws"
    PLAN_SHEET ||--|| GRUNDRISS : "is one of"
    PLAN_SHEET ||--|| ANSICHT : "is one of"
    GRUNDRISS }o--|| STOREY : "cuts at its cut height"
    GRUNDRISS ||--o{ PLAN_ROOM : "labels"
    GRUNDRISS ||--o{ DOOR_SWING : "draws"
    GRUNDRISS ||--o{ STAIR_SYMBOL : "draws"
    GRUNDRISS ||--o{ DIMENSION_CHAIN : "carries"
    ANSICHT ||--o{ LEVEL_MARK : "carries"
    ANSICHT ||--|| DIMENSION_CHAIN : "overall width"
    PLAN_ROOM }o--|| STOREY : "anchor on"
    DOOR_SWING }o--|| LEAF : "records"
    STAIR_SYMBOL }o--|{ STOREY : "in every storey it serves"
    DIMENSION_CHAIN ||--o{ OPENING : "dimensions"
```

## Layers and looks of the viewer

Every viewer page (the house and the nine sub-models) shows its objects in **layers**
([ADR-006](../architecture/adr-006-qvmh-layers-beside-stages.md), #148); each layer has one **look** at a time,
chosen in the Ebenen menu. There are no stages, no timeline bar and no Play.

```mermaid
stateDiagram-v2
    direction LR
    [*] --> Aus: layer default (house: Möbel, Wasser; sub-model: Wasser)
    [*] --> Skizze: layer default (house: Haus, Einbauten; sub-model: all others)
    Aus --> Skizze
    Skizze --> Massenmodell
    Massenmodell --> Detail
    Detail --> Aus
    note right of Skizze: ink lines on paper (hidden-line)
    note right of Massenmodell: clay surfaces, soft shadows; ink lines on the house, none on a sub-model page
    note right of Detail: real materials
    note left of Aus: any look to any look, at once, no blend
```

- **Per-layer looks.** Haus in Skizze and Möbel in Detail show in one frame (a material set per look). The
  look of a layer is Aus or one of the looks its `LAYERS` entry offers (Wasser: Ein only; its drain dots are drawn
  over everything, no depth test, only those of the topmost shown storey (cutaway)).
- **Environment follows Haus.** Garden, sky and paper follow the Haus look (a sub-model page's floor, grid and plane
  walls too: every page's floor is Haus, the Ofen's since #176); Haus Aus hides the garden. The
  fires follow Einbauten Detail.
- **"Furnished" is Möbel on.** Doors swing, the dining table swaps and the room dimensions place around furniture
  while Möbel is not Aus (not in the Rundgang).
- **Defaults.** House: Haus and Einbauten Skizze, Möbel and Wasser Aus (the start view looks as the old Skizze).
  Sub-model page: every layer Skizze (the old Drahtmodell), Wasser Aus, Maße An. A layer shows in the URL only when it
  differs from its default (`ebenen=haus.detail,moebel.massen`).
- **The light switch** "Licht" (beside Reset, house only) shows the light it is in, ☀ Tag | ☾ Abend with
  the current half pressed (2026-11-25: one toggle labelled with its state read as the action), and
  switches between day and dusk lighting while Haus is Detail (otherwise it is disabled). Only this switch makes
  dusk (no look implies it); it is part of the entry's view (`sun=1`, saved and restored with it).
- **Garden by Haus look.** In Skizze, each shrub is one ink circle and there is no grass. In
  Massenmodell, shrubs are clay blobs and there is no grass. In Detail, grass and leaves grow.

## Actors

| Actor | Does |
|---|---|
| Owner (Till) | Gives plans and photos, asks for changes, watches stills, films and the viewer. |
| Claude (agent) | Edits the core and the scripts, runs the tests, looks at Show screenshots of the viewer, captures films and checks them. |
| Blender 5.2 | Dormant (issue #35): would run the Blender scripts, hold the scene and render with EEVEE once re-enabled. |
| Browser | Loads the viewer from GitHub Pages or the Vite dev server. |
| Family and friends | Open the viewer link. |
| Architect (indirect) | Source of the plans (`input/*.pdf`). |

## Processes

```mermaid
flowchart LR
    P[plans + photos in input/] --> E[edit code/house_core.py]
    E --> T[pytest · npm test · playwright]
    E --> PL[export_plans.py → plans/]
    E --> W[npm run dev: .glb regenerated, viewer]
    W --> S[Show: shot.js → tmp/web/]
    S -->|looks wrong| E
    W --> F[just film: capture the Rundgang]
    F --> M[ffmpeg → tmp/YYYY-MM-DD_frechen_rundgang_threejs.mp4]
    M --> Y[YouTube, unlisted; README film link]
    W -->|push to main| G[GitHub Pages]
```

1. **Re-export the plan sheets** after a core change (`python3 code/export_plans.py plans/`).
2. **Verify a change.** Run the test suites. Look at a Show screenshot of the change and at the
   Playwright screenshots in `tmp/web/`.
3. **Blender (dormant, issue #35).** No rebuild, save, still or parity test; the scripts only
   compile in a test, and `frechenlehen.blend` stays frozen at `7805879`. Re-enabling:
   `CLAUDE.md` › Running › Blender backend.
4. **Film.** Bake the route into camera keys (`tour.build_tour()`); the viewer's Rundgang plays
   them live and `just film` captures and encodes it, uploads it to YouTube and links it in the README (the Blender render of the same keys is
   dormant).
5. **Refresh the README views:** `docs/images/ansicht_*.png`.
6. **Freeze a plan version** when a planning round is settled: commit, `just version "<name>"`,
   commit `versionen/`; the build makes it selectable and stores it offline.
7. **Publish the viewer:** merge to `main`; the Pages workflow builds and deploys.

## Rules and constraints

- **One source of truth.** Geometry, material parameters, paint colours, cross boards, room
  lights, the windrose position and the garden layout are defined only in `house_core.py`.
  Neither backend nor the viewer repeats them
  ([ADR-001-XEWL](../architecture/adr-001-xewl-shared-python-core.md)). No hand edits live in
  the `.blend`.
- **Same randomness.** `build()` seeds `random` with 22, so `rnd` values and board splits match
  in both outputs.
- **Faces point outward.** Every closed Part is oriented to a positive signed volume, as
  Blender's normal recalculation does. Open Parts (the two lamp cones) are double-sided.
- **Object space = world space.** GEO vertices are in world coordinates, except pivoted
  objects, which are shifted by the pivot (and stored unturned when they have a `TURN`). Wood grain lines up the same way in Blender and in
  the `.glb`.
- **The garden is alike, not identical.** Both outputs plant from the same garden layout;
  blades and leaves land in different spots, and the browser uses 25 % of the grass density.
- **Skizze is hidden-line.** Only the visible edges are drawn. `SMOOTH` objects (pebbles,
  outside lamps) get no lines.
- **The cutaway never hides the ground.** Entry 1. Stock (`noroof`) hides `Dach` (with `Verschalung_West` and the annex roof `Dach_Anbau`).
  Entry Erdgeschoss (`eg`) also hides `OG` and the OG balconies (`Balkon_OG_*`).
- **Coordinates:** metres. The origin is the outer SW corner, +X east, +Y north, Z up. The
  `.glb` stores `(x, z, -y)`.
- **Accuracy:** plan measurements are about ±5 cm. Pink-hatched walls are walls. Lighter
  hatching marks a closed-up door.
- **Faces that overlap in one plane** must share one `rnd` value or be offset by
  millimetres, or they z-fight.
- **Colours:** facade and windows RAL 9010, shutters RAL 5014. Doors stay
  natural wood.
- **Every frozen version stays loadable** by today's viewer
  ([ADR-005-JXWL](../architecture/adr-005-jxwl-plan-versions-source-snapshots.md)): a viewer change
  reads extras an old version lacks with defaults (no `extras.layers` / `extras.layer`: the list Haus, plus Möbel when nodes are furniture; no
  drains: the layer Wasser disabled); a committed snapshot is never edited. Plan versions are the one compatibility kept: old *links* are not read.
- **Every route camera** (film and viewer Rundgang, all routes) and every inside Standpunkt stay ≥ 0.25 m from all geometry and never
  passes through a wall.
