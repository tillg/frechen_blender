"""Frechenlehen – the Bad Großeltern (EG, NW corner) as a sub-model (web/bad.html), after the user's
sketch input/2026-11-08 input/plan_grosseltern_bad.jpeg, the agreed drawing input/2026-11-08 input/grosseltern_v4.svg,
variant B of input/2026-11-28 input/bad_grosseltern_optionen.svg (#63) and, since issue #66,
input/2026-12-01 input/bad_grosseltern_v3.svg. In the south a niche, 1.30 clear behind its 12 cm front wall, WC and
shower in one room as in the Duschbad by the back hall (code/gaeste_wc.py): a walk-in shower 90 x 130 in the west (no
tray: the niche's limestone runs through; limestone on its walls to 2.0, the WC window in the west wall left free, the
head on the south wall), a glass pane 75 from the south wall on its east side, the entry 55 north of it; the toilet
east of it, Taubenblau tiles on the south and east wall. The front wall is closed but for a hinged door 86 at its east
end (10 cm jamb, hinged east, open 90 deg into the Bad). The room north of it: on the front wall's north face the
Waschbecken einzeln 60 under a wood mirror 80 x 85 with two Wandlampen (as the OG Gästebad); on the north wall a
Schrank in the NW corner and a Kommode under the north window (FENSTER, sill 1.00); the west wall carries the window
WESTFENSTER (#66: 148.5 wide, sill 0.75, up to the ceiling like the OG's west windows), built by build_eg(). The
floor: limestone in the niche, oak elsewhere (#86).

Pure Python like house_core.py, which imports this module: build_eg() calls bad_neu() at BAD_AT;
house_core.build_bad() wraps it at the origin as the Blueprint of web/bad.html. Everything is
axis-aligned and built straight into the given collection, so the house and the sub-model are the
same parts, only translated. Unlike the Ofen and the desk it brings a wall of its own (the niche's front wall with
its door); the outer walls stay in build_eg().
"""
import math, random
import house_core as hc

BAD_AT = (0.31, 8.656)                       # house: the room's inner SW corner
W, D = 2.048, 3.817                          # room (x, y); ceiling hc.Z_EG_TOP
NICHE, NW = 1.42, 0.12                       # niche to its front wall's north face (#63: 1.30 clear), the wall's thickness
XS, GL = 0.90, 0.75                          # shower (#66: in the west, 0 .. XS, 90): glass line, glass from the
                                             # south wall; the head on the south wall in the shower's middle
TX = (XS + W) / 2                            # the toilet's axis, centred between the glass and the east wall
WCF = (9.12, 9.69, 1.57)                     # the WC window in the west wall (house y, sill; build_eg): left free
DA, DB = W - 0.10 - 0.86, W - 0.10           # the niche's door (#66): opening 86, 10 cm jamb to the east wall
FENSTER = (1.109, 2.008, 1.0, 2.0, "W", 1)   # the north window (house x; build_eg), the french door till 2026-11-25
WESTFENSTER = (10.285, 10.285 + 1.485, 0.75)  # the west window (house y, sill; head the EG ceiling; build_eg): #66 148.5
                                             # wide (75 % of #63's 198), its south edge kept
BX, BW, BD = 0.50, 0.60, 0.47                # Waschbecken einzeln on the front wall's north face: axis (x), width, depth
MW, MH, MF, MZ = 0.80, 0.85, 0.08, 1.17      # its mirror: outer width x height, frame width, bottom (as the Gästebad's)
SW, SD, SH = 0.60, 0.60, 2.00                # Schrank in the NW corner: width (x), depth, height
SCHACHT_X = 2.04                             # the shaft's west face (house x; build_eg): the Kommode stays 5 mm clear of it
KW, KD, KH = 1.00, 0.45, 0.85                # Kommode under the north window (#74: centred on it, but shifted west off the shaft)
KX = min((FENSTER[0] + FENSTER[1]) / 2, SCHACHT_X - 0.005 - KW / 2) - BAD_AT[0]   # its axis (x)
CLAD, ST = 2.0, 0.012                        # shower's limestone cladding height, slab face
OLD_DRAWS = 10                               # global draws of bad_neu till #63 (burnt: later parts keep their rnd)


