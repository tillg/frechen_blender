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
| **Stage** | Gone from the house page. Gebaut and Eingerichtet no longer exist as states: dusk is the Licht switch, furniture is the layer Möbel. Old `p=` links are not read (owner's review). |
| **Darstellung** | Gone from every page. On a sub-model page Skizze is the former Drahtmodell, Massenmodell the former Masse, Detail the former Gerendert; its layers are the ones among its objects (`scene.extras.layers` of its .glb). |
| **Maße** (sub-model) | The dimension lines, a switch Aus / An independent of the layers, default An (they showed only in Drahtmodell before). |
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

## Old links

Not read any more (owner's review 2026-12-04): `p=`, `haus=`, `einbauten=`, `moebel=`, `wasser=` and `look=` are ignored.
Only `ebenen=`, `sun=` and `dim=` open a view. Plan versions (`?v=`) are not old links and still load.

## Rules

- Every layer has exactly one look at a time; Haus and Einbauten Skizze, Möbel and Wasser Aus by default on the house, every layer Skizze (Wasser Aus) on a sub-model page.
- Environment (grass, sky, paper) follows the Haus look; Haus Aus hides the garden (assumption, see architecture).
- The Rundgang is "all Detail + Abend": it sets that and gives the user's state back at Beenden.
- A plan version without `layers` data offers Haus, plus Möbel when its nodes are marked furniture.
