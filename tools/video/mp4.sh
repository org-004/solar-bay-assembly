#!/bin/bash
# mp4.sh RAW WxH FPS OUT.mp4 WIDTH [PRE_FILTERS]   raw RGB24 frames -> H.264 video WIDTH px wide
# The sibling of gif.sh for a page that can play video: every frame kept (FPS in, FPS out),
# full colour, scaled down to WIDTH (record larger than WIDTH: the scaling smooths the edges),
# no sound, the index at the front so it plays while it loads.
# CRF (default 23) is x264's quality: lower is sharper and larger.
# PRE_FILTERS (optional) run first, e.g. "trim=start=3:end=20,setpts=PTS-STARTPTS"
# POSTER_AT=S also writes the frame at S seconds as OUT.jpg beside OUT.mp4: the still a page
# shows until the video plays.
set -e
raw=$1; size=$2; fps=$3; out=$4; width=$5; pre=${6:-null}
ffmpeg -loglevel error -y -f rawvideo -pix_fmt rgb24 -video_size $size -framerate $fps -i $raw \
  -vf "$pre,scale=$width:-2:flags=lanczos" -c:v libx264 -preset slow -crf ${CRF:-23} -pix_fmt yuv420p \
  -movflags +faststart -an "$out"
ffprobe -v error -show_entries format=duration,size:stream=width,height,nb_frames -of compact "$out"
if [ -n "$POSTER_AT" ]; then
  ffmpeg -loglevel error -y -ss "$POSTER_AT" -i "$out" -frames:v 1 -q:v 4 "${out%.mp4}.jpg"
  stat -c "%n %s bytes" "${out%.mp4}.jpg"
fi
