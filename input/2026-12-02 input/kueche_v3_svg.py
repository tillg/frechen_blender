"""Draft drawing for the next planning cycle of the Küche (request 2026-12-02, "Nachtreffen mit Alex", the user's
sketch over the viewer's top view): in the Nordzeile a tall cabinet S (to the ceiling, 2.40, the oven at chest height
in it) and the fridge K (1.80, a cabinet over it to the ceiling), fronts RAL 5014 like the kitchen; the Westzeile's
built-under oven becomes drawers; the Bauernschrank in its large size (2.10 x 2.25, 60 deep, as till #66) back on the
Stube wall between the passage and the Abzug; the dining table turned north-south and 1.5 x as long (3.00).
House coordinates (north up), the built state (kueche_u_v2) dashed red. Below the plan the Nordzeile seen from the south.
Usage: python3 kueche_v3_svg.py kueche_v3.svg"""
import math, sys
S, X0, X1, Y0, Y1 = 120, 1.6, 9.7, -0.75, 6.75
PW, PH = (X1 - X0) * S, (Y1 - Y0) * S


def P(x, y): return ((x - X0) * S, (Y1 - y) * S)
def rect(x0, x1, y0, y1, fill="#bbb", stroke="#333", sw=1, dash=None, op=1):
    (a, b), (c, d) = P(x0, y1), P(x1, y0)
    da = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<rect x="{a:.1f}" y="{b:.1f}" width="{c-a:.1f}" height="{d-b:.1f}" fill="{fill}" fill-opacity="{op}" stroke="{stroke}" stroke-width="{sw}"{da}/>'
def line(x0, y0, x1, y1, stroke="#333", sw=1.5, dash=None):
    (a, b), (c, d) = P(x0, y0), P(x1, y1)
    da = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<line x1="{a:.1f}" y1="{b:.1f}" x2="{c:.1f}" y2="{d:.1f}" stroke="{stroke}" stroke-width="{sw}"{da}/>'
def text(x, y, s, size=12, anchor="middle", color="#000", weight="normal", rot=0):
    a, b = P(x, y)
    tr = f' transform="rotate({rot} {a:.1f} {b:.1f})"' if rot else ""
    return f'<text x="{a:.1f}" y="{b:.1f}" font-size="{size}" text-anchor="{anchor}" fill="{color}" font-weight="{weight}" font-family="Helvetica, Arial"{tr}>{s}</text>'
def circle(x, y, r, fill="none", stroke="#333", sw=1):
    a, b = P(x, y)
    return f'<circle cx="{a:.1f}" cy="{b:.1f}" r="{r * S:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
def arc(hx, hy, x0, y0, x1, y1, color="#333"):
    """Door swing about the hinge (hx, hy) from (x0, y0) to (x1, y1), drawn clockwise on screen."""
    (a, b), (c, d), r = P(x0, y0), P(x1, y1), math.hypot(x0 - hx, y0 - hy) * S
    return f'<path d="M{a:.1f},{b:.1f} A{r:.1f},{r:.1f} 0 0 1 {c:.1f},{d:.1f}" fill="none" stroke="{color}" stroke-width="1" stroke-dasharray="3 3"/>'
def dim(x0, y0, x1, y1, s, rot=0, size=10):
    o = line(x0, y0, x1, y1, "#c00", 1)
    for x, y in ((x0, y0), (x1, y1)):
        a, b = P(x, y)
        o += f'<line x1="{a-3:.1f}" y1="{b+3:.1f}" x2="{a+3:.1f}" y2="{b-3:.1f}" stroke="#c00" stroke-width="1"/>'
    a, b = P((x0 + x1) / 2, (y0 + y1) / 2)
    if rot:
        return o + f'<text x="{a-4:.1f}" y="{b:.1f}" font-size="{size}" text-anchor="middle" fill="#c00" font-family="Helvetica, Arial" transform="rotate({rot} {a-4:.1f} {b:.1f})">{s}</text>'
    return o + f'<text x="{a:.1f}" y="{b-4:.1f}" font-size="{size}" text-anchor="middle" fill="#c00" font-family="Helvetica, Arial">{s}</text>'
def cm(a, b): return "%g" % round(abs(b - a) * 100, 1)


