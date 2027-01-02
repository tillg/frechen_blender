"""Frechenlehen – the pure-Python core: constants, materials as data, primitives and builders.

No bpy, no mathutils. build() returns a Blueprint; the backends turn it into output:
build_house.py (Blender scene) and export_gltf.py (glTF for the web viewer).
Coordinates in metres: origin = outer SW corner of the main house, +X = east, +Y = north, Z = up.
EG wall segments come from the vector data of "Grundriss Frechenlehen EG.pdf" (gray wall fills);
OG walls and all heights were measured from the plans/elevations (approx. +-5 cm).
Details (doors, balconies, cladding, terrace, lamps, eaves) follow the photos in input/.
"""
import math, random
from dataclasses import dataclass
import ofen  # the stoves (code/ofen.py); it uses the primitives below via house_core.*
import desk  # the Büro desk sub-model (code/desk.py), the same way
import bad   # the Bad Großeltern sub-model (code/bad.py), the same way
import kueche  # the Küche sub-model (code/kueche.py), the same way
import gaeste_wc  # the Duschbad by the back hall (code/gaeste_wc.py), the same way
import garderobe  # the Garderobe in the EG Flur (code/garderobe.py, #61), the same way
import regal  # the Büro bookcase "Schrank im Büro" (code/regal.py), the same way
import schrankbett  # the Yoga room's wall bed (code/schrankbett.py), the same way
import gaestebad  # the Gästebad im 1. Stock (code/gaestebad.py), the same way
import elternbad  # the Bad Nadine & Till im 1. Stock (code/elternbad.py), the same way
import waschkueche  # the basin in the Waschküche (code/waschkueche.py), the same way

W_OUT, D_OUT = 14.885, 12.887           # outer footprint of main house
RIDGE_Y, RIDGE_Z = D_OUT / 2, 7.67      # ridge runs east-west (elevations: 7.65-7.69)
SLOPE, ROOF_T = 0.3635, 0.10            # ~20 deg pitch; thin eave edge as drawn
EAVE_OH, GABLE_OH = 1.34, 1.49          # overhang at eaves (N/S) and gables (E/W), measured
Z_EG_TOP, Z_OG, Z_OG_TOP, Z_ATTIC = 2.40, 2.70, 4.90, 5.10
DOOR_H = 2.0                            # interior door height
SOFFIT = 0.02                           # board layer under the roof
ANNEX = (0.0, 2.358, 0.25, 5.145)       # Elektroraum/Heizung annex, outside x0, x1, y0, y1: flush with the west wall (Bauantrag refused)
ANNEX_XM = (ANNEX[0] + ANNEX[1]) / 2    # the middle of its rooms
ANNEX_TOP = 2.42                        # its flat roof top (elevations)


def roof_top(y):
    return RIDGE_Z - SLOPE * abs(y - RIDGE_Y)


def roof_under(y):
    return roof_top(y) - ROOF_T


# ---------------------------------------------------------------- materials
# rgba: plain colour. wood: (dark, light, grain axis) – procedural grain in object space.
# speck: (c1, c2, scale) – speckled stone. bump: (scale, strength). "rnd" face attribute
# (one random value per part) varies brightness so boards and slabs read as single pieces.
WOOD_OLD = ((0.045, 0.032, 0.024), (0.17, 0.12, 0.085))       # weathered wood (back door)
MAT_DEF = {
    "Putz":       dict(rgba=(0.93, 0.92, 0.88, 1), bump=(45, 0.6)),
    "Decke":      dict(rgba=(0.80, 0.80, 0.78, 1)),
    "Dach":       dict(rgba=(0.17, 0.17, 0.19, 1)),
    "Holz":       dict(wood=(*WOOD_OLD, "z")),
    "HolzX":      dict(wood=(*WOOD_OLD, "x")),                                 # the same, grain along x (#61: the Flur bench)
    "Gruen":      dict(rgba=(0.13, 0.30, 0.15, 1), rough=0.7),               # #61: the Flur bench's painted legs
    "Rahmen":     dict(rgba=(0.45, 0.28, 0.14, 1)),
    "Laden":      dict(rgba=(0.30, 0.17, 0.08, 1)),
    "Tuer":       dict(wood=((0.07, 0.022, 0.006), (0.36, 0.11, 0.028), "z")),   # stained larch
    "Innentuer":  dict(wood=((0.22, 0.11, 0.035), (0.42, 0.25, 0.09), "z")),    # pine
    "KieferY":    dict(wood=((0.22, 0.11, 0.035), (0.42, 0.25, 0.09), "y")),    # the same pine, grain along y (#44)
    "KieferX":    dict(wood=((0.22, 0.11, 0.035), (0.42, 0.25, 0.09), "x")),    # and along x (OG Flur desk, 2026-11-25)
    "Kiefer":     dict(wood=((0.30, 0.21, 0.12), (0.55, 0.43, 0.29), "z")),    # limed pine (stair)
    "Stufe":      dict(wood=((0.20, 0.07, 0.02), (0.42, 0.17, 0.05), "x")),    # worn treads
    "StufeY":     dict(wood=((0.20, 0.07, 0.02), (0.42, 0.17, 0.05), "y")),    # the same, grain along y (#61)
    "Eiche":      dict(wood=((0.06, 0.025, 0.008), (0.26, 0.11, 0.035), "x")),    # oak planks
    "Kalkstein":  dict(speck=((0.40, 0.28, 0.16), (0.62, 0.48, 0.32), 25), hue=0.04),
    "Laerche":    dict(wood=((0.38, 0.14, 0.040), (0.62, 0.27, 0.085), "z")),   # fresh larch
    "FichteX":    dict(wood=((0.42, 0.20, 0.07), (0.70, 0.42, 0.18), "x")),     # spruce soffit
    "FichteY":    dict(wood=((0.42, 0.20, 0.07), (0.70, 0.42, 0.18), "y")),
    "FichteZ":    dict(wood=((0.42, 0.20, 0.07), (0.70, 0.42, 0.18), "z")),
    "AltkieferZ": dict(wood=((0.27, 0.125, 0.038), (0.55, 0.29, 0.10), "z")),   # waxed old pine, honey brown (the Küche's
    "AltkieferX": dict(wood=((0.27, 0.125, 0.038), (0.55, 0.29, 0.10), "x")),   # Bauernschränke, 2027-01-01)
    "Ochsenblut": dict(rgba=(0.20, 0.016, 0.014, 1), rough=0.9),             # the red of the stencilled border (borduere())
    "Kirschbaum": dict(wood=((0.30, 0.085, 0.04), (0.55, 0.20, 0.10), "x")),    # cherry: the Büro desk top (#10)
    "NussX":      dict(wood=((0.035, 0.016, 0.007), (0.13, 0.06, 0.025), "x")),   # dark walnut (bookcase)
    "NussZ":      dict(wood=((0.035, 0.016, 0.007), (0.13, 0.06, 0.025), "z")),
    "TeakX":      dict(wood=((0.16, 0.07, 0.025), (0.40, 0.20, 0.08), "x")),     # Stube side table, armchair legs
    "TeakZ":      dict(wood=((0.16, 0.07, 0.025), (0.40, 0.20, 0.08), "z")),
    "Buecher":    dict(speck=((0.07, 0.018, 0.010), (0.10, 0.028, 0.016), 300), hue=0.4),   # one dark colour per book
    "Glas":       dict(rgba=(0.70, 0.85, 0.95, 0.25), alpha=0.25, rough=0.1),
    "Milchglas":  dict(rgba=(0.90, 0.90, 0.88, 0.85), alpha=0.85, rough=0.4),
    "Wiese":      dict(speck=((0.05, 0.12, 0.025), (0.12, 0.20, 0.04), 3)),
    "Feuer":      dict(rgba=(1.0, 0.22, 0.02, 1), emit=2.0),               # flames (code/fire.py): outer
    "FeuerKern":  dict(rgba=(1.0, 0.70, 0.12, 1), emit=2.6),               # inner, brighter core
    "Kies":       dict(speck=((0.44, 0.43, 0.41), (0.80, 0.79, 0.77), 150), bump=(150, 0.5)),
    "Erde":       dict(speck=((0.025, 0.014, 0.008), (0.07, 0.04, 0.022), 60), bump=(60, 0.6)),
    "Front":      dict(rgba=(0.12, 0.20, 0.30, 1), rough=0.45),              # painted cabinets (PAINT: RAL 5014)
    "Granit":     dict(speck=((0.30, 0.29, 0.26), (0.62, 0.58, 0.50), 220), hue=0.06),
    "Fuge":       dict(rgba=(0.16, 0.16, 0.15, 1)),
    "Kiesel":     dict(rgba=(0.72, 0.71, 0.69, 1), rough=0.5),
    "Ofenglas":   dict(rgba=(0.10, 0.08, 0.06, 0.15), alpha=0.15, rough=0.05),  # stove door
    "Leinen":     dict(rgba=(0.78, 0.74, 0.66, 1), rough=0.9),               # mattress
    "Bettwaesche": dict(rgba=(0.92, 0.91, 0.88, 1), rough=0.9),              # duvet, pillows
    "Creme":      dict(rgba=(0.84, 0.72, 0.50, 1), rough=0.9),              # Ofen mattress
    "Boucle":     dict(speck=((0.93, 0.85, 0.70), (0.46, 0.23, 0.07), 55)),    # armchairs: cream with brown flecks
    "Paspel":     dict(rgba=(0.38, 0.23, 0.11, 1), rough=0.6),               # their piping
    "Klavierlack": dict(rgba=(0.015, 0.015, 0.017, 1), rough=0.12),          # grand piano
    "Schrift":    dict(rgba=(0.80, 0.76, 0.66, 1), rough=0.6),               # cream, reads on oak
    "Keramik":    dict(rgba=(0.95, 0.95, 0.95, 1), rough=0.08),
    "Fliese":     dict(speck=((0.107, 0.176, 0.262), (0.142, 0.234, 0.348), 8), hue=0.03, rough=0.12),   # WC tiles, RAL 5014 (linear)
    "Kiste":      dict(rgba=(0.30, 0.31, 0.32, 1), rough=0.55),              # grey plastic crates (Speis)
    "PackRot":    dict(rgba=(0.55, 0.06, 0.04, 1), rough=0.5),               # food packs: tomato red
    "PackBlau":   dict(rgba=(0.04, 0.10, 0.38, 1), rough=0.5),               # pasta blue
    "PackGelb":   dict(rgba=(0.80, 0.55, 0.08, 1), rough=0.6),               # cereal yellow
    "PackWeiss":  dict(rgba=(0.82, 0.80, 0.74, 1), rough=0.8),               # flour bags, labels
    "Gurken":     dict(rgba=(0.16, 0.26, 0.06, 1), rough=0.2),               # pickles in their jar
    "Fugengrau":  dict(rgba=(0.42, 0.42, 0.40, 1)),                         # their grout
    "Spiegel":    dict(rgba=(0.92, 0.92, 0.92, 1), metal=1.0, rough=0.02),
    "Eisen":      dict(rgba=(0.018, 0.018, 0.02, 1), metal=0.4, rough=0.45),
    "Metall":     dict(rgba=(0.60, 0.60, 0.62, 1), metal=1.0, rough=0.3),
    "Gitter":     dict(rgba=(0.72, 0.67, 0.55, 1), rough=0.6),
    "Emaille":    dict(rgba=(0.86, 0.86, 0.84, 1), rough=0.2),
"Stahl":      dict(rgba=(0.55, 0.56, 0.57, 1), metal=0.45, rough=0.25),   # Küche: sink (metal < 0.5: the viewer has no env map)
    "Weide":      dict(speck=((0.30, 0.19, 0.08), (0.62, 0.45, 0.22), 150)),     # wicker laundry baskets
    "MatteBlau":  dict(rgba=(0.10, 0.27, 0.42, 1), rough=0.9),               # the Yoga room's mats (2026-12-30)
    "MatteGruen": dict(rgba=(0.27, 0.42, 0.24, 1), rough=0.9),
    "Jeans":      dict(rgba=(0.12, 0.18, 0.30, 1), rough=0.9),               # folded clothes
    "Wolle":      dict(rgba=(0.45, 0.14, 0.10, 1), rough=0.95),
    "Loden":      dict(rgba=(0.10, 0.14, 0.08, 1), rough=0.95),              # Garderobe (#27): coats, green loden
    "Kamel":      dict(rgba=(0.42, 0.28, 0.14, 1), rough=0.9),               # camel
    "Anthrazit":  dict(rgba=(0.05, 0.05, 0.055, 1), rough=0.9),              # charcoal
    "Leder":      dict(rgba=(0.20, 0.09, 0.035, 1), rough=0.45),             # shoes: brown leather
    "Gummi":      dict(rgba=(0.025, 0.025, 0.025, 1), rough=0.85),           # their soles
    "Gluehfaden": dict(rgba=(1.0, 0.55, 0.2, 1), emit=25.0, night=True),   # viewer: lit at dusk only
    "Messing":    dict(rgba=(0.20, 0.17, 0.09, 1), metal=0.45, rough=0.35),   # Wandlampen: antique brass
    "Opalglas":   dict(rgba=(0.92, 0.89, 0.82, 1), rough=0.25, emit=1.0, night=True),   # their shades: glow at dusk
    "Alu":        dict(rgba=(0.72, 0.72, 0.74, 1), metal=0.15, rough=0.35),   # desk: MacBook, keyboard, monitor stands
    "Tasten":     dict(rgba=(0.93, 0.93, 0.92, 1), rough=0.45),             # white keys, trackpad glass
    "Apfel":      dict(rgba=(0.95, 0.95, 0.97, 1), emit=0.5, rough=0.3),   # the softly lit logo on the closed MacBook
    # image: screenshot under web/public/ (2560 x 1440, made once from input/2026-11-06 input/ with
    # sips: downscaled, padded to 16:9); size: the pane's w, h in metres. The pane is its own object
    # with the pivot at its lower-left corner; object-space x/w, z/h map to the image
    "Tafel":              dict(rgba=(0.12, 0.14, 0.13, 1), image="textures/tafel.jpg", size=(2.45, 1.30), rough=0.9),   # #156: slate + chalk
    "Kreide":             dict(rgba=(0.92, 0.92, 0.88, 1), rough=0.95),
    "Tafel":              dict(rgba=(0.12, 0.14, 0.13, 1), image="textures/tafel.jpg", size=(2.45, 1.30), rough=0.9),   # #156: slate + chalk
    "Kreide":             dict(rgba=(0.92, 0.92, 0.88, 1), rough=0.95),
    "Bildschirm_A12":     dict(rgba=(0.55, 0.60, 0.66, 1), image="textures/screen_a12.jpg", size=(0.697, 0.392), emit=0.8, rough=0.2),
    "Bildschirm_Pilcrow": dict(rgba=(0.70, 0.72, 0.70, 1), image="textures/screen_pilcrow.jpg", size=(0.697, 0.392), emit=0.8, rough=0.2),
}
# RAL colours (sRGB 0-255) that override the base colour of plain materials (paint.py, viewer):
# facade and windows RAL 9010 Reinweiß, shutters RAL 5014 Taubenblau
RAL_9010, RAL_5014 = (241, 236, 225), (99, 125, 150)
PAINT = {"Putz": RAL_9010, "Rahmen": RAL_9010, "Laden": RAL_5014, "Front": RAL_5014}   # Front: kitchen, Speis C

GEO = {}      # (collection, object) -> {"v": [...], "f": [...], "m": [...], "r": [...]}
SMOOTH = set()  # objects shaded smooth
PIVOT = {}    # object -> origin (for parts that get animated, e.g. the entrance door)
TURN = {}     # object -> its rotation about the vertical through its PIVOT, degrees (counter-
              # clockwise from above): the backends store its mesh unturned (local()) and turn the
              # object, so object space runs along it (the desk's angled screen panes)
SLIDE = {}    # object -> (dx, dy, dz) to its other end of travel (the Bad's sliding leaves): the
              # sub-model viewer rolls it there and back
SWING = {}    # object -> degrees about the vertical through its PIVOT (counter-clockwise from above)
              # from as built to its other state (the doors by the back hall): the viewer swings it
LIFT = {}     # object -> metres straight up to its other state (the desk top with its devices): the
              # viewer lifts them together on one clock
CRANK = {}    # object -> (axis (x, y, z), degrees) it turns about its PIVOT while the lift moves
FOLD = {}     # object -> (hinge (x, y, z), axis, degrees) it folds about meanwhile, in its own turning frame


def local(p, piv, turn=0.0):
    """World point p in the object space of an object with origin piv, turned by `turn` degrees."""
    a = math.radians(-turn)
    x, y, z = p[0] - piv[0], p[1] - piv[1], p[2] - piv[2]
    return (x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), z)
OPENINGS = []  # exterior wall openings, used by the west cladding
DRAINS = []    # where the water leaves (#148, layer Wasser): dict(kind, at=(x, y, z), level="EG"|"OG"); not geometry
FIRES = []     # fire beds for the animated fire component (code/fire.py): dict(base, u, w, h, d)
LEAVES = []    # opened interior door leaves (collection, [corner, corner]) – for clash checks
DOORS = []     # every hinged leaf, for the door swings of the plan sheets (export_plans.py): dict(c=collection,
               # z=floor, hinge=(x, y), w=leaf width, closed / open = unit directions from the hinge along
               # the closed leaf / the leaf opened 90 deg into its room, leaf = xy box of the leaf as built)
SLIDING = []   # every sliding leaf, for its symbol on the plan sheets (export_plans.py): dict(c=collection,
               # leaf = xy box of the leaf as built (parked), by = (dx, dy) of its closing travel)
FRENCH = []    # every french door leaf (wall() kind FD), for its swing symbol on the plan sheets: dict(c=collection,
               # hinge=(x, y), w=leaf width, closed / open = unit directions from the hinge as in DOORS)
OPENABLE = []   # the leaves a click opens and closes in the viewer: openable(), panel_door()
STAIRS = []    # every stair, for the plan sheets' stair symbol (export_plans.py): dict(storeys=(bottom, top),
               # lo / hi = plan box (x, y), risers = x of each riser from the bottom up (first and last = the
               # stair's ends), y = its walking line, rise, run)
GABLE_WIN = []
PARTS = {}     # (collection, object) -> [(first_face, n_faces), ...]: one closed solid per add()


def add(coll, obj, mat, verts, faces, rnd=None):
    g = GEO.setdefault((coll, obj), {"v": [], "f": [], "m": [], "r": []})
    PARTS.setdefault((coll, obj), []).append((len(g["f"]), len(faces)))
    off = len(g["v"])
    g["v"] += verts
    r = random.random() if rnd is None else rnd
    for f in faces:
        g["f"].append([i + off for i in f])
        g["m"].append(mat)
        g["r"].append(r)


def box(coll, obj, mat, x0, x1, y0, y1, z0, z1, rnd=None):
    x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1))
    if min(x1 - x0, y1 - y0, z1 - z0) < 1e-4:
        return
    v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
         (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    add(coll, obj, mat, v, f, rnd)


def prism_x(coll, obj, mat, x0, x1, prof, rnd=None):
    """Extrude a (y, z) profile polygon from x0 to x1."""
    n = len(prof)
    v = [(x0, y, z) for y, z in prof] + [(x1, y, z) for y, z in prof]
    f = [list(range(n))[::-1], list(range(n, 2 * n))]
    f += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    add(coll, obj, mat, v, f, rnd)


def roof_profile(ya, yb, fb, ft):
    ys = [ya] + ([RIDGE_Y] if ya < RIDGE_Y < yb else []) + [yb]
    return [(y, fb(y)) for y in ys] + [(y, ft(y)) for y in reversed(ys)]


# Local frames: u runs along a wall, t across it, z up. P maps (u, t, z) to world.
def frame(ax):
    return (lambda u, t, z: (u, t, z)) if ax == "x" else (lambda u, t, z: (t, u, z))


def xy_box(*pts):
    """The axis-aligned plan box ((x0, y0), (x1, y1)) round points (x, y[, z])."""
    return (min(p[0] for p in pts), min(p[1] for p in pts)), (max(p[0] for p in pts), max(p[1] for p in pts))


def lbox(coll, obj, mat, P, u0, u1, t0, t1, z0, z1, rnd=None):
    a, b = P(u0, t0, z0), P(u1, t1, z1)
    box(coll, obj, mat, a[0], b[0], a[1], b[1], a[2], b[2], rnd)


def sweep(coll, obj, mat, P, pairs, t0, t1, rnd=None):
    """Closed band through a list of ((u, z) bottom, (u, z) top) cross sections, extruded t0..t1.
    Covers arches (bottom = arc), sloped board tops, scalloped edges and annulus sectors."""
    if len(pairs) < 2:
        return
    v = []
    for (ub, zb), (ut, zt) in pairs:
        v += [P(ub, t0, zb), P(ub, t1, zb), P(ut, t0, zt), P(ut, t1, zt)]
    f = []
    for i in range(len(pairs) - 1):
        a, b = 4 * i, 4 * i + 4
        f += [(a, b, b + 2, a + 2), (a + 1, a + 3, b + 3, b + 1),
              (a, a + 1, b + 1, b), (a + 2, b + 2, b + 3, a + 3)]
    e = 4 * (len(pairs) - 1)
    f += [(0, 2, 3, 1), (e, e + 1, e + 3, e + 2)]
    add(coll, obj, mat, v, f, rnd)


def column(coll, obj, mat, P, u0, u1, zb, zt, t0, t1, rnd=None):
    """Board between u0..u1 whose bottom/top follow zb(u)/zt(u) (evaluated at both ends)."""
    sweep(coll, obj, mat, P, [((u, zb(u)), (u, zt(u))) for u in (u0, u1)], t0, t1, rnd)


def prism(coll, obj, mat, P, pts, t0, t1, rnd=None):
    """Extrude a (u, z) polygon (may be concave, e.g. a board with notches) from t0 to t1."""
    n = len(pts)
    v = [P(u, t0, z) for u, z in pts] + [P(u, t1, z) for u, z in pts]
    f = [list(range(n))[::-1], list(range(n, 2 * n))]
    f += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    add(coll, obj, mat, v, f, rnd)


def const(c):
    return lambda u: c


def boards(coll, obj, mat, P, u0, u1, zb, zt, t0, t1, bw, holes=(), cuts=(), alt=0.004):
    """Vertical boards side by side from u0 to u1, bottom/top zb(u)/zt(u), skipping holes.

    holes: (ua, ub, lo(u), hi(u), curved) – the board part between lo and hi is left out.
    Curved holes are sampled every 2 cm so their outline stays smooth. cuts: extra u values
    where boards are split (e.g. the ridge, where the top line kinks). Every other board
    stands `alt` proud on both faces so the joints read as shadow lines."""
    edges = [u0 + k * bw for k in range(int((u1 - u0) / bw) + 1)] + [u1]
    edges = sorted(set(round(e, 5) for e in edges if u0 <= e <= u1))
    for k, (ba, bb) in enumerate(zip(edges[:-1], edges[1:])):
        if bb - ba < 0.005:
            continue
        pts = {ba, bb} | {c for c in cuts if ba < c < bb}
        for ua, ub, lo, hi, curved in holes:
            pts |= {p for p in (ua, ub) if ba < p < bb}
            if curved:
                n = int((min(bb, ub) - max(ba, ua)) / 0.02)
                pts |= {max(ba, ua) + (min(bb, ub) - max(ba, ua)) * i / (n + 1) for i in range(1, n + 1)}
        pts = sorted(pts)
        r, d = random.random(), alt * (k % 2)
        for p, q in zip(pts[:-1], pts[1:]):
            m = (p + q) / 2
            segs = [(zb, zt)]
            for ua, ub, lo, hi, _ in holes:
                if not (ua - 1e-6 <= p and q <= ub + 1e-6):
                    continue
                new = []
                for fb, ft in segs:
                    if lo(m) > fb(m) + 1e-4:
                        new.append((fb, (lambda u, ft=ft, lo=lo: min(ft(u), lo(u)))))
                    if hi(m) < ft(m) - 1e-4:
                        new.append(((lambda u, fb=fb, hi=hi: max(fb(u), hi(u))), ft))
                segs = new
            for fb, ft in segs:
                if ft(m) - fb(m) > 1e-3:
                    column(coll, obj, mat, P, p, q, fb, ft, t0 - d, t1 + d, r)


# ---------------------------------------------------------------- walls with openings
def openable(coll, obj, first, hinge, closed, other, opening):
    """Record the Parts of (coll, obj) from number `first` on as one leaf the viewer opens and closes on a click
    (web/src/openable.js): it turns about the vertical through hinge (x, y) from the direction `closed` (hinge to free
    edge as built, shut) to `other`, together with the other leaves of its opening."""
    deg = math.degrees(math.atan2(closed[0] * other[1] - closed[1] * other[0], closed[0] * other[0] + closed[1] * other[1]))
    OPENABLE.append(dict(key=(coll, obj), parts=(first, len(PARTS[(coll, obj)])), hinge=(hinge[0], hinge[1], 0.0), deg=deg,
                         opening=opening, shut=True))


def n_parts(coll, obj):
    return len(PARTS.get((coll, obj), ()))


def wall(coll, x0, x1, y0, y1, z0, z1, ops=(), out=0, mat="Putz", proud=0):
    """Straight wall (axis-aligned box) with openings.

    ops: (a, b, sill, head, kind[, shutters]) along the wall's long axis.
    kind: W window, FD french door, GD glazed terrace door (larch, 4x2 panes per leaf), D solid
          door, I opening without fill (filled by a dedicated door builder).
    out: +1 / -1 = side of the thin axis that faces outside (for shutters).
    proud: how far the shutters stand in front of the outer face (a clad face: boards and trims, #95).
    Windows / french doors after window_from_outside.jpeg: larch frame, one or two sashes,
    each divided by glazing bars (windows 2 panes high, french doors 3).
    """
    obj, fo = coll + "_Waende", coll + "_Fenster_Tueren"
    ax = "x" if (x1 - x0) >= (y1 - y0) else "y"
    u0, u1, t0, t1 = (x0, x1, y0, y1) if ax == "x" else (y0, y1, x0, x1)

    # all parts of one opening share one "rnd" value: frame pieces overlap at the corners in
    # the same plane, so they must shade identically or they z-fight
    st = {"r": None}

    def B(m, ua, ub, ta, tb, za, zb, o=obj):
        if ax == "x":
            box(coll, o, m, ua, ub, ta, tb, za, zb, st["r"])
        else:
            box(coll, o, m, ta, tb, ua, ub, za, zb, st["r"])

    X = frame(ax)

    def H(door, u, tf, s, z):                                    # handle on a sash's room side (shares its rnd)
        brevik_griff(coll, fo, X, u, tf, s, z, 1.0 if door else 0.8, st["r"])

    def leaf(first, ua, ub, left, half):                         # a sash ua..ub is built: hinged on its outer stile
        if out:                                                  # (left: at ua), at the room-side face, opens into the room
            openable(coll, fo, first, X(ua if left else ub, tm - out * half, 0), X(1 if left else -1, 0, 0), X(0, -out, 0),
                     "%s_%s_%.2f_%.2f" % (coll, kind, *X((a + b) / 2, tm, 0)[:2]))

    cur = u0
    for op in sorted(ops):
        st["r"] = random.random()
        a, b, sill, head, kind = op[:5]
        sh = len(op) > 5 and op[5]
        if out:
            OPENINGS.append(dict(ax=ax, face=t0 if out < 0 else t1, a=a, b=b, sill=sill, head=head,
                                 kind=kind))
        B(mat, cur, a, t0, t1, z0, z1)
        B(mat, a, b, t0, t1, z0, sill)
        if head < z1:
            B(mat, a, b, t0, t1, head, z1)
        cur = b
        if kind == "I":
            continue
        tm, fd, fw = (t0 + t1) / 2, 0.04, 0.06
        if kind == "GD":
            glazed_door(B, fo, a, b, sill, head, tm, -out, H, lambda: n_parts(coll, fo), leaf)
            continue
        F = "Laerche"
        B(F, a, a + fw, tm - fd, tm + fd, sill, head, fo)
        B(F, b - fw, b, tm - fd, tm + fd, sill, head, fo)
        B(F, a, b, tm - fd, tm + fd, head - fw, head, fo)
        if kind == "D":
            B("Tuer", a + fw, b - fw, tm - 0.025, tm + 0.025, sill, head - fw, fo)
        else:
            B(F, a, b, tm - fd, tm + fd, sill, sill + fw, fo)
            za, zb = sill + fw, head - fw
            n = 2 if b - a > 0.75 else 1
            rows = 3 if zb - za > 1.48 else 2
            sw, sf, gb = (b - a - 2 * fw) / n, 0.05, 0.03
            for k in range(n):                                   # sashes
                sa, sb, first = a + fw + k * sw, a + fw + (k + 1) * sw, n_parts(coll, fo)
                B(F, sa, sa + sf, tm - 0.03, tm + 0.03, za, zb, fo)
                B(F, sb - sf, sb, tm - 0.03, tm + 0.03, za, zb, fo)
                B(F, sa, sb, tm - 0.03, tm + 0.03, za, za + sf * 1.4, fo)
                B(F, sa, sb, tm - 0.03, tm + 0.03, zb - sf, zb, fo)
                g0, g1 = za + sf * 1.4, zb - sf
                for r in range(1, rows):
                    zr = g0 + (g1 - g0) * (0.52 if rows == 2 else r / rows)
                    B(F, sa + sf, sb - sf, tm - 0.02, tm + 0.02, zr - gb / 2, zr + gb / 2, fo)
                B("Glas", sa + sf, sb - sf, tm - 0.004, tm + 0.004, g0, g1, fo)
                if out:                                          # handle: room side, stile towards the middle
                    u = sb - sf / 2 if (sa + sb) / 2 < (a + b) / 2 or n == 1 else sa + sf / 2
                    H(kind == "FD", u, tm - 0.03 * out, -out, sill + 1.05 if kind == "FD" else (za + zb) / 2)
                leaf(first, sa, sb, k == 0, 0.03)
                if kind == "FD" and out:                         # swing symbol: hinged at the jamb, 90 deg into the room
                    ju, cl = (sa, 1) if k == 0 else (sb, -1)
                    FRENCH.append(dict(c=coll, hinge=X(ju, tm, 0)[:2], w=sw, closed=X(cl, 0, 0)[:2],
                                       open=X(0, -out, 0)[:2]))
        if sh and out:
            w = (b - a) / 2
            ta, tb = (t1 + proud, t1 + proud + 0.03) if out > 0 else (t0 - proud - 0.03, t0 - proud)
            B("Laden", a - w, a - 0.02, ta, tb, sill, head, coll + "_Laeden")
            B("Laden", b + 0.02, b + w, ta, tb, sill, head, coll + "_Laeden")
    B(mat, cur, u1, t0, t1, z0, z1)


def glazed_door(B, fo, a, b, sill, head, tm, s=0, H=None, count=lambda: 0, leaf=lambda *_: None):
    """Terrace door after glass_door_to_terrasse.jpg: larch frame, leaves of ~0.95 m (at least
    two), each with 2 x 4 panes. Also used for the big west windows. s: +1 / -1 = the room side across
    the wall, where each leaf gets a handle on its stile towards the middle (0: none) from H (wall()'s
    handle maker): a door the Balkontür lever at 1.05, a window (sill from 0.1) the Fenster handle mid-leaf. count, leaf:
    wall()'s number of Parts so far and its recorder of a finished leaf."""
    M, fw = "Laerche", 0.07
    B(M, a, a + fw, tm - 0.045, tm + 0.045, sill, head, fo)
    B(M, b - fw, b, tm - 0.045, tm + 0.045, sill, head, fo)
    B(M, a, b, tm - 0.045, tm + 0.045, head - fw, head, fo)
    B(M, a, b, tm - 0.045, tm + 0.045, sill, sill + 0.03, fo)
    n = max(2, round((b - a) / 0.95))
    lw = (b - a - 2 * fw) / n
    za, zb = sill + 0.03, head - fw
    for k in range(n):
        la, lb, first = a + fw + k * lw, a + fw + (k + 1) * lw, count()
        st, tr, br = 0.07, 0.07, 0.12
        B(M, la, la + st, tm - 0.035, tm + 0.035, za, zb, fo)
        B(M, lb - st, lb, tm - 0.035, tm + 0.035, za, zb, fo)
        B(M, la, lb, tm - 0.035, tm + 0.035, zb - tr, zb, fo)
        B(M, la, lb, tm - 0.035, tm + 0.035, za, za + br, fo)
        ga, gb, g0, g1 = la + st, lb - st, za + br, zb - tr
        B("Glas", ga, gb, tm - 0.004, tm + 0.004, g0, g1, fo)
        c = (ga + gb) / 2
        B(M, c - 0.017, c + 0.017, tm - 0.025, tm + 0.025, g0, g1, fo)
        for r in (1, 2, 3):
            zr = g0 + (g1 - g0) * r / 4
            B(M, ga, gb, tm - 0.025, tm + 0.025, zr - 0.017, zr + 0.017, fo)
        if s:
            u = lb - st / 2 if (la + lb) / 2 < (a + b) / 2 else la + st / 2
            H(sill < 0.1, u, tm + 0.035 * s, s, sill + 1.05 if sill < 0.1 else (za + zb) / 2)
        leaf(first, la, lb, (la + lb) / 2 < (a + b) / 2, 0.035)


def interior(coll, x0, x1, y0, y1, doors=(), z0=0.0, z1=Z_EG_TOP, head=DOOR_H, ops=()):
    """doors: (a, b) = open passage, or (a, b, swing, hinge[, flat]) = opening with an opened
    door leaf; swing +1/-1 = room side along the thin axis, hinge "a"/"b" = which jamb carries
    the leaf, flat=False: leaf at 90 deg instead of against the wall (see panel_door).
    ops: further wall() openings, e.g. the fire window."""
    wall(coll, x0, x1, y0, y1, z0, z1, [(d[0], d[1], z0, z0 + head, "I") for d in doors] + list(ops))
    ax = "x" if (x1 - x0) >= (y1 - y0) else "y"
    t0, t1 = (y0, y1) if ax == "x" else (x0, x1)
    for d in doors:
        if len(d) > 2:
            panel_door(coll, ax, d[0], d[1], t0, t1, z0, z0 + head, *d[2:])


# ---------------------------------------------------------------- doors
def panel_door(coll, ax, a, b, t0, t1, z0, head, swing, hinge, flat=True, style="panel", mat="Innentuer", leaf=None, gap=0.0):
    """Interior door after door_inside_1st_floor.jpg: pine, six panels (2 small on top,
    2 tall, 2 lower), lining + architraves. The leaf is opened fully and lies flat against
    the room-side wall face next to the hinge jamb, so the walkthrough camera passes freely;
    flat=False (a room corner is too close for that): opened 90 deg into the room.
    hinge "ab" = double door (one leaf on each jamb). style "glazed" = Windfang door after
    door_windfang.jpg, but with clear glass (the user, 2027-01-01): 2 x 2 panes above, two raised panels below, heavy head casing.
    leaf: an object of its own for the (single) leaf, its origin at the hinge (PIVOT) and
    SWING the turn that closes it into the lining (the viewer opens and closes it; #190: a flat leaf turns 180 deg,
    through the room, about the point midway between its open and its closed hinge). gap (#153): the open leaf
    stands this far off the wall (its levers clear it); PIVOT is then not the hinge but the point the SWING turn
    maps the open hinge onto the lining's corner, so the closed leaf is unchanged."""
    P, o, lin, arc, LT = frame(ax), coll + "_Innentueren", 0.025, 0.07, 0.04
    # thick walls keep a plaster reveal; the frame only lines the room-side 12 cm
    d = min(t1 - t0, 0.12)
    la, lb = (t1 - d, t1) if swing > 0 else (t0, t0 + d)
    for ua, ub in ((a, a + lin), (b - lin, b)):
        lbox(coll, o, mat, P, ua, ub, la, lb, z0, head)
    lbox(coll, o, mat, P, a, b, la, lb, head - lin, head)
    faces = [(t0 - 0.015, t0), (t1, t1 + 0.015)] if d == t1 - t0 else \
        [(t1, t1 + 0.015)] if swing > 0 else [(t0 - 0.015, t0)]
    for ta, tb in faces:
        lbox(coll, o, mat, P, a - arc, a + lin, ta, tb, z0, head + arc)
        lbox(coll, o, mat, P, b - lin, b + arc, ta, tb, z0, head + arc)
        lbox(coll, o, mat, P, a - arc, b + arc, ta, tb, head - lin, head + arc)
        if style == "glazed":                                      # heavy head board on top
            tp = (ta - 0.02, tb) if ta < t0 else (ta, tb + 0.02)
            lbox(coll, o, mat, P, a - arc - 0.03, b + arc + 0.03, *tp, head + arc, head + arc + 0.10)
    hinges = ["a", "b"] if hinge == "ab" else [hinge]
    LW, LH = (b - a - 2 * lin) / len(hinges) - 0.006, head - lin - z0 - 0.015
    tf = t1 if swing > 0 else t0
    zl = z0 + 0.01
    for hg in hinges:
        rl = 0.8 + 0.2 * random.random()                          # stiles/rails light, panels darker
        u0 = a + lin if hg == "a" else b - lin                    # the lining's corner
        if flat:
            uh, su = (a, -1) if hg == "a" else (b, 1)             # leaf runs away from the opening
            off = 0.075                                           # clear of the architrave; the lever clear of the wall
            L = lambda w, d, uh=uh, su=su, off=off: (uh + su * w, tf + swing * (off + d))
        else:
            uh, su = (a + lin, 1) if hg == "a" else (b - lin, -1)
            uh += su * gap
            L = lambda w, d, uh=uh, su=su: (uh + su * (d + LT / 2), tf + swing * w)

        # what closes the leaf: a turn about the point that brings it into the lining (the viewer opens and closes it)
        wc = P(-su if flat else su, 0, 0)                         # the closed leaf runs from the lining's corner along u
        wo, wr = P(su, 0, 0) if flat else P(0, swing, 0), P(0, swing, 0)        # open direction; into the room
        if flat:                                                  # a half turn, the sign sweeps it through the room
            deg = math.copysign(180.0, wo[0] * wr[1] - wo[1] * wr[0])
        else:
            deg = math.degrees(math.atan2(wo[0] * wc[1] - wo[1] * wc[0], wo[0] * wc[0] + wo[1] * wc[1]))
        sw = math.radians(deg)
        (qx, qy), (cx, cy), (cs, sn) = P(*L(0, -LT / 2), 0)[:2], P(u0, tf, 0)[:2], (math.cos(sw), math.sin(sw))
        rx, ry = cx - (cs * qx - sn * qy), cy - (sn * qx + cs * qy)        # (I - R) p = c - R q
        k = (1 - cs) ** 2 + sn ** 2
        pivot = (((1 - cs) * rx - sn * ry) / k, (sn * rx + (1 - cs) * ry) / k, z0)
        ol = leaf or o
        if leaf:                                                  # an object of its own
            assert hinge != "ab"
            SWING[leaf], PIVOT[leaf] = deg, pivot
        first = n_parts(coll, ol)

        def part(w0, w1, d0, d1, za, zb, r=rl, m=mat, L=L, ol=ol):   # leaf-local: w from hinge, d across
            (ua, ta), (ub, tb) = L(w0, d0), L(w1, d1)
            lbox(coll, ol, m, P, ua, ub, ta, tb, zl + za, zl + zb, r)

        LEAVES.append((coll, [P(*L(0, -LT / 2), zl), P(*L(LW, LT / 2), zl + LH)]))
        ua, sa = (a + lin, 1) if hg == "a" else (b - lin, -1)                 # hinge at the lining, closed along u
        DOORS.append(dict(c=coll, z=z0, hinge=P(ua, tf, z0)[:2], w=LW, closed=P(sa, 0, 0)[:2],
                          open=P(0, swing, 0)[:2], leaf=xy_box(P(*L(0, -0.07), 0), P(*L(LW, 0.07), 0))))  # + levers
        (glazed_leaf if style == "glazed" else six_panel_leaf)(part, LW, LH)
        door_levers(part, LW)
        if not leaf:
            OPENABLE.append(dict(key=(coll, o), parts=(first, n_parts(coll, o)), hinge=(*pivot[:2], 0.0), deg=deg,
                                 opening="%s_door_%.2f_%.2f" % (coll, *P((a + b) / 2, tf, 0)[:2]), shut=False))


def door_levers(part, LW, z=1.04):
    """Lever handles on both faces of a hinged leaf at its lock edge (leaf-local: w from the hinge, d
    across, z above the leaf's bottom; 1.05 m above the floor): a long plate with the keyhole below,
    the lever's neck and its arm pointing to the hinge; black iron like the back door's."""
    for s in (1, -1):
        d = lambda a, b, s=s: (min(s * a, s * b), max(s * a, s * b))
        part(LW - 0.075, LW - 0.035, *d(0.02, 0.026), z - 0.13, z + 0.06, 0.5, "Eisen")   # plate
        part(LW - 0.061, LW - 0.049, *d(0.026, 0.07), z - 0.006, z + 0.006, 0.5, "Eisen")   # neck
        part(LW - 0.171, LW - 0.049, *d(0.058, 0.07), z - 0.006, z + 0.006, 0.5, "Eisen")   # arm


def brevik_griff(coll, obj, X, u, tf, s, z, f=1.0, rnd=None):
    """Handle of a window sash or a french / terrace door leaf after input/2026-12-30 input/klinke-brevik.jpg: black cast iron, no
    rose, hanging down (closed), on the stile's room face tf at height z (s: +1 / -1 = direction into the room): a round
    collar, a round neck out into the room, a right angle, a round grip that swells to its rounded end 11.5 under the neck's
    axis, 6.2 off the face. f scales it (windows 0.8). One solid: rings along the bent axis."""
    out, bend, k = 0.062, 0.010, 14
    path = [(0.0, 0.0, 0.013, 0), (0.007, 0.0, 0.013, 0), (0.011, 0.0, 0.0095, 0), (0.030, 0.0, 0.0088, 0)]    # out, down, radius, angle
    path += [(out - bend + bend * math.sin(math.radians(a)), bend - bend * math.cos(math.radians(a)), 0.0088, a) for a in range(0, 91, 15)]
    path += [(out, d, r, 90) for d, r in ((0.030, 0.0084), (0.050, 0.0092), (0.070, 0.0106), (0.090, 0.0120), (0.101, 0.0118),
                                          (0.108, 0.0102), (0.1125, 0.0070), (0.115, 0.0025))]
    v = []
    for a, d, r, deg in path:
        ca, sa = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        for i in range(k):
            w, up = r * math.cos(2 * math.pi * i / k), r * math.sin(2 * math.pi * i / k)
            v.append(X(u + f * w, tf + s * f * (a + up * sa), z + f * (up * ca - d)))
    n = len(path)
    faces = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n - 1) for j in range(k)]
    add(coll, obj, "Eisen", v, faces + [list(range(k))[::-1], list(range((n - 1) * k, n * k))], rnd)


