---
feature: 68-bemassung
title: "Architecture: Bemaßung der Räume"
status: applied
order: 3
created: 2026-12-01
edited: 2026-12-01
---
# Architecture: Bemaßung der Räume

## Approach

The core computes the lines (ADR-001-XEWL): the part of `export_plans.py` that decides what a room
section sees (`is_wall`, `plan_objects`, `slice_faces`, the cut heights, the candidate parts of
`room_regions`) moves into `house_core.py` and `export_plans.py` uses it from there, so plan sheets
and dimensions share one definition. `room_dims()` slices those parts at the room cut, closes
exterior openings that reach higher (as `room_regions` does) and casts a ray along ±x and ±y from
each label point to the nearest cut face. `build()` fills `Blueprint.room_dims` (house only), the
glTF writer puts it in `scene.extras.room_dims`. The viewer draws it (`dimlines.js`, drawing shared
with `submodel.js`) behind a generic switch (`viewstate.js` FLAGS, toolbar `flags`; `main.js` `features` table, one `{available, update, hide}` per flag).

```mermaid
flowchart LR
    PLAN_ROOMS --> RD[house_core.room_dims]
    EP[is_wall, slice_faces, ROOM_CUT in core] --> RD
    EP --> PL[export_plans.py]
    RD --> BP[Blueprint.room_dims] --> GL[export_gltf: extras.room_dims]
    GL --> V[viewer: dimlines.js + switch Maße, URL dim=1]
```

## Impact

- **Build scripts:** `house_core`: `slice_faces`, `is_wall`, `plan_objects`, `room_parts`, `ROOM_CUT`,
  `FLOOR`, `CEIL` moved/added, `room_dims()`, `Blueprint.room_dims`. No `GEO`/`PARTS` change, no
  draw from the global random stream; `export_plans.py` delegates (sheets byte-identical).
- **Materials:** none.
- **Garden / film:** none (dims are not drawn with `hires=on`, in routes or on plan sheets).
- **Web viewer:** new `dimlines.js` (line + ticks + label, shared with `submodel.js`), `viewstate.js`
  (generic on/off flags), `toolbar.js`/`ui.js` (flag switches), `main.js` (state, URL, drawing,
  occlusion), `ui.css`; old versions: switch disabled.
- **Render / output:** none; no re-render. `export_gltf.py`: new scene extra `room_dims` (house only).

## Key decisions

| Decision | Alternatives considered | Why |
|---|---|---|
| Measure with rays on the section segments of the plan's wall and ceiling-high parts | bounding boxes of wall Parts | non-box wall parts, L-shaped rooms; the lines are true where drawn |
| Share the plan's definitions by moving them into the core | a second copy in the new code | "no third derivation" |
| Line `z` = floor + 3 cm | floor + 1 cm | the floor coverings end at 1.8 cm: 1 cm lies inside them |
| Each line drawn twice: solid and depth-tested, and faint (30 %) without depth test; a dimension shows only when its label point is visible (ray against walls, ceilings, roof, glazing) | one pass without depth test; depth-tested only | the solid line is hidden by walls as the floor is; the faint one keeps it readable under furniture |
| The switch is global, not part of an entry's saved view: read at page load only | per entry like the light (`sun`) | "regardless of the mode": changing the Modell entry never flips it |
| Room dimensions of the Anbau show when the OG is open | hide them | they are really visible from above (no OG over the Anbau) |
| Label placement: candidates 10 … 90 % along the line, nearest the preferred 30 % (E-W) / 70 % (N-S) first, the first one whose point is visible; the room's second label prefers one 40 px from the first; none visible on the floor: the same candidates raised 2.2 m (`RAISED_BY`) | the middle only | the middle of the line is often behind the near wall in an oblique top view, and the two labels of a room would meet at the crossing; a small bath seen over its near wall has no visible floor at all |
| `dim=1` is a view key in the URL and in each entry's saved view (written like `sun`), but read at page load only | restored per entry like `sun` | global in effect: see the decision above |
| Occlusion by a baked-triangle test (`occlusion.js`), not three.js' Raycaster; the occluders are named by the core (`room_dims_occluders`); a swinging door is tested by the Raycaster | Raycaster against the named meshes | measured 80 … 600 ms per placement with the Raycaster, 0.7 … 2 ms baked; the search runs only when the camera, stage, cutaway, switch or window changed, or a door moves |
| Section helpers `axis_box`, `opening_closures`, `room_parts` in the core, used by `room_regions` and `room_dims` | each keeps its own copy | one definition of a room's walls; the plan sheets stay byte-identical |

## Integration points

`export_plans.py` (`is_wall`, `room_regions`), `export_gltf.py`, `web/src/{main,ui,toolbar,viewstate,
markers,submodel,versions}.js`, `web/e2e/versions.spec.js`. ADR-001-XEWL, ADR-005-JXWL (old versions
must keep loading: `room_dims` read with a default).
