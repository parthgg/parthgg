"""Original running shoe, modelled parametrically (units: 1 BU = 1 cm)."""
import bpy, numpy as np, os
from scipy.interpolate import CubicSpline, PchipInterpolator as PCH
from PIL import Image, ImageDraw, ImageFilter
TEX=os.environ.get('TEXDIR','/tmp/claude-0/s/839492634861/scratchpad/tex')
OUT=np.array([(28.7,.6),(27.6,2.95),(24.6,4.2),(20.5,4.5),(16.5,3.75),(12,3.0),(7.5,3.15),(3,3.1),(.7,1.9),(0,0),
 (.7,-1.9),(3,-3.25),(7.5,-3.6),(12,-3.8),(16.5,-4.4),(20.5,-4.8),(24.6,-4.2),(27.5,-2.1)],float)
_c=np.vstack([OUT,OUT[:1]]);_d=np.r_[0,np.cumsum(np.hypot(*np.diff(_c,axis=0).T))];PER=_d[-1]
_sp=CubicSpline(_d/PER,_c,bc_type='periodic')
def outline(u):
    p=_sp(u%1);t=_sp(u%1,1);n=np.stack([t[...,1],-t[...,0]],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True)
    return p,n
def zbot(x): return np.where(x<4.5,((4.5-x)/4.5)**2*1.1,0)+np.where(x>18,(np.clip(x-18,0,None)/10.5)**2*2.7,0)
_zt=PCH([-2,0,3,8,13,20,25,29,31],[5.9,5.7,4.9,4.5,4.1,3.7,4.0,4.9,5.4])
def ztop(x): return _zt(np.clip(x,-2,31))
def sm(a,b,x): t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def g(x,s): return np.exp(-(x/s)**2)
# ---------- upper surface
def upper(u,v):
    u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float))
    p,n=outline(u); x0=p[...,0]
    P0=np.stack([p[...,0]-n[...,0]*.25,p[...,1]-n[...,1]*.25,ztop(x0)-.7],-1)
    ph=2*np.pi*u; c,s=np.cos(ph),np.sin(ph)
    P3=np.stack([6.9+5.3*c,2.95*np.sign(s)*np.abs(s)**.9+.0*c,10.9+1.5*c**2+np.where(c>0,.7*c,-.9*c)],-1)
    toe=sm(-.2,1,c); heel=sm(.3,1,-c); side=1-toe-heel
    T0=np.stack([n[...,0]*(3.4*toe+1.2*side+2.2*heel),n[...,1]*(2.8*toe+1.8*side+1.*heel),11.2*toe+6.5*side+7.5*heel],-1)
    T3=np.stack([-6.2*toe-1.0*side-1.9*heel,-1.0*s*side,8.0*toe+5.0*side+5.5*heel],-1)
    v=v[...,None];h=v*v
    return P0*(2*v*h-3*h+1)+T0*(v*h-2*h+v)+P3*(3*h-2*v*h)+T3*(v*h-h)
def grid_faces(nu,nv,wrap=True):
    i=np.arange(nu if wrap else nu-1);j=np.arange(nv-1);I,J=np.meshgrid(i,j);I2=(I+1)%nu
    return np.stack([J*nu+I,J*nu+I2,(J+1)*nu+I2,(J+1)*nu+I],-1).reshape(-1,4),I.ravel(),J.ravel()
def mesh(name,V,F,uv=None,mat=None,mi=None):
    m=bpy.data.meshes.new(name);m.from_pydata(V.tolist(),[],F.tolist())
    if uv is not None: m.uv_layers.new().data.foreach_set('uv',uv.reshape(-1).astype('f'))
    m.polygons.foreach_set('use_smooth',np.ones(len(F),bool))
    if mi is not None: m.polygons.foreach_set('material_index',mi.astype('i'))
    for k in (mat or []): m.materials.append(k)
    m.update();o=bpy.data.objects.new(name,m);bpy.context.collection.objects.link(o);return o
def gridmesh(name,S,mat,mi=None,flip=False,vcoord=None):
    nv,nu=S.shape[:2];F,I,J=grid_faces(nu,nv);vc=np.linspace(0,1,nv) if vcoord is None else vcoord
    uv=np.stack([np.stack([I/nu,vc[J]],-1),np.stack([(I+1)/nu,vc[J]],-1),np.stack([(I+1)/nu,vc[J+1]],-1),np.stack([I/nu,vc[J+1]],-1)],1)
    if flip: F=F[:,::-1];uv=uv[:,::-1]
    return mesh(name,S.reshape(-1,3),F,uv,mat,None if mi is None else mi[J])
# ---------- textures (all computed, nothing imported)
def logo_mask(S=100):
    W,H=30*S,14*S;im=Image.new('L',(W,H),0);d=ImageDraw.Draw(im)
    # mark: a sun disc sliced by wind lines
    cx,cz,r=15.1,6.75,2.05;d.ellipse([(cx-r)*S,(14-cz-r)*S,(cx+r)*S,(14-cz+r)*S],fill=255)
    for z,w in((7.15,.16),(6.45,.24),(5.7,.34)): d.rectangle([0,(14-z-w/2)*S,W,(14-z+w/2)*S],fill=0)
    for z,w,x0,x1 in((7.72,.32,9.6,13.5),(6.82,.50,8.4,13.3),(6.1,.46,10.2,13.4)):   # streaks trailing off
        d.polygon([(x0*S,(14-z-.02)*S),(x1*S,(14-z-w/2)*S),(x1*S,(14-z+w/2)*S)],fill=255)
    return np.asarray(im.filter(ImageFilter.GaussianBlur(1.5)),float)/255