def erect(x0, x1, z0, z1, fill="#bbb", stroke="#333", sw=1, dash=None):
    """A rectangle in the elevation (x along the drywall, z up), drawn under the plan."""
    a, b, c, d = (x0 - X0) * S, EY - z1 * S, (x1 - X0) * S, EY - z0 * S
    da = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<rect x="{a:.1f}" y="{b:.1f}" width="{c-a:.1f}" height="{d-b:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{da}/>'
def etext(x, z, s, size=10, anchor="middle", color="#000", weight="normal", rot=0):
    a, b = (x - X0) * S, EY - z * S
    tr = f' transform="rotate({rot} {a:.1f} {b:.1f})"' if rot else ""
    return f'<text x="{a:.1f}" y="{b:.1f}" font-size="{size}" text-anchor="{anchor}" fill="{color}" font-weight="{weight}" font-family="Helvetica, Arial"{tr}>{s}</text>'
def edim(x, z0, z1, s):
    (a, b0), b1 = ((x - X0) * S, EY - z0 * S), EY - z1 * S
    return (f'<line x1="{a:.1f}" y1="{b0:.1f}" x2="{a:.1f}" y2="{b1:.1f}" stroke="#c00" stroke-width="1"/>'
            + "".join(f'<line x1="{a-3:.1f}" y1="{b+3:.1f}" x2="{a+3:.1f}" y2="{b-3:.1f}" stroke="#c00" stroke-width="1"/>' for b in (b0, b1))
            + f'<text x="{a-4:.1f}" y="{(b0+b1)/2:.1f}" font-size="10" text-anchor="middle" fill="#c00" font-family="Helvetica, Arial" transform="rotate(-90 {a-4:.1f} {(b0+b1)/2:.1f})">{s}</text>')


WALL, WIN, WOOD, FRONT, GRANIT = "#9a9a9a", "#cfeefc", "#c8a46e", "#5d7a99", "#d8d4cc"
OLD, NEW, LAMP = "#c00", "#1a8a3a", "#f2c200"
CEIL = 2.40                                            # house_core.Z_EG_TOP
# kitchen as built (code/kueche.py)
XW, YS, XF, YF, SUED_END = 2.772, 0.415, 3.372, 1.015, 5.172
TW = (2.772, 5.49, 3.64, 3.73)                         # TROCKENWAND
YN = TW[2] - 0.60                                      # the Nordzeile's fronts
UY = (YF + YN) / 2
# Westzeile v3b (the user's sketch 2026-12-02): from the north corner the cooktop K over a 90 unit, 5 cm, the Wamsler
# wood range W (800 x 600 x 850), a narrow unit to the south corner
WK = (UY - 0.45, UY + 0.45)                            # v3d: the cooktop unit 90 (y) in the middle of the Westzeile
# v3c (the user, 2026-12-02 evening): the Wamsler on the Flur wall right (east) of the Küchentür, facing south, its
# flue into the Abzug (the Kaminschacht, as the old one's); the Westzeile fills its place with two drawer units
W_D, W_H = 0.60, 0.85
WX = ((6.96 + 8.227) / 2 - 0.40, (6.96 + 8.227) / 2 + 0.40)   # v3d: Wamsler (x) centred on the wall piece door .. Abzug
WY = (5.849 - W_D, 5.849)                              # its depth from the Flur wall's face
HOB = (XW + 0.06, XW + 0.58, WK[0] + 0.015, WK[1] - 0.015)   # the 90 cooktop's glass (x0, x1, y0, y1)
# new in the Nordzeile: one base unit stays, then S (tall, oven at chest height) and K (fridge + top cabinet)
XS = (XF + 0.60, XF + 1.20)                            # Schrank S
XK = (XF + 1.20, SUED_END)                             # Kühlschrank K
Z_OVEN = (0.95, 1.55)                                  # the oven's front in S (60 high, centre 1.25)
Z_FRIDGE = 1.80                                        # the fridge's top; a cabinet over it to the ceiling
# Speis, doors (house_core)
SX = (2.774, 5.238)
SHELF_N, SHELF_S = (5.249, 5.847), (3.732, 4.33)
DS = (4.349, 5.249)                                    # Speistür
DOOR_K = (6.10, 6.96)                                  # Küchentür, hinged west, opens 90° into the room
BESEN = (5.49, 6.002, 5.297, 5.849)
ABZUG = (8.227, 5.55)
WIN_S = (3.831, 4.730)
WL, WR = WIN_S[0] - (SUED_END - WIN_S[1]) / 2, (WIN_S[1] + SUED_END) / 2
EW = (2.938, ABZUG[1])                                 # east wall: Stube passage .. Abzug
XE = 8.557                                             # its face
# Bauernschrank, the large one (house_core BAUERNSCHRANK_EG till #66: 2.10 x 2.25, 60 deep), centred between EW
BS_W, BS_H, BS_D = 2.10 * 0.75, 2.25, 0.60             # v3d: 75 % of the large one's width, the south end kept
BS_Y0 = EW[0] + 0.07                                  # v3c: south, to the passage (its cornice 7 cm proud of the body)
BS = (XE - 0.002 - BS_D, XE - 0.002, BS_Y0, BS_Y0 + BS_W)
# dining table: built 200 x 73 along x on the U's axis; new 300 x 73 along y, centred between the U's end and the
# Bauernschrank's front, its north end chair clear of the open Küchentür
TY = UY - 0.20                                         # the table 20 cm south of the U's axis (2026-12-02)
T_OLD = (5.955, 7.955, TY - 0.365, TY + 0.365)
LAMPS_TW = [XW + (SUED_END - XW) * (k + 0.5) / 4 for k in range(4)]   # the 4 on the drywall (built)
LAMPS_EW = [EW[0] + (EW[1] - EW[0]) * (k + 0.5) / 3 for k in range(3)]   # the 3 on the Stube wall (built)


