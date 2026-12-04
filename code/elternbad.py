"""Frechenlehen – the Bad of Nadine & Till im 1. Stock (issues #3, #33, #134) as a sub-model (web/elternbad.html): the OG
Bad between Waschküche (N) and Schlafzimmer (E), under the window of the south wall. The door to the Schlafzimmer at the
south end of the east wall is a sliding leaf (#134): Milchglas in a pine frame with glazing bars after the Windfang doors, on
a rail on the Bad's side of the wall, built open (parked north over the east wall, so the Rundgang walks through) and
rolled 0.96 south over the opening by SLIDE (the viewer, stage Eingerichtet); the opening has the lining and casing of the
other doors. Entering and walking west, along the right-hand (north) wall, from the east: the toilet (axis 40 from the east
wall), the bidet 60 further west, 20 free to the glass of the first walk-in shower, a second glass, the second shower in the
NW corner: both 90 deep from the north wall and of equal width, the room's limestone floor running through, clad in
limestone like the Bad Großeltern's, the west wall to 2.0, the north wall only to 1.70: that wall is the partition to the
Waschküche, whose top half metre is the Oberlicht (#30, #61; oberlicht(): Milchglas in a pine lining from 1.70 to the
ceiling, its two mullions on the two glass lines, where the panes end), so nothing else on it reaches above 1.70: the second
shower's head sits on the west wall, the first one's hangs from the ceiling (a rain head). Taubenblau tiles behind toilet
and bidet and on the east wall down to the door. On the south (outer) wall west of the window the Waschbecken doppelt 100
under a mirror 100 x 85 in a 10 cm wooden frame with two Wandlampen over it, one more lamp left of the window (seen from
inside).

Pure Python like house_core.py, which imports this module: build_sanitary() calls elternbad_neu() at
ELTERNBAD_AT on the OG floor, build_og() takes the opening (TUER) from here, BATHS_OG the room (ROOM);
house_core.build_elternbad() wraps it at the origin with the pieces of the room's four walls (walls=True)
as the Blueprint of web/elternbad.html. The floor is the house's limestone (BATHS_OG); the sub-model lays the
same slabs itself.
"""
import math
import random
import house_core as hc

ELTERNBAD_AT = (5.59, 0.40)                  # house: the room's inner SW corner
WI, WO, YS, YN = 5.59, 8.59, 0.40, 2.62      # room: west and east (Schlafzimmer wall) faces, south and north faces
ROOM = (WI, WO, YS, YN)
FENSTER = (6.84, 7.72)                       # the window in the south wall (build_og())
TUER = (0.65, 1.58)                          # the opening in the east wall: a sliding leaf (tuer())
OLD_DOOR_DRAWS, OLD_DRAWS = 7, 22            # global random draws of the hinged leaf of #3 (build_og()) and of the fixtures
                                             # of #33 (elternbad_neu()): burnt, so later parts keep their rnd (#134)
SD = 0.90                                    # the showers: 90 deep from the north wall
YP = YN - SD                                 # their front edge (the glass ends there)
TX = WO - 0.40                               # toilet axis on the north wall: 40 from the east wall
BIX, BIW = TX - 0.60, 0.36                   # bidet axis (60 west of the toilet's) and width
GE = BIX - BIW / 2 - 0.20                    # the first shower's east glass: 20 clear of the bidet
GM = (WI + GE) / 2                           # the glass between the showers: both of equal width
HU = 0.30                                    # the second shower's head: 30 from the north wall
SILL = 1.70                                  # north wall (Waschküche): nothing above it, the Oberlicht's sill (#30; #61: half
                                             # as high as the first 1.00, at the ceiling)
