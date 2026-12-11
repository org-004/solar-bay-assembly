#!/bin/bash
# OWNER_WORDS="the owner's words" landing_films.sh [cell] [module] [site]     the landing page's videos
#
# C18 (the owner, 2026-12-10; task 495): the page's films change only on the owner's word. Without
# OWNER_WORDS this refuses and writes nothing under docs/landing/; with them it records the films,
# then writes the words, the date (OWNER_DATE, default today) and each new film's and poster's
# sha256 into docs/landing/approved.json (tools/landing/approved.py record), which the page's test
# holds the films to. No job passes them: the publish job records the README's films only.
#
# Records, from the committed plan of the version rover_cell/versions.json marks chosen, the
# videos tools/landing/build.py shows in place of GIFs of 10 frames a second, and writes what
# each is a recording of into docs/landing/films.json.
#
#   cell     one bay from tube in to bay out, 8 schedule seconds a second   docs/landing/cell.mp4
#   module   modules set and riveted, at the plan's own speed               docs/landing/module.mp4
#
#   site     the reference site filling with bays, from a record of the site     docs/landing/site.mp4
#            model at the commit checked out, in the page's palette, looping
#            with no held last frame (site/site_film.py --palette blueprint)
#
# Each is 1,280 px wide, 30 frames a second, H.264 (tools/video/play_mp4.sh; the site's by
# site_film.py), with a poster frame (.jpg) beside it. With no argument the cell's two are
# recorded. The site's film carries its run's figures in its frames; when they are no longer the
# page's, the page names the run and the figures it is of (tools/landing/build.py).
# OWNER_WORDS=... tools/video/site_film.sh records it with the record it has just made (SITE_RECORD).
#
# VERSION=vNN records that registered version in place of the chosen one (the owner's word:
# the design the project is moving to). Its entries then say pinned. The page shows every film
# whichever version is chosen and says which version each is of.
#
# The module film's window, camera and words are chosen by hand for each layout (the case
# below): a layout without them is refused. The placement's film is the field placement's and
# is recorded at the commit of field_placement/recording.json: its entry in films.json holds
# its commands.
#
# COMMIT names the commit when the tree is not a git checkout. V and REC_DISPLAY are
# play_mp4.sh's (an Xvfb on :7).
set -e
cd "$(dirname "$0")/../.."
[ $# -eq 0 ] && set -- cell module
if [ -z "$(printf '%s' "${OWNER_WORDS:-}" | tr -d '[:space:]')" ]; then
  echo "landing_films: refused: the landing page's films and design change only on the owner's word (C18)." >&2
  echo "landing_films: pass the owner's words that approve recording $* again: OWNER_WORDS=\"...\" $0 $*;" >&2
  echo "landing_films: they are written into docs/landing/approved.json with the new films' sha256." >&2
  exit 3
fi
for what in "$@"; do
  case $what in cell|module|site) ;; *) echo "usage: OWNER_WORDS=... $0 [cell] [module] [site]" >&2; exit 2 ;; esac
done
commit=${COMMIT:-$(git rev-parse --short=7 HEAD)}
CELL_SPEED=8
SITE_SECONDS=24
CELL_CAMERA="--lookat 0,0,1.0 --distance 12 --azimuth 215 --elevation -24"

read -r version layout sha planned chosen < <(python3 -I -B - "${VERSION:-}" <<'PY'
import json, sys
reg = json.load(open("rover_cell/versions.json"))
chosen = [x for x in reg["versions"] if x["status"] == "chosen"]
if len(chosen) != 1:
    raise SystemExit("landing_films: %d chosen versions" % len(chosen))
v = [x for x in reg["versions"] if x["id"] == (sys.argv[1] or chosen[0]["id"])]
if not v:
    raise SystemExit("landing_films: no version %s in rover_cell/versions.json" % sys.argv[1])
v = v[0]
plan = json.load(open(v["plan"]["path"]))
print(v["id"], plan["layout"], v["plan"]["sha256"], plan["bay_planned_s"], chosen[0]["id"])
PY
)
[ -n "$chosen" ] || exit 1
pinned=""; [ "$version" != "$chosen" ] && pinned=yes

MODULE_FROM=""
case $layout in
  rover_cell_line_k)
    MODULE_FROM=47.0; MODULE_TO=69.5; MODULE_POSTER=11.0
    MODULE_CAMERA="--lookat 0.0,-0.9,1.5 --distance 5.6 --azimuth 140 --elevation 2"
    MODULE_SHOWS="modules 2 and 1 of bay 0, each set by its own arm and riveted from below, tack then finish"
    MODULE_CAPTION="Two arms each set a module on its rails and hold it while two smaller arms below set its first rivets, then let go." ;;
  rover_cell_line_k_seat_rails_round)
    MODULE_FROM=33.0; MODULE_TO=54.5; MODULE_POSTER=8.6
    MODULE_CAMERA="--lookat 0.0,-0.9,1.5 --distance 5.6 --azimuth 140 --elevation 2"
    MODULE_SHOWS="modules 2 and 1 of bay 0, each carried by its own arm through rounded corners and riveted from below as it seats, tack then finish"
    MODULE_CAPTION="Two arms each carry a module to its rails in one smooth move. Two smaller arms below are at its holes as it seats and set its first rivets, then the arm lets go." ;;
  rover_cell_line_n)
    MODULE_FROM=53.0; MODULE_TO=72.0; MODULE_POSTER=10.5
    MODULE_CAMERA="--lookat 0.0,-1.6,1.5 --distance 4.6 --azimuth 215 --elevation 2"
    MODULE_SHOWS="modules 2 and 1 of bay 0 set as a pair by one arm and riveted from below, tack then finish"
    MODULE_CAPTION="One arm sets two modules at a time on their rails and holds them while four smaller arms below set the first rivets, then lets go." ;;
