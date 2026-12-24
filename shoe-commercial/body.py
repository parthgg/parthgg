"""Runner's anatomy: CC0 MakeHuman base topology (geometry only) shaped to a lean athlete; skinned to a 3-bone leg."""
import numpy as np,gzip,json,os,bpy
G=os.environ.get('MHDIR','/tmp/claude-0/s/839492634861/scratchpad/mh/geom/data')
def load():
    V=[];F=[];grp=None;keep=[]
    for l in open(G+'/3dobjs/base.obj'):
        if l.startswith('v '):V.append([float(q) for q in l.split()[1:4]])
        elif l.startswith('g '):grp=l.split()[1]
        elif l.startswith('f ') and grp=='body':F.append([int(q.split('/')[0])-1 for q in l.split()[1:]])
    V=np.array(V)
    def tg(p,w):
        for l in gzip.open(f'{G}/targets/{p}.target.gz','rt'):
            q=l.split()
            if len(q)==4 and q[0]!='#':V[int(q[0])]+=w*np.array([float(k) for k in q[1:]])
    tg('macrodetails/african-male-young',.6);tg('macrodetails/caucasian-male-young',.4);tg('macrodetails/universal-male-young-maxmuscle-averageweight',.45);tg('macrodetails/universal-male-young-maxmuscle-minweight',.45);tg('macrodetails/universal-male-young-averagemuscle-minweight',.10)
    tg('macrodetails/proportions/male-young-maxmuscle-averageweight-idealproportions',.7)
    for s in'lr':tg(f'legs/{s}-lowerleg-muscle-incr',.55);tg(f'legs/{s}-upperleg-muscle-incr',.35)
    for sd in'lr':
        for nm,w_ in(('upperarm-muscle-incr',.45),('upperarm-shoulder-muscle-incr',.55),('lowerarm-muscle-incr',.55),('upperarm-fat-decr',.35),('lowerarm-fat-decr',.3)):tg(f'arms/{sd}-{nm}',w_)
    tg('torso/torso-muscle-dorsi-incr',.6);tg('torso/torso-muscle-pectoral-incr',.35);tg('torso/torso-vshape-incr',.35);tg('stomach/stomach-tone-incr',.5);tg('neck/measure-neck-circ-incr',.25)
    J=json.load(open(G+'/rigs/standard/rig.default.json'));W=json.load(open(G+'/rigs/standard/weights.default.json'))
    return V,F,J,W

def nrm(v):return v/(np.linalg.norm(v)+1e-12)
def basis(d,fwd=np.array([1.,0,0])):
    z=nrm(d);x=nrm(fwd-z*(fwd@z));return np.stack([x,np.cross(z,x),z],1)
def q_of(R):
    from scipy.spatial.transform import Rotation as Ro;return Ro.from_matrix(R).as_quat()
def slerp_apply(Ra,Rb,w,P):
    """rotate each point by the shortest-arc blend of two rotations (keeps muscle volume at the joint)"""
    a,b=q_of(Ra),q_of(Rb);c=a@b
    if c<0:b,c=-b,-c
    th=np.arccos(min(c,1.));w=w[:,None]
    q=a*(1-w)+b*w if th<1e-4 else (np.sin((1-w)*th)*a+np.sin(w*th)*b)/np.sin(th)
    q/=np.linalg.norm(q,axis=1)[:,None];u,s_=q[:,:3],q[:,3:];t=2*np.cross(u,P);return P+s_*t+np.cross(u,t)
