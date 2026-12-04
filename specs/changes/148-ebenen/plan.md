---
feature: 148-ebenen
title: "Plan: Ebenen with looks"
status: proposed
order: 4
created: 2026-12-04
edited: 2026-12-04
---
# Plan: Ebenen with looks

Quick check after each step (`bash scripts/check.sh quick`) plus the step's own test. From step 4 until step 10 the
old e2e tests of the Darstellung menu and the stages are red on purpose (the feature is replaced at the owner's
request); each step's Verify names only its own tests.

- [x] 1. Core `LAYERS` list and `scene.extras.layers`
  - Test first: `tests/test_gltf.py` › "house export has extras.layers" (keys haus, einbauten, moebel, wasser in order, defaults skizze / skizze / aus / aus, Wasser looks `["ein"]`; a sub-model export has none) and `tests/test_core.py` › "every layer_of value is a LAYERS key" — fail today: no list
  - Verify: `.venv/bin/python -m pytest -q tests/test_gltf.py tests/test_core.py -k "layers"` → green; then `bash scripts/check.sh quick`
- [x] 2. Viewer state model: looks, `ebenen=`, legacy keys, fallback list
  - Test first: `web/src/layers.test.js` › `layerList` (extras list; fallback Haus + Möbel for furniture-marked nodes, Haus only otherwise), `shown` / `inkShown` / `envLook` / `furnished`; `web/src/viewstate.test.js` › `ebenenQuery` writes only non-defaults (`ebenen=haus.detail,moebel.massen`, `aus`), `readEbenen` round-trips and ignores unknown layers/looks, `legacy` maps p 0..4 (incl. fractional rounding), `haus=0`, `einbauten=0`, `moebel=0|1`, `wasser=1` and explicit `sun=`; `cleanView` keeps `ebenen`, `hasView` sees it — fail today: functions missing
  - Verify: `cd web && npx vitest run src/layers.test.js src/viewstate.test.js` → green
- [x] 3. A material set per look
  - Test first: `web/src/materials.test.js` › "look sets": one call per look gives sets whose Skizze set has paper uniform 1 / Detail 0, Massenmodell 0 / 0, Detail 0 / 1; glass `depthWrite` true except in Detail's set (replaces the stage-blend cases at lines 24-26) — fail today: only the global uniforms
  - Verify: `cd web && npx vitest run src/materials.test.js` → green
- [ ] 4. Wire the looks: materials, visibility and ink per layer (page still works through a temporary `preset(p)` adapter for the old toolbar)
  - Test first: `web/e2e/looks.spec.js` (new) › "Haus Skizze and Möbel Detail in one frame": open `/?cam=…&at=…&ebenen=moebel.detail` (house in a room view), sample pixels with `e2e/pixels.js` as `stages.spec.js` does: a wall pixel is paper (near white, ink lines), a furniture pixel is coloured; `ebenen=haus.massen` has clay-grey walls and ink lines; `haus.aus` hides the walls (`__fl.visible`); `__fl.looks` reports the state — fail today: the URL key is unknown
  - Verify: `cd web && npx playwright test e2e/looks.spec.js --project=dev` → green; take a `shot.js` screenshot of the one-frame view and look at it
- [ ] 5. Environment follows the Haus look; dusk only from Licht
  - Test first: `web/src/layers.test.js` › `environment(looks, sun)` (garden weight one-hot from the Haus look, none when Haus Aus; fire on iff Einbauten Detail; dusk iff Abend and Haus Detail; Licht enabled iff Haus Detail) and `web/e2e/looks.spec.js` › garden (circles / blobs / grass for Haus Skizze / Massenmodell / Detail via `__fl.garden`), `sun=1` makes dusk only with Haus Detail, p=3 legacy opens Detail + Abend — fail today: the environment follows `progress`
  - Verify: `cd web && npx vitest run src/layers.test.js && npx playwright test e2e/looks.spec.js --project=dev` → green
- [ ] 6. Furnished behaviours keyed to Möbel on
  - Test first: `web/src/roomdims.test.js` and `web/src/markers.test.js` (state carries `furnished`, `placementKey` changes with it, not with `stage`); `web/e2e/looks.spec.js` › "doors swing and the table swaps only while Möbel is on" (`__fl.doors`, `__fl.swaps`; off in the Rundgang as before) — fail today: they read `stageAt(progress)`
  - Verify: `cd web && npx vitest run src/roomdims.test.js src/markers.test.js && npx playwright test e2e/looks.spec.js e2e/swap.spec.js --project=dev` → green
