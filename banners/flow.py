import sys
W, H = 10800, 1350
BG = sys.argv[1] if len(sys.argv) > 1 else ''

# photos: (file, x, y, w, h, rot, object-position)
P = [
 (28,   0,    0, 1250, 840,  0,   '50% 40%'),   # cover: start line (bleeds into 2)
 (1676, 1360, 170, 560, 750, -2,  '50% 60%'),   # dawn
 (9,    2040, 540, 1080, 720, 2,  '50% 50%'),   # warm-up (bleeds 2|3)
 (44,   3400, 90, 620, 830, -2,   '50% 55%'),   # the why: dog
 (37,   4110, 610, 400, 560, 3,   '50% 60%'),   # dog on leash (bleeds 4|5)
 (105,  4600, 140, 330, 470, -3,  '50% 28%'),
 (923,  4960, 320, 330, 470, 2,   '50% 28%'),
 (1042, 5320, 500, 330, 470, -2,  '50% 32%'),   # bleeds 5|6
 (47,   5980, 300, 740, 1050, 0,  '50% 62%'),   # fog (bleeds 6|7, bottom)
 (478,  6820, 110, 640, 860, -2,  '50% 60%'),   # finish
 (426,  7680, 150, 430, 600, 2,   '50% 30%'),
 (697,  8150, 380, 430, 600, -2,  '50% 30%'),
 (893,  8740, 110, 560, 760, 2,   '50% 40%'),   # panda
 (502,  9250, 720, 720, 480, -3,  '50% 55%'),   # push-ups (bleeds 9|10)
 (650,  9990, 120, 760, 450, 2,   '50% 55%'),   # group
]

# text blocks: (x, y, small, line1, line2, size, sub)
T = [
 (70, 905, 'RUN FUREVER 2026 &nbsp;·&nbsp; 20.12.2026', 'We ran.', 'They won.', 150, ''),
 (1360, 975, '05:30 AM', 'Still dark.', 'Already here.', 112, ''),
 (2240, 120, 'THE WARM-UP', 'Cold morning.', 'Warm hearts.', 112, ''),
 (3400, 965, 'THE WHY', 'For the ones', 'who can\'t run.', 100, ''),
 (4600, 1050, 'ON THE COURSE', 'Every km,', 'a reason.', 108, ''),
 (5440, 70, 'THE GRIND', 'Through', 'the fog.', 112, ''),
 (6820, 1015, 'THE FINISH', 'Finish line', 'feels.', 112, ''),
 (7680, 1015, 'MEDALS EARNED', 'Bronze,', 'well earned.', 100, ''),
 (8740, 935, 'AFTER THE RUN', 'Panda hugs', '& push-ups.', 92, ''),
 (9990, 640, 'FROM ALL OF US', 'Thank you,', 'Chandigarh.', 116, 'Your run. Their life. See you next year.'),
]

# route waypoints (passes behind photos, avoids text)
R = [(760,1185),(1120,900),(1300,640),(1700,520),(2150,430),(2600,560),(3050,470),(3300,360),
     (3700,560),(4200,860),(4500,975),(4900,840),(5300,620),(5750,520),(6150,700),(6600,960),
     (6950,720),(7250,1000),(7400,1010),(7700,960),(7900,920),(8300,1010),(8650,880),(9000,640),(9500,560),(9900,600)]

def catmull(pts):
    d = f'M{pts[0][0]},{pts[0][1]}'
    for i in range(len(pts)-1):
        p0 = pts[max(i-1,0)]; p1 = pts[i]; p2 = pts[i+1]; p3 = pts[min(i+2,len(pts)-1)]
        c1 = (p1[0]+(p2[0]-p0[0])/6, p1[1]+(p2[1]-p0[1])/6)
        c2 = (p2[0]-(p3[0]-p1[0])/6, p2[1]-(p3[1]-p1[1])/6)
        d += f' C{c1[0]:.0f},{c1[1]:.0f} {c2[0]:.0f},{c2[1]:.0f} {p2[0]},{p2[1]}'
    return d

def marker(x, y, label, big=False, left=False):
    r = 16 if big else 11
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="#C8F31D"/><circle cx="{x}" cy="{y}" r="{r-6}" fill="#06241a"/>'
            f'<text x="{x-26 if left else x+26}" y="{y-22}" text-anchor="{"end" if left else "start"}" font-family="Mont" font-weight="900" font-size="20" letter-spacing="4" fill="#C8F31D">{label}</text>')

svg = (f'<svg width="{W}" height="{H}" style="position:absolute;left:0;top:0">'
       f'<path d="{catmull(R)}" fill="none" stroke="#C8F31D" stroke-width="6" stroke-linecap="round" stroke-dasharray="2 18"/>'
       + marker(*R[0], 'START', True) + marker(4500, 975, '5K') + marker(7400, 1010, 'FINISH · 10K', True, True)
       + '</svg>')

photos = ''.join(
    f'<div class="p" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;transform:rotate({r}deg)">'
    f'<img src="assets/carousel/c{n}.jpg" style="object-position:{pos}"></div>' for n, x, y, w, h, r, pos in P)

texts = ''
for x, y, s, l1, l2, fs, sub in T:
    texts += (f'<div class="t" style="left:{x}px;top:{y}px"><div class="s">{s}</div>'
              f'<div class="an" style="font-size:{fs}px">{l1}</div>'
              f'<div class="an li" style="font-size:{fs}px">{l2}</div>'
              + (f'<div class="sub">{sub}</div>' if sub else '') + '</div>')

bg = f"url({BG}) center/cover," if BG else ''
html = f'''<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:Anton;src:url(fonts/Anton.ttf)}}
@font-face{{font-family:Mont;font-weight:500;src:url(../fonts/mont2.ttf)}}
@font-face{{font-family:Mont;font-weight:800;src:url(../fonts/mont4.ttf)}}
@font-face{{font-family:Mont;font-weight:900;src:url(../fonts/mont5.ttf)}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{width:{W}px;height:{H}px}}
.pg{{position:relative;width:{W}px;height:{H}px;overflow:hidden;font-family:Mont;color:#F2E9D2;
 background:{bg}linear-gradient(100deg,#0e4a30 0%,#0b3a26 30%,#083020 55%,#0b3a26 80%,#06241a 100%)}}
.p{{position:absolute;border-radius:22px;overflow:hidden;box-shadow:0 8px 22px rgba(0,0,0,.22)}}
.p img{{width:100%;height:100%;object-fit:cover;display:block}}
.t{{position:absolute}}
.s{{font-weight:900;font-size:20px;letter-spacing:.3em;color:#C8F31D;margin-bottom:14px}}
.an{{font-family:Anton;text-transform:uppercase;line-height:1}}
.li{{color:#C8F31D;transform:skewX(-9deg);transform-origin:left;margin-top:4px}}
.sub{{font-weight:500;font-size:28px;color:rgba(242,233,210,.85);margin-top:22px}}
</style></head><body><div class="pg">{svg}{photos}{texts}
<div style="position:absolute;left:70px;top:1268px;font-weight:800;font-size:18px;letter-spacing:.3em;color:rgba(242,233,210,.65)">SWIPE TO RELIVE IT &rarr;</div>
<div style="position:absolute;left:9990px;top:1150px;font-weight:800;font-size:20px;letter-spacing:.24em;color:rgba(242,233,210,.75)">PHOTOS LIVE &nbsp;·&nbsp; <span style="color:#C8F31D">LINK IN BIO</span> &nbsp;·&nbsp; @RUN.FUREVER</div>

</div></body></html>'''
open('flow.html', 'w').write(html)
print('ok')
