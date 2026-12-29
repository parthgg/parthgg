# Builds the hero body and the pedestrians from CC0 MakeHuman data (as packaged in the npm package "ara3d-data").
import sys, os, json, struct, gzip, numpy as np
from PIL import Image
A = sys.argv[1]; OUT = sys.argv[2]
def load(f):
    b = open(os.path.join(A, f), 'rb').read(); b = gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b
    n = struct.unpack('<I', b[4:8])[0]; h = json.loads(b[8:8 + n]); d = b[8 + n:]; T = {'Float32Array': '<f4', 'Uint32Array': '<u4', 'Uint16Array': '<u2', 'Int16Array': '<i2', 'Uint8Array': 'u1'}
    return h['meta'], {a['name']: np.frombuffer(d, T[a['type']], a['length'], a['offset']) for a in h['arrays']}
BM, B = load('base.pack'); TM, TG = load('targets.pack'); NV = BM['vertexCount']; names = [b['name'] for b in BM['bones']]; par = {b['name']: b['parent'] for b in BM['bones']}; NB = len(names)
def dec(k):
    o, n, s = TM['targets'][k]; i = np.cumsum(TG['idx'][o:o + n].astype(np.int64)); f = lambda c: np.cumsum((TG[c + 'lo'][o:o + n].astype(np.uint16) | (TG[c + 'hi'][o:o + n].astype(np.uint16) << 8)).astype(np.int16).astype(np.int64)) * s
    return i & 65535, np.stack([f('x'), f('y'), f('z')], 1)
def shape(mix):
    p = B['positions'].reshape(-1, 3).astype(float).copy()
    for k, w in mix.items(): i, d = dec(k); p[i] += d * w
    return p
W = np.zeros((NV, NB)); o = B['wOff']
for v in range(NV): W[v, B['wBone'][o[v]:o[v + 1]]] = B['wVal'][o[v]:o[v + 1]]
def fit(f, p):
    m, a = load(f); r = a['refs'].reshape(-1, 3); w = a['weights'].reshape(-1, 3); s = np.array([abs(p[q[0]][i] - p[q[1]][i]) / q[2] for i, q in enumerate(m['scale'])]); q = (p[r] * w[..., None]).sum(1) + a['offsets'].reshape(-1, 3) * s
    ww = (W[r] * w[..., None]).sum(1).clip(0); return m, a, q, ww / ww.sum(1, keepdims=True).clip(1e-6)
def joint(p, n, e='head'): return p[BM['joints'][f'{n}____{e}']].mean(0)
def rot(ax, a):
    ax = np.array(ax, float); ax /= np.linalg.norm(ax); K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K
def pose(p, turns): # bone -> rotation about its own joint, carried by its children
    M = {}
    def g(n):
        if n is None or n == '': return np.eye(4)
        if n not in M:
            m = np.eye(4)
            if n in turns: j = joint(p, n); m[:3, :3] = turns[n]; m[:3, 3] = j - turns[n] @ j
            M[n] = g(par.get(n)) @ m
        return M[n]
    return np.stack([g(n) for n in names])
def skin(q, w, M): h = np.c_[q, np.ones(len(q))]; return np.einsum('vb,bij,vj->vi', w, M, h)[:, :3]
def tris(a):
    out = []; ou = []; i = 0; fv = a['faceVerts']; fu = a['faceUVs']; sz = a.get('faceSizes')
    for s in map(int, sz if sz is not None else [4] * (len(fv) // 4)):
        for k in range(1, s - 1): out.append([fv[i], fv[i + k], fv[i + k + 1]]); ou.append([fu[i], fu[i + k], fu[i + k + 1]])
        i += s
    return np.array(out, int), np.array(ou, int)
def normals(p, t): n = np.zeros_like(p); f = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]); [np.add.at(n, t[:, i], f) for i in range(3)]; return n / np.linalg.norm(n, axis=1, keepdims=True).clip(1e-9)
def write(f, meta, arr):
    off = 0; L = []; D = b''
    for k, v in arr.items(): b = v.tobytes(); b += b'\0' * (-len(b) % 4); L.append([k, v.dtype.name, off, v.size]); D += b; off += len(b)
    h = json.dumps({**meta, 'arrays': L}, separators=(',', ':')).encode(); h += b' ' * (-len(h) % 4); open(os.path.join(OUT, f), 'wb').write(struct.pack('<I', len(h)) + h + D); print(f, len(h) + len(D))
def curl(p, k):
    t = {}
    for s, sg in (('L', 1), ('R', -1)):
        for f in range(2, 6):
            for j in range(1, 4):
                n = f'finger{f}-{j}.{s}'; d = joint(p, n, 'tail') - joint(p, n); across = joint(p, f'finger2-1.{s}') - joint(p, f'finger5-1.{s}'); t[n] = rot(across, -sg * k * (.55, .8, .6)[j - 1] * (.8 + .1 * f))
    return t
