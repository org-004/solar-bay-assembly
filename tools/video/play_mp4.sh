#!/bin/bash
# play_mp4.sh NAME OUT.mp4 SIZE(WxH) SPEED FROM TO WIDTH [viewer camera options...]
#
# A video of the committed plan of a layout, from schedule time FROM to TO (in
# seconds), played SPEED schedule seconds per second of the video: what
# play_gif.sh records, kept as H.264 at 30 frames a second and in full colour
# in place of a 720 px GIF of 10 frames a second and 64 colours. It runs
# //layout:viewer_layout NAME --play with --no-overlay and the camera options
# that follow WIDTH (--lookat, --distance, --azimuth, --elevation), records the
# window at SIZE to a raw file at 30 frames a second of viewer time, stops
# after (TO - FROM) / SPEED seconds, and scales the frames down to WIDTH pixels
# wide (record larger than WIDTH: the scaling smooths the edges). The raw file
# is removed. Prints the video's duration, size and frames, and its size in
# bytes, for example
#
#   tools/video/play_mp4.sh rover_cell_line_k docs/rover-cell-line-k/module.mp4 1920x1200 1 46.0 65.2 1280 \
#       --lookat 0.0,-0.86,1.6 --distance 4.0 --azimuth 215 --elevation 2
#
# V is the directory for the raw file and the log (default $HOME/video; never
# a memory-backed /tmp; a second of 1920x1200 is 207 MB). REC_DISPLAY is the X
# display (default :7, an Xvfb started with:
# Xvfb :7 -screen 0 1920x1200x24 +extension GLX &).
set -e
if [ $# -lt 7 ]; then
  echo "usage: $0 NAME OUT.mp4 WxH SPEED FROM TO WIDTH [viewer camera options...]" >&2
  exit 2
fi
V=${V:-$HOME/video}; mkdir -p "$V"
name=$1; out=$(realpath -m "$2"); size=$3; speed=$4; from=$5; to=$6; width=$7; shift 7
raw=$V/play_$$.raw
cd "$(dirname "$0")/../.."
export PATH=$HOME/.local/bin:$PATH
quit=$(awk -v f="$from" -v t="$to" -v s="$speed" 'BEGIN { printf "%.4f", (t - f) / s }')
DISPLAY=${REC_DISPLAY:-:7} timeout 3000 bazel run --config=opt --config=agent //layout:viewer_layout -- \
  "$name" --play --speed "$speed" --from-time "$from" --to-time "$to" --no-overlay \
  --size $size --record $raw --fps 30 --quit-at "$quit" "$@" > "$V/play_$$.log" 2>&1 \
  || { tail -5 "$V/play_$$.log"; rm -f $raw; exit 1; }
mkdir -p "$(dirname "$out")"
ffmpeg -loglevel error -y -f rawvideo -pix_fmt rgb24 -video_size $size -framerate 30 -i $raw \
  -vf "scale=$width:-2:flags=lanczos" -c:v libx264 -preset slow -crf 23 -pix_fmt yuv420p \
  -movflags +faststart -an "$out"
rm -f $raw
ffprobe -v error -show_entries format=duration,size:stream=width,height,nb_frames -of compact "$out"
stat -c "%s bytes" "$out"
