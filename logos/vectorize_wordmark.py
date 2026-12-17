import sys, numpy as np
from PIL import Image, ImageFilter
import potrace

SRC, OUT = sys.argv[1], sys.argv[2]
S = 3  # work at 3x for smooth curves
im = Image.open(SRC).convert("RGB")
W, H = im.size
big = im.resize((W * S, H * S), Image.LANCZOS)
a = np.asarray(big).astype(float)
R, G, B = a[..., 0], a[..., 1], a[..., 2]
lum = 0.3 * R + 0.59 * G + 0.11 * B

fg = R > 85                         # background is dark green, R < 45
yy, xx = np.mgrid[0:H * S, 0:W * S]
top = yy < 574 * S                      # RUN row: everything is lime-coloured, incl. white gloss
chev = (xx > 592 * S) & (xx < 728 * S)  # the lime chevrons inside FUREVER
lime = fg & (top | chev)
cream = fg & ~lime

def smooth(mask, r=2.0):
    m = Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r * S / 2))
    return np.asarray(m) > 127

def band(mask, lo=None, hi=None):
    m = mask.copy()
    if lo is not None: m &= lum >= lo
    if hi is not None: m &= lum < hi
    return m

def mcol(mask):
    px = a[mask]
    return tuple(int(v) for v in np.median(px, axis=0))

# luminance bands inside each class
ql = np.percentile(lum[lime], [8, 35, 90])
qc = np.percentile(lum[cream], [8, 35, 92])
layers = []   # (name, mask, colour)
# base fills (drawn first, full class) use the mid colour; shade/highlight overlay
layers.append(("lime-base", smooth(lime), mcol(band(lime, ql[1], ql[2]))))
layers.append(("lime-shade", smooth(band(lime, None, ql[0] + (ql[1] - ql[0]) * 0.55) & lime, 1.5), mcol(band(lime, None, ql[0] + (ql[1] - ql[0]) * 0.55))))
layers.append(("lime-high", smooth(band(lime, ql[2], None), 1.5), mcol(band(lime, ql[2], None))))
layers.append(("cream-base", smooth(cream), mcol(band(cream, qc[1], qc[2]))))
layers.append(("cream-shade", smooth(band(cream, None, qc[0] + (qc[1] - qc[0]) * 0.55), 1.5), mcol(band(cream, None, qc[0] + (qc[1] - qc[0]) * 0.55))))
layers.append(("cream-high", smooth(band(cream, qc[2], None), 1.5), mcol(band(cream, qc[2], None))))

def path_d(mask, turd=40):
    bm = potrace.Bitmap(~mask)
    pl = bm.trace(turdsize=turd, turnpolicy=potrace.POTRACE_TURNPOLICY_MINORITY, alphamax=1.15, opticurve=True, opttolerance=0.4)
    parts = []
    k = 1.0 / S
    for c in pl:
        s = c.start_point
        parts.append(f"M{s.x*k:.2f},{s.y*k:.2f}")
        for seg in c.segments:
            if seg.is_corner:
                parts.append(f"L{seg.c.x*k:.2f},{seg.c.y*k:.2f}L{seg.end_point.x*k:.2f},{seg.end_point.y*k:.2f}")
            else:
                parts.append(f"C{seg.c1.x*k:.2f},{seg.c1.y*k:.2f} {seg.c2.x*k:.2f},{seg.c2.y*k:.2f} {seg.end_point.x*k:.2f},{seg.end_point.y*k:.2f}")
        parts.append("Z")
    return "".join(parts)

svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
       '<title>Run Furever wordmark</title>']
for name, mask, col in layers:
    d = path_d(mask)
    svg.append(f'<path id="{name}" fill="rgb({col[0]},{col[1]},{col[2]})" fill-rule="evenodd" d="{d}"/>')
svg.append("</svg>")
open(OUT, "w").write("\n".join(svg))
print([(n, c) for n, m, c in layers])
