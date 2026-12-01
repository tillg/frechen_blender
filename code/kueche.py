"""Frechenlehen – the Küche (EG) as a sub-model (web/kueche.html), after the agreed drawings
input/2026-11-30 input/kueche_optionen.svg (issue #65, the hand sketch kueche_skizze.png beside it) and
input/2026-12-01 input/kueche_u_v2.svg (#66): a U in the Essen's SW corner, the Westzeile along the Heizraum wall to the
Speis's drywall (drawers, the cooktop with its Muldenlüfter over drawers, a built-under oven, a filler, the blind corner
behind the Nordzeile), the Südzeile along the terrace wall (blind corner, dishwasher, the sink centred under the south
window, drawers) and the Nordzeile along the drywall (three base cabinets as placeholders). No wall cabinets. All cabinets in the style of input/2026-11-10
input/kueche_mallnitz.png, painted RAL 5014 (hc.mallnitz_front), a granite top. The old kitchen in the NE (Spülzeile,
Halbinsel, Ostzeile, Wamsler) is gone; its Besenschrank and the Abzug stay in house_core.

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
WEST_END, SUED_END = 3.015, 5.172            # the Westzeile's units to y (oven's end), Südzeile and Nordzeile to x (240)
FENSTER = (3.831, 4.730, 1.03)               # the south window over the Südzeile: x from, to, sill
SPUELE = (FENSTER[0] + FENSTER[1]) / 2       # the sink centred under it
KOCHFELD = (2.84, 3.30, 1.63, 2.40)          # cooktop: x from, to, y from, to (Muldenlüfter in its middle)


def cm(a, b):
    return "%g" % round(abs(b - a) * 100, 1)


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
    for xa, xb, ya, yb, pl in ((XW, XF - 0.02, YS, YB, (0, 0.05, 0, 0)),                      # Westzeile (#66)
                               (XF - 0.02, SUED_END, YS, YF - 0.02, (0, 0.05, 0, 0.05)),       # Südzeile
                               (XF - 0.02, SUED_END, YN + 0.02, YB, (-0.05, 0.05, 0.05, 0))):  # Nordzeile (#66)
        B(o, "Front", xa, xb, ya, yb, zp, zc)
        B(o, "Fuge", xa + pl[0], xb - pl[1], ya + pl[2], yb - pl[3], 0.005, zp)
    # Mallnitz fronts (hc.mallnitz_front), each with a cup pull: doors near the top, drawers centred; per run (frame
    # axis, front face, side of the carcass, [(from, to, kind)]); the corner behind the Westzeile's fronts is blind
    za, zb, dr = zp + 0.005, zc - 0.005, (0.18, 0.285, 0.285)        # drawer heights, top to bottom
    runs = [("y", XF, -1, [(YF, 1.615, "drawers"), (1.615, 2.415, "drawers"), (2.415, WEST_END, "oven"),
                           (WEST_END, YN, "filler")]),
            ("x", YF, -1, [(XF, 3.98, "spueler"), (3.98, 4.58, "door_l"), (4.58, SUED_END, "drawers")]),
            ("x", YN, 1, [(XF + 0.60 * k, XF + 0.60 * (k + 1), "door_r") for k in range(3)])]   # placeholders (#66)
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
            elif kind == "oven":                                     # a drawer, the oven (black glass door, steel
                zo = za + 0.17                                       # handle bar, steel control strip) over it
                hc.mallnitz_front(c, o, P, a, b, f, s, za, zo - 0.0015, rng.random(), [((a + b) / 2, zo - 0.07)])
                r = rng.random()
                hc.lbox(c, o, "Eisen", P, a, b, f, f + s * 0.02, zo + 0.0015, zb - 0.09, r)
                hc.lbox(c, o, "Stahl", P, a, b, f, f + s * 0.02, zb - 0.09 + 0.003, zb, r)
                hc.lbox(c, o, "Stahl", P, a + 0.05, b - 0.05, f + s * 0.001, f - s * 0.016, zb - 0.14, zb - 0.12, r)
            elif kind == "filler":                                   # a plain strip
                hc.lbox(c, o, "Front", P, a - 0.003, b + 0.003, f, f + s * 0.02, za, zb, rng.random())
            else:                                                    # a door: the dishwasher's, the sink's, the
                grips = {"spueler": [((a + b) / 2, zb - 0.06)], "door_l": [(a + 0.08, zb - 0.06)],   # Nordzeile's
                         "door_r": [(b - 0.08, zb - 0.06)]}
                hc.mallnitz_front(c, o, P, a, b, f, s, za, zb, rng.random(), grips[kind])
    r = rng.random()                                                # the granite top: one stone, two slabs
    B(o, "Granit", XW, XF + 0.02, YS, YB, zc, zt, r)
    B(o, "Granit", XF + 0.02, SUED_END, YS, YF + 0.02, zc, zt, r)
    B(o, "Granit", XF + 0.02, SUED_END, YN - 0.02, YB, zc, zt, r)
    sx, sy = SPUELE, YS + 0.087                                     # sink: as the old one, from the wall
    B(o, "Stahl", sx - 0.23, sx + 0.23, sy, sy + 0.46, zt, zt + 0.003)
    B(o, "Stahl", sx - 0.20, sx + 0.20, sy + 0.03, sy + 0.40, zt + 0.003, zt + 0.004)
    B(o, "Stahl", sx - 0.015, sx + 0.015, YS + 0.047, YS + 0.077, zt, zt + 0.26)              # tap
    B(o, "Stahl", sx - 0.01, sx + 0.01, YS + 0.077, YS + 0.247, zt + 0.235, zt + 0.255)
    cx0, cx1, cy0, cy1 = KOCHFELD
    B(o, "Eisen", cx0, cx1, cy0, cy1, zt, zt + 0.005)                                         # cooktop
    for ox, oy, rr in ((0.12, 0.18, 0.08), (0.34, 0.18, 0.06), (0.12, 0.58, 0.06), (0.34, 0.58, 0.09)):
        cx, cy = cx0 + ox, cy0 + oy
        PR(o, "Metall", [(cx + rr * math.cos(math.pi * i / 8), cy + rr * math.sin(math.pi * i / 8))
                         for i in range(16)], zt + 0.005, zt + 0.006)

    # Muldenlüfter (#61): a vent along x between the south and the north burners, drawing the air down; a steel frame
    # round a dark slot under five cross bars, one rnd
    rv, vy = rng.random(), (cy0 + cy1) / 2
    va, vb, xa, xb, z0 = vy - 0.055, vy + 0.055, cx0 + 0.03, cx1 - 0.03, zt + 0.005
    B(o, "Eisen", xa + 0.012, xb - 0.012, va + 0.012, vb - 0.012, z0, z0 + 0.001, rv)                     # dark slot
    for xc, xd, yc, yd in ((xa, xa + 0.012, va, vb), (xb - 0.012, xb, va, vb),
                           (xa + 0.012, xb - 0.012, va, va + 0.012), (xa + 0.012, xb - 0.012, vb - 0.012, vb)):
        B(o, "Metall", xc, xd, yc, yd, z0, z0 + 0.003, rv)                                   # frame
    for k in range(5):
        x = xa + 0.012 + (xb - xa - 0.024) * (k + 1) / 6
        B(o, "Metall", x - 0.004, x + 0.004, va + 0.012, vb - 0.012, z0 + 0.001, z0 + 0.002, rv)   # cross bars

    f = 0.06                                                        # dimension lines
    P = lambda x, y, z: (x - KUECHE_AT[0], y - KUECHE_AT[1], z)
    wx, wy = KUECHE_AT
    yd = YB + 0.002                                                 # the drywall's face
    return [(P(XF + 0.02 + f, wy, zt), P(XF + 0.02 + f, yd, zt), f"Westzeile {cm(wy, yd)}"),
            (P(wx, YF + 0.02 + f, zt), P(SUED_END, YF + 0.02 + f, zt), f"Südzeile {cm(wx, SUED_END)}"),
            (P(wx, YN - 0.02 - f, zt), P(SUED_END, YN - 0.02 - f, zt), f"Nordzeile {cm(wx, SUED_END)}"),
            (P(SUED_END - 0.30, YF, zt), P(SUED_END - 0.30, YN, zt), f"Innen {cm(XF, SUED_END)} × {cm(YF, YN)}"),
            (P(SUED_END + f, YN - 0.02, zt), P(SUED_END + f, yd, zt), "Arbeitsplatte 62"),
            (P(XF + 0.02 + 2 * f, cy0, zt), P(XF + 0.02 + 2 * f, cy1, zt), "Kochfeld 77"),
            (P(FENSTER[0], wy, FENSTER[2]), P(FENSTER[1], wy, FENSTER[2]), "Fenster 90")]