OBERLICHT = (WI + 0.10, WO - 0.10)           # the Oberlicht in the north wall: SILL up to the ceiling, 10 cm piers
PFOSTEN = (GM, GE)                           # its two mullions: on the glass lines (the panes end on them)
FY = TUER[1] + 0.07 + 0.01                   # east wall tiles: from 1 cm past the door's casing to the north wall
BW, BD = 1.00, 0.47                          # Waschbecken doppelt: 15 cm clear of the window's reveal
BX = WI + 0.05 + BW / 2                      # its axis, 5 cm off the west wall (basin, mirror and their lamps)
MW, MH, MF, MZ = BW, 0.85, 0.10, 1.17        # mirror: outer width x height, frame width, bottom
LX = (FENSTER[1] + WO) / 2                   # Wandlampe left of the window (seen from inside)
CLAD, ST = 2.0, 0.012                        # shower walls: limestone to 2.0 (as in the Bad Großeltern), slab face
LW, LT, LH = TUER[1] - TUER[0] + 0.04, 0.04, 2.02   # sliding leaf: 2 cm over each edge of the opening, thick, high
TC = WO - 0.04                               # its centre plane: 2 cm in front of the casing's face (1.5 cm), clear of the tiles
SLIDE_BY = (TUER[0] - 0.02) - (TUER[1] + 0.01)   # closing travel along y (negative: south); built parked 1 cm past the opening


def cm(a, b):
    return "%g" % round(abs(b - a) * 100, 1)


def waende(c, dx, dy):
    """The sub-model's pieces of the room's four walls and its floor: south (outer wall, the window with its
    shutters), west (Waschküche
    side), north (Waschküche) and east (Schlafzimmer, with the door); in the house build_og() builds them whole.
    The floor: the limestone slabs of the house's floor_cover() on a dark base, from its own generator."""
    H, zo = hc.Z_OG_TOP - hc.Z_OG, hc.Z_OG
    hc.wall(c, 5.44 + dx, 8.72 + dx, 0.0 + dy, YS + dy, 0.0, H,
            [(FENSTER[0] + dx, FENSTER[1] + dx, 3.62 - zo, 4.60 - zo, "W", 1)], out=-1)
    hc.interior(c, 5.44 + dx, WI + dx, YS + dy, 2.79 + dy, (), 0.0, H)
    hc.interior(c, WI + dx, WO + dx, YN + dy, 2.79 + dy, (), 0.0, H,
                ops=[(OBERLICHT[0] + dx, OBERLICHT[1] + dx, SILL, H, "I")])                # the Oberlicht (#30)
    oberlicht(c, dx, dy, 0.0, H)
    hc.interior(c, WO + dx, 8.72 + dx, YS + dy, 2.79 + dy, [(TUER[0] + dy, TUER[1] + dy)], 0.0, H)
    rng = random.Random(4)
    hc.box(c, c + "_Boden", "Fuge", WI + dx, WO + dx, YS + dy, YN + dy, 0.0, 0.002, rng.random())
    hc.tiles(c, c + "_Bodenbelag", "Kalkstein", WI + dx, WO + dx, YS + dy, YN + dy, 0.002, 0.018, [0.5, 0.4, 0.55, 0.45],
             (0.35, 0.8), 0.006, (), rng)


