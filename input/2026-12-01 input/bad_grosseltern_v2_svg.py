"""Draft drawing for the next planning cycle of the Bad Großeltern (request 2026-11-30, the user's sketch over the viewer
screenshot): WC and shower swap sides, the niche's opening over the WC is walled up and a hinged door at the east end
opens into the Bad, a double-width basin on the walled-up front wall under a mirror with two lamps (as the OG
Gästebad), the west window narrower (~75 %, its north end cut), a Kommode under the north window and a Schrank in the
NW corner (lamp 29 goes). House coordinates (bad.py: BAD_AT, W, D, NICHE); the built layout dashed red.
Usage: python3 bad_grosseltern_v2_svg.py bad_grosseltern_v2.svg"""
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
H = 2.40                                               # EG ceiling (hc.Z_EG_TOP)
BX0, BX1, BY0, BY1 = 0.31, 2.358, 8.656, 12.473        # the Bad's inner faces (bad.BAD_AT, W, D)
NF, NB = BY0 + 1.42 - 0.12, BY0 + 1.42                 # niche front wall: south face (1.30 clear), north face
EW = 2.657                                             # partition to the bedroom: open from NB to 12.33
# niche, swapped: shower west, toilet east
XS, GL = BX0 + 0.90, 0.75                              # glass line (shower 90 wide), glass from the south wall
TX = (XS + BX1) / 2                                    # toilet axis, centred east of the glass
WCF = (9.12, 9.69, 1.57, 2.17)                         # the WC window in the west wall (build_eg): now in the shower
# front wall, north face: basin, door
BA, BB, BD = BX0 + 0.02, BX0 + 1.22, 0.47              # Waschbecken doppelt 120 x 47
DA, DB = 1.554, 2.314                                  # door opening 76 (as the Duschbad's), hinged at DB, opens north
MZ, MH = 1.17, 0.85                                    # mirror bottom, height (as bad.py / the Gästebad)
LH = 2.10                                              # hc.WANDLAMPE_SPIEGEL_H
# west window: old (bad.WESTFENSTER) and new, the north end cut (the sketch's hatching)
WOLD = (10.285, 12.265)
WNEW = (10.285, 10.285 + 0.75 * (WOLD[1] - WOLD[0]))   # 148.5
# north wall: Schrank in the NW corner, Kommode under the north window (bad.FENSTER 1.109 .. 2.008, sill 1.00)
SW, SD, SH = 0.60, 0.60, 2.00                          # Schrank width (along the north wall), depth, height
FN = (1.109, 2.008)
KA, KB, KD, KH = (FN[0] + FN[1]) / 2 - 0.50, (FN[0] + FN[1]) / 2 + 0.50, 0.45, 0.85   # Kommode 100 x 45, 85 high