def walls():
    o = [rect(2.358, XW, 0.0, 6.349, WALL), rect(2.358, 9.4, 0.0, YS, WALL),
         rect(2.358, DOOR_K[0], 5.849, 6.349, WALL), rect(DOOR_K[1], 9.4, 5.849, 6.349, WALL),
         rect(XE, 9.056, YS, 0.54, WALL), rect(XE, 9.056, EW[0], 5.849, WALL),
         rect(TW[0], TW[1], TW[2], TW[3], WALL),
         rect(5.24, 5.49, 3.73, DS[0], WALL), rect(5.24, 5.49, DS[1], 5.849, WALL)]
    o += [rect(3.831, 4.730, 0.03, 0.385, WIN, "#333", 1), rect(6.618, 7.917, 0.03, 0.385, WIN, "#333", 1)]
    o += [text(4.28, -0.2, "Fenster", 10), text(7.27, -0.2, "Terrassentür", 10)]
    o += [rect(ABZUG[0], 8.555, ABZUG[1], 5.849, "#eee", "#333", 1, "4 3"), text(8.39, 5.68, "Abzug", 9)]
    o += [rect(*BESEN, FRONT, "#333", 1), text(5.75, 5.55, "Besen", 9, color="#fff")]
    o += [text(1.95, 3.0, "Heizraum", 13, color="#666", rot=-90), text(9.3, 1.75, "Stube", 13, color="#666", rot=-90),
          text(4.5, 6.55, "Flur", 13, color="#666"), text(5.9, -0.5, "Terrasse", 13, color="#666")]
    lk = DOOR_K[1] - DOOR_K[0]
    o += [line(DOOR_K[0], 5.849, DOOR_K[0], 5.849 - lk, "#333", 3),
          arc(DOOR_K[0], 5.849, DOOR_K[1], 5.849, DOOR_K[0], 5.849 - lk), text(6.55, 6.1, "Küchentür", 10)]
    hx, hy, lw, f = 5.49, DS[0], DS[1] - DS[0], 5.49 + 0.075
    o += [line(f, hy, f, hy - lw, "#333", 3), arc(hx, hy, hx, DS[1], f, hy - lw), text(5.85, 4.95, "Speistür", 10, "start")]
    o += [rect(*SX, *SHELF_N, WOOD, "#333", 1), rect(*SX, *SHELF_S, WOOD, "#333", 1), text(4.0, 4.75, "Speis", 14, weight="bold")]
    return o


