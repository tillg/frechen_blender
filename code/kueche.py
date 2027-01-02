"""Frechenlehen – the Küche (EG) as a sub-model (web/kueche.html), after the agreed drawings
input/2026-11-30 input/kueche_optionen.svg (issue #65, the hand sketch kueche_skizze.png beside it),
input/2026-12-01 input/kueche_u_v2.svg (#66) and input/2026-12-02 input/kueche_v3.svg (#131, "Nachtreffen mit Alex"):
a U in the Essen's SW corner, the Westzeile along the Heizraum wall to the Speis's drywall (from the south: the blind
corner, drawers, the cooktop 90 over drawers in the Westzeile's middle, since 2027-01-02 under a stainless steel hood,
haube(), for the Muldenlüfter; drawers, the blind corner behind the Nordzeile), rearranged on 2026-12-30 (the user's sketch input/2026-12-30 input/kueche_umgestellt.png): the
Südzeile along the terrace wall (blind corner, drawers, the Wamsler wood range at its end, partly under the south window)
and the Nordzeile along the drywall (the dishwasher, the sink, drawers). The tall cabinet S with the oven at chest height
and the fridge K with a cabinet over it, both to the ceiling, stand on the Flur wall in the Wamsler's former place
(hochschraenke(), house only). No wall cabinets. All cabinets in the
style of input/2026-11-10 input/kueche_mallnitz.png, painted RAL 5014 (hc.mallnitz_front), a granite top. The old
kitchen in the NE (Spülzeile, Halbinsel, Ostzeile) is gone; its Besenschrank and the Abzug stay in house_core.

Pure Python like house_core.py, which imports this module: build_eg() calls kueche_neu() at
KUECHE_AT; house_core.build_kueche() wraps it at the origin as the Blueprint of web/kueche.html.
Positions are written in house coordinates (those of the drawing) and shifted by (x0, y0) -
KUECHE_AT, so the house and the sub-model are the same parts, only translated. The room's walls stay in build_eg().
"""
import math, random
import house_core as hc

KUECHE_AT = (2.772, 0.415)                   # house: the room's inner SW corner (Heizraum wall x terrace wall)
ZP, ZC, ZT = 0.10, 0.86, 0.90                # plinth / carcass / worktop top
XW, YS = 2.774, 0.417                        # wall faces (2 mm clear): Heizraum wall, terrace wall
XF, YF = 3.372, 1.015                        # front faces: Westzeile, Südzeile (60 from the walls)
YB = 3.638                                   # the drywall's face (2 mm clear; house_core.TROCKENWAND): the Westzeile
                                             # runs to it (#66), the Nordzeile stands on it
YN = YB + 0.002 - 0.60                       # the Nordzeile's front face (60 from the drywall)
NORD_END = 5.172                             # the Nordzeile to x (240)
HERD = (4.21, 5.01)                          # the Wamsler (x, 80) at the Südzeile's end: its flue (14 cm from the east
                                             # end) rises 8 cm beside the south window
KAMIN_Z = 2.15                               # its flue goes through the wall here, over the window's and shutters' head (2.00)
KAMIN_X, KAMIN_Y = 5.32, -0.16               # the chimney outside (axis): from HERD's flue 45 cm east, beside the open
                                             # shutters of both storeys (to 5.18), between two rafters; 6 cm off the wall
SUED_END = HERD[0] - 0.02                    # the Südzeile's cabinets to x, 2 cm clear of the Wamsler
WK = ((YF + YN) / 2 - 0.45, (YF + YN) / 2 + 0.45)   # #131 (v3e): the Westzeile's cooktop unit 90 (y), in its middle
SPUELE = XF + 0.90                           # the sink's axis: the Nordzeile's middle unit
HOCH = (7.364, 7.959, 8.554)                 # S and K on the Flur wall (x: S from, S to = K from, K to), 59.5 each: in
                                             # the corner against the Stube wall (8.557; 2027-01-01, before 33 cm west)
HP = 0.06                                    # the post west of S
YH = 5.249                                   # their front face (60 from the Flur wall, face y 5.849)
ZH = 2.385                                   # S and K to the ceiling (Z_EG_TOP 2.40), 15 mm off it: below
                                             # house_core.room_parts' ceiling test, so they divide no room
