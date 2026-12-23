#!/bin/bash
# Full pipeline. Resumable: finished frames are skipped. A few hours on 4 CPU cores.
# work/ needs GreatVibes.ttf and Cormorant.ttf (Great Vibes and Cormorant Garamond Medium, both OFL).
set -e; cd "$(dirname "$0")"; ./build.sh
[ -f work/traj.bin ] || bin/sim work
[ -f work/letter.bin ] || python3 src/letter.py work/GreatVibes.ttf work/letter.bin
[ -f work/room.bin ] || bin/render work room 4096 14
python3 src/audio.py work/audio.wav
#                shot first last step spp scale out
bin/render work B 10 269 1 12 1 work/frames
bin/render work A 30 209 1 12 1 work/frames
bin/render work D 0  319 1 12 1 work/frames
python3 src/post.py work/frames christmas-rewind.mp4 work/audio.wav
