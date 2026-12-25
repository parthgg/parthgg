from lib import *
HB=A+'human/human-base-meshes-bundle-v1.4.1/human_base_meshes_bundle.blend'
J={'f':dict(hip=(.09,.0,.86),knee=(.115,-.005,.46),ankle=(.13,.045,.08),toe=(.16,-.12,.02),sh=(.15,.01,1.29),el=(.25,.01,1.02),wr=(.365,-.03,.81),tip=(.41,-.06,.70),neck=1.38,head=1.47,top=1.64),
   'm':dict(hip=(.10,.0,.87),knee=(.14,.0,.47),ankle=(.17,.055,.08),toe=(.21,-.12,.02),sh=(.18,.02,1.33),el=(.285,.02,1.05),wr=(.385,-.02,.82),tip=(.435,-.05,.70),neck=1.42,head=1.50,top=1.70)}
_cache={}
def body(sex):
    n='GEO-body_%s_realistic'%('female' if sex=='f' else 'male')
    with D.libraries.load(HB) as (a,b):b.objects=[n]
    o=b.objects[0];o.modifiers.clear();link(o);o.parent=None;xs=[v.co.x for v in o.data.vertices];mx=(max(xs)+min(xs))/2;mz=min(v.co.z for v in o.data.vertices)
    for v in o.data.vertices:v.co.x-=mx;v.co.z-=mz
    o.matrix_world=Matrix();return o
def rig(o,sex):
    j=J[sex];ar=D.armatures.new('rig');r=link(D.objects.new('rig',ar));C.view_layer.objects.active=r;bpy.ops.object.mode_set(mode='EDIT')
    def b(n,h,t,p=None,con=False):
        e=ar.edit_bones.new(n);e.head=h;e.tail=t
        if p:e.parent=ar.edit_bones[p];e.use_connect=con
        e.roll=0
    b('pel',(0,0,.88),(0,0,1.0));b('spine',(0,0,1.0),(0,0,1.18),'pel');b('chest',(0,0,1.18),(0,.0,j['neck']),'spine');b('neck',(0,0,j['neck']),(0,-.03,j['head']),'chest');b('head',(0,-.03,j['head']),(0,-.03,j['top']),'neck')
    for s,k in((1,'L'),(-1,'R')):
        f=lambda q:(q[0]*s,q[1],q[2])
        b('th'+k,f(j['hip']),f(j['knee']),'pel');b('shn'+k,f(j['knee']),f(j['ankle']),'th'+k);b('ft'+k,f(j['ankle']),f(j['toe']),'shn'+k)
        b('ua'+k,f(j['sh']),f(j['el']),'chest');b('fa'+k,f(j['el']),f(j['wr']),'ua'+k);b('hd'+k,f(j['wr']),f(j['tip']),'fa'+k)
    bpy.ops.object.mode_set(mode='OBJECT')
    # own smooth skinning (robust): inverse distance to bone segments
    bones=[(q.name,q.head_local.copy(),q.tail_local.copy()) for q in ar.bones];vg={q[0]:o.vertex_groups.new(name=q[0]) for q in bones};dom=[]
    for v in o.data.vertices:
        d=[]
        for n,h,t in bones:
            if n[-1]=='L' and v.co.x<-.004 or n[-1]=='R' and v.co.x>.004:continue
            u=t-h;k=max(0,min(1,(v.co-h).dot(u)/u.length_squared));e=(v.co-h-u*k).length
            if n[:2] in('ua','fa','hd') and abs(v.co.x)<j['sh'][0]-.035:e+=.2
            if n[:2]=='th' and v.co.z>j['hip'][2]+.03:e+=.12
            if n in('pel','spine','chest') :e*=.62
            d.append((e+.004,n))
        d.sort();w=[(1/x**4,n) for x,n in d[:3]];S=sum(x for x,_ in w);dom.append(w[0][1])
        for x,n in w:vg[n].add([v.index],x/S,'REPLACE')
    return r,dom
