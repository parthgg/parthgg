import sys,os,time;sys.path.insert(0,'/tmp/claude-0/s/405145028845/scratchpad/work')
import numpy as np
from lakeset import *
import city as CT
from city import *
DUR={'S1':12.4,'S3':8.4,'S4':6.4,'S5':8.0}
def cl(x,a=0,b=1):return max(a,min(b,x))
def ss(x):x=cl(x);return x*x*x*(x*(6*x-15)+10)
def seg(t,a,b):return ss((t-a)/(b-a))
def back(x):
    x=np.clip(x,0,1);c=1.35;return 1+(c+1)*(x-1)**3+c*(x-1)**2
class Cam:
    def __init__(s,keys):
        s.k=keys;s.o=cam((0,-5,2),(0,0,0),50,2)
    def at(s,t):
        K=s.k;T=np.array([k[0] for k in K]);V=np.array([[*k[1],*k[2],k[3],k[4],*k[5]] for k in K],float);n=len(T)
        i=int(np.clip(np.searchsorted(T,t)-1,0,n-2));h=T[i+1]-T[i];u=cl((t-T[i])/h)
        def m(j):
            if j==0 or j==n-1:return np.zeros(V.shape[1])
            a=(V[j]-V[j-1])/(T[j]-T[j-1]);b=(V[j+1]-V[j])/(T[j+1]-T[j]);return np.where(a*b>0,2*a*b/(a+b+1e-12),0)
        v=(2*u**3-3*u*u+1)*V[i]+(u**3-2*u*u+u)*h*m(i)+(-2*u**3+3*u*u)*V[i+1]+(u**3-u*u)*h*m(i+1)
        sh=np.array([noise.noise((t*.55,k*9.1,0)) for k in range(6)])*np.array([.006]*3+[.004]*3)*np.linalg.norm(v[:3]-v[8:11])*.35
        s.o.location=v[:3]+sh[:3];aim(s.o,v[3:6]+sh[3:]);d=s.o.data;d.lens=v[6];d.dof.aperture_fstop=v[7];d.dof.focus_distance=(Vector(v[8:11])-s.o.location).length
