"""usage: shots.py SHOT f0,f1,step scale% samples threads outdir"""
import sys,os,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np,random
from mathutils import Vector,Matrix
from scipy.interpolate import PchipInterpolator as PCH
from scipy.ndimage import zoom,gaussian_filter
import shoe,body
from shoe import sm,g,mesh,simple,M,TEX
SH,fr,scale,spp,thr,OUTD=sys.argv[1],[int(q) for q in sys.argv[2].split(',')],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),sys.argv[6]
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;col=sc.collection
rng=np.random.default_rng(11);R=np.radians
N={'room':72,'macro':48,'step':36,'street':48,'leap':36,'land':48,'run':60,'hero':72}[SH]
# ------------------------------------------------ helpers
def link(o): col.objects.link(o);return o
def img(name,a,cs='sRGB',fl=False):
    h,w=a.shape[:2];im=bpy.data.images.new(name,w,h,float_buffer=fl,alpha=False)
    if a.ndim==2:a=np.repeat(a[...,None],3,2)
    im.colorspace_settings.name=cs;b=np.ones((h,w,4),'f');b[...,:3]=a[::-1];im.pixels.foreach_set(b.ravel());im.update();return im
def pnoise(h,w,cy,cx,seed):   # tileable-ish smooth noise, separate cell sizes for stretched grain
    r=np.random.default_rng(seed);z=zoom(r.random((int(h/cy)+4,int(w/cx)+4)).astype('f'),(cy,cx),order=3 if max(cy,cx)<40 else 2)[:h,:w];return (z-z.mean())/z.std()
def fbm(h,w,c,seed,o=5,ax=1.):
    return sum(pnoise(h,w,max(1,c/2**i),max(1,c*ax/2**i),seed+i)*.55**i for i in range(o))
def world(strength=1.,rot=0,clear=False):
    a=np.load(TEX+('/sky_clear.npy' if clear else '/sky.npy'));w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;n,l=w.node_tree.nodes,w.node_tree.links
    e=n.new('ShaderNodeTexEnvironment');e.image=img('sky',a,'Linear Rec.709',True);t=n.new('ShaderNodeTexCoord');m=n.new('ShaderNodeMapping');m.inputs['Rotation'].default_value[2]=-R(rot)
    l.new(t.outputs['Generated'],m.inputs[0]);l.new(m.outputs[0],e.inputs[0]);l.new(e.outputs[0],n['Background'].inputs[0]);n['Background'].inputs[1].default_value=strength
def sun(az,el,E=5.,col_=(1,.9,.76),ang=.6):
    s=bpy.data.lights.new('sun','SUN');s.energy=E;s.angle=R(ang);s.color=col_;o=link(bpy.data.objects.new('sun',s))
    o.rotation_euler=Vector((np.cos(R(az))*np.cos(R(el)),np.sin(R(az))*np.cos(R(el)),np.sin(R(el)))).to_track_quat('Z','Y').to_euler()
def area(p,t,size,E,c=(1,1,1)):
    s=bpy.data.lights.new('a','AREA');s.size=size;s.energy=E;s.color=c;o=link(bpy.data.objects.new('a',s));o.location=p;o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler();o.visible_camera=False
def lin(o):
    def fcs(a):
        for la in a.layers:
            for st in la.strips:
                for cb in st.channelbags: yield from cb.fcurves
    for idb in [o]+([o.data.shape_keys] if getattr(o.data,'shape_keys',None) else [])+([o.data] if o.data else []):
        ad=idb.animation_data
        if ad and ad.action:
            for fc in fcs(ad.action):
                for k in fc.keyframe_points:k.interpolation='LINEAR'
def camera(fn,lens=50,fstop=2.8):
    """fn(t 0..1, frame)->(pos,target,focus point or None[,roll])"""
    c=bpy.data.cameras.new('c');o=link(bpy.data.objects.new('c',c));sc.camera=o;c.lens=lens;c.sensor_fit='VERTICAL';c.sensor_height=36;c.clip_end=1e6;c.clip_start=.5
    c.dof.use_dof=fstop is not None;q0=None
    if fstop:c.dof.aperture_fstop=fstop/100      # scene unit is 1 cm: this is the true optical aperture
    o.rotation_mode='QUATERNION'
    for f in range(-1,N+2):
        r=fn(f/(N-1),f);p,t,fo=r[:3];q=(Vector(t)-Vector(p)).to_track_quat('-Z','Y')
        if len(r)>3:q=q@Matrix.Rotation(R(r[3]),4,'Z').to_quaternion()
        if q0 is not None and q0.dot(q)<0:q.negate()
        q0=q.copy();o.location=p;o.rotation_quaternion=q;o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_quaternion',frame=f)
        if fstop:c.dof.focus_distance=(Vector(fo if fo is not None else t)-Vector(p)).length;c.dof.keyframe_insert('focus_distance',frame=f)
    lin(o);return o
def shake(f,a,s=0):return np.array([np.sin(f*.61+s)+.5*np.sin(f*1.37+s*2),np.sin(f*.53+1+s)+.5*np.sin(f*1.21+s),np.sin(f*.71+2+s)+.5*np.sin(f*1.53+s)])*a
BALL=np.array([20.,0,.2]);HEEL=np.array([3.8,0,.2])
def setfoot(o,f,x,y,z,down,flex,shank,sq=0,yaw=0,mir=1):
    d=down if abs(down)>1e-6 else 0;piv=BALL if d>=0 else HEEL;Ry=np.array(Matrix.Rotation(R(d),3,'Y'));l=np.array([x,y,z])+piv-Ry@piv
    o.location=l;o.rotation_euler=(0,R(d),R(yaw));o.scale=(1,mir,1)
    for k in('location','rotation_euler'):o.keyframe_insert(k,frame=f)
    o['an']=float(shank-d);shoe.pose(o,flex=flex/32,squash_=sq,ankle=float(np.clip(shank-d,-42,42)),frame=f)
