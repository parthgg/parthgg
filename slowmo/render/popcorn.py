from common import *
U=100.
def kernel(n=40):
    a=np.linspace(0,2*np.pi,n,endpoint=False); b=np.linspace(0,np.pi,n//2+1); A,B=np.meshgrid(a,b,indexing='ij')
    d=np.stack([np.cos(B),np.sin(B)*np.cos(A),np.sin(B)*np.sin(A)],-1).reshape(-1,3)
    tp=1-.30*np.maximum(0,d[:,0])-.06*np.exp(-((d[:,0]-.75)/.12)**2); sh=1-.10*np.exp(-(d[:,1]/.35)**2)*(d[:,2]>0)*(d[:,0]>-.5)*np.clip(d[:,2],0,1)
    v=np.stack([d[:,0]*1.24,d[:,1]*tp*1.03,d[:,2]*.78*tp*sh],-1)*.0036*.98; m=n//2+1
    i,j=np.meshgrid(np.arange(n),np.arange(m-1),indexing='ij'); q=(i+1)%n
    return v,np.stack([i*m+j,i*m+j+1,q*m+j+1,q*m+j],-1).reshape(-1,4),d
def setup(w,h,spp,d):
    global D,foam,kern,hull,crumb,cam,KV,KF,KD; D=d; KV,KF,KD=kernel(); import glob; global POS; POS=np.load(sorted(glob.glob(d+'/m*.npz'))[0])['pose'][:,2:5]
    reset(w,h,spp); backdrop(col=(.010,.011,.013),rough=.2,r=70,glow=((.42,.19,.07),.09,.08,.55))
    tri=(np.zeros((3,3)),np.array([[0,1,2]])); foam,kern,hull,crumb=[setmesh(None,*tri) for _ in range(4)]
    m,nt,b=mat('foam',Roughness=.62,Subsurface_Weight=.75,Subsurface_Radius=(1.,.72,.42),Subsurface_Scale=.14,Specular_IOR_Level=.35)
    at=nt.nodes.new('ShaderNodeAttribute'); at.attribute_name='core'; mx=nt.nodes.new('ShaderNodeValToRGB'); e=mx.color_ramp.elements
    e[0].color=(.90,.83,.68,1); e[1].color=(.50,.21,.035,1); e[1].position=.95; k=e.new(.45); k.color=(.86,.70,.42,1)
    nt.links.new(at.outputs['Fac'],mx.inputs[0]); nt.links.new(mx.outputs[0],b.inputs['Base Color']); foam.data.materials.append(m)
    nz=nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=14; bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.12; bp.inputs['Distance'].default_value=.02
    la=nt.nodes.new('ShaderNodeAttribute'); la.attribute_name='loc'; nt.links.new(la.outputs['Vector'],nz.inputs['Vector']); nz.inputs['Detail'].default_value=6
    nz.inputs['Scale'].default_value=11; bp.inputs['Strength'].default_value=.45; bp.inputs['Distance'].default_value=.03; nt.links.new(bp.outputs[0],b.inputs['Normal'])
    nt.links.new(nz.outputs[0],bp.inputs['Height']); crumb.data.materials.append(m)
    m,nt,b=mat('hull',Roughness=.24,Subsurface_Weight=.35,Subsurface_Radius=(1.,.45,.1),Subsurface_Scale=.12,Coat_Weight=.5,Coat_Roughness=.1)
    at=nt.nodes.new('ShaderNodeAttribute'); at.attribute_name='tip'; mx=nt.nodes.new('ShaderNodeValToRGB'); e=mx.color_ramp.elements
    e[0].color=(.72,.27,.022,1); e[1].color=(.80,.58,.28,1); e[0].position=.35; e[1].position=.95
    nt.links.new(at.outputs['Fac'],mx.inputs[0]); nt.links.new(mx.outputs[0],b.inputs['Base Color']); kern.data.materials.append(m); hull.data.materials.append(m)
    area((-15,12,13),(0,0,3),10,4200,(.74,.86,1),sy=12); area((16,9,9),(0,0,3),7,3200,(1,.80,.58),sy=12); area((-6,-13,20),(0,0,2),9,2600)
    cam=camera((0,-22,6),(0,0,2.5),70,.55)
def frame(i):
    z=np.load(f'{D}/m{i:04d}.npz'); P=z['pose']; X=z['x']; pop=z['pop']; t=i*.003
    if 'v' in z: setmesh(foam,z['v']*U,z['f']); attr(foam.data,'core',z['c']); attr(foam.data,'loc',z['loc']*U,'FLOAT_VECTOR'); blur(foam,z['d']*U)
    foam.hide_render='v' not in z
    V=[];F=[];C=[];n=0; SV=[];SF=[];SC=[];sn=0; cv=[];cf=[];cn=0
    oct_=np.array([[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]]); of=np.array([[0,2,4],[2,1,4],[1,3,4],[3,0,4],[2,0,5],[1,2,5],[3,1,5],[0,3,5]])
    for q,p in enumerate(P):
        R=p[5:14].reshape(3,3); com=p[2:5]
        if not p[0]: rk=np.random.default_rng(100+q); V.append(KV*p[1]*rk.uniform([.88,.9,.92],[1.08,1.08,1.1])*(1+.045*np.sin(KD@rk.normal(size=3)*3.+rk.uniform(0,6))[:,None])@R.T+com); F.append(KF+n); C.append(KD[:,0]+rk.uniform(-.30,.22)); n+=len(KV); continue
        r=np.random.default_rng(q); s=r.normal(size=(6,3)); s/=np.linalg.norm(s,axis=1,keepdims=True); own=(KD@s.T).argmax(1); fo=own[KF]
        for a in range(4): # hull shards ride on the lobe that pushed them out
            keep=(fo==a).all(1)
            if keep.sum()<4: continue
            u_,inv=np.unique(KF[keep],return_inverse=True); v=KV[u_]*p[1]; c=v.mean(0); w=(X[q,:26,:3]-com)@R; j=(w@(c/np.linalg.norm(c))-.0).argmax() if a%2 else (w@c-.3*np.linalg.norm(w,axis=1)*np.linalg.norm(c)).argmax()
            g=np.clip((t-pop[q])/.02,0,1); o=w[j]/ (np.linalg.norm(w[j])+1e-9); tgt=w[j]+o*X[q,j,3]*1.02; pos=c*(1-g)+tgt*g; l=v-c
            cu=o*(-(l**2).sum(1,keepdims=True)*60*g); SV.append((pos+l+cu)@R.T+com); SF.append(inv.reshape(-1,4)+sn); SC.append(KD[u_,0]); sn+=len(u_)
        a=t-pop[q]; m=16; d=r.normal(size=(m,3)); d[:,2]=abs(d[:,2])+.4; d/=np.linalg.norm(d,axis=1,keepdims=True); sp=r.uniform(.5,2.2,(m,1)); o0=np.array(POS[q])
        k=9.; x=o0+d*sp*(1-math.exp(-k*a))/k; x[:,2]-=4.9*a*a; sz=r.uniform(.00018,.0006,(m,1))
        for b in range(m):
            if x[b,2]>sz[b]: cv.append(oct_*sz[b]*r.uniform(.6,1.4,(6,1))+x[b]); cf.append(of+cn); cn+=6
    setmesh(kern,np.concatenate(V)*U,np.concatenate(F)); attr(kern.data,'tip',np.concatenate(C))
    if SV: setmesh(hull,np.concatenate(SV)*U,np.concatenate(SF)); attr(hull.data,'tip',np.concatenate(SC))
    if cv: setmesh(crumb,np.concatenate(cv)*U,np.concatenate(cf))
    hull.hide_render=not SV; crumb.hide_render=not cv
    q=i/96; a=math.radians(8-14*q); r=24.5-1.5*q; aim(cam,(r*math.sin(a),-r*math.cos(a),5.6),(0,.6,3.9)); cam.data.dof.focus_distance=r*.99