- [ ] 7. The Ebenen menu replaces Darstellung and the Ebenen row; plan sheets move to Modell; stages removed
  - Test first: `web/e2e/ebenen-menu.spec.js` (new) › house page has a button "Ebenen" and no "Darstellung"; it lists every layer of `extras.layers`; a layer row opens Aus / Skizze / Massenmodell / Detail (Wasser: Aus / Ein); choosing changes the picture and the URL (`ebenen=`), survives a reload and the saved view; Reset returns to the defaults; Modell lists the six "Pläne", choosing one shows the sheet, `?plan=eg` still works, from a sub-model page it opens the house sheet; a sub-model page still has Darstellung and no Ebenen; a layer added to `extras.layers` in a fixture glb appears without code change; old `?v=` version without `extras.layers` shows the fallback list — fail today: no such menu
  - Verify: `cd web && npx playwright test e2e/ebenen-menu.spec.js e2e/toolbar-narrow.spec.js --project=dev` → green; `grep -rn "stages.js\|setProgress\|fl-layers" web/src` → no match (then `stages.js`, `stages.test.js` are removed with the feature)
- [ ] 8. Rundgang preset: all Detail + Abend, restored at Beenden
  - Test first: `web/e2e/tour.spec.js` › "Rundgang sets every layer to Detail and Abend, the door open" (`__fl.looks`, `__fl.dusk`), "Beenden restores the user's looks and Licht", "a layer changed during the route is kept" (replaces the stage cases at lines 14-20 and 165-248) — fail today: it asserts stage `furnished` / `built`
  - Verify: `cd web && npx playwright test e2e/tour.spec.js --project=dev` → green
- [ ] 9. `show.py` writes `ebenen=`
  - Test first: `tests/test_show.py` › "the house URL carries ebenen=haus.detail,einbauten.detail,moebel.detail&sun=1 and no p=" and "--p 2 gives the Detail preset without Möbel" — fail today: `p=` is written
  - Verify: `.venv/bin/python -m pytest -q tests/test_show.py` → green
- [ ] 10. Rewrite the remaining e2e tests that drove the house page's Darstellung menu or `setProgress` to the layer API
  - Test first: none — these are the tests themselves; each keeps what it checks about the pictures and swaps the way it sets the look (`__fl.setLooks` / `?ebenen=` / the Ebenen menu helper added to `e2e/menu.js`); `web/e2e/stages.spec.js` becomes the per-look picture checks (blend cases dropped: no blend), `layers.spec.js` the layer behaviours (cutaway, Wasser dots, version fallback at line 87). Files: `nav.spec.js`, `ui.spec.js`, `stages.spec.js`, `layers.spec.js`, `tour.spec.js`, `plans.spec.js`, `dims.spec.js`, `desk.spec.js`, `gaeste_wc.spec.js`, `viewer.spec.js`, `versions.spec.js`, `fotos-switch.spec.js` (comment), `labels.spec.js`, `ofen.spec.js`; the sub-model specs keep "Darstellung"
  - Verify: `cd web && npx playwright test --project=dev` and `cd web && npm test` → all green; `grep -rn "Darstellung" web/e2e` hits only sub-model pages
- [ ] 11. README (German) and CLAUDE.md
  - Test first: none — documentation; `README.md`: the Ebenen menu (Aus / Skizze / Massenmodell / Detail per layer, Pläne under Modell, Rundgang = alles Detail + Abend, `ebenen=` links) replaces the Darstellung / Stufen / Ebenen-Schalter text and the component list stays in sync; `CLAUDE.md`: the Layers-and-drains bullet and the viewer line (`stages.js`, `p`) describe layers with looks and `extras.layers`, `show.py` line writes `ebenen=`
  - Verify: `grep -n "Darstellung\|Eingerichtet\|stages.js" README.md CLAUDE.md` → only sub-model or history-free mentions; `.venv/bin/python -m pytest -q tests/test_show.py` → green
- [ ] 12. Full check
  - Test first: none — the whole suite is the test
  - Verify: `bash scripts/check.sh full` → green (pytest incl. slow plan sheets, `npm test`, all Playwright; no plan-sheet change expected, if `tests/test_plans.py` fails re-run `python3 code/export_plans.py plans/`)

System docs are updated at `/spec:archive`.
