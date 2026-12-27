"""The leaves a click opens and closes in the viewer (house_core.OPENABLE → glTF extras → web/src/openable.js)."""
import json
import math
import struct
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "code"))
import export_gltf  # noqa: E402
import house_core  # noqa: E402

BP = house_core.build()
OPENINGS = [dict(o) for o in house_core.OPENINGS]      # a later sub-model build clears the list


def points(o, turned=False):
    """The leaf's vertices per Part [(material, [points])], as built or turned to its other state (turned 0.5: halfway)."""
    g, parts = BP.geo[o["key"]], BP.parts[o["key"]]
    a, (px, py, _) = math.radians(o["deg"]) * turned, o["hinge"]
    c, s = math.cos(a), math.sin(a)
    out = []
    for first, n in parts[o["parts"][0]:o["parts"][1]]:
        vs = [g["v"][i] for i in sorted({i for f in g["f"][first:first + n] for i in f})]
        out.append((g["m"][first], [(px + c * (x - px) - s * (y - py), py + s * (x - px) + c * (y - py), z) for x, y, z in vs]))
    return out


def centre(o, turned=False):
    vs = [p for _, ps in points(o, turned) for p in ps]
    return [(min(v[k] for v in vs) + max(v[k] for v in vs)) / 2 for k in range(3)]


def test_every_window_and_glazed_door_opens_into_the_room():
    for op in OPENINGS:
        if op["kind"] == "I":
            continue
        u, t = (0, 1) if op["ax"] == "x" else (1, 0)
        mine = [o for o in BP.openable if o["key"][1].endswith("_Fenster_Tueren") and op["a"] < centre(o)[u] < op["b"]
                and abs(centre(o)[t] - op["face"]) < 0.5 and op["sill"] < centre(o)[2] < op["head"]]
        assert mine, op
        assert len({o["opening"] for o in mine}) == 1                         # one click opens the whole window
        assert sum(m == "Glas" for o in mine for m, _ in points(o)) == len(mine)      # a pane each
        into = -1 if op["face"] > 5 else 1
        for o in mine:
            assert abs(o["deg"]) == pytest.approx(90)
            assert (centre(o, True)[t] - centre(o)[t]) * into > 0.05, (op, o)


def test_every_door_leaf_is_openable_or_an_object_that_swings():
    swinging = [BP.pivot[n] for n in BP.swing]
    for d in BP.doors:
        (x0, y0), (x1, y1) = d["leaf"]
        own = any(x0 - 0.2 < p[0] < x1 + 0.2 and y0 - 1.2 < p[1] < y1 + 1.2 for p in swinging)
        mine = [o for o in BP.openable if x0 - 0.01 < centre(o)[0] < x1 + 0.01 and y0 - 0.01 < centre(o)[1] < y1 + 0.01
                and abs(centre(o)[2] - d["z"] - 1.05) < 0.3]
        assert mine or own, d
        for o in mine:
            if o["key"][1] != "EG_Haustuer":                                  # built open: the other state is in the lining
                cx, cy = (d["hinge"][k] + d["closed"][k] * d["w"] / 2 for k in (0, 1))
                assert math.dist(centre(o, True)[:2], (cx, cy)) < 0.06, (d, o)


def test_a_half_turn_sweeps_through_the_room():
    """A door built flat on its wall passes the room side of the wall halfway, not the wall."""
    flat = 0
    for d in BP.doors:
        (x0, y0), (x1, y1) = d["leaf"]
        for o in BP.openable:
            if abs(o["deg"]) == pytest.approx(180) and x0 < centre(o)[0] < x1 and y0 < centre(o)[1] < y1 and abs(centre(o)[2] - d["z"] - 1.05) < 0.3:
                flat += 1
                c, h = centre(o, 0.5), o["hinge"]
                assert (c[0] - h[0]) * d["open"][0] + (c[1] - h[1]) * d["open"][1] > d["w"] / 2 - 0.1, (d, o)
    assert flat >= 6


def test_entrance_and_annex_door():
    front = next(o for o in BP.openable if o["key"][1] == "EG_Haustuer")
    assert front["parts"] == (0, len(BP.parts[front["key"]])) and centre(front, True)[0] < centre(front)[0] - 0.3   # inwards
    shed = next(o for o in BP.openable if o["key"][1] == "EG_Anbau")
    assert {m for m, _ in points(shed)} == {"Tuer", "Eisen"} and centre(shed, True)[0] < centre(shed)[0] - 0.3      # outwards


def test_a_turned_leaf_stays_clear_of_walls():
    """No vertex and no box centre of a turned leaf lies in a wall box."""
    walls = {c: [] for c in ("EG", "OG")}
    for (c, n), g in BP.geo.items():
        if n in ("EG_Waende", "OG_Waende", "EG_Anbau"):
            for first, k in BP.parts[(c, n)]:
                if g["m"][first] == "Putz" and k == 6:
                    vs = [g["v"][i] for f in g["f"][first:first + k] for i in f]
                    walls[c].append([(min(v[i] for v in vs) + 0.004, max(v[i] for v in vs) - 0.004) for i in range(3)])
    for o in BP.openable:
        for m, ps in points(o, True):
            for p in ps + [[sum(q[i] for q in ps) / len(ps) for i in range(3)]]:
                assert not any(all(lo < p[i] < hi for i, (lo, hi) in enumerate(b)) for b in walls[o["key"][0]]), (o, m, p)


@pytest.fixture(scope="module")
def gltf(tmp_path_factory):
    path = tmp_path_factory.mktemp("glb") / "h.glb"
    export_gltf.export(str(path), BP)
    raw = path.read_bytes()
    n = struct.unpack("<I", raw[12:16])[0]
    return json.loads(raw[20:20 + n]), raw[28 + n:]


def test_the_index_ranges_hold_exactly_the_leaf(gltf):
    g, blob = gltf
    leaves = g["scenes"][0]["extras"]["openable"]
    assert len(leaves) == len(BP.openable) > 60
    got = [[] for _ in leaves]

    def read(i, fmt, n):
        a = g["accessors"][i]
        v = g["bufferViews"][a["bufferView"]]
        return list(struct.iter_unpack("<" + fmt * n, blob[v.get("byteOffset", 0):][:a["count"] * 4 * n]))
    for node in g["nodes"]:
        for p in g["meshes"][node["mesh"]]["primitives"]:
            for k, start, count in p.get("extras", {}).get("leaves", []):
                assert leaves[k]["node"] == node["name"]
                pos, idx = read(p["attributes"]["POSITION"], "f", 3), read(p["indices"], "I", 1)
                tr = node.get("translation", (0, 0, 0))
                got[k] += [tuple(a + b for a, b in zip(pos[i[0]], tr)) for i in idx[start:start + count]]
    for o, e, pts in zip(BP.openable, leaves, got):
        want = [(x, z, -y) for _, ps in points(o) for x, y, z in ps]
        for k in range(3):
            assert min(p[k] for p in pts) == pytest.approx(min(w[k] for w in want), abs=1e-4)
            assert max(p[k] for p in pts) == pytest.approx(max(w[k] for w in want), abs=1e-4)
        assert e["turn"] == pytest.approx(math.radians(o["deg"])) and e["opening"] == o["opening"]
