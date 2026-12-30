"""Builds one rider in Blender and writes <out>/<name>.glb.   python build_character.py <name> <out dir>
Needs bpy 5.3, the MPFB add-on and the MakeHuman asset packs (see README)."""
import bpy, sys, os, glob, math, random
import numpy as np
from mathutils import Vector, Matrix, Quaternion
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from characters import C
from bl_ext.user_default.mpfb.services import LocationService, HumanService, TargetService, ObjectService
NAME, OUT = sys.argv[1], sys.argv[2]; cfg = C[NAME]; random.seed(NAME); rng = np.random.default_rng(len(NAME) * 7 + ord(NAME[0]))
DATA = LocationService.get_user_data(); TG = LocationService.get_mpfb_data('targets')
for o in list(bpy.data.objects): bpy.data.objects.remove(o)

# ---------- body
m = cfg['macro']; d = TargetService.get_default_macro_info_dict()
for k in ('gender', 'age', 'muscle', 'weight', 'height', 'proportions'): d[k] = m[k]
d['race'] = dict(zip(('asian', 'caucasian', 'african'), m['race']))
body = HumanService.create_human(macro_detail_dict=d); body.name = 'body'
for t, w in cfg['face'].items():
    for s in ('lr' if '{}' in t else 'x'):
        TargetService.load_target(body, os.path.join(TG, t.format(s) + '.target.gz'), weight=w)
rig = HumanService.add_builtin_rig(body, 'game_engine'); rig.name = NAME

def asset(kind, n):
    f = glob.glob(f'{DATA}/{kind}/{n}/*.mhclo')
    if not f: raise SystemExit(f'no asset {kind}/{n}')
    return f[0]
def add(kind, n, typ):
    before = set(bpy.data.objects); o = HumanService.add_mhclo_asset(asset(kind, n), body, asset_type=typ, subdiv_levels=0, material_type='MAKESKIN')
    o = o or [x for x in set(bpy.data.objects) - before if x.type == 'MESH'][0]; o.name = n; return o
def mhmat(folder):
    out = {}; fs = glob.glob(folder + '/*.mhmat')
    for l in open(sorted(fs, key=len)[0], errors='ignore'):
        p = l.split()
        if len(p) > 1 and p[0].endswith('Texture'):
            f = os.path.join(folder, ' '.join(p[1:]))
            if os.path.exists(f): out[p[0]] = f
        if len(p) == 4 and p[0] == 'diffuseColor': out['col'] = tuple(map(float, p[1:]))
    return out

