"""Santa's CRM, realistic cut. Everything is modelled here; 1 unit = 10 cm.
usage: python scene.py OUTDIR WxH SAMPLES frame[,frame] | start:end:step"""
import bpy, math, random, sys, os
import numpy as np
from mathutils import Vector, Matrix, Euler
out,res,spp,fr=sys.argv[1:5]; HERE=os.path.dirname(os.path.abspath(__file__)); FPS=60
random.seed(4); U=random.uniform
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; col=sc.collection
def link(o): col.objects.link(o); return o
def mesh(n,v,f,m=None,smooth=False,uv=None):
    me=bpy.data.meshes.new(n); me.from_pydata(v,[],f); me.update()
    if uv:
        l=me.uv_layers.new()
        for p in me.polygons:
            for li in p.loop_indices: l.data[li].uv=uv[me.loops[li].vertex_index]
    if m: me.materials.append(m)
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    return me
def ob(me,loc=(0,0,0),rot=(0,0,0),s=1): 
    o=link(bpy.data.objects.new(me.name,me)); o.location=loc; o.rotation_euler=rot; o.scale=(s,)*3 if not hasattr(s,'__len__') else s; return o
def bevel(o,w,seg=3): b=o.modifiers.new('b','BEVEL'); b.width=w; b.segments=seg; return o
# ---------- materials
def mat(n,c=(.8,.8,.8),rough=.5,**k):
    m=bpy.data.materials.new(n); m.use_nodes=True; p=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value=(*c,1); p.inputs['Roughness'].default_value=rough
    for a,v in k.items():
        i=p.inputs[a.replace('_',' ')]; i.default_value=(*v,1) if hasattr(v,'__len__') and len(v)==3 and i.type=='RGBA' else v
    return m,m.node_tree,p
def noise_bump(nt,p,scale,strength,dist=.02,stretch=(1,1,1),detail=6):
    tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=stretch
    no=nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=scale; no.inputs['Detail'].default_value=detail
    b=nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value=strength; b.inputs['Distance'].default_value=dist
    nt.links.new(tc.outputs['Object'],mp.inputs[0]); nt.links.new(mp.outputs[0],no.inputs['Vector']); nt.links.new(no.outputs[0],b.inputs['Height']); nt.links.new(b.outputs[0],p.inputs['Normal']); return no
def nd(nt,kind,**k):
    x=nt.nodes.new('ShaderNode'+kind)
    for a,v in k.items():
        if hasattr(x,a): setattr(x,a,v)
        else: x.inputs[a].default_value=v
    return x
def noise(nt,stretch,scale=1,detail=8,src=None,**k):
    m=nd(nt,'VectorMath',operation='MULTIPLY'); m.inputs[1].default_value=stretch
    nt.links.new(src or nd(nt,'TexCoord').outputs['Object'],m.inputs[0]); q=nd(nt,'TexNoise',Scale=scale,Detail=detail,**k); nt.links.new(m.outputs[0],q.inputs['Vector']); return q.outputs[0]
def ramp(nt,x,a,b,lo,hi):
    q=nd(nt,'MapRange',clamp=True); nt.links.new(x,q.inputs[0])
    for i,v in enumerate((a,b,lo,hi)): q.inputs[i+1].default_value=v
    return q.outputs[0]
def times(nt,col,fac):
    q=nd(nt,'VectorMath',operation='SCALE'); nt.links.new(col,q.inputs[0]); nt.links.new(fac,q.inputs['Scale']); return q.outputs[0]
def bumps(nt,p,*hs):
    prev=None
    for h,st,di in hs:
        b=nd(nt,'Bump',Strength=st,Distance=di); nt.links.new(h,b.inputs['Height'])
        if prev: nt.links.new(prev,b.inputs['Normal'])
        prev=b.outputs[0]
    nt.links.new(prev,p.inputs['Normal'])
def crease(nt,scale):
    v=nd(nt,'TexVoronoi',feature='DISTANCE_TO_EDGE',Scale=scale); w=nd(nt,'VectorMath',operation='ADD'); tc=nd(nt,'TexCoord').outputs['Object']
    nt.links.new(tc,w.inputs[0]); nn=nd(nt,'TexNoise',Scale=1.3); nt.links.new(tc,nn.inputs['Vector']); nt.links.new(nn.outputs[1],w.inputs[1]); nt.links.new(w.outputs[0],v.inputs['Vector']); return ramp(nt,v.outputs[0],0,.09,0,1)
def paper(n,img,rough=.75,bs=22,bk=.16):
    m,nt,p=mat(n,rough=rough); t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(f'{HERE}/tex/{img}.png'); t.extension='EXTEND'
    card=img=='card'; fib=noise(nt,(9,42,20),2,10); st=noise(nt,(1,1,1),1.1,6); sp=noise(nt,(1,1,1),38,3)
    c=times(nt,t.outputs[0],ramp(nt,st,.35,.68,1.0,.96 if card else .74)); c=times(nt,c,ramp(nt,sp,.62,.74,1,.97 if card else .80)); c=times(nt,c,ramp(nt,fib,.3,.7,.96,1.03)); nt.links.new(c,p.inputs['Base Color'])
    nt.links.new(ramp(nt,fib,.3,.7,rough-.12,rough+.12),p.inputs['Roughness'])
    hs=[(fib,.10 if card else .30,.012),(noise(nt,(1,1,1),60,4),.06 if card else .16,.01)]
    if not card and img[:3]!='tag': hs.append((crease(nt,.75),.30,.03))
    bumps(nt,p,*hs); return m
def emis(n,c,s):
    m,nt,p=mat(n,(0,0,0)); p.inputs['Emission Color'].default_value=(*c,1); p.inputs['Emission Strength'].default_value=s; m.cycles.emission_sampling='NONE'; return m,p.inputs['Emission Strength']