RUN=None
def runner(sides='RL',shorts=True,full=False):
    global RUN;RUN=body.Runner(MT,sides,shorts,full);shoe.PROFILE=RUN.profile();RUN.hair={k:shoe.leghair(RUN,k) for k in sides};return RUN
def ankle_of(o,sq=0):return np.array(Matrix.LocRotScale(o.location,o.rotation_euler,o.scale)@Vector((6.6,0,12.-.64*sq)))
def drive(f,hip,feet,**kw):
    """feet: {'R':(obj,x,y,z,down,flex,squash,yaw)}; the shin angle comes out of the leg IK, the shoe's ankle follows it"""
    A_={}
    for k,(o,x,y,z,dn,fl,sq,yw) in feet.items():setfoot(o,f,x,y,z,dn,fl,0,sq,yw,1 if k=='R' else -1);A_[k]=ankle_of(o,sq)
    kn=RUN.pose(np.array(hip,float),A_,**kw)
    if hasattr(RUN,'crop'):RUN.hairkey(f)
    for k,(o,x,y,z,dn,fl,sq,yw) in feet.items():
        d=kn[k]-A_[k];sh=np.degrees(np.arctan2(d[0],d[2]));shoe.pose(o,flex=fl/32,squash_=sq,ankle=0,frame=f);h=RUN.hair.get(k);fn,so,fr_=shoe.SOCKS[o.name];an=(sh-dn+180)%360-180
        M_=np.array(Matrix.LocRotScale(o.location,o.rotation_euler,o.scale));P_=(fn(float(np.clip(an,-60,60)))-np.array([0,0,.64*sq])).reshape(-1,3);fr_.append(P_@M_[:3,:3].T+M_[:3,3])
        if h:
            h.location=A_[k];h.rotation_mode='QUATERNION';q=Matrix(RUN.T[k][3].tolist()).to_quaternion();L_=RUN.hq.get(k) if hasattr(RUN,'hq') else None;RUN.hq=getattr(RUN,'hq',{})
            if L_ is not None and L_.dot(q)<0:q.negate()
            RUN.hq[k]=q.copy();h.rotation_quaternion=q;h.keyframe_insert('location',frame=f);h.keyframe_insert('rotation_quaternion',frame=f)
def arms(ph,a=40.):
    '''running upper body for the right leg's gait phase: arms oppose the legs, chest counter-rotates, head stays level'''
    c=np.cos(2*np.pi*(ph-.93));b=np.sin(4*np.pi*ph);R_,L_=4-a*c,4+a*c;el=lambda s_:90+.32*s_
    return dict(spine=(5+1.2*b,-13*c,2.5*c),neck=(-7-b,9*c,-1.5*c),R=(R_,13,el(R_),8+.45*max(R_,0),20,62),L=(L_,13,el(L_),8+.45*max(L_,0),20,62))
def footat(o,f,ank,dn,fl,mi):
    '''foot tuple that puts the ankle joint at a point'''
    setfoot(o,f,0,0,0,dn,fl,0,0,0,mi);p=np.array(ank,float)-ankle_of(o,0);return (o,p[0],p[1],p[2],dn,fl,0,0)
def endrun():
    for n_,(fn,so,fr_) in shoe.SOCKS.items():
        if fr_:RUN.extra.append(dict(fr=fr_,name='sock_'+n_,mc=so.modifiers.new('mc','MESH_CACHE')))
    if RUN.full:
        import cloth;cloth.drape(RUN,SH)
    RUN.finish(SH)
    if hasattr(RUN,'crop'):lin(RUN.crop)
    for h in RUN.hair.values():lin(h)
def fin(o):
    lin(o)
    for c in o.children:lin(c)
_f=np.array([0,.05,.2,.29,.36,.46,.58,.70,.82,.93,1.]);_p=lambda v:PCH(np.r_[_f-1,_f[1:],_f[1:]+1],np.r_[v,v[1:],v[1:]])
GX=_p([30,20.6,-7.8,-24.8,-38,-52,-46,-14,24,38,30]);GZ=_p([0,0,0,0,1.5,20,34,27,13,6,0]);GD=_p([-13,0,0,20,52,88,92,58,8,-13,-13]);GF=_p([0,0,2,20,26,6,0,0,0,0,0]);GS=_p([-6,-1,14,30,45,75,82,52,10,-9,-6]);GQ=_p([0,.6,1,.5,0,0,0,0,0,0,0])
CYC=68/.36
def gait(ph): ph%=1;return [float(q(ph)) for q in(GX,GZ,GD,GF,GS,GQ)]
MT=shoe.mats()
# ------------------------------------------------ materials
def tex_mat(name,rgb,h,rough,uvscale,bump=.05,strength=1.,spec=.5):
    m,Nn,L,b=M(name);t=Nn.new('ShaderNodeTexImage');t.image=img(name,rgb,'sRGB');t2=Nn.new('ShaderNodeTexImage');t2.image=img(name+'h',h,'Non-Color',True)
    tc=Nn.new('ShaderNodeTexCoord');mp=Nn.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(*uvscale,1);L.new(tc.outputs['Object'],mp.inputs[0]);L.new(mp.outputs[0],t.inputs[0]);L.new(mp.outputs[0],t2.inputs[0])
    L.new(t.outputs[0],b.inputs['Base Color']);B=Nn.new('ShaderNodeBump');B.inputs['Distance'].default_value=bump;B.inputs['Strength'].default_value=strength;L.new(t2.outputs[0],B.inputs['Height']);L.new(B.outputs[0],b.inputs['Normal'])
    r=Nn.new('ShaderNodeMapRange');r.inputs[3].default_value=rough[1];r.inputs[4].default_value=rough[0];L.new(t2.outputs[0],r.inputs[0]);L.new(r.outputs[0],b.inputs['Roughness']);b.inputs['Specular IOR Level'].default_value=spec;return m
