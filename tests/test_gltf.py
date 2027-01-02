"""export_gltf: Blueprint -> .glb, read back with the standard library only."""
import json, math, struct, subprocess, sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "code"))
import house_core  # noqa: E402

BP = house_core.build()
TYPES = {"SCALAR": 1, "VEC3": 3}


@pytest.fixture(scope="module")
def glb(tmp_path_factory):
    out = tmp_path_factory.mktemp("glb") / "frechenlehen.glb"
    subprocess.run([sys.executable, str(ROOT / "code" / "export_gltf.py"), str(out)], check=True)
    data = out.read_bytes()
    magic, version, length = struct.unpack_from("<4sII", data, 0)
    jlen, jtype = struct.unpack_from("<I4s", data, 12)
    gltf = json.loads(data[20:20 + jlen])
    blen, btype = struct.unpack_from("<I4s", data, 20 + jlen)
    binc = data[28 + jlen:28 + jlen + blen]
    return dict(magic=magic, version=version, length=length, size=len(data), jtype=jtype,
                btype=btype, blen=blen, jlen=jlen, gltf=gltf, bin=binc)


def read(g, acc_index):
    acc = g["gltf"]["accessors"][acc_index]
    bv = g["gltf"]["bufferViews"][acc["bufferView"]]
    n = acc["count"] * TYPES[acc["type"]]
    fmt = "<%d%s" % (n, "f" if acc["componentType"] == 5126 else "I")
    vals = struct.unpack_from(fmt, g["bin"], bv.get("byteOffset", 0) + acc.get("byteOffset", 0))
    k = TYPES[acc["type"]]
    return [vals[i:i + k] for i in range(0, n, k)] if k > 1 else list(vals)


def house_nodes(g):
    return [n for n in g["gltf"]["nodes"] if n["name"] != "GA_Grasbuschel"]


def node(g, name):
    return next(n for n in g["gltf"]["nodes"] if n["name"] == name)


def positions(g, name):
    mesh = g["gltf"]["meshes"][node(g, name)["mesh"]]
    return [p for prim in mesh["primitives"] for p in read(g, prim["attributes"]["POSITION"])]


def test_valid_glb(glb):
    assert glb["magic"] == b"glTF" and glb["version"] == 2 and glb["length"] == glb["size"]
    assert glb["jtype"] == b"JSON" and glb["btype"] == b"BIN\0"
    assert glb["size"] == 12 + 8 + glb["jlen"] + 8 + glb["blen"]


def test_vec3_min_max_equal_the_stored_data(glb):
    """Khronos validator: min/max must equal the float32 values (ACCESSOR_MIN/MAX_MISMATCH)."""
    for i, acc in enumerate(glb["gltf"]["accessors"]):
        if acc["type"] == "VEC3":
            vals = read(glb, i)
            assert acc["min"] == [min(v[k] for v in vals) for k in range(3)], i
            assert acc["max"] == [max(v[k] for v in vals) for k in range(3)], i


def test_one_node_per_geo_object(glb):
    got = {(n["extras"]["collection"], n["name"]) for n in house_nodes(glb)}
    assert got == set(BP.geo) and ("EG", "Laeden_Querbretter") in got
    assert len(house_nodes(glb)) == len(BP.geo)


def test_triangle_count(glb):
    want = sum(len(f) - 2 for g in BP.geo.values() for f in g["f"])
    got = sum(glb["gltf"]["accessors"][p["indices"]]["count"] // 3
              for n in house_nodes(glb) for p in glb["gltf"]["meshes"][n["mesh"]]["primitives"])
    assert got == want


def test_every_primitive_has_rnd_from_its_parts(glb):
    mats = glb["gltf"]["materials"]
    for n in house_nodes(glb):
        g = BP.geo[(n["extras"]["collection"], n["name"])]
        for p in glb["gltf"]["meshes"][n["mesh"]]["primitives"]:
            m = mats[p["material"]]["name"][3:]
            allowed = {struct.unpack("<f", struct.pack("<f", r))[0] for r, mm in zip(g["r"], g["m"]) if mm == m}
            assert set(read(glb, p["attributes"]["_RND"])) <= allowed, (n["name"], m)


