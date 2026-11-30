"""Draft drawing: the Küche moves into the SW corner of the Essen (Heizraum wall x terrace wall), after the sketch
kueche_skizze.png (2026-11-30). Panels: today, the proposal, three Speis door variants, one kitchen run variant.
House coordinates (north up), 1 m = S px. Usage: python3 kueche_optionen_svg.py kueche_optionen.svg"""
import math, sys

V = {}                                                   # current view: S, X0, Y1


def P(x, y): return ((x - V["X0"]) * V["S"], (V["Y1"] - y) * V["S"])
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
    return f'<circle cx="{a:.1f}" cy="{b:.1f}" r="{r * V["S"]:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
def arc(hx, hy, x0, y0, x1, y1, color="#333"):
    """Quarter arc of a door swing about the hinge (hx, hy) from (x0, y0) to (x1, y1)."""
    (a, b), (c, d), r = P(x0, y0), P(x1, y1), math.hypot(x0 - hx, y0 - hy) * V["S"]
    return f'<path d="M{a:.1f},{b:.1f} A{r:.1f},{r:.1f} 0 0 1 {c:.1f},{d:.1f}" fill="none" stroke="{color}" stroke-width="1" stroke-dasharray="3 3"/>'
def dim(x0, y0, x1, y1, s, rot=0):
    dx, dy = (0.08, 0) if rot else (0, 0.05)
    return line(x0, y0, x1, y1, "#c00", 1) + text((x0 + x1) / 2 + dx, (y0 + y1) / 2 + dy, s, 10, color="#c00", rot=rot)


WALL, WIN, GLASS, WOOD, FRONT, GRANIT = "#9a9a9a", "#cfeefc", "#2a7ab0", "#c8a46e", "#5d7a99", "#d8d4cc"
RED, NEW, LAMP = "#c00", "#1a8a3a", "#f2c200"
SPEIS_X = (2.774, 5.238)                               # the Speis's inner faces (west wall .. Küche wall)
SHELF_A, SHELF_B = (5.249, 5.847), (3.732, 4.33)        # shelves along the Flur wall and the drywall
DOOR_K = (6.10, 6.96)                                  # Küche door (Flur wall), hinged west, opened into the room
TABLE = (5.055, 7.055, 1.18, 1.91)                     # dining table today


def walls(speis_east_door=True, drywall_gap=None):
    o = [rect(2.358, 2.772, 0.0, 6.349, WALL),                                         # west wall (Heizraum)
         rect(2.358, 9.4, 0.0, 0.415, WALL),                                           # south wall (terrace)
         rect(2.358, DOOR_K[0], 5.849, 6.349, WALL), rect(DOOR_K[1], 9.4, 5.849, 6.349, WALL),   # Flur wall
         rect(8.557, 9.056, 0.415, 0.54, WALL), rect(8.557, 9.056, 2.938, 5.849, WALL)]  # east wall, Stube opening
    o += [rect(3.831, 4.730, 0.03, 0.385, WIN, "#333", 1), rect(6.618, 7.917, 0.03, 0.385, WIN, "#333", 1)]
    o += [text(4.28, -0.2, "Fenster (Brüstung 103)", 10), text(7.27, -0.2, "Terrassentür", 10)]
    if speis_east_door:                                                                 # Speis / Küche wall
        o += [rect(5.24, 5.49, 3.73, 4.33, WALL), rect(5.24, 5.49, 5.249, 5.849, WALL)]
    else:
        o += [rect(5.24, 5.49, 3.73, 5.849, WALL)]
    for xa, xb in ([(2.772, drywall_gap[0]), (drywall_gap[1], 5.49)] if drywall_gap else [(2.772, 5.49)]):
        o.append(rect(xa, xb, 3.64, 3.73, WALL))                                         # drywall + B's board back
    o += [rect(8.227, 8.555, 5.55, 5.849, "#eee", "#333", 1, "4 3"), text(8.39, 5.68, "Kamin", 9)]
    o += [text(1.8, 3.0, "Heizraum", 13, color="#666", rot=-90), text(9.25, 1.75, "Stube", 13, color="#666", rot=-90),
          text(4.5, 6.6, "Flur", 13, color="#666"), text(5.9, -0.45, "Terrasse", 13, color="#666")]
    o += [line(DOOR_K[0], 5.849, DOOR_K[0], 5.849 - 0.86, "#333", 3), arc(DOOR_K[0], 5.849, DOOR_K[1], 5.849,
                                                                          DOOR_K[0], 5.849 - 0.86),
          text(6.55, 6.1, "Küchentür", 10)]
    return o