def plan():
    o = [rect(0, BX0, 8.3, 12.787, WALL), rect(0, EW + 0.4, BY1, 12.787, WALL),                  # west, north outer walls
         rect(BX0, BX1, 8.506, BY0, WALL),                                                       # south wall (back hall)
         rect(BX1, EW, 8.3, NB, WALL), rect(BX1, EW, 12.33, BY1, WALL)]                         # partition stubs
    o.append(text(3.35, 11.25, "Schlafzimmer", 14, color="#666")); o.append(text(3.35, 11.05, "Oma &amp; Opa", 14, color="#666"))
    o.append(text(1.33, 8.36, "hinterer Flur", 11, color="#666"))
    o.append(text(EW + 0.07, 11.2, "offen zum Schlafzimmer", 10, color="#666", rot=-90))
    o.append(rect(FN[0], FN[1], BY1 + 0.03, BY1 + 0.28, WIN, "#333", 1)); o.append(text(1.56, 12.84, "Nordfenster (bleibt, Brüstung 100)", 10))
    # west window: old dashed, new solid; the cut part hatched
    o.append(rect(0.0, BX0, WOLD[0], WOLD[1], "none", OLD, 1.2, "5 4"))
    o.append(rect(0.03, 0.28, WNEW[1], WOLD[1], "url(#hatch)", "none"))
    o.append(rect(0.03, 0.28, *WNEW, WIN, GLASS, 2))
    o.append(text(-0.20, sum(WNEW) / 2, f"Westfenster NEU {cm(*WNEW)}", 12, weight="bold", color=GLASS, rot=-90))
    o.append(text(-0.42, sum(WNEW) / 2, f"(bisher {cm(*WOLD)}, Brüstung 75 bis Decke)", 10, color=GLASS, rot=-90))
    o.append(text(-0.20, (WNEW[1] + WOLD[1]) / 2, "zu", 11, color=OLD, rot=-90))
    o.append(rect(0.03, 0.28, WCF[0], WCF[1], WIN, "#333", 1)); o.append(text(-0.20, sum(WCF[:2]) / 2, "WC-Fenster", 10, rot=-90))
    o.append(text(-0.40, sum(WCF[:2]) / 2, "Brüstung 157", 10, rot=-90))
    # niche: one room WC + shower, swapped
    o.append(rect(BX0, BX1, BY0, NF, "#eef2f6", "none"))
    o.append(rect(BX0, XS, BY0, NF, "#dbe7f3", "none"))
    o.append(rect(BX0, BX0 + 0.018, BY0, NF, "#c9b48f", "none")); o.append(rect(BX0, XS, BY0, BY0 + 0.018, "#c9b48f", "none"))
    o.append(rect(BX0, XS, NF - 0.018, NF, "#c9b48f", "none"))
    o.append(rect(XS, BX1, BY0, BY0 + 0.02, "#3c5a85", "none")); o.append(rect(BX1 - 0.02, BX1, BY0, NF, "#3c5a85", "none"))
    o.append(line(XS, BY0, XS, BY0 + GL, GLASS, 4))
    o.append(text((BX0 + XS) / 2, 9.55, "Dusche", 14, weight="bold")); o.append(text((BX0 + XS) / 2, 9.38, "90 × 130", 11))
    o.append(circle((BX0 + XS) / 2, 9.05, 7)); o.append(text((BX0 + XS) / 2, 8.78, "Brause Südwand", 9, color="#555"))
    o.append(toilet(TX, BY0)); o.append(lamp(TX, BY0 + 0.05))
    o.append(text(TX, 9.55, "WC", 14, weight="bold")); o.append(text(TX + 0.30, 9.10, "Fliesen", 9, color="#3c5a85"))
    o.append(dim(XS + 0.06, BY0, XS + 0.06, BY0 + GL, f"Glas {cm(0, GL)}", -90))
    o.append(dim(XS + 0.06, BY0 + GL, XS + 0.06, NF, f"Einstieg {cm(GL, NF - BY0)}", -90, size=10))
    # front wall: walled up over the old opening, the door at the east end
    o.append(rect(BX0, DA, NF, NB, WALL)); o.append(rect(DB, BX1, NF, NB, WALL))
    o.append(rect(BX0, 1.334, NF, NB, "url(#hatchw)", "none")); o.append(text(0.82, NF - 0.12, "zugemauert", 10, color="#555"))
    o.append(line(DB, NB, DB, NB + (DB - DA), "#333", 3))                                          # leaf open 90 deg
    a, b = P(DA, NB); c, d = P(DB, NB + (DB - DA))
    o.append(f'<path d="M{a:.1f},{b:.1f} A{(DB-DA)*S:.1f},{(DB-DA)*S:.1f} 0 0 1 {c:.1f},{d:.1f}" fill="none" stroke="#333" stroke-width="1" stroke-dasharray="4 3"/>')
    o.append(text((DA + DB) / 2 - 0.05, NB + 0.30, f"Tür {cm(DA, DB)}", 11, weight="bold"))
    o.append(text((DA + DB) / 2 - 0.05, NB + 0.16, "öffnet ins Bad", 9))
    # basin, mirror, lamps on the front wall's north face
    o.append(rect(BA, BB, NB, NB + BD, "#fff", "#333", 1.2)); o.append(rect(BA + 0.08, (BA + BB) / 2 - 0.03, NB + 0.10, NB + 0.40, "none", "#999", 1))
    o.append(rect((BA + BB) / 2 + 0.03, BB - 0.08, NB + 0.10, NB + 0.40, "none", "#999", 1))
    o.append(text((BA + BB) / 2, NB + 0.27, "Waschbecken doppelt 120 × 47", 11, weight="bold"))
    o.append(line(BA, NB + 0.015, BB, NB + 0.015, GLASS, 3))
    o.append(lamp(BA + (BB - BA) / 4, NB + 0.08)); o.append(lamp(BB - (BB - BA) / 4, NB + 0.08))
    # chain along the front wall
    y = NB + 0.62
    for a_, b_ in ((BX0, BA), (BA, BB), (BB, DA), (DA, DB), (DB, BX1)):
        o.append(dim(a_, y, b_, y, cm(a_, b_) if b_ - a_ > 0.2 else "", size=10))
    o.append(text(BX0 - 0.04, y + 0.10, "2", 9, color="#c00")); o.append(text((BB + DA) / 2, y + 0.10, cm(BB, DA), 9, color="#c00"))
    o.append(text((DB + BX1) / 2 + 0.04, y + 0.10, cm(DB, BX1), 9, color="#c00"))
    # north wall: Schrank, Kommode; lamp 29 goes
    o.append(rect(BX0, BX0 + SW, BY1 - SD, BY1, "#e9dcc4", NEW, 2)); o.append(text(BX0 + SW / 2, BY1 - SD / 2 + 0.03, "Schrank", 12, weight="bold"))
    o.append(text(BX0 + SW / 2, BY1 - SD / 2 - 0.12, f"{cm(0, SW)} × {cm(0, SD)}", 10))
    o.append(rect(KA, KB, BY1 - KD, BY1, "#e9dcc4", NEW, 2)); o.append(text((KA + KB) / 2, BY1 - KD / 2 + 0.03, "Kommode", 12, weight="bold"))
    o.append(text((KA + KB) / 2, BY1 - KD / 2 - 0.12, f"{cm(KA, KB)} × {cm(0, KD)}", 10))
    o.append(lamp(0.71, BY1 - 0.05, cross=True)); o.append(text(0.71 + 0.05, BY1 + 0.08, "Lampe weg", 9, "start", OLD))
    o.append(text(1.55, 11.20, "Bad", 16, weight="bold", color="#555"))
    # conflicts
    o.append(rect(BX0 + 0.005, BX0 + 0.12, WNEW[0], NB + BD, OLD, OLD, 1, op=0.35))
    o.append(dim(BX0 + 0.20, WNEW[1], BX0 + 0.20, BY1 - SD, cm(WNEW[1], BY1 - SD), -90, size=10))
    o.append(text(BX0 + 0.08, NB + BD + 0.06, "① HWB vor Fenster", 10, "start", OLD, "bold"))
    o.append(text(BX0 + 0.08, 9.36, "②", 12, "start", OLD, "bold"))
    o.append(text(DB + 0.04, NB + 0.85, "③", 12, "start", OLD, "bold"))
    # the built layout, dashed red
    o.append(toilet(0.792, BY0, OLD, "none", "5 4", None))
    o.append(rect(1.458, BX1, BY0 + 0.01, NF - 0.01, "none", OLD, 1, "5 4")); o.append(text(2.05, 9.80, "Dusche bisher", 10, color=OLD))
    o.append(rect(0.41, 1.01, BY1 - 0.47, BY1, "none", OLD, 1, "5 4"))
    o.append(rect(1.30, BX1 - 0.005, NB + 0.01, NB + 0.05, "none", OLD, 1, "5 4"))
    return o