# ---------- pictures
def load(f, size):
    im = bpy.data.images.load(f); w, h = im.size
    if max(w, h) > size: im.scale(max(1, w * size // max(w, h)), max(1, h * size // max(w, h)))
    a = np.empty(len(im.pixels), 'f'); im.pixels.foreach_get(a); a = a.reshape(im.size[1], im.size[0], 4); bpy.data.images.remove(im); return a
def image(n, a, data=False):
    im = bpy.data.images.new(n, a.shape[1], a.shape[0], alpha=True)
    if data: im.colorspace_settings.name = 'Non-Color'
    im.pixels.foreach_set(a.astype('f').ravel()); im.pack(); return im
def to_srgb(c): c = np.asarray(c, 'f'); return np.where(c < .0031, c * 12.92, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - .055)
def recolour(a, col, keep=.9):  # swap the dye, keep the weave, seams and wear
    lum = a[..., :3] @ np.array([.3, .59, .11], 'f'); on = a[..., 3] > .5; mid = np.median(lum[on]) if on.any() else .5
    a[..., :3] = np.clip(to_srgb(col) * (np.maximum(lum, .002)[..., None] / max(mid, .02)) ** (keep * (.55 if mid < .15 else .8)), 0, 1); return a
def material(n, base, normal=None, rough=.8, alpha=False, col=None):
    mt = bpy.data.materials.new(n); mt.use_nodes = True; nt = mt.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough
    if base is not None:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = image(n + '_c', base); nt.links.new(t.outputs[0], b.inputs['Base Color'])
        if alpha: nt.links.new(t.outputs[1], b.inputs['Alpha'])
    elif col: b.inputs['Base Color'].default_value = (*col, 1)
    if normal is not None:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = image(n + '_n', normal, True); q = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(t.outputs[0], q.inputs[1]); nt.links.new(q.outputs[0], b.inputs['Normal'])
    mt.use_backface_culling = False; return mt
def put(o, mt): o.data.materials.clear(); o.data.materials.append(mt)

parts = [body]
def wear(kind, n, typ, tag, size, tint=None, rough=.8, alpha=False):
    o = add(kind, n, typ); q = mhmat(os.path.dirname(asset(kind, n))); f = q.get('diffuseTexture'); a = load(f, size) if f else None
    if a is not None and tint: a = recolour(a, tint)
    nf = q.get('normalmapTexture'); put(o, material(f'{tag}_{n}', a, load(nf, size) if nf else None, rough, alpha, q.get('col'))); parts.append(o); return o
for n, o in cfg['wear'].items():
    shoe = any(k in n for k in ('shoe', 'boot', 'sneaker')); wear('clothes', n, 'Clothes', 'leather' if shoe else 'cloth', 1024, o.get('tint'), .55 if shoe else .85)
# overalls and shirts sit over other clothes, so nudge the outer layer
if cfg['hair']: wear('hair', cfg['hair'], 'Hair', 'hair', 1024, cfg['haircol'], .45, True)
wear('eyebrows', cfg['brow'], 'Eyebrows', 'hair', 512, cfg.get('browcol', (.02, .014, .011)), .6, True); wear('eyelashes', 'eyelashes02', 'Eyelashes', 'hair', 512, None, .6, True)
for o in parts[1:]:  # paint the unused parts of each picture so no foreign colour bleeds in at a distance
    if o.data.materials[0].name.startswith('hair'): continue
    for nd in o.data.materials[0].node_tree.nodes:
        if nd.type == 'TEX_IMAGE' and nd.image.name.endswith('_c'):
            im = nd.image; w, h = im.size; a = np.empty(w * h * 4, 'f'); im.pixels.foreach_get(a); a = a.reshape(h, w, 4); us = np.zeros((h, w), bool); ul = o.data.uv_layers.active.data
            for p in o.data.polygons:
                q = np.array([ul[i].uv[:] for i in p.loop_indices]) * (w, h); lo = np.clip(q.min(0).astype(int) - 2, 0, (w - 1, h - 1)); hi = np.clip(q.max(0).astype(int) + 3, 1, (w, h)); us[lo[1]:hi[1], lo[0]:hi[0]] = True
            if us.any(): a[~us, :3] = np.median(a[us][:, :3], 0); a[..., 3] = 1; im.pixels.foreach_set(a.ravel()); im.pack()
eye = add('eyes', 'high-poly', 'Eyes'); ef = glob.glob(f'{DATA}/eyes/materials/*brown*.png'); put(eye, material('eye', load(ef[0], 512), None, .05, True)); parts.append(eye)

# ---------- settle shapes: keep only what can be seen
def bake(o):
    bpy.context.view_layer.objects.active = o
    for x in bpy.data.objects: x.select_set(x is o)
    if o.data.shape_keys: bpy.ops.object.shape_key_add(from_mix=True); [o.shape_key_remove(k) for k in list(o.data.shape_keys.key_blocks)[:-1]]; o.shape_key_clear()
    for md in list(o.modifiers):
        if md.type == 'MASK': bpy.ops.object.modifier_apply(modifier=md.name)
        elif md.type == 'SUBSURF': o.modifiers.remove(md)
JNT = {}
for g in body.vertex_groups:
    if g.name.startswith('joint-'): JNT[g.name[6:]] = g.index
for o in parts: 
    if o is not body: bake(o)
bpy.context.view_layer.objects.active = body
if body.data.shape_keys: bpy.ops.object.select_all(action='DESELECT'); body.select_set(True); bpy.ops.object.shape_key_add(from_mix=True); [body.shape_key_remove(k) for k in list(body.data.shape_keys.key_blocks)[:-1]]; body.shape_key_clear()
def joint(n):
    i = JNT[n]; p = [v.co for v in body.data.vertices if any(g.group == i for g in v.groups)]; return sum(p, Vector()) / len(p)
JNT['lips'] = body.vertex_groups['lips'].index; JNT['scalp'] = body.vertex_groups['scalp'].index
MOUTH, EYE, HEAD2 = joint('lips'), joint('l-eye'), joint('head-2'); H = EYE.z - MOUTH.z
FACE = [(p.center.copy(), p.normal.copy(), p.area, tuple(p.vertices)) for p in body.data.polygons if p.center.z > MOUTH.z - .12]
body_ix = body.vertex_groups['body'].index; inbody = {v.index for v in body.data.vertices if any(g.group == body_ix for g in v.groups)}
FACE = [f for f in FACE if all(i in inbody for i in f[3])]
SCALP = {v.index for v in body.data.vertices if any(g.group == JNT['scalp'] and g.weight > .5 for g in v.groups)}
XW = max(abs(f[0].x) for f in FACE if abs(f[0].z - EYE.z) < .01); LIPW = max(abs(v.co.x) for v in body.data.vertices if any(g.group == JNT['lips'] for g in v.groups))
def hairy(c, n):  # 0 none, 1 beard, 2 moustache
    ax = abs(c.x); r = (c.z - MOUTH.z) / H; side = ax / XW
    if c.y > HEAD2.y + .004 or n.y > .5 or (ax / (LIPW * 1.02)) ** 2 + ((c.z - MOUTH.z) / .0095) ** 2 < 1: return 0
    if .12 < r < .33 and ax < LIPW * 1.12 and c.y < MOUTH.y + .03: return 2
    line = -.12 + .95 * max(0, side - .45) / .55 if side > .45 else -.12
    return 1 if r < max(line, .30 * (ax > LIPW * .98 and ax < LIPW * 1.35)) and c.z > MOUTH.z - .066 + ax * .3 and n.z > -.90 else 0
# painted under-layers: beard shadow and scalp, softened at the edges
from PIL import Image as PI, ImageDraw, ImageFilter
SZ = 2048; MB, MS = PI.new('L', (SZ, SZ)), PI.new('L', (SZ, SZ)); uvd = body.data.uv_layers.active.data
for p in body.data.polygons:
    if not all(i in inbody for i in p.vertices): continue
    poly = [(uvd[i].uv[0] * SZ, uvd[i].uv[1] * SZ) for i in p.loop_indices]
    if all(i in SCALP for i in p.vertices): ImageDraw.Draw(MS).polygon(poly, fill=255)
    elif cfg.get('beard') and p.center.z > MOUTH.z - .12:
        h = hairy(p.center, p.normal)
        if h and (h == 2 or cfg['beard'].get('only') != 'tache'): ImageDraw.Draw(MB).polygon(poly, fill=255)
MB, MS = (np.asarray(x.filter(ImageFilter.GaussianBlur(9)), 'f') / 255 for x in (MB, MS))
bake(body)
# tuck inner clothes under the outer one (the first garment listed is the outermost)
from mathutils.bvhtree import BVHTree
gar = [o for o in parts if o.name in cfg['wear']]
if len(gar) > 1:
    top = gar[0]; bt = BVHTree.FromPolygons([v.co for v in top.data.vertices], [tuple(p.vertices) for p in top.data.polygons]); from collections import Counter
    ec = Counter(k for p in top.data.polygons for k in p.edge_keys); edge = {v for k, n in ec.items() if n == 1 for v in k}; rim = {p.index for p in top.data.polygons if any(v in edge for v in p.vertices)}
    for o in gar[1:]:
        for v in o.data.vertices:
            loc, n, ix, dist = bt.find_nearest(v.co, .03)
            if loc is None or ix in rim and v.co.z < loc.z: continue
            if (v.co - loc).dot(n) > -.006: v.co = loc - n * .006

# ---------- skin: tone, colour variation, and blank out what clothing covers
sk = mhmat(f"{DATA}/skins/{cfg['skin']}"); a = load(sk['diffuseTexture'], 2048)
S = a.shape[0]; used = np.zeros((S, S), bool); uv = body.data.uv_layers.active.data
for p in body.data.polygons:
    q = np.array([uv[i].uv for i in p.loop_indices]) * S; lo = np.clip(q.min(0).astype(int) - 6, 0, S - 1); hi = np.clip(q.max(0).astype(int) + 7, 1, S); used[lo[1]:hi[1], lo[0]:hi[0]] = True
rgb = a[..., :3]; mean = np.median(rgb[used], 0); rgb = np.clip(to_srgb(np.array(cfg['tone'], 'f') ** 2.2) * (np.maximum(rgb, .002) / mean) ** 1.12, 0, 1); grain = np.clip(1 + rng.normal(0, .28, (S, S, 1)), 0, 1.4).astype('f')
if cfg.get('beard'): k = np.clip(MB[..., None] * cfg['beard'].get('paint', .8) * grain, 0, 1); rgb = rgb * (1 - k) + to_srgb(cfg['beard']['col']) * k
if cfg['hair']: k = np.clip(MS[..., None] * .8 * grain, 0, 1); rgb = rgb * (1 - k) + to_srgb(cfg['haircol']) * k
rgb[~used] = np.median(rgb[used], 0); a[..., :3] = rgb; a[..., 3] = 1
g = rgb.mean(-1); pore = rng.normal(0, 1, (S, S)).astype('f'); pore = (pore + np.roll(pore, 1, 0) + np.roll(pore, 1, 1) + np.roll(pore, (1, 1), (0, 1))) / 4; hgt = g * 1.6 + pore * .035
dx = (np.roll(hgt, -1, 1) - np.roll(hgt, 1, 1)) * 2.2; dy = (np.roll(hgt, -1, 0) - np.roll(hgt, 1, 0)) * 2.2; l = np.sqrt(dx * dx + dy * dy + 1)
nm = np.stack([-dx / l * .5 + .5, -dy / l * .5 + .5, 1 / l * .5 + .5, np.ones_like(l)], -1); nm[~used] = (.5, .5, 1, 1)
put(body, material('skin', a, nm, .5))

def rigid(n, verts, faces, mt, uvs=None, bone='head', bones=None):
    me = bpy.data.meshes.new(n); me.from_pydata(verts, [], faces); o = bpy.data.objects.new(n, me); bpy.context.collection.objects.link(o); me.materials.append(mt)
    for p in me.polygons: p.use_smooth = True
    if uvs is not None: ul = me.uv_layers.new(); ul.data.foreach_set('uv', np.array([uvs[l.vertex_index] for l in me.loops], 'f').ravel())
    o.vertex_groups.new(name=bone).add(range(len(verts)), 1, 'REPLACE'); md = o.modifiers.new('rig', 'ARMATURE'); md.object = rig; o.parent = rig; parts.append(o); return o

# ---------- turban: one long cloth wound in layers that cross above the forehead
if cfg.get('turban'):
    top = max(f[0].z for f in FACE); zs = EYE.z + H * .50; ring = [f[0] for f in FACE if abs(f[0].z - zs) < .02]; cx = 0; ys = [p.y for p in ring]; cy = (min(ys) + max(ys)) / 2; ry = (max(ys) - min(ys)) / 2 + .006; rx = max(abs(p.x) for p in ring) + .006
    NU, NV = 220, 90; V, F, U = [], [], []; hgt = top - zs + .062
    for j in range(NV + 1):
        v = j / NV
        for i in range(NU):
            t = 2 * math.pi * i / NU; front = abs(math.atan2(math.sin(t), math.cos(t)))  # 0 at the forehead
            ph = v * 7 + abs(front / math.pi) ** .8 * 4.2 + .12 * math.sin(t * 2 + 1); saw = ph - math.floor(ph); fold = (saw ** 2.2) * (1 - max(0, saw - .9) * 9.5)
            e = math.sin(min(1, v * 1.02) * math.pi / 2); prof = math.cos(e * math.pi / 2 * .97) ** .42 * (1 + .20 * math.sin(min(1, v * 1.7) * math.pi)); bulge = .010 + .0075 * fold + .0016 * math.sin(ph * 40 + 5 * math.sin(t * 9))
            rim = (1 - math.cos(t)) / 2 * -.050 + .020 * math.exp(-(front / .42) ** 2)  # rises to a point in front, drops over the ears
            dirx, diry = math.sin(t), -math.cos(t); k = prof
            V.append((cx + dirx * (rx * k + bulge * (.3 + .7 * k)), cy + diry * (ry * k + bulge * (.3 + .7 * k)) + .012 * e, zs + rim * (1 - e) + hgt * e)); U.append((i / NU * 9, ph * .5))
    for j in range(NV):
        for i in range(NU): a0, b0 = j * NU + i, j * NU + (i + 1) % NU; F.append((a0, b0, b0 + NU, a0 + NU))
    F.append(tuple((NV) * NU + i for i in range(NU)))
    n0 = len(V)  # tuck the bottom edge in so no gap shows
    for i in range(NU): x, y, z = V[i]; V.append((cx + (x - cx) * .86, cy + (y - cy) * .86, z + .012)); U.append((i / NU * 9, 0))
    for i in range(NU): F.append((n0 + i, n0 + (i + 1) % NU, (i + 1) % NU, i))
    W = 512; yy, xx = np.mgrid[0:W, 0:W]; wv = (np.sin(xx * math.pi / 2) * .5 + np.sin(yy * math.pi / 2) * .5); tn = np.zeros((W, W, 4), 'f'); tn[..., 0] = .5 + .10 * np.cos(xx * math.pi / 2); tn[..., 1] = .5 + .10 * np.cos(yy * math.pi / 2); tn[..., 2] = 1; tn[..., 3] = 1
    tc = np.ones((W, W, 4), 'f'); tc[..., :3] = to_srgb(cfg['turban']) * (1 + .05 * wv[..., None] + rng.normal(0, .02, (W, W, 1))); rigid('turban', V, F, material('cloth_turban', np.clip(tc, 0, 1), tn, .8), U)

# ---------- beard and moustache: thousands of real strands
if cfg.get('beard', {}).get('n'):
    b = cfg['beard']; tris = []
    for c, n, ar, vs in FACE:
        h = hairy(c, n)
        if h and (h == 2 or b.get('only') != 'tache'): tris.append((c, n, h == 2, ar * (1.7 if h == 2 else 1)))
    P = np.array([t[3] for t in tris]); P /= P.sum(); V, F, U, NR = [], [], [], []
    for i in rng.choice(len(tris), b['n'], p=P):
        c, n, tache, _ = tris[i]; r1, r2 = rng.normal(0, .0030, 2); tx = n.cross(Vector((0, 0, 1))).normalized(); ty = n.cross(tx); p = c + tx * r1 + ty * r2 - n * .0012
        high = min(1, max(0, (p.z - MOUTH.z) / H - .1) / .5); L = b['len'] * rng.uniform(.65, 1.1) * (min(1, .010 / b['len']) if tache else 1 - .72 * high); w = .00055 * rng.uniform(.7, 1.2)
        down = (Vector((math.copysign(1.1, p.x), -.15, -.8)) if tache else Vector((-p.x * 2.5, -.30, -1))).normalized(); q = p.copy(); dr = (n * .45 + down * .9 + Vector(rng.normal(0, .13, 3))).normalized(); sd = dr.cross(n).normalized(); s0 = len(V); K = 2
        for k in range(K + 1):
            f = k / K; ww = w * (1 - .8 * f); V += [tuple(q - sd * ww), tuple(q + sd * ww)]; U += [(0, f), (1, f)]; nn = (n + sd * rng.normal(0, .25) + dr * .2).normalized(); NR += [tuple(nn), tuple(nn)]
            q = q + dr * (L / K); dr = (dr + down * .6).normalized()
        for k in range(K): z = s0 + 2 * k; F.append((z, z + 1, z + 3, z + 2))
    o = rigid('beard', V, F, material('hair_beard', None, None, .6, col=b['col']), U); o.data.normals_split_custom_set_from_vertices(NR)

# ---------- poses
bones = rig.pose.bones; CH = {'spine_01': 'spine_02', 'spine_02': 'spine_03', 'spine_03': 'neck_01', 'neck_01': 'head'}
for s in 'lr': CH.update({f'clavicle_{s}': f'upperarm_{s}', f'upperarm_{s}': f'lowerarm_{s}', f'lowerarm_{s}': f'hand_{s}', f'hand_{s}': f'middle_01_{s}', f'thigh_{s}': f'calf_{s}', f'calf_{s}': f'foot_{s}', f'foot_{s}': f'ball_{s}'})
upd = bpy.context.view_layer.update
def hd(b): return bones[b].head.copy()
def turn(b, q, at=None):
    p = bones[b]; h = at or p.head.copy(); p.matrix = Matrix.Translation(h) @ q.to_matrix().to_4x4() @ Matrix.Translation(-h) @ p.matrix; upd()
def aim(b, v): turn(b, (hd(CH[b]) - hd(b)).rotation_difference(Vector(v).normalized()))
def palm(s): a = hd(f'index_01_{s}') - hd(f'hand_{s}'); b = hd(f'pinky_01_{s}') - hd(f'hand_{s}'); n = a.cross(b).normalized(); return n if s == 'r' else -n
def twist_palm(s, want):  # roll the forearm so the palm faces a direction
    ax = (hd(f'hand_{s}') - hd(f'lowerarm_{s}')).normalized(); a = palm(s); a = (a - ax * a.dot(ax)).normalized(); w = Vector(want); w = (w - ax * w.dot(ax)).normalized(); an = math.atan2(ax.dot(a.cross(w)), a.dot(w)); turn(f'lowerarm_{s}', Quaternion(ax, an * .5)); turn(f'hand_{s}', Quaternion(ax, an * .5))
def curl(s, amt, thumb=.3):
    pn = palm(s)
    for f in ('index', 'middle', 'ring', 'pinky'):
        for k, w in ((1, .9), (2, 1.1), (3, .7)):
            b = f'{f}_0{k}_{s}'; nx = f'{f}_0{k+1}_{s}' if k < 3 else None; dr = ((hd(nx) if nx else bones[b].tail) - hd(b)).normalized(); ax = dr.cross(pn).normalized(); turn(b, Quaternion(ax, amt * w * (1 + .12 * ('index', 'middle', 'ring', 'pinky').index(f))))
def ik(up, lo, end, target, pole):  # two-bone reach with the knee or elbow pointing at pole
    a, m_, e = hd(up), hd(lo), hd(end); l1, l2 = (m_ - a).length, (e - m_).length; t = Vector(target) - a; D = min(t.length, (l1 + l2) * .995); t.normalize(); pl = Vector(pole); pl = (pl - t * pl.dot(t)).normalized(); x = (l1 * l1 - l2 * l2 + D * D) / (2 * D); y = math.sqrt(max(0, l1 * l1 - x * x)); aim(up, t * x + pl * y); aim(lo, a + t * D - hd(lo))
def clear():
    for p in bones: p.matrix_basis = Matrix.Identity(4)
    upd()
def save(n):
    rig.animation_data_create(); ac = bpy.data.actions.new(n); rig.animation_data.action = ac
    for p in bones:
        p.rotation_mode = 'QUATERNION'
        for f in (1, 2): p.keyframe_insert('rotation_quaternion', frame=f); p.keyframe_insert('location', frame=f)
    tr = rig.animation_data.nla_tracks.new(); tr.name = n; st = tr.strips.new(n, 1, ac); st.name = n; rig.animation_data.action = None
for p in bones: p.rotation_mode = 'QUATERNION'
sg = {'l': 1, 'r': -1}; J = dict(relax=(.06, .10), wide=(.13, .16), hip=(.07, .12), cross=(.05, .12))[cfg['stand']]; fat = max(0, m['weight'] - .6)
clear(); FOOT = {s: hd(f'foot_{s}') for s in 'lr'}
if cfg['stand'] in ('hip', 'cross'): bones['pelvis'].matrix = Matrix.Translation(bones['pelvis'].head + Vector((.03, 0, -.012))) @ Quaternion((0, 1, 0), .06).to_matrix().to_4x4() @ Matrix.Translation(-bones['pelvis'].head) @ bones['pelvis'].matrix; upd(); turn('spine_01', Quaternion((0, 1, 0), -.10))
for s in 'lr': ik(f'thigh_{s}', f'calf_{s}', f'foot_{s}', (sg[s] * (J[0] + .05), FOOT[s].y + (-.05 if s == 'r' else .03), FOOT[s].z + .001), (sg[s] * .25, -1, 0)); aim(f'foot_{s}', (sg[s] * .28, -1, (hd(f'ball_{s}') - hd(f'foot_{s}')).z / .16 if False else -.55))
for s in 'lr':
    x = sg[s]; st = cfg['stand']
    turn(f'clavicle_{s}', Quaternion((0, 1, 0), x * .10))
    if st == 'cross':
        up = s == 'r'; aim(f'upperarm_{s}', (x * .22, -.30, -1)); chest = hd('spine_03'); f = -.235 if up else -.205; ik(f'upperarm_{s}', f'lowerarm_{s}', f'hand_{s}', (-x * .085, chest.y + f, chest.z - (.03 if up else .075)), (x * .5, .1, -1)); aim(f'hand_{s}', (-x, .35, .12)); twist_palm(s, (0, 1, 0)); curl(s, .35)
    elif st == 'hip' and s == 'l':
        hip = hd('thigh_l'); ik('upperarm_l', 'lowerarm_l', 'hand_l', (hip.x + .115, hip.y - .02, hip.z + .115), (1, .45, 0)); aim('hand_l', (-.45, -.55, -.62)); twist_palm(s, (-1, .1, -.3)); curl(s, .55)
    else:
        aim(f'upperarm_{s}', (x * (.24 + fat * .5), .06, -1)); aim(f'lowerarm_{s}', (x * (.06 + fat * .2), -.22, -1)); aim(f'hand_{s}', (x * .02, -.16, -1)); twist_palm(s, (-x, .25, 0)); curl(s, .32)
save('stand')
clear()  # riding: these numbers match the scooter in build_scooter.py (metres, facing -Y)
SEAT, GRIP, DECK = Vector((0, .17, .80)), Vector((.335, -.365, 1.035)), Vector((.115, -.26, .335))
P0 = bones['pelvis'].head.copy(); hipz = .5 * (hd('thigh_l') + hd('thigh_r')); bones['pelvis'].matrix = Matrix.Translation(SEAT + Vector((0, 0, .095 + fat * .05)) - hipz) @ bones['pelvis'].matrix; upd()
turn('pelvis', Quaternion((1, 0, 0), .10)); turn('spine_01', Quaternion((1, 0, 0), .10)); turn('spine_02', Quaternion((1, 0, 0), .07)); turn('neck_01', Quaternion((1, 0, 0), -.14)); turn('head', Quaternion((1, 0, 0), -.10))
for s in 'lr':
    x = sg[s]; ik(f'thigh_{s}', f'calf_{s}', f'foot_{s}', (x * DECK.x, DECK.y + .06, DECK.z + .085), (x * .45, -1, .5)); aim(f'foot_{s}', (x * .12, -1, -.42))
    ik(f'upperarm_{s}', f'lowerarm_{s}', f'hand_{s}', (x * (GRIP.x - .005), GRIP.y + .085, GRIP.z + .035), (x * .75, .45, -.8)); aim(f'hand_{s}', (x * .10, -1, -.18)); twist_palm(s, (0, -.1, -1)); curl(s, .95)
save('ride'); clear()

# ---------- write
for o in parts:
    for p in o.data.polygons: p.use_smooth = True
    keep = {b.name for b in rig.data.bones}
    for g in list(o.vertex_groups):
        if g.name not in keep: o.vertex_groups.remove(g)
bpy.ops.object.select_all(action='DESELECT'); rig.select_set(True)
for o in parts: o.select_set(True)
os.makedirs(OUT, exist_ok=True)
bpy.ops.export_scene.gltf(filepath=f'{OUT}/{NAME}.glb', use_selection=True, export_format='GLB', export_image_format='WEBP', export_image_quality=88, export_animation_mode='NLA_TRACKS', export_force_sampling=False, export_optimize_animation_size=False, export_apply=False, export_skins=True, export_morph=False, export_extras=False)
print('OK', NAME, sum(len(o.data.polygons) for o in parts), 'faces', {o.name: len(o.data.polygons) for o in parts}, os.path.getsize(f'{OUT}/{NAME}.glb') // 1024, 'KB', 'height', round(max(f[0].z for f in FACE), 2))
