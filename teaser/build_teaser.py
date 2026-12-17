import subprocess, os, sys, math, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = "/tmp/claude-0/s/232380136552/scratchpad/teaser"
SRC = f"{BASE}/src"; SEG = f"{BASE}/seg"; os.makedirs(SEG, exist_ok=True)
W, H, FPS = 1080, 1920, 30
BPM = 120.0
B = 60.0 / BPM          # one beat
HB = B / 2

# (clip, src_start, out_dur, speed, zoom0, zoom1, flash, rgb)
def S(c, st, d, sp=1.0, z0=1.0, z1=1.18, fl=False, rgb=False, cx=0.5):
    return dict(c=c, st=st, d=d, sp=sp, z0=z0, z1=z1, fl=fl, rgb=rgb, cx=cx)

shots = []
# A: slow open
shots.append(S(2, 0.4, 4*B, 1.0, 1.0, 1.18))
# B/C: approach and slow-mo jump
shots.append(S(1, 0.3, 2*B, 1.0, 1.15, 1.45, fl=True, cx=0.5))
shots.append(S(1, 2.6, 2*B, 0.5, 1.2, 1.0, rgb=True, cx=0.5))
# Burst 1 (drop)
b1 = [(1,4.6,1.1,1.3),(4,6.6,1.0,1.25),(5,7.0,1.2,1.0),(6,2.0,1.0,1.2),(3,3.0,1.25,1.0),(1,5.0,1.0,1.3),
      (4,0.8,1.2,1.0),(2,3.0,1.0,1.25),(6,5.0,1.3,1.0),(5,8.5,1.0,1.2),(1,3.5,1.2,1.0),(4,7.6,1.0,1.3),
      (3,1.0,1.3,1.0),(6,8.0,1.0,1.25),(2,1.0,1.25,1.0),(1,4.0,1.0,1.35)]
for i,(c,st,a,b) in enumerate(b1):
    shots.append(S(c, st, (7 if i%2==0 else 8)/FPS, 1.0, a, b, fl=(i%4==0), rgb=(i%4==0)))
# Mid, slow-mo ramps
shots.append(S(1, 0.5, 2*B, 0.6, 1.0, 1.2, fl=True))
shots.append(S(4, 6.7, 2*B, 0.7, 1.15, 1.0))
shots.append(S(5, 7.1, 2*B, 0.6, 1.0, 1.25, rgb=True))
shots.append(S(2, 3.6, 2*B, 1.0, 1.0, 1.25))
# Burst 2
b2 = [(6,0.5,1.0,1.25),(1,1.0,1.25,1.0),(4,2.0,1.0,1.3),(3,5.0,1.3,1.0),(5,9.0,1.0,1.25),(1,4.8,1.25,1.0),
      (6,3.0,1.0,1.3),(2,4.0,1.3,1.0),(4,4.0,1.0,1.25),(1,2.8,1.25,1.0),(5,7.6,1.0,1.3),(6,10.0,1.3,1.0),
      (3,2.0,1.0,1.25),(1,5.1,1.25,1.0),(4,8.2,1.0,1.3),(2,0.2,1.3,1.0)]
for i,(c,st,a,b) in enumerate(b2):
    shots.append(S(c, st, (7 if i%2==0 else 8)/FPS, 1.0, a, b, fl=(i%4==0), rgb=(i%4==0)))

# ---- render segments
CLIPLEN = {}
for i in range(1,7):
    CLIPLEN[i] = float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f"{SRC}/clip{i}.mp4"]).decode())
GRADE = ("eq=contrast=1.08:saturation=1.06:brightness=-0.02,"
         "colorbalance=rs=-0.03:bs=0.05:rh=0.04:bh=-0.03,"
         "curves=all='0/0 0.06/0.03 0.5/0.5 1/1',"
         "vignette=PI/3.2,unsharp=5:5:0.7:3:3:0.0,noise=alls=6:allf=t")
frames_total = 0
seg_files = []
for n, s in enumerate(shots):
    out = f"{SEG}/s{n:03d}.mp4"
    seg_files.append(out)
    need = s["d"] * s["sp"]
    st = min(s["st"], max(0, CLIPLEN[s["c"]] - need - 0.05))
    d = s["d"]
    if s["c"] == 1:   # landscape -> cover portrait around cx
        base = f"scale=-2:{H}:flags=lanczos"
        pre = f"{base},crop=min(iw\\,{W*1.4:.0f}):{H}:x='(iw-min(iw\\,{W*1.4:.0f}))*{s['cx']}':y=0"
    else:
        pre = f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}"
    z0, z1 = s["z0"], s["z1"]
    zoom = (f"scale=w='trunc(iw*({z0}+({z1}-{z0})*t/{d})/2)*2':h=-2:eval=frame:flags=bicubic,"
            f"crop={W}:{H}")
    fx = ""
    if s["rgb"]: fx += ",rgbashift=rh=-14:bh=14:gv=2:enable='lt(t,0.14)'"
    if s["fl"]:  fx += ",fade=t=in:st=0:d=0.09:color=white"
    vf = (f"trim=start={st:.3f}:duration={need:.3f},setpts=(PTS-STARTPTS)/{s['sp']},fps={FPS},"
          f"{pre},{zoom},{GRADE}{fx},format=yuv420p")
    if n == 0:
        vf += ",fade=t=in:st=0:d=0.5"
    cmd = ["ffmpeg","-v","error","-y","-i",f"{SRC}/clip{s['c']}.mp4","-vf",vf,"-frames:v",str(round(d*FPS)),"-an",
           "-c:v","libx264","-crf","14","-preset","fast","-r",str(FPS),out]
    subprocess.run(cmd, check=True)
    frames_total += round(d*FPS)

t_content = sum(s["d"] for s in shots)
print("content end", round(t_content,3), "frames", frames_total)
json.dump(dict(segs=seg_files, t_content=t_content), open(f"{BASE}/segs.json","w"))
