---
name: film-render
description: Make the Rundgang film — the viewer's capture (`just film`, live) or the Blender render (dormant) — with commands, frame paths and mp4 naming. Use when asked to render, capture or encode the film.
---

**The Blender render is dormant** (issue #35): `frechenlehen.blend` is frozen at `7805879` and not rebuilt since, so a render from it shows the house of that commit. Re-enable Blender first (`CLAUDE.md` › Running › Blender backend). The live film is the viewer's (`just film`, below).

Blender film render (dormant; headless, ~1 s/frame, 1280×720, 25 fps, EEVEE; output settings are set by `film.py` and stored in the file):

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b frechenlehen.blend -a > tmp/render-$(date +%Y%m%d-%H%M%S).log 2>&1
```

Frames go to `tmp/film/frame_####.png` (ffmpeg is installed). The viewer's Rundgang film is made with `just film` (capture with `web/film.mjs` to `tmp/film_web/`, encode to `tmp/YYYY-MM-DD_frechen_rundgang_threejs.mp4`, upload to YouTube unlisted, point the README's film link at it, commit and push the README; steps: `just film-capture`, `film-encode`, `film-publish [file]`; the film never goes into git, issue #80). The capture uses `?hires=on`, which turns off the viewer's speed shortcuts — light pool, pixel-ratio cap, no grass indoors —, so every frame is full quality. The film is an evening walk; `node film.mjs <url> <first> <last> tag` captures the same film by daylight to `tmp/film_web_tag/`. Rendered films are named `YYYY-MM-DD_frechen_rundgang_blender.mp4` and `YYYY-MM-DD_frechen_rundgang_threejs.mp4` (render date, in `tmp/`, git-ignored; H.264, yuv420p, 25 fps). A headless render reads the file as saved when it starts, so save first and restart it after model changes.

On the Linux computer (no `just`, no `ffmpeg`) run the recipes' steps by hand: `node film.mjs <url> <first> <last>` in **two** halves, the second started once the first writes frames (started together, or three at once, the first picture runs into its 30 s limit); about 35 min. `ffmpeg` comes with `pip install imageio-ffmpeg` in a venv outside the repo.