def six_panel_leaf(part, LW, LH):
    part(0, LW, -0.012, 0.012, 0, LH, 0.05)                        # core = panel ground
    rows = [0.091, 0.271, 0.112, 0.31, 0.05, 0.149, 0.046]         # bottom -> top, from the photo
    s = LH / sum(rows)
    zs = [0]
    for r in rows:
        zs.append(zs[-1] + r * s)
    st, mu = 0.09 / 0.82 * LW, 0.13 / 0.82 * LW
    cols = [(st, (LW - mu) / 2), ((LW + mu) / 2, LW - st)]
    part(0, st, -0.02, 0.02, 0, LH)
    part(LW - st, LW, -0.02, 0.02, 0, LH)
    part((LW - mu) / 2, (LW + mu) / 2, -0.02, 0.02, 0, LH)
    for i in (0, 2, 4, 6):                                         # rails
        part(st, LW - st, -0.02, 0.02, zs[i], zs[i + 1])
    for i in (1, 3, 5):                                            # raised fields
        for wa, wb in cols:
            part(wa + 0.03, wb - 0.03, -0.016, 0.016, zs[i] + 0.03, zs[i + 1] - 0.03, 0.4)


def glazed_leaf(part, LW, LH):
    """door_windfang.jpg, bottom -> top: rail, panel, rail, panel, lock rail, clear glass
    (2 x 2 panes, top row short), top rail (the levers: door_levers())."""
    rows = [0.07, 0.13, 0.04, 0.13, 0.09, 0.47, 0.07]
    s = LH / sum(rows)
    zs = [0]
    for r in rows:
        zs.append(zs[-1] + r * s)
    st = 0.13 * LW
    part(0, st, -0.02, 0.02, 0, LH)
    part(LW - st, LW, -0.02, 0.02, 0, LH)
    for i in (0, 2, 4, 6):                                         # rails
        part(st, LW - st, -0.02, 0.02, zs[i], zs[i + 1])
    for i in (1, 3):                                               # panels: ground + raised field
        part(st, LW - st, -0.012, 0.012, zs[i], zs[i + 1], 0.05)
        part(st + 0.03, LW - st - 0.03, -0.016, 0.016, zs[i] + 0.03, zs[i + 1] - 0.03, 0.4)
    g0, g1 = zs[5], zs[6]
    part(st, LW - st, -0.003, 0.003, g0, g1, m="Glas")
    c = LW / 2
    part(c - 0.015, c + 0.015, -0.015, 0.015, g0, g1)                        # glazing bars
    zb = g0 + (g1 - g0) * 0.76
    part(st, LW - st, -0.015, 0.015, zb - 0.015, zb + 0.015)


def entrance_door():
    """Main entrance (east wall) after entrance_door_from_outside.png / main_door_seen_from_inside:
    round-arched opening with a thick plaster surround, dark stained board door with a small
    square window and black iron fittings. The leaf is its own object (pivot = hinge) so the
    film can swing it open."""
    c, P = "EG", frame("y")
    a, b, head, t0, t1 = 6.458, 7.507, 2.2, 14.575, W_OUT
    R, uc, tm, fw = (b - a) / 2, (a + b) / 2, (t0 + t1) / 2, 0.07
    zs = head - R
    arc = lambda r, n=32: [(uc - r * math.cos(math.pi * i / n), zs + r * math.sin(math.pi * i / n))
                           for i in range(n + 1)]
    # plaster between the rectangular wall opening and the arch
    sweep(c, "EG_Waende", "Putz", P, [(p, (p[0], head)) for p in arc(R)], t0, t1)
    # raised plaster surround on the outside face
    sweep(c, "EG_Waende", "Putz", P, list(zip(arc(R), arc(R + 0.16))), t1, t1 + 0.04)
    lbox(c, "EG_Waende", "Putz", P, a - 0.16, a, t1, t1 + 0.04, 0, zs)
    lbox(c, "EG_Waende", "Putz", P, b, b + 0.16, t1, t1 + 0.04, 0, zs)
    # frame
    o = "EG_Fenster_Tueren"
    lbox(c, o, "Tuer", P, a, a + fw, tm - 0.05, tm + 0.05, 0, zs)
    lbox(c, o, "Tuer", P, b - fw, b, tm - 0.05, tm + 0.05, 0, zs)
    sweep(c, o, "Tuer", P, list(zip(arc(R - fw), arc(R))), tm - 0.05, tm + 0.05)
    # leaf: vertical boards clipped by the arch, square window
    o, ri = "EG_Haustuer", R - fw - 0.004
    top = lambda u: zs + math.sqrt(max(ri * ri - (u - uc) ** 2, 0))
    wa, wb, w0, w1 = uc - 0.14, uc + 0.14, 1.46, 1.81
    boards(c, o, "Tuer", P, a + fw + 0.004, b - fw - 0.004, const(0.01), top,
           tm - 0.025, tm + 0.025, 0.095, holes=[(wa, wb, const(w0), const(w1), False)], alt=0.01,
           cuts=[uc - ri + 0.01 * i for i in range(1, 12)] + [uc + ri - 0.01 * i for i in range(1, 12)])
    lbox(c, o, "Glas", P, wa, wb, tm - 0.003, tm + 0.003, w0, w1)
    for s in (1, -1):
        ts = tm + s * 0.025
        tt = ts + s * 0.012
        lbox(c, o, "Tuer", P, wa - 0.03, wb + 0.03, ts, tt, w0 - 0.03, w0)       # window moulding
        lbox(c, o, "Tuer", P, wa - 0.03, wb + 0.03, ts, tt, w1, w1 + 0.03)
        lbox(c, o, "Tuer", P, wa - 0.03, wa, ts, tt, w0, w1)
        lbox(c, o, "Tuer", P, wb, wb + 0.03, ts, tt, w0, w1)
        hu = b - fw - 0.09                                                     # handle side = north
        lbox(c, o, "Eisen", P, hu - 0.025, hu + 0.025, ts, ts + s * 0.01, 0.92, 1.2)
        lbox(c, o, "Eisen", P, hu - 0.012, hu + 0.012, ts, ts + s * 0.05, 1.10, 1.125)
        lbox(c, o, "Eisen", P, hu - 0.13, hu + 0.012, ts + s * 0.04, ts + s * 0.055, 1.10, 1.125)
    lbox(c, o, "Metall", P, b - fw - 0.11, b - fw - 0.05, tm + 0.025, tm + 0.04, 1.40, 1.45)
    PIVOT[o] = P(a + fw, tm, 0)
    openable(c, o, 0, P(a + fw + 0.004, tm - 0.025, 0), P(1, 0, 0), P(0, -1, 0), "EG_Haustuer")
    DOORS.append(dict(c=c, z=0.0, hinge=P(a + fw, tm, 0)[:2], w=b - a - 2 * fw, closed=P(1, 0, 0)[:2],
                      open=P(0, -1, 0)[:2],                                 # opens inwards (film.py: +90 deg)
                      leaf=xy_box(P(a + fw + 0.004, tm - 0.08, 0), P(b - fw - 0.004, tm + 0.08, 0))))


def back_door(c="EG", dx=0.0, dy=0.0):
    """Back door (west wall) after back_door_of_the_house.jpg: heavy dark frame, weathered
    plank leaf with an oval window behind four cream iron bars; built into collection c, shifted
    by (dx, dy) (code/gaeste_wc.py builds it). The leaf is its own object, hinged on the north jamb
    at the frame's inner face (PIVOT); SWING opens it 90 deg into the Flur, along the back hall's
    north wall (request 2026-11-10)."""
    P = lambda u, t, z: (t + dx, u + dy, z)                      # frame("y"), shifted
    a, b, head = 7.408, 8.377, 2.3
    fw, o = 0.09, c + "_Fenster_Tueren"
    lbox(c, o, "Holz", P, a, a + fw, -0.05, 0.08, 0, head)
    lbox(c, o, "Holz", P, b - fw, b, -0.05, 0.08, 0, head)
    lbox(c, o, "Holz", P, a, b, -0.05, 0.08, head - fw, head)
    o = c + "_Hintertuer"
    la, lb, lt = a + fw + 0.004, b - fw - 0.004, head - fw - 0.004
    PIVOT[o], SWING[o] = P(lb, 0.08, 0.0), 90.0
    D = lambda u, t: tuple(p - q for p, q in zip(P(u, t, 0), P(0, 0, 0)))[:2]   # a direction in P (no shift)
    DOORS.append(dict(c=c, z=0.0, hinge=P(lb, 0.08, 0.0)[:2], w=lb - la, closed=D(-1, 0), open=D(0, 1),
                      leaf=xy_box(P(la, -0.075, 0), P(lb, 0.115, 0))))      # handles 7 / 11 cm off the boards
    uc, zc, ea, eb = (la + lb) / 2, 0.82 * lt, 0.19, 0.28
    half = lambda u: eb * math.sqrt(max(1 - ((u - uc) / ea) ** 2, 0))
    boards(c, o, "Holz", P, la, lb, const(0.01), const(lt), 0.0, 0.05, 0.135,
           holes=[(uc - ea, uc + ea, lambda u: zc - half(u), lambda u: zc + half(u), True)])
    lbox(c, o, "Milchglas", P, uc - ea - 0.02, uc + ea + 0.02, 0.024, 0.026, zc - eb - 0.02, zc + eb + 0.02)
    ring = [(uc + ea * math.cos(2 * math.pi * i / 48), zc + eb * math.sin(2 * math.pi * i / 48))
            for i in range(49)]
    ring2 = [(uc + (ea + 0.035) * math.cos(2 * math.pi * i / 48),
              zc + (eb + 0.035) * math.sin(2 * math.pi * i / 48)) for i in range(49)]
    sweep(c, o, "Holz", P, list(zip(ring, ring2)), -0.012, 0.0)
    for du in (-0.13, -0.045, 0.045, 0.13):                                  # bars
        lbox(c, o, "Gitter", P, uc + du - 0.015, uc + du + 0.015, -0.022, -0.012,
             zc - eb - 0.06, zc + eb + 0.06)
    lbox(c, o, "Eisen", P, la, lb, -0.008, 0.0, 0.97, 1.03)                  # strap
    lbox(c, o, "Metall", P, la + 0.06, la + 0.14, -0.02, 0.0, 1.02, 1.12)     # lock (south side)
    # black lever handles at the lock, pointing towards the hinge (north): outside on the lock
    # plate, inside on a backplate. Fixed rnd (plain colour), so no later part's random value shifts
    hu, zh = la + 0.10, 1.06
    lbox(c, o, "Eisen", P, hu - 0.025, hu + 0.025, 0.05, 0.06, 0.93, 1.19, 0.5)
    for f, s in ((-0.02, -1), (0.06, 1)):                                      # face, outward
        lbox(c, o, "Eisen", P, hu - 0.012, hu + 0.012, f, f + s * 0.05, zh - 0.0125, zh + 0.0125, 0.5)
        lbox(c, o, "Eisen", P, hu - 0.012, hu + 0.13, f + s * 0.035, f + s * 0.05, zh - 0.0125, zh + 0.0125, 0.5)


def stube_niche():
    """Door between corridor and Stube after shape_door_into_stuben.jpeg: a deep niche with a
    shallow segmental arch on the corridor side; the door (frame + leaf, opened into the Stube)
    sits in the remaining thin wall layer on the Stube side."""
    c, P = "EG", frame("x")
    da, db = 11.004, 11.803                  # door opening (from the plan)
    na, nb = da - 0.20, db + 0.20            # niche, wider than the door
    y0, ys, y1 = 5.849, 5.97, 6.349          # Stube face / back of niche / corridor face
    crown, rise = 2.30, 0.28
    Rn, uc = ((nb - na) ** 2 / 4 + rise ** 2) / (2 * rise), (na + nb) / 2
    arch = lambda u: crown - Rn + math.sqrt(max(Rn * Rn - (u - uc) ** 2, 0))
    us = [na + (nb - na) * i / 24 for i in range(25)]
    sweep(c, "EG_Waende", "Putz", P, [((u, arch(u)), (u, Z_EG_TOP)) for u in us], ys, y1)
    wall(c, na, nb, y0, ys, 0, Z_EG_TOP, [(da, db, 0, DOOR_H, "I")])
    panel_door(c, "x", da, db, y0, ys, 0, DOOR_H, -1, "b")


# ---------------------------------------------------------------- EG
def build_eg():
    c, z0, z1 = "EG", 0.0, Z_EG_TOP
    # exterior walls (segments = PDF vector wall fills, gaps = openings)
    random.random()                                          # the Bad Großeltern's north window (#135) is gone: its
    wall(c, 0, W_OUT, 12.473, D_OUT, z0, z1, [               # draw is burnt, so later parts keep their rnd
        (3.866, 4.765, 0, 2.0, "FD", 1),
        (6.953, 7.852, 1.0, 2.0, "W", 1), (10.020, 10.919, 0, 2.0, "FD", 1),
        regal.BALKONTUER], out=+1)
    wall(c, 2.358, W_OUT, 0, 0.415, z0, z1, [
        (3.831, 4.730, 1.03, 2.0, "W", 1), (6.618, 7.917, 0, 2.0, "FD", 1),
        (9.785, 13.741, 0, 2.2, "GD")], out=-1)
    wall(c, 14.575, W_OUT, 6.349, 12.473, z0, z1, [
        (6.458, 7.507, 0, 2.2, "I"), (8.007, 8.476, 1.2, 2.1, "W"),
        regal.FENSTER], out=+1)
    wall(c, 14.351, W_OUT, 0.415, 6.349, z0, z1, [(1.254, 4.880, 0, 2.2, "GD")], out=+1)
    st = random.getstate()
    wall(c, 0, 0.31, 5.145, 12.473, z0, z1, [
        (5.724, 6.324, 1.57, 2.17, "W"), (7.408, 8.377, 0, 2.3, "I"),
        (9.12, 9.69, 1.57, 2.17, "W"),               # WC Großeltern ("Fenster wird verschoben")
        (*bad.WESTFENSTER, z1, "W")], out=-1)        # Bad Großeltern (#63): sill at the basin's top, to the ceiling
    restream(st, 3)                                 # the wall's draws till #63: later parts keep their rnd
    wall(c, 0.31, 2.358, 5.145, 5.475, z0, z1)              # WC south (towards the annex)
    wall(c, 2.358, 2.772, 0.415, 5.849, z0, z1)             # west wall Speis/Essen
    entrance_door()                                         # the back door: code/gaeste_wc.py
    # interior walls; doors: (a, b, swing, hinge) get an opened leaf, (a, b) stay open passages
    interior(c, 6.024, 6.174, 8.876, 12.473)
    interior(c, 2.657, 14.575, 8.576, 8.876,
             [(4.406, 5.335, 1, "a"), (7.333, 8.282, 1, "a"), regal.tuer(c)])   # Büro: hinged east, moved west of the bookcase (code/regal.py)
    # 9.78-10.72 is pink-hatched wall in the plan (closed up), not an opening – it sat behind the stair
    interior(c, 0.31, 2.358, 8.506, 8.656)              # Flur / WC Großeltern: door closed up (plan)
    gaeste_wc.gaeste_wc_neu(c, *gaeste_wc.WC_AT)           # Duschbad (#61) with its north wall, the hall's doors
    garderobe.garderobe_neu(c)                              # the Garderobe on the Flur's south wall (#61)
    # Großeltern: the Bad is open to the bedroom from the end of its WC / shower zone (code/bad.py) to the shaft
    interior(c, 2.358, 2.657, 6.349, 12.473, [(7.408, 8.506), (bad.BAD_AT[1] + bad.NICHE, 12.33)])   # back Windfang (its door: code/gaeste_wc.py)
    interior(c, 2.358, 10.804, 5.849, 6.349, [(6.10, 6.96, -1, "a", False)],   # Küche door as built (photo,
             # speis_kueche_v6.svg): hinged west, opened 90 deg into the Küche beside the Besenschrank
             ops=[ofen.back_opening()])                                   # the Ofen's back door (Flur)
    stube_niche()                                                         # 10.804 .. 12.003
    interior(c, 12.003, 14.351, 5.849, 6.349)
    interior(c, 8.557, 9.056, 0.415, 5.849, [(0.54, 2.938)])
    st = random.getstate()
    interior(c, 5.240, 5.490, 3.73, 5.849, [(*SPEISTUER, 1, "a")])   # Speis / Küche: a panel door (#61, #66), hinged
    restream(st, 1)                                         # south, open flat into the Küche; the open passage's draw
    speis()
    vorrat()                                                # its shelves stocked (illustration)
    speis_essen()                                           # the drywall (#5, #61, #65, #66)
    interior(c, 9.051, 9.351, 8.876, 9.585)                 # offener Kamin – wall ends
    interior(c, 9.051, 9.351, 12.213, 12.473)
    bad.bad_neu(c, *bad.BAD_AT)                             # Bad Großeltern with its WC / shower niche (#63, #135)
    interior(c, 12.25, 12.38, 6.349, 8.576, [(6.5, 8.45, 1, "ab", False, "glazed")])  # Windfang
    st = random.getstate()
    ofen.ofen_im_haus()
    restream(st, ofen.OLD_DRAWS)                            # #61: the corner stove's draws
    ofen.werkstattofen("EG", 9.351 + 0.10 + 0.21 * 2 ** 0.5, 8.876 + 0.10 + 0.21 * 2 ** 0.5, 0.0, -45)   # Bibliothek:
    # corner of the Flur wall and the wall stub, turned 45° to face the room (request 2026-11-08)
    tafel("EG")                                             # the blackboard opposite the desk (#156)
    ofen.werkstattofen("EG", 2.657 + 0.10 + 0.21 * 2 ** 0.5, 12.473 - 0.10 - 0.21 * 2 ** 0.5, 0.0, -135,
                       "Werkstattofen_Grosseltern", random.Random(17))   # Oma & Opa: the same stove in
    # the corner of the north wall and the stub north of the Bad opening, facing the room (issue #4)
    build_stairs()
    ty = (kueche.YF + kueche.YN) / 2 - 0.20                 # the Küche U's axis (#66), #131: 20 cm south of it
    table("EG", 5.955, 7.955, ty - 0.365, ty + 0.365)       # dining table: one, 2.00 m (request 2026-11-10), 70 cm
    for x in (6.355, 6.955, 7.555):                         # towards the Stube (#65), #66 on the U's axis and 20 cm
        chair("EG", x, ty + 0.575, 0, -1)                   # further east; 8 chairs: 3 per long side, one at each end
        chair("EG", x, ty - 0.575, 0, 1)
    chair("EG", 5.745, ty, 1, 0)
    chair("EG", 8.165, ty, -1, 0)
    for _ in range(16 + 6):                                 # the draws of the former second table and six
        random.random()                                     # more chairs: later parts keep their rnd
    st = random.getstate()                                  # #131: its variant, the big table north-south (SWAP:
    tx, (ty0, ty1) = ESSTISCH_GROSS                         # a click in the viewer swaps them), 3.00 x 0.73, 10
    table("EG", tx - 0.365, tx + 0.365, ty0, ty1, ax="y", name="Tisch_Gross")   # chairs: 4 per long side, one
    for k in range(4):                                                          # at each end; draws nothing
        y = (ty0 + ty1) / 2 + 0.70 * (k - 1.5)
        chair("EG", tx - 0.575, y, 1, 0, "Stuehle_Gross")
        chair("EG", tx + 0.575, y, -1, 0, "Stuehle_Gross")
    chair("EG", tx, ty0 - 0.21, 0, 1, "Stuehle_Gross")
    chair("EG", tx, ty1 + 0.21, 0, -1, "Stuehle_Gross")
    restream(st, 0)
    kueche.kueche_neu("EG", *kueche.KUECHE_AT)               # the L in the Essen's SW corner (#65)
    besenschrank()                                          # the old Küche's (#65)
    kueche.hochschraenke(c)                                 # 2026-12-30: oven and fridge on the Flur wall
    kueche.kamin()                                          # the Wamsler's chimney outside, up over the roof
    box(c, "EG_Waende", "Putz", ABZUG[0], 8.555, ABZUG[1], 5.847, ABZUG[2], z1, random.Random(26).random())   # Abzug
    box(c, "EG_Waende", "Putz", 2.04, 2.358, 12.12, 12.471, z0, z1)   # shaft in the Bad Großeltern (plan 2026-10)


# ---------------------------------------------------------------- sanitary (positions from the plans)
def tafel(c):
    """The blackboard on the Bibliothek's south wall, facing north (#156): a spruce frame 2.5 cm deep, 3 cm wide, 1 cm
    off the wall, round a 9 mm slate pane with chalk writing (own object <c>_Tafel, PIVOT at the lower corner of its east
    edge and turned 180 deg, so the image reads left to right from the room), a chalk tray with three chalks along the
    bottom. Own random.Random(156): no global draw."""
    rng, o, p = random.Random(156), c + "_Tafelrahmen", c + "_Tafel"
    (x0, x1), (z0, z1), f, w = TAFEL_X, TAFEL_Z, TAFEL_FRAME, 8.876
    ya, yb, r = w + 0.010, w + 0.035, rng.random()
    box(c, o, "FichteZ", x0, x0 + f, ya, yb, z0, z1, r)                      # stiles
    box(c, o, "FichteZ", x1 - f, x1, ya, yb, z0, z1, r)
    box(c, o, "FichteX", x0 + f, x1 - f, ya, yb, z0, z0 + f, r)              # rails
    box(c, o, "FichteX", x0 + f, x1 - f, ya, yb, z1 - f, z1, r)
    box(c, o, "FichteX", x0 + 0.02, x1 - 0.02, ya, w + 0.080, z0 - 0.005, z0 + 0.015, rng.random())   # tray
    box(c, o, "FichteX", x0 + 0.02, x1 - 0.02, w + 0.074, w + 0.080, z0 + 0.015, z0 + 0.030, rng.random())  # its lip
    for xa, ln in ((x0 + 0.40, 0.07), (x0 + 0.52, 0.05), (x1 - 0.60, 0.08)):                       # chalks
        box(c, o, "Kreide", xa, xa + ln, w + 0.040, w + 0.050, z0 + 0.015, z0 + 0.025, rng.random())
    e = 0.005                                                                # the pane reaches 5 mm under the frame
    px0, px1, pz0, pz1 = x0 + f - e, x1 - f + e, z0 + f - e, z1 - f + e
    box(c, p, "Tafel", px0, px1, w + 0.015, w + 0.024, pz0, pz1, rng.random())
    PIVOT[p], TURN[p] = (px1, w + 0.015, pz0), 180.0


def restream(state, n):
    """Set the global random stream to `state`, then draw n: the count a rebuilt builder's former parts drew (#61), so
    every later part keeps its rnd."""
    random.setstate(state)
    for _ in range(n):
        random.random()


def xy_prism(coll, obj, mat, pts, z0, z1, rnd=None):
    """Extrude a horizontal (x, y) outline from z0 to z1."""
    n = len(pts)
    v = [(x, y, z0) for x, y in pts] + [(x, y, z1) for x, y in pts]
    f = [list(range(n))[::-1], list(range(n, 2 * n))]
    f += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    add(coll, obj, mat, v, f, rnd)


def at_wall(wx, wy, fx, fy):
    """Map (u along the wall, v into the room) to world, from wall point (wx, wy) facing (fx, fy)."""
    return lambda u, v: (wx + fx * v - fy * u, wy + fy * v + fx * u)


def rounded(M, w, d, v0=0.0, n=12):
    """Outline with a straight back at v0 and a semi-elliptic front (width w, depth d)."""
    r = min(d, w / 2)
    pts = [M(-w / 2, v0), M(w / 2, v0)]
    pts += [M(w / 2 * math.cos(math.pi * i / n), v0 + d - r + r * math.sin(math.pi * i / n)) for i in range(n + 1)]
    return pts


def drain(kind, x, y, z):
    """Record a drain (DRAINS, #148): the point where a fixture's water leaves; the storey from its height."""
    DRAINS.append(dict(kind=kind, at=(x, y, z), level="OG" if z > Z_OG - 0.3 else "EG"))