def unit(x0, x1, y0, y1, label="", rot=0, fill=GRANIT, color="#000", sw=1, stroke="#333"):
    o = [rect(x0, x1, y0, y1, fill, stroke, sw)]
    if label:
        o.append(text((x0 + x1) / 2, (y0 + y1) / 2 - 0.03, label, 9, rot=rot, color=color))
    return o


def kitchen():
    o = []
    o += unit(XW, XF, YS, YF, "Ecke") + unit(XW, XF, YF, WK[0], f"Auszüge {cm(YF, WK[0])}", -90, "#e8f2e8", NEW, 2.5, NEW)
    o += unit(XW, XF, WK[1], YN, f"Auszüge {cm(WK[1], YN)}", -90, "#e8f2e8", NEW, 2.5, NEW) + unit(XW, XF, *WK, fill="#e8f2e8", sw=2.5, stroke=NEW)
    o += unit(XW, XF, YN, TW[2], "Ecke")
    o += unit(XF, 3.98, YS, YF, "Auszüge") + unit(3.98, 4.58, YS, YF) + unit(4.58, SUED_END, YS, YF, "GS 60", fill="#e8f2e8", sw=2.5, stroke=NEW)
    sx = (3.831 + 4.730) / 2
    o += [rect(sx - 0.23, sx + 0.23, 0.50, 0.96, "#c9ced3", "#333", 1), text(sx, 0.70, "Spüle", 9)]
    o += [rect(*HOB, "#222", "#333", 1), text((HOB[0] + HOB[1]) / 2 - 0.12, (WK[0] + WK[1]) / 2, "K", 16, color="#fff", weight="bold"),
          text((HOB[0] + HOB[1]) / 2 + 0.10, (WK[0] + WK[1]) / 2, "Kochfeld 90", 9, color="#fff", rot=-90)]
    o += [dim(XF + 0.08, WK[0], XF + 0.08, WK[1], cm(*WK), -90), dim(XF + 0.08, WK[1], XF + 0.08, YN, cm(WK[1], YN), -90),
          dim(XF + 0.08, YF, XF + 0.08, WK[0], cm(YF, WK[0]), -90)]
    # the Wamsler on the Flur wall, facing south: firebox right (east), the flue from its back right into the Abzug
    fx, fy, zc = WX[1] - 0.14, WY[1] - 0.18, 1.45
    o += [rect(*WX, *WY, "#3a3a3a", NEW, 2.5), rect(WX[0] + 0.06, WX[1] - 0.06, WY[0] + 0.06, WY[0] + 0.42, "#555", "#777", 1),
          text((WX[0] + WX[1]) / 2, (WY[0] + WY[1]) / 2 + 0.02, "W", 16, color="#fff", weight="bold"),
          text((WX[0] + WX[1]) / 2, (WY[0] + WY[1]) / 2 - 0.16, "Wamsler", 9, color="#fff"),
          circle(fx, fy, 0.06, "#777", "#222", 1), line(fx + 0.06, fy, ABZUG[0], fy, "#222", 6),
          text((fx + ABZUG[0]) / 2 + 0.03, fy + 0.10, "Rauchrohr", 8, color="#222"),
          dim(WX[0], WY[0] - 0.10, WX[1], WY[0] - 0.10, cm(*WX)), dim(DOOR_K[1], WY[1] - 0.25, WX[0], WY[1] - 0.25, "", size=8),
          text(WX[0] - 0.02, WY[1] - 0.20, cm(DOOR_K[1], WX[0]), 8, "end", OLD),
          dim(WX[1], WY[1] - 0.25, ABZUG[0], WY[1] - 0.25, "", size=8), text(WX[1] + 0.02, WY[1] - 0.20, cm(WX[1], ABZUG[0]), 8, "start", OLD)]
    o += unit(XF, XS[0], YN, TW[2], "Unterschrank")
    o += unit(*XS, YN, TW[2], "", fill=FRONT, sw=2.5, stroke=NEW) + unit(*XK, YN, TW[2], "", fill=FRONT, sw=2.5, stroke=NEW)
    o += [text((XS[0] + XS[1]) / 2, YN + 0.36, "S", 16, color="#fff", weight="bold"),
          text((XS[0] + XS[1]) / 2, YN + 0.15, "240, Ofen", 9, color="#fff"),
          text((XK[0] + XK[1]) / 2, YN + 0.36, "K", 16, color="#fff", weight="bold"),
          text((XK[0] + XK[1]) / 2, YN + 0.15, "180 + Schr.", 9, color="#fff")]
    o += [dim(XS[0], YN - 0.10, XS[1], YN - 0.10, cm(*XS)), dim(XK[0], YN - 0.10, XK[1], YN - 0.10, cm(*XK)),
          dim(XF, 2.75, SUED_END, 2.75, f"innen {cm(XF, SUED_END)}"), dim(4.30, YF, 4.30, YN, f"innen {cm(YF, YN)}", -90)]
    o += [text(4.55, 1.45, "Küche (U)", 15, weight="bold")]
    return o


