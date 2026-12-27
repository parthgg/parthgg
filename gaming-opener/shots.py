import sys,time,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
import argparse
P=argparse.ArgumentParser();P.add_argument('shot',type=int);P.add_argument('--frames');P.add_argument('--w',type=int,default=1600);P.add_argument('--spp',type=int,default=16);P.add_argument('--out',default='fr');A=P.parse_args()
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;random.seed(7)
H=4
LEN={1:53,2:54,3:53,4:140}[A.shot];F0,F1=-H,LEN+H
sc.frame_start=F0;sc.frame_end=F1
UF=S+'fonts/U900.ttf'
rnd=random.uniform
def confetti(n,c,ext,cols,f0=0,burst=None,size=.05):
    for i in range(n):
        s=size*rnd(.6,1.4);o=box((s*1.5,s*.12,s*.8),mat(random.choice(cols),.4,emit=.15),None,bev=0)
        p=Vector([c[k]+rnd(-ext[k],ext[k]) for k in range(3)]);v=Vector((rnd(-.4,.4),rnd(-.3,.3),rnd(-.9,-.3)));r=[rnd(-6,6) for _ in range(3)]
        def fn(f,p=p,v=v,r=r):
            t=(f-F0)/24;return dict(loc=p+v*t,rot=[x*t+x for x in r])
        bake(o,F0,F1,fn)

