import subprocess, os, json
import numpy as np
from PIL import Image
BASE = "/tmp/claude-0/s/232380136552/scratchpad/teaser"
# reuse text/animation helpers + constants from the v1 finish script
exec(open(f"{BASE}/finish_teaser.py").read().split("# ---------- text items")[0])

SEG = f"{BASE}/seg4"; os.makedirs(SEG, exist_ok=True)
W, H, FPS = 1080, 1920, 30
B = 60 / 110.7            # HOKA track tempo
A0 = 0.45                 # first beat in the track
SRC = {"m1": f"{BASE}/mid/m1.mp4", "m2": f"{BASE}/mid/m2.mp4", "m3": f"{BASE}/mid/m3.mp4",
       "m4": f"{BASE}/mid/m4.mp4", "c5": f"{BASE}/src/clip5.mp4"}
LAND = {"m1", "m2", "m3"}
BAND_H = 760

# shot = (clip, src_start, beats, speed, z0, z1, cx, mode, flash, rgb)
def S(c, st, beats, sp=1.0, z0=1.0, z1=1.15, cx=0.5, mode="full", fl=False, rgb=False):
    return dict(c=c, st=st, beats=beats, sp=sp, z0=z0, z1=z1, cx=cx, mode=mode, fl=fl, rgb=rgb)
shots = [
    # ACT 1 - WHY: the stray (beats 0-8)
    S("m3", 1.8, 8, 1.0, 1.0, 1.15, cx=0.40),
    # ACT 2 - WHO: full roll-call pan, shown wide (8-25), then the whole pack with the dog (25-29)
    S("m2", 0.15, 17, 1.0, 1.0, 1.06, mode="band", fl=True),
    S("m3", 6.0, 4, 1.0, 1.0, 1.08, mode="band", fl=True),
    # ACT 3 - ENERGY (29-45)
    S("m1", 3.0, 4, 1.0, 1.10, 1.35, cx=0.50, fl=True),
    S("m1", 6.0, 2, 0.5, 1.15, 1.0, cx=0.50, rgb=True),
]
burst = [("m1",8.0,.30),("c5",7.0,.5),("m1",7.3,.75),("m4",15.8,.5),("m1",5.2,.50),("c5",8.5,.5),("m3",9.0,.45),("m1",8.8,.45),
         ("m1",6.6,.20),("m4",2.0,.5),("m1",7.6,.60),("c5",7.6,.5),("m3",11.0,.40),("m1",4.5,.50),("m4",16.8,.5),("m1",9.2,.50)]
zz = [(1.0,1.25),(1.25,1.0),(1.0,1.3),(1.3,1.0)]
for i,(c,st,cx) in enumerate(burst):
    a,b = zz[i%4]
    shots.append(S(c, st, 0.5, 1.0, a, b, cx=cx, fl=(i%4==0), rgb=(i%4==0)))
shots.append(S("m1", 8.9, 2, 0.5, 1.0, 1.15, cx=0.45))
# ACT 4 - REWARD (45-51)
shots.append(S("m4", 1.0, 3, 0.7, 1.12, 1.0, fl=True))
shots.append(S("m4", 15.0, 3, 0.7, 1.0, 1.15))
CONTENT_BEATS = sum(s["beats"] for s in shots)           # 51
SIL_BEATS, END_BEATS = 1, 6
TOTAL = (CONTENT_BEATS + SIL_BEATS + END_BEATS) * B
NF = round(TOTAL * FPS)
print("content beats", CONTENT_BEATS, "total s", round(TOTAL, 2))

LEN = {k: float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",v]).decode()) for k,v in SRC.items()}
GRADE = ("eq=contrast=1.10:saturation=1.08:brightness=-0.03,"
         "colorbalance=rs=-0.04:bs=0.05:rm=-0.01:rh=0.05:gh=0.01:bh=-0.04,"
         "curves=all='0/0 0.07/0.03 0.5/0.49 1/0.97',"
         "vignette=PI/7,unsharp=5:5:0.5:3:3:0.0,noise=alls=6:allf=t")
segs = []; acc = 0.0; prevf = 0; starts = []
for n, s in enumerate(shots):
    starts.append(prevf / FPS)
    acc += s["beats"] * B
    f = round(acc * FPS); nfr = f - prevf; prevf = f
    d = nfr / FPS
    need = d * s["sp"]
    st = min(s["st"], max(0, LEN[s["c"]] - need - 0.1))
    z0, z1 = s["z0"], s["z1"]
    slow = f"minterpolate=fps={round(30/s['sp'])}:mi_mode=mci:mc_mode=aobmc:vsbmc=1," if s["sp"] < 0.99 else ""
    head = f"trim=start={st:.3f}:duration={need+0.1:.3f},setpts=PTS-STARTPTS,"
    if s["mode"] == "band":
        vf = (head + f"setpts=(PTS-STARTPTS)/{s['sp']},fps={FPS},scale=-2:{BAND_H}:flags=lanczos,"
              f"scale=w='trunc(iw*({z0}+({z1}-{z0})*t/{d})/2)*2':h=-2:eval=frame:flags=bicubic,"
              f"crop={W}:{BAND_H},{GRADE},"
              f"pad={W}:{H}:0:{(H-BAND_H)//2}:color=0x06241a")
    else:
        if s["c"] in LAND:
            pre = f"crop=trunc(ih*{W}/{H}/2)*2:ih:x='(iw-trunc(ih*{W}/{H}/2)*2)*{s['cx']}':y=0,"
        else:
            pre = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
        vf = (head + pre + slow + f"setpts=(PTS-STARTPTS)/{s['sp']},fps={FPS},scale={W}:{H}:flags=lanczos,"
              f"scale=w='trunc(iw*({z0}+({z1}-{z0})*t/{d})/2)*2':h=-2:eval=frame:flags=bicubic,crop={W}:{H},{GRADE}")
    if s["rgb"]: vf += ",rgbashift=rh=-14:bh=14:enable='lt(t,0.14)'"
    if s["fl"]: vf += ",fade=t=in:st=0:d=0.09:color=white"
    if n == 0: vf += ",fade=t=in:st=0:d=0.6"
    vf += ",format=yuv420p"
    out = f"{SEG}/s{n:03d}.mp4"; segs.append(out)
    subprocess.run(["ffmpeg","-v","error","-y","-i",SRC[s["c"]],"-vf",vf,"-frames:v",str(nfr),"-an",
                    "-c:v","libx264","-crf","14","-preset","fast","-r",str(FPS),out], check=True)
open(f"{BASE}/list4.txt","w").write("".join(f"file '{f}'\n" for f in segs))
json.dump(dict(B=B, starts=starts, content=prevf/FPS, total=TOTAL), open(f"{BASE}/v4.json","w"))
print("segments done", prevf/FPS)
