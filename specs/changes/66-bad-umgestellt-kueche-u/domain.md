---
feature: 66-bad-umgestellt-kueche-u
title: "Domain: Bad Oma & Opa umgestellt, Küche als U, Speistür wieder Ost"
status: applied
order: 2
created: 2026-12-01
edited: 2026-12-01
---
# Domain: Bad Oma & Opa umgestellt, Küche als U, Speistür wieder Ost

## Concepts

Changes system term **Bad Großeltern terms**: the Nische has the shower in the west and the WC in the east behind a
closed front wall with a hinged **Badtür** at its east end; no Schiebetür; the Waschbecken einzeln hangs on the front
wall's north face under a mirror 80 × 85 with two Wandlampen; a **Schrank** in the NW corner and a **Kommode** under
the north window; the Westfenster is 148.5 wide.

Changes system term **Küche terms**: the Küche is a **U** in the Essen's SW corner: Westzeile, Südzeile and the
**Nordzeile** along the Trockenwand (placeholder base cabinets).

Changes system term **Speis**: the Speistür is a hinged door in the Speis/Küche wall (east); shelves along the Flur
wall and the Trockenwand, the aisle between them; the Trockenwand is closed.

Changes system term **Bauernschrank**: none in the Essen any more.

```mermaid
erDiagram
    ESSEN ||--|| KUECHE_U : "SW corner"
    KUECHE_U ||--|{ ZEILE : "West, Süd, Nord"
    SPEIS ||--|| SPEISTUER : "east wall, hinged"
    BAD ||--|| NISCHE : "front wall + Badtür"
    BAD ||--|| SCHRANK : "NW corner"
    BAD ||--|| KOMMODE : "under the north window"
```

## Vocabulary

| Term | Meaning |
|---|---|
| Nordzeile | The Küche's third leg along the Trockenwand (60 deep, to x 5.172). |
| Badtür | The hinged door (opening 86) from the Bad Großeltern into its niche. |
