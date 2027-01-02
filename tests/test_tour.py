"""tour.py: the walkthrough route, baked to smoothed camera keys for the film and the viewer.

tests/golden/tour.json holds the keys film.py produced before the route moved to tour.py
(count, sha1 over the keys at 6 decimals, first and last key). After a deliberate route change:
    UPDATE_TOUR_GOLDEN=1 python3 -m pytest -q tests/test_tour.py
"""
import hashlib, json, math, os, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "code"))
import tour  # noqa: E402

KEYS = tour.build_tour()
SHA = hashlib.sha1(";".join(",".join(f"{v:.6f}" for v in k) for k in KEYS).encode()).hexdigest()
PATH = ROOT / "tests" / "golden" / "tour.json"
if os.environ.get("UPDATE_TOUR_GOLDEN"):
    PATH.write_text(json.dumps({"n": len(KEYS), "sha1_6dp": SHA, "first": list(KEYS[0]),
                                "last": list(KEYS[-1]), "fps": tour.FPS}, indent=1) + "\n")
GOLDEN = json.loads(PATH.read_text())


def test_build_tour_reproduces_the_film_keys():
    assert len(KEYS) == GOLDEN["n"] and tour.FPS == GOLDEN["fps"]
    assert list(KEYS[0]) == GOLDEN["first"] and list(KEYS[-1]) == GOLDEN["last"]
    assert SHA == GOLDEN["sha1_6dp"]


def test_keys_are_six_numbers():
    assert all(len(k) == 6 for k in KEYS)


def test_route_ends_where_it_starts():
    """Closed route: the viewer loops it without a jump (same pose at the seam; the route ends
    with a pause, so the orbit starts from rest, but no step at the seam exceeds the orbit's)."""
    a, b = KEYS[0], KEYS[-1]
    assert math.dist(a[:3], b[:3]) < 1e-6 and abs(a[4] - b[4]) < 1e-9 and abs(a[5] - b[5]) < 1e-9
    assert abs(math.remainder(b[3] - a[3], 2 * math.pi)) < 1e-9
    cruise = math.dist(KEYS[51][:3], KEYS[50][:3])                  # orbit at full speed
    seam = (math.dist(KEYS[1][:3], KEYS[0][:3]), math.dist(KEYS[-1][:3], KEYS[-2][:3]))
    assert max(seam) <= 1.05 * cruise


def test_route_looks_into_the_grosseltern_bad_and_wc():
    """Request 2026-11-08: the Rundgang steps into the Bad Großeltern (code/bad.py) and looks at its north wall (since
    #135 the Schrankwand, the west window) and into the shower and WC area in the south (WC at x 1.784 on the south wall,
    open to the room since #135), pausing at each and looking down at the toilet; it looks from the room, north of the
    old front wall's line, clear of the walls (clearance: test_routes_clear_the_speis_and_essen_furniture)."""
    def looking_at(k, tx, ty, tol=12):
        a = math.degrees(math.atan2(ty - k[1], tx - k[0]) - k[3])
        return abs((a + 180) % 360 - 180) < tol
    bad = [k for k in KEYS if 0.31 < k[0] < 2.358 and 10.1 < k[1] < 12.47 and k[2] < 2]
    north = [k for k in bad if looking_at(k, 0.5, 12.2)]
    wc = [k for k in bad if looking_at(k, 1.784, 9.0)]
    assert len(north) >= tour.PAUSE * tour.FPS and len(wc) >= tour.PAUSE * tour.FPS
    assert all(0.31 + 0.25 < k[0] < 2.358 - 0.25 and k[1] > 10.076 for k in wc)   # in the room, off its walls
    assert min(k[4] for k in wc) < -0.3                                   # looks down at the toilet


def test_route_does_not_spin_round_in_the_grosseltern_bad():
    """Request 2026-12-30: between the look at the Schrankwand and the one at the WC the head turns once, the shorter
    way, not a full circle on the spot."""
    def looking_at(k, tx, ty, tol=12):
        a = math.degrees(math.atan2(ty - k[1], tx - k[0]) - k[3])
        return abs((a + 180) % 360 - 180) < tol
    bad = [k for k in KEYS if 0.31 < k[0] < 2.358 and 10.1 < k[1] < 12.47 and k[2] < 2]
    i = max(i for i, k in enumerate(bad) if looking_at(k, 0.5, 12.2, 1) and math.dist(k[:2], (1.6, 11.2)) < 0.05)
    j = max(j for j, k in enumerate(bad) if looking_at(k, 1.78, 8.9, 1))
    assert i < j
    assert math.degrees(sum(abs(b[3] - a[3]) for a, b in zip(bad[i:j], bad[i + 1:j + 1]))) < 180


