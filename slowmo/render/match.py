from common import *
import os
U=100.; VF=.075; IG=np.array([-.0012,-.0010,-.0010]); FD=.0036
def setup(w,h,spp,d):
    global D,E,vol,head,stick,lamp,sp,cam,HV,HF,SV,hm; D,E=d.split(',')
    s=reset(w,h,spp); s.view_settings.view_transform='Filmic'; s.view_settings.look='High Contrast'; s.view_settings.exposure=.1; s.cycles.volume_bounces=0; s.cycles.volume_biased=True; s.cycles.volume_step_rate=2.
    backdrop(col=(.011,.012,.016),rough=.3,r=60,z=-4.6,glow=((.09,.15,.32),.10,.13,.42))
    # match head: finely tessellated, crusty; geometry follows the solver's ellipsoid
    n=420; a=np.linspace(0,2*np.pi,n,endpoint=False); b=np.linspace(0,np.pi,n//2+1); A,B=np.meshgrid(a,b,indexing='ij')
    q=np.stack([np.sin(B)*np.cos(A),np.sin(B)*np.sin(A),np.cos(B)],-1).reshape(-1,3); HV=q*[.00170,.00170,.00255]; m=n//2+1
    i,j=np.meshgrid(np.arange(n),np.arange(m-1),indexing='ij'); k=(i+1)%n; HF=np.stack([i*m+j,i*m+j+1,k*m+j+1,k*m+j],-1).reshape(-1,4)
    head=setmesh(None,HV*U,HF); m,nt,bs=mat('head',Roughness=.75,Specular_IOR_Level=.3); N,L=nt.nodes,nt.links
    at=N.new('ShaderNodeAttribute'); at.attribute_name='burn'; r=N.new('ShaderNodeValToRGB'); e=r.color_ramp.elements
    e[0].color=(.42,.018,.012,1); e[1].color=(.007,.006,.006,1); e[1].position=.55
    L.new(at.outputs['Fac'],r.inputs[0]); L.new(r.outputs[0],bs.inputs['Base Color'])
    gl=N.new('ShaderNodeAttribute'); gl.attribute_name='glow'; bb=N.new('ShaderNodeBlackbody'); mr=N.new('ShaderNodeMath'); mr.operation='MULTIPLY_ADD'; mr.inputs[1].default_value=700; mr.inputs[2].default_value=1000
    L.new(gl.outputs['Fac'],mr.inputs[0]); bs.inputs['Emission Color'].default_value=(1,.20,.012,1)
    ms=N.new('ShaderNodeMath'); ms.operation='MULTIPLY'; ms.inputs[1].default_value=2.2; L.new(gl.outputs['Fac'],ms.inputs[0]); L.new(ms.outputs[0],bs.inputs['Emission Strength'])
    head.data.materials.append(m)
    # stick: square aspen splint with grain
    z=np.linspace(-.075,-.0012,300); hw=.00100; c=np.array([[-1,-1],[1,-1],[1,1],[-1,1]])*hw
    SV=np.concatenate([np.column_stack([np.tile(c[k]*(.985 if k%2 else 1),(300,1)),z]) for k in range(4)]); f=[]
    for k in range(4):
        i=np.arange(299); o=((k+1)%4)*300; f.append(np.stack([k*300+i,o+i,o+i+1,k*300+i+1],-1))
    stick=setmesh(None,SV*U,np.concatenate(f),False); m,nt,bs=mat('wood',Roughness=.68,Subsurface_Weight=.1,Subsurface_Scale=.03); N,L=nt.nodes,nt.links
    tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(26,26,1.1); nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=1.6; nz.inputs['Detail'].default_value=8
    L.new(tc.outputs['Object'],mp.inputs[0]); L.new(mp.outputs[0],nz.inputs['Vector']); r=N.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].color=(.46,.27,.12,1); e[1].color=(.74,.53,.30,1); e[0].position=.35; e[1].position=.65
    L.new(nz.outputs[0],r.inputs[0]); at=N.new('ShaderNodeAttribute'); at.attribute_name='char'; mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; L.new(at.outputs['Fac'],mx.inputs['Factor']); L.new(r.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=(.010,.007,.005,1); L.new(mx.outputs[2],bs.inputs['Base Color'])
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.35; bp.inputs['Distance'].default_value=.01; L.new(nz.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],bs.inputs['Normal']); stick.data.materials.append(m)
    v=bpy.data.volumes.new('fire'); vol=bpy.data.objects.new('fire',v); bpy.context.collection.objects.link(vol)
    m=bpy.data.materials.new('gas'); m.use_nodes=True; N,L=m.node_tree.nodes,m.node_tree.links; N.clear(); o=N.new('ShaderNodeOutputMaterial')
    def A_(x): g=N.new('ShaderNodeAttribute'); g.attribute_name=x; return g.outputs['Fac']
    def mul(x,k): g=N.new('ShaderNodeMath'); g.operation='MULTIPLY'; L.new(x,g.inputs[0]); g.inputs[1].default_value=k; return g.outputs[0]
    r=N.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].color=(1,.075,.001,1); e[1].color=(1,.355,.03,1); k=e.new(.55); k.color=(1,.185,.006,1); L.new(A_('hot'),r.inputs[0])
    em=N.new('ShaderNodeEmission'); L.new(r.outputs[0],em.inputs[0]); pw=N.new('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=1.7; L.new(A_('flame'),pw.inputs[0]); L.new(mul(pw.outputs[0],FLAME),em.inputs[1])
    eb=N.new('ShaderNodeEmission'); eb.inputs[0].default_value=(.06,.18,1,1); L.new(mul(A_('blue'),.11),eb.inputs[1])
    sc=N.new('ShaderNodeVolumeScatter'); sc.inputs[0].default_value=(.85,.88,.95,1); L.new(mul(A_('smoke'),.6),sc.inputs['Density'])
    a1=N.new('ShaderNodeAddShader'); a2=N.new('ShaderNodeAddShader'); L.new(em.outputs[0],a1.inputs[0]); L.new(eb.outputs[0],a1.inputs[1]); L.new(a1.outputs[0],a2.inputs[0]); L.new(sc.outputs[0],a2.inputs[1]); L.new(a2.outputs[0],o.inputs['Volume'])
    v.materials.append(m)
    l=bpy.data.lights.new('fl','POINT'); l.color=(1,.50,.18); l.shadow_soft_size=.55; lamp=bpy.data.objects.new('fl',l); bpy.context.collection.objects.link(lamp); lamp.visible_camera=False
    sp=setmesh(None,np.zeros((3,3)),np.array([[0,1,2]])); m=bpy.data.materials.new('ember'); m.use_nodes=True; N,L=m.node_tree.nodes,m.node_tree.links; N.clear(); o=N.new('ShaderNodeOutputMaterial'); em=N.new('ShaderNodeEmission'); g=N.new('ShaderNodeAttribute'); g.attribute_name='heat'
    r=N.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].color=(1,.09,.008,1); e[1].color=(1,.62,.26,1); L.new(g.outputs['Fac'],r.inputs[0]); L.new(r.outputs[0],em.inputs[0]); mm=N.new('ShaderNodeMath'); mm.operation='MULTIPLY_ADD'; mm.inputs[1].default_value=30; mm.inputs[2].default_value=2; L.new(g.outputs['Fac'],mm.inputs[0]); L.new(mm.outputs[0],em.inputs[1]); L.new(em.outputs[0],o.inputs[0]); sp.data.materials.append(m)
    area((-6,3.5,1.5),(0,0,-.5),1.6,850,(.55,.74,1),sy=8); area((5,4,2),(0,0,-.5),1.2,400,(.75,.85,1),sy=8); area((-1.5,-6,4),(0,0,-1),3,150)
    cam=camera((0,-15,.9),(0,0,1.),62,1.3)