wood,nt,p=mat('wood',rough=.42)
oi=nt.nodes.new('ShaderNodeObjectInfo'); tc=nt.nodes.new('ShaderNodeTexCoord'); ad=nt.nodes.new('ShaderNodeVectorMath'); mul=nt.nodes.new('ShaderNodeVectorMath'); mul.operation='MULTIPLY'; mul.inputs[1].default_value=(.35,5,5)
sc0=nt.nodes.new('ShaderNodeVectorMath'); sc0.operation='SCALE'; sc0.inputs[0].default_value=(37,51,13); nt.links.new(oi.outputs['Random'],sc0.inputs['Scale'])
nt.links.new(tc.outputs['Object'],mul.inputs[0]); nt.links.new(mul.outputs[0],ad.inputs[0]); nt.links.new(sc0.outputs[0],ad.inputs[1])
n1=nt.nodes.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=1.1; n1.inputs['Detail'].default_value=9; n1.inputs['Distortion'].default_value=1.4; nt.links.new(ad.outputs[0],n1.inputs['Vector'])
cr=nt.nodes.new('ShaderNodeValToRGB'); e=cr.color_ramp.elements; e[0].position=.3; e[0].color=(.045,.018,.008,1); e[1].position=.72; e[1].color=(.27,.125,.052,1); nt.links.new(n1.outputs[0],cr.inputs[0]); nt.links.new(cr.outputs[0],p.inputs['Base Color'])

A=ad.outputs[0]; pore=noise(nt,(2.2,14,14),2.2,8,A); wear=noise(nt,(1,.5,.5),1.4,7,A); scr=noise(nt,(.5,26,26),1.3,3,A,Distortion=.6)
line=ramp(nt,scr,.69,.73,0,1); c=times(nt,cr.outputs[0],ramp(nt,pore,.32,.62,.42,1.22)); c=times(nt,c,ramp(nt,wear,.3,.7,.72,1.25)); c=times(nt,c,ramp(nt,line,0,1,1,1.7)); nt.links.new(c,p.inputs['Base Color'])
nt.links.new(ramp(nt,wear,.3,.72,.20,.58),p.inputs['Roughness']); p.inputs['Coat Weight'].default_value=.25; p.inputs['Coat Roughness'].default_value=.22
bumps(nt,p,(n1.outputs[0],.35,.03),(pore,.38,.014),(line,-.25,.01))
pine,nt,p=mat('pine',(.018,.075,.022),.5,Specular_IOR_Level=.4)
oi=nt.nodes.new('ShaderNodeObjectInfo'); cr=nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color=(.022,.095,.022,1); cr.color_ramp.elements[1].color=(.070,.20,.040,1); nt.links.new(oi.outputs['Random'],cr.inputs[0]); nt.links.new(cr.outputs[0],p.inputs['Base Color'])
bark,_,_=mat('bark',(.06,.03,.015),.9)
gold,_,_=mat('gold',(.85,.55,.2),.22,Metallic=1.0)
satin,nt,_p=mat('satin',(.50,.012,.016),.33,Sheen_Weight=.5,Anisotropic=.5)
nt=satin.node_tree; wv=nd(nt,'TexWave',Scale=26); nt.links.new(nd(nt,'TexCoord').outputs['Object'],wv.inputs['Vector']); bumps(nt,_p,(wv.outputs[1],.10,.006),(noise(nt,(1,1,1),2.4,3),.25,.03))
def wrap(n,c,print_c,scale,r0,rough,metal=1):
    m,nt,p=mat(n,c,rough,Coat_Weight=.3); uv=nd(nt,'TexCoord').outputs['UV']; vo=nd(nt,'TexVoronoi',voronoi_dimensions='2D',Scale=scale,Randomness=.35); nt.links.new(uv,vo.inputs['Vector'])
    d=ramp(nt,vo.outputs[0],r0,r0+.03,1,0); mx=nd(nt,'Mix',data_type='RGBA'); nt.links.new(d,mx.inputs[0]); cs=[q for q in mx.inputs if q.type=='RGBA']; cs[0].default_value=(*c,1); cs[1].default_value=(*print_c,1)
    fib=noise(nt,(1,1,1),30,8); out=[q for q in mx.outputs if q.type=='RGBA'][0]; nt.links.new(times(nt,out,ramp(nt,fib,.3,.7,.80,1.12)),p.inputs['Base Color'])
    if metal: nt.links.new(d,p.inputs['Metallic'])
    bumps(nt,p,(crease(nt,.55),.35,.03),(noise(nt,(1,1,1),1.3,3),.35,.05),(fib,.10,.008)); return m