def oberlicht(c, dx, dy, z0, z1):
    """The Oberlicht (#30) in the north wall's opening (OBERLICHT, cut by the caller as a wall() kind "I" op from
    z0 + SILL to the ceiling z1): a pine lining of the full wall depth (sill and jambs 5 cm, the mullions PFOSTEN
    6 cm, a head board 7 cm under the ceiling), in each of the three fields Milchglas 8 mm in the wall's middle held
    by beads 2 x 2 cm on both sides. Object <c>_Innentueren with the doors' linings: for the plans a built-in, whose
    head board, cut at their room height (2.15), parts the two rooms on the wall line. One rnd for all (the members
    touch, the beads overlap at their corners)."""
    o, r = c + "_Innentueren", random.Random(30).random()
    (a, b), zs, (t0, t1) = OBERLICHT, z0 + SILL, (YN + dy, 2.79 + dy)
    FW, HW, PW, GL, GT, tm = 0.05, 0.07, 0.06, 0.02, 0.004, (t0 + t1) / 2
    B = lambda m, xa, xb, ya, yb, za, zb: hc.box(c, o, m, xa + dx, xb + dx, ya, yb, za, zb, r)
    za, zb = zs + FW, z1 - HW
    B("Innentuer", a, b, t0, t1, zs, za)                                        # sill
    B("Innentuer", a, b, t0, t1, zb, z1)                                        # head, under the ceiling
    members = [(a, a + FW)] + [(p - PW / 2, p + PW / 2) for p in PFOSTEN] + [(b - FW, b)]
    for ma, mb in members:                                                      # jambs, mullions
        B("Innentuer", ma, mb, t0, t1, za, zb)
    for (_, pa), (pb, _) in zip(members, members[1:]):                          # the fields
        B("Milchglas", pa, pb, tm - GT, tm + GT, za, zb)
        for s0, s1 in ((tm + GT, tm + GT + GL), (tm - GT - GL, tm - GT)):       # beads, both sides
            B("Innentuer", pa, pb, s0, s1, za, za + GL)
            B("Innentuer", pa, pb, s0, s1, zb - GL, zb)
            B("Innentuer", pa, pa + GL, s0, s1, za + GL, zb - GL)
            B("Innentuer", pb - GL, pb, s0, s1, za + GL, zb - GL)


def tuer(c, dx, dy, z, rng):
    """The opening's lining (jambs and head 2.5 cm, 12 cm deep in the wall), the casing (7 x 1.5 cm) on the Bad's side and the
    rail above it (Metall, from the wall, y 0.60 .. 2.60) in <c>_Innentueren (one rnd), and the sliding leaf as the object
    <c>_Schiebetuer: pine stiles and rails 9 / 12 cm, Milchglas in 2 x 4 fields (glazing bars 3 cm), flush pulls, on two
    hangers from the rail. Built open (parked north over the wall); SLIDE closes it. Recorded in LEAVES and SLIDING (the plan symbol), not in DOORS (no swing)."""
    o, r, lin, arc, hd = c + "_Innentueren", rng.random(), 0.025, 0.07, hc.DOOR_H
    a, b = TUER[0] + dy, TUER[1] + dy
    B = lambda m, x0, x1, y0, y1, z0, z1, rr=r: hc.box(c, o, m, x0 + dx, x1 + dx, y0, y1, z + z0, z + z1, rr)
    for ya, yb in ((a, a + lin), (b - lin, b)):                                 # jambs, in the wall's depth
        B("Innentuer", WO, WO + 0.12, ya, yb, 0.0, hd)
    B("Innentuer", WO, WO + 0.12, a, b, hd - lin, hd)
    B("Innentuer", WO - 0.015, WO, a - arc, a + lin, 0.0, hd + arc)             # casing
    B("Innentuer", WO - 0.015, WO, b - lin, b + arc, 0.0, hd + arc)
    B("Innentuer", WO - 0.015, WO, a - arc, b + arc, hd - lin, hd + arc)
    B("Metall", WO - 0.045, WO, TUER[0] + dy - 0.05, 2.60 + dy, hd + 0.085, hd + 0.11, 0.5)   # the rail
    ol, rl = c + "_Schiebetuer", 0.8 + 0.2 * rng.random()
    la = b + 0.01                                                               # y of the leaf's south end, parked
    zl = 0.03

    def part(w0, w1, d0, d1, za, zb, rr=rl, m="Innentuer"):                     # leaf-local: w along y from its south end
        hc.box(c, ol, m, TC + d0 + dx, TC + d1 + dx, la + w0, la + w1, z + zl + za, z + zl + zb, rr)

    st, rt, rb = 0.09, 0.09, 0.12
    part(0, st, -LT / 2, LT / 2, 0, LH); part(LW - st, LW, -LT / 2, LT / 2, 0, LH)           # stiles
    part(st, LW - st, -LT / 2, LT / 2, 0, rb); part(st, LW - st, -LT / 2, LT / 2, LH - rt, LH)   # rails
    g0, g1 = rb, LH - rt
    part(st, LW - st, -0.003, 0.003, g0, g1, 0.3, "Milchglas")
    part(LW / 2 - 0.015, LW / 2 + 0.015, -0.015, 0.015, g0, g1)                                # glazing bars
    for k in (1, 2, 3):
        zk = g0 + (g1 - g0) * k / 4
        part(st, LW - st, -0.015, 0.015, zk - 0.015, zk + 0.015)
    part(0.06, 0.075, -LT / 2 - 0.015, -LT / 2, 0.92, 1.22, 0.5, "Eisen")                    # pulls: bar on the room face,
    part(0.05, 0.085, LT / 2, LT / 2 + 0.004, 0.97, 1.17, 0.5, "Eisen")                       # flush plate on the wall face
    for w in (0.12, LW - 0.15):                                                              # hangers to the rail
        part(w, w + 0.03, -0.005, 0.005, LH, LH + 0.045, 0.5, "Metall")
    hc.SLIDE[ol] = (0.0, SLIDE_BY, 0.0)
    hc.LEAVES.append((c, [(TC - LT / 2 + dx, la, z + zl), (TC + LT / 2 + dx, la + LW, z + zl + LH)]))
    hc.SLIDING.append(dict(c=c, leaf=((TC - LT / 2 + dx, la), (TC + LT / 2 + dx, la + LW)), by=(0.0, SLIDE_BY)))


