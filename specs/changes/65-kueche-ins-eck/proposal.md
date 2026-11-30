---
feature: 65-kueche-ins-eck
title: "Proposal: Küche ins Eck Heizraum/Terrasse, Speis mit Schiebetür mittig"
status: applied
order: 1
created: 2026-11-30
edited: 2026-11-30
---
# Proposal: Küche ins Eck Heizraum/Terrasse, Speis mit Schiebetür mittig

## What

Issue #65, after the hand sketch `input/2026-11-30 input/kueche_skizze.png` and the agreed drawing
`input/2026-11-30 input/kueche_optionen.svg` (panels "Neu" and "Speis neu"; generator beside it):

1. **Küchenzeile** moves into the Essen's SW corner (Heizraum wall x terrace wall): an L, 60 deep (62 with the
   worktop). West leg along the Heizraum wall 2.60 long: drawers, cooktop 77 with Muldenlüfter over drawers,
   built-under oven. South leg along the terrace wall 2.40 long: blind corner, dishwasher 60, sink centred
   under the south window, drawers. Mallnitz fronts RAL 5014, granite top, no wall cabinets.
2. **Old Küche** (NE): Spülzeile, Halbinsel, Ostzeile and the Wamsler with its pipe go. The **Besenschrank
   stays** as a piece of furniture (stage "Eingerichtet"); the Abzug (Kaminschacht) stays as wall.
3. **Speis**: a sliding door centred in its south wall (opening 80) towards the Essen, the leaf on the Essen
   side, opening to the left as seen from the Küche (west). A middle aisle from the door north; the shelves
   left and right of it (along the Heizraum wall and the Küche wall, 60 deep, the full depth), stocked;
   shelves A and B go; the old door Speis/Küche (east wall) is closed.
4. **Bauernschrank** of the Essen moves to the opposite side: the wall to the Stube, centred between the
   Stube passage and the Kamin, facing west.
5. **Esstisch** with its eight chairs moves 70 cm towards the Stube.
6. **Wandlampen**: 13 (in the new door opening) goes; 14 sits in the middle of the wall piece east of the
   door; 8 (behind the Bauernschrank) moves beside it towards the Stube passage. Lamp 7 (Flur wall of the
   old Küche) stays.

## Why

The family's new layout: the kitchen by the terrace and the Speis, the Speis opening towards the kitchen;
the Bauernschrank could not stand by the Speis because of the Küche door.

## Scope

- In: core (`kueche.py` rewritten, `house_core.py` Speis / Essen / lamps / Besenschrank / Abzug, `ofen.py`
  loses the Wamsler), Küche sub-model page (`kueche.js`, origin now the room's inner SW corner), Rundgang
  routes and Standpunkte Küche/Speis, Vorlagen (sketch and drawing), plan sheets, README, CLAUDE.md.
- Out (non-goals): the film (goes stale, no re-render), the old Küche area otherwise (stays empty), the
  Küche door, the room's walls and windows, a foldable tap under the window.

## Expected outcome

Show of the EG from above matches the "Neu" panel; the Küche page shows the L; quick and full checks green;
plan sheets regenerated.
