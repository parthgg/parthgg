#!/bin/bash
# assemble.sh <frames root> <out.mp4> : four 96-frame shots -> one 16 s cut, light halation and grain
set -e; F=$1; O=$2; in=(); fc=""; n=0
for s in balloon milk match popcorn; do
  c=$(ls $F/$s/[0-9]*[0-9].png | wc -l); [ "$c" = 96 ] || { echo "$s has $c frames, expected 96"; exit 1; }
  in+=(-framerate 24 -start_number 0 -i "$F/$s/%04d.png")
  k=0.10; [ $s = match ] && k=0.30
  fc+="[$n]format=gbrp,split[a$n][b$n];[b$n]lutrgb=r='max(val-170\,0)*3':g='max(val-170\,0)*3':b='max(val-170\,0)*3',gblur=sigma=22[g$n];[a$n][g$n]blend=all_mode=screen:all_opacity=$k,setsar=1[s$n];"
  n=$((n+1))
done
ffmpeg -v error -stats -y "${in[@]}" -filter_complex "$fc[s0][s1][s2][s3]concat=n=4:v=1:a=0,noise=c0s=5:c0f=t:c1s=3:c1f=t:c2s=3:c2f=t,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[v]" -map "[v]" -r 24 -c:v libx264 -preset slow -crf 15 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart "$O"