if A.shot==1:
    world('#2038c8',.13);cyc(mat('#1526b4',.55,bump=.08,bscale=8))
    area((-5,-5,8),(0,0,1.6),2.6,760,'#fff2e0');area((6,1,5),(0,0,1.8),3,600,'#6fa0ff');area((-1,5,9),(0,9,4.5),2,330,'#8fb0ff');area((3,-7,1.5),(0,0,1.8),2,120,'#ff8a50')
    rig=empty((0,0,2));hh=handheld(rig,scr=(sm:=imgmat(S+'screen.png',emit=1,name='scr',rough=.15)))
    b=sm.node_tree.nodes['Principled BSDF']
    CART=20
    for l in list(b.inputs['Base Color'].links):sm.node_tree.links.remove(l)
    b.inputs['Base Color'].default_value=(.004,.004,.012,1)
    def scrE(f):
        t=f-CART-2
        return .02 if t<0 else (2.6 if t<2 else .3 if t<4 else mix(1.7,1.15,eo((t-4)/12)))
    i=b.inputs['Emission Strength'];
    for f in range(F0,F1+1):i.default_value=scrE(f);i.keyframe_insert('default_value',frame=f)
    def hf(f):
        t=(f-F0)/24;k=eo((f-F0)/34,3);jolt=-.22*math.exp(-max(0,f-CART)/4)*math.cos((f-CART)*.7) if f>=CART else 0
        return dict(loc=(-.1,mix(-.4,0,k),2.0+.09*math.sin(t*2.4)+jolt),rot=(mix(.55,-.1,k)+.04*math.sin(t*2),mix(-.5,.1,k),mix(1.15,.42,k)-.1*t/2))
    bake(rig,F0,F1,hf)
    ca=cart(rig,ORG)
    bake(ca,F0,F1,lambda f:dict(loc=(0,.03,mix(3.6,1.16,clamp((f-6)/(CART-6))**2.2)),rot=(0,mix(1.2,0,eio((f-4)/11)),mix(2.5,0,eio((f-4)/11)))))
    # pixel burst
    cols=[ORG,CREAM,YEL,MINT,SKY]
    for n in range(70):
        s=rnd(.05,.15);o=box((s,s,s),mat(random.choice(cols),.3,coat=.4,emit=.25),None,bev=s*.12,seg=2)
        a=rnd(0,2*pi);el=rnd(.1,1.4);sp=rnd(2.2,6.5);v=Vector((math.cos(a)*math.cos(el),math.sin(a)*math.cos(el)*.8-.15,math.sin(el)))*sp;r=[rnd(-7,7) for _ in range(3)]
        def fn(f,v=v,r=r):
            t=max(0,(f-CART)/24);k=(1-math.exp(-2.6*t))/2.6
            return dict(loc=Vector((-.1,.1,2.7))+v*k*1.25+Vector((0,0,-.55*t*t)),rot=[x*t for x in r],scale=0.001 if t<=0 else min(1,t*8))
        bake(o,F0,F1,fn)
    for n,(vx,vy,vz) in enumerate(((-2.6,-1,3.1),(2.3,-.9,3.6),(.5,-.2,4.2),(3.6,.4,2.2),(-3.7,.3,2.0))):
        c=[lambda:coin(.3),lambda:voxel(HEART,{'O':mat(ORG,.3,coat=.5),'W':mat(CREAM,.3)},.09),lambda:die(.42),lambda:star(.34,mat(YEL,.25,coat=.8),rot=(pi/2,0,0),h=.16),lambda:voxel(BUG,{'M':mat(MINT,.35,coat=.4),'K':mat(INK,.4)},.085)][n]()
        def fn(f,vx=vx,vy=vy,vz=vz,n=n):
            t=max(0,(f-CART-1)/24);k=(1-math.exp(-2.6*t))/2.6
            return dict(loc=(-.1+vx*k*1.6,.1+vy*k*1.6,2.7+vz*k*1.1-.35*t*t),rot=(pi/2*(n==3)+.3,.25*n,1.4*t*(1 if n%2 else -1)+.3),scale=.001 if t<=0 else back(t*3))
        bake(c,F0,F1,fn)
    # cable
    pts=[(-9,-3.2,.6),(-5.5,-2.4,.55),(-2.6,-1.8,.75),(.4,-1.5,.9),(2.6,-.9,1.35),(3.7,.4,1.8),(3.3,1.9,2.0),(2.5,1.2,2.6),(3.1,-.1,3.3),(3.6,.4,3.95),(3.0,1.3,4.25),(1.7,1.0,3.75)]
    V=[Vector(p) for p in pts];V=[V[0]*2-V[1]]+V+[V[-1]*2-V[-2]];D=[]
    for i in range(1,len(V)-2):
        for k in range(40):
            t=k/40;a,b_,c,d=V[i-1:i+3];D.append(.5*((2*b_)+(c-a)*t+(2*a-5*b_+4*c-d)*t*t+(3*b_-a-3*c+d)*t**3))
    L=[0]
    for i in range(1,len(D)):L.append(L[-1]+(D[i]-D[i-1]).length)
    N=300;Q=[Vector([float(np.interp(L[-1]*i/(N-1),L,[p[k] for p in D])) for k in range(3)]) for i in range(N)]
    for col,r,tw in((YEL,.085,0),):
        cu=bpy.data.curves.new('cb','CURVE');cu.dimensions='3D';sp=cu.splines.new('POLY');sp.points.add(N-1)
        for i,p in enumerate(Q):
            if tw:
                T=(Q[min(i+1,N-1)]-Q[max(i-1,0)]).normalized();u=T.cross(Vector((0,0,1))).normalized();v=T.cross(u);p=p+(u*math.cos(i*.45)+v*math.sin(i*.45))*.06
            sp.points[i].co=(*p,1)
        cu.bevel_depth=r;cu.bevel_resolution=4;cu.bevel_factor_mapping_end='SPLINE';sp.use_smooth=True;link(bpy.data.objects.new('cb',cu),mat(col,.45,coat=.2))
        bakev(cu,'bevel_factor_end',F0,F1,lambda f:mix(.12,1,eio((f+6)/50)))
    pl=empty();cyl(.17,.6,mat(ORG,.3,coat=.5),pl,(0,0,.2),bev=.05);cyl(.13,.25,mat(INK,.4),pl,(0,0,-.18),bev=.03);cyl(.11,.4,mat('#ffffff',.18,1),pl,(0,0,.6),bev=.03)
    def pf(f):
        u=mix(.12,1,eio((f+6)/50))*(N-1);i=int(min(u,N-2));p=Q[i].lerp(Q[i+1],u-i);T=(Q[min(i+4,N-1)]-Q[max(i-4,0)]);return dict(loc=p,rot=T.to_track_quat('Z','Y').to_euler())
    bake(pl,F0,F1,pf)
    for (x,y,z,r,sp) in((4.6,-1.4,.55,.42,.3),(-4.4,2.6,4.4,.36,-.2),(-3.9,-4.6,4.3,.62,.25),(3.0,-5.6,3.75,.6,-.3),(-2.6,-6.2,.95,.5,-.2),(2.0,-3.6,.5,.3,-.35)):
        o=sph(r,mat(ORG,.3,coat=.6,bump=.05,bscale=30))
        bake(o,F0,F1,lambda f,x=x,y=y,z=z,sp=sp:dict(loc=(x+sp*(1-eo((f-F0)/50))*7,y,z+.12*math.sin(f/14+x)+sp*.4*(1-eo((f-F0)/40)))))
    tm=mat('#9fb6ff',.4,emit=.75,name='otl')
    for s,z,d in(('PRESS',4.15,0),('START',2.35,5)):
        o=text(s,2.1,tm,UF,loc=(0,3.6,z),bev=.014,outline=True,space=1.12)
        bake(o,F0,F1,lambda f,z=z,d=d:dict(loc=(mix(-1.2 if d else 1.2,0,eo((f-4-d)/30)),3.6,z)))
        for f in range(F0,F1+1):o.scale=(1,1,1)
    e=tm.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    dots=[]
    def wave(bm):
        for i in range(90):
            for j in range(16):
                x=-9+i*.2;y=5+j*.16;z=1.1+.8*math.sin(x*.8+j*.18)+j*.28
                bmesh.ops.create_cube(bm,size=.022,matrix=Matrix.Translation((x,y,z)))
    w=bmo(wave,mat('#9fc0ff',.5,emit=.7,name='dots'));bake(w,F0,F1,lambda f:dict(loc=(-.02*f,0,.004*f)))
    confetti(40,(0,-1,3.6),(5,3,2.5),[CREAM,ORG,YEL],size=.045)
    def cf(f):
        k=eo((f-F0)/50,3);t=(f-F0)/24;out=clamp((f-(LEN-5))/9);inn=1-clamp((f-F0)/7)
        loc=Vector((mix(-2.6,.25,k),mix(-7.0,-11.2,k)+out*out*3.2,mix(1.3,2.5,k)));tgt=(mix(-.1,.25,k),0,mix(2.1,2.5,k));d=(Vector(tgt)-loc).length
        return loc,tgt,mix(d-.2,2.0,out**1.5)*(1-.5*inn),1.1,mix(-.1,0,k)
    camera(F0,F1,cf,50)

