"""Draft drawing for the next planning cycle of the Küche (request 2026-12-01, the user's sketch over the viewer
screenshot): the Speistür back in the east wall (as before #65: opening 4.33 .. 5.249, hinged south, opens east), the
shelves left and right of the aisle (along the Flur wall and the drywall, as before #65); the drywall's opening closed;
the kitchen L becomes a U with a third leg along the drywall to the Speis (to x 5.172 like the Südzeile); the Essen's
Bauernschrank gone; the dining table centred on the U's axis. House coordinates (north up), the built state dashed red.
v2 (after discussing v1 = kueche_u.svg): the table 20 cm east, the Speistür 90, placeholder base cabinets in the
north leg, Wandlampen evenly over the run and on the east wall.
Usage: python3 kueche_u_v2_svg.py kueche_u_v2.svg"""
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


WALL, WIN, WOOD, FRONT, GRANIT = "#9a9a9a", "#cfeefc", "#c8a46e", "#5d7a99", "#d8d4cc"
OLD, NEW, LAMP = "#c00", "#1a8a3a", "#f2c200"
# kitchen (code/kueche.py): wall faces, fronts, the south leg's end; new: the north leg along the drywall
XW, YS, XF, YF, SUED_END = 2.772, 0.415, 3.372, 1.015, 5.172
TW = (2.772, 5.49, 3.64, 3.73)                         # TROCKENWAND: the Speis's south wall (house_core)
YN = TW[2] - 0.60                                      # the north leg's fronts (60 from the drywall)
UY = (YF + YN) / 2                                     # the U's axis
# Speis (house_core): inner faces, the shelves as before #65 (along the Flur wall and the drywall), the east door
SX = (2.774, 5.238)
SHELF_N, SHELF_S = (5.249, 5.847), (3.732, 4.33)
DS = (4.349, 5.249)                                     # Speistür (pre-#65 at 4.33; v2: 2 cm narrower, south jamb north, opens east)
SPEISTUER_OLD = (3.606, 4.406)                         # #65's opening in the drywall (closed now) + its sliding leaf
DOOR_K = (6.10, 6.96)                                  # Küchentür in the Flur wall, hinged west, opens into the room
BESEN = (5.49, 6.002, 5.297, 5.849)
WIN_S = (3.831, 4.730)                                 # the south window
WL, WR = WIN_S[0] - (SUED_END - WIN_S[1]) / 2, (WIN_S[1] + SUED_END) / 2   # lamps beside it, symmetric
EW = (2.938, 5.55)                                     # east wall: Stube passage .. Abzug (the Bauernschrank stood here)
BAUERNSCHRANK = (8.555 - 0.60, 8.555, (2.938 + 5.55) / 2 - 1.05, (2.938 + 5.55) / 2 + 1.05)
# dining table (house_core build_eg): 200 x 73, 8 chairs (42), long-side chairs 57.5 off its axis, end chairs 21 off
DX = 0.20                                              # v2 (2026-12-01): the table 20 cm east
TX0, TX1, TW_ = 5.755 + DX, 7.755 + DX, 0.73
TY_OLD, TY_NEW = 1.545, UY


def walls():
    o = [rect(2.358, XW, 0.0, 6.349, WALL),                                             # west wall (Heizraum)
         rect(2.358, 9.4, 0.0, YS, WALL),                                               # south wall (terrace)
         rect(2.358, DOOR_K[0], 5.849, 6.349, WALL), rect(DOOR_K[1], 9.4, 5.849, 6.349, WALL),   # Flur wall
         rect(8.557, 9.056, YS, 0.54, WALL), rect(8.557, 9.056, 2.938, 5.849, WALL),    # east wall, Stube passage
         rect(TW[0], TW[1], TW[2], TW[3], WALL),                                        # drywall, now closed
         rect(5.24, 5.49, 3.73, DS[0], WALL), rect(5.24, 5.49, DS[1], 5.849, WALL)]    # Speis / Küche wall, the door
    o += [rect(3.831, 4.730, 0.03, 0.385, WIN, "#333", 1), rect(6.618, 7.917, 0.03, 0.385, WIN, "#333", 1)]
    o += [text(4.28, -0.2, "Fenster (Brüstung 103)", 10), text(7.27, -0.2, "Terrassentür", 10)]
    o += [rect(8.227, 8.555, 5.55, 5.849, "#eee", "#333", 1, "4 3"), text(8.39, 5.68, "Abzug", 9)]
    o += [rect(*BESEN, FRONT, "#333", 1), text(5.75, 5.55, "Besen", 9, color="#fff")]
    o += [text(1.95, 3.0, "Heizraum", 13, color="#666", rot=-90), text(9.3, 1.75, "Stube", 13, color="#666", rot=-90),
          text(4.5, 6.55, "Flur", 13, color="#666"), text(5.9, -0.5, "Terrasse", 13, color="#666")]
    o += [line(DOOR_K[0], 5.849, DOOR_K[0], 5.849 - 0.86, "#333", 3),
          arc(DOOR_K[0], 5.849, DOOR_K[1], 5.849, DOOR_K[0], 5.849 - 0.86), text(6.55, 6.1, "Küchentür", 10)]
    o += [rect(TW[0] + 0.86, TW[0] + 1.64, TW[2], TW[3], "url(#hatchw)", "none")]
    return o