def test_route_walks_into_the_elternbad_and_back_out():
    """Issue #3 (request 2026-11-13): the door of the Bad Nadine & Till moved to the south end of its east wall
    (y 0.65 .. 1.58, wall x 8.59 .. 8.72). Issue #33: two showers on a strip 90 deep along the back (west) wall,
    glass at x 6.49 with the 60 passage in the middle. The Rundgang walks in through the door to the glass, looking
    through it at the back wall, turns right (past toilet and basin in the north) until its back is to the
    glass, and walks straight out. 2026-12-30 (the user): on the way round it looks down, so the bidet beside the toilet is in the
    picture, and waits there instead of at the door."""
    def looking_at(k, tx, ty, tol=12):
        a = math.degrees(math.atan2(ty - k[1], tx - k[0]) - k[3])
        return abs((a + 180) % 360 - 180) < tol
    og = [(i, k) for i, k in enumerate(KEYS) if k[2] > house_core.Z_OG]
    bad = [(i, k) for i, k in og if 5.59 < k[0] < 8.59 and 0.40 < k[1] < 2.62]
    back = [(i, k) for i, k in bad if k[0] < 7.0]                         # at the glass
    assert back and min(k[0] for i, k in back) > 6.49 + 0.25
    i0, i1 = back[0][0], back[-1][0]
    assert looking_at(back[0][1], 5.0, back[0][1][1])                      # arrives facing the back wall
    east = [k for i, k in back if looking_at(k, 9.0, k[1], 3)]
    assert east                                                           # back to the glass
    import elternbad as e
    bidet = (e.BIX, e.YN - 0.35, house_core.Z_OG + 0.30)
    def off(k):                                                           # the bidet's angles off the view's axis
        d = math.hypot(bidet[0] - k[0], bidet[1] - k[1])
        return (abs(math.remainder(math.atan2(bidet[1] - k[1], bidet[0] - k[0]) - k[3], 2 * math.pi)),
                abs(math.atan2(bidet[2] - k[2], d) - k[4]))
    assert sum(max(off(k)) < math.radians(15) for i, k in back) >= tour.PAUSE * tour.FPS                # waiting there
    assert [k for i, k in back if looking_at(k, k[0], 3.0)]               # turned right: via the north
    assert not [k for i, k in back if looking_at(k, k[0], 0.0)]           # not via the window (south)
    door = lambda k: 8.5 < k[0] < 9.0 and 0.75 < k[1] < 1.5
    assert [k for i, k in og if i < i0 and door(k) and looking_at(k, 5.0, k[1], 20)]     # in through the door
    assert [k for i, k in og if i > i1 and door(k) and looking_at(k, 10.0, k[1], 20)]    # straight out again
    assert not [k for i, k in og if 8.72 < k[0] < 9.0 and 1.7 < k[1] < 2.6]             # old door


def test_routes_and_spots_clear_the_elternbad():
    """Issue #33: every camera key of every route and every Standpunkt keeps 0.25 m from the Parts the Bad Nadine &
    Till brings (glass, heads, toilet, basin, mirror, tiles, limestone, lamps; code/elternbad.py)."""
    bp = house_core.build()
    boxes = []
    for o in ("Sanitaer", "Fliesen", "Spiegel", "Wandlampen"):
        g = bp.geo[("OG", "OG_" + o)]
        for first, n in bp.parts[("OG", "OG_" + o)]:
            vs = [g["v"][i] for f in g["f"][first:first + n] for i in f]
            lo, hi = [min(p[k] for p in vs) for k in range(3)], [max(p[k] for p in vs) for k in range(3)]
            if 5.58 < lo[0] and hi[0] < 8.6 and 0.38 < lo[1] and hi[1] < 2.64:
                boxes.append((lo, hi))
    assert len(boxes) > 100
    gap = lambda p: min(math.dist(p, [min(max(p[k], lo[k]), hi[k]) for k in range(3)]) for lo, hi in boxes)
    for name, route in tour.ROUTES:
        for f in tour.build_tour(route):
            assert gap(f[:3]) >= 0.25, (name, f[:3])
    for s in tour.SPOTS:
        assert gap(s[3]) >= 0.25, s[0]



def test_routes_and_spots_clear_the_gaestebad():
    """Issue #32: every camera key of every route and every Standpunkt keeps 0.25 m from the Parts the Gästebad
    brings (shower, glass, tub, toilet, basin, mirror, tiles, limestone, lamps; code/gaestebad.py)."""
    bp = house_core.build()
    boxes = []
    for o in ("Sanitaer", "Fliesen", "Spiegel", "Wandlampen", "Waende"):
        g = bp.geo[("OG", "OG_" + o)]
        for first, n in bp.parts[("OG", "OG_" + o)]:
            vs = [g["v"][i] for f in g["f"][first:first + n] for i in f]
            lo, hi = [min(p[k] for p in vs) for k in range(3)], [max(p[k] for p in vs) for k in range(3)]
            if 0.30 < lo[0] and hi[0] < 2.575 and 5.44 < lo[1] and hi[1] < 8.575 and (o != "Waende" or hi[0] - lo[0] < 0.2):
                boxes.append((lo, hi))
    assert len(boxes) > 100 and any(lo[1] > 6.85 and hi[0] < 1.12 and hi[2] > house_core.Z_OG + 0.7
                                    for lo, hi in boxes)                     # the tub is among them
    gap = lambda p: min(math.dist(p, [min(max(p[k], lo[k]), hi[k]) for k in range(3)]) for lo, hi in boxes)
    for name, route in tour.ROUTES:
        for f in tour.build_tour(route):
            assert gap(f[:3]) >= 0.25, (name, f[:3])
    for s in tour.SPOTS:
        assert gap(s[3]) >= 0.25, s[0]

