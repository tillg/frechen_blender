---
feature: 65-kueche-ins-eck
title: "Domain: Küche ins Eck Heizraum/Terrasse"
status: applied
order: 2
created: 2026-11-30
edited: 2026-11-30
---
# Domain: Küche ins Eck Heizraum/Terrasse

## Concepts

Changes system term **Küche**: the kitchen run is an L in the Essen's SW corner (Westzeile along the
Heizraum wall, Südzeile along the terrace wall); there is no Halbinsel, Ostzeile, Spülzeile or Wamsler any
more. The former kitchen area in the NE is free; the Besenschrank stays there as furniture.

Changes system term **Speis**: door in the south wall (to the Essen) as a sliding door; a middle aisle north
from it with a shelf left and right; no shelves A/B, no board back, no door to the old Küche.

Changes system term **Bauernschrank (Essen)**: on the wall to the Stube, facing west.

```mermaid
erDiagram
    ESSEN ||--|| KUECHE_L : "SW corner"
    KUECHE_L ||--|| WESTZEILE : has
    KUECHE_L ||--|| SUEDZEILE : has
    SPEIS ||--|| SCHIEBETUER : "south wall"
    SPEIS ||--|{ REGAL : "left/right of the aisle"
    ESSEN ||--|| BAUERNSCHRANK : "Stube wall"
```

## Vocabulary

| Term | Meaning |
|---|---|
| Westzeile | the kitchen leg along the Heizraum wall (cooktop, oven) |
| Südzeile | the kitchen leg along the terrace wall (dishwasher, sink under the window) |
| Speistür | the Speis's sliding leaf on the Essen side of its south wall |
