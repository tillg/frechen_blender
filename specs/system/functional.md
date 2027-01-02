---
title: "Functional: Frechenlehen house model"
created: 2026-10-08
edited: 2026-12-28
---

# Functional: Frechenlehen house model

## Features

### House model (`house_core.py`, built by every backend)

- **Shell:**
  - EG and OG walls with all openings from the plans
  - slabs and the stairwell
  - roof with rafters, purlins and soffit boards
  - eaves and gable overhangs
- **Exterior details from photos:**
  - round-arched entrance door, back door with an oval window and black lever handles inside and
    outside (hinged north, opening into the back hall; part of the Gäste-WC sub-model, the Duschbad's)
  - windows with larch frames and glazing bars; on the room side of every sash a black cast-iron handle
    after `input/2026-12-30 input/klinke-brevik.jpg` (round collar, no rose, round neck, a right angle, a grip that swells to its rounded end,
    hanging down), at the sash's mid height
  - blue shutters with white cross boards
  - larch terrace doors; tall west windows (OG Yoga, Bad; EG Bad Großeltern): wall below up to a 0.75 m sill (EG Bad 0.85, flush with the basin's top), glazed up to the ceiling
    (the Yoga room's two merged into one twice as wide, 1.98, on 2026-11-25)
  - larch cladding of the whole west side and the east gable, cut around the openings; spaced
    slats over the gable windows
  - larch balconies with cut-out balusters on the OG's east and south side; the four OG north doors have no
    balcony but a Verschlag, a parapet of the same boards, their cut-outs wider and taller to let light in, in the door's reveal, up to the window sills; as a variant
    a glass pane of the same height with slim steel edges instead. The menu **Brüstung Nord** (Bretter / Glas) in the
    house page's title box chooses; the choice holds for all house entries, looks and the Rundgang and is kept in the
    URL (`variante=bruestung` for Glas). The plan sheets show the boards (the menu is disabled on them); plan versions
    without the variant have no menu
  - outside lamps: gooseneck wall lamps on the south and east side and either side of the back door and of the
    annex's door
- **Interior:**
  - panelled interior doors (opened; flat ones 7.5 cm off the wall), every door with handles: black
    levers on both faces of hinged leaves, a room-side handle on each
    french / terrace door leaf: the windows' cast-iron handle (2026-12-30; there at 80 %), at 1.05
  - glazed Windfang double door; the door to the back Windfang glazed the same way (one leaf,
    hinged north, opened 90° into the back hall, so it lies along the back hall's north wall)
  - Stube niche with a segmental arch
  - Wandlampen (brass gooseneck, opal bell) in every room of both storeys but the Speis (the annex's Elektroraum and Heizung too, #87: one each on the south / north wall), each centred
    in a free wall span; in the EG as agreed on `input/2026-11-14 input/lampen_eg_v1.svg` (also over the
    Ofen bed, the Duschbad's mirror and the Bad Großeltern's mirror), the Küche U's: two on the drywall west of the tall cabinets and two on the Heizraum wall (one each side of
    the hood, in the middle of the free wall), one west of the south window, one on the Stube wall in the middle between the passage and the fridge; the Flur's two over the Garderobe's hat shelf at 2.20
  - open stair with turned railing, also around the OG stairwell
  - floors: limestone in the EG corridor (running through the door to the back Windfang, no
    threshold), the Bäder (the Gästebad with its WC, shower and tub, the Bad Nadine & Till with its double shower) and
    all four WCs (the back hall's Duschbad too); in the Bad Großeltern the southern 1.42 m strip (WC, shower),
    oak planks elsewhere (#86: all of the Bad north of it)
  - Ofenbett in the Stube: a plastered triangular stove in the NW corner (legs 1.00 along the Flur and west wall, front 1.41 on the hypotenuse
    facing the room at 45°, 1.15 high) with the fire behind a 65 cm glass door in that front, two benches, a straight bed above (70 × 190) with a thin cream mattress and a red-white checked blanket, one corner turned back (in the house the bed stands 1.5 cm off the Flur wall, clear of the Stube door's casing, #150);
    a fire window in the Flur wall shows the fire from the corridor too
  - small black workshop stove after `input/2026-11-03 input/werkstattofen.jpeg` (40 × 40 × 105 cm,
    fire behind glass), three times, each in a room corner 10 cm off both walls and turned 45° to
    face the room: Bibliothek (Flur wall × wall stub), Oma & Opa (north wall × the 14 cm stub north
    of the Bad opening), Schlafen SE in the OG (Bad wall × WC wall)
  - Küche after `input/2026-12-02 input/kueche_v3.svg` (the meeting with Alex; generator beside it; before:
    `kueche_u_v2.svg`, `kueche_optionen.svg`, the hand sketch `kueche_skizze.png`; also a sub-model page): a U in
    the Essen's SW corner (Heizraum wall × terrace wall), fronts 60 cm from the walls, granite top 62 deep. The
    Westzeile along the Heizraum wall to the Speis's drywall: drawers, in its middle the induction cooktop 90 over
    drawers, over it since 2027-01-02 a stainless steel wall hood 90 (lower edge 70 over the worktop, its flue box to the ceiling; before,
    a downdraft vent in the cooktop), drawers, the blind corner behind the Nordzeile.
    Since 2026-12-30 (the user's sketch `input/2026-12-30 input/kueche_umgestellt.png`): the Südzeile along the terrace wall (to
    x 4.19): a blind corner, drawers, then the Wamsler wood range (80 × 60 × 85 after `input/2026-11-05 input/wamsler.jpeg`:
    steel body on a black plinth, the fire behind the glass door at its east end), partly under the south window (90 wide),
    its flue up beside the window and at 2.15 through the outer wall into its chimney: a steel pipe 20 cm across up the
    outside of the terrace wall (45° to the side between the storeys, past the open shutters), through the eaves, 1 m over the roof. The Nordzeile
    along the drywall (2.40 long): the dishwasher (bottom left of one standing at the sink), the steel sink and tap,
    drawers. On the Flur wall between the door to the Flur and the Abzug, the Wamsler's former place, 59.5 wide each: the
    tall cabinet to the ceiling (1.5 cm under it) with the oven at chest height (black glass door from 0.95, steel control
    strip to 1.55, handle bar) between a door below and one above, and the fridge (door to 1.80, a cabinet door over it to
    the ceiling), house only, in the corner against the Stube wall, its upper part round the Abzug. No wall cabinets;
    all cabinets in the style of `input/2026-11-10 input/kueche_mallnitz.png` (frame
    fronts with a recessed panel, a chrome cup pull on every drawer and door), painted RAL 5014 Taubenblau, but the
    oven cabinet, the fridge and the Besenschrank beside the Küchentür as farmhouse wardrobes in waxed old pine (2027-01-01, after
    `input/2027-01-01 input/bauernschrank.png`: panels of boards, small iron hinges, a key, bun feet, a cornice). Under the ceiling of
    Küche / Essen and Stube a painted border (`input/2027-01-01 input/borduere.jpg`): blue trefoils and dots, red arcs and line. The
    old kitchen in the NE (Spülzeile, Halbinsel, Ostzeile) is gone;
    the door to the Flur stays where it really is (clear 81 cm, hinged west, opened 90°
    into the room) with the Besenschrank 51 × 55 × 2.20 m behind it (furniture) and the Abzug (the Kaminschacht,
    plastered flue box in the NE corner from 1.80 m, depth assumed)
  - Speis, entered from the old Küche through a panel door (Speistür, opening 90 cm in the Küche wall over the
    aisle, hinged south, open flat into the old Küche): the south wall to the Essen is a closed thin plastered
    drywall (9 cm) from the Essen's west wall to the Küche wall; from the Flur wall an open shelf 60 cm deep (A),
    the aisle (92 cm) and an open shelf 60 cm deep (B) on the drywall, both along x from the Heizraum wall to the
    Küche wall and to the ceiling; the shelves spruce, stocked for illustration (food cartons,
    flour, jars of tomato sauce and pickles, cans, now and then a grey plastic crate with a lid)
  - dining table after tisch-briol.png, one table 2.00 m long across (E-W), towards the Stube, 20 cm south of the Küche U's axis: board top, legs splayed on a flat
    foot frame with corner blocks; 8 chairs (3 per long side, one at each end). Its variant, the big table 3.00 × 0.73
    north-south, centred between the Speis wall and the Stube wall, with 10 chairs (4 per long side, one at each
    end): in the viewer while Möbel is on a click on the table swaps the two (a drag does not); the film, the plan
    sheets and the Rundgang see the 2.00 table
  - Büro desk in the Bibliothek between the two north french doors: a 190 × 100 × 4 cm solid
    cherry top (Kirschbaum) on the cast-iron crank frame of `input/2026-11-12 input/schreibtischgestell.jpg`
    (two arched legs, foot tube, gearboxes and spindle housings, drive rods, four spindles under
    flat bars, hand wheel on the east leg); two LG UltraFine 6K 32"
    monitors at 170° showing the screenshots `screen_a12` (left) and `screen_pilcrow` (right),
    a closed MacBook Pro partly under the left one with a softly lit logo, white Magic Keyboard
    and Magic Trackpad. In the viewer (house with Möbel on, outside the Rundgang, and the
    Schreibtisch sub-model) the top with everything on it cranks up 30 cm in 3 s, rests 4 s and
    comes down, the hand wheel turning 4 times per stroke; Blender and the film keep it at 75 cm. On the
    Schreibtisch page the dimension "Tisch 190" runs behind the desk, not through the chair (#168)
  - Tafel in the Bibliothek (#156, built-in, layer Einbauten): a blackboard 2.50 × 1.35 (x 10.15 .. 12.65, z 0.65 ..
    2.00; 2026-12-03: 15 cm lower and 15 cm less high) on the south wall, facing the desk across the room, between the Werkstattofen and the Büro door:
    a spruce frame 3 cm wide, 2.5 cm deep, a slate pane with chalk mathematics (texture
    `web/public/textures/tafel.jpg`, mapped like the desk's screens), a chalk tray with three chalks; 4
    Wandlampen hang evenly over it at 2.10 (rosette centre; each centred on its quarter of the width; 21 and 22 beside it are gone)
  - two armchairs like the Stube's in front of the Tafel (2026-12-30), backs to it, each turned 25° towards the other
    (furniture: layer Möbel)
  - two bedside lamps (Wandlampen, rosette at 0.95) on the low wall behind the bed in the Schlafzimmer Nadine & Till, one over each
    nightstand (2026-12-30)
  - the dining chairs are board chairs after stuhl.png: thick plank
    seat on battens, four splayed stick legs without stretchers, one tall backrest board leaning
    back with a pointed heart cut out
  - at the Büro desk a wooden country chair (#127, replaced the office chair of #48; also in the
    Schreibtisch sub-model): solid teak, turned front legs, square back posts, stretchers, plank seat
    (top at 45 cm), a back of five slats under an arched top rail (93 cm high), on the seat a small
    bevelled bouclé cushion (40 × 37 × 5 cm); centred on the desk, facing it, seat front 11 cm short
    of the top's front edge (furniture: layer Möbel)
  - Stube seating corner between the two big windows: round pedestal side table, two small
    bouclé cocktail armchairs either side of it
  - Stube sofa after sofa.tiff: linen three-seater, 3/4 of the way from the corner pier between
    the big windows to the Ofen, facing the pier
  - every sub-model page with a bath, toilet or shower (Bad Großeltern, Gäste-WC, Gästebad, Bad Nadine &
    Till) dimensions the room's width (west–east, "Raumbreite") and depth (south–north, "Raumtiefe") from
    wall face to wall face (2026-11-25)
  - the same pages dimension every shower glass pane as "Glas <cm>", its length into the room (#191)
  - every sub-model page lays its floor through its door openings up to the wall's outer face (a Schwelle,
    #152; the house has the next room's floor there) and draws no piece that was cut down to nothing (#159)
  - Bad Großeltern after `input/2026-11-08 input/grosseltern_v4.svg`, variant B of
    `input/2026-11-28 input/bad_grosseltern_optionen.svg`, `input/2026-12-01 input/bad_grosseltern_v3.svg` and,
    since #135, the sketch in issue #135 (also a sub-model page), open to the bedroom: one room, no wall to the
    WC / shower zone any more. In the south, 1.42 m deep, the walk-in shower 90 × 142 in the west (no tray, the
    limestone floor runs through; limestone on its walls to 2.0, the WC window in the west wall left free, head on
    the south wall), a glass pane 75 from the south wall on its east side, the entry 67; east of it the toilet
    (Taubenblau tiles on the south and east wall, the east wall's to the same depth, a Wandlampe over its cistern).
    On the west wall a Waschbecken doppelt 120 × 47 (its south end 10.10 from the house's south edge, so partly
    in front of the window's lower part) and, on the wall piece south of the window, a mirror 50 × 85 in a wooden
    frame over the southern mixer with two Wandlampen; the west window is 111.4 wide (25 % off the former one's
    south end, sill 0.75, up to the ceiling, larch cladding trims). The north window is gone (wall closed, no
    shutters); along the whole north wall from the west wall to the shaft (5 mm clear of it) one pine
    Schrankwand 172.5 × 60 × 2.385 (two bays of two doors with raised panels, knobs; furniture, layer
    Möbel). Floor: limestone in the southern 1.42 m, oak elsewhere (#86), part of the sub-model. The east
    opening to the bedroom (y 10.076 .. 12.12, up to the shaft block) is closed by two glass sliding leaves (#135,
    variant B) on the Bad's side: pine frame with Milchglas as the Bad Nadine & Till's leaf, each on its own rail at its
    own depth (east faces 2.5 and 9 cm off the wall face), 4 cm overlap closed; built open, both stacked south in
    front of the WC zone (5 mm clear of its tiles); sub-model page and the house with Möbel on roll them, the EG sheet draws a
    sliding symbol per leaf. The plan room is "Bad Großeltern" (no separate "WC Großeltern")
  - Duschbad by the back hall (sub-model page Gäste-WC; after `input/2026-11-27 input/hintereingang_optionen.svg`,
    variant B): one room 204.8 × 129.9, in the east a walk-in shower 90 × 130 on the room's limestone floor
    (limestone walls to 2.0, head on the east wall, glass 75 from the south wall, the entry 55 north of
    it), in the west the toilet on the south wall (Taubenblau tiles on the WC part's walls) and the Waschbecken
    einzeln 40 × 28 on the west wall north of the window under a mirror 40 × 60 in a pine frame. The 76 cm
    door in the north wall (west part) opens outward into the back hall, hinged east, standing open at 90°.
    In the back hall east of the door a shoe rack 80 × 33, 2 m high with nine levels, about half full of
    shoes (furniture, layer Möbel, not on the plan sheets); the page shows the back hall's Wandlampe too
    (#147). The Windfang doors, front and back, have clear glass (2027-01-01). Standing open the Windfang door's leaf is 3 cm off the wall, so its handles clear it (#153). Back door, Duschbad door and Windfang door swing to show where they get in each other's
    way: every 3 s one, picked at random, opens or closes in 3 s, on the sub-model page and in
    the house with Möbel on; the film and the Rundgang see them as built (Duschbad and Windfang
    door open, back door closed)
  - Schrank im Büro after `input/2026-11-11 input/buero_regal_v2.svg` (also a sub-model page): the
    Tegernsee bookcase (2.38 m high, dark wood, books) around the Bibliothek's east window: a 94
    column on each side, the middle 94 split into a base up to 95 cm (5 cm under the sill, 48 deep)
    and a bridge from 2.02 m over the window, one cornice over all three; 42 deep; 30 cm free to the
    north wall, 48 cm to the Flur wall. The set's
    narrow element, a 52 vitrine (glazed door, glass shelves, wine glasses), stands opposite in the
    NW corner behind the piano (house only). The Büro
    door moved 50 cm west (106 wide, hinged east, open 90°): its leaf stands 10.5 cm in front of
    the south column; it shows how: it swings shut in 2 s, rests 4 s, swings open, rests 4 s, on
    the sub-model page and in the house with Möbel on (the film and the Rundgang see it
    open). Depths and shelf heights estimated from the photo
  - Schrankbett in the Yoga room (OG, NW) (also a sub-model page; first drawn as
    `input/2026-11-13 input/schrankbett_v1.svg`, 2 × 2 m on the south wall with side cabinets): since
    2026-11-25 on the opposite, north wall, slid into the corner with the west (back) outer wall, without
    side cabinets: a wall bed 1.40 wide (lying area 1.40 × 2.00, one mattress, spruce) in a 45 cm deep
    case 150 wide (the 146 niche and its two sides) up to the 2.20 m ceiling, a 10 cm Blende over the
    niche. Folded down the bed lies with its head at the north wall (to 2.21 m from it, mattress top
    39 cm); folded up its underside, framed with six raised panels like the doors, closes the niche flush
    with the case, its feet folded onto it. It shows how: it folds up in 3 s, rests 4 s, folds down, on
    the sub-model page and in the house with Möbel on (the plan sheets see it down, the film and the Rundgang
    folded up, 2026-12-30). The room has one west window (2026-11-25), 1.98 wide, since 2026-12-30 in the middle of the wall between
    the room's south and north wall; it ends 37 cm before the case, which stands against plain wall
  - two yoga mats (183 × 61, one with its foot end rolled up) side by side before that window in the Yoga room (2026-12-30, furniture)
  - Schlafzimmer Nadine & Till (OG, SE; #44): a small country desk after `input/2026-11-15 input/
    kleiner-schreibtisch.webp` (old pine, top 110 × 55 at 78 cm with 4 cm overhang, four turned legs
    with ball feet, apron with one drawer and a round knob on the sitter's side) with its back to the
    low wall (1.20 m) at the bed's head end, on the wall's west side, its south end 32 cm in from the
    wall's end, by the balcony door; on its far side a small matching ladder-back chair (seat 38 × 38
    at 45.5 cm, turned legs, stretchers, back posts with finials, two slats), pushed in 10 cm under
    the top. Furniture (layer Möbel, not on the plan sheets); the Rundgang passes it 0.25 m
    clear in plan
  - Garderobe in the big EG Flur (house only, on the south wall, the Speis's back, x 2.80 .. 4.80, after
    `garderobe mallnitz.jpeg`): a spruce hook board 2 m long with 20 + 19 iron hooks in two staggered rows
    (1.50 / 1.65 m), a hat shelf at 1.95 m on four brackets, six coats hanging from the hooks, and under
    them a wooden bench 1.80 × 0.28 (seat 0.45, dark plank, splayed green legs) after
    `input/2026-11-27 input/bank-garderobe.jpeg`; coats and bench are furniture, board, shelf and hooks
    a built-in
  - Bauernschränke (freestanding, old pine, `bauernschrank()`, furniture): beside the OG Flur's also one
    in Saschi's room on the west wall, in the Schlafzimmer Nadine & Till on the north wall (facing
    south) and, 1.40 wide, in the Bichlach on the east wall north of the balcony door (facing west), each in
    place of a built-in wardrobe
  - Bichlach (OG, NE; 2026-11-25): its door in the Flur wall moved towards the stair, the opening 15 cm
    east of the stair hole (11.40 .. 12.28, hinged west, opened 90°); a double bed (two mattresses, 1.86 ×
    2.00) with its head on the west wall and a nightstand either side, clear of the leaf and 90 cm before
    the north door; on the freed wall between door and east wall a two-seater linen sofa (`sofa(n=2)`,
    the Stube's one seat narrower), its back to the wall, under the room's Wandlampe; on the same wall
    piece's Flur face the small country desk (`schreibplatz(at=…)`, top 110 × 55, grain along x) with its
    chair to the south; furniture. The Rundgang walks in through the new door
  - the five washbasins, all one design after `input/2026-11-12 input/`: a rectangular, bright
    white ceramic Waschbecken (top 85 cm) on a chrome Waschbeckenständer (front legs, rail at
    52 cm, side rails to balls on wall rosettes, bottle trap); einzeln in the Duschbad (40 × 28), the OG WC 2,30 (50 × 40) (the OG Flur's went
    on 2026-11-25 for the Bauernschrank) and the Gästebad (60 × 47 under a mirror 80 × 85 in the
    wooden frame); doppelt in the Bad Großeltern (120 × 47 under a mirror 50 × 85) and the Bad Nadine & Till (100 × 47
    under a mirror 100 × 85)
  - Gästebad at the end of the OG Flur (NW; also a sub-model page with its four walls and
    dimensions): from the Flur door one faces the back (west, outer) wall; on the left the walk-in
    shower 101 × 141 in the SW corner on the room's limestone floor, its back and side wall in
    limestone to 2.0 (the small window left free), the head on the south wall; a glass wall 88
    between shower and WC and a glass pane between shower and tub, the way in (50 cm) between them;
    to the right along the back wall under the big window the freestanding slipper tub 165 × 75
    on four claw feet after `input/2026-11-15 input/badewanne.webp`, its raised head end (74) to
    the shower, the foot end 60 (both under the 75 sill, so one looks out of the window from it),
    the chrome tap with hand shower out of the outer wall at the foot end; east of the glass the
    open WC (toilet centred, Taubenblau tiles on the south and east wall); the Waschbecken einzeln
    60 on the north wall between tub and door under a mirror 80 × 85 in a 10 cm wooden frame from
    1.17. The Flur door (81, hinged south) is built open, flat in the room; on the sub-model page (always, like the Gäste-WC doors) and in the
    house with Möbel on (not in the Rundgang) it swings a half turn through the room to shut, after a random
    wait of 4 to 6 s, and back (#190)
  - Bad Nadine & Till (OG, S, between Waschküche and Schlafzimmer; also a sub-model page with its
    four walls, its limestone floor and dimensions; replanned in #134): the door at the south end of the
    east wall is a sliding leaf of Milchglas in a pine frame (2 × 4 fields, flush pulls, hangers on a rail
    over the east wall), built open and parked north over the wall; in the viewer (sub-model page and house with
    Möbel on, outside the Rundgang) it rolls over the opening and back. Entering and walking west, along the
    right-hand (north) wall: the toilet (40 from the east wall, Taubenblau tiles on the north and east wall), the
    bidet 60 further west (floor-standing, like the toilet), then one walk-in double shower to the west wall
    (2026-12-25; before, two showers with a glass between them), 162 × 90 (no tray: the limestone floor runs
    through), its one glass pane 20 clear of the bidet; two places with a drain each and two equal heads, each fed
    by a riser on the north wall over its drain (2026-12-30; before, one from the west wall), whose top stands free in front of the
    Oberlicht; the strip's walls in limestone slabs to 2 m like
    the Bad Großeltern's, on the north wall (the Waschküche partition) only to 1.70; above it, up to the ceiling,
    the Oberlicht (half a metre high): Milchglas in three fields in a pine lining of the full wall depth, 10 cm
    short of the corners, one mullion on the glass line, one at the shower's middle, so the Bad's window lights the Waschküche; on the
    south (outer) wall west of the window the Waschbecken doppelt 100 under the wood-framed mirror 100 × 85 with
    two Wandlampen, one more left of the window
  - the four WCs (the WC in the Bad Großeltern's southern strip, the Duschbad's, the WC 2,30 and the Gästebad's WC, tiled on its south and east wall only), after
    `input/2026-11-08 input/bad_mallnitz.jpeg`: subway tiles in RAL 5014 Taubenblau about 1.1 m high with a cap
    row, floor-standing toilet with a close-coupled cistern; in the WC 2,30 (next to the
    Waschküche) a Waschbecken einzeln 50 × 40 under a mirror in a black frame, clear of the open
    door leaf
  - OG Flur, exactly midway between the doors to Saschi and the Waschküche: a big **Bauernschrank**
    (2026-11-25, `bauernschrank()`, furniture; it replaced the Waschtisch of #40 with its basin, mirror
    and two Wandlampen): old pine like that Waschtisch (`input/2026-11-15 input/waschtisch.avif`), 1.80
    wide, 60 deep (the Rundgang passes it along the stair rail, 0.33 m clear), 2.05 high: plinth with a moulding,
    corner and middle pilasters, two doors with two raised panels each, iron escutcheons, knobs and
    strap hinges, a cornice stepping out three times; the wall behind plain white plaster
  - Waschküche (rearranged in #136): a table
    0.80 m deep the full width of the back (south) wall, with two stacks of folded clothes; on the
    right wall from the door (west) an open spruce cupboard, 2.0 m high, 1.17 long near the table, continuous shelves
    without dividers, two coarsely woven wicker laundry baskets (stakes and weavers) per shelf; north of it, in the
    NW corner behind the room door (which opens 90°), the washer tower (a dryer stacked on the front loader, 62 × 62,
    front east, 2 mm off both walls); on the east wall the deep ceramic sink of the Briol (`waschbecken-briol.jpeg`: 60 × 45, rim at 85, 30 high,
    hung on the wall, two wall taps with cross handles) on Taubenblau tiles under a mirror 80 × 85 in a 10 cm
    wooden frame with one Wandlampe; the south wall's top half metre is the Bad's Oberlicht, the four
    Wandlampen over the table hang under it (rosettes at 1.515, their top 10 cm under its edge)
- **Annex** (SW corner, flush with the west wall): Elektroraum and Heizung, larch-clad timber walls, flat roof, plank
  door outside, panel door between the rooms.
- **Surroundings:** granite paving on the east (entrance) side with gravel strip and soil beds; gravel along the
  south wall (east as far as the paving), before the EG north door and along the back (west, both doors) that runs out raggedly into the lawn;
  a paved granite path, 1.20 wide and 20 m long, from the back door straight west; ground.
- **Garden layout:** no-grass areas, grass density, clump shape and shrub placements in the
  beds.

### Plan sheets (`export_plans.py`, for the architect)

`python3 code/export_plans.py plans/` writes six A3 sheets at 1:100 as SVG (true scale when
printed at 100 %; ≤ 30 s, each ≤ 2 MB), committed in `plans/` and re-exported after every core
change; the same model always gives byte-identical files.

- **Grundriss EG / OG:** section at 1.80 m (EG) / 1.55 m (OG) above the floor, above every sill
  and below every head. Walls hatched inside one heavy outline, the west larch cladding cut thin,
  the built-ins below the cut in thin lines (kitchen, sanitary, stoves, Speis, cabinets); loose
  furniture left out. Doors with the conventional swing (leaf at 90° and quarter arc); the french doors
  with the same symbol, thinner, two leaves opening inward (#142); a sliding door (the Bad Nadine & Till's)
  as a symbol, not a wall cut: the leaf as parked drawn as a thin rectangle and an arrow along its plane
  to where it stands closed (#143). The stair
  as in the architect's plan in both storeys: all 15 risers, walking line from a circle at the
  bottom step to an arrow up, in EG "15 STG 18.0/25.5". Every room labelled with the architect's
  name and its net area computed from the model (Musikraum and Büro are one room, "Bibliothek";
  the Bad Großeltern is one room, "Bad Großeltern", since #135). Dimension chains on all four sides in the
  architect's style (ticks, cm below 1 m, superscript 5 for half centimetres): openings, walls
  and rooms, overall; on the EG's south side one more chain for the annex (its width and the rest of the house).
- **Ansicht Nord / Ost / Süd / West:** hidden-line elevation of the facade (walls, windows,
  shutters, cladding, roof, balconies, Verschläge, annex, paving, lamps), grey ground band, level marks
  ±0,00, OK FFB OG, eaves and ridge, and the overall width.
- **Title block:** Frechenlehen, sheet name, M 1:100, the model state (hash); scale bar; north
  arrow on the floor plans. The viewer shows the same sheets under Modell › Pläne.

### Blender only (dormant)

Since issue #35 the Blender backend is not run or maintained (faster dev cycles); the scripts
stay and compile in a test (`tests/test_blender_scripts.py`), `frechenlehen.blend` is frozen at
`7805879`, the last full check with the parity test green. Re-enabling: `CLAUDE.md` › Running ›
Blender backend. What the scripts make:

- `build_house.py`: room names on the floors, the plan PNGs as hidden reference planes,
  sun/world/README camera.
- `paint.py`: RAL colours for facade, windows, shutters and stove tiles.
- `garden.py`: meadow grass (Geometry Nodes) and leafy shrubs.
- `windrose.py`: compass rose to the SW.
- **Film** (`film.py`, route in `tour.py`): a walkthrough of about 304 s, 7590 frames at 1280×720,
  25 fps. Slow turns on the spot (`TURN` °/s), pauses (`PAUSE` s) and the camera height
  (`EYE`, 1.60 m above the floor) are one variable each:
  1. orbit outside, enter at the east door, which swings open
  2. EG: Stube round the sofa to the seating corner (turn, pause at the sofa and Ofen), Essen at the end of the table (turn,
     pause), Küche: into the U (south of the table), through the Speistür down the Speis aisle, out through the Küche door, Großeltern: into their Bad (look at the Schrankwand and the west window, then on to the WC and
     the shower, pause at each), then turn at the wall beside the north door,
     back door (turn, pause), Bibliothek back corner (turn, pause at the piano)
  3. up the stairs; OG: peeks into the first room on the right and the Waschküche, Schlafen SE
     back corner (turn, pause at the Kamin), into its Bad through the door to the west wall, turns
     right until its back is to the wall, pauses, walks straight out; peeks into the NE room opposite, the SW room
     and the end Bad, Yoga back corner (turn)
  4. down the stairs, out to the start point, the head turning on the way (at `TURN`, the shorter way) to face the house (#167: no long look into the meadow), pause; the route is closed

### Web viewer (`web/`)

- "Frechenlehen — Vom Strich zum Haus", German UI, desktop browsers. It is live at
  `https://tillg.github.io/frechen_blender/` once `main` carries the viewer and the Pages
  source is set to "GitHub Actions".
- **Offline-App** (e.g. on the iPad): the production build stores itself on the first visit
  (Safari or "Zum Home-Bildschirm", web-app manifest and house icon); a badge at the bottom left
  counts "Offline: n / m", then says "Offline bereit" for 4 s, or "Offline nicht möglich" when a
  file can't be stored. Afterwards house, sub-models, plan sheets, Fotos & Vorlagen and every plan
  version open without network, deep links with their view query included; the film does not. Each
  version is stored once (~43 MB) and kept when a later deploy changes only the live build. A new
  deploy is fetched on the next online load and shows from the load after that, or at once with the
  button "↻ Update laden" at the bottom right of every production page: it asks for a new build; is
  there one, it stores it (the badge counts) and reloads into it, else "Schon aktuell ✓" (offline:
  "Keine Verbindung – später nochmal"). A new build stored in the background while the page is open
  turns it dark: "Update bereit – neu laden". The dev pages store nothing.
- **Plan versions** (house page): the title box under "Vom Strich zum Haus" has the drop-down
  **Version**: Aktuell (the live model, default) and every frozen version as "<date> <name>", e.g.
  "2026-11-25 Nach Vincent & Silvia-Ideen" (the button stays inside the title box: a long name is cut with an
  ellipsis and shown whole as a tooltip, #158). The newest version, 2026-12-02 "Nach Treffen mit Alex", was
  re-frozen on 2026-12-03 and holds the Bad Nadine & Till (#134), Bad Großeltern (#135), Waschküche (#136) and
  the sliding-door and french-door plan symbols (#142, #143). A frozen version shows its own house (3D, Standpunkte,
  Rundgang, Vorlagen markers) and its six plan sheets; the title box is tinted then. Choosing
  reloads the page with `?v=<id>`, the view kept; an unknown id shows Aktuell. Sub-models, Fotos &
  Vorlagen, image textures (desk screens) and the film exist only in their live state. Freezing:
  `just version "<name>"` (committed `code/` and `plans/`, id = today), then commit
  `versionen/`.
- **Navigation panel** at the top right of every page (house and the five sub-models), the same
  place everywhere: three drop-downs that open below and a Reset button (house: plus the sun
  toggle). There is no timeline bar and no Play.
  - **Modell:** Ganzes Haus, Erdgeschoss, 1. Stock (the cutaway: the
    whole house, without roof, only the EG; the ground
    stays), a separator, then the sub-models by storey: under the heading Erdgeschoss Ofen, Schreibtisch,
    Bad Oma & Opa, Küche, Gäste-WC (the Duschbad), Schrank im Büro; under 1. Stock Schrankbett, Gästebad, Bad Nadine & Till. A house entry switches in place, a sub-model entry opens its page; the current one is
    selected.
  - **Pläne** (a group at the end of the Modell drop-down, on every page): the six plan sheets of `plans/`
    (Grundriss EG, Grundriss OG, Ansicht Nord, Ost, Süd, West; `npm run blueprint` copies them to the
    viewer's files). On the house page choosing one shows the sheet over the 3D view on white paper, fitted
    below the toolbar; on a sub-model page it opens `./?plan=<key>`. The wheel zooms at the pointer,
    dragging moves it, "SVG herunterladen" downloads it; Standpunkt is disabled and the 3D view is not drawn
    meanwhile. The URL keeps the sheet (`?plan=eg`, which also opens Ganzes Haus). Another Modell, Reset or a
    route returns to the 3D view.
  - **Ebenen** (drop-down on every page, replaces the former Darstellung; #148,
    [ADR-006](../architecture/adr-006-qvmh-layers-beside-stages.md)): one row per layer with its current look;
    a row opens its looks inline (an accordion, so it works on a phone): Aus, Skizze, Massenmodell, Detail
    (Wasser: Aus, Ein). The menu stays open after a choice; Escape or a click outside closes it.
  - **Standpunkt:** named camera poses in groups. House: Außen (Von Südosten = the README view and
    the standard, Südwesten, Nordosten, Nordwesten), Übersicht (Von oben, Schräg von Südosten; EG
    and 1. Stock), Erdgeschoss (Stube, Küche, Speis, Bibliothek - Ecke hinten rechts, Bibliothek -
    Klavierspieler, Oma & Opa) and 1. Stock (Nadine & Till, Waschküche, Saschi, Bichlach, Jugend,
    Yoga, Bad Nadine & Till: in the door towards the double shower, Flur oben - Bauernschrank: across the
    Flur at the Bauernschrank, Gästebad: just inside the door, tub ahead, shower and WC left, basin right),
    each inside group at eye height (1.6 m) in the room, except Klavierspieler: seated on
    the piano bench (eye 1.25 m), looking over the keys and the piano into the room; listed in
    Ganzes Haus and its own storey; every inside Standpunkt looks at a point inside its room, not into a wall
    (#151: "Bibliothek - Ecke hinten rechts" looks across the room). Sub-models list their own views (Schräg, Von oben, …). A group Routen (Ganzes Haus only) lists "Um und durch das Haus" and "Durch die
    Stube & Küche". After the user moves the camera the drop-down shows "Eigene Ansicht".
  - **Reset:** forgets the entry's saved view; every layer at its default look (house: Haus and Einbauten
    Skizze, Möbel and Wasser Aus; sub-model: all Skizze, Wasser Aus, Maße An), Licht Tag, the entry's
    standard Standpunkt.
  - **Each model entry remembers** its layer looks and camera in the browser (`localStorage`), so
    reopening shows the same view; a bare house URL opens the last-used house entry. A URL with a
    view (`?cam=…`) wins over the stored one. A malformed view in a URL (cam/at not three numbers,
    fov outside 10…90) is ignored, never shown and never stored.
- **Layers and looks** (house and the nine sub-model pages). Each layer has one look at a time: **Aus**,
  **Skizze** (hidden-line ink on paper), **Massenmodell** (clay with soft sun shadows, ink lines on the house),
  **Detail** (procedural materials after `MAT_DEF`); a look switches at once and layers differ in one frame
  (Haus Skizze with Möbel Detail). The page opens in the defaults (house: Haus and Einbauten Skizze, Möbel
  and Wasser Aus; sub-model: every layer Skizze) unless a view is saved. The list comes from the glTF
  (`scene.extras.layers`; `LAYERS` in the core): **Haus** (shell), **Einbauten** (the fixed interiors: sanitary,
  kitchen, stoves, Speis, Garderobe, the Tafel, built-in cupboards, the Wandlampen), **Möbel** (exactly
  `FURNITURE`: loose furnishings, the wood mirrors and the Bad Großeltern's Schrankwand included; both
  dining-table variants follow it; the cutaway still applies: Erdgeschoss hides the OG furniture) and
  **Wasser** (a blue dot at each of the 20 drains over everything: no depth test, no shadow, no ink, no click;
  only the topmost shown storey's dots, Erdgeschoss hides the OG's; Aus / Ein). The surroundings and the
  garden belong to no layer: they follow the Haus look (Skizze circles, no grass; Massenmodell clay blobs;
  Detail grass and leaves; Haus Aus hides the garden). Behaviours that were "Eingerichtet" act while Möbel is
  not Aus (doors swing, the table swaps, room dimensions place around furniture; not in the Rundgang).
  Fires burn while Einbauten is Detail. The URL carries `ebenen=<layer>.<look>,…` for the looks that differ
  from their default only (`aus` for Aus) and the saved view keeps it. **Old links are not read** (`p=`,
  `haus=`, `einbauten=`, `moebel=`, `wasser=`, `look=` open the defaults). A plan version without layer data
  falls back (Haus, plus Möbel when nodes are furniture); one without drains has Wasser disabled.
- **Windows and doors on a click** (house viewer, 2026-12-27). A click (no drag) on a window sash, french or terrace door
  leaf, inner door leaf, the entrance or an annex door turns it to its other state in 1.2 s, in every look and with its ink lines; all leaves
  of an opening move together. Windows and glazed doors open 90° into the room, the annex's outside door outwards. A click through an
  open window shuts it. The doors that move on their own (back hall, Büro, Gästebad, sliding) obey too, also with Möbel
  off, and then stay. Not in a Rundgang, which puts everything back as built; not kept in the URL. Fixed: the gable
  glazing and the Oberlicht. Shutters, cabinets and the sub-model pages take no click.
- **Sub-model pages' layers.** Skizze is the former Drahtmodell (see-through surfaces, edge lines, floor grid,
  wall planes as lines), Massenmodell the former Masse (clay, no ink), Detail the former Gerendert (real
  materials, floor, solid wall planes; the cutaway culls the walls of drawn-solid objects, as before). The
  menu lists the layers present among the page's objects (`sub_layers()`; Wasser only where the page has
  drains). Grid, floor and plane walls follow the Haus look (every page's floor is Haus, the Ofen's since #176;
  Aus hides them); the Ofen's fire follows Einbauten Detail. The dimension lines have their own switch
  **Maße** (Aus | An, default An, `dim=0` in the URL when Aus), independent of the layers.
- **Orbit** with the mouse (drag, scroll) around an outside Standpunkt. At an inside Standpunkt
  the mouse looks around in place instead (no orbit, zoom or pan).
- **Sun toggle (Licht):** Tag or Abend (dusk sky, low sun, the Wandlampen's shades glow and the lights
  nearest the camera are lit: 6 inside, 2 outside lamps, inside the house the own storey first), enabled
  while Haus is Detail; only this switch makes dusk.
- **Rundgang** (a route chosen in the Standpunkt drop-down): plays the route live from the camera
  keys in the `.glb`, at 0.75× the film speed, with every layer at Detail (Wasser unchanged), Abend, the whole
  house and the entrance door open. "Um und durch das Haus" is the film's route; "Durch die Stube & Küche" is a
  shorter one. Play/pause, a scrubber (the one bar left on the page), "Endlos" (loop; every route
  ends where it starts) and "Beenden", which closes the door and restores the previous camera and
  every layer look and the Licht choice the route started from (each unless the user changed it during the route). Choosing
  another Standpunkt or Modell ends the route. While paused, the user looks around with the
  mouse; the page draws at most 30 frames per second. A playing route is neither saved nor
  written to the URL.
- **The view lives in the URL** (and in the saved view), written as it changes: house `?cam=x,y,z&at=x,y,z&ebenen=…&cut=…`
  (model coordinates; optional `&fov=…`, vertical field of view in degrees, default 28, `&sun=1`, Abend
  set with the light switch (written only then), and `&hires=on`, full quality), sub-model
  pages `?cam=…&at=…&ebenen=…&dim=0` (`ebenen=<layer>.<look>,…` only for looks that differ from the default;
  `dim=0` only when Maße is off). A reload or a shared link opens the same view.
- **Light on the GPU:** a frame is drawn only when something changes (camera, a layer look, cutaway,
  sun, window size); a burning fire in view is redrawn at most 30 times a second. In fast mode
  (the default, Rundgang included) the pixel ratio is capped at 1.5, only the light pool lights
  the dusk, and the meadow grass is not drawn while the camera is inside the main house; the
  dusk lighting is compiled once at load, so the first dusk doesn't stall. `?hires=on` (the
  film capture, `tmp/threejs_film.mjs`, always sets it) switches all of these shortcuts off.
- **Maße** (house viewer toolbar switch, Aus | An beside Licht; off by default, `dim=1` in the URL, global for all
  house entries, read at page load): every PLAN_ROOMS room shows its width (E-W) and depth (N-S) as dimension lines
  3 cm over the floor, wall face to wall face through the room's label point at the plan sheets' room-cut height
  (a passage open to the ceiling runs to the next wall), the number in cm without unit; plus the extra lines of
  `ROOM_DIMS_EXTRA` (the Essen: Speis wall to the Stube wall, 306.7). Each line is drawn
  solid and depth-tested plus faint on top, so it stays readable under furniture; a label shows only where its
  point is visible (not through walls, glazing or the roof), at 10 … 90 % along its line (raised 2.2 m when no
  floor point is visible); lines follow the cutaway. None in a route, with `hires=on` or on plan sheets; a plan
  version without room dimensions disables the switch.
- **Fotos & Vorlagen** (`vorlagen.html`): every raster image of `input/` the model was built after, each photo
  once (a repeat of a shown one, another size of the same photo, is listed in `vorlagen.DOPPELT`, not shown),
  sorted into eleven Bereiche (Stube, Küche & Essen, Garderobe & Gäste-WC (anchor in the Flur at the Garderobe), Haupteingang & Windfang,
  Bibliothek & Büro, Bad Oma & Opa, Gästebad, Schlafzimmer Nadine & Till (marker over its small desk), Außen & Garten, Ganzes Haus = elements found all over the house,
  Pläne); without `?b=` an index (cover picture and count per Bereich), with `?b=<key>` the
  Bereich's pictures with German captions, a click opens the copy (≤ 1600 px). Every page links the
  3D house, the index and every Bereich; the house page links the index under its title ("Fotos &
  Vorlagen"). In the house, every Bereich but Pläne has a marker "Fotos: <Bereich>" at its anchor
  (Ganzes Haus in the OG Flur, Außen & Garten before the terrace): shown from inside on its storey
  within 8 m, from above when Erdgeschoss / 1. Stock opens its storey, Außen from outside within
  15 m; never when a wall object lies between camera and anchor, in a route, with `?hires=on` or on a
  plan sheet. A click opens the Bereich's page in a new tab (in the home-screen app in the same
  window, inside its offline store).
  The toolbar switch "Fotos" (Aus | An, beside Maße; on by default, `fotos=0` in the URL only when
  off, global like Maße; disabled in a plan version without anchors) hides all markers.
- Local: `cd web && npm install && npm run dev` (one server, port 5377). The `.glb` is regenerated
  from the core first, and again whenever a `code/*.py` file is saved; then open pages reload at
  the same view.

### Checks and Show (development)

- **Two check tiers**, run and timed by `scripts/check.sh` (log `tmp/check-<ts>.log`, a table of
  seconds per part, non-zero exit on any failure):
  - `quick` — `pytest -m "not slow"` and Vitest, about 15 s (warns above 60 s); after every
    change, together with the change's own new test run alone.
  - `full` — all pytest incl. the `slow` plan-sheet tests, `npm test`, all Playwright
    projects, about 6–7 min; once at the end of a change, at archive, on request.
- Python tests run in a repo-local `.venv` (`requirements-dev.txt`).
- The Playwright `@eye` test (stills along the Rundgang, for a human to look at) is not in the
  default run: `npx playwright test --grep @eye`.
- **Show**: `.venv/bin/python code/show.py <object…>` opens the user's browser on the dev server
  at a view URL that frames the named objects (prefix match) — outside objects from the nearest
  facade, 20° up, whole house; inside objects from the SE diagonal, 55° up, with the storeys above
  cut away; sub-model pages (`--page ofen|desk|bad|kueche|gaeste_wc|regal|schrankbett|gaestebad|elternbad`) from the SE (Küche from the open south, Gäste-WC from the back hall in the north, Schrank im Büro from the room in the west, Schrankbett from the room in the north, Gästebad and Bad Nadine & Till from above), 30° up, every layer in Detail (`ebenen=haus.detail,einbauten.detail,moebel.detail`). Options:
  `--from n|e|s|w|top`, `--at x,y,z`, `--p 0…4` (house only: a command-line shorthand for the layer presets written as `ebenen=`: Skizze, Massenmodell, Detail, + Abend, + Möbel; default 4 = all Detail + Möbel + Abend), `--print` (only print the URL). It
  refuses (exit 2) when the server on 5377 runs from another clone.
- `cd web && node shot.js '<url>' <png>`: one headless 1280×720 screenshot of a view URL after the
  page is ready (on the desk page also its two screen images), so the agent looks before the
  link goes to the user.

## User journeys

```mermaid
sequenceDiagram
    actor Owner
    participant Agent as Claude
    participant W as Viewer
    Owner->>Agent: "the balcony should look like this photo"
    Agent->>Agent: edit code/house_core.py, own test + check.sh quick
    Agent->>W: show.py → view URL, shot.js → tmp/web/*.png
    Agent->>Agent: look at the screenshot, iterate
    Agent->>Owner: browser tab at the change (show.py)
    Agent->>Agent: export_plans.py → plans/, check.sh full
    Agent->>Owner: links, screenshots / README views / new film
```

```mermaid
sequenceDiagram
    actor Visitor
    participant P as GitHub Pages
    participant V as Viewer
    Visitor->>P: open the link
    P-->>V: index.html, JS, frechenlehen.glb
    V-->>Visitor: Haus and Einbauten in Skizze
    Visitor->>V: choose a look per layer in Ebenen (Aus, Skizze, Massenmodell, Detail)
    V-->>Visitor: each layer in its look at once, e.g. Haus Skizze with Möbel Detail
    Visitor->>V: orbit, Modell "Erdgeschoss", Standpunkt "Bibliothek - Ecke hinten rechts", a route, light switch
```

## Inputs and outputs

| In | Out |
|---|---|
| `input/*.pdf`, `grundriss_*.png` (plans) | `frechenlehen.blend` (frozen at `7805879`, Blender dormant) |
| `input/*.png/jpg` detail photos, named after their component | the Rundgang film on YouTube (unlisted, linked from the README; not in the repo) |
| | `plans/*.svg` plan sheets for the architect (committed) |
| `input/farben_*.png` colour references | `docs/images/ansicht_*.png` (README views) |
| | `tmp/web/*.png` viewer screenshots, `tmp/check-*.log` check logs |
| | `web/public/frechenlehen.glb`, `web/public/vorlagen.json`, `web/public/v/<id>/` + `versionen.json` (generated), `web/dist/` → GitHub Pages |
| committed `code/` + `plans/` at a freeze | `versionen/<id>.tar.gz` + `versionen/versionen.json` (plan versions, committed) |
| every raster image in `input/` (the Vorlagen) | `web/public/vorlagen/<Bereich>/*.jpg` downsized copies (committed) |

## States and transitions

The model has no runtime state. In Blender (dormant) the one animated part is the entrance door
(`EG_Haustuer`), which `film.py` rotates 90° around its pivot during the film. In the viewer,
the back hall's three doors, the Büro door, the Gästebad door (random wait 4–6 s) and the Bad Nadine & Till's sliding door (and the Bad Großeltern's two sliding leaves, #135) move on their own clocks (each one at its
built or its other state, or on the way); otherwise the state is the model entry (cutaway all / noroof / eg or a sub-model), the look of each layer
(`ebenen=`; Aus / Skizze / Massenmodell / Detail, Wasser Aus / Ein), on a sub-model page the switch Maße, the Standpunkt (or Eigene Ansicht), the Licht
choice (Tag / Abend, saved with the entry's view), the saved view per entry, the Rundgang
(off / playing / paused, its time and the loop flag; `body.dataset.tour`) and the `hires` mode
(fixed per page load) and the plan version shown (`?v=`, fixed per page load).

## Permissions and visibility

No accounts. The repo is public on GitHub (raw MP4 link in `docs/autonomous-decisions.md`).
The viewer page is public and may be indexed. It names the rooms (the Standpunkte). The `window.__fl` test
hook exists only in dev and test builds.

## Edge cases and known limitations

- The viewer is desktop-only, has no free first-person walk (only the fixed routes and the
  inside Standpunkte), and shows no windrose or reference plans.
- The garden in the viewer is like Blender's, not identical: 25 % grass density, within 30 m,
  grass where the windrose would be.
- Headless e2e tests run the WebGL2 fallback; the WebGPU path is checked by hand.
- `show.py` frames turned objects (front door, screen panes) in their unturned pose, and cuts the
  storeys for an inside object by the height of its box centre, not by its collection.
- Versions start 2026-11-25; earlier states cannot be shown (the viewer cannot read their `.glb`).
  One freeze per day with `just version` (another id only via `versionen.py freeze --id`).
- `film.py` adds new `Innenlicht_*` lights with rising suffixes on each run (cosmetic).
- Plan accuracy is about ±5 cm. The stair is longer than drawn ("Treppe wird verschoben").