def speis():
    o = [rect(*SX, *SHELF_N, WOOD, "#333", 1), text(4.0, 5.50, "Regal (Flurwand)", 10),
         rect(*SX, *SHELF_S, WOOD, "#333", 1), text(4.0, 3.98, "Regal (Trockenwand)", 10),
         text(3.6, 4.83, "Speis", 14, weight="bold"), text(3.6, 4.62, "Gang 92 → Tür Ost", 10),
         dim(4.9, SHELF_S[0], 4.9, SHELF_S[1], "60", -90), dim(4.9, SHELF_S[1], 4.9, SHELF_N[0], "92", -90),
         dim(4.9, SHELF_N[0], 4.9, SHELF_N[1], "60", -90)]
    # the door: opening 92, hinged at the south jamb, opened flat against the wall's east face (7.5 off it)
    hx, hy, lw, f = 5.49, DS[0], DS[1] - DS[0], 5.49 + 0.075
    o += [line(f, hy, f, hy - lw, NEW, 4), arc(hx, hy, hx, DS[1], f, hy - lw, NEW),
          text(5.95, 4.95, f"Speistür {cm(*DS)}", 11, color=NEW, weight="bold"), text(5.95, 4.80, f"steht {cm(TW[2], DS[0] - (DS[1] - DS[0]))} vor", 9, color=NEW)]
    return o


def unit(x0, x1, y0, y1, label="", rot=0, fill=GRANIT, color="#000"):
    o = [rect(x0, x1, y0, y1, fill, "#333", 1)]
    if label:
        o.append(text((x0 + x1) / 2, (y0 + y1) / 2 - 0.03, label, 9, rot=rot, color=color))
    return o


def kitchen():
    o = []
    o += unit(XW, XF, YS, YF, "Ecke") + unit(XW, XF, YF, 1.615, "Auszüge", -90)            # west leg (as built)
    o += unit(XW, XF, 1.615, 2.415) + unit(XW, XF, 2.415, 3.015, "Backofen", -90)
    o += unit(XW, XF, 3.015, YN, "") + unit(XW, XF, YN, TW[2], "Ecke", fill="#e8f2e8")      # filler 2.5, new corner
    o += unit(XF, 3.98, YS, YF, "GS 60") + unit(3.98, 4.58, YS, YF) + unit(4.58, SUED_END, YS, YF, "Auszüge")
    sx = (3.831 + 4.730) / 2
    o += [rect(sx - 0.23, sx + 0.23, 0.50, 0.96, "#c9ced3", "#333", 1), text(sx, 0.70, "Spüle", 9)]
    o += [rect(2.84, 3.30, 1.63, 2.40, "#222", "#333", 1), text(3.07, 2.02, "Kochfeld", 9, color="#fff", rot=-90)]
    for k in range(3):                                                                      # the new north leg
        xa = XF + 0.60 * k
        o += unit(xa, xa + 0.60, YN, TW[2], "", fill="#e8f2e8")
    o += [text((XF + SUED_END) / 2, YN + 0.36, "neu: 3 × 60", 10, weight="bold", color=NEW),
          text((XF + SUED_END) / 2, YN + 0.18, "Unterschränke (Platzhalter)", 9, color=NEW)]
    o += [rect(XW, XF, YS, TW[2], "none", NEW, 2.5), rect(XF, SUED_END, YS, YF, "none", NEW, 2.5),
          rect(XF, SUED_END, YN, TW[2], "none", NEW, 2.5)]
    o += [dim(XF, 2.75, SUED_END, 2.75, f"innen {cm(XF, SUED_END)}"),
          dim(4.95, YF, 4.95, YN, f"innen {cm(YF, YN)}", -90),
          dim(2.55, YS, 2.55, TW[2], "", -90), text(2.50, 2.03, f"U {cm(YS, TW[2])}", 10, color="#c00", rot=-90),
          dim(XF + 0.03, 3.015, XF + 0.03, YN, "")]
    o += [text(4.27, 1.75, "Küche (U)", 15, weight="bold", color=NEW)]
    o += [line(XF, UY, 8.40, UY, NEW, 1, "8 4 2 4"), text(XF + 0.05, UY + 0.05, "Achse U", 9, "start", NEW)]
    return o


