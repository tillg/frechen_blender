---
feature: 136-waschkueche
title: "Proposal: Waschküche umgestellt"
status: proposed
order: 1
created: 2026-12-03
edited: 2026-12-03
---
# Proposal: Waschküche umgestellt

## What

After the issue's sketch (#136, the sketch in the issue):

- The basket cupboard on the west wall is half as long and stays near the table (y 3.612 .. 4.781).
- The washer + dryer tower moves from the east wall to the NW corner behind the room door (west wall, front east).

The Briol sink stays on the east wall.

## Decisions (nobody to ask)

- Cupboard 1.169 long, same depth; 2 baskets per shelf (52 wide, 3 cm gaps) instead of 3.
- Tower x 5.592 .. 6.21, y 5.44 .. 6.058 (62 x 62 as before, 2 mm off the walls); `machine()` gets `face` (1 = front east).
- No lamp on the west or north wall of the room: none moves.
- Standpunkt Waschküche retargeted to (5.9, 4.9): it showed the old tower's side, now shows cupboard and tower.
- rnd: `restream(st, 103)` kept; diffed every object outside the room against the old build: identical.

## Expected outcome

Tests in tests/test_core.py (tower, cupboard, basin), plan sheets re-exported, `check.sh quick` green, Rundgang clearance green.