def test_materials_carry_kind_and_paint(glb):
    mats = {m["name"]: m for m in glb["gltf"]["materials"]}
    assert set(mats) == {"FL_" + k for k in BP.mat_def}
    assert mats["FL_Laden"]["extras"]["paint"] == [99, 125, 150]
    assert mats["FL_Laerche"]["extras"]["kind"] == "wood" and mats["FL_Granit"]["extras"]["kind"] == "speck"
    assert mats["FL_Putz"]["extras"]["kind"] == "plain" and mats["FL_Putz"]["extras"]["bump"] == [45, 0.6]
    assert mats["FL_Glas"]["alphaMode"] == "BLEND"


def test_bounding_box_y_up(glb):
    walls = positions(glb, "EG_Waende")
    src = BP.geo[("EG", "EG_Waende")]["v"]
    for k, (lo, hi) in enumerate(((0, 14.885), (0, 2.40), (0, 12.887))):     # x, height, north
        got = [(p[0], p[1], -p[2])[k] for p in walls]
        want = [p[(0, 2, 1)[k]] for p in src]
        assert min(got) == pytest.approx(min(want), abs=1e-5) and max(got) == pytest.approx(max(want), abs=1e-5)
        assert min(got) == pytest.approx(lo, abs=1e-5) and hi - 1e-5 <= max(got) < hi + 0.05
    roof = positions(glb, "Dach")
    assert abs(max(p[1] for p in roof) - 7.67) < 0.05
    assert min(p[0] for p in roof) < -1.4 and max(p[0] for p in roof) > 14.885 + 1.4      # gable overhangs


def test_haustuer_translation_is_its_pivot(glb):
    x, y, z = BP.pivot["EG_Haustuer"]
    assert node(glb, "EG_Haustuer")["translation"] == pytest.approx([x, z, -y])


def test_garden_extras(glb):
    ex = glb["gltf"]["scenes"][0]["extras"]
    lay = BP.garden
    assert len(ex["garden"]["no_grass"]) == len(lay.no_grass) and len(ex["garden"]["windrose"]) == 5
    assert len(ex["garden"]["shrubs"]) == len(lay.shrubs)
    assert ex["garden"]["DENSITY"] == house_core.DENSITY and ex["garden"]["FAR_DENS"] == house_core.FAR_DENS
    assert len(ex["room_lights"]) == 1 and len(ex["wall_lights"]) == 69 and ex["Z_OG"] == house_core.Z_OG   # #61: 4 fewer, #65: 1, #66: 12 more, #87: 2 more, #131: 4 fewer, the Tafel's 4 for 2, 2026-12-30: 2 bedside lamps, 1 fewer in the Küche, 2027-01-02: 2 fewer
    assert ex["ROOM_LIGHT_H"] == house_core.ROOM_LIGHT_H
    assert ex["outside_lights"] == [list(p) for p in BP.outside_lights] and len(ex["outside_lights"]) == 10
    assert "lamp_lights" not in ex                                        # no always-on lamps (#22)
    import fire                                                           # the fire component's layout
    assert len(ex["fires"]) == len(BP.fires) == 6 and ex["fires"][0]["tongues"] == fire.tongues(BP.fires[0]["w"], BP.fires[0]["h"], seed=0)   # #65: the Wamsler gone, #131: back
    assert all(set(f) >= {"base", "u", "w", "h", "d", "tongues"} for f in ex["fires"])
    assert ex["fire"]["profile"] == [list(p) for p in fire.profile()] and ex["fire"]["core"] == list(fire.CORE)
    assert ex["fire"]["outer"] == house_core.MAT_DEF["Feuer"] | {"rgba": list(house_core.MAT_DEF["Feuer"]["rgba"])}
    clump = glb["gltf"]["meshes"][node(glb, "GA_Grasbuschel")["mesh"]]["primitives"][0]
    f32 = lambda x: struct.unpack("<f", struct.pack("<f", x))[0]
    assert sorted(read(glb, clump["attributes"]["_H"])) == sorted(map(f32, lay.clump["h"]))


def test_vorlagen_extras(glb):
    """The markers of the Vorlagen (code/vorlagen.py, #31): every anchored Bereich with its anchor,
    and the wall objects that hide a marker behind them."""
    import vorlagen
    ex = glb["gltf"]["scenes"][0]["extras"]
    assert ex["vorlagen"] == [{"key": b["key"], "title": b["title"], "at": list(b["at"])}
                              for b in vorlagen.BEREICHE if b["at"]]
    names = {n["name"] for n in glb["gltf"]["nodes"]}
    assert "EG_Waende" in ex["vorlagen_walls"] and "OG_Waende" in ex["vorlagen_walls"]
    assert "EG_Anbau" in ex["vorlagen_walls"]                            # the PLAN wall objects too
    assert set(ex["vorlagen_walls"]) <= names
    assert all(n.endswith(house_core.PLAN["wall_suffix"]) or n in house_core.PLAN["wall_objects"] for n in ex["vorlagen_walls"])


