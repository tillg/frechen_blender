"""The walkthrough route ("Rundgang"): orbit around the house, in through the east entrance and
the Windfang round the sofa to the Stube's seating corner (slow turn, pause at the sofa and Ofen) -> Essen, end of the table
(turn, pause), into the Küche U (pause) -> through the Speistür down the Speis aisle, out through the Küche door -> Großeltern: into their Bad (look at the Schrankwand
and west window, then on to WC and shower, pausing at each), then turn at the wall beside the balcony door -> along the Flur to the back door (turn, pause) -> Bibliothek, back corner (turn, pause at the
piano) -> stairs -> OG: peeks into the first room on the right and the Waschküche -> Schlafen SE,
back corner (turn, pause at the Kamin), into its Bad past the double basin to the showers' fronts (turn round, pause) and out ->
peek into the NE room opposite ->
peeks into the SW room and the Bad at the end -> Yoga, back corner (turn) -> down the stairs, out
to the start point, turning on the way to face the house, pause (closed route: the viewer can loop it).

Pure Python (no bpy), like house_core. build_tour() bakes ROUTE into smoothed per-frame camera
keys (x, y, z, yaw, pitch, lens) in model coordinates (z up; lens in mm, 36 mm sensor width).
Two consumers: film.py keys FL_Kamera_Rundgang with them, export_gltf.py writes them to the
viewer's .glb (scene.extras.tour), where web/src/tour.js plays them.
"""
import math

from house_core import HOUSE_C, Z_OG

FPS = 25
EYE = 1.60                  # camera height above the floor: the eyes of the person walking through
WALK, STAIR_SPEED = 1.3, 0.8
TURN = 30.0                 # "slow turn": every turn and head swing, in degrees per second
PAUSE = 2.0                 # the pauses during a turn, in seconds
L, R = 1, -1                # turn direction: left = counter-clockwise seen from above
OG = Z_OG + EYE


# ---------------------------------------------------------------- route
def orbit(a0, a1, secs, center=HOUSE_C, rx=20.0, ry=18.0, z=EYE, look=(*HOUSE_C, 3.0)):
    return ("orbit", a0, a1, secs, center, rx, ry, z, look)


def turn(target, side=None):
    """Turn on the spot at TURN until facing target (x, y) or (x, y, z); side L/R, else the shorter way."""
    return ("turn", target, side)


def peek(left, right):
    """Head into a room: look along its left wall, then swing slowly right along its right wall."""
    return [turn(left), turn(right, R)]


START = (HOUSE_C[0] + 20.0 * math.cos(math.radians(-45)),      # the orbit's start pose
         HOUSE_C[1] + 18.0 * math.sin(math.radians(-45)))