def front_elev():
    """The front wall's north face, seen from inside the Bad looking south: east left, west right."""
    Q = lambda x, z: ((2.70 - x) * S + 40, (H + 0.15 - z) * S)             # looking south: east left, west right
    o = [rect(0.0, BX0 + 0.0, 0, H, WALL, "#333", 1, PP=Q), rect(BX0, BX1, 0, H, "#f3efe7", "#333", 1, PP=Q)]
    o.append(rect(DA, DB, 0, 2.05, "#e9d3a8", "#333", 1.2, PP=Q)); o.append(text((DA + DB) / 2, 1.0, "Tür 76", 12, weight="bold", PP=Q))
    o.append(text((DA + DB) / 2, 0.85, "zum WC/Dusche", 10, PP=Q))
    o.append(rect(BA, BB, 0.68, 0.85, "#fff", "#333", 1.2, PP=Q)); o.append(text((BA + BB) / 2, 0.73, "HWB doppelt 120", 10, PP=Q))
    for u in (BA + 0.05, BB - 0.05):
        o.append(line(u, 0.0, u, 0.68, "#888", 2, PP=Q))
    o.append(rect(BA, BB, MZ, MZ + MH, "#d9ecf7", "#8a6a3a", 4, PP=Q)); o.append(text((BA + BB) / 2, MZ + 0.42, f"Spiegel {cm(BA, BB)} × {cm(0, MH)}", 11, PP=Q))
    o.append(lamp(BA + (BB - BA) / 4, LH, Q)); o.append(lamp(BB - (BB - BA) / 4, LH, Q))
    o.append(text((BA + BB) / 2, LH + 0.15, "2 Wandlampen (wie Gästebad)", 10, color="#8a6a2e", PP=Q))
    o.append(line(-0.05, 0, 2.70, 0, "#333", 2, PP=Q))
    o.append(dim(BX1 + 0.12, 0, BX1 + 0.12, H, "2,40", -90, PP=Q)); o.append(dim(BA + 0.15, 0, BA + 0.15, 0.85, "85", -90, PP=Q, size=10))
    o.append(text(BX0 - 0.15, 1.2, "West", 11, color="#666", rot=-90, PP=Q)); o.append(text(BX1 + 0.25, 1.2, "Ost", 11, color="#666", rot=-90, PP=Q))
    return o

