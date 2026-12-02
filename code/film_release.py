"""Frechenlehen – releasing the Rundgang film (used by `just film-publish`, pure Python, no bpy).

The film lives on YouTube, not in the repo (issue #80). `just film-publish` uploads it (unlisted)
and points the README's film link at the upload with set_link().

A film is titled "Frechenlehen – Rundgang <version id> <version name>" (issue #126): the version is the newest plan
version (versionen/versionen.json) up to the film's date (none: the date); the second film of a version gets
" #2", and so on.

CLI:  film_release.py link <readme> <url>
      film_release.py title <date> <versionen.json>   (the title of a new film; asks yt for the existing ones)
      film_release.py retitle <versionen.json>        (dry run: id -> new title of the existing Rundgang uploads)
"""
import json, re, subprocess, sys
from pathlib import Path

LINK = re.compile(r"(\[▶ Film: Rundgang durchs Haus\]\()([^)]*)(\))")


def set_link(text, url):
    """text with the one film link pointing at url; ValueError when there is not exactly one."""
    new, n = LINK.subn(lambda m: m.group(1) + url + m.group(3), text)
    if n != 1:
        raise ValueError(f"expected one film link, found {n}")
    return new

PREFIX = "Frechenlehen – Rundgang "
YT = Path.home() / ".claude/skills/youtube/yt"


def title(film_date, versions, existing):
    """YouTube title of the film of film_date; existing = titles already on the channel (others are ignored)."""
    ok = [v for v in versions if v["id"] <= film_date]
    if ok:
        v = max(ok, key=lambda v: v["id"])
        base = f"{PREFIX}{v['id']} {v['name']}"
    else:
        base = PREFIX + film_date
    n = sum(t == base or re.fullmatch(re.escape(base) + r" #\d+", t) is not None for t in existing)
    return f"{base} #{n + 1}" if n else base


def retitle(videos, versions):
    """[(id, new title)] for the Rundgang uploads (title date >= the first version), numbered oldest first."""
    first = min(v["id"] for v in versions)
    films = [v for v in videos if v["title"].startswith(PREFIX) and v["title"][len(PREFIX):][:10] >= first]
    out, done = [], []
    for v in sorted(films, key=lambda v: v["published"]):
        t = title(v["title"][len(PREFIX):][:10], versions, done)
        done.append(t)
        out.append((v["id"], t))
    return out


def _channel():
    return json.loads(subprocess.run([str(YT), "list", "-n", "50"], check=True, capture_output=True, text=True).stdout)


if __name__ == "__main__":
    cmd, *rest = sys.argv[1:] or [""]
    if cmd == "link" and len(rest) == 2:
        readme = Path(rest[0])
        readme.write_text(set_link(readme.read_text(), rest[1]))
    elif cmd == "title" and len(rest) == 2:
        existing = [v["title"] for v in _channel() if v["title"].startswith(PREFIX)]
        print(title(rest[0], json.loads(Path(rest[1]).read_text()), existing))
    elif cmd == "retitle" and len(rest) == 1:
        for vid, t in retitle(_channel(), json.loads(Path(rest[0]).read_text())):
            print(vid, t, sep="\t")
    else:
        sys.exit(__doc__)