def shelves(b_parts):
    o = [rect(*SPEIS_X, *SHELF_A, WOOD, "#333", 1), text(4.0, 5.5, "Regal A", 10)]
    for xa, xb in b_parts:
        o += [rect(xa, xb, *SHELF_B, WOOD, "#333", 1), text((xa + xb) / 2, 3.98, "Regal B", 10)]
    o.append(text(4.0, 4.82, "Speis", 14, weight="bold"))
    return o


def table(x0, chairs=True, color="#8a6a45", dash=None, fill="#e9dcc6"):
    x1, ya, yb = x0 + 2.0, TABLE[2], TABLE[3]
    o = []
    if chairs:
        for x in (x0 + 0.4, x0 + 1.0, x0 + 1.6):
            o += [rect(x - 0.2, x + 0.2, 2.0, 2.4, "#efe7da", "#555", 1), rect(x - 0.2, x + 0.2, 0.69, 1.09, "#efe7da", "#555", 1)]
        o += [rect(x0 - 0.5, x0 - 0.1, 1.345, 1.745, "#efe7da", "#555", 1), rect(x1 + 0.1, x1 + 0.5, 1.345, 1.745, "#efe7da", "#555", 1)]
    o += [rect(x0, x1, ya, yb, fill, color, 1.5, dash), text(x0 + 1.0, 1.5, "Esstisch 200", 11)]
    return o


def unit(x0, x1, y0, y1, label="", rot=0, fill=FRONT):
    o = [rect(x0, x1, y0, y1, GRANIT, "#333", 1)]
    if label:
        o.append(text((x0 + x1) / 2, (y0 + y1) / 2 - 0.03, label, 9, rot=rot))
    return o


def sink(xc, yc, along_x=True):
    w, d = (0.46, 0.40) if along_x else (0.40, 0.46)
    return [rect(xc - w / 2, xc + w / 2, yc - d / 2, yc + d / 2, "#c9ced3", "#333", 1), text(xc, yc - 0.04, "Spüle", 9)]


def cooktop(xc, yc, along_x=True):
    w, d = (0.80, 0.46) if along_x else (0.46, 0.80)
    o = [rect(xc - w / 2, xc + w / 2, yc - d / 2, yc + d / 2, "#222", "#333", 1)]
    for sx, sy in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
        ox, oy = (sx * 0.22, sy * 0.11) if along_x else (sx * 0.11, sy * 0.22)
        o.append(circle(xc + ox, yc + oy, 0.07, "none", "#ddd"))
    o.append(text(xc, yc - 0.03, "Kochfeld", 9, color="#fff"))
    return o


def lamp(x, y, note=""):
    o = [circle(x, y, 0.06, LAMP, "#333")]
    if note:
        o.append(text(x, y - 0.17, note, 9, color=RED))
    return o


def gone(x0, x1, y0, y1, label):
    return [rect(x0, x1, y0, y1, "none", RED, 1, "5 4"), text((x0 + x1) / 2, (y0 + y1) / 2 - 0.03, label, 9, color=RED)]


# ---- panels -------------------------------------------------------------------------------------------------------
def today():
    o = walls() + shelves([SPEIS_X])
    o += [line(5.53, 4.33, 5.53, 3.41, "#333", 3), arc(5.49, 4.33, 5.49, 5.249, 5.53, 3.41), text(5.9, 4.6, "Speistür", 10)]
    o += unit(7.05, 8.555, 5.249, 5.847, "Spülzeile") + unit(6.57, 8.555, 3.03, 3.68, "Halbinsel")
    o += cooktop(7.565, 3.35)
    o += unit(7.957, 8.555, 3.68, 4.26, "Ostzeile", -90) + [rect(7.972, 8.555, 4.30, 5.10, "#444", "#333"),
                                                          text(8.27, 4.70, "Wamsler", 9, color="#fff", rot=-90)]
    o += [rect(5.49, 6.002, 5.297, 5.849, FRONT, "#333", 1), text(5.75, 5.55, "Besen", 9, color="#fff")]
    o += [rect(2.772, 3.372, 0.9775, 3.0775, "#a0522d", "#333", 1), text(3.07, 2.03, "Bauernschrank", 10, color="#fff", rot=-90)]
    o += table(TABLE[0])
    o += [text(7.0, 4.6, "Küche", 14, weight="bold"), text(4.0, 2.7, "Essen", 14, weight="bold")]
    o += lamp(7.46, 5.82) + lamp(8.53, 3.96) + lamp(5.674, 0.44) + lamp(3.90, 3.61) + lamp(4.72, 3.61)
    return o