MY = ['hip', 'spine', 'chest', 'head', 'aL', 'fL', 'hL', 'tL', 'sL', 'oL', 'aR', 'fR', 'hR', 'tR', 'sR', 'oR']
def mine(n):
    s = n[-1] if n[-2:] in ('.L', '.R') else ''
    for k, v in (('upperarm', 'a'), ('lowerarm', 'f'), ('wrist', 'h'), ('metacarpal', 'h'), ('finger', 'h'), ('upperleg', 't'), ('lowerleg', 's'), ('foot', 'o'), ('toe', 'o')):
        if n.startswith(k): return v + s
    if n in ('root', 'spine05') or n.startswith('pelvis'): return 'hip'
    if n in ('spine04', 'spine03'): return 'spine'
    if n in ('spine02', 'spine01') or n[:5] in ('breas', 'clavi', 'shoul') or n == 'neck01': return 'chest'
    return 'head'
def hero():
    u = 'macrodetails/universal-male-young-'; q = 'macrodetails/proportions/male-young-'
    p = shape({'macrodetails/caucasian-male-young': .5, 'macrodetails/african-male-young': .5, u + 'maxmuscle-averageweight': .85, u + 'averagemuscle-averageweight': .15, q + 'maxmuscle-averageweight-idealproportions': .8, 'macrodetails/height/male-young-maxmuscle-averageweight-maxheight': .25, 'torso/torso-muscle-dorsi-incr': .35, 'torso/torso-muscle-pectoral-incr': .3})
    m, a, v, w = fit('proxies/body_male_muscle_13290.pack', p); M = pose(p, curl(p, .5)); v = skin(v, w, M); t, _ = tris(a); n = len(v); s = .1; y0 = v[:, 1].min(); g = lambda x: (x - [0, y0, 0]) * s; v = g(v); J = lambda b, e='head': g(joint(p, b, e))
    ed = np.unique(np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), 1), axis=0); deg = np.bincount(ed.ravel(), minlength=n)
    def lap(x): r = np.zeros_like(x); np.add.at(r, ed[:, 0], x[ed[:, 1]]); np.add.at(r, ed[:, 1], x[ed[:, 0]]); return r / deg.reshape((-1,) + (1,) * (x.ndim - 1)).clip(1)
    ey = J('eye.L'); hc = (J('head') + J('head', 'tail')) / 2; ss = lambda x, a_, b_: (lambda k: k * k * (3 - 2 * k))(np.clip((x - a_) / (b_ - a_), 0, 1)); H = v[:, 1] > J('neck03')[1]
    d = np.linalg.norm((np.abs(v[:, :1]) * [1, 0, 0] + v * [0, 1, 1] - ey) * [.85, 1.15, .6], axis=1); mask = 1 - ss(d, .022, .036)
    mouth = ey - [ey[0], .072, 0]; d2 = np.linalg.norm((v - mouth) * [.75, 1.1, .5], axis=1); mask = np.maximum(mask, 1 - ss(d2, .02, .036)); ear = np.abs(v[:, 0]) > np.percentile(np.abs(v[H, 0]), 80); mask = np.maximum(mask, ((np.abs(v[:, 0]) > .066) & (np.abs(v[:, 1] - ey[1]) < .06) & (v[:, 2] < ey[2] - .045)).astype(float)); mask *= H
    for _ in range(140): v += (lap(v) - v) * mask[:, None]
    for _ in range(8): v += (lap(v) - v) * (H * .5)[:, None]
    ft = 1 - ss(v[:, 1], .07, .13)
    for _ in range(70): v += (lap(v) - v) * (ft * .9 * ss(v[:, 2], .06, .12))[:, None]
    for S in (1, -1): # boot toe-cap: pull the toes out to one rounded outline
        k = np.where((v[:, 0] * S > 0) & (v[:, 1] < .11) & (v[:, 2] > .05))[0]; q = v[k]; xc = np.interp(q[:, 2], np.linspace(.05, q[:, 2].max(), 8), [np.median(q[np.abs(q[:, 2] - z) < .03, 0]) for z in np.linspace(.05, q[:, 2].max(), 8)]); yc = .03; dx, dy = q[:, 0] - xc, q[:, 1] - yc; th, rad = np.arctan2(dy, dx), np.hypot(dx, dy)
        dth = np.abs((th[:, None] - th[None] + np.pi) % (2 * np.pi) - np.pi); near = (dth < .3) & (np.abs(q[:, None, 2] - q[None, :, 2]) < .016); env = np.where(near, rad[None], 0).max(1); b = ss(q[:, 2], .06, .11); nr = rad + (env - rad) * b; v[k, 0] = xc + np.cos(th) * nr; v[k, 1] = yc + np.sin(th) * nr
    tc = ((v[:, 1] < .12) * ss(v[:, 2], .05, .10))
    for _ in range(40): v += (lap(v) - v) * (tc * .8)[:, None]
    N = normals(v, t); v += N * (.0025 + .0065 * (1 - ss(v[:, 1], .3, .34)) + .001 * H)[:, None]; v[:, 1] = np.where(v[:, 1] < .012, 0, v[:, 1]); N = normals(v, t)
    c = ((lap(v) - v) * N).sum(1); [c := lap(c) for _ in range(2)]; cav = np.clip(128 + c / .0009 * 17, 0, 255).astype(np.uint8)
    m2, a2, v2, w2 = fit('proxies/shoes_shoes03.pack', p); v2 = g(skin(v2, w2, M)); t2, _ = tris(a2); v2 += normals(v2, t2) * .0045; print('boot', v2.min(0).round(3), v2.max(0).round(3), len(t2))
    bt = 1 - ss(v[:, 1], .10, .17); v -= N * (.013 * bt)[:, None]; v[:, 1] += (.02 * (v[:, 1] < .06)); drop = v[:, 1] < .085; t = t[~drop[t].all(1)]
    w16 = np.zeros((n, 16)); [w16.__setitem__((slice(None), MY.index(mine(b))), w16[:, MY.index(mine(b))] + w[:, i]) for i, b in enumerate(names)]
    for _ in range(3): w16 = w16 * .5 + lap(w16) * .5
    x16 = np.zeros((len(v2), 16)); [x16.__setitem__((slice(None), MY.index(mine(b))), x16[:, MY.index(mine(b))] + w2[:, i]) for i, b in enumerate(names)]
    t = np.concatenate([t, t2 + n]); v = np.concatenate([v, v2]); w16 = np.concatenate([w16, x16]); cav = np.concatenate([cav, np.full(len(v2), 150, np.uint8)]); n = len(v); v[:, 1] -= v2[:, 1].min()
    ix = np.argsort(-w16, 1)[:, :4]; ww = np.take_along_axis(w16, ix, 1); ww /= ww.sum(1, keepdims=True); wq = np.round(ww * 255); wq[:, 0] += 255 - wq.sum(1)
    j = {'hip': (J('upperleg01.L') * [0, 1, 1] + J('spine05') * [0, 1, 1]) / 2, 'spine': J('spine04'), 'chest': J('spine02'), 'head': J('neck02'), 'eye': ey, 'crown': [0, v[:, 1].max(), 0]}
    for S in 'LR': j |= {'a' + S: J('upperarm01.' + S), 'f' + S: J('lowerarm01.' + S), 'h' + S: J('wrist.' + S), 'k' + S: J(f'finger3-1.{S}'), 't' + S: J('upperleg01.' + S), 's' + S: J('lowerleg01.' + S), 'o' + S: J('foot.' + S)}
    write('hero.bin', {'n': n, 'joints': {k: [round(float(x), 4) for x in q_] for k, q_ in j.items()}}, {'p': np.round(v * 10000).astype(np.int16), 'c': cav, 'si': ix.astype(np.uint8), 'sw': wq.astype(np.uint8), 'i': t.astype(np.uint16)}); print({k: np.round(q_, 3).tolist() for k, q_ in j.items()})
