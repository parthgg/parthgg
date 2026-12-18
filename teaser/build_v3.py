import subprocess, os, json
BASE = "/tmp/claude-0/s/232380136552/scratchpad/teaser"
SEG = f"{BASE}/seg3"; os.makedirs(SEG, exist_ok=True)
W, H, FPS = 1080, 1920, 30
B = 60/110.7
GRID = 0.5  # shot list below is written on a 0.5 s grid; retimed to B
SRC = {"m1": f"{BASE}/mid/m1.mp4", "m2": f"{BASE}/mid/m2.mp4", "m3": f"{BASE}/mid/m3.mp4",
       "m4": f"{BASE}/mid/m4.mp4", "c2": f"{BASE}/src/clip2.mp4", "c5": f"{BASE}/src/clip5.mp4"}
LAND = {"m1", "m2", "m3"}

def S(c, st, d, sp=1.0, z0=1.0, z1=1.18, fl=False, rgb=False, cx=0.5):
    return dict(c=c, st=st, d=d, sp=sp, z0=z0, z1=z1, fl=fl, rgb=rgb, cx=cx)

shots = []
# 0-2  open on the stray dog with the runners
shots.append(S("m3", 2.0, 4*B, 1.0, 1.0, 1.15, cx=0.40))
# 2-3  pack charging the camera; 3-4 slow-mo arms up
shots.append(S("m1", 3.2, 2*B, 1.0, 1.15, 1.45, fl=True, cx=0.50))
shots.append(S("m1", 6.0, 2*B, 0.5, 1.2, 1.0, rgb=True, cx=0.50))
# 4-8  burst 1 (half beats)
b1 = [("m2",1.0,.30),("m4",2.0,.5),("m1",7.0,.55),("m3",4.0,.40),("c5",7.0,.5),("m2",3.0,.60),("m4",15.5,.5),("m1",8.3,.45),
      ("m2",5.0,.50),("m3",8.0,.45),("m4",9.0,.5),("m1",5.5,.50),("m2",7.0,.70),("c5",8.5,.5),("m4",17.0,.5),("m1",9.2,.55)]
zz = [(1.0,1.25),(1.25,1.0),(1.0,1.3),(1.3,1.0)]
for i,(c,st,cx) in enumerate(b1):
    a,b = zz[i%4]
    shots.append(S(c, st, (7 if i%2==0 else 8)/FPS, 1.0, a, b, fl=(i%4==0), rgb=(i%4==0), cx=cx))
# 8-12 slow-mo ramps
shots.append(S("m1", 6.2, 2*B, 0.5, 1.0, 1.2, fl=True, cx=0.50))
shots.append(S("m4", 1.2, 2*B, 0.6, 1.15, 1.0))
shots.append(S("m3", 3.0, 2*B, 1.0, 1.0, 1.25, rgb=True, cx=0.40))
shots.append(S("m2", 2.0, 2*B, 1.0, 1.1, 1.25, cx=0.45))
# 12-16 burst 2
b2 = [("m3",6.0,.40),("m1",4.0,.50),("m4",3.0,.5),("m2",0.5,.40),("c5",7.6,.5),("m1",8.6,.50),("m3",10.0,.60),("m4",16.0,.5),
      ("m2",6.0,.60),("m1",7.5,.50),("m4",10.0,.5),("m3",1.0,.35),("m2",8.5,.70),("m1",9.6,.50),("m4",18.0,.5),("m3",12.0,.45)]
for i,(c,st,cx) in enumerate(b2):
    a,b = zz[(i+1)%4]
    shots.append(S(c, st, (7 if i%2==0 else 8)/FPS, 1.0, a, b, fl=(i%4==0), rgb=(i%4==0), cx=cx))

# ---- retime to the music grid
units = []
for s_ in shots:
    u = round(s_["d"] / B * 2) / 2 if s_["d"] > 0.3 else 0.5   # half-beat shots were 7/8 frames
    units.append(u)
acc = 0.0; prevf = 0
for s_, u in zip(shots, units):
    acc += u * B
    f = round(acc * FPS); s_["d"] = (f - prevf) / FPS; prevf = f
LEN = {k: float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",v]).decode()) for k,v in SRC.items()}
GRADE = ("eq=contrast=1.10:saturation=1.08:brightness=-0.03,"
         "colorbalance=rs=-0.04:bs=0.05:rm=-0.01:rh=0.05:gh=0.01:bh=-0.04,"
         "curves=all='0/0 0.07/0.03 0.5/0.49 1/0.97',"
         "vignette=PI/7,unsharp=5:5:0.5:3:3:0.0,noise=alls=6:allf=t")
segs = []
for n, s in enumerate(shots):
    out = f"{SEG}/s{n:03d}.mp4"; segs.append(out)
    need = s["d"] * s["sp"]
    st = min(s["st"], max(0, LEN[s["c"]] - need - 0.1))
    d = s["d"]
    if s["c"] in LAND:
        pre = f"crop=trunc(ih*{W}/{H}/2)*2:ih:x='(iw-trunc(ih*{W}/{H}/2)*2)*{s['cx']}':y=0"
    else:
        pre = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}"
    slow = ""
    if s["sp"] < 0.99:
        slow = f"minterpolate=fps={round(30/s['sp'])}:mi_mode=mci:mc_mode=aobmc:vsbmc=1,"
    z0, z1 = s["z0"], s["z1"]
    vf = (f"trim=start={st:.3f}:duration={need+0.1:.3f},setpts=PTS-STARTPTS,{pre},{slow}"
          f"setpts=(PTS-STARTPTS)/{s['sp']},fps={FPS},scale={W}:{H}:flags=lanczos,"
          f"scale=w='trunc(iw*({z0}+({z1}-{z0})*t/{d})/2)*2':h=-2:eval=frame:flags=bicubic,crop={W}:{H},{GRADE}")
    if s["rgb"]: vf += ",rgbashift=rh=-14:bh=14:enable='lt(t,0.14)'"
    if s["fl"]: vf += ",fade=t=in:st=0:d=0.09:color=white"
    if n == 0: vf += ",fade=t=in:st=0:d=0.5"
    vf += ",format=yuv420p"
    subprocess.run(["ffmpeg","-v","error","-y","-i",SRC[s["c"]],"-vf",vf,"-frames:v",str(round(d*FPS)),"-an",
                    "-c:v","libx264","-crf","14","-preset","fast","-r",str(FPS),out], check=True)
open(f"{BASE}/list3.txt","w").write("".join(f"file '{f}'\n" for f in segs))
print("segments", len(segs), "content", sum(round(s['d']*FPS) for s in shots)/FPS)
