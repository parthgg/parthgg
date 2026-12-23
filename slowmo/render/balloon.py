from common import *
import os
KF=30  # ripple filter strength
U=20. # 1 unit = 5 cm
H=.105 # balloon centre height in metres
def bez(z): pass
def setup(w,h,spp,d):
    global water,rub,cam,D,R,needle,fill; D,R=d.split(',')
    s=reset(w,h,spp); s.cycles.max_bounces=14; s.cycles.transmission_bounces=12
    backdrop(col=(.010,.012,.017),rough=.13,r=40,glow=((.07,.19,.46),.16,.16,.6))
    water=setmesh(None,np.zeros((3,3)),np.array([[0,1,2]])); m,nt,b=mat('water',Base_Color=(.93,.98,1),Roughness=0.,IOR=1.333,Transmission_Weight=1.); water.data.materials.append(m)
    rub=setmesh(None,np.zeros((3,3)),np.array([[0,1,2]]))
    m,nt,b=mat('latex',Base_Color=(.80,.035,.03),Roughness=.22,Subsurface_Weight=.25,Subsurface_Scale=.05,Coat_Weight=.4,Coat_Roughness=.08)
    # thin latex lets light through: mix some translucency
    N=nt.nodes; tr=N.new('ShaderNodeBsdfTranslucent'); tr.inputs[0].default_value=(1,.07,.04,1); mx=N.new('ShaderNodeMixShader'); mx.inputs[0].default_value=.38
    o=next(n for n in N if n.type=='OUTPUT_MATERIAL'); nt.links.new(b.outputs[0],mx.inputs[1]); nt.links.new(tr.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],o.inputs[0])
    rub.data.materials.append(m)
    # knot, neck lip and cord
    k,f=lathe([(.0,.0935),(.0085,.0935),(.0085,.0975),(.0045,.1005),(.0052,.1025),(.0045,.1045),(.0035,.106),(.0075,.111),(.0085,.1125),(.0072,.1128),(.002,.107),(0,.107)],64); k[:,2]+=H; kn=setmesh(None,k*U,f); kn.data.materials.append(m)
    c,f=lathe([(.0009,.1045),(.0009,.6)],12); c[:,2]+=H; co=setmesh(None,c*U,f); m2,_,_=mat('cord',Base_Color=(.5,.47,.42),Roughness=.7); co.data.materials.append(m2)
    # needle along the puncture direction
    n,f=lathe([(0,0),(.0004,.006),(.0008,.02),(.0008,.11),(.003,.112),(.003,.6),(0,.601)],24); needle=setmesh(None,n*U,f); m3,_,_=mat('steel',Base_Color=(.75,.77,.8),Metallic=1.,Roughness=.18); needle.data.materials.append(m3)
    needle.rotation_euler=Vector((-.8,-.6,.13)).to_track_quat('Z','Y').to_euler()
    area((-7,3.5,4.5),(0,0,2),3,1000,(.72,.86,1),sy=7); area((7,3,4),(0,0,2),2.2,700,(.85,.93,1),sy=7)
    area((-2,-5,8.5),(0,0,1.5),4,260);
    cam=camera((0,-12,3),(0,0,2),70,.9)
def rubber(i):
    with open(f'{R}/r{i:04d}.bin','rb') as F:
        a,b=np.fromfile(F,'i4',2); x=np.fromfile(F,'f4',3*a).reshape(-1,3); np.fromfile(F,'f4',3*a); t=np.fromfile(F,'i4',3*b).reshape(-1,3)
    return x+[0,0,H],t
def frame(i):
    x,t=rubber(i); 
    n=np.zeros_like(x); c=np.cross(x[t[:,1]]-x[t[:,0]],x[t[:,2]]-x[t[:,0]])
    for k in range(3): np.add.at(n,t[:,k],c)
    n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-20
    setmesh(rub,(x+n*.0007)*U,t)
    if 14<i<96: blur(rub,(rubber(i+1)[0][:len(x)]-x)*U)
    z=np.load(f'{D}/m{i:04d}.npz'); A=umbrella(z['f'],len(z['v'])); v=sharp(A,z['v']*U,KF); setmesh(water,v,z['f']); blur(water,sharp(A,z['d']*U,KF)*(i>14))
    hit=np.array([-.0432,-.0405,.0095]); d=np.array([-.8,-.6,.13]); d/=np.linalg.norm(d)
    # needle eases in, touches at frame 14, then withdraws
    s=.05*max(0,(14-i)/14)**1.3-.003 if i<=14 else min(.25,.00012*(i-14)**2-.003)
    needle.location=[(hit[k]+d[k]*(s+.0005)+(H if k==2 else 0))*U for k in range(3)]
    q=i/96; e=max(0,min(1,(i-30)/50)); e=e*e*(3-2*e); a=math.radians(-9+9*q)
    r=16.2-.6*e; tz=2.45-.75*e; aim(cam,(r*math.sin(a),-r*math.cos(a),tz+.7+.9*e),(0,0,tz)); cam.data.dof.focus_distance=r*.95