kraft=wrap('kraft',(.36,.22,.115),(.62,.52,.38),2.3,.13,.72,0); green=wrap('greenpaper',(.010,.095,.035),(.83,.55,.2),2.6,.12,.38); blue=wrap('bluepaper',(.008,.065,.26),(.80,.78,.72),3.2,.10,.38)
wax,_,_=mat('sealwax',(.42,.01,.012),.28,Coat_Weight=.5)
cwax,nt,p=mat('candle',(.85,.74,.55),.45,Subsurface_Weight=.6,Emission_Color=(1,.36,.085)); sx=nd(nt,'SeparateXYZ'); nt.links.new(nd(nt,'TexCoord').outputs['Generated'],sx.inputs[0]); q=nd(nt,'Math',operation='POWER'); q.inputs[1].default_value=2.6; nt.links.new(ramp(nt,sx.outputs[2],.35,1,0,1.0),q.inputs[0]); q2=nd(nt,'Math',operation='MULTIPLY'); q2.inputs[1].default_value=.95; nt.links.new(q.outputs[0],q2.inputs[0]); nt.links.new(q2.outputs[0],p.inputs['Emission Strength']); bumps(nt,p,(noise(nt,(1,1,1),3.5,5),.18,.03)); cwax.cycles.emission_sampling='NONE'
dripm,_,_=mat('drip',(.85,.74,.55),.35,Subsurface_Weight=.6,Emission_Color=(1,.40,.11),Emission_Strength=.62); dripm.cycles.emission_sampling='NONE'
melt,_,_=mat('melt',(.80,.52,.24),.05,Coat_Weight=1.0,Emission_Color=(1,.38,.07),Emission_Strength=.30); melt.cycles.emission_sampling='NONE'
char,_,_=mat('char',(.012,.009,.007),.95); ember,_=emis('ember',(1,.13,.008),.9)
twine,nt,p=mat('twine',(.55,.36,.18),.9); noise_bump(nt,p,60,.8,.02)
ceram,_,_=mat('ceramic',(.75,.70,.62),.18,Coat_Weight=.4)
cocoa,_,_=mat('cocoa',(.09,.035,.015),.25)
mallow,_,_=mat('mallow',(.9,.86,.8),.8)
wall,nt,p=mat('wall',(.030,.035,.045),.9)
def ball(n,c): return mat(n,c,.12,Metallic=.85,Coat_Weight=1.0)[0]
gl,glnt,glp=mat('glit',(.85,.52,.18),.25,Metallic=1.0); bumps(glnt,glp,(noise(glnt,(1,1,1),55,2),1.0,.05))
balls=[ball('bR',(.55,.012,.015)),gl,ball('bN',(.02,.42,.05)),ball('bB',(.01,.16,.72))]
bulb,bulbS=emis('bulb',(1,.55,.2),0); star,starS=emis('star',(1,.62,.25),0); star.node_tree.nodes
for x in star.node_tree.nodes:
    if x.type=='BSDF_PRINCIPLED': x.inputs['Base Color'].default_value=(.8,.5,.18,1); x.inputs['Metallic'].default_value=.9; x.inputs['Roughness'].default_value=.3
def flame_mat(n,strength,edge,stops):
    """glowing gas: see-through at the rim and base, colour and density vary with height (u = 0..1)"""
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); L=nt.links.new
    uv=nd(nt,'SeparateXYZ'); L(nd(nt,'TexCoord').outputs['UV'],uv.inputs[0]); c=nd(nt,'ValToRGB'); e=c.color_ramp.elements
    while len(e)<len(stops): e.new(.5)
    for q,(u,rgb,a) in zip(e,stops): q.position=u; q.color=(*rgb,a)
    L(uv.outputs[1],c.inputs[0]); f=nd(nt,'LayerWeight',Blend=.5); inv=nd(nt,'Math',operation='SUBTRACT'); inv.inputs[0].default_value=1; L(f.outputs['Facing'],inv.inputs[1])
    pw=nd(nt,'Math',operation='POWER'); pw.inputs[1].default_value=edge; L(inv.outputs[0],pw.inputs[0]); al=nd(nt,'Math',operation='MULTIPLY'); L(pw.outputs[0],al.inputs[0]); L(c.outputs[1],al.inputs[1])
    em=nd(nt,'Emission',Strength=strength); L(c.outputs[0],em.inputs[0]); mx=nd(nt,'MixShader'); L(al.outputs[0],mx.inputs[0]); L(nd(nt,'BsdfTransparent').outputs[0],mx.inputs[1]); L(em.outputs[0],mx.inputs[2]); L(mx.outputs[0],nd(nt,'OutputMaterial').inputs[0]); m.cycles.emission_sampling='NONE'; return m
flameO=flame_mat('flameO',2.6,1.5,[(0,(.04,.13,.7),.16),(.10,(.10,.12,.45),.12),(.20,(1,.26,.03),.42),(.38,(1,.40,.07),.78),(.72,(1,.42,.08),.85),(1,(1,.25,.03),.25)])
flameI=flame_mat('flameI',7.5,1.1,[(0,(.4,.2,.1),0),(.12,(1,.36,.06),.06),(.27,(1,.52,.14),.60),(.55,(1,.66,.28),1),(.82,(1,.60,.20),.9),(1,(1,.42,.08),.2)]); bok,_=emis('bokeh',(1,.50,.18),16)
# ---------- primitives
def boxme(n,x,y,z,m): 
    X,Y,Z=x/2,y/2,z/2; v=[(a,b,c) for a in(-X,X) for b in(-Y,Y) for c in(-Z,Z)]
    me=mesh(n,v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m); l=me.uv_layers.new()
    for q in me.polygons:
        ax=max(range(3),key=lambda i:abs(q.normal[i])); k=[i for i in range(3) if i!=ax]
        for li in q.loop_indices: co_=v[me.loops[li].vertex_index]; l.data[li].uv=(co_[k[0]],co_[k[1]])
    return me
def lathe(n,pr,m,seg=48):
    v=[];f=[]
    for r,z in pr:
        for i in range(seg): a=i*2*math.pi/seg; v.append((r*math.cos(a),r*math.sin(a),z))
    for j in range(len(pr)-1):
        for i in range(seg): k=(i+1)%seg; f.append((j*seg+i,j*seg+k,(j+1)*seg+k,(j+1)*seg+i))
    return mesh(n,v,f,m,True)
def sph(n,m,r=1,seg=32): return lathe(n,[(max(1e-4,r*math.sin(math.pi*i/20)),-r*math.cos(math.pi*i/20)) for i in range(21)],m,seg)
def sheet(n,w,h,m,curl=.0,g=24,seed=0,fold=0):
    v=[];uv=[];f=[]
    for j in range(g+1):
        for i in range(g+1):
            x,y=i/g-.5,j/g-.5; z=curl*(1.6*abs(x*y)*2+.6*x*x+.28*math.sin(7*x+seed)*math.cos(5*y+seed)*.4); z+=fold*(abs(((y*3+.5)%1)-.5)*2) if fold else 0; v.append((x*w,y*h,z)); uv.append((i/g,j/g))
    for j in range(g):
        for i in range(g): a=j*(g+1)+i; f.append((a,a+1,a+g+2,a+g+1))
    return mesh(n,v,f,m,True,uv)
