---
feature: 66-bad-umgestellt-kueche-u
title: "Proposal: Bad Oma & Opa umgestellt, Küche als U, Speistür wieder Ost"
status: applied
order: 1
created: 2026-12-01
edited: 2026-12-01
---
# Proposal: Bad Oma & Opa umgestellt, Küche als U, Speistür wieder Ost

## What

Issue #66, two agreed drawings of the planning round 2026-12-01 (`input/2026-12-01 input/bad_grosseltern_v3.svg`,
`kueche_u_v2.svg`, generators beside them):

- **Bad Großeltern**: WC and shower swap sides in the niche (shower west, head on the south wall, the WC window now in
  the shower; toilet east, tiles on south and east wall, lamp 30 over its cistern). The niche's opening over the WC is
  walled up, the sliding leaf goes; a hinged door (opening 86, 10 cm jamb to the east wall, hinged east, open 90° into
  the Bad) at the front wall's east end. On the walled-up front wall a Waschbecken einzeln 60 × 47 (20 cm from the west
  wall) under a wood mirror 80 × 85 with two Wandlampen, as the Gästebad. West window 148.5 (south edge kept). North
  wall: a Schrank 60 × 60 × 2.00 in the NW corner (basin, mirror and lamp 29 there go), a Kommode 100 × 45 × 0.85
  centred under the north window.
- **Küche / Speis / Essen**: the Speistür back in the Speis/Küche wall (hinged south, opens east, opening 90:
  4.349 .. 5.249); the drywall's opening and sliding leaf go; the Speis shelves run along the Flur wall and the drywall
  (as before #65), aisle 92. The L becomes a U: a third leg 60 deep along the drywall from the west wall to x 5.172,
  3 × 60 base cabinets as placeholders; the Westzeile runs to the drywall. The Bauernschrank in the Essen goes. The
  dining table centred on the U's axis (y 2.0275) and 20 cm east. Wandlampen at WANDLAMPE_H: 4 on the drywall and 4 on
  the Heizraum wall evenly over the run, 2 on the south wall symmetric beside the window, 3 on the Stube wall between
  the Stube passage and the Abzug; lamps 8 and 14 go.

## Why

The user's planning round 2026-12-01 (sketches over viewer screenshots, discussed and agreed in two drawing rounds).

## Scope

- In: `code/bad.py`, `code/kueche.py`, `code/house_core.py` (Speis, drywall, Speistür, table, chairs, lamps,
  Bauernschrank, the Bad's openings), plan sheets, tests, README, viewer e2e for the Bad page and the slide/swing
  animation where they pin the removed sliding leaves.
- Out (non-goals): what goes into the U's new leg (placeholders only), a fridge, the Blender backend (dormant).

## Expected outcome

The viewer (house, `bad.html`, `kueche.html`) and the plan sheets show both layouts as drawn; `check.sh full` green.

## Open questions

none (the drawings' open points were settled with the user: WC window in the shower ok, the open Bad door in front of
the bedroom passage ok, the Speistür's ~1.6 cm brush with the fully open Küchentür accepted, lamp height standard).
