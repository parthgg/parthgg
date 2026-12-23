#!/bin/bash
# Full pipeline: build, simulate, render 600 frames, encode. Resumable: finished
# frames are skipped. Takes a few hours on 4 cores.
set -e; cd "$(dirname "$0")"; ./build.sh; mkdir -p work/pour work/frames
[ -f work/drop.bin ] || bin/sim_drop work/drop.bin
#               out dir   cell(cm) frames  slow-motion  viscosity(cm^2/s)
[ -f work/pour/p0419.bin ] || bin/sim_pour work/pour 0.11 420 0.42 7
#   particles  drop  out  first last step spp scale cell voxel
bin/render work/pour work/drop.bin work/frames 0   179 1 32 1 0.11 0.05
bin/render work/pour work/drop.bin work/frames 180 599 1 12 1 0.11 0.05
ffmpeg -y -framerate 30 -i work/frames/f%04d.ppm -c:v libx264 -preset slow -crf 15 \
  -pix_fmt yuv420p -vf "scale=out_color_matrix=bt709:out_range=tv" \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart maple-syrup.mp4