def tube(n,pts,r,m,seg=8):
    c=bpy.data.curves.new(n,'CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=3; s=c.splines.new('POLY'); s.points.add(len(pts)-1)
    for q,pp in zip(s.points,pts): q.co=(*pp,1)
    c.materials.append(m); return ob(c)
# ---------- desk + room
for i in range(12):
    bevel(ob(boxme('plank',44,2.36,.5,wood),(-2+U(-3,3),-9+i*2.4,-.25+U(-.012,.012))),.05)
WY=13.0
wallm,nt,p=mat('plaster',(.17,.125,.085),.88); noise_bump(nt,p,1.3,.35,.06)
panel,nt,p=mat('panel',(.035,.075,.055),.5); noise_bump(nt,p,4,.12,.02)
trim,_,_=mat('trim',(.55,.47,.36),.5)
ob(mesh('wall',[(-40,WY,-8),(40,WY,-8),(40,WY,40),(-40,WY,40)],[(0,1,2,3)],wallm))
ob(boxme('wains',80,.2,8.4,panel),(0,WY-.1,-1.4)); bevel(ob(boxme('rail',80,.55,.34,trim),(0,WY-.2,2.95)),.08)
for i in range(-9,10): bevel(ob(boxme('pn',2.5,.16,2.1,panel),(i*3.1,WY-.24,1.35)),.07)
# window with moonlit panes
glow,gs=emis('night',(1,1,1),1.6); wx,wz=-8.2,8.2; nt=glow.node_tree; ti=nd(nt,'TexImage'); ti.image=bpy.data.images.load(f'{HERE}/tex/night.png'); nt.links.new(ti.outputs[0],next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED').inputs['Emission Color'])
pane=sheet('pane',4.6,6.6,glow,0,1); ob(pane,(wx,WY-.06,wz),(math.pi/2,0,0))
snowm,_,_=mat('snow',(.75,.82,.92),.6,Subsurface_Weight=.3); ss=sph('sn',snowm,1,20)
for zz in(-3.18,-1.09,1.21):
    for i in range(11): ob(ss,(wx-2.3+i*.46,WY-.24,wz+zz),s=(U(.26,.42),.13,U(.07,.15)))
for dx,dz,a,b in((0,3.4,5.4,.4),(0,-3.4,5.8,.45),(-2.5,0,.4,7),(2.5,0,.4,7),(0,0,.16,6.6),(-1.2,0,.1,6.6),(1.2,0,.1,6.6),(0,1.15,4.6,.12),(0,-1.15,4.6,.12)): bevel(ob(boxme('fr',a,.3,b,trim),(wx+dx,WY-.2-(.05 if a<b else 0),wz+dz)),.04)
# string lights swagged along the wall
bs=sph('bk',bok,.10,14); SW=[]
for k in range(-4,6):
    for i in range(6):
        u=i/6; ob(bs,(k*4.4+u*4.4,WY-.35,10.6-4*.95*u*(1-u)+U(-.05,.05)),s=(.8,.8,1.35))
    SW.append(k*4.4+2.2)
# ---------- pine branch
def branch(seed,L=1.0):
    r=random.Random(seed); v=[];fa=[];mi=[]
    def cone(a,b,w,m,s=3):
        d=(b-a).normalized(); q=d.orthogonal().normalized(); t=d.cross(q); n=len(v)
        for i in range(s): an=i*2*math.pi/s; v.append(a+(q*math.cos(an)+t*math.sin(an))*w)
        v.append(b)
        for i in range(s): fa.append((n+i,n+(i+1)%s,n+s)); mi.append(m)
    def twig(o,d,l,n):
        d=d.normalized(); cone(o,o+d*l,.018,1,5); q=d.orthogonal().normalized(); t=d.cross(q)
        for i in range(n):
            u=(i+.5)/n; a=i*2.4+r.uniform(-.3,.3); sd=(q*math.cos(a)+t*math.sin(a)); nd=(sd*1.0+d*.95).normalized(); cone(o+d*l*u,o+d*l*u+nd*.17*(1.08-.35*u)*r.uniform(.8,1.15),.0075,0)
    D=Vector((1,0,0)); twig(Vector((0,0,0)),D+Vector((0,0,.05)),L,105)
    for i in range(9):
        u=.16+.78*i/9; s=1 if i%2 else -1; twig(D*L*u,Vector((.75,s*.85,r.uniform(-.12,.2))),L*.58*(1.08-u),int(70*(1.1-u)))
    me=bpy.data.meshes.new('br'); me.from_pydata([tuple(x) for x in v],[],fa); me.materials.append(pine); me.materials.append(bark); me.polygons.foreach_set('material_index',mi); return me
BR=[branch(i) for i in range(5)]
TX,TY,TH=1.0,5.4,9.2; tips=[]
for i in range(64):
    x=-15+i*.42; ob(BR[i%5],(x,WY-.55,3.25+.12*math.sin(i*.7)),(U(-.6,.6),U(-.25,.15),U(-.5,.5)+(math.pi if i%2 else 0)),U(.8,1.15))
    if i%3==0: ob(bs,(x,WY-.95,3.2+U(-.2,.25)),s=.8)
ob(lathe('trunk',[(.22,0),(.17,3),(.02,TH-.2)],bark,12),(TX,TY,0))
ob(lathe('pot',[(.01,0),(.75,0),(.95,1.0),(1.0,1.05),(.9,1.05),(.85,.9),(.01,.9)],kraft),(TX,TY,0))
n=430
for i in range(n):
    h=((i+.5)/n)**.72; z=TH-.35-h*(TH-1.6); R=(.28+h*3.0)*U(.86,1.08); a=i*2.39996+U(-.2,.2); up=.55-.62*h+U(-.12,.12)
    o=ob(BR[i%5],(TX,TY,z),(U(-.5,.5),-up,a),max(.45,R)); o.scale=(max(.45,R),max(.55,min(R,1.7)),max(.55,min(R,1.7)))
    d=Vector((math.cos(a)*math.cos(up),math.sin(a)*math.cos(up),math.sin(up))); tips.append((Vector((TX,TY,z))+d*max(.45,R),h,a))
bm=sph('bulbm',bulb,.045,10); lights=[]; sock,_,_=mat('sock',(.01,.04,.015),.35); sk=lathe('sock',[(.001,.10),(.03,.10),(.034,.02),(.028,0)],sock,8); rs=random.Random(11); mixd=tips[4:]; rs.shuffle(mixd)
for q,h,a in mixd[:150]: lights.append((ob(bm,q+Vector((0,0,-.03))),h)); ob(sk,q+Vector((0,0,.0)))
spread=[]
for x in mixd[150:]:
    if x[1]>.1 and all((x[0]-y[0]).length>1.0 for y in spread): spread.append(x)
bb=[sph('ball',m,.27) for m in balls]; cap=lathe('cap',[(.075,0),(.075,.09),(.02,.10),(.02,.15)],gold,16)
for i,(q,h,a) in enumerate(spread):
    s=.75+.45*h; pp=q*1.0+Vector((0,0,-.36*s)); ob(bb[i%4],pp,s=s); ob(cap,pp+Vector((0,0,.255*s)),s=s)
sv=[];sf=[]
for i in range(10): a=math.pi/2+i*math.pi/5; r=.62 if i%2==0 else .27; sv.append((r*math.cos(a),0,r*math.sin(a)))
sv+=[(0,-.15,0),(0,.15,0)]
for i in range(10): j=(i+1)%10; sf+=[(i,j,10),(j,i,11)]
ob(mesh('star',sv,sf,star),(TX,TY,TH+.25))
# ---------- gifts
def ribbon_loop(L,w,m,ang,lift,H=.5):
    v=[];f=[];N=28
    for i in range(N+1):
        t=i/N*2*math.pi; r=L*(1-math.cos(t))/2; z=H*math.sin(t)*(.35+.65*r/L); ww=w*(.35+.65*(r/L)**.6)
        for s in(-.5,.5): v.append((r,s*ww,z+.02))
    for i in range(N): f.append((2*i,2*i+1,2*i+3,2*i+2))
    me=mesh('loop',v,f,m,True); o=ob(me); so=o.modifiers.new('s','SOLIDIFY'); so.thickness=.015; o.rotation_euler=(0,-lift,ang); return o
def gift(x,y,z,w,d,h,rz,m,rm,bow=True,rw=.34):
    M=Matrix.Translation((x,y,z))@Matrix.Rotation(rz,4,'Z'); P=[bevel(ob(boxme('gift',w,d,h,m),(0,0,h/2)),.045,4), bevel(ob(boxme('r1',rw,d+.03,h+.03,rm),(0,0,h/2)),.04,3), bevel(ob(boxme('r2',w+.03,rw,h+.03,rm),(0,0,h/2)),.04,3)]
    if bow:
        for i,(a,l,L) in enumerate([(.5,.35,1.0),(.5+math.pi,.35,1.0),(2.0,.45,.85),(2.0+math.pi,.45,.85),(1.2,.95,.7),(1.2+math.pi,.95,.7)]):
            o=ribbon_loop(L*w/2.9,rw,rm,a,l,.30); o.location=(0,0,h+.05); P.append(o)
        P.append(ob(sph('knot',rm,.17),(0,0,h+.14),s=(1,1,.8)))
    for o in P: o.matrix_world=M@o.matrix_basis
    return P
gift(4.3,1.3,0,2.7,2.3,1.7,.32,green,satin); gift(-2.6,3.1,0,2.4,2.4,2.1,-.35,kraft,satin); gift(5.9,3.7,0,1.9,1.9,2.3,-.2,blue,balls[1]); gift(-.7,2.2,0,1.7,1.4,.8,.15,blue,satin)
# ---------- greeting card (folded, standing)
cardm=paper('card','card',.5,45,.08); back,_,_=mat('cardback',(.9,.88,.83),.7); CX,CY=1.9,-2.0; tilt=.16
c=ob(sheet('card',3.0,3.6,cardm,0,1),(CX,CY+.29,1.79),(math.pi/2-tilt,0,-.06)); c.data.polygons.foreach_set('use_smooth',[False]); c2f=1; c.modifiers.new('s','SOLIDIFY').thickness=.03
c2=ob(sheet('cardb',3.0,3.6,back,0,1),(CX+.04,CY+.95,1.79),(math.pi/2+tilt,0,-.06))
CARDSET=[c,c2]
def sprig(x,y,z,rz,s): ob(BR[int(abs(x*7))%5],(x,y,z),(U(-.2,.2),0,rz),s)
for a in((-.4,-1.7,.12,.5,1.5),(-.1,-2.2,.1,-.2,1.2),(4.1,-1.7,.12,2.7,1.5),(4.0,-2.25,.1,3.3,1.2)): sprig(*a)
for i,(x,y) in enumerate(((-.15,-2.45),(3.85,-2.6),(4.35,-2.2))): ob(bb[(0,1,2)[i]],(x,y,.27)); ob(cap,(x,y,.52))
# ---------- candle
def candle(x,y,h,r=.42):
    ob(lathe('dish',[(.01,.02),(.85,.02),(1.0,.16),(1.04,.16),(.9,-.0),(.01,0)],gold),(x,y,.01))
    ob(lathe('wax',[(.01,h-.10),(r*.55,h-.09),(r*.85,h-.01),(r,h-.02),(r*1.02,h*.5),(r*1.05,.03),(.01,.03)],cwax),(x,y,0))
    ob(lathe('melt',[(.001,h-.075),(r*.62,h-.072)],melt),(x,y,0))
    W=[(x+.045*(q/8)**2,y-.02*(q/8)**2,h-.10+.215*q/8) for q in range(9)]; tube('wick',W,.018,char); tube('ember',W[7:],.0185,ember)
    parts=[]
    for m,sc_,z0,H in((flameO,1.0,.0,.74),(flameI,.66,.075,.60)):
        n,sg=30,24; v=[];uv=[];f=[]
        for a in range(n+1):
            u=a/n; w=.118*sc_*(math.sin(math.pi*min(1,u**.62))**.85*(1-.28*u)+.004)
            for b in range(sg): q=b*2*math.pi/sg; v.append((w*math.cos(q),w*math.sin(q),z0+H*u)); uv.append((b/sg,u))
        for a in range(n):
            for b in range(sg): k=(b+1)%sg; f.append((a*sg+b,a*sg+k,(a+1)*sg+k,(a+1)*sg+b))
        me=mesh('fl',v,f,m,True,uv); o=ob(me,(x+.02,y,h+.005)); o.visible_shadow=False; o.visible_diffuse=False; parts.append((me,np.array(v)))
    l=bpy.data.lights.new('cl','POINT'); l.color=(1,.50,.20); l.shadow_soft_size=.12; o=link(bpy.data.objects.new('cl',l)); o.location=(x,y,h+.42); return parts,l,o,(x,y,h+.42)
def sway(c,t,i):
    """the flame leans, ripples upward and stretches like rising hot gas"""
    parts,l,o,(x,y,z)=c; n=lambda a,p:math.sin(a*t+p+i*2.3); H=1+.055*n(5.1,0)+.05*n(11.7,1)+.03*n(19,2); lx=.055*n(1.7,0)+.035*n(4.3,1); ly=.04*n(2.1,3)
    for me,b in parts:
        u=b[:,2]/.74; rip=.016*np.sin(9*u-t*9.5+i)*u**1.5; thin=1-.10*(H-1)*8*u*.5
        c_=np.stack([b[:,0]*thin+lx*u**1.8+rip,b[:,1]*thin+ly*u**1.8+.6*rip,b[:,2]*H],1); me.vertices.foreach_set('co',c_.astype('f4').ravel()); me.update()
    o.location=(x+lx*.4,y+ly*.4,z*1+.05*(H-1))
C1=candle(-10.9,1.55,1.9); C2=candle(-2.9,-.6,2.5); C3=candle(-3.9,.5,1.6)
C4=candle(-.75,-5.2,1.45)
cone_m,nt,p=mat('pcone',(.13,.06,.028),.7); bumps(nt,p,(noise(nt,(1,1,1),14,5),.5,.02)); scale_me=sph('pcs',cone_m,1,8)
def pinecone(x,y,s,rz):
    M=Matrix.Translation((x,y,.30*s))@Euler((0,1.35,rz)).to_matrix().to_4x4()
    for i in range(70):
        u=i/70; a=i*2.39996; rr=.34*math.sin(math.pi*(.12+.80*u))**.8*s; o=ob(scale_me); o.matrix_world=M@Matrix.Translation((rr*math.cos(a)*.8,rr*math.sin(a)*.8,(u-.5)*.95*s))@Euler((0,1.05-.5*u,0)).to_matrix().to_4x4().__class__.Rotation(a,4,'Z')@Matrix.Rotation(.9-.6*u,4,'Y')@Matrix.Diagonal((.13*s,.10*s,.028*s,1))
for q in((4.6,-4.6,1.0,.6),(-1.0,-4.5,.9,2.2),(-6.0,.6,1.0,1.0),(3.0,-7.6,.9,-.5)): pinecone(*q)
for x,y,rz,ss_ in((4.9,-5.2,2.4,1.6),(-1.2,-5.2,.6,1.5),(3.6,-8.0,2.9,1.4),(-.1,-6.5,.2,1.3),(-5.8,1.2,.4,1.6),(-6.3,-2.9,1.0,1.3)): ob(BR[int(abs(x*3))%5],(x,y,.12),(U(-.3,.3),0,rz),ss_)
for i,(x,y) in enumerate(((4.4,-5.6),(-.6,-5.0),(2.6,-8.2),(-1.6,-3.9),(-5.6,-.2),(5.6,-3.4))): ob(bb[i%4],(x,y,.27)); ob(cap,(x-.0,y,.52))
dust,_=emis('dust',(1,.72,.42),1.6); dm=sph('dm',dust,.008,8); MOTES=[(ob(dm),(U(-12,6),U(-8.5,4),U(.8,7)),U(0,6.28)) for _ in range(90)]
MOTES=[m for m in MOTES if not(m[1][0]>-1 and m[1][1]<-1.2)]
# ---------- letters desk set (around x=-9)
LX,LY=-9,-1.2; envm=[paper('env','env'),paper('env2','env2')]
ob(sheet('list',2.75,3.6,paper('list','list'),.16,48,0,.035),(LX,LY,.40),(0,0,.07))
seal=lathe('seal',[(.001,.05),(.13,.05),(.15,.075),(.2,.07),(.225,.03),(.215,0)],wax,28); ENV=[]
for i in range(46):
    x,y=LX+U(-4.6,4.6),LY+U(-3.3,4.3); 
    if -10.0-1.9<x<-9.8 and y>.5: continue
    rz=U(-1.2,1.2); z=.03+.0072*i; fl=i%3==0
    if abs(x-LX)<1.9 and abs(y-LY)<2.2: z=min(z,.3)
    ob(sheet('e',1.9,1.27,envm[1 if fl else 0],.03,8,i),(x,y,z),(0,0,rz))
    ENV.append((x,y,z,rz,fl))
for i,(x,y,z,rz,fl) in enumerate(ENV):
    if not fl and all(math.hypot(x-a,y-b)>1.45 for a,b,*_ in ENV[i+1:]): ob(seal,(x-math.sin(rz)*.05,y+math.cos(rz)*.05,z+.022))
# pencil and mug
pm,_,_=mat('pencil',(.55,.02,.02),.3,Coat_Weight=.6); pw,_,_=mat('pw',(.7,.48,.28),.7)
g=[ob(lathe('p1',[(.075,0),(.075,2.0)],pm,6)),ob(lathe('p2',[(.075,0),(.02,.24),(.002,.28)],pw,12),(0,0,2.0)),ob(lathe('p3',[(.001,-.14),(.075,-.14),(.077,0)],gold,12))]
M=Matrix.Translation((LX+1.15,LY-1.55,.66))@Euler((math.pi/2,0,-.75)).to_matrix().to_4x4()
for o in g: o.matrix_world=M@o.matrix_basis
mx,my=LX+2.35,LY+2.5
ob(lathe('mug',[(.01,.4),(.62,.4),(.7,.5),(.74,1.0),(.75,1.78),(.71,1.82),(.67,1.78),(.66,1.0),(.01,1.0)],ceram),(mx,my,0)); ob(lathe('coc',[(.001,1.6),(.67,1.6)],cocoa),(mx,my,0))
for i in range(6): bevel(ob(lathe('mm',[(.001,-.09),(.07,-.09),(.095,-.07),(.105,-.03),(.105,.03),(.095,.07),(.07,.09),(.001,.09)],mallow,20),(mx+U(-.4,.4),my+U(-.4,.4),1.64),(U(-1.2,1.2),U(-.6,.6),U(0,3))),.002,1)
# ---------- hanging tag, on its own twig in front of the tree
GX,GY,GZ=-3.2,-5.6,3.6
piv=link(bpy.data.objects.new('piv',None)); piv.location=(GX,GY,GZ+1.62)
def tagmesh():
    w,h,r=1.95,1.3,.2; pts=[]
    for cx,cy,a0 in((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):
        for i in range(9): a=math.radians(a0+i*90/8); pts.append((cx+r*math.cos(a),cy+r*math.sin(a)))
    return pts,w,h
pts,w,h=tagmesh(); TA,TB=paper('ta','tagA'),paper('tb','tagB')
for s,m in((-1,TA),(1,TB)):
    v=[(x,s*.022,y) for x,y in pts]; f=[tuple(range(len(v)))] if s<0 else [tuple(reversed(range(len(v))))]
    o=ob(mesh('tag',v,f,m,uv=[((x*(-s))/w+.5,y/h+.5) for x,y in pts])); o.parent=piv; o.location=(0,0,-1.62)
n=len(pts); v=[(x,-.022,y) for x,y in pts]+[(x,.022,y) for x,y in pts]
o=ob(mesh('edge',v,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],back)); o.parent=piv; o.location=(0,0,-1.62)
ey=ob(lathe('eye',[(.05,-.035),(.095,-.035),(.095,.035),(.05,.035),(.05,-.035)],gold,24),(0,0,-1.62+.50),(math.pi/2,0,0)); ey.parent=piv
for pp in([(0,-.05,-1.12),(-.02,-.05,-.8),(0,0,-.5),(0,0,.25)],[(0,.05,-1.12),(.02,.05,-.8),(0,0,-.5)]):
    o=tube('tw',pp,.022,twine); o.parent=piv
TAGSET=[piv,*piv.children]
for a in((GX-1.2,GY+.02,GZ+1.93,.10,1.9),(GX+1.35,GY+.1,GZ+2.05,3.35,1.7),(GX-.35,GY-.1,GZ+2.05,-.5,1.1)): 
    o=ob(BR[2],a[:3],(.1,.10,a[3]),a[4]); TAGSET.append(o)
# ---------- lights
def area(n,loc,tgt,size,pw,c):
    l=bpy.data.lights.new(n,'AREA'); l.size=size; l.energy=pw; l.color=c; o=link(bpy.data.objects.new(n,l)); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False; return l
moon=area('moon',(-17,9,12),(-4,0,0),7,1500,(.42,.60,1)); key=area('key',(9,-11,11),(0,0,2),5,270,(1,.70,.42)); keyL=area('keyL',(-3,-7,8),(-9,-1,0),4,215,(1,.68,.40))
rim=area('rim',(9,11,9),(0,2,3),5,500,(1,.62,.32))
area('cardl',(-2.2,-6.5,6.5),(1.9,-2,1.8),1.6,185,(1,.90,.78))
fire=area('fire',(15,-3,2.5),(2,1,2),4,900,(1,.36,.10))
for x in SW[1:8]:
    l=bpy.data.lights.new('sw','POINT'); l.color=(1,.55,.24); l.energy=30; l.shadow_soft_size=.6; link(bpy.data.objects.new('sw',l)).location=(x,WY-.9,9.7)
lamp=bpy.data.lights.new('lamp','POINT'); lamp.color=(1,.58,.28); lamp.energy=260; lamp.shadow_soft_size=1; link(bpy.data.objects.new('lamp',lamp)).location=(10.5,WY-2.2,6)
rim.spread=math.radians(75)
TL=[]
for z,pw in((2.0,300),(4.2,260),(6.4,170),(8.2,70)):
    for a in(0,2.1,4.2):
        l=bpy.data.lights.new('tl','POINT'); l.color=(1,.56,.24); l.shadow_soft_size=.5; o=link(bpy.data.objects.new('tl',l)); r=4.5-.40*z; o.location=(TX+r*math.cos(a-1.6),TY+r*math.sin(a-1.6),z); TL.append((l,pw,z/9))
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True
for x in w.node_tree.nodes:
    if x.type=='BACKGROUND': x.inputs[0].default_value=(.10,.14,.24,1); x.inputs[1].default_value=.06
# ---------- camera + timeline
cam=bpy.data.cameras.new('c'); co=link(bpy.data.objects.new('c',cam)); sc.camera=co; cam.dof.use_dof=True; cam.dof.aperture_blades=0; cam.sensor_width=36
cl=lambda x:max(0,min(1,x)); P=lambda t,a,b:cl((t-a)/(b-a)); sm=lambda x:x*x*x*(x*(6*x-15)+10); mix=lambda a,b,k:a+(b-a)*k
LIST,TAG,TREEP,CARD=(LX,LY,.4),(GX,GY,GZ),(TX,TY-2.6,4),(CX,CY+.25,1.9)
# one unbroken move: time, camera, look-at, lens, f-stop, focus
K=[(0,(-10.1,-5.7,6.0),(-9.15,-.95,.3),46,.42,LIST),(3.9,(-8.7,-5.1,5.6),(-8.98,-1.15,.35),46,.42,LIST),
 (6.6,(-4.15,-11.5,3.75),(GX,GY,GZ+.12),60,.32,TAG),(9.0,(-3.55,-11.1,3.62),(GX,GY,GZ+.12),60,.30,TAG),(11.1,(-2.85,-10.9,3.5),(GX+.1,GY,GZ+.12),60,.30,TAG),
 (14.0,(.7,-15.6,5.0),(1.75,3.5,4.6),46,.60,TREEP),(17.0,(2.35,-10.1,2.8),(1.95,-1.9,2.12),56,.36,CARD),(20,(1.95,-9.35,2.5),(1.92,-1.9,2.0),57,.36,CARD)]
import numpy as np
KT=[k[0] for k in K]; KV=np.array([[*k[1],*k[2],k[3],k[4],*k[5]] for k in K],float)
D=np.diff(KV,axis=0)/np.diff(KT)[:,None]; S=np.zeros_like(KV); S[0]=D[0]; S[-1]=D[-1]*.5
for q in range(1,len(K)-1):
    a,b=D[q-1],D[q]; S[q]=np.where(a*b>0,2*a*b/np.where(a+b==0,1,a+b),0)
def camera(t):
    t=min(max(t,0),19.999); i=max(q for q in range(len(K)-1) if KT[q]<=t); h=KT[i+1]-KT[i]; u=(t-KT[i])/h
    return (2*u**3-3*u*u+1)*KV[i]+(u**3-2*u*u+u)*h*S[i]+(3*u*u-2*u**3)*KV[i+1]+(u**3-u*u)*h*S[i+1]
sc.render.fps=FPS
for f in range(-1,int(20*FPS)+2):
    t=f/FPS; v=camera(t); pos,tg=Vector(v[0:3]),Vector(v[3:6]); fo=Vector(v[8:11])
    hh=lambda s:.012*(math.sin(t*1.9+s)+.5*math.sin(t*3.1+s*2)); pos+=Vector((hh(0),hh(2),hh(4)))
    co.location=pos; co.rotation_euler=(tg-pos).to_track_quat('-Z','Y').to_euler(); cam.lens=v[6]; cam.dof.aperture_fstop=v[7]; cam.dof.focus_distance=(fo-pos).dot((tg-pos).normalized())
    k=P(t,8.1,9.6); spin=math.pi*3*(1-(1-k)**3); st=t-9.4; settle=.20*math.exp(-st*1.7)*math.sin(st*5.5) if st>0 else 0
    piv.rotation_euler=(.02*math.sin(t*1.7),.035*math.sin(t*1.3+.5),spin+settle*sm(P(t,9.4,9.7))+.09*math.sin(t*1.5)*(1-P(t,7.7,8.1)))
    for o,ps in((co,('location','rotation_euler')),(cam,('lens',)),(cam.dof,('aperture_fstop','focus_distance')),(piv,('rotation_euler',))):
        for q in ps: o.keyframe_insert(q,frame=f)
def state(t):
    for o in TAGSET: o.hide_render=t>14
    fl=lambda s:1+.10*math.sin(t*9+s)+.07*math.sin(t*23.7+s*3)+.05*math.sin(t*41+s)
    fire.energy=900*(1+.16*math.sin(t*7.3)+.10*math.sin(t*17.1+1)+.07*math.sin(t*31))
    for i,c in enumerate((C1,C2,C3,C4)): c[1].energy=(135,100,64,48)[i]*fl(i*2); sway(c,t,i)
    for o,(x,y,z),q in MOTES: o.location=(x+.35*math.sin(t*.33+q),y+.3*math.cos(t*.27+q*2),z+.4*math.sin(t*.21+q*3))
    on=lambda h:sm(P(t,9.8+(1-h)*2.6,10.3+(1-h)*2.6))
    bulbS.default_value=30
    for o,h in lights: o.hide_render=on(h)<.02; o.scale=(max(.01,on(h)*(1+.10*math.sin(t*3+h*60))),)*3
    for l,pw,h in TL: l.energy=pw*on(1-h)
    starS.default_value=.28*sm(P(t,12.5,13.2))
# ---------- render
sc.render.use_motion_blur=True; sc.render.motion_blur_shutter=.5
W,H=map(int,res.split('x')); r=sc.render; r.engine='CYCLES'; r.resolution_x,r.resolution_y=W,H; r.use_persistent_data=True
if os.environ.get('BORDER'): r.use_border=r.use_crop_to_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=map(float,os.environ['BORDER'].split(','))
cy=sc.cycles; cy.device='CPU'; cy.samples=int(spp); cy.use_adaptive_sampling=True; cy.adaptive_threshold=float(os.environ.get('TH','.03')); cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'; cy.denoising_prefilter=os.environ.get('PF','ACCURATE')
cy.use_light_tree=os.environ.get('LT','1')=='1'; cy.max_bounces=5; cy.diffuse_bounces=2; cy.glossy_bounces=3; cy.transmission_bounces=2; cy.sample_clamp_indirect=3; cy.sample_clamp_direct=40; cy.caustics_reflective=cy.caustics_refractive=False
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.38
r.image_settings.file_format='PNG'; os.makedirs(out,exist_ok=True)
frames=[int(x) for x in open(fr[1:]).read().split()] if fr[0]=='@' else range(*map(int,fr.split(':'))) if ':' in fr else [int(float(x)*FPS) for x in fr.split(',')]
import time
for i in frames:
    fn=f'{out}/{i:04d}.png'
    if os.path.exists(fn) and fr[0]=='@': continue
    a=time.time(); sc.frame_set(i); state(i/FPS); cy.seed=i; r.filepath=fn; bpy.ops.render.render(write_still=True); print('FRAME',i,round(time.time()-a,1),flush=True)
