"""Frechenlehen – the Bad Großeltern (EG, NW corner) as a sub-model (web/bad.html), after the user's
sketch input/2026-11-08 input/plan_grosseltern_bad.jpeg, the agreed drawing input/2026-11-08 input/grosseltern_v4.svg,
variant B of input/2026-11-28 input/bad_grosseltern_optionen.svg (#63) and, since issue #66,
input/2026-12-01 input/bad_grosseltern_v3.svg. In the south WC and shower in one room as in the Duschbad by the back
hall (code/gaeste_wc.py): a walk-in shower 90 x 142 in the west (no tray: the limestone floor runs through; limestone
on its walls to 2.0, the WC window in the west wall left free, the head on the south wall), a glass pane 75 from the
south wall on its east side, the entry north of it; the toilet east of it, Taubenblau tiles on the south and east wall.
Issue #135: the wall that closed this niche off from the rest of the room (12 cm, with its door) is gone, so the room is
one; its stone floor and the tiles run to where the wall stood (NICHE), oak north of that. On the west wall a Waschbecken
doppelt 120 stands partly south of the west window, partly in front of it (the window's lower part: the basin's back
strip in front of the glass), under a wood mirror 50 x 85 with two Wandlampen on the wall piece south of the window; the
window WESTFENSTER (since #135 25 % narrower from its south end: 111.4 wide, sill 0.75, up to the ceiling like the OG's
west windows) is built by build_eg(). The north window is gone: along the whole north wall, from the west wall to the
shaft, one Schrankwand of pine (replacing Schrank and Kommode). The floor: limestone to NICHE, oak elsewhere (#86).

Pure Python like house_core.py, which imports this module: build_eg() calls bad_neu() at BAD_AT;
house_core.build_bad() wraps it at the origin as the Blueprint of web/bad.html. Everything is
axis-aligned and built straight into the given collection, so the house and the sub-model are the
same parts, only translated. The outer walls stay in build_eg(); the sub-model brings the pieces of its four walls.
"""
import math, random
import house_core as hc

BAD_AT = (0.31, 8.656)                       # house: the room's inner SW corner
W, D = 2.048, 3.817                          # room (x, y); ceiling hc.Z_EG_TOP
NICHE = 1.42                                 # the WC / shower zone's depth: to the north face of the 12 cm wall that closed it
                                             # off till #135 (the east wall's opening starts there, the stone floor ends there)
XS, GL = 0.90, 0.75                          # shower (#66: in the west, 0 .. XS, 90): glass line, glass from the
                                             # south wall; the head on the south wall in the shower's middle
TX = (XS + W) / 2                            # the toilet's axis, centred between the glass and the east wall
WCF = (9.12, 9.69, 1.57)                     # the WC window in the west wall (house y, sill; build_eg): left free
WESTFENSTER = (10.285 + 0.25 * 1.485, 10.285 + 1.485, 0.75)   # the west window (house y, sill; head the EG ceiling;
                                             # build_eg): #66 148.5 wide, #135 25 % off its south end, north edge kept
BS, BW, BD = 10.10 - BAD_AT[1], 1.20, 0.47   # Waschbecken doppelt on the west wall: its south end (y; 14 cm north of the
                                             # shower's stone), width, depth; its north end stands under the window
MW, MH, MF, MZ = 0.50, 0.85, 0.08, 1.17      # its mirror on the wall piece south of the window: outer width x height, frame
                                             # width, bottom (as the Gästebad's)
SD, SH = 0.60, 2.385                         # Schrankwand along the north wall: depth, height (15 mm under the ceiling,
                                             # so it is no wall in the room sections: house_core.room_parts)
SCHACHT_X = 2.04                             # the shaft's west face (house x; build_eg): the Schrankwand stays 5 mm clear of it
SWW = SCHACHT_X - 0.005 - BAD_AT[0]          # its width: from the west wall to there
CLAD, ST = 2.0, 0.012                        # shower's limestone cladding height, slab face
OLD_DRAWS = 10                               # global draws of bad_neu till #63 (burnt: later parts keep their rnd)


def cm(a, b):
    return "%g" % round(abs(b - a) * 100, 1)