Z_OVEN = (0.95, 1.55)                        # the oven in S at chest height: door from, control strip to
Z_FRIDGE = 1.80                              # the fridge's door to; a cabinet over it
FENSTER = (3.831, 4.730, 1.03)               # the south window over the Südzeile: x from, to, sill
KOCHFELD = (2.83, 3.35, WK[0] + 0.015, WK[1] - 0.015)   # cooktop 90: x from, to, y from, to
HAUBE = (0.50, 1.60)                         # the hood over it, as wide as WK: depth, lower edge (70 over the worktop)


def cm(a, b):
    return "%g" % round(abs(b - a) * 100, 1)


def wamsler(c, x1, yw, zc, rng):
    """The Wamsler wood range (#131, input/2026-12-02 input/kueche_v3.svg v3e) after the old one (#26, ofen.wamsler till
    #65, input/2026-11-05 input/wamsler.jpeg), 80 wide, 60 deep with its top, 85 high (BxTxH 800 x 600 x 850 mm, the
    user, 2026-12-02): its east side at x = x1, against a wall along x whose face is at y = yw, facing north (since
    2026-12-30 the terrace wall; before, mirrored, the Flur wall). Stainless steel body on a black plinth, a steel top with
    a raised rim and a rail; the fire door with glass top east (left, seen from the front), the ash door below it, the
    oven door with a window and a small door beside them, a full-width drawer; the fire behind the glass (hc.FIRES,
    code/fire.py). The flue at the back over the firebox, up to zc and there 90° into the wall (house: kamin()), a rosette on it. Into
    object <c>_Herd; every rnd from rng."""
    o, W, D, q = c + "_Herd", 0.80, 0.58, 0.85 / 0.90             # q: the old one's heights (90) to 85
    yf = yw + 0.002 + D                                            # s from the east (firebox) end, t back from the front
    B = lambda mat, s0, s1, t0, t1, z0, z1, r=None: hc.box(c, o, mat, x1 - s1, x1 - s0, yf - t1, yf - t0, z0 * q, z1 * q,
                                                         rng.random() if r is None else r)
    disc = lambda r, n=12: [(r * math.cos(2 * math.pi * (i + 0.5) / n), r * math.sin(2 * math.pi * (i + 0.5) / n))
                            for i in range(n)]

    def bar(s0, s1, z, t=-0.04):                                  # steel bar along x on two posts
        hc.prism(c, o, "Stahl", hc.frame("y"), [(yf - t + a, z * q + b) for a, b in disc(0.008, 8)], x1 - s1, x1 - s0,
                 rng.random())
        for s in (s0 + 0.02, s1 - 0.02):
            B("Stahl", s - 0.005, s + 0.005, t, -0.015, z - 0.005, z + 0.005)

    def grip(s, z0, z1, t=-0.035):                                # vertical steel handle on two posts
        hc.xy_prism(c, o, "Stahl", [(x1 - s + a, yf - t + b) for a, b in disc(0.008, 8)], z0 * q, z1 * q, rng.random())
        for z in (z0 + 0.015, z1 - 0.015):
            B("Stahl", s - 0.005, s + 0.005, t, -0.015, z - 0.005, z + 0.005)

    B("Eisen", 0.02, W - 0.02, 0.04, D - 0.03, 0.005, 0.09)                      # plinth
    B("Stahl", 0, W, 0, D, 0.09, 0.865)                                           # body
    rt = rng.random()
    B("Stahl", 0, W, -0.02, D, 0.865, 0.885, rt)                                  # top plate, raised rim
    for s0, s1, t0 in ((0, W, -0.02), (0, 0.025, -0.02), (W - 0.025, W, -0.02)):
        B("Stahl", s0, s1, t0, D if s1 - s0 < 0.1 else 0.01, 0.885, 0.90, rt)
    bar(0.03, W - 0.03, 0.835, -0.045)                                           # rail under the top
    B("Stahl", 0.02, W - 0.02, -0.015, 0, 0.10, 0.285)                           # drawer
    bar(0.07, W - 0.07, 0.255)
    B("Stahl", 0.02, 0.27, -0.015, 0, 0.30, 0.53)                                # ash door
    grip(0.25, 0.37, 0.47)
    rf = rng.random()                                                            # fire door: frame round the glass
    for s0, s1, z0, z1 in ((0.02, 0.06, 0.545, 0.795), (0.23, 0.27, 0.545, 0.795),
                           (0.02, 0.27, 0.545, 0.585), (0.02, 0.27, 0.755, 0.795)):
        B("Stahl", s0, s1, -0.015, 0, z0, z1, rf)
    B("Eisen", 0.06, 0.23, -0.004, 0, 0.585, 0.755)                              # firebox back
    B("Ofenglas", 0.06, 0.23, -0.014, -0.011, 0.585, 0.755)
    hc.FIRES.append(dict(base=(x1 - 0.145, yf + 0.008, 0.595 * q), u=(1.0, 0.0), w=0.13, h=0.14 * q, d=0.005,
                         collection=c))  # fire.py; normal (-u_y, u_x) = north, into the room
    grip(0.25, 0.61, 0.73)
    B("Stahl", 0.285, W - 0.02, -0.015, 0, 0.30, 0.43)                           # small door
    B("Stahl", 0.285, W - 0.02, -0.015, 0, 0.445, 0.795)                         # oven door
    B("Eisen", 0.33, W - 0.065, -0.018, -0.015, 0.50, 0.71)                      # its window
    hc.prism(c, o, "Stahl", hc.frame("x"), [(x1 - 0.53 + a, 0.67 * q + b) for a, b in disc(0.025)],
             yf + 0.018, yf + 0.020, rng.random())                               # thermometer
    bar(0.31, W - 0.045, 0.765)
    fx, fy = x1 - 0.14, yf - 0.42                                                # flue over the firebox, up to zc,
    hc.xy_prism(c, o, "Eisen", [(fx + a, fy + b) for a, b in disc(0.07, 16)], 0.885 * q, 0.95 * q, rng.random())
    hc.xy_prism(c, o, "Eisen", [(fx + a, fy + b) for a, b in disc(0.06, 16)], 0.95 * q, zc, rng.random())
    hc.prism(c, o, "Eisen", hc.frame("x"), [(fx + a, zc + b) for a, b in disc(0.06, 16)], yw + 0.01, fy + 0.06,
             rng.random())                                                       # there into the wall,
    hc.prism(c, o, "Eisen", hc.frame("x"), [(fx + a, zc + b) for a, b in disc(0.10, 16)], yw, yw + 0.01,
             rng.random())                                                       # a rosette on its face


