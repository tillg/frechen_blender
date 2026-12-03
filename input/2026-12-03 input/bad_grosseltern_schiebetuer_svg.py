"""Question drawing for #135 (Bad Großeltern umgestalten, 2026-12-03): the user's sketch marks the east side, today open
to the bedroom from the old niche front to the shaft (house y 10.076 .. 12.33, 225 wide), with "Schieb". The issue text
does not mention it. Three options for that opening; the rest of #135 as built (front wall gone, west window cut 25 %
from the south, double basin on the west wall, north window gone, a Schrankwand along the north wall).
House coordinates (bad.py). Usage: python3 bad_grosseltern_schiebetuer_svg.py bad_grosseltern_schiebetuer.svg"""
import math, sys
S, X0, X1, Y0, Y1 = 150, -1.0, 4.1, 8.20, 12.95
PW, PH = (X1 - X0) * S, (Y1 - Y0) * S

def P(x, y): return ((x - X0) * S, (Y1 - y) * S)
def rect(x0, x1, y0, y1, fill="#bbb", stroke="#333", sw=1, dash=None, op=1, PP=None):
    PP = PP or P
    (a, b), (c, d) = PP(x0, y1), PP(x1, y0)
    a, c = min(a, c), max(a, c); b, d = min(b, d), max(b, d)
    da = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<rect x="{a:.1f}" y="{b:.1f}" width="{c-a:.1f}" height="{d-b:.1f}" fill="{fill}" fill-opacity="{op}" stroke="{stroke}" stroke-width="{sw}"{da}/>'
def line(x0, y0, x1, y1, stroke="#333", sw=1.5, dash=None, PP=None):
    PP = PP or P
    (a, b), (c, d) = PP(x0, y0), PP(x1, y1)
    da = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<line x1="{a:.1f}" y1="{b:.1f}" x2="{c:.1f}" y2="{d:.1f}" stroke="{stroke}" stroke-width="{sw}"{da}/>'
def text(x, y, s, size=13, anchor="middle", color="#000", weight="normal", rot=0, PP=None):
    a, b = (PP or P)(x, y)
    tr = f' transform="rotate({rot} {a:.1f} {b:.1f})"' if rot else ""
    return f'<text x="{a:.1f}" y="{b:.1f}" font-size="{size}" text-anchor="{anchor}" fill="{color}" font-weight="{weight}" font-family="Helvetica, Arial"{tr}>{s}</text>'
def poly(pts, fill="#fff", stroke="#333", sw=1.2, dash=None, PP=None):
    da = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<polygon points="{" ".join("%.1f,%.1f" % (PP or P)(x, y) for x, y in pts)}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{da}/>'
def circle(x, y, r, stroke="#333", fill="none", PP=None):
    a, b = (PP or P)(x, y)
    return f'<circle cx="{a:.1f}" cy="{b:.1f}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="1.2"/>'
def toilet(cx, wy, stroke="#333", fill="#fff", dash=None, label="WC"):
    pts = [(cx + 0.18 * math.cos(math.pi * i / 12), wy + 0.19 + 0.33 * math.sin(math.pi * i / 12)) for i in range(13)]
    return (rect(cx - 0.20, cx + 0.20, wy, wy + 0.19, fill, stroke, 1.2, dash) +
            poly([(cx + 0.18, wy + 0.19)] + pts + [(cx - 0.18, wy + 0.19)], fill, stroke, 1.2, dash) +
            (text(cx, wy + 0.33, label, 11, color=stroke) if label else ""))
def dim(x0, y0, x1, y1, s, rot=0, PP=None, size=11):
    PP = PP or P
    o = line(x0, y0, x1, y1, "#c00", 1, PP=PP)
    for x, y in ((x0, y0), (x1, y1)):                       # end ticks
        a, b = PP(x, y)
        o += f'<line x1="{a-3:.1f}" y1="{b+3:.1f}" x2="{a+3:.1f}" y2="{b-3:.1f}" stroke="#c00" stroke-width="1"/>'
    a, b = PP((x0 + x1) / 2, (y0 + y1) / 2)
    if rot:
        return o + f'<text x="{a-4:.1f}" y="{b:.1f}" font-size="{size}" text-anchor="middle" fill="#c00" font-family="Helvetica, Arial" transform="rotate({rot} {a-4:.1f} {b:.1f})">{s}</text>'
    return o + f'<text x="{a:.1f}" y="{b-4:.1f}" font-size="{size}" text-anchor="middle" fill="#c00" font-family="Helvetica, Arial">{s}</text>'
def lamp(x, y, PP=None, cross=False):
    o = circle(x, y, 7, "#b08a2e", "#fff6d8", PP)
    if cross:
        a, b = (PP or P)(x, y)
        o += f'<path d="M{a-10:.1f},{b-10:.1f} L{a+10:.1f},{b+10:.1f} M{a-10:.1f},{b+10:.1f} L{a+10:.1f},{b-10:.1f}" stroke="#c00" stroke-width="2"/>'
    return o
