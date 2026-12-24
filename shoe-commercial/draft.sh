#!/bin/bash
# draft.sh "shot f0,f1,step;shot ..." scale spp volscale
S=/tmp/claude-0/s/839492634861/scratchpad;cd "$(dirname "$0")";export PY=$S/b/bin/python L=$S/out/L P=$S/out/P A=$2 B=$3 V=${4:-.75};rm -rf $L $P
echo "$1" | tr ';' '\n' | xargs -P${J:-3} -L1 bash -c '$PY shots.py $0 $1 $A $B 2 $L 2>&1 | grep -E "^T |Error|, in " | grep -v CUEW'
echo "$1" | tr ';' '\n' | xargs -P2 -L1 bash -c 'NUMBA_NUM_THREADS=2 $PY comp.py $L $P $0 $1 $V 2>&1 | grep -E "^C |Error|, in " '