def toilet(coll, wx, wy, fx, fy, z=0.0):
    """Floor-standing toilet with a close-coupled cistern and a chrome side lever, lid down, after
    bad_mallnitz.jpeg (input/2026-11-08 input/); stands on the WC tiles (all toilets are in the WCs)."""
    T = WC_TILE_T
    o, M = coll + "_Sanitaer", at_wall(wx + fx * T, wy + fy * T, fx, fy)
    drain("wc", *M(0, 0.40), z + 0.32)
    rect = lambda u0, u1, v0, v1: [M(u0, v0), M(u1, v0), M(u1, v1), M(u0, v1)]
    xy_prism(coll, o, "Keramik", rounded(M, 0.26, 0.42, 0.13), z + 0.014, z + 0.05)         # foot
    xy_prism(coll, o, "Keramik", rounded(M, 0.20, 0.36, 0.16), z + 0.05, z + 0.32)          # pedestal
    xy_prism(coll, o, "Keramik", rounded(M, 0.36, 0.52, 0.16), z + 0.32, z + 0.40)          # bowl
    xy_prism(coll, o, "Keramik", rect(-0.12, 0.12, 0.04, 0.19), z + 0.30, z + 0.42)        # back
    xy_prism(coll, o, "Keramik", rounded(M, 0.37, 0.49, 0.20), z + 0.40, z + 0.42)          # seat
    xy_prism(coll, o, "Keramik", rounded(M, 0.35, 0.47, 0.21), z + 0.42, z + 0.445)         # lid
    xy_prism(coll, o, "Keramik", rect(-0.20, 0.20, 0.0, 0.19), z + 0.42, z + 0.78)         # cistern
    xy_prism(coll, o, "Keramik", rect(-0.215, 0.215, 0.0, 0.21), z + 0.78, z + 0.81)       # its lid
    xy_prism(coll, o, "Metall", rect(0.20, 0.215, 0.15, 0.18), z + 0.72, z + 0.75)         # lever
    xy_prism(coll, o, "Metall", rect(0.215, 0.27, 0.16, 0.17), z + 0.73, z + 0.745)


def bidet(coll, wx, wy, fx, fy, z=0.0, rng=None):
    """Floor-standing bidet (#134) to match toilet(): the same foot and pedestal, an open oval bowl 36 x 56 with a rim
    (top 40 above the floor, as the toilet's seat) and a chrome deck mixer with a spout over a drain, no cistern, no
    lid; stands on the WC tiles with its back against them, centred on the wall point (wx, wy), facing (fx, fy). Own
    random stream (rng, else a new Random(17)): one draw for all its ceramic parts, one for the metal."""
    rng = rng or random.Random(17)
    r, rm = rng.random(), rng.random()
    o, M = coll + "_Sanitaer", at_wall(wx + fx * WC_TILE_T, wy + fy * WC_TILE_T, fx, fy)
    rect = lambda u0, u1, v0, v1: [M(u0, v0), M(u1, v0), M(u1, v1), M(u0, v1)]
    P = lambda u, v, h: (*M(u, v), z + h)
    drain("bidet", *P(0, 0.325, 0.342))
    out, inn = rounded(M, 0.36, 0.56, 0.0), rounded(M, 0.29, 0.385, 0.14)      # outer rim; the opening, 14 of deck behind it
    n = len(out)
    v = [(*p, z + 0.34) for p in inn] + [(*p, z + 0.40) for p in inn] + [(*p, z + 0.34) for p in out] + [(*p, z + 0.40) for p in out]
    ring = lambda a, b: [(a + i, a + (i + 1) % n, b + (i + 1) % n, b + i) for i in range(n)]
    add(coll, o, "Keramik", v, ring(n, 3 * n) + ring(2 * n, 3 * n) + ring(0, n) + ring(0, 2 * n), r)   # the rim, a hollow ring
    xy_prism(coll, o, "Keramik", inn, z + 0.30, z + 0.34, r)                                  # the bowl's floor
    xy_prism(coll, o, "Keramik", rounded(M, 0.26, 0.42, 0.13), z + 0.014, z + 0.05, r)       # foot
    xy_prism(coll, o, "Keramik", rounded(M, 0.20, 0.36, 0.16), z + 0.05, z + 0.30, r)        # pedestal, under the bowl's floor
    xy_prism(coll, o, "Metall", rect(-0.025, 0.025, 0.30, 0.35), z + 0.34, z + 0.342, rm)    # drain, in the bowl
    turned(coll, o, "Metall", P(0, 0.06, 0.40), P(0, 0.06, 0.52), [(0.018, 0), (0.016, 1)], rnd=rm)       # mixer on the deck
    turned(coll, o, "Metall", P(0, 0.06, 0.51), P(0, 0.18, 0.48), [(0.009, 0), (0.008, 1)], rnd=rm)       # its spout
    turned(coll, o, "Metall", P(0, 0.06, 0.52), P(0, 0.03, 0.57), [(0.006, 0), (0.005, 1)], rnd=rm)       # lever


def waschbecken(coll, wx, wy, fx, fy, w, d, taps, z=0.0, tile=0.0, rng=None):
    """Waschbecken after input/2026-11-12 input/waschbecken_einzeln.jpeg / _doppelt.jpg on the
    Waschbeckenständer of waschbecken_staender.png: a rectangular ceramic basin w x d (centred on
    the wall point (wx, wy), facing (fx, fy), `tile` in front of the plaster), top 85, 17 high, a
    tap deck along the wall with `taps` mixers (1: einzeln, 2: doppelt, at u = -w/4, w/4) over one
    bowl with one drain. The Ständer in chrome tubes: two front legs with tapered feet and collars,
    a front rail and two side rails at 52 back to balls on wall rosettes, two back posts up to the
    basin, a bottle trap to the wall. Own random stream (rng, else a new Random(16)), so the global one is not touched."""
    rng = rng or random.Random(16)
    r = rng.random()
    o, M = coll + "_Sanitaer", at_wall(wx + fx * tile, wy + fy * tile, fx, fy)
    rect = lambda u0, u1, v0, v1: [M(u0, v0), M(u1, v0), M(u1, v1), M(u0, v1)]
    P = lambda u, v, h: (*M(u, v), z + h)
    K = lambda u0, u1, v0, v1, z0, z1: xy_prism(coll, o, "Keramik", rect(u0, u1, v0, v1), z + z0, z + z1, r)
    T = lambda p0, p1, prof: turned(coll, o, "Metall", P(*p0), P(*p1), prof, rnd=r)
    top, zb, fl, e = 0.85, 0.68, 0.71, 0.015
    deck = 0.10 if d >= 0.35 else 0.08
    K(-w / 2, w / 2, 0.0, d, zb, fl)                                               # bottom
    K(-w / 2, w / 2, 0.0, deck, fl, top)                                           # tap deck
    K(-w / 2, w / 2, d - e, d, fl, top)                                            # front rim
    for s in (-1, 1):
        K(*sorted((s * w / 2, s * (w / 2 - e))), deck, d - e, fl, top)            # side rims
    vd = (deck + d - e) / 2                                                        # bowl centre
    drain("waschbecken", *M(0, vd), z + fl)                                        # one bowl, one drain (taps 2: two mixers)
    T((0, vd, fl), (0, vd, fl + 0.003), [(0.025, 0), (0.025, 1)])                  # drain
    T((0, deck, top - 0.04), (0, deck + 0.003, top - 0.04), [(0.011, 0), (0.011, 1)])   # overflow
    vm = deck / 2
    for u in ([0.0] if taps == 1 else [-w / 4, w / 4]):                           # mixers
        T((u, vm, top), (u, vm, top + 0.13), [(0.018, 0), (0.016, 1)])
        T((u, vm, top + 0.12), (u, vm + 0.13, top + 0.10), [(0.009, 0), (0.008, 1)])
        T((u, vm, top + 0.13), (u, vm - 0.03, top + 0.18), [(0.006, 0), (0.005, 1)])
    lu, lv, rz = w / 2 - 0.05, d - 0.05, 0.52
    for s in (-1, 1):
        u = s * lu
        T((u, lv, 0.014), (u, lv, zb), [(0.006, 0), (0.014, 0.08), (0.014, 1)])  # leg with tapered foot
        T((u, lv, 0.04), (u, lv, 0.06), [(0.017, 0), (0.017, 1)])                  # foot collar
        T((u, lv, rz - 0.02), (u, lv, rz + 0.02), [(0.019, 0), (0.019, 1)])        # rail collar
        T((u, lv, zb - 0.025), (u, lv, zb), [(0.018, 0), (0.018, 1)])              # top collar
        T((u, lv, rz), (u, 0.0, rz), [(0.011, 0), (0.011, 1)])                     # side rail to the wall
        T((u, 0.0, rz), (u, 0.008, rz), [(0.03, 0), (0.03, 1)])                    # wall rosette
        T((u, 0.01, rz), (u, 0.07, rz), [(0.005, 0), (0.022, 0.15), (0.03, 0.5), (0.022, 0.85), (0.005, 1)])   # ball
        T((u, 0.04, rz + 0.03), (u, 0.04, zb), [(0.011, 0), (0.011, 1)])           # back post
    T((-lu, lv, rz), (lu, lv, rz), [(0.011, 0), (0.011, 1)])                       # front rail
    T((0, vd, fl), (0, vd, 0.40), [(0.016, 0), (0.016, 1)])                        # trap: tail pipe,
    T((0, vd, 0.30), (0, vd, 0.42), [(0.018, 0), (0.028, 0.15), (0.028, 1)])      # bottle,
    T((0, vd, 0.38), (0, 0.008, 0.38), [(0.014, 0), (0.014, 1)])                   # arm to the wall
    T((0, 0.0, 0.38), (0, 0.008, 0.38), [(0.03, 0), (0.03, 1)])                    # rosette


def wc_mirror(coll, wx, wy, fx, fy, z=0.0):
    """Mirror of the WCs after bad_mallnitz.jpeg (input/2026-11-08 input/): on the plaster above
    the tiles, in a stepped black frame, centred on (wx, wy) (object <coll>_Spiegel)."""
    o, M = coll + "_Spiegel", at_wall(wx, wy, fx, fy)
    z0, z1, mw, fw = z + 1.22, z + 2.05, 0.30, 0.07
    F = lambda u0, u1, v1, za, zb: box(coll, o, "Eisen", *[c for p in zip(M(u0, 0.0), M(u1, v1)) for c in sorted(p)], za, zb)
    F(-mw, mw, 0.035, z0, z0 + fw); F(-mw, mw, 0.035, z1 - fw, z1)
    F(-mw, -mw + fw, 0.035, z0, z1); F(mw - fw, mw, 0.035, z0, z1)
    i = mw - fw                                                                   # raised inner bead
    F(-i, i, 0.05, z0 + fw, z0 + fw + 0.02); F(-i, i, 0.05, z1 - fw - 0.02, z1 - fw)
    F(-i, -i + 0.02, 0.05, z0 + fw, z1 - fw); F(i - 0.02, i, 0.05, z0 + fw, z1 - fw)
    (xa, ya), (xb, yb) = M(-i, 0.0), M(i, 0.012)
    box(coll, o, "Spiegel", xa, xb, ya, yb, z0 + fw, z1 - fw)


def shower(coll, x0, x1, y0, y1, glass, head, z=0.0, tray=True):
    """Shower tray, glass panels [(xa, ya, xb, yb) along an open edge], head on wall `head`
    = (wx, wy, fx, fy): riser, arm and rose. tray=False: walk-in, the room's floor runs through (drain and glass
    on its 0.018 top)."""
    o = coll + "_Sanitaer"
    zb = z + 0.045 if tray else z + 0.018
    if tray:
        box(coll, o, "Keramik", x0, x1, y0, y1, z + 0.015, zb)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    drain("dusche", cx, cy, zb)
    box(coll, o, "Metall", cx - 0.05, cx + 0.05, cy - 0.05, cy + 0.05, zb, zb + 0.002)
    for xa, ya, xb, yb in glass:
        box(coll, o, "Glas", xa - 0.004, xb + 0.004, ya - 0.004, yb + 0.004, zb, z + 2.0)
        box(coll, o, "Metall", xa - 0.012, xb + 0.012, ya - 0.012, yb + 0.012, z + 2.0, z + 2.02)
    M = at_wall(*head)
    (xa, ya), (xb, yb) = M(-0.012, 0.0), M(0.012, 0.03)
    box(coll, o, "Metall", xa, xb, ya, yb, z + 1.0, z + 2.05)                      # riser
    (xa, ya), (xb, yb) = M(-0.012, 0.03), M(0.012, 0.30)
    box(coll, o, "Metall", xa, xb, ya, yb, z + 2.03, z + 2.05)                     # arm
    k, (hx, hy) = 16, M(0, 0.30)
    xy_prism(coll, o, "Metall", [(hx + 0.12 * math.cos(2 * math.pi * i / k), hy + 0.12 * math.sin(2 * math.pi * i / k))
                                 for i in range(k)], z + 2.00, z + 2.02)


def wood_mirror(coll, wx, wy, fx, fy, w, h, fw, z0, rng=random):
    """Mirror in a wooden frame (back hall in gaeste_wc.py, OG Flur): outer w x h from z0 up, frame
    fw wide and 2.5 cm deep (Kiefer), the glass set back in it; centred on the wall point (wx, wy)
    facing (fx, fy); object <coll>_Spiegel. Two draws from rng (default: the global stream): the frame
    boards share one, the glass takes one."""
    o, M, r = coll + "_Spiegel", at_wall(wx, wy, fx, fy), rng.random()
    F = lambda m, u0, u1, v0, v1, za, zb, rnd: box(coll, o, m, *[c for p in zip(M(u0, v0), M(u1, v1))
                                                                 for c in sorted(p)], za, zb, rnd)
    u, z1 = w / 2, z0 + h
    F("Kiefer", -u, u, 0.0, 0.025, z0, z0 + fw, r); F("Kiefer", -u, u, 0.0, 0.025, z1 - fw, z1, r)   # bottom, top
    F("Kiefer", u - fw, u, 0.0, 0.025, z0 + fw, z1 - fw, r); F("Kiefer", -u, -u + fw, 0.0, 0.025, z0 + fw, z1 - fw, r)
    F("Spiegel", -u + fw, u - fw, 0.004, 0.012, z0 + fw, z1 - fw, rng.random())


def limestone(coll, along_x, face, n, ua, ub, z0, top, rng, dx=0.0, dy=0.0):
    """Limestone cladding of a walk-in shower (the Bad Großeltern's, bad.py; the Bad Nadine & Till's,
    elternbad.py) on the wall face `face` (a y value if along_x, else an x value; n: +1/-1 into the room),
    from u = ua to ub, z0 up to top: dark backing 2 mm off the wall, slabs 6 mm proud of it (12 thick), rows
    of about 0.5 m, slabs 0.4 .. 0.8 long, joints 4 mm; (dx, dy) shifts it all (object <coll>_Fliesen)."""
    T, J, o = 0.012, 0.004, coll + "_Fliesen"

    def S(m, a, b, t0, t1, za, zb, r):
        ta, tb = sorted((face + n * t0, face + n * t1))
        if along_x:
            box(coll, o, m, dx + a, dx + b, dy + ta, dy + tb, za, zb, r)
        else:
            box(coll, o, m, dx + ta, dx + tb, dy + a, dy + b, za, zb, r)

    S("Fuge", ua, ub, 0.002, 0.006, z0, top, 0.5)
    rows = [z0 + k * (top - z0) / round((top - z0) / 0.5) for k in range(round((top - z0) / 0.5) + 1)]
    for za, zb in zip(rows[:-1], rows[1:]):
        u = ua - rng.uniform(0, 0.4)
        while u < ub:
            a, b = max(u, ua), min(u + rng.uniform(0.4, 0.8), ub)
            if b - a > 0.02:
                S("Kalkstein", a + J / 2, b - J / 2, 0.006, T, za + J / 2, zb - J / 2, rng.random())
            u = b if b > u else ub


WC_TILE_T = 0.010            # tile face in front of the plaster (WC fixtures stand on it)
WCS = [  # (collection, floor z, interior rectangle, door span left free on the north wall); the
         # Gäste-WC by the back hall and the Gästebad's WC niche tile themselves (code/gaeste_wc.py, gaestebad.py)
    ("OG", Z_OG, (8.72, 9.92, 3.98, 6.06), (8.69, 9.72))]         # WC 2,30


def wainscot(coll, z, x0, x1, y0, y1, door, sides="snwe"):
    """Subway tiles (7.5 x 15 cm, running bond, 14 rows, RAL 5014 Taubenblau) with a stepped cap row
    on all four walls of a WC, after input/2026-11-08 input/bad_mallnitz.jpeg.
    Grout backing 2 mm off the plaster; the y walls stop short of the x walls' tiles in the
    corners; the north wall leaves `door` free. sides: the walls to tile (a y wall runs into a
    corner only where its x wall is tiled). Own random stream, so later parts don't shift."""
    o, rng, TL, TH, J = coll + "_Fliesen", random.Random(11), 0.15, 0.075, 0.003
    zb, zt = z + 0.015, z + 0.015 + 14 * TH                       # above the oak floor
    T = WC_TILE_T
    for side in sides:
        along_x = side in "sn"
        face, n = {"s": (y0, 1), "n": (y1, -1), "w": (x0, 1), "e": (x1, -1)}[side]
        ua, ub = (x0, x1) if along_x else (y0, y1)
        spans = [(ua, door[0]), (door[1], ub)] if side == "n" else [(ua, ub)]

        def B(m, a, b, t0, t1, za, zc, r, cut=0.0):              # u in [a, b], t in front of the face
            if not along_x:                                       # y walls: clear of the x walls
                a, b = max(a, y0 + cut * ("s" in sides)), min(b, y1 - cut * ("n" in sides))
            if b - a < 0.005:
                return
            ta, tb = face + n * t0, face + n * t1
            if along_x:
                box(coll, o, m, a, b, ta, tb, za, zc, r)
            else:
                box(coll, o, m, ta, tb, a, b, za, zc, r)

        for sa, sb in spans:
            sa, sb = max(sa, ua), min(sb, ub)
            B("Fugengrau", sa, sb, 0.002, 0.007, zb, zt, 0.5, T + 0.001)
            for k in range(14):
                u = ua - (TL / 2 if k % 2 else 0)
                while u < sb:
                    a, b = max(u, sa), min(u + TL, sb)
                    if b > a:
                        B("Fliese", a + J / 2, b - J / 2, 0.004, T, zb + k * TH + J / 2, zb + (k + 1) * TH - J / 2,
                          rng.random(), T + 0.001)
                    u += TL
            u = ua
            while u < sb:                                         # cap row: stepped bullnose
                a, b, r = max(u, sa) + J / 2, min(u + TL, sb) - J / 2, rng.random()
                if b > a:
                    B("Fliese", a, b, 0.004, 0.014, zt + J / 2, zt + 0.035, r, 0.015)
                    B("Fliese", a, b, 0.004, 0.011, zt + 0.035, zt + 0.05, r, 0.015)
                u += TL


def build_sanitary():
    """Bathrooms and toilets after the fixtures drawn in grundriss_eg/og.png (the Bad Großeltern
    with its WC: code/bad.py, built in build_eg())."""
    zo = Z_OG + 0.0
    for c, z, rect, door in WCS:
        wainscot(c, z, *rect, door)
    # OG Gästebad (end of the Flur, #18): partition, WC niche, shower, basin, mirror (code/gaestebad.py)
    gaestebad.gaestebad_neu("OG", *gaestebad.GAESTEBAD_AT, z=zo)
    # OG WC 2,30: toilet on the south wall, hand basin on the east wall
    toilet("OG", 9.26, 3.98, 0, 1, z=zo)
    waschbecken("OG", 9.92, 4.95, -1, 0, 0.50, 0.40, 1, z=zo, tile=WC_TILE_T)   # between toilet and door leaf
    wc_mirror("OG", 9.92, 4.95, -1, 0, z=zo)
    wandlampe("OG", 9.92, 4.95, -1, 0, zo + WANDLAMPE_SPIEGEL_H)                    # over the mirror (#19)
    build_wandlampen()
    borduere()
    # OG Bad Nadine & Till (S, #3): shower, toilet with tiles, basin, mirror, lamps (code/elternbad.py); last,
    # so the Wandlampen of #19 keep their order in WALL_LIGHTS
    elternbad.elternbad_neu("OG", *elternbad.ELTERNBAD_AT, z=zo)
    # OG Waschküche (#29): basin on the east wall (code/waschkueche.py; its shower cabin gone, #61)
    waschkueche.waschkueche_neu("OG", zo)


