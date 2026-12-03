---
feature: 135-bad-grosseltern
title: "Review: Bad der Großeltern umgestalten"
status: applied
order: 5
created: 2026-12-03
edited: 2026-12-03
---
# Review: Bad der Großeltern umgestalten

**Scope:** working-tree diff on `issue/135-bad-grosseltern` against `issue/134-master-bad`, plans excluded · **Reviewed:** 2026-12-03

## Defects

- [MEDIUM] `tests/test_tour.py` `test_route_looks_into_the_grosseltern_bad_and_wc` still bounded the WC view by the removed door's opening · **fixed** (bound by the room's walls and the old wall line).
- [LOW] stale docstrings/comments naming Schrank and Kommode in `tests/test_core.py` · **fixed** where they describe today.
- [LOW] the Schrankwand's sides started at z 0, 14 mm into the floor cover · **fixed** (from 0.014).
- [LOW] `web/src/bad.js` header line length · accepted.

Checked clean: basin vs window frame, sill and reveal; mirror 28 mm clear of the window; basin 24 mm clear of the shower's stone; Schrankwand 5 mm from the shaft, 15 mm under the ceiling; no trace of the north window (openings, shutters, cross boards); rnd of every object outside the Bad unchanged.

## Standards

- No orphaned names of the old layout; README and CLAUDE.md consistent. `specs/system/` still describes the niche wall: digested at archive.
- Judgement call, accepted: the documented one-draw burn for the removed north window in `build_eg()`.

## Spec

- All five points built. The shower and WC depth to the old wall line, the mirror 50 × 85 and the merge of "WC Großeltern" into the Bad are consequences, recorded in DECISIONS.md run-2026-12-03-0816-3 (as built).
- The east opening ("Schieb" in the sketch) asked on #135, not built: the PR says `Refs #135`.

## Verdict

Defects: 4 (worst MEDIUM, fixed; one LOW accepted). Standards: none blocking. Spec: complete for the text; the sketch's sliding door waits for the user's answer.