def fields(U,V,P=None):
    """signed-distance-like fields (cm, >0 inside) for the applied overlays, in shoe space"""
    P=upper(U,V) if P is None else P;x,y,z=P[...,0],P[...,1],P[...,2];c=np.cos(2*np.pi*U);per=66-40*V;hv=15.
    dv=lambda e:(e-V)*hv
    heel=np.minimum(dv(.16+.46*sm(.25,1,-c)),(-c-.18)*7.)                       # moulded heel counter
    rand=dv(.075+.085*sm(.2,1,c)+.012*np.cos(4*np.pi*U))                         # toe bumper / mudguard
    top=(c>0)*1.;ay=np.abs(y);eye=np.minimum(np.minimum(ay-1.02,2.12+.35*sm(.8,.4,V)-ay),np.minimum((V-.40)*hv,(.865-V)*hv));eye=np.where(c>.1,eye,-1.)
    # saddle straps running from the eyestay to the midsole
    st=-np.ones_like(x)*9
    for x0,k in():
        cx=x0+(z-4.)*(-k);w=.52+.05*(z-4);st=np.maximum(st,np.minimum(w-np.abs(x-cx),np.minimum((ay-1.6),(.80-V)*hv)))
    tong=np.where((c>.1),np.minimum(1.05-ay,np.minimum((V-.42)*hv,(.95-V)*hv)),-1.)
    return heel,rand,eye,st,tong
