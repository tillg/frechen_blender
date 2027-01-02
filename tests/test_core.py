"""house_core: the pure-Python description of the house (no bpy)."""
import json, math, sys

import pytest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "code"))
import house_core, ofen, waschkueche  # noqa: E402

BP = house_core.build()


def test_build_runs_without_bpy():
    assert "bpy" not in sys.modules
    assert ("EG", "EG_Waende") in BP.geo
    assert any(c == "Dach" for c, _ in BP.geo)


def test_build_is_deterministic():
    assert house_core.build().geo == BP.geo


CODE = Path(__file__).resolve().parent.parent / "code"


def test_paint_and_room_lights_live_in_the_core():
    ral9010, ral5014 = (241, 236, 225), (99, 125, 150)
    assert house_core.PAINT == {"Putz": ral9010, "Rahmen": ral9010, "Laden": ral5014, "Front": ral5014}
    assert len(house_core.ROOM_LIGHTS) == 1 and len(BP.wall_lights) == 31 + 38   # 2027-01-02: 2 fewer beside the hood; OG (#33, #32, 2026-11-25: Flur mirror's 2 gone; 2026-12-30: 2 over the Schlafzimmer's nightstands), EG (#22, #34; #61: 29 Wandlampen + the Ofen bed's; #65: 13 gone; #66: the Bad's mirror 2 for 29, the Küche's 13 for 8 and 14; #87: 2 in the annex; #131: 4 of the Küche/Essen gone; 2026-12-03: 4 over the Tafel for 21, 22)
    assert BP.paint == house_core.PAINT and BP.room_lights == house_core.ROOM_LIGHTS
    assert "RAL =" not in (CODE / "paint.py").read_text()
    assert "ROOM_LIGHTS =" not in (CODE / "film.py").read_text()


def test_room_light_height_and_film_constants_come_from_the_core():
    """ADR-001-XEWL: film.py and the viewer read these facts, they don't repeat them."""
    assert house_core.ROOM_LIGHT_H == 2.1
    film = (CODE / "film.py").read_text()
    assert "z + 2." not in film and "Z_OG =" not in film and "HOUSE_C =" not in film


def test_annex_boards_are_wood():
    assert "Laden" not in BP.geo[("EG", "EG_Anbau")]["m"]
    assert "EG_Anbau" not in (CODE / "paint.py").read_text()


def part_bbox(g, first, n):
    pts = [g["v"][i] for f in g["f"][first:first + n] for i in f]
    return [min(p[k] for p in pts) for k in range(3)], [max(p[k] for p in pts) for k in range(3)]


BOARDS = {"EG": ("EG", "Laeden_Querbretter"), "OG": ("OG", "OG_Laeden_Querbretter")}


def test_cross_boards_four_boxes_per_shutter_in_its_storey():
    """The OG boards live in the OG collection, so the viewer's "Nur EG" cutaway hides them."""
    for c, key in BOARDS.items():
        shutters = len(BP.parts[(c, c + "_Laeden")])
        boards = BP.parts[key]
        assert shutters > 0 and len(boards) == 4 * shutters, c
        g = BP.geo[key]
        assert set(g["m"]) == {"Rahmen"}
        for first, n in boards:
            lo, hi = part_bbox(g, first, n)
            size = sorted(round(hi[k] - lo[k], 6) for k in range(2))
            assert round(hi[2] - lo[2], 6) == 0.1 and size[0] == 0.012
            assert (hi[2] < house_core.Z_OG) == (c == "EG")


def test_cross_boards_dont_shift_rnd(monkeypatch):
    monkeypatch.setattr(house_core, "build_cross_boards", lambda: None)
    plain = house_core.build()
    for key, g in plain.geo.items():
        assert BP.geo[key]["r"] == g["r"], key


FIX = json.loads((Path(__file__).parent / "fixtures" / "garden_blender.json").read_text())
WR_NAMES = ("Windrose", "WR_N", "WR_O", "WR_S", "WR_W")


def close(a, b, tol=1e-4):
    return all(abs(x - y) < tol for x, y in zip(a, b))


def test_garden_no_grass_equals_todays_house_rects():
    want = [r for n, r in FIX["rects"].items() if n not in WR_NAMES]
    got = BP.garden.no_grass
    assert len(got) == len(want) and all(close(a, b) for a, b in zip(got, want))


def test_garden_windrose_rects():
    wr = BP.garden.windrose
    assert len(wr) == 5 and close(wr[0], FIX["rects"]["Windrose"])
    for (x0, x1, y0, y1), name in zip(wr[1:], WR_NAMES[1:]):
        a, b, c, d = FIX["rects"][name]
        assert x0 < (a + b) / 2 < x1 and y0 < (c + d) / 2 < y1, name


def test_garden_density():
    d, (hx, hy) = house_core.density, house_core.HOUSE_C
    assert d(hx, hy) == 1 and abs(d(hx + house_core.FAR + 1, hy) - house_core.FAR_DENS) < 1e-12
    vals = [d(hx + r / 10, hy) for r in range(0, 400)]
    assert all(a >= b for a, b in zip(vals, vals[1:]))


def test_garden_clump_is_todays():
    cl = BP.garden.clump
    assert len(cl["v"]) == 6 * 4 * 2 and min(cl["h"]) == 0 and max(cl["h"]) == 1
    assert all(close(a, b, 1e-6) for a, b in zip(cl["v"], FIX["clump_v"]))
    assert [list(f) for f in cl["f"]] == FIX["clump_f"]


def test_garden_shrubs():
    sh = BP.garden.shrubs
    assert sh == house_core.build().garden.shrubs                       # deterministic
    for bed in ("Beet_Ost", "Beet_West"):
        x0, x1, y0, y1 = [v + s for v, s in zip(FIX["rects"][bed], (0.05, -0.05, 0.05, -0.05))]
        ys = sorted(y for x, y, r, h in sh if x0 < x < x1 and y0 < y < y1)
        gaps = [b - a for a, b in zip(ys, ys[1:])]
        assert len(ys) >= 3 and all(0.57 < g < 0.67 or 1.15 < g < 1.33 for g in gaps), bed
        assert all(1.15 < g for g in gaps[2::3]) and all(g < 0.67 for i, g in enumerate(gaps) if i % 3 != 2)


def test_parts_cover_all_faces():
    for key, g in BP.geo.items():
        nxt = 0
        for first, n in BP.parts[key]:
            assert first == nxt and n > 0, key
            nxt += n
        assert nxt == len(g["f"]), key


def test_ofen_submodel_after_the_sketches():
    """input/2026-11-04 input; #63 (input/2026-11-28 input/ofen_dreieck_optionen.svg, variant B): the stove a triangle in
    the corner, legs 1.00 along the Flur wall (x = 0) and the west wall (y = 0), its front (141) on the hypotenuse facing
    the room at 45°, 1.15 m high, its top edge along the front rounded; the fire door (65) centred in the front, an arch
    under it, open underneath on legs; the bed above it straight, 0.70 wide and 1.90 long along the Flur wall (sketch:
    2.00, shortened for the Stube door), underside at 1.45 m, one rim board along its free side, a post and a ladder at
    the foot; the benches where they stood: beside the stove along the Flur wall and 1.60 along the west wall, 70 cm
    clear of the fire door. Corner of the room at the origin, walls along +x and +y."""
    bp = house_core.build_ofen()
    assert {c for c, _ in bp.geo} == {"Ofen"}
    a = ofen.OFEN_A
    assert (a, ofen.OFEN_BED_W) == (1.00, 0.70)

    def bbox(name):
        v = bp.geo[("Ofen", name)]["v"]
        return [round(min(p[k] for p in v), 3) for k in range(3)], [round(max(p[k] for p in v), 3) for k in range(3)]

    assert bbox("Ofen_Koerper") == ([0, 0, 0], [a, a, 1.15])
    v = bp.geo[("Ofen", "Ofen_Koerper")]["v"]
    assert all(x + y <= a + 1e-9 for x, y, z in v)                        # a triangle: nothing beyond the front
    r, H = ofen.OFEN_ASSUMED["r"], ofen.OFEN_H
    top = [(x, y) for x, y, z in v if z > H - 1e-9]                       # top edge rounded: the top face
    assert top and all(x + y <= a - r * 2 ** 0.5 + 0.003 for x, y in top)  # inset by r from the front
    assert min(x for x, y in top) == 0 and min(y for x, y in top) == 0    # but reaches the walls
    door = bp.geo[("Ofen", "Ofen_Feuertuer")]["v"]                        # in the front, centred, 65 wide, facing 45°
    assert all(a - 1e-6 <= x + y <= a + 0.04 * 2 ** 0.5 + 1e-6 for x, y, z in door)
    front = [(x, y) for x, y, z in door if abs(x + y - a) < 1e-6]
    assert abs(max(math.dist(p, q) for p in front for q in front) - 0.65) < 1e-6
    assert abs(sum(x - y for x, y in front) / len(front)) < 1e-6 and abs(max(z for *_, z in door) - 1.05) < 1e-9
    floor = [(x, y) for x, y, z in v if z == 0]                           # open underneath: only the legs on the floor
    tl = ofen.OFEN_ASSUMED["leg"]
    assert all(x + y >= a - tl * 2 ** 0.5 - 1e-9 for x, y in floor)
    c = a / 2                                                             # the arch under the door: 50 wide
    assert any(abs(math.dist((x, y), (c, c)) - 0.25) < 1e-6 and abs(x + y - a) < 1e-9 for x, y in floor)
    bank = bp.geo[("Ofen", "Ofen_Bank")]["v"]
    right = [p for p in bank if p[1] > 1.2]                               # beside the stove, along the Flur wall
    left = [p for p in bank if p[0] > 1.2]                                # along the west wall
    span = lambda ps, k: round(max(p[k] for p in ps) - min(p[k] for p in ps), 3)
    assert span(right, 1) == 0.6 and max(p[0] for p in right) <= 0.7
    assert span(left, 0) == 1.6 and span(left, 1) == 0.6 and max(p[1] for p in left) <= 0.7
    assert len(left) + len(right) == len(bank)
    assert min(p[0] for p in left) - a / 2 >= 0.70 and min(p[1] for p in right) > a   # clear of the fire door, the stove
    lo, hi = bbox("Ofen_Bett")
    assert lo[:2] == [0, 0] and hi[:2] == [0.7, 1.9]                       # straight, 70 wide
    bed = bp.geo[("Ofen", "Ofen_Bett")]["v"]
    assert round(min(z for x, y, z in bed if y < 1.2 and x < 0.5), 3) == 1.45
    g, BL = bp.geo[("Ofen", "Ofen_Bett")], ofen.OFEN_BED_L                # foot end: 3 rungs from the wall to the post
    rungs = []
    for first, n in bp.parts[("Ofen", "Ofen_Bett")]:
        ps = [g["v"][i] for f in g["f"][first:first + n] for i in f]
        lo = [min(p[k] for p in ps) for k in range(3)]; hi = [max(p[k] for p in ps) for k in range(3)]
        if lo[0] < 0.02 and abs(hi[0] - 0.62) < 1e-9 and lo[1] >= BL - 0.08 - 1e-9 and hi[2] < 1.4:
            rungs.append((lo[2] + hi[2]) / 2)
    assert len(rungs) == 3 and all(abs(z - ofen.OFEN_BED * k / 4) < 1e-9 for z, k in zip(sorted(rungs), (1, 2, 3)))
    rim = bp.geo[("Ofen", "Ofen_Bettrand")]["v"]                          # rim: the free long side only
    top, bottom = max(z for *_, z in rim), min(z for *_, z in rim)
    assert bottom == 1.49 and abs(top - (1.49 + 0.05)) < 1e-9
    assert len(bp.parts[("Ofen", "Ofen_Bettrand")]) == 1 and min(x for x, y, z in rim) > 0.6
    assert min(y for x, y, z in rim) >= 0.1 - 1e-9 and max(y for x, y, z in rim) <= 1.8 + 1e-9
    assert bp.dims and all(len(d) == 3 for d in bp.dims)
    assert {"Ofen 100", "100", "Front 141", "Bett 190", "70"} <= {t for _, _, t in bp.dims}


def test_ofen_bed_mattress_without_blanket():
    """On the bed above the Ofen: a very thin cream mattress inside the rim; no blanket (the red
    checked one was removed on request)."""
    bp = house_core.build_ofen()
    g = bp.geo[("Ofen", "Ofen_Bettzeug")]
    zp = ofen.OFEN_BED + 0.04                                             # platform top
    mat_of = {}                                                           # vertex -> materials of its faces
    for f, mat in zip(g["f"], g["m"]):
        for i in f:
            mat_of.setdefault(i, set()).add(mat)
    matt = [g["v"][i] for i, ms in mat_of.items() if "Creme" in ms]
    assert matt and round(min(z for *_, z in matt), 3) == round(zp, 3)   # lies on the platform
    assert max(z for *_, z in matt) - zp <= 0.05                          # very thin
    assert all(x <= 1.2 - 0.025 and y <= ofen.OFEN_BED_L and x >= 0 and y >= 0
               and (x + y <= 1.9 - 0.025 * 2 ** 0.5 if y <= 1.2 else x <= 0.7 - 0.025)
               for x, y, _ in matt)                                       # inside the rim
    assert set(g["m"]) == {"Creme"}                                       # no blanket
    assert not {"Karo", "KaroHell"} & set(house_core.MAT_DEF)


def test_ofen_built_into_the_stube():
    """The Ofen sub-model sits in the Stube's NW corner (plan: "Kachelofen"), rotated so the bed runs
    along the north wall towards the Stube door and the long bench along the west wall; it replaces
    the old Ofenbett and its fire window to the Flur. No dimension lines in the house."""
    assert not any(c == "Ofen" for c, _ in BP.geo) and ("EG", "EG_Ofenbett") not in BP.geo
    assert BP.dims == ()
    names = {n for c, n in house_core.build_ofen().geo if not n.startswith("Ofen_Boden")}   # the page's own floor (#99) aside
    assert {("EG", "EG_" + n) for n in names} <= set(BP.geo)
    house_core.build()                                                    # restore the registries

    def bbox(name):
        v = BP.geo[("EG", name)]["v"]
        return [round(min(p[k] for p in v), 3) for k in range(3)], [round(max(p[k] for p in v), 3) for k in range(3)]

    assert bbox("EG_Ofen_Koerper") == ([9.06, 4.845, 0], [10.06, 5.845, 1.15])    # the triangle in the corner (#63)
    fire = next(f for f in BP.fires if f["collection"] == "EG" and not f.get("back") and 9 < f["base"][0] < 10.1)
    assert abs(fire["u"][0] - 2 ** -0.5) < 1e-9 and abs(fire["u"][1] - 2 ** -0.5) < 1e-9   # its front faces the room (SE)
    assert bbox("EG_Ofen_Bett")[1][0] <= 11.004 - 0.04                     # clear of the Stube door
    assert bbox("EG_Ofen_Bank")[0][1] >= 2.938 + 0.1                       # clear of the passage to Essen
    g = BP.geo[("EG", "EG_Ofen_Bank")]                                   # grain along the seats
    tops = {m for f, m in zip(g["f"], g["m"]) if all(abs(g["v"][i][2] - 0.45) < 1e-9 for i in f)}
    assert tops == {"FichteY"}
    assert "FichteX" in BP.geo[("EG", "EG_Ofen_Bett")]["m"]               # bed runs along x now


def test_bibliothek_piano_desk_and_werkstattofen():
    """Bibliothek (Musikraum + Büro): grand piano turned 30° to the left (counter-clockwise from
    above) and then 180° in place (keyboard and bench to the north), desk between the two north french doors (cherry top 10.943 .. 12.843, #10), and a
    small workshop stove (input/2026-11-03 input/werkstattofen.jpeg) in the corner of the Flur wall
    and the wall stub at the offener Kamin, turned 45° to face the room."""
    g = BP.geo[("EG", "EG_Moebel")]
    on = lambda mat: {i for f, m in zip(g["f"], g["m"]) if m == mat for i in f}
    keys = [g["v"][i] for i in on("Keramik")]                            # white keys: one long box
    top = [(x, y) for x, y, z in keys if z == max(p[2] for p in keys)]
    (ax, ay), (bx, by) = next((p, q) for p in top for q in top if 1.09 < math.dist(p, q) < 1.105)  # long edge, 1.10
    assert abs(math.degrees(math.atan2(by - ay, bx - ax)) % 180 - 30) < 0.5        # 15°, then "etwas mehr"
    assert sum(y for _, y, _ in keys) / len(keys) > 11.4      # then 180° (2026-11-08): keyboard to the north
    t = BP.geo[("EG", "EG_Schreibtisch")]
    desk = [(x, y) for x, y, z in t["v"] if z == 0.75]
    assert round(min(x for x, _ in desk), 3) == 10.943 and round(max(x for x, _ in desk), 3) == 12.843
    assert max(y for _, y in desk) <= 12.473
    ofen = BP.geo[("EG", "EG_Werkstattofen")]
    lo = [round(min(p[k] for p in ofen["v"]), 3) for k in range(3)]
    hi = [round(max(p[k] for p in ofen["v"]), 3) for k in range(3)]
    assert 9.351 + 0.09 < lo[0] < 9.351 + 0.15 and 8.876 + 0.09 < lo[1] < 8.876 + 0.15   # in the corner
    assert 1.0 <= hi[2] <= 1.1 and 0.55 < hi[0] - lo[0] < 0.65                      # turned 45° (2026-11-08)
    (fire,) = [f for f in house_core.FIRES if 9.351 < f["base"][0] < 10.2 and 8.876 < f["base"][1] < 9.8]
    assert abs(fire["u"][0] + fire["u"][1]) < 1e-6 and fire["u"][0] > 0.7          # front (along u) faces NE
    assert {"Eisen", "Ofenglas"} <= set(ofen["m"])          # its fire: FIRES (test_fires_...)
    assert "EG_Werkstattofen" not in BP.furniture                        # built in, like the Ofen


def test_schlafen_se_headboard_wall_and_werkstattofen():
    """Master bedroom (OG, SE): the headboard block (divider + cupboard) is now a plain 15 cm
    wall right behind the bed, 1.20 m high; a second workshop stove like the Bibliothek's stands
    in the corner between the Bad wall (x 8.72) and the WC wall (y 3.84), turned to face the room."""
    zo = house_core.Z_OG

    def part_boxes(key):
        g = BP.geo[key]
        for first, n in BP.parts[key]:
            vs = [g["v"][i] for f in g["f"][first:first + n] for i in f]
            yield [round(min(p[k] for p in vs), 3) for k in range(3)], [round(max(p[k] for p in vs), 3) for k in range(3)]

    assert not any(lo[0] < 11.47 and hi[0] > 10.86 and lo[1] < 3.98 and hi[1] > 0.98
                   for lo, hi in part_boxes(("OG", "OG_Moebel")))            # block gone
    assert ([11.48, 0.98, round(zo, 3)], [11.63, 3.98, round(zo + 1.2, 3)]) in list(part_boxes(("OG", "OG_Waende")))
    ofen = BP.geo[("OG", "OG_Werkstattofen")]
    lo = [min(p[k] for p in ofen["v"]) for k in range(3)]
    hi = [max(p[k] for p in ofen["v"]) for k in range(3)]
    assert 8.72 + 0.09 < lo[0] < 8.72 + 0.15 and 3.84 - 0.15 < hi[1] < 3.84 - 0.09   # in the corner
    assert 0.55 < hi[0] - lo[0] < 0.65 and 1.0 <= hi[2] - zo <= 1.1                 # turned 45°
    assert {"Eisen", "Ofenglas"} <= set(ofen["m"])          # its fire: FIRES (test_fires_...) and "OG_Werkstattofen" not in BP.furniture
    eg = BP.geo[("EG", "EG_Werkstattofen")]["v"]                                    # same stove
    assert len(eg) == len(ofen["v"])


def test_wandlampe_after_the_photo():
    """Issue #19: the Wandlampe after input/2026-11-13 input/wandlampe.png (brass, opal glass; maker:
    shade Ø 16, 11 high, reaching 21 from the wall): rosette on the wall, gooseneck arm, gallery, opal
    bell, every part a closed solid; its light (50 cm out from the wall at the bulb's height) is in WALL_LIGHTS; it
    draws nothing from the global random stream."""
    import random
    from collections import Counter
    hc = house_core
    hc.GEO.clear(); hc.PARTS.clear(); hc.WALL_LIGHTS.clear()
    state = random.getstate()
    hc.wandlampe("T", 2.0, 5.0, 0, 1, 1.70)                 # wall face y 5.0, facing north, rosette centre 1.70
    assert random.getstate() == state
    g = hc.GEO[("T", "T_Wandlampen")]
    solids = [(g["m"][a], g["f"][a:a + n]) for a, n in hc.PARTS[("T", "T_Wandlampen")]]
    for m, fs in solids:                                    # closed: every edge in two faces
        assert set(Counter(tuple(sorted((f[i], f[(i + 1) % len(f)]))) for f in fs for i in range(len(f))).values()) == {2}, m
    assert {m for m, _ in solids} == {"Messing", "Opalglas"}
    pts = lambda mat: [g["v"][i] for m, fs in solids if mat in (None, m) for f in fs for i in f]
    span = lambda ps, k: (min(p[k] for p in ps), max(p[k] for p in ps))
    shade, every = pts("Opalglas"), pts(None)
    (sx0, sx1), (sy0, sy1), (sz0, sz1) = (span(shade, k) for k in range(3))
    assert abs(sx1 - sx0 - 0.16) < 0.002 and abs(sy1 - sy0 - 0.16) < 0.002          # Ø 16
    assert abs(sz1 - sz0 - 0.11) < 0.005                                              # 11 high
    (ay0, ay1), (az0, az1) = span(every, 1), span(every, 2)
    assert ay0 >= 5.0 - 1e-9 and abs(ay1 - 5.0 - 0.21) < 0.005                         # on the wall, reach 21
    assert az1 - 1.70 <= 0.0855 and az1 - az0 <= 0.21                                 # under a 2.20 ceiling at 2.10
    assert [m for m, _ in solids].count("Messing") >= 3                                # rosette, arm, gallery
    assert len(hc.WALL_LIGHTS) == 1
    x, y, z = hc.WALL_LIGHTS[0]
    assert abs(x - (sx0 + sx1) / 2) < 1e-6 and abs(y - 5.50) < 1e-6 and sz0 < z < sz1   # 50 cm out, at the bulb's height
    assert hc.MAT_DEF["Opalglas"].get("night") is True and "Messing" in hc.MAT_DEF
    house_core.build()                                      # restore the registries


def test_outside_lights_at_the_lamp_bulbs():
    """Every gooseneck wall lamp records its filament centre (0.38 m out from the wall, 8.5 cm below the
    rosette) so the viewer can switch the lamps on at dusk; the filament glows only then."""
    assert len(BP.outside_lights) == 10
    assert (5.55, -0.38, 1.865) in [tuple(round(c, 3) for c in p) for p in BP.outside_lights]
    assert all(round(z, 3) == 1.865 for *_, z in BP.outside_lights)
    assert house_core.MAT_DEF["Gluehfaden"].get("night") is True


def test_regal_submodel():
    """code/regal.py ("Schrank im Büro") after the agreed drawing input/2026-11-11 input/buero_regal_v2.svg,
    at its own origin (the Bibliothek's inner SE corner): the Tegernsee bookcase (2.38 high) around the
    east window: 94 column (north), the middle 94 centred on the 90 window (base below, top 5 under
    the sill; bridge from 2.02 above the 2.00 head), 94 column (south); 30 / 48 free to the walls;
    depth 42, middle base 48; books in it. With the three wall pieces: east wall with the window, north
    wall with the balcony door, Flur wall with the Büro door (106, moved 50 west), whose leaf opened
    90 deg stands 10.5 in front of the south column, its levers 5.5."""
    import regal as r
    bp = house_core.build_regal()
    leaves = [pts for c, pts in house_core.LEAVES if c == "Regal"]
    doors = [d for d in house_core.DOORS if d["c"] == "Regal"]
    house_core.build()                                                    # restore the registries
    assert r.REGAL_AT == (14.575, 8.876) and bp.garden is None
    assert {c for c, _ in bp.geo} == {"Regal"}
    assert {n for _, n in bp.geo} == {"Regal_Moebel", "Regal_Waende", "Regal_Fenster_Tueren", "Regal_Innentueren",
                                      "Regal_Laeden", "Regal_Buerotuer", "Regal_Laeden_Querbretter",
                                      "Regal_Boden", "Regal_Bodenbelag"}                          # the page's floor (#99)
    # the leaf is an object of its own, hinged at the east jamb's lining, swinging 90 deg to shut
    x0, y0 = r.REGAL_AT
    assert bp.swing == {"Regal_Buerotuer": 90.0}
    assert bp.pivot["Regal_Buerotuer"] == pytest.approx((r.TUER[1] - 0.025 - x0, r.FS - y0, 0.0))
    cm = lambda a, b: round(abs(b - a) * 100)
    case = [(m, [lo[0] + x0, lo[1] + y0, lo[2]], [hi[0] + x0, hi[1] + y0, hi[2]])
            for m, lo, hi in _parts(bp, ("Regal", "Regal_Moebel"))]
    wa, wb, sill, head = r.FENSTER[:4]
    assert (cm(wa, wb), cm(r.S0, r.M0), cm(r.M0, r.M1), cm(r.M1, r.N1)) == (90, 94, 94, 94)
    assert abs((r.M0 + r.M1) / 2 - (wa + wb) / 2) < 1e-9 and r.M0 < wa and r.M1 > wb
    assert (cm(r.FS, r.S0), cm(r.N1, r.FN)) == (48, 30)
    assert max(hi[2] for _, _, hi in case) == pytest.approx(2.38) and min(lo[2] for _, lo, _ in case) == 0.0
    cols = [lo[0] for _, lo, hi in case if hi[1] <= r.M0 + 1e-6 or lo[1] >= r.M1 - 1e-6 or lo[2] >= r.CORN - 1e-6]
    assert max(hi[0] for _, _, hi in case) < 14.575 and min(cols) == pytest.approx(14.575 - 0.42 - 0.045)   # knobs
    assert min(lo[1] for _, lo, _ in case) == pytest.approx(r.S0 - 0.03) and max(hi[1] for _, _, hi in case) == pytest.approx(r.N1 + 0.03)
    win = [(lo, hi) for _, lo, hi in case if lo[1] < wb and hi[1] > wa]
    assert not any(lo[2] < head and hi[2] > sill for lo, hi in win)       # the window stays free
    assert max(hi[2] for lo, hi in win if hi[2] < sill) == pytest.approx(0.95)
    assert min(lo[2] for lo, hi in win if lo[2] > head) == pytest.approx(2.02)
    base = [lo[0] for lo, hi in win if hi[2] < sill]
    assert min(base) == pytest.approx(14.575 - 0.48 - 0.045)               # 48 deep, its knobs in front
    assert {"NussX", "NussZ", "Buecher", "Eisen"} == {m for m, _, _ in case}
    assert sum(m == "Buecher" for m, _, _ in case) >= 150
    # walls: window, balcony door, the Büro door 106 at 13.017 .. 14.075, the old opening's east part closed
    H = (lambda p: [m for m, lo, hi in _parts(bp, ("Regal", "Regal_Waende"))
                    if lo[0] - 1e-6 <= p[0] - x0 <= hi[0] + 1e-6 and lo[1] - 1e-6 <= p[1] - y0 <= hi[1] + 1e-6
                    and lo[2] < p[2] < hi[2]])
    assert H((14.7, 10.76, 1.5)) == [] and H((14.7, 10.76, 0.5)) == ["Putz"] and H((14.7, 9.5, 1.5)) == ["Putz"]
    assert H((13.3, 12.6, 1.0)) == [] and H((14.2, 12.6, 1.0)) == ["Putz"]
    assert r.TUER[:2] == pytest.approx((13.017, 14.075)) and cm(*r.TUER[:2]) == 106
    assert H((13.5, 8.7, 1.0)) == [] and H((14.3, 8.7, 1.0)) == ["Putz"] and H((12.8, 8.7, 1.0)) == ["Putz"]
    # the leaf, opened 90 deg, reaches past the column's start and stays clear of it, levers too
    assert len(leaves) == 1 and len(doors) == 1
    xs = [p[0] + x0 for p in leaves[0]]
    assert max(p[1] + y0 for p in leaves[0]) > r.S0
    assert r.XF - max(xs) == pytest.approx(0.105)
    assert r.XF - (doors[0]["leaf"][1][0] + x0) == pytest.approx(0.055)                  # its levers
    texts = [t for *_, t in bp.dims]
    for t in ("48 frei", "Säule 94", "Mitte 94", "30 frei", "Fenster 90", "Unterteil 95", "Brücke 36", "Höhe 238",
              "Tiefe 42", "Tür 106", "10,5 Luft", "39 frei"):
        assert t in texts, t


def test_regal_built_into_the_house():
    """The bookcase stands in the house at REGAL_AT, every part the same (furniture: EG_Moebel, stage
    Eingerichtet); the window, the balcony door and the Büro door are the sub-model's; the old
    bookcase on the Flur wall is gone; no furniture in the moved door's swing."""
    import regal as r
    sub = house_core.build_regal()
    house_core.build()                                                    # restore the registries
    x0, y0 = r.REGAL_AT
    assert _solids(sub, ("Regal", "Regal_Moebel"), x0, y0) <= _solids(BP, ("EG", "EG_Moebel"))
    for n in ("Fenster_Tueren", "Innentueren", "Laeden", "Buerotuer"):
        assert _solids(sub, ("Regal", "Regal_" + n), x0, y0) <= _solids(BP, ("EG", "EG_" + n)), n
    assert BP.swing["EG_Buerotuer"] == 90.0 and BP.pivot["EG_Buerotuer"] == pytest.approx((r.TUER[1] - 0.025, r.FS, 0.0))
    assert "EG_Moebel" in BP.furniture
    assert not any(m == "Buecher" and lo[1] < 9.3 and hi[0] < 13.6 and lo[0] > 10.5
                   for m, lo, hi in _parts(BP, ("EG", "EG_Moebel")))                               # old bookcase
    leaf = [pts for c, pts in house_core.LEAVES if c == "EG" and abs(max(p[0] for p in pts) - (r.TUER[1] - 0.025)) < 0.01]
    assert len(leaf) == 1
    a, b = r.TUER[:2]
    for o in sorted(n for n in BP.furniture if n.startswith("EG_")):     # the swing's quarter circle
        for m, lo, hi in _parts(BP, ("EG", o)):
            assert not (lo[0] < b and hi[0] > b - (b - a) and lo[1] < r.FS + (b - a) and hi[1] > r.FS and lo[2] < 2.0), (o, lo)


def test_vitrine_52_in_the_nw_corner_behind_the_piano():
    """Request 2026-11-11: the Tegernsee set's narrow 52 element (a vitrine: base cabinet, glass door
    with glass shelves and wine glasses, cornice; 2.38 high, 42 deep) stands on the wall opposite the
    bookcase, behind the piano on the right: in the Bibliothek's NW corner (west wall x north wall),
    front to the east, clear of the piano and of the north window. Furniture (EG_Moebel)."""
    import regal as r
    xw, yn = r.VITRINE_AT
    assert (xw, yn) == (6.174, 12.473)
    box = [(m, lo, hi) for m, lo, hi in _parts(BP, ("EG", "EG_Moebel"))
           if lo[0] > xw - 1e-6 and hi[0] < 6.75 and lo[1] > 11.8 and hi[1] <= yn + 1e-6]
    xs = [lo[0] for _, lo, _ in box] + [hi[0] for _, _, hi in box]
    ys = [lo[1] for _, lo, _ in box] + [hi[1] for _, _, hi in box]
    assert min(xs) == pytest.approx(xw + 0.005) and max(ys) == pytest.approx(yn - 0.005)          # 5 mm off the walls
    case = [(m, lo, hi) for m, lo, hi in box if m.startswith("Nuss")]
    assert min(lo[1] for _, lo, _ in case) == pytest.approx(yn - 0.005 - 0.52 - 0.03)            # 52 + cornice
    assert max(hi[0] for _, _, hi in case) == pytest.approx(xw + 0.005 + 0.42 + 0.03)            # 42 + cornice
    assert max(hi[2] for _, _, hi in box) == pytest.approx(2.38)
    assert sum(m == "Glas" for m, _, _ in box) >= 12                                              # door, shelves, glasses
    piano = [(lo, hi) for m, lo, hi in _parts(BP, ("EG", "EG_Moebel")) if m == "Klavierlack"]
    assert max(xs) < min(lo[0] for lo, _ in piano) and max(xs) < 6.953                           # piano, north window


def _folded(bp, key, deg):
    """(down-state part box, vertices) per Part of object key, turned by deg/90 of its CRANK angle about
    the x axis through its PIVOT (deg 90: folded up); an object with a FOLD first folds about its own
    hinge (x) by the same share of its angle."""
    def rx(p, c, a):                                                      # turn p about the x axis through c
        y, z = p[1] - c[1], p[2] - c[2]
        return (p[0], c[1] + y * math.cos(a) - z * math.sin(a), c[2] + y * math.sin(a) + z * math.cos(a))
    g, piv = bp.geo[key], bp.pivot[key[1]]
    hinge, _, fdeg = (bp.fold or {}).get(key[1], (piv, None, 0.0))
    (axis, cdeg) = bp.crank[key[1]]
    assert axis == (1, 0, 0)
    move = lambda p: rx(rx(p, hinge, math.radians(fdeg * deg / 90)), piv, math.radians(cdeg * deg / 90))
    for (m, lo, hi), (first, n) in zip(_parts(bp, key), bp.parts[key]):
        yield (m, lo, hi), [move(g["v"][i]) for f in g["f"][first:first + n] for i in f]


def test_schrankbett_submodel():
    """Issue #7: code/schrankbett.py, the Yoga room's wall bed at its own origin (the room's inner NW
    corner since 2026-11-25: west wall x north wall; the room at y < 0, floor slab at z 0, 2.20 high):
    request 2026-11-25: on the north wall (opposite the old place by the Yoga door), slid into the corner
    with the west outer wall, no side cabinets, the bed 1.40 wide. A case 45 deep from the west wall, just
    as wide as the 1.46 niche plus its two sides, up to 3 mm under the ceiling, a Blende over the niche;
    the bed (lying area 1.40 x 2.00, one mattress) built folded down, an object of its own that folds up
    towards the north wall, -90 deg about x (CRANK); its feet an object of their own on the same axis that
    also fold onto the underside (FOLD +90 deg about their hinge); the underside framed with six raised
    panels like the doors (request 2026-11-13). With the pieces of the west wall (window) and the north wall."""
    import schrankbett as s
    bp = house_core.build_schrankbett()
    house_core.build()                                                    # restore the registries
    assert s.SCHRANKBETT_AT == (0.31, 12.485) and bp.garden is None
    assert {c for c, _ in bp.geo} == {"Schrankbett"}
    assert {"Schrankbett_Moebel", "Schrankbett_Klappbett", "Schrankbett_Klappfuesse", "Schrankbett_Waende"} <= {n for _, n in bp.geo}
    assert bp.crank == {"Schrankbett_Klappbett": ((1, 0, 0), -90), "Schrankbett_Klappfuesse": ((1, 0, 0), -90)}
    assert bp.pivot["Schrankbett_Klappfuesse"] == bp.pivot["Schrankbett_Klappbett"]
    (hx, hy, hz), axis, deg = bp.fold["Schrankbett_Klappfuesse"]
    assert list(bp.fold) == ["Schrankbett_Klappfuesse"] and axis == (1, 0, 0) and deg == 90
    assert hz == pytest.approx(s.ZU)                                     # hinged at the underside
    case = list(_parts(bp, ("Schrankbett", "Schrankbett_Moebel")))
    wood = [(lo, hi) for m, lo, hi in case if m != "Metall"]
    assert min(lo[0] for lo, _ in wood) == pytest.approx(0.0)            # in the corner with the west wall
    assert max(hi[1] for _, hi in wood) == pytest.approx(-0.005) and min(lo[1] for lo, _ in wood) == pytest.approx(-0.45)
    assert min(lo[2] for lo, _ in wood) == pytest.approx(0.012) and max(hi[2] for _, hi in wood) == pytest.approx(2.197)
    # the niche: what crosses the line z 1.0, y -0.2 is the two sides; between them 1.46 free, nothing beyond
    xs = sorted((lo[0], hi[0]) for lo, hi in wood if lo[1] < -0.2 < hi[1] and lo[2] < 1.0 < hi[2])
    assert len(xs) == 2
    n0, n1 = xs[0][1], xs[1][0]
    assert n1 - n0 == pytest.approx(1.46) and max(hi[0] for _, hi in wood) == pytest.approx(1.46 + 2 * 0.019)
    blende = [(lo, hi) for lo, hi in wood if lo[0] <= n0 + 1e-6 and hi[0] >= n1 - 1e-6 and lo[2] > 2.0]
    assert blende and min(lo[1] for lo, _ in blende) == pytest.approx(-0.45)
    # the bed, down: one mattress filling the 1.40 x 2.00 lying area, about 40 high, south of the case
    bed = list(_parts(bp, ("Schrankbett", "Schrankbett_Klappbett")))
    mat = [(lo, hi) for m, lo, hi in bed if m == "Leinen"]
    assert len(mat) == 1
    (mlo, mhi), = mat
    assert mhi[0] - mlo[0] == pytest.approx(1.40) and mhi[1] - mlo[1] == pytest.approx(2.0)
    assert 0.35 <= mhi[2] <= 0.50 and mlo[1] < -2.0 and mhi[1] < -0.1
    assert n0 < min(lo[0] for _, lo, _ in bed) and max(hi[0] for _, _, hi in bed) < n1
    face = [(m, lo, hi) for m, lo, hi in bed if lo[2] < s.ZU + 0.009]    # the underside: board, frame, fields
    assert len(face) >= 1 + 7 + 6 and min(lo[2] for _, lo, _ in face) == pytest.approx(s.ZU)
    feet = list(_parts(bp, ("Schrankbett", "Schrankbett_Klappfuesse")))
    assert len(feet) == 2 and all(lo[2] == pytest.approx(0.012) and hi[2] == pytest.approx(s.ZU) for _, lo, hi in feet)
    assert all(hi[1] < mlo[1] + 0.1 for _, lo, hi in feet)              # at the foot end (south)
    # walls: the north one plain, in the west one the room's window (2026-12-30: in the middle of the wall, so it reaches
    # behind the unfolded bed; sill 0.75, to the ceiling), clear of the case
    H = (lambda p: [m for m, lo, hi in _parts(bp, ("Schrankbett", "Schrankbett_Waende"))
                    if all(lo[k] - 1e-6 <= p[k] <= hi[k] + 1e-6 for k in range(2)) and lo[2] < p[2] < hi[2]])
    assert H((-0.15, -0.6, 1.5)) == ["Putz"] and H((-0.15, -1.5, 2.1)) == [] and H((-0.15, -0.1, 1.5)) == ["Putz"]
    assert H((-0.15, -1.5, 0.5)) == ["Putz"]
    win = [(lo, hi) for _, lo, hi in _parts(bp, ("Schrankbett", "Schrankbett_Fenster_Tueren"))]
    assert abs(min(lo[1] for lo, _ in win) - (s.FENSTER[0] - 12.485)) < 0.08 and max(hi[1] for _, hi in win) < -0.45 - 0.25
    assert H((1.0, 0.15, 1.0)) == ["Putz"] and H((2.0, 0.15, 2.0)) == ["Putz"]


def test_schrankbett_floor_lies_under_the_unfolded_bed():
    """Issue #181: the page's floor (Schrankbett_Boden, _Bodenbelag) covers the xy extent of every other object
    except the walls and the window in them (bed down, feet, mattress, case), not just the wall box."""
    bp = house_core.build_schrankbett()
    house_core.build()                                                    # restore the registries
    ext = lambda names: [(lo, hi) for n in names for _, lo, hi in _parts(bp, ("Schrankbett", n))]
    floor = ext(("Schrankbett_Boden", "Schrankbett_Bodenbelag"))
    fx0, fx1 = min(lo[0] for lo, _ in floor), max(hi[0] for _, hi in floor)
    fy0, fy1 = min(lo[1] for lo, _ in floor), max(hi[1] for _, hi in floor)
    rest = ext([n for c, n in bp.geo if c == "Schrankbett" and n not in
                ("Schrankbett_Boden", "Schrankbett_Bodenbelag", "Schrankbett_Waende", "Schrankbett_Fenster_Tueren")])
    assert rest and min(lo[1] for lo, _ in rest) < -2.1
    for lo, hi in rest:
        assert fx0 <= lo[0] and hi[0] <= fx1 and fy0 <= lo[1] and hi[1] <= fy1, (lo, hi, (fx0, fx1, fy0, fy1))


def test_schrankbett_fold_clears():
    """The bed folds up about its pivot (5 deg steps) without going through the case's back, the
    floor (finish 12 mm), the Blende or the ceiling, nor out of its niche sideways; folded up it lies
    in the case, its underside flush with the case's front (45 from the north wall). The feet fold onto the
    underside meanwhile: folded up they lie flat on it, standing out by their thickness only (3 cm).
    In the sub-model the room lies at y < 0: t = -y is the distance from the north wall."""
    import schrankbett as s
    bp = house_core.build_schrankbett()
    house_core.build()                                                    # restore the registries
    case = [(lo, hi) for m, lo, hi in _parts(bp, ("Schrankbett", "Schrankbett_Moebel")) if m != "Metall"]
    xs = sorted((lo[0], hi[0]) for lo, hi in case if lo[1] < -0.2 < hi[1] and lo[2] < 1.0 < hi[2])
    n0, n1 = next((a[1], b[0]) for a, b in zip(xs, xs[1:]) if b[0] > a[1] + 0.5)
    back = max(-lo[1] for lo, hi in case if -lo[1] < 0.05 and lo[0] <= n0 and hi[0] >= n1)
    under = min(lo[2] for lo, hi in case if lo[0] <= n0 + 1e-6 and hi[0] >= n1 - 1e-6 and lo[2] > 2.0)
    for o in ("Klappbett", "Klappfuesse"):
        key = ("Schrankbett", "Schrankbett_" + o)
        for deg in range(0, 91, 5):
            for (m, lo, hi), vs in _folded(bp, key, deg):
                for x, y, z in vs:
                    t = -y
                    assert n0 < x < n1 and z >= 0.012 - 1e-6 and t > back, (o, deg, m, x, t, z)
                    assert z < (under if t < 0.45 else 2.20) - 1e-6, (o, deg, m, x, t, z)
        for (m, lo, hi), vs in _folded(bp, key, 90):
            assert max(-y for _, y, _ in vs) <= 0.45 + (0.03 if o == "Klappfuesse" else 0.0) + 1e-6, (o, m, lo, hi)
            assert min(-y for _, y, _ in vs) >= 0.45 - 1e-6 or o == "Klappbett", (o, m, lo, hi)   # on the face


def test_schrankbett_built_into_the_house():
    """The Schrankbett stands in the Yoga room at SCHRANKBETT_AT on the OG floor, every part the same
    (case: furniture OG_Moebel; the bed and its feet: OG_Klappbett, OG_Klappfuesse, furniture, folding about x); the old Yoga
    bed is gone, and since 2026-11-25 nothing of the wall bed by the Yoga door; down, the bed lies inside the room,
    clear of the Yoga door's leaf, the north balcony door and the north wall's Wandlampe."""
    import schrankbett as s
    sub = house_core.build_schrankbett()
    house_core.build()                                                    # restore the registries
    (x0, y0), z0 = s.SCHRANKBETT_AT, house_core.Z_OG
    S = lambda bp, key, d=(0.0, 0.0, 0.0): {tuple(sorted({tuple(round(p[k] + d[k], 6) for k in range(3)) for p in ps}))
                                            for ps in _solids_pts(bp, key)}
    assert S(sub, ("Schrankbett", "Schrankbett_Moebel"), (x0, y0, z0)) <= S(BP, ("OG", "OG_Moebel"))
    for o in ("Klappbett", "Klappfuesse"):
        assert S(sub, ("Schrankbett", "Schrankbett_" + o), (x0, y0, z0)) == S(BP, ("OG", "OG_" + o))
        assert BP.crank["OG_" + o] == ((1, 0, 0), -90)
    (hx, hy, hz), axis, deg = sub.fold["Schrankbett_Klappfuesse"]
    assert BP.fold["OG_Klappfuesse"] == (pytest.approx((hx + x0, hy + y0, hz + z0)), axis, deg)
    px, py, pz = sub.pivot["Schrankbett_Klappbett"]
    assert BP.pivot["OG_Klappbett"] == pytest.approx((px + x0, py + y0, pz + z0))
    assert {"OG_Moebel", "OG_Klappbett", "OG_Klappfuesse"} <= BP.furniture
    assert not any(m == "Leinen" and lo[0] < 2.5 and lo[1] < 10.9 and hi[1] > 8.86
                   for m, lo, hi in _parts(BP, ("OG", "OG_Moebel")))                               # old bed
    bed = list(_parts(BP, ("OG", "OG_Klappbett"))) + list(_parts(BP, ("OG", "OG_Klappfuesse")))
    assert min(lo[0] for _, lo, _ in bed) > 0.31 and max(hi[1] for _, _, hi in bed) < 12.485
    assert min(lo[1] for _, lo, _ in bed) > 8.86 + 1.0                                        # well off the south wall
    yoga = [(m, lo, hi) for m, lo, hi in _parts(BP, ("OG", "OG_Moebel")) if lo[0] < 6.0 and lo[1] > 8.86 and hi[1] < 12.49
            and lo[2] > z0 - 0.1]
    assert yoga and all(hi[1] < 12.485 + 1e-6 and lo[1] > 12.0 and hi[0] < 1.82 for m, lo, hi in yoga)   # only the case, north
    lamp = [lo for m, lo, hi in _parts(BP, ("OG", "OG_Wandlampen")) if lo[1] > 12.2 and lo[0] < 3.0]
    assert lamp and max(hi[0] for m, lo, hi in yoga) < min(l[0] for l in lamp)              # the north lamp stays free
    _clear(bed, _leaf_boxes(BP, "OG", z0), "Yoga door leaf")


def test_yoga_two_mats_before_the_window():
    """Request 2026-12-30: two yoga mats (183 x 61, one with its foot end rolled up) side by side on the Yoga room's floor,
    symmetric about the west window's middle, heads to it: loose furniture, an object of their own; clear of the unfolded
    bed, of the door leaves and of the Rundgang's way."""
    import schrankbett as s, tour
    key, zo = ("OG", "OG_Yogamatten"), house_core.Z_OG
    parts = list(_parts(BP, key))
    assert key[1] in BP.furniture and BP.layers[key[1]] == "moebel"
    mats = sorted((lo, hi) for m, lo, hi in parts if hi[0] - lo[0] > 1.0)
    mats.sort(key=lambda b: b[0][1])
    assert len(mats) == 2 and len({m for m, _, _ in parts}) == 2 and len(parts) == 3
    assert all(abs(hi[1] - lo[1] - 0.61) < 1e-6 for lo, hi in mats) and abs(mats[0][1][0] - mats[0][0][0] - 1.83) < 1e-6
    assert abs(mats[0][0][1] + mats[1][1][1] - sum(s.FENSTER)) < 1e-6 and mats[1][0][1] - mats[0][1][1] > 0.2
    assert all(lo[2] >= zo + 0.012 - 1e-9 and hi[2] < zo + 0.10 for _, lo, hi in parts)
    bed = [hi[0] for o in ("OG_Klappbett", "OG_Klappfuesse") for _, _, hi in _parts(BP, ("OG", o))]
    assert min(lo[0] for _, lo, _ in parts) > max(bed) + 0.15
    _clear(parts, _leaf_boxes(BP, "OG", zo), "door leaf")
    for k in tour.build_tour():
        if k[2] > zo:
            assert not any(lo[0] - 0.2 < k[0] < hi[0] + 0.2 and lo[1] - 0.2 < k[1] < hi[1] + 0.2 for _, lo, hi in parts), k


def _solids_pts(bp, key):
    """The vertices of each Part of object key."""
    g = bp.geo[key]
    return [[g["v"][i] for f in g["f"][a:a + n] for i in f] for a, n in bp.parts[key]]


def test_every_door_has_handles():
    """Request 2026-11-11: every door has handles. Hinged interior leaves (six-panel and glazed, also
    the swinging ones): black iron levers on both faces at the lock edge, 1.05 m; french and terrace
    doors (FD, GD): a handle on the room side of every leaf; sliding leaves (Bad, Speis): flush pulls
    on both faces. Front and back door had theirs already. Request 2026-12-30: one lever per face, no leaf has two (the
    glazed Windfang leaves had a second, older pair above it)."""
    bp = house_core.build()
    for d in bp.doors:                                                    # the plan box covers the levers
        (x0, y0), (x1, y1) = d["leaf"]
        assert min(x1 - x0, y1 - y0) >= 0.14 - 1e-9 or d["w"] > 1.0, d
    for c in ("EG", "OG"):
        iron = [(lo, hi) for o in [n for cc, n in bp.geo if cc == c and "tuer" in n.lower()]
                for m, lo, hi in _parts(bp, (c, o)) if m == "Eisen"]
        leaves = [pts for cc, pts in house_core.LEAVES if cc == c]
        for pts in leaves:
            (ax, ay, az), (bx, by, bz) = pts
            box = [min(ax, bx) - 0.08, max(ax, bx) + 0.08, min(ay, by) - 0.08, max(ay, by) + 0.08]
            near = [(lo, hi) for lo, hi in iron if box[0] < lo[0] and hi[0] < box[1] and box[2] < lo[1] and hi[1] < box[3]
                    and abs((lo[2] + hi[2]) / 2 - min(az, bz) - 1.04) < 0.12]                 # 1.05 m above the floor
            thin = 0 if abs(bx - ax) < abs(by - ay) else 1                # the leaf's thin axis
            mid = (pts[0][thin] + pts[1][thin]) / 2
            assert any(hi[thin] < mid for lo, hi in near) and any(lo[thin] > mid for lo, hi in near), (c, pts)
            own = [1 for lo, hi in iron if box[0] < lo[0] and hi[0] < box[1] and box[2] < lo[1] and hi[1] < box[3]
                   and min(az, bz) + 0.7 < lo[2] and hi[2] < min(az, bz) + 1.6]
            assert len(own) <= 6, (c, pts, len(own))                      # hinged: plate, neck, arm on either face
    fo = [(m, lo, hi) for c in ("EG", "OG") for m, lo, hi in _parts(bp, (c, c + "_Fenster_Tueren"))]
    handles = [(lo, hi) for m, lo, hi in fo if m == "Eisen"]
    for o in [o for o in house_core.OPENINGS if o["kind"] in ("FD", "GD")]:
        assert any(o["a"] - 1e-6 <= (lo[1] if o["ax"] == "y" else lo[0]) and (hi[1] if o["ax"] == "y" else hi[0]) <= o["b"] + 1e-6
                   and o["sill"] < lo[2] < o["head"] for lo, hi in handles), o


def test_window_and_balcony_door_handles():
    """The user (2026-12-30): the handles of all windows and balcony doors in the style of input/2026-12-30 input/
    klinke-brevik.jpg (before: 2026-11-16 input/klinke-*.webp): black cast iron without a rose, a round collar on the stile, a
    round neck, a right angle, a round grip that swells towards its rounded end. Every sash of every exterior window (W,
    also the big GD west windows) and every leaf of a french or terrace door (FD, GD from the floor) has one on its room
    side, on its stile towards the middle, hanging down (closed): doors 1.05 above the sill, the grip 11.5 long; windows at the
    sash's mid height, the same handle at 80 %. No satin metal left on windows and doors."""
    bp = house_core.build()
    assert not [1 for c in ("EG", "OG") for m, lo, hi in _parts(bp, (c, c + "_Fenster_Tueren")) if m == "Metall"]
    for o in [o for o in house_core.OPENINGS if o["kind"] in ("W", "FD", "GD")]:
        k, floor = (0, 1) if o["ax"] == "x" else (1, 0), house_core.Z_OG if o["sill"] >= house_core.Z_OG - 1e-6 else 0.0
        c = "OG" if floor else "EG"
        key = (c, c + "_Fenster_Tueren")
        g = [(lo, hi, pts) for (m, lo, hi), pts in zip(_parts(bp, key), _solids_pts(bp, key)) if m == "Eisen"
             and o["a"] < lo[k[0]] and hi[k[0]] < o["b"] and o["sill"] < lo[2] and hi[2] < o["head"]
             and abs((lo[k[1]] + hi[k[1]]) / 2 - o["face"]) < 0.6]
        n = max(2, round((o["b"] - o["a"]) / 0.95)) if o["kind"] == "GD" else 2 if o["b"] - o["a"] > 0.75 else 1
        assert len(g) == n and len({round((lo[k[0]] + hi[k[0]]) / 2, 2) for lo, hi, _ in g}) == n, (o, len(g))   # one solid each
        door = o["kind"] in ("FD", "GD") and o["sill"] - floor < 0.1
        f = 1.0 if door else 0.8
        for lo, hi, pts in g:
            z = o["sill"] + 1.05 if door else (o["sill"] + o["head"]) / 2
            assert abs(lo[2] - (z - 0.115 * f)) < 0.031 and abs(hi[2] - lo[2] - (0.115 + 0.013) * f) < 0.001, (o, lo, hi)
            width = lambda za, zb: (lambda us: max(us) - min(us))([p[k[0]] for p in pts if za <= p[2] <= zb])
            assert width(lo[2] + 0.02 * f, lo[2] + 0.04 * f) > 1.25 * width(hi[2] - 0.055 * f, hi[2] - 0.035 * f), o   # swells
            assert 0.060 * f < hi[k[1]] - lo[k[1]] < 0.085 * f, o                        # from the stile's face into the room


def test_west_og_windows_wall_below_up_to_the_ceiling():
    """The tall west windows in the OG (Yoga, Bad): no fixed glazing below any more but
    wall (sill 0.75 m above the floor: first 0.95, then twice 10 cm lower), and up to the ceiling.
    Request 2026-11-25: the Yoga room's window behind the wall bed (y 11.26 .. 12.23) is merged into its
    other one, which grows twice as wide (0.99 -> 1.98, both together), ending before the wall bed's case (y 12.035).
    Request 2026-12-30: it sits in the middle of the room's wall."""
    house_core.build()                                                     # OPENINGS of the house
    west = [o for o in house_core.OPENINGS if o["ax"] == "y" and o["face"] == 0 and o["sill"] >= house_core.Z_OG - 1e-9
            and o["head"] > 4.0 and o["b"] - o["a"] > 0.9]
    assert sorted((round(o["a"], 4), round(o["b"], 4)) for o in west) == [(6.77, 7.76), (9.6825, 11.6625)]
    a, b = house_core.schrankbett.FENSTER                                 # request 2026-12-30: in the middle of the Yoga room's wall
    assert abs((a - 8.86) - (12.485 - b)) < 1e-9 and abs(b - a - 1.98) < 1e-9
    assert b < house_core.schrankbett.SCHRANKBETT_AT[1] - house_core.schrankbett.D - 0.30   # clear of the case (45 deep)
    assert all(round(o["sill"] - house_core.Z_OG, 3) == 0.75 and o["head"] == house_core.Z_OG_TOP and o["kind"] == "W"
               for o in west)
    g = BP.geo[("OG", "OG_Fenster_Tueren")]
    glass = {i for f, m in zip(g["f"], g["m"]) if m == "Glas" for i in f}
    assert not any(g["v"][i][0] < 0.31 and g["v"][i][2] < house_core.Z_OG + 0.75 for i in glass)
    clad = BP.geo[("Dach", "Verschalung_West")]                            # no iron bars (small windows only)
    bars = [clad["v"][i] for f, m in zip(clad["f"], clad["m"]) if m == "Eisen" for i in f]
    assert bars and not any(any(o["a"] < y < o["b"] for o in west) and z > house_core.Z_OG for _, y, z in bars)


def test_grosseltern_werkstattofen():
    """Oma & Opa (issue #4): the Bibliothek's workshop stove once more, in the bedroom's NW corner
    between the north wall and the 14 cm wall stub north of the Bad opening, turned 45° to face
    the room (SE); an object of its own, so the Bibliothek's stays as it is."""
    ofen = BP.geo[("EG", "EG_Werkstattofen_Grosseltern")]
    lo = [min(p[k] for p in ofen["v"]) for k in range(3)]
    hi = [max(p[k] for p in ofen["v"]) for k in range(3)]
    assert 2.657 + 0.09 < lo[0] < 2.657 + 0.15 and 12.473 - 0.15 < hi[1] < 12.473 - 0.09   # in the corner
    assert 0.55 < hi[0] - lo[0] < 0.65 and 1.0 <= hi[2] <= 1.1                         # turned 45°
    assert len(ofen["v"]) == len(BP.geo[("EG", "EG_Werkstattofen")]["v"])             # same stove
    (fire,) = [f for f in BP.fires if lo[0] < f["base"][0] < hi[0] and lo[1] < f["base"][1] < hi[1]]
    assert abs(fire["u"][0] - fire["u"][1]) < 1e-6 and fire["u"][0] < -0.7 and fire["collection"] == "EG"  # faces SE
    assert "EG_Werkstattofen_Grosseltern" not in BP.furniture                         # built in


def test_fires_are_recorded_where_the_stoves_burn():
    """The flames are no longer static geometry: every stove records its fire (base = centre of
    the flame bed in the flame plane, u = unit along the width, w, h, d) in FIRES, and the
    animated fire component (code/fire.py, web/src/fire.js) draws them. Six in the house (Stube
    Ofen front and back, Bibliothek, Oma & Opa and Schlafen SE workshop stoves; the Küche's Wamsler, gone with #65, back
    on the Flur wall with #131), two in the Ofen sub-model."""
    assert len(BP.fires) == 6 and len(house_core.build_ofen().fires) == 2   # the Ofen: front + back door
    house_core.build()                                                    # restore the registries
    assert not any(m == "Feuer" for g in BP.geo.values() for m in g["m"])

    def inside(f, key, pad=0.02):
        v = BP.geo[key]["v"]
        return all(min(p[k] for p in v) - pad <= f["base"][k] <= max(p[k] for p in v) + pad for k in range(3))

    for f in BP.fires:
        assert abs(math.hypot(*f["u"]) - 1) < 1e-9 and 0 < f["w"] < 0.6 and 0 < f["h"] < 0.5 and 0 < f["d"] < 0.02
    assert sum(inside(f, ("EG", "EG_Ofen_Feuertuer")) for f in BP.fires) == 1
    assert sum(inside(f, ("EG", "EG_Ofen_Hintertuer")) for f in BP.fires) == 1
    assert sum(inside(f, ("EG", "EG_Werkstattofen")) for f in BP.fires) == 1
    assert sum(inside(f, ("EG", "EG_Werkstattofen_Grosseltern")) for f in BP.fires) == 1
    assert sum(inside(f, ("OG", "OG_Werkstattofen")) for f in BP.fires) == 1
    assert sum(inside(f, ("EG", "EG_Herd")) for f in BP.fires) == 1                         # the Wamsler (#131)
    og = next(f for f in BP.fires if f["base"][2] > house_core.Z_OG)
    assert abs(og["u"][0] - math.cos(math.radians(-135))) < 1e-9                     # turned with its stove
    # each fire knows the collection of its stove, so the viewer's cutaway hides it with the storey
    assert [f["collection"] for f in BP.fires].count("OG") == 1 and og["collection"] == "OG"
    assert all(f["collection"] == ("OG" if f is og else "EG") for f in BP.fires)
    assert [f["collection"] for f in house_core.build_ofen().fires] == ["Ofen", "Ofen"]
    house_core.build()                                                    # restore the registries


def test_ofen_back_door_to_the_flur():
    """The Ofen can also be fed from the Flur: a second fire door on its back (the wall side,
    sub-model x = 0); in the house it sits flush in the Flur face of the Stube/Flur wall
    (y 6.349), through an opening in that wall, with its own fire behind the glass."""
    sub = house_core.build_ofen()
    v = sub.geo[("Ofen", "Ofen_Hintertuer")]["v"]
    assert -0.03 - 1e-9 <= min(x for x, _, _ in v) and max(x for x, _, _ in v) <= 1e-9          # on the x = 0 face
    assert 0.4 < min(y for _, y, _ in v) and max(y for _, y, _ in v) < 1.0
    house_core.build()
    hv = BP.geo[("EG", "EG_Ofen_Hintertuer")]["v"]
    assert 6.349 - 0.01 <= min(y for _, y, _ in hv) and max(y for _, y, _ in hv) <= 6.349 + 0.031   # flush in the Flur face
    xs = [x for x, _, _ in hv]
    g = BP.geo[("EG", "EG_Waende")]
    for first, n in BP.parts[("EG", "EG_Waende")]:                      # the wall is open there
        ps = [g["v"][i] for f in g["f"][first:first + n] for i in f]
        lo = [min(p[k] for p in ps) for k in range(3)]; hi = [max(p[k] for p in ps) for k in range(3)]
        assert not (lo[0] < (min(xs) + max(xs)) / 2 < hi[0] and lo[1] < 6.1 < hi[1] and lo[2] < 0.68 < hi[2])


def test_ofen_bed_clears_the_stube_door_casing():
    """#150: the bed above the Ofen (frame, rim, mattress) stands clear of the Stube door's casing and of the walls."""
    bp = house_core.build()
    def boxes(coll, names):
        for n in names:
            g = bp.geo[(coll, n)]
            for first, cnt in bp.parts[(coll, n)]:
                ps = [g["v"][i] for f in g["f"][first:first + cnt] for i in f]
                yield n, [(min(p[k] for p in ps), max(p[k] for p in ps)) for k in range(3)]
    bed = list(boxes("EG", ["EG_Ofen_Bett", "EG_Ofen_Bettrand", "EG_Ofen_Bettzeug"]))
    others = list(boxes("EG", ["EG_Innentueren", "EG_Waende"]))
    assert bed and others
    bad = [(a, b) for a, ab in bed for b, bb in others
           if all(min(h1, h2) - max(l1, l2) > 0.001 for (l1, h1), (l2, h2) in zip(ab, bb))]
    assert not bad, bad[:3]


def test_ofen_bed_wandlampe():
    """Issue #22: over the Ofen bed's head end hangs the house's standard Wandlampe (it replaces the small
    gooseneck reading lamp), rosette at 2.10 on the head-end wall; in the house on the Stube's west wall
    (the Ofen 4 mm off it) facing east, its light among the wall lights. No always-on lamps any more."""
    sub = house_core.build_ofen()
    assert ("Ofen", "Ofen_Lampe") not in sub.geo
    assert _rosettes(sub, ("Ofen", "Ofen_Wandlampen")) == [((0.35, 0.0), 2.1, (0, 1))] and len(sub.wall_lights) == 1
    house_core.build()
    assert ("EG", "EG_Ofen_Lampe") not in BP.geo
    assert _rosettes(BP, ("EG", "EG_Ofen_Wandlampen")) == [((9.06, 5.495), 2.1, (1, 0))]
    assert any(math.dist(p, (9.06 + 0.5, 5.495, 2.05)) < 1e-6 for p in BP.wall_lights)
    assert not hasattr(BP, "lamp_lights") and not hasattr(house_core, "LAMP_LIGHTS")
    assert "GluehfadenAn" not in house_core.MAT_DEF and len(BP.outside_lights) == 10


def test_east_og_balcony_windows_are_french_doors():
    """The three east OG windows onto the long balcony (Schlafen SE y 1.74, 4.15; Schlafen NE
    y 9.86) are balcony doors now (on request), floor to 4.60 like the other french doors."""
    house_core.build()
    east = {round(o["a"], 2): o for o in house_core.OPENINGS
            if o["ax"] == "y" and o["face"] == house_core.W_OUT and o["sill"] >= house_core.Z_OG - 1e-9}
    for a in (1.74, 4.15, 9.86):
        assert east[a]["kind"] == "FD" and east[a]["sill"] == house_core.Z_OG and east[a]["head"] == 4.60


def part_list(key):
    """(material, lo, hi, vertices) per Part of object key."""
    g = BP.geo[key]
    for first, n in BP.parts[key]:
        vs = [g["v"][i] for f in g["f"][first:first + n] for i in f]
        yield g["m"][first], [min(p[k] for p in vs) for k in range(3)], [max(p[k] for p in vs) for k in range(3)], vs


def test_esstisch_after_tisch_briol():
    """Dining table after input/2026-11-05 input/tisch-briol.png: one table 2.00 m long (request
    2026-11-10, before two joined), #65: 70 cm towards the Stube, #66: centred on the Küche U's axis (y 2.0275, between
    the Südzeile's and the Nordzeile's fronts) and 20 cm further east, #131: 20 cm south of that axis (the user, 2026-12-02), 8 chairs (3 per long side, one
    at each end); a top of three boards on an apron set back from its edge, legs splayed out mainly
    along the length, standing on a flat foot frame that rests on corner blocks; all inside the
    top's footprint, since the chairs stand right at its edge."""
    parts = list(part_list(("EG", "EG_Tisch")))
    x0, x1, cx, cy = 5.955, 7.955, 6.955, (1.015 + 3.04) / 2 - 0.20   # #131: 20 cm south of the U's axis
    assert all(lo[0] >= x0 - 1e-9 and hi[0] <= x1 + 1e-9 and lo[1] >= cy - 0.365 - 1e-9 and hi[1] <= cy + 0.365 + 1e-9
               for _, lo, hi, _ in parts)
    boards = [p for p in parts if abs(p[2][2] - 0.76) < 1e-9]
    assert len(boards) == 3 and all(0.04 <= hi[2] - lo[2] <= 0.05 for _, lo, hi, _ in boards)
    assert {(round(lo[0], 6), round(hi[0], 6)) for _, lo, hi, _ in boards} == {(x0, x1)}       # 2.00 long
    blocks = [p for p in parts if abs(p[1][2] - 0.012) < 1e-9]
    assert len(blocks) == 4 and all(hi[2] < 0.08 for _, _, hi, _ in blocks)
    rails = [p for p in parts if p[1][2] > 0.05 and p[2][2] < 0.1 and p[2][2] - p[1][2] <= 0.03]
    assert len(rails) == 4 and all(min(hi[0] - lo[0], hi[1] - lo[1]) >= 0.08 for _, lo, hi, _ in rails)   # flat boards
    legs = [p for p in parts if p[0] == "FichteZ" and p[2][2] - p[1][2] > 0.5]
    assert len(legs) == 4
    for _, lo, hi, vs in legs:
        foot = [p for p in vs if p[2] < 0.2]; head = [p for p in vs if p[2] > 0.5]
        mean = lambda ps, k: sum(p[k] for p in ps) / len(ps)
        assert abs(mean(foot, 0) - cx) - abs(mean(head, 0) - cx) >= 0.08           # splayed along x
        assert 0 <= abs(mean(foot, 1) - cy) - abs(mean(head, 1) - cy) <= 0.05  # a little across
    seats = [p for p in part_list(("EG", "EG_Stuehle")) if abs(p[2][2] - 0.46) < 0.005 and p[2][2] - p[1][2] >= 0.04
             and p[2][1] < 3.0 and p[2][0] < 8.5]                                   # at the dining table
    assert len(seats) == 8
    centres = sorted((round((lo[0] + hi[0]) / 2, 3), round((lo[1] + hi[1]) / 2, 3)) for _, lo, hi, _ in seats)
    assert sum(abs(y - cy) < 0.01 for _, y in centres) == 2                  # one at each end
    assert min(x for x, _ in centres) < x0 and max(x for x, _ in centres) > x1
    sides = [x for x, y in centres if abs(y - cy) > 0.3]
    assert len(sides) == 6 and all(x0 + 0.2 < x < x1 - 0.2 for x in sides)
    assert max(x for x, _ in centres) + 0.21 < 8.557 - 0.15                     # the east end chair clear of the wall


def test_esstisch_variante_gross():
    """#131 (input/2026-12-02 input/kueche_v3.svg): the dining table's variant (SWAP group "Esstisch"; a click in the
    viewer swaps the two): the big table north-south, 3.00 x 0.73, centred in x between the Speis's east wall (5.49) and
    the Stube wall (8.557; 2026-12-30: the Bauernschrank gone), y 1.55 .. 4.55; 10 chairs (4 per long side, 70 apart, one at each end), objects
    EG_Tisch_Gross and EG_Stuehle_Gross (furniture), built without drawing from the global stream."""
    assert BP.swap == {"EG_Tisch": ("Esstisch", False), "EG_Stuehle": ("Esstisch", False),
                          "EG_Tisch_Gross": ("Esstisch", True), "EG_Stuehle_Gross": ("Esstisch", True),
                          "OG_Verschlag": ("bruestung", False), "OG_Verschlag_Glas": ("bruestung", True)}
    assert {"EG_Tisch_Gross", "EG_Stuehle_Gross"} <= BP.furniture
    parts = list(part_list(("EG", "EG_Tisch_Gross")))
    cx = (5.49 + 8.557) / 2
    x0, x1, y0, y1, cy = cx - 0.365, cx + 0.365, 1.55, 4.55, 3.05
    assert all(lo[0] >= x0 - 1e-9 and hi[0] <= x1 + 1e-9 and lo[1] >= y0 - 1e-9 and hi[1] <= y1 + 1e-9
               for _, lo, hi, _ in parts)
    boards = [p for p in parts if abs(p[2][2] - 0.76) < 1e-9]
    assert len(boards) == 3 and {(round(lo[1], 6), round(hi[1], 6)) for _, lo, hi, _ in boards} == {(y0, y1)}
    assert {p[0] for p in boards} == {"FichteY"}                                                # grain along the boards
    legs = [p for p in parts if p[0] == "FichteZ" and p[2][2] - p[1][2] > 0.5]
    assert len(legs) == 4
    for _, lo, hi, vs in legs:
        foot = [p for p in vs if p[2] < 0.2]; head = [p for p in vs if p[2] > 0.5]
        mean = lambda ps, k: sum(p[k] for p in ps) / len(ps)
        assert abs(mean(foot, 1) - cy) - abs(mean(head, 1) - cy) >= 0.08           # splayed along y (the length)
    seats = [p for p in part_list(("EG", "EG_Stuehle_Gross")) if abs(p[2][2] - 0.46) < 0.005 and p[2][2] - p[1][2] >= 0.04]
    assert len(seats) == 10
    centres = sorted((round((lo[0] + hi[0]) / 2, 3), round((lo[1] + hi[1]) / 2, 3)) for _, lo, hi, _ in seats)
    ends = [(x, y) for x, y in centres if abs(x - cx) < 0.01]
    assert len(ends) == 2 and min(y for _, y in ends) < y0 and max(y for _, y in ends) > y1
    sides = [(x, y) for x, y in centres if abs(x - cx) > 0.3]
    assert len(sides) == 8 and sum(x < cx for x, _ in sides) == 4 and all(y0 + 0.2 < y < y1 - 0.2 for _, y in sides)
    assert max(x for x, _ in centres) + 0.21 < 8.557 - 0.10                     # the east chairs clear of the Stube wall
    assert min(x for x, _ in centres) - 0.21 > 5.49 + 0.10                      # the west chairs clear of the Speis wall


def test_stube_sitzecke_in_the_se_corner():
    """Small seating corner in the Stube, in the corner between the two big windows (south wall
    face y 0.415, east wall face x 14.351): a round pedestal side table (input/2026-11-05 input/
    tischchen.jpeg: turned column, three curved feet) and two small cocktail armchairs (sessel-klein.jpg:
    bouclé upholstery with piping, flared back, splayed wooden legs), one either side of it; loose
    furniture of the "Eingerichtet" stage."""
    assert {"Boucle", "Paspel", "TeakX", "TeakZ"} <= set(house_core.MAT_DEF)
    parts = [p for p in part_list(("EG", "EG_Moebel")) if p[0] in ("Boucle", "Paspel", "TeakX", "TeakZ")]
    assert parts and "EG_Moebel" in BP.furniture
    lo = [min(p[1][k] for p in parts) for k in range(3)]; hi = [max(p[2][k] for p in parts) for k in range(3)]
    assert 12.4 < lo[0] and hi[0] <= 14.351 - 0.01 and lo[1] >= 0.415 + 0.01 and hi[1] < 2.4   # in the corner
    assert lo[2] >= 0.012 - 1e-9 and hi[2] < 0.9
    seats = [p for p in parts if p[0] == "Paspel"]                                    # one piping per chair
    assert len(seats) == 2
    (ax, ay), (bx, by) = [((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2) for _, lo, hi, _ in seats]
    assert abs((14.351 - ax) - (by - 0.415)) < 0.02 and abs((ay - 0.415) - (14.351 - bx)) < 0.02   # mirror images
    top = max((p for p in parts if p[0] == "TeakX"), key=lambda p: p[2][2])
    tx, ty = (top[1][0] + top[2][0]) / 2, (top[1][1] + top[2][1]) / 2
    assert abs((14.351 - tx) - (ty - 0.415)) < 0.01 and 0.6 < top[2][2] < 0.75       # on the diagonal
    assert 0.45 <= top[2][0] - top[1][0] <= 0.6                                        # small round top
    assert min(math.dist((tx, ty), (x, y)) for x, y in ((ax, ay), (bx, by))) > 0.5     # chairs either side


def test_buero_two_armchairs_in_front_of_the_tafel():
    """Request 2026-12-30: two armchairs like the Stube's (the same builder) in front of the Bibliothek's Tafel: backs to
    it, symmetric about its middle, turned towards each other, loose furniture, an object of their own; clear of the
    Werkstattofen (0.35), the chalk tray, the Büro door and the desk's chair, and of the Rundgang."""
    import tour
    key = ("EG", "EG_Sessel_Buero")
    parts = list(part_list(key))
    stube = [p for p in part_list(("EG", "EG_Moebel")) if p[0] in ("Boucle", "Paspel", "TeakZ") and p[1][1] < 2.4]
    assert key[1] in BP.furniture and BP.layers[key[1]] == "moebel"
    assert {p[0] for p in parts} == {"Boucle", "Paspel", "TeakZ"} and len(parts) == 2 * 8 and len(parts) <= len(stube)
    seats = sorted(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2) for m, lo, hi, _ in parts if m == "Paspel")
    mid = sum(house_core.TAFEL_X) / 2
    assert len(seats) == 2 and abs(seats[0][0] + seats[1][0] - 2 * mid) < 0.01 and abs(seats[0][1] - seats[1][1]) < 0.01
    lo = [min(p[1][k] for p in parts) for k in range(3)]; hi = [max(p[2][k] for p in parts) for k in range(3)]
    assert house_core.TAFEL_X[0] < lo[0] and hi[0] < house_core.TAFEL_X[1]
    assert lo[1] > 8.876 + 0.080 + 0.02 and hi[1] < 9.90 and lo[2] >= 0.012 - 1e-9 and hi[2] < 0.9
    west, east = ([p for p in parts if (p[1][0] + p[2][0]) / 2 < mid], [p for p in parts if (p[1][0] + p[2][0]) / 2 > mid])
    assert min(p[1][0] for p in east) - max(p[2][0] for p in west) > 0.15
    pts = BP.geo[key]["v"]
    for o, d in (("EG_Werkstattofen", 0.35), ("EG_Holzstuhl", 0.9), ("EG_Buerotuer", 0.9)):
        assert min(math.dist(p[:2], q[:2]) for p in pts for q in BP.geo[("EG", o)]["v"] if q[2] < 1.0) > d, o
    for _, route in tour.ROUTES:
        assert min(math.dist(k[:2], p[:2]) for k in tour.build_tour(route)[::5] if k[2] < 2 for p in pts[::3]) > 0.3


def test_og_flur_bauernschrank_between_the_two_doors():
    """Request 2026-11-25: on the OG Flur wall between the two doors to the south rooms (wall face y 6.35),
    where the Waschtisch with its basin, mirror and two lamps stood (#40, #19), a big Bauernschrank:
    old pine like the Waschtisch, centred between the two door openings, 1.80 wide, 60 deep (follow-up
    2026-11-25; the Rundgang passes further north), about 2.05 high under the 2.20 ceiling; two doors with
    raised panels, iron knobs; furniture (stage Eingerichtet); clear of the door leaves."""
    zo = house_core.Z_OG
    wall = [p for p in part_list(("OG", "OG_Waende")) if abs(p[1][1] - 6.06) < 1e-6 and abs(p[2][1] - 6.35) < 1e-6
            and abs(p[1][2] - zo) < 1e-6 and p[1][0] < 6.5 < p[2][0]]
    assert len(wall) == 1 and wall[0][0] == "Putz"                                      # full height, plain plaster
    wa, wb = wall[0][1][0], wall[0][2][0]
    X = (wa + wb) / 2
    near = lambda p: p[2][1] <= 7.3 and p[1][1] >= 6.35 - 1e-9 and wa < p[2][0] and p[1][0] < wb and p[1][2] > zo - 0.1
    for o in ("Sanitaer", "Spiegel", "Wandlampen", "Fliesen"):                         # basin, mirror, lamps gone
        assert not [p for p in part_list(("OG", "OG_" + o)) if near(p)], o
    sch = [p for p in part_list(("OG", "OG_Moebel")) if near(p)]
    wood = [p for p in sch if p[0] in ("Innentuer", "Stufe")]
    assert len(wood) >= 20 and {p[0] for p in sch} == {"Innentuer", "Stufe", "Eisen"}
    lo = [min(p[1][k] for p in sch) for k in range(3)]; hi = [max(p[2][k] for p in sch) for k in range(3)]
    assert abs((lo[0] + hi[0]) / 2 - X) < 1e-6 and 1.80 <= hi[0] - lo[0] <= 1.90       # centred, 1.80 + cornice
    assert abs(lo[1] - 6.35) < 1e-6 and 0.60 <= hi[1] - 6.35 <= 0.65                    # against the wall, 60 deep
    assert abs(lo[2] - (zo + 0.012)) < 1e-6 and 2.0 <= hi[2] - zo <= 2.10              # under the ceiling
    leaves = sorted((p for p in wood if p[2][0] - p[1][0] > 0.6 and p[2][2] - p[1][2] > 1.5 and p[1][1] > 6.35 + 0.4),
                    key=lambda p: p[1][0])
    assert len(leaves) == 2 and leaves[0][2][0] < X < leaves[1][1][0]                  # two doors
    assert len([p for p in wood if p[2][1] > 6.35 + 0.60 and p[2][2] - p[1][2] > 0.35 and p[2][2] - p[1][2] < 1.0]) == 4
    assert len([p for p in sch if p[0] == "Eisen"]) >= 2
    assert "OG_Moebel" in BP.furniture
    _clear([(m, a, b) for m, a, b, _ in sch], _leaf_boxes(BP, "OG", zo), "door leaf")



def test_waschkueche_dryer_on_the_washer_and_table_along_the_back_wall():
    """Waschküche (OG, x 5.59 .. 8.59, y 2.79 .. 6.06, door in the north wall): a dryer stands on
    the washing machine (#136: at the west wall's north end, behind the door, front facing east; it stood
    at the east wall 4 cm from the table), and a table 0.80 m deep runs the full width
    of the back (south) wall, with two stacks of neatly folded clothes on it; it replaces the low
    cupboard that stood in the SE corner. The user (follow-up to #29): „In der Waschküche reichen zwei
    Waschmaschinen … behalte den Turm … nimm die dritte, die daneben steht weg. Dadurch können die beiden
    Waschmaschinen, die übereinander stehen, etwas näher an den Tisch verrutschen“: the tower only, 3–5 cm
    from the table."""
    zo = house_core.Z_OG
    room = [p for p in part_list(("OG", "OG_Moebel")) if 5.59 <= p[1][0] and p[2][0] <= 8.59 and 2.79 <= p[1][1] and p[2][1] <= 6.06]
    enamel = sorted((p for p in room if p[0] == "Emaille"), key=lambda p: (p[1][1], p[1][2]))
    assert len(enamel) == 2                                                   # the tower: washer + dryer
    washer, dryer = enamel
    assert dryer[1][:2] == washer[1][:2] and dryer[2][:2] == washer[2][:2]     # same footprint
    assert abs(dryer[1][2] - washer[2][2]) < 0.002                            # stands on it
    assert washer[1][0] - 5.59 < 0.01                                         # against the west wall (#136)
    assert 6.06 - washer[2][1] < 0.01                                         # in the NW corner, on the north wall
    top = [p for p in room if p[0] == "FichteX" and p[2][2] > zo + 0.7]
    assert len(top) == 1
    _, lo, hi, _ = top[0]
    assert lo[0] - 5.59 < 0.01 and 8.59 - hi[0] < 0.01 and lo[1] - 2.79 < 0.01   # full width, on the back wall
    assert hi[1] - lo[1] > 0.78                                               # deep enough to fold on
    cloth = [p for p in room if p[0] in ("Leinen", "Bettwaesche", "Creme", "Jeans", "Wolle")
             and abs(p[1][2] - hi[2]) < 0.30 and lo[0] <= p[1][0] and p[2][0] <= hi[0] and p[2][1] <= hi[1]]
    assert cloth and min(p[1][2] for p in cloth) >= hi[2] - 0.001             # on the table top
    stacks = {}
    for q in cloth:
        assert q[2][2] - q[1][2] <= 0.05                                      # folded, flat
        stacks.setdefault(round((q[1][0] + q[2][0]) / 2, 1), []).append(q)
    assert len(stacks) == 2 and all(len(v) >= 5 for v in stacks.values())
    for v in stacks.values():                                                 # neat: piled on each other
        v.sort(key=lambda q: q[1][2])
        assert all(abs(b[1][2] - a[2][2]) < 0.002 for a, b in zip(v, v[1:]))
    assert not [p for p in room if p[0] == "FichteZ" and p[2][2] - zo > 0.85
                and p[1][0] > 7.9 and p[2][1] < 3.4]                          # SE corner cupboard gone


def test_waschkueche_tower_behind_the_door_facing_east():
    """Issue #136 („der Turm bestehend aus Waschmaschine & Trockner kommt hinter die Türe“): the tower stands in the
    NW corner on the west wall, its fronts (door ring, glass, panel) facing east into the room, ≥ 0.5 m clear of the
    cupboard's north end and of the open door leaf's sweep (the leaf stands at x 7.15 from the north wall)."""
    zo = house_core.Z_OG
    room = [p for p in part_list(("OG", "OG_Moebel")) if 5.59 <= p[1][0] and p[2][0] <= 8.7 and 2.79 <= p[1][1] and p[2][1] <= 6.06]
    body = [p for p in room if p[0] == "Emaille"]
    assert len(body) == 2
    lo = [min(p[1][k] for p in body) for k in range(3)]
    hi = [max(p[2][k] for p in body) for k in range(3)]
    assert 0.55 < hi[0] - lo[0] < 0.70 and 0.55 < hi[1] - lo[1] < 0.70 and hi[2] - lo[2] > 1.6
    fronts = [p for p in room if p[0] in ("Metall", "Eisen") and lo[1] <= p[1][1] and p[2][1] <= hi[1] and p[1][2] > lo[2]]
    assert len(fronts) == 6 and all(p[2][0] > hi[0] and p[1][0] >= hi[0] - 0.006 for p in fronts)   # all on the east face
    leaf = [l for c, l in house_core.LEAVES if c == "OG" and 7.0 < max(l[0][0], l[1][0]) < 7.3
            and 5.0 < min(l[0][1], l[1][1]) < 6.06][0]
    assert min(leaf[0][0], leaf[1][0]) - max(p[2][0] for p in fronts) > 0.5
    cup = [p for p in room if p[0] in ("FichteY", "FichteZ") and p[2][0] < 6.3 and p[1][1] > 3.6]
    assert lo[1] - max(p[2][1] for p in cup) > 0.5                              # clear of the cupboard's north end
    assert not [1 for (x, y), z, f in _rosettes(BP, ("OG", "OG_Wandlampen")) if 5.5 < x < 6.6 and 4.5 < y < 6.1]   # no lamp hidden


def test_waschkueche_ohne_dusche():
    """Issue #61: the shower cabin of #29 in the Waschküche's NW corner is gone: no glass, no shower head or drain,
    no limestone on the west and north walls; the floor stays the room's limestone (#28); the basket cupboard ran
    again up to y 5.95 (as before #29; #136: halved, see its test) and the room door's leaf (open 90°) stays clear."""
    zo, (x0, x1, y0, y1) = house_core.Z_OG, waschkueche.ROOM
    assert not hasattr(waschkueche, "DUSCHE") and not hasattr(waschkueche, "dusche")
    room = lambda lo, hi: x0 - 0.05 < lo[0] and hi[0] < x1 + 0.05 and y0 - 0.05 < lo[1] and hi[1] < y1 + 0.05
    san = [(m, lo, hi) for m, lo, hi in _parts(BP, ("OG", "OG_Sanitaer")) if room(lo, hi)]
    assert not [1 for m, lo, hi in san if m == "Glas"]
    assert not [1 for m, lo, hi in san if hi[0] < 7.0]                         # only the Briol on the east wall
    assert not [1 for m, lo, hi in _parts(BP, ("OG", "OG_Fliesen")) if room(lo, hi) and m == "Kalkstein"]
    assert _floor_at("OG", 6.1, 5.5) == "Kalkstein"


def test_waschkueche_basin():
    """Issue #29: a basin on the Waschküche's east wall (#136: the washer tower is gone from it), on Taubenblau tiles 84 wide
    (12 beyond it each side) on the wall behind it, a mirror 80 x 85 in a 10 cm wooden frame above (bottom 1.17),
    the tower's Wandlampe centred over it at 2.10; ≥ 5 cm outside the room door leaf's sweep, 60 cm free in front,
    clear of the machines. The user's follow-up („das Waschbecken kann auch noch etwas in diese Richtung und von der
    Tür weg“): moved south with the tower, centred y 4.70 (was 5.28), the tiles 3 cm and the basin 15 cm from the
    tower. Then („anstatt unseres Standard-Waschbeckens das große Waschbecken aus dem Briol“): the deep ceramic sink
    of input/2026-11-05 input/waschbecken-briol.jpeg, 60 x 45, rim at 85, 30 high, hollow, hung on the wall (no
    Ständer: nothing of it below 35), two wall taps with cross handles side by side above it, under the mirror."""
    zo, T, by = house_core.Z_OG, house_core.WC_TILE_T, waschkueche.BY
    assert by == 4.70
    face = 8.59 - T                                                             # the tiles' face
    parts = [(m, lo, hi) for m, lo, hi in _parts(BP, ("OG", "OG_Sanitaer")) if m in ("Keramik", "Metall")
             and lo[0] > face - 0.48 and hi[0] <= face + 0.002 and by - 0.33 < lo[1] and hi[1] < by + 0.33
             and zo < lo[2] and hi[2] < zo + 1.17]
    ker = [(lo, hi) for m, lo, hi in parts if m == "Keramik"]
    assert len(ker) >= 8                                                        # hollow, with a lip, not a block
    assert abs(min(lo[1] for lo, hi in ker) - (by - 0.30)) < 1e-6 and abs(max(hi[1] for lo, hi in ker) - (by + 0.30)) < 1e-6
    assert abs(max(hi[0] for lo, hi in ker) - face) < 1e-6 and abs(min(lo[0] for lo, hi in ker) - (face - 0.45)) < 1e-6
    assert abs(max(hi[2] for lo, hi in ker) - (zo + 0.85)) < 1e-6 and abs(min(lo[2] for lo, hi in ker) - (zo + 0.55)) < 1e-6
    bowl = (face - 0.22, by, zo + 0.62)                                         # deep inside the bowl: empty
    assert not any(all(lo[k] < p < hi[k] for k, p in enumerate(bowl)) for lo, hi in ker)
    assert min(lo[2] for m, lo, hi in parts) > zo + 0.35                        # wall-hung, no Ständer
    taps = {round((lo[1] + hi[1]) / 2 - by, 2) for m, lo, hi in parts
            if m == "Metall" and hi[0] > face - 0.005 and zo + 1.0 < lo[2] and hi[2] < zo + 1.15}
    assert taps == {-0.07, 0.07}                                                # two wall taps, rosettes on the tiles
    fl = ("OG", "OG_Fliesen")
    assert {_part_at(fl, 8.582, by + d, z) for d in (-0.38, 0, 0.38) for z in (zo + 0.2, zo + 0.9)} <= {"Fliese", None}
    assert "Fliese" in {_part_at(fl, 8.582, by + d, zo + 0.5) for d in (-0.28, -0.23)}
    tiles = [(lo, hi) for m, lo, hi in _parts(BP, fl) if lo[0] > 8.5 and hi[0] < 8.6 and 3.6 < lo[1] and hi[1] < 6.06 and lo[2] < zo + 1.2]
    assert abs(min(lo[1] for lo, hi in tiles) - (by - 0.42)) < 0.01 and abs(max(hi[1] for lo, hi in tiles) - (by + 0.42)) < 0.01
    frame = [(lo, hi) for m, lo, hi in _parts(BP, ("OG", "OG_Spiegel")) if m == "Kiefer" and lo[0] > 8.5 and 3.6 < lo[1] < 6.0]
    assert len(frame) == 4
    assert abs(min(lo[1] for lo, hi in frame) - (by - 0.40)) < 1e-6 and abs(max(hi[1] for lo, hi in frame) - (by + 0.40)) < 1e-6
    assert abs(min(lo[2] for lo, hi in frame) - (zo + 1.17)) < 1e-6 and abs(max(hi[2] for lo, hi in frame) - (zo + 2.02)) < 1e-6
    assert not [1 for m, lo, hi in _parts(BP, ("OG", "OG_Moebel")) if m == "Emaille" and lo[0] > 7.9]   # #136: no tower here
    assert ((8.59, by), round(zo + house_core.WANDLAMPE_SPIEGEL_H, 3), (-1, 0)) in \
        [((round(x, 3), round(y, 3)), z, f) for (x, y), z, f in _rosettes(BP, ("OG", "OG_Wandlampen"))]
    door, = [d for d in BP.doors if d["c"] == "OG" and abs(d["hinge"][1] - 6.06) < 0.01 and 7.1 < d["hinge"][0] < 7.2]
    h = door["hinge"][:2]
    r = max(math.dist(h, p[:2]) for p in door["leaf"])
    corners = lambda lo, hi: [(x, y) for x in (lo[0], hi[0]) for y in (lo[1], hi[1])]
    assert all(math.dist(h, p) >= r + 0.05 for m, lo, hi in parts for p in corners(lo, hi))   # outside the sweep
    bl, bh = [min(lo[k] for m, lo, hi in parts) for k in range(3)], [max(hi[k] for m, lo, hi in parts) for k in range(3)]
    front = ((bl[0] - 0.60, bl[1], zo + 0.05), (bl[0], bh[1], zo + 1.8))
    for o in ("Moebel", "Sanitaer", "Fliesen", "Spiegel", "Wandlampen"):
        _clear(list(_parts(BP, ("OG", "OG_" + o))), [front], o)


def test_waschkueche_open_cupboard_with_laundry_baskets_on_the_west_wall():
    """Waschküche: on the right-hand wall seen from the door (west, x 5.59) an open spruce
    cupboard, 2.0 m high, from near the table (y 3.612) and, since #136 (the washer tower stands in the freed NW
    corner: „der Schrank wird um die Hälfte schmäler, steht weiterhin nah am Tisch“), half as long as the 2.338 of #61
    (to 4.781): two sides, continuous shelves without dividers, two coarsely woven wicker laundry baskets per shelf."""
    zo = house_core.Z_OG
    room = [p for p in part_list(("OG", "OG_Moebel")) if 5.59 <= p[1][0] and p[2][0] <= 8.59 and 2.79 <= p[1][1] and p[2][1] <= 6.06]
    table = [p for p in room if p[0] == "FichteX" and p[2][2] > zo + 0.7][0]
    carcass = [p for p in room if p[0] in ("FichteY", "FichteZ") and p[2][0] < 6.3 and p[1][1] > table[2][1]]
    assert carcass
    lo = [min(p[1][k] for p in carcass) for k in range(3)]; hi = [max(p[2][k] for p in carcass) for k in range(3)]
    assert 5.59 < lo[0] < 5.62 and hi[0] - lo[0] > 0.5                       # against the west wall
    assert abs(hi[2] - zo - 2.0) < 0.01
    leaf = [l for c, l in house_core.LEAVES if c == "OG" and 7.0 < max(l[0][0], l[1][0]) < 7.3
            and 5.0 < min(l[0][1], l[1][1]) < 6.06][0]                       # (open 90°, #29)
    assert table[2][1] < lo[1] and hi[0] < min(leaf[0][0], leaf[1][0])        # clear of table and leaf
    assert abs(lo[1] - 3.612) < 0.03 and abs((hi[1] - lo[1]) - 2.338 / 2) < 0.03   # near the table, half as long (#136)
    uprights = [p for p in carcass if p[0] == "FichteZ" and p[2][0] - p[1][0] > 0.3]
    assert len(uprights) == 2                                                 # the two sides, no dividers
    boards = [p for p in carcass if p[0] == "FichteY" and p[2][2] - p[1][2] < 0.03]
    assert len(boards) == 4 and all(b[2][1] - b[1][1] > hi[1] - lo[1] - 0.05 for b in boards)   # continuous
    baskets = [p for p in room if p[0] == "Weide"]
    bottoms = [p for p in baskets if p[2][2] - p[1][2] < 0.02]
    assert len(bottoms) == 6                                                  # 2 per shelf (#136; 3 before)
    assert len(baskets) > 6 * 100                                             # woven from strands
    front = [p for p in baskets if 0.02 < p[2][2] - p[1][2] < 0.04 and p[1][2] - bottoms[0][1][2] < 0.2
             and abs(p[2][0] - bottoms[0][2][0]) < 0.015 and p[2][1] - p[1][1] > p[2][0] - p[1][0]]
                                                                              # weavers along the fronts
    assert len({round(p[2][0], 3) for p in front}) == 2                       # strands in and out: a weave
    assert all(lo[k] <= p[1][k] and p[2][k] <= hi[k] for p in baskets for k in range(3))   # inside it
    laundry = [p for p in room if p[0] in ("Leinen", "Bettwaesche", "Creme")]
    assert all(any(b[1][0] < p[1][0] and p[2][0] < b[2][0] and b[1][1] < p[1][1] and p[2][1] < b[2][1]
                   and abs(p[1][2] - b[2][2]) < 0.002 for p in laundry) for b in bottoms)   # laundry in each


def test_stube_sofa_facing_the_corner_pier():
    """Stube: a three-seater sofa after input/2026-11-05 input/sofa.tiff (linen, low base, square
    arms, loose seat and back cushions, two scatter pillows), facing the corner pier between the
    two big windows (room corner 14.351, 0.415); its centre 3/4 of the way from there to the Ofen
    block's room corner (10.96, 4.64, bed included)."""
    s, o = (14.351, 0.415), (10.96, 4.64)
    c = (s[0] + 0.75 * (o[0] - s[0]), s[1] + 0.75 * (o[1] - s[1]))
    linen = [p for p in part_list(("EG", "EG_Moebel")) if p[0] == "Leinen" and 9.06 < p[1][0] and p[2][1] < 5.85]
    vs = [v for p in linen for v in p[3]]
    assert len(linen) >= 3 + 3 + 3 + 2                              # base + arms/back, 3 + 3 cushions, 2 pillows
    lo = [min(v[k] for v in vs) for k in range(3)]; hi = [max(v[k] for v in vs) for k in range(3)]
    cx, cy = sum(v[0] for v in vs) / len(vs), sum(v[1] for v in vs) / len(vs)
    d = ((s[0] - c[0]) / math.dist(s, c), (s[1] - c[1]) / math.dist(s, c))   # towards the pier
    u = (-d[1], d[0])
    along = [(v[0] - c[0]) * u[0] + (v[1] - c[1]) * u[1] for v in vs]
    across = [(v[0] - c[0]) * d[0] + (v[1] - c[1]) * d[1] for v in vs]
    assert 2.1 <= max(along) - min(along) <= 2.4                    # three seats
    assert abs(max(along) + min(along)) < 0.02 and abs(max(across) + min(across)) < 0.02   # centred on c
    assert 0.85 <= max(across) - min(across) <= 1.05 and 0.7 <= hi[2] <= 0.95
    for _, _, phi, pv in linen:                                     # back cushions, pillows: away from the pier
        if phi[2] > 0.8:
            assert sum((v[0] - c[0]) * d[0] + (v[1] - c[1]) * d[1] for v in pv) < 0


def test_back_windfang_door_glazed_like_the_front_one():
    """The door between the Flur and the back Windfang (wall x 2.358 .. 2.657, opening y 7.408 ..
    8.506) is glazed like the front Windfang door (door_windfang.jpg): glass above, clear since 2027-01-01 (the user),
    raised panels below; one leaf, opened 90° into the Windfang."""
    glass = [p for p in part_list(("EG", "EG_Innentueren")) if p[0] == "Glas"]
    back = [p for p in part_list(("EG", "EG_Windfangtuer")) if p[0] == "Glas"     # own object: it swings
            and p[2][0] < 2.358 + 0.01 and 7.3 < p[1][1] and p[2][1] < 8.6]
    front = [p for p in glass if p[1][0] > 12.0]
    assert len(back) == 1 and len(front) == 2
    _, lo, hi, _ = back[0]
    assert hi[2] - lo[2] > 0.7 and lo[2] > 0.9                       # upper part of the leaf




def _kochfeld():
    """The Westzeile's cooktop: the Eisen plate on the worktop (lo, hi)."""
    (_, lo, hi, _), = [p for p in part_list(("EG", "EG_Kueche")) if p[0] == "Eisen" and 0.89 < p[1][2] < 0.901
                       and p[2][2] < 0.91]   # (not the Wamsler's flue, #131)
    return lo, hi


def test_kueche_u_in_the_corner():
    """Issue #65 (input/2026-11-30 input/kueche_optionen.svg), #66 (input/2026-12-01 input/kueche_u_v2.svg), #131
    (input/2026-12-02 input/kueche_v3.svg): the kitchen is a U in the Essen's SW corner, 60 deep (fronts 60 from the
    wall faces, the granite 2 cm over them), 2 mm off the walls: the Westzeile along the Heizraum wall to the drywall
    (from the south: blind corner, drawers, the cooktop 90 over drawers in the middle (v3e), drawers, the blind corner
    behind the Nordzeile). 2026-12-30 (input/2026-12-30 input/kueche_umgestellt.png): the Südzeile along the terrace wall to
    x 4.19 (blind corner, drawers), then the Wamsler (test_kueche_wamsler); the Nordzeile along the drywall to x 5.172 (240:
    the dishwasher, the sink, drawers), S and K gone to the Flur wall (test_kueche_hochschrank_und_kuehlschrank).
    Inside 180 x 202.5.
    No wall cabinets; clear of every other EG part."""
    import kueche
    assert kueche.KUECHE_AT == (2.772, 0.415)
    k = list(part_list(("EG", "EG_Kueche")))
    lo = [min(p[1][i] for p in k) for i in range(3)]; hi = [max(p[2][i] for p in k) for i in range(3)]
    assert lo[0] == pytest.approx(2.774) and lo[1] == pytest.approx(0.417) and lo[2] >= 0
    assert hi[0] == pytest.approx(5.172) and hi[1] == pytest.approx(3.638) and hi[2] == pytest.approx(1.16)   # the tap
    fronts = [p for p in k if p[0] == "Front" and 0.1 < p[1][2] and p[2][2] < 0.87]
    west = [p for p in fronts if abs(p[2][0] - 3.372) < 1e-6 and p[1][0] >= 3.352 - 1e-6]
    south = [p for p in fronts if abs(p[2][1] - 1.015) < 1e-6 and p[1][1] >= 0.995 - 1e-6]
    north = [p for p in fronts if abs(p[1][1] - 3.04) < 1e-6 and p[2][1] <= 3.06 + 1e-6 and p[2][2] > 0.8]   # tops
    assert min(p[1][1] for p in west) < 1.02 and max(p[2][1] for p in west) > 3.035
    assert min(p[1][0] for p in south) < 3.38 and max(p[2][0] for p in south) == pytest.approx(4.187)
    assert min(p[1][0] for p in north) < 3.38 and max(p[2][0] for p in north) == pytest.approx(5.169)
    assert round(5.172 - 3.372, 3) == 1.80 and round(3.04 - 1.015, 3) == 2.025                     # inside
    g = ("EG", "EG_Kueche")
    for x, y in ((3.0, 2.9), (4.1, 0.6), (3.385, 2.5), (4.1, 1.03), (3.0, 0.6), (3.0, 3.5), (3.9, 3.3), (3.0, 1.2), (5.1, 3.3)):
        assert _mat_at(BP, g, x, y, 0.88) == "Granit", (x, y)
    for x, y in ((3.40, 2.0), (4.1, 1.04), (3.5, 3.01), (4.2, 0.6), (5.18, 3.3)):
        assert _mat_at(BP, g, x, y, 0.88) is None, (x, y)
    sink = [p for p in k if p[0] == "Stahl" and p[1][2] >= 0.9 - 1e-6 and p[2][2] < 0.91 and p[2][0] - p[1][0] > 0.4]
    assert sink and abs((sink[0][1][0] + sink[0][2][0]) / 2 - 4.272) < 0.002          # the Nordzeile's middle
    assert all(3.04 < p[1][1] and p[2][1] < 3.638 for p in sink)
    # #131 (the user, 2026-12-02): standing at the sink (now facing north) the dishwasher is bottom left, west of it: its
    # door is one front with the pull centred near the top; east of the sink unit the drawers
    pulls = [((p[1][0] + p[2][0]) / 2, p[2][2]) for p in k if p[0] == "Metall" and len(set(map(tuple, p[3]))) > 8
             and abs(p[1][1] - 3.04) < 0.04 and p[2][1] < 3.05]
    assert [round(x, 2) for x, _ in pulls if 3.40 < x < 3.972] == [3.67]                    # dishwasher: one, centred
    assert sum(4.572 < x < 5.172 for x, _ in pulls) == 3                                    # drawers east of the sink
    clo, chi = _kochfeld()
    assert 2.774 < clo[0] and chi[0] < 3.392 and abs((clo[1] + chi[1]) / 2 - 2.0275) < 0.002         # in the middle
    assert abs(chi[1] - clo[1] - 0.87) < 0.005 and abs(chi[0] - clo[0] - 0.52) < 0.005             # cooktop 90
    assert not [p for p in k if p[0] == "Eisen" and p[2][2] < 0.86 and abs(p[2][0] - 3.372) < 0.03 and p[1][1] > 2.14]   # no built-under oven
    others = [(lo, hi) for key in BP.geo if key[0] == "EG" and key[1] not in ("EG_Kueche", "EG_Boden", "EG_Bodenbelag")
              for m, lo, hi in _parts(BP, key)] + _leaf_boxes(BP, "EG", 0.0)
    _clear([(m, lo, hi) for m, lo, hi, _ in k], others, "Küche")


def test_kueche_hochschrank_und_kuehlschrank():
    """#131 (input/2026-12-02 input/kueche_v3.svg), 2026-12-30 (input/2026-12-30 input/kueche_umgestellt.png): the tall cabinet S
    and the fridge K, from the Nordzeile's end to the Flur wall into the Wamsler's former place, between the Küchentür's
    architrave (7.03) and the Abzug (8.227); 2027-01-01 (the user) 33 cm
    further right against the Stube wall (8.557), brown, round the Abzug, and after the user's photo
    (input/2027-01-01 input/bauernschrank.png) one Bauernschrank in old pine round both: a 6 cm post on its free west side,
    bun feet, a cornice to the top, framed doors with a panel of boards, small iron hinges, a key in its escutcheon; 59.5 wide each, 60 deep, facing south (EG_Hochschrank_Kueche, house only), to the
    ceiling (15 mm under it, so they divide no room: house_core.room_parts). S: the oven at chest height (black glass
    door from 0.95, its control strip to 1.55, a steel handle bar on it) between a door below and a door above; K: its
    door to 1.80 and a cabinet door over it. Clear of the other EG parts and the door leaves."""
    k = list(part_list(("EG", "EG_Hochschrank_Kueche")))
    S, K, YH = (7.364, 7.959), (7.959, 8.554), 5.249
    inside = lambda p, xs: xs[0] - 1e-6 <= p[1][0] and p[2][0] <= xs[1] + 1e-6
    assert not {"Front", "Metall", "Fuge"} & {p[0] for p in k}                                     # no blue, no cup pulls
    body = [p for p in k if p[0] == "AltkieferZ" and p[2][2] > 0.1]                                # (without feet, cornice)
    lo = [min(p[1][i] for p in body) for i in range(3)]; hi = [max(p[2][i] for p in body) for i in range(3)]
    assert lo == pytest.approx([7.304, YH - 0.004, 0.076]) and hi == pytest.approx([8.554, 5.847, 2.381])
    trim = [p for p in k if p[0] == "AltkieferX"]                                                  # cornice, foot moulding, rails
    assert min(p[1][1] for p in trim) == pytest.approx(YH - 0.062) and max(p[2][2] for p in trim) == pytest.approx(2.385)
    assert min(p[1][0] for p in trim) == pytest.approx(7.304 - 0.062) and max(p[2][0] for p in trim) <= 8.554 + 1e-6
    feet = [p for p in k if p[0] == "AltkieferZ" and p[2][2] < 0.08]
    assert len(feet) == 3 and all(p[1][2] >= 0.0 and p[2][2] >= 0.076 for p in feet)               # on the floor, to the carcass
    hinges = [p for p in k if p[0] == "Eisen" and p[2][2] - p[1][2] == pytest.approx(0.11) and p[2][0] - p[1][0] < 0.014]
    assert len(hinges) == 8                                                                        # 2 per door
    lamp = [l for l in BP.wall_lights if l[2] < 2.4 and abs(l[0] - 8.057) < 1e-6 and 2.9 < l[1] < 5.85]   # clear of K's door
    assert len(lamp) == 1 and lamp[0][1] + 0.1 < YH - 0.595
    oven = [p for p in k if inside(p, S) and p[0] == "Eisen" and abs(p[1][1] - YH) < 1e-6]
    assert len(oven) == 1 and oven[0][1][2] == pytest.approx(0.9515) and 1.4 < oven[0][2][2] < 1.47
    strip = [p for p in k if inside(p, S) and p[0] == "Stahl" and p[2][2] == pytest.approx(1.55) and p[2][0] - p[1][0] > 0.5]
    assert len(strip) == 1
    doors = lambda xs: sorted((round(p[1][2], 4), round(p[2][2], 4)) for p in k if inside(p, xs) and p[0] == "AltkieferZ"
                              and abs(p[1][1] - YH + 0.004) < 1e-6 and abs(p[1][0] - (xs[0] + 0.003)) < 1e-6)   # left stiles
    assert doors(S) == [(0.218, 0.9485), (1.5515, 2.22)]
    assert doors(K) == [(0.218, 1.7985), (1.8015, 2.22)]
    assert BP.layers["EG_Hochschrank_Kueche"] == "einbauten" and "EG_Hochschrank_Kueche" not in BP.furniture
    others = [(lo, hi) for key in BP.geo if key[0] == "EG" and key[1] not in ("EG_Hochschrank_Kueche", "EG_Boden", "EG_Bodenbelag")
              for m, lo, hi in _parts(BP, key)] + _leaf_boxes(BP, "EG", 0.0)
    legs = [(m, lo, hi) for m, lo, hi, _ in k if not (m == "AltkieferX" and hi[1] > 5.5)]
    for m, lo, hi, _ in k:                                                       # the mouldings run round the corner: two legs
        if m == "AltkieferX" and hi[1] > 5.5:
            legs += [(m, lo, [hi[0], 5.27, hi[2]]), (m, lo, [7.325, hi[1], hi[2]])]
    assert len(legs) == len(k) + 2
    _clear(legs, others, "Hochschrank")


def test_kueche_wamsler():
    """#131, 2026-12-30 (input/2026-12-30 input/kueche_umgestellt.png): the Wamsler wood range (EG_Herd, after the old one, #26,
    input/2026-11-05 input/wamsler.jpeg), 80 wide, 60 deep with its top, 85 high, stands on the terrace wall (face y 0.415)
    at the Südzeile's end (2 cm clear of it), partly under the south window (3.831 .. 4.730, sill 1.03), facing north: steel
    body on a black plinth, the fire door with glass top east, its fire (code/fire.py) facing north; the flue over the
    firebox rises beside the window (5 cm clear at least) and goes into the wall over 1.80, a rosette on it; clear of the
    other EG parts."""
    k = list(part_list(("EG", "EG_Herd")))
    body = [p for p in k if p[2][2] <= 0.851]
    lo = [min(p[1][i] for p in body) for i in range(3)]; hi = [max(p[2][i] for p in body) for i in range(3)]
    assert lo[0] == pytest.approx(4.21) and hi[0] == pytest.approx(5.01) and hi[2] == pytest.approx(0.85)
    assert lo[1] == pytest.approx(0.417) and hi[1] == pytest.approx(0.417 + 0.58 + 0.053, abs=0.002)   # 58 + the rail
    assert {p[0] for p in k} >= {"Stahl", "Eisen", "Ofenglas"} and "EG_Herd" not in BP.furniture
    glass, = [p for p in k if p[0] == "Ofenglas"]
    assert glass[1][0] > 5.01 - 0.27 and glass[1][1] > 0.417 + 0.58                                # east, front
    fire, = [f for f in BP.fires if f["collection"] == "EG" and 4.2 < f["base"][0] < 5.1 and f["base"][1] < 1.1]
    assert glass[1][0] < fire["base"][0] < glass[2][0] and 0.417 + 0.58 < fire["base"][1] < glass[1][1]
    assert fire["u"] == (1.0, 0.0)                                                                     # facing north
    flue = [p for p in k if p[0] == "Eisen" and p[2][2] > 0.86]
    assert min(p[1][1] for p in flue) == pytest.approx(0.415) and min(p[1][2] for p in flue if p[1][1] < 0.43) > 1.80
    assert min(p[1][0] for p in flue if p[2][2] > 1.03 and p[2][0] - p[1][0] < 0.15) > 4.730 + 0.05     # beside the window
    others = [(lo, hi) for key in BP.geo if key[0] == "EG" and key[1] not in ("EG_Herd", "EG_Boden", "EG_Bodenbelag")
              for m, lo, hi in _parts(BP, key)] + _leaf_boxes(BP, "EG", 0.0)
    _clear([(m, lo, hi) for m, lo, hi, _ in k], others, "Wamsler")


def test_wamsler_chimney_up_the_terrace_wall():
    """2026-12-30 (the user): „über den Wamsler einen Kamindurchbruch und dann außen an der Wand entlang ein Kaminrohr
    raufführen“: the flue's axis goes on through the terrace wall (y 0.415 .. 0), outside a steel pipe 20 cm across runs up
    the wall, 45 degrees to the side between the storeys, and ends 1 m over the roof; one object per storey, joined without a gap; clear
    of the shutters, windows, the outside lamps, the rafters and the balconies (only the wall and the eaves are gone through)."""
    objs = [("EG", "EG_Kamin"), ("OG", "OG_Kamin"), ("Dach", "Dach_Kamin")]
    ps = [[p for p in part_list(k)] for k in objs]
    assert all(p[0] == "Stahl" for q in ps for p in q) and all(BP.layers[o] == "haus" for _, o in objs)
    flue = [p for p in part_list(("EG", "EG_Herd")) if p[0] == "Eisen" and p[1][1] < 0.42]              # the rosette inside
    fx, fz = (flue[0][1][0] + flue[0][2][0]) / 2, (flue[0][1][2] + flue[0][2][2]) / 2
    thru = [p for p in ps[0] if p[1][1] < 0 and 0.40 < p[2][1] < 0.415]
    assert len(thru) == 1 and (thru[0][1][0] + thru[0][2][0]) / 2 == pytest.approx(fx) and (thru[0][1][2] + thru[0][2][2]) / 2 == pytest.approx(fz)
    pipes = [max(q, key=lambda p: p[2][2] - p[1][2]) for q in ps]
    assert all(a[2][2] == pytest.approx(b[1][2]) for a, b in zip(pipes, pipes[1:]))                      # one run
    assert all(p[2][1] - p[1][1] == pytest.approx(0.20) and p[2][1] == pytest.approx(-0.06) for p in pipes)
    assert pipes[2][2][2] == pytest.approx(house_core.roof_top(-0.16) + 1.0)
    skip = {"EG_Kamin", "OG_Kamin", "Dach_Kamin", "EG_Waende", "EG_Herd", "Dach", "Dach_Untersicht"}
    others = [(lo, hi) for key in BP.geo if key[1] not in skip and key[0] != "Umgebung" for m, lo, hi in _parts(BP, key)]
    outside = [(m, lo, hi) for q in ps for m, lo, hi, _ in q if hi[1] <= 0.0]
    assert len(outside) > 15
    _clear(outside, others, "Kamin")


def test_borduere_in_kueche_and_stube():
    """2027-01-01 (the user, input/2027-01-01 input/borduere.jpg): a stencilled border under the ceiling on every wall of Küche /
    Essen and Stube: red line and arcs, trefoils and dots blue as the shutters. Each run lies 2 mm before wall all along
    (nothing else in between), faces the room, ends 5 cm under the ceiling and over every opening; not on the plan sheets."""
    ps = list(part_list(("EG", "EG_Borduere")))
    assert {p[0] for p in ps} == {"Laden", "Ochsenblut"} and len(ps) == 2 * len(house_core.BORDUERE) == 20
    assert min(p[1][2] for p in ps) == pytest.approx(2.262) and 2.33 < max(p[2][2] for p in ps) < 2.36
    assert BP.layers["EG_Borduere"] == "haus" and "EG_Borduere" in BP.smooth and "Borduere" in house_core.PLAN["skip_words"]
    walls = [(lo, hi) for m, lo, hi in _parts(BP, ("EG", "EG_Waende"))]
    for ax, face, a, b, s in house_core.BORDUERE:
        for k in range(200):                                                     # the plaster right behind, air right before it
            u = a + (b - a) * (k + 0.5) / 200
            at = lambda t: (u, t, 2.30) if ax == "x" else (t, u, 2.30)
            hit = lambda q: any(all(lo[i] < q[i] < hi[i] for i in range(3)) for lo, hi in walls)
            assert hit(at(face - s * 0.005)) and not hit(at(face + s * 0.005)), (ax, face, u)
    g = BP.geo["EG", "EG_Borduere"]
    for f in g["f"]:                                                             # wound towards the room
        q = [g["v"][i] for i in f]
        nrm = [sum(q[i][(k + 1) % 3] * q[(i + 1) % len(q)][(k + 2) % 3] - q[i][(k + 2) % 3] * q[(i + 1) % len(q)][(k + 1) % 3]
                   for i in range(len(q))) for k in range(3)]
        c = [sum(p[k] for p in q) / len(q) for k in range(2)]
        room = (5.7, 2.0) if c[0] < 8.8 and c[1] < 3.639 else (7.0, 4.5) if c[0] < 8.8 else (11.7, 3.1)
        k = 0 if abs(nrm[0]) > abs(nrm[1]) else 1
        assert nrm[k] * (room[k] - c[k]) > 0
    others = [(lo, hi) for key in BP.geo if key[0] == "EG" and key[1] not in ("EG_Borduere",) for m, lo, hi in _parts(BP, key)]
    _clear([(m, lo, hi) for m, lo, hi, _ in ps], others, "Bordüre")


def test_old_kueche_gone():
    """Issue #65: the old kitchen in the NE (Spülzeile, Halbinsel, Ostzeile, the Wamsler with its pipe and fire) is
    gone (#131: a Wamsler is back, EG_Herd: test_kueche_wamsler); the Abzug (Kaminschacht, plastered from 1.80 m) stays as wall; the Besenschrank stays in the NW corner behind
    the Küche door, as furniture (EG_Moebel)."""
    import ofen
    assert not hasattr(ofen, "wamsler")                                   # (a new hood since 2027-01-02: test_kueche_haube)
    assert not [p for p in part_list(("EG", "EG_Kueche")) if p[2][0] > 5.5 or p[2][1] > 3.64]   # #66: U to the drywall
    ax0, ay0, az = house_core.ABZUG
    flue = [p for p in part_list(("EG", "EG_Waende")) if abs(p[1][0] - ax0) < 1e-6 and abs(p[1][1] - ay0) < 1e-6]
    assert len(flue) == 1 and flue[0][0] == "Putz" and abs(flue[0][1][2] - 1.80) < 1e-6
    assert flue[0][2][0] == pytest.approx(8.555) and flue[0][2][1] == pytest.approx(5.847)
    besen = [p for p in part_list(("EG", "EG_Moebel")) if p[1][0] > 5.48 and p[2][0] < 6.1 and p[1][1] > 5.2
             and p[2][1] < 5.85]
    body = [p for p in besen if p[0] == "AltkieferZ" and p[2][2] > 0.1]                            # (without cornice, feet, iron)
    lo = [min(p[1][i] for p in body) for i in range(3)]; hi = [max(p[2][i] for p in body) for i in range(3)]
    assert abs(lo[0] - 5.492) < 0.003 and abs(hi[0] - 6.002) < 0.003 and abs(lo[1] - 5.297) < 0.005
    assert hi[1] <= 5.849 and abs(hi[2] - 2.20) < 0.01 and "EG_Moebel" in BP.furniture
    assert {p[0] for p in besen} == {"AltkieferZ", "AltkieferX", "Eisen"}                           # a small Bauernschrank (2027-01-01)


def test_kueche_haube():
    """2027-01-02 (the user): a stainless steel hood over the cooktop, as wide as its unit (90), against the Heizraum wall,
    70 over the worktop, up to the ceiling; the Muldenlüfter (#61) is gone: on the cooktop only the four burner rings.
    Clear of every other part (the Wandlampen beside it); nothing else hangs over the cooktop."""
    clo, chi = _kochfeld()
    k = list(part_list(("EG", "EG_Haube")))
    lo = [min(p[1][i] for p in k) for i in range(3)]; hi = [max(p[2][i] for p in k) for i in range(3)]
    assert 2.774 < lo[0] < 2.78 and hi[0] == pytest.approx(lo[0] + 0.504) and hi[0] < 3.372              # inside the fronts
    assert hi[1] - lo[1] == pytest.approx(0.90) and lo[1] < clo[1] and chi[1] < hi[1]
    assert lo[2] == pytest.approx(0.90 + 0.70) and 2.38 < hi[2] < house_core.Z_EG_TOP
    steel = [p for p in k if p[0] == "Stahl"]
    assert max(p[2][2] - p[1][2] for p in steel) > 0.4 and {p[0] for p in k} == {"Stahl", "Metall", "Eisen", "Opalglas"}
    assert house_core.layer_of("EG_Haube", "EG") == "einbauten" and "EG_Haube" not in BP.furniture
    on = [p for p in part_list(("EG", "EG_Kueche")) if p[1][2] >= chi[2] - 1e-6 and p[2][2] <= chi[2] + 0.01
          and clo[0] < p[1][0] and p[2][0] < chi[0] and clo[1] < p[1][1] and p[2][1] < chi[1]]
    assert len(on) == 4 and all(abs((p[2][0] - p[1][0]) - (p[2][1] - p[1][1])) < 1e-6 for p in on)          # no vent
    others = [(a, b) for key in BP.geo if key[0] == "EG" and key[1] not in ("EG_Haube", "EG_Boden", "EG_Bodenbelag")
              for m, a, b in _parts(BP, key)] + _leaf_boxes(BP, "EG", 0.0)
    _clear([(m, a, b) for m, a, b, _ in k], others, "Haube")
    above = [(k[1], m) for k in BP.geo if k[0] == "EG" and k[1] not in ("EG_Waende", "EG_Decke", "EG_Haube")
             for m, plo, phi in _parts(BP, k) if plo[2] > chi[2] + 0.3 and plo[2] < house_core.Z_EG_TOP
             and plo[0] < chi[0] and phi[0] > clo[0] and plo[1] < chi[1] and phi[1] > clo[1]]
    assert above == [], above


def test_kueche_sink_and_tap_in_steel():
    """Request 2026-11-10: sink and tap in steel, metal-coloured. Stahl is light and less than half metallic, so the
    viewer (no environment map, where metal=1 renders black) shows it as bright steel."""
    d = house_core.MAT_DEF["Stahl"]
    assert min(d["rgba"][:3]) >= 0.5 and d["metal"] < 0.5
    assert "Herd" not in house_core.MAT_DEF
    zt = max(p[2][2] for p in part_list(("EG", "EG_Kueche")) if p[0] == "Granit")
    sink = [p for p in part_list(("EG", "EG_Kueche")) if 4.0 < p[1][0] and p[2][0] < 4.6 and 3.05 < p[1][1]
            and p[2][1] < 3.638 and p[1][2] >= zt - 1e-6]                       # basin, rim, tap
    assert len(sink) == 4 and {p[0] for p in sink} == {"Stahl"}


def test_kueche_fronts_after_mallnitz():
    """Request 2026-11-10: the kitchen's cabinets in the style of input/2026-11-10 input/kueche_mallnitz.png, but in
    the house's RAL 5014: frame fronts (a recessed panel in a frame), on every blue front (drawers and doors) a chrome
    cup pull as in Mallnitz (a plate and a hood open at the bottom); carcasses painted alike (FL_Front), no spruce in
    the kitchen. #65: three drawers each in the Westzeile's first two units and the Südzeile's last, one drawer under
    the oven, a door each for the dishwasher and the sink; the blind corner has none. #66: the Nordzeile's three
    placeholder doors, each with its pull near the top. #131: in the Westzeile three drawers each in its three units
    (v3e). 2026-12-30: the Südzeile one unit of three drawers, the Nordzeile a door each for dishwasher and sink and three
    drawers."""
    assert house_core.PAINT["Front"] == house_core.RAL_5014 and "rgba" in house_core.MAT_DEF["Front"]
    k = list(part_list(("EG", "EG_Kueche")))
    assert {p[0] for p in k} <= {"Front", "Metall", "Granit", "Fuge", "Eisen", "Stahl"}
    hood = lambda p: p[0] == "Metall" and len(set(map(tuple, p[3]))) > 8
    hoods = [p for p in k if hood(p) and p[2][2] < 0.86]
    west = [p for p in hoods if p[1][0] > 3.36 and p[2][0] < 3.40 and p[1][1] > 1.015]
    south = [p for p in hoods if p[1][1] > 1.0 and p[2][1] < 1.05 and p[1][0] > 3.40]
    north = [p for p in hoods if p[1][1] > 3.0 and p[2][1] < 3.045 and p[1][0] > 3.37]
    assert len(west) == 3 + 3 + 3 and len(south) == 3 and len(north) == 1 + 1 + 3 and len(hoods) == 17
    for _, lo, hi, vs in west:                                                # open at the bottom: a shell
        assert 0.015 <= hi[0] - 3.372 <= 0.03 and not any(abs(v[0] - hi[0]) < 1e-6 and v[2] < lo[2] + 0.002 for v in vs)
    assert not [p for p in hoods if p[2][0] < 3.372 and p[2][1] < 1.015 + 0.04]          # the blind corner
    ost = [p for p in k if p[0] == "Front" and 1.015 - 1e-6 <= p[1][1] and p[2][1] <= 1.5775 + 1e-6 and p[1][0] > 3.35]
    frame = [p for p in ost if abs(p[2][0] - 3.372) < 1e-6]
    panel = [p for p in ost if p[2][0] < 3.367]
    assert len(frame) == 3 * 4 and len(panel) == 3
    assert not [p for p in k if p[0] == "Metall" and len(set(map(tuple, p[3]))) >= 48]   # no knobs


def test_chairs_are_board_chairs_after_stuhl_png():
    """The 8 chairs at the dining table after input/2026-11-05 input/stuhl.png (the Bibliothek desk has
    its own wooden chair, #127: test_holzstuhl_am_schreibtisch): a thick plank seat on two battens, four splayed tapering stick legs without
    stretchers, one tall backrest board leaning back with a pointed heart cut out near its top, its
    tenon wedged under the seat."""
    parts = list(part_list(("EG", "EG_Stuehle")))
    seats = [p for p in parts if abs(p[2][2] - 0.46) < 0.005 and p[2][2] - p[1][2] >= 0.04]
    assert len(seats) == 8
    centre = lambda p: ((p[1][0] + p[2][0]) / 2, (p[1][1] + p[2][1]) / 2)
    mean = lambda vs, k: sum(v[k] for v in vs) / len(vs)
    legs = [p for p in parts if p[1][2] < 0.01]
    assert len(legs) == 4 * 8
    for _, _, hi, vs in legs:
        foot = [v for v in vs if v[2] < 0.01]; head = [v for v in vs if v[2] > hi[2] - 0.001]
        c = min((centre(s) for s in seats), key=lambda q: math.dist(q, (mean(foot, 0), mean(foot, 1))))
        assert math.dist(c, (mean(foot, 0), mean(foot, 1))) - math.dist(c, (mean(head, 0), mean(head, 1))) > 0.04   # splayed
        assert max(v[0] for v in foot) - min(v[0] for v in foot) < max(v[0] for v in head) - min(v[0] for v in head) + 0.02   # tapering
    assert not [p for p in parts if p[1][2] > 0.02 and p[2][2] < 0.35]                       # no stretchers
    board = [p for p in parts if p[2][2] > 0.85]
    assert len(board) == 4 * 8                                                # two sides, above and below the heart
    assert sum(len(set(p[3])) == 10 for p in board) == 8                      # the piece notched by the heart's point
    for _, _, hi, vs in board:
        c = min((centre(s) for s in seats), key=lambda q: math.dist(q, (vs[0][0], vs[0][1])))
        top = [v for v in vs if v[2] > hi[2] - 0.001]; low = [v for v in vs if v[2] < min(w[2] for w in vs) + 0.001]
        lean = math.dist(c, (mean(top, 0), mean(top, 1))) - math.dist(c, (mean(low, 0), mean(low, 1)))
        assert lean > 0.12 * (top[0][2] - low[0][2])                         # leans back
    assert sum(0.90 <= p[2][2] <= 1.0 for p in board) == 3 * 8                # tall: about 0.95


def test_holzstuhl_am_schreibtisch():
    """Issue #127: the chair at the Büro desk is a wooden country chair with a small seat cushion (its own furniture
    object <c>_Holzstuhl, in the house and in the desk sub-model; the office chair of #48 is gone): solid teak,
    turned front legs, stretchers, a back of slats under an arched top rail, seat top about 45 cm, about 95 cm high;
    a fabric cushion (Boucle) of about 40 x 40 x 5 cm lies on the seat, its bottom on the seat top; no metal, no mesh;
    one rnd for the whole chair; centred on the desk, facing it, seat front just short of the top's front edge; no
    clash with the desk, its frame, the walls, the bookcase, windows and doors (the Büro door too)."""
    import desk
    x0, y0 = desk.DESK_AT
    assert "EG_Holzstuhl" in house_core.FURNITURE and "EG_Buerostuhl" not in house_core.FURNITURE
    assert ("EG", "EG_Buerostuhl") not in BP.geo
    parts = list(part_list(("EG", "EG_Holzstuhl")))
    mats = {m for m, *_ in parts}
    assert mats == {"TeakX", "TeakZ", "Boucle"}, mats                                   # wood and one fabric, nothing else
    assert len({r for r in BP.geo[("EG", "EG_Holzstuhl")]["r"]}) == 1                   # one rnd for the whole chair
    cx = x0 + desk.DESK_W / 2
    cushion = [p for p in parts if p[0] == "Boucle"]
    assert len(cushion) == 1
    _, clo, chi, _ = cushion[0]
    assert 0.37 <= chi[0] - clo[0] <= 0.43 and 0.36 <= chi[1] - clo[1] <= 0.43 and 0.04 <= chi[2] - clo[2] <= 0.06
    seat = [p for p in parts if p[0] != "Boucle" and abs(p[2][2] - clo[2]) < 1e-6 and p[2][0] - p[1][0] > 0.40]
    assert seat, "the cushion's bottom lies on the seat top"
    assert 0.43 <= clo[2] <= 0.48                                                        # seat height
    _, slo, shi, _ = seat[0]
    assert slo[0] <= clo[0] and shi[0] >= chi[0] and slo[1] <= clo[1] and shi[1] >= chi[1]   # the cushion on the seat
    assert abs((slo[0] + shi[0]) / 2 - cx) < 1e-6                                        # centred on the desk
    assert y0 - 0.15 < shi[1] < y0                                                       # front just short of the top
    assert 0.90 <= max(p[2][2] for p in parts) <= 1.0                                    # about 95 cm
    legs = [p for p in parts if p[1][2] < 1e-9]
    assert len(legs) == 4                                                                # on the floor
    turned = [p for p in legs if len({round(v[0] - (p[1][0] + p[2][0]) / 2, 3) for v in p[3]}) > 4]
    assert len(turned) >= 2 and all(p[2][2] < 0.46 for p in turned)                      # turned front legs
    assert [p for p in parts if p[0] != "Boucle" and 0.10 < p[1][2] < 0.30 and p[2][2] < 0.30 and max(p[2][0] - p[1][0], p[2][1] - p[1][1]) > 0.25]   # stretchers
    slats = [p for p in parts if p[2][2] - p[1][2] > 0.15 and p[1][2] > 0.46 and p[2][2] < 0.80 and p[2][0] - p[1][0] < 0.04 and p[1][1] < slo[1] + 0.1]
    assert len(slats) == 5                                                               # back posts and slats
    assert max(p[2][1] for p in slats) < slo[1] + 0.06                                   # behind the seat: faces the desk
    others = [p for o in ("EG_Waende", "EG_Fenster_Tueren", "EG_Innentueren", "EG_Moebel", "EG_Schreibtisch", "EG_Geraete",
                          "EG_Buerotuer", "EG_Stuehle", "EG_Wandlampen")
              for p in _parts(BP, ("EG", o))]
    near = [(lo, hi) for m, lo, hi in others if lo[0] < cx + 1.0 and hi[0] > cx - 1.0 and lo[1] < y0 + 0.2 and hi[1] > y0 - 1.2]
    assert near
    _clear([(m, lo, hi) for m, lo, hi, _ in parts], near + _leaf_boxes(BP, "EG", 0.0), "Holzstuhl")
    bp = house_core.build_desk()
    assert ("Desk", "Desk_Holzstuhl") in bp.geo and ("Desk", "Desk_Buerostuhl") not in bp.geo and ("Desk", "Desk_Stuehle") not in bp.geo
    assert not {"Kunststoff", "Polster", "Netz"} & set(house_core.MAT_DEF)               # the office chair's materials are gone


def test_desk_submodel():
    """code/desk.py: the Büro desk (today's table, 1.948 x 0.991 x 0.75 m) as its own sub-model
    (web/desk.html), at its own origin: two LG 32" monitors showing the screenshots of
    input/2026-11-06 input/ (a12 left, pilcrow right), edge to edge at about 170°, turned towards
    the chair; the MacBook Pro closed, left, partly under the left monitor, a softly lit Apple logo
    on its lid; a white keyboard and a white trackpad in front; all standing on the top; the chair
    at it; dimension lines."""
    import desk
    bp = house_core.build_desk()
    assert {c for c, _ in bp.geo} == {"Desk"} and bp.garden is None
    assert {n for _, n in bp.geo} == {"Desk_Moebel", "Desk_Schreibtisch", "Desk_Handrad", "Desk_Holzstuhl", "Desk_Geraete",
                                      "Desk_Bildschirm_L", "Desk_Bildschirm_R", "Desk_Boden", "Desk_Bodenbelag"}   # + floor (#99)
    v = bp.geo[("Desk", "Desk_Schreibtisch")]["v"]
    lo, hi = [min(p[k] for p in v) for k in range(3)], [max(p[k] for p in v) for k in range(3)]
    assert [round(a, 3) for a in lo[:2] + hi] == [0, 0, desk.DESK_W, desk.DESK_D, 0.75]
    W, D, T = desk.DESK_W, desk.DESK_D, 0.75
    g = bp.geo[("Desk", "Desk_Geraete")]
    assert all(-1e-9 <= x <= W and -1e-9 <= y <= D and z >= T - 1e-9 for x, y, z in g["v"])   # on the top
    assert {"Alu", "Tasten", "Apfel", "Eisen"} <= set(g["m"])
    panes = {}
    for side, img in (("L", "screen_a12"), ("R", "screen_pilcrow")):
        name = "Desk_Bildschirm_" + side
        pg = bp.geo[("Desk", name)]
        (m,) = set(pg["m"])
        d = bp.mat_def[m]
        assert d["image"] == f"textures/{img}.jpg" and (CODE.parent / "web" / "public" / d["image"]).exists()
        w, h = d["size"]
        assert abs(w / h - 16 / 9) < 0.01 and 0.69 < w < 0.71                 # 31.5" 16:9 panel
        loc = [house_core.local(p, bp.pivot[name], bp.turn[name]) for p in pg["v"]]   # pivot: lower-left
        assert abs(min(p[0] for p in loc)) < 1e-9 and abs(max(p[0] for p in loc) - w) < 1e-9
        assert abs(min(p[2] for p in loc)) < 1e-9 and abs(max(p[2] for p in loc) - h) < 1e-9
        assert max(abs(p[1]) for p in loc) < 0.003                            # flat in its plane
        panes[side] = pg["v"]
    assert abs(bp.turn["Desk_Bildschirm_L"] - bp.turn["Desk_Bildschirm_R"] - (180 - 170)) < 1e-9   # 170° apart,
    assert bp.turn["Desk_Bildschirm_L"] > 0                                   # front sides towards the chair
    inner = max(panes["L"], key=lambda p: p[0] - p[2]), min(panes["R"], key=lambda p: p[0] + p[2])   # lower inner corners
    assert math.dist(*inner) < 2 * 0.0085 + 0.004                             # only the two bezels between: touching
    lid = [g["v"][i] for f, m in zip(g["f"], g["m"]) if m == "Apfel" for i in f]
    mac = desk.MAC_X, desk.MAC_X + desk.MAC[0]
    assert all(mac[0] < p[0] < mac[1] and abs(p[2] - T - 0.0168) < 0.001 for p in lid)   # logo on the closed lid
    assert bp.mat_def["Apfel"]["emit"] <= 1.0                                 # softly lit
    left = [p[0] for p in panes["L"]]
    assert mac[0] < min(left) < mac[1]                                        # partly under the left monitor
    assert T + desk.MAC[2] < min(p[2] for p in panes["L"]) - 0.05
    keys = [g["v"][i] for f, m in zip(g["f"], g["m"]) if m == "Tasten" for i in f]
    assert max(p[1] for p in keys) < 0.5 and max(p[2] for p in keys) < T + 0.02   # flat, in front
    assert len(bp.dims) >= 5 and any("Tisch 190" in t for _, _, t in bp.dims)


def test_desk_built_into_the_bibliothek():
    """The desk sub-model stands in the Bibliothek (SW corner 10.943 / 11.471: #10 kept the old centre in x and the back edge),
    unrotated; its devices and screens are loose furniture ("Eingerichtet"), the screens keep their
    pivots."""
    import desk
    sub = house_core.build_desk()
    house_core.build()                                                    # restore the registries
    x0, y0 = desk.DESK_AT
    for n in ("Geraete", "Bildschirm_L", "Bildschirm_R", "Schreibtisch", "Handrad"):
        a, b = sub.geo[("Desk", "Desk_" + n)]["v"], BP.geo[("EG", "EG_" + n)]["v"]
        assert len(a) == len(b) and all(math.dist((p[0] + x0, p[1] + y0, p[2]), q) < 1e-9 for p, q in zip(a, b))
        assert "EG_" + n in BP.furniture
    px, py, pz = sub.pivot["Desk_Bildschirm_L"]
    assert math.dist(BP.pivot["EG_Bildschirm_L"], (px + x0, py + y0, pz)) < 1e-9
    assert BP.turn["EG_Bildschirm_L"] == sub.turn["Desk_Bildschirm_L"]
    assert desk.DESK_AT == (10.943, 11.471)


def test_back_door_has_lever_handles_inside_and_outside():
    """Back door (west wall): a black lever handle outside (on the lock plate) and inside (on its
    own backplate), at the lock (south side), levers pointing towards the hinge (north): open, the
    leaf lies along the back hall's north wall (request 2026-11-10)."""
    levers = [(lo, hi) for m, lo, hi, _ in part_list(("EG", "EG_Hintertuer"))
              if m == "Eisen" and 1.0 < lo[2] and hi[2] < 1.15 and hi[1] - lo[1] > 0.12]
    assert any(hi[0] < -0.04 for lo, hi in levers)                           # outside the leaf
    assert any(lo[0] > 0.09 for lo, hi in levers)                            # inside
    assert all(lo[1] < 7.408 + 0.09 + 0.12 for lo, hi in levers)             # at the lock, south side


def _floor_at(coll, x, y):
    """Material of the floor-cover piece under (x, y) (None in a joint)."""
    g = BP.geo[(coll, coll + "_Bodenbelag")]
    for first, n in BP.parts[(coll, coll + "_Bodenbelag")]:
        vs = [g["v"][i] for f in g["f"][first:first + n] for i in f]
        if min(v[0] for v in vs) < x < max(v[0] for v in vs) and min(v[1] for v in vs) < y < max(v[1] for v in vs):
            return g["m"][first]


def test_bathrooms_have_limestone_like_the_eg_corridor():
    """Request 2026-11-08: Bäder get the limestone of the EG Flur; the Bad of the Großeltern a
    limestone in its niche (shower, WC; request 2026-11-09), oak elsewhere (#86: no strip along the west wall)."""
    pts = lambda c, ps: {_floor_at(c, x, y) for x, y in ps} - {None}
    assert pts("OG", [(0.4, 6.6), (1.2, 7.5), (2.5, 8.5), (2.1, 5.55), (2.1, 6.4)]) == {"Kalkstein"}  # Gästebad + shower
    assert pts("OG", [(1.0, 6.49), (1.62, 6.0), (1.62, 6.49), (0.8, 6.0)]) == {"Kalkstein"}   # Gästebad: where the
                                                                                               # old walls stood
    gb = [(lo, hi) for m, lo, hi in _parts(BP, ("OG", "OG_Bodenbelag")) if lo[0] < 2.57 and 5.46 < hi[1] and lo[1] < 8.57]
    assert not [(a, b) for i, a in enumerate(gb) for b in gb[i + 1:]                       # no stone twice
                if all(a[0][k] < b[1][k] - 1e-6 and b[0][k] < a[1][k] - 1e-6 for k in range(2))]
    assert pts("OG", [(5.65, 0.45), (7.0, 1.5), (8.55, 2.55)]) == {"Kalkstein"}                       # Bad S
    assert pts("OG", [(4.0, 7.5)]) == {"Eiche"} and pts("OG", [(7.0, 4.0)]) == {"Kalkstein"}          # Flur; HWR (#28)
    assert pts("EG", [(0.71, 11.656)]) == {"Eiche"} and pts("EG", [(1.81, 10.7)]) == {"Eiche"}   # Bad Großeltern
    assert pts("EG", [(1.6, 9.3)]) == {"Kalkstein"}                                                    # its WC (#61)
    assert pts("EG", [(5.0, 7.5)]) == {"Kalkstein"}                                                    # EG Flur


def _part_at(key, x, y, z):
    """Material of the first part of GEO object `key` whose bounding box holds (x, y, z)."""
    if key not in BP.geo:
        return None
    g = BP.geo[key]
    for first, n in BP.parts[key]:
        vs = [g["v"][i] for f in g["f"][first:first + n] for i in f]
        if all(min(v[k] for v in vs) < p < max(v[k] for v in vs) for k, p in enumerate((x, y, z))):
            return g["m"][first]


# the WCs walled on three sides: (collection, floor z, interior rectangle, door span on the north wall); the
# Gästebad's WC (glass on its west side since #32) is checked in test_gaestebad_clearances
WCS = [("EG", 0.0, (0.31, 1.458, 5.475, 6.774), (0.68, 1.44), "snw"),          # Duschbad by the back hall (#61):
                                                                                 # its WC part, east the shower glass
       ("EG", 0.0, (1.21, 2.358, 8.656, 10.076), (1.21, 2.358), "se"),           # WC Großeltern: niche, open to the
                                                                                 # north since #135, west the shower
                                                                                 # glass (#66)
       ("OG", house_core.Z_OG, (8.72, 9.92, 3.98, 6.06), (8.69, 9.72))]          # WC 2,30


def test_wcs_have_green_tiles_to_hip_height():
    """Request 2026-11-08 after input/2026-11-08 input/bad_mallnitz.jpeg: green subway tiles about
    1.1 m high (with a cap row) on all WC walls, cut at the door; the Bäder have none."""
    for c, z, (x0, x1, y0, y1), (da, db), *sides in WCS:
        key, d = (c, c + "_Fliesen"), 0.008
        na, nb = max(((x0, da), (db, x1)), key=lambda s: s[1] - s[0])            # wider tiled part
        s = (sides or ["swe"])[0]
        walls = [((x0 + x1) / 2, y0 + d)] + [(x0 + d, (y0 + y1) / 2)] * ("w" in s) + [(x1 - d, (y0 + y1) / 2)] * ("e" in s)
        if nb - na > 0.05:                                                       # north wall not all open
            walls.append(((na + nb) / 2 - 0.025, y1 - d))
        for x, y in walls:
            hits = {_part_at(key, x + dx, y, z + h) for h in (0.3, 0.45, 0.6, 0.75) for dx in (0.0, 0.05)}
            assert "Fliese" in hits, (c, x, y)
            assert _part_at(key, x, y, z + 1.4) is None
        for dd in (0.003, 0.008, 0.012):
            assert _part_at(key, (da + db) / 2, y1 - dd, z + 0.6) is None              # door left free
    zo = house_core.Z_OG
    assert ("OG", "OG_Fliesen") in BP.geo
    assert all(_part_at(("OG", "OG_Fliesen"), x, y, zo + 0.6) is None
               for x, y in ((1.0, 8.562), (7.0, 0.408)))                               # Gästebad, Bad S
    assert _part_at(("OG", "OG_Fliesen"), 5.598, 2.2, zo + 0.6) in ("Fuge", "Kalkstein")   # Bad S west wall: the 2nd shower (#33, #134)


def test_wc_fixtures_after_the_photo():
    """WCs after the same photo: floor-standing toilet with a close-coupled cistern, the hand
    basins on chrome console legs, a black frame round their mirror. The Bäder keep theirs."""
    zo = house_core.Z_OG
    at = lambda wx, wy, fx, fy: lambda u, v: (wx + fx * v - fy * u, wy + fy * v + fx * u)
    for c, z, *w in [("EG", 0.0, 0.31 + (0.90 + 2.048) / 2, 8.656, 0, 1), ("EG", 0.0, 0.8145, 5.475, 0, 1),
                     ("OG", zo, 1.9445, 5.46, 0, 1), ("OG", zo, 9.26, 3.98, 0, 1)]:
        M, key = at(*w), (c, c + "_Sanitaer")
        assert _part_at(key, *M(0, 0.10), z + 0.60) == "Keramik", w            # cistern
        assert _part_at(key, *M(0, 0.40), z + 0.03) == "Keramik", w            # pedestal on the floor
    for c, z, *w in [("OG", zo, 9.92, 4.95, -1, 0)]:                        # the Bad Großeltern's WC has none
        M, key = at(*w), (c, c + "_Sanitaer")
        assert {_part_at(key, *M(s * 0.20, 0.36), z + 0.30) for s in (-1, 1)} == {"Metall"}, w   # Ständer legs
        assert {_part_at((c, c + "_Spiegel"), *M(s * 0.27, 0.02), z + 1.60) for s in (-1, 1)} == {"Eisen"}, w    # frame
    assert _part_at(("OG", "OG_Spiegel"), *at(6.11, 0.40, 0, 1)(0.27, 0.02), zo + 1.6) != "Eisen"


def _waschbecken(key, wall, w, d, taps, z, tile=0.0, bp=None):
    """Check one Waschbecken (input/2026-11-12 input/) of object `key`: wall = (wx, wy, fx, fy), the
    basin's centre on the wall face, facing into the room; `tile` = what stands between plaster and
    basin. Rectangular ceramic basin w x d, top z + 0.85, 17 cm high, hollow; `taps` mixers; one
    drain; on the Ständer: two legs to the floor at the front corners with a rail at 0.52 between
    them, side rails back to the wall, a trap under the drain. Returns the basin's and Ständer's parts (material, lo, hi) in world coordinates."""
    bp = bp or BP
    wx, wy, fx, fy = wall
    ox, oy = wx + fx * tile, wy + fy * tile
    uv = lambda x, y: (-(x - ox) * fy + (y - oy) * fx, (x - ox) * fx + (y - oy) * fy)

    def span(lo, hi):                                                      # (u0, u1, v0, v1) of a box
        us, vs = zip(*(uv(x, y) for x in (lo[0], hi[0]) for y in (lo[1], hi[1])))
        return min(us), max(us), min(vs), max(vs)

    top, zb = z + 0.85, z + 0.68
    parts = [(m, lo, hi) for m, lo, hi in _parts(bp, key) if m in ("Keramik", "Metall") and z - 1e-6 <= lo[2]
             and hi[2] <= top + 0.25 and (s := span(lo, hi)) and -w / 2 - 0.03 <= s[0] and s[1] <= w / 2 + 0.03
             and -0.002 <= s[2] and s[3] <= d + 0.03]
    ker = [(lo, hi) for m, lo, hi in parts if m == "Keramik"]
    met = [(lo, hi) for m, lo, hi in parts if m == "Metall"]
    assert len(ker) >= 5, key                                              # hollow, not a block
    sp = [span(lo, hi) for lo, hi in ker]
    assert abs(min(s[0] for s in sp) + w / 2) < 1e-6 and abs(max(s[1] for s in sp) - w / 2) < 1e-6, key
    assert abs(min(s[2] for s in sp)) < 1e-6 and abs(max(s[3] for s in sp) - d) < 1e-6, key
    assert abs(max(hi[2] for lo, hi in ker) - top) < 1e-6 and abs(min(lo[2] for lo, hi in ker) - zb) < 1e-6, key
    mid = lambda lo, hi: ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2)
    bowl = (lambda u, v: (ox + fx * v - fy * u, oy + fy * v + fx * u))(0.0, d * 0.6)
    assert not any(all(lo[k] < p < hi[k] for k, p in enumerate((*bowl, top - 0.05))) for lo, hi in ker), key
    assert len([1 for lo, hi in met if abs(lo[2] - top) < 1e-6]) == taps, key           # mixer bodies on the deck
    drains = [(lo, hi) for lo, hi in met if abs(lo[2] - (zb + 0.03)) < 1e-6 and hi[2] - lo[2] < 0.01]
    assert len(drains) == 1, key
    du, dv = uv(*mid(*drains[0]))
    assert abs(du) < 1e-6, key                                                           # one drain, centred
    legs = [uv(*mid(lo, hi)) for lo, hi in met if lo[2] <= z + 0.02 and hi[2] >= zb - 0.03]
    assert sorted(round(u, 3) for u, v in legs) == [round(-w / 2 + 0.05, 3), round(w / 2 - 0.05, 3)], key
    assert all(abs(v - (d - 0.05)) < 1e-6 for u, v in legs), key
    rail = [span(lo, hi) for lo, hi in met if abs((lo[2] + hi[2]) / 2 - (z + 0.52)) < 1e-3]
    assert any(s[1] - s[0] >= w - 0.12 for s in rail), key                                # front rail
    assert len([s for s in rail if s[2] <= 0.002 and s[3] - s[2] >= d - 0.12]) >= 2, key  # side rails to the wall
    assert any(abs(uv(*mid(lo, hi))[0]) < 1e-6 and lo[2] < z + 0.40 and hi[2] <= zb for lo, hi in met), key   # trap
    return parts


def _clear(parts, boxes, what):
    """No part's box intersects any of the boxes ((x0, y0, z0), (x1, y1, z1))."""
    for m, lo, hi in parts:
        for a, b in boxes:
            assert not all(lo[k] < b[k] - 1e-6 and hi[k] > a[k] + 1e-6 for k in range(3)), (what, m, lo, hi, a, b)


def _leaf_boxes(bp, c, z, h=2.0):
    """The door leaves of storey c as built (Blueprint.doors), as boxes."""
    return [((min(a[0], b[0]), min(a[1], b[1]), z), (max(a[0], b[0]), max(a[1], b[1]), z + h))
            for d in bp.doors if d["c"] == c for a, b in [d["leaf"]]]


def test_waschbecken_og_wc():
    """OG WC next to the Hauswirtschaftsraum (request 2026-11-12): a Waschbecken einzeln 50 x 40 on
    its Ständer on the east wall, in front of the tiles, between the toilet and the door leaf (open
    90 deg into the WC); its black-framed mirror moves with it."""
    zo = house_core.Z_OG
    parts = _waschbecken(("OG", "OG_Sanitaer"), (9.92, 4.95, -1, 0), 0.50, 0.40, 1, zo, house_core.WC_TILE_T)
    _clear(parts, _leaf_boxes(BP, "OG", zo), "door leaf")
    toilet = [(lo, hi) for m, lo, hi in _parts(BP, ("OG", "OG_Sanitaer")) if m == "Keramik"
              and 8.9 < lo[0] and hi[0] < 9.6 and 3.98 <= lo[1] and hi[1] < 4.75]
    assert toilet
    _clear(parts, toilet, "toilet")


def test_keramik_bright_white():
    """Request 2026-11-12: the Waschbecken are bright white, not beige: Keramik is a neutral white."""
    r, g, b, _ = house_core.MAT_DEF["Keramik"]["rgba"]
    assert r == g == b >= 0.95


def test_waschbecken_og_baeder():
    """OG Bäder (request 2026-11-12): a Waschbecken on its Ständer on the north wall of the Gästebad at the
    end of the Flur (NW, #18); #32: einzeln 60 between the tub and the door, above it a mirror 80 x 85
    in a 10 cm wooden frame (like the OG Flur's); clear of the door leaves, the shower and the tub. Nadine & Till's
    Bad (S) has a single one since #33 (test_elternbad_layout); nothing there reaches into the window reveal."""
    zo, key = house_core.Z_OG, ("OG", "OG_Sanitaer")
    showers = [((0.31, 5.46, zo), (1.319, 6.855, zo + 2.05)), ((0.31, 6.856, zo), (1.074, 8.57, zo + 0.58))]   # + tub
    for wall, w in (((1.46, 8.57, 0, -1), 0.60),):                                # NW: Gästebad (#18, #32)
        parts = _waschbecken(key, wall, w, 0.47, 1, zo)
        _clear(parts, _leaf_boxes(BP, "OG", zo) + showers, wall)
        cx, cy = wall[:2]
        mixers = sorted(round((lo[0] + hi[0]) / 2 - cx, 3) for m, lo, hi in parts
                        if m == "Metall" and abs(lo[2] - zo - 0.85) < 1e-6)
        assert mixers == [0.0], wall
        mir = [(lo, hi) for m, lo, hi in _parts(BP, ("OG", "OG_Spiegel")) if m == "Spiegel" and abs(lo[1] - cy) < 0.02
               and lo[0] < cx < hi[0]]
        assert len(mir) == 1 and abs((mir[0][0][0] + mir[0][1][0]) / 2 - cx) < 1e-6, wall
        mw = 1.10 if cy < 1 else 0.80                 # Bad S: 110, Gästebad: 80 (#32), x 85 in a 10 cm wooden frame (like the Flur's)
        frame = [(lo, hi) for m, lo, hi in _parts(BP, ("OG", "OG_Spiegel")) if m == "Kiefer" and abs(lo[1] - cy) < 0.05
                 and lo[0] < cx + 1 and hi[0] > cx - 1]
        assert len(frame) == 4
        assert abs(min(lo[0] for lo, hi in frame) - (cx - mw / 2)) < 1e-6 and abs(max(hi[0] for lo, hi in frame) - (cx + mw / 2)) < 1e-6
        assert abs(min(lo[2] for lo, hi in frame) - (zo + 1.17)) < 1e-6 and abs(max(hi[2] for lo, hi in frame) - (zo + 2.02)) < 1e-6
        assert abs(mir[0][1][0] - mir[0][0][0] - (mw - 0.20)) < 1e-6
    assert max(hi[0] for m, lo, hi in _parts(BP, key) if lo[1] < 0.9 and 5.5 < lo[0] < 6.9 and hi[2] > zo + 0.5) \
        <= 6.84 - 0.15 + 1e-6                                                # clear of the window reveal
    assert not hasattr(house_core, "basin")


def _parts(bp, key):
    """(material, lo, hi) per Part of object key of Blueprint bp."""
    g = bp.geo.get(key, {"v": [], "f": [], "m": []})
    for first, n in bp.parts.get(key, []):
        vs = [g["v"][i] for f in g["f"][first:first + n] for i in f]
        yield g["m"][first], [min(p[k] for p in vs) for k in range(3)], [max(p[k] for p in vs) for k in range(3)]


def _rosettes(bp, key):
    """(wall point (x, y), rosette centre height z, facing (fx, fy)) of every Wandlampe in object key: its
    rosette is the Messing disc 8.4 across and about 2 deep (0.5 mm off the wall), facing the side its shade hangs on."""
    parts = list(_parts(bp, key))
    shades = [((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2) for m, lo, hi in parts if m == "Opalglas"]
    out = []
    for m, lo, hi in parts:
        d = [hi[k] - lo[k] for k in range(3)]
        thin = 0 if d[0] < d[1] else 1                                   # the axis across the wall
        if m != "Messing" or abs(d[2] - 0.084) > 0.002 or abs(d[1 - thin] - 0.084) > 0.002 or d[thin] > 0.025:
            continue
        c = [(lo[k] + hi[k]) / 2 for k in range(3)]
        s = min(shades, key=lambda p: math.dist(p, c[:2]))
        f = [0, 0]
        f[thin] = 1 if s[thin] > c[thin] else -1
        w = list(c[:2])
        w[thin] = lo[thin] - 0.0005 if f[thin] > 0 else hi[thin] + 0.0005  # it stands 0.5 mm off the wall
        out.append(((round(w[0], 3), round(w[1], 3)), round(c[2], 3), tuple(f)))
    return out


def test_wandlampen_over_the_og_mirrors():
    """Issue #19: the Gästebad's mirror becomes 140 x 85, the Flur's 110 x 85 (bottoms stay at 1.17); over
    them 4 and 2 Wandlampen, each centred on its equal share of the mirror's width, rosette centre at
    WANDLAMPE_SPIEGEL_H and clear above the frame. #32: the Gästebad's mirror is 80 x 85 with 2 lamps;
    the west-wall lamp between the windows (now in the shower) went to the north wall over the tub's
    head end, at the same height."""
    zo, H = house_core.Z_OG, house_core.WANDLAMPE_SPIEGEL_H
    assert H == 2.10
    got = _rosettes(BP, ("OG", "OG_Wandlampen"))
    want = [((round(1.46 + d, 3), 8.57), (0, -1)) for d in (-0.2, 0.2)]                     # Gästebad mirror
    want += [((0.703, 8.57), (0, -1))]                                                   # Gästebad tub (0.31 .. 1.095)
    for w, f in want:
        assert (w, round(zo + H, 3), f) in got, (w, f, got)
    for x, y in ((1.46, 8.57),):                                         # the frames end 3+ cm under the rosettes
        top = max(hi[2] for m, lo, hi in _parts(BP, ("OG", "OG_Spiegel")) if m == "Kiefer" and abs(lo[1] - y) < 0.05
                  and lo[0] < x < hi[0])
        assert abs(top - (zo + 2.02)) < 1e-6 and zo + H - 0.042 - top > 0.03


def test_wandlampen_og_placements():
    """Issue #19: the Wandlampen in the OG (31 with the two of 2026-12-30), each centred in the free wall span the request names (two in
    one span at its thirds); at WANDLAMPE_H (1.70, rosette centre above the floor) unless over a mirror
    (WANDLAMPE_SPIEGEL_H). Readings (proposal): "vorne" = east; Jugend's "vorderes Bett" = the east bunk."""
    zo, L, S = house_core.Z_OG, house_core.WANDLAMPE_H, house_core.WANDLAMPE_SPIEGEL_H
    assert L == 1.70
    m = lambda a, b: round((a + b) / 2, 3)
    want = {
        "Gästebad": [((round(1.46 + d, 3), 8.57), S, (0, -1)) for d in (-0.2, 0.2)]           # #32: mirror,
                    + [((m(0.31, 1.095), 8.57), S, (0, -1)), ((2.57, m(5.46, 6.34)), L, (-1, 0))],   # tub, toilet
        "Flur": [((m(4.15, 6.31), 8.57), L, (0, -1)),                                  # Yoga .. Jugend door
                   ((round(7.20 + 4.20 / 3, 3), 8.57), L, (0, -1)), ((round(7.20 + 2 * 4.20 / 3, 3), 8.57), L, (0, -1)),   # .. Bichlach door (11.40)
                   ((m(11.51, 14.35), 6.35), L, (0, 1))],                                # Schlafzimmer door .. east end
        "Yoga": [((6.05, m(8.86, 12.485)), L, (-1, 0)),                                  # middle of the Jugend wall
                 ((m(0.31, 3.88), 12.485), L, (0, -1)),                                  # NW corner .. balcony door
                 ((m(5.074, 6.05), 8.86), L, (0, 1))],                                   # open leaf's end .. SE corner
        "Jugend": [((m(7.20, 8.13), 8.86), L, (0, 1)),                                   # door .. east bunk
                   ((9.08, m(10.96, 12.485)), L, (-1, 0))],                              # east bunk .. north wall
        "Bichlach": [((m(12.28, 14.575), 8.86), L, (0, 1)),                              # door (2026-11-25) .. east wall
                     ((m(10.95, 12.91), 12.485), L, (0, -1))],                           # the two north balcony doors
        "Schlafzimmer": [((m(10.70, 12.84), 0.40), L, (0, 1)),                           # balcony door .. window
                         ((14.35, m(2.67, 4.15)), L, (-1, 0)),                           # the two east balcony doors
                         ((10.07, m(3.84, 5.266)), L, (1, 0))]                           # WC corner .. open leaf's end
                        + [((11.63, y), 0.95, (1, 0)) for y in (1.315, 3.695)],          # 2026-12-30: bedside, on the low wall
        "WC": [((9.26, 3.98), L, (0, 1)), ((9.92, 4.95), S, (-1, 0))],                   # cistern, mirror
        "Waschküche": [((round(5.59 + 0.375 + 0.75 * k, 3), 2.79), waschkueche.LAMPE_H, (0, 1)) for k in range(4)]   # over the table,
                                                                                         # #30: under the glazing
                      + [((8.59, 4.70), S, (-1, 0))],                                    # #29: over the basin's mirror
        "Saschi": [((5.44, m(3.37, 6.06)), L, (-1, 0))],                                 # nightstand .. Flur wall
        "Bad Nadine & Till": [((round(6.14 + d, 3), 0.40), S, (0, 1)) for d in (-0.25, 0.25)]
                             + [((m(7.72, 8.59), 0.40), L, (0, 1))],                # #134: mirror (south wall, west of the window), window
    }
    got = sorted(_rosettes(BP, ("OG", "OG_Wandlampen")))
    flat = sorted((w, round(zo + h, 3), f) for room in want.values() for w, h, f in room)
    same = lambda a, b: math.dist(a[0], b[0]) < 0.0015 and a[1:] == b[1:]     # 1.5 mm: positions at half mm round either way
    miss = ([g for g in got if not any(same(g, w) for w in flat)], [w for w in flat if not any(same(g, w) for g in got)])
    assert len(flat) == 31 and len(got) == len(flat) and miss == ([], []), miss        # 2026-11-25: the Flur
    assert len([p for p in BP.wall_lights if p[2] > house_core.Z_OG]) == 31             # mirror's two are gone


def test_wandlampen_eg_placements():
    """Issue #22: the Wandlampen of the EG at the places agreed on the drawing (input/2026-11-14 input/
    lampen_eg_v1.svg; numbers as there), at WANDLAMPE_H, over the back hall's mirror at WANDLAMPE_SPIEGEL_H.
    Lamp 1 sits between the open Windfang leaf (13.324) and the front door's leaf opened by the film (13.825).
    11, 12 (the Essen's west wall) went with the default layout (#34); 13 went with the Speistür (#65), 8 and 14 with
    the Küche U (#66), which brings 13 of its own.
    Off the plan sheets (PLAN skip_words)."""
    L, S = house_core.WANDLAMPE_H, house_core.WANDLAMPE_SPIEGEL_H
    n, s, e, w = (0, 1), (0, -1), (1, 0), (-1, 0)                         # facing: into the room
    both = [((13.5745, 6.349), L, n),                                     # 1 Windfang: south wall
            ((14.36, 8.576), L, s),                                       # 2 Windfang: Bürotür .. NE corner
            ((13.4485, 5.849), L, s),                                     # 3 Stube: door leaf .. east wall
            ((14.351, 0.8345), L, w),                                     # 4 Stube: SE corner, east pier
            ((9.056, 4.0727), L, e),                                      # 5 Stube: over the bench
            ((5.674, 0.415), L, n),                                       # 10 Essen: terrace door .. window
            ((11.72, 8.576), L, s), ((6.334, 8.576), L, s), ((3.4965, 8.576), L, s),   # 15-17 Flur, north
            ((3.7813, 6.349), 2.2, n), ((4.9057, 6.349), 2.2, n),         # 18, 19 Flur, south: over the Garderobe (#61)
            ((8.285, 6.349), L, n),                                       # 20
            ((8.7015, 8.876), L, n),                                      # 23 Bibliothek (21, 22 gone: 4 over the Tafel)
            ((10.4625, 8.876), S, n), ((11.0875, 8.876), S, n), ((11.7125, 8.876), S, n), ((12.3375, 8.876), S, n),
            ((6.174, 9.89), L, e), ((6.174, 10.904), L, e), ((8.4515, 12.473), L, s),       # 24-26
            ((2.657, 9.366), L, e), ((3.2615, 12.473), L, s),             # 27, 28 Oma & Opa
            ((0.31, 10.2531), S, e), ((0.31, 10.5031), S, e),             # Bad (#135): over the mirror on the west wall,
                                                                          # south of the window
            ((1.784, 8.656), L, n),                                       # (#66; 29 gone), 30 WC: over the cistern (#66;
                                                                          # 31: gone, #61)
            ((0.31, 6.55), S, e),                                         # 32 Duschbad: over the mirror (#61; 33, 34 gone)
            ((0.85, 5.475), L, n), ((0.31, 7.1655), L, e),                # 35, 36 Duschbad; back hall
            ((1.179, 0.45), L, n), ((1.179, 4.945), L, s),                # #87: Heizung, Elektroraum (the annex)
            ] + [((round(2.772 + 2.4 * (k + 0.5) / 4, 4), 3.64), L, s) for k in range(3)] \
              + [((2.772, 0.9963), L, e), ((2.772, 3.0588), L, e)] \
              + [((3.61, 0.415), L, n)] \
              + [((8.557, 4.0935), L, w)]
    # #66 (input/2026-12-01 input/kueche_u_v2.svg): over the Küche U evenly 4 on the drywall (x 2.772 .. 5.172) and 4 on
    # the Heizraum wall (y 0.415 .. 3.64; the inner two moved off the cooktop, 13 cm beside it), on the terrace wall one each side of the window, symmetric (22 cm off it);
    # 3 evenly on the Stube wall between the passage and the Abzug; 8, 14 gone. #131 (kueche_v3.svg v3e): on the drywall only
    # the western two (the eastern two stood in front of S and K); on the Heizraum wall the inner two 13 cm beside the
    # cooktop 90, now in the middle (y 1.5775 .. 2.4775); of the Stube wall's 3 one, in the middle of the passage .. Hochschränke (2027-01-01)
    # 2026-12-30: 7 gone (S and K stand there), the third on the drywall back (over the sink), the one east of the
    # south window gone (the Wamsler's flue)
    # 2027-01-02 (the user): on the Heizraum wall one lamp each side of the hood, in the middle of the free wall, for the 4
    same = lambda a, b: math.dist(a[0], b[0]) < 0.0015 and abs(a[1] - b[1]) < 0.0015 and a[2] == b[2]
    got = [((x, y), z, f) for (x, y), z, f in _rosettes(BP, ("EG", "EG_Wandlampen"))]
    miss = ([g for g in got if not any(same(g, x) for x in both)], [x for x in both if not any(same(g, x) for g in got)])
    assert len(got) == len(both) == 37 and miss == ([], []), miss
    near = lambda pts, xs: all(any(math.dist(p[:2], (x + 0.5 * f[0], y + 0.5 * f[1])) < 0.002 for p in pts) for (x, y), _, f in xs)
    assert near(BP.wall_lights, both)
    assert "Wandlampen" in house_core.PLAN["skip_words"]


def test_tafel_on_the_buero_south_wall_opposite_the_desk():
    """Issue #156: a blackboard 2.50 x 1.35 (frame included; the user 2026-12-03: 15 cm lower, 15 cm less high, so
    0.65 .. 2.00) on the Bibliothek's south wall, facing north, 10 cm clear of the Werkstattofen, clear of the Bürotür's
    casing; the pane is an object of its own whose material carries the chalk image and the pane's size, mapped from
    its pivot (lower corner of the east edge, turned 180). Over it 4 Wandlampen evenly (each centred on its quarter of
    the width) at WANDLAMPE_SPIEGEL_H, the rosette clear of the frame; 21, 22 beside it are gone."""
    wall = 8.876
    fv = BP.geo[("EG", "EG_Tafelrahmen")]["v"]
    x0, x1 = min(p[0] for p in fv), max(p[0] for p in fv)
    z0, z1 = min(p[2] for p in fv if p[2] > 0.5), max(p[2] for p in fv)
    assert abs((x1 - x0) - 2.50) < 0.02 and abs(z0 - 0.65) < 0.01 and abs(z1 - 2.00) < 1e-9
    assert all(p[1] > wall + 0.005 for p in fv)                                   # off the wall, in the room
    stove = [p for p in BP.geo[("EG", "EG_Werkstattofen")]["v"] if p[2] > 0.5]
    assert x0 >= max(p[0] for p in stove) + 0.10 - 1e-6
    casing = min(p[0] for p in BP.geo[("EG", "EG_Innentueren")]["v"] if 12.5 < p[0] < 13.0 and wall < p[1] < wall + 0.06)
    assert x1 <= casing - 0.20
    pv = BP.geo[("EG", "EG_Tafel")]["v"]
    assert all(wall < p[1] < wall + 0.03 for p in pv) and max(p[1] for p in pv) - min(p[1] for p in pv) <= 0.01
    (m,) = set(BP.geo[("EG", "EG_Tafel")]["m"])
    d = BP.mat_def[m]
    w, h = d["size"]
    assert d["image"] == "textures/tafel.jpg" and (CODE.parent / "web" / "public" / d["image"]).exists()
    assert abs(w - 2.45) < 0.03 and abs(h - 1.30) < 0.03 and d["rgba"][0] < 0.2 and not d.get("emit")
    loc = [house_core.local(p, BP.pivot["EG_Tafel"], BP.turn["EG_Tafel"]) for p in pv]
    assert abs(min(p[0] for p in loc)) < 1e-9 and abs(max(p[0] for p in loc) - w) < 1e-9
    assert abs(min(p[2] for p in loc)) < 1e-9 and abs(max(p[2] for p in loc) - h) < 1e-9
    assert BP.layers["EG_Tafel"] == "einbauten" and BP.layers["EG_Tafelrahmen"] == "einbauten"
    assert "EG_Tafel" not in BP.furniture and "EG_Tafelrahmen" not in BP.furniture
    lamps = sorted((x, z) for (x, y), z, f in _rosettes(BP, ("EG", "EG_Wandlampen")) if abs(y - wall) < 1e-3 and f == (0, 1))
    over = [(x, z) for x, z in lamps if x0 < x < x1]
    assert len(lamps) == 5 and len(over) == 4                                      # 23 west of it, 4 over it
    for k, (x, z) in enumerate(over):
        assert abs(x - (x0 + (x1 - x0) * (k + 0.5) / 4)) < 0.0015 and z == house_core.WANDLAMPE_SPIEGEL_H   # rosettes: mm
        assert z - 0.042 >= z1 + 0.05                                              # rosette (r 4.2) over the frame


def test_eg_lamps_clear():
    """Issue #22: every EG lamp (the Ofen bed's too, the hood's strip excluded) hangs on solid wall (B's
    wooden back for 13, 14), clear of every EG object but walls, floors and ceilings, of the door leaves as
    built and of the front door as the film opens it (90 deg about its hinge)."""
    keys = [k for k in BP.geo if k[0] == "EG" and "Wandlampen" in k[1]]
    assert sorted(k[1] for k in keys) == ["EG_Ofen_Wandlampen", "EG_Wandlampen"]
    skip = ("_Waende", "Boden", "Decke", "Wandlampen")
    leaves = _leaf_boxes(BP, "EG", 0.0)
    px, py = 14.73, 6.528                                                  # the front door, opened by film.py
    leaves.append(((px - (7.433 - py), py + (14.65 - px), 0.0), (px - (6.532 - py), py + (14.81 - px), 2.125)))
    others = [(lo, hi) for k in BP.geo if k[0] == "EG" and not any(w in k[1] for w in skip) for m, lo, hi in _parts(BP, k)]
    for key in keys:
        _clear(list(_parts(BP, key)), others + leaves, key[1])
        for (x, y), z, (fx, fy) in _rosettes(BP, key):
            backing = ("EG", "EG_Speis_Rueckwand") if abs(y - 3.715) < 1e-3 else ("EG", "EG_Waende")   # 13, 14: B's back
            if x < 2.2 and y < house_core.ANNEX[3]:
                backing = ("EG", "EG_Anbau")                                   # #87: the annex's own walls
            for s, h in ((0, 0), (0.042, 0), (-0.042, 0), (0, 0.042), (0, -0.042)):
                p = (x - fx * 0.006 - fy * s, y - fy * 0.006 + fx * s, z + h)   # just behind the rosette
                assert _part_at(backing, *p) is not None, (key[1], (x, y, z), p)


def test_every_plan_room_has_a_light():
    """Issue #87: every PLAN_ROOMS room of both storeys (Elektroraum and Heizung of the annex too) has a light inside its
    region (the rectangle of its room_dims lines): a Wandlampe's bulb or a fill light."""
    lights = [(x, y, z >= house_core.Z_OG - 0.1) for x, y, z in BP.wall_lights] + \
             [(x, y, z >= house_core.Z_OG - 0.1) for x, y, z in house_core.ROOM_LIGHTS]
    dims = BP.room_dims
    assert len(dims) == 2 * len(house_core.PLAN_ROOMS) + len(house_core.ROOM_DIMS_EXTRA)   # the extra lines last (#131)
    unlit = []
    for i, (name, st, ax, ay) in enumerate(house_core.PLAN_ROOMS):
        (_, (xa, _, _), (xb, _, _), _), (_, (_, ya, _), (_, yb, _), _) = dims[2 * i], dims[2 * i + 1]
        if not any(xa < x < xb and ya < y < yb and up == (st == "OG") for x, y, up in lights):
            unlit.append((name, st))
    assert unlit == []


def test_room_lights_only_the_speis():
    """Issue #22: the Wandlampen light the rooms at dusk; only the Speis (no lamp) keeps a fill light. The
    OG Bad Nadine & Till's fill light goes too (it has six lamps since #3)."""
    assert house_core.ROOM_LIGHTS == [(4.0, 4.79, 0)]


def test_bedside_lamps_on_the_low_wall_in_the_schlafzimmer():
    """Request 2026-12-30: left and right of the bed in the Schlafzimmer Nadine & Till a bedside lamp on the low wall
    behind it (x 11.48 .. 11.63, 1.20 high): the house's Wandlampe, over the middle of each nightstand, the whole lamp
    below the wall's top, its shade at least 20 cm over the nightstand and beside the headboard."""
    zo = house_core.Z_OG
    lamps = [(lo, hi) for m, lo, hi in _parts(BP, ("OG", "OG_Wandlampen")) if 11.6 < lo[0] < 11.9 and 0.9 < lo[1] < 4.0]
    stands = [(lo, hi) for m, lo, hi in _parts(BP, ("OG", "OG_Moebel")) if m == "FichteZ" and 11.6 < lo[0] and hi[0] < 12.1
              and hi[1] < 4.0 and hi[2] < zo + 0.6 and hi[1] - lo[1] > 0.4]
    assert len(lamps) == 2 * 8 and len(stands) >= 2
    for a, b in ((1.08, 1.55), (3.45, 3.94)):                             # the nightstands
        own = [(lo, hi) for lo, hi in lamps if a < lo[1] and hi[1] < b]
        assert len(own) == 8 and abs(min(lo[1] for lo, hi in own) + max(hi[1] for lo, hi in own) - (a + b)) < 0.01
        assert min(lo[2] for lo, hi in own) > zo + 0.48 + 0.20 and max(hi[2] for lo, hi in own) < zo + 1.20 - 0.05
        assert max(hi[0] for lo, hi in own) < 12.02                       # not beyond the nightstand's front


def test_wandlampen_clear():
    """Issue #19: every Wandlampe hangs on solid wall (its rosette backed by a wall part all round, so
    not over an opening), clear of every door leaf as built, the OG furniture and fixtures, and at
    least 1 cm under the ceiling."""
    zo, key = house_core.Z_OG, ("OG", "OG_Wandlampen")
    lamps = list(_parts(BP, key))
    assert max(hi[2] for m, lo, hi in lamps) <= house_core.Z_OG_TOP - 0.01
    others = [(lo, hi) for k in (("OG", "OG_Moebel"), ("OG", "OG_Klappbett"), ("OG", "OG_Sanitaer"), ("OG", "OG_Fliesen"))
              for m, lo, hi in _parts(BP, k)] + _leaf_boxes(BP, "OG", zo)
    _clear(lamps, others, "Wandlampe")
    for (x, y), z, (fx, fy) in _rosettes(BP, key):
        for s, h in ((0, 0), (0.042, 0), (-0.042, 0), (0, 0.042), (0, -0.042)):
            p = (x - fx * 0.01 - fy * s, y - fy * 0.01 + fx * s, z + h)       # 1 cm into the wall
            assert _part_at(("OG", "OG_Waende"), *p) == "Putz", ((x, y, z), p)


def _mat_at(bp, key, x, y, z):
    return next((m for m, lo, hi in _parts(bp, key) if all(lo[k] < p < hi[k] for k, p in enumerate((x, y, z)))), None)


def test_bad_floor_is_oak_outside_the_niche():
    """Issue #86: in the Bad Großeltern every floor piece north of the niche is oak (no limestone strip along the west
    wall), the niche (shower, WC, its door) stays limestone; sub-model and house alike."""
    import bad
    sub = house_core.build_bad()
    house_core.build()                                                    # restore the registries
    x0, y0 = bad.BAD_AT
    for parts, dy in ((list(_parts(sub, ("Bad", "Bad_Bodenbelag"))), 0.0),
                      ([p for p in _parts(BP, ("EG", "EG_Bodenbelag")) if x0 < p[1][0] < x0 + bad.W
                        and y0 <= p[1][1] < y0 + bad.D], y0)):
        north = [m for m, lo, hi in parts if lo[1] >= dy + bad.NICHE - 1e-6]
        niche = [m for m, lo, hi in parts if hi[1] <= dy + bad.NICHE + 1e-6]
        assert north and set(north) == {"Eiche"}
        assert niche and set(niche) == {"Kalkstein"}
        assert len(north) + len(niche) == len(parts)                      # nothing straddles the line
    assert _floor_at("EG", 0.71, 11.656) == "Eiche" and _floor_at("EG", 0.4, 12.4) == "Eiche"   # the former strip


def test_bad_submodel():
    """code/bad.py: the Großeltern's bathroom at its own origin (the room's inner SW corner, 2.048 x 3.817 m). Issue #66
    (input/2026-12-01 input/bad_grosseltern_v3.svg): WC and walk-in shower in the south, the shower 90 in the west
    (glass 75 from the south wall on its east side, limestone on its walls to 2.0 round the WC window, head on the
    south wall), the toilet in the east with Taubenblau tiles on the south and east wall. Issue #135: the niche's front
    wall is gone (the shower and WC stone runs to where it stood, 1.42 deep, entry 67); the Waschbecken doppelt 120 on
    the west wall, partly under the narrowed west window, partly south of it, with a wood mirror 50 x 85 and two
    Wandlampen over the southern part; the north window is gone; a Schrankwand 172.5 x 60 x 2.385 along the north wall
    from the west wall to the shaft instead of Schrank and Kommode; no door, no shutters."""
    import bad
    bp = house_core.build_bad()
    leaves = [pts for c, pts in house_core.LEAVES if c == "Bad"]
    doors = list(house_core.DOORS)
    house_core.build()                                                    # restore the registries
    assert {c for c, _ in bp.geo} == {"Bad"} and bp.garden is None
    assert {n for _, n in bp.geo} == {"Bad_Waende", "Bad_Sanitaer", "Bad_Fliesen", "Bad_Spiegel", "Bad_Bodenbelag",
                                      "Bad_Boden", "Bad_Wandlampen", "Bad_Moebel", "Bad_Fenster_Tueren", "Bad_Schwelle",
                                      "Bad_Innentueren", "Bad_Schiebetuer_1", "Bad_Schiebetuer_2"}   # + windows (#99), threshold (#152), sliding leaves (#135)
    W, D, H = 2.048, 3.817, 2.40
    assert all(-1e-9 <= x <= W + 1e-9 and -1e-9 <= y <= D + 1e-9 and -1e-9 <= z <= H + 1e-9
               for k, g in bp.geo.items() if k[1] not in ("Bad_Waende", "Bad_Fenster_Tueren", "Bad_Schwelle")
               for x, y, z in g["v"])                # no part outside the room (but the page's four walls, #99)
    assert set(bp.slide) == {"Bad_Schiebetuer_1", "Bad_Schiebetuer_2"} and len(leaves) == 2 and not doors   # #135: two sliding leaves, no hinged door
    wal = ("Bad", "Bad_Waende")
    walls = list(_parts(bp, wal))
    shaft = bad.SCHACHT_X - 0.31
    assert not [1 for _, lo, hi in walls if lo[0] >= -1e-6 and hi[0] <= shaft + 1e-6 and lo[1] >= -1e-6 and hi[1] <= D + 1e-6]   # no wall inside
    for u in (0.05, 0.5, 1.0, 1.9):                                            # where the front wall stood (#135)
        assert _mat_at(bp, wal, u, 1.36, 1.0) is None and _mat_at(bp, wal, u, 1.36, 2.3) is None, u
    for x in (0.3, 0.8, 1.2, 1.6):                                             # the north wall closed: no window (#135)
        assert all(_mat_at(bp, wal, x, D + 0.1, z) == "Putz" for z in (0.5, 1.0, 1.5, 2.0, 2.3)), x
    assert not [1 for m, lo, hi in _parts(bp, ("Bad", "Bad_Fenster_Tueren")) if hi[1] > D - 0.3]
    san, til = ("Bad", "Bad_Sanitaer"), ("Bad", "Bad_Fliesen")
    # the shower in the west: one pane on its east side (x 0.90) from the south wall, 75 long, to 2.0; entry 67 (to 1.42)
    XS, YI = 0.90, 1.42
    glass = [(lo, hi) for m, lo, hi in _parts(bp, san) if m == "Glas"]
    assert len(glass) == 1
    (glo, ghi), = glass
    assert abs((glo[0] + ghi[0]) / 2 - XS) < 1e-6 and 0.0 <= glo[1] <= 0.012 and abs(ghi[1] - 0.754) < 1e-6 and ghi[2] == 2.0
    for x, y, z in ((0.009, 0.2, 1.0), (0.009, 1.38, 1.9), (0.5, 0.009, 1.9)):   # west, south
        assert _mat_at(bp, til, x, y, z) == "Kalkstein", (x, y, z)
    assert _mat_at(bp, til, 0.5, 1.40, 1.0) is None                            # no front wall to clad
    win = (9.12 - 8.656, 9.69 - 8.656)                                         # the WC window (sill 1.57): left free
    assert _mat_at(bp, til, 0.009, sum(win) / 2, 1.8) is None and _mat_at(bp, til, 0.009, sum(win) / 2, 1.4) == "Kalkstein"
    assert not [1 for m, lo, hi in _parts(bp, til) if m == "Kalkstein" and (hi[0] > XS + 1e-6 or hi[1] > YI + 1e-6 or hi[2] > 2.0 + 1e-6)]
    drain = [(lo, hi) for m, lo, hi in _parts(bp, san) if m == "Metall" and hi[2] < 0.03]
    assert len(drain) == 1 and 0.0 < drain[0][0][0] and drain[0][1][0] < XS and abs((drain[0][0][1] + drain[0][1][1]) / 2 - YI / 2) < 1e-6
    head = [(lo, hi) for m, lo, hi in _parts(bp, san) if m == "Metall" and lo[2] >= 1.0 - 1e-6 and hi[1] < 0.3]
    assert head and min(lo[0] for lo, hi in head) > 0.1 and max(hi[0] for lo, hi in head) < XS - 0.1   # on the south wall
    assert not any(m == "Keramik" and hi[0] < XS and hi[1] < YI for m, lo, hi in _parts(bp, san))   # no tray: flush
    # WC in the east: the toilet centred between glass and east wall on the south wall, tiles on south and east wall
    # (the east wall's to the jamb of its opening, 1.42)
    TX = (XS + W) / 2
    assert _mat_at(bp, san, TX, 0.10, 0.60) == "Keramik" and _mat_at(bp, san, TX, 0.40, 0.03) == "Keramik"
    for x, y in ((TX, 0.008), (W - 0.008, 0.6), (W - 0.008, 1.38), (XS + 0.1, 0.008)):
        assert "Fliese" in {_mat_at(bp, til, x + dx, y, h) for h in (0.3, 0.45, 0.6) for dx in (0.0, -0.05)}, (x, y)
    assert not any(m == "Fliese" and (lo[0] < XS - 1e-6 or hi[1] > YI + 1e-6) for m, lo, hi in _parts(bp, til))
    # the west window (house y 10.656 .. 11.77, local 2.0 .. 3.114): 25 % narrower from its south end, north edge kept
    a, b = 10.285 + 0.25 * 1.485, 10.285 + 1.485
    assert bad.WESTFENSTER == (a, b, 0.85) and round(b - a, 5) == 1.11375
    wa, wb = a - 8.656, b - 8.656
    # Waschbecken doppelt 120 x 47 on the west wall: its south end 14 cm north of the shower's stone, 64 cm of it under
    # the window; two mixers; the mirror 50 x 85 in a pine frame on the wall south of the window, over the southern
    # mixer, two Wandlampen over it (one per half of its width)
    BY = 1.444 + 0.60
    parts = _waschbecken(san, (0.0, BY, 1, 0), 1.20, 0.47, 2, 0.0, bp=bp)
    assert BY - 0.60 > YI and BY - 0.60 < wa < BY + 0.60 and BY + 0.60 < wb      # partly south of the window, partly under it
    mir = list(_parts(bp, ("Bad", "Bad_Spiegel")))
    assert {m for m, lo, hi in mir} == {"Kiefer", "Spiegel"}
    MY = (BY - 0.60 + wa) / 2
    assert round(min(lo[1] for m, lo, hi in mir), 3) == round(MY - 0.25, 3) and round(max(hi[1] for m, lo, hi in mir), 3) == round(MY + 0.25, 3)
    assert round(min(lo[2] for m, lo, hi in mir), 3) == 1.17 and round(max(hi[2] for m, lo, hi in mir), 3) == 2.02
    assert max(hi[1] for m, lo, hi in mir) < wa - 0.02 and max(hi[0] for m, lo, hi in mir) <= 0.025 + 1e-6   # clear of the window
    lamps = sorted(_rosettes(bp, ("Bad", "Bad_Wandlampen")))
    assert [(round(x, 3), round(y, 3), round(z, 3), f) for (x, y), z, f in lamps] == \
        [(0.0, round(MY - 0.125, 3), house_core.WANDLAMPE_SPIEGEL_H, (1, 0)), (0.0, round(MY + 0.125, 3), house_core.WANDLAMPE_SPIEGEL_H, (1, 0)),
         (bad.TX + 0.0, 0.0, house_core.WANDLAMPE_H, (0, 1))]                       # + over the cistern (#99)
    assert len(bp.wall_lights) == 3
    assert all(y < wa - 0.05 for (x, y), z, f in lamps if x == 0.0)             # none in the window's way
    # north wall: one Schrankwand from the west wall to the shaft (5 mm clear), 60 deep, 2.385 high (15 mm under the
    # ceiling), four doors with a knob each; clear of the west window
    mob = list(_parts(bp, ("Bad", "Bad_Moebel")))
    box = lambda ps: ([round(min(lo[k] for _, lo, _ in ps), 3) for k in range(3)], [round(max(hi[k] for _, _, hi in ps), 3) for k in range(3)])
    body = [p for p in mob if p[0] != "Eisen"]                                 # without the knobs
    assert len(mob) == len(body) + 4
    assert box(body) == ([0.0, round(D - 0.60, 3), 0.0], [round(shaft - 0.005, 3), D, 2.385])
    assert box(body)[0][1] > wb                                                # clear of the west window
    texts = sorted(t for _, _, t in bp.dims)
    assert texts == sorted(["Dusche 90", "Glas 75", "Einstieg 67", "142 tief", "Doppelwaschbecken 120", "Spiegel 50 × 85",
                            "Schrankwand 172.5", "Westfenster 111.4", "Raumbreite 204.8", "Raumtiefe 381.7"])
    # floor: limestone in the niche zone (shower and WC, to y 1.42, where the front wall stood), oak elsewhere (#86);
    # nothing missing under the old wall; a dark base under the joints
    fl = list(_parts(bp, ("Bad", "Bad_Bodenbelag")))
    at = lambda x, y: {m for m, lo, hi in fl if lo[0] < x < hi[0] and lo[1] < y < hi[1]}
    for x, y in ((0.3, 0.6), (1.5, 0.3), (1.6, 1.0), (2.0, 0.6), (0.4, 1.36), (1.0, 1.36), (2.0, 1.36)):
        assert at(x, y) <= {"Kalkstein"} and at(x + 0.004, y + 0.004) | at(x, y) == {"Kalkstein"}, (x, y)
    for x, y in ((1.5, 2.0), (1.2, 3.6), (2.03, 3.79), (0.4, 3.0), (0.05, 3.79)):
        assert at(x, y) <= {"Eiche"} and at(x + 0.004, y + 0.004) | at(x, y) == {"Eiche"}, (x, y)
    assert min(lo[1] for m, lo, hi in fl if m == "Eiche") >= 1.42 - 1e-6
    assert max(hi[1] for m, lo, hi in fl if m == "Kalkstein") <= 1.42 + 1e-6
    assert [m for m, lo, hi in _parts(bp, ("Bad", "Bad_Boden"))] == ["Fuge"]


def test_bad_built_into_the_grosseltern():
    """The Bad sub-model stands in the house at BAD_AT, unrotated, every part the same; the wall
    between the old WC and Bad and its sliding door are gone; the bedroom wall ends at the niche
    front (#63: 22 cm further north), so Bad and bedroom are open to each other; limestone in the niche (WC and
    shower), oak elsewhere (#86). #66: no sliding leaf; #135: the niche's front wall and its door are gone too,
    no leaf in the Bad at all."""
    import bad
    sub = house_core.build_bad()
    house_core.build()                                                    # restore the registries
    x0, y0 = bad.BAD_AT
    assert bad.BAD_AT == (0.31, 8.656)

    def solids(bp, key, dx=0.0, dy=0.0):
        g = bp.geo[key]
        return {tuple(sorted({(round(g["v"][i][0] + dx, 6), round(g["v"][i][1] + dy, 6), round(g["v"][i][2], 6))
                              for f in g["f"][a:a + n] for i in f})) for a, n in bp.parts[key]}

    for n in ("Sanitaer", "Fliesen", "Spiegel", "Bodenbelag", "Boden", "Wandlampen", "Moebel"):   # not Waende:
        assert solids(sub, ("Bad", "Bad_" + n), x0, y0) <= solids(BP, ("EG", "EG_" + n)), n   # the page's four walls (#99) are cut their own way
    assert "EG_Schiebetuer" not in BP.slide and ("EG", "EG_Schiebetuer") not in BP.geo   # (#135: the two are _1 / _2)
    wl = list(_parts(BP, ("EG", "EG_Waende")))
    assert not any(lo[1] > 10.0 and hi[1] < 10.3 and lo[0] >= 0.3 and hi[0] <= 2.36 for _, lo, hi in wl)   # WC/Bad wall
    assert not any(lo[0] >= 2.35 and hi[0] <= 2.66 and lo[1] < 12.3 and hi[1] > 10.08 and lo[2] < 2.0 for _, lo, hi in wl)
    assert not any(lo[0] > 0.3 and hi[0] < 2.36 and 9.9 < lo[1] and hi[1] < 10.2 for _, lo, hi in wl)   # the front wall (#135)
    assert any(lo[0] >= 2.35 and hi[0] <= 2.66 and abs(hi[1] - 10.076) < 1e-6 and lo[2] < 0.1 for _, lo, hi in wl)   # #63
    assert not any(lo[1] > 10.2 and hi[1] < 10.35 and hi[0] < 2.36 for _, lo, hi in _parts(BP, ("EG", "EG_Innentueren")))
    assert not [1 for c, l in house_core.LEAVES if c == "EG" and 0.3 < l[0][0] < 2.4 and 9.9 < l[0][1] < 10.3]   # no leaf (#135)
    assert _floor_at("EG", 0.71, 11.656) == "Eiche" and _floor_at("EG", 1.81, 10.7) == "Eiche"   # Bad (#86)
    assert _floor_at("EG", 0.8, 9.3) == "Kalkstein" and _floor_at("EG", 1.9, 9.3) == "Kalkstein"   # WC, shower (#63)
    assert _floor_at("EG", 0.8, 10.0) == "Kalkstein" and _floor_at("EG", 1.9, 10.0) == "Kalkstein"   # where the wall stood (#135)


def test_gaestebad_og_walls():
    """Gästebad im 1. Stock (#18): the WC 2,26's wall with its door is gone, the niche is open. #32 (the user's
    addition, decision run-2026-11-15-1633-17): the partition between shower and WC is gone too, replaced by a
    glass wall on its west face line (x 1.319) from the south wall, 9 cm further forward than the wall's 6.15,
    then ("das glas der Dusche … bitte noch 10cm länger", run-2026-11-15-1633-18) 10 cm more: to y 6.34; north
    of it the shower's entrance."""
    zo, key, san = house_core.Z_OG, ("OG", "OG_Waende"), ("OG", "OG_Sanitaer")
    assert all(_part_at(key, x, y, zo + 1.0) is None for x in (1.33, 1.369, 1.41) for y in (5.5, 5.8, 6.1))   # no wall
    assert [_part_at(san, 1.319, y, zo + 1.0) for y in (5.5, 6.0, 6.2, 6.3)] == ["Glas"] * 4                # glass
    assert all(_part_at(san, 1.319, y, zo + h) is None for y in (6.4, 6.6, 6.8) for h in (1.0, 1.9))        # entrance
    glass, = [(lo, hi) for m, lo, hi in _parts(BP, san) if m == "Glas" and 1.3 < lo[0] < 1.33 and lo[1] < 7.0]
    assert abs(glass[1][1] - (6.34 + 0.004)) < 1e-6 and glass[1][1] - 6.15 > 0.15 and glass[1][2] >= zo + 2.0 - 1e-6
    assert _part_at(key, 1.62, 6.0, zo + 1.0) is None                                        # old partition
    assert all(_part_at(key, x, 6.49, zo + h) is None for x in (0.4, 1.0, 1.3) for h in (1.0, 2.3))   # old WC wall
    assert not [d for d in BP.doors if d["c"] == "OG" and d["hinge"][0] < 2.5 and 6.3 < d["hinge"][1] < 6.7]
    assert not [l for c, l in house_core.LEAVES if c == "OG" and max(l[0][0], l[1][0]) < 2.5
                and 6.0 < min(l[0][1], l[1][1]) < 6.7]


def _gaestebad_boxes(bp, c="OG", dx=0.0, dy=0.0):
    """The (material, lo, hi) of every Part the Gästebad brings into the room (fixtures, glass, tiles, limestone,
    mirror, lamps), in house coordinates."""
    out = []
    for o in ("Sanitaer", "Fliesen", "Spiegel", "Wandlampen", "Waende"):
        for m, lo, hi in _parts(bp, (c, c + "_" + o)):
            lo, hi = (lo[0] + dx, lo[1] + dy, lo[2]), (hi[0] + dx, hi[1] + dy, hi[2])
            if 0.30 < lo[0] and hi[0] < 2.575 and 5.44 < lo[1] and hi[1] < 8.575 and (o != "Waende" or hi[0] - lo[0] < 0.2):
                out.append((m, lo, hi))
    return out


def test_gaestebad_og_shower_and_tub():
    """Issue #32: coming in through the Flur door one faces the back wall (west): on the left, in the SW corner,
    the walk-in shower (west wall to the glass, south wall to the tub, head on the south wall); to its right the
    tub 170 x 75 built in along the west wall from y 6.87 to the north wall under the big window: white shell,
    rim 58 under the window's 75 sill, the window over most of it (to look out of), a limestone apron (east) and
    end (south), a deck mixer on the south rim. The user's addition (-17): no tray, the limestone floor runs
    through; the back (west) and side (south) wall in limestone to 2.0, the west wall's small window left free."""
    zo, key = house_core.Z_OG, ("OG", "OG_Sanitaer")
    near = lambda a, b: all(abs(p - q) < 1e-6 for p, q in zip(a, b))
    room = [(m, lo, hi) for m, lo, hi in _gaestebad_boxes(BP)]
    assert not [1 for m, lo, hi in room if m == "Keramik" and hi[0] < 1.33 and hi[1] < 6.87]   # no tray
    assert [_floor_at("OG", x, y) for x, y in ((0.8, 6.0), (1.369, 5.8), (1.9, 6.5))] == ["Kalkstein"] * 3
    drain = [(lo, hi) for m, lo, hi in room if m == "Metall" and abs(lo[2] - zo - 0.018) < 1e-6 and hi[1] < 6.87]
    assert len(drain) == 1 and near(((drain[0][0][0] + drain[0][1][0]) / 2,), ((0.31 + 1.319) / 2,))
    stone = [(lo, hi) for m, lo, hi in room if m == "Kalkstein"]
    west = [b for b in stone if b[0][0] > 0.31 and b[1][0] < 0.323 and b[1][1] < 6.87]
    south = [b for b in stone if b[0][1] > 5.46 and b[1][1] < 5.473 and b[1][0] < 1.33]
    for slabs, k in ((west, 1), (south, 0)):
        assert slabs and abs(max(b[1][2] for b in slabs) - zo - 2.0) < 0.003 and min(b[0][2] for b in slabs) < zo + 0.03
        assert sum((b[1][k] - b[0][k]) * (b[1][2] - b[0][2]) for b in slabs) > 0.85 * (1.4 if k else 1.0) * 2.0 - 0.36
    assert not [b for b in west if b[1][1] > 5.72 and b[0][1] < 6.32 and b[1][2] > zo + 1.48 + 0.003]   # window free
    assert max(b[1][0] for b in south) < 1.319 - 0.004                                       # short of the glass
    riser = [(lo, hi) for m, lo, hi in _parts(BP, key) if m == "Metall" and abs(lo[2] - zo - 1.0) < 1e-6
             and lo[0] < 2.6 and 5.4 < lo[1] < 5.6]
    assert len(riser) == 1 and 0.31 < (riser[0][0][0] + riser[0][1][0]) / 2 < 1.319 and riser[0][0][1] >= 5.472 - 1e-6
    # the user's third addition (run-2026-11-15-1633-19): „die Badewanne ersetzen durch eine wie im heutigen input
    # directory. Mit dem Kopfende zur Dusche. Und zwischen der Dusche und der Badewanne auch eine Glasscheibe“
    # (input/2026-11-15 input/badewanne.webp): a freestanding slipper tub 165 x 75 on four claw feet
    tub = [(lo, hi) for m, lo, hi in room if m == "Keramik" and lo[1] > 6.86 and hi[0] < 1.12]
    lo = [min(b[0][k] for b in tub) for k in range(3)]
    hi = [max(b[1][k] for b in tub) for k in range(3)]
    assert 0.33 < lo[0] and hi[0] < 1.11 and 6.87 < lo[1] and hi[1] < 8.555                 # free of the walls
    assert abs(hi[0] - lo[0] - 0.75 - 0.024) < 0.01 and abs(hi[1] - lo[1] - 1.65 - 0.024) < 0.01   # 165 x 75 (+ roll)
    assert abs(lo[2] - zo) < 1e-6 and hi[2] < zo + 0.75                                      # on the floor, under the sill
    assert min(7.76, hi[1]) - max(6.77, lo[1]) > 0.85                                        # the window over the tub
    top = lambda y0, y1: max(h[2] for l, h in tub if y0 < (l[1] + h[1]) / 2 < y1)
    assert top(6.8, 7.15) > top(8.2, 8.6) + 0.10 and top(8.2, 8.6) > zo + 0.55              # head end at the shower
    feet = [(l, h) for l, h in tub if abs(l[2] - zo) < 1e-6]
    assert len(feet) == 4 and all(h[2] < zo + 0.25 for l, h in feet)                         # four claw feet
    assert not [b for b in stone if b[0][1] > 6.86 and b[1][0] < 1.12]                       # no apron
    # the fourth addition (-20): „der Wasserhahn aus der Wand an der anderen Seite … an der Außenwand nicht diese
    # Stange, die mitten im Raum steht“: the tap on the west (outer) wall at the foot end, nothing on the floor
    tap = [(l, h) for m, l, h in room if m == "Metall" and l[0] < 0.315 and l[2] > zo + 0.6 and l[1] > 6.9]
    cy = (lo[1] + hi[1]) / 2
    assert tap and all(l[1] > cy + 0.3 and h[1] < hi[1] for l, h in tap)                    # wall, foot end
    assert [1 for m, l, h in room if m == "Metall" and h[0] > 0.45 and l[1] > cy + 0.3 and l[2] > zo + 0.6]   # spout
    assert not [(m, l, h) for m, l, h in _parts(BP, key) if l[2] < zo + 0.3 and 6.87 < l[1] < 8.05
                and hi[0] < l[0] < 1.6]                                                       # no standpipe
    pane = [(l, h) for m, l, h in room if m == "Glas" and h[1] - l[1] < 0.01 and l[1] > 6.8]
    assert len(pane) == 1 and pane[0][0][0] < 0.33 and pane[0][1][0] > hi[0]                # glass shower | tub
    assert pane[0][1][1] < lo[1] and pane[0][0][1] > 6.84 and pane[0][1][2] >= zo + 2.0 - 1e-6


def test_gaestebad_clearances():
    """Issue #32: the shower opens east north of the glass, ≥ 50 cm clear to the tub (60 before the user made the
    glass 10 cm longer, run-2026-11-15-1633-18), nothing in front of the
    opening; the toilet centred between the glass and the east wall, ≥ 20 free each side, ≥ 60 in front,
    Taubenblau tiles on the south and east wall behind and beside it; the
    basin (single 60) on the north wall between tub and door, ≥ 5 from the tub, 60 free in front; nothing of the
    Gästebad within the Flur door leaf's swing (so the leaf, open flat against the east wall, touches nothing)."""
    zo = house_core.Z_OG
    boxes = _gaestebad_boxes(BP)
    hits = lambda a, b: [(m, lo, hi) for m, lo, hi in boxes
                         if all(lo[k] < b[k] - 1e-6 and hi[k] > a[k] + 1e-6 for k in range(3))]
    part = [(lo, hi) for m, lo, hi in boxes if m in ("Glas", "Metall") and 1.3 < lo[0] and hi[0] < 1.34 and hi[1] < 6.6]
    tub = [(lo, hi) for m, lo, hi in boxes if m == "Keramik" and lo[1] > 6.86 and hi[0] < 1.12]
    pane = [(lo, hi) for m, lo, hi in boxes if m in ("Glas", "Metall") and lo[1] > 6.8 and hi[1] - lo[1] < 0.03
            and hi[0] - lo[0] > 0.5]
    yp, yt = max(hi[1] for lo, hi in part), min(lo[1] for lo, hi in pane)
    assert yt - yp >= 0.50                                                                  # shower entrance
    assert not hits((0.9, yp, zo + 0.1), (1.75, yt, zo + 1.9))
    toilet = [(lo, hi) for m, lo, hi in boxes if m == "Keramik" and lo[0] > 1.33 and hi[1] < 6.3]
    tl, th = [min(b[0][k] for b in toilet) for k in range(3)], [max(b[1][k] for b in toilet) for k in range(3)]
    assert abs((tl[0] + th[0]) / 2 - (1.319 + 2.57) / 2) < 1e-6                              # centred: glass .. wall
    assert tl[0] - 1.319 - 0.004 >= 0.20 and 2.57 - 0.01 - th[0] >= 0.20                     # 20 free each side
    fl = ("OG", "OG_Fliesen")
    assert "Fliese" in {_part_at(fl, x, 5.468, zo + 0.6) for x in (1.9, 1.95)} and "Fliese" in {
        _part_at(fl, 2.562, y, zo + 0.6) for y in (5.8, 5.85)}                               # tiles: south, east
    assert not hits((tl[0], th[1], zo + 0.05), (th[0], th[1] + 0.60, zo + 1.5))              # 60 in front
    basin = [(lo, hi) for m, lo, hi in boxes if m == "Keramik" and abs(hi[2] - zo - 0.85) < 1e-6 and lo[1] > 8.0]
    bl, bh = [min(b[0][k] for b in basin) for k in range(3)], [max(b[1][k] for b in basin) for k in range(3)]
    assert abs(bh[0] - bl[0] - 0.60) < 1e-6 and bl[0] - max(hi[0] for lo, hi in tub) >= 0.05
    assert not hits((bl[0], bl[1] - 0.60, zo + 0.05), (bh[0], bl[1], zo + 1.8))              # 60 in front
    door, = [d for d in BP.doors if d["c"] == "OG" and abs(d["hinge"][0] - 2.57) < 0.01 and 7.6 < d["hinge"][1] < 7.7]
    h = door["hinge"][:2]
    r = max(math.dist(h, p[:2]) for p in door["leaf"])
    corners = lambda lo, hi: [(x, y) for x in (lo[0], hi[0]) for y in (lo[1], hi[1])]
    near = [(m, lo, hi) for m, lo, hi in boxes if any(math.dist(h, p) < r + 0.05 for p in corners(lo, hi))
            or (lo[1] < h[1] < hi[1] and h[0] - hi[0] < r + 0.05)]
    assert near == []


def test_gaestebad_submodel():
    """Issue #18: code/gaestebad.py, the Gästebad at its own origin (the room's inner SW corner; floor
    at z 0) with the pieces of its four walls and its dimension lines (web/gaestebad.html); in the
    house it stands at GAESTEBAD_AT on the OG floor, every fixture, glass and tile the same."""
    import gaestebad as g
    bp = house_core.build_gaestebad()
    house_core.build()                                                    # restore the registries
    assert g.GAESTEBAD_AT == (0.31, 5.46) and bp.garden is None
    assert {c for c, _ in bp.geo} == {"Gaestebad"}
    assert {"Gaestebad_Waende", "Gaestebad_Sanitaer", "Gaestebad_Fliesen", "Gaestebad_Innentueren"} <= {n for _, n in bp.geo}
    x0, y0 = g.GAESTEBAD_AT
    sub = lambda n: {tuple(sorted({(round(v[0] + x0, 5), round(v[1] + y0, 5), round(v[2] + house_core.Z_OG, 5))
                                   for f in g_["f"][a:a + k] for i in f for v in [g_["v"][i]]}))
                     for g_ in [bp.geo[("Gaestebad", "Gaestebad_" + n)]] for a, k in bp.parts[("Gaestebad", "Gaestebad_" + n)]}
    house = lambda n: {tuple(sorted({(round(v[0], 5), round(v[1], 5), round(v[2], 5)) for f in g_["f"][a:a + k] for i in f
                                     for v in [g_["v"][i]]}))
                       for g_ in [BP.geo[("OG", "OG_" + n)]] for a, k in BP.parts[("OG", "OG_" + n)]}
    assert sub("Sanitaer") <= house("Sanitaer") and sub("Fliesen") <= house("Fliesen")
    labels = [d[2] for d in bp.dims]
    assert len(bp.wall_lights) == 4 and len(bp.parts[("Gaestebad", "Gaestebad_Wandlampen")]) == 4 * 8   # #32: its four lamps,
    for x, y, z in bp.wall_lights:                                                           # where the house has them
        assert any(math.dist((x + x0, y + y0, z + house_core.Z_OG), q) < 1e-6 for q in BP.wall_lights), (x, y, z)
    for t in ("WC 125.1", "Dusche 100.9 × 140.5", "Glas 88", "Durchgang 52.5", "Wanne 165 × 75", "Kopfende 74", "Rand 60", "Waschbecken 60",
              "Spiegel 80 × 85", "Tür 81"):
        assert t in labels, (t, labels)


def test_gaestebad_door_is_a_swinging_leaf():
    """Issue #190: the Gästebad's hinged door (hinged south at TUER[0], lying flat in the room as built) is an object of
    its own, <c>_Gaestebadtuer, with a PIVOT and a SWING (a half turn through the room) that closes it into the lining;
    house and sub-model alike. Its rnd draws are the old leaf's: every other part keeps its rnd (values from main at 7c11b08;
    the hash since the gravel, the path and the two lamps at the back and one light tone for all gravel, 2026-12-27, tests/test_bauantrag.py; without the north
    doors' parapets since their boards changed, 2026-12-28, and the Büro's two armchairs, 2026-12-30; without the OG lamps, which draw nothing,
    since the two bedside ones, 2026-12-30, the yoga mats and the Wamsler's chimney;
    new on the same day: the Yoga window's place in the cladding boards, the glazed Windfang leaves' second levers gone, the handles of windows and
    balcony doors one solid each, the rearranged Küche, the Essen's Bauernschrank gone)."""
    import gaestebad as g, hashlib
    sub = house_core.build_gaestebad()
    house_core.build()                                                    # restore the registries
    for bp, c, (sx, sy) in ((BP, "OG", (0.0, 0.0)), (sub, "Gaestebad", g.GAESTEBAD_AT)):
        n = c + "_Gaestebadtuer"
        assert n in {k[1] for k in bp.geo} and n in bp.pivot and abs(abs(bp.swing[n]) - 180.0) < 1e-9, c
        (px, py, _), a = bp.pivot[n], math.radians(bp.swing[n])
        gm = bp.geo[(c, n)]
        body = {i for f, m in zip(gm["f"], gm["m"]) if m != "Eisen" for i in f}
        def turned(by):                                                   # the leaf's body, `by` of the swing, in house x/y
            cs, sn = math.cos(a * by), math.sin(a * by)
            return [(sx + px + (x - px) * cs - (y - py) * sn, sy + py + (x - px) * sn + (y - py) * cs)
                    for x, y, z in (gm["v"][i] for i in sorted(body))]
        o = turned(0)                                                     # as built: flat against the east wall's room side
        assert all(2.57 - 0.10 <= x <= 2.57 + 1e-6 for x, y in o) and all(y <= g.TUER[0] + 1e-6 for x, y in o) and min(y for x, y in o) > 6.7
        cl = turned(1)                                                    # closed: inside the lining (x 2.57 .. 2.69)
        assert all(2.57 - 1e-6 <= x <= 2.57 + 0.12 for x, y in cl) and all(g.TUER[0] <= y <= g.TUER[1] for x, y in cl), (c, cl[:4])
        mid = turned(0.5)                                                 # half way it swings through the room, not the wall
        assert min(x for x, y in mid) < 2.57 - 0.5 and max(x for x, y in mid) < 2.57 + 0.12
    rs = sorted(round(r, 12) for (_, o), gm in BP.geo.items() if not o.startswith(("OG_Verschlag", "EG_Sessel_Buero", "OG_Wandlampen", "OG_Yogamatten",
                                                                                   "EG_Kamin", "OG_Kamin", "Dach_Kamin", "EG_Hochschrank_Kueche", "EG_Borduere",
                                                                                   "EG_Haube")) for r in gm["r"])   # draws of their own
    assert hashlib.sha1(repr(rs).encode()).hexdigest() == "922cf68e33b441fd73e0af45562b0d447b03c626"
    r = lambda c, o, i=0: BP.geo[(c, o)]["r"][i]
    assert r("Dach", "Dach_Sparren") == pytest.approx(0.846392514163397, abs=1e-12)
    assert r("OG", "OG_Waende", -1) == pytest.approx(0.4181314192130591, abs=1e-12)
    assert r("OG", "OG_Moebel", -1) == pytest.approx(0.376962302390386, abs=1e-12)
    assert r("EG", "EG_Moebel", -1) == pytest.approx(0.6636879721501958, abs=1e-12)


def test_elternbad_layout():
    """Issue #134 (after #3, #33), Bad Nadine & Till (OG, x 5.59 .. 8.59, y 0.40 .. 2.62; code/elternbad.py): the door to
    the Schlafzimmer at the south end of the east wall (0.65 .. 1.58) is a sliding leaf (test_elternbad_sliding_door); the
    old opening is wall. Entering and walking west, along the right-hand (north) wall from the east: the toilet (axis
    40 from the east wall), the bidet 60 west of it, 20 free to the glass of the double shower at x 7.21, which runs to the
    west wall (request 2026-12-25: one shower 162 x 90, walk-in, no glass in it; two heads, each on a riser on the
    north wall over its drain (request 2026-12-30: both fed from the same side), none in the ceiling). Limestone in the shower (north wall to 1.70, west wall to 2.0),
    Taubenblau tiles on the north wall from the first glass and on the east wall down to the door. A Waschbecken doppelt
    100 on the south wall west of the window (15 cm clear of its reveal) under a mirror 100 x 85 with two Wandlampen, one
    more lamp left of the window; nothing on the east wall's old basin place. Nothing on the north wall above 1.70
    (the Oberlicht) but the glass's end and the two risers, which stand in front of it; the passages are free."""
    zo, T = house_core.Z_OG, house_core.WC_TILE_T
    near = lambda a, b: all(abs(p - q) < 1e-6 for p, q in zip(a, b))
    box = lambda lo, hi: (tuple(lo), tuple(hi))
    # door: no hinged leaf, the opening is bare wall (the sliding leaf is its own object)
    wk = ("OG", "OG_Waende")
    assert all(_part_at(wk, 8.65, y, zo + h) == "Putz" for y in (1.7, 2.1, 2.5) for h in (0.5, 1.5))   # old opening
    assert all(_part_at(wk, 8.65, y, zo + 1.0) is None for y in (0.7, 1.0, 1.4))                     # new one
    assert not [d for d in BP.doors if d["c"] == "OG" and abs(d["hinge"][0] - 8.59) < 0.01 and d["hinge"][1] < 2.62]
    san = list(_parts(BP, ("OG", "OG_Sanitaer")))
    room = lambda lo, hi: 5.58 < lo[0] and hi[0] < 8.6 and 0.38 < lo[1] and hi[1] < 2.64 and lo[2] > zo - 1e-6
    # the walk-in double shower (no tray: the room's limestone runs through), 90 deep from the north wall, a drain per head
    assert not [1 for m, lo, hi in san if m == "Keramik" and room(lo, hi) and 1.6 < lo[1] and hi[0] < 7.3 and hi[2] < zo + 0.1]
    assert {_floor_at("OG", x, y) for x in (5.8, 6.3, 6.8, 7.1) for y in (1.8, 2.2, 2.5)} - {None} == {"Kalkstein"}
    drain = sorted(box(lo, hi) for m, lo, hi in san if m == "Metall" and room(lo, hi) and hi[2] < zo + 0.05)
    assert len(drain) == 2 and all(abs(lo[2] - (zo + 0.018)) < 1e-6 for lo, hi in drain)
    assert near([(lo[0] + hi[0]) / 2 for lo, hi in drain], (5.995, 6.805)) and near([(lo[1] + hi[1]) / 2 for lo, hi in drain], (2.17, 2.17))
    glass = sorted(box(lo, hi) for m, lo, hi in san if m == "Glas" and room(lo, hi))
    assert len(glass) == 1 and all(abs(lo[2] - (zo + 0.018)) < 1e-6 and abs(hi[2] - (zo + 2.0)) < 1e-6 for lo, hi in glass)
    assert [round((lo[0] + hi[0]) / 2, 6) for lo, hi in glass] == [7.21]              # none between the two places
    assert all(near((lo[1], hi[1]), (1.72 - 0.004, 2.62 + 0.004)) for lo, hi in glass)   # from the north wall, 90 deep
    # heads: two alike, each on a riser on the wall's slabs with a 30 arm, both on the north wall, each over
    # its drain; nothing hangs from the ceiling
    riser = sorted(box(lo, hi) for m, lo, hi in san if m == "Metall" and abs(lo[2] - zo - 1.0) < 1e-6 and room(lo, hi))
    assert len(riser) == 2 and all(abs(hi[2] - (zo + 2.05)) < 1e-6 for lo, hi in riser)
    assert all(abs(hi[1] - (2.62 - 0.012)) < 1e-6 for lo, hi in riser)
    assert near([(lo[0] + hi[0]) / 2 for lo, hi in riser], (5.995, 6.805))
    head = sorted(box(lo, hi) for m, lo, hi in san if m == "Metall" and room(lo, hi) and abs(lo[2] - zo - 2.0) < 1e-6
                  and abs(hi[0] - lo[0] - 0.24) < 0.01)
    assert len(head) == 2
    assert near([(lo[k] + hi[k]) / 2 for lo, hi in head for k in (0, 1)], (5.995, 2.308, 6.805, 2.308)), head
    assert not [1 for m, lo, hi in san if room(lo, hi) and hi[2] > zo + 2.06]        # no rain head
    # toilet (axis 40 from the east wall) and bidet (axis 60 further west), both on the north wall's tiles
    ker = lambda x0, x1: [(m, lo, hi) for m, lo, hi in san if m in ("Keramik", "Metall") and x0 < lo[0] and hi[0] < x1
                          and 1.8 < lo[1] and room(lo, hi) and hi[2] < zo + 0.85]
    toilet, bidet = ker(7.9, 8.5), ker(7.3, 7.9)
    cistern = [(lo, hi) for m, lo, hi in toilet if m == "Keramik" and near((lo[2], hi[2]), (zo + 0.42, zo + 0.78))]
    assert len(cistern) == 1 and abs((cistern[0][0][0] + cistern[0][1][0]) / 2 - 8.19) < 1e-6
    assert abs(cistern[0][1][1] - (2.62 - T)) < 1e-6
    bk = [(lo, hi) for m, lo, hi in bidet if m == "Keramik"]
    assert bk and max(hi[2] for lo, hi in bk) < zo + 0.45 and abs(max(hi[2] for lo, hi in bk) - (zo + 0.40)) < 1e-6   # no cistern
    assert abs((min(lo[0] for lo, hi in bk) + max(hi[0] for lo, hi in bk)) / 2 - 7.59) < 1e-6
    assert abs(max(hi[1] for lo, hi in bk) - (2.62 - T)) < 1e-6 and min(lo[1] for lo, hi in bk) < 2.15   # faces south
    assert [1 for m, lo, hi in bidet if m == "Metall" and lo[2] > zo + 0.40]          # a deck tap
    tx0, tx1 = min(lo[0] for m, lo, hi in toilet), max(hi[0] for m, lo, hi in toilet)
    bx0, bx1 = min(lo[0] for lo, hi in bk), max(hi[0] for lo, hi in bk)
    assert 7.21 + 0.004 + 0.19 <= bx0 and tx0 - bx1 >= 0.20 and 8.59 - tx1 >= 0.10, (bx0, bx1, tx0, tx1)
    fy = min(lo[1] for m, lo, hi in toilet + bidet)
    _clear([(m, lo, hi) for m, lo, hi in san if room(lo, hi)], [((bx0, fy - 0.60, zo + 0.02), (tx1, fy - 1e-6, zo + 2.0))],
           "in front of toilet and bidet")
    # the way along the showers' fronts is free 60 deep; no third shower in the SW
    front = ((5.60, 1.72 - 0.60, zo + 0.02), (7.20, 1.72 - 0.005, zo + 2.0))   # (the glass ends 4 mm before)
    _clear([(m, lo, hi) for o in ("Sanitaer", "Fliesen", "Spiegel", "Wandlampen") for m, lo, hi in _parts(BP, ("OG", "OG_" + o))
            if room(lo, hi)], [front], "in front of the showers")
    assert not [1 for m, lo, hi in san if room(lo, hi) and lo[1] > 0.9 and hi[1] < 1.7 and hi[2] > zo + 0.1]
    # Waschbecken doppelt 100 on the south wall west of the window, centred at x 6.14 (5.64 .. 6.64)
    basin = _waschbecken(("OG", "OG_Sanitaer"), (6.14, 0.40, 0, 1), 1.00, 0.47, 2, zo)
    assert max(hi[0] for m, lo, hi in basin) <= 6.84 - 0.15 + 1e-6 and min(lo[0] for m, lo, hi in basin) >= 5.59
    frame = [(lo, hi) for m, lo, hi in _parts(BP, ("OG", "OG_Spiegel")) if m == "Kiefer" and lo[1] < 0.5 and 5.5 < lo[0] < 6.9]
    assert len(frame) == 4                                                            # mirror 100 x 85, 10 cm frame
    assert near((min(lo[0] for lo, hi in frame), max(hi[0] for lo, hi in frame)), (5.64, 6.64))
    assert near((min(lo[2] for lo, hi in frame), max(hi[2] for lo, hi in frame)), (zo + 1.17, zo + 2.02))
    assert not [1 for m, lo, hi in _parts(BP, ("OG", "OG_Spiegel")) if lo[0] > 8.5 and 0.4 < lo[1] < 2.62]   # old east mirror
    # tiles: north wall from the first glass to the east wall, east wall down to the door; limestone in the showers only
    fk = ("OG", "OG_Fliesen")
    tile = lambda x, y, h, dx, dy: "Fliese" in {_part_at(fk, x + k * dx, y + k * dy, zo + h) for k in (0, 0.04)}
    assert all(tile(x, 2.62 - 0.008, h, 1, 0) for x in (7.3, 7.9, 8.3) for h in (0.3, 0.6))     # 4 cm apart: never two joints
    assert all(tile(8.59 - 0.008, y, h, 0, 1) for y in (1.67, 2.0, 2.5) for h in (0.3, 0.6))
    assert all(_part_at(fk, 8.59 - 0.008, y, zo + h) is None for y in (1.0, 1.4, 1.64) for h in (0.3, 0.6, 0.9))
    stone = lambda x, y, h, dx, dy: "Kalkstein" in {_part_at(fk, x + k * dx, y + k * dy, zo + h) for k in (0, 0.03, 0.06)}
    assert all(stone(5.59 + 0.009, y, h, 0, 1) for y in (1.8, 2.2, 2.55) for h in (0.1, 1.0, 1.95))     # west wall
    assert all(_part_at(fk, 5.60, y, zo + 1.0) is None for y in (0.6, 1.0, 1.4, 1.65))               # plaster elsewhere
    assert all(stone(x, 2.62 - 0.009, h, 1, 0) for x in (5.7, 6.1, 6.7, 7.1) for h in (0.1, 1.0, 1.6))   # north, the whole shower
    assert not any(_part_at(fk, x, 2.62 - 0.009, zo + 1.8) for x in (5.7, 6.7, 7.1))                  # not above 1.70
    assert all(_part_at(fk, x, 0.40 + 0.009, zo + 1.0) is None for x in (5.65, 6.0, 6.4))             # south wall: plaster
    slabs = [(lo, hi) for m, lo, hi in _parts(BP, fk) if m == "Kalkstein" and room(lo, hi)]
    assert max(hi[0] for lo, hi in slabs) < 7.21 - 0.004 and max(hi[2] for lo, hi in slabs) <= zo + 2.0 + 1e-6
    # #30: nothing on the north wall (the Waschküche partition) above its sill (1.70, #61), but the pane's end and
    # the north riser (request 2026-12-25)
    for o in ("Fliesen", "Sanitaer", "Spiegel", "Wandlampen"):
        on = [(m, lo, hi) for m, lo, hi in _parts(BP, ("OG", "OG_" + o)) if room(lo, hi) and lo[1] > 2.62 - 0.03
                and hi[2] > zo + 1.70 + 1e-6 and not lo[0] < 7.21 < hi[0] and box(lo, hi) != riser[1]]
        assert not on, (o, on)
    # lamps: two over the mirror, one left of the window (seen from inside); none on the east wall any more
    S, L = round(zo + house_core.WANDLAMPE_SPIEGEL_H, 3), round(zo + house_core.WANDLAMPE_H, 3)
    got = [r for r in _rosettes(BP, ("OG", "OG_Wandlampen")) if 5.5 < r[0][0] < 8.6 and r[0][1] < 2.7]
    want = [((round(6.14 + d, 3), 0.40), S, (0, 1)) for d in (-0.25, 0.25)] + [((round((7.72 + 8.59) / 2, 3), 0.40), L, (0, 1))]
    same = lambda a, b: math.dist(a[0], b[0]) < 0.002 and a[1:] == b[1:]
    assert len(got) == len(want) and all(any(same(g, w) for g in got) for w in want), (got, want)
    # the leaf (open: parked north) touches no fixture; nothing stands in the way of the shower fronts or the basin's 60 in front
    leaf = list(_parts(BP, ("OG", "OG_Schiebetuer")))
    lamps = [(lo, hi) for m, lo, hi in _parts(BP, ("OG", "OG_Wandlampen")) if room(lo, hi)]
    _clear(leaf, lamps + [(lo, hi) for m, lo, hi in toilet + bidet + basin] + drain + glass + riser, "leaf")
    _clear([(m, lo, hi) for o in ("Sanitaer", "Fliesen", "Spiegel", "Wandlampen") for m, lo, hi in _parts(BP, ("OG", "OG_" + o))
            if room(lo, hi)], [((5.60, 0.40 + 0.47 + 0.30, zo + 0.02), (6.70, 1.1, zo + 2.0))], "in front of the basin")


def test_elternbad_sliding_door():
    """Issue #134: the door of the Bad Nadine & Till (east wall, 0.65 .. 1.58) is a sliding leaf of Milchglas in a pine
    frame (after the Windfang doors, without levers), 97 wide, on a rail above the opening on the Bad's side of the wall.
    Built open, parked north over the wall (y 1.59 .. 2.56), SLIDE rolls it 0.96 south over the opening (1 cm over each
    edge, 2 cm in front of the casing) for the viewer; as its own object it is no hinged door (no swing in DOORS), clear of
    toilet, tiles, lamps and the lining in both positions; the pulls sit flush on the wall side."""
    zo = house_core.Z_OG
    assert {n for n in BP.slide if n.startswith("OG")} == {"OG_Schiebetuer"} and all(abs(p - q) < 1e-9 for p, q in zip(BP.slide["OG_Schiebetuer"], (0.0, -0.96, 0.0)))
    leaf = list(_parts(BP, ("OG", "OG_Schiebetuer")))
    assert leaf and {m for m, lo, hi in leaf} >= {"Innentuer", "Milchglas", "Eisen"}
    lo = [min(l[1][k] for l in leaf) for k in range(3)]; hi = [max(l[2][k] for l in leaf) for k in range(3)]
    assert 8.50 < lo[0] and hi[0] < 8.58 and abs(lo[1] - 1.59) < 1e-6 and abs(hi[1] - 2.56) < 1e-6    # parked north
    assert zo + 0.02 < lo[2] and hi[2] < zo + 2.10
    assert not [d for d in BP.doors if d["c"] == "OG" and abs(d["hinge"][0] - 8.59) < 0.01 and d["hinge"][1] < 2.62]
    closed = [(m, (a[0], a[1] - 0.96, a[2]), (b[0], b[1] - 0.96, b[2])) for m, a, b in leaf]
    assert min(a[1] for m, a, b in closed) <= 0.65 - 0.01 and max(b[1] for m, a, b in closed) >= 1.58 + 0.01   # covers the opening
    assert max(b[1] for m, a, b in closed) < 1.62                                                       # not into the wall's jamb zone
    pulls = [(a, b) for m, a, b in leaf if m == "Eisen"]
    assert pulls and all(b[0] <= 8.575 for a, b in pulls)                                               # flush on the wall side
    ob = [(a, b) for m, a, b in _parts(BP, ("OG", "OG_Innentueren")) if m == "Metall" and a[0] > 8.5 and b[1] - a[1] > 1.9]
    assert len(ob) == 1 and ob[0][0][1] < 0.65 and ob[0][1][1] > 2.55 and ob[0][1][2] < zo + 2.15   # the rail, below the cut (2.15)
    room = lambda a, b: 5.58 < a[0] and b[0] < 8.6 and 0.38 < a[1] and b[1] < 2.64 and a[2] > zo - 1e-6
    fix = [(a, b) for o in ("Sanitaer", "Fliesen", "Spiegel", "Wandlampen") for m, a, b in _parts(BP, ("OG", "OG_" + o)) if room(a, b)]
    _clear(leaf, fix, "leaf parked")
    _clear(closed, fix, "leaf closed")
    lining = [(a, b) for m, a, b in _parts(BP, ("OG", "OG_Innentueren")) if m == "Innentuer" and 8.57 < a[0] and b[0] < 8.72
              and 0.5 < a[1] and b[1] < 1.7]
    assert lining                                                                                       # lining and casing stay
    _clear(closed, lining, "lining")
    _clear(leaf, lining, "lining")
    # the sub-model page: the same leaf as an object of its own with the same travel
    sub = house_core.build_elternbad()
    house_core.build()                                                                                  # restore the registries
    assert set(sub.slide) == {"Elternbad_Schiebetuer"} and sub.slide["Elternbad_Schiebetuer"] == BP.slide["OG_Schiebetuer"]
    assert not [d for d in (sub.doors or []) if d["c"] == "Elternbad"]                               # no swing symbol


def test_umbau_134_keeps_the_rnd_of_later_parts():
    """Issue #134: the Bad's door (7 draws of the old hinged leaf) and its fixtures (22) are burnt (restream), so every part
    built after them keeps its rnd (values from main at 28f4fa7)."""
    r = lambda c, o, i=0: BP.geo[(c, o)]["r"][i]
    assert r("Dach", "Dach_Sparren") == pytest.approx(0.846392514163397, abs=1e-12)
    assert r("OG", "OG_Bodenbelag") == pytest.approx(0.8321332667309882, abs=1e-12)
    assert r("OG", "OG_Waende", -1) == pytest.approx(0.4181314192130591, abs=1e-12)
    assert r("OG", "OG_Moebel", -1) == pytest.approx(0.376962302390386, abs=1e-12)
    assert r("EG", "EG_Moebel", -1) == pytest.approx(0.6636879721501958, abs=1e-12)


def test_oberlicht_bad_waschkueche():
    """Issue #30: the partition between the Bad Nadine & Till and the Waschküche (y 2.62 .. 2.79) is glazed in its
    top half metre (#61: half as high as the first metre, at the ceiling): a pine lining of the full wall depth from
    its sill at 1.70 up to the 2.20 ceiling, 10 cm short of the
    side walls, three panes of Milchglas between two mullions, at the double shower's middle and on its glass line (x 6.40
    and 7.21, #134); plaster below and in the piers. Nothing of either room reaches into the glazing but the shower pane and
    its rail, which end on their mullion, and the shower's two risers, which stand in front of it (requests 2026-12-25, 2026-12-30); the same in the sub-model (web/elternbad.html). The plans still part the
    two rooms on the wall line (areas about 3.00 x 2.22 and 3.00 x 3.27)."""
    import elternbad as e, export_plans
    zo, ft = house_core.Z_OG, ("OG", "OG_Innentueren")
    wall = lambda lo, hi: 5.59 <= lo[0] and hi[0] <= 8.59 and 2.62 - 1e-6 <= lo[1] and hi[1] <= 2.79 + 1e-6
    own = [(m, lo, hi) for m, lo, hi in _parts(BP, ft) if wall(lo, hi) and lo[2] >= zo + 1.0]
    glass = sorted((lo, hi) for m, lo, hi in own if m == "Milchglas")
    assert len(glass) == 3 and {m for m, lo, hi in own} == {"Innentuer", "Milchglas"}
    assert e.SILL == 1.70 and abs(min(lo[2] for m, lo, hi in own) - (zo + 1.70)) < 1e-6   # 0.50 high (#61),
    assert abs(max(hi[2] for m, lo, hi in own) - (zo + 2.20)) < 1e-6                  # its top at the ceiling
    assert abs(min(lo[0] for m, lo, hi in own) - 5.69) < 1e-6 and abs(max(hi[0] for m, lo, hi in own) - 8.49) < 1e-6
    assert all(abs((lo[1] + hi[1]) / 2 - 2.705) < 1e-6 and hi[1] - lo[1] < 0.01 for lo, hi in glass)   # in the middle
    assert e.PFOSTEN == (6.40, 7.21)
    assert all(any(m == "Innentuer" and abs(lo[1] - 2.62) < 1e-6 and abs(hi[1] - 2.79) < 1e-6 and lo[0] < x - 0.012
                   and hi[0] > x + 0.012 for m, lo, hi in own) for x in e.PFOSTEN)    # the two mullions
    for x in (7.21,):
        post = [(lo, hi) for m, lo, hi in own if m == "Innentuer" and lo[0] < x < hi[0] and hi[0] - lo[0] < 0.1]
        end = [(lo, hi) for m, lo, hi in _parts(BP, ("OG", "OG_Sanitaer")) if lo[0] < x < hi[0] and 2.5 < hi[1] < 2.64
               and hi[2] > zo + 1.70]                                         # the pane and its rail, above the sill
        assert len(post) == 1 and len(end) == 2
        assert all(post[0][0][0] <= lo[0] and hi[0] <= post[0][1][0] and post[0][0][1] <= hi[1] for lo, hi in end)  # end on it
    wk = ("OG", "OG_Waende")
    assert all(_part_at(wk, x, 2.70, zo + h) is None for x in (6.0, 7.0, 8.0) for h in (1.75, 1.95, 2.15))
    assert all(_part_at(wk, x, 2.70, zo + h) == "Putz" for x in (6.0, 7.0, 8.0) for h in (0.6, 1.15, 1.65))
    assert all(_part_at(wk, x, 2.70, zo + 1.9) == "Putz" for x in (5.64, 8.54))      # the piers
    # nothing of the OG reaches into the glazing (3 cm in front of each face), but the shower pane's end and
    # the two risers, 12 mm clear of the wall face
    box = ((5.69, 2.62 - 0.03, zo + 1.70), (8.49, 2.79 + 0.03, zo + 2.20))
    for key in BP.geo:
        if key[0] == "OG":
            _clear([(m, lo, hi) for m, lo, hi in _parts(BP, key) if not (key == ft and wall(lo, hi))
                    and not (key[1] == "OG_Sanitaer" and lo[0] < 7.21 < hi[0] and hi[1] < 2.64 and hi[2] <= zo + 2.02 + 1e-6)
                    and not (key[1] == "OG_Sanitaer" and m == "Metall" and any(x - 0.015 < lo[0] and hi[0] < x + 0.015 for x in (5.995, 6.805))
                             and hi[1] <= 2.62 - 0.012 + 1e-6 and hi[2] <= zo + 2.05 + 1e-6)],
                   [box], key)
    # the four lamps over the Waschküche table hang under it, their top 10 cm below its edge (2026-12-30)
    lamps = [hi for m, lo, hi in _parts(BP, ("OG", "OG_Wandlampen")) if 5.59 < lo[0] < 8.5 and 2.79 <= lo[1] < 3.1]
    assert lamps and max(hi[2] for hi in lamps) == pytest.approx(zo + 1.60, abs=0.001)
    regions, anchors = export_plans.room_regions(BP, "OG")
    area = {n: round(regions[anchors[k]]["area"], 3) for k, (n, st, x, y) in enumerate(BP.plan_rooms) if k in anchors}
    assert abs(area["Bad"] - 6.66) < 0.02 and abs(area["Hauswirtschaftsraum"] - 9.81) < 0.02, area   # 5 mm gaps
    # the sub-model: the same glazing
    bp = house_core.build_elternbad()
    house_core.build()                                                    # restore the registries
    x0, y0 = e.ELTERNBAD_AT
    sg = sorted(([lo[0] + x0, lo[1] + y0, lo[2] + zo], [hi[0] + x0, hi[1] + y0, hi[2] + zo])
                for m, lo, hi in _parts(bp, ("Elternbad", "Elternbad_Innentueren")) if m == "Milchglas")
    assert len(sg) == 3 and all(all(abs(p - q) < 1e-6 for p, q in zip(a + b, c + d)) for (a, b), (c, d) in zip(sg, glass))


def test_elternbad_submodel():
    """Issue #3: code/elternbad.py, the Bad Nadine & Till at its own origin (the room's inner SW corner; floor
    at z 0) with the pieces of its four walls and its dimension lines (web/elternbad.html); in the house it
    stands at ELTERNBAD_AT on the OG floor, every fixture, tile and lamp the same."""
    import elternbad as e
    bp = house_core.build_elternbad()
    house_core.build()                                                    # restore the registries
    assert e.ELTERNBAD_AT == (5.59, 0.40) and bp.garden is None
    assert {c for c, _ in bp.geo} == {"Elternbad"}
    assert {"Elternbad_Waende", "Elternbad_Sanitaer", "Elternbad_Fliesen", "Elternbad_Innentueren", "Elternbad_Spiegel",
            "Elternbad_Wandlampen", "Elternbad_Fenster_Tueren"} <= {n for _, n in bp.geo}
    x0, y0 = e.ELTERNBAD_AT
    sub = lambda n: {tuple(sorted({(round(v[0] + x0, 5), round(v[1] + y0, 5), round(v[2] + house_core.Z_OG, 5))
                                   for f in g_["f"][a:a + k] for i in f for v in [g_["v"][i]]}))
                     for g_ in [bp.geo[("Elternbad", "Elternbad_" + n)]] for a, k in bp.parts[("Elternbad", "Elternbad_" + n)]}
    house = lambda n: {tuple(sorted({(round(v[0], 5), round(v[1], 5), round(v[2], 5)) for f in g_["f"][a:a + k] for i in f
                                     for v in [g_["v"][i]]}))
                       for g_ in [BP.geo[("OG", "OG_" + n)]] for a, k in BP.parts[("OG", "OG_" + n)]}
    for n in ("Sanitaer", "Fliesen", "Spiegel", "Schiebetuer"):           # the lamps: by their lights below
        assert sub(n) <= house(n), n
    assert bp.slide == {"Elternbad_Schiebetuer": BP.slide["OG_Schiebetuer"]}   # the sliding door rolls on the page too (#134)
    assert len(bp.wall_lights) == 3 and len(bp.parts[("Elternbad", "Elternbad_Wandlampen")]) == 3 * 8
    for x, y, z in bp.wall_lights:
        assert any(math.dist((x + x0, y + y0, z + house_core.Z_OG), q) < 1e-6 for q in BP.wall_lights), (x, y, z)
    # the floor (request 2026-11-13): the house's limestone, also on the page (in the house: floor_cover, BATHS_OG)
    fl = [(m, lo, hi) for m, lo, hi in _parts(bp, ("Elternbad", "Elternbad_Bodenbelag"))]
    assert fl and {m for m, lo, hi in fl} == {"Kalkstein"}
    assert all(abs(hi[2] - 0.018) < 1e-6 and abs(lo[2] - 0.002) < 1e-6 for m, lo, hi in fl)
    assert ("Elternbad", "Elternbad_Laeden") in bp.geo                    # the window's shutters, as in the house
    area = sum((hi[0] - lo[0]) * (hi[1] - lo[1]) for m, lo, hi in fl)
    assert 0.95 * (e.WO - e.WI) * (e.YN - e.YS) < area <= (e.WO - e.WI) * (e.YN - e.YS) + 1e-6    # the whole room
    assert min(lo[0] for m, lo, hi in fl) >= -1e-6 and max(hi[0] for m, lo, hi in fl) <= e.WO - e.WI + 1e-6
    labels = [d[2] for d in bp.dims]
    for t in ("Doppeldusche 162", "Glas 90", "Bidet 36", "WC 40", "Doppelwaschbecken 100", "Spiegel 100 × 85", "UK 117",
              "Tür 93", "Fenster 88", "Raumbreite 300", "Raumtiefe 222"):
        assert t in labels, (t, labels)


def test_waschkueche_has_a_tile_floor():
    """Issue #28: „Die Waschküche soll keinen Holzboden bekommen, sondern einen Fliesenboden.“ The whole Waschküche
    (x 5.59 .. 8.59, y 2.79 .. 6.06) gets the limestone of the OG baths, none under its walls, no oak left in it, no
    two floor slabs overlap (no z-fight)."""
    zo, (x0, x1, y0, y1) = house_core.Z_OG, waschkueche.ROOM
    assert (x0, x1, y0, y1) == (5.59, 8.59, 2.79, 6.06)
    fl = [(m, lo, hi) for m, lo, hi in _parts(BP, ("OG", "OG_Bodenbelag"))
          if lo[0] < x1 - 1e-6 and x0 + 1e-6 < hi[0] and lo[1] < y1 - 1e-6 and y0 + 1e-6 < hi[1]]
    assert {m for m, lo, hi in fl} == {"Kalkstein"}                                  # no oak in the room
    assert all(x0 - 1e-6 <= lo[0] and hi[0] <= x1 + 1e-6 and y0 - 1e-6 <= lo[1] and hi[1] <= y1 + 1e-6
               and abs(hi[2] - zo - 0.018) < 1e-6 for m, lo, hi in fl)           # none under the walls, tile plane
    area = sum((hi[0] - lo[0]) * (hi[1] - lo[1]) for m, lo, hi in fl)
    assert 0.95 * (x1 - x0) * (y1 - y0) < area <= (x1 - x0) * (y1 - y0) + 1e-6     # the whole room
    assert not [(a, b) for i, a in enumerate(fl) for b in fl[i + 1:]                 # no slab twice (the cabin's)
                if all(a[1][k] < b[2][k] - 1e-6 and b[1][k] < a[2][k] - 1e-6 for k in range(2))]
    pts = lambda ps: {_floor_at("OG", x, y) for x, y in ps} - {None}
    assert pts([(6.64, 5.5), (6.74, 5.5), (6.1, 4.91), (6.1, 5.01), (8.5, 2.85)]) == {"Kalkstein"}
    assert pts([(7.0, 6.3), (5.0, 4.0)]) == {"Eiche"}                                # Flur, Bad side: unchanged


def test_wcs_have_limestone_floors():
    """Request 2026-11-08: all toilets get stone floors (the limestone of the EG Flur and the
    Bäder): the three WCs of WCS and the Bad Großeltern's niche (since #63 WC and shower)."""
    for c, z, (x0, x1, y0, y1), *_ in WCS:                                  # incl. the WC Großeltern
        assert _floor_at(c, (x0 + x1) / 2 + 0.02, (y0 + y1) / 2 + 0.03) == "Kalkstein", (c, x0, y0)
    assert _floor_at("EG", 1.9, 9.3) == "Kalkstein"                       # its shower (#63)


def _solids(bp, key, dx=0.0, dy=0.0):
    g = bp.geo[key]
    return {tuple(sorted({(round(g["v"][i][0] + dx, 6), round(g["v"][i][1] + dy, 6), round(g["v"][i][2], 6))
                          for f in g["f"][a:a + n] for i in f})) for a, n in bp.parts[key]}


def test_kueche_submodel():
    """code/kueche.py (#65, #66, #131): the U of test_kueche_u_in_the_corner at its own origin (the room's inner
    SW corner: Heizraum wall x terrace wall, so x, y >= 0), with its dimension lines; in the house it stands at
    KUECHE_AT, every part the same."""
    import kueche
    sub = house_core.build_kueche()
    house_core.build()                                                    # restore the registries
    x0, y0 = kueche.KUECHE_AT
    assert {c for c, _ in sub.geo} == {"Kueche"} and sub.garden is None and len(sub.fires) == 1   # the Wamsler's
    assert {n for _, n in sub.geo} == {"Kueche_Kueche", "Kueche_Haube", "Kueche_Herd", "Kueche_Wandlampen", "Kueche_Boden", "Kueche_Bodenbelag"}   # the U's lamps, its floor (#99)
    assert all(0.0 <= x <= 2.41 and 0.0 <= y <= 3.225 for g in sub.geo.values() for x, y, z in g["v"])
    assert _solids(sub, ("Kueche", "Kueche_Kueche"), x0, y0) == _solids(BP, ("EG", "EG_Kueche"))
    assert _solids(sub, ("Kueche", "Kueche_Haube"), x0, y0) == _solids(BP, ("EG", "EG_Haube"))
    assert _solids(sub, ("Kueche", "Kueche_Herd"), x0, y0) == _solids(BP, ("EG", "EG_Herd"))
    assert {t for _, _, t in sub.dims} == {"Westzeile 322.5", "Südzeile 141.8", "Nordzeile 240", "Innen 180 × 202.5",
                                           "Arbeitsplatte 62", "Kochfeld 90", "Wamsler 80",
                                           "Fenster 90"}


def test_kuechentuer_as_built():
    """The kitchen door to the Flur where it really is (photo 2026-11-09, speis_kueche_v6.svg):
    architraves 6.03-7.03, clear 81 cm; hinged west, the leaf opened 90 deg into the Küche, east of
    the Besenschrank; the plan's opening further east is wall."""
    w = ("EG", "EG_Waende")
    assert _mat_at(BP, w, 6.5, 6.1, 1.0) is None and _mat_at(BP, w, 7.5, 6.1, 1.0) == "Putz"
    assert _mat_at(BP, w, 6.05, 6.1, 1.0) == "Putz" and _mat_at(BP, w, 7.0, 6.1, 1.0) == "Putz"
    leaf = [l for c, l in house_core.LEAVES if c == "EG" and 6.0 < min(l[0][0], l[1][0]) < 6.3
            and max(l[0][1], l[1][1]) < 5.86 and min(l[0][1], l[1][1]) < 5.2]
    assert len(leaf) == 1
    (a, b), = leaf
    assert min(a[0], b[0]) > 6.002 + 0.05 and max(a[0], b[0]) < 6.25                     # clear of the Besenschrank
    trim = [p for p in part_list(("EG", "EG_Innentueren")) if 5.8 < p[1][1] < 5.86 and 5.9 < p[1][0] < 7.1]
    assert abs(min(p[1][0] for p in trim) - 6.03) < 0.005 and abs(max(p[2][0] for p in trim) - 7.03) < 0.005


def test_speis_v6():
    """Issue #66 (input/2026-12-01 input/kueche_u_v2.svg; as before #65): from the Flur wall south shelf A (60, open),
    the aisle 92, shelf B (60, open to the aisle) on the drywall, both along x from the Heizraum wall to the Küche wall,
    to the ceiling; the Speistür back in the Speis/Küche wall over the aisle: opening 90 (house_core.SPEISTUER), a panel
    door hinged south, opened flat into the Küche; the drywall closed."""
    w = ("EG", "EG_Waende")
    a, b = house_core.SPEISTUER
    assert (a, b) == (4.349, 5.249)
    for y in (3.8, 4.2, a - 0.01, b + 0.01, 5.5):
        assert _mat_at(BP, w, 5.36, y, 1.0) == "Putz", y                                   # Küche wall either side
    for y in (a + 0.03, (a + b) / 2, b - 0.03):
        assert _mat_at(BP, w, 5.36, y, 1.0) is None and _mat_at(BP, w, 5.36, y, 2.3) == "Putz", y   # the door
    for x in (2.9, 3.6, 4.0, 4.4, 5.3):
        assert _mat_at(BP, w, x, 3.68, 1.0) == "Putz", x                                   # drywall closed
    sp = list(part_list(("EG", "EG_Speis")))
    assert sp and "EG_Speis" not in BP.furniture
    assert house_core.SPEIS_REGALE == ((5.249, 5.847), (3.732, 4.33))                      # A, B
    for ya, yb in house_core.SPEIS_REGALE:
        band = [p for p in sp if p[1][1] >= ya - 1e-6 and p[2][1] <= yb + 1e-6]
        assert band and abs(min(p[1][1] for p in band) - ya) < 0.003 and abs(max(p[2][1] for p in band) - yb) < 0.003
        assert min(p[1][0] for p in band) < 2.78 and max(p[2][0] for p in band) > 5.23
        assert 2.39 <= max(p[2][2] for p in band) < 2.40
    assert not any(p[2][1] > 4.34 and p[1][1] < 5.24 for p in sp)                          # the aisle is free
    assert round(5.249 - 4.33, 3) == 0.919 and a > 4.33 - 1e-6 and b <= 5.249 + 1e-6       # the door over the aisle
    assert ("EG", "EG_Speis_Rueckwand") not in BP.geo
    leaves = [l for c, l in house_core.LEAVES if c == "EG" and 5.49 < min(l[0][0], l[1][0]) < 5.6]
    assert len(leaves) == 1 and max(l[1] for l in leaves[0]) <= a + 1e-6                  # hinged south, open flat


def test_no_sliding_leaves_in_the_house():
    """Issue #66: the Speistür's sliding leaf (#65) and the Bad's (#63) are gone; #134: the house's one sliding leaf is the
    Bad Nadine & Till's (OG), none in the EG."""
    assert set(BP.slide) == {"OG_Schiebetuer", "EG_Schiebetuer_1", "EG_Schiebetuer_2"}   # #135: + the Bad Grosseltern's two
    assert not [k for k in BP.geo if k[1] in ("EG_Speistuer", "EG_Schiebetuer")]
    assert not [p for p in _parts(BP, ("EG", "EG_Innentueren")) if p[0] == "Metall" and p[2][0] - p[1][0] > 0.8
                and p[1][2] > 1.9]                                                         # no rail


def test_bad_windows():
    """Request 2026-11-25: the Bad Großeltern's north french door became a window (sill 1.00, head 2.00, shutters);
    issue #135: that window is gone (the Schrankwand stands there), the north wall is closed, no shutters.
    Issue #63: the old shower in the NW corner and its glass are gone; the west wall, free between the niche's front
    wall (y 10.076) and the north wall, takes a window, sill 0.75 up to the EG ceiling like the OG's west windows,
    larch trims round it in the west cladding; no Wandlampe in its way. #66: 148.5 wide (75 % of #63's 198, centred
    then), its south edge kept, so the Schrank in the NW corner stands clear of it. #135: 25 % of that width off its south
    end (111.4 wide, y 10.656 .. 11.77), its north edge kept; the Waschbecken doppelt stands partly under it. 2026-12-30: the sill at 0.85, flush with the
    basin's top."""
    import bad
    x0, y0, D = *bad.BAD_AT, bad.D
    north = lambda k: [op for op in house_core.OPENINGS if op["kind"] == k and op["ax"] == "x"
                       and abs(op["face"] - house_core.D_OUT) < 0.4 and op["a"] < 2.0]
    assert north("FD") == [] and north("W") == []
    assert not [p for p in part_list(("EG", "EG_Laeden")) if p[1][0] < 2.358 and p[1][1] > 12.4]   # no shutters there
    west = [op for op in house_core.OPENINGS if op["ax"] == "y" and abs(op["face"]) < 0.4 and op["a"] > 10.0]
    assert len(west) == 1 and west[0]["kind"] == "W"
    a, b, sill, head = west[0]["a"], west[0]["b"], west[0]["sill"], west[0]["head"]
    assert round(b - a, 5) == round(0.75 * 1.485, 5) and (sill, head) == (0.85, house_core.Z_EG_TOP)
    assert round(a, 5) == 10.65625 and b == 11.77 and b < y0 + D - 0.60       # north edge as #63's; Schrankwand 60 deep
    og = [op for op in house_core.OPENINGS if op["ax"] == "y" and abs(op["face"]) < 0.4 and op["sill"] > house_core.Z_OG]
    assert {round(op["head"], 3) for op in og if op["sill"] == house_core.Z_OG + 0.75} == {house_core.Z_OG_TOP}   # like these
    assert not [p for p in part_list(("EG", "EG_Sanitaer")) if p[0] == "Glas" and p[1][1] > y0 + bad.NICHE and p[2][0] < 2.4]
    assert not [p for p in part_list(("EG", "EG_Waende")) if x0 < p[1][0] and p[2][0] < 2.358 and 10.1 < p[1][1] < 12.47]   # no low wall
    trims = [p for p in part_list(("Dach", "Verschalung_West")) if p[2][0] < 0.0 and abs(p[1][2] - (head)) < 1e-6]
    assert trims and min(p[1][1] for p in trims) <= a and max(p[2][1] for p in trims) >= b   # head trim over the window
    lamps = [p for p in part_list(("EG", "EG_Wandlampen")) if p[1][0] < 0.5 and p[2][1] > a and p[1][1] < b]
    assert not lamps


def test_wc_tiles_in_ral_5014():
    """Request 2026-11-10: the formerly green WC / Bad tiles in the house's RAL 5014 Taubenblau:
    their speckle's two colours lie around RAL 5014 (linear), no longer green; no green tiles left."""
    lin = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    ral = [lin(v / 255) for v in house_core.RAL_5014]
    c1, c2, _ = house_core.MAT_DEF["Fliese"]["speck"]
    mid = [(a + b) / 2 for a, b in zip(c1, c2)]
    assert all(abs(m - r) < 0.01 for m, r in zip(mid, ral)), mid
    assert all(c[2] > c[1] > c[0] for c in (c1, c2))                        # blue, not green


def test_stone_floor_runs_through_the_back_windfang_door():
    """Request 2026-11-10: in the doorway from the Flur to the back Windfang (glazed door in the
    wall x 2.358 .. 2.657) the limestone runs through, no oak threshold."""
    for x in (2.40, 2.50, 2.62):
        for y in (7.5, 7.95, 8.45):
            assert _floor_at("EG", x, y) == "Kalkstein", (x, y)


def test_speis_shelves_stocked():
    """Request 2026-11-10, for illustration: the Speis's open shelves A and B (#66: along x again) stocked with food
    (spaghetti and cereal cartons, jars of tomato sauce and pickles, cans, flour bags) and now and
    then a bigger grey plastic crate for odds and ends; standing on the boards, clear of the
    uprights and the board above, near the aisle side; loose things of the "Eingerichtet" stage."""
    key = ("EG", "EG_Vorrat")
    assert key in BP.geo and "EG_Vorrat" in BP.furniture
    parts = list(part_list(key))
    tops = [0.10, 0.48, 0.86, 1.24, 1.62, 2.00]
    x0, x1, n = 2.774, 5.238, 3
    posts = [(x0 + (x1 - x0 - 0.02) * k / n, x0 + (x1 - x0 - 0.02) * k / n + 0.02) for k in range(n + 1)]
    for m, lo, hi, _ in parts:
        assert x0 + 0.02 < lo[0] and hi[0] < x1 - 0.02, (m, lo)
        assert 5.254 < lo[1] and hi[1] < 5.842 or 3.737 < lo[1] and hi[1] < 4.325, (m, lo)
        assert not any(a < hi[0] and lo[0] < b for a, b in posts), (m, lo)          # clear of the uprights
        z = max(t for t in tops if t <= lo[2] + 1e-9)
        assert lo[2] - z < 0.30 and hi[2] < z + 0.38 - 0.025 - 0.01, (m, lo, hi)   # under the board above
    feet = [lo for m, lo, hi, _ in parts if any(abs(lo[2] - t - 0.001) < 1e-6 for t in tops)]
    assert len(feet) > 80                                                         # well stocked
    mats = {m for m, _, _, _ in parts}
    assert {"Kiste", "Metall", "Gurken", "PackRot", "PackBlau", "PackGelb", "PackWeiss"} <= mats
    crates = [p for p in parts if p[0] == "Kiste" and p[2][0] - p[1][0] > 0.35]
    assert 4 <= len(crates) // 2 <= 16                                            # body + lid each, now and then
    for _, lo, hi, _ in crates:
        assert 0.18 < hi[2] - lo[2] < 0.30 or hi[2] - lo[2] < 0.02                 # body or its lid
    for side, face in (("A", 5.249), ("B", 4.33)):                                # near the aisle
        sp = [p for p in parts if (p[1][1] > 5.0) == (side == "A")]
        assert sp and min(abs(p[1][1] - face) if side == "A" else abs(p[2][1] - face) for p in sp) < 0.06


def test_gaeste_wc_submodel():
    """Issue #61 (variant B, the user 2026-11-27): the back hall's Gäste-WC and Garderobe are one Duschbad, its north
    wall 20 cm further north (room 205 x 130), at its own origin (the room's inner SW corner): no partition; a walk-in
    shower 90 x 130 in the east (glass 75 from the south wall, entry 55, limestone to 2.0, head on the east wall, the
    drain in its middle, no tray), the toilet on the south wall in the west (Taubenblau tiles on the WC part's walls,
    60 free in front), a Waschbecken einzeln 40 on its Ständer on the west wall north of the window under a mirror
    40 x 60 in a wooden frame; the door 76 in the north wall's west part, opened 90 deg outward into the back hall,
    hinged east; the Flur basin is gone."""
    import gaeste_wc as g
    bp = house_core.build_gaeste_wc()
    leaves = [pts for c, pts in house_core.LEAVES if c == "GaesteWC"]
    house_core.build()                                                    # restore the registries
    assert g.WC_AT == (0.31, 5.475) and bp.garden is None
    assert {c for c, _ in bp.geo} == {"GaesteWC"}
    assert {n for _, n in bp.geo} == {"GaesteWC_Waende", "GaesteWC_Innentueren", "GaesteWC_Sanitaer", "GaesteWC_Spiegel",
                                      "GaesteWC_Fliesen", "GaesteWC_Schuhregal", "GaesteWC_Kleidung", "GaesteWC_WC_Tuer",
                                      "GaesteWC_Windfangtuer", "GaesteWC_Hintertuer", "GaesteWC_Fenster_Tueren",
                                      "GaesteWC_Wandlampen", "GaesteWC_Boden", "GaesteWC_Bodenbelag"}   # #99: + floor
    x0, y0 = g.WC_AT
    cm = lambda a, b: round(abs(b - a) * 100)
    K = lambda n: ("GaesteWC", "GaesteWC_" + n)
    H = (lambda p: [m for m, lo, hi in _parts(bp, K("Waende"))
                    if lo[0] - 1e-6 <= p[0] - x0 <= hi[0] + 1e-6 and lo[1] - 1e-6 <= p[1] - y0 <= hi[1] + 1e-6
                    and lo[2] < p[2] < hi[2]])                              # wall material at a house point
    # the room: 205 x 130, the north wall 20 cm north of the old one, no partition
    assert (cm(g.WI, g.WO), cm(g.YS, g.YN), cm(g.YN, g.YF), round(g.YN - 6.574, 3)) == (205, 130, 15, 0.2)
    assert not [1 for m, lo, hi in _parts(bp, K("Waende")) if lo[0] >= -1e-6 and hi[0] <= g.WO - g.WI + 1e-6   # inside the room
                and lo[1] >= -1e-6 and lo[1] + y0 < g.YN - 1e-6]                                          # (#99: its walls aside)
    for x in (0.40, 1.80, 2.30):
        assert H((x, 6.85, 1.0)) == ["Putz"] and H((x, 6.65, 1.0)) == []
    assert H((1.06, 6.85, 1.0)) == [] and H((1.06, 6.85, 2.2)) == ["Putz"]      # the door, 2.00 high
    assert (cm(g.WI, g.DA), cm(g.DA, g.DB)) == (37, 76)
    # the WC leaf (the other: the Windfang door's), opened 90 deg into the back hall, at its east jamb
    assert len(leaves) == 2
    lo, hi = ([f(a, b) for a, b in zip(*leaves[0])] for f in (min, max))
    assert hi[0] - lo[0] < 0.05 and g.DB - 0.10 < lo[0] + x0 and hi[0] + x0 <= g.DB
    assert lo[1] + y0 >= g.YF - 1e-6 and hi[1] + y0 > g.YF + 0.65
    # shower: 90 wide, the pane 75 from the south wall, entry 55; drain in its middle, head on the east wall
    san = list(_parts(bp, K("Sanitaer")))
    glass = [(lo, hi) for m, lo, hi in san if m == "Glas"]
    assert len(glass) == 1 and abs((glass[0][0][0] + glass[0][1][0]) / 2 + x0 - g.XS) < 1e-6
    assert (cm(g.XS, g.WO), cm(0, glass[0][1][1] - 0.004 + y0 - g.YS), cm(g.YS + g.GL, g.YN)) == (90, 75, 55)
    drain = [(lo, hi) for m, lo, hi in san if m == "Metall" and abs(lo[2] - 0.018) < 1e-6 and hi[2] - lo[2] < 0.01]
    assert len(drain) == 1 and abs((drain[0][0][0] + drain[0][1][0]) / 2 + x0 - (g.XS + g.WO) / 2) < 1e-6
    riser = [(lo, hi) for m, lo, hi in san if m == "Metall" and hi[2] - lo[2] > 1.0]
    assert len(riser) == 1 and riser[0][1][0] + x0 > g.WO - 0.06                  # on the east wall
    til = list(_parts(bp, K("Fliesen")))
    stone = [(lo, hi) for m, lo, hi in til if m == "Kalkstein"]
    assert stone and all(lo[0] + x0 >= g.XS - 1e-6 and hi[2] <= 2.0 + 1e-6 for lo, hi in stone)
    for x, y in ((g.WO - 0.009, 5.8), (g.WO - 0.009, 6.6), (1.9, g.YS + 0.009), (1.9, g.YN - 0.009)):
        assert _mat_at(bp, K("Fliesen"), x - x0, y - y0, 1.5) in ("Kalkstein", "Fuge"), (x, y)
    assert not [1 for m, lo, hi in san if m == "Keramik" and lo[0] + x0 > g.XS]           # no tray
    # toilet on the south wall in the WC part, 60 free in front of it, clear of the glass
    toilet = [(lo, hi) for m, lo, hi in san if m == "Keramik" and lo[1] + y0 < g.YS + 0.8 and lo[0] + x0 > g.WI + 0.3]
    cis = [(lo, hi) for lo, hi in toilet if abs(hi[2] - 0.78) < 1e-6]
    assert len(cis) == 1 and abs((cis[0][0][0] + cis[0][1][0]) / 2 + x0 - g.TX) < 1e-6
    assert cm(max(hi[1] for lo, hi in toilet) + y0, g.YN) >= 55 and max(hi[0] for lo, hi in toilet) + x0 < g.XS - 0.2
    # Taubenblau tiles only in the WC part, to about 112
    fl = [(lo, hi) for m, lo, hi in til if m == "Fliese"]
    assert fl and all(hi[0] + x0 <= g.XS + 1e-6 for lo, hi in fl) and cm(0, max(hi[2] for lo, hi in fl)) == 112
    # basin on the west wall north of the window, its mirror above, both clear of the window (y 5.724 .. 6.324)
    wb = _waschbecken(K("Sanitaer"), (g.WI - x0, g.BM - y0, 1, 0), g.BW, g.BD, 1, 0.0, house_core.WC_TILE_T, bp=bp)
    assert min(lo[1] for m, lo, hi in wb) + y0 > 6.324 and max(hi[1] for m, lo, hi in wb) + y0 < g.YN
    mir = list(_parts(bp, K("Spiegel")))
    assert min(lo[1] for m, lo, hi in mir) + y0 > 6.324 and max(hi[1] for m, lo, hi in mir) + y0 < g.YN
    gl, = [(lo, hi) for m, lo, hi in mir if m == "Spiegel"]
    flo = [min(lo[k] for m, lo, hi in mir) for k in range(3)]; fhi = [max(hi[k] for m, lo, hi in mir) for k in range(3)]
    assert (cm(flo[1], fhi[1]), cm(flo[2], fhi[2]), cm(0, flo[2])) == (40, 60, 120)
    # the basin and toilet clear of the three leaves in both states
    for n in ("Hintertuer", "WC_Tuer", "Windfangtuer"):
        (px, py, _), vs = bp.pivot["GaesteWC_" + n], bp.geo[K(n)]["v"]
        for a in (0.0, math.radians(bp.swing["GaesteWC_" + n])):
            rot = [(px + (x - px) * math.cos(a) - (y - py) * math.sin(a),
                    py + (x - px) * math.sin(a) + (y - py) * math.cos(a), z) for x, y, z in vs]
            _clear(wb + list(_parts(bp, K("Schuhregal"))), [tuple(tuple(f(v[k] for v in rot) for k in range(3)) for f in (min, max))], n)
    # everything below the ceiling; dimension lines from the core
    assert all(-1e-9 <= z <= 2.40 + 1e-9 for gg in bp.geo.values() for x, y, z in gg["v"])
    labels = [d[2] for d in bp.dims]
    for t in ("Raumbreite 204.8", "Raumtiefe 129.9", "Dusche 90", "Glas 75", "Einstieg 54.9", "Tür 76", "HWB 40",
              "Spiegel 40 × 60", "Schuhregal 79.8", "33 tief", "200 hoch"):
        assert t in labels, t


def test_schuhregal():
    """Issue #61: in the back hall, on the Duschbad's north wall east of its door, a spruce shoe rack 80 wide (to the
    east wall), 33 deep, 2 m high with nine levels of about 20 cm, about half full of shoes spread over the levels (<c>_Kleidung); rack and shoes
    are furniture (stage Eingerichtet); nothing clashes with walls, lamps and the three door leaves in both states."""
    import gaeste_wc as g
    assert {"EG_Schuhregal", "EG_Kleidung"} <= house_core.FURNITURE
    cm = lambda a, b: round(abs(b - a) * 100)
    rack = list(_parts(BP, ("EG", "EG_Schuhregal")))
    assert all(g.SX - 1e-6 <= lo[0] and hi[0] <= g.WO + 1e-6 and g.YF - 1e-6 <= lo[1] and hi[1] <= g.YF + g.SHOE_D + 1e-6
               for m, lo, hi in rack)
    boards = sorted([(lo, hi) for m, lo, hi in rack if m == "FichteX" and hi[1] - lo[1] > 0.3], key=lambda b: b[0][2])
    assert len(boards) == 10 and all(cm(lo[1], hi[1]) == 33 and cm(lo[0], hi[0]) == 76 for lo, hi in boards)
    assert all(19 <= cm(a[1][2], b[0][2]) <= 20 for a, b in zip(boards, boards[1:]))          # nine levels of ~20
    assert abs(max(hi[2] for m, lo, hi in rack) - 2.0) < 1e-6                                # 2 m high (#61)
    shoes = [(m, lo, hi) for m, lo, hi in _parts(BP, ("EG", "EG_Kleidung")) if lo[1] < g.YF + g.SHOE_D + 0.01
             and lo[0] < g.WO and hi[0] > g.SX]
    soles = [(lo, hi) for m, lo, hi in shoes if m == "Gummi"]
    assert len(soles) == 2 * g.SHOE_PAIRS and 12 <= g.SHOE_PAIRS <= 15                     # about half of 27 places
    tops = [z + g.SHOE_T for z in g.SHOE_Z[:-1]]
    per = [sum(abs(lo[2] - t) < 0.003 for lo, hi in soles) for t in tops]
    assert sum(per) == len(soles) and max(per) <= 6 and sum(1 for n in per if n) >= 6           # spread, not all below
    assert any(n for n in per[5:])                                                            # also high up
    for m, lo, hi in shoes:
        level = max(t for t in tops if t <= lo[2] + 0.003)
        assert hi[2] < level + 0.20 - 0.02 and hi[1] < g.YF + g.SHOE_D, (m, lo, hi)
    others = [("EG", "EG_" + n) for n in ("Waende", "Wandlampen", "Fenster_Tueren", "Innentueren", "Hintertuer",
                                         "WC_Tuer", "Windfangtuer")]
    _clear(rack + [p for p in shoes], [(lo, hi) for k in others for m, lo, hi in _parts(BP, k)], "Schuhregal")
    for n in ("Hintertuer", "WC_Tuer", "Windfangtuer"):                             # the leaves swung
        (px, py, _), vs = BP.pivot["EG_" + n], BP.geo[("EG", "EG_" + n)]["v"]
        a = math.radians(BP.swing["EG_" + n])
        rot = [(px + (x - px) * math.cos(a) - (y - py) * math.sin(a),
                py + (x - px) * math.sin(a) + (y - py) * math.cos(a), z) for x, y, z in vs]
        _clear(rack + shoes, [tuple(tuple(f(v[k] for v in rot) for k in range(3)) for f in (min, max))], n)

def test_gaeste_wc_built_into_the_house():
    """The Duschbad sub-model stands in the house at WC_AT, unrotated, every part the same; the old
    WC door (into the WC) and its toilet are gone; limestone in the whole room (#61: also where the partition and
    the old north wall stood) and in the back hall."""
    import gaeste_wc as g
    sub = house_core.build_gaeste_wc()
    house_core.build()                                                    # restore the registries
    x0, y0 = g.WC_AT
    for n in ("Innentueren", "Sanitaer", "Fliesen", "Schuhregal", "Kleidung", "WC_Tuer", "Windfangtuer",
              "Hintertuer", "Fenster_Tueren"):                           # not Waende: the page's own pieces (#99)
        assert _solids(sub, ("GaesteWC", "GaesteWC_" + n), x0, y0) <= _solids(BP, ("EG", "EG_" + n)), n
    eg = [pts for c, pts in house_core.LEAVES if c == "EG"]
    assert not any(min(a[0], b[0]) > 1.3 and max(a[0], b[0]) < 2.3 and min(a[1], b[1]) < 6.6 and max(a[1], b[1]) > 5.5
                   for a, b in eg)                                                                 # old leaf
    assert any(abs(max(a[0], b[0]) - (g.DB - 0.025)) < 0.01 and max(a[1], b[1]) > 7.5 for a, b in eg)   # WC leaf
    cist = [lo for m, lo, hi in _parts(BP, ("EG", "EG_Sanitaer")) if m == "Keramik" and abs(hi[2] - 0.78) < 1e-6
            and 5.4 < lo[1] < 6.6 and lo[0] < 2.4]
    assert len(cist) == 1 and abs(cist[0][0] + 0.20 - g.TX) < 1e-6
    for x, y in ((0.8, 6.0), (1.9, 6.0), (1.37, 6.0), (1.0, 6.65), (2.0, 6.7), (1.0, 7.0)):
        assert _floor_at("EG", x, y) == "Kalkstein", (x, y)


def test_gaeste_wc_doors_swing():
    """Request 2026-11-10: the three doors by the back hall (Hintertür, WC door, Windfang door) open
    and close at random in the viewer to show where they get in each other's way. Each leaf is its
    own object with its origin at the hinge (PIVOT) and SWING = the yaw (degrees, about z) from as
    built to its other state: the back door (closed) opens 90 deg into the Flur, the WC and Windfang
    doors (open 90 deg) close into their linings. The same in the sub-model, shifted by WC_AT."""
    import gaeste_wc as g
    sub = house_core.build_gaeste_wc()
    house_core.build()                                                    # restore the registries
    x0, y0 = g.WC_AT
    assert BP.swing == {"EG_Hintertuer": 90.0, "EG_WC_Tuer": 90.0, "EG_Windfangtuer": 90.0,   # back door, Windfang: hinged north
                        "EG_Buerotuer": 90.0,                                                  # (and the Büro door, code/regal.py;
                        "OG_Gaestebadtuer": pytest.approx(-180.0)}                             # the Gästebad door, #190;
                                                                                               # the saloon leaves gone, #61)
    assert sub.swing == {"GaesteWC_Hintertuer": 90.0, "GaesteWC_WC_Tuer": 90.0, "GaesteWC_Windfangtuer": 90.0}
    for n in ("Hintertuer", "WC_Tuer", "Windfangtuer"):
        px, py, pz = sub.pivot["GaesteWC_" + n]
        assert math.dist(BP.pivot["EG_" + n], (px + x0, py + y0, pz)) < 1e-9, n

    def turned(n, pts=False):                                             # the leaf at its other state
        (px, py, _), a = BP.pivot[n], math.radians(BP.swing[n])
        g = BP.geo[("EG", n)]                                             # its body: the levers stand proud
        body = {i for f, m in zip(g["f"], g["m"]) if m != "Eisen" for i in f}
        vs = [(px + (x - px) * math.cos(a) - (y - py) * math.sin(a), py + (x - px) * math.sin(a) + (y - py) * math.cos(a))
              for x, y, z in (g["v"][i] for i in sorted(body))]
        return vs if pts else ([min(v[k] for v in vs) for k in (0, 1)], [max(v[k] for v in vs) for k in (0, 1)])

    lo, hi = turned("EG_WC_Tuer")                                         # closed: in the WC door's lining
    assert g.DA < lo[0] and hi[0] < g.DB and g.YN < lo[1] and hi[1] <= g.YF + 1e-6
    lo, hi = turned("EG_Windfangtuer")                                    # closed: in the Windfang door's lining
    assert 2.358 - 0.03 < lo[0] and hi[0] < 2.657                          # (its lever 2.5 cm proud) and 7.408 < lo[1] and hi[1] < 8.506
    lo, hi = turned("EG_Hintertuer")                                      # open: in the Flur, clear of its frame
    assert lo[0] > 0.0 and hi[0] > 0.8 and lo[1] > 7.408 and hi[1] > 8.1                  # at the north jamb
    assert all(y < 8.377 - 0.09 for x, y in turned("EG_Hintertuer", True) if x < 0.31)   # in the wall: clear of the jamb
    # as built (open): the Windfang leaf lies along the back hall's north wall (8.506), in front of it
    g = BP.geo[("EG", "EG_Windfangtuer")]                                 # its body (the levers stand proud)
    wl = [g["v"][i] for i in sorted({i for f, m in zip(g["f"], g["m"]) if m != "Eisen" for i in f})]
    assert 8.506 - 0.10 < min(v[1] for v in wl) and max(v[1] for v in wl) <= 8.506 + 1e-6 and max(v[0] for v in wl) <= 2.358 + 1e-6


def test_windfang_leaf_clear_of_wall():
    """Issue #153: the open Windfang leaf (house and Gäste-WC sub-model) lies along the back hall's north wall; none
    of its Parts, levers included, reaches into a wall Part (more than 1 mm in all three axes), and swung closed
    (SWING about its PIVOT) the whole leaf stays within the door's lining."""
    import gaeste_wc as g
    sub = house_core.build_gaeste_wc()
    house_core.build()                                                    # restore the registries
    for bp, c, (sx, sy) in ((BP, "EG", (0.0, 0.0)), (sub, "GaesteWC", g.WC_AT)):   # sub-model: shifted by WC_AT
        n = c + "_Windfangtuer"
        for m, lo, hi in _parts(bp, (c, n)):
            for wm, wlo, whi in _parts(bp, (c, c + "_Waende")):
                assert not all(min(hi[k], whi[k]) - max(lo[k], wlo[k]) > 0.001 for k in range(3)), (c, m, lo, hi, wlo, whi)
        (px, py, _), a = bp.pivot[n], math.radians(bp.swing[n])
        vs = [(sx + px + (x - px) * math.cos(a) - (y - py) * math.sin(a), sy + py + (x - px) * math.sin(a) + (y - py) * math.cos(a))
              for x, y, z in bp.geo[(c, n)]["v"]]
        assert 2.358 - 0.05 - 1e-6 <= min(v[0] for v in vs) and max(v[0] for v in vs) <= 2.657   # closed: in the lining (levers 5 cm proud)
        assert 7.408 <= min(v[1] for v in vs) and max(v[1] for v in vs) <= 8.506


def test_desk_cherry_top_on_the_crank_frame():
    """Issue #10: a 190 x 100 solid cherry top (4 cm) on the cast-iron crank frame of
    input/2026-11-12 input/schreibtischgestell.jpg: the static frame (legs, foot tube, gearboxes,
    drive rods) is furniture in Desk_Moebel, inside the top's footprint and below it; the lifted
    parts (top, top bars, spindles) are Desk_Schreibtisch; the hand wheel Desk_Handrad turns about
    its hub (PIVOT) along x. The top and everything on it lift 30 cm (75 -> 105) in the viewer."""
    import desk
    bp = house_core.build_desk()
    house_core.build()
    assert (desk.DESK_W, desk.DESK_D, desk.DESK_H) == (1.90, 1.00, 0.75)
    W, D = desk.DESK_W, desk.DESK_D
    t = bp.geo[("Desk", "Desk_Schreibtisch")]
    wood = [t["v"][i] for f, m in zip(t["f"], t["m"]) if m == "Kirschbaum" for i in f]
    box = lambda vs: [round(min(p[k] for p in vs), 3) for k in range(3)] + [round(max(p[k] for p in vs), 3) for k in range(3)]
    assert box(wood) == [0, 0, 0.71, W, D, 0.75]
    assert bp.mat_def["Kirschbaum"]["wood"][2] == "x"                       # grain along the top
    assert set(t["m"]) == {"Kirschbaum", "Eisen"}                          # + top bars, spindles
    iron = [t["v"][i] for f, m in zip(t["f"], t["m"]) if m == "Eisen" for i in f]
    assert max(p[2] for p in iron) <= 0.71 + 1e-9
    assert min(p[2] for p in iron) + desk.LIFT_DZ < desk.GEAR_TOP          # spindles stay in their housings
    fr = bp.geo[("Desk", "Desk_Moebel")]
    assert set(fr["m"]) == {"Eisen"}
    lo, hi = box(fr["v"])[:3], box(fr["v"])[3:]
    assert lo[0] > 0 and lo[1] > 0 and lo[2] == 0 and hi[0] < W and hi[1] < D and hi[2] < 0.70
    assert bp.lift == {o: desk.LIFT_DZ for o in ("Desk_Schreibtisch", "Desk_Geraete", "Desk_Bildschirm_L", "Desk_Bildschirm_R")}
    assert desk.LIFT_DZ == 0.30
    assert bp.crank == {"Desk_Handrad": ((1, 0, 0), 4 * 360)}
    wh, (px, py, pz) = bp.geo[("Desk", "Desk_Handrad")]["v"], bp.pivot["Desk_Handrad"]
    assert px >= hi[0] - 1e-9 and max(p[0] for p in wh) < W               # on the leg's outer face, under the top
    assert 0.12 < max(math.hypot(p[1] - py, p[2] - pz) for p in wh) < 0.14  # wheel about 26 cm
    texts = [t for _, _, t in bp.dims]
    assert "Tisch 190" in texts and "100" in texts and "75–105" in texts


def test_desk_lifted_clears_the_room():
    """In the house the lifted desk (top, bars, spindles, devices, screens) at both heights and in
    between overlaps no Part of any other object; only the spindles run inside the frame's housings
    and legs (by design), never outside their footprint."""
    import desk
    moving = {"EG_Schreibtisch", "EG_Geraete", "EG_Bildschirm_L", "EG_Bildschirm_R"}
    assert moving == set(BP.lift)

    def boxes(key):
        g = BP.geo[key]
        for first, n in BP.parts[key]:
            vs = [g["v"][i] for f in g["f"][first:first + n] for i in f]
            yield [min(p[k] for p in vs) for k in range(3)], [max(p[k] for p in vs) for k in range(3)]

    swept = [(lo, hi[:2] + [hi[2] + desk.LIFT_DZ]) for o in moving for lo, hi in boxes(("EG", o))]
    assert len(swept) > 10
    spindle = lambda lo, hi: hi[0] - lo[0] < 0.031 and hi[1] - lo[1] < 0.031 and hi[2] - desk.LIFT_DZ < 0.71
    inside = lambda lo, hi, a, b: all(a[k] <= lo[k] and hi[k] <= b[k] for k in range(2))   # in plan
    hits = [(key, a, b) for key in BP.geo if key[1] not in moving for a, b in boxes(key)
            for lo, hi in swept if all(a[k] < hi[k] - 1e-6 and b[k] > lo[k] + 1e-6 for k in range(3))
            and not (key[1] == "EG_Moebel" and spindle(lo, hi) and inside(lo, hi, a, b))]
    assert hits == []


def test_desk_keeps_the_global_random_stream():
    """desk_neu() draws exactly the five global random values the old table drew, so every part
    built after it keeps its rnd (its own parts use their own generators)."""
    import random, desk
    random.seed(1)
    desk.desk_neu("T")
    after = random.getstate()
    random.seed(1)
    for _ in range(5):
        random.random()
    five = random.getstate()
    house_core.build()
    assert after == five


def test_jugend_tuer_und_stockbett():
    """Issue #6: the Jugend door no longer opens onto the stairwell: seen from the stairwell it moves
    left (west), its opening 10 cm from the room's west wall (6.21) and clear of the stair hole; the
    west bunk bed moves to the middle of the west wall, clear of the leaf (open 90 deg along that wall)."""
    zo = house_core.Z_OG
    door = [d for d in BP.doors if d["c"] == "OG" and 8.5 < d["hinge"][1] < 8.9 and 6.21 < d["hinge"][0] < 9.08]
    assert len(door) == 1
    lin = 0.025                                                    # the hinge sits on the lining
    a = door[0]["hinge"][0] - lin
    assert abs(a - (6.21 + 0.10)) < 0.005
    assert a + door[0]["w"] + 2 * lin < house_core.STAIR_HOLE[0]       # clear of the stair hole
    bunks = [(lo, hi) for m, lo, hi in _parts(BP, ("OG", "OG_Moebel")) if m.startswith("Fichte")
             and 6.21 <= lo[0] and hi[0] <= 9.08 and 8.86 <= lo[1] and hi[1] <= 12.485 and lo[2] >= zo]
    west = [(lo, hi) for lo, hi in bunks if hi[0] < 7.4]
    assert west
    y0, y1 = min(lo[1] for lo, hi in west), max(hi[1] for lo, hi in west)
    assert abs((y0 + y1) / 2 - (8.86 + 12.485) / 2) < 0.15            # middle of the west wall
    _clear([("Fichte", lo, hi) for lo, hi in bunks], _leaf_boxes(BP, "OG", zo), "door leaf")


def test_one_eg_layout():
    """Issue #34: the EG layout Alternativ (#5) is the only one; the default layout's own objects and
    the layout switch (VARIANT, default_layout(), the wall lights' layout tags) are gone."""
    names = {o for c, o in BP.geo}
    assert not names & {"EG_Speis_C", "EG_Speis_Schiebetuer", "EG_Speis_Waende", "EG_Wandlampen_Essen"}
    assert not [o for o in names if o.startswith("EG_Alt")]
    assert "EG_Speis_Rueckwand" not in names                                           # #65: with shelf B
    assert not names & {"EG_Essen_Schrank", "EG_Geschirr", "EG_Pendeltuer_S", "EG_Pendeltuer_N"}   # #61
    assert not hasattr(house_core, "VARIANT") and not hasattr(house_core, "default_layout")
    assert not hasattr(BP, "variant") and not hasattr(BP, "wall_variant")


def test_speis_essen():
    """Issue #61, #65, #66: the Essen's Bauernschrank was gone, #131 it was back on the Stube wall; 2026-12-30 (the user's
    sketch input/2026-12-30 input/kueche_umgestellt.png, „der große braune Schrank kommt weg“): gone again, nothing on the Stube
    wall between the passage and the Abzug but the northern one of its three lamps."""
    assert not hasattr(house_core, "BAUERNSCHRANK_EG")
    assert not [p for p in _parts(BP, ("EG", "EG_Moebel")) if 7.5 < p[1][0] and p[2][0] < 8.6 and p[1][1] < 5.5 and p[2][1] > 0.5]
    assert not [p for p in _parts(BP, ("EG", "EG_Moebel")) if p[1][0] < 3.5 and p[2][1] < 3.6]   # not on the west wall
    assert len([l for l in BP.wall_lights if 8.0 < l[0] < 8.6 and 2.9 < l[1] < 5.55 and l[2] < 2.4]) == 1
    assert not [o for o in BP.swing if "Pendeltuer" in o]


def test_bichlach_door_by_the_stair_double_bed_sofa_flur_desk():
    """Request 2026-11-25: the Bichlach door (Flur wall y 8.57 .. 8.86) moves towards the stair, its opening
    15 cm east of the stair hole (x 11.40 .. 12.28, was 12.30 .. 13.18), hinged west, opened 90 deg into the
    room; the bed, which stood with its head at that wall in the way, turns (decision 2026-11-25): head on
    the west wall (x 9.25). Follow-up: one double bed (two mattresses side by side) instead of the two single
    beds, a nightstand either side, clear of the leaf and 90 cm before the north balcony door; the small desk
    of #44 belongs in the Flur: on the freed wall piece between door and east wall, its Flur face (y 8.57),
    centred there, top 110 x 55 at 0.78, the chair to the south; in its place in the room a two-seater sofa
    against the wall, facing north. All furniture (OG_Moebel)."""
    zo = house_core.Z_OG
    hole = house_core.STAIR_HOLE
    wall = [p for p in part_list(("OG", "OG_Waende")) if abs(p[1][1] - 8.57) < 1e-6 and abs(p[2][1] - 8.86) < 1e-6
            and p[1][2] < zo + 0.1 and p[2][2] > zo + 1.5]
    gaps = sorted((a[2][0], b[1][0]) for a in wall for b in wall if 0.5 < b[1][0] - a[2][0] < 1.2 and b[1][0] > 11.0)
    assert gaps and gaps[0] == (pytest.approx(hole[1] + 0.15), pytest.approx(12.28))
    leaf = [l for l in _leaf_boxes(BP, "OG", zo) if l[0][1] > 8.86 - 1e-6 and 11.3 < l[0][0] < 12.4]
    assert len(leaf) == 1 and leaf[0][1][1] - leaf[0][0][1] > 0.7                       # 90 deg into the room
    mob = [(m, lo, hi) for m, lo, hi, _ in part_list(("OG", "OG_Moebel")) if 9.25 <= lo[0] and hi[0] <= 14.575
           and 8.86 <= lo[1] and hi[1] <= 12.485 and lo[2] < zo + 2.5 and lo[2] > zo - 0.1]
    bed = [(m, lo, hi) for m, lo, hi in mob if lo[0] < 11.4 and hi[1] < 12.1]
    mats = sorted((lo, hi) for m, lo, hi in bed if m == "Leinen")
    assert len(mats) == 2 and all(hi[0] - lo[0] > 1.8 and 0.85 < hi[1] - lo[1] < 1.0 for lo, hi in mats)   # east-west
    (a0, a1), (b0, b1) = mats
    assert 0 < b0[1] - a1[1] <= 0.02 and a0[0] == b0[0] and a1[0] == b1[0]              # side by side: one bed
    frame = [(lo, hi) for m, lo, hi in bed if m == "FichteX" and hi[1] - lo[1] > 1.8 and hi[2] - lo[2] < 0.3]
    assert len(frame) == 1 and 1.75 <= frame[0][1][1] - frame[0][0][1] <= 1.90           # a double bed
    heads = [(lo, hi) for m, lo, hi in mob if lo[0] < 9.27 and hi[2] > zo + 0.85]
    assert len(heads) == 1                                                              # headboard on the west wall
    stands = [(lo, hi) for m, lo, hi in bed if m == "FichteX" and abs(hi[2] - (zo + 0.50)) < 1e-6]
    assert len(stands) == 2 and stands[0][1][1] < frame[0][0][1] < frame[0][1][1] < stands[1][0][1]   # either side
    assert max(hi[0] for _, lo, hi in bed) < hole[1] + 0.15                             # clear of the door
    _clear(mob, _leaf_boxes(BP, "OG", zo), "door leaf")
    assert max(hi[1] for _, lo, hi in mob if lo[0] < 10.95 and hi[0] > 10.03) < 12.485 - 0.9   # 90 cm before the balcony door
    xm = (12.35 + 14.575) / 2
    sofa = [(m, lo, hi) for m, lo, hi in mob if lo[0] > 12.3 and hi[1] < 10.0]
    assert sofa and {m for m, _, _ in sofa} == {"Leinen"}
    lo = [min(p[1][k] for p in sofa) for k in range(3)]; hi = [max(p[2][k] for p in sofa) for k in range(3)]
    assert 1.5 <= hi[0] - lo[0] <= 1.7 and (lo[0] + hi[0]) / 2 == pytest.approx(xm)      # two seats, centred
    assert 8.86 < lo[1] < 8.88 and 0.95 < hi[1] - lo[1] < 1.0 and hi[2] - zo < 1.0       # back to the wall
    backs = [(a, b) for m, a, b in sofa if abs(b[2] - zo - 0.87) < 1e-6]                # two back cushions, at the
    assert len(backs) == 2 and all(b[1] < 9.4 for a, b in backs)                        # wall: it faces north
    assert not [p for p in part_list(("OG", "OG_Moebel")) if p[1][0] > 12.3 and 8.86 < p[2][1] < 9.9
                and p[1][2] > zo - 0.1 and p[0].startswith("Kiefer")]                   # no desk in the room
    _clear(sofa, [(a, b) for m, a, b in mob if not (a[0] > 12.3 and b[1] < 10.0)], "Bichlach furniture")
    flur = [(m, lo, hi) for m, lo, hi, _ in part_list(("OG", "OG_Moebel")) if 12.3 < lo[0] and hi[0] <= 14.575
            and 6.4 < lo[1] and hi[1] <= 8.57 and zo - 0.1 < lo[2] < zo + 2.5]
    tops = [(lo, hi) for m, lo, hi in flur if m == "KieferX" and abs(hi[2] - (zo + 0.78)) < 1e-6]
    assert len(tops) == 1
    lo, hi = tops[0]
    assert hi[0] - lo[0] == pytest.approx(1.10) and hi[1] - lo[1] == pytest.approx(0.55)
    assert hi[1] == pytest.approx(8.565) and (lo[0] + hi[0]) / 2 == pytest.approx(xm)
    assert min(a[1] for _, a, b in flur) < lo[1] - 0.1 and max(b[2] for _, a, b in flur) < zo + 0.9   # the chair south
    assert min(a[1] for _, a, b in flur) > 7.50 + 0.2                                   # clear of the balcony door's leaves


def test_bath_submodels_dimension_room_width_and_depth():
    """Request 2026-11-25: every sub-model with a bath, toilet or shower (Bad Großeltern, Gäste-WC, Gästebad,
    Bad Nadine & Till) has a dimension line of the room's width (west-east, "Raumbreite") and depth
    (south-north, "Raumtiefe"), from wall face to wall face; the Gäste-WC's room is the Duschbad (#61)."""
    import bad, gaeste_wc as g, gaestebad as gb, elternbad as e
    rooms = {"build_bad": (bad.W, bad.D, 1),
             "build_gaeste_wc": (g.WO - g.WI, g.YN - g.YS, 1),
             "build_gaestebad": (gb.WO - gb.WI, gb.YN - gb.YS, 1),
             "build_elternbad": (e.WO - e.WI, e.YN - e.YS, 1)}
    try:
        for b, (w, d, nd) in rooms.items():
            dims = {t.split()[0]: (p, q, t) for p, q, t in getattr(house_core, b)().dims if t.startswith("Raum")}
            assert set(dims) == {"Raumbreite", "Raumtiefe"}, b
            for k, (n, ax) in {"Raumbreite": (w, 0), "Raumtiefe": (d, 1)}.items():
                p, q, t = dims[k]
                assert t == f"{k} {round(n * 100, nd):g}", (b, t)
                assert min(p[ax], q[ax]) == pytest.approx(0, abs=1e-6) and abs(q[ax] - p[ax]) == pytest.approx(n), (b, k)
                assert p[1 - ax] == pytest.approx(q[1 - ax]) and p[2] == q[2] and 0 <= p[2] <= 2.40, (b, k)
    finally:
        house_core.build()                                                    # restore the registries


def test_bath_submodels_dimension_every_glass_pane():
    """Issue #191: with Maße on, every shower glass pane of a bath sub-model (Bad, Gäste-WC, Gästebad, Elternbad)
    has a dimension "Glas <cm>" that is the pane's length (its long horizontal side, depth into the room)."""
    try:
        for b, n in (("build_bad", 1), ("build_gaeste_wc", 1), ("build_gaestebad", 2), ("build_elternbad", 1)):
            bp = getattr(house_core, b)()
            panes = sorted(round(max(hi[0] - lo[0], hi[1] - lo[1]) * 100, 1)
                           for key in bp.geo if key[1].endswith("_Sanitaer")
                           for m, lo, hi in _parts(bp, key) if m == "Glas")
            labels = sorted(float(t.split()[1]) for p, q, t in bp.dims if t.startswith("Glas "))
            assert len(panes) == n and len(labels) == n, (b, panes, labels)
            assert all(abs(a - l) <= 1.0 for a, l in zip(panes, labels)), (b, panes, labels)
    finally:
        house_core.build()


def test_every_submodel_dimension_text_is_its_length_in_cm_with_one_decimal_as_g():
    """Issue #88: the dimension texts of the bath sub-models (Bad, Gäste-WC, Gästebad, Elternbad) share one format, "%g" of cm rounded to one decimal
    (the Duschbad reads 204.8 on its page as in the house's Maße): a text with one number is
    the length of its dimension line."""
    import re
    try:
        for b in ("build_bad", "build_gaeste_wc", "build_gaestebad", "build_elternbad"):
            for p, q, t in getattr(house_core, b)().dims:
                n = re.findall(r"-?\d+(?:\.\d+)?", t)
                if len(n) == 1:
                    assert n[0] == "%g" % round(math.dist(p, q) * 100, 1), (b, t)
    finally:
        house_core.build()


def test_kleiner_schreibtisch_schlafzimmer():
    """Issue #44 (input/2026-11-15 input/kleiner-schreibtisch.webp): in the Schlafzimmer Nadine & Till a small
    country desk (top 110 x 55 at 0.78, four turned legs, one drawer with a knob on the sitter's side) stands
    behind the low wall at the bed's head end (x 11.48 .. 11.63, y 0.98 .. 3.98, 1.20 high), its back to it;
    on its far side a small matching ladder-back chair, pushed in. One furniture object OG_Schreibplatz,
    in nothing else, 60 cm walkways to the Kamin and the south wall."""
    zo = house_core.Z_OG
    assert "OG_Schreibplatz" in house_core.FURNITURE and "OG_Schreibplatz" in BP.furniture
    parts = list(part_list(("OG", "OG_Schreibplatz")))
    tops = [p for p in parts if abs(p[2][2] - (zo + 0.78)) < 1e-6]
    assert len(tops) == 1
    _, tlo, thi, _ = tops[0]
    assert abs(thi[0] - tlo[0] - 0.55) < 1e-6 and abs(thi[1] - tlo[1] - 1.10) < 1e-6   # 55 deep, 110 long
    assert 11.47 <= thi[0] < 11.48 and 0.98 < tlo[1] and thi[1] < 3.98                 # behind the low wall
    legs = [p for p in parts if abs(p[1][2] - (zo + 0.012)) < 1e-6 and p[1][0] > tlo[0] and p[2][2] > zo + 0.6]
    assert len(legs) == 4 and all(p[2][0] - p[1][0] < 0.065 for p in legs)              # four slim turned legs
    knobs = [p for p in parts if p[2][0] < tlo[0] + 0.05 and p[1][0] > tlo[0] - 0.05 and zo + 0.62 < p[1][2] < zo + 0.75
             and p[2][1] - p[1][1] < 0.05]
    assert knobs and all(p[1][0] < tlo[0] + 0.04 for p in knobs)                        # drawer knob: sitter's side (west)
    chair = [p for p in parts if p[2][2] < zo + 0.95 and p[1][0] < tlo[0] - 0.01                 # seat, back legs, slats
             or p[2][2] < zo + 0.45 and p[1][0] > tlo[0] and abs((p[1][1] + p[2][1]) / 2 - (tlo[1] + thi[1]) / 2) < 0.2]
    assert len(chair) == 10                          # + front legs, side and front stretchers
    clo = [min(p[1][k] for p in chair) for k in range(3)]; chi = [max(p[2][k] for p in chair) for k in range(3)]
    assert 0.85 < chi[2] - zo < 0.95 and chi[1] - clo[1] < 0.45 and chi[0] - clo[0] < 0.45   # small, high back
    assert tlo[0] < chi[0] < thi[0] and tlo[1] < clo[1] and chi[1] < thi[1]             # pushed in, under the top
    seat = [p for p in chair if abs(p[2][2] - (zo + 0.455)) < 1e-6]
    assert len(seat) == 1
    lo = [min(p[1][k] for p in parts) for k in range(3)]; hi = [max(p[2][k] for p in parts) for k in range(3)]
    others = [(a, b) for (c, o) in BP.geo if c == "OG" and o != "OG_Schreibplatz" and not o.endswith("_Boden")
              for _, a, b, _ in part_list((c, o)) if a[2] < zo + 1.0 and b[2] > zo + 0.02]
    _clear([(m, a, b) for m, a, b, _ in parts], others, "OG part")                       # walls, bed, Kamin ...
    _clear([(m, a, b) for m, a, b, _ in parts], _leaf_boxes(BP, "OG", zo), "door leaf")
    ofen = [(a, b) for (c, o) in BP.geo if o == "OG_Werkstattofen" for _, a, b, _ in part_list((c, o))]
    olo = [min(a[k] for a, _ in ofen) for k in range(2)]; ohi = [max(b[k] for _, b in ofen) for k in range(2)]
    assert math.hypot(*[max(olo[k] - hi[k], lo[k] - ohi[k], 0) for k in range(2)]) >= 0.60   # walkway to the Kamin
    assert lo[1] - 0.40 >= 0.60                                                         # and along the south wall


def test_speis_trockenwand():
    """Issue #61, #65, #66: the Speis's south wall is a drywall from the Essen's west wall to the Küche wall's end, 9 cm
    (y 3.64 .. 3.73), full height, plastered (EG_Waende: a wall on the plan sheets), closed (#66: the Speistür back in
    the Küche wall); the Küche's Nordzeile and four Wandlampen on its face (test_kueche_u_in_the_corner)."""
    xa, xb, ya, yb = house_core.TROCKENWAND
    assert (xa, xb, ya, yb) == (2.772, 5.49, 3.64, 3.73)
    walls = sorted((lo, hi) for m, lo, hi in _parts(BP, ("EG", "EG_Waende")) if m == "Putz"
                   and abs(lo[1] - ya) < 1e-6 and abs(hi[1] - yb) < 1e-6)
    assert walls == [([xa, ya, 0.0], [xb, yb, house_core.Z_EG_TOP])]


def test_flur_garderobe():
    """Issue #61 (G1, the user 2026-11-27): the Garderobe moved from the back hall into the big Flur, on its south
    wall (the Speis's back) far west, x 2.80 .. 4.80: an old-spruce hook board 2 m long (1.35 .. 2.00) with many
    iron hooks in two staggered rows (150 / 165), a hat shelf 28 deep at 1.95 on brackets above (EG_Garderobe, a
    built-in); six coats in five fabrics hang from the upper hooks in front of the board (EG_Kleidung, furniture),
    their hems above 0.5; the two Flur Wandlampen there sit over the shelf (rosettes at 2.20); under it a wooden bench
    after the user's photo. Nothing clashes with
    walls, lamps, doors and their leaves."""
    import garderobe as gd
    cm = lambda a, b: round(abs(b - a) * 100)
    assert (gd.GA, gd.GB, gd.YW) == (2.80, 4.80, 6.349)
    assert "EG_Garderobe" not in house_core.FURNITURE and "EG_Kleidung" in house_core.FURNITURE
    gar = list(_parts(BP, ("EG", "EG_Garderobe")))
    assert all(gd.GA - 1e-6 <= lo[0] and hi[0] <= gd.GB + 1e-6 and gd.YW - 1e-6 <= lo[1] and hi[1] <= gd.YW + 0.30
               for m, lo, hi in gar)
    board = [(lo, hi) for m, lo, hi in gar if m == "FichteZ" and hi[0] - lo[0] > 1.9]
    assert len(board) == 1 and abs(board[0][0][1] - gd.YW) < 1e-6 and cm(board[0][0][2], board[0][1][2]) == 65
    arms = [(lo, hi) for m, lo, hi in gar if m == "Eisen" and abs(hi[1] - lo[1] - 0.10) < 1e-6]
    rows = {}
    for lo, hi in arms:
        rows.setdefault(round(lo[2] + 0.005, 2), []).append(round((lo[0] + hi[0]) / 2, 4))
    assert sorted(rows) == [1.50, 1.65] and (len(rows[1.65]), len(rows[1.50])) == (20, 19)
    assert all(min(abs(x - u) for u in rows[1.65]) > 0.03 for x in rows[1.50])               # staggered
    shelf = [(lo, hi) for m, lo, hi in gar if abs(lo[2] - 1.95) < 1e-6 and hi[0] - lo[0] > 1.9]
    assert len(shelf) == 1 and cm(shelf[0][0][1], shelf[0][1][1]) == 28
    kl = [(m, lo, hi) for m, lo, hi in _parts(BP, ("EG", "EG_Kleidung")) if lo[1] < 7.0 and lo[0] > 2.6]
    fabrics = {"Loden", "Kamel", "Anthrazit", "Jeans", "Wolle"}
    bodies = [(m, lo, hi) for m, lo, hi in kl if m in fabrics and hi[2] - lo[2] > 0.6]
    assert len(bodies) == 6 and {m for m, lo, hi in bodies} == fabrics
    assert all(gd.GA <= lo[0] and hi[0] <= gd.GB and lo[2] > 0.5 and hi[2] <= 1.70 for m, lo, hi in bodies)
    xs = sorted([lo[0], hi[0]] for m, lo, hi in bodies)
    assert all(a[1] < b[0] for a, b in zip(xs, xs[1:]))                                     # side by side
    L = [r for r in _rosettes(BP, ("EG", "EG_Wandlampen")) if abs(r[0][1] - gd.YW) < 1e-6 and r[0][0] < 6.0]
    assert len(L) == 2 and all(abs(z - 2.2) < 0.0015 for xy, z, f in L)
    assert all(any(abs(x - w) < 0.0015 for (x, y), z, f in L) for w in (3.7813, 4.9057))
    others = [("EG", "EG_" + n) for n in ("Waende", "Wandlampen", "Fenster_Tueren", "Innentueren")]
    boxes = [(lo, hi) for k in others for m, lo, hi in _parts(BP, k)]
    _clear(gar + kl, boxes + _leaf_boxes(BP, "EG", 0.0), "Garderobe")
    _clear(kl, [(lo, hi) for m, lo, hi in gar if m != "Eisen"], "Mäntel")
    # the bench under it (#61, after the user's photo): a dark old plank on green battens and four splayed green legs,
    # seat at 0.45, under the board, the coats' hems above it; furniture
    bank = list(_parts(BP, ("EG", "EG_Garderobenbank")))
    assert "EG_Garderobenbank" in house_core.FURNITURE and {m for m, lo, hi in bank} == {"HolzX", "Gruen"}
    blo = [min(lo[k] for m, lo, hi in bank) for k in range(3)]; bhi = [max(hi[k] for m, lo, hi in bank) for k in range(3)]
    assert gd.GA < blo[0] and bhi[0] < gd.GB and gd.YW < blo[1] and bhi[1] < gd.YW + 0.32 and abs(bhi[2] - 0.45) < 1e-6
    assert len([1 for m, lo, hi in bank if m == "Gruen" and hi[2] - lo[2] > 0.3]) == 4                 # four legs
    assert min(lo[2] for m, lo, hi in bodies) > 0.45 + 0.05
    _clear(bank, boxes + [(lo, hi) for m, lo, hi in gar + kl], "Bank")


def test_umbau_61_keeps_the_rnd_of_untouched_parts():
    """Issue #61 rebuilt rooms (Küche hood, Bad niche, Duschbad, Waschküche shower and cupboard, the EG floor's rooms);
    each rebuilt builder burns the old draw count (house_core.restream), so parts built later keep the rnd they had
    before (values from main at ad293e6): the rafters, the garden's gravel, the OG floor."""
    r = lambda c, o: BP.geo[(c, o)]["r"][0]
    assert r("Dach", "Dach_Sparren") == pytest.approx(0.846392514163397, abs=1e-12)
    assert r("Umgebung", "Kiesel") == pytest.approx(0.06888543133916303, abs=1e-12)
    assert r("OG", "OG_Bodenbelag") == pytest.approx(0.8321332667309882, abs=1e-12)
    assert house_core.EG_FLOOR_DRAWS == 1575


def test_og_bauernschraenke_in_place_of_the_wardrobes():
    """Issue #61: in Saschi's room (west wall), in the Schlafzimmer Nadine & Till (north wall) and in the Bichlach (east
    wall, north of the balcony door, 1.40 wide) a freestanding wooden Bauernschrank, like the OG Flur's, in place of the
    built-in wardrobes; each against its wall, under the 2.20 ceiling, clear of walls, windows, doors and their leaves."""
    zo = house_core.Z_OG
    walls = [(lo, hi) for o in ("OG_Waende", "OG_Fenster_Tueren", "OG_Innentueren", "OG_Wandlampen")
             for m, lo, hi in _parts(BP, ("OG", o))] + _leaf_boxes(BP, "OG", zo)
    for name, (x0, x1, y0, y1), width, wall in (("Saschi", (2.70, 3.40, 3.4, 6.1), 1.80, ("x", 2.712)),
                                                 ("Schlafzimmer", (11.7, 14.4, 5.3, 6.07), 1.80, ("y", 6.058)),
                                                 ("Bichlach", (13.9, 14.58, 10.9, 12.48), 1.40, ("x", 14.573))):
        sch = [(m, lo, hi) for m, lo, hi in _parts(BP, ("OG", "OG_Moebel"))
               if x0 <= lo[0] and hi[0] <= x1 and y0 <= lo[1] and hi[1] <= y1 and lo[2] > zo - 0.1]
        assert {m for m, lo, hi in sch} == {"Innentuer", "Stufe" if wall[0] == "y" else "StufeY", "Eisen"}, name
        lo = [min(p[1][k] for p in sch) for k in range(3)]; hi = [max(p[2][k] for p in sch) for k in range(3)]
        along = 0 if wall[0] == "y" else 1
        assert width <= hi[along] - lo[along] <= width + 0.10, name                  # its width + cornice
        k = 1 - along
        assert min(abs(lo[k] - wall[1]), abs(hi[k] - wall[1])) < 1e-6 and 0.60 <= hi[k] - lo[k] <= 0.65, name
        assert 2.0 <= hi[2] - zo <= 2.10, name
        _clear(sch, walls, name)
    assert not [p for p in part_list(("OG", "OG_Moebel")) if p[0] == "FichteZ" and 2.70 < p[1][0] and p[2][0] < 3.40
                and 3.4 < p[1][1] and p[2][1] < 6.1]                                    # the built-in wardrobe gone


def test_bad_grosseltern_furniture_clear_of_the_walls():
    """#74: the Kommode stood 1.8 cm in the shaft. No Part of the Bad Großeltern's furniture (Schrank, Kommode; since #135 the Schrankwand)
    intersects a wall Part of the EG (1 mm tolerance), in the house as built."""
    def boxes(key):
        g = BP.geo[key]
        return [part_bbox(g, a, n) for a, n in BP.parts[key]]
    walls = boxes(("EG", "EG_Waende"))
    tol, bad_room = 0.001, (0.31, 2.358, 8.656, 12.473)
    mob = [b for b in boxes(("EG", "EG_Moebel")) if bad_room[0] <= b[0][0] and b[1][0] <= bad_room[1]
           and bad_room[2] <= b[0][1] and b[1][1] <= bad_room[3]]
    assert len(mob) >= 20                                                 # the Schrankwand found
    for lo, hi in mob:
        for wlo, whi in walls:
            assert any(hi[k] <= wlo[k] + tol or lo[k] >= whi[k] - tol for k in range(3)), (lo, hi, wlo, whi)


def _hull(pts):
    """Convex hull (counter-clockwise) of 2D points."""
    pts = sorted(set(pts))
    cross = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    out = []
    for seq in (pts, pts[::-1]):
        h = []
        for p in seq:
            while len(h) >= 2 and cross(h[-2], h[-1], p) <= 1e-12:
                h.pop()
            h.append(p)
        out += h[:-1]
    return out


def _overlap_area(a, b):
    """Area of the intersection of two convex counter-clockwise polygons (Sutherland-Hodgman)."""
    poly = a
    for (x1, y1), (x2, y2) in zip(b, b[1:] + b[:1]):
        side = lambda p: (x2 - x1) * (p[1] - y1) - (y2 - y1) * (p[0] - x1)
        new = []
        for p, q in zip(poly, poly[1:] + poly[:1]):
            sp, sq = side(p), side(q)
            if sp >= 0:
                new.append(p)
            if (sp >= 0) != (sq >= 0):
                t = sp / (sp - sq)
                new.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
        poly = new
        if not poly:
            return 0
    return abs(sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(poly, poly[1:] + poly[:1]))) / 2


@pytest.mark.parametrize("obj", ["Verschalung_West", "Verschalung_Ost"])
def test_cladding_trims_with_a_common_face_plane_dont_overlap(obj):
    """#94: the gable window's sill/jamb trims and the OG windows' head/jamb trims lay in one plane (x = -0.045) with
    different rnd and overlapped: z-fighting. No two Parts of the cladding that stand on the same side of the wall,
    share an outer or inner face plane and have different rnd overlap by more than 1 cm2 in that plane."""
    g = BP.geo[("Dach", obj)]
    ps = []
    for first, n in BP.parts[("Dach", obj)]:
        vs = [g["v"][i] for f in g["f"][first:first + n] for i in f]
        ps.append(([min(p[k] for p in vs) for k in range(3)], [max(p[k] for p in vs) for k in range(3)], g["r"][first],
                   _hull([(p[1], p[2]) for p in vs])))
    bad = []
    for i, (lo, hi, r, h) in enumerate(ps):
        for lo2, hi2, r2, h2 in ps[i + 1:]:
            if r == r2 or min(hi[0], hi2[0]) - max(lo[0], lo2[0]) < 1e-6:      # same rnd / only touching in depth
                continue
            if not (abs(lo[0] - lo2[0]) < 1e-6 or abs(hi[0] - hi2[0]) < 1e-6):
                continue
            area = _overlap_area(h, h2) if len(h) > 2 and len(h2) > 2 else 0
            if area > 1e-4:
                bad.append((lo, hi, lo2, hi2, round(area, 4)))
    assert not bad, bad


def test_shutters_stand_in_front_of_the_cladding_and_the_walls():
    """#95: the OG window above the annex built its shutters from the wall face (x 2.37) while the larch boards
    (x 2.329 .. 2.362) are in front of it, so the shutters sat behind the boards. Every shutter Part (EG_Laeden,
    OG_Laeden and their cross boards) lies outside every cladding Part; the shutters themselves also outside every wall Part of their storey (the cross
    boards' inner face sits 12 mm in the wall on every plastered face by design, see build_cross_boards)."""
    def boxes(key):
        return [(lo, hi) for m, lo, hi in _parts(BP, key)]
    fixed = boxes(("Dach", "Verschalung_West")) + boxes(("Dach", "Verschalung_Ost"))
    inside = []
    for c, objs in (("EG", ("EG_Laeden", "Laeden_Querbretter")), ("OG", ("OG_Laeden", "OG_Laeden_Querbretter"))):
        walls = boxes((c, c + "_Waende"))
        for o in objs:
            wl = walls if o.endswith("Laeden") else []
            assert BP.parts.get((c, o)), (c, o)
            for lo, hi in boxes((c, o)):
                for a, b in fixed + wl:
                    if all(lo[k] < b[k] - 1e-6 and hi[k] > a[k] + 1e-6 for k in range(3)):
                        inside.append((o, [round(v, 3) for v in lo], [round(v, 3) for v in hi]))
    assert not inside, inside


def test_slabs_are_one_solid_without_seams():
    """#97: the slabs were boxes butting edge to edge (the FOOT rectangles at y 5.145, the pieces round the
    stairwell); the side faces buried at those seams left a dark hairline in the raster along every ceiling.
    Each slab is now one Part (one closed solid on a shared-vertex grid; before, 2 to 5 boxes),
    its bottom area the footprint minus the stairwell hole."""
    foot = house_core.W_OUT * (house_core.D_OUT - 5.145) + (house_core.W_OUT - 2.358) * 5.145
    hx0, hx1, hy0, hy1 = house_core.STAIR_HOLE
    for key, inset, hole in ((("EG", "EG_Bodenplatte"), 0, False), (("EG", "EG_Boden"), 0.2, False),
                             (("OG", "OG_Decke_EG"), 0, True), (("OG", "OG_Boden"), 0.2, True),
                             (("Dach", "Decke_OG"), 0, False)):
        first, n = BP.parts[key][0]                     # the slab (the Bad's own floor is a later Part of EG_Boden)
        assert all(BP.geo[key]["r"][i] == BP.geo[key]["r"][first] for i in range(first, first + n)), key
        g = BP.geo[key]
        z0 = min(p[2] for f in g["f"][first:first + n] for p in (g["v"][i] for i in f))
        area = 0.0
        for f in g["f"][first:first + n]:
            ps = [g["v"][i] for i in f]
            if all(abs(p[2] - z0) < 1e-9 for p in ps):
                area += abs(sum(ps[k][0] * ps[(k + 1) % len(ps)][1] - ps[(k + 1) % len(ps)][0] * ps[k][1]
                                for k in range(len(ps)))) / 2
        want = foot - (hx1 - hx0) * (hy1 - hy0) if hole else foot
        if not inset:
            assert abs(area - want) < 1e-6, (key, area, want)
        else:
            assert 0 < area < want, key                 # inset by 20 cm


# ---------------------------------------------------------------- sub-model pages vs the house (#99)
def _part_boxes(bp, key):
    g = bp.geo[key]
    out = []
    for first, n in bp.parts[key]:
        pts = [g["v"][i] for f in g["f"][first:first + n] for i in f]
        out.append(tuple((min(p[k] for p in pts), max(p[k] for p in pts)) for k in range(3)))
    return out


def test_submodel_pages_build_the_wandlampen_of_their_room():
    """#99: the Wandlampen of a room are on its sub-model page (same data as the house, shifted by the page's
    origin): the Küche's 6 of the U (#131, 2027-01-02; the Stube wall has no wall there), the Bad's cistern lamp,
    the Gäste-WC's mirror and cistern lamps and the back hall's (#147), the Schrankbett's Yoga lamp. The check is against the house's own lamp lights."""
    import bad, gaeste_wc as g, kueche, schrankbett as sb
    z_og = house_core.Z_OG
    pages = {
        "build_kueche": ((*kueche.KUECHE_AT, 0), (kueche.KUECHE_AT[0], kueche.NORD_END, 0.415, house_core.TROCKENWAND[2]), 0.0, 6),
        "build_bad": ((*bad.BAD_AT, 0), house_core.BAD_EG, 0.0, 3),
        "build_gaeste_wc": ((*g.WC_AT, 0), (g.WI, house_core.CORRIDOR_EG[1][1], g.YS, house_core.CORRIDOR_EG[1][3]), 0.0, 3),   # + the back hall (#147)
        "build_schrankbett": ((*sb.SCHRANKBETT_AT, z_og), (0.31, 2.60, 9.50, 12.485), z_og, 1),
    }
    try:
        for b, (origin, (xa, xb, ya, yb), zlo, n) in pages.items():
            want = sorted(tuple(round(c - o, 3) for c, o in zip(p, origin)) for p in BP.wall_lights
                          if xa < p[0] < xb and ya < p[1] < yb and zlo <= p[2] < zlo + 2.4)
            page = getattr(house_core, b)()
            got = sorted(tuple(round(c, 3) for c in p) for p in page.wall_lights)
            assert len(want) == n, (b, len(want))
            assert got == want, b
    finally:
        house_core.build()


def test_submodel_pages_with_shutters_have_their_cross_boards():
    """#99: the white cross boards across the shutters are on the Regal and Elternbad pages as in the house:
    four boards per shutter (two heights, both faces)."""
    try:
        for b, c in (("build_regal", "Regal"), ("build_elternbad", "Elternbad")):
            bp = getattr(house_core, b)()
            n = len(bp.parts[(c, c + "_Laeden")])
            assert n and len(bp.parts.get((c, c + "_Laeden_Querbretter"), ())) == 4 * n, b
    finally:
        house_core.build()


def test_oven_handle_bar_touches_the_oven_door_and_the_desk_rods_reach_the_legs():
    """#99: the Küche's oven handle bar stood 1.2 cm off the door (no bracket), the desk's drive rods ended
    1 cm short of the legs' housings. #131: the oven is in the tall cabinet S (2026-12-30: on the Flur wall, front at YH, facing south)."""
    import kueche, desk
    try:
        boxes = _part_boxes(BP, ("EG", "EG_Hochschrank_Kueche"))
        zb, yn = kueche.Z_OVEN[1], kueche.YH
        bars = [b for b in boxes if abs(b[2][0] - (zb - 0.14)) < 1e-6 and abs(b[2][1] - (zb - 0.12)) < 1e-6]
        doors = [b for b in boxes if abs(b[2][1] - (zb - 0.09)) < 1e-6 and abs(b[1][0] - yn) < 1e-6]
        assert len(bars) == 1 and doors, (bars, doors)
        assert any(bars[0][1][1] >= d[1][0] - 1e-6 for d in doors)       # reaches the door's front face
        bp = house_core.build_desk()
        rods = [b for b in _part_boxes(bp, ("Desk", "Desk_Moebel")) if abs(b[2][0] + b[2][1] - 1.10) < 1e-6
                and abs(b[1][1] - b[1][0] - 0.02) < 1e-6]
        assert len(rods) == 2
        for b in rods:
            assert b[0][0] <= desk.LEG_X[0] + desk.LEG_T - 0.01 + 1e-6      # into the west leg's housing
            assert b[0][1] >= desk.LEG_X[1] + 0.01 - 1e-6                   # and the east leg's
    finally:
        house_core.build()


def test_stair_has_15_risers_the_top_one_closing_up_to_the_og_floor():
    """#106: the stair built 14 risers; the top tread (z 2.52) was followed by the bare grey OG slab edge."""
    parts = list(part_list(("EG", "EG_Treppe")))
    risers = [p for p in parts if p[0] == "Stufe" and p[2][0] - p[1][0] < 0.03 and p[2][1] - p[1][1] > 0.8]
    assert len(risers) == house_core.ST_N
    top = min(risers, key=lambda p: p[1][0])
    assert abs(top[1][2] - 14 * house_core.ST_RISE) < 1e-6 and abs(top[2][2] - house_core.Z_OG) < 1e-6
    assert abs(top[2][0] - house_core.STAIR_HOLE[0] - 0.02) < 1e-6 and top[1][0] >= house_core.STAIR_HOLE[0]


def test_stair_stringers_end_at_the_og_floor_and_the_wall_side_one_under_the_slab():
    """#107: both stringers were swept 10 cm above the nosing line: 2.80 at the hole edge, 10 cm over the OG
    floor (2.70), and the wall-side one (y 8.45 .. 8.57) ran through the OG slab."""
    str_ = [p for p in part_list(("EG", "EG_Treppe")) if p[0] == "Kiefer"]
    open_side = [p for p in str_ if abs(p[1][1] - house_core.ST_Y0) < 1e-6]
    wall_side = [p for p in str_ if abs(p[1][1] - house_core.ST_Y1) < 1e-6]
    assert len(open_side) == 1 and len(wall_side) == 1
    assert open_side[0][2][2] <= house_core.Z_OG + 1e-3
    slab = [p for p in part_list(("OG", "OG_Decke_EG"))][0]
    assert wall_side[0][2][2] <= slab[1][2] + 1e-9           # ends under the slab (its y strip lies outside the hole)
    assert wall_side[0][1][1] >= house_core.STAIR_HOLE[3] - 1e-9


def _sub_rects():
    """The floor each sub-model page lays (#99): (builder, collection, [rect (x0, x1, y0, y1) in page coordinates], material)."""
    import bad, desk, gaeste_wc as g, gaestebad as gb, kueche, regal, schrankbett as sb
    shift = lambda r, o: (r[0] - o[0], r[1] - o[0], r[2] - o[1], r[3] - o[1])
    hall = house_core.CORRIDOR_EG[1]
    return [
        ("build_ofen", "Ofen", [ofen.ROOM], "Eiche"),
        ("build_desk", "Desk", [desk.ROOM], "Eiche"),
        ("build_kueche", "Kueche", [shift((kueche.KUECHE_AT[0], kueche.NORD_END, kueche.KUECHE_AT[1], house_core.TROCKENWAND[2]),
                                          kueche.KUECHE_AT)], "Eiche"),
        ("build_regal", "Regal", [shift((regal.X0, regal.E, regal.FS, regal.FN), regal.REGAL_AT)], "Eiche"),
        ("build_schrankbett", "Schrankbett", [shift(sb.WAENDE, sb.SCHRANKBETT_AT)], "Eiche"),
        ("build_gaestebad", "Gaestebad", [shift((gb.WI, gb.WO, gb.YS, gb.YN), gb.GAESTEBAD_AT)], "Kalkstein"),
        ("build_gaeste_wc", "GaesteWC", [shift(house_core.GAESTE_WC_EG, g.WC_AT), shift(hall, g.WC_AT)], "Kalkstein"),
    ]


def test_submodel_pages_lay_their_own_floor():
    """#99: every sub-model page has a floor over its room (house_core.room_floor: a dark base and oak planks, or
    limestone slabs in the baths and the Duschbad, as the house's floor_cover() lays them), pieces from the page's
    own random stream (only the joints differ from the house). Every point of the room is under a floor piece."""
    try:
        for b, c, rects, mat in _sub_rects():
            bp = getattr(house_core, b)()
            base = list(_parts(bp, (c, c + "_Boden")))
            cover = list(_parts(bp, (c, c + "_Bodenbelag")))
            assert base and cover and {m for m, _, _ in cover} == {mat}, b
            assert {m for m, _, _ in base} == {"Fuge"}, b
            for x0, x1, y0, y1 in rects:
                for xs, ys in ((x0 + 0.05 + 0.1 * i, y0 + 0.05 + 0.1 * j) for i in range(int((x1 - x0) / 0.1) - 1)
                               for j in range(int((y1 - y0) / 0.1) - 1)):
                    assert any(lo[0] <= xs <= hi[0] and lo[1] <= ys <= hi[1] for _, lo, hi in base), (b, xs, ys)
                assert min(lo[0] for _, lo, _ in base) <= min(r[0] for r in rects) + 1e-6, b
                assert max(hi[1] for _, _, hi in cover) <= max(r[3] for r in rects) + 1e-6, b
                # the slabs/planks cover nearly all of it (joints are 3 and 6 mm)
                area = sum((hi[0] - lo[0]) * (hi[1] - lo[1]) for _, lo, hi in cover
                           if x0 - 1e-6 <= lo[0] and hi[0] <= x1 + 1e-6 and y0 - 1e-6 <= lo[1] and hi[1] <= y1 + 1e-6)
                assert area >= 0.95 * (x1 - x0) * (y1 - y0), (b, area)
    finally:
        house_core.build()


def test_bad_and_gaeste_wc_pages_build_their_four_walls():
    """#99: the Bad and Gäste-WC pages have wall Parts on all four room faces (so Raumbreite/Raumtiefe and the lamps
    sit on real walls): on each face of the room box the Parts of <c>_Waende touching it cover its whole length."""
    import bad, gaeste_wc as g
    rooms = {"build_bad": ("Bad", (0, bad.W, 0, bad.D)),
             "build_gaeste_wc": ("GaesteWC", (0, g.WO - g.WI, 0, g.YN - g.YS))}
    try:
        for b, (c, (x0, x1, y0, y1)) in rooms.items():
            parts = list(_parts(getattr(house_core, b)(), (c, c + "_Waende")))
            for ax, at, side, (a0, a1) in ((0, x0, 1, (y0, y1)), (0, x1, -1, (y0, y1)),
                                           (1, y0, 1, (x0, x1)), (1, y1, -1, (x0, x1))):
                ivs = sorted((lo[1 - ax], hi[1 - ax]) for _, lo, hi in parts
                             if abs((hi if side > 0 else lo)[ax] - at) < 1e-6 and (hi[ax] - lo[ax]) > 0.05)
                reach = a0
                for lo, hi in ivs:
                    if lo <= reach + 1e-6:
                        reach = max(reach, hi)
                assert reach >= a1 - 1e-6, (b, ax, at, ivs)
    finally:
        house_core.build()


def test_gaeste_wc_page_shows_the_back_halls_wandlampe():
    """#147: the Gäste-WC page builds the back hall (floor CORRIDOR_EG[1], its west wall, shoe rack, doors), so it
    shows that hall's Wandlampe too (house: x 0.31, y 7.1655), as many lamps as the house has in room and hall."""
    def spots(rects):
        return [l for l in house_core.WANDLAMPEN_EG
                if any(r[0] < l[0] + 0.05 * l[2] < r[1] and r[2] < l[1] + 0.05 * l[3] < r[3] for r in rects)]
    want = spots((house_core.GAESTE_WC_EG, house_core.CORRIDOR_EG[1]))
    assert any(abs(l[1] - 7.1655) < 1e-6 for l in want)
    sub = house_core.build_gaeste_wc()
    house_core.build()                                                     # restore the registries
    assert len(sub.wall_lights) == len(want)


# ---------------------------------------------------------------- layers and drains (#148)
def test_drains_one_per_fixture_each_inside_its_room_at_its_storey():
    """DRAINS (like FIRES): a point per toilet, bidet, basin (taps=2 is still one bowl), shower, tub, Briol sink,
    kitchen sink and the washer. Not geometry: no rnd drawn, nothing on the plan sheets."""
    kinds = sorted(d["kind"] for d in BP.drains)
    assert kinds == sorted(["wc"] * 5 + ["bidet"] + ["waschbecken"] * 5 + ["dusche"] * 5 + ["wanne", "briol", "spuele", "waschmaschine"])
    eg = [d for d in BP.drains if d["level"] == "EG"]
    assert sorted(d["kind"] for d in eg) == sorted(["wc", "wc", "dusche", "dusche", "waschbecken", "waschbecken", "spuele"])
    for d in BP.drains:
        x, y, z = d["at"]
        zf = house_core.Z_OG if d["level"] == "OG" else 0.0
        assert 0.0 < x < house_core.W_OUT and 0.0 < y < house_core.D_OUT
        assert zf < z < zf + 1.0, d            # bowl bottom / floor drain: under a metre above its floor
    assert len({tuple(d["at"]) for d in BP.drains}) == len(BP.drains)


def test_drains_are_not_geometry_and_leave_the_random_stream_alone():
    assert all("Drain" not in n for _, n in BP.geo)
    assert house_core.build().drains == BP.drains          # deterministic
    for build in (house_core.build_bad, house_core.build_gaestebad):
        build()
    assert house_core.build().drains == BP.drains          # the sub-models' builds leave nothing behind


def test_layers_every_object_one_layer_moebel_is_the_furniture_set():
    assert set(BP.layers) == {n for _, n in BP.geo}
    assert {n for n, layer in BP.layers.items() if layer == "moebel"} == BP.furniture
    assert set(BP.layers.values()) <= {"haus", "einbauten", "moebel", None}
    for n in ("EG_Sanitaer", "OG_Sanitaer", "EG_Kueche", "EG_Haube", "EG_Herd", "EG_Garderobe", "EG_Speis", "OG_Wandlampen"):
        assert BP.layers[n] == "einbauten", n
    for n in ("EG_Waende", "Dach", "EG_Haustuer", "EG_Treppe", "OG_Boden"):
        assert BP.layers[n] == "haus", n
    assert BP.layers["Gelaende"] is None and BP.layers["Terrasse"] is None   # the surroundings: outside the layers


def test_every_layer_of_layer_of_is_a_LAYERS_key():
    """#148: the viewer's menu is built from LAYERS; every layer an object can get is in it (None = outside the layers)."""
    keys = [l["key"] for l in house_core.LAYERS]
    assert keys == ["haus", "einbauten", "moebel", "wasser"] and len(set(keys)) == 4
    assert set(BP.layers.values()) - {None} <= set(keys)
    for l in house_core.LAYERS:
        assert l["default"] in ("aus", *l["looks"]) and l["title"]
    assert BP.layer_list == house_core.LAYERS


SUBMODELS = ("ofen", "desk", "bad", "kueche", "gaeste_wc", "regal", "schrankbett", "gaestebad", "elternbad")


@pytest.mark.parametrize("page", SUBMODELS)
def test_submodel_loose_furniture_is_on_the_moebel_layer(page):
    """#148: a sub-model's Blueprint.furniture (what its cutaway leaves alone: the pieces it names, desk none) is a subset of its
    Möbel layer, which sub_layers() fills from the global FURNITURE (house counterparts) and is wider by design (Desk_*, *_Spiegel)."""
    bp = getattr(house_core, "build_" + page)()
    assert bp.furniture <= {n for n, layer in bp.layers.items() if layer == "moebel"}


@pytest.mark.parametrize("page", SUBMODELS)
def test_submodel_layers_are_the_layers_present_in_menu_order(page):
    """#148 (owner 2026-12-04): a sub-model page gets the same Ebenen menu as the house: its Blueprint lists the layers its
    objects have (in LAYERS order, Wasser only with drains), every object has one, every layer Skizze (the old wire look)
    except Wasser Aus."""
    bp = getattr(house_core, "build_" + page)()
    assert set(bp.layers) == {n for _, n in bp.geo}
    present = {l for l in bp.layers.values() if l} | ({"wasser"} if bp.drains else set())
    keys = [l["key"] for l in bp.layer_list]
    assert keys == [l["key"] for l in house_core.LAYERS if l["key"] in present] and keys
    assert {l["key"]: l["default"] for l in bp.layer_list} == {k: "aus" if k == "wasser" else "skizze" for k in keys}
    for l in bp.layer_list:
        assert l["looks"] == next(x for x in house_core.LAYERS if x["key"] == l["key"])["looks"] and l["title"]


def test_submodel_layer_examples():
    """The objects of a sub-model fall into the same layers as their house counterparts."""
    def layers(page):
        return getattr(house_core, "build_" + page)().layers
    assert layers("desk")["Desk_Schreibtisch"] == layers("desk")["Desk_Moebel"] == "moebel"
    assert layers("desk")["Desk_Boden"] == "haus"
    bad = layers("bad")
    assert bad["Bad_Sanitaer"] == bad["Bad_Wandlampen"] == "einbauten"
    assert bad["Bad_Waende"] == "haus" and bad["Bad_Moebel"] == bad["Bad_Spiegel"] == "moebel"
    assert layers("schrankbett")["Schrankbett_Klappbett"] == "moebel"
    assert layers("ofen")["Ofen_Koerper"] == "einbauten"
    assert layers("ofen")["Ofen_Boden"] == layers("ofen")["Ofen_Bodenbelag"] == "haus"          # #176: the page floor is Haus
    assert [l["key"] for l in house_core.build_ofen().layer_list] == ["haus", "einbauten"]
    assert layers("gaeste_wc")["GaesteWC_Schuhregal"] == "moebel"
    assert [l["key"] for l in house_core.build_bad().layer_list] == ["haus", "einbauten", "moebel", "wasser"]
    assert [l["key"] for l in house_core.build_desk().layer_list] == ["haus", "moebel"]          # no fixtures, no drains


@pytest.mark.parametrize("page", ["", "bad", "kueche", "gaeste_wc", "gaestebad", "elternbad"])
def test_drains_sit_at_their_fixture(page):
    """Issue #175: every drain of the house and of a sub-model page lies at its fixture (within 0.5 m of a fixture's
    vertex; floors, walls and ceilings don't count), in the page's own coordinates."""
    bp = getattr(house_core, "build_" + page if page else "build")()
    assert bp.drains
    for d in bp.drains:
        near = min(math.dist(d["at"], v) for (_, o), g in bp.geo.items()
                   if not any(w in o for w in ("Boden", "Waende", "Decke")) for v in g["v"])
        assert near < 0.5, (page, d)


def test_submodel_floors_run_through_the_door_openings():
    """Issue #152: on a sub-model page the floor also covers every door opening of its walls (a threshold as wide as the
    opening and as deep as the wall, ending at the wall's outer face), at the height of the room's floor, exactly one
    floor piece on top at each point (no overlap, no step)."""
    import bad, gaeste_wc, gaestebad, elternbad, regal
    gwc = lambda x: x - gaeste_wc.WC_AT[0]
    ey, ex = elternbad.ELTERNBAD_AT[1], elternbad.WO - elternbad.WI
    gy = gaestebad.GAESTEBAD_AT[1]
    mid = lambda a, b: (a + b) / 2
    # page: (builder, collection, [(room-side point, [points across the opening, wall face to wall face])])
    cases = [
        (house_core.build_gaeste_wc, "GaesteWC",
         [((mid(gwc(gaeste_wc.DA), gwc(gaeste_wc.DB)), gaeste_wc.YN - gaeste_wc.WC_AT[1] - 0.05),
           [(mid(gwc(gaeste_wc.DA), gwc(gaeste_wc.DB)), y) for y in (gaeste_wc.YN - gaeste_wc.WC_AT[1] + 0.01,
                                                                    mid(gaeste_wc.YN, gaeste_wc.YF) - gaeste_wc.WC_AT[1],
                                                                    gaeste_wc.YF - gaeste_wc.WC_AT[1] - 0.01)]),
          ((0.05, 7.89 - gaeste_wc.WC_AT[1]), [(x, 7.89 - gaeste_wc.WC_AT[1]) for x in (-0.01, -0.15, -0.29)])]),   # back door, west wall
        (house_core.build_bad, "Bad",
         [((bad.W - 0.05, mid(bad.NICHE, bad.D)), [(bad.W + 0.01, mid(bad.NICHE, bad.D)), (bad.W + 0.15, mid(bad.NICHE, bad.D)),
                                                    (bad.W + 0.29, mid(bad.NICHE, bad.D))])]),
        (house_core.build_gaestebad, "Gaestebad",
         [((gaestebad.WO - gaestebad.WI - 0.05, mid(*gaestebad.TUER) - gy),
           [(gaestebad.WO - gaestebad.WI + d, mid(*gaestebad.TUER) - gy) for d in (0.01, 0.07, 0.13)])]),
        (house_core.build_elternbad, "Elternbad",
         [((ex - 0.05, mid(*elternbad.TUER) - ey), [(ex + d, mid(*elternbad.TUER) - ey) for d in (0.01, 0.065, 0.12)])]),
        (house_core.build_regal, "Regal",
         [((mid(regal.TUER[0], regal.TUER[1]) - regal.REGAL_AT[0], 0.05),
           [(mid(regal.TUER[0], regal.TUER[1]) - regal.REGAL_AT[0], y) for y in (-0.01, -0.15, -0.29)])]),
    ]
    for build, c, doors in cases:
        bp = build()
        floor = [p for n in bp.geo if n[0] == c and n[1].startswith(c + "_Bod") or n == (c, c + "_Schwelle")
                 for p in _parts(bp, n)]
        at = lambda x, y: [hi[2] for m, lo, hi in floor if lo[0] < x < hi[0] and lo[1] < y < hi[1]]
        top = lambda p: max(max(at(p[0] + a, p[1] + b), default=0.0) for a in (-0.01, 0, 0.01) for b in (-0.01, 0, 0.01))
        for room_pt, pts in doors:
            for x, y in [room_pt] + pts:
                assert at(x, y), (c, x, y)                                         # a floor (at least the dark base)
                assert len([t for t in at(x, y) if t > 0.0021]) <= 1, (c, x, y)   # nothing on top of another
            assert top(room_pt) > 0.01
            assert all(top(p) == top(room_pt) for p in pts), (c, [top(p) for p in pts], top(room_pt))   # no step
    house_core.build()                                                     # restore the registries


def test_desk_dimension_lines_clear_the_chair():
    """Issue #168: no dimension line of the desk page runs through the chair (its footprint, x/y)."""
    bp = house_core.build_desk()
    g = bp.geo[("Desk", "Desk_Holzstuhl")]
    lo = [min(v[k] for v in g["v"]) for k in range(2)]
    hi = [max(v[k] for v in g["v"]) for k in range(2)]
    house_core.build()                                                     # restore the registries
    for a, b, text in bp.dims:
        hits = [t for t in (i / 50 for i in range(51))
                if all(lo[k] < a[k] + (b[k] - a[k]) * t < hi[k] for k in range(2))]
        assert not hits, text


def test_bad_sliding_doors_to_the_bedroom():
    """Issue #135, variant B: the opening between the Bad Grosseltern and the bedroom (east wall, from the end of the WC
    zone y 10.076 to the shaft block y 12.12) gets two glass sliding leaves on the Bad's side, each on its own rail at its
    own depth (east faces 2.5 and 9 cm off the wall face, 4 cm thick, the inner one's pull plate 5 mm clear of the WC tiles;
    the leaves and their pulls clear of each other parked, closed and while either rolls past the other). Closed they
    span 10.076 .. 12.12 with 4 cm overlap; built open both stand stacked south (north edge 10.08) in front of the WC
    zone. Two objects of their own (house EG_Schiebetuer_1 / _2, page Bad_Schiebetuer_1 / _2) with a SLIDE, in LEAVES and
    SLIDING, no swing; clear of fixtures, tiles, walls and the shaft open and closed."""
    names = ("EG_Schiebetuer_1", "EG_Schiebetuer_2")
    assert {n for n in BP.slide if n.startswith("EG")} == set(names)
    leaves = {}
    for k, n in enumerate(names):
        by = BP.slide[n]
        assert by[0] == 0.0 and by[2] == 0.0 and by[1] > 0
        leaf = list(_parts(BP, ("EG", n)))
        assert leaf and {m for m, lo, hi in leaf} >= {"Innentuer", "Milchglas", "Eisen", "Metall"}
        lo = [min(l[1][i] for l in leaf) for i in range(3)]; hi = [max(l[2][i] for l in leaf) for i in range(3)]
        assert abs(hi[1] - 10.08) < 1e-6 and 2.2 < lo[0] and hi[0] < 2.358 - 0.005     # open: stacked south, 4 cm thick
        assert 0.02 < lo[2] < 0.04 and 2.05 < hi[2] < 2.14
        leaves[n] = (leaf, by)
    (l1, b1), (l2, b2) = leaves[names[0]], leaves[names[1]]
    ext = lambda leaf: [(min(l[1][i] for l in leaf if l[0] == "Innentuer"), max(l[2][i] for l in leaf if l[0] == "Innentuer")) for i in range(3)]
    e1, e2 = ext(l1), ext(l2)
    assert e1[0][0] > e2[0][1] and abs((e1[0][1] - 2.358) + 0.025) < 1e-6 and abs((e2[0][1] - 2.358) + 0.09) < 1e-6   # two depths
    w = e1[1][1] - e1[1][0]
    assert abs(w - (12.12 - 10.076 + 0.04) / 2) < 1e-6 and abs((e2[1][1] - e2[1][0]) - w) < 1e-6
    c1 = (e1[1][0] + b1[1], e1[1][1] + b1[1]); c2 = (e2[1][0] + b2[1], e2[1][1] + b2[1])        # closed
    assert abs(c1[0] - 10.076) < 1e-6 and abs(c2[1] - 12.12) < 1e-6 and abs((c1[1] - c2[0]) - 0.04) < 1e-6
    closed = lambda leaf, by: [(m, (a[0], a[1] + by[1], a[2]), (b[0], b[1] + by[1], b[2])) for m, a, b in leaf]
    # records: LEAVES, SLIDING, no hinged door
    assert len([1 for c, l in house_core.LEAVES if c == "EG" and 2.2 < l[0][0] < 2.36 and l[1][1] - l[0][1] == pytest.approx(w)]) == 2
    sl = [s for s in BP.sliding if s["c"] == "EG"]
    assert len(sl) == 2 and all(s["by"][0] == 0.0 and s["by"][1] > 1.0 for s in sl)
    assert not [d for d in BP.doors if d["c"] == "EG" and abs(d["hinge"][0] - 2.358) < 0.05 and 10.0 < d["hinge"][1] < 12.4]
    # clear in both positions: fixtures, tiles, walls (the shaft block 2.04 .. 2.358 x 12.12 ..), the Schrankwand
    room = lambda a, b: a[0] > 0.3 and b[0] < 2.36 and a[1] > 8.6 and b[1] < 12.5 and a[2] > -1e-6
    fix = [(a, b) for o in ("Sanitaer", "Fliesen", "Spiegel", "Wandlampen", "Moebel", "Waende") for m, a, b in _parts(BP, ("EG", "EG_" + o)) if room(a, b)]
    shaft = [((2.04, 12.12, 0.0), (2.358, 12.471, 2.4))]
    east = [((2.358, 8.5, 0.0), (2.7, 12.5, 2.4))]
    for n, (leaf, by) in leaves.items():
        for state, parts in (("open", leaf), ("closed", closed(leaf, by))):
            _clear([p for p in parts if p[0] != "Metall"], fix + shaft + east, n + " " + state)
    tiles = [a for m, a, b in _parts(BP, ("EG", "EG_Fliesen")) if a[0] > 2.3 and a[1] < 10.1 and a[1] > 8.7]
    assert tiles and min(a[0] for a in tiles) - max(l[2][0] for l in l1 if l[0] != "Metall") >= 0.005    # 5 mm off the tiles,
    # the pull plate included
    # leaf vs leaf: both parked, both closed, and each rolling its whole way past the other parked or closed one
    cut = lambda a, b: all(min(a[1][i], b[1][i]) - max(a[0][i], b[0][i]) > 1e-9 for i in range(3))
    sweep = lambda leaf, by: [(m, a, (b[0], b[1] + by[1], b[2])) for m, a, b in leaf]
    for p1, p2, what in ((l1, l2, "parked"), (closed(l1, b1), closed(l2, b2), "closed"), (l1, sweep(l2, b2), "2 rolls"),
                         (sweep(l1, b1), l2, "1 rolls"), (closed(l1, b1), sweep(l2, b2), "2 rolls, 1 closed"),
                         (sweep(l1, b1), closed(l2, b2), "1 rolls, 2 closed")):
        hits = [(m, n) for m, *a in p1 for n, *b in p2 if cut(a, b)]
        assert not hits, (what, hits[:3])
    # the sub-model page: the same two leaves
    sub = house_core.build_bad()
    house_core.build()                                                                              # restore the registries
    assert set(sub.slide) == {"Bad_Schiebetuer_1", "Bad_Schiebetuer_2"}
    assert [sub.slide[f"Bad_Schiebetuer_{k}"] for k in (1, 2)] == [BP.slide[n] for n in names]
    assert not [d for d in (sub.doors or []) if d["c"] == "Bad"]                                     # no swing symbol