# ---------------------------------------------------------------- furniture
def post(coll, obj, mat, p0, p1, w, rnd=None):
    """Square post of width w from bottom centre p0 to top centre p1 (may lean)."""
    v = [(p[0] + sx * w / 2, p[1] + sy * w / 2, p[2]) for p in (p0, p1)
         for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    add(coll, obj, mat, v, f, rnd)


def turned(coll, obj, mat, p0, p1, prof, k=16, rnd=None):
    """Round solid along the axis p0 -> p1: prof = [(radius, t), ...] with t from 0 (p0) to 1 (p1)."""
    ax = [b - a for a, b in zip(p0, p1)]
    n = math.sqrt(sum(c * c for c in ax))
    ax = [c / n for c in ax]
    e1 = (1, 0, 0) if abs(ax[0]) < 0.9 else (0, 1, 0)
    a = [ax[1] * e1[2] - ax[2] * e1[1], ax[2] * e1[0] - ax[0] * e1[2], ax[0] * e1[1] - ax[1] * e1[0]]
    m = math.sqrt(sum(c * c for c in a))
    a = [c / m for c in a]
    b = [ax[1] * a[2] - ax[2] * a[1], ax[2] * a[0] - ax[0] * a[2], ax[0] * a[1] - ax[1] * a[0]]
    v = [tuple(p0[j] + t * (p1[j] - p0[j]) + r * (math.cos(2 * math.pi * i / k) * a[j] + math.sin(2 * math.pi * i / k) * b[j])
               for j in range(3)) for r, t in prof for i in range(k)]
    nr = len(prof)
    f = [list(range(k))[::-1], list(range((nr - 1) * k, nr * k))]
    f += [(j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i) for j in range(nr - 1) for i in range(k)]
    add(coll, obj, mat, v, f, rnd)


def table(coll, x0, x1, y0, y1, h=0.76, ax="x", name="Tisch"):
    """Inn table after tisch-briol.png: a top of three spruce boards on an apron set back from its
    edge, legs splayed out along the length (a little across), standing on a flat foot frame that
    rests on corner blocks just above the floor. ax="y" (#131): the length along y; written along x and
    mirrored about x = y (boxes, posts and the grain swapped). name: the object (<coll>_<name>)."""
    o, tt, lw = coll + "_" + name, 0.045, 0.065                                   # top thickness, leg width
    if ax == "y":
        x0, x1, y0, y1 = y0, y1, x0, x1
        sw = {"FichteX": "FichteY", "FichteY": "FichteX"}
        box = lambda c, ob, m, xa, xb, ya, yb, za, zb, r=None: globals()["box"](c, ob, sw.get(m, m), ya, yb, xa, xb, za, zb, r)
        post = lambda c, ob, m, p0, p1, w: globals()["post"](c, ob, m, (p0[1], p0[0], p0[2]), (p1[1], p1[0], p1[2]), w)
    else:
        box, post = globals()["box"], globals()["post"]
    bw = (y1 - y0) / 3
    for k in range(3):                                                         # top boards
        box(coll, o, "FichteX", x0, x1, y0 + k * bw, y0 + (k + 1) * bw, h - tt, h)
    tix, tiy, fix, fiy = 0.17, 0.10, 0.06, 0.07                                # leg centre inset top / foot
    zr = (0.065, 0.09)                                                         # foot frame
    feet = []
    for sx, sy in ((0, 0), (1, 0), (1, 1), (0, 1)):
        tx, ty = (x1 - tix, x0 + tix)[sx == 0], (y1 - tiy, y0 + tiy)[sy == 0]
        fx, fy = (x1 - fix, x0 + fix)[sx == 0], (y1 - fiy, y0 + fiy)[sy == 0]
        post(coll, o, "FichteZ", (fx, fy, zr[1]), (tx, ty, h - tt), lw)
        box(coll, o, "FichteZ", fx - 0.04, fx + 0.04, fy - 0.04, fy + 0.04, 0.012, zr[0])   # corner block
        feet.append((fx, fy))
    ax0, ax1, ay0, ay1 = x0 + tix - lw / 2, x1 - tix + lw / 2, y0 + tiy - lw / 2, y1 - tiy + lw / 2
    za, e = (h - tt - 0.11, h - tt), 0.005                                     # apron 5 mm inside the legs' faces
    for ya, yb in ((ay0 + e, ay0 + e + 0.025), (ay1 - e - 0.025, ay1 - e)):
        box(coll, o, "FichteX", ax0 + e, ax1 - e, ya, yb, *za)
    for xa, xb in ((ax0 + e, ax0 + e + 0.025), (ax1 - e - 0.025, ax1 - e)):
        box(coll, o, "FichteY", xa, xb, ay0 + e + 0.025, ay1 - e - 0.025, *za)
    r, (fx0, fy0), (fx1, fy1) = random.random(), feet[0], feet[2]              # frame: one rnd (it meets)
    for y in (fy0, fy1):
        box(coll, o, "FichteX", fx0 - 0.05, fx1 + 0.05, y - 0.045, y + 0.045, *zr, r)
    for x in (fx0, fx1):
        box(coll, o, "FichteY", x - 0.045, x + 0.045, fy0 + 0.045, fy1 - 0.045, *zr, r)


def chair(coll, cx, cy, fx, fy, name="Stuehle"):
    """Spruce board chair after stuhl.png, centred at (cx, cy), facing the table in direction
    (fx, fy): plank seat on two battens, four splayed tapering stick legs (no stretchers), one tall
    backrest board leaning back with a pointed heart cut out, its tenon wedged under the seat."""
    o, W = coll + "_" + name, 0.42
    Q = lambda u, v, z: (cx + fx * (W / 2 - v) - fy * u, cy + fy * (W / 2 - v) + fx * u, z)   # u across, v from the front
    grain = (lambda m: {"FichteX": "FichteY", "FichteY": "FichteX"}.get(m, m)) if fx else (lambda m: m)

    def part(m, u0, u1, v0, v1, z0, z1):
        (xa, ya, _), (xb, yb, _) = Q(u0, v0, 0), Q(u1, v1, 0)
        box(coll, o, grain(m), xa, xb, ya, yb, z0, z1, r)

    r, h = random.random(), W / 2                                              # one draw per chair
    part("FichteX", -h, h, 0, 0.40, 0.41, 0.46)                                # seat plank
    for s in (-1, 1):
        part("FichteY", s * 0.10, s * 0.16, 0.03, 0.37, 0.38, 0.41)            # battens
        for vt, vb in ((0.07, 0.015), (0.33, 0.40)):                           # legs: splayed out, tapering
            ut, ub = s * 0.13, s * 0.19
            v = [Q(ub + a * 0.0175, vb + b * 0.0175, 0) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            v += [Q(ut + a * 0.0225, vt + b * 0.0225, 0.40) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            add(coll, o, "FichteZ", v, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], r)
    part("FichteZ", -0.06, 0.06, 0.335, 0.375, 0.33, 0.41)                     # backrest tenon + wedge
    # backrest board: (a across, b up the board) in its plane, leaning back 12°, t through it
    sn, cs = math.sin(math.radians(12)), math.cos(math.radians(12))
    PB = lambda a, t, b: Q(a, 0.335 + t + b * sn, 0.46 + b * cs)
    b0, top, w0, w1 = -0.05, 0.50, 0.15, 0.17                                 # into the seat; height, half widths
    hy, ha, hc, hw = top - 0.06, top - 0.07, top - 0.19, 0.055                 # heart: top edge, corners, point
    edge = lambda b: w0 + (w1 - w0) * b / top
    for pts in ([(-edge(b0), b0), (-hw, b0), (-hw, ha), (-hw * 0.6, hy), (-hw * 0.6, top), (-edge(top), top)],
                [(hw, b0), (edge(b0), b0), (edge(top), top), (hw * 0.6, top), (hw * 0.6, hy), (hw, ha)],
                [(-hw * 0.6, hy), (hw * 0.6, hy), (hw * 0.6, top), (-hw * 0.6, top)],
                [(-hw, b0), (hw, b0), (hw, ha), (0, hc), (-hw, ha)]):
        prism(coll, o, "FichteZ", PB, pts, 0, 0.035, r)


def mallnitz_front(coll, obj, P, a, b, f, s, za, zb, r, grips=()):
    """Cabinet front after input/2026-11-10 input/kueche_mallnitz.png, painted (FL_Front): a frame
    (stiles over the full height, rails between them) round a panel recessed 8 mm; u from a to b
    along the frame P, the front face at t = f, s the direction into the carcass, 2 cm thick.
    grips: (u, z) per chrome cup pull (a plate and a hood open at the bottom, centred at (u, z)),
    as on every front in Mallnitz. One rnd for the whole front and its grips."""
    w = min(0.06, (b - a) / 4, (zb - za) / 4)
    for ua, ub in ((a, a + w), (b - w, b)):                                     # stiles
        lbox(coll, obj, "Front", P, ua, ub, f, f + s * 0.02, za, zb, r)
    for zc, zd in ((za, za + w), (zb - w, zb)):                                 # rails
        lbox(coll, obj, "Front", P, a + w, b - w, f, f + s * 0.02, zc, zd, r)
    lbox(coll, obj, "Front", P, a + w, b - w, f + s * 0.008, f + s * 0.02, za + w, zb - w, r)   # panel
    for u, z in grips:
        lbox(coll, obj, "Metall", P, u - 0.045, u + 0.045, f, f - s * 0.003, z - 0.012, z + 0.022, r)   # plate
        arc = lambda rad, th: (f - s * (0.003 + rad * math.cos(th)), z + rad * math.sin(th))
        ths = [math.radians(90 - 160 * i / 8) for i in range(9)]
        hood = [arc(0.019, th) for th in ths] + [arc(0.015, th) for th in reversed(ths)]
        prism(coll, obj, "Metall", lambda t, uu, zz: P(uu, t, zz), hood, u - 0.04, u + 0.04, r)   # (t, z) along u


def bauernfront(coll, obj, P, a, b, f, s, za, zb, panels, hinge, zk, r):
    """Door of a cabinet after input/2027-01-01 input/bauernschrank.png (the user), waxed old pine: stiles 9 cm wide, rails
    between them, per entry of panels (z from, to) a panel of four upright boards behind a groove, two small iron hinges on
    the hinge side ("a" | "b"), an escutcheon with the key at zk on the other. P, a, b, f, s as mallnitz_front(); hinges and
    key stand proud of f. r: the frame's and the iron's rnd; the panels' boards vary round 0.3."""
    w, d = 0.09, 1 if hinge == "a" else -1
    for ua, ub in ((a, a + w), (b - w, b)):
        lbox(coll, obj, "AltkieferZ", P, ua, ub, f, f + s * 0.02, za, zb, r)
    zs = [za] + [z for p in panels for z in p] + [zb]
    for zc, zd in zip(zs[::2], zs[1::2]):                                       # rails
        lbox(coll, obj, "AltkieferX", P, a + w, b - w, f, f + s * 0.02, zc, zd, r)
    for zc, zd in panels:
        lbox(coll, obj, "AltkieferZ", P, a + w, b - w, f + s * 0.015, f + s * 0.02, zc, zd, 0.0)        # the groove's ground
        lbox(coll, obj, "AltkieferZ", P, a + w, b - w, f + s * 0.008, f + s * 0.015, zc, zc + 0.022, 0.1)   # its border
        lbox(coll, obj, "AltkieferZ", P, a + w, b - w, f + s * 0.008, f + s * 0.015, zd - 0.022, zd, 0.1)
        for ua, ub in ((a + w, a + w + 0.022), (b - w - 0.022, b - w)):
            lbox(coll, obj, "AltkieferZ", P, ua, ub, f + s * 0.008, f + s * 0.015, zc + 0.022, zd - 0.022, 0.1)
        u0, u1 = a + w + 0.027, b - w - 0.027
        for k, (p, q) in enumerate(((0, 0.20), (0.20, 0.52), (0.52, 0.74), (0.74, 1))):                  # the boards
            lbox(coll, obj, "AltkieferZ", P, u0 + p * (u1 - u0), u0 + q * (u1 - u0), f + s * 0.006, f + s * 0.015,
                 zc + 0.027, zd - 0.027, (0.35, 0.12, 0.45, 0.22)[k])
    uh, uk = (a, b - w / 2) if d > 0 else (b, a + w / 2)
    for z in (za + 0.16 * (zb - za), zb - 0.16 * (zb - za)):                    # hinges: a knuckle with two finials
        turned(coll, obj, "Eisen", P(uh, f - s * 0.004, z - 0.055), P(uh, f - s * 0.004, z + 0.055),
               [(0.002, 0), (0.005, 0.06), (0.003, 0.12), (0.0065, 0.14), (0.0065, 0.86), (0.003, 0.88), (0.005, 0.94), (0.002, 1)],
               k=10, rnd=r)
    prism(coll, obj, "Eisen", P, [(uk + u, zk + v) for u, v in ((0, -0.055), (0.010, -0.038), (0.006, -0.026), (0.014, 0),
          (0.006, 0.026), (0.010, 0.038), (0, 0.055), (-0.010, 0.038), (-0.006, 0.026), (-0.014, 0), (-0.006, -0.026),
          (-0.010, -0.038))], *sorted((f, f - s * 0.003)), r)                   # the escutcheon
    turned(coll, obj, "Eisen", P(uk, f - s * 0.002, zk), P(uk, f - s * 0.032, zk), [(0.0035, 0), (0.0035, 1)], k=8, rnd=r)
    prism(coll, obj, "Eisen", P, [(uk + 0.017 * math.cos(k * math.pi / 6), zk + 0.011 * math.sin(k * math.pi / 6))
          for k in range(12)], *sorted((f - s * 0.030, f - s * 0.034)), r)      # the key's bow


def leiste(coll, obj, x0, x1, yf, yb, prof, r, west=False, east=False):
    """A moulding round a cabinet facing south (front yf, back yb), mitred at its corners and returned along its free sides:
    prof = its outline [(a, z), ...], a = out of the cabinet's face; it ends 2 cm inside the cabinet."""
    prof = [(-0.02, prof[0][1])] + prof + [(-0.02, prof[-1][1])]
    at = ([lambda a: (x0 - a, yb)] if west else []) + [lambda a: (x0 - a * west, yf - a), lambda a: (x1 + a * east, yf - a)] \
        + ([lambda a: (x1 + a, yb)] if east else [])
    v, n, m = [(*p(a), z) for p in at for a, z in prof], len(prof), len(at)
    add(coll, obj, "AltkieferX", v, [list(range(n))[::-1], list(range((m - 1) * n, m * n))]
        + [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)], r)


KRANZ = [(0.004, 0.0), (0.012, 0.06), (0.012, 0.14)] + [                        # bead, cove, rounded board: (a, share of height)
    (0.050 - 0.034 * math.cos(math.radians(t)), 0.16 + 0.44 * math.sin(math.radians(t))) for t in (0, 20, 40, 60, 80)] + [
    (0.054, 0.62), (0.060, 0.68), (0.062, 0.80), (0.060, 0.92), (0.054, 1.0)]


def bauernrahmen(coll, obj, x0, x1, yf, yb, zk, z1, r, feet, west=False, east=False):
    """What surrounds the doors of that Bauernschrank: its cornice KRANZ from zk to z1, the board at the bottom (0.115 ..
    0.215) under a round bar, the moulding at its foot and the bun feet at feet [(x, y), ...]. 3 mm clear of the floor."""
    leiste(coll, obj, x0, x1, yf, yb, [(a, zk + h * (z1 - zk)) for a, h in KRANZ], r, west, east)
    leiste(coll, obj, x0, x1, yf, yb, [(0.010, 0.072), (0.016, 0.078), (0.016, 0.104), (0.004, 0.118)], r, west)
    box(coll, obj, "AltkieferX", x0, x1, yf, yf + 0.02, 0.118, 0.215, r)
    prism(coll, obj, "AltkieferX", lambda t, x, z: (x, yf - t, z), [(-0.002, 0.187), (0.008, 0.188), (0.014, 0.193), (0.014, 0.199),
          (0.008, 0.204), (-0.002, 0.205)], x0 + 0.02, x1 - 0.02, r)
    for x, y in feet:
        turned(coll, obj, "AltkieferZ", (x, y, 0.014), (x, y, 0.076),
               [(0.020, 0), (0.036, 0.2), (0.043, 0.5), (0.036, 0.78), (0.024, 0.9), (0.030, 1)], k=20, rnd=r)


def speis():
    """Speis after the agreed drawing input/2026-11-09 input/speis_kueche_v6.svg and, since #66 (as before #65),
    input/2026-12-01 input/kueche_u_v2.svg: from the Flur wall south shelf A (60, open), the aisle (91.9) and shelf B
    (60, open to the aisle) on the drywall (SPEIS_REGALE); both along x from the Heizraum wall to the Küche wall, to the
    ceiling, spruce; the Speistür (SPEISTUER) in the Küche wall over the aisle. Own random stream, like the
    sub-models."""
    c, o, rng = "EG", "EG_Speis", random.Random(9)
    x0, x1, top = 2.774, 5.238, Z_EG_TOP - 0.003

    def shelves(ya, yb):                     # uprights at the ends and about every 0.9 m, seven boards
        n = round((x1 - x0) / 0.9)
        for k in range(n + 1):
            ua = x0 + (x1 - x0 - 0.02) * k / n
            box(c, o, "FichteZ", ua, ua + 0.02, ya, yb, 0.012, top, rng.random())
        for zb in (0.10, 0.48, 0.86, 1.24, 1.62, 2.00, 2.38):
            box(c, o, "FichteX", x0 + 0.002, x1 - 0.002, ya + 0.005, yb - 0.005, zb - 0.025, zb, rng.random())

    for ya, yb in SPEIS_REGALE:                                               # A, B
        shelves(ya, yb)


SPEIS_REGALE = ((5.249, 5.847), (3.732, 4.33))    # #66: the Speis's shelves A (Flur wall), B (drywall), y from .. to;
                                                  # x the room's width; the aisle between them
SPEISTUER = (4.349, 5.249)                        # #66: the Speistür's opening in the Speis/Küche wall (y, 90), over
                                                  # the aisle; a panel door hinged south, opened flat into the Küche
ABZUG = (8.227, 5.55, 1.80)                      # the Abzug (Kaminschacht) in the old Küche's NE corner: x from, y from
                                                 # (depth 30 assumed), underside; plastered to the ceiling
BESEN = (6.002, 5.297, 2.20)                     # the Besenschrank in the old Küche's NW corner: x to, y from (incl. door),
                                                 # height
ESSTISCH_GROSS = ((5.49 + 8.557) / 2, (1.55, 4.55))   # #131: the big table's variant, centre x (between the Speis wall
                                                 # and the Stube wall; the Bauernschrank there gone 2026-12-30), y from, to
ROOM_DIMS_EXTRA = [("Küche", "EG", 6.5, 3.7955)]   # #131: room_dims' extra lines along x (PLAN_ROOMS
                                                 # room, storey, x, y): in the Essen from the Speis wall to the Stube wall
SWAP = {"EG_Tisch": ("Esstisch", False), "EG_Stuehle": ("Esstisch", False),            # #131: object -> (group,
           "EG_Tisch_Gross": ("Esstisch", True), "EG_Stuehle_Gross": ("Esstisch", True),   # alternative?): the viewer
           "OG_Verschlag": ("bruestung", False), "OG_Verschlag_Glas": ("bruestung", True)}   # shows one side of a group,
                                                 # a click on it the other; the plan sheets draw the first side
VARIANTS = [{"group": "bruestung", "title": "Brüstung Nord", "sides": ["Bretter", "Glas"]}]   # the swap groups chosen in a
                                                 # menu of the viewer (title box) instead of by a click
TROCKENWAND = (2.772, 5.49, 3.64, 3.73)          # the Speis's south wall (#61, #65): a drywall, x from the Essen's west
                                                 # wall to the Küche wall's end, y 9 thick (to the Küche wall's end)


def speis_essen():
    """The Essen side of the Speis (issue #5; #61; #65; #66): the Speis's south wall, a closed drywall (TROCKENWAND)
    from the Essen's west wall to the Küche wall (#66: the Speistür back in the Küche wall, the Bauernschrank gone).
    Own random stream, no global draw; the draws of the former cabinet C, B's board back and the saloon leaves are
    burnt, so the drywall keeps its rnd."""
    c, rng = "EG", random.Random(25)
    for _ in range(32 + round((5.238 - 2.774) / 0.20) + 2):     # cabinet C's, B's back's, the saloon leaves' draws
        rng.random()
    xa, xb, ya, yb = TROCKENWAND
    box(c, "EG_Waende", "Putz", xa, xb, ya, yb, 0.0, Z_EG_TOP, rng.random())


def besenschrank(c="EG"):
    """The Besenschrank (#65: the old Küche's, kept as furniture in <c>_Moebel) in the NW corner of the old Küche,
    behind the Küche door opened into the room: 51 x 55, 2.20 high, one door to the south; since 2027-01-01 (the user)
    after input/2027-01-01 input/bauernschrank.png, like the Hochschränke on the door's other side (bauernfront(),
    bauernrahmen()). Own random stream."""
    o, rng, (bx, by, bh), xw, yn = c + "_Moebel", random.Random(14), BESEN, 5.492, 5.847
    zk, xa, xb, M = bh - 0.11, xw + 0.055, bx - 0.045, "AltkieferZ"             # the cornice from; the door between its posts
    box(c, o, M, xw, bx, by + 0.02, yn, 0.076, bh - 0.004, rng.random())
    r = rng.random()
    for u0, u1 in ((xw, xa), (xb, bx)):
        box(c, o, M, u0, u1, by, by + 0.02, 0.215, zk, r)
    box(c, o, "AltkieferX", xa, xb, by, by + 0.02, zk - 0.055, zk, r)
    bauernfront(c, o, lambda u, t, z: (u, t, z), xa + 0.003, xb - 0.003, by - 0.004, +1, 0.218, zk - 0.058,
                ((0.32, 1.06), (1.14, zk - 0.15)), "a", 1.10, rng.random())
    bauernrahmen(c, o, xw, bx, by, yn, zk, bh, r, [(xw + 0.05, by + 0.05), (bx - 0.05, by + 0.05)], east=True)


def vorrat():
    """The Speis's open shelves A and B stocked, for illustration (request 2026-11-10): rows of food
    near the aisle side (spaghetti and cereal cartons, flour bags, jars of tomato sauce and of
    pickles, cans, stacked two high) and now and then a bigger grey plastic crate with a lid for
    odds and ends (more often on the lowest and the highest board). Bays between the uprights of
    speis(), six boards each; loose things (FURNITURE), own random stream."""
    c, o, rng = "EG", "EG_Vorrat", random.Random(23)
    x0, x1, n = 2.774, 5.238, round((5.238 - 2.774) / 0.9)
    bays = [(x0 + (x1 - x0 - 0.02) * k / n + 0.025, x0 + (x1 - x0 - 0.02) * (k + 1) / n - 0.005) for k in range(n)]
    tops = (0.10, 0.48, 0.86, 1.24, 1.62, 2.00)
    ring = lambda cx, cy, r: [(cx + r * math.cos(2 * math.pi * (i + 0.5) / 12), cy + r * math.sin(2 * math.pi * (i + 0.5) / 12))
                              for i in range(12)]
    # kind: (width along the shelf, depth, height, how many in a row)
    kinds = {"spaghetti": (0.075, 0.045, 0.26, (3, 6)), "muesli": (0.19, 0.07, 0.28, (2, 3)),
             "reis": (0.12, 0.06, 0.19, (2, 4)), "mehl": (0.11, 0.075, 0.18, (2, 4)),
             "tomaten": (0.07, 0.07, 0.13, (3, 6)), "gurken": (0.10, 0.10, 0.18, (2, 4)),
             "dosen": (0.074, 0.074, 0.21, (2, 4))}

    def item(kind, u, f, s, z):                      # u: left end along x, f: aisle face, s: inwards
        w, d, h, _ = kinds[kind]
        r = rng.random()
        ya, yb = sorted((f + s * 0.03, f + s * (0.03 + d)))
        z += 0.001
        if kind in ("spaghetti", "muesli", "reis", "mehl"):
            m = {"spaghetti": "PackBlau", "muesli": rng.choice(("PackRot", "PackGelb")), "reis": "PackGelb",
                 "mehl": "PackWeiss"}[kind]
            box(c, o, m, u, u + w, ya, yb, z, z + h, r)
            if kind != "mehl":                           # a white label on the aisle face, 1 mm proud
                yl = f + s * 0.03
                box(c, o, "PackWeiss", u + 0.012, u + w - 0.012, yl - s * 0.001, yl + s * 0.002, z + h * 0.45,
                    z + h * 0.7, r)
            return
        cx, cy, rad = u + w / 2, (ya + yb) / 2, w / 2 - 0.002
        if kind == "dosen":                              # two cans, one on the other, with a label band
            for k in range(2):
                zc = z + k * 0.106
                xy_prism(c, o, "Metall", ring(cx, cy, rad), zc, zc + 0.105, r)
                xy_prism(c, o, rng.choice(("PackRot", "PackGelb")), ring(cx, cy, rad + 0.001), zc + 0.012, zc + 0.093, r)
            return
        body = "PackRot" if kind == "tomaten" else "Gurken"
        xy_prism(c, o, body, ring(cx, cy, rad), z, z + h - 0.015, r)                 # the jar with its content
        xy_prism(c, o, "Metall", ring(cx, cy, rad - 0.004), z + h - 0.015, z + h, r)   # lid

    for f, s in ((SPEIS_REGALE[0][0], 1), (SPEIS_REGALE[1][1], -1)):   # A (open to the south), B (to the north)
        for zi, z in enumerate(tops):
            for ua, ub in bays:
                u = ua + rng.uniform(0.0, 0.06)
                while u < ub - 0.08:
                    if rng.random() < (0.4 if zi in (0, 5) else 0.12) and u + 0.40 <= ub:   # a crate with a lid
                        ya, yb = sorted((f + s * 0.03, f + s * 0.33))
                        h, r = rng.uniform(0.20, 0.26), rng.random()
                        box(c, o, "Kiste", u, u + 0.40, ya, yb, z + 0.001, z + 0.001 + h, r)
                        box(c, o, "Kiste", u - 0.004, u + 0.404, ya - 0.004, yb + 0.004, z + 0.001 + h,
                            z + 0.013 + h, r)
                        u += 0.41 + rng.uniform(0.01, 0.05)
                        continue
                    if rng.random() < 0.12:                                          # a gap
                        u += rng.uniform(0.05, 0.15)
                        continue
                    kind = rng.choice(list(kinds))
                    w, cnt = kinds[kind][0], rng.randint(*kinds[kind][3])
                    for _ in range(cnt):
                        if u + w > ub:
                            break
                        item(kind, u, f, s, z)
                        u += w + 0.006
                    u += rng.uniform(0.01, 0.04)


# ---------------------------------------------------------------- stairs
ST_X0, ST_Y0, ST_Y1, ST_RUN, ST_RISE, ST_N = 11.19, 7.56, 8.45, 0.255, 0.18, 15


def stair_line(x):
    """Nosing line of the stair (rises westwards from x = ST_X0 to the OG floor)."""
    return ST_RISE + (ST_X0 - x) * ST_RISE / ST_RUN


def baluster(coll, obj, x, y, z0, z1):
    """Turned baluster (8-sided lathe) after stairs_indoor.png: square-ish ends, rings, bulbs."""
    prof = [(0, 0.021), (0.10, 0.021), (0.11, 0.013), (0.14, 0.018), (0.17, 0.012), (0.34, 0.017),
            (0.52, 0.011), (0.58, 0.016), (0.62, 0.011), (0.80, 0.014), (0.86, 0.018),
            (0.89, 0.021), (1, 0.021)]
    k = 8
    rings = [[(x + r * math.cos(2 * math.pi * (j + 0.5) / k), y + r * math.sin(2 * math.pi * (j + 0.5) / k),
               z0 + (z1 - z0) * s) for j in range(k)] for s, r in prof]
    v = [p for r in rings for p in r]
    f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j)
         for i in range(len(rings) - 1) for j in range(k)]
    f += [list(range(k))[::-1], list(range((len(rings) - 1) * k, len(rings) * k))]
    add(coll, obj, "Kiefer", v, f)


def build_stairs():
    """Straight stair (15 x 18.0/25.5, from the plan) after stairs_indoor.png: warm treads and
    risers, closed stringer on the open (south) side with turned balusters, sloping handrail,
    plank newel post with a rounded top; the same railing runs round the stairwell in the OG.
    The space under the stair stays open (stepped underside, second stringer along the wall)."""
    c, o, g, P = "EG", "EG_Treppe", "EG_Gelaender", frame("x")
    ys0, ys1 = ST_Y0, ST_Y0 + 0.05                        # stringer on the open side
    for i in range(1, ST_N):
        xe = ST_X0 - (i - 1) * ST_RUN                     # riser position of step i
        box(c, o, "Stufe", xe - ST_RUN, xe + 0.03, ys1, ST_Y1, i * ST_RISE - 0.04, i * ST_RISE)
        box(c, o, "Stufe", xe - 0.02, xe, ys1, ST_Y1, (i - 1) * ST_RISE, i * ST_RISE - 0.04)
    r15 = GEO[(c, o)]["r"][-1]                            # rnd of the last riser, for the 15th (#106)
    xt = ST_X0 - (ST_N - 1) * ST_RUN                      # top: OG floor edge
    STAIRS.append(dict(storeys=("EG", "OG"), lo=(xt, ST_Y0), hi=(ST_X0, ST_Y1),
                       risers=[ST_X0 - k * ST_RUN for k in range(ST_N)], y=(ST_Y0 + ST_Y1) / 2,
                       rise=ST_RISE, run=ST_RUN))
    xk = ST_X0 - (0.32 - ST_RISE) * ST_RUN / ST_RISE      # stringer bottom meets the floor
    bot = lambda x: max(stair_line(x) - 0.32, 0.0)
    # open side / wall side (up to the wall); the open one ends at the OG floor, the wall one, which lies
    # under the slab strip, 2 mm below the slab (#107)
    for ya, yb, zc in ((ys0, ys1, Z_OG), (ST_Y1, 8.57, Z_EG_TOP - 0.002)):
        xc = xt + (stair_line(xt) + 0.10 - zc) * ST_RUN / ST_RISE      # nosing line + 10 cm reaches the cut
        sweep(c, o, "Kiefer", P, [((x, bot(x)), (x, min(stair_line(x) + 0.10, zc)))
                                  for x in (xt, xc, xk, ST_X0 + 0.04)], ya, yb)
    # 15th riser up to the OG floor (#106), 2 mm off the slab edge, no new draw
    box(c, o, "Stufe", STAIR_HOLE[0] + 0.002, xt, ys1, ST_Y1, (ST_N - 1) * ST_RISE, Z_OG, r15)
    # balusters, handrail, newel
    yb, hr = (ys0 + ys1) / 2, 0.90                        # handrail height above the nosing line
    n = int((ST_X0 - 0.25 - xt) / 0.13)
    for k in range(n + 1):
        x = ST_X0 - 0.25 - (ST_X0 - 0.25 - xt) * k / n
        baluster(c, g, x, yb, min(stair_line(x) + 0.10, Z_OG), stair_line(x) + hr - 0.04)
    column(c, g, "Kiefer", P, xt, ST_X0 + 0.02, lambda x: stair_line(x) + hr - 0.04,
           lambda x: stair_line(x) + hr + 0.02, yb - 0.03, yb + 0.03)
    np_top = stair_line(ST_X0) + hr + 0.12
    newel = [(ST_X0 - 0.04, 0.0), (ST_X0 + 0.16, 0.0), (ST_X0 + 0.16, np_top - 0.25)]
    newel += [(ST_X0 + 0.06 + 0.10 * math.cos(math.pi / 2 * i / 8), np_top - 0.25 + 0.25 * math.sin(math.pi / 2 * i / 8))
              for i in range(1, 9)]
    newel += [(ST_X0 - 0.04, np_top - 0.05)]
    prism(c, g, "Kiefer", P, newel, yb - 0.03, yb + 0.03)
    # OG: railing on the slab edge along the whole south edge of the stairwell (next to the
    # rising stair handrail, 6 cm apart) and along the east edge
    hx0, hx1, hy0, hy1 = STAIR_HOLE
    zf, o = Z_OG + 0.01, "OG_Gelaender"
    xg = hx0 + 0.04
    # edge boards stand 6 mm proud into the opening so the slab edge face is hidden (no z-fight)
    box("OG", o, "Kiefer", hx0, hx1 + 0.045, hy0 - 0.045, hy0 + 0.006, Z_EG_TOP - 0.02, zf + 0.10)
    box("OG", o, "Kiefer", hx1 - 0.006, hx1 + 0.045, hy0 + 0.006, hy1, Z_EG_TOP - 0.02, zf + 0.10)
    for x0_, y0_, x1_, y1_ in ((xg, hy0 - 0.022, hx1 + 0.022, hy0 - 0.022),
                               (hx1 + 0.022, hy0 + 0.1, hx1 + 0.022, hy1)):
        m = int(math.dist((x0_, y0_), (x1_, y1_)) / 0.13)
        for k in range(m + 1):
            baluster("OG", o, x0_ + (x1_ - x0_) * k / m, y0_ + (y1_ - y0_) * k / m, zf + 0.10, zf + hr - 0.04)
    box("OG", o, "Kiefer", xg - 0.03, hx1 + 0.052, hy0 - 0.052, hy0 + 0.008, zf + hr - 0.04, zf + hr + 0.02)
    box("OG", o, "Kiefer", hx1 - 0.008, hx1 + 0.052, hy0, hy1, zf + hr - 0.04, zf + hr + 0.02)


# ---------------------------------------------------------------- OG
def build_og():
    c, z0, z1 = "OG", Z_OG, Z_OG_TOP
    fd = lambda a, b: (a, b, z0, 4.60, "FD", 1)
    win = lambda a, b, sh=1: (a, b, OG_SILL, 4.60, "W", sh)
    wall(c, 0, W_OUT, 12.485, D_OUT, z0, z1,
         [fd(*d) for d in OG_NORTH_DOORS], out=+1)
    wall(c, 0, 0.31, 5.12, 12.485, z0, z1, [
        (*schrankbett.FENSTER, z0 + 0.75, z1, "W"),      # Yoga: twice as wide, the window behind the wall bed merged
        (6.77, 7.76, z0 + 0.75, z1, "W"), (5.72, 6.32, 4.18, 4.78, "W")], out=-1)   # into it (2026-11-25), in the wall's middle (2026-12-30); wall below,
                                                                                    # up to the ceiling (request)
    wall(c, 0.31, 2.71, 5.12, 5.46, z0, z1)
    wall(c, 2.37, 2.71, 0, 5.12, z0, z1, [(2.03, 2.92, 3.70, 4.70, "W", 1)], out=-1,
         proud=2.37 - 2.358 + 0.025 + 0.02 + 0.012)    # in front of the larch boards and trims (#95), and of the inner cross board
    wall(c, 2.71, W_OUT, 0, 0.40, z0, z1,
         [win(3.85, 4.70), win(*elternbad.FENSTER), fd(9.84, 10.70), win(12.84, 13.70)], out=-1)
    wall(c, 14.575, W_OUT, 6.40, 12.485, z0, z1, [
        fd(9.86, 10.78), (8.17, 8.47, 3.87, 4.30, "W"), (6.50, 7.50, z0, 4.60, "FD", 1)], out=+1)   # balcony doors
    wall(c, 14.35, W_OUT, 0.40, 6.40, z0, z1, [fd(1.74, 2.67), fd(4.15, 5.04)], out=+1)        # (on request)
    # eave band between OG wall top and roof (north / south)
    box(c, "OG_Waende", "Putz", 0, W_OUT, 12.485, D_OUT, z1, roof_under(D_OUT))
    box(c, "OG_Waende", "Putz", 2.37, W_OUT, 0, 0.40, z1, roof_under(0))
    # interior
    H = DOOR_H
    interior(c, 0.31, 14.575, 8.57, 8.86,
             [(3.17, 4.15, 1, "b"), (6.31, 7.20, 1, "a", False), (11.40, 12.28, 1, "a", False)], z0, z1, H)   # Bichlach: 15 cm from the stair hole (2026-11-25); Jugend: 10 cm from
    # its west wall, clear of the stair hole (issue #6)
    interior(c, 6.05, 6.21, 8.86, 12.485, (), z0, z1)
    interior(c, 9.08, 9.25, 8.86, 12.485, (), z0, z1)
    interior(c, 2.57, 2.71, 5.46, 8.57, [gaestebad.tuer(c)], z0, z1, H)   # Gästebad (code/gaestebad.py)
    interior(c, 2.71, 14.35, 6.06, 6.35,
             [(4.02, 4.87, -1, "a", False), (7.15, 8.17, -1, "a", False), (8.76, 9.65, -1, "b", False),
              (10.66, 11.51, -1, "a", False)], z0, z1, H)
    interior(c, 5.44, 5.59, 0.40, 6.06, (), z0, z1)
    interior(c, 5.59, 8.59, 2.62, 2.79, (), z0, z1,                  # HWR / Bad (new), the Oberlicht (#30)
             ops=[(*elternbad.OBERLICHT, z0 + elternbad.SILL, z1, "I")])
    elternbad.oberlicht(c, 0.0, 0.0, z0, z1)
    interior(c, 8.59, 8.72, 0.40, 6.06, [elternbad.TUER], z0, z1, H)   # Bad Nadine & Till: bare opening, its sliding leaf comes
    restream(random.getstate(), elternbad.OLD_DOOR_DRAWS)                  # with the Bad (code/elternbad.py); the old leaf's draws (#134)
    interior(c, 9.92, 10.07, 3.84, 6.06, (), z0, z1)                 # WC 2,30: 1.20 wide (plan)
    interior(c, 8.72, 9.92, 3.84, 3.98, (), z0, z1)
    box(c, "OG_Waende", "Putz", 11.48, 11.63, 0.98, 3.98, z0, z0 + 1.20)   # Schlafen SE: wall behind the bed head
    ofen.werkstattofen(c, 8.72 + 0.10 + 0.21 * 2 ** 0.5, 3.84 - 0.10 - 0.21 * 2 ** 0.5, z0, -135)   # corner Bad / WC


# ---------------------------------------------------------------- west cladding
def build_cladding():
    """The west side takes the weather, so the whole west face (EG, OG, gable and the part
    above the annex) is clad with vertical larch boards, after
    outside_wall_structure_back_of_the_house.png; the east gable is boarded too (elevations
    2026-10-19). Openings get board trims; the small windows get vertical iron bars; the
    boards run on over the gable windows as spaced slats."""
    c, M, bw, T = "Dach", "Laerche", 0.17, 0.025
    top = lambda y: roof_under(y) - SOFFIT
    # (object, frame, face coordinate, outward direction, u range, bottom)
    faces = [
        ("Verschalung_West", "y", 0.0, -1, 5.145, D_OUT, 0.25),        # main west face
        ("Verschalung_West", "y", 2.358, -1, 0.0, 5.12, ANNEX_TOP),    # above the annex
        ("Verschalung_Ost", "y", W_OUT, 1, 0.0, D_OUT, Z_OG_TOP),      # east gable
    ]
    for o, ax, face, sd, u0, u1, zb in faces:
        P = frame(ax)
        tt = lambda d0, d1: sorted((face + sd * d0, face + sd * d1))   # t range, d = depth outwards
        ops = [op for op in OPENINGS if op["ax"] == ax and abs(op["face"] - face) < 0.03
               and u0 - 0.01 <= op["a"] and op["b"] <= u1 + 0.01 and op["head"] > zb]
        holes = [(op["a"], op["b"], const(op["sill"]), const(op["head"]), False) for op in ops]
        for gx, ya, yb, zw, woff in GABLE_WIN:
            if abs(gx - face) < 0.03:
                holes.append((ya, yb, const(zw), (lambda u, w=woff: roof_top(u) - w), False))
                r = random.random()
                # where an OG window's trims (u a-0.09 .. b+0.09 up to head + 0.09) reach into the gable window's
                # sill and jamb trims, those stand in the same plane: the gable trims stop at the OG trims' top (#94)
                blocks = [(op["a"] - 0.09, op["b"] + 0.09, op["head"] + 0.09) for op in ops
                          if op["head"] + 0.09 > zw - 0.09 and max(op["sill"] - 0.09, zb) < zw]
                for ua, ub in ((ya - 0.09, ya), (yb, yb + 0.09)):
                    zlo = max([zw - 0.09] + [zt for a, b, zt in blocks if a < ub and ua < b])
                    column(c, o, M, P, ua, ub, const(zlo),
                           lambda u, w=woff: roof_top(u) - w + 0.09, *tt(T, T + 0.02), r)
                segs = [(ya - 0.09, yb + 0.09)]
                for a, b, zt in blocks:
                    segs = [q for s0, s1 in segs for q in ((s0, min(s1, a)), (max(s0, b), s1)) if q[0] < q[1] - 1e-6]
                for s0, s1 in segs:
                    lbox(c, o, M, P, s0, s1, *tt(T, T + 0.02), zw - 0.09, zw, r)
                column(c, o, M, P, ya, yb, lambda u, w=woff: roof_top(u) - w,
                       lambda u, w=woff: roof_top(u) - w + 0.09, *tt(T, T + 0.02), r)
                n = round((yb - ya) / bw)                  # the boards run on over the glass as
                for k in range(n):                         # slats with 6 cm gaps (elevations)
                    ua, ub = ya + (yb - ya) * k / n + 0.03, ya + (yb - ya) * (k + 1) / n - 0.03
                    us, r = [ua] + ([RIDGE_Y] if ua < RIDGE_Y < ub else []) + [ub], random.random()
                    for p, q in zip(us[:-1], us[1:]):          # split at the ridge kink
                        column(c, o, M, P, p, q, const(zw), lambda u, w=woff: roof_top(u) - w,
                               *tt(0, T), r)
        boards(c, o, M, P, u0, u1, const(zb), top, *tt(0, T), bw, holes, cuts=[RIDGE_Y])
        for op in ops:
            if op["kind"] == "I":                 # the back door has its own heavy frame
                continue
            a, b, s, h = op["a"], op["b"], op["sill"], op["head"]
            tr = tt(T, T + 0.02)                                       # one rnd per trim (see wall); the
            r = 0.5 if (face, a) == (0.0, bad.WESTFENSTER[0]) else random.random()   # Bad's west window (#63) draws
            # none, so later parts keep their rnd
            lbox(c, o, M, P, a - 0.09, a, *tr, max(s - 0.09, zb), h + 0.09, r)
            lbox(c, o, M, P, b, b + 0.09, *tr, max(s - 0.09, zb), h + 0.09, r)
            lbox(c, o, M, P, a, b, *tr, h, h + 0.09, r)
            if s > zb + 0.1:
                lbox(c, o, M, P, a - 0.09, b + 0.09, *tt(T, T + 0.05), s - 0.06, s, r)
            if op["kind"] == "W" and h - s < 1.1:            # small windows only
                n = max(2, int((b - a) / 0.2))
                for k in range(1, n + 1):
                    u = a + (b - a) * k / (n + 1)
                    lbox(c, o, "Eisen", P, u - 0.007, u + 0.007, *tt(-0.02, -0.034), s, h)
    # south-facing return above the annex (closes the gap between annex roof and roof)
    P = frame("x")
    boards(c, "Verschalung_West", M, P, -T, 2.358, const(ANNEX_TOP), const(top(5.12)), 5.12 - T, 5.12, bw)


# ---------------------------------------------------------------- slabs / floors
FOOT = [(0, W_OUT, 5.145, D_OUT), (2.358, W_OUT, 0, 5.145)]
STAIR_HOLE = (7.60, 11.25, 7.55, 8.45)


def slab(coll, obj, mat, z0, z1, inset=0.0, hole=None):
    """The slab over FOOT (round `hole`) as ONE closed solid on a grid that its pieces' edges span: top and
    bottom faces are cells sharing their corner vertices, so there is no side face buried at a seam. Boxes that
    butt edge to edge left a dark hairline in the raster along the seam on every ceiling (#97). Draws one rnd per
    former piece, so later parts keep theirs."""
    rects = []
    for i, (x0, x1, y0, y1) in enumerate(FOOT):
        # the southern rectangle keeps its top edge so both parts join without a seam
        x0, x1, y0, y1 = x0 + inset, x1 - inset, y0 + inset, y1 - (inset if i == 0 else -inset)
        if hole and y0 <= hole[2] and hole[3] <= y1:
            hx0, hx1, hy0, hy1 = hole
            rects += [(x0, x1, y0, hy0), (x0, x1, hy1, y1), (x0, hx0, hy0, hy1), (hx1, x1, hy0, hy1)]
        else:
            rects.append((x0, x1, y0, y1))
    xs = sorted({r[k] for r in rects for k in (0, 1)})
    ys = sorted({r[k] for r in rects for k in (2, 3)})
    cell = {(i, j) for i in range(len(xs) - 1) for j in range(len(ys) - 1)
            if any(r[0] <= xs[i] and xs[i + 1] <= r[1] and r[2] <= ys[j] and ys[j + 1] <= r[3] for r in rects)}
    nx, ny = len(xs), len(ys)
    v = [(x, y, z) for z in (z0, z1) for y in ys for x in xs]
    at = lambda i, j, up: i + j * nx + up * nx * ny
    f = []
    for i, j in sorted(cell):
        f.append([at(i, j, 0), at(i, j + 1, 0), at(i + 1, j + 1, 0), at(i + 1, j, 0)])     # bottom
        f.append([at(i, j, 1), at(i + 1, j, 1), at(i + 1, j + 1, 1), at(i, j + 1, 1)])     # top
        for di, dj, a, b in ((0, -1, (i, j), (i + 1, j)), (1, 0, (i + 1, j), (i + 1, j + 1)),
                             (0, 1, (i + 1, j + 1), (i, j + 1)), (-1, 0, (i, j + 1), (i, j))):
            if (i + di, j + dj) not in cell:                                                   # the slab's edge
                f.append([at(*a, 0), at(*b, 0), at(*b, 1), at(*a, 1)])
    r = [random.random() for _ in rects]
    add(coll, obj, mat, v, f, r[0])