def chair(x, y):
    return rect(x - 0.21, x + 0.21, y - 0.21, y + 0.21, "#efe7da", "#555", 1)


def table():
    """v3e (the user, 2026-12-02): the table as before (200 x 73 along x on the U's axis, 8 chairs, kueche_u_v2)."""
    x0, x1, y0, y1 = T_OLD
    o = [chair(x, TY + s * 0.575) for x in (6.355, 6.955, 7.555) for s in (-1, 1)]
    o += [chair(5.745, TY), chair(8.165, TY)]
    o += [rect(x0, x1, y0, y1, "#e9dcc6", "#8a6a45", 1.5), text((x0 + x1) / 2, TY - 0.04, f"Esstisch {cm(x0, x1)} × {cm(y0, y1)}", 11)]
    o += [dim(SUED_END, TY + 0.95, 5.535, TY + 0.95, cm(SUED_END, 5.535)), dim(8.375, TY + 0.30, XE, TY + 0.30, "", size=8),
          text(8.40, TY + 0.36, cm(8.375, XE), 8, "start", OLD)]
    o += [dim(7.555, TY + 0.785, 7.555, BS[2], cm(TY + 0.785, BS[2]), -90)]
    return o


def bauernschrank():
    x0, x1, y0, y1 = BS
    o = [rect(x0, x1, y0, y1, WOOD, NEW, 2.5), text((x0 + x1) / 2 + 0.05, (y0 + y1) / 2, "Bauernschrank", 12, rot=-90, weight="bold"),
         text((x0 + x1) / 2 - 0.13, (y0 + y1) / 2, f"{cm(y0, y1)} × {cm(x0, x1)}, 225 hoch", 9, rot=-90)]
    o += [dim(x0 - 0.10, EW[0], x0 - 0.10, y0, cm(EW[0], y0), -90), dim(x0 - 0.10, y1, x0 - 0.10, EW[1], cm(y1, EW[1]), -90)]
    o += [dim(x0 + 0.05, y1, x0 + 0.05, WY[0], cm(y1, WY[0]), -90), rect(x0, x1, (EW[0] + EW[1]) / 2 - BS_W / 2,
          (EW[0] + EW[1]) / 2 + BS_W / 2, "none", OLD, 1.2, "5 4")]
    return o


def lamp(x, y, cross=False, new=False):
    o = [circle(x, y, 0.06, LAMP, NEW if new else "#333", 2 if new else 1)]
    if cross:
        a, b = P(x, y)
        o.append(f'<path d="M{a-9:.1f},{b-9:.1f} L{a+9:.1f},{b+9:.1f} M{a-9:.1f},{b+9:.1f} L{a+9:.1f},{b-9:.1f}" stroke="{OLD}" stroke-width="2"/>')
    return o


def old():
    d = "5 4"
    o = []
    for x in LAMPS_TW:
        o += lamp(x, TW[2], cross=XS[0] < x < XK[1])
    for y in LAMPS_EW:
        o += lamp(XE, y, cross=BS[2] - 0.15 < y < BS[3] + 0.15)
    for y in (YS + (TW[2] - YS) * 0.125, 1.50, 2.53, YS + (TW[2] - YS) * 0.875):   # the Heizraum wall's (built)
        o += lamp(XW, y, cross=y in (1.50, 2.53))
    for y in (WK[0] - 0.13, WK[1] + 0.13):                  # new: 13 cm beside the cooktop (as the user set for the old)
        o += lamp(XW, y, new=True)
    o += lamp(7.46, 5.849) + [text(7.46, 5.849 + 0.14, "⑥", 12, "middle", OLD, "bold")]   # lamp 7: over the Wamsler now
    o += lamp(WL, YS) + lamp(WR, YS) + lamp((4.73 + 6.618) / 2, YS)
    return o


