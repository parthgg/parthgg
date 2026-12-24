#!/bin/bash
# resumable: finished frames are skipped. $1 = python with bpy, numpy, opencv
cd "$(dirname "$0")"; B=../build
for i in 1 2 3; do
$1 scene.py $B/final 720x900 10 @$B/fast.txt; $1 scene.py $B/final 1080x1350 10 @$B/slow.txt
[ "$(ls $B/final/*.png | wc -l)" -ge "$(cat $B/fast.txt <(echo) $B/slow.txt | wc -w)" ] && break; done; echo ALLDONE
