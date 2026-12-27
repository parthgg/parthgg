import bpy,bmesh,math,random
from mathutils import Vector,Matrix,Euler
import numpy as np
S=__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/'
pi=math.pi
def hexc(h):
    h=h.lstrip('#');c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)+(1,)
COB='#1a34e0';DEEP='#0c1a8c';ORG='#ff4a0d';CREAM='#fff0d6';YEL='#ffc414';INK='#0a0e2c';MINT='#1fe0b0';SKY='#5cc8ff'
clamp=lambda x,a=0,b=1:max(a,min(b,x))
def eo(x,p=3): return 1-(1-clamp(x))**p
def eio(x):
    x=clamp(x);return x*x*x*(x*(6*x-15)+10)
def back(x,s=1.7):
    x=clamp(x)-1;return 1+(s+1)*x**3+s*x*x
mix=lambda a,b,t:a+(b-a)*t
_m={}
def mat(col,rough=.45,metal=0,coat=0,emit=0,trans=0,bump=0,bscale=60,name=None):
    k=(col,rough,metal,coat,emit,trans,bump,bscale,name)
    if k in _m:return _m[k]
    m=bpy.data.materials.new(name or 'm');m.use_nodes=True;n=m.node_tree;b=n.nodes['Principled BSDF']
    c=hexc(col);b.inputs['Base Color'].default_value=c;b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    b.inputs['Coat Weight'].default_value=coat;b.inputs['Coat Roughness'].default_value=.08
    b.inputs['Transmission Weight'].default_value=trans
    if emit:b.inputs['Emission Color'].default_value=c;b.inputs['Emission Strength'].default_value=emit
    if bump:
        t=n.nodes.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=bscale;t.inputs['Detail'].default_value=3
        u=n.nodes.new('ShaderNodeBump');u.inputs['Strength'].default_value=bump;u.inputs['Distance'].default_value=.02
        tc=n.nodes.new('ShaderNodeTexCoord');n.links.new(tc.outputs['Object'],t.inputs['Vector'])
        n.links.new(t.outputs[0],u.inputs['Height']);n.links.new(u.outputs[0],b.inputs['Normal'])
    _m[k]=m;return m