def north_elev():
    """The north wall seen from the south (from the basin): west left, east right."""
    Q = lambda x, z: ((x + 0.15) * S + 40, (H + 0.15 - z) * S)
    o = [rect(BX0, BX1, 0, H, "#f3efe7", "#333", 1, PP=Q)]
    o.append(rect(FN[0], FN[1], 1.0, 2.0, WIN, "#333", 1.2, PP=Q)); o.append(text(sum(FN) / 2, 1.5, "Nordfenster", 11, PP=Q))
    o.append(rect(BX0, BX0 + SW, 0, SH, "#e9dcc4", NEW, 2, PP=Q)); o.append(text(BX0 + SW / 2, 1.05, "Schrank", 12, weight="bold", PP=Q))
    o.append(text(BX0 + SW / 2, 0.9, f"{cm(0, SW)} × {cm(0, SD)}, h {cm(0, SH)}", 10, PP=Q))
    o.append(line(BX0 + SW / 2, 1.25, BX0 + SW / 2, SH - 0.08, NEW, 1, PP=Q)); o.append(line(BX0 + SW / 2, 0.08, BX0 + SW / 2, 0.80, NEW, 1, PP=Q))
    o.append(rect(KA, KB, 0, KH, "#e9dcc4", NEW, 2, PP=Q)); o.append(text((KA + KB) / 2, 0.45, f"Kommode {cm(KA, KB)}, h {cm(0, KH)}", 11, weight="bold", PP=Q))
    for z in (0.30, 0.58):
        o.append(line(KA + 0.03, z, KB - 0.03, z, NEW, 1, PP=Q))
    o.append(lamp(0.71, LH, Q, cross=True)); o.append(text(0.71, LH + 0.15, "Lampe 29 weg", 10, color=OLD, PP=Q))
    o.append(line(0.0, 0, 2.55, 0, "#333", 2, PP=Q))
    o.append(dim(KB + 0.10, 0, KB + 0.10, 1.0, "Brüstung 100", -90, PP=Q, size=10))
    o.append(text(BX0 - 0.08, 1.2, "West", 11, color="#666", rot=-90, PP=Q)); o.append(text(BX1 + 0.12, 1.2, "Ost (offen)", 11, color="#666", rot=-90, PP=Q))
    return o

def west_elev():
    """The west wall seen from inside (from the east): south left, north right."""
    Q = lambda y, z: ((y - 8.45) * S + 40, (H + 0.15 - z) * S)
    o = [rect(BY0, BY1, 0, H, "#f3efe7", "#333", 1, PP=Q), rect(NF, NB, 0, H, WALL, "#333", 1, PP=Q)]
    o.append(rect(BY0, NF, 0, 2.0, "#e4d6b8", "none", PP=Q)); o.append(text((BY0 + NF) / 2, 0.4, "Dusche (Kalkstein)", 10, PP=Q))
    o.append(rect(WCF[0], WCF[1], WCF[2], WCF[3], WIN, OLD, 2, PP=Q)); o.append(text(sum(WCF[:2]) / 2, 2.25, "② WC-Fenster", 10, color=OLD, weight="bold", PP=Q))
    o.append(rect(*WOLD, 0.75, H, "none", OLD, 1.2, "5 4", PP=Q))
    o.append(rect(WNEW[1], WOLD[1], 0.75, H, "url(#hatch)", "none", PP=Q))
    o.append(rect(*WNEW, 0.75, H, WIN, GLASS, 2, PP=Q)); o.append(text(sum(WNEW) / 2, 1.9, f"Westfenster {cm(*WNEW)}", 12, weight="bold", color=GLASS, PP=Q))
    o.append(rect(NB, NB + BD, 0.68, 0.85, "#fff", "#333", 1.2, PP=Q)); o.append(text(NB + BD / 2, 0.55, "HWB", 10, PP=Q))
    o.append(rect(WNEW[0], NB + BD, 0.75, 0.85, OLD, OLD, 1, op=0.35, PP=Q)); o.append(text(NB + BD + 0.05, 0.95, "①", 12, "start", OLD, "bold", PP=Q))
    o.append(rect(BY1 - SD, BY1, 0, SH, "#e9dcc4", NEW, 2, PP=Q)); o.append(text(BY1 - SD / 2, 1.05, "Schrank", 11, weight="bold", PP=Q))
    o.append(line(8.3, 0, 12.6, 0, "#333", 2, PP=Q))
    o.append(dim(WNEW[0], 0.30, WNEW[1], 0.30, cm(*WNEW), PP=Q, size=10))
    o.append(text(BY0 + 0.05, -0.12, "Süd", 11, "start", "#666", PP=Q)); o.append(text(BY1 - 0.05, -0.12, "Nord", 11, "end", "#666", PP=Q))
    return o