def test_room_dims_extras(glb, tmp_path):
    """Issue #68: the house carries the room dimensions (code/house_core.py room_dims) as plain model
    coordinates [storey, p0, p1, text]; a sub-model has the layers present on its page."""
    ex = glb["gltf"]["scenes"][0]["extras"]
    assert ex["room_dims"] == [[st, list(p), list(q), t] for st, p, q, t in BP.room_dims]
    assert len(ex["room_dims"]) == 2 * len(house_core.PLAN_ROOMS) + len(house_core.ROOM_DIMS_EXTRA)   # #131
    names = [r[0] for r in house_core.PLAN_ROOMS]
    assert ex["room_dims_room"][-1] == names.index("Küche") and ex["room_dims_room"][:4] == [0, 0, 1, 1]   # #131
    occ = ex["room_dims_occluders"]                                       # what hides them, named by the core
    names = {n["name"] for n in glb["gltf"]["nodes"]}
    assert occ == house_core.room_dim_occluders(BP.geo) and set(occ) <= names
    assert {"EG_Waende", "OG_Waende", "EG_Anbau", "OG_Boden", "OG_Decke_EG", "EG_Fenster_Tueren", "OG_Fenster_Tueren",
            "EG_Haustuer", "Dach"} <= set(occ) and not {"Dach_Sparren", "EG_Moebel"} & set(occ)
    out = tmp_path / "bad.glb"
    subprocess.run([sys.executable, str(ROOT / "code" / "export_gltf.py"), str(out), "--bad"], check=True)
    data = out.read_bytes()
    jlen = struct.unpack_from("<I", data, 12)[0]
    sub = json.loads(data[20:20 + jlen])["scenes"][0]["extras"]
    assert "room_dims" not in sub and "room_dims_occluders" not in sub
    house_core.build()                                                   # restore the registries


def test_smooth_objects_are_marked(glb):
    assert node(glb, "Kiesel")["extras"].get("smooth") and node(glb, "Aussenleuchten")["extras"].get("smooth")
    assert "smooth" not in node(glb, "EG_Waende")["extras"]


def test_open_lamp_cones_are_double_sided(glb):
    mats = {m["name"]: m for m in glb["gltf"]["materials"]}
    assert mats["FL_Eisen"].get("doubleSided") and mats["FL_Emaille"].get("doubleSided")
    assert not mats["FL_Putz"].get("doubleSided")


def test_export_creates_missing_directories(tmp_path):
    """A fresh clone has no web/public/ (it only holds the git-ignored .glb)."""
    out = tmp_path / "a" / "b" / "frechenlehen.glb"
    subprocess.run([sys.executable, str(ROOT / "code" / "export_gltf.py"), str(out)], check=True,
                   capture_output=True)
    assert out.read_bytes()[:4] == b"glTF"


def test_furniture_objects_are_marked(glb):
    for name in ("EG_Moebel", "OG_Moebel", "EG_Tisch", "EG_Stuehle"):
        assert node(glb, name)["extras"].get("furniture"), name
    assert "furniture" not in node(glb, "EG_Kueche")["extras"]
    assert node(glb, "OG_Moebel")["extras"]["collection"] == "OG"      # "Nur EG" hides it


def test_variants_in_scene_extras(glb):
    """The variants the viewer's menu offers, and the two sides' nodes."""
    x = glb["gltf"]["scenes"][0]["extras"]
    assert x["variants"] == [{"group": "bruestung", "title": "Brüstung Nord", "sides": ["Bretter", "Glas"]}]
    for name, alt in (("OG_Verschlag", False), ("OG_Verschlag_Glas", True)):
        e = node(glb, name)["extras"]
        assert (e["swap"], e["swap_alt"], e["layer"]) == ("bruestung", alt, "haus")