def textures(W=6144,H=2560):
    fb,fc,fa=f'{TEX}/bump.png',f'{TEX}/mask.png',f'{TEX}/col.png'
    if all(map(os.path.exists,(fb,fc,fa))): return fb,fc,fa
    u=((np.arange(W)+.5)/W).astype('f');v=((np.arange(H)+.5)/H).astype('f');U,V=np.meshgrid(u,v);r=np.random.default_rng(1)
    up4=lambda a:np.asarray(Image.fromarray(a.astype('f')).resize((W,H),Image.BICUBIC))
    u4,v4=np.meshgrid(u[::4],v[::4]);Pq=upper(u4,v4);x,y,z=[up4(Pq[...,k]) for k in range(3)]
    heel,rand,eye,st,tong=[up4(q) for q in fields(u4,v4,Pq)]
    from scipy.ndimage import gaussian_filter as gf
    def nz(sg,s=0): q=gf(np.random.default_rng(s).standard_normal((H//2,W//2)).astype('f'),sg,mode='wrap');q/=q.std();return np.asarray(Image.fromarray(q).resize((W,H),Image.BICUBIC))
    # --- jersey knit: every stitch is two leaning plied yarn legs
    N=300;M=100;a=U*N;b=V*M;col=np.floor(a);row=np.floor(b);fa_=a-col-.5;fb_=b-row
    def leg(s,off):
        q=(fb_+off)%1.;cx=s*(.10+.27*q);d=(fa_-cx)/.175;h=np.sqrt(np.clip(1-d*d,0,1));tw=.14*np.sin(2*np.pi*(q*3.2+d*.55*s));return h*(.80+.20*np.sin(np.pi*q))+tw*h
    kn=np.maximum(np.maximum(leg(1,0),leg(-1,0)),.0)
    tint=np.random.default_rng(2).normal(0,1,(M+1,N+1))[row.astype(int)%M,col.astype(int)%N].astype('f')
    # --- engineered mesh vents, staggered
    zone=sm(.17,.25,V)*(1-sm(.60,.74,V))*sm(.05,.40,np.cos(2*np.pi*U))*(tong<0)*(eye<-.12)
    A=U*N/4;R=V*M*2/7;off=np.floor(R)%2*.5;g_=np.hypot(((A+off)%1-.5)*1.25,((R%1)-.5)*1.45);hole=sm(.36,.22,g_)*zone;rim=g(g_-.42,.07)*zone
    # --- flat knit relief lines on the quarter
    flow=g((((V*11+.7*np.cos(2*np.pi*U)*1.6)%1)-.5),.13)*sm(.2,.3,V)*(1-sm(.74,.82,V))*sm(.3,-.1,np.cos(2*np.pi*U))
    rib=np.abs(np.sin(np.pi*U*170))**.6*sm(.872,.885,V)
    ov=np.maximum.reduce([heel,rand,eye,st]);ovm=sm(-.012,.012,ov)
    pores=nz(1.2,3)*.5+nz(3.2,4)*.5                                             # fine leather/TPU grain
    stitch=np.zeros_like(U);sd=np.zeros_like(U)
    for f,o_ in((heel,.17),(rand,.15),(eye,.13),(st,.12),(heel,.30)):
        ln=g(f-o_,.036);s_=(x*1.+z*.9+y*.8);dash=sm(.18,.3,np.abs(((s_/.30)%1)-.5)*2*.5+.15);stitch=np.maximum(stitch,ln*dash);sd=np.maximum(sd,g(f-o_,.06))
    seam=g(V-.868,.003)
    L=logo_mask();S=100;ix=np.clip((x*S).astype(int),0,L.shape[1]-1);iz=np.clip(((14-z)*S).astype(int),0,L.shape[0]-1);lg=L[iz,ix]*(np.abs(y)>1.5)*(ov<.02+0*ov)
    lg=L[iz,ix]*(np.abs(y)>1.5)
    h=.20+.34*kn*(1-sm(.868,.876,V))+rib*.30+flow*.22+rim*.10-hole*.30
    h=np.where(tong>0,h*.8+.10*g(((V*24)%1)-.5,.12),h)
    h=h*(1-ovm)+ovm*(.70+.022*pores-.10*sd+.17*stitch)
    h=h*(1-lg)+lg*(.80+.0015*pores);h-=seam*.25;h=np.clip(h+.012*nz(26,9),0,1)
    Image.fromarray((h*65535).astype('uint16')).transpose(1).save(fb)
    # --- albedo
    base=np.array([.79,.765,.72],'f');peach=np.array([.88,.40,.20],'f');t=sm(16.5,30,x)[...,None]*.92
    c=base*(1-t)+peach*t;c=c*(1+.045*tint+.05*nz(60,6)*.4)[...,None];c=c*(.62+.38*np.clip(kn,0,1)**.55)[...,None] if True else c
    c=c*(1-hole[...,None])+np.array([.055,.04,.036])*hole[...,None];c=np.where((tong>0)[...,None],c*.93,c)
    oc=np.stack([np.where(heel>0,.70,np.where(rand>0,.735,.80)),np.where(heel>0,.665,np.where(rand>0,.70,.78)),np.where(heel>0,.61,np.where(rand>0,.65,.74))],-1).astype('f')*(1+.035*pores+.03*nz(40,8))[...,None]
    c=c*(1-ovm[...,None])+oc*ovm[...,None];c=c*(1-.35*sd*ovm)[...,None];c=c*(1-stitch[...,None]*ovm[...,None])+np.array([.86,.30,.10])*(stitch*ovm)[...,None]
    edge=g(ov,.05)*(ov<0);c=c*(1-.38*edge)[...,None];c=c*(1-lg[...,None])+np.array([.016,.018,.026])*lg[...,None]
    Image.fromarray((np.clip(c,0,1)**(1/2.2)*255).astype('uint8')).transpose(1).save(fa)
    Image.fromarray((np.clip(np.stack([lg,ovm*(1-lg),hole],-1),0,1)*255).astype('uint8')).transpose(1).save(fc)
    return fb,fc,fa
def soletex(W=8192,H=640,left=False):
    q_='L' if left else '';f1,f2=f'{TEX}/sole_h{q_}.png',f'{TEX}/sole_c{q_}.png'            # the left shoe is a mirrored build, so its lettering is pre-flipped to read correctly
    if os.path.exists(f1) and os.path.exists(f2):return f1,f2
    from scipy.ndimage import gaussian_filter as gf
    from PIL import ImageFont
    nz=lambda s,k:(lambda q:q/q.std())(gf(np.random.default_rng(k).standard_normal((H,W)).astype('f'),(s*1.6,s),mode='wrap'))
    cell=np.clip(nz(1.5,1),-2,2)*.5+np.clip(nz(3.2,2),-2,2)*.6                    # EVA bead skin
    h=.55+.085*cell+.03*nz(30,3);c=np.ones((H,W),'f')
    im=Image.new('L',(W,H),0);d=ImageDraw.Draw(im)
    # u runs toe(0) -> medial -> heel(.5) -> lateral -> toe ; 100 px/cm along, ~128 px/cm up the wall
    ft=lambda s:ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf',s)
    for uc in(.605,.395):
        t=Image.new('L',(900,220),0);q=ImageDraw.Draw(t);q.text((450,120),'VAYU',font=ft(118),fill=255,anchor='mm');im.paste(t.transpose(Image.FLIP_LEFT_RIGHT) if left else t,(int(uc*W)-450,int(H*.41)))
    m=gf(np.asarray(im,'f')/255,1.);h=h*(1-m)+m*.12
    s=np.linspace(1,0,H)[:,None];h-=.35*np.exp(-((s-.200)/.004)**2)               # mould parting line
    sp=(gf(np.random.default_rng(9).random((H,W)).astype('f'),1.1)>.655)*1.        # recycled-foam flecks
    rgb=np.array([.81,.795,.755],'f')*(1+.02*nz(50,5)+.035*np.clip(cell,-1,1))[...,None];rgb=rgb*(1-sp[...,None]*.85)+np.array([.78,.25,.07])*sp[...,None]*.85;rgb=rgb*(1-m[...,None])+np.array([.80,.13,.02])*m[...,None]
    grime=np.clip(.10*(1-s*3.2)+.03*nz(16,7)*(1-s),0,.25)[...,None];rgb=rgb*(1-grime)+np.array([.42,.37,.31])*grime
    Image.fromarray((np.clip(h,0,1)*65535).astype('uint16')).save(f1);Image.fromarray((np.clip(rgb,0,1)**(1/2.2)*255).astype('uint8')).save(f2);return f1,f2
# ---------- materials
def M(name): 
    m=bpy.data.materials.new(name);m.use_nodes=True;return m,m.node_tree.nodes,m.node_tree.links,m.node_tree.nodes['Principled BSDF']
def simple(name,col,rough=.5,bump=0,scale=20,sss=0,sheen=0,spec=.5,coat=0):
    m,N,L,b=M(name);b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough
    b.inputs['Specular IOR Level'].default_value=spec;b.inputs['Coat Weight'].default_value=coat;b.inputs['Sheen Weight'].default_value=sheen
    if sss: b.inputs['Subsurface Weight'].default_value=sss;b.inputs['Subsurface Radius'].default_value=(.5,.4,.3);b.inputs['Subsurface Scale'].default_value=.6
    if bump:
        tc=N.new('ShaderNodeTexCoord');n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=3
        L.new(tc.outputs['Object'],n.inputs['Vector']);B=N.new('ShaderNodeBump');B.inputs['Strength'].default_value=bump;B.inputs['Distance'].default_value=.03
        L.new(n.outputs[0],B.inputs['Height']);L.new(B.outputs[0],b.inputs['Normal'])
    return m
ORANGE=(.86,.115,.012)
class E_:
    """tiny expression -> Math node compiler"""
    def __init__(s,N,L,o):s.N,s.L,s.o=N,L,o
    def op(s,k,*q):
        n=s.N.new('ShaderNodeMath');n.operation=k
        for i,a in enumerate((s,)+q):
            if isinstance(a,E_):s.L.new(a.o,n.inputs[i])
            else:n.inputs[i].default_value=a
        return E_(s.N,s.L,n.outputs[0])
    __add__=__radd__=lambda s,b:s.op('ADD',b)
    __sub__=lambda s,b:s.op('SUBTRACT',b)
    __mul__=__rmul__=lambda s,b:s.op('MULTIPLY',b)
    __neg__=lambda s:s*-1.
    def step(s,a,b):
        t=((s-a)*(1/(b-a))).op('MAXIMUM',0.).op('MINIMUM',1.);return t*t*(t*-2.+3.)
def restxyz(N,L):
    a=N.new('ShaderNodeAttribute');a.attribute_name='rest';p=N.new('ShaderNodeSeparateXYZ');L.new(a.outputs['Vector'],p.inputs[0]);return a.outputs['Vector'],[E_(N,L,o) for o in p.outputs]
def noise_(N,L,v,sc,det=3,stretch=None):
    if stretch:
        m=N.new('ShaderNodeMapping');m.inputs['Scale'].default_value=stretch;L.new(v,m.inputs[0]);v=m.outputs[0]
    n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=sc;n.inputs['Detail'].default_value=det;L.new(v,n.inputs['Vector']);return E_(N,L,n.outputs[0])
def skinmat():
    """layered skin: melanin mottling, freckles, blood at joints, veins, muscle shading, pores + skin lines, uneven sweat sheen, subsurface scattering"""
    m,N,L,b=M('skin');v,_=restxyz(N,L);a=N.new('ShaderNodeAttribute');a.attribute_name='tone';sp=N.new('ShaderNodeSeparateColor');L.new(a.outputs['Color'],sp.inputs[0]);vein,red,cav=[E_(N,L,o) for o in sp.outputs];scalp=E_(N,L,a.outputs['Alpha'])
    big=noise_(N,L,v,.09,4);mid=noise_(N,L,v,.55,5);fine=noise_(N,L,v,3.2,4)
    def mix(k,A,B,mode='MIX'):
        n=N.new('ShaderNodeMix');n.data_type='RGBA';n.blend_type=mode
        for i,q in((0,k),(6,A),(7,B)):
            if isinstance(q,E_):L.new(q.o,n.inputs[i])
            elif isinstance(q,(tuple,float,int)):n.inputs[i].default_value=(*q,1) if isinstance(q,tuple) else q
            else:L.new(q,n.inputs[i])
        return n.outputs[2]
    col=mix((big*.55+mid*.45).step(.36,.64),(.235,.108,.062),(.385,.200,.122));col=mix(fine.step(.45,.75)*.35,col,(.29,.125,.075))
    fr=N.new('ShaderNodeTexVoronoi');fr.inputs['Scale'].default_value=1.05;L.new(v,fr.inputs[0]);fd=E_(N,L,fr.outputs['Distance']);fs=N.new('ShaderNodeSeparateColor');L.new(fr.outputs['Color'],fs.inputs[0]);fk=(fd.step(.10,.045))*E_(N,L,fs.outputs[0]).step(.62,.70);col=mix(fk*.55,col,(.12,.050,.028))     # freckles and small moles
    ridge=(noise_(N,L,v,.17,1,(1,1,.42))-.5).op('ABSOLUTE');vn=ridge.step(.022,.004)*vein*noise_(N,L,v,.10,1).step(.42,.58)
    col=mix(vn*.22,col,(.17,.115,.105));col=mix(red*.32,col,(.40,.135,.085));col=mix(cav.step(.5,.18)*.45,col,(.17,.066,.038));col=mix(cav.step(.52,.85)*.22,col,(.46,.26,.17));col=mix(scalp*.8,col,(.035,.022,.017));L.new(col,b.inputs['Base Color'])
    vo=N.new('ShaderNodeTexVoronoi');vo.feature='DISTANCE_TO_EDGE';vo.inputs['Scale'].default_value=8.5;L.new(v,vo.inputs[0]);lines=E_(N,L,vo.outputs[0]).op('MINIMUM',.16);po=N.new('ShaderNodeTexVoronoi');po.inputs['Scale'].default_value=4.2;L.new(v,po.inputs[0]);pore=E_(N,L,po.outputs['Distance']).step(.24,.05)
    B=N.new('ShaderNodeBump');B.inputs['Strength'].default_value=.6;B.inputs['Distance'].default_value=1.;L.new((lines*.026+pore*-.010+fine*.030+mid*.06+vn*.085).o,B.inputs['Height']);L.new(B.outputs[0],b.inputs['Normal'])
    sweat=noise_(N,L,v,.13,5).step(.42,.62);L.new((fine*.14+.49+sweat*-.11).o,b.inputs['Roughness']);L.new((sweat*.05).o,b.inputs['Coat Weight']);b.inputs['Coat Roughness'].default_value=.22
    b.inputs['Subsurface Weight'].default_value=.24;b.inputs['Subsurface Radius'].default_value=(1.,.34,.16);b.inputs['Subsurface Scale'].default_value=.5;b.inputs['Specular IOR Level'].default_value=.42;return m
def singletmat():
    m,N,L,b=M('singlet');v,(x,y,z)=restxyz(N,L);ay=y.op('ABSOLUTE')
    arm=(z.step(41,57)*-13.+24.)-ay                                                   # racer-back armhole
    ny=y*(1/7.6);nz=(z-72.)*(1/9.);fr=x.step(2,9)*.45;nz=nz*(fr*-1.+1.);neck=((ny*ny+nz*nz).op('SQRT')-1.)*7.   # neckline, deeper at the front
    d=arm.op('MINIMUM',neck).op('MINIMUM',z-9.);L.new(d.step(-.03,.03).o,b.inputs['Alpha'])
    band=d.step(.75,.8);mx=N.new('ShaderNodeMix');mx.data_type='RGBA';L.new(band.o,mx.inputs[0]);mx.inputs[6].default_value=(*ORANGE,1);mx.inputs[7].default_value=(.70,.68,.64,1);L.new(mx.outputs[2],b.inputs['Base Color'])
    b.inputs['Roughness'].default_value=.68;b.inputs['Sheen Weight'].default_value=.12;b.inputs['Specular IOR Level'].default_value=.35
    mesh=((x+y)*9.).op('SINE')*(z*9.).op('SINE');wr=noise_(N,L,v,.16,4,(1,1,.55))
    B=N.new('ShaderNodeBump');B.inputs['Strength'].default_value=.55;B.inputs['Distance'].default_value=1.;L.new((wr*1.5+mesh*.02+d.step(.6,.95)*-.12).o,B.inputs['Height']);L.new(B.outputs[0],b.inputs['Normal']);return m
def buzzmat():
    m,N,L,b=M('buzz');v,(x,y,z)=restxyz(N,L);g=noise_(N,L,v,9,2);d=z-79.-(x-3.).op('MAXIMUM',0.);ay=y.op('ABSOLUTE');d=d.op('MINIMUM',(ay*-1.+7.3)*2.+z.step(86,89)*20.)
    L.new((d*.6+(g-.5)*2.6).step(-.2,.5).o,b.inputs['Alpha']);mx=N.new('ShaderNodeMix');mx.data_type='RGBA';L.new(g.step(.3,.7).o,mx.inputs[0]);mx.inputs[6].default_value=(.008,.006,.005,1);mx.inputs[7].default_value=(.05,.034,.026,1);L.new(mx.outputs[2],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.75;b.inputs['Specular IOR Level'].default_value=.12
    B=N.new('ShaderNodeBump');B.inputs['Strength'].default_value=.9;B.inputs['Distance'].default_value=.12;L.new(g.o,B.inputs['Height']);L.new(B.outputs[0],b.inputs['Normal']);return m
def mats():
    fb,fc,fa=textures()
    def I(N,f,cs):
        t=N.new('ShaderNodeTexImage');t.image=bpy.data.images.load(f,check_existing=True);t.image.colorspace_settings.name=cs;return t
    def bumpn(N,L,b,src,dist,st=1.,extra=None):
        B=N.new('ShaderNodeBump');B.inputs['Strength'].default_value=st;B.inputs['Distance'].default_value=dist;L.new(src,B.inputs['Height'])
        if extra:L.new(extra.outputs[0],B.inputs['Normal'])
        L.new(B.outputs[0],b.inputs['Normal']);return B
    m,N,L,b=M('knit');tb=I(N,fb,'Non-Color');tm=I(N,fc,'Non-Color');ta=I(N,fa,'sRGB');s=N.new('ShaderNodeSeparateColor');L.new(tm.outputs[0],s.inputs[0]);L.new(ta.outputs[0],b.inputs['Base Color'])
    r1=N.new('ShaderNodeMix');r1.inputs[2].default_value=.88;r1.inputs[3].default_value=.52;L.new(s.outputs[1],r1.inputs[0]);r2=N.new('ShaderNodeMix');r2.inputs[3].default_value=.40;L.new(r1.outputs[0],r2.inputs[2]);L.new(s.outputs[0],r2.inputs[0]);L.new(r2.outputs[0],b.inputs['Roughness'])
    sh=N.new('ShaderNodeMapRange');sh.inputs[3].default_value=.55;sh.inputs[4].default_value=0;L.new(s.outputs[1],sh.inputs[0]);L.new(sh.outputs[0],b.inputs['Sheen Weight']);b.inputs['Sheen Roughness'].default_value=.35
    bumpn(N,L,b,tb.outputs[0],.085)
    # braided flat lace
    lace,N,L,b=M('lace');n=128;yy,xx=np.mgrid[0:n,0:n]/n;p=lambda t:np.sqrt(np.clip(1-((t%1-.5)*2.15)**2,0,1))
    q1=p((xx+yy)*2);q2=p((xx-yy)*2);w_=(np.sin(2*np.pi*(xx*2))*np.sin(2*np.pi*(yy*2))>0);br=np.where(w_,np.maximum(q1,.62*q2),np.maximum(q2,.62*q1));bi=bpy.data.images.new('braid',n,n);bi.colorspace_settings.name='Non-Color';bi.pixels.foreach_set(np.repeat(br[...,None],4,2).astype('f').ravel());bi.update()
    t=N.new('ShaderNodeTexImage');t.image=bi;tc=N.new('ShaderNodeTexCoord');L.new(tc.outputs['UV'],t.inputs[0]);mr=N.new('ShaderNodeMix');mr.data_type='RGBA';mr.inputs[6].default_value=(.42,.36,.30,1);mr.inputs[7].default_value=(.88,.86,.82,1);L.new(t.outputs[0],mr.inputs[0]);L.new(mr.outputs[2],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.8;b.inputs['Sheen Weight'].default_value=.6;bumpn(N,L,b,t.outputs[0],.045)
    met=simple('eyelet',(.035,.036,.042),.28,.1,50);met.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=.85
    f1,f2=soletex();foam,N,L,b=M('foam');t1=I(N,f1,'Non-Color');t2=I(N,f2,'sRGB');L.new(t2.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.56;b.inputs['Specular IOR Level'].default_value=.4;b.inputs['Subsurface Weight'].default_value=.12;b.inputs['Subsurface Radius'].default_value=(.5,.42,.32);b.inputs['Subsurface Scale'].default_value=.4;bumpn(N,L,b,t1.outputs[0],.05)
    rub=simple('rubber',ORANGE,.46,.55,34);blk=simple('blackrub',(.02,.02,.023),.5,.25,40);lin=simple('lining',(.10,.10,.11),.9,.5,15,sheen=.3)
    N,L,b=rub.node_tree.nodes,rub.node_tree.links,rub.node_tree.nodes['Principled BSDF'];A=N.new('ShaderNodeAttribute');A.attribute_name='lug'
    r=N.new('ShaderNodeMapRange');r.inputs[1].default_value=.45;r.inputs[2].default_value=.6;L.new(A.outputs['Fac'],r.inputs[0])
    x=N.new('ShaderNodeMix');x.data_type='RGBA';x.inputs[6].default_value=(*ORANGE,1);x.inputs[7].default_value=(.015,.015,.018,1);L.new(r.outputs[0],x.inputs[0]);L.new(x.outputs[2],b.inputs['Base Color'])
    # ribbed sock
    k,N,L,b=M('sock');b.inputs['Base Color'].default_value=(.82,.81,.79,1);b.inputs['Roughness'].default_value=.95;b.inputs['Sheen Weight'].default_value=.5
    uv=N.new('ShaderNodeTexCoord');mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1,1,1);L.new(uv.outputs['UV'],mp.inputs[0])
    w=N.new('ShaderNodeTexWave');w.inputs['Scale'].default_value=17;L.new(mp.outputs[0],w.inputs[0])
    w2=N.new('ShaderNodeTexWave');w2.bands_direction='Y';w2.inputs['Scale'].default_value=95;L.new(mp.outputs[0],w2.inputs[0])
    ad=N.new('ShaderNodeMath');ad.operation='MULTIPLY_ADD';ad.inputs[1].default_value=.55;L.new(w2.outputs[1],ad.inputs[0]);L.new(w.outputs[1],ad.inputs[2])
    B=N.new('ShaderNodeBump');B.inputs['Strength'].default_value=.95;B.inputs['Distance'].default_value=.10;L.new(ad.outputs[0],B.inputs['Height']);L.new(B.outputs[0],b.inputs['Normal'])
    skin=skinmat()
    cloth,N,L,b=M('cloth');b.inputs['Base Color'].default_value=(.028,.034,.058,1);b.inputs['Roughness'].default_value=.62;b.inputs['Sheen Weight'].default_value=.12;at=N.new('ShaderNodeAttribute');at.attribute_name='rest'
    mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1,1,.42);L.new(at.outputs['Vector'],mp.inputs[0]);n3=N.new('ShaderNodeTexNoise');n3.inputs['Scale'].default_value=.42;n3.inputs['Detail'].default_value=3;n3.inputs['Distortion'].default_value=.15;L.new(mp.outputs[0],n3.inputs[0]);wv=N.new('ShaderNodeTexVoronoi');wv.inputs['Scale'].default_value=9;L.new(at.outputs['Vector'],wv.inputs[0])
    b2=N.new('ShaderNodeBump');b2.inputs['Distance'].default_value=.03;b2.inputs['Strength'].default_value=.4;L.new(wv.outputs[0],b2.inputs['Height']);bumpn(N,L,b,n3.outputs[0],1.5,.55,b2)
    singlet,buzz=singletmat(),buzzmat();foamL=foam.copy();foamL.name='foamL'
    for n_ in list(foamL.node_tree.nodes):
        if n_.type=='TEX_IMAGE':
            for a_,b_ in zip(soletex(),soletex(left=True)):
                if os.path.basename(bpy.path.abspath(n_.image.filepath))==os.path.basename(a_):n_.image=I(foamL.node_tree.nodes,b_,n_.image.colorspace_settings.name).image;break
    return dict(singlet=singlet,buzz=buzz,cloth=cloth,lace=lace,met=met,knit=m,foam=foam,foamL=foamL,rub=rub,blk=blk,lin=lin,sock=k,skin=skin)
PROFILE=None;SOCKS={}
# ---------- deformations
def bend(P,deg,x0=18.5,w=5.):
    """toe-off flex: everything ahead of the ball rotates up relative to the heel"""
    if deg==0: return P
    a=np.radians(deg);Q=P.copy();x=P[...,0];z=P[...,2]-1.0;t=np.clip((x-(x0-w/2))/w,0,1);ang=a*t
    R=w/a;xs=x0-w/2
    cx=np.where(t<1,xs+(R-z)*np.sin(ang),xs+(R-z)*np.sin(a)+(x-xs-w)*np.cos(a));cz=np.where(t<1,R-(R-z)*np.cos(ang),R-(R-z)*np.cos(a)+(x-xs-w)*np.sin(a))
    f=x>xs;Q[...,0]=np.where(f,cx,x);Q[...,2]=np.where(f,cz+1.0,P[...,2]);return Q
def squash(P,k=.16):
    Q=P.copy();z=P[...,2];Q[...,2]=np.where(z<4,z*(1-k),z-4*k);b=np.exp(-((z-2)/1.6)**2)*.09;Q[...,1]=P[...,1]*(1+b);return Q
def build(M_,leg=True,name='shoe'):
    root=bpy.data.objects.new(name,None);bpy.context.collection.objects.link(root);obs=[]
    # upper + rolled collar + lining
    nu=960;nv0=360;u=np.arange(nu)/nu;v=np.linspace(0,1,nv0);UU,VV=np.meshgrid(u,v);S=upper(UU,VV)
    du_=np.roll(S,-1,1)-np.roll(S,1,1);dv_=np.gradient(S,axis=0);NN=np.cross(du_,dv_);NN/=np.linalg.norm(NN,axis=-1,keepdims=True)+1e-9;NN*=np.sign((NN*(S-np.array([13,0,4.5]))).sum(-1).mean())
    hl,rd,ey,sr,tg=fields(UU,VV,S);S0=S.copy();ramp=lambda f,w=.05:sm(-w,w*.6,f)
    th=np.maximum.reduce([.13*ramp(hl),.10*ramp(rd),.12*ramp(ey),.09*ramp(sr)])+.20*g(VV-.935,.04)-.07*ramp(tg,.12)
    # soft wrinkles where the vamp flexes
    th+=.035*np.sin(S[...,0]*3.1+1.3*np.sin(S[...,1]*1.1))*g(S[...,0]-19.8,1.7)*sm(.2,.4,VV)*(1-sm(.6,.75,VV))
    S=S+NN*th[...,None]
    top=S[-1];c=top.mean(0);d=(c-top)*[1,1,0];d/=np.linalg.norm(d,axis=1)[:,None]
    ex=[top+d*.16*(1-np.cos(a))*1.+np.array([0,0,1])*.16*np.sin(a) for a in np.linspace(.3,np.pi,8)]
    inn=[ex[-1]+(S0[int((nv0-1)*(1-q))]-top)*[1,1,1]*1.0+d*.05-np.array([0,0,0]) for q in np.linspace(.03,.55,18)]
    inn=[i+d*.12 for i in inn]
    S2=np.concatenate([S,np.array(ex),np.array(inn)]);mi=np.r_[np.zeros(nv0-1+8),np.ones(len(S2)-nv0-7)].astype(int)
    vc=np.r_[v,np.linspace(1,.97,8),np.linspace(.96,.9,18)]
    obs.append((gridmesh(name+'_upper',S2,[M_['knit'],M_['lin']],mi,vcoord=vc),S2))
    # laces: straight bars over a hidden cross, dark metal eyelets
    top=UU*0+np.cos(2*np.pi*UU)
    def surf(yq,vq):
        j=np.clip(vq*(nv0-1),0,nv0-1.001);j0=int(j);w=j-j0;o=[]
        for jj in(j0,j0+1):
            k=np.where(top[jj]>.25)[0];k=k[np.argsort(S[jj,k,1])];o.append([np.interp(yq,S[jj,k,1],A_[jj,k,c]) for A_ in(S,NN) for c in range(3)])
        q=np.array(o[0])*(1-w)+np.array(o[1])*w;return q[:3],q[3:]/np.linalg.norm(q[3:])
    vs=np.linspace(.455,.825,7);bars=[]
    def cord(pts,nrm,w=.29,t_=.085):
        T=np.gradient(pts,axis=0);T/=np.linalg.norm(T,axis=1)[:,None];Bn=np.cross(T,nrm);Bn/=np.linalg.norm(Bn,axis=1)[:,None];Nn=np.cross(Bn,T);aa=np.linspace(0,2*np.pi,20,endpoint=False);ca,sa=np.cos(aa),np.sin(aa);ce=np.sign(ca)*np.abs(ca)**.55;se=np.sign(sa)*np.abs(sa)**.75
        return pts[:,None]+Bn[:,None]*(w*ce)[None,:,None]+Nn[:,None]*(t_*se)[None,:,None],np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
    def lace(ya,va,yb,vb,lift,nseg=34):
        P_,N_=[],[]
        for q in np.linspace(0,1,nseg):
            p_,n_=surf(ya+(yb-ya)*q,va+(vb-va)*q);e=np.sin(np.pi*q);P_.append(p_+n_*(-.16+(.30+lift)*min(1,e*3.2)+.10*e));N_.append(n_)
        X,Ls=cord(np.array(P_),np.array(N_));o=gridmesh(name+'_lace',X,[M_['lace']],vcoord=Ls/.62)
        uvd=o.data.uv_layers[0].data;q=np.empty(len(uvd)*2,'f');uvd.foreach_get('uv',q);q[0::2]*=2;uvd.foreach_set('uv',q);obs.append((o,X))
    for i,vq in enumerate(vs):
        yw=1.56+.10*(1-i/6)
        if i<6:lace(-yw,vq,yw,vs[i+1],-.10);lace(yw,vq,-yw,vs[i+1],-.03)
        lace(-yw,vq,yw,vq,.09)
        for sg in(-1,1):
            p_,n_=surf(sg*yw,vq);t1=np.cross(n_,[0,1.,0]);t1/=np.linalg.norm(t1);t2=np.cross(n_,t1);a1=np.linspace(0,2*np.pi,26,endpoint=False);b1=np.linspace(0,2*np.pi,11)
            E_=np.array([[p_+(t1*np.cos(q)+t2*np.sin(q))*(.235+.055*np.cos(w))+n_*(.02+.055*np.sin(w)) for q in a1] for w in b1]);obs.append((gridmesh(name+'_eye',E_,[M_['met']]),E_))
    # insole
    p,n=outline(u);ks=np.linspace(1,.02,12);ax=np.stack([np.clip(p[:,0],3.5,24.5),np.zeros(nu)+.0],-1)
    q=p-n*.5;T=np.array([np.c_[ax+(q-ax)*k,ztop(p[:,0])*0+ztop((ax+(q-ax)*k)[:,0])+.1] for k in ks]);obs.append((gridmesh(name+'_insole',T,[M_['lin']]),T))
    # midsole
    nu=720;u=np.arange(nu)/nu;p,n=outline(u);x=p[:,0];arc=u*PER
    ns=70;ss=np.linspace(0,1,ns);R=[]
    zb,zt=zbot(x),ztop(x)
    heel=sm(9,0,x)
    ph=arc/2.62;gr=np.abs(((ph)%1)-.5)*2     # pods
    ch=sm(.80,.97,gr)
    for s in ss:
        prof=np.interp(s,[0,.05,.14,.32,.5,.68,.85,.95,1],[-.25,.12,.38,.62,.52,.38,.30,.2,.02])
        o=prof+heel*.55*np.sin(np.pi*np.clip(s*1.1,0,1))**1.5
        wave=.60+.09*np.sin(2*np.pi*(x/19+.15))
        o=o-.30*g(s-wave,.035)-.16*g(s-wave-.14,.022)
        o=o-ch*.75*sm(.50,.18,s)
        z=zb+(zt-zb)*s+ch*.55*sm(.35,0,s)
        R.append(np.c_[p+n*o[:,None],z])
    side=np.array(R)
    # bottom with lugs
    kb=np.linspace(.985,.02,64);ax=np.stack([np.clip(x,4,24),np.where(x>14,-.1,-.15)],-1);B=[];LG=[]
    pb=p-n*.25
    for k in kb:
        q=ax+(pb-ax)*k;X,Y=q[:,0],q[:,1]
        l=sm(.62,.86,np.abs((((X+np.abs(Y)*.55)/2.3)%1)-.5)*2)
        l=np.maximum(l,sm(.55,.25,np.abs(Y+.12*np.sin(X*.4))))*sm(1.,.93,k)
        LG.append(l);B.append(np.c_[q,zbot(X)+ch*.55*sm(.75,1,k)+l*.42+0*X])
    inr=[np.c_[p-n*o,zt-d] for o,d in((.12,.02),(.3,.12),(.6,.5))]
    S=np.concatenate([np.array(B)[::-1],side,np.array(inr)]);nb=len(B)
    mi=np.r_[np.where(np.arange(nb)<nb-1,1,1),np.where(ss<.17,1,0),np.zeros(3)][:len(S)-1].astype(int)
    vc=np.r_[np.zeros(nb),ss,np.ones(3)];o=gridmesh(name+'_sole',S,[M_['foamL' if name=='B' else 'foam'],M_['rub'],M_['blk']],mi,vcoord=vc)
    at=o.data.attributes.new('lug','FLOAT','POINT');at.data.foreach_set('value',np.concatenate([np.array(LG)[::-1].ravel(),np.zeros((len(S)-nb)*nu)]).astype('f'))
    obs.append((o,S))
    # pull tab
    t=np.linspace(0,1,40);loop=np.stack([-.35-1.15*np.sin(np.pi*t)**.8,0*t,8.9+4.3*t],-1)+np.array([1.15,0,0])
    a=np.linspace(0,2*np.pi,24,endpoint=False);tn=np.gradient(loop,axis=0);tn/=np.linalg.norm(tn,axis=1)[:,None];nn=np.stack([-tn[:,2],0*t,tn[:,0]],-1)
    T=loop[:,None]+nn[:,None]*(.09*np.sign(np.sin(a))*np.abs(np.sin(a))**.5)[None,:,None]+np.array([0,1,0])*(.62*np.sign(np.cos(a))*np.abs(np.cos(a))**.4)[None,:,None]
    obs.append((gridmesh(name+'_tab',T,[M_['rub']]),T))
    def key(o,V0,fs):
        o.shape_key_add(name='Basis')
        for nme,f in fs: k=o.shape_key_add(name=nme,from_mix=False);k.data.foreach_set('co',f(V0).reshape(-1).astype('f'));k.slider_max=2;k.value=0
    for o,V0 in obs: o.parent=root;key(o,V0,[('flex',lambda P:bend(P,32)),('squash',squash)])
    if leg:
        nu=160;a=np.arange(nu)/nu*2*np.pi
        pq,pr_=PROFILE if PROFILE is not None else (np.array([0,20.]),np.array([[4.]*nu]*2))
        def sock(ang):
            h=np.linspace(-4,17,110);piv=np.array([6.6,0,10.0]);th=np.radians(ang);R=[]
            for q in h:
                t=sm(-1.5,5.5,q);an=th*t;qs=np.linspace(0,q,30);an_s=th*sm(-1.5,5.5,qs);C=piv+np.array([np.trapezoid(np.sin(an_s),qs),0,np.trapezoid(np.cos(an_s),qs)])
                rx=np.interp(q,[-4,-1,2,6],[5.3,5.0,4.3,3.9]);ry=np.interp(q,[-4,-1,2,6],[2.6,2.75,3.1,3.0]);r=1/np.sqrt((np.cos(a)/rx)**2+(np.sin(a)/ry)**2)
                rl=np.array([np.interp(q-2,pq,pr_[:,i]) for i in range(nu)])+.24;k=sm(4.2,8,q);r=r*(1-k)+rl*k
                wr=(.13*np.sin(q*2.3+1.6*np.cos(a)+.8*np.sin(2*a))+.07*np.sin(q*4.1-2*np.sin(a)))*g(q-3.6,3.2)*(1+abs(ang)/22);r=r+wr+.07*sm(14.1,14.25,q)-.30*sm(16.7,17,q)
                ex=np.array([np.cos(an),0,-np.sin(an)]);R.append(C+ex*(r*np.cos(a))[:,None]+np.array([0,1,0])*(r*np.sin(a))[:,None])
            return np.array(R)
        V0=sock(0);o=gridmesh(name+'_sock',V0,[M_['sock']]);SOCKS[root.name]=(sock,o,[])
    return root
def pose(root,flex=0,squash_=0,ankle=0,frame=None):
    root['an']=ankle*30
    for o in root.children:
        ks=o.data.shape_keys.key_blocks
        for n,v in(('flex',flex),('squash',squash_),('fwd',max(0,ankle/30)),('back',max(0,-ankle/30))):
            if n in ks:
                ks[n].slider_min=-1;ks[n].value=v
                if frame is not None: ks[n].keyframe_insert('value',frame=frame)

def fuzz(M_,root,n=70000,seed=1):
    """microscopic loose fibres on the knit, only for the slow product shots"""
    r=np.random.default_rng(seed);u=r.random(n);v=r.uniform(.12,.985,n);P=upper(u,v);e=1e-3;a=upper(u+e,v)-P;b=upper(u,np.clip(v+e,0,1))-upper(u,np.clip(v-e,0,1));N=np.cross(a,b);N/=np.linalg.norm(N,axis=1)[:,None]+1e-9;N*=np.sign((N*(P-np.array([13,0,4.5]))).sum(1).mean())
    f=fields(u,v,P);k=np.maximum.reduce(f[:4])<-.02;P,N=P[k],N[k];n=len(P);t=r.normal(size=(n,3));L=r.gamma(3.,.018,n)[:,None]
    q=np.stack([P-N*.01,P+N*L*.45+t*L*.22,P+N*L*.75+t*L*.55+r.normal(size=(n,3))*L*.2,P+N*L*.7+t*L*.9],1)
    c=bpy.data.hair_curves.new('fuzz');c.add_curves([4]*n);c.attributes['position'].data.foreach_set('vector',q.reshape(-1).astype('f'));ra=c.attributes.get('radius') or c.attributes.new('radius','FLOAT','POINT');ra.data.foreach_set('value',np.tile([.0021,.0018,.0014,.0006],n).astype('f'))
    m,Nn,Ln,b=M('fuzz');b.inputs['Base Color'].default_value=(.86,.80,.73,1);b.inputs['Roughness'].default_value=.7;c.materials.append(m);o=bpy.data.objects.new('fuzz',c);bpy.context.collection.objects.link(o);o.parent=root;return o

def leghair(run,k='R',n=3400,seed=4):
    """fine hairs on the shin/calf in the rigid shin frame"""
    r=np.random.default_rng(seed);h,kn,an=run.J[k];p=run.surface(k,14.5,35,int(n*1.1),seed);n=len(p)
    ax=(kn-an)/np.linalg.norm(kn-an);c=an+ax*((p-an)@ax)[:,None];N=p-c;N/=np.linalg.norm(N,axis=1)[:,None];p=p-N*.12;D=N*.42-ax*.85+r.normal(size=(n,3))*.22;L=r.uniform(.35,.95,n)[:,None]
    q=np.stack([p,p+D*L*.4+N*L*.05,p+D*L*.75-ax*L*.08,p+D*L-ax*L*.22],1)-an
    c=bpy.data.hair_curves.new('lh');c.add_curves([4]*n);c.attributes['position'].data.foreach_set('vector',q.reshape(-1).astype('f'));ra=c.attributes.get('radius') or c.attributes.new('radius','FLOAT','POINT');ra.data.foreach_set('value',np.tile([.0042,.0036,.0026,.0008],n).astype('f'))
    m,Nn,Ln,b=M('lh');b.inputs['Base Color'].default_value=(.05,.028,.017,1);b.inputs['Roughness'].default_value=.45;c.materials.append(m);o=bpy.data.objects.new('lh',c);bpy.context.collection.objects.link(o);return o