def kamin():
    """The Wamsler's chimney (2026-12-30, the user: „über den Wamsler einen Kamindurchbruch und dann außen an der Wand
    entlang ein Kaminrohr raufführen“): the flue through the terrace wall at KAMIN_Z, outside a plate on the plaster and a
    T-piece with a cleaning cap, a double-walled steel pipe 20 cm across, 45 degrees east to KAMIN_X between the storeys (the open
    OG shutter and a rafter stand over the breakthrough), up the wall on two brackets, through the eaves with a flashing,
    1 m over the roof, a rain cap. One object per storey (EG_Kamin, OG_Kamin, Dach_Kamin), so a cutaway takes its part along;
    house only. Own random.Random(1231)."""
    rng, R, x0, x1, y = random.Random(1231), 0.10, HERD[1] - 0.14, KAMIN_X, KAMIN_Y
    zr = hc.roof_top(y)
    top = zr + 1.0

    def pipe(c, o, path, r=R, k=24):                              # a tube along (x, z) points at y, mitred at the bends
        v, n = [], len(path)
        for i, (px, pz) in enumerate(path):
            d = [(b[0] - a[0], b[1] - a[1]) for a, b in zip(path[max(i - 1, 0):i + 1], path[max(i, 1):i + 2])]
            d = [(a / math.hypot(a, b), b / math.hypot(a, b)) for a, b in d]
            tx, tz = sum(a for a, _ in d) / len(d), sum(b for _, b in d) / len(d)
            q = tx * tx + tz * tz                                 # the mitre's normal, stretched by 1 / cos(half the bend)
            for j in range(k):
                a, b = r * math.cos(2 * math.pi * j / k), r * math.sin(2 * math.pi * j / k)
                v.append((px + a * tz / q, y + b, pz - a * tx / q))
        f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n - 1) for j in range(k)]
        hc.add(c, o, "Stahl", v, f + [list(range(k))[::-1], list(range((n - 1) * k, n * k))], rng.random())

    band = lambda c, o, x, z, r=R + 0.006, h=0.03: pipe(c, o, [(x, z - h / 2), (x, z + h / 2)], r)   # a joint's clamp
    T = lambda c, o, p0, p1, prof: hc.turned(c, o, "Stahl", p0, p1, prof, 24, rng.random())

    def bracket(c, o, z):                                         # a clamp and its two arms to a plate on the wall
        band(c, o, x1, z, R + 0.008, 0.04)
        for s in (-1, 1):
            hc.box(c, o, "Stahl", x1 + s * 0.085 - 0.006, x1 + s * 0.085 + 0.006, y + 0.05, -0.006, z - 0.015, z + 0.015, rng.random())
        hc.box(c, o, "Stahl", x1 - 0.11, x1 + 0.11, -0.006, 0.0, z - 0.03, z + 0.03, rng.random())

    c, o = "EG", "EG_Kamin"
    T(c, o, (x0, KUECHE_AT[1] - 0.01, KAMIN_Z), (x0, y, KAMIN_Z), [(0.08, 0), (0.08, 1)])                 # through the wall
    T(c, o, (x0, 0.0, KAMIN_Z), (x0, -0.012, KAMIN_Z), [(0.15, 0), (0.15, 1)])                            # plate outside
    za, zb, zs = KAMIN_Z + 0.13, KAMIN_Z + 0.13 + (x1 - x0), 2.80
    pipe(c, o, [(x0, KAMIN_Z - 0.10), (x0, za), (x1, zb), (x1, zs)])                                      # T-piece, offset
    band(c, o, x0, KAMIN_Z - 0.10, R + 0.008, 0.04)                                                       # cleaning cap
    c, o = "OG", "OG_Kamin"
    pipe(c, o, [(x1, zs), (x1, 4.90)])
    band(c, o, x1, zs)
    band(c, o, x1, 3.85)
    bracket(c, o, 3.20)
    bracket(c, o, 4.35)
    c, o = "Dach", "Dach_Kamin"
    pipe(c, o, [(x1, 4.90), (x1, top)])
    band(c, o, x1, 4.90)
    T(c, o, (x1, y, hc.roof_top(y - 0.20) - 0.02), (x1, y, zr + 0.16), [(0.21, 0), (0.21, 0.15), (R + 0.012, 1)])   # flashing
    for k in range(3):                                                                                    # rain cap
        a = math.radians(90 + 120 * k)
        cx, cy = x1 + 0.09 * math.cos(a), y + 0.09 * math.sin(a)
        hc.box(c, o, "Stahl", cx - 0.006, cx + 0.006, cy - 0.006, cy + 0.006, top - 0.02, top + 0.13, rng.random())
    T(c, o, (x1, y, top + 0.12), (x1, y, top + 0.20), [(0.17, 0), (0.17, 0.1), (0.01, 1)])
    hc.SMOOTH.update(("EG_Kamin", "OG_Kamin", "Dach_Kamin"))