def kitchen_l(sink_south=True):
    """The L in the SW corner: west leg x 2.772 .. 3.392 to y 3.00, south leg y 0.415 .. 1.035 to x 5.18."""
    o = unit(2.772, 3.392, 0.415, 1.035, "Ecke") + unit(2.772, 3.392, 1.035, 1.60, "Auszüge", -90)
    o += unit(2.772, 3.392, 1.60, 2.40) + unit(2.772, 3.392, 2.40, 3.00, "Backofen", -90)
    o += unit(3.392, 3.98, 0.415, 1.035, "GS 60") + unit(3.98, 4.58, 0.415, 1.035)
    o += unit(4.58, 5.18, 0.415, 1.035, "Auszüge")
    if sink_south:
        o += sink(4.28, 0.73) + cooktop(3.08, 2.00, along_x=False)
    else:
        o += cooktop(4.28, 0.73) + sink(3.08, 2.00, along_x=False)
    o += [dim(2.772, 1.16, 5.18, 1.16, "240"), dim(3.52, 0.415, 3.52, 3.00, "", 0),
          text(3.60, 2.3, "258", 10, color=RED, rot=-90)]
    o.append(text(4.2, 1.35, "neue Küche", 13, weight="bold", color=NEW))
    return o


def speis_door_a():
    """Opening at the east end of the south wall, leaf slides west on the Essen side; B shortened, east door closed."""
    o = [rect(4.38, 5.22, 3.64, 3.73, "#fff", "none"), line(3.46, 3.61, 4.38, 3.61, NEW, 4),
         line(4.38, 3.59, 5.30, 3.59, NEW, 1, "4 3"), text(3.92, 3.80, "Schiebetür offen", 9, color=NEW),
         text(4.80, 3.78, "Öffnung 84", 9, color=NEW), rect(5.24, 5.49, 4.33, 5.249, "#ccc", RED, 1),
         text(5.365, 4.79, "zu", 9, color=RED, rot=-90)]
    return o


DOOR_S = (3.606, 4.406)                               # Speis door: centred in the south wall, opening 80
LEAF = 0.82                                            # its sliding leaf: 1 cm over the opening on each side


def speis_mitte():
    """Speis door centred in the south wall (sliding leaf on the Essen side, runs east); a middle aisle from the door
    north, the shelves left and right of it along the west wall and the Küche wall; the east door closed."""
    xa, xb, d = SPEIS_X[0], SPEIS_X[1], 0.60
    o = walls(False, DOOR_S)
    o += [rect(xa, xa + d, 3.732, 5.847, WOOD, "#333", 1), text(xa + d / 2, 4.79, "Regal links", 10, rot=-90),
          rect(xb - d, xb, 3.732, 5.847, WOOD, "#333", 1), text(xb - d / 2, 4.79, "Regal rechts", 10, rot=-90),
          text(4.006, 5.05, "Speis", 14, weight="bold"), text(4.006, 4.80, "Mittelgang", 10),
          line(4.006, 3.85, 4.006, 4.55, "#555", 1, "3 3")]
    o += [dim(xa, 5.65, xa + d, 5.65, "60"), dim(xa + d, 5.65, xb - d, 5.65, "126"), dim(xb - d, 5.65, xb, 5.65, "60"),
          dim(4.25, 3.73, 4.25, 5.847, "211", rot=-90)]
    o += [line(DOOR_S[0] + 0.01 - LEAF, 3.61, DOOR_S[0] + 0.01, 3.61, NEW, 4),
          line(DOOR_S[0] - 0.01, 3.59, DOOR_S[1] + 0.01, 3.59, NEW, 1, "4 3"),
          text(DOOR_S[0] + 0.01 - LEAF / 2, 3.45, "← Schiebetür offen", 9, color=NEW), text(4.006, 3.78, "Öffnung 80", 9, color=NEW),
          rect(5.24, 5.49, 4.33, 5.249, "#ccc", RED, 1), text(5.365, 4.79, "zu", 9, color=RED, rot=-90)]
    lx = (DOOR_S[1] + 5.49) / 2                                                      # lamp 14: middle of the wall piece
    o += gone(3.84, 3.96, 3.55, 3.67, "") + [text(3.9, 3.22, "Lampe 13 weg", 9, color=RED)]
    o += lamp(lx, 3.61) + [text(lx, 3.22, "Lampe 14 mittig", 9, color=NEW)]
    return o


