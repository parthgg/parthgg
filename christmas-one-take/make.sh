#!/bin/bash
# Full film. Resumable: finished frames are skipped.
set -e; cd "$(dirname "$0")"; ./build.sh; F=work/frames; mkdir -p $F
bin/render work 0 851 1 8 1 $F
bin/render work 852 988 2 8 1 $F
python3 src/audio.py work/audio.wav
python3 src/post.py $F christmas-one-take.mp4 work/audio.wav
