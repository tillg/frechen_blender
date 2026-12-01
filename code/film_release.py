"""Frechenlehen – releasing the Rundgang film (used by `just film-publish`, pure Python, no bpy).

The film lives on YouTube, not in the repo (issue #80). `just film-publish` uploads it (unlisted)
and points the README's film link at the upload with set_link().

CLI:  film_release.py link <readme> <url>
"""
import re, sys
from pathlib import Path

LINK = re.compile(r"(\[▶ Film: Rundgang durchs Haus\]\()([^)]*)(\))")


def set_link(text, url):
    """text with the one film link pointing at url; ValueError when there is not exactly one."""
    new, n = LINK.subn(lambda m: m.group(1) + url + m.group(3), text)
    if n != 1:
        raise ValueError(f"expected one film link, found {n}")
    return new


if __name__ == "__main__":
    cmd, *rest = sys.argv[1:] or [""]
    if cmd == "link" and len(rest) == 2:
        readme = Path(rest[0])
        readme.write_text(set_link(readme.read_text(), rest[1]))
    else:
        sys.exit(__doc__)