def cm(a, b):
    return "%g" % round(abs(b - a) * 100, 1)


def waende(c, dx, dy):
    """The sub-model's pieces of the room's four walls (#99): south (the Flur wall), west (outer wall, the WC window
    and the big window), north (outer wall, the window with its shutters, the shaft in the NE corner) and east (the
    Heizraum side, open from the niche front to the shaft); in the house build_eg() builds them whole."""
    z1 = hc.Z_EG_TOP
    hc.interior(c, 0.31 + dx, 2.358 + dx, 8.506 + dy, BAD_AT[1] + dy)
    hc.wall(c, 0.0 + dx, 0.31 + dx, 8.506 + dy, 12.473 + dy, 0.0, z1,
            [(WCF[0] + dy, WCF[1] + dy, WCF[2], 2.17, "W"), (*(v + dy for v in WESTFENSTER[:2]), WESTFENSTER[2], z1, "W")], out=-1)
    hc.wall(c, 0.0 + dx, 2.358 + dx, 12.473 + dy, hc.D_OUT + dy, 0.0, z1,
            [(FENSTER[0] + dx, FENSTER[1] + dx, *FENSTER[2:])], out=+1)
    hc.interior(c, 2.358 + dx, 2.657 + dx, 8.506 + dy, 12.473 + dy, [(BAD_AT[1] + NICHE + dy, 12.33 + dy)])
    hc.box(c, c + "_Waende", "Putz", SCHACHT_X + dx, 2.358 + dx, 12.12 + dy, 12.471 + dy, 0.0, z1)    # the shaft