def wood():
    H,W=2560,3072;np_=12;ph=H//np_;rgb=np.zeros((H,W,3),'f');hh=np.zeros((H,W),'f');gr=pnoise(H,W,3,240,1)*.5+pnoise(H,W,7,420,2)*.7+pnoise(H,W,1.6,90,3)*.35
    wv=pnoise(H,W,60,700,5)
    for i in range(np_):
        r=np.random.default_rng(50+i);y=slice(i*ph,(i+1)*ph);v=np.arange(ph)/ph;G=np.roll(gr[y],r.integers(W),1);w=np.roll(wv[y],r.integers(W),1)
        rings=np.sin((v[:,None]*r.uniform(9,16)+w*1.5+r.uniform(0,6))*2.2)*.5
        t=np.clip(.5+.17*G+.16*rings,0,1)[...,None];a,b=np.array([.43,.26,.14]),np.array([.79,.58,.37]);tone=r.uniform(.82,1.12)
        c=(a+(b-a)*t)*tone;joint=r.integers(W);xx=np.arange(W);e=np.minimum(np.minimum(v,1-v)[:,None]*ph,np.minimum(np.abs(xx-joint),W-np.abs(xx-joint))[None]*1.);ed=np.clip(e/5,0,1)
        rgb[y]=c*(.12+.88*ed[...,None]);hh[y]=.62*ed+.10*t[...,0]+.12
    sc_=pnoise(H,W,30,30,9);hh+=.05*sc_
    return tex_mat('wood',np.clip(rgb,0,1),np.clip(hh,0,1),(.30,.62),(1/200,1/168),.12,.8)
def asphalt():
    H=W=2048;r=np.random.default_rng(3);a=gaussian_filter(r.random((H,W)),2.2,mode='wrap');a=(a-a.mean())/a.std();b=gaussian_filter(r.random((H,W)),1,mode='wrap');b=(b-b.mean())/b.std();big=fbm(H,W,300,8,4)
    st=np.clip(a*.5+.5,0,1);c=np.clip(.36+.09*a+.05*b+.035*big,0.05,.9)[...,None]*np.array([1.,.965,.92]);return tex_mat('asph',np.clip(c,0,1),np.clip(.5+.2*a+.08*b,0,1),(.72,.95),(1/62,1/62),.16,.9,.3)
def plaster(c,seed,sk=.25):
    H=W=1024;b=fbm(H,W,260,seed,6);d=fbm(H,W,40,seed+20,4);v=np.linspace(0,1,H)[:,None];st=np.clip(pnoise(H,W,500,14,seed+4)*.5+v*1.2-.4,0,1)
    k=np.clip(1+.07*b+.03*d-.10*sk*st,.5,1.3)[...,None];return tex_mat(f'pl{seed}',np.clip(np.array(c)*k,0,1),np.clip(.5+.12*d+.1*b,0,1),(.85,.95),(1/330,1/330),.5,.7,.25)
def box(x0,x1,y0,y1,z0,z1,mat,bev=.0,name='b'):
    V=np.array([(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)],float);F=np.array([(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]);o=mesh(name,V,F,None,[mat])
    o.data.polygons.foreach_set('use_smooth',np.zeros(6,bool))
    if bev:
        b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=3
    return o
def text(body,size,mat,loc,rot,ext=.0,font='/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf',sp=1.):
    c=bpy.data.curves.new('t','FONT');c.body=body;c.font=bpy.data.fonts.load(font);c.size=size;c.align_x='CENTER';c.align_y='CENTER';c.extrude=ext;c.space_character=sp;c.materials.append(mat);o=link(bpy.data.objects.new('t',c));o.location=loc;o.rotation_euler=rot;return o
# ------------------------------------------------ interior
def room(boxed=True):
    world(.7,0,True);sun(-35,26,9.5,(1,.83,.62),.55)
    fl=mesh('floor',np.array([(-200,-260,0),(260,-260,0),(260,170,0),(-200,170,0)],float),np.array([(0,1,2,3)]),None,[wood()])
    wall=plaster((.88,.81,.71),31,0);wm=simple('trim',(.72,.66,.57),.45)
    box(-200,260,120,126,0,300,wall);box(-206,-200,-260,126,0,300,wall)
    box(-200,260,118.2,120,0,13,wm,.5);box(-200,260,118.8,120,13,14.4,wm,.4)
    for x in(-150,-40,70,180):                 # wall panel mouldings
        for a,b,c,d in((x+8,x+102,30,31.8),(x+8,x+102,238,239.8),(x+8,x+9.8,31.5,238.3),(x+100.2,x+102,31.5,238.3)):box(a,b,118.6+(.05 if d-c>5 else 0),120,c,d,wm,.12)
    # window wall on the sun side (+x): only its shadow is ever seen
    dk=simple('dk',(.6,.55,.48),.7)
    box(262,268,-700,-262,0,420,dk);box(262,268,-8,420,0,420,dk);box(262,268,-262,-8,252,420,dk);box(262,268,-262,-8,0,62,dk)
    for y in(-198,-135,-72):box(263,266,y-2.6,y+2.6,62,252,dk)
    for z in(126,190):box(263,266,-262,-8,z-2.2,z+2.2,dk)
    area((60,-200,190),(10,0,10),160,42000,(1,.90,.79));area((-150,-60,150),(10,0,15),120,22000,(.78,.88,1))
    # dust in the light
    dm=bpy.data.materials.new('dust');dm.use_nodes=True;b=dm.node_tree.nodes['Principled BSDF'];b.inputs['Emission Color'].default_value=(1,.82,.55,1);b.inputs['Emission Strength'].default_value=1.4
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=.035);d0=bpy.context.object.data;bpy.data.objects.remove(bpy.context.object);d0.materials.append(dm)
    for i in range(150):
        o=link(bpy.data.objects.new('d',d0));p=np.array([rng.uniform(-40,70),rng.uniform(-45,60),rng.uniform(8,75)]);v=rng.normal(size=3)*2.2+[0,0,1];o.scale=(rng.uniform(.5,1.4),)*3
        for f,k in((0,0),(N,1)):o.location=p+v*k;o.keyframe_insert('location',frame=f)
        lin(o);o.visible_shadow=False