def haube(c, dx, dy):
    """The stainless steel hood over the cooktop (2027-01-02, the user, for the Muldenlüfter): a wall hood as wide as the
    cooktop unit (WK, 90), HAUBE[0] deep, its lower edge at HAUBE[1]: a rim 6 high with four buttons, a sloped canopy and
    the flue box 30 x 26 to the ceiling (ZH); in the rim's underside three grease filters and two lamp discs. Object
    <c>_Haube, a built-in; own random.Random(102)."""
    o, rng, xw, (d, z0) = c + "_Haube", random.Random(102), XW + 0.002, HAUBE       # 2 mm clear of the painted border
    (y0, y1), ym = WK, (WK[0] + WK[1]) / 2
    B = lambda m, xa, xb, ya, yb, za, zb, r: hc.box(c, o, m, xa + dx, xb + dx, ya + dy, yb + dy, za, zb, r)
    r, zr, zk = rng.random(), z0 + 0.06, z0 + 0.30
    for xa, xb, ya, yb in ((xw, xw + 0.02, y0, y1), (xw + d - 0.02, xw + d, y0, y1),                      # the rim
                           (xw + 0.02, xw + d - 0.02, y0, y0 + 0.02), (xw + 0.02, xw + d - 0.02, y1 - 0.02, y1)):
        B("Stahl", xa, xb, ya, yb, z0, zr, r)
    B("Stahl", xw + 0.02, xw + d - 0.02, y0 + 0.02, y1 - 0.02, z0 + 0.015, zr, r)                         # its underside
    ring = lambda x1, ya, yb, z: [(x + dx, y + dy, z) for x, y in ((xw, ya), (x1, ya), (x1, yb), (xw, yb))]
    hc.add(c, o, "Stahl", ring(xw + d, y0, y1, zr) + ring(xw + 0.26, ym - 0.15, ym + 0.15, zk),           # the canopy
           [(3, 2, 1, 0), (4, 5, 6, 7)] + [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)], r)
    B("Stahl", xw, xw + 0.26, ym - 0.15, ym + 0.15, zk, ZH, rng.random())                                 # the flue box
    w = (y1 - y0 - 0.10) / 3
    for k in range(3):                                                                                   # the filters
        ya, rf = y0 + 0.05 + k * w, rng.random()
        B("Metall", xw + 0.06, xw + 0.38, ya + 0.005, ya + w - 0.005, z0 + 0.011, z0 + 0.015, rf)
        for i in range(7):
            x = xw + 0.085 + i * 0.045
            B("Eisen", x - 0.008, x + 0.008, ya + 0.02, ya + w - 0.02, z0 + 0.010, z0 + 0.011, rf)
    for y in (ym - 0.25, ym + 0.25):                                                                     # the lamps (off)
        hc.turned(c, o, "Opalglas", (xw + 0.43 + dx, y + dy, z0 + 0.015), (xw + 0.43 + dx, y + dy, z0 + 0.011),
                  [(0.03, 0), (0.03, 1)], 16, rng.random())
    for k in range(4):                                                                                   # the buttons
        y = ym + (k - 1.5) * 0.035
        hc.turned(c, o, "Eisen", (xw + d + dx, y + dy, z0 + 0.03), (xw + d + 0.004 + dx, y + dy, z0 + 0.03),
                  [(0.008, 0), (0.008, 1)], 12, rng.random())


