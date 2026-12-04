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
- [x] 4. Wire the looks: materials, visibility and ink per layer (page still works through a temporary `preset(p)` adapter for the old toolbar)
  - Test first: `web/e2e/looks.spec.js` (new) › "Haus Skizze and Möbel Detail in one frame": open `/?cam=…&at=…&ebenen=moebel.detail` (house in a room view), sample pixels with `e2e/pixels.js` as `stages.spec.js` does: a wall pixel is paper (near white, ink lines), a furniture pixel is coloured; `ebenen=haus.massen` has clay-grey walls and ink lines; `haus.aus` hides the walls (`__fl.visible`); `__fl.looks` reports the state — fail today: the URL key is unknown
  - Verify: `cd web && npx playwright test e2e/looks.spec.js --project=dev` → green; take a `shot.js` screenshot of the one-frame view and look at it
- [x] 5. Environment follows the Haus look; dusk only from Licht
  - Test first: `web/src/layers.test.js` › `environment(looks, sun)` (garden weight one-hot from the Haus look, none when Haus Aus; fire on iff Einbauten Detail; dusk iff Abend and Haus Detail; Licht enabled iff Haus Detail) and `web/e2e/looks.spec.js` › garden (circles / blobs / grass for Haus Skizze / Massenmodell / Detail via `__fl.garden`), `sun=1` makes dusk only with Haus Detail, p=3 legacy opens Detail + Abend — fail today: the environment follows `progress`
  - Verify: `cd web && npx vitest run src/layers.test.js && npx playwright test e2e/looks.spec.js --project=dev` → green
- [x] 6. Furnished behaviours keyed to Möbel on
  - Test first: `web/src/roomdims.test.js` and `web/src/markers.test.js` (state carries `furnished`, `placementKey` changes with it, not with `stage`); `web/e2e/looks.spec.js` › "doors swing and the table swaps only while Möbel is on" (`__fl.doors`, `__fl.swaps`; off in the Rundgang as before) — fail today: they read `stageAt(progress)`
  - Verify: `cd web && npx vitest run src/roomdims.test.js src/markers.test.js && npx playwright test e2e/looks.spec.js e2e/swap.spec.js --project=dev` → green
- [x] 7. The Ebenen menu replaces Darstellung and the Ebenen row; plan sheets move to Modell; stages removed
  - Test first: `web/e2e/ebenen-menu.spec.js` (new) › house page has a button "Ebenen" and no "Darstellung"; it lists every layer of `extras.layers`; a layer row opens Aus / Skizze / Massenmodell / Detail (Wasser: Aus / Ein); choosing changes the picture and the URL (`ebenen=`), survives a reload and the saved view; Reset returns to the defaults; Modell lists the six "Pläne", choosing one shows the sheet, `?plan=eg` still works, from a sub-model page it opens the house sheet; a sub-model page still has Darstellung and no Ebenen; a layer added to `extras.layers` in a fixture glb appears without code change; old `?v=` version without `extras.layers` shows the fallback list — fail today: no such menu
  - Verify: `cd web && npx playwright test e2e/ebenen-menu.spec.js e2e/toolbar-narrow.spec.js --project=dev` → green; `grep -rn "stages.js\|setProgress\|fl-layers" web/src` → no match (then `stages.js`, `stages.test.js` are removed with the feature)
- [x] 8. Rundgang preset: all Detail + Abend, restored at Beenden
  - Test first: `web/e2e/tour.spec.js` › "Rundgang sets every layer to Detail and Abend, the door open" (`__fl.looks`, `__fl.dusk`), "Beenden restores the user's looks and Licht", "a layer changed during the route is kept" (replaces the stage cases at lines 14-20 and 165-248) — fail today: it asserts stage `furnished` / `built`
  - Verify: `cd web && npx playwright test e2e/tour.spec.js --project=dev` → green
- [x] 9. `show.py` writes `ebenen=`
  - Test first: `tests/test_show.py` › "the house URL carries ebenen=haus.detail,einbauten.detail,moebel.detail&sun=1 and no p=" and "--p 2 gives the Detail preset without Möbel" — fail today: `p=` is written
  - Verify: `.venv/bin/python -m pytest -q tests/test_show.py` → green