def table(y, fill="#e9dcc6", stroke="#8a6a45", dash=None, chairs=True):
    o = []
    if chairs:
        for x in (6.155 + DX, 6.755 + DX, 7.355 + DX):
            for cy in (y + 0.575, y - 0.575):
                o.append(rect(x - 0.21, x + 0.21, cy - 0.21, cy + 0.21, "#efe7da", "#555", 1))
        for x in (TX0 - 0.21, TX1 + 0.21):
            o.append(rect(x - 0.21, x + 0.21, y - 0.21, y + 0.21, "#efe7da", "#555", 1))
    o += [rect(TX0, TX1, y - TW_ / 2, y + TW_ / 2, fill, stroke, 1.5, dash)]
    return o


def lamp(x, y, cross=False, color=LAMP, new=False):
    o = [circle(x, y, 0.06, color, NEW if new else "#333", 2 if new else 1)]
    if cross:
        a, b = P(x, y)
        o.append(f'<path d="M{a-9:.1f},{b-9:.1f} L{a+9:.1f},{b+9:.1f} M{a-9:.1f},{b+9:.1f} L{a+9:.1f},{b-9:.1f}" stroke="{OLD}" stroke-width="2"/>')
    return o


def old():
    """The built state (#65), dashed red."""
    d = "5 4"
    o = [rect(SX[0], 3.374, 3.732, 5.847, "none", OLD, 1, d), rect(4.638, SX[1], 3.732, 5.847, "none", OLD, 1, d)]
    o += [line(SPEISTUER_OLD[0] + 0.01 - 0.82, 3.61, SPEISTUER_OLD[0] + 0.01, 3.61, OLD, 2, d),
          text(SPEISTUER_OLD[0] + 0.4, TW[3] + 0.08, "Öffnung zu", 9, color=OLD)]
    o += [rect(BAUERNSCHRANK[0], BAUERNSCHRANK[1], BAUERNSCHRANK[2], BAUERNSCHRANK[3], "none", OLD, 1.2, d),
          line(BAUERNSCHRANK[0], BAUERNSCHRANK[2], BAUERNSCHRANK[1], BAUERNSCHRANK[3], OLD, 1),
          line(BAUERNSCHRANK[0], BAUERNSCHRANK[3], BAUERNSCHRANK[1], BAUERNSCHRANK[2], OLD, 1),
          text(BAUERNSCHRANK[0] - 0.08, 4.24, "Bauernschrank weg", 10, color=OLD, rot=-90)]
    o += [rect(TX0 - DX, TX1 - DX, TY_OLD - TW_ / 2, TY_OLD + TW_ / 2, "none", OLD, 1.2, d), text(TX1 - DX + 0.05, TY_OLD - 0.42, "Tisch bisher", 9, "start", OLD)]
    return o


