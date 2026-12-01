---
feature: 66-bad-umgestellt-kueche-u
title: "Architecture: Bad Oma & Opa umgestellt, Küche als U, Speistür wieder Ost"
status: applied
order: 3
created: 2026-12-01
edited: 2026-12-01
---
# Architecture: Bad Oma & Opa umgestellt, Küche als U, Speistür wieder Ost

## Approach

All facts in the core (ADR-001-XEWL); both backends and the viewer only follow.

- `bad.py`: the front wall becomes an `hc.interior()` wall over the room's width with one door
  `(DA, DB, +1, "b", False)` (opening 86, hinged east, 90° north); the sliding leaf, its rail and `SLIDE` entry go.
  Shower west (`hc.shower` head on the south wall, limestone on the west wall around the WC window, on the south wall
  and the front wall's south face to the glass), toilet + `wainscot` (sides south, east) east; basin, `wood_mirror`
  80 × 85 and two `hc.wandlampe` on the front wall's north face (as `gaestebad.py`); a Schrank and a Kommode (new small
  builders in `bad.py`, `<c>_Moebel`, furniture) on the north wall. `WESTFENSTER` 148.5 (south edge kept). Lamp 29
  leaves `WANDLAMPEN_EG`, lamp 30 moves to the toilet's axis.
- `kueche.py`: the Westzeile's carcass and granite run to the drywall; a north leg (carcass, three placeholder door
  fronts facing south, granite) from the west wall to `SUED_END`; dimension lines updated.
- `house_core.py`: `speis()` / `vorrat()` back to shelves along x (y bands `SPEIS_REGALE`); `speis_essen()` builds the
  drywall closed, no `speistuer()`, no Bauernschrank; the Speis/Küche wall `interior()` gets the door
  `(4.349, 5.249, 1, "a")`; table and chairs centred on the U axis, 20 cm east; `WANDLAMPEN_EG` gets the 13 kitchen /
  Essen lamps, loses 8, 14, 29. `BAUERNSCHRANK_EG`, `SPEISTUER`, `SPEIS_LW`, `speistuer()` are orphaned and removed.

```mermaid
flowchart LR
    B[bad.py: niche swapped, front wall + door, basin/mirror/lamps, Schrank, Kommode] --> HC[house_core.build_eg]
    K[kueche.py: U] --> HC
    HC --> S[speis / vorrat / speis_essen: shelves along x, drywall closed, east door]
    HC --> L[WANDLAMPEN_EG, table, chairs]
    HC --> BP[Blueprint] --> G[export_gltf] --> W[viewer: house, bad.html, kueche.html]
    BP --> P[export_plans: eg.svg, west.svg]
```

## Impact

- **Build scripts**: `bad.py` (constants `WESTFENSTER`, `BX`/`MW`…, new door, no `SLIDE`/sliding `LEAVES`; a door
  in `LEAVES`/`DOORS`), `kueche.py` (U), `house_core.py` (`speis`, `vorrat`, `speis_essen`, `SPEIS_REGALE`,
  `TROCKENWAND` closed, Speis/Küche door, table, chairs, `WANDLAMPEN_EG`; removed `SPEISTUER`, `SPEIS_LW`,
  `speistuer()`, `BAUERNSCHRANK_EG`); `OPENINGS` (west window), `SLIDE` loses `EG_Schiebetuer`, `EG_Speistuer`.
- **Materials**: none new.
- **Garden / film**: none; `ROUTE` unchanged unless `tests/test_tour.py` finds a clash with the moved table, lamps or
  Speis door.
- **Web viewer**: no module change; e2e specs that pin the removed sliding leaves (`bad.spec.js`, slide tests) are
  rewritten to the new fact.
- **Render / output**: plan sheets re-exported; no film re-render in this change.

## Key decisions

| Decision | Alternatives considered | Why |
|---|---|---|
| Bad front wall via `hc.interior()` with a door | own boxes + `panel_door()` | the house's standard: lining, architraves, levers, `LEAVES`, `DOORS` (plan symbol) for free |
| Shower head on the south wall | east-side glass wall, west wall | the WC window sits on the west wall where the head was (`HY`), as in the Gästebad |
| Limestone left free round the WC window | cladding over it | the window stays usable (user: "ok" for it in the shower) |
| Placeholder doors in the north leg | drawers, appliances | the user: "Platzhalter erstmal, untere Schränke" |
| Lamps per wall at (k + ½)/n of the run | other spacing | the user: "gleichmäßig verteilen" |
| Schrank: pine carcass, one door with two raised panels, a knob; Kommode: pine, three drawers with two knobs each (new `schrank()`, `kommode()` in `bad.py`) | `hc.bauernschrank()` scaled to 60 wide | the farmhouse wardrobe's middle pilaster and two doors leave 17 cm leaves at 60 wide |
| The Heizraum wall's inner two lamps 13 cm beside the cooktop (y 1.50, 2.53), the outer two evenly spaced | all four evenly (two would hang with their edge over the cooktop) | the user, asked 2026-12-01: "vom Kochfeld weg" |
| Rundgang (`ROUTE`, `STUBE_KUECHE`) and Standpunkte Küche / Speis re-routed: north of the table into the U, the Speis seen from the old Küche through its east door, the Bad entered north of the niche door's leaf, a pause on the north wall and one through the door into the niche; goldens regenerated | keep the old route | the old one looked through the closed drywall and walked through the open Bad door's leaf |
| `sliding_pulls()` removed (orphaned); `SLIDE` / `Blueprint.slide` / `slides.js` kept, now empty for the house | remove the slide machinery | older plan versions (`versionen/`) still carry sliding leaves the viewer must animate |

No ADR needed.

## Integration points

`hc.interior`, `hc.shower`, `hc.limestone`, `hc.wainscot`, `hc.waschbecken`, `hc.wood_mirror`, `hc.wandlampe`,
`hc.mallnitz_front`; tests in `tests/test_core.py` (Bad, Küche, Speis, table, lamps), `tests/test_gltf.py`,
`tests/test_plans.py`, `tests/test_tour.py`; `web/e2e/bad.spec.js` and the slide/swing specs. ADR-001-XEWL (one
core).