ROUTE = [
    orbit(-45, -360, 24),
    ("path", [(27.44, 6.44), (18.0, 6.98), (14.9, 6.98), (13.6, 7.10), (12.3, 7.20), (11.4, 7.20),
              (11.4, 6.10), (11.75, 5.2), (13.1, 4.9), (13.55, 3.6), (13.1, 2.2)], EYE, WALK),  # Stube: round the sofa
    turn((10.0, 5.2), L), ("hold", PAUSE),                                # the sofa and the Ofen
    turn((8.8, 1.74), L),                                                 # passage to the Essen
    ("path", [(13.1, 2.2), (11.2, 1.9), (9.6, 1.5), (8.4, 0.90), (5.75, 0.90), (5.45, 1.35), (4.9, 1.6)], EYE,
     WALK),                                                               # south of the table into the Küche U (#131:
                                                                          # the Bauernschrank north of the passage)
    turn((8.0, 3.3), L), ("hold", PAUSE),                                 # the table, the passage to the Stube
    turn((2.8, 1.0, 0.9)), ("hold", PAUSE),                               # the Küche in the corner (#65)
    ("path", [(4.9, 1.6), (5.45, 2.75), (6.0, 3.3), (6.4, 4.0), (6.4, 4.8)], EYE, WALK),   # to the Speistür (#66)
    turn((2.8, 4.8, 1.2)),                                                # through it down the aisle
    ("path", [(6.4, 4.8), (6.55, 5.6), (6.55, 6.9), (5.3, 7.25), (4.87, 8.0),   # Küche door to the Flur
              (4.87, 9.25), (3.45, 9.8), (2.95, 11.35), (1.6, 11.2)], EYE, WALK),   # Großeltern: into their Bad,
                                                                          # north of the niche door's leaf (#66)
    turn((0.5, 12.2, 1.1)), ("hold", PAUSE),                              # Schrankwand, west window (#66, #135)
    ("path", [(1.6, 11.2), (1.83, 10.55)], EYE, WALK),                    # towards the WC / shower zone
    turn((1.78, 8.9, 0.6)), ("hold", PAUSE),                              # WC and shower (#66, #135: no door any more)
    ("path", [(1.83, 10.55), (1.9, 11.3), (2.9, 11.4), (3.3, 11.55)], EYE, WALK),   # left of the balcony door (#76: clear of the north wall's lamp)
    turn((4.87, 8.75), L),                                                # round to the door
    ("path", [(3.3, 11.55), (3.45, 10.0), (4.87, 9.2), (4.87, 8.0), (3.0, 7.95), (0.95, 7.92)],
     EYE, WALK),                                                          # right, to the back door
    turn((14.0, 7.92), L), ("hold", PAUSE),                               # straight down the Flur
    ("path", [(0.95, 7.92), (2.5, 7.95), (4.5, 7.9), (7.0, 7.8), (7.8, 8.3), (7.85, 9.6), (9.2, 9.95),
              (10.5, 10.45), (12.9, 10.75), (13.65, 11.95)], EYE, WALK),  # Bibliothek: back left corner (by the bookcase)
    turn((8.6, 11.2), L), ("hold", PAUSE),                                # the piano
    turn((13.55, 8.73), L),                                               # door to the Flur/Windfang
    ("path", [(13.65, 11.95), (13.6, 9.3), (13.6, 8.4), (13.6, 7.4), (12.3, 7.3), (11.8, 7.5),
              (11.6, 8.0), (11.19, 8.0)], EYE, WALK),
    ("stair", (11.19, 8.0, EYE), (7.62, 8.0, OG), STAIR_SPEED),
    ("path", [(7.62, 8.0), (6.76, 8.0), (6.76, 8.72)], OG, WALK),         # first room on the right (Jugend)
    *peek((6.5, 12.2), (8.8, 10.4)),                       # left: past the open leaf
    ("path", [(6.76, 8.72), (6.8, 8.0), (7.5, 7.0), (7.66, 6.3)], OG, WALK),    # Waschküche
    *peek((8.3, 4.5), (5.9, 4.5)),
    ("path", [(7.66, 6.3), (7.9, 6.85), (11.1, 6.85), (11.1, 6.2), (11.2, 5.2), (13.3, 4.6), (13.85, 3.9),
              (13.85, 1.5), (13.2, 1.2)], OG, WALK),                      # Schlafen SE: past the bed (clear of the
                                                                          # Wandlampe between the balcony doors), 1.2 m off the back corner (#96)
    turn((9.12, 3.44), L), ("hold", PAUSE),                               # the Kamin
    turn((8.65, 1.15), L),                                                # the Bad door (south end of the wall, #3)
    ("path", [(13.2, 1.2), (11.4, 0.9), (10.4, 0.95), (9.3, 1.15), (6.85, 1.15)], OG, WALK),   # clear of the
                                                                          # Wandlampe on the south wall; into the Bad, to the double basin and the showers' fronts (#33, #134)
    turn((7.80, 2.35, Z_OG + 0.40), R), ("hold", PAUSE),                  # right round past the showers, down to bidet and WC (2026-12-30)
    turn((8.6, 1.15), R),                                                 # back to the door (#134)
    ("path", [(6.85, 1.15), (10.0, 1.15), (10.45, 2.6), (10.6, 3.6), (10.75, 4.6), (11.2, 5.3), (11.1, 6.2), (11.4, 7.3),
              (11.84, 7.9), (11.84, 9.7)], OG, WALK),                     # the NE room opposite (door 2026-11-25)
    *peek((9.6, 10.1, Z_OG + 0.5), (14.4, 9.4)),           # in to the end of the open leaf; the bed, the sofa
    ("path", [(11.84, 9.7), (11.84, 7.7), (11.1, 7.15), (7.6, 7.15), (7.3, 7.29), (4.45, 7.29), (4.45, 6.3)],
     OG, WALK),                                                           # back left in the Flur: by the stair
                                                                          # rail, then past the Bauernschrank (60 deep)
    *peek((5.14, 4.5), (3.0, 0.7)),                        # right: past the open leaf
    ("path", [(4.45, 6.3), (4.2, 7.4), (3.4, 8.07), (2.8, 8.07)], OG, WALK),    # the Bad at the end
    *peek((1.5, 6.85), (1.5, 8.3)),
    ("path", [(2.8, 8.07), (3.66, 8.3), (3.66, 9.2), (5.2, 11.2)], OG, WALK),   # Yoga: back right, 0.8 m off the corner (#96)
    turn((3.66, 8.9), L),                                                 # round to the door
    ("path", [(5.2, 11.2), (3.66, 9.2), (3.66, 8.3), (4.2, 7.6), (6.9, 7.6), (7.25, 8.0), (7.62, 8.0)],
     OG, WALK),
    ("stair", (7.62, 8.0, OG), (11.19, 8.0, EYE), STAIR_SPEED),
    ("path", [(11.19, 8.0), (11.6, 8.0), (11.8, 7.5), (12.3, 7.2), (13.6, 7.10), (14.9, 6.98)], EYE, WALK),
    ("path", [(14.9, 6.98), (17.0, 6.6), START], EYE, WALK, (*HOUSE_C, 3.0)),   # out to the start point, turning
    turn((*HOUSE_C, 3.0)), ("hold", PAUSE),                               # (the shorter way) to face the house (#167)
]