elif A.shot==2:
    F0-=8
    world('#ff7a20',.2);
    bg=bmo(lambda b:bmesh.ops.create_grid(b,x_segments=1,y_segments=1,size=40),mat('#ff6408',.7),loc=(0,11,0),rot=(pi/2,0,0))
    area((-3,-6,9),(0,1,0),3,1300,'#fff0dc');area((7,3,6),(0,0,0),3,500,'#ffb060');area((1,6,7),(2,11,3),2.5,520,'#ffd9a0');area((0,-6,-3),(0,0,0),4,120,'#ff6a80')
    # strip along local X; z travelling wave via 2 shape keys
    def strip(tex,Ls,W,Amp,k,om,phi,par,rough=.45,rep=1,slide=8,delay=0,th=.05):
        nx=160;ny=4;vs=[];fs=[]
        for i in range(nx+1):
            for j in range(ny+1):vs.append((Ls*i/nx-Ls,W*(j/ny-.5),0))
        for i in range(nx):
            for j in range(ny):a=i*(ny+1)+j;fs.append((a,a+ny+1,a+ny+2,a+1))
        me=bpy.data.meshes.new('s');me.from_pydata(vs,[],fs);uv=me.uv_layers.new()
        for l in me.loops:
            c=me.vertices[l.vertex_index].co;uv.data[l.index].uv=((c.x/Ls)*rep,c.y/W+.5)
        o=bpy.data.objects.new('s',me);link(o,imgmat(S+tex,rough=rough,closest=False,coat=.15),par,True);o.shape_key_add(name='B')
        for nm,fn in(('s',math.sin),('c',math.cos)):
            q=o.shape_key_add(name=nm);q.slider_min=-1;q.slider_max=1
            for i,v in enumerate(vs):q.data[i].co=(v[0],v[1],Amp*fn(k*v[0]+phi))
        sd=o.modifiers.new('t','SOLIDIFY');sd.thickness=th;sd.offset=-1
        ks=me.shape_keys;sx=lambda f:-slide*(1-eo((f-F0-delay)/46,3))
        bakev(ks,'key_blocks["s"].value',F0,F1,lambda f:math.cos(om*f));bakev(ks,'key_blocks["c"].value',F0,F1,lambda f:-math.sin(om*f))
        bake(o,F0,F1,lambda f:dict(loc=(sx(f),0,0)))
        def ride(f,x):  # x: local parent coordinate
            u=x-sx(f);return Amp*math.sin(k*u+phi-om*f),math.atan(Amp*k*math.cos(k*u+phi-om*f))
        return ride,sx
    def frame(loc,rz,ry=0,rx=0):
        e=empty(loc);e.rotation_euler=(rx,ry,rz);return e
    p1=frame((3.6,1.2,-.2),.34,-.1);r1,s1=strip('road.png',16,2.1,.42,1.05,.05,.4,p1,rep=1.6,slide=7)
    p2=frame((.6,2.5,.95),.3,-.16);r2,s2=strip('chk.png',14,2.0,.36,.95,.045,2,p2,rep=1.1,slide=6,delay=2)
    p3=frame((4.5,-.9,-.85),.6,-.16);r3,s3=strip('stripe.png',14,1.5,.36,1.0,.05,1,p3,slide=9,delay=4)
    p4=frame((2.4,-1.7,-1.0),.6,-.16);r4,s4=strip('arrow.png',12,1.0,.3,1.1,.05,3,p4,rep=1.5,slide=8,delay=7)
    p5=frame((3.6,4.6,2.0),.45,-.2);r5,s5=strip('dots.png',10,1.0,.3,1.1,.05,0,p5,slide=8,delay=6)
    p6=frame((-1.0,-2.0,-1.25),.25,-.1);r6,s6=strip('dots.png',12,1.6,.32,1.0,.045,2,p6,slide=6,delay=1)
    c,wh=car(p1);c.scale=(.95,)*3
    xf=lambda f:mix(-7.5,-1.5,eo((f-F0)/52,2.2))
    def cfn(f):
        x=xf(f);z,a=r1(f,x);return dict(loc=(x-.0*math.sin(a),-.42,z+.03),rot=(0,-a,0))
    bake(c,F0,F1,cfn);
    for w in wh:bake(w,F0,F1,lambda f:dict(rot=(0,xf(f)/.18,0)))
    for i in range(5): # coins above the track
        q=coin(.26,p1)
        def fn(f,i=i):
            x=-3.6+i*.78;z,a=r1(f,x);hit=clamp((xf(f)+.4-x)/.5);return dict(loc=(x,-.42,z+.55+hit*1.1),rot=(0,0,f*.13+i*.5+hit*4),scale=max(.001,1-hit**3))
        bake(q,F0,F1,fn)
    b=sph(.36,mat(MINT,.15,.2,coat=1),p2)
    def rf(f):
        x=mix(-6,-1.0,eo((f-F0)/50));z,a=r2(f,x);return dict(loc=(x,.35,z+.37),rot=(0,x/.36,0))
    bake(b,F0,F1,rf)
    d=die(.52,p2)
    bake(d,F0,F1,lambda f:(lambda x,h:dict(loc=(x,-.5,r2(f,x)[0]+.3+h),rot=(0,-r2(f,x)[1]+pi/2*eo((f-F0)/30)*3,.3)))(mix(-7,-2.6,eo((f-F0)/34)),.7*abs(math.cos((f-F0)/34*pi*1.5))*(1-clamp((f-F0)/34))))
    D=dpad(.85,mat(ORG,.2,coat=1),p3);bake(D,F0,F1,lambda f:(lambda x:dict(loc=(x,.1,r3(f,x)[0]+.44),rot=(pi/2,x/.42,0)))(mix(-8,-1.3,eo((f-F0-3)/48))))
    h=voxel(HEART,{'O':mat('#ff2a4a',.25,coat=.8),'W':mat(CREAM,.3)},.12);bake(h,F0,F1,lambda f:dict(loc=(3.9,.9,1.35+.12*math.sin(f/8)),rot=(.1,.1,-.6+f*.03)))
    g=voxel(BUG,{'M':mat(CREAM,.35,coat=.4),'K':mat(INK,.4)},.11);bake(g,F0,F1,lambda f:dict(loc=(1.7+.1*math.sin(f/9),.8,1.45+.1*math.cos(f/7)),rot=(.05,.12*math.sin(f/6),.3)))
    bt=abutton(.36,YEL,p6);bake(bt,F0,F1,lambda f:(lambda x:dict(loc=(x,0,r6(f,x)[0]+.1),rot=(0,-r6(f,x)[1],0)))(mix(-6,-1.4,eo((f-F0)/46))))
    confetti(70,(1,0,1.5),(6,3.5,4),[CREAM,COB,YEL,'#ffb48a'],size=.06)
    def cf(f):
        k=eo((f-F0)/62,2.5);out=clamp((f-(LEN-5))/9);inn=1-clamp((f-F0)/19)
        loc=Vector((mix(-1.6,.6,k),mix(-7.8,-10.5,k),mix(3.7,4.4,k)));tgt=Vector((mix(-.6,.7,k),0,mix(-.1,-.05,k)));d=(tgt-loc).length
        return loc,tgt,mix(mix(d,1.6,inn**1.3),1.8,out**1.4),1.4,mix(.08,0,k)
    camera(F0,F1,cf,48)

