"""Builds a parked auto-rickshaw: python build_auto.py <out.glb>.  Metres, front faces -Y."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hardsurface import *
M['hood'] = mat('hood', (.75, .47, .02), .62); M['glass'] = mat('glass', (.05, .06, .07), .06)
AF, AL, AR_ = (0, -1.02, .205), (.50, .82, .205), (-.50, .82, .205)
for A in (AF, AL, AR_):
    w = .052; lathe('body', 'tyre', [(.12, -w * .8), (.135, -w), (.17, -w * 1.08), (.195, -w * .8), (.205, -w * .3), (.205, w * .3), (.195, w * .8), (.17, w * 1.08), (.135, w), (.12, w * .8)], 'rubber', A, nr=48); lathe('body', 'rim', [(0, -.03), (.03, -.045), (.05, -.02), (.10, -.015), (.125, -w * .8), (.125, w * .8), (.10, .015), (.05, .02), (.03, .045), (0, .03)], 'alloy', A, nr=36)
# lower tub: front nose swept into the cabin
loft('body', 'tub', [(-.95, 0, .52, .20, .16), (-.86, 0, .54, .36, .24), (-.70, 0, .55, .50, .30), (-.52, 0, .52, .58, .27)], 'paint', ns=26, nr=56, e=3)
loft('body', 'floor', [(-.60, 0, .30, .58, .055), (0, 0, .30, .62, .055), (.30, 0, .30, .64, .06)], 'dark', ns=8, e=6)
loft('body', 'rear', [(.22, 0, .55, .64, .29), (.60, 0, .56, .655, .30), (1.05, 0, .58, .64, .28), (1.20, 0, .60, .60, .24)], 'paint', ns=26, nr=56, e=7)
loft('body', 'nose', [(-1.00, 0, .60, .10, .10), (-.94, 0, .62, .17, .15), (-.84, 0, .66, .24, .20)], 'paint', ns=16, nr=36, e=2.4)
V, F = [], []; na, nb = 24, 12
for i in range(na + 1):
    t = math.radians(8 + 150 * i / na)
    for j in range(nb + 1): u = j / nb * 2 - 1; r = .265 - .05 * abs(u) ** 2.5; V.append((u * .10, AF[1] - r * math.cos(t), AF[2] + r * math.sin(t)))
F = [(i * (nb + 1) + j, i * (nb + 1) + j + 1, (i + 1) * (nb + 1) + j + 1, (i + 1) * (nb + 1) + j) for i in range(na) for j in range(nb)]; mods(obj('body', 'fender', V, F, 'paint'), solid=.008)
# canvas hood: roof, rear wall, with seams
def hood(n, m, g, y0, y1, zt):
    V = []; na, nb = 30, 40
    for i in range(na + 1):
        y = y0 + (y1 - y0) * i / na; f = i / na; h = zt - .05 * (1 - f) ** 3 * 2 - .10 * max(0, f - .8) ** 2 * 25; w = .60 + .05 * min(1, f * 3) + g
        for j in range(nb + 1): t = math.pi * j / nb; c, s_ = math.cos(t), math.sin(t); sag = .006 * math.cos(f * math.pi * 8); V.append((math.copysign(abs(c) ** .32, c) * w, y, h - .30 + (abs(s_) ** .45) * (.30 + g + sag)))
    return mods(obj('body', n, V, [(i * (nb + 1) + j, i * (nb + 1) + j + 1, (i + 1) * (nb + 1) + j + 1, (i + 1) * (nb + 1) + j) for i in range(na) for j in range(nb)], m), solid=.012)
hood('roof', 'hood', 0, -.66, 1.20, 1.74); cube('body', 'back', (0, 1.17, 1.15), (1.26, .02, .72), 'hood', .01); cube('body', 'back_window', (0, 1.183, 1.28), (.62, .012, .26), 'glass', .02)
for s in (-1, 1): cube('body', 'side_panel', (s * .645, .98, 1.14), (.014, .40, .66), 'hood', .006); tube('body', 'post_r', [(s * .64, .78, .80), (s * .64, .78, 1.48)], .016, 'dark', 4, 10); tube('body', 'post_f', [(s * .50, -.74, .82), (s * .56, -.60, 1.46), (s * .58, -.50, 1.62)], .018, 'dark', 14, 10); tube('body', 'handrail', [(s * .60, .20, .86), (s * .62, .26, 1.15), (s * .64, .70, 1.18)], .011, 'chrome', 16, 10)
V = [(x, -.76 + (z - .82) * .22 + .10 * x * x * 2, z) for z in (.84, 1.05, 1.30, 1.52) for x in np.linspace(-.49 , .49, 12)]; obj('body', 'windscreen', V, [(j * 12 + i, j * 12 + i + 1, (j + 1) * 12 + i + 1, (j + 1) * 12 + i) for j in range(3) for i in range(11)], 'glass'); tube('body', 'wiper', [(.05, -.775, .87), (.18, -.72, 1.12)], .005, 'dark', 4, 6)
cube('body', 'seat_f', (0, -.12, .58), (.62, .34, .10), 'seat', .035); cube('body', 'seat_r', (0, .62, .66), (1.12, .44, .14), 'seat', .05); cube('body', 'seat_rb', (0, .90, .98), (1.12, .12, .50), 'seat', .05); cube('body', 'seat_base', (0, .62, .45), (1.1, .42, .30), 'dark', .02)
tube('body', 'bar', [(-.30, -.42, 1.0), (0, -.50, 1.02), (.30, -.42, 1.0)], .014, 'dark', 14, 10); tube('body', 'stem', [(0, -.50, 1.0), (0, -.72, .55)], .025, 'dark', 5, 12)
lathe('body', 'head_ring', [(.070, .03), (.085, 0), (.080, -.012), (.070, -.010)], 'chrome', (0, -1.00, .665), 'y', 36); lathe('body', 'head_lamp', [(0, -.022), (.03, -.020), (.055, -.012), (.072, 0)], 'lamp', (0, -1.00, .665), 'y', 36)
for s in (-1, 1):
    lathe('body', 'ind', [(0, -.02), (.02, -.015), (.026, 0)], 'amber', (s * .30, -.885, .70), 'y', 20); cube('body', 'tail_l', (s * .54, 1.205, .66), (.09, .02, .13), 'tail', .008); cube('body', 'ind_r', (s * .54, 1.205, .55), (.09, .02, .05), 'amber', .006); tube('body', 'mir', [(s * .52, -.70, .98), (s * .68, -.78, 1.10)], .007, 'dark', 5, 8); cube('body', 'mirror', (s * .70, -.79, 1.14), (.10, .02, .14), 'dark', .012); cube('body', 'flap', (s * .50, 1.09, .20), (.16, .01, .18), 'rubber', .003)
cube('body', 'bumper', (0, 1.235, .40), (1.15, .035, .05), 'dark', .012); cube('body', 'plate', (0, 1.225, .55), (.34, .008, .12), 'plate', .003); cube('body', 'stripe', (0, .62, .845), (1.318, 1.16, .022), 'trim', .006); cube('body', 'meter', (.36, -.60, 1.06), (.11, .07, .13), 'dark', .012); cube('body', 'meter_screen', (.36, -.560, 1.075), (.085, .004, .035), 'tail', .002)
for i in range(9): cube('body', 'vent', (0, 1.208, .60 + i * .018), (.42, .008, .008), 'dark', 0)
del G['steer'], G['wheel_f'], G['wheel_r']
finish(sys.argv[1], dict(body=(0, 0, 0)), 'auto')