def test_routes_and_spots_clear_the_waschkueche():
    """Issue #29: every camera key of every route and every Standpunkt keeps 0.25 m from the Parts the Waschküche's
    shower cabin and basin bring (glass, rails, grips, head, limestone, basin, tiles, mirror, its lamp) and from
    the washer tower (#136: now in the NW corner)."""
    bp = house_core.build()
    boxes = []
    for o in ("Sanitaer", "Fliesen", "Spiegel", "Wandlampen", "Moebel"):
        g = bp.geo[("OG", "OG_" + o)]
        for first, n in bp.parts[("OG", "OG_" + o)]:
            vs = [g["v"][i] for f in g["f"][first:first + n] for i in f]
            lo, hi = [min(p[k] for p in vs) for k in range(3)], [max(p[k] for p in vs) for k in range(3)]
            if 5.58 < lo[0] and hi[0] < 8.6 and 2.8 < lo[1] and hi[1] < 6.06 and (o != "Moebel" or g["m"][first] == "Emaille"):
                boxes.append((lo, hi))
    assert len(boxes) > 100 and any(lo[0] < 6.0 for lo, hi in boxes) and any(lo[0] > 8.0 for lo, hi in boxes)   # cabin, basin
    gap = lambda p: min(math.dist(p, [min(max(p[k], lo[k]), hi[k]) for k in range(3)]) for lo, hi in boxes)
    for name, route in tour.ROUTES:
        for f in tour.build_tour(route):
            assert gap(f[:3]) >= 0.25, (name, f[:3])
    for s in tour.SPOTS:
        assert gap(s[3]) >= 0.25, s[0]


def test_routes_and_spots_clear_the_flur_bauernschrank():
    """Request 2026-11-25: every camera key of every route and every Standpunkt keeps 0.25 m from the OG Flur's
    Bauernschrank, on the wall between the doors to Saschi and Waschküche (where the Waschtisch stood, #40)."""
    bp = house_core.build()
    g, boxes = bp.geo[("OG", "OG_Moebel")], []
    for first, n in bp.parts[("OG", "OG_Moebel")]:
        vs = [g["v"][i] for f in g["f"][first:first + n] for i in f]
        lo, hi = [min(p[k] for p in vs) for k in range(3)], [max(p[k] for p in vs) for k in range(3)]
        if 4.87 < lo[0] and hi[0] < 7.15 and 6.35 <= lo[1] and hi[1] < 7.0:
            boxes.append((lo, hi))
    assert len(boxes) > 20 and max(hi[2] for lo, hi in boxes) > house_core.Z_OG + 2.0   # the Schrank is among them
    gap = lambda p: min(math.dist(p, [min(max(p[k], lo[k]), hi[k]) for k in range(3)]) for lo, hi in boxes)
    for name, route in tour.ROUTES:
        for f in tour.build_tour(route):
            assert gap(f[:3]) >= 0.25, (name, f[:3])
    for s in tour.SPOTS:
        assert gap(s[3]) >= 0.25, s[0]


def test_routes_and_spots_clear_the_oberlicht():
    """Issue #30: every camera key of every route and every Standpunkt keeps 0.25 m from the glazing in the top
    metre of the Bad / Waschküche partition (frame, beads, glass; code/elternbad.py)."""
    bp = house_core.build()
    key = ("OG", "OG_Innentueren")
    g, boxes = bp.geo[key], []
    for first, n in bp.parts[key]:
        vs = [g["v"][i] for f in g["f"][first:first + n] for i in f]
        lo, hi = [min(p[k] for p in vs) for k in range(3)], [max(p[k] for p in vs) for k in range(3)]
        if 5.59 <= lo[0] and hi[0] <= 8.59 and 2.619 < lo[1] and hi[1] < 2.791:
            boxes.append((lo, hi))
    assert len(boxes) > 10
    gap = lambda p: min(math.dist(p, [min(max(p[k], lo[k]), hi[k]) for k in range(3)]) for lo, hi in boxes)
    for name, route in tour.ROUTES:
        for f in tour.build_tour(route):
            assert gap(f[:3]) >= 0.25, (name, f[:3])
    for s in tour.SPOTS:
        assert gap(s[3]) >= 0.25, s[0]


def test_routes_and_spots_clear_the_kueche():
    """Issue #26, #65: every camera key of every route and every Standpunkt keeps 0.25 m from the Küche's cabinets (the
    L in the Essen's SW corner) and the Besenschrank; nothing of the Küche reaches over the worktops."""
    bp = house_core.build()
    boxes = []
    for o in ("Kueche", "Moebel"):
        g = bp.geo[("EG", "EG_" + o)]
        for first, n in bp.parts[("EG", "EG_" + o)]:
            vs = [g["v"][i] for f in g["f"][first:first + n] for i in f]
            lo, hi = [min(p[k] for p in vs) for k in range(3)], [max(p[k] for p in vs) for k in range(3)]
            if o == "Kueche" or 5.4 < lo[0] and hi[0] < 6.1 and 5.2 < lo[1] and hi[1] < 5.85:   # the Besenschrank
                boxes.append((lo, hi))
    assert len(boxes) > 10
    gap = lambda p: min(math.dist(p, [min(max(p[k], lo[k]), hi[k]) for k in range(3)]) for lo, hi in boxes)
    for name, route in tour.ROUTES:
        for f in tour.build_tour(route):
            assert gap(f[:3]) >= 0.25, (name, f[:3])
    for s in tour.SPOTS:
        assert gap(s[3]) >= 0.25, s[0]