def shoebox(cx,cy,yaw):
    e=link(bpy.data.objects.new('box',None));c=simple('card',(.80,.76,.69),.62,.08,60);o_=simple('ink',shoe.ORANGE,.5);K=simple('inkd',(.02,.02,.025),.5)
    for o in(box(-19,19,-12,12,0,13.2,c,.12),box(-19.35,19.35,-12.35,12.35,9.4,13.6,c,.15),
             text('VAYU',5.2,K,(-6.2,-12.03,4.8),(np.pi/2,0,0),.01,sp=1.08),text('AIR  STUDY  01',1.15,K,(12.2,-12.03,3.6),(np.pi/2,0,0),.01,'/usr/share/fonts/opentype/inter/Inter-Medium.otf',1.1),
             box(-19.03,-17.2,-12.03,12.03,0,9.3,o_)):o.parent=e
    e.location=(cx,cy,0);e.rotation_euler[2]=yaw;return e
def tissue(cx,cy,z,sx,sy,seed,amp=5):
    n=220;h=n;f=np.abs(fbm(n,n,60,seed,2))*.6;cr=np.abs(pnoise(n,n,24,24,seed+7))+.6*np.abs(pnoise(n,n,11,11,seed+9))+.25*np.abs(pnoise(n,n,5,5,seed+13));X,Y=np.meshgrid(np.linspace(-1,1,n),np.linspace(-1,1,n));H=(f*1.1+cr*.9)*amp*.42*(1-.55*np.maximum(abs(X),abs(Y))**3)
    V=np.stack([cx+X*sx+pnoise(n,n,40,40,seed+3)*1.5,cy+Y*sy+pnoise(n,n,40,40,seed+4)*1.5,z+H-.4],-1).reshape(-1,3);i,j=np.meshgrid(np.arange(n-1),np.arange(n-1));a=(j*n+i).ravel();F=np.stack([a,a+1,a+n+1,a+n],-1)
    m,Nn,L,b=M('tissue');b.inputs['Base Color'].default_value=(.86,.84,.80,1);b.inputs['Roughness'].default_value=.7;tr=Nn.new('ShaderNodeBsdfTranslucent');tr.inputs[0].default_value=(.85,.80,.72,1);mx=Nn.new('ShaderNodeMixShader');mx.inputs[0].default_value=.4;L.new(b.outputs[0],mx.inputs[1]);L.new(tr.outputs[0],mx.inputs[2]);L.new(mx.outputs[0],Nn['Material Output'].inputs[0]);o=mesh('tissue',V,F,None,[m]);return o
# ------------------------------------------------ clouds underfoot
def cloud_h(x,y,seed=5,far=False):
    """billowy height field sampled on arbitrary points (sum of |smooth noise|)"""
    from scipy.ndimage import map_coordinates
    h=np.zeros_like(x)
    for i,(c,a) in enumerate(((900,22),(330,15),(120,10),(46,5.0),(17,2.0),(6.5,.7),(2.6,.22))):
        if (c>=100)!=far:continue
        r=np.random.default_rng(seed+i);n=256;G=r.standard_normal((n,n));G=gaussian_filter(G,1.1,mode='wrap');G/=G.std();s=map_coordinates(G,[(y/c*2.2+77.3)%n,(x/c*2.2+31.7)%n],order=3,mode='grid-wrap');h+=a*(np.minimum(np.abs(s),2.2)-.8)*((1-sm(c*10,c*30,np.abs(y))) if c<100 else 1)
    return h
def cloud_mat():
    m,Nn,L,b=M('cloud');b.inputs['Base Color'].default_value=(.93,.925,.92,1);b.inputs['Roughness'].default_value=1;b.inputs['Specular IOR Level'].default_value=0;b.inputs['Subsurface Weight'].default_value=float(os.environ.get('SSS','0'));b.inputs['Subsurface Radius'].default_value=(1,.92,.85);b.inputs['Subsurface Scale'].default_value=2.6;b.inputs['Sheen Weight'].default_value=.25;b.inputs['Sheen Roughness'].default_value=.9
    tc=Nn.new('ShaderNodeTexCoord');t=Nn.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=1.6;t.inputs['Detail'].default_value=6;t.inputs['Roughness'].default_value=.65;L.new(tc.outputs['Object'],t.inputs[0]);B=Nn.new('ShaderNodeBump');B.inputs['Strength'].default_value=.55;B.inputs['Distance'].default_value=.35;L.new(t.outputs[0],B.inputs['Height']);L.new(B.outputs[0],b.inputs['Normal'])
    # dissolve into haze with distance
    cd=Nn.new('ShaderNodeCameraData');mr=Nn.new('ShaderNodeMapRange');mr.interpolation_type='SMOOTHSTEP';mr.inputs[1].default_value=700;mr.inputs[2].default_value=3400;L.new(cd.outputs['View Distance'],mr.inputs[0]);tr=Nn.new('ShaderNodeBsdfTransparent');mx=Nn.new('ShaderNodeMixShader');L.new(mr.outputs[0],mx.inputs[0]);L.new(b.outputs[0],mx.inputs[1]);L.new(tr.outputs[0],mx.inputs[2]);L.new(mx.outputs[0],Nn['Material Output'].inputs[0]);return m
