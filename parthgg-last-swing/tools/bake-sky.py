# Repacks a Poly Haven HDR sky (CC0): upper half only, sun turned to face +u centre, range-compressed so it fits an ordinary image
import sys, re, numpy as np
from PIL import Image
b = open(sys.argv[1], 'rb').read(); m = re.search(rb'\n\n-Y (\d+) \+X (\d+)\n', b); H, W = int(m[1]), int(m[2]); d = np.frombuffer(b, np.uint8, offset=m.end()); o = 0; img = np.zeros((H // 2, W, 4), np.uint8)
for y in range(H // 2):
    o += 4
    for c in range(4):
        x = 0; row = img[y, :, c]
        while x < W:
            n = int(d[o]); o += 1
            if n > 128: row[x:x + n - 128] = d[o]; o += 1; x += n - 128
            else: row[x:x + n] = d[o:o + n]; o += n; x += n
c = img[..., :3] * np.exp2(img[..., 3:].astype(float) - 136); L = c.sum(2); sy, sx = np.unravel_index(L.argmax(), L.shape); print('sun az px', sx, 'elev', 90 - sy / H * 180, 'mean', c.mean((0, 1)), 'max', c.max())
c = np.roll(c, W // 2 - sx, 1); c *= .55 / c.mean(); c = np.minimum(c, 12); Image.fromarray(np.round((c / (c + 1)) ** (1 / 2.2) * 255).astype(np.uint8)).save(sys.argv[2], quality=86, method=6)
