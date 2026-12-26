---
feature: nach-bauantrag
title: "Proposal: Umbau nach dem abgelehnten Bauantrag"
status: proposed
order: 1
created: 2026-12-26
edited: 2026-12-26
---
# Proposal: Umbau nach dem abgelehnten Bauantrag

## What

The model drops what the building authority refused: the long north balcony of the OG, the small EG balcony under it,
the paved south terrace and the part of the Schuppen (annex) that stands out beyond the west wall. The four OG north
doors stay and get a wooden Verschlag up to window-sill height; gravel replaces the terrace and the EG balcony.

## Why

The Bauantrag was refused (user, 2026-12-25). The state before is frozen as plan version 2026-12-25 „Großeltern
Schiebetüre“.

## Scope

- In:
  - `Balkon_OG_Nord` (14.28 m) gone; each of its four doors keeps its place and gets a Verschlag like the balcony's
    outer side (boards with baluster cut-outs, rails, handrail), as high as the OG window sills (z 3.62).
  - `Balkon_EG_Nord` gone, a gravel bed in its place.
  - The annex (Elektroraum, Heizung) ends flush with the main house's west wall (x 0 instead of -1.64).
  - The south terrace gone, gravel that runs out into the lawn in its place (the pebble strip along the wall stays as
    drip edge).
- Out (non-goals): the east paving at the entrance (stays, ends at the SE house corner), the OG balconies east and
  south (stay; both the user's decision, 2026-12-26), the fixtures inside the annex, a new plan version.

## Expected outcome

Viewer and plan sheets show the four changes; every part not named above keeps its geometry and its `rnd`.