- [x] 10. Rewrite the remaining e2e tests that drove the house page's Darstellung menu or `setProgress` to the layer API
  - Test first: none — these are the tests themselves; each keeps what it checks about the pictures and swaps the way it sets the look (`__fl.setLooks` / `?ebenen=` / the Ebenen menu helper added to `e2e/menu.js`); `web/e2e/stages.spec.js` becomes the per-look picture checks (blend cases dropped: no blend), `layers.spec.js` the layer behaviours (cutaway, Wasser dots, version fallback at line 87). Files: `nav.spec.js`, `ui.spec.js`, `stages.spec.js`, `layers.spec.js`, `tour.spec.js`, `plans.spec.js`, `dims.spec.js`, `desk.spec.js`, `gaeste_wc.spec.js`, `viewer.spec.js`, `versions.spec.js`, `fotos-switch.spec.js` (comment), `labels.spec.js`, `ofen.spec.js`; the sub-model specs keep "Darstellung"
  - Verify: `cd web && npx playwright test --project=dev` and `cd web && npm test` → all green; `grep -rn "Darstellung" web/e2e` hits only sub-model pages
- [x] 11. README (German) and CLAUDE.md
  - Test first: none — documentation; `README.md`: the Ebenen menu (Aus / Skizze / Massenmodell / Detail per layer, Pläne under Modell, Rundgang = alles Detail + Abend, `ebenen=` links) replaces the Darstellung / Stufen / Ebenen-Schalter text and the component list stays in sync; `CLAUDE.md`: the Layers-and-drains bullet and the viewer line (`stages.js`, `p`) describe layers with looks and `extras.layers`, `show.py` line writes `ebenen=`
  - Verify: `grep -n "Darstellung\|Eingerichtet\|stages.js" README.md CLAUDE.md` → only sub-model or history-free mentions; `.venv/bin/python -m pytest -q tests/test_show.py` → green
