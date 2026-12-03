---
feature: 148-layer
title: "Review: Layer logic"
status: applied
order: 5
created: 2026-12-03
edited: 2026-12-03
---
# Review: Layer logic

**Scope:** working-tree diff on `issue/148-layer` against `issue/147-gaeste-wc-lampe` · **Reviewed:** 2026-12-03

## Defects

- [MEDIUM] With Möbel on below Eingerichtet both dining-table alternatives drew their Skizze lines, and a swap click left them stale · **fixed** (a swap alternative's lines are a group of their own, filtered by `swaps.shown`; re-applied after a click; e2e test).
- [MEDIUM] In the OG view the EG drain dots showed through the OG floor (they are drawn over everything) · **fixed** (only the top shown storey's dots; e2e test).
- [LOW] Wood mirrors (`EG_Spiegel`, `OG_Spiegel`) and the Bad Großeltern's Schrankwand (`EG_Moebel`) are Möbel, because Möbel = `FURNITURE` · accepted (as today's Eingerichtet stage; named in the PR).
- [LOW] Drain counts pinned in tests (20 / 13 / 7) · accepted: a new fixture must add its drain on purpose.
- [LOW] rnd and plans unchanged checked by hand, not by a test · accepted (checked twice: GEO hash identical, plan SVGs byte-identical).

## Standards

- [MEDIUM] `web/e2e/stages.spec.js` now hides the page's controls before measuring · an override, logged as DECISIONS.md run-2026-12-03-0816-8 (threshold unchanged, ratio 2.17).

## Spec

- Steps 1, 2 and 4 built and tested; step 3 (look per layer) not built, estimate and question on #148. The PR says `Refs #148`.

## Verdict

Defects: 5 (worst MEDIUM, both fixed). Standards: one logged override. Spec: partly done by design, the rest asked.
