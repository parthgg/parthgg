#!/bin/bash
# re-composite existing layers only
S=/tmp/claude-0/s/839492634861/scratchpad;cd "$(dirname "$0")";rm -rf $S/out/P;for s in $1;do echo $s;done | xargs -P2 -I{} sh -c "NUMBA_NUM_THREADS=2 $S/b/bin/python comp.py $S/out/L $S/out/P {} 0,99,1 ${2:-.75} 2>&1 | grep -E '^C |Error|, in '"
ffmpeg -v error -y -pattern_type glob -i "$S/out/P/*.png" -vf "tile=${3:-6}x1" -frames:v 1 -q:v 2 $S/out/q.jpg
