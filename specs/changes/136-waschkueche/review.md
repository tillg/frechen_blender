---
feature: 136-waschkueche
title: "Review: Waschküche umstellen"
status: applied
order: 5
created: 2026-12-03
edited: 2026-12-03
---
# Review: Waschküche umstellen

**Scope:** working-tree diff on `issue/136-waschkueche` against `issue/135-bad-grosseltern`, plans excluded · **Reviewed:** 2026-12-03

## Defects

- [MEDIUM] `README.md` still described the tower on the east wall and three baskets per shelf · **fixed**.
- [LOW] `specs/system/` still describes the old layout · digested at archive (the plan's tick corrected).
- [LOW] `test_waschkueche_spot_sees_the_cupboard_and_the_tower` uses fixed corner points · accepted (the tower's place is pinned by `test_waschkueche_tower_behind_the_door_facing_east`).
- [LOW] the tour's clearance boxes take only the machines from `OG_Moebel`, not the cupboard · accepted (no camera key inside the room; nearest key 1.47 m from the tower).
- [LOW] `machine(face=-1)` default no longer used by a caller · accepted (the default keeps the old signature).
- [LOW] a test docstring said the tower took the cupboard's north half · **fixed**.

Checked clean: the mirrored machine (nothing behind x 5.592, no new coplanar faces), tower 2 mm off the walls, 0.96 m from the open leaf, 0.66 m from the cupboard; baskets apart; rnd of every object outside the room identical; plans byte-identical when regenerated.

## Standards

- "hinter die Türe" read as the NW corner west of the open leaf: DECISIONS.md run-2026-12-03-0816-4.

## Spec

- Both points built and tested. No automated rnd test for this room (checked by hand by build and review).

## Verdict

Defects: 6 (worst MEDIUM, fixed). Standards: one reading for the user to confirm. Spec: complete.