# ---------------------------------------------------------------- routes and Standpunkte (viewer)
import house_core  # noqa: E402

ENTRIES = {"haus", "eg", "og"}
ROUTES_PATH = ROOT / "tests" / "golden" / "routes.json"


def inside(p):
    return 0 < p[0] < house_core.W_OUT and 0 < p[1] < house_core.D_OUT


def test_waschkueche_spot_sees_the_cupboard_and_the_tower():
    """#136 (the washer tower stands in the NW corner behind the door, the cupboard south of it on the west wall):
    the Waschküche Standpunkt looks across the room so that the tower's front (east face) and the cupboard's north
    end both lie inside the spot's horizontal field of view (16:9)."""
    name, _, _, cam, at, fov = next(s for s in tour.SPOTS if s[0] == "Waschküche")
    half = math.atan(math.tan(math.radians(fov) / 2) * 16 / 9)
    view = math.atan2(at[1] - cam[1], at[0] - cam[0])
    for x, y in ((6.21, 5.44), (6.21, 6.058), (6.19, 4.781), (6.19, 3.612)):    # tower front corners, cupboard front ends
        d = (math.atan2(y - cam[1], x - cam[0]) - view + math.pi) % (2 * math.pi) - math.pi
        assert abs(d) < half, (x, y, math.degrees(d))


def test_the_first_route_is_the_films():
    assert tour.ROUTES[0] == ("Um und durch das Haus", tour.ROUTE)
    assert tour.build_tour(tour.ROUTE) == KEYS


def test_every_route_is_closed():
    """Every route ends at its start pose, so the viewer's Endlos loops it without a jump."""
    assert len(tour.ROUTES) >= 2 and len({n for n, _ in tour.ROUTES}) == len(tour.ROUTES)
    for name, route in tour.ROUTES:
        k = tour.build_tour(route)
        a, b = k[0], k[-1]
        assert math.dist(a[:3], b[:3]) < 1e-6, name
        assert abs(math.remainder(b[3] - a[3], 2 * math.pi)) < 1e-9 and abs(a[4] - b[4]) < 1e-9, name


def test_stube_kueche_walks_through_both_rooms_in_the_eg():
    k = tour.build_tour(dict(tour.ROUTES)["Durch die Stube & Küche"])
    assert all(inside(f) and abs(f[2] - tour.EYE) < 1e-9 for f in k)        # indoors, EG eye height
    rooms = {n: (x, y) for n, _, x, y, _ in house_core.ROOM_NAMES}
    for room in ("Stube", "Küche"):
        assert min(math.dist(f[:2], rooms[room]) for f in k) < 1.5, room


def test_extra_routes_match_their_golden():
    got = {}
    for name, route in tour.ROUTES[1:]:
        k = tour.build_tour(route)
        got[name] = {"n": len(k), "sha1_6dp": hashlib.sha1(";".join(",".join(f"{v:.6f}" for v in f) for f in k).encode()).hexdigest()}
    if os.environ.get("UPDATE_TOUR_GOLDEN"):
        ROUTES_PATH.write_text(json.dumps(got, indent=1, ensure_ascii=False) + "\n")
    assert got == json.loads(ROUTES_PATH.read_text())


def test_spots_have_unique_names_and_valid_entries():
    names = [s[0] for s in tour.SPOTS]
    assert len(names) == len(set(names))
    for name, group, entries, cam, at, fov in tour.SPOTS:
        assert entries and set(entries) <= ENTRIES, name
        assert len(cam) == 3 and len(at) == 3 and 10 <= fov <= 90 and math.dist(cam, at) > 0.3, name
        assert group, name
    for e in ENTRIES:
        assert any(e in s[2] for s in tour.SPOTS), e


def test_the_standard_spots():
    """The first spot listed for an entry is its standard; the house's is the old opening view."""
    first = {e: next(s for s in tour.SPOTS if e in s[2]) for e in ENTRIES}
    assert first["haus"][0] == "Von Südosten"
    assert first["haus"][3:] == ((33, -24, 13), (7.4, 6.4, 3.2), 28)
    assert first["eg"][0] == first["og"][0] == "Von oben"


def test_every_room_has_an_inside_spot_at_eye_height():
    """A room's spot is the first one named after it ("Bibliothek" or "Bibliothek - …")."""
    for room, floor, *_ in house_core.ROOM_NAMES:
        name, group, entries, cam, at, fov = next(s for s in tour.SPOTS if s[0].split(" - ")[0] == room)
        z = tour.EYE if floor == "EG" else tour.OG
        assert inside(cam) and abs(cam[2] - z) < 1e-9, room
        assert set(entries) == {"haus", floor.lower()}, room
        assert group == {"EG": "Erdgeschoss", "OG": "1. Stock"}[floor], room


