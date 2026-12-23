from common import *
U=100. # 1 Blender unit = 1 cm
def setup(w,h,spp,d):
    global obj,cam,D; D=d
    reset(w,h,spp)
    c=bpy.context.scene.cycles; c.volume_bounces=0
    backdrop(col=(.010,.012,.017),rough=.22,r=60,z=-.53,glow=((.10,.20,.42),.10,.10,.55))
    # black glazed dish that matches the solver's container (R = 31 mm, floor at 0, lip at 3.2 mm)
    pr=[(0,-.02),(3.1,-.02),(3.12,.38),(3.17,.42),(3.24,.39),(3.27,.2),(2.7,-.35),(2.2,-.5),(0,-.5)]
    for _ in range(4): # round the glaze: Chaikin corner cutting on everything but the hidden floor
        q=np.array(pr); c=np.stack([.75*q[1:-1]+.25*q[2:],.25*q[1:-1]+.75*q[2:]],1).reshape(-1,2); pr=np.vstack([q[:2],c,q[-1:]])
    v,f=lathe(pr,512); dish=setmesh(None,v,f); m,_,_=mat('dish',Base_Color=(.008,.009,.012),Roughness=.12,Coat_Weight=.6); dish.data.materials.append(m)
    obj=setmesh(None,np.zeros((3,3)),np.array([[0,1,2]])); m,nt,b=mat('milk',Base_Color=(.93,.90,.84),Roughness=.16,IOR=1.35,Subsurface_Weight=1.0,Subsurface_Radius=(1.,.75,.5),Subsurface_Scale=.09)
    obj.data.materials.append(m)
    area((-9,7,8),(0,0,.6),7,2300,(.75,.86,1),sy=9)      # cool back-left rim
    area((9,5,6),(0,0,.6),4,1100,(1,.86,.7),sy=8)         # warm back-right rim
    area((-3,-6,13),(0,0,.4),6,1100)                     # soft top key
    cam=camera((0,-14,5.2),(0,0,.95),75,5.6*1.0,None)
    cam.data.dof.aperture_fstop=.35
def calm(v,d,f):
    """Damp sub-millimetre particle noise. Bulk milk gets plain Laplacian smoothing (wavelengths under
    ~1 mm die, as viscosity would do); sheets, rims and drops get a sharp
    low-pass that keeps their shape and only removes the ripple."""
    import scipy.sparse as sp
    n=len(v); a=np.concatenate([f[:,0],f[:,1],f[:,2]]); b=np.concatenate([f[:,1],f[:,2],f[:,0]])
    A=sp.csr_matrix((np.ones(2*len(a),'f4'),(np.r_[a,b],np.r_[b,a])),(n,n)); A.data[:]=1
    A=sp.diags((1/np.maximum(np.asarray(A.sum(1)).ravel(),1)).astype('f4'))@A
    v=v.astype('f4')
    def low(x):
        for _ in range(20): x=x+.5*(A@x-x)
        return x
    def sharp(x): # 1-(1-L)^3: flat pass band (rims and drops keep their size), steep cut-off
        y=low(x); y=y+low(x-y); return y+low(x-y)
    v=sharp(v); d=sharp(d.astype('f4'))
    t=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); N=np.stack([np.bincount(f.T.ravel(),np.tile(t[:,k],3),n) for k in range(3)],1).astype('f4')
    for _ in range(12): N=A@N
    up=abs(N[:,2])/np.maximum(np.linalg.norm(N,axis=1),1e-20); r=np.hypot(v[:,0],v[:,1])
    ss=lambda x,lo,hi:(lambda t:t*t*(3-2*t))(np.clip((x-lo)/(hi-lo),0,1))
    w=(1-ss(v[:,2],.45,.75))*np.maximum(ss(up,.45,.8),ss(r,2.5,2.8))
    for _ in range(6): w=A@w
    w=(.5*w)[:,None].astype('f4')
    for _ in range(45): v=v+w*(A@v-v); d=d+w*(A@d-d)
    return v,d
def frame(i):
    global obj
    z=np.load(f'{D}/m{i:04d}.npz'); v,d=calm(z['v']*U,z['d']*U,z['f']); setmesh(obj,v,z['f']); blur(obj,d)
    t=i/96; a=math.radians(-6+10*t); r=15.8+3.2*t
    aim(cam,(r*math.sin(a),-r*math.cos(a),5.6+.7*t),(0,0,1.0+.75*t)); cam.data.dof.focus_distance=r*.99
