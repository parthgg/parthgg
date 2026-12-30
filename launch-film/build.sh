#!/usr/bin/env bash
# ./build.sh          titles, sound and MP4 from existing plates
# ./build.sh --film   also re-shoots the game footage (about 25 minutes on 4 CPU cores)
set -e; cd "$(dirname "$0")"
if [ "$1" = --film ]; then
  node rig.mjs c1,c2,c3,drift,wreck,giant,hero,m0,m1,m2,m3,m4,m5,m6,m7,p0,p1,p2 plates --sub 1
  node rig.mjs go plates --sub 4
fi
python3 audio.py; rm -rf frames; node render.mjs frames 0 480
ffmpeg -y -loglevel error -framerate 30 -i frames/f%04d.jpg -i soundtrack.wav -af "volume=-2.4dB" -vf "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p,setsar=1" -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -preset slow -crf 21 -c:a aac -b:a 256k -t 16 -movflags +faststart parthgg-rush-launch.mp4