def test_bibliothek_stands_in_the_corner_behind_the_desk():
    """Request 2026-11-10: in the corner behind the desk (desk.DESK_AT, against the north wall),
    looking across the whole room (south); issue #9: named "Bibliothek - Ecke hinten rechts"."""
    import desk
    _, _, _, cam, at, _ = next(s for s in tour.SPOTS if s[0] == "Bibliothek - Ecke hinten rechts")
    dx, dy = desk.DESK_AT[0] + desk.DESK_W / 2, desk.DESK_AT[1] + desk.DESK_D / 2   # desk centre
    assert math.dist(cam[:2], (dx, dy)) < 3.0 and cam[1] > dy - 0.5       # by the desk, at the north wall
    assert at[1] < cam[1] - 1.0                                           # looking south into the room


def test_klavierspieler_sits_on_the_piano_bench_looking_over_the_keys():
    """Issue #9: the pianist's view, listed right after the Bibliothek's corner: seated eye above
    the bench, looking along the keyboard's normal over the piano into the room."""
    names = [s[0] for s in tour.SPOTS]
    assert names.index("Bibliothek - Klavierspieler") == names.index("Bibliothek - Ecke hinten rechts") + 1
    _, group, entries, cam, at, fov = next(s for s in tour.SPOTS if s[0] == "Bibliothek - Klavierspieler")
    assert group == "Erdgeschoss" and set(entries) == {"haus", "eg"} and fov == tour.SEE
    house_core.build()
    g = house_core.GEO[("EG", "EG_Moebel")]
    lack = {i for f, m in zip(g["f"], g["m"]) if m == "Klavierlack" for i in f}
    top = lambda z: [g["v"][i] for i in lack if abs(g["v"][i][2] - z) < 1e-6]
    bench, keys = top(0.50), top(0.70)                                   # bench top, key bed top
    centre = lambda vs: (sum(v[0] for v in vs) / len(vs), sum(v[1] for v in vs) / len(vs))
    (bx, by), (kx, ky) = centre(bench), centre(keys)
    b0, (s, l, _) = bench[0], sorted(bench[1:], key=lambda v: math.dist(v[:2], bench[0][:2]))
    for e in (s, l):                                                      # above the bench, in its own axes
        ex, ey = e[0] - b0[0], e[1] - b0[1]
        assert abs((cam[0] - bx) * ex + (cam[1] - by) * ey) < (ex * ex + ey * ey) / 2
    assert 1.1 < cam[2] < 1.35                                            # seated eye height
    k0 = keys[0]
    k1 = sorted(keys[1:], key=lambda v: math.dist(v[:2], k0[:2]))[1]     # short edge, long edge, diagonal
    ex, ey = k1[0] - k0[0], k1[1] - k0[1]                                 # along the key bed
    nx, ny = -ey, ex                                                      # its normal, away from the bench
    if nx * (kx - bx) + ny * (ky - by) < 0:
        nx, ny = -nx, -ny
    dx, dy = at[0] - cam[0], at[1] - cam[1]
    cos = (dx * nx + dy * ny) / math.hypot(dx, dy) / math.hypot(nx, ny)
    assert cos > math.cos(math.radians(5))                                # straight over the keys
    assert at[2] < cam[2]                                                 # looking a little down


def test_routes_and_spots_clear_the_wandlampen():
    """Issues #19, #22: the Wandlampen reach 21 cm from the walls at head height; every camera key of every
    route and every Standpunkt keeps the film's clearance of 0.25 m from each lamp (OG and EG)."""
    bp = house_core.build()
    lamps = []                                                            # [(lo, hi)] per lamp: its parts lie
    parts = [(g["v"], g["f"][first:first + n]) for key, g in bp.geo.items() if "Wandlampen" in key[1]   # within 20 cm,
             for first, n in bp.parts[key]]                                                        # lamps 35+ cm apart
    for V, F in parts:
        vs = [V[i] for f in F for i in f]
        lo, hi = [min(p[k] for p in vs) for k in range(3)], [max(p[k] for p in vs) for k in range(3)]
        c = [(a + b) / 2 for a, b in zip(lo, hi)]
        j = next((j for j, (l, h) in enumerate(lamps) if math.dist(c, [(a + b) / 2 for a, b in zip(l, h)]) < 0.2), None)
        if j is None:
            lamps.append((lo, hi))
        else:
            l, h = lamps[j]
            lamps[j] = ([min(a, b) for a, b in zip(l, lo)], [max(a, b) for a, b in zip(h, hi)])
    assert len(lamps) == 31 + 32 + 6                                      # OG (#33: 3 fewer, #32: 1, 2026-11-25: Flur mirror's 2, 2026-12-30: 2 more at the bed); EG incl. the Ofen bed (#34: 11, 12 gone; #61: 31, 33, 34; #65: 13; #66: the Bad's mirror 2 for 29, the Küche's 13 for 8, 14; #87: 2 in the annex; #131: 4 of the Küche/Essen; 2026-12-03: 4 over the Tafel for 21, 22; 2027-01-02: 2 beside the hood gone)
    gap = lambda p: min(math.dist(p, [min(max(p[k], lo[k]), hi[k]) for k in range(3)]) for lo, hi in lamps)
    for name, route in tour.ROUTES:
        for f in tour.build_tour(route):
            assert gap(f[:3]) >= 0.25, (name, f[:3])
    for s in tour.SPOTS:
        assert gap(s[3]) >= 0.25, s[0]


