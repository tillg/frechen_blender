---
feature: 68-bemassung
title: "Proposal: Bemaßung der Räume"
status: applied
order: 1
created: 2026-12-01
edited: 2026-12-01
---
# Proposal: Bemaßung der Räume

## What

A switch "Maße" (Aus | An) in the viewer's toolbar beside "Licht". On, every room of the house shows
its width (E-W) and depth (N-S) as dimension lines on the floor, each with its number in cm, in
every stage; it follows the storey cutaway (a cut-away OG shows no OG lines). The switch is stored in the URL (`dim=1`) and is built so that the next
switch (issue #69, "Bild-Links an/aus") is a few lines.

## Why

Issue #68: the user wants to read the room sizes off the model without measuring by eye.

## Scope

- In: `Blueprint.room_dims` from the core (one E-W and one N-S line per `PLAN_ROOMS` room, wall face
  to wall face through the room's label point, at the plan sheets' room-cut height); glTF
  `scene.extras.room_dims`; the generic switch (toolbar, URL state) and the drawing in the house
  viewer; old plan versions (no `room_dims`): switch disabled; README.
- Out (non-goals): dimensions in the sub-model pages (they have their own `dims`), on plan sheets,
  in the film or Rundgang; the second switch (#69).

## Expected outcome

`dim=1` shows 2 × (rooms of the visible storeys) labels, none in the Rundgang or with `hires=on`,
none floating through walls or roof; the plan sheets and every `rnd` stay as they are; the bath
rooms equal their sub-models' Raumbreite and Raumtiefe.

## Open questions

none (unattended run; decisions are reported to the user).
