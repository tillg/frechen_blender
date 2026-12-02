---
feature: 131-kueche-v3
title: "Architecture: Küche v3"
status: applying
order: 3
created: 2026-12-02
edited: 2026-12-02
---
# Architecture: Küche v3

## Approach

All in the core (ADR-001-XEWL): `code/kueche.py` rebuilds Westzeile and Nordzeile and gets `wamsler()` (from
`ofen.wamsler` before #65, turned to face east, 80 × 60 × 85, flue into the west wall), all from the kitchen's own
`random.Random(14)`; the fire goes to `hc.FIRES`. `house_core`: `table()` gets an axis, the table and 10 chairs are
built between `random.getstate()` and `restream()` with the former draw count, the Bauernschrank (`BAUERNSCHRANK_EG`)
likewise (it draws one global); `WANDLAMPEN_EG` updated.

```mermaid
flowchart LR
  kueche.py -->|kueche_neu| build_eg
  house_core.table/chair -->|restream| build_eg
  bauernschrank --> build_eg
  build_eg --> Blueprint --> export_gltf & export_plans
```

## Impact

- `[python]` `code/kueche.py`, `code/house_core.py`; tests `tests/test_core.py`, `tests/test_tour.py`,
  `tests/test_gltf.py`; plan sheets `plans/`.
- `[web]` tests pinning lamp counts / fires / Küche dims (`web/src/*.test.js`, `web/e2e/kueche.spec.js`),
  `web/src/kueche.js` comment.
- Docs: README, CLAUDE.md (Küche paragraph).

## Key decisions

| Decision | Alternatives | Why |
|---|---|---|
| Wamsler in `<c>_Kueche`, own rng | own object `_Herd` | sub-model = house parts; no global draws |
| Table y as drawn (1.55 .. 4.55) | shift to clear the Speistür | the user placed it; conflict reported |

Live ADRs obeyed: ADR-001-XEWL. No new ADR.