# ---------------------------------------------------------------- the viewer's routes and Standpunkte
# Shorter walks for the viewer only (film.py keeps ROUTE). Every route is closed: it starts with a
# straight stretch longer than the look-ahead and ends turning back along it, so its last pose is
# its first and the viewer's "Endlos" loops it without a jump.
STUBE_KUECHE = [
    ("path", [(14.0, 7.2), (11.4, 7.2), (11.4, 6.10), (11.75, 5.2), (13.1, 4.9), (13.55, 3.6), (13.1, 2.2)],
     EYE, WALK),                                                          # Windfang, into the Stube round the sofa
    turn((10.0, 5.2), L), ("hold", PAUSE),                                # the sofa and the Ofen
    ("path", [(13.1, 2.2), (11.2, 1.9), (9.6, 1.5), (8.4, 0.90), (5.75, 0.90), (5.45, 1.35), (4.9, 1.6)], EYE,
     WALK),                                                               # past the table into the Küche U (#131: south)
    turn((2.8, 1.0, 0.9)), ("hold", PAUSE),                               # the Küche in the corner
    ("path", [(4.9, 1.6), (5.45, 2.75), (6.0, 3.3), (6.4, 4.0), (6.4, 4.8)], EYE, WALK),   # to the Speistür (#66)
    turn((2.8, 4.8, 1.2)), ("hold", PAUSE),                               # through it down the aisle
    ("path", [(6.4, 4.8), (6.55, 5.6), (6.55, 6.9), (11.0, 6.9), (12.0, 7.2), (14.0, 7.2)], EYE, WALK),
    turn((11.4, 7.2, EYE)),                                               # Küche door, along the Flur, back
]

ROUTES = [("Um und durch das Haus", ROUTE), ("Durch die Stube & Küche", STUBE_KUECHE)]   # the film's first