def test_tour_keys_in_scene_extras(glb):
    import tour
    t = glb["gltf"]["scenes"][0]["extras"]["tour"]
    keys = tour.build_tour()
    assert t["fps"] == tour.FPS and len(t["frames"]) == len(keys)
    for got, want in zip(t["frames"][::97], keys[::97]):
        assert len(got) == 6 and all(abs(a - b) < 1e-4 for a, b in zip(got, want))


def test_tafel_pane_node_carries_image_and_size(glb):
    """#156: the Büro's blackboard pane is a node at its pivot turned 180 deg, its material carries the chalk image."""
    g = glb["gltf"]
    pane = next(n for n in g["nodes"] if n["name"] == "EG_Tafel")
    x, y, z = BP.pivot["EG_Tafel"]
    assert pane["translation"] == pytest.approx([x, z, -y])
    assert pane["rotation"] == pytest.approx([0, 1, 0, 0], abs=1e-9)           # yaw 180: sin 90, cos 90
    m = g["materials"][g["meshes"][pane["mesh"]]["primitives"][0]["material"]]
    assert m["extras"]["image"] == "textures/tafel.jpg" and m["extras"]["size"] == [2.45, 1.30]


def test_desk_export(tmp_path):
    """--desk: the desk sub-model with its dimension lines; the screen panes are nodes translated to
    their pivot, their materials carry the image and the pane size."""
    out = tmp_path / "desk.glb"
    subprocess.run([sys.executable, str(ROOT / "code" / "export_gltf.py"), str(out), "--desk"], check=True)
    data = out.read_bytes()
    jlen = struct.unpack_from("<I", data, 12)[0]
    g = json.loads(data[20:20 + jlen])
    names = {n["name"] for n in g["nodes"]}
    assert {"Desk_Moebel", "Desk_Schreibtisch", "Desk_Handrad", "Desk_Geraete", "Desk_Bildschirm_L", "Desk_Bildschirm_R",
            "Desk_Holzstuhl", "Desk_Boden", "Desk_Bodenbelag"} == names
    bp = house_core.build_desk()
    house_core.build()
    lifted = {n["name"]: n["extras"]["lift"] for n in g["nodes"] if "lift" in n["extras"]}     # #10: the desk cranks up
    assert lifted == {o: pytest.approx(0.30) for o in ("Desk_Schreibtisch", "Desk_Geraete", "Desk_Bildschirm_L", "Desk_Bildschirm_R")}
    wheel = next(n for n in g["nodes"] if n["name"] == "Desk_Handrad")
    assert wheel["extras"]["crank"] == pytest.approx([1, 0, 0, 8 * math.pi])       # glTF axis, radians: 4 turns
    hx, hy, hz = bp.pivot["Desk_Handrad"]
    assert wheel["translation"] == pytest.approx([hx, hz, -hy])
    assert [n["name"] for n in g["nodes"] if "crank" in n["extras"]] == ["Desk_Handrad"]
    pane = next(n for n in g["nodes"] if n["name"] == "Desk_Bildschirm_L")
    x, y, z = bp.pivot["Desk_Bildschirm_L"]
    assert pane["translation"] == pytest.approx([x, z, -y])
    a = math.radians(bp.turn["Desk_Bildschirm_L"]) / 2                     # about glTF y = model z
    assert pane["rotation"] == pytest.approx([0, math.sin(a), 0, math.cos(a)])
    m = g["materials"][g["meshes"][pane["mesh"]]["primitives"][0]["material"]]
    assert m["extras"]["image"] == "textures/screen_a12.jpg" and m["extras"]["size"] == [0.697, 0.392]
    assert len(g["scenes"][0]["extras"]["dims"]) == len(bp.dims)


def test_bad_export(tmp_path):
    """--bad: the Bad Großeltern sub-model with its dimension lines and its two Wandlampen, no Rundgang; the two glass
    sliding leaves to the bedroom (#135) move, nothing else."""
    out = tmp_path / "bad.glb"
    subprocess.run([sys.executable, str(ROOT / "code" / "export_gltf.py"), str(out), "--bad"], check=True)
    data = out.read_bytes()
    jlen = struct.unpack_from("<I", data, 12)[0]
    g = json.loads(data[20:20 + jlen])
    names = {n["name"] for n in g["nodes"]}
    assert {"Bad_Waende", "Bad_Sanitaer", "Bad_Fliesen", "Bad_Spiegel", "Bad_Bodenbelag",
            "Bad_Boden", "Bad_Wandlampen", "Bad_Moebel", "Bad_Fenster_Tueren", "Bad_Schwelle",
            "Bad_Innentueren", "Bad_Schiebetuer_1", "Bad_Schiebetuer_2"} == names
    assert {n["name"] for n in g["nodes"] if "slide" in n["extras"]} == {"Bad_Schiebetuer_1", "Bad_Schiebetuer_2"}
    bp = house_core.build_bad()
    house_core.build()
    ex = g["scenes"][0]["extras"]
    assert len(ex["dims"]) == len(bp.dims) and "tour" not in ex