def hochschraenke(c="EG"):
    """The tall cabinet S (a door, the oven at chest height: black glass door, steel control strip and handle bar, a door
    over it) and the fridge K (its door, a cabinet door over it) on the Flur wall, facing south (HOCH, YH; 2026-12-30: from
    the Nordzeile's end into the Wamsler's former place; 2027-01-01, the user: to the right against the Stube wall, and one
    big Bauernschrank after input/2027-01-01 input/bauernschrank.png: hc.bauernfront(), a post HP wide on its free west side,
    hc.bauernrahmen()), house only. K's upper cabinet leaves the corner to the Abzug (hc.ABZUG, from 1.80 up): 29 deep in
    front of it. Own random.Random(1230)."""
    o, rng, f, yb = c + "_Hochschrank_Kueche", random.Random(1230), YH, 5.847
    P, (x0, x1, x2), za, (zo, zu) = hc.frame("x"), HOCH, 0.218, Z_OVEN
    M, r, (ax, ay, az), xp, zk = "AltkieferZ", rng.random(), hc.ABZUG, x0 - HP, ZH - 0.12
    zt, g = zk - 0.045, f - 0.004                                    # the doors' top; their face, proud of the frame
    hc.box(c, o, M, xp, ax - 0.005, f + 0.02, yb, 0.076, ZH - 0.004, r)   # the carcass, round the Abzug
    hc.box(c, o, M, ax - 0.005, x2, f + 0.02, yb, 0.076, az - 0.005, r)
    hc.box(c, o, M, ax - 0.005, x2, f + 0.02, ay - 0.005, az - 0.005, ZH - 0.004, r)
    r = rng.random()
    hc.box(c, o, M, xp, x0, f, f + 0.02, 0.215, zk, r)               # the post
    hc.box(c, o, "AltkieferX", x0, x2, f, f + 0.02, zt + 0.003, zk, r)   # the board over the doors
    a, b = x0 + 0.003, x1 - 0.003                                    # S
    hc.bauernfront(c, o, P, a, b, g, 1, za, zo - 0.0015, ((za + 0.10, zo - 0.10),), "a", zo - 0.20, rng.random())
    s = rng.random()
    hc.lbox(c, o, "Eisen", P, a, b, f, f + 0.02, zo + 0.0015, zu - 0.09, s)
    hc.lbox(c, o, "Stahl", P, a, b, f, f + 0.02, zu - 0.09 + 0.003, zu, s)
    hc.lbox(c, o, "Stahl", P, a + 0.05, b - 0.05, f + 0.001, f - 0.016, zu - 0.14, zu - 0.12, s)
    hc.bauernfront(c, o, P, a, b, g, 1, zu + 0.0015, zt, ((zu + 0.10, zt - 0.10),), "a", zu + 0.20, rng.random())
    a, b = x1 + 0.003, x2 - 0.003                                    # K
    hc.bauernfront(c, o, P, a, b, g, 1, za, Z_FRIDGE - 0.0015, ((za + 0.10, 0.97), (1.05, Z_FRIDGE - 0.10)), "a", 1.01, rng.random())
    hc.bauernfront(c, o, P, a, b, g, 1, Z_FRIDGE + 0.0015, zt, ((Z_FRIDGE + 0.09, zt - 0.09),), "a", Z_FRIDGE + 0.14, rng.random())
    hc.bauernrahmen(c, o, xp, x2, f, yb, zk, ZH, r, [(xp + 0.05, f + 0.05), (x2 - 0.05, f + 0.05), (xp + 0.05, yb - 0.05)], west=True)