def cm(a, b): return "%g" % round(abs(b - a) * 100, 1)

WALL, GLASS, WIN, NEW, OLD = "#9a9a9a", "#2a7ab0", "#cfeefc", "#e07a10", "#c00"
BX0, BX1, BY0, BY1 = 0.31, 2.358, 8.656, 12.473        # the Bad's inner faces
EW, OA, OB = 2.657, 10.076, 12.33                      # bedroom partition's east face; the opening today
XS = BX0 + 0.90                                        # shower glass line
WN = (10.285 + 0.25 * 1.485, 11.77)                    # west window, cut 25 % from the south (left, seen from inside)
BA, BB = WN[0] - 0.60, WN[0] + 0.60                    # double basin 120 on the west wall, half under the window

def room(dx):
    Q = lambda x, y: ((x - X0 + dx) * S, (Y1 - y) * S)
    o = [rect(0, BX0, 8.3, 12.787, WALL, PP=Q), rect(0, EW, BY1, 12.787, WALL, PP=Q), rect(BX0, BX1, 8.506, BY0, WALL, PP=Q),
         rect(BX1, EW, 8.3, OA, WALL, PP=Q), rect(BX1, EW, OB, BY1, WALL, PP=Q)]
    o.append(rect(0.03, 0.28, *WN, WIN, GLASS, 2, PP=Q))
    o.append(rect(BX0, XS, BY0, BY0 + 1.30, "#dbe7f3", "none", PP=Q)); o.append(text((BX0 + XS) / 2, 9.2, "Dusche", 11, PP=Q))
    o.append(line(XS, BY0, XS, BY0 + 0.75, GLASS, 4, PP=Q)); o.append(toilet((XS + BX1) / 2, BY0, PP=Q) if False else "")
    o.append(text((XS + BX1) / 2, 9.0, "WC", 11, PP=Q))
    o.append(rect(BX0, BX0 + 0.50, BA, BB, "#fff", "#333", 1.2, PP=Q)); o.append(text(BX0 + 0.25, (BA + BB) / 2, "HWB 120", 10, rot=-90, PP=Q))
    o.append(rect(BX0, 2.035, BY1 - 0.60, BY1, "#e9dcc4", NEW, 2, PP=Q)); o.append(text(1.17, BY1 - 0.33, "Schrankwand", 11, weight="bold", PP=Q))
    o.append(text(3.3, 11.2, "Schlafzimmer", 11, color="#666", PP=Q))
    return o, Q

def option(dx, kind):
    o, Q = room(dx)
    if kind == "A":                                    # a sliding leaf 100 in a narrowed opening, parking south
        a, b = 11.10, 12.10
        o.append(rect(BX1, EW, OA, a, WALL, PP=Q)); o.append(rect(BX1, EW, b, OB, WALL, PP=Q))
        o.append(rect(BX1 - 0.07, BX1 - 0.03, a - 1.02, a + 0.02, "#bfe3f5", GLASS, 2, PP=Q))
        o.append(line(BX1 - 0.05, a + 0.05, BX1 - 0.05, b - 0.05, GLASS, 1, "4 3", PP=Q))
        o.append(dim(EW + 0.12, a, EW + 0.12, b, "100", -90, PP=Q))
    elif kind == "B":                                  # two sliding leaves closing the whole 225
        m = (OA + OB) / 2
        o.append(rect(BX1 - 0.07, BX1 - 0.03, OA - 0.02, m + 0.02, "#bfe3f5", GLASS, 2, PP=Q))
        o.append(rect(BX1 - 0.12, BX1 - 0.08, m - 0.02, OB + 0.02, "#bfe3f5", GLASS, 2, PP=Q))
        o.append(dim(EW + 0.12, OA, EW + 0.12, OB, cm(OA, OB), -90, PP=Q))
    else:                                              # stays open
        o.append(line(BX1 + 0.15, OA, BX1 + 0.15, OB, OLD, 1, "4 3", PP=Q))
        o.append(text(EW + 0.15, (OA + OB) / 2, f"offen {cm(OA, OB)}", 10, color=OLD, rot=-90, PP=Q))
    return o

TITLES = {"A": "A (empfohlen): Öffnung auf 100 verkleinert, Glas-Schiebetür", "B": "B: ganze Öffnung 225, 2 Glas-Schiebeflügel",
          "C": "C: offen lassen wie heute"}
PW1 = (X1 - X0) * S
out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{3 * PW1:.0f}" height="{PH + 60:.0f}" viewBox="0 0 {3 * PW1:.0f} {PH + 60:.0f}">',
       '<rect width="100%" height="100%" fill="#fff"/>']
for i, k in enumerate("ABC"):
    out.append(f'<g transform="translate(0 40)">'); out += option(i * (X1 - X0), k); out.append('</g>')
    out.append(f'<text x="{i * PW1 + 10:.0f}" y="24" font-size="15" font-weight="bold" font-family="Helvetica, Arial">{TITLES[k]}</text>')
out.append('</svg>')
open(sys.argv[1], "w").write("\n".join(out))