class Runner:
    def __init__(s,mats,sides='RL',shorts=True,full=False):
        V,F,J,W=load();V=V[:,[2,0,1]]*10.;s.V=V                                    # -> cm, x forward, y left, z up
        cur=None;cube={}
        for l in open(G+'/3dobjs/base.obj'):
            if l.startswith('g '):cur=l.split()[1]
            elif l.startswith('f ') and cur.startswith('joint-') and cur in('joint-l-knee','joint-r-knee','joint-l-ankle','joint-r-ankle','joint-l-upper-leg','joint-r-upper-leg'):cube.setdefault(cur,set()).update(int(q.split('/')[0])-1 for q in l.split()[1:])
        jt=lambda n:V[list(cube['joint-'+n])].mean(0);s.extra=[];s.J={k:(jt(k.lower()+'-upper-leg'),jt(k.lower()+'-knee'),jt(k.lower()+'-ankle')) for k in'RL'}
        s.Lt=np.mean([np.linalg.norm(s.J[k][1]-s.J[k][0]) for k in'RL']);s.Ls=np.mean([np.linalg.norm(s.J[k][2]-s.J[k][1]) for k in'RL'])
        n=len(V);w={(k,b):np.zeros(n) for k in'RL' for b in('t','s')}
        for name,l in W['weights'].items():
            k=name[-1] if name[-2:] in('.L','.R') else None
            if k is None:continue
            b='t' if name.startswith('upperleg') else 's' if name.startswith(('lowerleg','foot','toe')) else None
            if b:
                for i,q in l:w[k,b][int(i)]+=q
        s.w=w;F=np.array([f for f in F if len(f)==4]);lab=np.zeros(n)
        s.F=F;s.side=np.where(V[:,1]<0,'R','L');below={k:((V-s.J[k][2])@nrm(s.J[k][1]-s.J[k][2])) for k in'RL'};s.up=np.where(V[:,1]<0,below['R'],below['L'])
        leg=np.isin(s.side,list(sides));top=min(s.J[k][0][2] for k in'RL')
        ok=(s.up>11.5)&(V[:,2]<top+(24 if len(sides)==2 else 2))&leg&(np.abs(V[:,1])<34);hand=np.zeros(n,bool)
        for name,l in W['weights'].items():
            if any(q in name for q in('arm','finger','wrist','metacarpal','hand','shoulder','clavicle')):
                for i,q in l:
                    if q>.15:hand[int(i)]=True
        ok=(s.up>11.5) if full else ok&~hand
        s.full=full;s.obs=[];s.args=[];s.rig(W,n,cube)
        if full:V[:]=s.V=s.tone(V,F)
        def make(name,mask,mat,push=None,lv=2):
            f=F[mask[F].all(1)];ids,inv=np.unique(f,return_inverse=True);f=inv.reshape(-1,4);P=V[ids]
            m=bpy.data.meshes.new(name);m.from_pydata(P.tolist(),[],f.tolist());m.polygons.foreach_set('use_smooth',np.ones(len(f),bool));a=m.attributes.new('rest','FLOAT_VECTOR','POINT');a.data.foreach_set('vector',P.ravel().astype('f'));m.materials.append(mat);m.update()
            o=bpy.data.objects.new(name,m);bpy.context.collection.objects.link(o);N=np.empty(len(P)*3,'f');m.vertices.foreach_get('normal',N);N=N.reshape(-1,3).astype(float)
            R=P.copy()
            if push:R=push(P,N,ids)
            mc=o.modifiers.new('mc','MESH_CACHE');sb=o.modifiers.new('sub','SUBSURF');sb.levels=lv;sb.render_levels=lv;s.obs.append(dict(o=o,ids=ids,rest=R,fr=[],mc=mc,name=name));return o
        s.skin=make('skin_body',ok,mats['skin'],None,3 if full else 2);s.top=top
        ids=s.obs[0]['ids'];a=s.skin.data.attributes.new('tone','FLOAT_COLOR','POINT');z=np.zeros(len(ids));sh=np.clip(s.w['R','s']+s.w['L','s'],0,1)[ids];P=V[ids]
        joint=lambda q,r:np.exp(-(np.linalg.norm(P-q,axis=1)/r)**2);red=sum((joint(s.pv[b+'.'+k],r) for k in'RL' for b,r in(('lowerarm01',5.),*((f'finger{i}-{j}',1.1) for i in range(1,6) for j in(1,2)))),z)+sum(joint(s.J[k][1]+np.array([4.,0,0]),6.) for k in'RL')
        vein=np.clip(s.wb('lowerarm','wrist')[ids]+.55*s.wb('upperarm')[ids]+.45*sh+.3*s.wb('finger')[ids],0,1);a.data.foreach_set('color',np.stack([vein,np.clip(red,0,1),np.clip(.5+(s.cav[ids] if full else z)*.8,0,1),s.scalp(P)*(s.wb('neck03','head')[ids]>.5)],1).ravel().astype('f'))
        # garments: loose patterns around the body in its rest stance. cloth.py drapes them with real cloth physics, the materials cut the exact hems
        if full:
            def drape(P,N,ids):
                z=P[:,2];low=np.clip((50-z)/40,0,1);return P+N*(.45+2.1*low)[:,None]
            make('singlet',(V[:,2]>1.)&(s.wb('neck02','neck03','head')<.5)&(s.wb('upperarm','lowerarm','wrist','finger')<.75),mats['singlet'],drape,2)
        if shorts:
            s.hem=hem=top-25.
            def push(P,N,ids):
                t=np.clip((top+12-P[:,2])/38,0,1);N=N.copy();N[:,2]*=.2;N/=np.linalg.norm(N,axis=1)[:,None]+1e-9;inner=np.clip(1-np.abs(P[:,1])/6.,0,1)
                return P+N*((.35+3.6*t**1.2)*(1-.8*inner))[:,None]
            make('shorts',(V[:,2]>hem-3)&(V[:,2]<top+16)&leg&(~hand),mats['cloth'],push,2)
    # ---------------------------------------------------------------- upper body: spine, neck, shoulders, arms, hands
    CH=['root','spine05','spine04','spine03','spine02','spine01','neck01','neck02','neck03','head']
    def rig(s,W,n,cube):
        c={}
        for l in open(G+'/3dobjs/base.obj'):
            if l.startswith('g '):cur=l.split()[1]
            elif l.startswith('f ') and cur.startswith('joint-'):c.setdefault(cur[6:],set()).update(int(q.split('/')[0])-1 for q in l.split()[1:])
        jt=lambda k:s.V[list(c[k])].mean(0);pv={'root':(s.J['R'][0]+s.J['L'][0])/2,'spine05':jt('pelvis'),'spine04':jt('spine-4'),'spine03':jt('spine-3'),'spine02':jt('spine-2'),'spine01':jt('spine-1'),'neck01':jt('neck'),'head':jt('head')}
        pv['neck02']=pv['neck01']*2/3+pv['head']/3;pv['neck03']=pv['neck01']/3+pv['head']*2/3;par={b:a for a,b in zip(s.CH,s.CH[1:])}
        for k,e in(('R','r'),('L','l')):
            for b,j,p in(('clavicle','clavicle','spine01'),('shoulder01','scapula','clavicle.'+k),('upperarm01','shoulder','shoulder01.'+k),('upperarm02','shoulder','shoulder01.'+k),('lowerarm01','elbow','upperarm02.'+k),('lowerarm02','elbow','upperarm02.'+k),('wrist','hand','lowerarm02.'+k)):pv[b+'.'+k]=jt(f'{e}-{j}');par[b+'.'+k]=p
            for i in range(1,6):
                for q in range(1,4):b=f'finger{i}-{q}.{k}';pv[b]=jt(f'{e}-finger-{i}-{q}');par[b]=f'finger{i}-{q-1}.{k}' if q>1 else 'wrist.'+k
                pv[f'tip{i}.{k}']=jt(f'{e}-finger-{i}-4')
        s.pv,s.par=pv,par;s.B=[b for b in pv if not b.startswith('tip')];ix={b:i for i,b in enumerate(s.B)};w=np.zeros((n,len(s.B)))
        for nm,l in W['weights'].items():
            b=nm
            if b not in ix:
                if b.startswith('metacarpal'):b='wrist'+b[-2:]
                elif b.startswith('breast'):b='spine02'
                elif b.startswith(('pelvis','upperleg','lowerleg','foot','toe','root')):b='root'
                else:b='head'
            i=[int(q[0]) for q in l];np.add.at(w[:,ix[b]],i,[q[1] for q in l])
        w[w.sum(1)<1e-6,0]=1;s.W=w/w.sum(1)[:,None];s.ix=ix
    def scalp(s,P):
        '''1 inside the hairline: nape and temples, free of the ears'''
        x,y,z=P.T;d=z-79.5-np.maximum(x-3,0);d=np.minimum(d,(7.4-np.abs(y))*2+20*np.clip((z-86)/3,0,1));return np.clip(d/1.6,0,1)
    def crophair(s,n=60000,seed=3):
        '''short cropped hair: real curling strands, faded at the nape and temples'''
        f=s.F[((s.wb('neck03','head')>.5)&(s.V[:,2]>77))[s.F].all(1)];Q=s.V[f];nr=np.cross(Q[:,2]-Q[:,0],Q[:,3]-Q[:,1]);ar=np.linalg.norm(nr,axis=1);nr/=ar[:,None]+1e-9;r=np.random.default_rng(seed);i=r.choice(len(f),n*2,p=ar/ar.sum());u,v=r.random((2,n*2,1));q=Q[i];P=(q[:,0]*(1-u)+q[:,1]*u)*(1-v)+(q[:,3]*(1-u)+q[:,2]*u)*v;N=nr[i]
        c=np.array([5.,0,86.]);N*=np.sign((N*(P-c)).sum(1))[:,None];N=N*.45+(P-c)/np.linalg.norm(P-c,axis=1)[:,None]*.55;d=s.scalp(P);k=(r.random(len(P))<d*1.05)&(np.linalg.norm((P-c)/[10.5,8.2,10.5],axis=1)>.72);P,N,d=P[k][:n],N[k][:n],d[k][:n];n=len(P)
        z=P[:,2];L=(.25+1.35*np.clip((z-81)/9,0,1))*r.uniform(.7,1.25,n);a=np.cross(N,r.normal(size=(n,3)));a/=np.linalg.norm(a,axis=1)[:,None];b=np.cross(N,a);m=7;t=np.linspace(0,1,m);cr=.24*np.clip(L/1.1,0,1);g=(P/.8).round();ph=(np.sin(g@np.array([12.9,78.2,37.7]))*43758.5%1)*6.28+r.normal(0,.5,n)                        # neighbouring strands curl together into small clumps
        X=np.stack([P-N*.15+N*((L*.8*q)[:,None])+(a*np.cos(ph+q*8.5)[:,None]+b*np.sin(ph+q*8.5)[:,None])*(cr*q**.6)[:,None]+a*(L*.25*q*q)[:,None] for q in t],1)-s.pv['head']
        c=bpy.data.hair_curves.new('crop');c.add_curves([m]*n);c.attributes['position'].data.foreach_set('vector',X.ravel().astype('f'));ra=c.attributes.get('radius') or c.attributes.new('radius','FLOAT','POINT');ra.data.foreach_set('value',np.tile(np.linspace(.0068,.0025,m),n).astype('f'))
        mt=bpy.data.materials.new('crop');mt.use_nodes=True;nt=mt.node_tree;nt.nodes.clear();h=nt.nodes.new('ShaderNodeBsdfHairPrincipled');h.parametrization='MELANIN';h.inputs['Melanin'].default_value=1.;h.inputs['Roughness'].default_value=.55;h.inputs['Radial Roughness'].default_value=.45;h.inputs['Random Color'].default_value=.3;ou=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(h.outputs[0],ou.inputs[0]);c.materials.append(mt)
        o=bpy.data.objects.new('crop',c);bpy.context.collection.objects.link(o);o.rotation_mode='QUATERNION';s.crop=o;return o
    def hairkey(s,f):
        from mathutils import Matrix
        R,p=s.TU['head'];q=Matrix(R.tolist()).to_quaternion();L=getattr(s,'_hq',None)
        if L is not None and L.dot(q)<0:q.negate()
        s._hq=q.copy();s.crop.location=p;s.crop.rotation_quaternion=q;s.crop.keyframe_insert('location',frame=f);s.crop.keyframe_insert('rotation_quaternion',frame=f)
    def wb(s,*ks):return sum(s.W[:,i] for b,i in s.ix.items() if b.startswith(ks))
    def tone(s,V,F):
        """muscle definition: exaggerate mid-scale relief of arms, shoulders, back and legs (not face or hands)"""
        import scipy.sparse as sp
        n=len(V);e=np.concatenate([F[:,[i,(i+1)%4]] for i in range(4)]);A=sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)).tocsr();A=((A+A.T)>0).astype(float);d=np.asarray(A.sum(1)).ravel();D=sp.diags(1/np.maximum(d,1))@A;U=V.copy()
        for _ in range(9):U=.5*U+.5*(D@U)
        U[d==0]=V[d==0];fn=np.cross(V[F[:,2]]-V[F[:,0]],V[F[:,3]]-V[F[:,1]]);N=np.zeros_like(V)
        for i in range(4):np.add.at(N,F[:,i],fn)
        N/=np.linalg.norm(N,axis=1)[:,None]+1e-9;s.cav=((V-U)*N).sum(1);k=.75*np.clip(s.wb('upperarm','lowerarm','shoulder','clavicle','spine01','spine02'),0,1)+.30*np.clip(s.w['R','t']+s.w['L','t']+s.w['R','s']+s.w['L','s'],0,1)*(s.up>18)
        for _ in range(3):k=.5*k+.5*(D@k)
        dl=V-U;m=np.linalg.norm(dl,axis=1);k=k*np.minimum(1,.9/np.maximum(m,1e-6));return V+dl*k[:,None]
    def upper(s,Rp,hipc,u):
        """world rotation + position of each upper-body bone. u: spine/neck=(pitch,yaw,roll); arm R/L=(swing,abduct,elbow,inward,pronate,curl)"""
        from scipy.spatial.transform import Rotation as Ro
        E=lambda p,y,r:Ro.from_euler('zyx',[y,p,r],degrees=True);pv=s.pv;T={'root':(Rp,np.array(hipc,float))};at=lambda p,b:T[p][0]@(pv[b]-pv[p])+T[p][1]
        sp,nk=np.array(u.get('spine',(0,0,0)),float),np.array(u.get('neck',(0,0,0)),float)
        for b,f in zip(s.CH[1:],(.12,.2,.24,.24,.2)):p=s.par[b];T[b]=(T[p][0]@E(*(sp*f)).as_matrix(),at(p,b))
        for b,f in zip(s.CH[6:],(.2,.22,.23,.35)):p=s.par[b];T[b]=(T[p][0]@E(*(nk*f)).as_matrix(),at(p,b))
        C=T['spine01'][0];rv=lambda q,t:Ro.from_rotvec(q*t).as_matrix()
        for k,sg in(('R',-1.),('L',1.)):
            sw,ab,el,inn,pr,cu=u.get(k,(0,38,18,0,0,12));a,b_,e,i=np.radians([sw,ab,el,inn]);out=np.array([0,sg,0.]);f=np.array([np.cos(a),0,np.sin(a)]);d=np.array([np.sin(a),0,-np.cos(a)]);U=nrm(d*np.cos(b_)+out*np.sin(b_))
            f=nrm(f*np.cos(i)-out*np.sin(i));f=nrm(f-U*(f@U));Vv=np.cos(e)*U+np.sin(e)*f;hg=np.cross(U,f)
            S,El,H=(pv[q+'.'+k] for q in('upperarm01','lowerarm01','wrist'));u0,v0=nrm(El-S),nrm(H-El);h0=nrm(np.cross(u0,np.array([1.,0,0])-u0*u0[0]));h1=nrm(h0-v0*(h0@v0));h2=nrm(hg-Vv*(hg@Vv));h3=nrm(h0-u0*(h0@u0));bs=lambda z,x:np.stack([x,np.cross(z,x),z],1)
            Ru=C@bs(U,hg)@bs(u0,h3).T;Rf=C@bs(Vv,h2)@bs(v0,h1).T;ax=np.cross(u0,U);an=np.arctan2(np.linalg.norm(ax),u0@U);ax=nrm(ax);sw_=lambda q:rv(ax,an*q)          # swing without twist
            tw=Ro.from_matrix((C@sw_(1)).T@Ru).as_rotvec()
            for b,R_ in(('clavicle',C@sw_(.10)),('shoulder01',C@sw_(.34)),('upperarm01',C@sw_(1)@rv(tw,.45)),('upperarm02',Ru),('lowerarm01',Rf),('lowerarm02',Rf@rv(v0,np.radians(pr)*sg*.55)),('wrist',Rf@rv(v0,np.radians(pr)*sg))):
                b+='.'+k;T[b]=(R_,at(s.par[b],b))
            kn=[pv[f'finger{q}-1.{k}'] for q in range(2,6)];dr=nrm(pv[f'finger3-2.{k}']-kn[1]);lat=nrm(kn[3]-kn[0]);pn=nrm(np.cross(dr,lat));tip=pv[f'tip3.{k}']-pv[f'finger3-3.{k}'];pn=pn if tip@pn>0 else -pn                                                    # palm side = where the resting fingers already curl to
            for q in range(1,6):
                for j,am in enumerate((.95,1.15,.8) if q>1 else (.25,.5,.6)):
                    b=f'finger{q}-{j+1}.{k}';p=s.par[b];nx=pv[f'finger{q}-{j+2}.{k}'] if j<2 else pv[f'tip{q}.{k}'];dd=nrm(nx-pv[b]);ax_=nrm(np.cross(dd,pn));T[b]=(T[p][0]@rv(ax_,np.radians(cu)*am*(1+.09*(q-3))),at(p,b))
        return T
    def skinup(s,T,P,ids):
        """dual-quaternion skinning"""
        from scipy.spatial.transform import Rotation as Ro
        q=np.stack([Ro.from_matrix(T[b][0]).as_quat() for b in s.B])
        for i,b in enumerate(s.B):
            if b in s.par and q[i]@q[s.ix[s.par[b]]]<0:q[i]*=-1
        t=np.stack([T[b][1]-T[b][0]@s.pv[b] for b in s.B]);xyz,w=q[:,:3],q[:,3:];dv=.5*(w*t+np.cross(t,xyz));dw=-.5*(t*xyz).sum(1,keepdims=True);D=np.concatenate([q,dv,dw],1);X=s.W[ids]@D;l=np.linalg.norm(X[:,:4],axis=1)[:,None];X/=l
        v,w,dv,dw=X[:,:3],X[:,3:4],X[:,4:7],X[:,7:];return P+2*np.cross(v,np.cross(v,P)+w*P)+2*(w*dv-dw*v+np.cross(v,dv))
    def surface(s,k,lo,hi,n,seed=0):
        '''uniform random points on the actual skin surface between two heights above the ankle'''
        f=s.F;m=((s.side==k)&(s.w[k,'s']>.5)&(s.up>lo-3)&(s.up<hi+3))[f].all(1);f=f[m];Q=s.V[f];ar=np.linalg.norm(np.cross(Q[:,2]-Q[:,0],Q[:,3]-Q[:,1]),axis=1);r=np.random.default_rng(seed);i=r.choice(len(f),n,p=ar/ar.sum());u,v=r.random((2,n,1));q=Q[i];P=(q[:,0]*(1-u)+q[:,1]*u)*(1-v)+(q[:,3]*(1-u)+q[:,2]*u)*v
        h=(P-s.J[k][2])@nrm(s.J[k][1]-s.J[k][2]);return P[(h>lo)&(h<hi)]
    def profile(s,k='R',n=160,qs=np.linspace(2.5,16,28)):
        """cross-sections of the lower leg around the shin axis: radius(q,angle)"""
        h,kn,an=s.J[k];B=basis(kn-an);L=(s.surface(k,.5,19,60000)-an)@B;a=np.arange(n)/n*2*np.pi;R=[];sg=1 if k=='R' else -1
        for q in qs:
            w=np.exp(-((L[:,2]-q)/.5)**2);ang=np.arctan2(L[:,1]*sg,L[:,0]);r=np.hypot(L[:,0],L[:,1]);d=(ang[None]-a[:,None]+np.pi)%(2*np.pi)-np.pi;K=np.exp(-(d/.13)**2)*w[None];R.append((K*r[None]).sum(1)/(K.sum(1)+1e-9))
        return qs,np.array(R)
    def ik(s,hip,ank):
        d=ank-hip;L=np.linalg.norm(d);st=max(1.,L/((s.Lt+s.Ls)*.9985));l1,l2=s.Lt*st,s.Ls*st;u=d/L;c=np.clip((l1*l1+L*L-l2*l2)/(2*l1*L),-1,1);f=np.array([1.,0,0]);f=nrm(f-u*(f@u));return hip+u*l1*c+f*l1*np.sqrt(1-c*c)
    def pose(s,hipc,ank,lean=8.,yaw=0.,roll=0.,up=None,rec=True):
        """hipc: pelvis centre; ank: {'R':xyz,'L':xyz}. returns knees"""
        from scipy.spatial.transform import Rotation as Ro
        if rec:s.args.append((np.array(hipc,float),{k:np.array(v,float) for k,v in ank.items()},lean,yaw,roll,up or {}))
        Rp=Ro.from_euler('zyx',[yaw,lean,roll],degrees=True).as_matrix();c0=(s.J['R'][0]+s.J['L'][0])/2;T={};kn={}
        for k in'RL':
            h0,k0,a0=s.J[k];h=hipc+Rp@(h0-c0)
            a=ank.get(k)
            if a is None:a=h+np.array([0,0,-(s.Lt+s.Ls)*.99])
            kk=s.ik(h,a);T[k]=(h,kk,basis(kk-h)@basis(k0-h0).T,basis(a-kk)@basis(a0-k0).T);kn[k]=kk
        TU=s.upper(Rp,hipc,up or {}) if s.full else None;s.TU=TU
        for q in s.obs:
            P=q['rest'];ids=q['ids'];X=np.empty_like(P)
            for k in'RL':
                m=s.side[ids]==k
                if not m.any():continue
                h0,k0,a0=s.J[k];h,kk,Rt,Rs=T[k];wt=s.w[k,'t'][ids][m];ws=s.w[k,'s'][ids][m];leg=np.clip(wt+ws,0,1);p=P[m]
                if s.full:                                                             # a flexed hip stretches the glute flat instead of letting it balloon
                    fx=np.clip(np.arctan2((Rp.T@Rt)[0]@[0,0,-1.],(Rp.T@Rt)[2]@[0,0,1.])/1.5,0,1.15);g=np.exp(-(((p-(h0+np.array([-8.,0,-5.])))/np.array([7.,11.,11.]))**2).sum(1));p=p+np.array([3.4,0,1.2])*(fx*g)[:,None]
                lo=kk+slerp_apply(Rt,Rs,np.clip(ws/(wt+ws+1e-9),0,1),p-k0);up_=h+slerp_apply(Rp,Rt,leg,p-h0);kz=np.clip((leg-.92)/.08,0,1);kz=(kz*(p[:,2]<h0[2]-16))[:,None];X[m]=lo*kz+up_*(1-kz)
                if TU:X[m]+=(s.skinup(TU,p,ids[m])-(hipc+(p-c0)@Rp.T))*(1-leg)[:,None]
            q['fr'].append(X)
        s.T=T;return kn
    def finish(s,tag,f0=-1):
        import struct,tempfile
        for q in s.obs+s.extra:
            p=f"{os.environ.get('CACHE','/tmp/claude-0/s/839492634861/scratchpad/tex')}/{tag}_{q['name']}_{os.getpid()}.pc2";X=np.array(q['fr'],'<f4');open(p,'wb').write(struct.pack('<12siiffi',b'POINTCACHE2\0',1,X.shape[1],float(f0),1.,X.shape[0])+X.tobytes())
            mc=q['mc'];mc.cache_format='PC2';mc.filepath=p;mc.frame_start=f0;mc.interpolation='LINEAR';mc.forward_axis='POS_Y';mc.up_axis='POS_Z'