CORRIDOR_EG = [(2.657, 14.575, 6.349, 8.576), (0.31, 2.657, gaeste_wc.YF, 8.506)]   # Flur/Windfang, back hall
# (the back hall's stone runs through the door to the Flur, no threshold: request 2026-11-10)
GAESTE_WC_EG = (gaeste_wc.WI, gaeste_wc.WO, gaeste_wc.YS, gaeste_wc.YN)    # the Duschbad (#61): limestone
EG_FLOOR_DRAWS = 1575       # global draws of the EG floor cover before #61 changed its rooms: burnt, so later parts keep their rnd
BAD_EG = (bad.BAD_AT[0], bad.BAD_AT[0] + bad.W, bad.BAD_AT[1], bad.BAD_AT[1] + bad.D)   # the Bad Großeltern
                                         # lays its own floor (code/bad.py): left out of the EG's
# OG Gästebad (room, WC niche, shower niche; none under their partition), Bad Nadine & Till and Waschküche
BATHS_OG = [(gaestebad.WI, gaestebad.WO, gaestebad.YG, gaestebad.YN), (gaestebad.WI, gaestebad.PA, gaestebad.YS, gaestebad.YG),
            (gaestebad.PA, gaestebad.WO, gaestebad.YS, gaestebad.YG), elternbad.ROOM,   # Gästebad: the slabs end under its glass
            waschkueche.ROOM]                    # the Waschküche (#28)


def tiles(coll, obj, mat, x0, x1, y0, y1, z0, z1, widths, lengths, joint, excl=(), rng=random):
    """Rows along x (row widths cycling through `widths`), pieces of random length, skipping
    the exclusion rectangles. Rows are split at exclusion edges so pieces never overlap them.
    Lengths and rnd come from rng (a sub-model passes its own generator)."""
    y, i = y0, 0
    while y1 - y > 0.02:
        ya, yb = y, min(y + widths[i % len(widths)], y1)
        y, i = yb, i + 1
        cuts = sorted({ya, yb} | {e for r in excl for e in r[2:] if ya + 1e-6 < e < yb - 1e-6})   # no sliver rows
        for ra, rb in zip(cuts[:-1], cuts[1:]):
            gaps = sorted((r[0], r[1]) for r in excl if r[2] <= ra + 1e-6 and rb <= r[3] + 1e-6)
            spans, cur = [], x0
            for ga, gb in gaps:
                if ga > cur:
                    spans.append((cur, min(ga, x1)))
                cur = max(cur, gb)
            if cur < x1:
                spans.append((cur, x1))
            for sa, sb in spans:
                l = sa - rng.uniform(0, lengths[1])               # stagger the joints row by row
                while l < sb:
                    la, lb = max(l, sa), min(l + rng.uniform(*lengths), sb)
                    l = lb if lb > l else sb
                    if lb - la > 0.01:
                        box(coll, obj, mat, la + joint / 2, lb - joint / 2, ra + joint / 2, rb - joint / 2, z0, z1,
                            rng.random())


def floor_cover(coll, z, corridors, holes=()):
    """Floors after inside_floor_rooms.jpg (oak planks in all rooms) and
    stone_floor_corridor.jpg (limestone slabs in the EG corridors, the bathrooms and the WCs);
    dark base shows in the joints."""
    o, ex = coll + "_Bodenbelag", list(holes)
    for x0, x1, y0, y1 in FOOT:
        tiles(coll, o, "Eiche", x0, x1, y0, y1, z + 0.002, z + 0.014, [0.2], (1.2, 2.4), 0.003,
              corridors + ex)
    for x0, x1, y0, y1 in corridors:
        tiles(coll, o, "Kalkstein", x0, x1, y0, y1, z + 0.002, z + 0.018, [0.5, 0.4, 0.55, 0.45],
              (0.35, 0.8), 0.006, ex)


def room_floor(c, rects, limestone, seed):
    """A sub-model page's floor (#99) over each rect (x0, x1, y0, y1): a dark base and the pieces of floor_cover()
    (limestone slabs in the baths and the Duschbad, oak planks elsewhere), lengths and rnd from the page's own stream
    random.Random(seed): only the joints differ from the house's. Objects <c>_Boden and <c>_Bodenbelag."""
    rng = random.Random(seed)
    for x0, x1, y0, y1 in rects:
        box(c, c + "_Boden", "Fuge", x0, x1, y0, y1, 0.0, 0.002, rng.random())
        if limestone:
            tiles(c, c + "_Bodenbelag", "Kalkstein", x0, x1, y0, y1, 0.002, 0.018, [0.5, 0.4, 0.55, 0.45], (0.35, 0.8),
                  0.006, (), rng)
        else:
            tiles(c, c + "_Bodenbelag", "Eiche", x0, x1, y0, y1, 0.002, 0.014, [0.2], (1.2, 2.4), 0.003, (), rng)


def schwelle(c, x0, x1, y0, y1, limestone, seed):
    """A sub-model page's threshold (#152): the floor through a door opening of the page's walls, from the room's edge to the
    wall's outer face, one solid <c>_Schwelle up to the top of the room's floor (limestone 1.8 cm, oak 1.4 cm), abutting the
    room's pieces; the house has the next room's floor there."""
    box(c, c + "_Schwelle", "Kalkstein" if limestone else "Eiche", x0, x1, y0, y1, 0.0, 0.018 if limestone else 0.014,
        random.Random(seed).random())


def build_slabs():
    slab("EG", "EG_Bodenplatte", "Decke", -0.30, 0.0)
    slab("EG", "EG_Boden", "Fuge", 0.0, 0.01, inset=0.2)
    slab("OG", "OG_Decke_EG", "Decke", Z_EG_TOP, Z_OG, hole=STAIR_HOLE)
    slab("OG", "OG_Boden", "Fuge", Z_OG, Z_OG + 0.01, inset=0.2, hole=STAIR_HOLE)
    wcs = lambda c: [r for k, _, r, _ in WCS if k == c]     # all toilets: stone floors
    st = random.getstate()
    floor_cover("EG", 0.0, CORRIDOR_EG + wcs("EG") + [GAESTE_WC_EG], [BAD_EG])
    restream(st, EG_FLOOR_DRAWS)                             # #61: the floor's draws before the rebuilt rooms
    floor_cover("OG", Z_OG, BATHS_OG + wcs("OG"), [STAIR_HOLE])     # OG corridor: oak like the rooms
    slab("Dach", "Decke_OG", "Decke", Z_OG_TOP, Z_ATTIC)


# ---------------------------------------------------------------- roof & gables
def gable(x0, x1, y0, y1, windows=(), woff=0.7):
    c = "Dach"
    zb = Z_OG_TOP
    cuts = sorted(windows)
    edges, cur = [], y0
    for ya, yb, zw in cuts:
        edges.append((cur, ya, None)); edges.append((ya, yb, zw)); cur = yb
        GABLE_WIN.append((x0 if x0 < W_OUT / 2 else x1, ya, yb, zw, woff))    # outer face
    edges.append((cur, y1, None))
    top_w = lambda y: roof_top(y) - woff
    xm = (x0 + x1) / 2
    for ya, yb, zw in edges:
        if yb - ya < 1e-4:
            continue
        if zw is None:
            prism_x(c, "Giebel", "Putz", x0, x1, roof_profile(ya, yb, lambda y: zb, roof_under))
        else:
            prism_x(c, "Giebel", "Putz", x0, x1, roof_profile(ya, yb, lambda y: zb, lambda y: zw))
            prism_x(c, "Giebel", "Putz", x0, x1, roof_profile(ya, yb, top_w, roof_under))
            r = random.random()                  # shared by the frame pieces (see wall)
            prism_x(c, "Giebel_Fenster", "Glas", xm - 0.005, xm + 0.005,
                    roof_profile(ya, yb, lambda y: zw, top_w))
            prism_x(c, "Giebel_Fenster", "Laerche", xm - 0.04, xm + 0.04,
                    roof_profile(ya, yb, lambda y: zw, lambda y: zw + 0.06), r)
            prism_x(c, "Giebel_Fenster", "Laerche", xm - 0.04, xm + 0.04,
                    roof_profile(ya, yb, lambda y: top_w(y) - 0.06, top_w), r)
            for yy in (ya, yb - 0.06):
                prism_x(c, "Giebel_Fenster", "Laerche", xm - 0.04, xm + 0.04,
                        roof_profile(yy, yy + 0.06, lambda y: zw, top_w), r)


def build_roof():
    for ya, yb in [(-EAVE_OH, RIDGE_Y), (RIDGE_Y, D_OUT + EAVE_OH)]:
        prism_x("Dach", "Dach", "Dach", -GABLE_OH, W_OUT + GABLE_OH,
                [(ya, roof_top(ya)), (yb, roof_top(yb)), (yb, roof_under(yb)), (ya, roof_under(ya))])
    gable(14.575, W_OUT, 0, D_OUT, [(4.26, 6.21, 5.0), (6.90, 8.88, 5.0)], woff=0.78)   # Osten
    gable(0, 0.31, 5.145, D_OUT, [(5.69, 7.66, 5.0), (7.85, 9.83, 5.0)], woff=0.60)     # Westen
    gable(2.358, 2.772, 0, 5.475)                                                     # Westen, Rücksprung
    build_eaves()


def build_eaves():
    """Visible roof structure after terrasse_and_outside_lamps / outdoor_lamp: spruce soffit
    boards under the whole roof, rafter tails in the eave overhangs, purlin heads in the
    gable overhangs."""
    c, xa, xb = "Dach", -GABLE_OH, W_OUT + GABLE_OH
    ru = lambda y: roof_under(y)
    ys = [-EAVE_OH + 0.14 * k for k in range(int((D_OUT + 2 * EAVE_OH) / 0.14) + 1)] + [D_OUT + EAVE_OH]
    ys = sorted(set(ys + [RIDGE_Y]))
    for ya, yb in zip(ys[:-1], ys[1:]):
        prism_x(c, "Dach_Untersicht", "FichteX", xa, xb,
                [(ya, ru(ya)), (yb, ru(yb)), (yb, ru(yb) - SOFFIT), (ya, ru(ya) - SOFFIT)])
    n = round((xb - xa - 0.2) / 0.9)
    for k in range(n + 1):
        x = xa + 0.1 + (xb - xa - 0.2) * k / n
        for y0, y1 in ((-EAVE_OH, 0.0), (D_OUT, D_OUT + EAVE_OH)):
            prism_x(c, "Dach_Sparren", "FichteY", x - 0.06, x + 0.06,
                    [(y0, ru(y0) - SOFFIT), (y1, ru(y1) - SOFFIT),
                     (y1, ru(y1) - SOFFIT - 0.16), (y0, ru(y0) - SOFFIT - 0.16)])
    for y in [RIDGE_Y + s * d for d in (2.1, 4.2, 6.3) for s in (-1, 1)] + [RIDGE_Y]:
        prof = [(y - 0.08, ru(y - 0.08) - SOFFIT), (y + 0.08, ru(y + 0.08) - SOFFIT),
                (y + 0.08, ru(y) - SOFFIT - 0.22), (y - 0.08, ru(y) - SOFFIT - 0.22)]
        prism_x(c, "Dach_Sparren", "FichteX", xa, 0.0 if y >= 5.12 else 2.358, prof)
        prism_x(c, "Dach_Sparren", "FichteX", W_OUT, xb, prof)


# ---------------------------------------------------------------- balconies, terrace, surroundings
def baluster_cut(s):
    """Half width (m) of the baluster-shaped cut-out at relative height s (0 = top, 1 = bottom),
    after balcony_structure.png: point, small knob, neck, main bulb, neck, drop, lower knob, point."""
    prof = [(0, 0), (0.05, 0.008), (0.11, 0.017), (0.17, 0.007), (0.30, 0.021), (0.42, 0.007),
            (0.55, 0.014), (0.70, 0.011), (0.83, 0.019), (0.93, 0.006), (1, 0)]
    for (s0, w0), (s1, w1) in zip(prof[:-1], prof[1:]):
        if s <= s1:
            t = (s - s0) / (s1 - s0)
            return w0 + (w1 - w0) * (0.5 - 0.5 * math.cos(math.pi * t))
    return 0.0


RAIL_H = 0.045            # thickness of a railing's handrail


def railing(c, name, P, u0, u1, z0, z1, over=0.03, rng=random, cut=1.0, slot=0.0, rim=0.06, joints=None):
    """The boards of a balcony's outer side (after balcony_structure.png) from u0 to u1, z0 to z1: a baluster-shaped
    cut-out at every joint (`cut` times as wide plus `slot` per side, ending `rim` from the rail boards), a rail
    board at top and bottom, the handrail on z1, `over` longer at both ends. `joints`: the u of the joints between the
    boards (default: boards of about 12 cm)."""
    M, rb = "Laerche", 0.10                                  # rb: height of the rail boards
    nb = len(joints) + 1 if joints else max(1, round((u1 - u0) / 0.12))
    bw = (u1 - u0) / nb
    us = [u0, *joints, u1] if joints else [u0 + j * bw for j in range(nb + 1)]
    ct, cb = z1 - rb - rim, z0 + rb + rim                    # cut-out top / bottom
    ss = [i / 24 for i in range(25)]
    for j in range(nb):
        ua, ub = us[j], us[j + 1]
        right = [(ub, z0)]
        if j < nb - 1:
            cut_r = [(ub - slot - cut * baluster_cut(q), ct - (ct - cb) * q) for q in reversed(ss)]
            right += [(ub, cb), *cut_r, (ub, ct)] if slot else cut_r                    # a slot ends square
        right += [(ub, z1)]
        left = [(ua, z1)]
        if j > 0:
            cut_l = [(ua + slot + cut * baluster_cut(q), ct - (ct - cb) * q) for q in ss]
            left += [(ua, ct), *cut_l, (ua, cb)] if slot else cut_l
        left += [(ua, z0)]
        prism(c, name, M, P, right + left, 0.0, 0.028, rng.random())
    lbox(c, name, M, P, u0, u1, 0.028, 0.05, z0, z0 + rb, rng.random())                 # bottom rail
    lbox(c, name, M, P, u0, u1, 0.028, 0.05, z1 - rb, z1, rng.random())                 # top rail
    lbox(c, name, M, P, u0 - over, u1 + over, -0.05, 0.08, z1, z1 + RAIL_H, rng.random())  # handrail


def verschlag():
    """The OG north doors without their balcony (Bauantrag refused): in each reveal a parapet like the balcony's outer
    side, from the floor to the OG windows' sill, half of it open for more light (2026-12-28): eight wide
    cut-outs, the slim boards between them still baluster-shaped, the two at the reveal `end` wide. It stays behind the facade, so the shutters close in front of it."""
    P, rng = lambda u, d, z: (u, D_OUT - 0.085 + d, z), random.Random(2025)
    n, end = 8, 0.066                                        # cut-outs per door, width of the boards at the reveal
    for a, b in OG_NORTH_DOORS:
        u0, u1 = a + 0.005, b - 0.005
        railing("OG", "OG_Verschlag", P, u0, u1, Z_OG + 0.02, OG_SILL - RAIL_H, over=0.0, rng=rng, cut=0.4, slot=0.032,
                rim=0.0, joints=[u0 + end + (u1 - u0 - 2 * end) * j / (n - 1) for j in range(n)])


def verschlag_glas():
    """The other variant of verschlag() (VARIANTS): in the same reveals and to the same height one pane of laminated safety
    glass, held in a slim steel channel at each side, a steel cap on its free top edge. No random draw."""
    P, z0 = lambda u, d, z: (u, D_OUT - 0.085 + d, z), Z_OG + 0.02
    for a, b in OG_NORTH_DOORS:
        B = lambda m, u0, u1, t, za, zb: lbox("OG", "OG_Verschlag_Glas", m, P, u0, u1, -t, t, za, zb, 0.5)
        u0, u1 = a + 0.005, b - 0.005
        B("Stahl", u0, u0 + 0.03, 0.02, z0, OG_SILL - 0.02)
        B("Stahl", u1 - 0.03, u1, 0.02, z0, OG_SILL - 0.02)
        B("Stahl", u0, u1, 0.02, OG_SILL - 0.02, OG_SILL)
        B("Glas", u0 + 0.015, u1 - 0.015, 0.00875, z0 + 0.03, OG_SILL - 0.01)      # its edges in the steel


def balcony(name, x0, x1, y0, y1, ztop, sides):
    """After balcony_structure.png: railing() on the open sides, heavy edge beam over the slab
    with the joist heads showing underneath, spruce underside."""
    c, M = "Balkone", "Laerche"
    box(c, name, "Putz", x0, x1, y0, y1, ztop - 0.25, ztop)
    edge = {"N": ("x", x0, x1, lambda u, d, z: (u, y1 + d, z)),
            "S": ("x", x0, x1, lambda u, d, z: (u, y0 - d, z)),
            "E": ("y", y0, y1, lambda u, d, z: (x1 + d, u, z)),
            "W": ("y", y0, y1, lambda u, d, z: (x0 - d, u, z))}
    corner = {"N": "WE", "S": "WE", "E": "SN", "W": "SN"}   # side met at u0 / at u1
    zr0 = ztop - 0.02                                        # boards stand on the edge beam
    zr1 = ztop + 0.95 - RAIL_H                               # handrail on top
    for s in sides:
        ax, u0, u1, P = edge[s]
        lo, hi = corner[s]
        e0, e1 = (0.07 if lo in sides else 0), (0.07 if hi in sides else 0)
        u0e, u1e = u0 - e0, u1 + e1
        lbox(c, name, M, P, u0e, u1e, 0.0, 0.07, ztop - 0.27, zr0)              # edge beam
        railing(c, name, P, u0e, u1e, zr0, zr1)
    box(c, name, "FichteX", x0, x1, y0, y1, ztop - 0.27, ztop - 0.25)
    zj = (ztop - 0.41, ztop - 0.27)
    if "E" in sides and "W" not in sides:            # east balcony: joists run east-west
        n = int((y1 - y0) / 1.1)
        for k in range(n + 1):
            y = y0 + 0.1 + (y1 - y0 - 0.2) * k / n
            box(c, name, "FichteX", x0, x1 + 0.12, y - 0.06, y + 0.06, *zj)
    else:                                             # north / south: joists run north-south
        n = int((x1 - x0) / 1.1)
        ya, yb = (y0, y1 + 0.12) if "N" in sides else (y0 - 0.12, y1)
        for k in range(n + 1):
            x = x0 + 0.1 + (x1 - x0 - 0.2) * k / n
            box(c, name, "FichteY", x - 0.06, x + 0.06, ya, yb, *zj)


OUTSIDE_LIGHTS = []   # (x, y, z) filament centre of every wall lamp: the viewer lights them at dusk


def lamp(x, y, z, nx, ny, c="Umgebung", o="Aussenleuchten"):
    """Gooseneck wall lamp after outdoor_lamp.jpeg: black arm, flat enamel shade (white
    inside), clear bulb with a warm filament; one of the OUTSIDE_LIGHTS (lit at dusk)."""
    sx, sy = -ny, nx
    W = lambda n, s, h: (x + nx * n + sx * s, y + ny * n + sy * s, z + h)
    OUTSIDE_LIGHTS.append(W(0.38, 0, -0.085))
    ring = lambda n, h, r, k=16: [W(n + r * math.cos(2 * math.pi * i / k), r * math.sin(2 * math.pi * i / k), h)
                                  for i in range(k)]

    def loft(rings, mat, cap=True):
        v = [p for r in rings for p in r]
        k = len(rings[0])
        f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j)
             for i in range(len(rings) - 1) for j in range(k)]
        if cap:
            f += [list(range(k))[::-1], list(range((len(rings) - 1) * k, len(rings) * k))]
        add(c, o, mat, v, f)

    # rosette: disc on the wall (axis = wall normal)
    disc = lambda n: [W(n, 0.05 * math.cos(2 * math.pi * i / 16), 0.05 * math.sin(2 * math.pi * i / 16))
                      for i in range(16)]
    loft([disc(0.0), disc(0.03)], "Eisen")
    # arm: horizontal, quarter bend up, straight up, half bend over, down into the shade
    path = [(0.03, 0.0), (0.10, 0.0)]
    path += [(0.10 + 0.12 * math.sin(math.pi / 2 * i / 8), 0.12 - 0.12 * math.cos(math.pi / 2 * i / 8))
             for i in range(1, 9)]
    path += [(0.22, 0.20)]
    path += [(0.30 - 0.08 * math.cos(math.pi * i / 12), 0.20 + 0.08 * math.sin(math.pi * i / 12))
             for i in range(1, 13)]
    path += [(0.38, 0.06)]
    rings = []
    for i, (n, h) in enumerate(path):
        pa, pb = path[max(i - 1, 0)], path[min(i + 1, len(path) - 1)]
        tn, th = pb[0] - pa[0], pb[1] - pa[1]
        ln = math.hypot(tn, th)
        nn, nh = -th / ln, tn / ln                      # normal in the (n, h) plane
        r = 0.012
        rings.append([W(n + r * math.cos(2 * math.pi * j / 10) * nn, r * math.sin(2 * math.pi * j / 10),
                        h + r * math.cos(2 * math.pi * j / 10) * nh) for j in range(10)])
    loft(rings, "Eisen")
    loft([ring(0.38, 0.06, 0.05), ring(0.38, 0.02, 0.06)], "Eisen")
    loft([ring(0.38, 0.02, 0.06, 32), ring(0.38, -0.03, 0.18, 32)], "Eisen", cap=False)
    loft([ring(0.38, 0.016, 0.055, 32), ring(0.38, -0.034, 0.175, 32)], "Emaille", cap=False)
    bulb = [ring(0.38, -0.02 - 0.075 * (1 - math.cos(math.pi * i / 8)), 0.05 * math.sin(math.pi * i / 8) + 0.001, 12)
            for i in range(9)]
    loft(bulb, "Glas")
    loft([ring(0.38, -0.06, 0.006, 6), ring(0.38, -0.11, 0.006, 6)], "Gluehfaden")


WANDLAMPE_H = 1.70          # Wandlampe (#19): its wall outlet (rosette centre) above the floor
NACHTLAMPE_H = 0.95         # the same for the two bedside lamps on the Schlafzimmer's low wall (1.20 high)
WANDLAMPE_SPIEGEL_H = 2.10  # the same for every lamp over a mirror: above the OG WC's (top 2.05), under the 2.20 ceiling
WALL_LIGHTS = []            # (x, y, z) light of every Wandlampe: the viewer lights them at dusk; 50 cm out from
                            # the wall at the bulb's height, so its light doesn't burn a spot into the plaster (the shade glows itself)


def wandlampe(coll, wx, wy, fx, fy, z):
    """Wall lamp after input/2026-11-13 input/wandlampe.png (#19): a brass rosette on the wall, the
    gooseneck arm (out, a quarter bend up, an arch over) down into a stepped brass gallery with three
    set screws, holding an opal-glass bell (maker: Ø 16, 11 high, reaching 21 from the wall). Rosette
    centre on the wall point (wx, wy) at height z, facing (fx, fy); object <coll>_Wandlampen; its
    light goes to WALL_LIGHTS. One fixed rnd for all parts, no random draws."""
    o, r, ax = coll + "_Wandlampen", 0.5, 0.13            # ax: the shade's axis, 13 out from the wall
    M = at_wall(wx, wy, fx, fy)
    W = lambda n, s, h: (*M(s, n), z + h)                        # n out of the wall, s along it, h up
    SMOOTH.add(o)
    WALL_LIGHTS.append(W(0.50, 0, -0.05))
    turned(coll, o, "Messing", W(0.0005, 0, 0), W(0.022, 0, 0),                     # rosette
           [(0.042, 0), (0.042, 0.25), (0.036, 0.35), (0.034, 0.55), (0.025, 0.7), (0.015, 0.85), (0.011, 1)], 24, r)
    turned(coll, o, "Messing", W(0.02, 0, 0), W(0.036, 0, 0), [(0.010, 0), (0.010, 0.5), (0.007, 0.7), (0.006, 1)], 12, r)
    # arm: tube 1 cm across along a path in the (n, h) plane
    path = [(0.03, 0.0)] + [(0.045 + 0.05 * math.sin(math.pi / 2 * i / 8), 0.05 - 0.05 * math.cos(math.pi / 2 * i / 8))
                            for i in range(9)]
    path += [(0.1125 - 0.0175 * math.cos(math.pi * i / 12), 0.0625 + 0.0175 * math.sin(math.pi * i / 12)) for i in range(13)]
    path += [(ax, 0.03)]
    k, rings = 10, []
    for i, (n, h) in enumerate(path):
        (na, ha), (nb, hb) = path[max(i - 1, 0)], path[min(i + 1, len(path) - 1)]
        ln = math.hypot(nb - na, hb - ha)
        nn, nh = -(hb - ha) / ln, (nb - na) / ln
        rings.append([W(n + 0.005 * math.cos(2 * math.pi * j / k) * nn, 0.005 * math.sin(2 * math.pi * j / k),
                        h + 0.005 * math.cos(2 * math.pi * j / k) * nh) for j in range(k)])
    v = [p for ring in rings for p in ring]
    f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j)
         for i in range(len(rings) - 1) for j in range(k)]
    add(coll, o, "Messing", v, f + [list(range(k))[::-1], list(range(len(v) - k, len(v)))], r)
    # gallery: stepped cap, its lip round the shade's neck, three set screws
    G = [(0.004, 0.034), (0.010, 0.032), (0.014, 0.028), (0.016, 0.024), (0.019, 0.021), (0.019, 0.016), (0.022, 0.014),
         (0.022, 0.008), (0.025, 0.006), (0.026, 0.0), (0.030, -0.002), (0.034, -0.004), (0.034, -0.012)]
    turned(coll, o, "Messing", W(ax, 0, 0.034), W(ax, 0, -0.012), [(rr, (0.034 - h) / 0.046) for rr, h in G], 24, r)
    for a in (90, 210, 330):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        turned(coll, o, "Messing", W(ax + 0.033 * c, 0.033 * s, -0.008), W(ax + 0.043 * c, 0.043 * s, -0.008),
               [(0.0025, 0), (0.0025, 0.6), (0.004, 0.6), (0.004, 1)], 8, r)
    # shade: opal bell, 3 mm glass, from the gallery down to the rim (Ø 16)
    out = [(0.032, -0.010), (0.036, -0.016), (0.042, -0.024), (0.047, -0.034), (0.050, -0.046), (0.0525, -0.060),
           (0.055, -0.072), (0.059, -0.084), (0.065, -0.096), (0.072, -0.108), (0.077, -0.116), (0.080, -0.120)]
    prof, k = out + [(rr - 0.003, h) for rr, h in out[::-1]], 24
    m = len(prof)
    v = [W(ax + rr * math.cos(2 * math.pi * i / k), rr * math.sin(2 * math.pi * i / k), h) for rr, h in prof for i in range(k)]
    add(coll, o, "Opalglas", v, [(j * k + i, j * k + (i + 1) % k, (j + 1) % m * k + (i + 1) % k, (j + 1) % m * k + i)
                                 for j in range(m) for i in range(k)], r)


# the OG's Wandlampen at WANDLAMPE_H (#19; or at a 5th entry): (wall point x, y, facing), each centred in the free wall span the
# request names, two in one span at its thirds ("vorne" = east). Over the mirrors: build_sanitary(), gaestebad.py
WANDLAMPEN_OG = [
    ((4.15 + 6.31) / 2, 8.57, 0, -1),                                     # Flur: Yoga .. Jugend door
    (7.20 + 4.20 / 3, 8.57, 0, -1), (7.20 + 2 * 4.20 / 3, 8.57, 0, -1),   # Flur: Jugend .. Bichlach door (11.40 since 2026-11-25), over the stair
    ((11.51 + 14.35) / 2, 6.35, 0, 1),                                    # Flur: Schlafzimmer door .. east end
    (6.05, (8.86 + 12.485) / 2, -1, 0),                                   # Yoga: middle of the wall to the Jugendzimmer
    ((0.31 + 3.88) / 2, 12.485, 0, -1),                                   # Yoga: NW corner .. balcony door
    ((5.074 + 6.05) / 2, 8.86, 0, 1),                                     # Yoga: end of the open door leaf .. SE corner
    ((7.20 + 8.13) / 2, 8.86, 0, 1),                                      # Jugend: door .. east ("front") bunk bed
    (9.08, (10.96 + 12.485) / 2, -1, 0),                                  # Jugend: that bunk bed .. north wall
    ((12.28 + 14.575) / 2, 8.86, 0, 1),                                   # Bichlach: door .. east wall, over the sofa
    ((10.95 + 12.91) / 2, 12.485, 0, -1),                                 # Bichlach: between the two north balcony doors
    ((10.70 + 12.84) / 2, 0.40, 0, 1),                                    # Schlafzimmer: balcony door .. window
    (14.35, (2.67 + 4.15) / 2, -1, 0),                                    # Schlafzimmer: between the east balcony doors
    (10.07, (3.84 + 5.266) / 2, 1, 0),                                    # Schlafzimmer: WC corner (Kaminofen) .. open leaf's end
    (9.26, 3.98, 0, 1),                                                   # WC: over the cistern
    *[(5.59 + 0.75 * (k + 0.5), 2.79, 0, 1, waschkueche.LAMPE_H) for k in range(4)],   # Waschküche: over the table
                                                                          # (full width), under the glazing (#30)
    (8.59, waschkueche.BY, -1, 0, WANDLAMPE_SPIEGEL_H),                   # Waschküche: over the basin's mirror (#29)
    (5.44, (3.37 + 6.06) / 2, -1, 0),                                     # Saschi: nightstand .. Flur wall
]


# the EG's Wandlampen (#22), as agreed on input/2026-11-14 input/lampen_eg_v1.svg (its numbers): (wall point x, y,
# facing, height); 11, 12 on the Essen's west wall went with the default layout (#34). The Ofen bed's: ofen.py


def _mid(a, b):
    return (a + b) / 2


def _third(a, b, k):
    return a + (b - a) * k / 3


# The Tafel (#156) on the Bibliothek's south wall, opposite the desk: outer 2.50 x 1.35 (the user, 2026-12-03: 15 cm
# lower, 15 cm less high), 10 cm east of the Werkstattofen's top plate (x 10.045), 26.7 cm west of the Bürotür's casing
# (x 12.917); 4 Wandlampen evenly over it (each centred on its quarter), at the mirrors' height
TAFEL_X = (10.15, 12.65)
TAFEL_Z = (0.65, 2.00)
TAFEL_FRAME = 0.03
TAFEL_LAMPEN = [TAFEL_X[0] + (TAFEL_X[1] - TAFEL_X[0]) * (k + 0.5) / 4 for k in range(4)]

WANDLAMPEN_EG = [
    (_mid(13.324, 13.825), 6.349, 0, 1, WANDLAMPE_H),        # 1 Windfang: open Windfang leaf .. front door's leaf (film)
    (_mid(14.145, 14.575), 8.576, 0, -1, WANDLAMPE_H),       # 2 Windfang: Bürotür's architrave .. NE corner
    (_mid(12.546, 14.351), 5.849, 0, -1, WANDLAMPE_H),       # 3 Stube: the open door leaf .. east wall
    (14.351, _mid(0.415, 1.254), -1, 0, WANDLAMPE_H),        # 4 Stube: SE corner, the east pier between the windows
    (9.056, 4.64 - (4.64 - 2.938) / 3, 1, 0, WANDLAMPE_H), # 5 Stube: over the bench, 1/3 from the Ofen to the wall's end
    (_mid(4.73, 6.618), 0.415, 0, 1, WANDLAMPE_H),           # 10 Essen: window .. terrace door
    # the Küche U (#66, input/2026-12-01 input/kueche_u_v2.svg; 7, 8 and 14 gone): on the drywall the western 3 of 4
    # evenly over the Nordzeile, the third over the sink (2026-12-30: with it from the Flur wall), 2 on the Heizraum wall
    # (the terrace wall .. the hood .. the drywall); on the terrace wall one west of the window (east of it the Wamsler's flue)
    *[(TROCKENWAND[0] + (kueche.NORD_END - TROCKENWAND[0]) * (k + 0.5) / 4, TROCKENWAND[2], 0, -1, WANDLAMPE_H)
      for k in range(3)],
    (kueche.KUECHE_AT[0], _mid(0.415, kueche.WK[0]), 1, 0, WANDLAMPE_H),   # one each side of the hood (the user,
    (kueche.KUECHE_AT[0], _mid(kueche.WK[1], TROCKENWAND[2]), 1, 0, WANDLAMPE_H),   # 2027-01-02; before, two)
    (kueche.FENSTER[0] - 0.221, 0.415, 0, 1, WANDLAMPE_H),
    (8.557, _mid(2.938, kueche.YH), -1, 0, WANDLAMPE_H),     # Stube wall: the passage .. the Hochschränke (2027-01-01, clear
    # of the fridge's door; #131: the other two gone)
    (_mid(11.19, 12.25), 8.576, 0, -1, WANDLAMPE_H),         # 15 Flur: stair's foot .. Windfangtür
    (_mid(5.405, 7.263), 8.576, 0, -1, WANDLAMPE_H),         # 16 Flur: Oma & Opa door .. Bibliothek door
    (_mid(2.657, 4.336), 8.576, 0, -1, WANDLAMPE_H),         # 17 Flur: back Windfang .. Oma & Opa door
    (_third(2.657, 6.03, 1), 6.349, 0, 1, garderobe.LAMPE_H),  # 18, 19 Flur: back Windfang's wall .. Küche door,
    (_third(2.657, 6.03, 2), 6.349, 0, 1, garderobe.LAMPE_H),  # over the Garderobe's hat shelf (#61)
    (_mid(7.03, 9.54), 6.349, 0, 1, WANDLAMPE_H),            # 20 Flur: Küche door .. the Ofen's back door
    *[(x, 8.876, 0, 1, WANDLAMPE_SPIEGEL_H) for x in TAFEL_LAMPEN],   # Bibliothek (#156): 4 over the Tafel (21, 22 gone)
    (_mid(8.352, 9.051), 8.876, 0, 1, WANDLAMPE_H),          # 23 Bibliothek: left of the door to the Flur
    (6.174, _third(8.876, 11.918, 1), 1, 0, WANDLAMPE_H),      # 24, 25 Bibliothek: west wall .. the vitrine
    (6.174, _third(8.876, 11.918, 2), 1, 0, WANDLAMPE_H),
    (_mid(7.852, 9.051), 12.473, 0, -1, WANDLAMPE_H),        # 26 Bibliothek: north window .. fireplace stub
    (2.657, _mid(8.876, 9.856), 1, 0, WANDLAMPE_H),          # 27 Oma & Opa: the stub right of the door
    (_mid(2.657, 3.866), 12.473, 0, -1, WANDLAMPE_H),        # 28 Oma & Opa: the stub .. balcony door
    (bad.BAD_AT[0] + bad.TX, 8.656, 0, 1, WANDLAMPE_H),    # 30 WC Großeltern: over the cistern (#66: the toilet east;
                                                           # 29 gone with the basin, its lamps: code/bad.py)
    (0.31, gaeste_wc.BM, 1, 0, WANDLAMPE_SPIEGEL_H),       # 32 Duschbad (#61): over the mirror (33, 34: gone)
    (gaeste_wc.TX, 5.475, 0, 1, WANDLAMPE_H),              # 35 Duschbad: over the cistern
    (0.31, _mid(gaeste_wc.YF, 7.408), 1, 0, WANDLAMPE_H),    # 36 back hall: north wall .. back door
    (ANNEX_XM, ANNEX[2] + 0.20, 0, 1, WANDLAMPE_H),        # Heizung (#87): middle of the south wall
    (ANNEX_XM, ANNEX[3] - 0.20, 0, -1, WANDLAMPE_H),       # Elektroraum (#87): middle of the north wall
]