def plan():
    o = walls() + speis() + kitchen()
    o += table(TY_NEW) + [text((TX0 + TX1) / 2, TY_NEW - 0.04, "Esstisch 200", 11)]
    o += old()
    o += [dim(8.38, TY_OLD, 8.38, TY_NEW, f"+{cm(TY_OLD, TY_NEW)}", -90)]
    o += [dim(SUED_END, 2.70, TX0, 2.70, cm(SUED_END, TX0)), dim(SUED_END, UY + 0.30, TX0 - 0.42, UY + 0.30, "")]
    o += [text(SUED_END + 0.08, UY + 0.38, f"{cm(SUED_END, TX0 - 0.42)}", 9, "start", OLD)]
    # lamps (v2): evenly over the kitchen run, north wall 4, west wall 4, south wall one each side of the window
    # (symmetric about it), the east wall where the Bauernschrank stood 3; lamps 14 and 8 replaced
    for x in (XW + (SUED_END - XW) * (k + 0.5) / 4 for k in range(4)):
        o += lamp(x, TW[2], new=True)
    for y in (YS + (TW[2] - YS) * (k + 0.5) / 4 for k in range(4)):
        o += lamp(XW, y, new=True)
    for x in (WL, WR):
        o += lamp(x, YS, new=True)
    for y in (EW[0] + (EW[1] - EW[0]) * (k + 0.5) / 3 for k in range(3)):
        o += lamp(8.557, y, new=True)
    o += [text(8.42, 4.24, "3 Lampen", 9, "end", NEW, rot=-90)]
    o += lamp((4.73 + 6.618) / 2, YS)
    o += [text(6.9, 4.6, "frei (alte Küche)", 13, color="#999"), text(6.9, 3.2, "Essen", 15, weight="bold")]
    o += [text(5.75, 3.35, "①", 13, "middle", OLD, "bold")]
    return o


NOTES = ["Umgesetzt (v2 nach Besprechung 2026-12-01):",
         "• Speistür in der Ostwand, Anschlag Süd, öffnet nach Osten; Öffnung in der Trockenwand und Schiebetür entfallen.",
         f"   v2: 2 cm schmäler ({cm(*DS)}, Laibung Süd 2 cm nach Norden): steht offen nur noch {cm(TW[2], DS[0] - (DS[1] - DS[0]))} cm über die Trockenwand.",
         "• Regale 60 tief entlang Flurwand und Trockenwand, Gang 92 dazwischen.",
         f"• Küche als U: dritter Schenkel 60 tief entlang der Trockenwand bis {SUED_END:.2f}, Unterschränke als Platzhalter. Innen {cm(XF, SUED_END)} × {cm(YF, YN)}.",
         "• Bauernschrank im Essen weg.",
         f"• Esstisch auf der U-Achse ({cm(TY_OLD, TY_NEW)} cm nach Norden) und {cm(0, DX)} cm nach Osten: Stirnstuhl West {cm(SUED_END, TX0 - 0.42)} cm vor",
         f"   den Schenkelenden, Ost-Stirnstuhl {cm(TX1 + 0.42, 8.557)} cm vor der Wand.",
         f"• Wandlampen (grün umrandet): Nordwand 4 und Westwand 4 gleichmäßig über der Zeile, Südwand je eine links und",
         f"   rechts vom Fenster (je {cm(WL, WIN_S[0])} cm daneben), Ostwand 3 gleichmäßig zwischen Stube-Durchgang und Abzug. Lampe 8 und 14 entfallen.",
         "Noch offen:",
         f"① Die Speistür streift beim Aufschwenken die ganz offene Küchentür noch um ~{cm(math.hypot(6.10 - 5.49, 4.989 - DS[0]), DS[1] - DS[0])} cm.",
         "   Lampenhöhe über der Arbeitsplatte?"]

HT = PH + 60 + 22 * len(NOTES) + 30
out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{PW:.0f}" height="{HT:.0f}" viewBox="0 0 {PW:.0f} {HT:.0f}">',
       '<defs><pattern id="hatchw" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
       '<line x1="0" y1="0" x2="0" y2="6" stroke="#555" stroke-width="1.5"/></pattern></defs>',
       '<rect width="100%" height="100%" fill="#fff"/>',
       '<g transform="translate(0 34)">',
       '<text x="10" y="-10" font-size="17" font-weight="bold" font-family="Helvetica, Arial">Küche als U v2: Speistür Ost 90, Tisch auf der U-Achse, Lampen (Bestand rot gestrichelt)</text>']
out += plan()
out += [f'<text x="{PW-10:.0f}" y="16" font-size="12" text-anchor="end" font-family="Helvetica, Arial">N ↑   1 m = {S} px</text>', '</g>']
y = PH + 34 + 40
for i, n in enumerate(NOTES):
    h = n.endswith(":")
    out.append(f'<text x="14" y="{y + i * 22:.0f}" font-size="{15 if h else 13}" font-weight="{"bold" if h else "normal"}" fill="{"#000" if h else "#333"}" font-family="Helvetica, Arial">{n}</text>')
out.append('</svg>')
open(sys.argv[1], "w").write("\n".join(out))