def test_routes_clear_the_speis_and_essen_furniture():
    """Every camera key of every route keeps 0.25 m from the Speis / Essen / Küche furnishings (#5, #34, #61, #65, #66,
    #131): the Speis's shelves, the Küche U, the Wamsler, oven and fridge, the dining table and its chairs, the Speistür's leaf (opened flat into the old
    Küche) and, in the Bad Großeltern, the Schrankwand, the double basin and its mirror (#66, #135)."""
    bp = house_core.build()
    boxes = []
    for o, keep in (("EG_Speis", lambda lo, hi: True), ("EG_Kueche", lambda lo, hi: True),
                    ("EG_Tisch", lambda lo, hi: lo[0] > 5.4 and hi[0] < 8.5 and hi[1] < 5.5),          # #131: N-S
                    ("EG_Stuehle", lambda lo, hi: lo[0] > 5.4 and hi[0] < 8.5 and hi[1] < 5.5),
                    ("EG_Herd", lambda lo, hi: True), ("EG_Haube", lambda lo, hi: True), ("EG_Hochschrank_Kueche", lambda lo, hi: True),   # 2026-12-30
                    ("EG_Moebel", lambda lo, hi: hi[0] < 2.4 and lo[1] > 10.0),                    # Schrankwand
                    ("EG_Sanitaer", lambda lo, hi: hi[0] < 2.4 and lo[1] > 10.0),                  # the Bad's basin,
                    ("EG_Spiegel", lambda lo, hi: hi[0] < 2.4 and lo[1] > 10.0)):                  # its mirror
        g = bp.geo[("EG", o)]
        for first, n in bp.parts[("EG", o)]:
            vs = [g["v"][i] for f in g["f"][first:first + n] for i in f]
            lo, hi = [min(p[k] for p in vs) for k in range(3)], [max(p[k] for p in vs) for k in range(3)]
            if keep(lo, hi):
                boxes.append((lo, hi))
    leaves = [d["leaf"] for d in bp.doors if d["c"] == "EG" and (5.4 < d["hinge"][0] < 5.6 and 4.2 < d["hinge"][1] < 4.5
                                                                  or 2.0 < d["hinge"][0] < 2.4 and 9.9 < d["hinge"][1] < 10.2)]
    assert len(leaves) == 1                                                     # the Speistür (the Bad's niche door is gone, #135)
    boxes += [([min(a[0], b[0]), min(a[1], b[1]), 0.0], [max(a[0], b[0]), max(a[1], b[1]), 2.0]) for a, b in leaves]
    assert len(boxes) > 100
    gap = lambda p: min(math.dist(p, [min(max(p[k], lo[k]), hi[k]) for k in range(3)]) for lo, hi in boxes)
    for name, route in tour.ROUTES:
        for f in tour.build_tour(route):
            assert gap(f[:3]) >= 0.25, (name, f[:3])


def test_routes_and_spots_clear_the_garderobe():
    """Issues #27, #61: every camera key of every route and every Standpunkt keeps 0.25 m from the Parts of the
    Garderobe in the Flur (hook board, hooks, hat shelf, brackets) and its coats, of the shoe rack in the back hall
    and the shoes."""
    bp = house_core.build()
    boxes = []
    for o in ("Garderobe", "Kleidung", "Schuhregal", "Garderobenbank"):
        g = bp.geo[("EG", "EG_" + o)]
        for first, n in bp.parts[("EG", "EG_" + o)]:
            vs = [g["v"][i] for f in g["f"][first:first + n] for i in f]
            boxes.append(([min(p[k] for p in vs) for k in range(3)], [max(p[k] for p in vs) for k in range(3)]))
    assert len(boxes) > 50
    gap = lambda p: min(math.dist(p, [min(max(p[k], lo[k]), hi[k]) for k in range(3)]) for lo, hi in boxes)
    for name, route in tour.ROUTES:
        for f in tour.build_tour(route):
            assert gap(f[:3]) >= 0.25, (name, f[:3])
    for s in tour.SPOTS:
        assert gap(s[3]) >= 0.25, s[0]