def cloudfloor(x0,x1,y0,y1,step,prints=(),flat=None):
    """prints: (x,y,depth,frame_of_impact)"""
    cm=cloud_mat();fl=flat or (lambda x,y:np.ones_like(x))
    def hf(x,y):
        k=fl(x,y);return cloud_h(x,y,far=True)*k+cloud_h(x,y)*(.26+.74*k)-.6
    def grid(xs,ys,mat,H):
        X,Y=np.meshgrid(xs,ys);Z=H(X,Y);n=len(xs);i,j=np.meshgrid(np.arange(n-1),np.arange(len(ys)-1));a=(j*n+i).ravel();return mesh('cl',np.stack([X,Y,Z],-1).reshape(-1,3),np.stack([a,a+1,a+n+1,a+n],-1),None,[mat]),X,Y,Z
    def warp(a,b,s,L=4200,k=1.10):
        m=list(np.arange(a,b+s,s));d=s;p=b
        while p<L:d*=k;p+=d;m.append(p)
        d=s;p=a
        while p>-L:d*=k;p-=d;m.insert(0,p)
        return np.array(m)
    o,X,Y,Z=grid(warp(x0,x1,step),warp(y0,y1,step),cm,hf)
    if prints:
        o.shape_key_add(name='Basis').value=0
        for n,(px,py,dep,f) in enumerate(prints):
            q=np.hypot((X-px-13.5)/16.5,(Y-py)/8.);dz=-dep*(1-sm(.55,1.25,q))+dep*.42*g(q-1.42,.30);k=o.shape_key_add(name=f'p{n}',from_mix=False);co=np.stack([X,Y,Z+dz*(1+.12*np.sin(X*.9)*np.cos(Y*1.1))],-1);k.data.foreach_set('co',co.reshape(-1).astype('f'))
            for ff,v in((f-1,0),(f+1.5,.7),(f+5,1),(f+30,.86)):k.value=v;k.keyframe_insert('value',frame=ff)
    return o
def puffs(evts,cam,mode=1.):
    """soft vapour sprites thrown up by each impact (alpha noise is generated here too)"""
    mats_=[]
    for s in range(4):
        n=256;y,x=np.mgrid[-1:1:n*1j,-1:1:n*1j];r=np.hypot(x,y);a=np.clip((1-r*1.15)+.30*fbm(n,n,64,100+s*7,5),0,1)**1.5*np.clip((1-r)*4,0,1);a=np.clip(a*.62,0,.6);a2=np.repeat(a[...,None],3,2)
        m=bpy.data.materials.new('puff');m.use_nodes=True;Nn,L=m.node_tree.nodes,m.node_tree.links;Nn.clear();t=Nn.new('ShaderNodeTexImage');t.image=img('puff',a2,'Non-Color',True);uv=Nn.new('ShaderNodeTexCoord');L.new(uv.outputs['UV'],t.inputs[0]);e=Nn.new('ShaderNodeEmission');e.inputs[0].default_value=(.97,.97,1,1);e.inputs[1].default_value=.95*mode;tr=Nn.new('ShaderNodeBsdfTransparent');mx=Nn.new('ShaderNodeMixShader');oi=Nn.new('ShaderNodeObjectInfo');ml=Nn.new('ShaderNodeMath');ml.operation='MULTIPLY';sp=Nn.new('ShaderNodeSeparateColor');L.new(oi.outputs['Color'],sp.inputs[0]);L.new(t.outputs[0],ml.inputs[0]);L.new(sp.outputs[0],ml.inputs[1]);L.new(ml.outputs[0],mx.inputs[0]);L.new(tr.outputs[0],mx.inputs[1]);L.new(e.outputs[0],mx.inputs[2]);o=Nn.new('ShaderNodeOutputMaterial');L.new(mx.outputs[0],o.inputs[0]);mats_.append(m)
    q=[mesh('pf',np.array([(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)],float),np.array([(0,1,2,3)]),np.array([[(0,0),(1,0),(1,1),(0,1)]]),[m]) for m in mats_]
    for o in q:o.hide_render=True
    for px,py,f0,n,pw in evts:
        for i in range(n):
            o=link(bpy.data.objects.new('p',q[i%4].data));a=rng.uniform(0,6.28);d=np.array([np.cos(a)*1.25,np.sin(a)*.8]);p=np.array([px+13+d[0]*13,py+d[1]*6,rng.uniform(-1,1.5)]);v=np.array([d[0]*rng.uniform(4,15),d[1]*rng.uniform(4,15),rng.uniform(4,17)])*pw;s0=rng.uniform(1.2,3)*pw;rz=rng.uniform(0,6.28);dl=rng.integers(0,2)
            for f in range(-1,N+2):
                t=(f-f0-dl)/24.;o.hide_render=False
                if t<=0:s=.001;P=p;al=0.
                else:k=(1-np.exp(-2.6*t))/2.6*2.6;P=p+v*k*np.array([1,1,.8])+np.array([0,0,-1.5*t*t]);s=s0*(1+3.4*k);al=np.clip(t*9,0,1)*np.exp(-2.5*t)*(.5 if d[1]<-.25 else 1)
                o.location=P;o.scale=(s,)*3;o.color=(al,al,al,1);cp=sc.camera.matrix_basis
                for ch in('location','scale','color'):o.keyframe_insert(ch,frame=f)
            c=o.constraints.new('COPY_ROTATION');c.target=cam;lin(o)
            o.visible_shadow=False;o.visible_diffuse=False