def bad_neu(c="Bad", x0=0.0, y0=0.0, walls=False):
    """The Bad Großeltern with its niche, built into collection c with the room's inner SW corner at
    (x0, y0). The parts draw their rnd from their own generator; wall, door, toilet and shower draw from the global
    stream, which is then set to where the bathroom till #63 left it (OLD_DRAWS). Returns the dimension lines
    (sub-model coordinates). With walls (the sub-model, #99) also the four wall pieces."""
    if walls:
        waende(c, x0 - BAD_AT[0], y0 - BAD_AT[1])
    st, rng = random.getstate(), random.Random(5)
    YI = NICHE - NW                                  # the niche's clear depth (front wall's south face)

    # the niche's front wall, closed but for its door at the east end (#66): hinged east, open 90 deg into the Bad
    hc.interior(c, x0, x0 + W, y0 + YI, y0 + NICHE, [(x0 + DA, x0 + DB, 1, "b", False)])

    # walk-in shower in the west (#66): limestone on the west wall (the WC window left free above its sill), on the
    # south wall and on the front wall's south face to the glass; the head on the south wall, the pane on its east side
    sill, (wa, wb) = WCF[2], (WCF[0] - BAD_AT[1], WCF[1] - BAD_AT[1])
    hc.limestone(c, False, x0, 1, y0, y0 + YI, 0.018, sill, rng)
    for ya, yb in ((0.0, wa), (wb, YI)):
        hc.limestone(c, False, x0, 1, y0 + ya, y0 + yb, sill, CLAD, rng)
    hc.limestone(c, True, y0, 1, x0 + ST, x0 + XS - 0.005, 0.018, CLAD, rng)
    hc.limestone(c, True, y0 + YI, -1, x0 + ST, x0 + XS - 0.005, 0.018, CLAD, rng)
    hc.shower(c, x0, x0 + XS, y0, y0 + YI, [(x0 + XS, y0 + 0.012, x0 + XS, y0 + GL)], (x0 + XS / 2, y0 + ST, 0, 1),
              tray=False)

    # the WC east of it: the toilet on the south wall, Taubenblau tiles on the south wall from the glass and on the
    # east wall
    hc.toilet(c, x0 + TX, y0, 0, 1)
    hc.wainscot(c, 0.0, x0 + XS, x0 + W, y0, y0 + YI, None, sides="se")

    # the front wall's north face: Waschbecken einzeln, the mirror above it, two Wandlampen over it (as the Gästebad)
    hc.waschbecken(c, x0 + BX, y0 + NICHE, 0, 1, BW, BD, 1, rng=random.Random(rng.random()))
    hc.wood_mirror(c, x0 + BX, y0 + NICHE, 0, 1, MW, MH, MF, MZ, rng)
    for k in range(2):
        hc.wandlampe(c, x0 + BX - MW / 2 + MW * (k + 0.5) / 2, y0 + NICHE, 0, 1, hc.WANDLAMPE_SPIEGEL_H)

    # north wall: the Schrank in the NW corner, the Kommode under the north window
    schrank(c, x0, y0 + D, rng)
    kommode(c, x0 + KX, y0 + D, rng)

    floor(c, x0, y0)
    hc.restream(st, OLD_DRAWS)
    f, top = 0.02, 2.10
    ba, bb, ma, mb = BX - BW / 2, BX + BW / 2, BX - MW / 2, BX + MW / 2
    return [((0, 0.05, top), (XS, 0.05, top), f"Dusche {cm(0, XS)}"),
            ((XS + 0.05, 0, top), (XS + 0.05, GL, top), f"Glas {cm(0, GL)}"),
            ((XS + 0.05, GL, top), (XS + 0.05, YI, top), f"Einstieg {cm(GL, YI)}"),
            ((W - 0.08, 0, f), (W - 0.08, YI, f), f"{cm(0, YI)} tief"),
            ((DA, NICHE + 0.95, f), (DB, NICHE + 0.95, f), f"Tür {cm(DA, DB)}"),
            ((ba, NICHE + BD + 0.05, 0.85), (bb, NICHE + BD + 0.05, 0.85), f"HWB {cm(ba, bb)}"),
            ((ma, NICHE + 0.06, MZ + MH + 0.05), (mb, NICHE + 0.06, MZ + MH + 0.05), f"Spiegel {cm(ma, mb)} × {cm(0, MH)}"),
            ((0, D - SD - 0.05, SH + 0.05), (SW, D - SD - 0.05, SH + 0.05), f"Schrank {cm(0, SW)}"),
            ((KX - KW / 2, D - KD - 0.05, KH + 0.05), (KX + KW / 2, D - KD - 0.05, KH + 0.05), f"Kommode {cm(0, KW)}"),
            ((0, 2.60, top + 0.15), (W, 2.60, top + 0.15), f"Raumbreite {cm(0, W)}"),   # the room (request
            ((W - 0.30, 0, top + 0.15), (W - 0.30, D, top + 0.15), f"Raumtiefe {cm(0, D)}")]   # 2026-11-25)


