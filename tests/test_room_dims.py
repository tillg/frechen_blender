"""Issue #68: the house Blueprint's room dimensions: per PLAN_ROOMS room one line E-W and one N-S, wall face
to wall face through the room's label point, at the plan sheets' room-cut height."""
import random
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "code"))
import house_core  # noqa: E402  (first: the sub-model modules import it)
import bad  # noqa: E402
import elternbad  # noqa: E402
import gaestebad  # noqa: E402
import gaeste_wc  # noqa: E402


@pytest.fixture(scope="module")
def bp():
    return house_core.build()


def cm(v):
    return "%g" % round(v * 100, 1)


# known rooms by PLAN_ROOMS name and storey (and the n-th of that name): width, depth in cm, written out
KNOWN = {("Bad", "OG", 0): ("226", "311"), ("Bad", "OG", 1): ("300", "222"), ("Bad Großeltern", "EG", 0): ("204.8", "239.7"),
         ("WC Großeltern", "EG", 0): ("204.8", "130"), ("Duschbad", "EG", 0): ("204.8", "129.9"),
         ("Stube", "EG", 0): ("529.5", "543.4"), ("WC", "OG", 0): ("120", "208")}


def room_lines(bp, i):
    """The two lines of PLAN_ROOMS[i]: (x line, y line) as (storey, p0, p1, text)."""
    x, y = bp.room_dims[2 * i], bp.room_dims[2 * i + 1]
    return x, y


def test_two_lines_per_room_one_along_each_axis(bp):
    assert len(bp.room_dims) == 2 * len(bp.plan_rooms) + len(house_core.ROOM_DIMS_EXTRA)   # the extra ones last (#131)
    for i, (name, st, ax, ay) in enumerate(bp.plan_rooms):
        (sx, p0, p1, tx), (sy, q0, q1, ty) = room_lines(bp, i)
        assert sx == sy == st, name
        assert p0[1] == p1[1] and p0[0] < p1[0], name                  # E-W: constant y, west to east
        assert q0[0] == q1[0] and q0[1] < q1[1], name                  # N-S: constant x, south to north
        assert p0[2] == p1[2] == q0[2] == q1[2], name
        z0 = 0.0 if st == "EG" else house_core.Z_OG
        assert z0 < p0[2] <= z0 + 0.05, name                           # on the floor
        assert p0[1] == pytest.approx(ay) and q0[0] == pytest.approx(ax), name   # through the label point
        assert p0[0] < ax < p1[0] and q0[1] < ay < q1[1], name
        assert tx == cm(p1[0] - p0[0]) and ty == cm(q1[1] - q0[1]), name   # cm, "%g", no unit
    names = [(n, s) for n, s, _, _ in bp.plan_rooms]
    for (name, st, k), (w, d) in KNOWN.items():                            # literal texts, not the formula again
        i = [j for j, e in enumerate(names) if e == (name, st)][k]
        assert (bp.room_dims[2 * i][3], bp.room_dims[2 * i + 1][3]) == (w, d), (name, st, k)


def test_endpoints_lie_on_wall_faces(bp):
    """Each end of every line is on a face of a wall Part (the plan sheets' definition of a wall) of its storey that
    spans the line's other coordinate there: the room's own wall, not just any wall coordinate of the storey."""
    walls = {"EG": [], "OG": []}
    for (c, o), g in bp.geo.items():
        if c not in walls:
            continue
        for first, n in bp.parts[(c, o)]:
            if house_core.is_wall(bp.plan, o, g["m"][first]):
                pts = [g["v"][k] for f in g["f"][first:first + n] for k in f]
                walls[c].append(([min(p[a] for p in pts) for a in (0, 1)], [max(p[a] for p in pts) for a in (0, 1)], pts))
    for i, (name, st, _, _) in enumerate(bp.plan_rooms):
        (_, p0, p1, _), (_, q0, q1, _) = room_lines(bp, i)
        for p, ax in ((p0, 0), (p1, 0), (q0, 1), (q1, 1)):
            other = 1 - ax
            assert any(lo[other] - 1e-6 <= p[other] <= hi[other] + 1e-6 and any(abs(v[ax] - p[ax]) < 1e-6 for v in pts)
                       for lo, hi, pts in walls[st]), (name, st, p)