NOTES = ["Zur Diskussion:",
         "① Fenster behält seine Südkante (Skizze schraffiert das Nordende): das 47 tiefe Waschbecken",
         f"    steht {cm(WNEW[0], NB + BD)} cm vor dem Fenster (Brüstung 75, Beckenoberkante 85).",
         "    Alternativen: Fenster nach Norden schieben (Schrank dann nur ~40 tief) oder schmäler (~130).",
         "② Dusche jetzt im Westen: das WC-Fenster (57 × 60, Brüstung 157) liegt in der Dusche –",
         "    Kalkstein drumherum, oder Fenster zu?",
         "③ Türblatt offen (90°, Anschlag Ost) steht vor dem Durchgang zum Schlafzimmer;",
         "    Anschlag West schlüge übers Waschbecken.",
         f"    Wand: 2 | 120 HWB | {cm(BB, DA)} | 76 Tür | {cm(DB, BX1)} – knapp; mit HWB 100 je ~10 cm Laibung.",
         "• Lampe 30 wandert mit dem WC nach Osten (über den Spülkasten).",
         "• Fliesen Taubenblau auf Süd- und Ostwand der Nische, Kalkstein in der Dusche."]

PE = (H + 0.45) * S
panels = [("Bad Oma &amp; Opa – neues Layout (Grundriss, Bestand rot gestrichelt)", plan(), PH, PW),
          ("Ansicht Wand zur Nische (vom Bad nach Süden gesehen)", front_elev(), PE, 3.0 * S),
          ("Ansicht Nordwand (vom Waschbecken aus gesehen)", north_elev(), PE, 3.0 * S),
          ("Ansicht Westwand von innen", west_elev(), PE, 4.4 * S)]
WD = max(p[3] for p in panels) + 20
HT = sum(h + 60 for _, _, h, _ in panels) + 22 * len(NOTES) + 40
out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{WD:.0f}" height="{HT:.0f}" viewBox="0 0 {WD:.0f} {HT:.0f}">',
       '<defs><pattern id="hatch" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
       f'<line x1="0" y1="0" x2="0" y2="8" stroke="{OLD}" stroke-width="2"/></pattern>'
       '<pattern id="hatchw" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
       '<line x1="0" y1="0" x2="0" y2="6" stroke="#555" stroke-width="1.5"/></pattern></defs>',
       '<rect width="100%" height="100%" fill="#fff"/>']
y = 30
for title, items, h, w in panels:
    out.append(f'<g transform="translate(0 {y:.0f})">')
    out.append(f'<text x="10" y="-8" font-size="17" font-weight="bold" font-family="Helvetica, Arial">{title}</text>')
    out += items
    out.append(f'<text x="{WD-10:.0f}" y="16" font-size="12" text-anchor="end" font-family="Helvetica, Arial">{"N ↑   " if h == PH else ""}1 m = {S} px</text>')
    out.append('</g>')
    y += h + 60
for i, n in enumerate(NOTES):
    out.append(f'<text x="14" y="{y + i * 22:.0f}" font-size="{15 if i == 0 else 13}" font-weight="{"bold" if i == 0 else "normal"}" fill="{"#000" if i == 0 else "#333"}" font-family="Helvetica, Arial">{n}</text>')
out.append('</svg>')
open(sys.argv[1], "w").write("\n".join(out))