def test_kueche_export(tmp_path):
    """--kueche: the Küche sub-model with its dimension lines, no Rundgang, one fire (the Wamsler, 2026-12-30)."""
    out = tmp_path / "kueche.glb"
    subprocess.run([sys.executable, str(ROOT / "code" / "export_gltf.py"), str(out), "--kueche"], check=True)
    data = out.read_bytes()
    jlen = struct.unpack_from("<I", data, 12)[0]
    g = json.loads(data[20:20 + jlen])
    assert {n["name"] for n in g["nodes"]} == {"Kueche_Kueche", "Kueche_Haube", "Kueche_Herd", "Kueche_Wandlampen", "Kueche_Boden",
                                              "Kueche_Bodenbelag"}
    bp = house_core.build_kueche()
    house_core.build()
    ex = g["scenes"][0]["extras"]
    assert len(ex["dims"]) == len(bp.dims) and "tour" not in ex and len(ex["fires"]) == 1
    assert len(ex["wall_lights"]) == len(bp.wall_lights) == 6      # #131; the viewer cuts a lamp with its wall (#122)


def test_gaeste_wc_export(tmp_path):
    """--gaeste-wc: the Gäste-WC sub-model with its dimension lines, no Rundgang, nothing sliding."""
    out = tmp_path / "gaeste_wc.glb"
    subprocess.run([sys.executable, str(ROOT / "code" / "export_gltf.py"), str(out), "--gaeste-wc"], check=True)
    data = out.read_bytes()
    jlen = struct.unpack_from("<I", data, 12)[0]
    g = json.loads(data[20:20 + jlen])
    assert {n["name"] for n in g["nodes"]} == {"GaesteWC_Waende", "GaesteWC_Innentueren", "GaesteWC_Sanitaer", "GaesteWC_Spiegel",
                                              "GaesteWC_Fliesen", "GaesteWC_Schuhregal", "GaesteWC_Kleidung", "GaesteWC_WC_Tuer",
                                              "GaesteWC_Windfangtuer", "GaesteWC_Hintertuer", "GaesteWC_Fenster_Tueren",
                                              "GaesteWC_Wandlampen", "GaesteWC_Boden", "GaesteWC_Bodenbelag"}
    assert not any("slide" in n["extras"] for n in g["nodes"])
    swing = {n["name"]: round(n["extras"]["swing"], 6) for n in g["nodes"] if "swing" in n["extras"]}   # radians about glTF y
    assert swing == {"GaesteWC_Hintertuer": round(math.pi / 2, 6), "GaesteWC_WC_Tuer": round(math.pi / 2, 6),
                     "GaesteWC_Windfangtuer": round(math.pi / 2, 6)}
    assert all("translation" in n for n in g["nodes"] if n["name"] in swing)       # origin at the hinge
    bp = house_core.build_gaeste_wc()
    house_core.build()
    ex = g["scenes"][0]["extras"]
    assert len(ex["dims"]) == len(bp.dims) and "tour" not in ex



def test_gaestebad_export(tmp_path):
    """--gaestebad: the Gästebad sub-model (#18) with its wall pieces and dimension lines, no Rundgang,
    nothing moving."""
    out = tmp_path / "gaestebad.glb"
    subprocess.run([sys.executable, str(ROOT / "code" / "export_gltf.py"), str(out), "--gaestebad"], check=True)
    data = out.read_bytes()
    jlen = struct.unpack_from("<I", data, 12)[0]
    g = json.loads(data[20:20 + jlen])
    assert {"Gaestebad_Waende", "Gaestebad_Sanitaer", "Gaestebad_Fliesen", "Gaestebad_Gaestebadtuer"} <= {n["name"] for n in g["nodes"]}
    assert not any(k in n["extras"] for n in g["nodes"] for k in ("slide", "crank", "fold"))
    swing = {n["name"]: round(n["extras"]["swing"], 6) for n in g["nodes"] if "swing" in n["extras"]}   # #190: the door
    assert list(swing) == ["Gaestebad_Gaestebadtuer"] and abs(abs(swing["Gaestebad_Gaestebadtuer"]) - round(math.pi, 6)) < 1e-6
    bp = house_core.build_gaestebad()
    house_core.build()
    ex = g["scenes"][0]["extras"]
    assert len(ex["dims"]) == len(bp.dims) and "tour" not in ex