def kueche_neu(c="Kueche", x0=0.0, y0=0.0):
    """The Küche built into collection c with the room's inner SW corner at (x0, y0). The parts draw
    their rnd from their own generator. Returns the dimension lines (sub-model coordinates)."""
    dx, dy = x0 - KUECHE_AT[0], y0 - KUECHE_AT[1]
    rng = random.Random(14)
    o, zp, zc, zt = c + "_Kueche", ZP, ZC, ZT
    B = lambda ob, m, xa, xb, ya, yb, za, zb, r=None: hc.box(c, ob, m, xa + dx, xb + dx, ya + dy, yb + dy, za, zb,
                                                         rng.random() if r is None else r)
    PR = lambda ob, m, pts, za, zb, r=None: hc.xy_prism(c, ob, m, [(x + dx, y + dy) for x, y in pts], za, zb,
                                                     rng.random() if r is None else r)

    # carcasses (x0, x1, y0, y1, plinth inset W/E/S/N), painted like the fronts
    for xa, xb, ya, yb, pl, top in ((XW, XF - 0.02, YS, YB, (0, 0.05, 0, 0), zc),              # Westzeile (#66)
                                    (XF - 0.02, SUED_END, YS, YF - 0.02, (0, 0.05, 0, 0.05), zc),       # Südzeile
                                    (XF - 0.02, NORD_END, YN + 0.02, YB, (-0.05, 0.05, 0.05, 0), zc)):  # Nordzeile (#66)
        B(o, "Front", xa, xb, ya, yb, zp, top)
        B(o, "Fuge", xa + pl[0], xb - pl[1], ya + pl[2], yb - pl[3], 0.005, zp)
    # Mallnitz fronts (hc.mallnitz_front), each with a cup pull: doors near the top, drawers centred; per run (frame
    # axis, front face, side of the carcass, [(from, to, kind)]); the corner behind the Westzeile's fronts is blind
    za, zb, dr = zp + 0.005, zc - 0.005, (0.18, 0.285, 0.285)        # drawer heights, top to bottom
    runs = [("y", XF, -1, [(YF, WK[0], "drawers"), (WK[0], WK[1], "drawers"), (WK[1], YN, "drawers")]),   # #131
            ("x", YF, -1, [(XF, SUED_END, "drawers")]),                    # 2026-12-30: then the Wamsler
            ("x", YN, 1, [(XF, XF + 0.60, "spueler"), (XF + 0.60, XF + 1.20, "door_l"), (XF + 1.20, NORD_END, "drawers")])]
            # the dishwasher bottom left of one standing at the sink (#131; facing north: west)
    for ax, f, s, units in runs:
        sh = (dx, dy) if ax == "x" else (dy, dx)
        P = lambda u, t, z, ax=ax, sh=sh: hc.frame(ax)(u + sh[0], t + sh[1], z)
        for a, b, kind in units:
            a, b = a + 0.003, b - 0.003
            if kind == "drawers":
                z = zb
                for h in dr:
                    hc.mallnitz_front(c, o, P, a, b, f, s, z - h + 0.0015, z - 0.0015, rng.random(),
                                      [((a + b) / 2, z - min(h / 2, 0.07))])
                    z -= h
            else:                                                    # a door: the dishwasher's, the sink's
                grips = {"spueler": [((a + b) / 2, zb - 0.06)], "door_l": [(a + 0.08, zb - 0.06)]}
                hc.mallnitz_front(c, o, P, a, b, f, s, za, zb, rng.random(), grips[kind])
    r = rng.random()                                                # the granite top: one stone, three slabs
    B(o, "Granit", XW, XF + 0.02, YS, YB, zc, zt, r)
    B(o, "Granit", XF + 0.02, SUED_END, YS, YF + 0.02, zc, zt, r)
    B(o, "Granit", XF + 0.02, NORD_END, YN - 0.02, YB, zc, zt, r)
    sx, sy = SPUELE, YB - 0.087                                     # sink: from the drywall
    B(o, "Stahl", sx - 0.23, sx + 0.23, sy - 0.46, sy, zt, zt + 0.003)
    B(o, "Stahl", sx - 0.20, sx + 0.20, sy - 0.40, sy - 0.03, zt + 0.003, zt + 0.004)
    hc.drain("spuele", sx + dx, sy - 0.215 + dy, zt + 0.003)                                # page coordinates (#175)
    B(o, "Stahl", sx - 0.015, sx + 0.015, YB - 0.077, YB - 0.047, zt, zt + 0.26)              # tap
    B(o, "Stahl", sx - 0.01, sx + 0.01, YB - 0.247, YB - 0.077, zt + 0.235, zt + 0.255)
    cx0, cx1, cy0, cy1 = KOCHFELD
    B(o, "Eisen", cx0, cx1, cy0, cy1, zt, zt + 0.005)                                         # cooktop
    for ox, oy, rr in ((0.13, 0.20, 0.08), (0.38, 0.20, 0.06), (0.13, 0.67, 0.06), (0.38, 0.67, 0.09)):   # 90 (#131)
        cx, cy = cx0 + ox, cy0 + oy
        PR(o, "Metall", [(cx + rr * math.cos(math.pi * i / 8), cy + rr * math.sin(math.pi * i / 8))
                         for i in range(16)], zt + 0.005, zt + 0.006)

    haube(c, dx, dy)
    wamsler(c, HERD[1] + dx, KUECHE_AT[1] + dy, KAMIN_Z, random.Random(131))

    f = 0.06                                                        # dimension lines
    P = lambda x, y, z: (x - KUECHE_AT[0], y - KUECHE_AT[1], z)
    wx, wy = KUECHE_AT
    yd = YB + 0.002                                                 # the drywall's face
    return [(P(XF + 0.02 + f, wy, zt), P(XF + 0.02 + f, yd, zt), f"Westzeile {cm(wy, yd)}"),
            (P(wx, YF + 0.02 + f, zt), P(SUED_END, YF + 0.02 + f, zt), f"Südzeile {cm(wx, SUED_END)}"),
            (P(wx, YN - 0.02 - f, zt), P(NORD_END, YN - 0.02 - f, zt), f"Nordzeile {cm(wx, NORD_END)}"),
            (P(SUED_END - 0.15, YF, zt), P(SUED_END - 0.15, YN, zt), f"Innen {cm(XF, NORD_END)} × {cm(YF, YN)}"),
            (P(NORD_END + f, YN - 0.02, zt), P(NORD_END + f, yd, zt), "Arbeitsplatte 62"),
            (P(XF + 0.02 + 2 * f, WK[0], zt), P(XF + 0.02 + 2 * f, WK[1], zt), f"Kochfeld {cm(*WK)}"),
            (P(HERD[0], YF + 0.02 + 2 * f, zt), P(HERD[1], YF + 0.02 + 2 * f, zt), f"Wamsler {cm(*HERD)}"),
            (P(FENSTER[0], wy, FENSTER[2]), P(FENSTER[1], wy, FENSTER[2]), "Fenster 90")]