BORDUERE_Z, BORDUERE_P = 2.262, 0.075         # the red line's lower edge (over every lintel and the Wamsler's flue); the pattern's pitch
BORDUERE = [                                 # its runs: axis, the wall's face, from, to, the side it is seen from (+1 | -1)
    ("x", 0.415, 2.772, 8.557, 1), ("y", 2.772, 0.415, 3.64, 1), ("x", 3.64, 2.772, 5.49, -1),          # Küche / Essen: terrace,
    ("y", 5.49, 3.64, 5.849, 1), ("x", 5.849, 5.49, 7.242, -1), ("y", 8.557, 0.415, 5.187, -1),         # Heizraum, Speis, Flur, Stube wall
    ("x", 0.415, 9.056, 14.351, 1), ("y", 14.351, 0.415, 5.849, -1), ("x", 5.849, 9.056, 14.351, -1),   # Stube
    ("y", 9.056, 0.415, 5.849, 1)]


def borduere(c="EG"):
    """The stencilled border under the ceiling of Küche / Essen and Stube after input/2027-01-01 input/borduere.jpg (the
    user): a red line, over it a red arc under every dot, then trefoils and dots, here in the house's blue (Laden,
    RAL 5014) for the photo's green. Paint: flat, 2 mm off the plaster, one Part per run and colour, no draws of rnd."""
    o, circle = c + "_Borduere", lambda u, z, r, a, b, n: [(u + r * math.cos(math.radians(a + (b - a) * i / n)),
                                                            z + r * math.sin(math.radians(a + (b - a) * i / n))) for i in range(n + 1)]
    # in pitches, the line's lower edge at 0, a dot at 0, a trefoil at 0.5 (counter-clockwise)
    trefoil = [(0.26, 0.72)] + [(0.74, 0.72)] + circle(0.655, 0.86, 0.13, -40, 100, 4) + circle(0.5, 1.03, 0.13, -20, 200, 6) \
        + circle(0.345, 0.86, 0.13, 80, 220, 4)
    dot = circle(0.0, 0.81, 0.08, 0, 315, 7)
    arc = [(-0.15, 0.36), (-0.07, 0.395), (0.02, 0.40), (0.10, 0.375), (0.15, 0.33), (0.11, 0.42), (0.02, 0.455), (-0.08, 0.435)]
    for ax, face, a, b, s in BORDUERE:
        n = round((b - a) / BORDUERE_P)
        p, t, P = (b - a) / n, face + s * 0.002, frame(ax)
        line = [(0.0, 0.0), (n, 0.0), (n, 0.14), (0.0, 0.14)]
        for mat, shapes in (("Ochsenblut", [line] + [[(k + u, z) for u, z in arc] for k in range(1, n)]),
                            ("Laden", [[(k + u, z) for u, z in q] for k in range(n) for q in ([dot] if k else []) + [trefoil]])):
            v, f = [], []
            for q in shapes:
                i = list(range(len(v), len(v) + len(q)))
                f.append(i if (s > 0) == (ax == "y") else i[::-1])
                v += [P(a + u * p, t, BORDUERE_Z + z * BORDUERE_P) for u, z in q]
            add(c, o, mat, v, f, 0.5)
    SMOOTH.add(o)                                                                # paint: no ink lines


def build_wandlampen():
    for wx, wy, fx, fy, *h in WANDLAMPEN_OG:
        wandlampe("OG", wx, wy, fx, fy, Z_OG + (h[0] if h else WANDLAMPE_H))
    for wx, wy, fx, fy, h in WANDLAMPEN_EG:
        wandlampe("EG", wx, wy, fx, fy, h)


def wandlampen_der(lampen, coll, origin, rect):
    """The Wandlampen of a house list (WANDLAMPEN_OG / _EG) that a sub-model page shows (#99), into collection coll
    with the house point origin (x, y) at the page's (0, 0), at the heights of the list (the page's floor is z 0).
    rect (x0, x1, y0, y1) keeps the lamps whose spot 5 cm off the wall lies inside."""
    for wx, wy, fx, fy, *h in lampen:
        if rect[0] < wx + 0.05 * fx < rect[1] and rect[2] < wy + 0.05 * fy < rect[3]:
            wandlampe(coll, wx - origin[0], wy - origin[1], fx, fy, h[0] if h else WANDLAMPE_H)


BED_WEST = (-0.70, -0.025, 8.7, 12.8)   # the soil bed north of the back door (x0, x1, y0, y1)
STRIP = 0.25              # width of the pebble strip along the walls
PAVING_W = 4.0            # width of the east paving (the entrance)
SOUTH_TERRACE_DRAWS = (1, 220)   # what the refused south terrace drew: its joint bed, its slabs


def build_terrace():
    """After terrasse_and_outside_lamps.jpeg: granite slabs of mixed size in rows along the east
    wall (the entrance), a pebble strip against the south and east wall, soil beds for the bushes
    (garden.py plants them). The south terrace was refused (Bauantrag): gravel()."""
    c = "Umgebung"
    tw, tx = PAVING_W, ANNEX[1]                              # east width, west end of the south pebbles
    bed_e = (W_OUT, W_OUT + STRIP + 0.6, 7.9, 12.8)          # east, north of the entrance
    door = (6.3, 7.7)                                        # threshold in front of the entrance
    restream(random.getstate(), SOUTH_TERRACE_DRAWS[0])
    r = random.random()                                      # the joint bed: beside the gravel strip and under the threshold
    box(c, "Terrasse", "Fuge", W_OUT + STRIP, W_OUT + tw, 0, D_OUT, -0.10, -0.025, r)
    box(c, "Terrasse", "Fuge", W_OUT, W_OUT + STRIP, door[0], door[1], -0.10, -0.025, r)
    rows = [0.6, 0.45, 0.6, 0.5, 0.6, 0.45, 0.55, 0.6]

    def slabs(r0, r1, l0, l1):
        """Rows across x (r0 -> r1), slabs of random length along y (l)."""
        r, i = r0, 0
        step = 1 if r1 > r0 else -1
        while (r1 - r) * step > 0.05:
            d = min(rows[i % len(rows)], abs(r1 - r))
            ra, rb = sorted((r, r + step * d))
            l = l0
            while l1 - l > 0.05:
                ln = random.uniform(0.55, 1.05)
                if l1 - (l + ln) < 0.3:
                    ln = l1 - l
                la, lb, l, g = l, l + ln, l + ln, 0.006
                box(c, "Terrasse", "Granit", ra + g, rb - g, la + g, lb - g, -0.05, -0.01)
            r += step * d
            i += 1

    restream(random.getstate(), SOUTH_TERRACE_DRAWS[1])
    slabs(W_OUT + STRIP, bed_e[1], 0, bed_e[2])                  # first row stops at the bed
    slabs(bed_e[1], W_OUT + tw, 0, D_OUT)
    box(c, "Terrasse", "Granit", W_OUT, W_OUT + STRIP, door[0], door[1], -0.05, -0.01)
    # pebble strip (gravel bed + pebbles)
    strips = [(tx, W_OUT + STRIP, -STRIP, 0), (W_OUT, W_OUT + STRIP, 0, door[0]),
              (W_OUT, W_OUT + STRIP, door[1], bed_e[2])]
    for x0, x1, y0, y1 in strips:
        random.random()                                      # its own shade once: all gravel is equally light
        box(c, "Kiesstreifen", "Kies", x0, x1, y0, y1, -0.10, -0.035, 0.5)
        n = int((x1 - x0) * (y1 - y0) * 260)
        for _ in range(n):
            pebble(random.uniform(x0 + 0.02, x1 - 0.02), random.uniform(y0 + 0.02, y1 - 0.02))
    for name, (x0, x1, y0, y1) in (("Beet_Ost", bed_e), ("Beet_West", BED_WEST)):
        box(c, name, "Erde", x0, x1, y0, y1, -0.10, -0.02)          # brown soil, above the joint base


def gravel(name, u0, u1, t0, t1, out, rng, ax="x", flush=False):
    """Gravel at a wall that runs along ax (u along it, t across), in place of a refused terrace or balcony and along the
    back: the Kiesfläche Kies_<name> over the rectangle, against the wall on one side (out: -1 / +1 = it runs away
    from the wall to the south, west / north), and round its three free sides the Kiessaum_<name>, a ragged edge a
    little lower that the grass grows through, with stray stones ever thinner into the lawn. flush: a straight end at u1,
    nothing beyond it."""
    c, top = "Umgebung", -0.035
    P = (lambda u, t: (u, t)) if ax == "x" else (lambda u, t: (t, u))
    (x0, y0), (x1, y1) = P(u0, t0), P(u1, t1)
    box(c, "Kies_" + name, "Kies", x0, x1, y0, y1, -0.10, top, 0.5)
    tw, tf = (t1, t0) if out < 0 else (t0, t1)                # the wall's end, the free end
    la, lb = abs(tf - tw), u1 - u0
    knots = [rng.uniform(0.10, 0.85) for _ in range(int((2 * la + lb) / 0.45) + 2)]   # the edge's reach, every 45 cm

    def reach(l):                                             # at length l along the three free sides, smooth
        k, t = divmod(l / 0.45, 1)
        t = (1 - math.cos(math.pi * t)) / 2
        return knots[int(k)] * (1 - t) + knots[int(k) + 1] * t + rng.uniform(-0.04, 0.04)
    steps = lambda n, L: [L * (k + 0.5) / n for k in range(n)]
    na, nb = round(la / 0.10), round(lb / 0.10)
    pts = [(u0, tw)] + [(u0 - reach(l), tw + out * l) for l in steps(na, la)]
    pts += [(u0 + l, tf + out * reach(la + l)) for l in steps(nb, lb)]
    pts += [(u1, pts[-1][1])] if flush else [(u1 + reach(la + lb + l), tf - out * l) for l in steps(na, la)]
    pts += [(u1, tw)]
    xy_prism(c, "Kiessaum_" + name, "Kies", [P(*q) for q in pts], -0.10, top - 0.007, 0.5)
    fade = 1.1                                                # how far stray stones lie from the Kiesfläche
    for _ in range(int((lb + 2 * fade) * (la + fade) * 15)):
        u, d = rng.uniform(u0 - fade, u1 + fade), rng.uniform(0.02, la + fade)
        off = max(u0 - u, u - u1, d - la, 0.0)       # distance from the Kiesfläche
        if rng.random() > off / fade and not (flush and u > u1 - 0.05):
            pebble(*P(u, tw + out * d), rng)


def build_path(rng):
    """The paved path from the back door (west) straight away from the house, 20 m to the edge of the meadow: granite
    slabs in rows across it, one or two per row, on a joint bed over the gravel."""
    c, o, g = "Umgebung", "Weg", 0.006
    x0, x1, y0, y1 = GROUND[0] + 0.02, -0.025, 7.29, 8.49       # the door is 7.408 .. 8.377
    box(c, o, "Fuge", x0, x1, y0, y1, -0.10, -0.025, 0.5)
    x = x1
    while x > x0 + 1e-6:
        d = rng.choice((0.45, 0.5, 0.55, 0.6))
        if x - d - x0 < 0.4:                                  # no sliver at the end
            d = x - x0
        cuts = [y0, y1] if rng.random() < 0.25 else [y0, rng.uniform(y0 + 0.4, y1 - 0.4), y1]
        for a, b in zip(cuts, cuts[1:]):
            box(c, o, "Granit", x - d + g, x - g, a + g, b - g, -0.05, -0.01, rng.random())
        x -= d


def pebble(x, y, rng=random):
    r = rng.uniform(0.018, 0.035)
    sx, sy, sz = r * rng.uniform(1.0, 1.5), r * rng.uniform(0.8, 1.1), r * rng.uniform(0.45, 0.65)
    a = rng.uniform(0, math.pi)
    ca, sa = math.cos(a), math.sin(a)
    v = []
    for i in range(5):                                        # 5 latitude rings x 8
        th = math.pi * (i + 0.5) / 5
        for j in range(8):
            ph = 2 * math.pi * j / 8
            px, py, pz = sx * math.sin(th) * math.cos(ph), sy * math.sin(th) * math.sin(ph), sz * math.cos(th)
            v.append((x + px * ca - py * sa, y + px * sa + py * ca, -0.035 + pz * 0.8))
    f = [(i * 8 + j, i * 8 + (j + 1) % 8, (i + 1) * 8 + (j + 1) % 8, (i + 1) * 8 + j)
         for i in range(4) for j in range(8)]
    f += [list(range(8))[::-1], list(range(32, 40))]
    add("Umgebung", "Kiesel", "Kiesel", v, f, None if rng is random else rng.random())


OG_SILL = 3.62             # the sill of the OG windows with shutters
OG_NORTH_DOORS = [(3.88, 4.78), (6.97, 7.87), (10.03, 10.95), (12.91, 13.80)]   # french doors (x), each with a verschlag() / verschlag_glas()


def build_outside():
    restream(random.getstate(), 169)                         # the refused north balcony of the OG
    balcony("Balkon_OG_Ost", W_OUT, 16.085, 0.95, 11.75, Z_OG, "NES")
    balcony("Balkon_OG_Sued", 9.00, 12.93, -1.10, 0, Z_OG, "SEW")
    restream(random.getstate(), 81)                          # the refused one under it
    build_terrace()
    for x in (5.55, 8.85, 14.3):                             # south wall
        lamp(x, 0.0, 1.95, 0, -1)
    for y in (0.7, 5.7, 9.3):                                # east terrace wall
        lamp(W_OUT, y, 1.95, 1, 0)
    for y in (7.05, 8.73):                                   # either side of the back door (west)
        lamp(-0.025, y, 1.95, -1, 0)
    c = "Umgebung"
    build_annex()
    box(c, "Gelaende", "Wiese", -20, 35, -25, 35, -0.30, -0.05)
    verschlag()
    verschlag_glas()
    x1 = W_OUT + PAVING_W                                    # the south gravel ends with the paving before the entrance
    gravel("Sued", ANNEX[1], x1, -2.6, -STRIP, -1, random.Random(2026), flush=True)
    box(c, "Kies_Sued", "Kies", W_OUT + STRIP, x1, -STRIP, 0, -0.10, -0.035, 0.5)   # up to the paving, beside the pebble strip
    rng = random.Random(2026)
    for _ in range(6177):                                    # what the shorter south gravel drew: the others keep their edge
        rng.random()
    gravel("Nord", 0.17, 5.86, D_OUT, 14.08, 1, rng)
    gravel("West", ANNEX[2] - 0.025, BED_WEST[2], -1.225, -0.025, -1, rng, "y")   # the back: SW corner to the bed
    build_path(random.Random(2027))
    st = random.getstate()
    for y in (3.075, 4.725):                                 # either side of the annex's door (west)
        lamp(-0.025, y, 1.95, -1, 0)
    restream(st, 0)                                          # they came later: no draw of the house's stream
    SMOOTH.update({"Kiesel", "Aussenleuchten"})


def build_annex():
    """Elektroraum (north) and Heizung (south) in the SW corner, after the plan of 2026-10-19 but
    flush with the main house's west wall (the wider one was refused, 2026-12-25): timber-framed
    walls (plan: wood hatching, 0.20 m) clad with vertical larch boards, flat roof with an overhang
    to the south only (top from the elevations; object Dach_Anbau), plank door in the west wall,
    panel door from the Elektroraum to the Heizung."""
    c, o, M, T, t = "EG", "EG_Anbau", "Laerche", 0.025, 0.20
    x0, x1, y0, y1 = ANNEX
    st = random.getstate()
    zr, ym = ANNEX_TOP - 0.15, 2.59                         # roof underside, partition (south face)
    door, dh, fw = (3.50, 4.30), 2.10, 0.07                 # outside door (west wall)
    box(c, o, "Decke", x0, x1, y0, y1, -0.30, 0.0)          # floor slab
    box(c, o, "Putz", x0, x0 + t, y0, door[0], 0, zr)       # west wall with door
    box(c, o, "Putz", x0, x0 + t, door[1], y1, 0, zr)
    box(c, o, "Putz", x0, x0 + t, door[0], door[1], dh, zr)
    box(c, o, "Putz", x0 + t, x1, y0, y0 + t, 0, zr)        # south
    box(c, o, "Putz", x0 + t, x1, y1 - t, y1, 0, zr)        # north (against the WC wall)
    box(c, o, "Putz", x1 - t, x1, y0 + t, y1 - t, 0, zr)    # east, against the house
    da, db = x0 + 0.50, x0 + 1.30                           # partition with door
    box(c, o, "Putz", x0 + t, da, ym, ym + t, 0, zr)
    box(c, o, "Putz", db, x1 - t, ym, ym + t, 0, zr)
    box(c, o, "Putz", da, db, ym, ym + t, DOOR_H, zr)
    panel_door(c, "x", da, db, ym, ym + t, 0, DOOR_H, -1, "b")
    # boards outside: west (round the SW corner, on in the plane of the main cladding), south
    PY, PX = frame("y"), frame("x")
    boards(c, o, M, PY, y0 - T, y1, const(0.02), const(zr), x0 - T, x0, 0.17,
           holes=[(door[0] - fw, door[1] + fw, const(0.0), const(dh + fw), False)])
    boards(c, o, M, PX, x0, x1, const(0.02), const(zr), y0 - T, y0, 0.17)
    # plank door: trim in the board layer, leaf in the wall
    r = random.random()
    for ua, ub in ((door[0] - fw, door[0]), (door[1], door[1] + fw)):
        lbox(c, o, M, PY, ua, ub, x0 - T - 0.02, x0, 0.0, dh + fw, r)
    lbox(c, o, M, PY, door[0], door[1], x0 - T - 0.02, x0, dh, dh + fw, r)
    first = n_parts(c, o)
    boards(c, o, "Tuer", PY, door[0] + 0.004, door[1] - 0.004, const(0.01), const(dh - 0.004),
           x0 + 0.02, x0 + 0.06, 0.13)
    lbox(c, o, "Eisen", PY, door[0] + 0.08, door[0] + 0.12, x0 + 0.005, x0 + 0.02, 1.0, 1.15)
    openable(c, o, first, PY(door[1] - 0.004, x0 + 0.02, 0), PY(-1, 0, 0), PY(0, -1, 0), "EG_Schuppentuer")   # outwards: small rooms
    # flat roof: against the house on two sides, 3 cm in front of the boards in the west, an overhang in the south
    # (own object in the Dach collection, so "Ohne Dach" / "Nur EG" open the annex too)
    box("Dach", "Dach_Anbau", "Dach", x0 - T - 0.03, x1, y0 - 0.32, y1, zr, ANNEX_TOP)
    restream(st, 91)                                         # what the wider annex drew


# ---------------------------------------------------------------- furniture (plans of 2026-10-19)
# Loose furniture appears in the viewer's last stage "Eingerichtet" (Blueprint.furniture); the
# built-ins (kitchen, sanitary, Ofen) belong to the house. Positions from the plan, snapped
# to the model's wall faces. Built last, so the random shading of everything else stays as it was.
FURNITURE = {"EG_Tisch", "EG_Stuehle", "EG_Tisch_Gross", "EG_Stuehle_Gross", "EG_Moebel", "EG_Vorrat", "OG_Moebel", "EG_Geraete", "EG_Bildschirm_L", "EG_Bildschirm_R",
             "EG_Schreibtisch", "EG_Handrad", "OG_Klappbett", "OG_Klappfuesse",
             "OG_Yogamatten",              # the two mats in the Yoga room (2026-12-30)
             "EG_Spiegel", "OG_Spiegel",   # the mirrors are furnishings: not on the plan sheets (#19)
             "EG_Kleidung", "EG_Schuhregal",   # the Garderobe's coats, the shoe rack and its shoes (#27, #61)
             "EG_Garderobenbank",          # the bench under the Flur's Garderobe (#61)
             "OG_Schreibplatz",            # the small desk and its chair in the Schlafzimmer (#44)
             "EG_Sessel_Buero",            # the two armchairs in front of the Bibliothek's Tafel (2026-12-30)
             "EG_Holzstuhl"}               # the wooden chair at the Büro desk (#127, the office chair of #48 before it)


def _grain(ax):
    return "FichteX" if ax == "x" else "FichteY"


def bed(c, x0, x1, y0, y1, head, z=0.0, n=1):
    """Spruce bed on four legs with a headboard on side head ("N"/"S"/"E"/"W"), n mattresses
    side by side, duvet and pillows."""
    o, ax = c + "_Moebel", "x" if head in "EW" else "y"
    P, G = frame(ax), _grain(ax)
    u0, u1, t0, t1 = (x0, x1, y0, y1) if ax == "x" else (y0, y1, x0, x1)
    s, uh = (1, u0) if head in "WS" else (-1, u1)               # head end, direction to the foot
    uf = u1 if s > 0 else u0
    zf, zm = z + 0.30, z + 0.50                                  # frame top / mattress top
    for ua in (u0 + 0.02, u1 - 0.08):                            # legs, inset from the frame edges
        for ta in (t0 + 0.02, t1 - 0.08):
            lbox(c, o, "FichteZ", P, ua, ua + 0.06, ta, ta + 0.06, z + 0.012, z + 0.12)
    lbox(c, o, G, P, u0, u1, t0, t1, z + 0.12, zf)
    lbox(c, o, G, P, uh - s * 0.005, uh + s * 0.04, t0 - 0.01, t1 + 0.01, z + 0.10, z + 0.90)   # headboard
    ma, mb = uh + s * 0.045, uf - s * 0.03
    w = (t1 - t0 - 0.06 - 0.01 * (n - 1)) / n
    for k in range(n):
        ta = t0 + 0.03 + k * (w + 0.01)
        lbox(c, o, "Leinen", P, ma, mb, ta, ta + w, zf, zm)
        pc = ta + w / 2
        lbox(c, o, "Bettwaesche", P, ma + s * 0.04, ma + s * 0.39, pc - 0.25, pc + 0.25, zm, zm + 0.10)
    lbox(c, o, "Bettwaesche", P, ma + s * 0.45, mb + s * 0.02, t0 + 0.01, t1 - 0.01, zm, zm + 0.06)   # duvet


def nightstand(c, x0, x1, y0, y1, z=0.0):
    o = c + "_Moebel"
    box(c, o, "FichteZ", x0 + 0.01, x1 - 0.01, y0 + 0.01, y1 - 0.01, z + 0.012, z + 0.48)
    box(c, o, "FichteX", x0, x1, y0, y1, z + 0.48, z + 0.50)


def cabinet(c, x0, x1, y0, y1, front, cuts, z=0.0, h=2.0):
    """Wardrobe / cupboard: carcass, doors between the cuts (along the front), handles.
    front = side the doors face ("N"/"S"/"E"/"W")."""
    o, ax = c + "_Moebel", "x" if front in "NS" else "y"
    P = frame(ax)
    t0, t1 = (y0, y1) if ax == "x" else (x0, x1)
    f, s = (t0, 1) if front in "SW" else (t1, -1)               # front plane, direction inwards
    if s > 0:
        t0 += 0.02
    else:
        t1 -= 0.02
    lbox(c, o, "FichteZ", P, cuts[0], cuts[-1], t0, t1, z + 0.012, z + h)
    for a, b in zip(cuts[:-1], cuts[1:]):
        r = random.random()
        lbox(c, o, "FichteZ", P, a + 0.003, b - 0.003, f, f + s * 0.02, z + 0.06, z + h - 0.01, r)
        m = b - 0.06 if (cuts.index(a) % 2 == 0) else a + 0.06
        lbox(c, o, "Metall", P, m - 0.008, m + 0.008, f - s * 0.025, f, z + min(1.0, h / 2), z + min(1.0, h / 2) + 0.20)


def bauernschrank(c, xm, yw, z, ax="x", W=1.80, H=2.05, face=1):
    """Bauernschrank (request 2026-11-25, in the OG Flur where the Waschtisch with its basin, mirror and
    lamps stood): a big old two-door farmhouse wardrobe in reddish old pine like the Waschtisch it replaces,
    centred on xm against a wall along x at yw, facing +y, on floor z. 1.80 wide, 60 deep (request 2026-11-25;
    the Rundgang passes it further north), 2.05 high: a plinth with a moulding, the carcass with corner and
    middle pilasters and rails framing two doors, each with two raised panels (low, high), an iron escutcheon
    with a knob and two strap hinges, a cornice stepping out three times. Into object <c>_Moebel (furniture);
    Innentuer (grain up) for the uprights, Stufe (grain along the front) for the horizontals. Own random stream.
    ax="y" (#61, the Essen's): against a wall along y at x = yw, facing +x, centred on y = xm; W x H its width and
    height (its heights scale with H); face=-1 (#61, Schlafzimmer, Bichlach): facing -y (ax "x") or -x (ax "y")."""
    o, rng = c + "_Moebel", random.Random(25)
    r, rf = rng.random(), rng.random()                                             # carcass, fronts
    q = H / 2.05                                                                    # height scale

    def B(u0, u1, v0, v1, h0, h1, rnd, m="Innentuer"):
        va, vb = sorted((yw + face * v0, yw + face * v1))
        if ax == "x":
            box(c, o, m, xm + u0, xm + u1, va, vb, z + h0 * q, z + h1 * q, rnd)
        else:
            box(c, o, "StufeY" if m == "Stufe" else m, va, vb, xm + u0, xm + u1, z + h0 * q, z + h1 * q, rnd)
    D, hp, hb, hk = 0.60, 0.12, 0.14, 1.90                                         # plinth, body, cornice
    H = 2.05                                                                        # (scaled by q)
    w, f = W / 2, 0.02                                                             # half width, frame depth
    B(-w - 0.02, w + 0.02, 0.0, D + 0.02, 0.012, hp, r, "Stufe")                   # plinth
    B(-w - 0.01, w + 0.01, 0.0, D + 0.01, hp, hb, r, "Stufe")                      # its moulding
    for s in (-1, 1):
        B(*sorted((s * w, s * (w - 0.025))), 0.0, D - f, hb, hk, r)                # sides
        B(*sorted((s * w, s * (w - 0.08))), D - f, D, hb, hk, r)                   # corner pilasters
    B(-w + 0.025, w - 0.025, 0.005, 0.02, hb, hk, r)                               # back
    B(-w + 0.025, w - 0.025, 0.02, D - f, hb, hb + 0.02, r, "Stufe")               # bottom
    B(-w + 0.025, w - 0.025, 0.02, D - f, hk - 0.02, hk, r, "Stufe")               # top
    B(-0.05, 0.05, D - f, D, hb, hk, r)                                            # middle pilaster
    for h0, h1 in ((hb, 0.22), (1.80, hk)):
        for s in (-1, 1):
            B(*sorted((s * 0.05, s * (w - 0.08))), D - f, D, h0, h1, r, "Stufe")    # bottom and top rails
    for s in (-1, 1):                                                              # doors between them
        da, db = sorted((s * 0.05, s * (w - 0.08)))
        B(da + 0.003, db - 0.003, D - 0.025, D - 0.005, 0.223, 1.797, rf)          # leaf, 5 mm behind the frame
        for p0, p1 in ((0.30, 0.70), (0.80, 1.72)):                                # raised panels
            B(da + 0.07, db - 0.07, D - 0.005, D + 0.006, p0, p1, rf)
        e = s * 0.09                                                               # escutcheon and knob by the middle
        B(e - 0.015, e + 0.015, D - 0.005, D - 0.001, 1.02, 1.12, rf, "Eisen")
        Q = (lambda u, v: (xm + u, yw + face * v)) if ax == "x" else (lambda u, v: (yw + face * v, xm + u))
        turned(c, o, "Eisen", (*Q(e, D - 0.001), z + 1.00 * q), (*Q(e, D + 0.025), z + 1.00 * q),
               [(0.006, 0), (0.008, 0.4), (0.012, 0.7), (0.004, 1)], k=12, rnd=rf)
        ue = s * (w - 0.08)                                                        # strap hinges on the outer edge
        for hh in (0.255, 1.745):                                                  # on the leaf's frieze
            B(*sorted((ue, ue - s * 0.14)), D - 0.005, D - 0.001, hh, hh + 0.025, rf, "Eisen")
    for k, (h0, h1) in enumerate(((hk, 1.95), (1.95, 2.01), (2.01, H))):          # cornice
        a = (0.01, 0.03, 0.045)[k]
        B(-w - a, w + a, 0.0, D + a, h0, h1, r, "Stufe")


def bunk_bed(c, x0, x1, y0, y1, ladder, z):
    """Spruce bunk bed along y, head at the south (wall) end: corner posts, two frames with
    mattress, duvet and pillow, end boards, guard rails up top, ladder at the north end on the
    room side ("E"/"W")."""
    o = c + "_Moebel"
    zb = z + 0.012
    for xa in (x0, x1 - 0.07):
        for ya in (y0, y1 - 0.07):
            box(c, o, "FichteZ", xa, xa + 0.07, ya, ya + 0.07, zb, z + 1.80)
    for zf in (z + 0.20, z + 1.15):
        for xa in (x0 + 0.01, x1 - 0.04):                        # side rails
            box(c, o, "FichteY", xa, xa + 0.03, y0 + 0.07, y1 - 0.07, zf, zf + 0.14)
        for ya in (y0 + 0.01, y1 - 0.04):                        # end boards
            box(c, o, "FichteX", x0 + 0.07, x1 - 0.07, ya, ya + 0.03, zf, zf + 0.45)
        box(c, o, "FichteX", x0 + 0.04, x1 - 0.04, y0 + 0.04, y1 - 0.04, zf + 0.02, zf + 0.04)   # base
        zm = zf + 0.18
        box(c, o, "Leinen", x0 + 0.05, x1 - 0.05, y0 + 0.05, y1 - 0.05, zf + 0.04, zm)
        cx = (x0 + x1) / 2
        box(c, o, "Bettwaesche", cx - 0.25, cx + 0.25, y0 + 0.09, y0 + 0.44, zm, zm + 0.10)
        box(c, o, "Bettwaesche", x0 + 0.06, x1 - 0.06, y0 + 0.50, y1 - 0.04, zm, zm + 0.06)
    xw, xr = (x0 + 0.01, x1 - 0.04) if ladder == "E" else (x1 - 0.04, x0 + 0.01)   # wall / room side
    box(c, o, "FichteY", xw, xw + 0.03, y0 + 0.07, y1 - 0.07, z + 1.48, z + 1.58)    # guard rails
    box(c, o, "FichteY", xr, xr + 0.03, y0 + 0.07, y1 - 0.52, z + 1.48, z + 1.58)
    xl = x1 if ladder == "E" else x0 - 0.04                      # ladder outside the room-side rail
    for ya in (y1 - 0.50, y1 - 0.12):
        box(c, o, "FichteZ", xl, xl + 0.04, ya, ya + 0.05, zb, z + 1.60)
    for k in range(5):
        zr = z + 0.40 + 0.26 * k
        box(c, o, "FichteY", xl + 0.005, xl + 0.035, y1 - 0.45, y1 - 0.12, zr, zr + 0.03)


def ngon_x(c, o, m, xa, xb, yc, zc, r, k=20):
    """Disc of radius r in the y-z plane, from x = xa to xb."""
    v = [(x, yc + r * math.cos(2 * math.pi * i / k), zc + r * math.sin(2 * math.pi * i / k))
         for x in (xa, xb) for i in range(k)]
    f = [list(range(k))[::-1], list(range(k, 2 * k))] + [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)]
    add(c, o, m, v, f)


