"""The changes after the refused Bauantrag (2026-12-25): no north balconies, no paved south terrace, the annex no longer
stands out beyond the west wall. The state before is the plan version 2026-12-25."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "code"))
import house_core  # noqa: E402

BP = house_core.build()
OPENINGS = [dict(o) for o in house_core.OPENINGS]      # a later sub-model build clears the list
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
    north = [(o["a"], o["b"]) for o in OPENINGS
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


def test_verschlag_boards_let_light_through():
    """Request 2026-12-28: eight wide cut-outs per door, as tall as the rail boards allow: half of the
    parapets below the handrail is open (it was a tenth), no opening wider than 8.9 cm, no board thinner than 2.5 cm,
    the boards closed behind the rail boards. The balconies keep theirs."""
    def rows(key, keep):                                     # the boards' x intervals at a height, per height
        g, out = BP.geo[key], {}
        for first, n in BP.parts[key]:
            front = max((g["f"][k] for k in range(first, first + n)), key=len)              # a board's baluster-cut face
            P = [g["v"][i] for i in front]
            if len(P) > 20 and keep(P):
                for z in (Z_OG + 0.02 + 0.855 * k / 200 for k in range(200)):
                    xs = [p[0] + (q[0] - p[0]) * (z - p[2]) / (q[2] - p[2]) for p, q in zip(P, P[1:] + P[:1]) if (p[2] <= z) != (q[2] <= z)]
                    out.setdefault(z, []).append((min(xs), max(xs)))
        return [sorted(r) for r in out.values()]
    open_ = []
    for a, b in NORTH_DOORS:
        R = rows(("OG", "OG_Verschlag"), lambda P: a <= P[0][0] <= b)
        gaps = [q[0] - p[1] for r in R for p, q in zip(r, r[1:])]
        assert all(len(r) == 9 for r in R) and all(abs(q[0] - p[1]) < 1e-6 for r in R[:23] + R[-23:] for p, q in zip(r, r[1:]))
        open_.append(sum(gaps) / len(R) / (b - a))
        assert max(gaps) < 0.089 and min(hi - lo for r in R for lo, hi in r) > 0.025
    assert abs(sum(open_) / 4 - 0.50) < 0.01 and 0.48 < min(open_) and max(open_) < 0.52, open_
    balcony = rows(("Balkone", "Balkon_OG_Sued"), lambda P: max(p[1] for p in P) - min(p[1] for p in P) < 1e-9)   # its south side
    assert 0.040 < max(q[0] - p[1] for r in balcony for p, q in zip(r, r[1:])) < 0.043


def test_glass_verschlag_as_the_other_variant():
    """The variant Glas of the north doors' parapets: one clear pane per door in the same reveal and of the same height as
    the boards, held by slim steel at both sides and along the top; the viewer shows the one or the other (SWAP group
    "bruestung", VARIANTS: chosen in a menu, boards first)."""
    ps = list(parts(("OG", "OG_Verschlag_Glas")))
    assert {m for m, _, _ in ps} == {"Glas", "Stahl"} and len(ps) == 4 * len(NORTH_DOORS)
    for a, b in NORTH_DOORS:
        own = [(m, lo, hi) for m, lo, hi in ps if lo[0] >= a and hi[0] <= b]
        (_, glo, ghi), = [p for p in own if p[0] == "Glas"]
        steel = [p for p in own if p[0] == "Stahl"]
        assert len(steel) == 3
        assert glo[0] < a + 0.05 and ghi[0] > b - 0.05 and glo[2] < Z_OG + 0.08 and SILL - 0.03 < ghi[2] < SILL
        assert 0.015 < ghi[1] - glo[1] < 0.025                                      # laminated safety glass
        assert all(lo[1] < glo[1] and hi[1] > ghi[1] for _, lo, hi in steel)        # the steel holds the pane's edge
        assert abs(max(hi[2] for _, _, hi in own) - SILL) < 1e-9
        assert min(lo[2] for _, lo, _ in own) > Z_OG + 0.01
        assert max(hi[1] for _, _, hi in own) < D_OUT
        door = max(hi[1] for _, lo, hi in parts(("OG", "OG_Fenster_Tueren")) if lo[0] >= a - 1e-6 and hi[0] <= b + 1e-6
                   and lo[1] > D_OUT - 0.41)
        assert min(lo[1] for _, lo, _ in own) > door + 0.01
    assert BP.swap["OG_Verschlag"] == ("bruestung", False) and BP.swap["OG_Verschlag_Glas"] == ("bruestung", True)
    assert BP.variants == [{"group": "bruestung", "title": "Brüstung Nord", "sides": ["Bretter", "Glas"]}]
    assert BP.layers["OG_Verschlag_Glas"] == "haus" and "OG_Verschlag_Glas" not in BP.furniture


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
    for name, rect in (("Sued", (2.358, W_OUT + 4.0, -2.6, 0.0)), ("Nord", (0.17, 5.86, D_OUT, 14.08))):
        kx0, kx1, ky0, ky1, _, top = bbox(("Umgebung", "Kies_" + name))
        assert all(abs(p - q) < 1e-9 for p, q in zip((kx0, kx1, ky0, ky1), rect)), name
        assert -0.05 < top < 0
        assert "Kies_" + name in house_core.NO_GRASS and "Kiessaum_" + name not in house_core.NO_GRASS
        s = bbox(("Umgebung", "Kiessaum_" + name))
        assert s[0] < kx0 - 0.2 and s[5] < top                                       # wider, just below the gravel
        # the south one ends flush with the east paving (request 2026-12-27), the north one runs out there too
        assert abs(s[1] - x1) < 1e-9 if name == "Sued" else s[1] > kx1 + 0.2
        assert {"Kies_" + name, "Kiessaum_" + name} <= set(house_core.PLAN["ground"])
        assert all(BP.layers[k + name] is None for k in ("Kies_", "Kiessaum_"))
    assert bbox(("Umgebung", "Kiessaum_Sued"))[2] < -2.9 and bbox(("Umgebung", "Kiessaum_Nord"))[3] > 14.3
    # the ground outside the gravel's edge keeps its grass: a spot south of the old terrace and of the old annex
    for x, y in ((17.5, -4.0), (-1.5, 2.0)):
        assert not any(a < x < b and c < y < d for a, b, c, d in BP.garden.no_grass)


def test_gravel_along_the_back():
    """Request 2026-12-27: gravel at the back of the house too, before the back door and the annex's door, from the bed to
    the SW corner, running out raggedly into the lawn."""
    x0, x1, y0, y1, _, top = bbox(("Umgebung", "Kies_West"))
    assert -1.5 < x0 < -1.0 and abs(x1 + 0.025) < 1e-9                                # up to the boards
    assert abs(y0 - 0.225) < 1e-9 and abs(y1 - bbox(("Umgebung", "Beet_West"))[2]) < 1e-9
    assert -0.05 < top < 0
    s = bbox(("Umgebung", "Kiessaum_West"))
    assert s[0] < x0 - 0.2 and s[2] < y0 - 0.1 and abs(s[1] - x1) < 1e-9 and s[5] < top
    assert "Kies_West" in house_core.NO_GRASS and "Kiessaum_West" not in house_core.NO_GRASS
    assert {"Kies_West", "Kiessaum_West"} <= set(house_core.PLAN["ground"])


def test_lamps_either_side_of_the_annex_door():
    """Request 2026-12-27: like the two beside the back door: same wall plane, height and distance from the door."""
    west = sorted((y, x, z) for x, y, z in BP.outside_lights if x < 0)
    assert len(west) == 4 and len({(round(x, 6), round(z, 6)) for _, x, z in west}) == 1
    (a, b), (c, d) = [y for y, *_ in west[:2]], [y for y, *_ in west[2:]]
    assert abs((a + b) / 2 - 3.90) < 1e-6                                             # centred on the annex door
    assert abs((3.43 - a) - (7.408 - c)) < 0.02 and abs((b - 4.37) - (d - 8.377)) < 0.02   # clear of the door's frame


def test_all_gravel_has_the_same_light_tone():
    """Request 2026-12-27: the gravel whiter, everywhere: no gravel part is shaded darker by its rnd."""
    lo, hi, _ = house_core.MAT_DEF["Kies"]["speck"]
    assert min(lo) > 0.4 and min(hi) > 0.75 and min(house_core.MAT_DEF["Kiesel"]["rgba"][:3]) > 0.65
    assert {r for g in BP.geo.values() for m, r in zip(g["m"], g["r"]) if m == "Kies"} == {0.5}


def test_no_joint_bed_over_the_gravel_strip():
    """The east paving's dark joint bed ends at the gravel strip; it lay over it and hid the gravel."""
    strips = [(lo, hi) for _, lo, hi in parts(("Umgebung", "Kiesstreifen"))]
    for _, lo, hi in (p for p in parts(("Umgebung", "Terrasse")) if p[0] == "Fuge"):
        assert not any(all(lo[k] < b[k] - 1e-6 and hi[k] > a[k] + 1e-6 for k in (0, 1)) for a, b in strips), (lo, hi)