def elternbad_neu(c="Elternbad", x0=0.0, y0=0.0, z=0.0, walls=False):
    """The Bad Nadine & Till built into collection c with the room's inner SW corner at (x0, y0) on floor z;
    with walls (the sub-model) also the four wall pieces. Mirror, limestone, door and bidet draw from their own
    generators, toilet and showers from the global stream, which is set back to what the fixtures of #33 drew
    (OLD_DRAWS), so parts built later keep their rnd. Returns the dimension lines (sub-model coordinates)."""
    dx, dy = x0 - ELTERNBAD_AT[0], y0 - ELTERNBAD_AT[1]
    if walls:
        waende(c, dx, dy)
    state = random.getstate()
    rng = random.Random(3)
    tuer(c, dx, dy, z, random.Random(134))

    # south wall, west of the window: the double basin, the mirror and two lamps above it; a lamp left of the window
    hc.waschbecken(c, BX + dx, YS + dy, 0, 1, BW, BD, 2, z=z)
    hc.wood_mirror(c, BX + dx, YS + dy, 0, 1, MW, MH, MF, z + MZ, rng)
    for d in (-MW / 4, MW / 4):
        hc.wandlampe(c, BX + d + dx, YS + dy, 0, 1, z + hc.WANDLAMPE_SPIEGEL_H)
    hc.wandlampe(c, LX + dx, YS + dy, 0, 1, z + hc.WANDLAMPE_H)
    # north wall: the two walk-in showers (no tray: the limestone floor runs through; limestone on the west wall behind the
    # second one and on the north wall behind both, to SILL; the second head on the west wall's slabs, the first a rain head
    # in the ceiling), toilet and bidet on the north wall's tiles
    hc.limestone(c, False, WI + dx, 1, YP + dy, YN + dy, z + 0.018, z + CLAD, rng)
    hc.limestone(c, True, YN + dy, -1, WI + ST + dx, GE - 0.005 + dx, z + 0.018, z + SILL, rng)
    hc.shower(c, WI + dx, GM + dx, YP + dy, YN + dy, [(GM + dx, YP + dy, GM + dx, YN + dy)],
              (WI + ST + dx, YN - HU + dy, 1, 0), z=z, tray=False)
    hc.shower(c, GM + dx, GE + dx, YP + dy, YN + dy, [(GE + dx, YP + dy, GE + dx, YN + dy)], None, z=z, tray=False)
    o, zc, cx, cy = c + "_Sanitaer", z + hc.Z_OG_TOP - hc.Z_OG, (GM + GE) / 2 + dx, YN - 0.45 + dy
    hc.xy_prism(c, o, "Metall", [(cx + 0.12 * math.cos(2 * math.pi * i / 16), cy + 0.12 * math.sin(2 * math.pi * i / 16))
                                 for i in range(16)], zc - 0.03, zc - 0.01, 0.5)                 # rain head
    hc.box(c, o, "Metall", cx - 0.012, cx + 0.012, cy - 0.012, cy + 0.012, zc - 0.01, zc, 0.5)   # its drop pipe
    hc.toilet(c, TX + dx, YN + dy, 0, -1, z=z)
    hc.bidet(c, BIX + dx, YN + dy, 0, -1, z=z)
    hc.wainscot(c, z, GE + 0.006 + dx, WO + dx, FY + dy, YN + dy, (WO + dx, WO + dx), sides="ne")
    hc.restream(state, OLD_DRAWS)

    # dimension lines (sub-model coordinates)
    S = lambda xa, ya, za, xb, yb, zb, s: ((xa - ELTERNBAD_AT[0], ya - ELTERNBAD_AT[1], za),
                                           (xb - ELTERNBAD_AT[0], yb - ELTERNBAD_AT[1], zb), s)
    f, top, yf = 0.02, 2.10, YN - 0.75
    ma, mb = BX - MW / 2, BX + MW / 2
    return [S(WI, YN - 0.05, top, GM, YN - 0.05, top, f"Dusche 2 {cm(WI, GM)}"),
            S(GM, YN - 0.05, top, GE, YN - 0.05, top, f"Dusche 1 {cm(GM, GE)}"),
            S(GM + 0.05, YP, f, GM + 0.05, YN, f, f"Glas {cm(YP, YN)}"),
            S(GE + 0.05, YP, f, GE + 0.05, YN, f, f"Glas {cm(YP, YN)}"),
            S(GE, yf, f, BIX - BIW / 2, yf, f, cm(GE, BIX - BIW / 2)),
            S(BIX - BIW / 2, yf, f, BIX + BIW / 2, yf, f, f"Bidet {cm(0, BIW)}"),
            S(BIX + BIW / 2, yf, f, TX - 0.20, yf, f, cm(BIX + BIW / 2, TX - 0.20)),
            S(TX - 0.20, yf, f, TX + 0.20, yf, f, f"WC {cm(0, 0.40)}"),
            S(TX + 0.20, yf, f, WO, yf, f, cm(TX + 0.20, WO)),
            S(ma, YS + BD + 0.25, f, mb, YS + BD + 0.25, f, f"Doppelwaschbecken {cm(ma, mb)}"),
            S(ma, YS + 0.05, MZ + MH + 0.05, mb, YS + 0.05, MZ + MH + 0.05, f"Spiegel {cm(ma, mb)} × {cm(0, MH)}"),
            S(ma - 0.05, YS + 0.06, 0.0, ma - 0.05, YS + 0.06, MZ, f"UK {cm(0, MZ)}"),
            S(FENSTER[0], YS + 0.05, top, FENSTER[1], YS + 0.05, top, f"Fenster {cm(*FENSTER)}"),
            S(WO - 0.05, YS, f, WO - 0.05, TUER[0], f, cm(YS, TUER[0])),
            S(WO - 0.05, TUER[0], f, WO - 0.05, TUER[1], f, f"Tür {cm(*TUER)}"),
            S(WI, 1.4, top, WO, 1.4, top, f"Raumbreite {cm(WI, WO)}"),                 # the room (request 2026-11-25:
            S(WI + 0.30, YS, top, WI + 0.30, YN, top, f"Raumtiefe {cm(YS, YN)}")]    # every bath sub-model)