def finish(o,r,dom,sk):
    part(o,r,dom,lambda b,c:b in('head','neck') or b[:2]=='hd' or b[:2]=='fa' and abs(c.x)>.33,'skin',sk,0,0)
    D.objects.remove(o)
def pose(r,**k):
    for n,e in k.items():
        p=r.pose.bones[n];p.rotation_mode='XYZ';
        # rotate about armature-space axes
        m=Euler([math.radians(a) for a in e]).to_matrix();rest=p.bone.matrix_local.to_3x3();p.rotation_mode='QUATERNION';p.rotation_quaternion=(rest.inverted()@m@rest).to_quaternion()
def part(o,r,dom,pick,name,m,infl,vox=.012,sm=8,extra=None,noise_=.0,nscale=.25):
    """garment made of body faces whose bone is in pick"""
    idx=[p for p in o.data.polygons if all(pick(dom[v],o.data.vertices[v].co) for v in p.vertices)];used=sorted({v for p in idx for v in p.vertices});mp={v:i for i,v in enumerate(used)}
    q=mesh(name,[tuple(o.data.vertices[v].co) for v in used],[tuple(mp[v] for v in p.vertices) for p in idx],m,True)
    gs={g.index:g.name for g in o.vertex_groups}
    for g in o.vertex_groups:q.vertex_groups.new(name=g.name)
    for v in used:
        for g in o.data.vertices[v].groups:q.vertex_groups[gs[g.group]].add([mp[v]],g.weight,'REPLACE')
    if extra:
        b0=len(q.data.vertices);import bmesh;bm=bmesh.new();bm.from_mesh(q.data);dl=bm.verts.layers.deform.verify();vs=[]
        for co,w in extra[0]:
            v=bm.verts.new(co)
            for n,x in w.items():v[dl][q.vertex_groups[n].index]=x
            vs.append(v)
        for f in extra[1]:bm.faces.new([vs[i] for i in f])
        bm.to_mesh(q.data);bm.free()
    q.parent=r;a=q.modifiers.new('a','ARMATURE');a.object=r
    if infl:
        s=q.modifiers.new('s','SOLIDIFY');s.thickness=infl*2;s.offset=0
    if vox:
        x=q.modifiers.new('r','REMESH');x.mode='VOXEL';x.voxel_size=vox;x.use_smooth_shade=True
        x=q.modifiers.new('sm','SMOOTH');x.factor=.5;x.iterations=sm
    if noise_:
        t=D.textures.new('cl','CLOUDS');t.noise_scale=nscale;t.noise_depth=2;x=q.modifiers.new('d','DISPLACE');x.texture=t;x.strength=noise_;x.mid_level=.5
        x=q.modifiers.new('sb','SUBSURF');x.levels=0;x.render_levels=int(os.environ.get('SUB','1'))
    return q
def skirt(z0,z1,rx0,ry0,rx1,ry1,n=48,m=10):
    vs=[];f=[]
    for j in range(m+1):
        t=j/m
        for i in range(n):
            a=2*math.pi*i/n;rp=1+.05*t*math.sin(a*9);x=(rx0+(rx1-rx0)*t)*math.cos(a)*rp;y=(ry0+(ry1-ry0)*t)*math.sin(a)*rp+.0;z=z0+(z1-z0)*t
            k=.55*t;side='L' if x>0 else 'R';b=min(1,abs(x)/.08);w={'pel':1-k,'th'+side:k*(.5+.5*b),'th'+('R' if side=='L' else 'L'):k*(.5-.5*b)};vs.append(((x,y,z),w))
    for j in range(m):
        for i in range(n):f.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    return vs,f
