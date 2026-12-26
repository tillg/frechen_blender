---
feature: nach-bauantrag
title: "Review: Umbau nach dem abgelehnten Bauantrag"
status: applying
order: 5
created: 2026-12-26
edited: 2026-12-26
---
# Review: Umbau nach dem abgelehnten Bauantrag

**Scope:** working tree against `d4a0a27` (before the commit) · **Reviewed:** 2026-12-26, three independent read-only
reviewers (defects, standards, spec)

## Defects

- [MEDIUM] The joint bed of the east paving took the `rnd` of the removed south one · `code/house_core.py`
  `build_terrace()` · an untouched part changed its shade · **fixed**: the burnt draws are split (`SOUTH_TERRACE_DRAWS`)
  and the one-time comparison now checks the paving part by part.
- [LOW] The Verschlag's boards start 2 cm over the slab, 6 mm over the oak · `verschlag()` · a slit under the boards ·
  **accepted**: water runs off under it.
- Checked and fine: no coplanar faces between the annex and the cladding, none among the gravel parts; the gravel edges do
  not cross themselves; no stone lies in the house, the annex or on the east paving because of this change.

## Standards

- The Verschlag drew from the global random stream · **fixed**: own `random.Random`.
- `CLAUDE.md` did not describe the change · **fixed**.
- `STRIP` and a local `strip` side by side · **fixed**. Dead parameter `ph` and branch `raised` in `balcony()` · **fixed**.
- "Terrassenwand" as the name of the Küche's south wall · **accepted**: the name of a wall in `kueche.py`, not of a terrace.
- The fixture value `Terrasse` x0 14.835 · **no finding**: 14.885 less the 5 cm margin.

## Spec

- The pebble strip along the south wall stays, the proposal did not say so · **fixed** in the proposal.
- No lasting test compares every object with the state before · **accepted**: it would fail at the next change of the
  house; `plan.md` says so. Two independent comparisons found no changed part besides the replaced ones.

## Verdict

Defects: 2, worst MEDIUM, fixed. Standards: 5, the breaches fixed. Spec: 2, none open. No ADR contradicted.