elif A.shot==3:
    world('#3050ff',.16);T=2.0;n=9
    area((-5,4,8),(0,0,0),2.4,820,'#fff0dc');area((6,5,5),(0,0,0),2.4,620,'#86a8ff');area((0,-7,6),(0,0,0),3,260,'#ffb080')
    tile=mat('#1a30bd',.42,coat=.15,bump=.05,bscale=40);rim=mat('#1530ff',.12,.75,coat=1);R=.72
    def hole(b):
        N=64;q=T/2-.025;ang=[2*pi*i/N+pi/N*0 for i in range(N)];O=[];I=[];B=[];U=[]
        for a in ang:
            c,s=math.cos(a),math.sin(a);m=max(abs(c),abs(s));O.append(b.verts.new((q*c/m,q*s/m,0)));U.append(b.verts.new((q*c/m,q*s/m,-.4)));I.append(b.verts.new((R*c,R*s,0)))
        for i in range(N):
            j=(i+1)%N;b.faces.new((O[i],O[j],I[j],I[i]));b.faces.new((U[i],U[j],O[j],O[i]))
        bmesh.ops.recalc_face_normals(b,faces=b.faces)
    base=bmo(hole,tile);base.location=(0,0,-50)
    def well(b):
        N=48;L=[[b.verts.new((R*math.cos(2*pi*i/N),R*math.sin(2*pi*i/N),z)) for i in range(N)] for z in(.02,-1.3)]
        for i in range(N):b.faces.new((L[0][i],L[0][(i+1)%N],L[1][(i+1)%N],L[1][i]))
        b.faces.new(L[1])
    dk=mat('#060c3a',.5);wl=bmo(well,dk,smooth=False);wl.location=(0,0,-50);tr=torus(R+.05,.11,rim);tr.location=(0,0,-50)
    lit={c:bmo(well,mat(c,.35,emit=.28,name='w')) for c in('#2f9cf5',ORG)}
    for o in lit.values():o.location=(0,0,-50)
    def inst(o,l):
        c=bpy.data.objects.new('i',o.data);sc.collection.objects.link(c);c.location=l;return c
    bmo(lambda b:bmesh.ops.create_grid(b,x_segments=1,y_segments=1,size=20),dk,loc=(0,0,-1.5))
    def ball(c,st=None,metal=0):
        e=empty();sph(.6,mat(c,.16,metal,coat=1),e);
        if st:
            for z in(-.22,.0,.22):torus(math.sqrt(.36-z*z)+.0,.035,mat(st,.2,coat=1),e,(0,0,z))
        cyl(.13,.1,mat('#ffffff',.2,1),e,(0,0,.62),bev=.02);return e
    def up(o,z=0,rot=(0,0,0),s=1):
        e=empty();o.parent=e;o.location=(0,0,z);o.rotation_euler=rot;o.scale=(s,)*3;return e
    J=lambda:(lambda e:(cyl(.12,1.3,mat('#ffffff',.15,1),e,(0,0,-.4),bev=.01),sph(.44,mat(ORG,.12,coat=1),e,(0,0,.35)),e)[2])(empty())
    mk=[lambda:J(),lambda:up(coin(.56),.05),lambda:up(die(.78),0,(.3,.25,.4)),lambda:up(gem(.6,mat(MINT,.05,coat=1,trans=.55)),.1),
        lambda:up(voxel(HEART,{'O':mat('#ff2a3a',.25,coat=.8),'W':mat(CREAM,.3)},.16),.1),lambda:abutton(.6,YEL),lambda:ball(CREAM,ORG),lambda:up(voxel(BUG,{'M':mat(CREAM,.35,coat=.4),'K':mat(INK,.4)},.145),.05),
        lambda:up(dpad(1.12,mat(ORG,.2,coat=1)),.1,(.2,0,.3)),lambda:up(star(.62,mat(YEL,.2,.4,coat=1),h=.3),.05,(pi/2-.15,0,0)),lambda:abutton(.6,ORG),lambda:ball(COB,CREAM)]
    lay={(0,0):0,(1,0):1,(-1,0):4,(0,-1):9,(1,1):7,(-1,1):2,(0,2):3,(2,0):5,(-2,-0):10,(-1,-2):6,(1,-2):8,(2,2):11,(-2,2):5,(-3,1):3,(3,1):6,(2,-1):2,(-2,-2):1,(3,-2):0,(-1,3):8,(1,3):10,(-3,-1):7,(3,3):4,(-3,3):9,(0,4):6,(-2,4):1,(2,4):2}
    beat=13.333;face=.62
    for i in range(-4,5):
        for j in range(-4,6):
            l=(i*T,j*T,0);inst(base,l);inst(tr,(l[0],l[1],.05));k=lay.get((i,j))
            inst(wl if k is None else lit[ORG if k in(5,7,11) else '#2f9cf5'],l)
            if k is None:continue
            o=mk[k]();ph=((i*2+j*3)%4)
            def fn(f,l=l,ph=ph,k=k):
                b=(f+beat*ph/2)/beat;q=b/2;u=q-math.floor(q)
                z=mix(-.75,.62,back(u/.28,2.2)) if u<.5 else mix(.62,-.75,eio((u-.5)/.3))
                return dict(loc=(l[0],l[1],z),rot=(0,0,-face+(b*.7 if k in(1,2,3) else .25*math.sin(b*2))))
            bake(o,F0,F1,fn)
    confetti(45,(0,0,2.4),(5,5,1.6),[YEL,ORG,CREAM],size=.07)
    def cf(f):
        k=(f-F0)/(F1-F0);out=clamp((f-(LEN-5))/9);inn=1-clamp((f-F0)/11);a=-face+mix(-.16,.12,k)
        r=mix(8.4,7.6,k);tgt=Vector((.1,mix(.2,.55,k),0));loc=tgt+Vector((math.sin(a)*r,-math.cos(a)*r,mix(7.2,6.0,k)));d=(tgt-loc).length
        return loc,tgt,mix(mix(d,3,inn**1.3),2.8,out**1.4),1.3,mix(-.06,.03,k)
    camera(F0,F1,cf,52)