def waende(c, dx, dy):
    """The sub-model's pieces of the room's four walls (#99): south (the Flur wall), west (outer wall, the WC window
    and the big window), north (outer wall, closed since #135, the shaft in the NE corner) and east (the Heizraum
    side, open from the niche's end to the shaft); in the house build_eg() builds them whole."""
    z1 = hc.Z_EG_TOP
    hc.interior(c, 0.31 + dx, 2.358 + dx, 8.506 + dy, BAD_AT[1] + dy)
    hc.wall(c, 0.0 + dx, 0.31 + dx, 8.506 + dy, 12.473 + dy, 0.0, z1,
            [(WCF[0] + dy, WCF[1] + dy, WCF[2], 2.17, "W"), (*(v + dy for v in WESTFENSTER[:2]), WESTFENSTER[2], z1, "W")], out=-1)
    hc.wall(c, 0.0 + dx, 2.358 + dx, 12.473 + dy, hc.D_OUT + dy, 0.0, z1)
    hc.interior(c, 2.358 + dx, 2.657 + dx, 8.506 + dy, 12.473 + dy, [(BAD_AT[1] + NICHE + dy, 12.33 + dy)])
    hc.box(c, c + "_Waende", "Putz", SCHACHT_X + dx, 2.358 + dx, 12.12 + dy, 12.471 + dy, 0.0, z1)    # the shaft


def bad_neu(c="Bad", x0=0.0, y0=0.0, walls=False):
    """The Bad Großeltern with its WC / shower zone, built into collection c with the room's inner SW corner at
    (x0, y0). The parts draw their rnd from their own generator; the walls, toilet and shower of the former builds
    drew from the global stream, which is then set to where the bathroom till #63 left it (OLD_DRAWS). Returns the
    dimension lines (sub-model coordinates). With walls (the sub-model, #99) also the four wall pieces."""
    if walls:
        waende(c, x0 - BAD_AT[0], y0 - BAD_AT[1])
    st, rng = random.getstate(), random.Random(5)
    YI = NICHE                                       # the shower's and WC's depth (#135: to where the front wall stood)

    # walk-in shower in the west (#66): limestone on the west wall (the WC window left free above its sill) and on the
    # south wall; the head on the south wall, the pane on its east side
    sill, (wa, wb) = WCF[2], (WCF[0] - BAD_AT[1], WCF[1] - BAD_AT[1])
    hc.limestone(c, False, x0, 1, y0, y0 + YI, 0.018, sill, rng)
    for ya, yb in ((0.0, wa), (wb, YI)):
        hc.limestone(c, False, x0, 1, y0 + ya, y0 + yb, sill, CLAD, rng)
    hc.limestone(c, True, y0, 1, x0 + ST, x0 + XS - 0.005, 0.018, CLAD, rng)
    hc.shower(c, x0, x0 + XS, y0, y0 + YI, [(x0 + XS, y0 + 0.012, x0 + XS, y0 + GL)], (x0 + XS / 2, y0 + ST, 0, 1),
              tray=False)

    # the WC east of it: the toilet on the south wall, Taubenblau tiles on the south wall from the glass and on the
    # east wall (to the jamb of its opening)
    hc.toilet(c, x0 + TX, y0, 0, 1)
    hc.wainscot(c, 0.0, x0 + XS, x0 + W, y0, y0 + YI, None, sides="se")

    # the west wall (#135): Waschbecken doppelt from BS north, under the window; the mirror on the wall piece south of the
    # window over the southern mixer, two Wandlampen over it (as the Gästebad)
    my = (BS + WESTFENSTER[0] - BAD_AT[1]) / 2
    hc.waschbecken(c, x0, y0 + BS + BW / 2, 1, 0, BW, BD, 2, rng=random.Random(rng.random()))
    hc.wood_mirror(c, x0, y0 + my, 1, 0, MW, MH, MF, MZ, rng)
    for k in range(2):
        hc.wandlampe(c, x0, y0 + my - MW / 2 + MW * (k + 0.5) / 2, 1, 0, hc.WANDLAMPE_SPIEGEL_H)

    # north wall: the Schrankwand, from the west wall to the shaft
    schrankwand(c, x0, y0 + D, rng)

    floor(c, x0, y0)
    hc.restream(st, OLD_DRAWS)
    f, top = 0.02, 2.10
    wy = WESTFENSTER[0] - BAD_AT[1], WESTFENSTER[1] - BAD_AT[1]
    return [((0, 0.05, top), (XS, 0.05, top), f"Dusche {cm(0, XS)}"),
            ((XS + 0.05, 0, top), (XS + 0.05, GL, top), f"Glas {cm(0, GL)}"),
            ((XS + 0.05, GL, top), (XS + 0.05, YI, top), f"Einstieg {cm(GL, YI)}"),
            ((W - 0.08, 0, f), (W - 0.08, YI, f), f"{cm(0, YI)} tief"),
            ((BD + 0.05, BS, 0.85), (BD + 0.05, BS + BW, 0.85), f"Doppelwaschbecken {cm(0, BW)}"),
            ((0.06, my - MW / 2, MZ + MH + 0.05), (0.06, my + MW / 2, MZ + MH + 0.05), f"Spiegel {cm(0, MW)} × {cm(0, MH)}"),
            ((0.05, wy[0], top), (0.05, wy[1], top), f"Westfenster {cm(*wy)}"),
            ((0, D - SD - 0.05, top), (SWW, D - SD - 0.05, top), f"Schrankwand {cm(0, SWW)}"),
            ((0, 2.60, top + 0.15), (W, 2.60, top + 0.15), f"Raumbreite {cm(0, W)}"),   # the room (request
            ((W - 0.30, 0, top + 0.15), (W - 0.30, D, top + 0.15), f"Raumtiefe {cm(0, D)}")]   # 2026-11-25)