def rib_verts(t,tau,ph=0,n=70,w=6):
    v=[]
    for i in range(n+1):
        a=i/n
        for k in range(w+1):
            q=(k/w-.5)*.085*(1-.25*a);v.append((.50*a,.055*math.sin(a*7+ph-tau*2.6)*a**.6+q*.4*math.sin(a*6-tau*1.3),-.10*a*a+.045*math.sin(a*9+ph-tau*3.1)*a+q))
    b=np.array(v[n*(w+1)+w//2])
    for z in range(9):
        q=(z/8-.5)*.062
        for s in range(6):
            p=b+np.array([.014*s,.004*math.sin(s+z-tau*4),q-.0011*s*s+.002*math.sin(z*3+s)]);v+=[p+(0,0,.0016),p-(0,0,.0016)]
    return np.array(v,dtype=np.float32).ravel()
# ------------------------------------------------------------------ desk world
def build_desk():
    desk();lights(1.05,.62);dressdesk();W={}
    pm=paper_mat();b=boat(pm);b.rotation_euler=(0,0,-.42);W['boat']=b;W['bv']=np.array([p.co for p in b.data.vertices]);N_,M_=28,10;T=[]
    for sd in(1,-1):
        for kind in range(3):
            for i in range(N_+1):
                for j in range(M_+1):
                    u,w=i/N_*2-1,j/M_
                    T.append((u*.825,sd*w*.825,.030) if kind==0 else (u*.80,sd*(.35+.65*w)*.80,.020) if kind==1 else (u*(1-w)*.6,sd*.13*(1-w),.012))
    W['bt']=np.array(T);W['rib']=ribbon((0,0,0),1.15)
    skip=set(D.objects)
    W['roots']=[(o,o.location.copy()) for o in D.objects if o.parent is None and o not in(b,W['rib']) and o.type in('MESH','EMPTY') and abs(o.location.x)<3.6 and -3.6<o.location.y<3.4 and o.name.split('.')[0] not in('Plane','desk')and max(o.dimensions)<20]
    pm2=paper_mat('paper2');n=pm2.node_tree.nodes;l=pm2.node_tree.links;t=next(x for x in n if x.type=='TEX_IMAGE');gm=n.new('ShaderNodeNewGeometry');mx=n.new('ShaderNodeMix');mx.data_type='RGBA';l.new(gm.outputs['Backfacing'],mx.inputs[0]);l.new(t.outputs[0],mx.inputs[6]);mx.inputs[7].default_value=(.74,.64,.45,1);l.new(mx.outputs[2],bs(pm2).inputs['Base Color'])
    tb=n.new('ShaderNodeBsdfTransparent');fm=n.new('ShaderNodeMixShader');ot=next(x for x in n if x.type=='OUTPUT_MATERIAL');old=ot.inputs[0].links[0].from_socket;l.new(tb.outputs[0],fm.inputs[1]);l.new(old,fm.inputs[2]);l.new(fm.outputs[0],ot.inputs[0]);W['fade']=fm.inputs[0]
    sh=sheet(pm2);W['sheet']=sh;v=np.array([p.co for p in sh.data.vertices]);W['flat']=v
    pre=set(D.objects);lk=lake();W['lake']=lk;W['lkv']=np.array([p.co for p in lk.data.vertices]);city();new=[o for o in D.objects if o not in pre and o is not lk]
    W['trees']=[(o,o.scale.copy(),o.location.copy()) for o in new if o.name.startswith('tree')];M=[]
    bpy.context.view_layer.update()
    for o in new:
        if o.name.startswith('tree'):continue
        if o.type=='CURVE':
            me=D.meshes.new_from_object(o.evaluated_get(C.evaluated_depsgraph_get()));q=link(D.objects.new('ohm',me));q.matrix_world=o.matrix_world.copy();D.objects.remove(o);o=q;bpy.context.view_layer.update()
        o.data.transform(o.matrix_world);o.matrix_world=Matrix();a=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',a);M.append((o,a.reshape(-1,3)))
    W['city']=M;return W
def fold1(c,phi,w,k):
    """accordion coordinate: 4 panels width w; phi 0 flat .. pi stacked"""
    out=np.zeros_like(c);z=np.zeros_like(c);x=0;h=0;tot=0;pos=[]
    for j in range(4):
        a=phi if j%2 else 0.;d=(math.cos(a),math.sin(a));pos.append((x,h,d));x+=w*d[0];h+=w*d[1]*k
    lo=min([p[0] for p in pos]+[x]);hi=max([p[0] for p in pos]+[x]+[p[0]+w*p[2][0] for p in pos]);mid=(lo+hi)/2
    j=np.clip(np.floor((c+2*w)/w).astype(int),0,3);u=c+2*w-j*w
    for q in range(4):
        m=j==q;p=pos[q];out[m]=p[0]+u[m]*p[2][0]-mid;z[m]=p[1]+u[m]*p[2][1]*k+q*.012*(phi>.02)
    return out,z
C0=np.array(P(1000,560))
def wave(x,y,s):
    d=np.hypot(x-C0[0],y-C0[1]);return back((s-5.1-d*.36)/1.15)
def desk_state(W,s,tau):
    """s = story time 0 (paper boat) .. 9 (city complete)"""
    b=W['boat'];fl=seg(s,2.9,3.55);hop=.16*math.sin(math.pi*cl((s-2.35)/.55))**2 if 2.35<s<2.9 else 0
    b.hide_render=s>3.72;q=W['bv']*(1-fl)+W['bt']*fl;q[:,2]+=.10*math.sin(math.pi*fl)*np.abs(q[:,1]);b.data.vertices.foreach_set('co',q.astype(np.float32).ravel());b.data.update();b.scale=(.95+.05*fl,)*3;b.location=(0,0,hop+.004);b.rotation_euler=(.018*math.sin(tau*1.7),.012*math.sin(tau*1.3),-.42*(1-fl))
    # ribbon leaves the mast and becomes the canopy of the last boat
    r=W['rib'];r.data.vertices.foreach_set('co',rib_verts(0,tau));r.data.update();g=seg(s,2.9,8.6);e=Vector((1.246,2.118,.115));st=Vector((0,0,1.045*b.scale[2]/.95*.95+hop))
    if s<2.9:r.location=Vector((0,0,.995+hop));r.scale=(1.15,)*3
    else:
        a=Vector((0,0,.995));r.location=a.lerp(e,g)+Vector((-.5*math.sin(math.pi*g),0,1.15*math.sin(math.pi*g**.8)));k=1.15*(1-g)+.13*g;r.scale=(k,)*3
    r.rotation_euler=(0,.25*math.sin(math.pi*g)*math.sin(tau*2),-.42*(1-g)+1.2*math.sin(math.pi*g));r.hide_render=s>8.55
    # map unfolds
    sh=W['sheet'];sh.hide_render=s<3.44;W['fade'].default_value=seg(s,3.44,3.70);f=W['flat'];w=S/4;py=math.pi*(1-seg(s,3.66,4.62));px=math.pi*(1-seg(s,4.08,5.12));X,zx=fold1(f[:,0],px,w,.42);Y,zy=fold1(f[:,1],py,w,.42)
    # the cross-over is rendered as two clean passes and blended by fixfold.py (stacked see-through layers render black)
    fp=os.environ.get('FOLDPASS')
    if fp=='boat':sh.hide_render=True;b.hide_render=False
    if fp=='map':sh.hide_render=False;b.hide_render=True;W['fade'].default_value=1.
    co=np.stack([X,Y,f[:,2]+zx+zy],1).astype(np.float32);sh.data.vertices.foreach_set('co',co.ravel());sh.data.update()
    # props slide out of the way
    ex=max(np.abs(X).max(),.9);ey=max(np.abs(Y).max(),.9);k=seg(s,3.7,4.9)
    for o,l in W['roots']:
        m=max(abs(l.x)/3.75,abs(l.y)/3.75,.12);q=l*(1/m if m<1 else 1);o.location=l.lerp(Vector((q.x,q.y,l.z)),k)
    # city
    for o,a in W['city']:
        g_=wave(a[:,0],a[:,1],s).astype(np.float32);q=a.copy();q[:,2]=np.where(g_<.01,-.6,.012+(a[:,2]-.012)*g_);o.hide_render=s<5.05;o.data.vertices.foreach_set('co',q.ravel());o.data.update()
    for o,sc,l in W['trees']:
        g_=float(wave(l.x,l.y,s-.25));o.hide_render=g_<.02;o.scale=sc*max(g_,.001)
    lk=W['lake'];lf=seg(s,5.1,7.1);lk.hide_render=lf<.01;c=np.array([*P(2180,560),.0]);q=W['lkv'].copy();n=160;ang=np.arctan2(q[:,1]-c[1],q[:,0]-c[0]);rr=lf*(1+.10*(1-lf)*np.sin(ang*5+1)+.07*(1-lf)*np.sin(ang*9));q[:,0]=c[0]+(q[:,0]-c[0])*rr;q[:,1]=c[1]+(q[:,1]-c[1])*rr;q[:,2]=.013+(q[:,2]-.008)*(.45+.55*lf);lk.data.vertices.foreach_set('co',q.astype(np.float32).ravel());lk.data.update()
    for nn in D.materials['water'].node_tree.nodes:
        if nn.type=='TEX_NOISE':nn.noise_dimensions='4D';nn.inputs['W'].default_value=tau*.35
HOME=((.45,-6.3,2.45),(.05,-.12,.42),56,.45,(0,-.25,.55))
KS1=[(0,*HOME),(2.7,(.34,-5.3,2.15),(.03,-.05,.45),54,.42,(0,-.25,.5)),(5.0,(.9,-5.7,4.1),(.1,.45,.25),38,.7,(0,.2,.1)),(7.6,(1.6,-1.9,2.2),(.45,1.95,.25),34,.55,(.5,1.9,.2)),(10.0,(1.70,.55,.66),(.72,2.3,.24),31,.5,(.9,2.1,.2)),(12.4,(1.44,1.58,.17),(1.14,2.6,.15),30,.35,(1.246,2.118,.1))]
KS5=[(0,(1.44,1.58,.17),(1.14,2.6,.15),30,.35,(1.246,2.118,.1)),(2.1,(1.9,.0,1.15),(.5,2.1,.25),32,.5,(.7,2.0,.2)),(4.3,(.7,-5.4,3.9),(.1,.4,.25),38,.7,(0,.2,.1)),(6.4,*HOME),(8.0,*HOME)]
# ------------------------------------------------------------------ lake world
def runpose(p):
    d={}
    for s,ph in(('L',p),('R',p+math.pi)):
        c,sn=math.cos(ph),math.sin(ph);d['th'+s]=(-14-36*c,0,0);d['shn'+s]=(24+70*max(0,-sn)**1.2+8*c,0,0);d['ft'+s]=(8-16*c+14*max(0,-sn),0,0);o=-1 if s=='L' else 1
        d['ua'+s]=(4+40*c,16*o,0);d['fa'+s]=(-78+12*c,0,0)
    d['pel']=(8,0,5*math.cos(p));d['spine']=(5,0,-6*math.cos(p));d['chest']=(4,0,-7*math.cos(p));d['head']=(-9,0,8*math.cos(p));return d
def scarf(tails,tau,wind=1):
    for q,(s,ph,L) in zip(tails,((-1,0,.80),(1,1.3,.62))):
        v=[];n=50;w=8;p=ph-tau*9
        for i in range(n+1):
            t=i/n
            for k in range(w+1):
                a=(k/w-.5)*.15;v.append((s*.035+.42*t*(1-.25*s)*wind+.05*math.sin(t*5+p)*t+a*.35*math.sin(t*4+p),.06+t*L*(.93*wind+.12*(1-wind)),1.375-(.10+.42*(1-wind))*t+.085*math.sin(t*8.5+p)*t**.7*(.25+.75*wind)+a*.95+.012*math.sin(k*1.8)))
        q.data.vertices.foreach_set('co',np.array(v,np.float32).ravel());q.data.update()
def watertick(tau):
    for nn in D.materials['lakew'].node_tree.nodes:
        if nn.type=='TEX_NOISE':nn.noise_dimensions='4D';nn.inputs['W'].default_value=tau*.45
def flock(tau,v=(0,1.1,.06)):
    for i,o in enumerate(x for x in D.objects if x.name.startswith('bird')):
        if 'b0' not in o:o['b0']=list(o.location)
        b=o['b0'];o.location=[b[k]+v[k]*tau for k in range(3)];f=math.sin(tau*6.5+i*.8);m=o.data.vertices
        for j in(2,4):m[j].co.z=.16*f
        for j in(3,5):m[j].co.z=.12+.42*math.sin(tau*6.5+i*.8-.5)
def geese(c,n,sc):
    m=mat('goose',(.16,.15,.145),.85);wm=mat('gooseb',(.05,.05,.05),.8);random.seed(3)
    for i in range(n):
        k=(i+1)//2*(1 if i%2 else -1);v=[];f=[];S_=10
        for a in range(17):   # body, neck, bill along +Y
            u=a/16;yy=-.42+1.05*u;rr=.02+.105*math.exp(-((u-.36)/.20)**2)+.032*(u>.55)*(1-(u-.55)*.6)+.012*math.exp(-((u-.90)/.05)**2)
            if u>.95:rr=.010
            for q in range(S_):t=2*math.pi*q/S_;v.append((rr*math.cos(t)*(1.6 if u<.10 else 1),yy,rr*math.sin(t)*(.4 if u<.10 else .9)))
        for a in range(16):
            for q in range(S_):f.append((a*S_+q,a*S_+(q+1)%S_,(a+1)*S_+(q+1)%S_,(a+1)*S_+q))
        nb=len(v);nf=len(f)
        for sd in(-1,1):
            b=len(v)
            for j in range(11):
                u=j/10;ch=.30*(1-.25*u)*(1-u**6*.75);le=.16+.10*math.sin(u*2.4)-.26*u*u
                for z in range(4):v.append((sd*(.05+.90*u),le-ch*z/3-(.03*(j%2) if z==3 and u>.5 else 0),0))
            for j in range(10):
                for z in range(3):f.append((b+4*j+z,b+4*j+z+1,b+4*j+z+5,b+4*j+z+4))
        o=mesh('goosef',v,f,m,True);o.data.materials.append(wm)
        for z,p in enumerate(o.data.polygons):
            if z<nf and z//S_>=10 or z>=nf and ((z-nf)%30)//3>=6:p.material_index=1
        o['nb']=nb;o['b0']=[c[0]+k*.95+random.uniform(-.1,.1),c[1]-abs(k)*1.05,c[2]+random.uniform(-.12,.12)];o['ph']=random.uniform(0,1.4)+abs(k)*.5;o.scale=(sc,)*3
def flock2(W,tau,v):
    for o in D.objects:
        if not o.name.startswith('goosef'):continue
        b=o['b0'];p=tau*2*math.pi*1.35+o['ph'];o.location=[b[k]+v[k]*tau for k in range(3)];o.location.z+=-.035*math.sin(p);o.rotation_euler=(.03,0,-math.atan2(v[0],v[1]));n=o['nb'];V=o.data.vertices
        for q in range(88):
            u=(q%44)//4/10;V[n+q].co.z=.04+.95*(.50*math.sin(p)*u*(.55+.45*u)+.13*u*math.sin(p-1.1)*u*2)+.03*math.sin(u*3.1)-.02*(q%4)
        o.data.update()
def sunlight(e,d):
    s=D.lights.new('s','SUN');s.energy=e;s.angle=.11;s.color=(1,.51,.28);o=link(D.objects.new('s',s));o.rotation_euler=Vector(d).to_track_quat('-Z','Y').to_euler();o.visible_glossy=False
def build_run():
    world('qwantani_dusk_2_puresky',.42,rot=2.0);water();hills();promenade();fog(.015,col=(1,.93,.86));trees_=globals()['ltrees']
    trees_([(-6.5,1,1.3,2),(-6.5,9,1.25,0),(-7.6,17,1.5,1.3),(-6.4,25,1.2,2.6),(-7.5,34,1.6,4),(-6.6,45,1.4,5),(-7.4,58,1.6,.6)])
    W={};g=girl();g.scale=(.84,)*3;g.rotation_euler=(0,0,math.pi-.05);W['g']=g;W['t']=[o for o in D.objects if o.name.startswith('tail')]
    b=pedalboat();b.location=(3.15,13.2,-.56);b.rotation_euler=(0,.015,math.pi-.35);W['b']=b;p=grandpa();p.parent=b;p.location=(.29,.36,-.36);W['p']=p
    sunlight(3.2,(-.55,-.80,-.16));lifeC()
    leaves(220,(-4.1,-.05),(-9,0),0,9,.045);geese((2.2,20,6.0),9,1.0);return W
def build_out():
    world('qwantani_dusk_2_puresky',.38,rot=2.0);water();hills();fog(.011,col=(1,.92,.84));g_=emis('globe',(1,.60,.27),60)
    for i in range(16):x=-34+i*4.6;ball(g_,(x,62+.25*x,2.7),(.17,)*3);lathe('p',[(.05,-.6),(.05,2.6)],mat('ir',(.02,.02,.02)),8,(x,62+.25*x,0))
    ltrees([(-30,66,2,0),(-22,66,2.6,1.3),(-13,69,2.2,2.6),(-4,70,2.7,4),(7,72,2.1,5),(16,75,2.5,.6),(26,78,2.3,2)])
    W={};b=pedalboat();W['b']=b;p=grandpa();p.parent=b;p.location=(.29,.36,-.36);g=girl();g.parent=b;g.scale=(.84,)*3;g.location=(-.29,.33,-.24);W.update(p=p,g=g,t=[o for o in D.objects if o.name.startswith('tail')])
    sunlight(4,(-.22,-1,-.12));W['w']=wake((0,0),math.pi-.22);leaves(120,(-3,3),(-5,6),-.615,4,.045)
    W['d']=[(q,q.location.copy()) for q in(duck((-1.75,2.6,-.62),2.6,1),duck((-2.35,3.6,-.62),2.9,1),duck((2.1,5.2,-.62),2.4,1))];geese((.35,1.5,4.6),9,1.0);return W
KS3=[(0,(-.45,-7.6,1.0),(.25,4,1.55),36,1.5,(-.9,-2.6,1)),(3.0,(-.35,-.6,1.02),(.28,9,1.6),36,1.5,(-.85,4.55,1)),(5.4,(-.45,5.2,1.25),(.82,13,1.35),32,1.8,(-.45,10.3,1)),(8.4,(-.55,6.5,1.42),(1.42,13.2,1.18),30,2.4,(-.2,11.6,1.1))]
KS4=[(0,(-.75,-6.0,.55),(.10,0,.92),46,1.8,(0,-.6,.7)),(3.4,(-.55,-6.2,.80),(.12,1,1.05),43,1.9,(0,.6,.8)),(6.8,(-.2,-6.4,1.7),(.15,4,1.9),40,2.2,(.1,2.4,.8))]
def ped(tau,base):
    a=14*math.sin(tau*4.2);d=dict(base);d['thL']=(-80-a*.7,0,4);d['thR']=(-80+a*.7,0,-4);d['shnL']=(58+a,0,0);d['shnR']=(58-a,0,0);return d
def tick(sc,W,t,cm):
    cm.at(t)
    if sc=='S1':desk_state(W,min(t,9),t)
    elif sc=='S5':
        # story time runs backwards; phase of ribbon arrives back at 0 for a seamless loop
        u=cl((t-.2)/6.3);s=9.3*(1-(.55*u+.45*ss(u)));desk_state(W,cl(s,0,9),t-DUR['S5'])
    elif sc=='S3':
        g=W['g'];t0,t1=4.9,6.5;dd=2.42*(min(t,t0)+((cl(t,t0,t1)-t0)-(cl(t,t0,t1)-t0)**2/(2*(t1-t0))));y=-2.7+dd;sp=1-cl((t-t0)/(t1-t0));k=ss(cl(sp*1.25));x=-.9+.62*seg(t,3.6,6.4);ph=dd*2*math.pi/(2.42*.70)
        g.location=(x,y,.035+(.055*abs(math.sin(ph+.5))-.015)*k);wv=seg(t,6.3,7.0);br=math.sin(t*7.5)*(1-.4*seg(t,7,8.4));A_=runpose(ph);B_=dict(pel=(1,0,0),spine=(2+1.6*br,0,0),chest=(2+1.8*br,0,-6*wv),head=(-4,0,-12),thL=(-3,0,0),shnL=(4,0,0),ftL=(0,0,0),thR=(2,0,0),shnR=(3,0,0),ftR=(0,0,0),uaL=(6,-10,0),faL=(-16,0,0),uaR=(4-140*wv,10+16*wv,0),faR=(-18-8*wv,16*math.sin(t*8)*wv,0))
        pose(g,**{n_:tuple(A_[n_][i]*k+B_[n_][i]*(1-k) for i in range(3)) for n_ in A_});g.rotation_euler=(0,0,math.pi-.05-.62*seg(t,5.6,6.9));scarf(W['t'],t*(1) if k>.99 else W.setdefault('ts',t0+0)+(dd-2.42*t0)/2.42+.35*(t-t0),.35+.65*k)
        b=W['b'];b.location.z=-.56+.018*math.sin(t*1.6);b.rotation_euler[0]=.012*math.sin(t*1.3);w=seg(t,2.6,3.6);k=18*math.sin(t*7)*w
        pose(W['p'],**{**SIT,'head':(-4,0,-34*w),'uaR':(-34-118*w,8+12*w,0),'faR':(-38+14*w,k,8+k)});watertick(t);flock2(W,t,(-.12,1.5,.10))
    else:
        b=W['b'];y=.10*t+.055*t*t;b.location=(.02*t,y,-.56+.02*math.sin(t*1.5));b.rotation_euler=(.012*math.sin(t*1.7),-.02+.018*math.sin(t*1.1),math.pi-.22+.02*t);W['w'].location=(b.location.x,y,-.603);up=seg(t,1.2,2.2)*(1-seg(t,4.4,5.4));ln=seg(t,4.6,5.8)
        pose(W['g'],**ped(t+.4,{**SIT,'head':(-4-10*up,0,22-16*up+8*ln),'chest':(6,-9*ln,0),'uaR':(-34-88*up,8+14*up,0),'faR':(-38+26*up,0,0)}));pose(W['p'],**ped(t,{**SIT,'head':(-4-9*up,0,-20*(1-up)-12*ln)}));scarf(W['t'],t*.45,.42)
        for i,(q,l) in enumerate(W['d']):q.location=(l.x+.05*t*(-1 if i<2 else 1),l.y+.16*t,l.z+.01*math.sin(t*2+i))
        watertick(t);flock2(W,t,(.05,3.1,.33))
EXP={'S1':.5,'S5':.5,'S3':.6,'S4':.6}
import lakeset;ltrees=lakeset.trees
def main(sc,fps,w,h,spp,out,only=None):
    reset()
    W=build_desk() if sc in('S1','S5') else build_run() if sc=='S3' else build_out();cm=Cam({'S1':KS1,'S5':KS5,'S3':KS3,'S4':KS4}[sc]);C.scene.render.use_persistent_data=True;os.makedirs(out,exist_ok=True)
    N=round(DUR[sc]*fps);fr=[round(float(x)*fps) for x in only.split(',')] if only else range(N)
    for i in fr:
        p=f'{out}/{sc}_{i:04d}.png'
        if os.path.exists(p) and not only:continue
        tick(sc,W,i/fps,cm);bpy.context.view_layer.update();C.scene.cycles.seed=i;render(p,w,h,spp,exp=EXP[sc])
if __name__=='__main__':
    a=sys.argv;main(a[1],float(a[2]),int(a[3]),int(a[4]),int(a[5]),a[6],a[7] if len(a)>7 else None)
