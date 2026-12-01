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
