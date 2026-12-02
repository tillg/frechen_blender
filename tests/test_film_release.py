"""code/film_release.py: the README's film link that `just film-publish` points at the new YouTube
upload (issue #80: the film lives on YouTube, not in the repo)."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "code"))
import film_release  # noqa: E402


def test_set_link_replaces_the_film_link_only():
    text = ("**[🏠 Haus](https://tillg.github.io/frechen_blender)** · "
            "**[▶ Film: Rundgang durchs Haus](https://youtu.be/OLD)** (der neueste)\n")
    new = film_release.set_link(text, "https://youtu.be/NEW")
    assert new == text.replace("https://youtu.be/OLD", "https://youtu.be/NEW")


def test_set_link_refuses_a_text_without_the_link():
    with pytest.raises(ValueError):
        film_release.set_link("no film here\n", "https://youtu.be/NEW")


def test_the_readme_has_exactly_one_film_link_on_youtube():          # the recipe's anchor
    readme = (ROOT / "README.md").read_text()
    assert len(film_release.LINK.findall(readme)) == 1
    assert film_release.LINK.search(readme).group(2).startswith("https://youtu.be/")


def test_no_film_in_the_repo():
    assert not list(ROOT.glob("*.mp4"))


VERSIONS = [{"id": "2026-11-25", "name": "A"}, {"id": "2026-11-27", "name": "Nach Telko mit Alex"},
            {"id": "2026-12-01", "name": "C"}]
PRE = "Frechenlehen – Rundgang "


def test_title_names_the_newest_version_up_to_the_film_date():
    assert film_release.title("2026-11-27", VERSIONS, []) == PRE + "2026-11-27 Nach Telko mit Alex"
    assert film_release.title("2026-11-29", VERSIONS, []) == PRE + "2026-11-27 Nach Telko mit Alex"
    assert film_release.title("2026-12-02", VERSIONS, []) == PRE + "2026-12-01 C"


def test_title_without_a_version_is_the_date_only():
    assert film_release.title("2026-11-20", VERSIONS, []) == PRE + "2026-11-20"
    assert film_release.title("2026-12-02", [], []) == PRE + "2026-12-02"


def test_title_numbers_further_films_of_the_same_version():
    base = PRE + "2026-11-27 Nach Telko mit Alex"
    assert film_release.title("2026-11-27", VERSIONS, [base]) == base + " #2"
    assert film_release.title("2026-11-27", VERSIONS, [base, base + " #2"]) == base + " #3"


def test_title_numbers_a_film_of_another_day_of_the_same_version():
    base = PRE + "2026-12-01 C"
    assert film_release.title("2026-12-02", VERSIONS, [base]) == base + " #2"


def test_title_ignores_other_titles():
    assert film_release.title("2026-11-27", VERSIONS, ["2026-12-01_work-run", PRE + "2026-11-25 A"]) \
        == PRE + "2026-11-27 Nach Telko mit Alex"


def test_retitle_numbers_all_films_of_one_version_in_upload_order_across_dates():
    vids = [{"id": "c", "title": PRE + "2026-12-02", "published": "2026-12-02T02:00:00Z"},
            {"id": "x", "title": "work-run", "published": "2026-12-01T21:00:00Z"},
            {"id": "b", "title": PRE + "2026-12-01", "published": "2026-12-01T21:06:00Z"},
            {"id": "a", "title": PRE + "2026-11-20", "published": "2026-11-20T10:00:00Z"},
            {"id": "d", "title": PRE + "2026-11-27", "published": "2026-12-01T18:00:00Z"}]
    assert film_release.retitle(vids, VERSIONS) == [
        ("d", PRE + "2026-11-27 Nach Telko mit Alex"),
        ("b", PRE + "2026-12-01 C"),
        ("c", PRE + "2026-12-01 C #2")]
