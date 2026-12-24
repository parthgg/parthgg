#!/bin/bash
# grade, light temporal noise cleanup, upscale to 1080x1350, encode
set -e; cd "$(dirname "$0")"
[ "$(ls ../build/real/*.png | wc -l)" = 480 ] || { echo "frames missing"; exit 1; }
ffmpeg -y -loglevel error -framerate 24 -i ../build/real/%04d.png -i ../build/real.wav -filter_complex \
"[0:v]format=gbrp,hqdn3d=1:1:2.5:2.5,scale=1080:1350:flags=lanczos,unsharp=5:5:0.55,curves=all='0/0 0.25/0.235 0.6/0.68 0.85/0.94 1/1',split[a][b];[b]curves=all='0/0 0.72/0 1/0.75',gblur=sigma=22[g];[a][g]blend=all_mode=screen:all_opacity=0.45,vignette=PI/6.5,noise=alls=4:allf=t,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[v]" \
-map "[v]" -map 1:a -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -preset slow -crf 17 -c:a aac -b:a 256k -t 20 -movflags +faststart ../santas-crm-realistic.mp4