FLAME=17.
def noise(p):
    """cellular crust: + on grains, - in the cracks between them (match-head granules, 0.25 and 0.6 mm)"""
    from scipy.spatial import cKDTree
    r=np.random.default_rng(3); o=0
    for d,w in ((.00060,.6),(.00026,.4)):
        s=r.uniform(-.0032,.0032,(int(.0064**3/d**3*1.5),3)); k=cKDTree(s).query(p,k=2)[0]; o=o+w*(np.clip((k[:,1]-k[:,0])/(d*.55),0,1)*2-1)
    return o
NO=None
def frame(i):
    global NO
    t=i*FD; HVn=HV/np.linalg.norm(HV,axis=1,keepdims=True)
    if NO is None: NO=noise(HV)
    age=t-.012-np.linalg.norm(HV-IG,axis=1)/VF; burn=np.clip(age/.05+NO*.25*(age>0),0,1); gl=np.where(age>0,np.clip(age/.004,0,1)*np.exp(-(np.maximum(age,0)/.085)**2),0)*np.clip(.35-NO*.9,.02,1.2)
    v=HV+HVn*(.00005*NO+burn*(.00010+.00012*NO))[:,None]
    setmesh(head,v*U,HF); attr(head.data,'burn',burn); attr(head.data,'glow',gl)
    ch=np.clip(1-(-SV[:,2]-.0016-max(0,t-.06)*.018)/.0022,0,1)*min(1,max(0,t-.03)/.08); setmesh(stick,SV*U,None if 0 else FST(),False); attr(stick.data,'char',ch)
    p=f'{D}/f{i:04d}.vdb'; vol.data.filepath=os.path.abspath(p); l=np.load(p.replace('/f','/l').replace('.vdb','.npy')); lamp.location=l[:3] if l[3]>1e-6 else (0,0,0); lamp.data.energy=float(min(l[3],3.)*60)
    vol.hide_render=bool(l[3]<=1e-6 and i<3)
    e=np.fromfile(f'{E}/e{i:04d}.bin','f4').reshape(-1,9); sp.hide_render=not len(e)
    if len(e): # streaks: 1.1 ms shutter along the velocity
        x,vv,h,r=e[:,:3],e[:,3:6],e[:,6],e[:,8]; s=np.linalg.norm(vv,axis=1,keepdims=True)+1e-6; d=vv/s; a=np.cross(d,[.3,.2,.93]); a/=np.linalg.norm(a,axis=1,keepdims=True); b=np.cross(d,a); r=r[:,None]*(.45+.55*h[:,None]); L=s*.0011
        P=np.stack([x+d*r,x+a*r,x+b*r,x-a*r,x-b*r,x-d*(r+L)],1).reshape(-1,3); f=np.array([[0,1,2],[0,2,3],[0,3,4],[0,4,1],[5,2,1],[5,3,2],[5,4,3],[5,1,4]]); setmesh(sp,P*U,(f[None]+6*np.arange(len(e))[:,None,None]).reshape(-1,3)); attr(sp.data,'heat',np.repeat(h,6))
    q=i/96; a=math.radians(-5+10*q); r=14.2-1.*q; aim(cam,(r*math.sin(a),-r*math.cos(a),1.5),(0,0,1.25)); cam.data.dof.focus_distance=r
_f=None
def FST():
    global _f
    if _f is None:
        i=np.arange(299); _f=np.concatenate([np.stack([k*300+i,((k+1)%4)*300+i,((k+1)%4)*300+i+1,k*300+i+1],-1) for k in range(4)])
    return _f
