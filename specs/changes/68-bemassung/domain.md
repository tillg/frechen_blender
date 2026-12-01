---
feature: 68-bemassung
title: "Domain: Bemaßung der Räume"
status: applied
order: 2
created: 2026-12-01
edited: 2026-12-01
---
# Domain: Bemaßung der Räume

## Concepts

**Raummaß** (room dimension): for a `PLAN_ROOMS` room the two clear distances, E-W and N-S, along the
two axes through the room's label point, from wall face to wall face at the room-cut height just
under the ceiling (door lintels close, full-height passages do not: an open Flur is as long as its
open region, the same rule as the plan sheets' room regions). Each line is drawn where it is
measured. The same name as in the sub-models: Raumbreite (x), Raumtiefe (y).

**Schalter** (switch): an on/off toolbar control whose state lives in the URL as `<key>=1`; "Maße"
(`dim`) is the first.

```mermaid
erDiagram
    PLAN_ROOMS ||--|| ROOM_DIMS : "two lines per room"
    ROOM_DIMS }o--|| WALL_PART : "ends on wall faces"
```

## Vocabulary

| Term | Meaning |
|---|---|
| `room_dims` | Blueprint field: `(storey, p0, p1, text)` per line, two per room in `PLAN_ROOMS` order (x, then y) |
| Maße | the viewer switch for them (`dim=1`) |