else:
    world('#ff7a3a',.17);bmo(lambda b:bmesh.ops.create_grid(b,x_segments=1,y_segments=1,size=40),mat('#ff6206',.6,bump=.1,bscale=6))
    # window-blind light
    sl=bpy.data.lights.new('sun','SUN');sl.energy=3.6;sl.angle=.022;sl.color=hexc('#ffe9cf')[:3];so=bpy.data.objects.new('sun',sl);sc.collection.objects.link(so);dr=Vector((.62,.5,-.62)).normalized();so.rotation_euler=dr.to_track_quat('-Z','Y').to_euler()
    for i in range(-14,15):
        g=box((60,.62,.02),mat(INK),None,Vector((2,2,0))-dr*22+Vector((.0,.0,1))*(i*0)+Vector((-.25,.75,.55)).normalized()*(i*1.45),bev=0);g.rotation_euler=so.rotation_euler;g.rotation_euler.rotate_axis('Z',.35);g.visible_camera=False;g.visible_glossy=False;g.visible_diffuse=False
    area((-7,-5,9),(-2,0,0),5,520,'#fff0dc');area((8,6,7),(0,2,0),4,420,'#ff9a70')
    # ---- arcade cabinet
    cab=empty((-4.3,1.9,0));cab.rotation_euler=(0,0,.42);B=mat(COB,.3,coat=.4);K=mat(INK,.35,coat=.3);O=mat(YEL,.35,coat=.3)
    prof=[(-.95,0),(1,0),(1,5.2),(-.75,5.35),(-.85,4.65),(-.25,4.4),(.0,2.95),(-1.25,2.55),(-1.25,2.2),(-.95,2.0)]
    for x in(-1.16,1.16):
        prism(prof,.14,B,cab,(x,0,0),(pi/2,0,pi/2),bev=.03);prism([(a*1.03,b*1.004+.0) for a,b in prof],.05,O,cab,(x,0,0),(pi/2,0,pi/2),bev=.012)
    box((2.2,1.7,2.1),B,cab,(0,.05,1.06),bev=.02);box((2.2,1.0,3.2),K,cab,(0,.52,3.6),bev=.02)
    scr=bmo(lambda b:bmesh.ops.create_grid(b,x_segments=1,y_segments=1,size=.5),imgmat(S+'screen.png',emit=1.5,rough=.12,name='cs'),cab,(0,-.14,3.68),(pi/2-.17,0,0));scr.scale=(1.86,1.3,1);uv=scr.data.uv_layers.new()
    for l in scr.data.loops:
        c=scr.data.vertices[l.vertex_index].co;uv.data[l.index].uv=(c.x+.5,c.y+.5)
    box((2.18,1.3,.12),mat(CREAM,.35,coat=.4),cab,(0,-.6,2.76),(.31,0,0),bev=.03)
    pn=empty((0,-.62,2.84),cab);pn.rotation_euler=(.31,0,0);cyl(.17,.05,K,pn,(-.62,-.05,0),bev=.01);cyl(.045,.4,mat('#ffffff',.2,1),pn,(-.62,-.05,.2),bev=0);sph(.16,mat(ORG,.15,coat=1),pn,(-.62,-.05,.45))
    for i,c in enumerate((ORG,YEL,MINT,COB,ORG,YEL)):abutton(.13,c,pn,(.02+.36*(i%3),-.17+.32*(i//3)+.05*(i%3),.02))
    mq=box((2.18,.08,.66),mat(YEL,.4,emit=.8),cab,(0,-.84,5.0),(-.14,0,0),bev=.02);text('ARCADE',.36,mat(ORG,.4,emit=.4),UF,cab,(0,-.9,4.99),(pi/2-.14,0,0),ext=.02)
    for x in(-.35,.35):box((.36,.05,.5),K,cab,(x,-.82,.9),bev=.03);box((.05,.05,.24),mat(ORG,.3,emit=1.5),cab,(x,-.85,.95),bev=.01)
    # ---- pile
    def crate(l,s,rz,c,cc):
        e=empty(l);e.rotation_euler=(0,0,rz);box((s,s,s*.8),mat(c,.4,coat=.2),e,(0,0,s*.4),bev=.05);box((s*1.05,s*1.05,s*.16),mat(cc,.4,coat=.2),e,(0,0,s*.82),bev=.03)
        voxel(BUG if c!=CREAM else HEART,{'M':mat(cc,.35),'K':mat(INK,.4),'O':mat(cc,.35),'W':mat(CREAM if c!=CREAM else YEL,.35)},s*.07,e,(0,-s*.51,s*.38),depth=.6);return e
    crate((-3.0,-.75,0),1.5,.35,CREAM,ORG);crate((-4.75,-1.3,0),1.15,-.15,COB,YEL);crate((-2.95,-.7,1.35),.85,.05,YEL,COB)
    for i,(c,r) in enumerate(((ORG,.1),(MINT,-.2),(COB,.25),(YEL,.0))):
        k=cart(None,c);k.location=(-3.75,-2.55,.1+.205*i);k.rotation_euler=(-pi/2,0,.3+r)
    k=cart(None,COB);k.location=(-2.2,-1.75,.46);k.rotation_euler=(-.35,0,.4)
    h=handheld(None,body=COB,scr=imgmat(S+'screen.png',emit=1.1,name='hs',rough=.15));h.scale=(.62,)*3;h.location=(-1.55,-2.75,.2);h.rotation_euler=(-pi/2+.12,0,.35)
    gp=gamepad(None,CREAM,ORG);gp.location=(1.2,-3.0,.26);gp.rotation_euler=(.05,0,-.35);gp.scale=(.8,)*3
    gp2=gamepad(None,COB,YEL);gp2.location=(-1.0,2.7,.26);gp2.rotation_euler=(0,0,.7);gp2.scale=(.8,)*3
    def wire(p,c,r=.035):
        cu=bpy.data.curves.new('w','CURVE');cu.dimensions='3D';sp=cu.splines.new('NURBS');sp.points.add(len(p)-1);sp.use_endpoint_u=True;sp.order_u=4
        for i,q in enumerate(p):sp.points[i].co=(*q,1)
        cu.bevel_depth=r;cu.resolution_u=16;link(bpy.data.objects.new('w',cu),mat(c,.5))
    wire([(1.35,-2.65,.25),(1.6,-1.9,.05),(.9,-1.1,.04),(-.3,-1.6,.04),(-.7,-.6,.04),(-1.4,.4,.04),(-3.4,1.1,.04)],INK);wire([(-1.2,3.0,.25),(-1.6,3.7,.04),(-2.4,3.3,.04),(-3.3,3.6,.04)],CREAM)
    # ---- gaming chair
    ch=empty((4.0,3.7,0));ch.rotation_euler=(0,0,-.55);W=mat(CREAM,.55,bump=.05);b2=mat(COB,.5,coat=.1)
    for i in range(5):
        a=i*2*pi/5+.3;o=box((1.15,.17,.13),K,ch,(.5*math.cos(a),.5*math.sin(a),.28),(0,.08,a),bev=.04);sph(.13,K,ch,(1.02*math.cos(a),1.02*math.sin(a),.13))
    cyl(.1,.9,mat('#ffffff',.25,1),ch,(0,0,.7),bev=0);box((1.7,1.6,.36),b2,ch,(0,0,1.25),bev=.15,seg=5);box((1.05,1.45,.14),W,ch,(0,-.05,1.42),bev=.06)
    for x in(-.75,.75):box((.32,1.55,.34),b2,ch,(x,-.03,1.46),bev=.14,seg=5);box((.24,1.0,.14),K,ch,(x*1.45,.05,2.0),bev=.06);box((.1,.2,.7),K,ch,(x*1.45,.2,1.65),bev=.03)
    bk=empty((0,.72,1.4),ch);bk.rotation_euler=(-.2,0,0);box((1.35,.3,2.6),b2,bk,(0,0,1.3),bev=.14,seg=5);box((.85,.12,2.3),W,bk,(0,-.14,1.25),bev=.05)
    for x in(-.68,.68):box((.34,.42,1.9),b2,bk,(x,-.08,1.15),bev=.14,seg=5)
    box((.8,.22,.4),mat(ORG,.45),bk,(0,-.2,2.15),bev=.1,seg=4)
    # ---- headphones + small bits
    hp=empty((1.35,2.6,.0));hp.rotation_euler=(0,0,.4);torus(.55,.07,mat(YEL,.35,coat=.4),hp,(0,0,.18),(0,0,0),arc=pi)
    for s in(-1,1):cyl(.3,.2,mat(YEL,.3,coat=.5),hp,(s*.6,-.08,.3),(0,pi/2,0),bev=.06);cyl(.27,.16,K,hp,(s*.46,-.08,.3),(0,pi/2,0),bev=.06)
    m=mat(ORG,.15,coat=1)
    def roll(x,y,r,mm,x0,d):
        o=sph(r,mm)
        for z in(0,):torus(r,.03,mat(CREAM,.3),o,(0,0,0),(.5,0,0))
        bake(o,F0,F1,lambda f:(lambda q:dict(loc=(q,y,r),rot=(0,q/r,.4)))(mix(x0,x,eo((f-F0-d)/60))))
    roll(3.4,-2.75,.27,mat(COB,.15,coat=1),7,0);roll(4.7,-2.2,.2,mat(YEL,.2,coat=1),9,8);roll(2.6,-2.6,.17,mat(MINT,.2,coat=1),3,4)
    for i,(x,y,rz) in enumerate(((2.35,-3.7,.2),(5.2,-3.6,.9),(-.2,.9,.4),(.3,1.25,1),(-1.9,-3.75,.5))):coin(.24,None,(x,y,.035+.0*i),(pi/2,0,rz))
    die(.34,None,(-.3,-3.0,.17),(0,0,.5));die(.3,None,(2.7,1.7,.15),(0,0,.2),COB,CREAM)
    st=star(.3,mat(YEL,.25,coat=.8),None,(.35,3.9,.1),(0,0,.4),h=.16)
    q=voxel(HEART,{'O':mat('#ff1f4a',.25,coat=.8),'W':mat(CREAM,.3)},.11,None,(5.5,1.2,.1),(-pi/2,0,.4))
    confetti(110,(0,-.5,3),(6.5,4,3),[CREAM,YEL,COB,'#ffb48a'],size=.06)
    def cf(f):
        k=eo((f-F0)/88,3.2);inn=1-clamp((f-F0)/14);t=(f-F0)/(F1-F0)
        tgt=Vector((mix(-2.8,.35,k),mix(-1.3,.9,k),mix(.8,.85,k)));loc=Vector((mix(-1.6,1.5,k),mix(-6.2,-10.6,k),mix(3.2,8.9,k)));d=(tgt-loc).length
        return loc,tgt,mix(d,2.2,inn**1.3),mix(1.6,3.2,k),mix(-.07,0,k)
    camera(F0,F1,cf,35)

r=sc.render;r.engine='CYCLES';c=sc.cycles;c.samples=A.spp;c.use_adaptive_sampling=True;c.adaptive_threshold=.03;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_quality='FAST';c.denoising_prefilter='FAST'
c.max_bounces=5;c.diffuse_bounces=2;c.glossy_bounces=3;c.transmission_bounces=4;c.caustics_reflective=False;c.caustics_refractive=False;c.sample_clamp_indirect=4;c.blur_glossy=1
r.use_persistent_data=True;r.use_motion_blur=True;r.motion_blur_shutter=.45;r.resolution_x=A.w;r.resolution_y=A.w*9//16;r.fps=24
sc.view_settings.view_transform='Khronos PBR Neutral';r.image_settings.file_format='PNG';r.image_settings.compression=20
os.makedirs(S+A.out,exist_ok=True)
fr=range(-3,LEN+3) if A.shot<4 else [*range(-3,96),*range(97,LEN+1,2)]
if A.frames:
    fr=[int(x) for x in A.frames.split(',')] if ',' in A.frames or ':' not in A.frames else range(*map(int,A.frames.split(':')))
for f in fr:
    p=f'{S}{A.out}/s{A.shot}_{f+10:04d}.png'
    if os.path.exists(p) and A.out=='fr':continue
    t=time.time();sc.frame_set(f);r.filepath=p;bpy.ops.render.render(write_still=True);print('F',A.shot,f,round(time.time()-t,1),flush=True)