def person(id, sex, eth, outfit, tex, hair, htex, shoes, skint, extra={}):
    u = f'macrodetails/universal-{sex}-young-averagemuscle-averageweight'; p = shape({f'macrodetails/{eth}-{sex}-young': 1, u: 1, **extra}); T = curl(p, .55)
    for S, sg in (('L', 1), ('R', -1)):
        d = joint(p, f'lowerarm01.{S}') - joint(p, f'upperarm01.{S}'); a = np.arctan2(abs(d[0]), -d[1]); T[f'upperarm01.{S}'] = rot([0, 0, 1], -sg * (a - .17)); T[f'lowerarm01.{S}'] = rot([1, 0, 0], -.25)
    M = pose(p, T); at = Image.new('RGBA', (1024, 1024), (128, 128, 128, 255)); P, Nn, U, K, I = [], [], [], [], []; base = 0; gone = np.zeros(NV, bool); L = [(outfit, tex, (0, 0, 512)), (shoes, f'outfit_{shoes[6:]}.jpg', (512, 512, 256)), (hair, htex, (0, 512, 512)), ('body_male1591' if sex == 'male' else 'body_female1605', skint, (512, 0, 512)), ('eyes_low-poly', 'eyes_brown.png', (768, 512, 256))]
    cloth = [load(f'proxies/{x[0]}.pack')[1]['deleteVerts'] for x in L[:3]]; [gone.__setitem__(c.astype(int), True) for c in cloth if len(c)]
    for f, tx, (x, y, z) in L:
        m, a, q, w = fit(f'proxies/{f}.pack', p); t, tu = tris(a); r = a['refs'].reshape(-1, 3).astype(int)
        if f.startswith('body'): dead = gone[r].all(1); k = ~dead[t].all(1); t, tu = t[k], tu[k]
        q = skin(q, w, M); nn = normals(q, t); uv = a['uvs'].reshape(-1, 2); im = Image.open(os.path.join(A, 'textures', tx)).convert('RGBA').resize((z, z), Image.LANCZOS); at.paste(im, (x, y))
        key, inv = np.unique(t.ravel() * 1000000 + tu.ravel(), return_inverse=True); vi, ui = key // 1000000, key % 1000000; P.append(q[vi]); Nn.append(nn[vi]); c = np.clip(uv[ui], 0, 1); U.append(np.c_[(x + 1 + c[:, 0] * (z - 2)) / 1024, (y + 1 + (1 - c[:, 1]) * (z - 2)) / 1024])
        S = lambda *b: w[:, [i for i, n in enumerate(names) if n.startswith(b)]].sum(1); K.append(np.stack([S('upperleg', 'lowerleg', 'foot', 'toe'), S('lowerleg', 'foot', 'toe'), S('upperarm', 'lowerarm', 'wrist', 'metacarpal', 'finger'), S('lowerarm', 'wrist', 'metacarpal', 'finger')], 1)[vi]); I.append(inv.reshape(-1, 3) + base); base += len(key)
    P, Nn, U, K, I = map(np.concatenate, (P, Nn, U, K, I)); y0 = P[:, 1].min(); jj = lambda b: [round(float(v), 3) for v in (skin(joint(p, b)[None], np.eye(NB)[[names.index(b)]], M)[0] - [0, y0, 0]) * .1]
    P = (P - [0, y0, 0]) * .1; write(f'{id}.bin', {'n': len(P), 'hip': jj('upperleg01.L'), 'knee': jj('lowerleg01.L'), 'sho': jj('upperarm01.L'), 'elb': jj('lowerarm01.L')}, {'p': np.round(P * 10000).astype(np.int16), 'nr': np.round(Nn * 127).astype(np.int8), 'uv': np.round(U * 65535).astype(np.uint16), 'k': np.round(K.clip(0, 1) * 255).astype(np.uint8), 'i': I.astype(np.uint16)}); at.save(os.path.join(OUT, f'{id}.webp'), quality=78, method=6); print(id, len(I), 'tris', os.path.getsize(os.path.join(OUT, f'{id}.webp')))