def ball(m,c,s,vox=0):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=24);o=C.object;o.scale=s;o.location=c;bpy.ops.object.transform_apply();o.data.materials.append(m);bpy.ops.object.shade_smooth();return o
def tobone(o,r,b):
    # rigidly skin to one bone
    o.parent=r;g=o.vertex_groups.new(name=b);g.add(range(len(o.data.vertices)),1,'REPLACE');a=o.modifiers.new('a','ARMATURE');a.object=r
    mods=o.modifiers;mods.move(len(mods)-1,0);return o
def tube(name,pts,rad,m,flat=1,seg=12,closed=False):
    v=[];f=[];n=len(pts)
    for i,p in enumerate(pts):
        p=Vector(p);a=Vector(pts[(i+1)%n if closed else min(i+1,n-1)]);b=Vector(pts[i-1 if closed or i else 0]);t=(a-b).normalized();u=t.cross(Vector((0,0,1)));u=u.normalized() if u.length>.05 else Vector((1,0,0));w=u.cross(t);r=rad(i/(n-1)) if callable(rad) else rad
        for k in range(seg):q=2*math.pi*k/seg;v.append(tuple(p+u*math.cos(q)*r*flat+w*math.sin(q)*r))
    for i in range(n if closed else n-1):
        for k in range(seg):f.append((i*seg+k,i*seg+(k+1)%seg,((i+1)%n)*seg+(k+1)%seg,((i+1)%n)*seg+k))
    if not closed:f+=[tuple(range(seg)),tuple((n-1)*seg+k for k in range(seg))]
    return mesh(name,v,f,m,True)