# Standpunkte: (name, group in the drop-down, house entries it is listed in, camera, look-at point,
# vertical field of view in degrees). The first spot of an entry is its standard. Inside spots stand
# at eye height in a room corner, looking across the room (the viewer lets the mouse look around);
# the Klavierspieler sits on the piano bench instead.
SEE = 60                                                                  # inside: wide, like the Rundgang
SPOTS = [
    ("Von Südosten", "Außen", ("haus",), (33, -24, 13), (7.4, 6.4, 3.2), 28),       # the README view
    ("Von Südwesten", "Außen", ("haus",), (-18.2, -24, 13), (7.4, 6.4, 3.2), 28),
    ("Von Nordosten", "Außen", ("haus",), (33, 36.8, 13), (7.4, 6.4, 3.2), 28),
    ("Von Nordwesten", "Außen", ("haus",), (-18.2, 36.8, 13), (7.4, 6.4, 3.2), 28),
    ("Von oben", "Übersicht", ("eg", "og"), (7.44, 6.4, 38), (7.44, 6.7, 0), 28),
    ("Schräg von Südosten", "Übersicht", ("eg", "og"), (24, -10, 17), (7.44, 6.44, 1.0), 28),
    ("Stube", "Erdgeschoss", ("haus", "eg"), (12.6, 0.75, EYE), (10.0, 5.0, 1.0), SEE),
    ("Küche", "Erdgeschoss", ("haus", "eg"), (5.35, 2.5, EYE), (2.8, 2.0, 0.9), SEE),   # into the U (#66)
    ("Speis", "Erdgeschoss", ("haus", "eg"), (6.4, 4.8, EYE), (2.8, 4.8, 1.2), SEE),     # through its door (#66)
    ("Bibliothek - Ecke hinten rechts", "Erdgeschoss", ("haus", "eg"), (13.7, 12.05, EYE), (9.75, 9.72, 1.0), SEE),  # behind the desk; the target in the room, not in the wall stub (#151)
    ("Bibliothek - Klavierspieler", "Erdgeschoss", ("haus", "eg"), (8.12, 11.94, 1.25), (9.12, 10.21, 0.32), SEE),  # on the piano bench, over the keys
    ("Oma & Opa", "Erdgeschoss", ("haus", "eg"), (5.7, 9.45, EYE), (2.8, 11.9, 1.0), SEE),
    ("Nadine & Till", "1. Stock", ("haus", "og"), (13.95, 0.9, OG), (9.17, 3.41, Z_OG + 1.0), SEE),   # the target off the wall (#151)
    ("Waschküche", "1. Stock", ("haus", "og"), (7.6, 3.35, OG), (5.9, 4.9, Z_OG + 1.0), SEE),    # across the room to the cupboard and the tower behind the door (#136)
    ("Saschi", "1. Stock", ("haus", "og"), (3.7, 5.2, OG), (5.0, 0.8, Z_OG + 1.0), SEE),
    ("Bichlach", "1. Stock", ("haus", "og"), (9.6, 12.1, OG), (13.8, 9.4, Z_OG + 1.0), SEE),
    ("Jugend", "1. Stock", ("haus", "og"), (7.6, 12.2, OG), (7.6, 9.0, Z_OG + 1.0), SEE),
    ("Yoga", "1. Stock", ("haus", "og"), (5.6, 9.4, OG), (1.5, 11.8, Z_OG + 1.0), SEE),
    ("Bad Nadine & Till", "1. Stock", ("haus", "og"), (8.7, 1.115, OG), (6.6, 2.5, Z_OG + 1.0), SEE),   # the target off the wall face (#151); in the door, at toilet, bidet and the double shower (#134)
    ("Flur oben - Bauernschrank", "1. Stock", ("haus", "og"), (6.4, 8.15, OG), (6.01, 6.6, Z_OG + 1.1), SEE),
    ("Gästebad", "1. Stock", ("haus", "og"), (2.2, 8.0, OG), (0.31, 7.3, Z_OG + 1.0), SEE),   # just inside the door: tub ahead, shower and WC left, basin right
]


def polyline_samples(pts, speed):
    """Points along polyline at constant speed, one per frame."""
    segs = list(zip(pts[:-1], pts[1:]))
    lens = [math.dist(a, b) for a, b in segs]
    total = sum(lens)
    n = max(2, int(total / speed * FPS))
    out = []
    for i in range(n + 1):
        s, k = total * i / n, 0
        while k < len(lens) - 1 and s > lens[k]:
            s -= lens[k]; k += 1
        (ax, ay, *az), (bx, by, *bz) = segs[k]
        t = s / lens[k] if lens[k] else 0
        p = [ax + (bx - ax) * t, ay + (by - ay) * t]
        if az:
            p.append(az[0] + (bz[0] - az[0]) * t)
        out.append(p)
    return out


def heading(dx, dy):
    return math.atan2(dy, dx)


def turn_frames(last, yaw1, pitch1, side=None):
    """Frames turning on the spot from the pose last to yaw1 at TURN (side L/R, else the shorter
    way), the pitch following linearly."""
    x, y, z, yaw0, pitch0, lens = last
    d = math.remainder(yaw1 - yaw0, 2 * math.pi)
    if side and d * side < 0:
        d += side * 2 * math.pi
    n = round(abs(math.degrees(d)) / TURN * FPS)
    return [(x, y, z, yaw0 + d * i / n, pitch0 + (pitch1 - pitch0) * i / n, lens) for i in range(1, n + 1)]


