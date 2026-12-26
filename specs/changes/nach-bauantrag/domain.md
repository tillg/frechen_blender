---
feature: nach-bauantrag
title: "Domain: Umbau nach dem abgelehnten Bauantrag"
status: proposed
order: 2
created: 2026-12-26
edited: 2026-12-26
---
# Domain: Umbau nach dem abgelehnten Bauantrag

## Concepts

- Changes system term **Annex**: it fills the SW corner of the main block and no longer stands out of it.
- Changes system term **No-grass area**: the gravel areas replace the south terrace and the EG balcony.
- New: **Verschlag**, **Kiesfläche**, **Kiessaum** (below).

```mermaid
erDiagram
    OG_NORTH_DOOR ||--|| VERSCHLAG : "closed below by"
    KIESFLAECHE ||--|| KIESSAUM : "runs out into the lawn as"
```

## Vocabulary

| Term | Meaning |
|---|---|
| **Verschlag** | The wooden parapet in the reveal of an OG north door, built like a balcony's outer side, up to the sill height of the OG windows. |
| **Kiesfläche** | A gravel area without grass (`Kies_Sued`, `Kies_Nord`). |
| **Kiessaum** | The ragged edge of a Kiesfläche: thinner gravel and stray stones that grass grows through (`Kiessaum_Sued`, `Kiessaum_Nord`). |