def machine(c, x0, x1, y0, y1, z, face=-1):
    """Front loader (washer or dryer), door facing west (face=-1: against an east wall) or east (face=1: against a
    west wall, #136)."""
    o = c + "_Moebel"
    box(c, o, "Emaille", x0, x1, y0, y1, z + 0.012, z + 0.85)
    yc, xf = (y0 + y1) / 2, x0 if face < 0 else x1
    ab = lambda a, b: tuple(sorted((xf + face * a, xf + face * b)))
    ngon_x(c, o, "Metall", *ab(0.02, 0), yc, z + 0.45, 0.20)
    ngon_x(c, o, "Eisen", *ab(0.025, 0.02), yc, z + 0.45, 0.15)
    box(c, o, "Eisen", *ab(0.005, 0), y0 + 0.05, y1 - 0.05, z + 0.74, z + 0.82)     # control panel


def wicker_basket(c, o, x0, x1, y0, y1, z, h=0.35):
    """Coarsely woven wicker basket on the outline x0..x1, y0..y1: bottom, a core wall, vertical
    stakes about 9 cm apart, round weavers swelling in the middle, each centred on a stake and in
    front of it or behind it in a checker (the stake shows where the weaver passes behind), a
    round rim."""
    wt, pitch = 0.012, 0.028
    box(c, o, "Weide", x0, x1, y0, y1, z, z + wt)                              # bottom
    r = random.random()
    for xa in (x0 + 0.022, x1 - 0.030):                                        # core
        box(c, o, "Weide", xa, xa + 0.008, y0 + 0.022, y1 - 0.022, z + wt, z + h, r)
    for ya in (y0 + 0.022, y1 - 0.030):
        box(c, o, "Weide", x0 + 0.030, x1 - 0.030, ya, ya + 0.008, z + wt, z + h, r)
    rows = round((h - wt) / pitch)
    pz = (h - wt) / rows
    prof = [(0.008, 0), (0.0135, 0.5), (0.008, 1)]
    walls = (("x", x0, -1, (y0, y1)), ("x", x1, 1, (y0, y1)), ("y", y0, -1, (x0, x1)), ("y", y1, 1, (x0, x1)))
    P = lambda ax, t, u, zz: (t, u, zz) if ax == "x" else (u, t, zz)
    for ax, edge, s, (u0, u1) in walls:
        n = max(1, round((u1 - u0) / 0.09))
        L = (u1 - u0) / n
        for i in range(1, n):                                                  # stakes (corners: none)
            t = edge - s * 0.010
            turned(c, o, "Weide", P(ax, t, u0 + i * L, z + wt), P(ax, t, u0 + i * L, z + h), [(0.007, 0), (0.007, 1)], 6, r)
    for j in range(rows):
        zc, rr = z + wt + (j + 0.5) * pz, random.random()                      # one weaver per row
        for ax, edge, s, (u0, u1) in walls:
            n = max(1, round((u1 - u0) / 0.09))
            L = (u1 - u0) / n
            for i in range(n + 1):                                             # centred on stake i
                ua, ub = max(u0 + 0.012, u0 + (i - 0.5) * L), min(u1 - 0.012, u0 + (i + 0.5) * L)
                t = edge - s * (0.002 if (i + j) % 2 == 0 else 0.020)          # in front / behind
                turned(c, o, "Weide", P(ax, t, ua, zc), P(ax, t, ub, zc), prof, 6, rr)
    zr, rim = z + h + 0.013, [(0.015, 0), (0.015, 1)]                          # rim
    for pa, pb in (((x0 + 0.006, y0, zr), (x0 + 0.006, y1, zr)), ((x1 - 0.006, y0, zr), (x1 - 0.006, y1, zr)),
                   ((x0, y0 + 0.006, zr), (x1, y0 + 0.006, zr)), ((x0, y1 - 0.006, zr), (x1, y1 - 0.006, zr))):
        turned(c, o, "Weide", pa, pb, rim, 8, r)


def basket_cupboard(c, x0, x1, y0, y1, z, n=3):
    """Open spruce cupboard against a west wall, facing east: back panel, two sides, continuous
    shelves, on each shelf n wicker laundry baskets (at most 66 wide) holding a heap of laundry."""
    o, h, xb = c + "_Moebel", 2.0, x0 + 0.025                          # back panel 1 cm off the wall
    box(c, o, "FichteZ", x0 + 0.01, xb, y0, y1, z + 0.012, z + h)
    for ya in (y0, y1 - 0.02):                                         # sides
        box(c, o, "FichteZ", xb, x1, ya, ya + 0.02, z + 0.012, z + h - 0.02)
    box(c, o, "FichteY", xb, x1, y0, y1, z + h - 0.02, z + h)            # top
    bw = min(0.66, (y1 - y0 - 0.04 - (n + 1) * 0.03) / n)              # basket width: 3+ cm gaps
    gap = (y1 - y0 - 0.04 - n * bw) / (n + 1)
    cl = ("Leinen", "Bettwaesche", "Creme")
    for j, zs in enumerate((0.10, 0.72, 1.34)):                        # board tops
        box(c, o, "FichteY", xb, x1 - 0.005, y0 + 0.02, y1 - 0.02, z + zs - 0.02, z + zs)
        for k in range(n):
            bx0, bx1, by0, zb = xb + 0.05, x1 - 0.04, y0 + 0.02 + gap + k * (bw + gap), z + zs + 0.001
            by1 = by0 + bw
            wicker_basket(c, o, bx0, bx1, by0, by1, zb)
            zl = zb + 0.24 + 0.06 * ((k + 2 * j) % 3)                  # laundry heap, some above the rim
            box(c, o, cl[(k + j) % 3], bx0 + 0.035, bx1 - 0.035, by0 + 0.035, by1 - 0.035, zb + 0.012, zl)
            box(c, o, cl[(k + j + 1) % 3], bx0 + 0.07, bx1 - 0.10, by0 + 0.08 + 0.05 * j, by1 - 0.14 + 0.04 * k,
                zl, zl + 0.07)


def folded_stack(c, x, y, z, mats):
    """Neatly folded clothes piled on each other, centred on (x, y), from the bottom up."""
    o = c + "_Moebel"
    for i, m in enumerate(mats):
        w, d, t = 0.32 + 0.01 * (i % 3 - 1), 0.26 + 0.008 * ((i + 1) % 3 - 1), 0.035 + 0.005 * (i % 2)
        box(c, o, m, x - w / 2, x + w / 2, y - d / 2, y + d / 2, z, z + t)
        z += t


def grand_piano():
    """Grand piano in the Musikraum after the plan symbol: case outline, lid, three legs,
    keyboard towards the south, bench in front; turned 30° to the left (counter-clockwise, on
    request) about the case centre, then 180° about the centre of its footprint (on request
    2026-11-08: keyboard and bench to the north; about the case centre it would hit the wall)."""
    c, o = "EG", "EG_Moebel"
    n0 = len(GEO.get((c, o), {"v": []})["v"])
    a, b, cx, yb = 0.585, 0.43, 8.385, 11.75
    pts = [(7.80, 10.48), (9.03, 10.48), (9.03, 11.10), (8.95, 11.22), (8.86, 11.36), (8.88, 11.55), (8.97, 11.72)]
    pts += [(cx + a * math.cos(math.pi * i / 12), yb + b * math.sin(math.pi * i / 12)) for i in range(13)]
    xy_prism(c, o, "Klavierlack", pts, 0.66, 0.96)                               # case
    xy_prism(c, o, "Klavierlack", pts, 0.975, 0.99)                              # lid, a gap above the case
    for x, y in ((7.90, 10.58), (8.86, 10.58), (8.40, 11.95)):
        box(c, o, "Klavierlack", x - 0.04, x + 0.04, y - 0.04, y + 0.04, 0.012, 0.66)
    box(c, o, "Klavierlack", 7.80, 7.86, 10.30, 10.48, 0.62, 0.82)                # key cheeks
    box(c, o, "Klavierlack", 8.97, 9.03, 10.30, 10.48, 0.62, 0.82)
    box(c, o, "Klavierlack", 7.86, 8.97, 10.30, 10.48, 0.62, 0.70)                # key bed
    box(c, o, "Keramik", 7.865, 8.965, 10.31, 10.48, 0.70, 0.72)                 # white keys
    box(c, o, "Klavierlack", 7.865, 8.965, 10.42, 10.48, 0.72, 0.73)              # black keys (row)
    box(c, o, "Klavierlack", 8.30, 8.95, 9.85, 10.20, 0.46, 0.50)                 # bench
    for x in (8.32, 8.89):
        for y in (9.87, 10.14):
            box(c, o, "Klavierlack", x, x + 0.04, y, y + 0.04, 0.012, 0.46)
    g, (px, py), ca, sa = GEO[(c, o)], (8.415, 11.33), math.cos(math.radians(30)), math.sin(math.radians(30))
    g["v"][n0:] = [(px + (x - px) * ca - (y - py) * sa, py + (x - px) * sa + (y - py) * ca, z) for x, y, z in g["v"][n0:]]
    xs, ys = [v[0] for v in g["v"][n0:]], [v[1] for v in g["v"][n0:]]          # then 180° in place: same
    cx, cy = min(xs) + max(xs), min(ys) + max(ys)                              # footprint, keyboard north
    g["v"][n0:] = [(cx - x, cy - y, z) for x, y, z in g["v"][n0:]]


def side_table(c, cx, cy, turn=0.0):
    """Round side table after tischchen.jpeg: top with a thicker rim on an apron ring, turned
    baluster column, three curved feet (the first towards `turn` degrees)."""
    o = c + "_Moebel"
    turned(c, o, "TeakX", (cx, cy, 0.655), (cx, cy, 0.68), [(0.25, 0), (0.25, 1)], 32)            # top
    turned(c, o, "TeakX", (cx, cy, 0.60), (cx, cy, 0.656), [(0.205, 0), (0.205, 0.6), (0.215, 1)], 32)  # apron
    col = [(0.03, 0), (0.05, 0.08), (0.055, 0.10), (0.055, 0.40), (0.065, 0.42), (0.065, 0.46), (0.038, 0.50),
           (0.045, 0.58), (0.065, 0.68), (0.06, 0.74), (0.03, 0.84), (0.045, 0.87), (0.045, 0.90), (0.05, 0.93),
           (0.05, 1)]                                                                            # z 0.06 .. 0.60
    turned(c, o, "TeakZ", (cx, cy, 0.06), (cx, cy, 0.60), col, 20)
    foot = [(0.04, 0.24), (0.07, 0.21), (0.11, 0.15), (0.16, 0.09), (0.22, 0.05), (0.27, 0.03), (0.30, 0.03),
            (0.30, 0.012), (0.25, 0.012), (0.20, 0.03), (0.14, 0.06), (0.09, 0.10), (0.04, 0.12)]
    for k in range(3):
        a, t = math.radians(turn + 120 * k), 0.018
        ca, sa = math.cos(a), math.sin(a)
        pts = [(cx + r * ca - s * t * sa, cy + r * sa + s * t * ca, z) for s in (-1, 1) for r, z in foot]
        n = len(foot)
        add(c, o, "TeakX", pts, [list(range(n)), list(range(2 * n - 1, n - 1, -1))]
            + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])


SCHREIBPLATZ = (10.925, 11.475, 1.25, 2.35)   # the small desk's top (#44): 5 mm off the low wall's west face,
                                               # its south end 32 cm in from the wall's end, by the balcony door


def schreibplatz(c, z, rect=SCHREIBPLATZ, at=None, o=None, seed=44):
    """Small country desk after input/2026-11-15 input/kleiner-schreibtisch.webp (#44) in the Schlafzimmer
    Nadine & Till, its back to the low wall at the bed's head, and a small ladder-back chair pushed in on its
    west side (object <c>_Schreibplatz): top 110 x 55, 3.5 cm, at 0.78 over 4 cm overhang; four turned legs
    (square block at the apron, vase, rings, long taper, ball foot); apron with one drawer and a round knob
    on the sitter's side. Chair: plank seat at 0.455, turned legs, stretchers, back posts with finials, two
    slats. Old pine like the doors (Innentuer; top and seat KieferY, grain along the desk).
    Own random stream Random(44): one rnd for the desk, one for the chair.
    The same desk elsewhere (request 2026-11-25, OG Flur): `at` = (wx, wy) turns it to stand with its back
    to a wall along x at wy, centred on wx, the sitter south; `rect` is then local (x0..x1 = -0.55..0, the
    sitter at x0; world x = wx - y, y = wy + x), the grain along x (KieferX); `o`, `seed` its object and stream."""
    o, rng = o or c + "_Schreibplatz", random.Random(seed)
    G = "KieferY" if at is None else "KieferX"                                  # grain along the desk
    M = (lambda x, y: (x, y)) if at is None else (lambda x, y: (at[0] - y, at[1] + x))

    def B(m, xa, xb, ya, yb, za, zb, r):                                       # box in the desk's frame
        (p, q), (u, v) = M(xa, ya), M(xb, yb)
        box(c, o, m, min(p, u), max(p, u), min(q, v), max(q, v), za, zb, r)

    def T(m, p0, p1, prof, k, r):                                              # turned in the desk's frame
        turned(c, o, m, (*M(p0[0], p0[1]), p0[2]), (*M(p1[0], p1[1]), p1[2]), prof, k, r)

    rd, rc = rng.random(), rng.random()
    x0, x1, y0, y1 = rect
    zf, zt, ov, lw = z + 0.012, z + 0.78, 0.04, 0.06                          # floor, top, overhang, leg
    za = zt - 0.035                                                            # under the top
    B(G, x0, x1, y0, y1, za, zt, rd)                           # top
    leg = [(0.016, 0), (0.022, 0.02), (0.026, 0.05), (0.022, 0.085), (0.014, 0.11), (0.019, 0.13), (0.015, 0.15),
           (0.018, 0.20), (0.024, 0.52), (0.019, 0.60), (0.025, 0.64), (0.019, 0.68), (0.027, 0.78), (0.019, 0.88),
           (0.025, 0.92), (0.025, 0.96), (0.028, 1.0)]                         # bottom (ball foot) to the block
    zb = za - 0.11                                                             # block / apron bottom
    lx, ly = (x0 + ov, x1 - ov - lw), (y0 + ov, y1 - ov - lw)
    for xa in lx:
        for ya in ly:
            B("Innentuer", xa, xa + lw, ya, ya + lw, zb, za, rd)       # square block
            T("Innentuer", (xa + lw / 2, ya + lw / 2, zf), (xa + lw / 2, ya + lw / 2, zb), leg, 16, rd)
    e = 0.005                                                                  # apron set back from the blocks' faces
    for xa in (lx[0] + e, lx[1] + lw - e - 0.02):                              # long sides
        B("Innentuer", xa, xa + 0.02, ly[0] + lw, ly[1], zb, za, rd)
    for ya in (ly[0] + e, ly[1] + lw - e - 0.02):                              # short sides
        B("Innentuer", lx[0] + lw, lx[1], ya, ya + 0.02, zb, za, rd)
    ym, xf = (y0 + y1) / 2, lx[0] + e                                          # drawer: middle of the west apron
    B(G, xf - 0.008, xf, ym - 0.175, ym + 0.175, zb + 0.015, za - 0.012, rd)
    T("Innentuer", (xf - 0.008, ym, zb + 0.05), (xf - 0.032, ym, zb + 0.05),
           [(0.006, 0), (0.008, 0.3), (0.016, 0.7), (0.012, 0.95), (0.004, 1)], 12, rd)   # round knob
    # chair: seat 38 x 38, its front 10 cm under the top, centred on the drawer
    sx0, sx1, sy0, sy1, zs = x0 + 0.10 - 0.38, x0 + 0.10, ym - 0.19, ym + 0.19, z + 0.455
    B(G, sx0, sx1, sy0, sy1, zs - 0.025, zs, rc)               # seat plank
    cl = [(0.014, 0), (0.017, 0.1), (0.017, 0.55), (0.013, 0.65), (0.018, 0.75), (0.018, 1.0)]   # front legs
    fx, bx = sx1 - 0.025, sx0 + 0.022
    for ya in (sy0 + 0.025, sy1 - 0.025):
        T("Innentuer", (fx, ya, zf), (fx, ya, zs - 0.025), cl, 12, rc)
        T("Innentuer", (bx, ya, zf), (bx, ya, z + 0.86),            # back post with a finial
               [(0.014, 0), (0.018, 0.05), (0.018, 0.82), (0.013, 0.88), (0.019, 0.93), (0.012, 0.98), (0.004, 1)],
               12, rc)
        T("Innentuer", (bx + 0.017, ya, z + 0.17), (fx - 0.017, ya, z + 0.17),
               [(0.009, 0), (0.011, 0.5), (0.009, 1)], 8, rc)                  # side stretcher
    T("Innentuer", (fx, sy0 + 0.042, z + 0.22), (fx, sy1 - 0.042, z + 0.22),
           [(0.009, 0), (0.011, 0.5), (0.009, 1)], 8, rc)                      # front stretcher
    for zs0 in (z + 0.60, z + 0.74):                                           # back slats
        B(G, bx - 0.007, bx + 0.007, sy0 + 0.04, sy1 - 0.04, zs0, zs0 + 0.065, rc)


def armchair(c, cx, cy, face, name="Moebel"):
    """Small cocktail armchair after sessel-klein.jpg, seat centred at (cx, cy), facing `face`
    degrees: bouclé seat box with piping and cushion, back curved in plan and flaring towards
    the top, four splayed tapered wooden legs; object <c>_<name>."""
    o, a = c + "_" + name, math.radians(face)
    W = lambda u, v, z: (cx - u * math.sin(a) + v * math.cos(a), cy + u * math.cos(a) + v * math.sin(a), z)

    def seat(d, z0, z1, mat):
        uv = [(-0.26 - d, -0.27 - d), (0.26 + d, -0.27 - d)]                 # back, then the bowed front
        uv += [((0.31 + d) * math.cos(math.pi * i / 8), 0.26 + (0.05 + d) * math.sin(math.pi * i / 8)) for i in range(9)]
        xy_prism(c, o, mat, [W(u, v, 0)[:2] for u, v in uv], z0, z1)

    for (ut, vt), (uf, vf) in (((0.21, -0.19), (0.28, -0.29)), ((0.23, 0.19), (0.29, 0.28))):
        for s in (-1, 1):
            turned(c, o, "TeakZ", W(s * uf, vf, 0.019), W(s * ut, vt, 0.215), [(0.012, 0), (0.021, 1)], 10)
    seat(0.0, 0.20, 0.40, "Boucle")
    seat(0.006, 0.395, 0.405, "Paspel")
    seat(-0.004, 0.404, 0.45, "Boucle")
    n, v, f = 12, [], []
    for i in range(n + 1):                                       # back: front/back surface, bottom/top row
        s = -1 + 2 * i / n
        zt = 0.80 - 0.08 * s ** 6
        for u, vv, z in ((0.27 * s, -0.20 + 0.06 * s * s, 0.22), (0.27 * s, -0.29 + 0.06 * s * s, 0.22),
                         (0.34 * s, -0.31 + 0.10 * s * s, zt), (0.34 * s, -0.39 + 0.10 * s * s, zt)):
            v.append(W(u, vv, z))
    for i in range(n):
        p, q = 4 * i, 4 * i + 4
        f += [(p, q, q + 2, p + 2), (p + 1, p + 3, q + 3, q + 1), (p + 2, q + 2, q + 3, p + 3), (p, p + 1, q + 1, q)]
    f += [(0, 2, 3, 1), (4 * n, 4 * n + 1, 4 * n + 3, 4 * n + 2)]
    add(c, o, "Boucle", v, f)