def test_elternbad_export(tmp_path):
    """--elternbad: the Bad Nadine & Till sub-model (#3) with its wall pieces and dimension lines, no Rundgang,
    only the sliding door (#134) moving."""
    out = tmp_path / "elternbad.glb"
    subprocess.run([sys.executable, str(ROOT / "code" / "export_gltf.py"), str(out), "--elternbad"], check=True)
    data = out.read_bytes()
    jlen = struct.unpack_from("<I", data, 12)[0]
    g = json.loads(data[20:20 + jlen])
    assert {"Elternbad_Waende", "Elternbad_Sanitaer", "Elternbad_Fliesen"} <= {n["name"] for n in g["nodes"]}
    assert not any(k in n["extras"] for n in g["nodes"] for k in ("swing", "crank", "fold"))
    assert {n["name"] for n in g["nodes"] if "slide" in n["extras"]} == {"Elternbad_Schiebetuer"}
    bp = house_core.build_elternbad()
    house_core.build()
    ex = g["scenes"][0]["extras"]
    assert len(ex["dims"]) == len(bp.dims) and "tour" not in ex


def test_schrankbett_export(tmp_path):
    """--schrankbett: the wall bed sub-model with its wall pieces and dimension lines, no Rundgang; the
    bed (origin on its hinge axis) folds -90 deg about x (glTF x) on the lift clock (extras.crank)."""
    out = tmp_path / "schrankbett.glb"
    subprocess.run([sys.executable, str(ROOT / "code" / "export_gltf.py"), str(out), "--schrankbett"], check=True)
    data = out.read_bytes()
    jlen = struct.unpack_from("<I", data, 12)[0]
    g = json.loads(data[20:20 + jlen])
    names = {n["name"] for n in g["nodes"]}
    assert {"Schrankbett_Moebel", "Schrankbett_Klappbett", "Schrankbett_Waende"} <= names
    crank = {n["name"]: n["extras"]["crank"] for n in g["nodes"] if "crank" in n["extras"]}
    assert sorted(crank) == ["Schrankbett_Klappbett", "Schrankbett_Klappfuesse"]
    assert crank["Schrankbett_Klappbett"][:3] == [1, 0, 0]
    assert crank["Schrankbett_Klappbett"][3] == pytest.approx(-math.pi / 2)          # towards the north wall
    bp = house_core.build_schrankbett()
    house_core.build()
    node = next(n for n in g["nodes"] if n["name"] == "Schrankbett_Klappbett")
    px, py, pz = bp.pivot["Schrankbett_Klappbett"]
    assert node["translation"] == pytest.approx([px, pz, -py])                     # origin on the hinge axis
    feet = next(n for n in g["nodes"] if n["name"] == "Schrankbett_Klappfuesse")    # fold onto the underside
    (hx, hy, hz), _, deg = bp.fold["Schrankbett_Klappfuesse"]
    assert feet["extras"]["fold"] == pytest.approx([hx - px, hz - pz, -(hy - py), 1, 0, 0, math.radians(deg)])
    ex = g["scenes"][0]["extras"]
    assert len(ex["dims"]) == len(bp.dims) and "tour" not in ex


def test_regal_export(tmp_path):
    """--regal: the "Schrank im Büro" sub-model with its wall pieces and dimension lines, no Rundgang,
    nothing sliding; the Büro door swings."""
    out = tmp_path / "regal.glb"
    subprocess.run([sys.executable, str(ROOT / "code" / "export_gltf.py"), str(out), "--regal"], check=True)
    data = out.read_bytes()
    jlen = struct.unpack_from("<I", data, 12)[0]
    g = json.loads(data[20:20 + jlen])
    assert {n["name"] for n in g["nodes"]} == {"Regal_Moebel", "Regal_Waende", "Regal_Fenster_Tueren",
                                              "Regal_Innentueren", "Regal_Laeden", "Regal_Buerotuer", "Regal_Laeden_Querbretter",
                                              "Regal_Boden", "Regal_Bodenbelag"}
    assert not any("slide" in n["extras"] for n in g["nodes"])
    swing = {n["name"]: round(n["extras"]["swing"], 6) for n in g["nodes"] if "swing" in n["extras"]}
    assert swing == {"Regal_Buerotuer": round(math.pi / 2, 6)}
    assert all("translation" in n for n in g["nodes"] if n["name"] in swing)       # origin at the hinge
    bp = house_core.build_regal()
    house_core.build()
    ex = g["scenes"][0]["extras"]
    assert len(ex["dims"]) == len(bp.dims) and "tour" not in ex

