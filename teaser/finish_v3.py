import subprocess, os, json, math, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageChops

BASE = "/tmp/claude-0/s/232380136552/scratchpad/teaser"
REPO = "/home/user/parthgg"
FONTS = "/tmp/claude-0/s/232380136552/scratchpad/fonts"
W, H, FPS = 1080, 1920, 30
SCALE = (60/110.7)/0.5
TOTAL = 19.0 * SCALE
NF = int(TOTAL * FPS)
LIME = (200, 243, 29); CREAM = (242, 233, 210); DEEP = (6, 36, 26); INK = (11, 58, 38)

ANTON = f"{FONTS}/Anton.ttf"
MONT = f"{FONTS}/mont4.ttf"   # bold-ish weight

def fit_font(path, text, maxw, size):
    while size > 20:
        f = ImageFont.truetype(path, size)
        w = f.getbbox(text)[2] - f.getbbox(text)[0]
        if w <= maxw: return f
        size -= 4
    return ImageFont.truetype(path, 20)

def text_layer(lines, color, maxw=960, size=300, italic=True, shadow=True, font=ANTON, tracking=0, line_gap=0.92):
    """returns RGBA image sized to its content, centred."""
    fs = [fit_font(font, ln, maxw, size) for ln in lines]
    # keep one common size: smallest
    f = min(fs, key=lambda x: x.size)
    asc = f.size
    lh = int(asc * line_gap)
    pad = 40
    wd = max(f.getbbox(l)[2] - f.getbbox(l)[0] for l in lines) + pad * 2 + 30
    ht = lh * len(lines) + pad * 2 + 20
    lay = Image.new("RGBA", (wd, ht), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for i, l in enumerate(lines):
        w = f.getbbox(l)[2] - f.getbbox(l)[0]
        x = (wd - w) // 2 - f.getbbox(l)[0]
        y = pad + i * lh - f.getbbox(l)[1] + 10
        if shadow:
            d.text((x + 7, y + 7), l, font=f, fill=DEEP + (255,))
        d.text((x, y), l, font=f, fill=color + (255,))
    if italic:
        sh = 0.18
        lay = lay.transform((wd + int(ht * sh), ht), Image.AFFINE, (1, sh, -ht * sh * 0.5 - 0, 0, 1, 0), Image.BICUBIC)
    return lay

def ease(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3

def place(canvas, lay, cy, t_in, tt, slam=1.5, anim=0.16, rgb=True):
    """paste layer centred horizontally at cy with slam-in animation."""
    a = (tt - t_in)
    k = ease(a / anim)
    sc = slam + (1 - slam) * k
    im = lay
    if abs(sc - 1) > 1e-3:
        im = lay.resize((max(1, int(lay.width * sc)), max(1, int(lay.height * sc))), Image.BICUBIC)
    x = (W - im.width) // 2; y = int(cy - im.height / 2)
    if rgb and a < 0.12:   # chromatic split on impact
        r = Image.new("RGBA", im.size, (0, 0, 0, 0)); c = r.copy()
        ch = im.split(); alpha = ch[3]
        rr = Image.merge("RGBA", (ch[0], Image.new("L", im.size, 0), Image.new("L", im.size, 0), alpha.point(lambda v: v // 2)))
        cc = Image.merge("RGBA", (Image.new("L", im.size, 0), ch[1], ch[2], alpha.point(lambda v: v // 2)))
        off = int(18 * (1 - a / 0.12))
        canvas.alpha_composite(rr, (x - off, y)); canvas.alpha_composite(cc, (x + off, y))
    if a >= 0:
        al = im.getchannel("A").point(lambda v: v * min(1, a / 0.04 + 0.0) if a < 0.04 else v)
        im2 = im.copy(); im2.putalpha(al)
        canvas.alpha_composite(im2, (x, y))

# ---------- text items (t0, t1, layer, cy)
items = []
def add(t0, t1, lay, cy, **kw): items.append(dict(t0=t0, t1=t1, lay=lay, cy=cy, kw=kw))

add(0.5, 2.0, text_layer(["SUNDAY  ·  20 DECEMBER"], CREAM, maxw=860, size=54, italic=False, shadow=False, font=MONT), 1500, slam=1.0)
add(2.0, 3.4, text_layer(["READY?"], LIME, maxw=980, size=420), 900)
add(4.0, 5.75, text_layer(["GET", "READY,"], LIME, maxw=900, size=360), 900)
add(5.75, 8.0, text_layer(["CHANDIGARH"], CREAM, maxw=860, size=300), 900)
add(8.0, 10.0, text_layer(["20", "DEC"], LIME, maxw=900, size=520), 900)
add(10.0, 12.0, text_layer(["EIFFEL TOWER REPLICA"], CREAM, maxw=920, size=96, italic=False, font=ANTON, shadow=False), 1480, slam=1.0, anim=0.12)
add(10.0, 12.0, text_layer(["LEISURE VALLEY  ·  SECTOR 10"], LIME, maxw=920, size=64, italic=False, font=ANTON, shadow=False), 1600, slam=1.0, anim=0.12)
add(12.0, 14.0, text_layer(["RUN", "FUREVER"], LIME, maxw=940, size=400), 900)
add(14.0, 16.0, text_layer(["YOUR RUN.", "THEIR LIFE."], CREAM, maxw=940, size=300), 900)

# end card pieces: (t_in, layer, cy)
end = []
end.append((16.55, text_layer(["20 DEC"], LIME, maxw=900, size=520), 560))
end.append((16.75, text_layer(["SUNDAY"], CREAM, maxw=700, size=120, italic=False, shadow=False), 800))
end.append((16.9, text_layer(["EIFFEL TOWER REPLICA"], CREAM, maxw=940, size=100, italic=False, shadow=False), 1000))
end.append((17.0, text_layer(["LEISURE VALLEY · SECTOR 10 · CHANDIGARH"], LIME, maxw=940, size=62, italic=False, shadow=False), 1110))
wm = Image.open(f"{REPO}/logos/RunFurever-3D-wordmark-transparent.png").convert("RGBA")
wm = wm.crop(wm.getbbox()); wm = wm.resize((620, int(wm.height * 620 / wm.width)), Image.LANCZOS)
end.append((17.25, wm, 1380))
end.append((17.7, text_layer(["@RUN.FUREVER"], LIME, maxw=700, size=70, italic=False, shadow=False), 1640))

bg_end = Image.new("RGBA", (W, H), DEEP + (255,))
# subtle radial lift, no banding: dither with noise
yy, xx = np.mgrid[0:H, 0:W]
rad = np.sqrt(((xx - W / 2) / (W * 0.9)) ** 2 + ((yy - H * 0.42) / (H * 0.7)) ** 2)
lift = np.clip(1 - rad, 0, 1) ** 1.6
g = np.array(DEEP, dtype=float)[None, None, :] + (np.array(INK, dtype=float) - np.array(DEEP, dtype=float))[None, None, :] * lift[..., None] * 1.2
rng = np.random.default_rng(7)
g = g + rng.normal(0, 1.2, g.shape)
bg_end = Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)).convert("RGBA")

# ---------- stream overlay frames
ov = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                       "-c:v", "png", "-pix_fmt", "rgba", f"{BASE}/overlay3.mov"], stdin=subprocess.PIPE)
prev_key = None; prev_bytes = None
for fi in range(NF):
    t = fi / FPS / SCALE
    cv = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    key = []
    if t >= 16.5:
        cv = bg_end.copy()
        # white flash hit on first frames of end card
        for (ti, lay, cy) in end:
            if t >= ti:
                place(cv, lay, cy, ti, t, slam=1.25, anim=0.14, rgb=(ti < 17.0))
        if t < 16.6:
            fl = Image.new("RGBA", (W, H), (255, 255, 255, int(255 * (1 - (t - 16.5) / 0.1))))
            cv.alpha_composite(fl)
        key = None
    elif t >= 16.0:
        cv = Image.new("RGBA", (W, H), (0, 0, 0, 255))   # silent black beat
        key = ("black",)
    else:
        for it in items:
            if it["t0"] <= t < it["t1"]:
                a = t - it["t0"]
                phase = int(a * FPS) if a < 0.3 else -1
                key.append((id(it), phase))
                place(cv, it["lay"], it["cy"], it["t0"], t, **it["kw"])
        key = tuple(key)
    if key is not None and key == prev_key:
        data = prev_bytes
    else:
        data = cv.tobytes()
        prev_key, prev_bytes = key, data
    ov.stdin.write(data)
ov.stdin.close(); ov.wait()

# ---------- placeholder beat (120 bpm)
sr = 44100
n = int(TOTAL * sr)
au = np.zeros(n)
B = 0.5
def put(sig, t, g=1.0):
    i = int(t * sr); j = min(n, i + len(sig))
    if i < n: au[i:j] += sig[:j - i] * g
tt = np.arange(int(0.3 * sr)) / sr
kick = np.sin(2 * np.pi * (45 * tt + 105 * (1 - np.exp(-tt * 28)) / 28)) * np.exp(-tt * 11)
kick += 0.4 * np.exp(-tt * 90) * np.random.default_rng(1).normal(0, 1, len(tt))
tt2 = np.arange(int(0.05 * sr)) / sr
hat = np.random.default_rng(2).normal(0, 1, len(tt2)); hat = np.diff(hat, prepend=0) * np.exp(-tt2 * 90)
tt3 = np.arange(int(0.2 * sr)) / sr
clap = np.random.default_rng(3).normal(0, 1, len(tt3)) * np.exp(-tt3 * 28) * 0.8
def beats(t0, t1, step):
    k = t0
    while k < t1 - 1e-6: yield k; k += step
for t in beats(2.0, 4.0, B): put(kick, t, 0.45)                 # sparse build
for t in beats(4.0, 16.0, B): put(kick, t, 1.0)                  # drop
for t in beats(4.25, 16.0, B): put(hat, t, 0.35)                 # off-beat hats
for t in beats(4.5, 16.0, 1.0): put(clap, t, 0.5)
for t in beats(12.0, 16.0, 0.125): put(hat, t, 0.18)             # second burst: 16ths
for t in beats(8.0, 12.0, 0.25): put(hat, t, 0.15)
# bass pulse
def bass(t0, t1, f):
    for t in beats(t0, t1, B):
        d = np.arange(int(0.42 * sr)) / sr
        put(np.sin(2 * np.pi * f * d) * np.exp(-d * 5) * 0.55, t + 0.25, 0.7)
bass(4.0, 16.0, 55.0)
# risers
def riser(t0, t1, g):
    m = int((t1 - t0) * sr); x = np.random.default_rng(5).normal(0, 1, m)
    for _ in range(3): x = np.convolve(x, np.ones(6) / 6, "same")
    env = np.linspace(0, 1, m) ** 2.2
    put(x * env * 2.6, t0, g)
riser(0.0, 2.0, 0.22); riser(2.0, 4.0, 0.3); riser(14.0, 16.0, 0.3)
# end impact
d = np.arange(int(2.2 * sr)) / sr
boom = np.sin(2 * np.pi * (38 + 60 * np.exp(-d * 9)) * d) * np.exp(-d * 2.2)
boom += np.random.default_rng(9).normal(0, 1, len(d)) * np.exp(-d * 12) * 0.35
put(boom, 16.5, 1.1)
# whoosh into 2.0 and 4.0 handled by risers; gentle fade out
fo = int(0.5 * sr); au[-fo:] *= np.linspace(1, 0, fo)
au = np.tanh(au * 1.3)
au = au / np.abs(au).max() * 0.85
st = np.stack([au, au], 1)
pcm = (st * 32767).astype("<i2")
with wave.open(f"{BASE}/beat_unused.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes())
print("done overlay+audio")