def sofa(c, cx, cy, face, n=3, z=0.0):
    """Sofa after sofa.tiff (three seats: 2.25 x 0.98 m; n seats: 0.647 m each between the arms), centred
    at (cx, cy) on floor z, facing `face` degrees: linen base to the floor, square arms, back frame, n seat and n back
    cushions (leaning back), a scatter pillow at each arm."""
    o, a = c + "_Moebel", math.radians(face)
    W = lambda u, v, h: (cx - u * math.sin(a) + v * math.cos(a), cy + u * math.cos(a) + v * math.sin(a), z + h)
    faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]

    def ubox(u0, u1, v0, v1, z0, z1):
        add(c, o, "Leinen", [W(u, v, h) for h in (z0, z1) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))], faces)

    def cushion(u0, u1, prof):                                   # (v, z) profile extruded along u
        n = len(prof)
        add(c, o, "Leinen", [W(u, v, h) for u in (u0, u1) for v, h in prof],
            [list(range(n))[::-1], list(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])

    w = 1.94 / 3                                                 # one seat
    hw = n * w / 2                                               # half the width between the arms
    ubox(-hw, hw, -0.30, 0.47, 0.012, 0.40)                      # base
    ubox(-hw, hw, -0.49, -0.30, 0.012, 0.64)                     # back frame
    for s in (-1, 1):
        ubox(s * hw, s * (hw + 0.155), -0.49, 0.49, 0.012, 0.64)   # arms
    seat = [(-0.28, 0.40), (0.48, 0.40), (0.485, 0.50), (0.465, 0.53), (-0.28, 0.53)]
    back = [(-0.30, 0.53), (-0.09, 0.53), (-0.16, 0.83), (-0.20, 0.87), (-0.34, 0.87), (-0.38, 0.83)]
    for k in range(n):
        u0 = -hw + k * w
        cushion(u0 + 0.004, u0 + w - 0.004, seat)
        cushion(u0 + 0.004, u0 + w - 0.004, back)
    for s in (-1, 1):                                            # pillows: tilted back, turned in their plane
        t, r = math.radians(18), math.radians(-s * 15)
        e1 = (math.cos(r), -math.sin(r) * math.sin(t), math.sin(r) * math.cos(t))    # (u, v, z)
        e2 = (-math.sin(r), -math.cos(r) * math.sin(t), math.cos(r) * math.cos(t))
        nv = (0, math.cos(t), math.sin(t))
        m = (s * (hw - 0.29), -0.08, 0.71)
        pts = [tuple(m[i] + p * 0.18 * e1[i] + q * 0.18 * e2[i] + h * 0.06 * nv[i] for i in range(3))
               for h in (-1, 1) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        add(c, o, "Leinen", [W(*p) for p in pts], faces)


def yogamatten(c, z):
    """Two yoga mats, 183 x 61 x 0.5 cm with rounded corners, on the Yoga room's floor (2026-12-30), side by side before the
    west window, heads to it, symmetric about its middle; the northern one's foot end rolled up. Object <c>_Yogamatten,
    fixed rnd, no draws."""
    o, L, B, r, xa, z0, z1 = c + "_Yogamatten", 1.83, 0.61, 0.04, 2.00, z + 0.0145, z + 0.021
    ym = sum(schrankbett.FENSTER) / 2
    for y, mat, xb in ((ym - 0.45, "MatteBlau", xa + L), (ym + 0.45, "MatteGruen", xa + L - 0.35)):
        ya, yb = y - B / 2, y + B / 2
        xy_prism(c, o, mat, [(cx + r * math.cos(math.radians(a0 + 15 * k)), cy + r * math.sin(math.radians(a0 + 15 * k)))
                             for cx, cy, a0 in ((xb - r, yb - r, 0), (xa + r, yb - r, 90), (xa + r, ya + r, 180), (xb - r, ya + r, 270))
                             for k in range(7)], z0, z1, 0.5)
    turned(c, o, "MatteGruen", (xb, ya, z1 + 0.030), (xb, yb, z1 + 0.030), [(0.032, 0), (0.032, 1)], 20, 0.5)   # the roll


def sitzecke():
    """Stube: seating corner between the two big windows (south wall face y 0.415, east wall face
    x 14.351): side table on the corner's diagonal, an armchair either side of it, mirror images
    about that diagonal, each turned 25° towards the other."""
    xc, yc = 14.351, 0.415
    side_table("EG", xc - 0.42, yc + 0.42, -45)
    armchair("EG", xc - 1.22, yc + 0.49, 65)
    armchair("EG", xc - 0.49, yc + 1.22, 205)


OLD_WARDROBE_DRAWS = (11, 9, 7)   # global draws of the built-in wardrobes of Saschi, Schlafzimmer, Bichlach (till #61)


def build_furniture():
    zo = Z_OG
    # EG: Großeltern, Musikraum, Büro (dining table and chairs, Speis built-ins: build_eg)
    bed("EG", 3.98, 6.022, 9.89, 11.75, "E", n=2)
    nightstand("EG", 5.62, 6.02, 11.77, 12.25)
    nightstand("EG", 5.62, 6.02, 9.41, 9.87)
    grand_piano()
    desk.desk_neu("EG", *desk.DESK_AT)                      # between the two north french doors, with its devices
    regal.regal_neu("EG", *regal.REGAL_AT)                 # Schrank im Büro around the east window
    regal.vitrine("EG")                                     # its narrow element: NW corner, behind the piano
    desk.stuhl("EG", *desk.DESK_AT)
    st = random.getstate()                                 # two armchairs in front of the Tafel (2026-12-30), backs to it,
    for s in (-1, 1):                                      # each turned 25 deg towards the other; no global draw
        armchair("EG", sum(TAFEL_X) / 2 + s * 0.55, 9.45, 90 + s * 25, "Sessel_Buero")
    restream(st, 0)
    # OG: Yoga (wall bed), Jugend (two bunk beds instead of the plan's double bed), Schlafen NE, SW, SE, HWR
    schrankbett.schrankbett_neu("OG", *schrankbett.SCHRANKBETT_AT, zo)      # Yoga: the wall bed, folded down (#7)
    yogamatten("OG", zo)
    bunk_bed("OG", 6.22, 7.17, 9.76, 11.82, "E", zo)          # middle of the west wall, past the door leaf (#6)
    bunk_bed("OG", 8.13, 9.07, 8.90, 10.96, "W", zo)
    # Bichlach (2026-11-25): the door moved west, so the bed turned, head on the west wall: a double bed (two
    # mattresses) with a nightstand either side, 90 cm before the north balcony door; a two-seater sofa on the
    # south wall between door and east wall, facing north. The small desk of #44 on the same wall piece's
    # other face, in the Flur, the chair to the south
    bed("OG", 9.27, 11.27, 9.68, 11.54, "W", zo, n=2)
    nightstand("OG", 9.265, 9.65, 9.18, 9.66, zo)
    nightstand("OG", 9.265, 9.65, 11.56, 12.04, zo)
    sofa("OG", (12.35 + 14.575) / 2, 8.86 + 0.01 + 0.49, 90, n=2, z=zo)
    schreibplatz("OG", zo, (-0.55, 0.0, -0.55, 0.55), ((12.35 + 14.575) / 2, 8.565), "OG_Moebel", 45)
    st = random.getstate()                                  # Bichlach (#61): a Bauernschrank on the east wall north
    bauernschrank("OG", (10.95 + 12.473) / 2, 14.573, zo, ax="y", W=1.40, face=-1)   # of the balcony door, facing
    restream(st, OLD_WARDROBE_DRAWS[2])                     # west, in place of the wardrobe; its draws
    bauernschrank("OG", (4.87 + 7.15) / 2, 6.35, zo)        # Flur: between the doors to Saschi and Waschküche
    st = random.getstate()                                  # Saschi (#61): a freestanding Bauernschrank on the west
    bauernschrank("OG", (3.52 + 6.058) / 2, 2.712, zo, ax="y")   # wall in place of the built-in wardrobe; its draws
    restream(st, OLD_WARDROBE_DRAWS[0])
    bed("OG", 3.37, 5.438, 1.01, 2.87, "E", zo, n=2)
    nightstand("OG", 5.02, 5.438, 2.89, 3.37, zo)
    nightstand("OG", 5.02, 5.438, 0.53, 0.99, zo)
    drain("waschmaschine", 5.64, 5.749, zo + 0.10)                       # the washer's outlet, low on its back
    machine("OG", 5.592, 6.21, 5.44, 6.058, zo, 1)                     # the tower (#136): NW corner behind the door,
    machine("OG", 5.592, 6.21, 5.44, 6.058, zo + 0.838, 1)             # front east; dryer on the washer
    desk.desk("OG", 5.592, 8.588, 2.792, 3.592, zo)                     # full width of the back wall
    folded_stack("OG", 6.45, 3.20, zo + 0.75, ("Jeans", "Jeans", "Wolle", "Bettwaesche", "Creme", "Leinen"))
    folded_stack("OG", 7.15, 3.20, zo + 0.75, ("Bettwaesche", "Creme", "Bettwaesche", "Leinen", "Bettwaesche"))
    st = random.getstate()
    basket_cupboard("OG", 5.59, 6.19, 3.612, 4.781, zo, 2)             # west wall, near the table (#136: half as long,
    restream(st, 103)                                                   # 2 baskets per shelf); the draws of the #29 one
    bed("OG", 11.63, 13.69, 1.57, 3.43, "W", zo, n=2)
    nightstand("OG", 11.65, 12.02, 3.45, 3.94, zo)
    nightstand("OG", 11.65, 12.02, 1.08, 1.55, zo)
    for y in ((3.45 + 3.94) / 2, (1.08 + 1.55) / 2):         # a bedside lamp over each, on the low wall behind the bed
        wandlampe("OG", 11.63, y, 1, 0, zo + NACHTLAMPE_H)   # (2026-12-30; draws nothing)
    st = random.getstate()                                  # Schlafzimmer Nadine & Till (#61): a Bauernschrank on
    bauernschrank("OG", (11.84 + 14.348) / 2, 6.058, zo, face=-1)   # the north wall, facing south, in place of the wardrobe
    restream(st, OLD_WARDROBE_DRAWS[1])
    schreibplatz("OG", zo)                                    # behind the low wall at the bed's head (#44)
    sitzecke()
    # Stube sofa: 3/4 of the way from the corner pier between the big windows (room corner) to the
    # Ofen block's room corner (bed included), facing the pier
    (sx, sy), (ox, oy) = (14.351, 0.415), (10.96, 4.64)
    sofa("EG", sx + 0.75 * (ox - sx), sy + 0.75 * (oy - sy), math.degrees(math.atan2(sy - oy, sx - ox)))


# ---------------------------------------------------------------- room names on the floor
# (name, floor, x, y, rotation in degrees so it reads correctly from the room's door)
ROOM_NAMES = [
    ("Stube", "EG", 12.5, 2.3, 180), ("Küche", "EG", 4.4, 2.3, 180), ("Speis", "EG", 4.006, 4.79, 0),
    ("Bibliothek", "EG", 12.9, 10.7, 0), ("Oma & Opa", "EG", 4.3, 10.8, 0),
    ("Nadine & Till", "OG", 11.5, 3.2, 180), ("Waschküche", "OG", 7.1, 4.4, 180),
    ("Saschi", "OG", 4.1, 3.2, 180), ("Bichlach", "OG", 11.9, 10.6, 0), ("Jugend", "OG", 7.6, 10.6, 0),
    ("Yoga", "OG", 3.2, 10.6, 0),
]

# the architect's room names for the plan sheets (export_plans.py): (name, storey, anchor x, y). The
# room is the region round its anchor in a section just below the ceiling; its area is computed there.
# Where the model changed a room, the model's room wins: the Duschbad by the back hall (#61), the Bad Großeltern with its
# WC / shower niche one room since #135 (the architect's "WC Großeltern" is part of it), and Musikraum + Büro are one open
# room, "Bibliothek" (2026-11-11)
PLAN_ROOMS = [
    ("Großeltern", "EG", 4.3, 10.8), ("Bad Großeltern", "EG", 1.7, 10.6),
    ("Flur", "EG", 1.75, 7.5), ("Duschbad", "EG", 0.95, 6.3), ("Flur", "EG", 5.0, 7.4),
    ("Neuer Windfang", "EG", 13.5, 7.5), ("Bibliothek", "EG", 12.9, 10.7), ("Küche", "EG", 4.4, 2.3),
    ("Speis", "EG", 4.006, 4.79), ("Stube", "EG", 11.7, 3.2), ("Elektroraum", "EG", ANNEX_XM, 3.9),
    ("Heizung", "EG", ANNEX_XM, 1.5),
    ("Schlafen bzw. Yoga", "OG", 3.2, 10.6), ("Schlafen", "OG", 7.6, 10.6), ("Schlafen", "OG", 11.9, 10.6),
    ("Flur", "OG", 6.0, 7.4), ("Bad", "OG", 1.4, 7.6), ("Schlafen", "OG", 4.1, 3.2),
    ("Bad", "OG", 7.1, 1.5), ("Hauswirtschaftsraum", "OG", 7.1, 3.2), ("WC", "OG", 9.32, 5.0),
    ("Schlafen", "OG", 12.6, 2.5),
]

# warm fill lights inside the rooms (film.py; dusk in the viewer)
ROOM_LIGHTS = [  # (x, y, floor z): fill lights; every other room is lit by its Wandlampen (#19, #22)
    (4.0, 4.79, 0),                                 # Speis, over the aisle (no lamp)
]
ROOM_LIGHT_H = 2.1          # light height above its floor


# ---------------------------------------------------------------- shutter cross boards
def build_cross_boards(colls=("EG", "OG")):
    """Two white boards across every shutter (one shutter = one Part of *_Laeden), on both
    faces because the outer side is not recorded per shutter. Each board keeps its shutter's
    rnd, so no random draw is needed and nothing built before shifts. The house: EG and OG;
    the sub-model pages with shutters (Regal, Elternbad) call it for their collection (#99)."""
    for c in colls:
        key = (c, c + "_Laeden")
        g = GEO.get(key)
        if not g:
            continue
        for first, n in PARTS[key]:
            pts = [g["v"][i] for f in g["f"][first:first + n] for i in f]
            x0, x1 = min(p[0] for p in pts), max(p[0] for p in pts)
            y0, y1 = min(p[1] for p in pts), max(p[1] for p in pts)
            z0, z1 = min(p[2] for p in pts), max(p[2] for p in pts)
            r, h = g["r"][first], z1 - z0
            for zc in (z0 + 0.18 * h, z1 - 0.18 * h):
                bz0, bz1 = zc - 0.05, zc + 0.05
                if (x1 - x0) < (y1 - y0):            # shutter lies in a YZ plane (east/west wall)
                    boxes = [(a, b, y0, y1) for a, b in ((x0 - 0.012, x0), (x1, x1 + 0.012))]
                else:
                    boxes = [(x0, x1, a, b) for a, b in ((y0 - 0.012, y0), (y1, y1 + 0.012))]
                for bx0, bx1, by0, by1 in boxes:          # per storey, so a cutaway can hide the OG
                    o = "Laeden_Querbretter" if c == "EG" else c + "_Laeden_Querbretter"
                    box(c, o, "Rahmen", bx0, bx1, by0, by1, bz0, bz1, r)


# ---------------------------------------------------------------- garden layout
# Shared by garden.py (Blender: Geometry Nodes scatter, leafy shrubs) and the web viewer.
GROUND = (-20, 35, -25, 35, -0.05)          # Gelaende: x0, x1, y0, y1, top
CELL = 0.25                                 # emitter grid
DENSITY = 90                                # grass clumps per m² close to the house
NEAR, FAR, FAR_DENS = 14.0, 28.0, 0.15      # density falls off from NEAR to FAR (relative)
HOUSE_C = (7.44, 6.44)
NO_GRASS = ["EG_Waende", "Terrasse", "Kiesstreifen", "Beet_Ost", "Beet_West", "Dach_Anbau",
            "Kies_Sued", "Kies_Nord", "Kies_West", "Weg"]
BEDS = ("Beet_Ost", "Beet_West")
# what the plan sheets (export_plans.py) need to know about the objects: the masonry (Parts of the wall
# material in these objects are hatched in the cut), the window/door frames (no room dividers), the
# floors and ceilings (not drawn), the ground (not on any sheet) and what a Grundriss draws besides its
# storey's collection
PLAN = dict(wall_suffix="_Waende", wall_objects=("EG_Anbau",), wall_mat="Putz", frame_suffix="_Fenster_Tueren",
            skip_words=("Boden", "Decke", "Wandlampen", "Borduere"),   # Wandlampen: below the EG cut, not drawn (#22)
            ground=("Gelaende", "Kiesel", "Kiesstreifen", "Kies_Sued", "Kies_Nord", "Kies_West", "Weg",
                    "Kiessaum_Sued", "Kiessaum_Nord", "Kiessaum_West", *BEDS),
            extra_collections=("Balkone",), extra_objects=("Verschalung_West",),
            stair_objects=("EG_Treppe",))   # drawn as the stair symbol (STAIRS), not cut or projected


# ---------------------------------------------------------------- the plan sections: what a wall is, what a room sees
# Shared by the plan sheets (export_plans.py: rooms and areas) and the room dimensions (room_dims, #68), so
# both see the same walls.
FLOOR = {"EG": 0.0, "OG": Z_OG}                # the storeys' floor and ceiling heights
CEIL = {"EG": Z_EG_TOP, "OG": Z_OG_TOP}
ROOM_CUT = {"EG": 2.19, "OG": 2.15}          # room regions: above every lintel, below the annex ceiling (2.27)


def is_wall(plan, obj, mat):
    """Whether a Part (of object obj, material mat) is a wall of the plan: PLAN's wall objects in the wall material."""
    return (obj.endswith(plan["wall_suffix"]) or obj in plan["wall_objects"]) and mat == plan["wall_mat"]


def plan_objects(plan, furniture, st):
    """What a Grundriss of storey st shows: the storey and its extras (balconies), without loose furniture,
    floors and ceilings. Returns a test (collection, object) -> bool."""
    return lambda c, o: ((c == st or c in plan["extra_collections"] or o in plan["extra_objects"]) and o not in furniture
                         and o not in plan["stair_objects"] and not any(w in o for w in plan["skip_words"]))


def slice_faces(V, F, h):
    """Segments where the faces F (vertex index lists into V) cross the plane z = h."""
    segs = []
    for f in F:
        pts = []
        for i in range(len(f)):
            a, b = V[f[i - 1]], V[f[i]]
            if (a[2] - h) * (b[2] - h) < 0:
                s = (h - a[2]) / (b[2] - a[2])
                pts.append((a[0] + s * (b[0] - a[0]), a[1] + s * (b[1] - a[1])))
        pts.sort()                                    # along the cut line: a concave face gives pairs
        segs += [(pts[k], pts[k + 1]) for k in range(0, len(pts) - 1, 2)]
    return segs


def room_parts(geo, parts, plan, furniture, st):
    """The Parts a room section of storey st can see, in the order of sorted objects: (geo entry, first face,
    face count, faces, wall?) of every wall and of every other Part reaching the ceiling (a built-in standing
    where a wall was divides rooms, the Speis cabinet), without frames. On purpose the same Parts as the plan
    sheets' room regions see, so the extras of a storey (balconies, the west cladding) are in too; they do
    not reach a room's section."""
    keep, top = plan_objects(plan, furniture, st), CEIL[st] - 0.01
    for (c, o) in sorted(geo):
        if not keep(c, o) or o.endswith(plan["frame_suffix"]):
            continue
        g = geo[(c, o)]
        for first, n in parts[(c, o)]:
            F = g["f"][first:first + n]
            wall = is_wall(plan, o, g["m"][first])
            if wall or max(g["v"][i][2] for f in F for i in f) >= top:
                yield g, first, n, F, wall


# what hides a dimension in the viewer (web/src/roomdims.js): the wall objects, the windows and exterior doors, the
# OG slab and the EG ceiling, and the roof collection with its gables and cladding (not the open rafters)
ROOM_DIM_HIDERS = dict(objects=("OG_Boden", "OG_Decke_EG", "EG_Haustuer", "EG_Hintertuer"), collection="Dach",
                       not_hiding=("Dach_Sparren", "Giebel_Fenster"))


def room_dim_occluders(geo):
    """The names of the objects that hide a room dimension from a viewer outside its room, sorted."""
    pl, h = PLAN, ROOM_DIM_HIDERS
    return sorted({o for (c, o) in geo if o.endswith(pl["wall_suffix"]) or o in pl["wall_objects"]
                   or o.endswith(pl["frame_suffix"]) or o in h["objects"]
                   or (c == h["collection"] and o not in h["not_hiding"])})


def axis_box(n, segs):
    """The bounding box (x0, x1, y0, y1) of a Part's section segs when the Part is a box (6 faces) whose section
    has only axis-parallel edges, else None."""
    if n != 6 or not all(abs(p[0] - q[0]) < 1e-9 or abs(p[1] - q[1]) < 1e-9 for p, q in segs):
        return None
    pts = [p for s_ in segs for p in s_]
    return (min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts))


def opening_closures(wall_boxes, h):
    """The exterior openings reaching beyond the section height h (above sill, under head), closed on the wall's
    inner face: (ax, a, b, t) per opening, a..b along the wall (ax "x" or "y"), t the inner face across it. The
    wall is the one of wall_boxes (x0, x1, y0, y1) that the opening starts in. The plan sheets' room regions
    (export_plans.room_regions) and room_dims both close openings this way."""
    for o in OPENINGS:
        if not (o["sill"] < h < o["head"]):
            continue
        f = o["face"]
        for b in wall_boxes:
            a0, a1 = (b[0], b[1]) if o["ax"] == "x" else (b[2], b[3])   # along the wall
            t0, t1 = (b[2], b[3]) if o["ax"] == "x" else (b[0], b[1])   # across it
            if a0 < o["a"] - 0.005 < a1 and t0 - 1e-6 <= f <= t1 + 1e-6:
                yield o["ax"], o["a"], o["b"], (t1 if abs(t0 - f) < 1e-6 else t0)
                break


def room_dims_rooms():
    """The PLAN_ROOMS index each room_dims() line belongs to (#131): two per room, then each ROOM_DIMS_EXTRA line's room."""
    names = [(n, st) for n, st, _, _ in PLAN_ROOMS]
    return [i // 2 for i in range(2 * len(PLAN_ROOMS))] + [names.index((n, st)) for n, st, _, _ in ROOM_DIMS_EXTRA]


def room_dims(geo, parts, furniture):
    """The dimension lines of every PLAN_ROOMS room (issue #68): one along x (width) and one along y (depth),
    from wall face to wall face through the room's anchor, as (storey, p0, p1, text) in PLAN_ROOMS order, x then
    y; p0 / p1 in metres on the floor + 3 cm (above the floor coverings, which end at 1.8 cm), text the length in cm ("%g" of one decimal, as the sub-models').
    The walls are those the plan sheets' rooms see (room_parts) sliced at the storey's ROOM_CUT: a door is closed
    by its lintel, a passage open to the ceiling is not (an open Flur runs to the next wall), and an exterior
    opening reaching higher is closed on the wall's inner face as in export_plans.room_regions. Draws no
    random number and changes no geometry. A room whose anchor sees no wall on a side raises ValueError, so a
    model change that opens a room fails the build loudly (decided, #68) instead of dropping a line."""
    cuts = {}                                      # storey -> segments of the section at its room cut
    for st in FLOOR:
        h, section, boxes = FLOOR[st] + ROOM_CUT[st], [], []
        for g, first, n, F, wall in room_parts(geo, parts, PLAN, furniture, st):
            segs = slice_faces(g["v"], F, h)
            section += segs
            if wall and segs and axis_box(n, segs):
                boxes.append(axis_box(n, segs))
        for ax, a, b, t in opening_closures(boxes, h):
            section.append(((a, t), (b, t)) if ax == "x" else ((t, a), (t, b)))
        cuts[st] = section

    def distance(section, x, y, ax, sign):
        """Distance from (x, y) along axis ax (0: x, 1: y) in direction sign (-1 / +1) to the nearest segment, or None."""
        along, across = (x, y) if ax == 0 else (y, x)
        nearest = None
        for p, q in section:
            c0, c1 = p[1 - ax], q[1 - ax]
            if (c0 - across) * (c1 - across) < 0:
                d = (p[ax] + (across - c0) / (c1 - c0) * (q[ax] - p[ax]) - along) * sign
                if d > 1e-9 and (nearest is None or d < nearest):
                    nearest = d
        return nearest

    out = []
    for name, st, x, y in PLAN_ROOMS:
        section, z = cuts[st], FLOOR[st] + 0.03
        west, east, south, north = (distance(section, x, y, 0, -1), distance(section, x, y, 0, 1),
                                    distance(section, x, y, 1, -1), distance(section, x, y, 1, 1))
        if None in (west, east, south, north):
            raise ValueError(f"room_dims: the anchor of {name!r} ({st}, {x}, {y}) sees no wall on every side")
        out.append((st, (x - west, y, z), (x + east, y, z), "%g" % round((west + east) * 100, 1)))
        out.append((st, (x, y - south, z), (x, y + north, z), "%g" % round((south + north) * 100, 1)))
    for _, st, x, y in ROOM_DIMS_EXTRA:             # after the rooms' (#131): one line along x through (x, y)
        section, z = cuts[st], FLOOR[st] + 0.03
        west, east = distance(section, x, y, 0, -1), distance(section, x, y, 0, 1)
        out.append((st, (x - west, y, z), (x + east, y, z), "%g" % round((west + east) * 100, 1)))
    return out
WINDROSE_CENTER = (-3.5, -5.0, 0.02)        # compass rose south-west of the house (windrose.py)
WINDROSE_R = 3.0                            # length of its main points
WR_LABEL_HALF = 0.6                         # approx. half size of a letter N/O/S/W at R + 0.9


@dataclass
class GardenLayout:
    ground: tuple
    no_grass: list     # (x0, x1, y0, y1) around house parts
    windrose: list     # (x0, x1, y0, y1): star + 4 letters; Blender keeps grass off, the viewer not
    clump: dict        # one grass clump: "v", "f", "h" (0 root .. 1 tip per vertex)
    shrubs: list       # (x, y, r, h) per shrub


def density(x, y):
    """Relative grass density: 1 near the house, FAR_DENS beyond FAR."""
    r = math.dist((x, y), HOUSE_C)
    t = min(max((r - NEAR) / (FAR - NEAR), 0), 1)
    return 1 - (1 - FAR_DENS) * t


def object_bbox(name):
    pts = [p for (c, o), g in GEO.items() if o == name for p in g["v"]]
    return (min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts))


def grass_clump(rng):
    """One clump: 6 curved, tapering blades 0.3-0.6 m. h = 0 root .. 1 tip."""
    v, f, hs = [], [], []
    for _ in range(6):
        a = rng.uniform(0, 2 * math.pi)
        ca, sa = math.cos(a), math.sin(a)
        ox, oy = rng.uniform(-0.04, 0.04), rng.uniform(-0.04, 0.04)
        H, w, bend = rng.uniform(0.3, 0.6), rng.uniform(0.004, 0.007), rng.uniform(0.05, 0.2)
        n = len(v)
        for i in range(4):
            t = i / 3
            d, z, hw = bend * t * t, H * t * (1 - 0.15 * t * t), w * (1 - t) + 0.0005
            px, py = ox + ca * d, oy + sa * d
            v += [(px - sa * hw, py + ca * hw, z), (px + sa * hw, py - ca * hw, z)]
            hs += [t, t]
        f += [(n + 2 * i, n + 2 * i + 1, n + 2 * i + 3, n + 2 * i + 2) for i in range(3)]
    return {"v": v, "f": f, "h": hs}


def plant_beds(rng):
    """Shrubs along the middle of each bed, in groups of three with a gap (like the photo)."""
    shrubs = []
    for bed in BEDS:
        x0, x1, y0, y1 = object_bbox(bed)
        rmax = (x1 - x0) / 2 - 0.02
        y, k = y0 + 0.32, 0
        while y < y1 - 0.25:
            if k % 4 != 3:
                r = rng.uniform(0.85, 1.0) * rmax
                x = (x0 + x1) / 2 + rng.uniform(-0.03, 0.03)
                shrubs.append((x, y, r, rng.uniform(0.42, 0.52)))
            y += rng.uniform(0.58, 0.66)
            k += 1
    return shrubs


def garden_layout():
    m = 0.05
    no_grass = [(x0 - m, x1 + m, y0 - m, y1 + m) for x0, x1, y0, y1 in map(object_bbox, NO_GRASS)]
    cx, cy, _ = WINDROSE_CENTER
    R, d, s = WINDROSE_R, WINDROSE_R + 0.9, WR_LABEL_HALF
    windrose = [(cx - R - m, cx + R + m, cy - R - m, cy + R + m)]
    for lx, ly in ((cx, cy + d), (cx + d, cy), (cx, cy - d), (cx - d, cy)):     # N, O, S, W
        windrose.append((lx - s - m, lx + s + m, ly - s - m, ly + s + m))
    return GardenLayout(GROUND, no_grass, windrose, grass_clump(random.Random(5)),
                        plant_beds(random.Random(6)))


@dataclass
class Blueprint:
    geo: dict          # (collection, object) -> {"v", "f", "m", "r"}
    parts: dict        # (collection, object) -> [(first_face, n_faces), ...]  one per add()
    smooth: set
    pivot: dict
    mat_def: dict
    paint: dict
    room_lights: list
    garden: GardenLayout
    furniture: set     # objects shown only in the viewer's last stage "Eingerichtet"
    dims: list = ()    # dimension lines [(p0, p1, text)] (Ofen sub-model only)
    outside_lights: list = ()   # OUTSIDE_LIGHTS: the wall lamps' filament centres
    wall_lights: list = ()      # WALL_LIGHTS: the Wandlampen's bulbs (lit at dusk)
    fires: list = ()   # FIRES: base (centre of the flame bed, in the flame plane), u (unit along
                       # the width, normal = (-u_y, u_x) towards the viewer), w, h, d
    turn: dict = None  # TURN: object -> degrees about its pivot (None: no turned object)
    slide: dict = None  # SLIDE: object -> (dx, dy, dz) to its other end of travel (None: none)
    swing: dict = None  # SWING: object -> degrees about its pivot to its other state (None: none)
    lift: dict = None   # LIFT: object -> metres up to its other state (None: none)
    crank: dict = None  # CRANK: object -> (axis, degrees) about its pivot while the lift moves
    fold: dict = None   # FOLD: object -> (hinge, axis, degrees) about its own hinge meanwhile
    doors: list = ()   # DOORS: every hinged leaf (plan sheets: door swings)
    french: list = ()   # FRENCH: every french door leaf (plan sheets: its swing)
    sliding: list = ()  # SLIDING: every sliding leaf (plan sheets: its symbol)
    plan_rooms: list = ()   # PLAN_ROOMS: the architect's room names with storey and anchor (plan sheets)
    plan: dict = None  # PLAN: the object classes of the plan sheets
    stairs: list = ()  # STAIRS: the stairs (plan sheets: stair symbol)
    room_dims: list = ()   # room_dims(): the two dimension lines of every PLAN_ROOMS room (house only; viewer switch Maße, #68)
    swap: dict = None      # SWAP: object -> (group, alternative?) (house only; a click in the viewer swaps, #131)
    variants: list = ()    # VARIANTS: the swap groups the viewer offers in a menu (house only)
    layers: dict = None    # object -> its viewer layer "haus" | "einbauten" | "moebel", None = outside the layers (house only, #148)
    drains: list = ()      # DRAINS: where the water leaves (house only; the viewer's layer Wasser, #148)
    openable: list = ()    # OPENABLE: the leaves a click opens and closes (house only)
    layer_list: list = ()  # LAYERS: the viewer's layers for its Ebenen menu (house only, #148)


# The viewer's layers in menu order (#148; scene.extras.layers): key, title, default look ("aus" = off) and the looks it
# offers besides Aus. A new layer is an entry here plus a rule in layer_of(); the viewer builds menu, URL and state from it.
LAYERS = [
    {"key": "haus", "title": "Haus", "default": "skizze", "looks": ["skizze", "massen", "detail"]},
    {"key": "einbauten", "title": "Einbauten", "default": "skizze", "looks": ["skizze", "massen", "detail"]},
    {"key": "moebel", "title": "Möbel", "default": "aus", "looks": ["skizze", "massen", "detail"]},
    {"key": "wasser", "title": "Wasser", "default": "aus", "looks": ["ein"]},      # the drains: dots, no look of their own
]


def layer_of(name, collection):
    """The viewer layer of an object (#148): moebel = FURNITURE (the loose furnishings), einbauten = the fixed interiors
    (sanitary, kitchen, stoves, Speis, Garderobe, the Wandlampen), haus = the rest of the house; the surroundings
    (collection Umgebung) belong to no layer."""
    if name in FURNITURE:
        return "moebel"
    if collection == "Umgebung":
        return None
    if name.startswith("Ofen_Boden"):                          # the Ofen page's floor (#176) is Haus like every page's
        return "haus"
    if name.endswith(("_Sanitaer", "_Kueche", "_Haube", "_Herd", "_Speis", "_Wandlampen")) or "Ofen" in name \
            or "Werkstattofen" in name or name == "EG_Garderobe" or name.startswith("EG_Tafel"):
        return "einbauten"
    return "haus"


def sub_layers():
    """The layers of a sub-model's blueprint (#148, owner 2026-12-04: the sub-model pages get the Ebenen menu too): every object's
    layer as on the house (its counterpart `EG_`/`OG_<rest>` decides furniture), the drains, and the layers present in LAYERS
    order, each at Skizze (the pages' former wire look; Wasser Aus)."""
    layers = {}
    for c, n in GEO:
        rest = n[len(c) + 1:]
        layers[n] = "moebel" if {"EG_" + rest, "OG_" + rest} & FURNITURE else layer_of(n, c)
    present = {l for l in layers.values() if l} | ({"wasser"} if DRAINS else set())
    return dict(layers=layers, drains=list(DRAINS), layer_list=[
        dict(l, looks=list(l["looks"]), default="aus" if l["key"] == "wasser" else "skizze") for l in LAYERS if l["key"] in present])


def build():
    """Run every builder (same order and seed as always) and return the Blueprint."""
    GEO.clear(); PARTS.clear()
    OPENINGS.clear(); GABLE_WIN.clear(); PIVOT.clear(); TURN.clear(); SLIDE.clear(); SWING.clear(); SMOOTH.clear()
    LIFT.clear(); CRANK.clear(); FOLD.clear()
    LEAVES.clear(); DOORS.clear(); SLIDING.clear(); FRENCH.clear(); OUTSIDE_LIGHTS.clear(); FIRES.clear(); DRAINS.clear(); STAIRS.clear()
    WALL_LIGHTS.clear(); OPENABLE.clear()
    random.seed(22)
    build_eg(); build_og(); build_slabs(); build_roof(); build_outside(); build_sanitary()
    build_cladding()
    build_cross_boards()
    build_furniture()
    return Blueprint({k: dict(g) for k, g in GEO.items()}, dict(PARTS), set(SMOOTH), dict(PIVOT),
                     MAT_DEF, PAINT, ROOM_LIGHTS, garden_layout(), set(FURNITURE),
                     outside_lights=list(OUTSIDE_LIGHTS), fires=list(FIRES),
                     wall_lights=list(WALL_LIGHTS), turn=dict(TURN), slide=dict(SLIDE), swing=dict(SWING), lift=dict(LIFT), crank=dict(CRANK),
                     fold=dict(FOLD), doors=list(DOORS), sliding=list(SLIDING), french=list(FRENCH), plan_rooms=list(PLAN_ROOMS), plan=dict(PLAN),
                     stairs=list(STAIRS), room_dims=room_dims(GEO, PARTS, FURNITURE), swap=dict(SWAP), variants=[dict(v) for v in VARIANTS],
                     layers={n: layer_of(n, c) for c, n in GEO}, drains=list(DRAINS), openable=list(OPENABLE),
                     layer_list=[dict(l, looks=list(l["looks"])) for l in LAYERS])


def build_ofen():
    """The Ofen sub-model alone (web/ofen.html): no house, no garden, plus its dimension lines."""
    GEO.clear(); PARTS.clear(); FIRES.clear(); DRAINS.clear(); SMOOTH.clear(); DOORS.clear(); WALL_LIGHTS.clear()
    random.seed(22)
    dims = ofen.ofen_neu()
    room_floor("Ofen", [ofen.ROOM], False, 71)
    return Blueprint({k: dict(g) for k, g in GEO.items()}, dict(PARTS), set(SMOOTH), {}, MAT_DEF, PAINT,
                     [], None, set(), dims, fires=list(FIRES), wall_lights=list(WALL_LIGHTS),
                     **sub_layers())


def build_desk():
    """The desk sub-model alone (web/desk.html): desk, devices and chair at the origin, plus its
    dimension lines."""
    GEO.clear(); PARTS.clear(); FIRES.clear(); DRAINS.clear(); SMOOTH.clear(); PIVOT.clear(); TURN.clear(); SLIDE.clear()
    DOORS.clear(); LIFT.clear(); CRANK.clear()
    random.seed(22)
    dims = desk.desk_neu()
    desk.stuhl("Desk", 0.0, 0.0)
    room_floor("Desk", [desk.ROOM], False, 72)
    return Blueprint({k: dict(g) for k, g in GEO.items()}, dict(PARTS), set(SMOOTH), dict(PIVOT), MAT_DEF, PAINT,
                     [], None, set(), dims, turn=dict(TURN), lift=dict(LIFT), crank=dict(CRANK),
                     **sub_layers())


def build_kueche():
    """The Küche sub-model alone (web/kueche.html): its furnishings and the flue box at the origin
    (the room's inner NW corner), plus its dimension lines."""
    GEO.clear(); PARTS.clear(); FIRES.clear(); DRAINS.clear(); SMOOTH.clear(); PIVOT.clear(); TURN.clear(); SLIDE.clear(); WALL_LIGHTS.clear()
    LEAVES.clear(); DOORS.clear()
    random.seed(22)
    dims = kueche.kueche_neu()
    room_floor("Kueche", [(0.0, kueche.NORD_END - kueche.KUECHE_AT[0], 0.0, TROCKENWAND[2] - kueche.KUECHE_AT[1])], False, 73)
    wandlampen_der(WANDLAMPEN_EG, "Kueche", kueche.KUECHE_AT, (kueche.KUECHE_AT[0], kueche.NORD_END, 0.415, TROCKENWAND[2]))
    return Blueprint({k: dict(g) for k, g in GEO.items()}, dict(PARTS), set(SMOOTH), {}, MAT_DEF, PAINT,
                     [], None, set(), dims, fires=list(FIRES), wall_lights=list(WALL_LIGHTS),
                     **sub_layers())


def build_bad():
    """The Bad Großeltern sub-model alone (web/bad.html): the room's fixtures and its four walls
    at the origin (the room's inner SW corner), plus its dimension lines."""
    GEO.clear(); PARTS.clear(); FIRES.clear(); DRAINS.clear(); SMOOTH.clear(); PIVOT.clear(); TURN.clear(); SLIDE.clear()
    LEAVES.clear(); SWING.clear(); DOORS.clear(); OPENINGS.clear(); WALL_LIGHTS.clear()
    random.seed(22)
    dims = bad.bad_neu(walls=True)
    schwelle("Bad", bad.W, 2.657 - bad.BAD_AT[0], bad.NICHE, 12.33 - bad.BAD_AT[1], False, 78)    # the east opening (#152)
    wandlampen_der(WANDLAMPEN_EG, "Bad", bad.BAD_AT, BAD_EG)
    return Blueprint({k: dict(g) for k, g in GEO.items()}, dict(PARTS), set(SMOOTH), {}, MAT_DEF, PAINT,
                     [], None, set(), dims, slide=dict(SLIDE), wall_lights=list(WALL_LIGHTS),
                     **sub_layers())


def build_gaeste_wc():
    """The Duschbad sub-model alone (web/gaeste_wc.html, #61): WC, basin, shower, the back hall's doors and shoe
    rack at the origin (the room's inner SW corner), plus its dimension lines."""
    GEO.clear(); PARTS.clear(); FIRES.clear(); DRAINS.clear(); SMOOTH.clear(); PIVOT.clear(); TURN.clear(); SLIDE.clear()
    LEAVES.clear(); SWING.clear(); DOORS.clear(); OPENINGS.clear(); WALL_LIGHTS.clear()
    random.seed(22)
    dims = gaeste_wc.gaeste_wc_neu(walls=True)
    ax, ay = gaeste_wc.WC_AT
    room_floor("GaesteWC", [(x0 - ax, x1 - ax, y0 - ay, y1 - ay) for x0, x1, y0, y1 in (GAESTE_WC_EG, CORRIDOR_EG[1])]
               + [(gaeste_wc.DA - ax, gaeste_wc.DB - ax, gaeste_wc.YN - ay, gaeste_wc.YF - ay),
                (-gaeste_wc.WC_AT[0], 0.0, 7.408 - ay, 8.377 - ay)], True, 77)     # + the doorway, the back door's opening (#152)
    for rect in (GAESTE_WC_EG, CORRIDOR_EG[1]):                            # the room and the back hall (#147)
        wandlampen_der(WANDLAMPEN_EG, "GaesteWC", gaeste_wc.WC_AT, rect)
    return Blueprint({k: dict(g) for k, g in GEO.items()}, dict(PARTS), set(SMOOTH), dict(PIVOT), MAT_DEF, PAINT,
                     [], None, {"GaesteWC_Schuhregal", "GaesteWC_Kleidung"}, dims,   # furniture: the viewer's cutaway leaves it (#117)
                     swing=dict(SWING), wall_lights=list(WALL_LIGHTS),
                     **sub_layers())


def build_regal():
    """The "Schrank im Büro" sub-model alone (web/regal.html): the bookcase around the east window
    and the pieces of its three walls at the origin (the Bibliothek's inner SE corner), plus its
    dimension lines."""
    GEO.clear(); PARTS.clear(); FIRES.clear(); DRAINS.clear(); SMOOTH.clear(); PIVOT.clear(); TURN.clear(); SLIDE.clear()
    LEAVES.clear(); SWING.clear(); DOORS.clear(); OPENINGS.clear()
    random.seed(22)
    dims = regal.regal_neu(walls=True)
    room_floor("Regal", [(regal.X0 - regal.REGAL_AT[0], 0.0, regal.FS - regal.REGAL_AT[1], regal.FN - regal.REGAL_AT[1]),
                         (regal.TUER[0] - regal.REGAL_AT[0], regal.TUER[1] - regal.REGAL_AT[0],           # + the Büro door (#152)
                          regal.FSS - regal.REGAL_AT[1], regal.FS - regal.REGAL_AT[1])], False, 74)
    build_cross_boards(("Regal",))
    return Blueprint({k: dict(g) for k, g in GEO.items()}, dict(PARTS), set(SMOOTH), dict(PIVOT), MAT_DEF, PAINT,
                     [], None, set(), dims, swing=dict(SWING),
                     **sub_layers())


def build_gaestebad():
    """The Gästebad sub-model alone (web/gaestebad.html, #18): WC niche, shower, basin and mirror with the
    pieces of the room's four walls at the origin (the room's inner SW corner), plus its dimension lines."""
    GEO.clear(); PARTS.clear(); FIRES.clear(); DRAINS.clear(); SMOOTH.clear(); PIVOT.clear(); TURN.clear(); SLIDE.clear()
    LEAVES.clear(); SWING.clear(); DOORS.clear(); OPENINGS.clear(); WALL_LIGHTS.clear()
    random.seed(22)
    dims = gaestebad.gaestebad_neu(walls=True)
    room_floor("Gaestebad", [(gaestebad.WI - gaestebad.GAESTEBAD_AT[0], gaestebad.WO - gaestebad.GAESTEBAD_AT[0],
                              gaestebad.YS - gaestebad.GAESTEBAD_AT[1], gaestebad.YN - gaestebad.GAESTEBAD_AT[1]),
                             (gaestebad.WO - gaestebad.GAESTEBAD_AT[0], 2.71 - gaestebad.GAESTEBAD_AT[0],         # + the door (#152)
                              gaestebad.TUER[0] - gaestebad.GAESTEBAD_AT[1], gaestebad.TUER[1] - gaestebad.GAESTEBAD_AT[1])], True, 76)
    return Blueprint({k: dict(g) for k, g in GEO.items()}, dict(PARTS), set(SMOOTH), dict(PIVOT), MAT_DEF, PAINT,
                     [], None, set(), dims, swing=dict(SWING), wall_lights=list(WALL_LIGHTS),
                     **sub_layers())


def build_elternbad():
    """The Bad Nadine & Till sub-model alone (web/elternbad.html, #3): shower, toilet, basin, mirror and lamps
    with the pieces of the room's four walls at the origin (the room's inner SW corner), plus its dimension lines."""
    GEO.clear(); PARTS.clear(); FIRES.clear(); DRAINS.clear(); SMOOTH.clear(); PIVOT.clear(); TURN.clear(); SLIDE.clear()
    LEAVES.clear(); SWING.clear(); DOORS.clear(); OPENINGS.clear(); WALL_LIGHTS.clear()
    random.seed(22)
    dims = elternbad.elternbad_neu(walls=True)
    schwelle("Elternbad", elternbad.WO - elternbad.WI, 8.72 - elternbad.ELTERNBAD_AT[0],         # the sliding door's opening (#152)
             elternbad.TUER[0] - elternbad.ELTERNBAD_AT[1], elternbad.TUER[1] - elternbad.ELTERNBAD_AT[1], True, 79)
    build_cross_boards(("Elternbad",))
    return Blueprint({k: dict(g) for k, g in GEO.items()}, dict(PARTS), set(SMOOTH), dict(PIVOT), MAT_DEF, PAINT,
                     [], None, set(), dims, slide=dict(SLIDE), wall_lights=list(WALL_LIGHTS),
                     **sub_layers())


def build_schrankbett():
    """The Schrankbett sub-model alone (web/schrankbett.html): the wall bed in its case and the pieces
    of the west and north wall at the origin (the Yoga room's inner NW corner), plus its dimension lines."""
    GEO.clear(); PARTS.clear(); FIRES.clear(); DRAINS.clear(); SMOOTH.clear(); PIVOT.clear(); TURN.clear(); SLIDE.clear()
    LEAVES.clear(); SWING.clear(); DOORS.clear(); OPENINGS.clear(); LIFT.clear(); CRANK.clear(); FOLD.clear()
    WALL_LIGHTS.clear()
    random.seed(22)
    dims = schrankbett.schrankbett_neu(walls=True)
    ax, ay = schrankbett.SCHRANKBETT_AT
    room_floor("Schrankbett", [(schrankbett.WAENDE[0] - ax, schrankbett.WAENDE[1] - ax, schrankbett.WAENDE[2] - ay,
                                schrankbett.WAENDE[3] - ay)], False, 75)   # #181: also under the unfolded bed (to -2.21)
    wandlampen_der(WANDLAMPEN_OG, "Schrankbett", schrankbett.SCHRANKBETT_AT, schrankbett.WAENDE)
    return Blueprint({k: dict(g) for k, g in GEO.items()}, dict(PARTS), set(SMOOTH), dict(PIVOT), MAT_DEF, PAINT,
                     [], None, set(), dims, crank=dict(CRANK), fold=dict(FOLD), wall_lights=list(WALL_LIGHTS),
                     **sub_layers())