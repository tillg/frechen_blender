---
feature: 148-ebenen
title: "Domain: Ebenen with looks"
status: proposed
order: 2
created: 2026-12-04
edited: 2026-12-04
---
# Domain: Ebenen with looks

## Concepts

| Term | Meaning after this change |
|---|---|
| **Ebene** (layer) | A group of the house's objects. The list is data (`scene.extras.layers`): key, title, default look, the looks it offers. Today Haus, Einbauten, Möbel, Wasser. |
| **Look** (Darstellung of one Ebene) | **Aus**, **Skizze** (ink on paper), **Massenmodell** (clay, with ink lines), **Detail** (real materials). Wasser offers only Aus / **Ein** (its dots have no look). Chosen per Ebene in the Ebenen menu. |
| **Stage** | Gone from the house page. Gebaut and Eingerichtet no longer exist as states: dusk is the Licht switch, furniture is the layer Möbel. Old `p=` links map to looks. |
| **Darstellung** | Remains only on the sub-model pages (Drahtmodell / Maße / Gerendert). |
| **Licht** | Tag / Abend, only from the Licht switch (no stage implies it). Acts while the Haus look is Detail. |
| **Furnished** | No longer a stage: the behaviours that were "Eingerichtet only" (doors swing, dining table swaps, room dimensions place around furniture) act while Möbel is not Aus. |

```mermaid
stateDiagram-v2
    direction LR
    [*] --> Aus: layer default (Möbel, Wasser)
    [*] --> Skizze: layer default (Haus, Einbauten)
    Aus --> Skizze
    Skizze --> Massenmodell
    Massenmodell --> Detail
    Detail --> Aus
    note right of Detail: any look to any look, at once, no blend
```

## Old links (reading only)

| `p` | Looks | Licht |
|---|---|---|
| 0 | Haus, Einbauten Skizze | Tag |
| 1 | Massenmodell | Tag |
| 2 | Detail | Tag |
| 3 | Detail | Abend |
| 4 | Detail incl. Möbel | Abend |

The old keys `haus=`, `einbauten=` (0 = Aus), `moebel=` (1 = on at the picture's look, 0 = Aus), `wasser=1` (Ein) apply on
top; an explicit `sun=` wins over the table. They are no longer written.

## Rules

- Every layer has exactly one look at a time; Haus and Einbauten Skizze, Möbel and Wasser Aus by default.
- Environment (grass, sky, paper) follows the Haus look; Haus Aus hides the garden (assumption, see architecture).
- The Rundgang is "all Detail + Abend": it sets that and gives the user's state back at Beenden.
- A plan version without `layers` data offers Haus, plus Möbel when its nodes are marked furniture.