def plan():
    return walls() + kitchen() + bauernschrank() + table() + old() + [text(7.6, 1.1, "Essen", 15, weight="bold")]


def elevation():
    """The Nordzeile seen from the south: base unit, S, K, the drywall's lamps."""
    o = [etext(XW, CEIL + 0.12, "Ansicht Nordzeile (von Süden)", 13, "start", weight="bold")]
    o += [erect(2.60, 5.60, 0, CEIL, "#f4f2ee", "#999"), erect(2.60, 5.60, -0.04, 0, "#666", "#666")]
    o += [erect(XW, XS[0], 0.10, 0.86, FRONT), erect(XW, XS[0], 0.86, 0.90, GRANIT), erect(XW, XS[0], 0.0, 0.10, "#333")]
    for x0, x1 in (XS, XK):
        o += [erect(x0, x1, 0.0, 0.10, "#333"), erect(x0, x1, 0.10, CEIL, FRONT, NEW, 2.5)]
    o += [erect(XS[0] + 0.02, XS[1] - 0.02, 0.10, Z_OVEN[0] - 0.005, FRONT),
          erect(XS[0] + 0.02, XS[1] - 0.02, Z_OVEN[0], Z_OVEN[1], "#222"),
          erect(XS[0] + 0.07, XS[1] - 0.07, Z_OVEN[1] - 0.12, Z_OVEN[1] - 0.10, "#aaa", "#aaa"),
          erect(XS[0] + 0.02, XS[1] - 0.02, Z_OVEN[1] + 0.005, CEIL, FRONT),
          etext((XS[0] + XS[1]) / 2, (Z_OVEN[0] + Z_OVEN[1]) / 2 - 0.05, "Ofen", 11, color="#fff"),
          erect(XK[0] + 0.02, XK[1] - 0.02, 0.10, Z_FRIDGE - 0.005, FRONT),
          etext((XK[0] + XK[1]) / 2, 0.95, "Kühlschrank", 10, color="#fff"),
          erect(XK[0] + 0.02, XK[1] - 0.02, Z_FRIDGE + 0.005, CEIL, FRONT),
          etext((XK[0] + XK[1]) / 2, (Z_FRIDGE + CEIL) / 2 - 0.04, "Schrank", 10, color="#fff"),
          etext((XS[0] + XS[1]) / 2, 2.05, "S", 16, color="#fff", weight="bold"),
          etext((XK[0] + XK[1]) / 2, 1.50, "K", 16, color="#fff", weight="bold")]
    o += [edim(XK[1] + 0.08, 0, Z_FRIDGE, cm(0, Z_FRIDGE)), edim(XK[1] + 0.08, Z_FRIDGE, CEIL, cm(Z_FRIDGE, CEIL)),
          edim(XS[0] - 0.06, Z_OVEN[0], Z_OVEN[1], f"Ofen {cm(*Z_OVEN)}"), edim(XS[0] - 0.16, 0, Z_OVEN[0], cm(0, Z_OVEN[0])),
          edim(2.68, 0, CEIL, f"Decke {cm(0, CEIL)}"), edim(XW + 0.10, 0, 0.90, "90")]
    for x in LAMPS_TW:                                             # the drywall's lamps at 1.70, two behind S/K: gone
        a, b = (x - X0) * S, EY - 1.70 * S
        o.append(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="7" fill="{LAMP}" stroke="#333"/>')
        if XS[0] < x < XK[1]:
            o.append(f'<path d="M{a-9:.1f},{b-9:.1f} L{a+9:.1f},{b+9:.1f} M{a-9:.1f},{b+9:.1f} L{a+9:.1f},{b-9:.1f}" stroke="{OLD}" stroke-width="2"/>')
    return o


NOTES = ["Vorschlag v3e (Nachtreffen mit Alex, 2026-12-02), neu grün umrandet, Bestand rot gestrichelt:",
         f"• Nordzeile: vom Westen Ecke + 1 Unterschrank, dann S = Hochschrank {cm(*XS)} bis zur Decke ({cm(0, CEIL)}), Backofen auf Brusthöhe",
         f"   ({cm(0, Z_OVEN[0])}–{cm(0, Z_OVEN[1])}), und K = Kühlschrank {cm(0, Z_FRIDGE)} hoch mit Schrank darüber bis zur Decke, {cm(*XK)} breit. Fronten RAL 5014.",
         f"• Westzeile: Kochfeld K 90 in der Mitte, beidseits Auszüge {cm(YF, WK[0])} bis zu den Ecken. Unterbau-Backofen entfällt (Ofen in S).",
         f"• Wamsler W 80 × 60 × 85 an der Flurwand, mittig zwischen Küchentür und Abzug (je {cm(DOOR_K[1], WX[0])} cm), Feuer rechts, Rauchrohr in den Abzug.",
         f"• Bauernschrank {cm(BS[2], BS[3])} breit (75 %), {cm(0, BS_D)} tief, {cm(0, BS_H)} hoch an der Stubenwand, Südende wie bisher ({cm(EW[0], BS[2])} cm vor dem",
         f"   Durchgang); nach Norden {cm(BS[3], WY[0])} cm bis zur Wamsler-Front-Linie, {cm(BS[3], EW[1])} cm bis zum Abzug.",
         f"• Esstisch wie bisher: {cm(T_OLD[0], T_OLD[1])} × {cm(T_OLD[2], T_OLD[3])} quer (Ost–West), 20 cm südlich der U-Achse, 8 Stühle; die Stühle stehen seitlich neben dem Bauernschrank (Lehne Nord {cm(TY + 0.785, BS[2])} cm südlich seines Endes).",
         "• Spülmaschine (GS) östlich der Spüle: wer an der Spüle steht, hat sie links unten. Tisch-Variante groß (3,00 Nord–Süd, 10 Stühle) per Klick im Modell.",
         "Offen:",
         "② Wamsler: Rauchrohr in den Abzug (wie beim alten Wamsler) – passt das? Muldenlüfter wieder im Kochfeld?",
         "③ Wandlampen: Heizraumwand die 2 inneren wieder je 13 cm neben dem Kochfeld (grün, ~4 cm verschoben), die 2 äußeren bleiben;",
         f"   Stubenwand: die 2 hinter dem Bauernschrank weg, die nördliche (y {LAMPS_EW[2]:.2f}) bleibt frei; Trockenwand die 2 vor S/K weg.",
         "④ S und K je 60 im heutigen Zeilenende – oder Zeile verlängern (70er Kühlschrank)?",
         "⑤ Speistür: frei (der Tisch steht wieder südlich ihres Schwenkbereichs).",
         "⑥ Wandlampe 7 an der Flurwand hängt jetzt über dem Wamsler (1,70, Rauchrohr bei 1,45): lassen, versetzen oder weg?"]

EY = PH + 34 + 40 + (CEIL + 0.30) * S                   # the elevation's floor line (page y)
EH = (CEIL + 0.45) * S
HT = PH + 60 + EH + 22 * len(NOTES) + 50
out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{PW:.0f}" height="{HT:.0f}" viewBox="0 0 {PW:.0f} {HT:.0f}">',
       '<rect width="100%" height="100%" fill="#fff"/>',
       '<g transform="translate(0 34)">',
       '<text x="10" y="-10" font-size="17" font-weight="bold" font-family="Helvetica, Arial">Küche v3e – Nachtreffen mit Alex: Wamsler an der Flurwand, Kochfeld mittig, Bauernschrank 75 %, Tisch wie bisher</text>']
out += plan()
out += [f'<text x="{PW-10:.0f}" y="16" font-size="12" text-anchor="end" font-family="Helvetica, Arial">N ↑   1 m = {S} px</text>', '</g>']
out += elevation()
y = EY + 70
for i, n in enumerate(NOTES):
    h = n.endswith(":")
    out.append(f'<text x="14" y="{y + i * 22:.0f}" font-size="{15 if h else 13}" font-weight="{"bold" if h else "normal"}" fill="{"#000" if h else "#333"}" font-family="Helvetica, Arial">{n}</text>')
out.append('</svg>')
open(sys.argv[1], "w").write("\n".join(out))
