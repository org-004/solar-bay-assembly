#!/bin/bash
# closeups.sh [VERSION|LAYOUT]     the README's two close-ups of a registered version (default: the chosen one)
#
# Records, from the version's committed plan played back at its own speed (viewer_layout --play, not physics),
# docs/closeups/rail.gif (a rail held at its place while its strap is tightened from below) and
# docs/closeups/module.gif (a module set on its rails and riveted from below), 720 px wide at 25 frames a
# second, and writes what they are of into docs/closeups/closeups.json (the version, its plan's sha256, the
# windows, cameras and commands). The time windows come from the plan and the cameras from the layout's own
# stations by one rule for every layout (tools/video/closeups.py frame), and the layout's shade structure is not
# drawn (--dress). A layout or plan the rule cannot frame is refused with what is missing; a GIF at or over
# 4,000,000 bytes is refused.
#
# tools/evolution/promote.sh runs it for the version it makes chosen; tools/evolution/pages.py shows the
# close-ups in the README while the record names the chosen version. Only the chosen version's close-ups are
# kept in the tree: each run overwrites the two GIFs.
#
# Needs Bazel, an X display with GLX and ffmpeg: V and REC_DISPLAY are play_gif.sh's (an Xvfb on :7, which this
# starts if nothing answers there and stops after). COLORS (default 64) is the GIFs' palette. About 4 min
# with the viewer built (rendering at 1440x900, raw frames ~100 MB a second under $V).
set -euo pipefail
cd "$(dirname "$0")/../.."
V=${V:-$HOME/video}; mkdir -p "$V"; export V
commit=${COMMIT:-$(git rev-parse --short=7 HEAD)}
colors=${COLORS:-64}
size=1440x900
frame=$V/closeups_frame.json; dress=$V/closeups_dress.json
python3 -I -B tools/video/closeups.py frame ${1:-} --dress "$dress" > "$frame"

started=""
disp=${REC_DISPLAY:-:7}
if [ ! -e "/tmp/.X11-unix/X${disp#:}" ]; then
  Xvfb "$disp" -screen 0 1920x1200x24 +extension GLX > "$V/closeups_xvfb.log" 2>&1 &
  started=$!
  sleep 2
fi
trap '[ -n "$started" ] && kill "$started" 2> /dev/null || true' EXIT

mkdir -p docs/closeups
for kind in rail module; do
  read -r gif from to fps cam < <(python3 -I -B -c 'import json, sys
f = json.load(open(sys.argv[1]))["films"][sys.argv[2]]
print(f["gif"], f["from_s"], f["to_s"], f["frames_a_second"], " ".join(f["camera"]))' "$frame" "$kind")
  echo "closeups: $kind: tools/video/play_gif.sh <layout> $gif $size 1 $from $to $colors $cam --dress <shade hidden>"
  # shellcheck disable=SC2086
  GIF_FPS=$fps tools/video/play_gif.sh "$(python3 -I -B -c 'import json,sys; print(json.load(open(sys.argv[1]))["layout"])' "$frame")" \
    "$gif" $size 1 "$from" "$to" "$colors" $cam --dress "$dress" | tail -1
  bytes=$(stat -c %s "$gif")
  if [ "$bytes" -ge 4000000 ]; then
    echo "closeups: refused: $gif is $bytes bytes, not under 4,000,000 (try a smaller COLORS)" >&2
    exit 1
  fi
done
python3 -I -B tools/video/closeups.py record "$frame" "$commit"
rm -f "$frame" "$dress"