esac
mkdir -p docs/landing

record() {   # KEY SPEED FROM TO POSTER_AT SHOWS CAPTION camera...
  local key=$1 speed=$2 from=$3 to=$4 poster=$5 shows=$6 caption=$7; shift 7
  local cmd="tools/video/play_mp4.sh $layout docs/landing/$key.mp4 1920x1200 $speed $from $to 1280 $*"
  echo "landing_films: $key: $cmd"
  POSTER_AT=$poster $cmd
  python3 -I -B - "$key" "$version" "$layout" "$sha" "$commit" "$speed" "$from" "$to" "$shows" \
    "POSTER_AT=$poster $cmd" "$pinned" "$caption" <<'PY'
import json, os, sys
key, version, layout, sha, commit, speed, t0, t1, shows, cmd, pinned, caption = sys.argv[1:]
path = "docs/landing/films.json"
doc = {"films": {}}
if os.path.isfile(path):
    with open(path, encoding="utf-8") as f:
        doc = json.load(f)
film = {
    "video": "docs/landing/%s.mp4" % key, "poster": "docs/landing/%s.jpg" % key,
    "version": version, "layout": layout, "plan_sha256": sha, "recorded_at": commit,
    "schedule_seconds_a_second": float(speed), "from_s": float(t0), "to_s": float(t1),
    "shows": shows + ", the committed plan played back (viewer_layout --play, not physics)", "command": cmd,
}
if pinned:
    film["pinned"] = True
if caption:
    film["caption"] = caption
doc["films"][key] = film
with open(path, "w", encoding="utf-8", newline="\n") as f:
    f.write(json.dumps(doc, indent=2, sort_keys=True) + "\n")
PY
}

for what in "$@"; do
  case $what in
    cell)
      poster=$(awk -v t="$planned" -v s="$CELL_SPEED" 'BEGIN { printf "%.1f", t / s / 2 }')
      record cell $CELL_SPEED 0 "$planned" "$poster" "one bay of nine modules from tube in to bay out" "" \
        $CELL_CAMERA ;;
    module)
      if [ -z "$MODULE_FROM" ]; then
        echo "landing_films: no window, camera and words for the module film of $layout; choose them" >&2
        exit 1
      fi
      record module 1 $MODULE_FROM $MODULE_TO $MODULE_POSTER "$MODULE_SHOWS" "$MODULE_CAPTION" $MODULE_CAMERA ;;
    site)
      V=${V:-$HOME/video}; mkdir -p "$V"
      rec=${SITE_RECORD:-}
      if [ -z "$rec" ]; then
        inputs="site interfaces/rover_envelope.json rover_cell/versions.json rover_cell/scores field_placement/records"
        # shellcheck disable=SC2086
        if [ -z "${FILMS_IN_PUBLISH:-}" ] && [ -n "$(git status --porcelain --untracked-files=no -- $inputs)" ]; then
          echo "landing_films: the site model or its inputs have uncommitted changes; commit them first" >&2
          exit 1
        fi
        rec=$V/landing_site.jsonl.gz
        python3 -B site/site_run.py --record "$rec" > "$V/landing_site.txt"
        python3 -B site/site_check.py "$rec"
      fi
      python3 -B site/site_film.py "$rec" --palette blueprint --hold 0 --seconds $SITE_SECONDS \
        --mp4 "$V/landing_site.mp4" --json "$V/landing_site.json" --raw "$V" \
        --command "tools/video/landing_films.sh site"
      ffmpeg -loglevel error -y -i "$V/landing_site.mp4" -vf "scale=1280:-2:flags=lanczos" -c:v libx264 \
        -preset slow -crf 24 -pix_fmt yuv420p -movflags +faststart -an docs/landing/site.mp4
      ffmpeg -loglevel error -y -ss $((SITE_SECONDS / 2)) -i docs/landing/site.mp4 -frames:v 1 -q:v 4 \
        docs/landing/site.jpg
      ffprobe -v error -show_entries format=duration,size:stream=width,height,nb_frames -of compact \
        docs/landing/site.mp4
      python3 -I -B - "$V/landing_site.json" "$SITE_SECONDS" <<'PY'
import json, os, sys
shown = json.load(open(sys.argv[1], encoding="utf-8"))
path = "docs/landing/films.json"
doc = {"films": {}}
if os.path.isfile(path):
    with open(path, encoding="utf-8") as f:
        doc = json.load(f)
doc["films"]["site"] = {
    "video": "docs/landing/site.mp4", "poster": "docs/landing/site.jpg",
    "recorded_at": shown["commit"], "version": shown["version"], "case": shown["case"],
    "modules_per_day": shown["modules_per_day"], "days": shown["days"],
    "palette": "blueprint", "seconds": float(sys.argv[2]), "frames_a_second": 30.0,
    "shows": "the reference site filling with bays from above, the site model's record played back "
             "(site/site_film.py), looping with no held last frame",
    "command": "tools/video/landing_films.sh site",
}
with open(path, "w", encoding="utf-8", newline="\n") as f:
    f.write(json.dumps(doc, indent=2, sort_keys=True) + "\n")
PY
      ;;
  esac
  OWNER_DATE=${OWNER_DATE:-$(date +%F)}
  python3 -B tools/landing/approved.py record --words "$OWNER_WORDS" --date "$OWNER_DATE" \
    "docs/landing/$what.mp4" "docs/landing/$what.jpg"
done