def build_frames(route=ROUTE):
    frames = []              # (x, y, z, yaw, pitch, lens)
    lens_in, lens_out = 16.0, 24.0
    for seg in route:
        kind = seg[0]
        if kind == "orbit":
            _, a0, a1, secs, (cx, cy), rx, ry, z, (lx, ly, lz) = seg
            n = int(secs * FPS)
            for i in range(n + 1):
                a = math.radians(a0 + (a1 - a0) * i / n)
                x, y = cx + rx * math.cos(a), cy + ry * math.sin(a)
                d = math.dist((x, y), (lx, ly))
                frames.append((x, y, z, heading(lx - x, ly - y), math.atan2(lz - z, d), lens_out))
        elif kind in ("path", "stair"):
            look = None
            if kind == "path":
                _, pts, z, speed, *look = seg          # optional target: turn to face it while walking
                pts3 = [(x, y, z) for x, y in pts]
            else:
                _, a, b, speed = seg
                pts3 = [a, b]
            smp = polyline_samples(pts3, speed)
            look_ahead = int(1.8 / speed * FPS)
            walk = []
            for i, p in enumerate(smp):
                q = smp[min(i + look_ahead, len(smp) - 1)]
                if q == p:
                    yaw, pitch = walk[-1][3], 0.0
                else:
                    yaw = heading(q[0] - p[0], q[1] - p[1])
                    pitch = math.atan2(q[2] - p[2], math.dist(p[:2], q[:2])) * 0.6
                # wide inside, zoom in again between the entrance and 18 m east
                lens = lens_out if p[0] > 18 else (lens_in if p[0] < 15.5 or p[2] > 2 else
                                                   lens_in + (lens_out - lens_in) * (p[0] - 15.5) / 2.5)
                walk.append((p[0], p[1], p[2], yaw, pitch, lens))
            if look:
                walk = face_while_walking(walk, *look)
            if frames:                                   # face the way before walking off
                frames += turn_frames(frames[-1], walk[0][3], walk[0][4])
            frames += walk
        elif kind == "turn":
            _, (tx, ty, *tz), side = seg
            x, y, z = frames[-1][:3]
            pitch = math.atan2(tz[0] - z, math.dist((x, y), (tx, ty))) if tz else -0.03
            frames += turn_frames(frames[-1], heading(tx - x, ty - y), pitch, side)
        elif kind == "hold":
            frames += [frames[-1]] * int(seg[1] * FPS)
    return frames


def face_while_walking(walk, target):
    """The walk's frames with the head turning from the way ahead to target (x, y, z) at TURN, the shorter way, then
    keeping target in view (#167)."""
    (tx, ty, tz), out, d0 = target, [], None
    for i, (x, y, z, yaw, pitch, lens) in enumerate(walk):
        d = math.remainder(heading(tx - x, ty - y) - yaw, 2 * math.pi)
        if d0 is not None:                                            # continuous: the same turn as before
            d += 2 * math.pi * round((d0 - d) / (2 * math.pi))
        d0 = d
        w = min(1.0, i / FPS / (abs(d) / math.radians(TURN))) if d else 1.0
        tp = math.atan2(tz - z, math.dist((x, y), (tx, ty)))
        out.append((x, y, z, yaw + w * d, pitch + w * (tp - pitch), lens))
    return out


def unwrap(vals):
    out = [vals[0]]
    for v in vals[1:]:
        while v - out[-1] > math.pi: v -= 2 * math.pi
        while v - out[-1] < -math.pi: v += 2 * math.pi
        out.append(v)
    return out


def smooth(vals, w, closed=False):
    """Moving average over w frames; closed: the last value repeats the first (+ an offset such as
    a full turn of yaw), so the window wraps around and the ends stay equal."""
    n, h = len(vals), w // 2
    if closed:
        d = vals[-1] - vals[0]
        ext = [v - d for v in vals[-h - 1:-1]] + vals + [v + d for v in vals[1:h + 1]]
        return [sum(ext[i:i + w]) / w for i in range(n)]
    return [sum(vals[max(0, i - h):min(n, i + h + 1)]) / (min(n, i + h + 1) - max(0, i - h))
            for i in range(n)]


def build_tour(route=ROUTE):
    """Smoothed camera keys, one per frame at FPS: [(x, y, z, yaw, pitch, lens), ...]. A route
    that ends where it starts is smoothed cyclically, so it loops without a jump."""
    fr = build_frames(route)
    c = math.dist(fr[0][:3], fr[-1][:3]) < 1e-6
    xs, ys, zs = (smooth([f[k] for f in fr], 13, c) for k in range(3))
    yaws = smooth(unwrap([f[3] for f in fr]), 21, c)
    pitches = smooth([f[4] for f in fr], 21, c)
    lenses = smooth([f[5] for f in fr], 25, c)
    return list(zip(xs, ys, zs, yaws, pitches, lenses))