def skin(tone):return mat('skin',tone,.48,Subsurface_Weight=.18,Subsurface_Scale=.02)
def girl():
    o=body('f')
    for v in o.data.vertices:
        c=v.co
        if 1.02<c.z<1.36 and abs(c.x)<.17:c.y=max(c.y,-.082)
        if .98<c.z<1.2 and abs(c.x)<.17:c.x*=1.12
    r,dom=rig(o,'f');sk=skin((.42,.22,.135));o.data.materials.clear();o.data.materials.append(sk)
    coat=pbr('poly_wool_herringbone',3.2,'coat',tint=(.95,.60,.16));leg=pbr('denim_fabric',4,'leg',tint=(.35,.4,.55));boot=mat('boot',(.10,.045,.02),.45)
    arm=lambda b,c:c.z<1.40 and b[:2] in('ua','fa') or c.z<1.40 and b in('spine','chest','pel') and c.z>.93
    part(o,r,dom,arm,'coat',coat,.026,.011,14,skirt(1.17,.60,.150,.100,.225,.20),.022,.10)
    part(o,r,dom,lambda b,c:b[:2]=='th' or b[:3]=='shn' or b=='pel' and c.z<1,'legs',leg,.012,.01,4,None,.012,.06)
    part(o,r,dom,lambda b,c:b[:2]=='ft' or b[:3]=='shn' and c.z<.24,'boots',boot,.016,.009,5)
    bt=mat('btn',(.10,.05,.02),.3);dc=mat('seam',(.16,.09,.015),.95)
    def curve(z,a0,a1,rx,ry,n=24):return[(rx*math.sin(a0+(a1-a0)*i/n),ry*math.cos(a0+(a1-a0)*i/n)+.0,z) for i in range(n+1)]
    tobone(tube('belt',curve(1.0,-.95,.95,.196,.168),.021,coat,.30,10),r,'pel')
    for x in(-.1,.1):tobone(ball(bt,(x,.156,1.0),(.013,.008,.013)),r,'pel')
    tobone(tube('vent',[(0,.168,.95),(0,.19,.80),(0,.222,.63)],.0045,dc,1,6),r,'pel');tobone(tube('bs',[(0,.128,1.33),(0,.145,1.18),(0,.158,1.04)],.0035,dc,1,6),r,'spine')
    for i in range(5):tobone(ball(bt,(0,-.122-.012*i,1.28-.10*i),(.014,.008,.014)),r,'spine' if i<3 else 'pel')
    lea=mat('lea',(.16,.055,.02),.42);tobone(tube('strap',[(-.10,.10,1.36),(-.03,.150,1.22),(.07,.178,1.08),(.175,.13,.95)],.013,lea,.4,8),r,'chest')
    sb=box('bag',(.075,.20,.17),(.262,.05,.90),lea,.022);bpy.context.view_layer.update();sb.data.transform(sb.matrix_basis);sb.matrix_basis=Matrix();tobone(sb,r,'pel')
    red=pbr('wool_boucle',7,'red',tint=(.95,.03,.025));
    z=1.385;pts=[(.088*math.cos(a),-.035+.085*math.sin(a),z+.018*math.sin(a*2)) for a in [k*2*math.pi/40 for k in range(40)]];tobone(tube('sc',pts,.036,red,1,14,True),r,'chest')
    pts=[(.085*math.cos(a),-.035+.082*math.sin(a),z+.045+.012*math.cos(a*2+1)) for a in [k*2*math.pi/40 for k in range(40)]];tobone(tube('sc',pts,.029,red,1,14,True),r,'chest')
    # wind-blown tails (behind = +Y)
    for s,ph,L in((-1,0,.80),(1,1.3,.62)):
        v=[];f=[];n=50;w=8
        for i in range(n+1):
            t=i/n
            for k in range(w+1):
                q=(k/w-.5)*.15;v.append((s*.035+.42*t*(1-.25*s)+.05*math.sin(t*5+ph)*t+q*.35*math.sin(t*4+ph),.06+t*L*.93,1.375-.10*t+.085*math.sin(t*8.5+ph)*t**.7+q*.95+.012*math.sin(k*1.8)))
        for i in range(n):
            for k in range(w):f.append((i*(w+1)+k,i*(w+1)+k+1,(i+1)*(w+1)+k+1,(i+1)*(w+1)+k))
        q=mesh('tail',v,f,red,True);x=q.modifiers.new('s','SOLIDIFY');x.thickness=.012;tobone(q,r,'chest')
    # beanie, pompom, braid
    wool=pbr('wool_boucle',8,'bean',tint=(.9,.82,.7));b=ball(wool,(0,-.05,1.575),(.092,.112,.088));
    for v in b.data.vertices:
        if v.co.z<1.545:v.co.z=1.545+(v.co.z-1.545)*.25
    tobone(b,r,'head');pts=[(.093*math.cos(a),-.05+.114*math.sin(a),1.553) for a in [k*2*math.pi/40 for k in range(40)]];tobone(tube('rim',pts,.016,wool,.7,10,True),r,'head');tobone(ball(wool,(0,-.035,1.683),(.036,)*3),r,'head')
    hair=mat('hair',(.012,.008,.006),.38);tobone(ball(hair,(0,-.028,1.50),(.082,.082,.075)),r,'head')
    n=11
    for i in range(n):
        t=i/n;tobone(ball(hair,(.014*(-1)**i,.062+.035*math.sin(t*3)+.03*t,1.47-.034*i),(.026*(1-.4*t),.022*(1-.4*t),.026)),r,'chest')
    finish(o,r,dom,sk);r.pose.bones['head'].scale=(1.13,)*3;return r