def test_routes_and_spots_clear_the_schreibplatz():
    """Issue #44: the small desk and its chair behind the low wall at the bed's head (Schlafzimmer Nadine & Till)
    stand off every camera key of every route and every Standpunkt by 0.25 m in plan, not only in 3D: the eye
    passes at 1.6 m over furniture under 0.9 m, so a 3D gap alone would let the camera walk through the chair."""
    bp = house_core.build()
    key = ("OG", "OG_Schreibplatz")
    g, boxes = bp.geo[key], []
    for first, n in bp.parts[key]:
        vs = [g["v"][i] for f in g["f"][first:first + n] for i in f]
        boxes.append(([min(p[k] for p in vs) for k in range(2)], [max(p[k] for p in vs) for k in range(2)]))
    assert len(boxes) > 20
    gap = lambda p: min(math.dist(p[:2], [min(max(p[k], lo[k]), hi[k]) for k in range(2)]) for lo, hi in boxes)
    og = lambda p: house_core.Z_OG < p[2] < house_core.Z_OG_TOP
    for name, route in tour.ROUTES:
        for f in tour.build_tour(route):
            assert not og(f) or gap(f) >= 0.25, (name, f[:3])
    for s in tour.SPOTS:
        assert not og(s[3]) or gap(s[3]) >= 0.25, s[0]


def test_routes_and_spots_clear_the_holzstuhl():
    """Issues #48, #127: every camera key of every route and every Standpunkt keeps 0.25 m from the chair at the
    Büro desk (turned legs, stretchers, seat with cushion, slatted back; code/desk.py)."""
    bp = house_core.build()
    key = ("EG", "EG_Holzstuhl")
    g, boxes = bp.geo[key], []
    for first, n in bp.parts[key]:
        vs = [g["v"][i] for f in g["f"][first:first + n] for i in f]
        boxes.append(([min(p[k] for p in vs) for k in range(3)], [max(p[k] for p in vs) for k in range(3)]))
    assert len(boxes) > 15
    gap = lambda p: min(math.dist(p, [min(max(p[k], lo[k]), hi[k]) for k in range(3)]) for lo, hi in boxes)
    for name, route in tour.ROUTES:
        for f in tour.build_tour(route):
            assert gap(f[:3]) >= 0.25, (name, f[:3])
    for s in tour.SPOTS:
        assert gap(s[3]) >= 0.25, s[0]


def test_route_never_looks_into_a_wandlampe_from_close_by():
    """#76: at 2:06 the Rundgang turned on the spot 28 cm from a Wandlampe on the Bad Großeltern's north wall and
    looked straight into it. No camera key of any route is within 0.6 m of a lamp part while that part lies within
    30 deg of the view direction (horizontally)."""
    bp = house_core.build()
    lamps = []
    for key, g in bp.geo.items():
        if "Wandlampen" in key[1]:
            for first, n in bp.parts[key]:
                vs = [g["v"][i] for f in g["f"][first:first + n] for i in f]
                lamps.append(([min(p[k] for p in vs) for k in range(3)], [max(p[k] for p in vs) for k in range(3)]))
    assert len(lamps) > 100
    for name, route in tour.ROUTES:
        for i, f in enumerate(tour.build_tour(route)):
            for lo, hi in lamps:
                if math.dist(f[:3], [min(max(f[k], lo[k]), hi[k]) for k in range(3)]) >= 0.6:
                    continue
                to = math.atan2((lo[1] + hi[1]) / 2 - f[1], (lo[0] + hi[0]) / 2 - f[0])
                assert abs(math.remainder(to - f[3], 2 * math.pi)) > math.radians(30), (name, i, f[:4])


def _view_blockers():
    """Triangles of every solid in EG and OG (walls, floors, furniture, doors; not the glass), as
    (bbox lo, bbox hi, [(a, b, c), ...]) per Part, in a 1 m grid over x, y."""
    bp = house_core.build()
    grid = {}
    for key, g in bp.geo.items():
        if key[0] not in ("EG", "OG"):
            continue
        for first, n in bp.parts[key]:
            tris = []
            for fi in range(first, first + n):
                if "Glas" in g["m"][fi] or g["m"][fi] == "Spiegel":
                    continue
                f = g["f"][fi]
                tris += [tuple(g["v"][i] for i in (f[0], f[j], f[j + 1])) for j in range(1, len(f) - 1)]
            if not tris:
                continue
            vs = [p for t in tris for p in t]
            lo, hi = [min(p[k] for p in vs) for k in range(3)], [max(p[k] for p in vs) for k in range(3)]
            part = (lo, hi, tris)
            for cx in range(math.floor(lo[0]), math.floor(hi[0]) + 1):
                for cy in range(math.floor(lo[1]), math.floor(hi[1]) + 1):
                    grid.setdefault((cx, cy), []).append(part)
    return grid


