"""Hard-surface modelling helpers shared by the vehicle builders: lofts, tubes, lathes, bevelled boxes, materials."""
import bpy, sys, math, bmesh
import numpy as np
from mathutils import Vector, Matrix
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
rng = np.random.default_rng(4)
def mat(n, c, r, m=0, e=None, a=1):
    k = bpy.data.materials.new(n); k.use_nodes = True; b = k.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; b.inputs['Metallic'].default_value = m
    if e: b.inputs['Emission Color'].default_value = (*e, 1); b.inputs['Emission Strength'].default_value = 1
    return k
M = dict(paint=mat('paint', (.55, .02, .015), .32), dark=mat('plastic', (.018, .018, .02), .58), rubber=mat('rubber', (.012, .012, .012), .88), chrome=mat('chrome', (.8, .8, .8), .12, 1), alloy=mat('alloy', (.28, .28, .3), .38, 1), steel=mat('steel', (.42, .42, .43), .3, 1), seat=mat('seat', (.022, .02, .019), .62), lens=mat('lens', (.9, .93, 1), .05), lamp=mat('lamp', (1, 1, 1), .3, 0, (1, .93, .8)), tail=mat('tail', (.5, .005, .005), .15, 0, (1, .02, .01)), amber=mat('amber', (.8, .25, .01), .15, 0, (1, .35, .02)), mirror=mat('mirror', (.9, .9, .9), .02, 1), box=mat('box', (.02, .02, .022), .7), dash=mat('dash', (.01, .01, .012), .1, 0, (.1, .6, 1)), plate=mat('plate', (.85, .85, .83), .4), trim=mat('trim', (.75, .72, .66), .4))
G = {k: [] for k in ('body', 'steer', 'wheel_f', 'wheel_r')}
def obj(g, n, V, F, m, uv=None, smooth=True):
    me = bpy.data.meshes.new(n); me.from_pydata([tuple(v) for v in V], [], F); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(n, me); bpy.context.collection.objects.link(o); me.materials.append(M[m]); G[g].append(o)
    for p in me.polygons: p.use_smooth = smooth
    return o
def mods(o, bevel=None, seg=3, solid=None, sub=0):
    if solid: d = o.modifiers.new('s', 'SOLIDIFY'); d.thickness = solid; d.offset = 0
    if bevel: d = o.modifiers.new('b', 'BEVEL'); d.width = bevel; d.segments = seg; d.limit_method = 'ANGLE'; d.angle_limit = .6; d.harden_normals = True
    if sub: d = o.modifiers.new('u', 'SUBSURF'); d.levels = sub; d.render_levels = sub
    return o
def curve(P, n):  # smooth path through rows of numbers
    P = np.array(P, float); t = np.linspace(0, len(P) - 1, n); i = np.clip(t.astype(int), 0, len(P) - 2); f = (t - i)[:, None]; g = lambda k: P[np.clip(k, 0, len(P) - 1)]; a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2); return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3)
def loft(g, n, rows, m, axis='y', ns=40, nr=48, e=2.6, shape=None):
    """rows: along, centre a, centre b, half a, half b [, exponent]. axis y: a=x b=z; axis z: a=x b=y; axis x: a=y b=z"""
    R = curve([list(r) + [e] * (6 - len(r)) for r in rows], ns); V = []
    for s, ca, cb, ha, hb, ex in R:
        for j in range(nr):
            t = 2 * math.pi * j / nr; c, q = math.cos(t), math.sin(t); a = math.copysign(abs(c) ** (2 / ex), c); b = math.copysign(abs(q) ** (2 / ex), q)
            if shape: a, b = shape(a, b, s)
            a, b = ca + a * ha, cb + b * hb; V.append(dict(y=(a, s, b), z=(a, b, s), x=(s, a, b))[axis])
    F = [(i * nr + j, i * nr + (j + 1) % nr, (i + 1) * nr + (j + 1) % nr, (i + 1) * nr + j) for i in range(ns - 1) for j in range(nr)]
    for i in (0, ns - 1): c = len(V); V.append(tuple(np.mean(V[i * nr:(i + 1) * nr], 0))); F += [(i * nr + j, i * nr + (j + 1) % nr, c) for j in range(nr)]
    return obj(g, n, V, F, m)
def tube(g, n, P, r, m, ns=24, nr=14):
    P = curve([list(p) + ([r] if len(p) == 3 else []) for p in P], ns); V, F = [], []; up = Vector((.13, .2, 1)).normalized()
    for i, p in enumerate(P):
        d = Vector(P[min(i + 1, ns - 1)][:3] - P[max(i - 1, 0)][:3]).normalized(); s = d.cross(up).normalized(); u = s.cross(d)
        for j in range(nr): t = 2 * math.pi * j / nr; V.append(Vector(p[:3]) + (s * math.cos(t) + u * math.sin(t)) * p[3])
    F = [(i * nr + j, i * nr + (j + 1) % nr, (i + 1) * nr + (j + 1) % nr, (i + 1) * nr + j) for i in range(ns - 1) for j in range(nr)] + [tuple(range(nr)), tuple((ns - 1) * nr + j for j in range(nr))]
    return obj(g, n, V, F, m)
def lathe(g, n, prof, m, c, ax='x', nr=64):  # prof: radius, offset along the axle
    V = []; k = len(prof)
    for i in range(nr):
        t = 2 * math.pi * i / nr
        for r, h in prof: V.append((c[0] + h, c[1] + r * math.cos(t), c[2] + r * math.sin(t)) if ax == 'x' else (c[0] + r * math.cos(t), c[1] + h, c[2] + r * math.sin(t)))
    return obj(g, n, V, [(i * k + j, i * k + j + 1, ((i + 1) % nr) * k + j + 1, ((i + 1) % nr) * k + j) for i in range(nr) for j in range(k - 1)], m)
def cube(g, n, c, s, m, bevel=.006, rot=None, seg=3):
    V = [Vector((x * s[0] / 2, y * s[1] / 2, z * s[2] / 2)) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    if rot: V = [rot @ v for v in V]
    o = obj(g, n, [v + Vector(c) for v in V], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m); return mods(o, bevel, seg) if bevel else o
RX = lambda a: Matrix.Rotation(a, 3, 'X'); RZ = lambda a: Matrix.Rotation(a, 3, 'Z'); RY = lambda a: Matrix.Rotation(a, 3, 'Y')

def finish(out, piv, name, wheels={}):
    """Joins each group into one mesh with its own pivot. wheels: child -> parent"""
    root = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(root); tri = 0; J = {}
    for g, L in G.items():
        if not L: continue
        for o in L:
            if o.modifiers:
                bpy.context.view_layer.objects.active = o
                for md in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=md.name)
        bpy.ops.object.select_all(action='DESELECT')
        for o in L: o.select_set(True)
        bpy.context.view_layer.objects.active = L[0]
        if len(L) > 1: bpy.ops.object.join()
        j = bpy.context.view_layer.objects.active; j.name = g; j.data.transform(Matrix.Translation(-Vector(piv[g]))); j.location = piv[g]; j.parent = root; J[g] = j; tri += sum(len(p.vertices) - 2 for p in j.data.polygons)
    for c, p in wheels.items(): J[c].parent = J[p]; J[c].location = Vector(piv[c]) - Vector(piv[p])
    bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_apply=False); print('OK', name, tri, 'triangles')