def proposal():
    o = speis_mitte()
    o += gone(7.05, 8.555, 5.249, 5.847, "Spülzeile") + gone(6.57, 8.555, 3.03, 3.68, "Halbinsel")
    o += gone(7.972, 8.555, 4.30, 5.10, "Wamsler") + [rect(5.49, 6.002, 5.297, 5.849, FRONT, "#333", 1), text(5.75, 5.55, "Besen", 9, color="#fff")]
    o += kitchen_l()
    o += [rect(7.955, 8.555, 3.194, 5.294, "#a0522d", "#333", 1), text(8.25, 4.24, "Bauernschrank 210", 10, color="#fff", rot=-90)]
    o += [dim(7.85, 2.938, 7.85, 3.194, ""), dim(7.85, 5.294, 7.85, 5.55, "")]
    o += [rect(TABLE[0], TABLE[1], TABLE[2], TABLE[3], "none", RED, 1, "5 4"), text(5.2, 1.98, "heute", 9, color=RED)]
    o += table(5.755)
    o += [text(6.755, 2.55, "Tisch 70 Richtung Stube", 10)]
    o += [text(7.0, 4.6, "frei", 14, color="#999"), text(4.0, 2.7, "Essen", 14, weight="bold")]
    o += lamp(5.674, 0.44)
    o += gone(8.47, 8.59, 3.90, 4.02, "") + lamp(8.53, 3.066) + [text(8.0, 2.75, "Lampe 8 neben den Schrank", 9, color=NEW)]
    return o


def speis_variant(kind):
    if kind == "A":
        return walls(False, (4.38, 5.22)) + shelves([(SPEIS_X[0], 4.33)]) + speis_door_a()
    if kind == "B":
        o = walls(False, (3.55, 4.40)) + shelves([(SPEIS_X[0], 3.53), (4.42, SPEIS_X[1])])
        o += [line(4.40, 3.61, 5.32, 3.61, NEW, 4), line(3.55, 3.59, 4.40, 3.59, NEW, 1, "4 3"),
              text(4.86, 3.45, "Schiebetür offen", 9, color=NEW), text(3.97, 3.78, "Öffnung 85", 9, color=NEW),
              rect(5.24, 5.49, 4.33, 5.249, "#ccc", RED, 1), text(5.365, 4.79, "zu", 9, color=RED, rot=-90)]
        return o + lamp(4.72, 3.61) + [text(4.72, 3.2, "Lampe 14: Tür läuft davor", 9, color=RED)]
    o = walls() + shelves([SPEIS_X])
    o += [line(5.53, 3.41, 5.53, 4.33, NEW, 4), line(5.53, 4.33, 5.53, 5.249, NEW, 1, "4 3"),
          text(5.75, 3.9, "Schiebetür offen", 9, color=NEW, rot=-90), text(5.2, 3.15, "Blatt steht 30 über die Wandecke", 9, color=RED)]
    return o


def kitchen_variant():
    o = walls(False, (4.38, 5.22)) + shelves([(SPEIS_X[0], 4.33)]) + speis_door_a() + kitchen_l(False)
    return o


def view(S, X0, X1, Y0, Y1):
    return dict(S=S, X0=X0, X1=X1, Y0=Y0, Y1=Y1, W=(X1 - X0) * S, H=(Y1 - Y0) * S)


BIG = view(105, 1.5, 9.6, -0.7, 6.8)
SMALL = view(85, 2.0, 6.4, 2.6, 6.8)
CORNER = view(85, 1.6, 6.0, -0.7, 4.3)
SPEIS = view(110, 2.2, 6.2, 2.9, 6.75)
rows = [[("Heute", today, BIG)],
        [("Neu: Küche ins Eck Heizraum/Terrasse, Speistür Süd-Mitte, Bauernschrank Stubenwand, Tisch +0,7", proposal, BIG)],
        [("Speis neu: Schiebetür mittig (öffnet nach links), Regale links und rechts vom Mittelgang", speis_mitte, SPEIS)]]
W = max(sum(v["W"] + 20 for _, _, v in r) for r in rows)
H = sum(max(v["H"] for _, _, v in r) + 60 for r in rows)
out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.0f}" height="{H:.0f}" viewBox="0 0 {W:.0f} {H:.0f}">',
       '<rect width="100%" height="100%" fill="#fff"/>']
y = 40
for r in rows:
    x = 10
    for title, fn, v in r:
        V.update(v)
        out.append(f'<g transform="translate({x:.0f} {y:.0f})">')
        out.append(f'<rect x="0" y="0" width="{v["W"]:.0f}" height="{v["H"]:.0f}" fill="none" stroke="#ddd"/>')
        out.append(f'<text x="4" y="-10" font-size="{15 if v is BIG else 13}" font-weight="bold" font-family="Helvetica, Arial">{title}</text>')
        cid = f"c{x:.0f}_{y:.0f}"
        out.append(f'<clipPath id="{cid}"><rect width="{v["W"]:.0f}" height="{v["H"]:.0f}"/></clipPath>')
        out += [f'<g clip-path="url(#{cid})">'] + fn() + ['</g>']
        out.append(f'<text x="{v["W"] - 6:.0f}" y="16" font-size="11" text-anchor="end" font-family="Helvetica, Arial">N ↑</text>')
        out.append('</g>')
        x += v["W"] + 20
    y += max(v["H"] for _, _, v in r) + 60
out.append('</svg>')
open(sys.argv[1], "w").write("\n".join(out))
