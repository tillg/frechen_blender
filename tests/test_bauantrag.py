"""The changes after the refused Bauantrag (2026-12-25): no north balconies, no paved south terrace, the annex no longer
stands out beyond the west wall. The state before is the plan version 2026-12-25."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "code"))
import house_core  # noqa: E402

BP = house_core.build()
W_OUT, D_OUT, Z_OG = house_core.W_OUT, house_core.D_OUT, house_core.Z_OG
SILL = 3.62                                    # the OG windows' sill
NORTH_DOORS = [(3.88, 4.78), (6.97, 7.87), (10.03, 10.95), (12.91, 13.80)]


def parts(key):
    """(material, lower corner, upper corner) of every Part of an object."""
    g = BP.geo[key]
    for first, n in BP.parts[key]:
        P = [g["v"][i] for f in g["f"][first:first + n] for i in f]
        yield g["m"][first], [min(p[k] for p in P) for k in range(3)], [max(p[k] for p in P) for k in range(3)]


def bbox(key):
    v = BP.geo[key]["v"]
    return [f(p[k] for p in v) for k in range(3) for f in (min, max)]


def names():
    return {o for _, o in BP.geo}


def test_north_balconies_gone_doors_kept():
    assert {n for n in names() if n.startswith("Balkon")} == {"Balkon_OG_Ost", "Balkon_OG_Sued"}
    north = [(o["a"], o["b"]) for o in house_core.OPENINGS
             if o["ax"] == "x" and abs(o["face"] - D_OUT) < 1e-6 and o["kind"] == "FD" and o["sill"] >= Z_OG]
    assert sorted(north) == NORTH_DOORS


def test_verschlag_in_every_og_north_door():
    """One wooden parapet per door, from the floor to the OG windows' sill, inside the reveal: it neither stands out of
    the facade (the shutters close) nor touches the door."""
    ps = list(parts(("OG", "OG_Verschlag")))
    assert {m for m, _, _ in ps} == {"Laerche"}
    for a, b in NORTH_DOORS:
        own = [(lo, hi) for _, lo, hi in ps if lo[0] >= a and hi[0] <= b]
        assert len(own) >= 8                                                        # boards, rails, handrail
        assert min(lo[0] for lo, _ in own) < a + 0.01 and max(hi[0] for _, hi in own) > b - 0.01
        assert Z_OG <= min(lo[2] for lo, _ in own) < Z_OG + 0.03
        assert abs(max(hi[2] for _, hi in own) - SILL) < 1e-9
        assert max(hi[1] for _, hi in own) < D_OUT
        door = max(hi[1] for _, lo, hi in parts(("OG", "OG_Fenster_Tueren")) if lo[0] >= a - 1e-6 and hi[0] <= b + 1e-6
                   and lo[1] > D_OUT - 0.41)
        assert min(lo[1] for lo, _ in own) > door + 0.01
    assert len(ps) == sum(1 for _, lo, hi in ps if any(lo[0] >= a and hi[0] <= b for a, b in NORTH_DOORS))
    assert BP.layers["OG_Verschlag"] == "haus" and "OG_Verschlag" not in BP.furniture


def test_annex_ends_with_the_west_wall():
    """The masonry ends at the main house's west face; its boards lie in the plane of the main cladding, whose boards they
    do not overlap; the flat roof ends just in front of them."""
    assert house_core.ANNEX == (0.0, 2.358, 0.25, 5.145)
    ps = list(parts(("EG", "EG_Anbau")))
    assert min(lo[0] for m, lo, _ in ps if m == "Putz") == 0.0
    x0, x1, y0, y1, *_ = bbox(("EG", "EG_Anbau"))
    assert x0 > -0.05 and x1 <= 2.358 + 1e-9
    assert bbox(("Dach", "Dach_Anbau"))[0] > -0.07
    clad = [(lo, hi) for _, lo, hi in parts(("Dach", "Verschalung_West"))]
    for m, lo, hi in ps:
        for a, b in clad:
            assert not all(lo[k] < b[k] - 1e-6 and hi[k] > a[k] + 1e-6 for k in range(3)), (m, lo, hi, a, b)
    # both rooms keep their doors and a lamp, inside the new walls
    ix0, ix1 = 0.2, 2.158
    door = [d for d in BP.doors if d["c"] == "EG" and 0 < d["hinge"][0] < 2.358 and 2.5 < d["hinge"][1] < 2.8]
    assert len(door) == 1
    (lx0, ly0), (lx1, ly1) = door[0]["leaf"]
    assert ix0 < lx0 and lx1 < ix1 and 0.45 < ly0 and ly1 < 2.65
    for room in ("Elektroraum", "Heizung"):
        (x, y), = [(r[2], r[3]) for r in BP.plan_rooms if r[0] == room]
        assert abs(x - (ix0 + ix1) / 2) < 0.01
        lo, hi = (2.79, 4.945) if room == "Elektroraum" else (0.45, 2.59)
        assert any(ix0 + 0.3 < p[0] < ix1 - 0.3 and lo < p[1] < hi for p in BP.wall_lights), room


def test_gravel_replaces_south_terrace_and_eg_balcony():
    """No paving south of the house; the east paving ends at the SE corner. A Kiesfläche (no grass) lies in place of the
    terrace and of the EG balcony, each with a ragged Kiessaum that grass may grow through."""
    x0, x1, y0, y1, *_ = bbox(("Umgebung", "Terrasse"))
    assert x0 >= W_OUT - 1e-9 and y0 >= -1e-9 and abs(x1 - (W_OUT + 4.0)) < 1e-9 and abs(y1 - D_OUT) < 1e-9
    for name, rect in (("Sued", (2.358, W_OUT, -2.6, -0.25)), ("Nord", (0.17, 5.86, D_OUT, 14.08))):
        kx0, kx1, ky0, ky1, _, top = bbox(("Umgebung", "Kies_" + name))
        assert all(abs(p - q) < 1e-9 for p, q in zip((kx0, kx1, ky0, ky1), rect)), name
        assert -0.05 < top < 0
        assert "Kies_" + name in house_core.NO_GRASS and "Kiessaum_" + name not in house_core.NO_GRASS
        s = bbox(("Umgebung", "Kiessaum_" + name))
        assert s[0] < kx0 - 0.2 and s[1] > kx1 + 0.2 and s[5] < top                  # wider, just below the gravel
        assert {"Kies_" + name, "Kiessaum_" + name} <= set(house_core.PLAN["ground"])
        assert all(BP.layers[k + name] is None for k in ("Kies_", "Kiessaum_"))
    assert bbox(("Umgebung", "Kiessaum_Sued"))[2] < -2.9 and bbox(("Umgebung", "Kiessaum_Nord"))[3] > 14.3
    # the ground outside the gravel's edge keeps its grass: a spot of the old paved SE corner and of the old annex
    for x, y in ((17.5, -2.0), (-1.2, 2.0)):
        assert not any(a < x < b and c < y < d for a, b, c, d in BP.garden.no_grass)
