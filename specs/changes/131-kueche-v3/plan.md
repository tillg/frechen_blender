---
feature: 131-kueche-v3
title: "Plan: Küche v3"
status: applying
order: 4
created: 2026-12-02
edited: 2026-12-02
---
# Plan: Küche v3

## Steps

- [ ] [python] Küche v3 in `kueche.py` (Nordzeile S/K, Westzeile cooktop 90 + Wamsler), table N–S with 10 chairs,
  Bauernschrank on the Stube wall, lamps; unchanged rnd elsewhere
  - Test first: `tests/test_core.py` › `test_kueche_u_in_the_corner`, `test_kueche_hochschrank_und_kuehlschrank`,
    `test_kueche_wamsler`, `test_esstisch_after_tisch_briol`, `test_speis_essen`, lamp tables, `test_kueche_submodel`;
    `tests/test_tour.py` clearance — fail today: old layout
  - Verify: `bash scripts/check.sh quick` → green; rnd of all other objects equals `tmp/rnd_baseline_131.json`
- [ ] [python] plan sheets
  - Test first: `tests/test_plans.py` (slow) — fails: sheets out of date
  - Verify: `python3 code/export_plans.py plans/` then `bash scripts/check.sh full`
- [ ] [web] lamp / fire / Küche dims in the viewer tests
  - Test first: `web/src/lighting.test.js`, `web/src/fire.test.js`, `web/e2e/kueche.spec.js` — fail: old counts
  - Verify: `cd web && npm test && npx playwright test` → green; Show of Küche and Essen

System docs are updated at `/spec:archive`.