def schrankwand(c, x0, yn, rng):
    """The Schrankwand along the north wall (#135, instead of Schrank and Kommode): SWW x SD, SH high, west side on the
    west wall (x0), back on the north wall (yn); two bays of two pine doors with a raised panel above and below, on a
    recessed plinth, a turned knob on each door's stile towards its bay's middle. Object <c>_Moebel (furniture)."""
    o, r, rf, t = c + "_Moebel", rng.random(), rng.random(), 0.02
    B = lambda xa, xb, ya, yb, za, zb, rr, m="Innentuer": hc.box(c, o, m, x0 + xa, x0 + xb, yn - yb, yn - ya, za, zb, rr)
    B(0.0, SWW, 0.0, 0.01, 0.08, SH, r)                                        # back
    d = SD - 0.007                                                             # the doors' face, their panels to SD
    for xa in (0.0, SWW - t):
        B(xa, xa + t, 0.01, d - t, 0.014, SH, r)                               # sides, on the floor
    B((SWW - t) / 2, (SWW + t) / 2, 0.01, d - t, 0.08 + t, SH - t, r)          # the bays' divider
    B(t, SWW - t, 0.01, d - t, SH - t, SH, r, "Stufe")                         # top
    B(t, SWW - t, 0.01, d - t, 0.08, 0.08 + t, r, "Stufe")                     # bottom
    B(t, SWW - t, 0.05, d - t - 0.04, 0.0, 0.08, r, "Stufe")                   # plinth, set back
    w = SWW / 4
    for k in range(4):                                                         # doors
        xa, xb = k * w + 0.003, (k + 1) * w - 0.003
        B(xa, xb, d - t, d, 0.083, SH - 0.003, rf)
        for za, zb in ((0.25, 1.10), (1.25, 2.20)):                            # their two raised panels
            B(xa + 0.08, xb - 0.08, d - 0.001, SD, za, zb, rf)
        u = xb - 0.05 if k % 2 == 0 else xa + 0.05                             # knob towards the bay's middle
        hc.turned(c, o, "Eisen", (x0 + u, yn - d, 1.05), (x0 + u, yn - d - 0.025, 1.05),
                  [(0.006, 0), (0.008, 0.4), (0.012, 0.7), (0.004, 1)], k=12, rnd=rf)


def floor(c, x0, y0):
    """The room's floor, last and from its own generator (the parts before keep their rnd): limestone in the niche zone
    (#61, own generator) up to NICHE and oak everywhere north of it (#86: no limestone strip along the west wall any
    more); slabs and planks as the house's floor_cover(), through to NICHE since the front wall is gone (#135). A dark
    base under the joints (in the house inside EG_Boden)."""
    rng = random.Random(7)
    hc.box(c, c + "_Boden", "Fuge", x0, x0 + W, y0, y0 + D, 0.0, 0.002, rng.random())
    hc.tiles(c, c + "_Bodenbelag", "Eiche", x0, x0 + W, y0 + NICHE, y0 + D, 0.002, 0.014, [0.2], (1.2, 2.4),
             0.003, [], rng)
    hc.tiles(c, c + "_Bodenbelag", "Kalkstein", x0, x0 + W, y0, y0 + NICHE, 0.002, 0.018,
             [0.5, 0.4, 0.55, 0.45], (0.35, 0.8), 0.006, [], random.Random(61))