def test_none_longer_than_the_house(bp):
    for st, p0, p1, t in bp.room_dims:
        assert 0 < float(t) <= max(house_core.W_OUT, house_core.D_OUT) * 100, (st, t)
        assert abs(p1[0] - p0[0]) <= house_core.W_OUT and abs(p1[1] - p0[1]) <= house_core.D_OUT


def test_bath_rooms_equal_their_sub_models(bp):
    """The Raumbreite / Raumtiefe of the bath sub-models are the lines of the same rooms in the house."""
    names = [(n, s) for n, s, _, _ in bp.plan_rooms]
    ix = lambda name, st, k=0: [i for i, e in enumerate(names) if e == (name, st)][k]
    bx, by = bad.BAD_AT
    for name, st, k, at, w, d in (
            ("Duschbad", "EG", 0, gaeste_wc.WC_AT, gaeste_wc.WO - gaeste_wc.WI, gaeste_wc.YN - gaeste_wc.YS),
            ("Bad", "OG", 0, gaestebad.GAESTEBAD_AT, gaestebad.WO - gaestebad.WI, gaestebad.YN - gaestebad.YS),
            ("Bad", "OG", 1, elternbad.ELTERNBAD_AT, elternbad.WO - elternbad.WI, elternbad.YN - elternbad.YS)):
        (_, p0, p1, _), (_, q0, q1, _) = room_lines(bp, ix(name, st, k))
        assert p1[0] - p0[0] == pytest.approx(w, abs=1e-6), (name, k)
        assert q1[1] - q0[1] == pytest.approx(d, abs=1e-6), (name, k)
        assert p0[0] == pytest.approx(at[0], abs=1e-6) and q0[1] == pytest.approx(at[1], abs=1e-6), (name, k)
    (_, p0, p1, _), (_, q0, q1, _) = room_lines(bp, ix("WC Großeltern", "EG"))             # the niche of the Bad Großeltern
    assert p1[0] - p0[0] == pytest.approx(bad.W, abs=1e-6)
    assert (p0[0], q0[1]) == pytest.approx((bx, by), abs=1e-6)
    assert q1[1] - q0[1] == pytest.approx(bad.NICHE - bad.NW, abs=1e-6)        # clear: to the front wall's south face
    (_, p0, p1, _), (_, q0, q1, _) = room_lines(bp, ix("Bad Großeltern", "EG"))            # the rest to the north wall, behind the front wall
    assert p1[0] - p0[0] == pytest.approx(bad.W, abs=1e-6)
    assert q0[1] == pytest.approx(by + bad.NICHE, abs=1e-6)                                 # from the front wall's north face
    assert q1[1] == pytest.approx(by + bad.D, abs=1e-6)
    assert q1[1] - q0[1] == pytest.approx(bad.D - bad.NICHE, abs=1e-6)


def test_computing_them_changes_neither_geometry_nor_the_random_stream(bp):
    geo = {k: (list(g["v"]), list(g["f"]), list(g["m"]), list(g["r"])) for k, g in bp.geo.items()}
    state = random.getstate()
    again = house_core.room_dims(bp.geo, bp.parts, bp.furniture)
    assert random.getstate() == state
    assert {k: (g["v"], g["f"], g["m"], g["r"]) for k, g in bp.geo.items()} == geo
    assert again == bp.room_dims


def test_sub_models_have_none():
    try:
        for b in ("build_ofen", "build_bad", "build_gaestebad"):
            assert not getattr(house_core, b)().room_dims, b
    finally:
        house_core.build()                                                  # restore the registries


def test_essen_speis_wall_to_the_wall_behind_the_bauernschrank(bp):
    """#131 (the user, 2026-12-02): besides the rooms' lines, Maße shows in the Essen the width from the Speis's east
    wall (x 5.49) to the Stube wall behind the Bauernschrank (x 8.557), on the floor across the Bauernschrank's span."""
    extra = bp.room_dims[2 * len(bp.plan_rooms):]
    assert len(extra) == 1
    st, p0, p1, t = extra[0]
    ym, _, w, _ = house_core.BAUERNSCHRANK_EG
    assert st == "EG" and p0[1] == p1[1] and abs(p0[1] - ym) < w / 2 and 0 < p0[2] == p1[2] <= 0.05
    assert p0[0] == pytest.approx(5.49) and p1[0] == pytest.approx(8.557) and t == "306.7"
