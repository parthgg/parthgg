#!/usr/bin/env bash
# Rebuild the video from saved frames (minutes). Pass --render to re-render the 3D first (over an hour on 4 CPU cores).
set -euo pipefail
cd "$(dirname "$0")"
PY=${PYTHON:-python3}
if [ "${1:-}" = "--render" ]; then
  $PY tex.py
  for s in 1 2 3 4; do $PY shots.py $s --w 1280 --spp 10; done
fi
$PY audio.py
pids=(); for a in 0 75 150 225; do $PY comp.py vid $a $((a+75)) & pids+=($!); done
for p in "${pids[@]}"; do wait "$p"; done
printf "file '%s'\n" part000.mp4 part075.mp4 part150.mp4 part225.mp4 > parts.txt
ffmpeg -v error -y -f concat -i parts.txt -i soundtrack.wav -c:v libx264 -crf 17 -pix_fmt yuv420p \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 256k -shortest -movflags +faststart parthgg-gaming-opener.mp4
rm -f part000.mp4 part075.mp4 part150.mp4 part225.mp4 parts.txt