VOL=None
def vapour(lane,prints=(),puff=()):
    '''lane: x0,x1,y0,y1,transition,level,swell,billow,lift ; prints: x,y,depth,frame ; puff: x,y,frame,count,power'''
    global VOL;q=np.random.default_rng(21);pp=[]
    for x,y,f,n,pw in puff:
        for i in range(n):
            a=2*np.pi*(i+q.random()*.8)/n;e=np.array([np.cos(a),np.sin(a)]);sp=q.uniform(30,85)*pw;pp.append((f,x+13.5+e[0]*13,y+e[1]*6,-1.,e[0]*sp,e[1]*sp*.8,q.uniform(3,22)*pw,q.uniform(2.6,5)*pw,q.uniform(4,9)*pw))
    VOL=dict(lane=np.array(lane,float),prints=np.array(prints,float).reshape(-1,4),puff=np.array(pp,float).reshape(-1,9))
    m=simple('bounce',(.9,.9,.92),1.);o=mesh('bounce',np.array([(-4000,-4000,lane[5]-1),(4000,-4000,lane[5]-1),(4000,4000,lane[5]-1),(-4000,4000,lane[5]-1)],float),np.array([(0,1,2,3)]),None,[m]);o.visible_camera=False;return o
# ================================================ SHOTS
ease=lambda t:sm(0,1,t)
if SH in('room','macro'):
    room();shoebox(4,2,R(-4));a=shoe.build(MT,False,'A');b=shoe.build(MT,False,'B')
    shoe.fuzz(MT,a);shoe.fuzz(MT,b,30000,2);a.location=(-9.5,-5.2,13.62);a.rotation_euler=(0,0,R(-7))
    b.scale=(1,-1,1);b.location=(-26,24,3.9);b.location=(-15.5,4.8,13.62);b.rotation_euler=(0,0,R(-1))
    tissue(-31,-8,0,17,15,3,6);tissue(37,16,0,15,19,8,5)
    if SH=='room':
        def c(t,f):
            e=ease(t)*.75+t*.25;az=R(-118+44*e);d=132-54*e;h=15+17*e;T=np.array([4,-2,16.5+2.6*e]);return T+np.array([np.cos(az)*d,np.sin(az)*d,h])+shake(f,.10),T,(5,-9,19)
        camera(c,62,7.1)
    else:
        def c(t,f):
            x=2.5+8.5*t;T=np.array([x,-7.5,20.4-.7*t]);return np.array([x+5+3*t,-36+1.5*t,27-2*t])+shake(f,.03),T,np.array([x,-9.6,20.0-1.6*t])
        camera(c,85,7.1)
elif SH=='step':
    room();runner();a=shoe.build(MT,True,'A');b=shoe.build(MT,True,'B');tissue(-48,40,0,17,15,3,6);shoebox(-30,62,R(20))
    k=[0,7,9,12,18,24,30,36];z=PCH(k,[21,1.4,0,0,0,0,9,40]);x=PCH(k,[-13,-.6,0,0,0,0,9,56]);d=PCH(k,[14,-4,0,0,0,24,58,72]);fl=PCH(k,[0,0,0,0,0,24,22,0]);sq=PCH(k,[0,0,.5,1.2,.35,.7,0,0]);hx=PCH(k,[-9,-6,-4,-1,5,17,34,58]);hz=PCH(k,[88,87,86,85,86.5,87,86,85])
    for f in range(-1,N+2):
        q=np.clip(f,0,36);bb=max(0,(f-16)*1.15);drive(f,(float(hx(q)),1.5,float(hz(q))),{'R':(a,float(x(q)),-8,float(z(q)),float(d(q)),float(fl(q)),float(sq(q)),0),'L':(b,-16,9,0,bb,bb,.3,0)},lean=4)
    fin(a);fin(b);endrun()
    def c(t,f):
        im=np.exp(-max(0,f-9)/4)*(f>=9)*.8;T=np.array([13+5*t,-4,10.5]);return np.array([44-6*t,-66+6*t,9.5+3*t])+shake(f,.10)+np.array([0,0,im*np.sin(f*2.4)]),T,(14,-9.5,6)
    camera(c,44,4.5)
elif SH=='street':
    world(.8,0);sun(-142,40,8.5,(1,.90,.76));runner(full=True);BX=lambda f:CYC*f/21.
    L0,L1=-300,BX(N)+900
    mesh('road',np.array([(L0,-900,0),(L1,-900,0),(L1,95,0),(L0,95,0)],float),np.array([(0,1,2,3)]),None,[asphalt()])
    kb=plaster((.62,.59,.54),77);x=L0
    while x<L1:box(x,x+88.8,95,113,-5,11,kb,1.2);x+=90
    box(L0,L1,113,230,-5,10.5,plaster((.60,.56,.50),78))
    cs=[(.86,.68,.42),(.78,.47,.37),(.90,.84,.70),(.50,.62,.69),(.84,.61,.55)];pl=[plaster(q,40+i) for i,q in enumerate(cs)];dr=[simple(f'dr{i}',q,.45,.1,6) for i,q in enumerate([(.03,.13,.10),(.05,.10,.22),(.22,.05,.035)])];tr=simple('stone',(.55,.50,.43),.8,.4,2);x=L0;i=0
    while x<L1:
        w=[230,280,250,310,260][i%5];box(x,x+w,230,260,0,700,pl[i%5]);box(x,x+w,226,231,0,38,tr,1.);dx=x+w*.3
        box(dx-52,dx+52,223.4,231,10,232,tr,1.);D=dr[i%3];box(dx-43,dx+43,222.6,229,10,222,D,.6)
        for a_ in(dx-37,dx+4):
            for zz in(24,92,160):box(a_,a_+33,221.4,224,zz,zz+56,D,1.2)
        wx=x+w*.75;box(wx-42,wx+42,226,231,92,232,tr,1.)
        for s_ in(-1,1):
            for q in range(16):
                o=box(wx+s_*19-17,wx+s_*19+17,224,226.5,100+q*7.8,106.5+q*7.8,D,.3)
        x+=w;i+=1
    A=shoe.build(MT,True,'A');B=shoe.build(MT,True,'B')
    for f in range(-1,N+2):
        ph=f/21.+.80;ft={}
        for o,p,y,mi in((A,0,-7,1),(B,.5,7,-1)):
            gx,gz,gd,gf,gs,gq=gait(ph+p);ft['R' if mi>0 else 'L']=(o,BX(f)+gx,y,gz,gd,gf,gq,0)
        drive(f,(BX(f)+7,0,87.5+2.2*np.cos(4*np.pi*(ph-.47))),ft,lean=11,yaw=7*np.sin(2*np.pi*(ph+.05)),roll=3*np.sin(2*np.pi*(ph-.1)),up=arms(ph))
    fin(A);fin(B);endrun()
    def c(t,f):
        X=BX(f);e=ease(t);T=np.array([X+7,0,17+39*e]);return np.array([X+34-60*e,-104-34*e,12+26*e])+shake(f,.4),T,np.array([X+5,-9,14+46*e]),1.2*np.sin(f*.3)
    camera(c,35,3.2)