def test_paved_path_from_the_back_door():
    """Request 2026-12-27: a paved path, about 20 m long, leads from the back door straight away from the house: granite
    slabs with joints as on the east side, on top of the gravel, no grass on it, clear of the bed and the windrose."""
    x0, x1, y0, y1, _, top = bbox(("Umgebung", "Weg"))
    assert abs(x1 + 0.025) < 1e-9 and 19.5 < x1 - x0 < 20.5 and x0 > house_core.GROUND[0]
    assert y0 < 7.408 and y1 > 8.377 and y1 - y0 < 1.5 and y1 < house_core.BED_WEST[2]          # as wide as the door
    ps = list(parts(("Umgebung", "Weg")))
    slabs = [(lo, hi) for m, lo, hi in ps if m == "Granit"]
    assert {m for m, _, _ in ps} == {"Granit", "Fuge"} and len(slabs) > 40
    assert all(hi[k] - lo[k] > 0.25 for lo, hi in slabs for k in (0, 1))                          # no slivers
    for i, (a, b) in enumerate(slabs):
        assert not any(a[0] < d[0] and b[0] > c[0] and a[1] < d[1] and b[1] > c[1] for c, d in slabs[i + 1:])
    assert bbox(("Umgebung", "Kies_West"))[5] < top < 0
    assert "Weg" in house_core.NO_GRASS and "Weg" in house_core.PLAN["ground"] and BP.layers["Weg"] is None