def grandpa():
    o=body('m')
    for v in o.data.vertices:
        if 1.0<v.co.z<1.4 and abs(v.co.x)<.2:v.co.y=max(v.co.y,-.10)
    r,dom=rig(o,'m');sk=skin((.40,.22,.14));o.data.materials.clear();o.data.materials.append(sk)
    coat=pbr('poly_wool_herringbone',3,'gcoat',tint=(.34,.36,.40));leg=pbr('denim_fabric',4,'gleg',tint=(.62,.6,.56));boot=mat('gboot',(.03,.02,.015),.35)
    part(o,r,dom,lambda b,c:b[:2] in('ua','fa') or c.z<1.44 and b in('spine','chest','pel') and c.z>.80,'coat',coat,.034,.012,18,None,.022,.11)
    part(o,r,dom,lambda b,c:b[:2]=='th' or b[:3]=='shn' or b=='pel' and c.z<1,'legs',leg,.02,.011,6,None,.016,.08)
    part(o,r,dom,lambda b,c:b[:2]=='ft' ,'boots',boot,.016,.009,5)
    # pagri: overlapping diagonal folds meeting in a V over the brow
    tm=mat('pagri',(.018,.045,.12),.9);tobone(ball(tm,(0,-.03,1.60),(.100,.120,.098)),r,'head')
    for s in(-1,1):
        for k in range(7):
            t=k/6;pts=[]
            for i in range(56):
                a=2*math.pi*i/56;f=-math.sin(a);rr=1.13*math.sqrt(max(.02,1-(t*.93)**2.6));tilt=.052*(1-t*.6)
                pts.append((.100*rr*math.cos(a),-.03+.120*rr*math.sin(a),1.553+.105*t+.030*(1-t)*f+s*tilt*math.cos(a)))
            tobone(tube('fold',pts,.0145,tm,.62,10,True),r,'head')
    wh=mat('beard',(.80,.78,.74),.85,Sheen_Weight=.5);b=ball(wh,(0,-.108,1.468),(.078,.066,.088))
    for v in b.data.vertices:
        v.co+=Vector([noise.noise(v.co*45+Vector((i*9,0,0)))*.006 for i in range(3)])
        if v.co.z>1.505:v.co.y+=.03*(v.co.z-1.505)/.05
    tobone(b,r,'head')
    shw=pbr('wool_boucle',5,'shawl',tint=(.72,.60,.42));bd=mat('bord',(.35,.03,.03),.9);v=[];f=[];N=60;M=22
    for j in range(M+1):
        t=j/M
        for i in range(N+1):
            a=(-1.95+3.9*i/N);w=.105+.185*min(1,t*1.9)**.7-.03*t;dy=.085+.095*min(1,t*1.6)**.7;fo=1+.05*t*math.sin(a*11)+.03*t*math.sin(a*23+1);v.append((w*1.06*math.sin(a)*fo,-.005+dy*math.cos(a)*fo,1.435-.05*min(1,t*2)-.47*t+.05*abs(math.sin(a))*t))
    for j in range(M):
        for i in range(N):f.append((j*(N+1)+i,j*(N+1)+i+1,(j+1)*(N+1)+i+1,(j+1)*(N+1)+i))
    q=mesh('shawl',v,f,shw,True);q.data.materials.append(bd)
    for k,p in enumerate(q.data.polygons):p.material_index=1 if (k//N) in(M-2,M-4) else 0
    x=q.modifiers.new('s','SOLIDIFY');x.thickness=.012;tobone(q,r,'spine')
    sh=pbr('wool_boucle',7,'muf',tint=(.55,.16,.06));pts=[(.10*math.cos(a),-.03+.095*math.sin(a),1.42+.015*math.sin(2*a)) for a in [k*2*math.pi/40 for k in range(40)]];tobone(tube('muf',pts,.036,sh,1,14,True),r,'chest')
    finish(o,r,dom,sk);return r
RUN=dict(pel=(8,0,0),spine=(5,0,6),chest=(4,0,8),thL=(-48,0,0),shnL=(58,0,0),ftL=(-6,0,0),thR=(30,0,0),shnR=(52,0,0),ftR=(28,0,0),uaL=(38,-18,0),faL=(-78,0,0),uaR=(-42,18,0),faR=(-80,0,0),head=(-10,0,0))
SIT=dict(pel=(-4,0,0),thL=(-82,0,4),shnL=(62,0,0),ftL=(12,0,0),thR=(-76,0,-4),shnR=(52,0,0),ftR=(14,0,0),spine=(4,0,0),chest=(6,0,0),uaL=(-34,-8,0),faL=(-38,0,-8),uaR=(-34,8,0),faR=(-38,0,8),head=(-4,0,0))