def test_routes_and_spots_in_scene_extras(glb):
    """The viewer's extra routes (all but the film's, which stays extras.tour) and its Standpunkte."""
    import tour
    ex = glb["gltf"]["scenes"][0]["extras"]
    assert [r["name"] for r in ex["routes"]] == [n for n, _ in tour.ROUTES[1:]]
    for r, (_, route) in zip(ex["routes"], tour.ROUTES[1:]):
        keys = tour.build_tour(route)
        assert len(r["frames"]) == len(keys)
        for got, want in zip(r["frames"][::97], keys[::97]):
            assert len(got) == 6 and all(abs(a - b) < 1e-4 for a, b in zip(got, want))
    assert [s["name"] for s in ex["spots"]] == [s[0] for s in tour.SPOTS]
    assert ex["spots"][0] == {"name": "Von Südosten", "group": "Außen", "entries": ["haus"],
                              "cam": [33, -24, 13], "at": [7.4, 6.4, 3.2], "fov": 28}


def test_no_layout_extras(glb):
    """Issue #34: one EG layout: no node carries extras.variant, the scene no wall_light_variant."""
    gltf = glb["gltf"]
    assert not [n["name"] for n in gltf["nodes"] if "variant" in n.get("extras", {})]
    assert "wall_light_variant" not in gltf["scenes"][0]["extras"]


def test_layers_and_drains_in_the_house_export(glb):
    """#148: node extras.layer (absent = outside the layers), scene extras.drains (points, not meshes)."""
    assert node(glb, "EG_Moebel")["extras"]["layer"] == "moebel"
    assert node(glb, "EG_Sanitaer")["extras"]["layer"] == "einbauten"
    assert node(glb, "EG_Waende")["extras"]["layer"] == "haus"
    assert "layer" not in node(glb, "Gelaende")["extras"]
    drains = glb["gltf"]["scenes"][0]["extras"]["drains"]
    assert len(drains) == len(BP.drains) == 20
    assert {"kind", "at", "level"} <= set(drains[0])
    assert all("Drain" not in n["name"] for n in house_nodes(glb))


def test_house_export_has_extras_layers(glb, tmp_path):
    """#148: scene.extras.layers = the core's LAYERS (key, title, default look, looks), in menu order; a sub-model has the layers present on its page."""
    layers = glb["gltf"]["scenes"][0]["extras"]["layers"]
    assert [l["key"] for l in layers] == ["haus", "einbauten", "moebel", "wasser"]
    assert [l["default"] for l in layers] == ["skizze", "skizze", "aus", "aus"]
    assert [l["title"] for l in layers] == ["Haus", "Einbauten", "Möbel", "Wasser"]
    assert layers[0]["looks"] == layers[1]["looks"] == layers[2]["looks"] == ["skizze", "massen", "detail"]
    assert layers[3]["looks"] == ["ein"]
    assert layers == BP.layer_list
    out = tmp_path / "bad.glb"
    subprocess.run([sys.executable, str(ROOT / "code" / "export_gltf.py"), str(out), "--bad"], check=True)
    data = out.read_bytes()
    g = json.loads(data[20:20 + struct.unpack_from("<I", data, 12)[0]])
    assert [l["key"] for l in g["scenes"][0]["extras"]["layers"]] == ["haus", "einbauten", "moebel", "wasser"]   # #148: sub-models too
    assert next(n for n in g["nodes"] if n["name"] == "Bad_Sanitaer")["extras"]["layer"] == "einbauten"
    assert next(n for n in g["nodes"] if n["name"] == "Bad_Moebel")["extras"]["layer"] == "moebel"
    assert g["scenes"][0]["extras"]["drains"]