def imgmat(path,emit=0,rough=.4,closest=True,name='img',coat=0):
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree;b=n.nodes['Principled BSDF']
    t=n.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(path);t.interpolation='Closest' if closest else 'Linear'
    n.links.new(t.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=rough;b.inputs['Coat Weight'].default_value=coat
    if emit:n.links.new(t.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=emit
    return m
def link(o,m=None,par=None,smooth=False):
    if o.name not in bpy.context.scene.collection.objects:bpy.context.scene.collection.objects.link(o)
    if m:o.data.materials.append(m)
    if par:o.parent=par
    if smooth:
        for p in o.data.polygons:p.use_smooth=True
    return o
def bmo(fn,m,par=None,loc=(0,0,0),rot=(0,0,0),smooth=False,bev=0,seg=3,name='o'):
    me=bpy.data.meshes.new(name);b=bmesh.new();fn(b);b.to_mesh(me);b.free();o=bpy.data.objects.new(name,me);link(o,m,par,smooth or bev>0)
    o.location=loc;o.rotation_euler=rot
    if bev:
        d=o.modifiers.new('b','BEVEL');d.width=bev;d.segments=seg;d.limit_method='ANGLE';d.harden_normals=True
    return o
def box(s,m,par=None,loc=(0,0,0),rot=(0,0,0),bev=.05,seg=3):
    def f(b):
        bmesh.ops.create_cube(b,size=1);bmesh.ops.scale(b,vec=s,verts=b.verts)
    return bmo(f,m,par,loc,rot,bev=bev,seg=seg)
def cyl(r,h,m,par=None,loc=(0,0,0),rot=(0,0,0),bev=.03,r2=None,v=48):
    return bmo(lambda b:bmesh.ops.create_cone(b,cap_ends=True,segments=v,radius1=r,radius2=r if r2 is None else r2,depth=h),m,par,loc,rot,bev=bev)
def sph(r,m,par=None,loc=(0,0,0),sc=None):
    o=bmo(lambda b:bmesh.ops.create_uvsphere(b,u_segments=48,v_segments=24,radius=r),m,par,loc,smooth=True)
    if sc:o.scale=sc
    return o
def torus(R,r,m,par=None,loc=(0,0,0),rot=(0,0,0),arc=2*pi,n=64,k=16):
    vs=[];fs=[];full=arc>6.28;N=n if full else n+1
    for i in range(N):
        a=arc*i/n
        for j in range(k):
            t=2*pi*j/k;vs.append(((R+r*math.cos(t))*math.cos(a),(R+r*math.cos(t))*math.sin(a),r*math.sin(t)))
    for i in range(n):
        for j in range(k):
            i2=(i+1)%N;fs.append((i*k+j,i2*k+j,i2*k+(j+1)%k,i*k+(j+1)%k))
    me=bpy.data.meshes.new('t');me.from_pydata(vs,[],fs);o=bpy.data.objects.new('t',me);link(o,m,par,True);o.location=loc;o.rotation_euler=rot;return o
def empty(loc=(0,0,0),par=None):
    o=bpy.data.objects.new('e',None);bpy.context.scene.collection.objects.link(o);o.location=loc;o.parent=par;return o
def prism(pts,h,m,par=None,loc=(0,0,0),rot=(0,0,0),bev=.04):
    def f(b):
        v=[b.verts.new((x,y,-h/2)) for x,y in pts];fa=b.faces.new(v)
        r=bmesh.ops.extrude_face_region(b,geom=[fa]);bmesh.ops.translate(b,vec=(0,0,h),verts=[g for g in r['geom'] if isinstance(g,bmesh.types.BMVert)])
        bmesh.ops.recalc_face_normals(b,faces=b.faces)
    return bmo(f,m,par,loc,rot,bev=bev)
def voxel(rows,cmap,s,par=None,loc=(0,0,0),rot=(0,0,0),depth=1.6):
    e=empty(loc,par);e.rotation_euler=rot;W=len(rows[0]);H=len(rows)
    for ch in set(''.join(rows))-{'.'}:
        def f(b):
            for y,r in enumerate(rows):
                for x,c in enumerate(r):
                    if c==ch:
                        g=bmesh.ops.create_cube(b,size=.96*s);bmesh.ops.scale(b,vec=(1,depth,1),verts=g['verts'])
                        bmesh.ops.translate(b,vec=((x-(W-1)/2)*s,0,((H-1)/2-y)*s),verts=g['verts'])
        bmo(f,cmap[ch],e,bev=s*.12,seg=2)
    return e
HEART=['.OO.OO.','OWOOOOO','OWOOOOO','OOOOOOO','.OOOOO.','..OOO..','...O...']
BUG=['..M..M..','.MMMMMM.','MMKMMKMM','MMMMMMMM','M.MMMM.M','..M..M..','.MM..MM.']
def text(s,size,m,font,par=None,loc=(0,0,0),rot=(pi/2,0,0),ext=0,bev=0,outline=False,space=1,align='CENTER'):
    c=bpy.data.curves.new('tx','FONT');c.body=s;c.size=size;c.font=bpy.data.fonts.load(font,check_existing=True);c.align_x=align;c.align_y='CENTER';c.extrude=ext;c.bevel_depth=bev;c.space_character=space
    if outline:c.fill_mode='NONE';c.bevel_resolution=2
    o=bpy.data.objects.new('tx',c);link(o,m,par);o.location=loc;o.rotation_euler=rot;return o
def bake(o,f0,f1,fn):
    """fn(f)->dict(loc,rot,scale)"""
    for f in range(f0,f1+1):
        d=fn(f)
        for k,p in (('loc','location'),('rot','rotation_euler'),('scale','scale')):
            if k in d:
                v=d[k];setattr(o,p,(v,v,v) if isinstance(v,(int,float)) else v);o.keyframe_insert(p,frame=f)
def bakev(idb,path,f0,f1,fn):
    pre,_,at=path.rpartition('.');t=idb.path_resolve(pre) if pre else idb
    for f in range(f0,f1+1):setattr(t,at,fn(f));idb.keyframe_insert(path,frame=f)
def area(loc,tgt,size,power,col='#ffffff',sizey=None):
    l=bpy.data.lights.new('a','AREA');l.energy=power;l.color=hexc(col)[:3];l.size=size
    if sizey:l.shape='RECTANGLE';l.size_y=sizey
    o=bpy.data.objects.new('a',l);bpy.context.scene.collection.objects.link(o);o.location=loc
    o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler();o.visible_camera=False;return o
def camera(f0,f1,fn,lens=50):
    """fn(f)->(loc,target,focusdist or None,fstop,roll)"""
    c=bpy.data.cameras.new('c');o=bpy.data.objects.new('c',c);s=bpy.context.scene;s.collection.objects.link(o);s.camera=o;c.lens=lens;c.dof.use_dof=True;o.rotation_mode='QUATERNION';prev=None
    for f in range(f0,f1+1):
        l,t,fd,fs,roll=fn(f);l=Vector(l);t=Vector(t);q=(t-l).to_track_quat('-Z','Y')@Euler((0,0,roll)).to_quaternion()
        if prev and prev.dot(q)<0:q.negate()
        prev=q;o.location=l;o.rotation_quaternion=q;c.dof.focus_distance=fd or (t-l).length;c.dof.aperture_fstop=fs
        o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_quaternion',frame=f);c.dof.keyframe_insert('focus_distance',frame=f);c.dof.keyframe_insert('aperture_fstop',frame=f)
    return o
def world(col,st):
    w=bpy.data.worlds.new('w');bpy.context.scene.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'];b.inputs[0].default_value=hexc(col);b.inputs[1].default_value=st
def cyc(m,y=9,R=5,w=60,front=-30,top=25):
    pr=[(front,0),(y-R,0)]+[(y-R+R*math.sin(a),R-R*math.cos(a)) for a in np.linspace(0,pi/2,24)[1:]]+[(y,top)]
    vs=[(x,p,z) for x in (-w/2,w/2) for p,z in pr];n=len(pr);me=bpy.data.meshes.new('cyc');me.from_pydata(vs,[],[(i,i+n,i+n+1,i+1) for i in range(n-1)]);o=bpy.data.objects.new('cyc',me);return link(o,m,None,True)
def setparent_all(objs,p):
    for o in objs:o.parent=p
# ---------- props ----------
def coin(r=.4,par=None,loc=(0,0,0),rot=(0,0,0)):
    e=empty(loc,par);e.rotation_euler=rot;g=mat('#ffc820',.2,.3,coat=1,name='gold');g2=mat('#ff9a0a',.28,.3,coat=.6,name='gold2')
    cyl(r,r*.24,g,e,rot=(pi/2,0,0),bev=r*.05);torus(r*.8,r*.05,g2,e,(0,-r*.12,0),(pi/2,0,0));torus(r*.8,r*.05,g2,e,(0,r*.12,0),(pi/2,0,0))
    for s in(-1,1):box((r*.24,r*.08,r*.8),g2,e,(0,s*r*.13,0),bev=r*.03)
    return e
def die(s,par=None,loc=(0,0,0),rot=(0,0,0),c=CREAM,p=ORG):
    e=empty(loc,par);e.rotation_euler=rot;box((s,s,s),mat(c,.25,coat=.6),e,bev=s*.16,seg=5);d=mat(p,.3);h=s*.5;q=s*.24
    P={(0,-1,0):[(0,0)],(0,1,0):[(-q,-q),(q,q)],(1,0,0):[(-q,-q),(0,0),(q,q)],(-1,0,0):[(-q,-q),(q,q),(-q,q),(q,-q)],(0,0,1):[(-q,-q),(q,q),(-q,q),(q,-q),(0,0)],(0,0,-1):[(-q,0),(q,0)]}
    for n,L in P.items():
        n=Vector(n);u=Vector((n.y,n.z,n.x));v=n.cross(u)
        for a,b in L:
            o=sph(s*.1,d,e,n*h+u*a+v*b);o.scale=[.35 if abs(n[i])>.5 else 1 for i in range(3)]
    return e
def dpad(s,m,par=None,loc=(0,0,0),rot=(0,0,0),h=None):
    a=s/6;b=s/2;pts=[(-a,-b),(a,-b),(a,-a),(b,-a),(b,a),(a,a),(a,b),(-a,b),(-a,a),(-b,a),(-b,-a),(-a,-a)]
    return prism(pts,h or s*.28,m,par,loc,rot,bev=s*.045)
def abutton(r,c,par=None,loc=(0,0,0),rot=(0,0,0)):
    e=empty(loc,par);e.rotation_euler=rot;cyl(r,r*.45,mat(CREAM,.25,coat=.5),e,(0,0,0),bev=r*.12);cyl(r*.72,r*.5,mat(c,.18,coat=1),e,(0,0,r*.28),bev=r*.14);return e
def star(r,m,par=None,loc=(0,0,0),rot=(0,0,0),h=.25):
    pts=[((r if i%2==0 else r*.55)*math.sin(i*pi/5),(r if i%2==0 else r*.55)*math.cos(i*pi/5)) for i in range(10)][::-1]
    return prism(pts,h,m,par,loc,rot,bev=.07)
def gem(r,m,par=None,loc=(0,0,0),rot=(0,0,0)):
    def f(b):
        t=[b.verts.new((r*.55*math.cos(i*pi/4),r*.55*math.sin(i*pi/4),r*.55)) for i in range(8)]
        g=[b.verts.new((r*math.cos((i+.5)*pi/4),r*math.sin((i+.5)*pi/4),r*.15)) for i in range(8)];d=b.verts.new((0,0,-r))
        b.faces.new(t)
        for i in range(8):
            j=(i+1)%8;b.faces.new((t[i],g[i],t[j]));b.faces.new((g[i],g[j],t[j]));b.faces.new((g[i],d,g[j]))
        bmesh.ops.recalc_face_normals(b,faces=b.faces)
    return bmo(f,m,par,loc,rot,bev=r*.02)
def handheld(par=None,body=COB,scr=None,acc=ORG):
    e=empty(par=par);B=mat(body,.32,coat=.35);D=mat(INK,.3,coat=.5);C=mat(CREAM,.35,coat=.3)
    box((3.5,.44,1.75),B,e,bev=.2,seg=6);box((3.56,.12,1.81),C,e,bev=.05,seg=3)
    box((1.92,.06,1.36),D,e,(0,-.225,.02),bev=.028)
    s=bmo(lambda b:bmesh.ops.create_grid(b,x_segments=1,y_segments=1,size=.5,calc_uvs=True),scr,e,(0,-.262,.03),(pi/2,0,0));s.scale=(1.72,1.1,1)
    if not s.data.uv_layers:
        uv=s.data.uv_layers.new()
        for l in s.data.loops:
            c=s.data.vertices[l.vertex_index].co;uv.data[l.index].uv=(c.x+.5,c.y+.5)
    dpad(.56,mat(acc,.28,coat=.6),e,(-1.35,-.25,.2),(pi/2,0,0),h=.16)
    for x,z,c in((1.2,.08,acc),(1.5,.36,YEL)):cyl(.15,.14,mat(c,.22,coat=.8),e,(x,-.25,z),(pi/2,0,0),bev=.05)
    for x in(-1.42,-1.24):box((.13,.06,.05),C,e,(x,-.23,-.42),(0,-.4,0),bev=.02)
    for i in range(4):cyl(.028,.02,D,e,(1.2+.1*i,-.222,-.42),(pi/2,0,0),bev=0,v=16)
    for x in(-1.3,1.3):box((.6,.24,.1),mat(acc,.3,coat=.5),e,(x,.03,.89),bev=.04)
    return e
def cart(par=None,c=ORG,lab=None):
    e=empty(par=par);box((1.0,.2,1.0),mat(c,.35,coat=.3),e,bev=.05);box((.78,.04,.58),mat(CREAM,.4),e,(0,-.1,-.08),bev=.015)
    voxel(HEART,{'O':mat(ORG if c!=ORG else COB,.4),'W':mat(CREAM,.4)},.06,e,(0,-.12,-.08),depth=.5)
    for i in range(3):box((.6,.03,.03),mat(INK,.5),e,(0,-.1,.32+.06*i),bev=.008)
    return e
def gamepad(par=None,c=CREAM,acc=ORG):
    e=empty(par=par);b=mat(c,.38,coat=.25)
    def f(bm):
        def ell(x,y,z,sx,sy,sz,r=0):
            g=bmesh.ops.create_uvsphere(bm,u_segments=24,v_segments=14,radius=1);M=Matrix.Translation((x,y,z))@Matrix.Rotation(r,4,'Z')@Matrix.Diagonal((sx,sy,sz,1));bmesh.ops.transform(bm,matrix=M,verts=g['verts'])
        ell(-.78,.12,0,.62,.56,.24);ell(.78,.12,0,.62,.56,.24);ell(-.95,-.45,-.04,.32,.7,.23,-.28);ell(.95,-.45,-.04,.32,.7,.23,.28)
        g=bmesh.ops.create_cube(bm,size=1);bmesh.ops.scale(bm,vec=(1.7,.82,.38),verts=g['verts']);bmesh.ops.translate(bm,vec=(0,.18,0),verts=g['verts'])
    o=bmo(f,b,e,smooth=True);r=o.modifiers.new('r','REMESH');r.mode='VOXEL';r.voxel_size=.035;r.use_smooth_shade=True;s=o.modifiers.new('s','SMOOTH');s.iterations=14;s.factor=.6
    dpad(.42,mat(INK,.35,coat=.5),e,(-.85,.26,.2),h=.16)
    for i,cc in enumerate((ORG,YEL,MINT,COB)):
        a=i*pi/2;cyl(.095,.14,mat(cc,.2,coat=.8),e,(.85+.19*math.cos(a),.26+.19*math.sin(a),.22),bev=.035)
    for x in(-.38,.38):cyl(.2,.1,mat(INK,.5),e,(x,-.1,.2),bev=.03);cyl(.07,.2,mat(INK,.5),e,(x,-.1,.28),bev=.01);cyl(.17,.09,mat(acc,.4),e,(x,-.1,.39),bev=.035)
    for x in(-.17,.17):box((.14,.06,.05),mat(INK,.4),e,(x,.36,.2),bev=.02)
    box((.26,.12,.05),mat(acc,.3,emit=.6),e,(0,.2,.2),bev=.02);return e
def car(par=None):
    e=empty(par=par);R=mat(ORG,.18,coat=1);K=mat(INK,.5);W=mat(CREAM,.3,coat=.6)
    box((1.3,.62,.22),R,e,(0,0,.24),bev=.09,seg=4);box((.62,.5,.24),mat(INK,.1,coat=1),e,(-.08,0,.44),bev=.1,seg=4);box((.4,.44,.05),R,e,(-.1,0,.57),bev=.02);box((1.32,.14,.02),W,e,(0,0,.352),bev=.008)
    box((.16,.72,.05),W,e,(-.6,0,.56),bev=.02)
    for y in(-.24,.24):box((.06,.05,.2),K,e,(-.6,y,.44),bev=.01);box((.05,.13,.08),mat(CREAM,.2,emit=3),e,(.64,y*.85,.27),bev=.02)
    w=[]
    for x in(-.4,.42):
        for y in(-.33,.33):
            q=empty((x,y,.17),e);cyl(.18,.16,K,q,rot=(pi/2,0,0),bev=.04);cyl(.09,.18,W,q,rot=(pi/2,0,0),bev=.01);w.append(q)
    e['w']=1;return e,w