elif SH=='leap':
    world(1.05,62);sun(82,34,6);runner(full=True);RUN.crophair();A=shoe.build(MT,True,'A');B=shoe.build(MT,True,'B')
    # heading +x, seen from behind and below: push-off -> full stride -> float
    PX=lambda t:40+330*max(t,0)**1.15;PZ=lambda t:70+175*t-62*t*t;kk=[-.1,0,.28,.62,1.05];g=lambda t,*v:float(PCH(kk,v)(np.clip(t,-.1,1.05)))
    for f in range(-1,N+2):
        t=f/(N-1);h=np.array([PX(t),0,PZ(t)])
        Rf=footat(A,f,h+[g(t,2,8,30,37,35),-9,g(t,-58,-55,-44,-41,-44)],g(t,28,24,8,2,8),0,1);Lf=footat(B,f,h+[g(t,-36,-41,-58,-64,-61),9,g(t,-74,-71,-55,-47,-49)],g(t,42,48,72,84,82),g(t,14,10,0,0,0),-1)
        sR,sL=g(t,-12,-20,-46,-52,-46),g(t,14,24,48,56,50)
        drive(f,h,{'R':Rf,'L':Lf},lean=g(t,13,13,11,10,9),yaw=g(t,3,4,7,8,7),roll=-2,up=dict(spine=(g(t,4,3,-2,-4,-3),g(t,-6,-8,-14,-16,-14),2),neck=(-6,10,0),R=(sR,g(t,14,14,18,20,20),g(t,84,82,74,72,75),6,20,66),L=(sL,g(t,12,12,16,18,18),g(t,86,88,92,90,88),18,12,62)))
    fin(A);fin(B);endrun()
    def c(t,f):
        t_=max(t,0);X,Z=PX(t),PZ(t);D=150+150*ease(t_);az=R(180-24-14*t_);return np.array([X+np.cos(az)*D,np.sin(az)*D,Z-52-34*t_])+shake(f,.5),np.array([X-42+46*ease(min(t_*1.4,1)),6,Z-36+44*ease(min(t_*1.3,1))]),np.array([X-52+50*ease(t_),8,Z-40+40*ease(t_)]),-6+8*t
    camera(c,34,4.5)
elif SH=='land':
    world(.62,190);sun(-150,34,5.2,(1,.90,.78));runner('R',False);A=shoe.build(MT,True,'A');I=15
    vapour((-50,90,-150,9,120,-1.2,24,1.2,5),[(0,0,2.6,I)],[(0,0,I,18,1.)])
    k=[0,8,I,I+3,I+9,I+18,36,42,48];z=PCH(k,[42,15,.2,-1.9,-2.0,-1.8,-1.2,1,12]);x=PCH(k,[-24,-8,0,0,0,0,0,1,9]);d=PCH(k,[6,-8,-7,0,0,0,14,34,56]);fl=PCH(k,[0,0,0,0,0,0,14,28,18]);sq=PCH(k,[0,0,.2,1.5,.7,.5,.6,.2,0]);hx=PCH(k,[-20,-9,-3,1,6,11,20,30,46]);hz=PCH(k,[125,100,86,80,79.5,83,86,86,88])
    for f in range(-1,N+2):q=np.clip(f,0,48);drive(f,(float(hx(q)),9,float(hz(q))),{'R':(A,float(x(q)),0,float(z(q)),float(d(q)),float(fl(q)),float(sq(q)),0)},lean=6)
    fin(A);endrun()
    def c(t,f):im=np.exp(-max(0,f-I)/5)*(f>=I)*.9;T=np.array([13,0,11.5-2*t]);return np.array([42-22*t,-88+14*t,17-3*t])+shake(f,.12)+np.array([0,0,im*np.sin(f*2.2)]),T,(14,-4,5)
    camera(c,50,5.6)
