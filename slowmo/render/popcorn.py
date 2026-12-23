from common import *
U=100.
def kernel(n=72):
    a=np.linspace(0,2*np.pi,n,endpoint=False); b=np.linspace(0,np.pi,n//2+1); A,B=np.meshgrid(a,b,indexing='ij')
    d=np.stack([np.cos(B),np.sin(B)*np.cos(A),np.sin(B)*np.sin(A)],-1).reshape(-1,3)
    tp=1-.30*np.maximum(0,d[:,0])-.06*np.exp(-((d[:,0]-.75)/.12)**2); sh=1-.10*np.exp(-(d[:,1]/.35)**2)*(d[:,2]>0)*(d[:,0]>-.5)*np.clip(d[:,2],0,1)
    v=np.stack([d[:,0]*1.24,d[:,1]*tp*1.03,d[:,2]*.78*tp*sh],-1)*.0036*.98; m=n//2+1
    i,j=np.meshgrid(np.arange(n),np.arange(m-1),indexing='ij'); q=(i+1)%n
    return v,np.stack([i*m+j,i*m+j+1,q*m+j+1,q*m+j],-1).reshape(-1,4),d
def shape(rk):
    """one individual kernel: wedge toward the tip, squared flanks, dented crown, shrink wrinkles"""
    x,y,z=KD.T; sq=(np.abs(KD)**2.7).sum(1)**(-1/2.7); v=KD*sq[:,None]
    w=np.interp(x,[-1,-.55,0,.55,.86,1],[.92,1.06,1.0,.74,.44,.34])*rk.uniform(.92,1.06); f=rk.uniform(.80,1.02)
    v=np.stack([v[:,0]*rk.uniform(1.14,1.34),v[:,1]*w*1.05,v[:,2]*(.45*w+.45)*f*.92],-1)
    dent=np.exp(-(((x+1)/.42)**2+((y-rk.uniform(-.15,.15))/.55)**2+(z/.42)**2)); v[:,0]+=dent*rk.uniform(.16,.34)
    v[:,2]-=np.sign(z)*rk.uniform(.02,.10)*np.exp(-(y/.30)**2-((x+.1)/.6)**2)*(z>0)
    d=0
    for k in range(7): q=rk.normal(size=3)*(2.+1.1*k); d=d+np.sin(KD@q+rk.uniform(0,6.3))*.030/(1+.55*k)
    ang=np.arctan2(z,y); d=d+.010*np.sin(ang*rk.integers(13,19)+2*np.sin(3*x+rk.uniform(0,6)))*np.clip(x+.9,0,1)
    return (v+KD*d[:,None])*.0036*.98
def setup(w,h,spp,d):
    global HV,HF,HD,BF,BD; HV,HF,HD=kernel(240); _,BF,BD=kernel(12)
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
    m,nt,b=mat('hull',Roughness=.42,Subsurface_Weight=.55,Subsurface_Radius=(1.,.42,.08),Subsurface_Scale=.13,Coat_Weight=.22,Coat_Roughness=.22)
    at=nt.nodes.new('ShaderNodeAttribute'); at.attribute_name='tip'; mx=nt.nodes.new('ShaderNodeValToRGB'); e=mx.color_ramp.elements
    e[0].color=(.70,.33,.045,1); e[0].position=.0; e[1].color=(.78,.62,.38,1); e[1].position=1.; k=e.new(.52); k.color=(.60,.20,.014,1); k=e.new(.82); k.color=(.66,.33,.07,1); k=e.new(.95); k.color=(.30,.15,.06,1)
    N,L=nt.nodes,nt.links; oc=N.new('ShaderNodeAttribute'); oc.attribute_name='loc'
    n1=N.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=2.6; n1.inputs['Detail'].default_value=7; L.new(oc.outputs['Vector'],n1.inputs['Vector'])
    n2=N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=13; n2.inputs['Detail'].default_value=5; L.new(oc.outputs['Vector'],n2.inputs['Vector'])
    ad=N.new('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; ad.inputs[1].default_value=.55; sb=N.new('ShaderNodeMath'); sb.operation='ADD'; sb.inputs[1].default_value=-.275
    mr=N.new('ShaderNodeMapRange'); mr.inputs[1].default_value=-1; mr.inputs[2].default_value=1; L.new(at.outputs['Fac'],mr.inputs[0])
    L.new(n1.outputs[0],ad.inputs[0]); L.new(mr.outputs[0],ad.inputs[2]); L.new(ad.outputs[0],sb.inputs[0]); L.new(sb.outputs[0],mx.inputs[0])
    rr=N.new('ShaderNodeMapRange'); rr.inputs[3].default_value=.28; rr.inputs[4].default_value=.62; L.new(n2.outputs[0],rr.inputs[0]); L.new(rr.outputs[0],b.inputs['Roughness'])
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.30; bp.inputs['Distance'].default_value=.02; L.new(n2.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
    nt.links.new(mx.outputs[0],b.inputs['Base Color']); kern.data.materials.append(m); hull.data.materials.append(m)
    area((-15,12,13),(0,0,3),10,4200,(.74,.86,1),sy=12); area((16,9,9),(0,0,3),7,3200,(1,.80,.58),sy=12); area((-6,-13,20),(0,0,2),9,2600)
    cam=camera((0,-22,6),(0,0,2.5),70,.55)
def frame(i):
    z=np.load(f'{D}/m{i:04d}.npz'); P=z['pose']; X=z['x']; pop=z['pop']; t=i*.003
    if 'v' in z: setmesh(foam,z['v']*U,z['f']); attr(foam.data,'core',z['c']); attr(foam.data,'loc',z['loc']*U,'FLOAT_VECTOR'); blur(foam,z['d']*U)
    foam.hide_render='v' not in z
    V=[];F=[];C=[];O=[];n=0; SV=[];SF=[];SC=[];SO=[];sn=0; cv=[];cf=[];cn=0
    oct_=np.array([[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]]); of=np.array([[0,2,4],[2,1,4],[1,3,4],[3,0,4],[2,0,5],[1,2,5],[3,1,5],[0,3,5]])
    for q,p in enumerate(P):
        R=p[5:14].reshape(3,3); com=p[2:5]
        if not p[0]: rk=np.random.default_rng(100+q); V.append(shape(rk)*p[1]@R.T+com); O.append(KD+q*3.7); F.append(KF+n); C.append(KD[:,0]+rk.uniform(-.14,.10)); n+=len(KV); continue
        r=np.random.default_rng(q); s=r.normal(size=(6,3)); s/=np.linalg.norm(s,axis=1,keepdims=True); own=(HD@s.T+.10*np.sin(HD@r.normal(size=(3,6))*7)).argmax(1); fo=own[HF]
        for a in range(4): # hull shards ride on the lobe that pushed them out
            keep=(fo==a).all(1)
            if keep.sum()<4: continue
            u_,inv=np.unique(HF[keep],return_inverse=True); v=HV[u_]*p[1]; c=v.mean(0); w=(X[q,:26,:3]-com)@R; j=(w@(c/np.linalg.norm(c))-.0).argmax() if a%2 else (w@c-.3*np.linalg.norm(w,axis=1)*np.linalg.norm(c)).argmax()
            g=np.clip((t-pop[q])/.02,0,1); o=w[j]/ (np.linalg.norm(w[j])+1e-9); tgt=w[j]+o*X[q,j,3]*1.02; pos=c*(1-g)+tgt*g; l=v-c
            cu=o*(-(l**2).sum(1,keepdims=True)*60*g); SV.append((pos+l+cu)@R.T+com); SF.append(inv.reshape(-1,4)+sn); SC.append(HD[u_,0]); SO.append(HD[u_]+q*3.7); sn+=len(u_)
        a=t-pop[q]; m=16; d=r.normal(size=(m,3)); d[:,2]=abs(d[:,2])+.4; d/=np.linalg.norm(d,axis=1,keepdims=True); sp=r.uniform(.5,2.2,(m,1)); o0=np.array(POS[q])
        k=9.; x=o0+d*sp*(1-math.exp(-k*a))/k; x[:,2]-=4.9*a*a; sz=r.uniform(.00018,.0006,(m,1))
        for b in range(m):
            if x[b,2]>sz[b]: g_=np.random.default_rng(1000*q+b); cv.append(BD*(1+.35*np.sin(BD@g_.normal(size=3)*3+g_.uniform(0,6))+.18*np.sin(BD@g_.normal(size=3)*6))[:,None]*g_.uniform(.6,1.2,3)*sz[b]*.9+x[b]); cf.append(BF+cn); cn+=len(BD)
    setmesh(kern,np.concatenate(V)*U,np.concatenate(F)); attr(kern.data,'tip',np.concatenate(C)); attr(kern.data,'loc',np.concatenate(O),'FLOAT_VECTOR')
    if SV: setmesh(hull,np.concatenate(SV)*U,np.concatenate(SF)); attr(hull.data,'tip',np.concatenate(SC)); attr(hull.data,'loc',np.concatenate(SO),'FLOAT_VECTOR')
    if cv: setmesh(crumb,np.concatenate(cv)*U,np.concatenate(cf))
    hull.hide_render=not SV; crumb.hide_render=not cv
    q=i/96; a=math.radians(8-14*q); r=24.5-1.5*q; aim(cam,(r*math.sin(a),-r*math.cos(a),6.4),(0,.6,3.45)); cam.data.dof.focus_distance=r*.99
