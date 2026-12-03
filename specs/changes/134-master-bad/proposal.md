---
feature: 134-master-bad
title: "Proposal: Master-Bad umgeplant"
status: proposed
order: 1
created: 2026-12-03
edited: 2026-12-03
---
# Proposal: Master-Bad umgeplant

## What

The OG Bad Nadine & Till (code/elternbad.py) is rearranged (issue #134). Entering by the east door and walking west,
along the right-hand (north) wall from the door: toilet, bidet, shower 1, glass pane, shower 2 in the NW corner. A
Waschbecken doppelt with mirror and two lamps on the south (outer) wall, west of the window. The hinged door becomes a
sliding leaf of frosted glass in a pine frame (after the Windfang doors), parked north when open, own object with `SLIDE`.

## Why

The family wants this order of fixtures; the SW shower and the basin on the east wall go.

## Scope

- In: elternbad.py (room, door, dims), a `bidet()` next to `toilet()` in house_core, build_og door, tests, plans, README,
  CLAUDE.md, Rundgang if its clearance fails.
- Out: viewer code (SLIDE is supported by slides.js / submodel.js / main.js), other rooms.

## Decisions (nobody to ask)

- "Right" = north wall. WC axis 40 cm from the east wall, bidet 60 cm west of it, shower 1 / shower 2 split the strip
  to the west wall in two equal widths, 90 deep, panes on the mullions of the Oberlicht (moved to the two glass lines).
- Shower 1 gets a ceiling rain head (north wall stays free above 1.70).
- Doppelwaschbecken 100 wide (keeps the 15 cm clearance to the window reveal the old tests demand), mirror 100 x 85.
- Door leaf built open (parked north), so the Rundgang walks through; SLIDE closes it. No swing symbol in the plans.

## Expected outcome

Tests in tests/test_core.py (elternbad layout, bidet, sliding door), plan sheets re-exported, `check.sh quick` green,
rnd of all other parts unchanged.