def schrank(c, x0, yn, rng):
    """The Schrank in the NW corner (#66): SW x SD, SH high, west side on the west wall (x0), back on the north wall
    (yn), one pine door facing south on a recessed plinth, a turned knob. Object <c>_Moebel (furniture)."""
    o, r, rf, t = c + "_Moebel", rng.random(), rng.random(), 0.02
    B = lambda xa, xb, ya, yb, za, zb, rr, m="Innentuer": hc.box(c, o, m, x0 + xa, x0 + xb, yn - yb, yn - ya, za, zb, rr)
    B(0.0, SW, 0.0, 0.01, 0.08, SH, r)                                         # back
    d = SD - 0.007                                                             # the door's face, its panels to SD
    for xa in (0.0, SW - t):
        B(xa, xa + t, 0.01, d - t, 0.0, SH, r)                                 # sides
    B(t, SW - t, 0.01, d - t, SH - t, SH, r, "Stufe")                          # top
    B(t, SW - t, 0.01, d - t, 0.08, 0.08 + t, r, "Stufe")                      # bottom
    B(t, SW - t, 0.05, d - t - 0.04, 0.0, 0.08, r, "Stufe")                    # plinth, set back
    B(0.003, SW - 0.003, d - t, d, 0.083, SH - 0.003, rf)                      # door
    for za, zb in ((0.25, 0.95), (1.10, 1.85)):                                # its two raised panels
        B(0.08, SW - 0.08, d - 0.001, SD, za, zb, rf)
    hc.turned(c, o, "Eisen", (x0 + SW - 0.05, yn - d, 1.02), (x0 + SW - 0.05, yn - d - 0.025, 1.02),
              [(0.006, 0), (0.008, 0.4), (0.012, 0.7), (0.004, 1)], k=12, rnd=rf)


def kommode(c, xm, yn, rng):
    """The Kommode under the north window (#66): KW x KD, KH high, centred on xm with its back on the north wall (yn),
    three pine drawers facing south, each with two turned knobs, on a recessed plinth. Object <c>_Moebel (furniture)."""
    o, r, rf, t, w = c + "_Moebel", rng.random(), rng.random(), 0.02, KW / 2
    B = lambda xa, xb, ya, yb, za, zb, rr, m="Innentuer": hc.box(c, o, m, xm + xa, xm + xb, yn - yb, yn - ya, za, zb, rr)
    B(-w, w, 0.0, 0.01, 0.08, KH - t, r)                                       # back
    for xa in (-w, w - t):
        B(xa, xa + t, 0.01, KD - t, 0.0, KH - t, r)                            # sides
    B(-w, w, 0.0, KD, KH - t, KH, r, "Stufe")                                  # top
    B(-w + t, w - t, 0.05, KD - t - 0.04, 0.0, 0.08, r, "Stufe")               # plinth, set back
    for za, zb in ((0.08, 0.30), (0.30, 0.58), (0.58, KH - t)):                # three drawers
        B(-w + t + 0.002, w - t - 0.002, KD - t, KD, za + 0.002, zb - 0.002, rf)
        for u in (-w / 2, w / 2):
            hc.turned(c, o, "Eisen", (xm + u, yn - KD, (za + zb) / 2), (xm + u, yn - KD - 0.025, (za + zb) / 2),
                      [(0.006, 0), (0.008, 0.4), (0.012, 0.7), (0.004, 1)], k=12, rnd=rf)


def floor(c, x0, y0):
    """The room's floor, last and from its own generator (the parts before keep their rnd): limestone in the niche
    (#61, own generator) and oak everywhere north of it (#86: no limestone strip along the west wall any more); slabs
    and planks as the house's floor_cover(), none under the niche's front wall but in its door (#66), so the door
    is the limestone threshold. A dark base under the joints (in the house inside EG_Boden)."""
    rng, ya, yb = random.Random(7), y0 + NICHE - NW, y0 + NICHE
    wall = [(x0, x0 + DA, ya, yb), (x0 + DB, x0 + W, ya, yb)]
    hc.box(c, c + "_Boden", "Fuge", x0, x0 + W, y0, y0 + D, 0.0, 0.002, rng.random())
    hc.tiles(c, c + "_Bodenbelag", "Eiche", x0, x0 + W, y0 + NICHE, y0 + D, 0.002, 0.014, [0.2], (1.2, 2.4),
             0.003, [], rng)
    hc.tiles(c, c + "_Bodenbelag", "Kalkstein", x0, x0 + W, y0, y0 + NICHE, 0.002, 0.018,
             [0.5, 0.4, 0.55, 0.45], (0.35, 0.8), 0.006, wall, random.Random(61))                  # part with the door