def _hit_distance(grid, o, d, reach):
    """Distance along the unit ray o + t d to the nearest triangle within reach, else None (Moeller-Trumbore)."""
    e = [o[k] + d[k] * reach for k in range(3)]
    cells = {(cx, cy) for cx in range(math.floor(min(o[0], e[0])), math.floor(max(o[0], e[0])) + 1)
             for cy in range(math.floor(min(o[1], e[1])), math.floor(max(o[1], e[1])) + 1)}
    best, seen = None, set()
    for c in cells:
        for part in grid.get(c, ()):
            if id(part) in seen:
                continue
            seen.add(id(part))
            lo, hi, tris = part
            if any(hi[k] < min(o[k], e[k]) - 1e-9 or lo[k] > max(o[k], e[k]) + 1e-9 for k in range(3)):
                continue
            for a, b, c3 in tris:
                e1 = [b[k] - a[k] for k in range(3)]
                e2 = [c3[k] - a[k] for k in range(3)]
                p = [d[1] * e2[2] - d[2] * e2[1], d[2] * e2[0] - d[0] * e2[2], d[0] * e2[1] - d[1] * e2[0]]
                det = sum(e1[k] * p[k] for k in range(3))
                if abs(det) < 1e-12:
                    continue
                s = [o[k] - a[k] for k in range(3)]
                u = sum(s[k] * p[k] for k in range(3)) / det
                if u < 0 or u > 1:
                    continue
                q = [s[1] * e1[2] - s[2] * e1[1], s[2] * e1[0] - s[0] * e1[2], s[0] * e1[1] - s[1] * e1[0]]
                v = sum(d[k] * q[k] for k in range(3)) / det
                if v < 0 or u + v > 1:
                    continue
                t = sum(e2[k] * q[k] for k in range(3)) / det
                if 1e-6 < t <= reach and (best is None or t < best):
                    best = t
    return best


def test_route_never_stares_at_a_surface_from_close_by():
    """#96: at 3:28 the Rundgang turned in the Schlafzimmer's back corner facing the wall from 0.4 m, 3 s of
    one brown surface. In no route does the camera face a surface closer than 0.8 m (view ray with its pitch,
    against the walls and furnishings of EG and OG) for 1 s or longer (sampled every 5th frame). Not covered
    (EXCUSED, found by this test and left for their own issues, not the same defect): turns in a doorway whose
    view ray meets the open leaf or the jamb beside it, not a wall that fills the picture."""
    excused = {(6.4, 4.8): "Speistuer: turning in the doorway to the aisle, the jamb",
               (1.83, 10.55): "Bad Grosseltern niche door: turning in the doorway, the open leaf",
               (13.61, 11.88): "Bibliothek corner: the bookcase's side while turning to the piano, 1 s",
               (6.76, 8.72): "Jugend door: peek past the open leaf",
               (4.45, 6.3): "Saschi door: peek past the open leaf",
               (7.66, 6.3): "Waschkueche door: peek, the jamb (sampled since #131 shortened the EG route; the user, 2026-12-02)",
               (2.8, 8.07): "Gaestebad door: peek past the open leaf",
               (13.98, 7.2): "Windfang door (Stube route): the leaf while turning"}
    grid = _view_blockers()
    bad = []
    for name, route in tour.ROUTES:
        run = []
        for i, (x, y, z, yaw, pitch, _) in enumerate(tour.build_tour(route)):
            if i % 5:
                continue
            d = (math.cos(pitch) * math.cos(yaw), math.cos(pitch) * math.sin(yaw), math.sin(pitch))
            if _hit_distance(grid, (x, y, z), d, 0.8) is None:
                run = []
                continue
            run.append(i)
            if run[-1] - run[0] >= tour.FPS:
                if not any(math.dist((x, y), e) < 0.5 for e in excused):
                    bad.append((name, run[0], round(x, 2), round(y, 2)))
                run = []
    assert not bad, bad


def test_interior_spots_look_at_a_point_in_the_room():
    """Issue #151: an inside Standpunkt's look target (the orbit pivot) lies in the room, not inside a wall Part."""
    bp = house_core.build()
    boxes = []
    for (coll, obj), parts in bp.parts.items():
        if not obj.endswith("_Waende"):
            continue
        g = bp.geo[(coll, obj)]
        for first, n in parts:
            vs = [g["v"][i] for f in g["f"][first:first + n] for i in f]
            boxes.append(([min(p[k] for p in vs) for k in range(3)], [max(p[k] for p in vs) for k in range(3)]))
    inside = lambda p: any(all(lo[k] <= p[k] <= hi[k] for k in range(3)) for lo, hi in boxes)
    assert inside((9.2, 9.4, 1.0))                                            # the wall stub of #151 is among them
    assert [s[0] for s in tour.SPOTS if s[1] in ("Erdgeschoss", "1. Stock") and inside(s[4])] == []


def test_route_walks_out_facing_the_house():
    """Issue #167: on the way out to the start point the camera turns towards the house while it walks (at TURN, left
    past the east facade) instead of looking into the meadow for 13 s and spinning round at the end: once outside, the
    house's centre is more than 60 deg off the view for at most 4 s, and the closing turn spins less than 30 deg."""
    f = tour.build_tour(tour.ROUTE)
    out = max(i for i, p in enumerate(f) if p[0] < 14.6 and p[2] < 2) + 1      # the first frame outside, at the end
    off = [abs(math.degrees(math.remainder(p[3] - math.atan2(house_core.HOUSE_C[1] - p[1], house_core.HOUSE_C[0] - p[0]),
                                           2 * math.pi))) for p in f[out:]]
    assert sum(o > 60 for o in off) <= 4 * tour.FPS, sum(o > 60 for o in off) / tour.FPS
    still = [p for p in f[out:] if math.dist(p[:2], tour.START) < 1e-6]
    assert abs(math.degrees(still[-1][3] - still[0][3])) < 30
