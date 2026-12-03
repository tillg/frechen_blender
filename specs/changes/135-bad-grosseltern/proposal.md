---
feature: 135-bad-grosseltern
title: "Proposal: Bad der Großeltern umgestaltet"
status: proposed
order: 1
created: 2026-12-03
edited: 2026-12-03
---
# Proposal: Bad der Großeltern umgestaltet

## What

The EG Bad Großeltern (code/bad.py) is rebuilt after the issue's sketch (issue #135, the sketch in the issue):

- The 12 cm wall between WC / shower and the room is gone; the room is one.
- The west window is 25 % narrower from its south end (111.4 wide, north edge kept).
- The basin becomes a Waschbecken doppelt on the west wall, partly south of the window, partly in front of it.
- The north window is gone (wall closed, no shutters, no cross boards).
- A Schrankwand replaces Schrank and Kommode along the whole north wall.

Out: the east opening to the bedroom (asked for separately, "Schieb" in the sketch).

## Decisions (nobody to ask)

- Stone floor, shower and WC depth, tile run: to `NICHE` 1.42 (where the wall's north face stood), so no gap under the old
  wall; the shower becomes 90 x 142, the entry 67.
- Doppelwaschbecken 120 (no 15 cm reveal rule in the EG), south end at house y 10.10, so 56 cm south of the window and
  64 cm in front of it; sill stays 0.75 (the basin stands in front of the glass, as agreed in v3).
- Mirror 50 x 85 over the southern mixer on the wall piece south of the window, two Wandlampen over it.
- Schrankwand 172.5 x 60 x 2.385 (15 mm under the ceiling, as the Küche's tall cabinets), two bays of two doors.
- "WC Großeltern" leaves `PLAN_ROOMS` (one region now): the room is "Bad Großeltern".
- rnd: `build_eg()` burns the north window's draw; diffed every object against the old build.

## Expected outcome

Tests in tests/test_core.py (Bad layout, windows, lamps), plan sheets re-exported, `check.sh quick` green, rnd of all
other parts unchanged, Rundgang unchanged (clearance green).
