---
feature: 65-kueche-ins-eck
title: "Architecture: Küche ins Eck Heizraum/Terrasse"
status: applied
order: 3
created: 2026-11-30
edited: 2026-11-30
---
# Architecture: Küche ins Eck Heizraum/Terrasse

## Approach

All facts in the core (ADR-001-XEWL). `kueche.py` is rewritten for the L; `KUECHE_AT` becomes the Essen's
inner SW corner (2.772, 0.415), the sub-model lies at x, y >= 0. `house_core.py` gets the Speis changes
(`speis()`, `vorrat()` for shelves along y, `speis_essen()`: drywall with the opening, the sliding leaf
`EG_Speistuer` after `bad.py`'s pattern: `six_panel_leaf`, `sliding_pulls`, `SLIDE`, `LEAVES`, a rail), the
Bauernschrank at `BAUERNSCHRANK_EG` on the east wall (`face=-1`), the table shift, the lamp entries, and
takes over the Besenschrank (`besenschrank()`, in `EG_Moebel`) and the Abzug box from `kueche.py`.
`ofen.wamsler()` is orphaned and removed.

```mermaid
flowchart LR
    K[kueche.py: L in SW corner] --> HC[house_core.build_eg]
    HC --> S[speis / vorrat / speis_essen + EG_Speistuer]
    HC --> B[Bauernschrank east wall, Besenschrank, Abzug]
    HC --> BP[Blueprint] --> G[export_gltf: house + kueche.glb] --> W[web: main.js, kueche.js]
    BP --> P[export_plans: eg.svg]
    T[tour.py routes/spots] --> G
```

## Impact

- **Build scripts**: `kueche.py` (new constants, `kueche_neu`), `house_core.py` (`speis`, `vorrat`,
  `speis_essen`, `TROCKENWAND`, `BAUERNSCHRANK_EG`, lamps 8/13/14, table, `besenschrank`, Abzug,
  `ROOM_NAMES`/`PLAN_ROOMS` Küche anchor), `ofen.py` (`wamsler` removed). Registries: `SLIDE` and `LEAVES` +1
  (Speis leaf), `FIRES` -1 (Wamsler), `GEO` objects `EG_Herd`, `EG_Speis_Rueckwand` gone, `EG_Speistuer` new.
- **Materials**: none new.
- **Garden / film**: `ROUTE` and `STUBE_KUECHE` retargeted (Speis aisle now from the Essen), Standpunkte
  Küche and Speis; goldens regenerated; film stale (not re-rendered).
- **Web viewer**: `kueche.js` (views, walls, grid, sun, colours), `web/e2e/kueche.spec.js` (dims); the house
  viewer animates the new slide like the Bad's.
- **Render / output**: plan sheets regenerated; no Blender (dormant).

## Key decisions

| Decision | Alternatives considered | Why |
|---|---|---|
| Speis south wall: the drywall thickened to y 3.73 (one plain wall with the opening), B's board back gone | keep board back + drywall | B is gone; the back only backed it |
| Opening 80, leaf 82, parks west 2.4 cm off the Heizraum wall | 85 as first drawn | 85 does not fit the 81 cm wall piece west of a centred door |
| Speis leaf in `SLIDE` (animated like the Bad's) | static leaf | `LEAVES` without door record must be a slide (`test_every_opened_leaf_has_a_door_record`) |
| Besenschrank → furniture in `EG_Moebel`, built in `house_core` | stay in `EG_Kueche` | user: "gehört zur Einrichtung"; it is no longer part of the kitchen |
| Abzug box → `house_core` (`EG_Waende`) | stay in `kueche.py` | it is a wall of the old Küche, far from the new L |
| Lamp 8 at y 3.066 (wall piece Stube passage .. Bauernschrank) | over the Schrank | as drawn and agreed |
| Küche room label at the new L | stay in the NE | the label names where the kitchen is |

No ADR needed.

## Integration points

ADR-001-XEWL (facts in the core), ADR-005-JXWL (frozen plan versions keep loading). Tests rewritten to the
new facts (old ones pin the removed layout): `test_kueche_submodel`, `test_speis_v6`, `test_speis_essen`,
`test_speis_trockenwand`, `test_speis_shelves_stocked`, `test_one_eg_layout`, the Wamsler tests (→ one "gone"
test), `test_kueche_muldenluefter`, `test_kueche_hood_sink_tap_and_wamsler_in_steel`,
`test_kueche_without_wall_cabinets_and_sealed_against_the_herd`, `test_kueche_and_speis_fronts_after_mallnitz`,
`test_esstisch_after_tisch_briol`, `test_wandlampen_eg_placements`, `test_eg_lamps_clear`, the slide asserts,
`test_fires_are_recorded_where_the_stoves_burn`, `test_kueche_export`, `test_kueche_page`, tour clearance
tests, `kueche.spec.js`.
