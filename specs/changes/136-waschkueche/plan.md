---
feature: 136-waschkueche
title: "Plan: Waschküche umgestellt"
status: proposed
order: 2
created: 2026-12-03
edited: 2026-12-03
---
# Plan: Waschküche umgestellt

## Steps

- [x] [python] Tests first: tower behind the door, cupboard half as long; rewrite the #29/#61 assertions
  - Test first: `tests/test_core.py` › `test_waschkueche_*`
  - Verify: `.venv/bin/python -m pytest -q tests/test_core.py -k waschkueche` → green
- [x] [python] `machine(face=)`, tower and cupboard in `build_furniture()`, docstrings
  - Verify: rnd of every object outside the room equals the old build
- [x] [python] Rundgang: Standpunkt Waschküche retargeted, test rewritten
  - Verify: `.venv/bin/python -m pytest -q tests/test_tour.py` → green
- [x] [python] plan sheets: `python3 code/export_plans.py plans/`
  - Verify: `bash scripts/check.sh quick` → green
- [x] [web] Show: from above, eye height from the door (screenshots in tmp/web/)
- [x] README.md, CLAUDE.md (specs/system: digested at archive)