os.makedirs(OUT, exist_ok=True); hero()
if len(sys.argv) > 3: sys.exit()
tall = lambda s, k: {f'macrodetails/height/{s}-young-averagemuscle-averageweight-maxheight': k}
person('p0', 'male', 'caucasian', 'outfit_male_casualsuit03', 'outfit_male_casualsuit03.jpg', 'hair_short02', 'hair_short02.png', 'shoes_shoes02', 'skin_young_caucasian_male.jpg', tall('male', .3))
person('p1', 'female', 'african', 'outfit_female_casualsuit01', 'outfit_female_casualsuit01_solid.jpg', 'hair_ponytail01', 'hair_ponytail01.png', 'shoes_shoes01', 'skin_young_african_female.jpg')
person('p2', 'male', 'african', 'outfit_male_casualsuit06', 'outfit_male_casualsuit06_solid.jpg', 'hair_short04', 'hair_short04.png', 'shoes_shoes05', 'skin_young_african_male.jpg', tall('male', .4))
person('p3', 'female', 'asian', 'outfit_female_casualsuit02', 'outfit_female_casualsuit02_solid.jpg', 'hair_bob01', 'hair_bob01.png', 'shoes_shoes03', 'skin_young_asian_female.jpg')
person('p4', 'male', 'asian', 'outfit_male_worksuit01', 'outfit_male_worksuit01.jpg', 'hair_short03', 'hair_short03.png', 'shoes_shoes04', 'skin_middleage_asian_male.jpg')
person('p5', 'male', 'caucasian', 'outfit_male_elegantsuit01', 'outfit_male_elegantsuit01.jpg', 'hair_short01', 'hair_short01.png', 'shoes_shoes02', 'skin_middleage_caucasian_male.jpg', tall('male', .2))