- [x] 12. Full check (folded into step 19, which also covers the owner's additions)
  - Test first: none — the whole suite is the test
  - Verify: `bash scripts/check.sh full` → green (pytest incl. slow plan sheets, `npm test`, all Playwright; no plan-sheet change expected, if `tests/test_plans.py` fails re-run `python3 code/export_plans.py plans/`)

Added after the owner's review of 2026-12-04 (architecture.md, "Owner's review"): A no old links, B sub-models on layers. The
full check of step 12 is repeated at step 19.

- [x] 13. Drop the reading of old links (A)
  - Test first: `web/src/viewstate.test.js` › "old links are gone": `p=`, `haus=`, `einbauten=`, `moebel=`, `wasser=` are no view keys (`hasView` false, `cleanView` leaves them alone, a stored view drops them), `legacy` is no export; the `legacy` unit tests are deleted with the feature, the other cases that used `p=` as a sample key use `ebenen=` / `sun=`; `web/e2e/looks.spec.js` › "an ebenen= link with sun=1 opens every layer in Detail and Abend; an old p= link is ignored" (replaces "an old p= link maps to looks"; the Abend test opens `ebenen=…&sun=1` instead of `p=3`) — fail today: `p=4` still maps to Detail
  - Verify: `cd web && npx vitest run && npx playwright test e2e/looks.spec.js e2e/versions.spec.js e2e/ebenen-menu.spec.js e2e/ui.spec.js --project=dev` → green; `grep -rn "legacy\|OLD_LAYER_KEYS" web/src` → only the test that asserts `legacy` is gone; README no longer promises old links
- [x] 14. Sub-model layer list in the core (B)
  - Test first: `tests/test_core.py` › `test_submodel_layers_are_the_layers_present_in_menu_order[<page>]` (each of the nine `build_*`: every object has a layer, `layer_list` = the `LAYERS` entries present in `LAYERS` order, Wasser only with drains, defaults Skizze / Wasser Aus) and `test_submodel_layer_examples`; `tests/test_gltf.py` › `test_house_export_has_extras_layers` (a `--bad` export now carries `extras.layers`, node `extras.layer`, `extras.drains`; was "none") — fail today: sub-models have no layers
  - Verify: `.venv/bin/python -m pytest -q tests/test_core.py tests/test_gltf.py -k "layers or submodel_layer"` → green; then `bash scripts/check.sh quick`
- [x] 15. `submodel.js`: a look per layer
  - Test first: `web/src/submodel-looks.test.js` (new, pure helpers extracted from `submodel.js`: which material / visibility / line group an object gets for its layer's look, the page-wide things (grid, floor, plane walls, fire) from the Haus and Einbauten looks, defaults from `extras.layers`) and a Playwright spec on one page (`ofen` or `bad`): Haus Skizze + Möbel Detail in one frame (a wall pixel see-through, a furniture pixel coloured), `__ofen`-style hook reports `looks()` — fail today: one global look
  - Verify: `cd web && npx vitest run src/submodel-looks.test.js && npx playwright test e2e/<the spec> --project=dev` → green; `shot.js` screenshot of one page with mixed looks, looked at
  - Review fixes (adversarial review): (1) one texture per image path shared by all look sets, on both pages (`materials.test.js`, `desk.spec.js` Massenmodell → Detail still `textures() === 2`); (2) unused `updateStage()` removed; (3) `objectDraw().visible` reuses `shown()` of `layers.js` (Massenmodell without ink and the first-layer backdrop stay deliberate differences); (4) `submodel.js` declaration comments and `keepIndex` flag `uncut`; (5) wall lamps: already culled per the lamp piece's own look (`p.m.userData.solid`), `l.hidden` is only read for solid lamps, no change; (6) `show.py` `--p` with `--page` message corrected (`test_stage_only_on_the_house_page`); (7) the mixed-look spec samples a projected wall point and furniture point (`project` dev hook), and the same point grey with Möbel Skizze; (8) `test_submodel_loose_furniture_is_on_the_moebel_layer`: a sub-model's own `furniture` set is a subset of its Möbel layer (equality is not an invariant: the Möbel layer is wider by design, e.g. all of `Desk_*`).
- [x] 16. The Ebenen menu and the Maße switch on the sub-model pages; `look=` gone
  - Test first: `web/e2e/ebenen-menu.spec.js` › "a sub-model page has the Ebenen menu with its layers (Wasser only with drains), a Maße switch (default An, `dim=0` in the URL when off) and no Darstellung"; `web/src/viewstate.test.js` › `look` is no view key, `ebenen=` / `dim=` carry a sub-model view; `tests/test_show.py` › the `--page` URLs end in `&ebenen=haus.detail,einbauten.detail,moebel.detail` (no `look=`) — fail today: Darstellung menu, `look=`
  - Verify: `cd web && npx vitest run && npx playwright test e2e/ebenen-menu.spec.js e2e/toolbar-narrow.spec.js --project=dev` and `.venv/bin/python -m pytest -q tests/test_show.py` → green; `grep -rn "'wire'\|look=" web/src` → no match except the "look is no view key" test in `viewstate.test.js` (it names `look=` to assert it is dropped) and history comments
- [x] 17. Rewrite the sub-model e2e specs to the layer API
  - Test first: none — these are the tests themselves; each keeps every picture check and swaps `choose(page, 'Darstellung', X)` / `&look=X` / `setLook(name)` for the layer menu helper of `e2e/menu.js` / `&ebenen=…` / `setLooks` (Drahtmodell -> every layer Skizze, Masse -> Massenmodell, Gerendert / `look=full` -> Detail). Files: `ofen.spec.js`, `desk.spec.js`, `bad.spec.js`, `gaeste_wc.spec.js`, `kueche.spec.js`, `regal.spec.js`, `schrankbett.spec.js`, `gaestebad.spec.js`, `elternbad.spec.js`, `cutaway.spec.js`, `empty-draw.spec.js`, `labels.spec.js`, `nav.spec.js` (Darstellung cases at lines 19, 43-48, 78-88, 163-172), `ebenen-menu.spec.js` (line 120 "keeps Darstellung")
  - Verify: `cd web && npx playwright test --project=dev` → all green; `grep -rn "Darstellung\|look=" web/e2e` → no hit except history comments and the negative assertions (`toHaveCount(0)` "no Darstellung" in `ebenen-menu.spec.js`)
- [x] 18. README (German) and CLAUDE.md
  - Test first: none — documentation; `README.md`: the sub-model pages' Darstellung / `look=` text becomes the Ebenen menu (Skizze = Drahtmodell, Massenmodell, Detail) and the Maße switch; `CLAUDE.md`: the sub-model paragraph (`web/src/submodel.js`, `look=full` in the Show line, `show.py`) and the `look=` mentions
  - Verify: `grep -n "Drahtmodell\|look=\|Gerendert" README.md CLAUDE.md` → only history-free mentions
- [x] 19. Full check (2026-12-04 14:15: 225 of 226 green; the preview desk test waited for the screen pictures in Skizze — a look's materials are built when first shown since step 15 — it now switches to Detail first, green alone)
  - Test first: none — the whole suite is the test
  - Verify: `bash scripts/check.sh full` → green

System docs are updated at `/spec:archive`.
