# Frechenlehen recipes. `just film` makes the Rundgang film from the three.js viewer and publishes it.

set shell := ["bash", "-euo", "pipefail", "-c"]

today := `date +%F`
film := "tmp/" + today + "_frechen_rundgang_threejs.mp4"
frames := "tmp/film_web"

# Capture, encode, upload to YouTube (unlisted), point the README's film link at it, commit + push the README
film: film-capture film-encode film-publish

# Capture the viewer's Rundgang frame by frame (~26 min) on the dev server of this checkout
film-capture:
    #!/usr/bin/env bash
    set -euo pipefail
    owner=$(lsof -tiTCP:5377 -sTCP:LISTEN || true)
    started=""
    if [ -n "$owner" ]; then
      cwd=$(lsof -a -p "$owner" -d cwd -Fn | sed -n 's/^n//p')
      [ "$cwd" = "$PWD/web" ] || { echo "port 5377 serves $cwd, not this checkout — stop that server first"; exit 1; }
    else
      (cd web && npm run dev > ../tmp/dev-server-film.log 2>&1 &)
      started=1
      for i in $(seq 1 180); do curl -sf -o /dev/null http://localhost:5377/ && break; sleep 1; done
    fi
    (cd web && npm run blueprint > /dev/null)
    rm -rf {{frames}} && mkdir -p {{frames}}
    log=tmp/film-capture-$(date +%Y%m%d-%H%M%S).log
    echo "capturing, log: $log"
    (cd web && node film.mjs) 2>&1 | tee "$log"
    [ -z "$started" ] || kill "$(lsof -tiTCP:5377 -sTCP:LISTEN)"

# Encode the frames: H.264, 25 fps, constant quality (the film goes to YouTube, not into git)
film-encode:
    #!/usr/bin/env bash
    set -euo pipefail
    n=$(ls {{frames}}/frame_*.png | wc -l | tr -d ' ')
    echo "$n frames -> {{film}}"
    ffmpeg -hide_banner -loglevel error -y -framerate 25 -i {{frames}}/frame_%04d.png -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -movflags +faststart {{film}}
    echo "{{film}}: $(( $(stat -f %z {{film}}) / 1000000 )) MB"

# Upload a film (default: today's) to YouTube, unlisted, point the README's film link at it, commit + push the README
film-publish file=film:
    #!/usr/bin/env bash
    set -euo pipefail
    [ -f "{{file}}" ] || { echo "no film {{file}}: run just film-capture film-encode first"; exit 1; }
    git diff --quiet HEAD -- README.md || { echo "README.md has uncommitted changes"; exit 1; }
    date=$(basename "{{file}}" | cut -c1-10)
    title=$(python3 code/film_release.py title "$date" versionen/versionen.json)
    out=$(~/.claude/skills/youtube/yt upload "{{file}}" -t "$title" -d "Rundgang durchs Haus (Web-Ansicht), $date." -p unlisted)
    echo "$out"
    url=$(python3 -c 'import json, sys; print(json.load(sys.stdin)["url"])' <<< "$out")
    if python3 -c 'import json, sys; sys.exit(0 if json.load(sys.stdin)["locked_private"] else 1)' <<< "$out"; then
      echo "YouTube made the video private: set it to Unlisted in YouTube Studio (link above), or the README link will not play"
    fi
    python3 code/film_release.py link README.md "$url"
    git add README.md
    git commit -q -m "Rundgang-Film vom $date auf YouTube: $url"
    git push -q origin HEAD
    echo "README film link: $url"

# Freeze today's committed code/ and plans/ as a plan version (issue #59): versionen/<date>.tar.gz + versionen.json
version name:
    python3 code/versionen.py freeze "{{name}}"
