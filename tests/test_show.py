"""code/show.py: a view URL that frames named objects of the Blueprint (the Show)."""
import math, sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "code"))
import house_core, show  # noqa: E402

FOV, ASPECT = 28.0, 16 / 9


@pytest.fixture(scope="module")
def bp():
    return house_core.build()


def corners(box):
    (x0, y0, z0), (x1, y1, z1) = box
    return [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]


def in_frame(cam, at, p, fov=FOV, aspect=ASPECT):
    """p inside the view frustum of a camera at cam looking at at (z up): written here, not in show.py."""
    sub = lambda a, b: [a[i] - b[i] for i in range(3)]
    dot = lambda a, b: sum(a[i] * b[i] for i in range(3))
    cross = lambda a, b: [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
    unit = lambda a: [c / math.sqrt(dot(a, a)) for c in a]
    f = unit(sub(at, cam))
    r = unit(cross(f, [0, 0, 1]))
    u = cross(r, f)
    d = sub(p, cam)
    depth = dot(d, f)
    ty = math.tan(math.radians(fov / 2))
    return depth > 0 and abs(dot(d, u) / depth) <= ty and abs(dot(d, r) / depth) <= ty * aspect


def test_front_door_is_seen_from_the_east(bp):
    box = show.bbox(bp, ["EG_Haustuer"])
    cam, at, p, cut = show.view(bp, box)
    assert cam[0] > house_core.W_OUT
    assert cut == "all" and p == 4
    assert all(in_frame(cam, at, c) for c in corners(box))


def test_inside_object_cuts_the_storeys_above(bp):
    box = show.bbox(bp, ["EG_Tisch"])
    cam, at, p, cut = show.view(bp, box)
    assert cut == "eg"
    assert cam[2] > box[1][2]
    assert all(in_frame(cam, at, c) for c in corners(box))
    assert show.view(bp, show.bbox(bp, ["OG_Moebel"]))[3] == "noroof"


def test_from_overrides_the_side(bp):
    box = show.bbox(bp, ["EG_Haustuer"])
    cam, at, _, _ = show.view(bp, box, side="w")
    assert cam[0] < at[0] and abs(cam[1] - at[1]) < 1e-6
    cam, at, _, _ = show.view(bp, box, side="n")
    assert cam[1] > at[1] and abs(cam[0] - at[0]) < 1e-6
    assert all(in_frame(cam, at, c) for c in corners(box))


def test_url_matches_the_viewer_format():
    # keys and order as main.js / submodel.js write them, numbers as +n.toFixed(3)
    assert (show.url("house", (1, 2.5, -0.0001), (0.12345, 0, 3), 4, "eg")
            == "http://localhost:5377/?cam=1,2.5,0&at=0.123,0,3&ebenen=haus.detail,einbauten.detail,moebel.detail&sun=1&cut=eg")
    assert (show.url("ofen", (1.5, -2, 1), (0, 0, 0.75))
            == "http://localhost:5377/ofen.html?cam=1.5,-2,1&at=0,0,0.75&ebenen=haus.detail,einbauten.detail,moebel.detail")
    assert "p=" not in show.url("house", (1, 2, 3), (0, 0, 0), 4, "eg").replace("cam=", "")
    assert show.num(0.0625) == "0.063" and show.num(-0.0625) == "-0.063"   # ties: half away from 0


LSOF = """COMMAND   PID     USER   FD   TYPE DEVICE SIZE/OFF      NODE NAME
node    22417 tgartner  cwd    DIR   1,15      640 564230222 {}
"""


def test_server_owner_is_checked():
    repo = "/Users/u/git/frechen_blender2"
    assert show.server_is_ours(LSOF.format(repo + "/web"), repo)
    assert not show.server_is_ours(LSOF.format("/Users/u/git/frechen_blender/web"), repo)
    assert not show.server_is_ours("", repo)
    assert show.server_cwd(LSOF.format("/Users/u/git/frechen_blender/web")) == "/Users/u/git/frechen_blender/web"


def test_p_preset_gives_the_detail_layers_without_moebel():
    assert (show.url("house", (1, 2, 3), (0, 0, 0), 2, "eg")
            == "http://localhost:5377/?cam=1,2,3&at=0,0,0&ebenen=haus.detail,einbauten.detail&cut=eg")
    assert "sun=1" in show.url("house", (1, 2, 3), (0, 0, 0), 3, "eg")
    assert show.url("house", (1, 2, 3), (0, 0, 0), 1, "eg").split("&")[2] == "ebenen=haus.massen,einbauten.massen"
    assert "ebenen" not in show.url("house", (1, 2, 3), (0, 0, 0), 0, "eg")


def test_stage_only_on_the_house_page(capsys):
    with pytest.raises(SystemExit) as e:
        show.main(["--page", "bad", "--p", "2", "--print"])
    assert e.value.code == 2
    err = capsys.readouterr().err
    assert "house page only" in err and "every layer in Detail" in err      # a sub-model URL does carry ebenen=; it is fixed


def test_kueche_page(capsys):
    """The Küche sub-model page (kueche.html) is a --page like the other sub-models."""
    assert show.main(["Kueche_Kueche", "--page", "kueche", "--print"]) == 0
    link = capsys.readouterr().out.strip()
    assert link.startswith("http://localhost:5377/kueche.html?cam=") and link.endswith("&ebenen=haus.detail,einbauten.detail,moebel.detail")
    cam, at = (tuple(map(float, q.split("=")[1].split(","))) for q in link.split("?")[1].split("&")[:2])
    assert cam[1] > at[1] and cam[0] == at[0]      # from the open north (#65: the L's walls are west and south)


def test_gaeste_wc_page(capsys):
    """The Gäste-WC sub-model page (gaeste_wc.html) is a --page, seen from the Flur (north) like the
    drawing's section, not through the south wall (SE)."""
    assert show.main(["GaesteWC_Schuhregal", "--page", "gaeste_wc", "--print"]) == 0
    link = capsys.readouterr().out.strip()
    assert link.startswith("http://localhost:5377/gaeste_wc.html?cam=") and link.endswith("&ebenen=haus.detail,einbauten.detail,moebel.detail")
    cam, at = (tuple(map(float, q.split("=")[1].split(","))) for q in link.split("?")[1].split("&")[:2])
    assert cam[1] > at[1] and cam[0] == at[0]


def test_gaestebad_page(capsys):
    """The Gästebad sub-model page (gaestebad.html) is a --page, seen from above: its four walls stand
    full height round it."""
    assert show.main(["Gaestebad_Sanitaer", "--page", "gaestebad", "--print"]) == 0
    link = capsys.readouterr().out.strip()
    assert link.startswith("http://localhost:5377/gaestebad.html?cam=") and link.endswith("&ebenen=haus.detail,einbauten.detail,moebel.detail")
    cam, at = (tuple(map(float, q.split("=")[1].split(","))) for q in link.split("?")[1].split("&")[:2])
    assert cam[0] == at[0] and cam[2] > at[2] + 3


def test_elternbad_page(capsys):
    """The Bad Nadine & Till sub-model page (elternbad.html, #3) is a --page, seen from above."""
    assert show.main(["Elternbad_Sanitaer", "--page", "elternbad", "--print"]) == 0
    link = capsys.readouterr().out.strip()
    assert link.startswith("http://localhost:5377/elternbad.html?cam=") and link.endswith("&ebenen=haus.detail,einbauten.detail,moebel.detail")
    cam, at = (tuple(map(float, q.split("=")[1].split(","))) for q in link.split("?")[1].split("&")[:2])
    assert cam[0] == at[0] and cam[2] > at[2] + 3


def test_regal_page(capsys):
    """The "Schrank im Büro" sub-model page (regal.html) is a --page, seen from the room (west), facing
    the window, not through the east wall (SE)."""
    assert show.main(["Regal_Moebel", "--page", "regal", "--print"]) == 0
    link = capsys.readouterr().out.strip()
    assert link.startswith("http://localhost:5377/regal.html?cam=") and link.endswith("&ebenen=haus.detail,einbauten.detail,moebel.detail")
    cam, at = (tuple(map(float, q.split("=")[1].split(","))) for q in link.split("?")[1].split("&")[:2])
    assert cam[0] < at[0] and cam[1] == at[1]


def test_schrankbett_page(capsys):
    """The Schrankbett sub-model page (schrankbett.html) is a --page, seen from the room (south),
    facing the wall bed on the north wall (since 2026-11-25)."""
    assert show.main(["Schrankbett_Moebel", "--page", "schrankbett", "--print"]) == 0
    link = capsys.readouterr().out.strip()
    assert link.startswith("http://localhost:5377/schrankbett.html?cam=") and link.endswith("&ebenen=haus.detail,einbauten.detail,moebel.detail")
    cam, at = (tuple(map(float, q.split("=")[1].split(","))) for q in link.split("?")[1].split("&")[:2])
    assert cam[1] < at[1] and cam[0] == at[0]


def test_speis_objects_are_shown_in_erdgeschoss(bp):
    """One EG layout since #34: the Speis / Essen built-ins (former variant Alternativ, #5) are shown in
    the entry Erdgeschoss (cut eg); there is no entry eg_alt any more."""
    names = ["EG_Vorrat"]                                              # (#61: cabinet C and saloon leaves gone; #65: B's back;
                                                                       # #66: the Speistür's sliding leaf)
    assert show.view(bp, show.bbox(bp, names))[3] == "eg"
    assert show.view(bp, show.bbox(bp, ["EG_Speis"]))[3] == "eg"                                  # prefixes