elif SH=='run':
    world(.62,200);sun(-140,34,5.2,(1,.90,.78));runner(full=True);RUN.crophair();P=30.;BX=lambda f:CYC*f/P;ph0=.72;A=shoe.build(MT,True,'A');B=shoe.build(MT,True,'B');pr=[];ev=[]
    for p,y in((0,-8),(.5,8)):
        for n in range(0,5):
            f=(n-ph0-p)*P
            if -24<f<N+3:pr.append((BX(f)+30,y,2.3,f));ev.append((BX(f)+30,y,f,26,.8))
    vapour((-400,1200,-170,17,110,-2.2,24,1.2,5),pr,[(x,y,f,9,.7) for x,y,f,_,_ in ev])
    for f in range(-1,N+2):
        ft={}
        for o,p,y,mi in((A,0,-8,1),(B,.5,8,-1)):
            ph=f/P+ph0+p;gx,gz,gd,gf,gs,gq=gait(ph);st=sm(-.02,.06,(ph+.5)%1-.5)*(1-sm(.30,.42,ph%1)) if ph%1<.5 else 0;ft['R' if mi>0 else 'L']=(o,BX(f)+gx,y,gz*1.1+.2-1.6*float(st),gd,gf,gq*1.2,0)
        q=f/P+ph0;drive(f,(BX(f)+7,0,87+2.4*np.cos(4*np.pi*(q-.47))),ft,lean=11,yaw=7*np.sin(2*np.pi*(q+.05)),roll=3*np.sin(2*np.pi*(q-.1)),up=arms(q))
    fin(A);fin(B);endrun()
    def c(t,f):X=BX(f);e=ease(max(t,0)**1.45);u=ease(min(max(t,0)*1.45,1));return np.array([X-215+240*e,-125+17*e-34*np.sin(np.pi*e),46-31*e])+shake(f,.35),np.array([X+4+10*e,0,80-62*u]),np.array([X+2,-9,70-60*u])
    camera(c,32,3.5)
elif SH=='hero':
    world(.62,185);sun(-155,30,5.4,(1,.87,.72));A=shoe.build(MT,False,'A');B=shoe.build(MT,False,'B')
    A.location=(-14,-5,3.2);A.rotation_euler=(0,R(-5),R(9));B.scale=(1,-1,1);B.location=(-11.5,10.5,2.4);B.rotation_euler=(R(-6),R(-20),R(24))
    shoe.fuzz(MT,A);shoe.fuzz(MT,B,seed=2);vapour((-26,26,-135,16,110,3.0,26,1.2,6),[(-14,-5,1.8,-60),(-11,10,1.2,-60)])
    for f in range(-1,N+2):
        A.location=(-14,-5,.4);A.keyframe_insert('location',frame=f)
    area((-20,-150,70),(0,0,8),120,60000,(1,.96,.92))
    A.location.z=1.2
    def c(t,f):e=ease(t)*.6+t*.4;az=R(-122+46*e);D=112-20*e;T=np.array([0,1,13.5]);return T+np.array([np.cos(az)*D,np.sin(az)*D,12-3*e])+shake(f,.08),T,(1,-9,10)
    cam=camera(c,56,8.0)
# ------------------------------------------------ render
r=sc.render;r.engine='CYCLES';C=sc.cycles;C.samples=spp;C.use_adaptive_sampling=True;C.adaptive_threshold=.03;C.use_denoising=True;C.denoiser='OPENIMAGEDENOISE';C.denoising_input_passes='RGB_ALBEDO_NORMAL'
C.max_bounces=5;C.diffuse_bounces=3;C.glossy_bounces=2;C.transparent_max_bounces=40;C.sample_clamp_indirect=6;C.caustics_reflective=C.caustics_refractive=False;C.use_animated_seed=True if hasattr(C,'use_animated_seed') else None
r.use_persistent_data=True;r.threads_mode='FIXED';r.threads=thr;r.resolution_x=720;r.resolution_y=1280;r.resolution_percentage=scale;r.use_motion_blur=True;r.motion_blur_shutter=.4 if SH in('street','run') else .5;r.fps=24
r.film_transparent=VOL is not None or SH=='leap';sc.view_layers[0].use_pass_z=True;sc.view_settings.view_transform='AgX';sc.view_settings.look={'room':'AgX - Medium High Contrast'}.get(SH,'AgX - Medium High Contrast')
sc.view_settings.exposure={'run':.5,'land':.5,'hero':.45,'leap':.1,'street':.15}.get(SH,.0)
r.image_settings.media_type='MULTI_LAYER_IMAGE';r.image_settings.file_format='OPEN_EXR_MULTILAYER';r.image_settings.color_depth='16';os.makedirs(OUTD,exist_ok=True)
WR={'land':190,'run':200,'hero':185,'leap':62}.get(SH,0);SA,SE={'land':(-150,34),'run':(-140,34),'hero':(-155,30),'leap':(82,34)}.get(SH,(-35,26))
def state(f):
    sc.frame_set(int(np.floor(f)),subframe=float(f-np.floor(f)));c=sc.camera;M_=np.array(c.matrix_world);return M_[:3,3],M_[:3,:3]
def geo():
    dg=bpy.context.evaluated_depsgraph_get();out=[]
    for o in sc.objects:
        if o.type=='MESH' and any(k in o.name for k in('_upper','_sole','_sock','skin_body','shorts')):
            e=o.evaluated_get(dg);m=e.to_mesh();v=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',v);v=v.reshape(-1,3);v=v[::max(1,len(v)//30000)];W_=np.array(e.matrix_world);out.append(v@W_[:3,:3].T+W_[:3,3]);e.to_mesh_clear()
    return np.concatenate(out).astype('f') if out else np.zeros((0,3),'f')
for f in range(fr[0],min(fr[1],N),fr[2]):
    p=f'{OUTD}/{SH}_{f:03d}'
    if os.path.exists(p+'.npz'):continue
    t=time.time();d=dict(sunae=(SA,SE),rot=WR,lens=sc.camera.data.lens,f=f,N=N)
    d['fstop']=sc.camera.data.dof.aperture_fstop*100
    if VOL:d.update({k:v for k,v in VOL.items()},geo=(state(f),geo())[1])
    for k,df in(('a',-.13),('b',.13),('c',0)):d['p'+k],d['R'+k]=state(f+df)
    d['focus']=sc.camera.data.dof.focus_distance;r.filepath=p+'_';sc.frame_set(f);r.use_file_extension=True;r.filepath=p+'.exr';bpy.ops.render.render(write_still=True);np.savez(p+'.npz',**d);print('T',SH,f,round(time.time()-t,1),flush=True)
