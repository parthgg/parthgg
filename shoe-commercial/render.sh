#!/bin/bash
# Two stages per chunk: Cycles layers (EXR + camera data) -> volumetric clouds, sky, lens blur (PNG).
# One queue, 4 single-threaded workers (~2 GB each). Finished frames are skipped and damaged ones redone, so it resumes.
S=/tmp/claude-0/s/839492634861/scratchpad;cd "$(dirname "$0")";export PY=$S/b/bin/python L=$S/out/fl P=$S/out/fp LOG=$S/out/render.log;mkdir -p $L $P;: > $LOG
clean(){ $PY -c "
import glob,os
from PIL import Image
for p in glob.glob('$P/*.png'):
    try: Image.open(p).load()
    except Exception: os.remove(p);print('redo',p)"; }
one(){ $PY shots.py $1 $2,1 100 9 1 $L 2>&1 | grep --line-buffered -E '^T |Error|, in ' | grep -v CUEW >> $LOG
       NUMBA_NUM_THREADS=1 $PY comp.py $L $P $1 $2,1 .6 2>&1 | grep --line-buffered -E '^C |Error|, in ' >> $LOG; }
export -f one
jobs_(){ $PY -c "
N=dict(hero=72,run=60,land=48,leap=36,street=48,room=72,macro=48,step=36)
for k in range(0,72,12):
    for s,n in N.items():
        if k<n:print(s,f'{k},{min(k+12,n)}')"; }
for pass in 1 2; do clean; jobs_ | xargs -P4 -L1 bash -c 'one "$0" "$1"'; done; clean
echo "FRAMES $(ls $P | wc -l)/420" | tee -a $LOG
