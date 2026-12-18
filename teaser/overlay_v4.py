import subprocess, os, json
import numpy as np
from PIL import Image
BASE = "/tmp/claude-0/s/232380136552/scratchpad/teaser"
exec(open(f"{BASE}/finish_teaser.py").read().split("# ---------- text items")[0])
B = 60 / 110.7; A0 = 0.45
CONTENT, SIL, END = 51, 1, 6
TOTAL = (CONTENT + SIL + END) * B
NF = round(TOTAL * FPS)
def bt(k): return k * B

items = []
def add(b0, b1, lay, cy, **kw): items.append(dict(t0=bt(b0), t1=bt(b1), lay=lay, cy=cy, kw=kw))
soft = dict(slam=1.06, anim=0.35, rgb=False)
# ACT 1 - why
add(1, 8, text_layer(["EVERY STRAY"], CREAM, maxw=900, size=210), 380, **soft)
add(4, 8, text_layer(["DESERVES A SAFER"], CREAM, maxw=900, size=120, italic=True), 560, **soft)
add(5, 8, text_layer(["TOMORROW."], LIME, maxw=900, size=210), 720, **soft)
# ACT 2 - who (band layout: green above 580 px and below 1340 px)
add(8, 25, text_layer(["MEET THE"], CREAM, maxw=700, size=96, italic=False, shadow=False), 250, slam=1.2)
add(9, 25, text_layer(["AMBASSADORS"], LIME, maxw=980, size=190), 420)
add(12, 25, text_layer(["CHANDIGARH'S OWN"], CREAM, maxw=900, size=96, italic=False, shadow=False), 1500, slam=1.15, rgb=False)
add(14, 25, text_layer(["RUNNING FOR THE STRAYS"], LIME, maxw=900, size=80, italic=False, shadow=False), 1630, slam=1.15, rgb=False)
add(25, 29, text_layer(["ONE PACK."], LIME, maxw=950, size=230), 380)
add(27, 29, text_layer(["ONE CAUSE."], CREAM, maxw=950, size=200), 1560)
# ACT 3 - energy
add(29, 33, text_layer(["READY?"], LIME, maxw=980, size=420), 900)
add(35, 39, text_layer(["GET", "READY,"], LIME, maxw=900, size=360), 900)
add(39, 43, text_layer(["CHANDIGARH"], CREAM, maxw=900, size=300), 900)
# ACT 4 - reward
add(45, 51, text_layer(["YOUR RUN."], CREAM, maxw=950, size=230), 1430)
add(48, 51, text_layer(["THEIR LIFE."], LIME, maxw=950, size=230), 1640)

e0 = bt(CONTENT + SIL)
end = [(e0 + 0.05, text_layer(["20 DEC"], LIME, maxw=900, size=520), 560),
       (e0 + 0.25, text_layer(["SUNDAY"], CREAM, maxw=700, size=120, italic=False, shadow=False), 800),
       (e0 + 0.40, text_layer(["EIFFEL TOWER REPLICA"], CREAM, maxw=940, size=100, italic=False, shadow=False), 1000),
       (e0 + 0.50, text_layer(["LEISURE VALLEY · SECTOR 10 · CHANDIGARH"], LIME, maxw=940, size=62, italic=False, shadow=False), 1110)]
wm = Image.open(f"{REPO}/logos/RunFurever-3D-wordmark-transparent.png").convert("RGBA")
wm = wm.crop(wm.getbbox()); wm = wm.resize((620, int(wm.height * 620 / wm.width)), Image.LANCZOS)
end += [(e0 + 0.75, wm, 1380), (e0 + 1.2, text_layer(["@RUN.FUREVER"], LIME, maxw=700, size=70, italic=False, shadow=False), 1640)]

yy, xx = np.mgrid[0:H, 0:W]
rad = np.sqrt(((xx - W / 2) / (W * 0.9)) ** 2 + ((yy - H * 0.42) / (H * 0.7)) ** 2)
lift = np.clip(1 - rad, 0, 1) ** 1.6
g = np.array(DEEP, float)[None, None, :] + (np.array(INK, float) - np.array(DEEP, float))[None, None, :] * lift[..., None] * 1.2
g = g + np.random.default_rng(7).normal(0, 1.2, g.shape)
bg_end = Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)).convert("RGBA")

ov = subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgba","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
                       "-c:v","png","-pix_fmt","rgba",f"{BASE}/overlay4.mov"], stdin=subprocess.PIPE)
prev_key = prev = None
sil0 = bt(CONTENT)
for fi in range(NF):
    t = fi / FPS
    if t >= e0:
        cv = bg_end.copy()
        for (ti, lay, cy) in end:
            if t >= ti: place(cv, lay, cy, ti, t, slam=1.25, anim=0.14, rgb=(ti < e0 + 0.5))
        if t < e0 + 0.1:
            cv.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(255 * (1 - (t - e0) / 0.1)))))
        key = None
    elif t >= sil0:
        cv = Image.new("RGBA", (W, H), (0, 0, 0, 255)); key = ("black",)
    else:
        cv = Image.new("RGBA", (W, H), (0, 0, 0, 0)); key = []
        for it in items:
            if it["t0"] <= t < it["t1"]:
                a = t - it["t0"]
                key.append((id(it), int(a * FPS) if a < 0.4 else -1))
                place(cv, it["lay"], it["cy"], it["t0"], t, **it["kw"])
        key = tuple(key)
    if key is not None and key == prev_key: data = prev
    else: data = cv.tobytes(); prev_key, prev = key, data
    ov.stdin.write(data)
ov.stdin.close(); ov.wait()

# music: HOKA reference track, beat-aligned; one silent beat; end card resumes and fades
c = CONTENT * B; es = e0; tail = TOTAL - e0
fc = (f"[0:a]atrim=start={A0}:duration={c:.4f},asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.4,afade=t=out:st={c-0.03:.4f}:d=0.03[a];"
      f"[0:a]atrim=start={A0+es:.4f}:duration={tail:.4f},asetpts=PTS-STARTPTS,afade=t=out:st={tail-1.3:.4f}:d=1.3,adelay={int(es*1000)}|{int(es*1000)}[c];"
      f"[1:a]atrim=start=16.5:duration=2.2,asetpts=PTS-STARTPTS,volume=0.5,adelay={int(es*1000)}|{int(es*1000)}[h];"
      f"[a][c][h]amix=inputs=3:normalize=0,atrim=duration={TOTAL:.4f}[o]")
subprocess.run(["ffmpeg","-v","error","-y","-i",f"{BASE}/ref/r2.mp4","-i",f"{BASE}/beat.wav","-filter_complex",fc,
                "-map","[o]","-ar","44100","-ac","2",f"{BASE}/music4.wav"], check=True)
print("overlay+music done", round(TOTAL, 3))
