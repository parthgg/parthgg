import bpy,numpy as np,math
from mathutils import Vector
def reset(w,h,spp,exposure=0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene; r=s.render; r.engine='CYCLES'; r.resolution_x=w; r.resolution_y=h; r.fps=24
    r.image_settings.file_format='PNG'; r.use_persistent_data=True
    c=s.cycles; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.03
    c.use_denoising=True; c.denoising_input_passes='RGB_ALBEDO_NORMAL'; c.denoising_prefilter='FAST'
    c.max_bounces=10; c.transmission_bounces=8; c.glossy_bounces=4; c.diffuse_bounces=2; c.volume_bounces=0
    c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=4
    r.use_motion_blur=True; r.motion_blur_shutter=.5; r.motion_blur_position='CENTER'
    c.adaptive_min_samples=4; s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=exposure
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; bg=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground')
    bg.inputs[0].default_value=(.004,.005,.007,1); bg.inputs[1].default_value=1
    if not any(n.type=='OUTPUT_WORLD' for n in w.node_tree.nodes):
        o=w.node_tree.nodes.new('ShaderNodeOutputWorld'); w.node_tree.links.new(bg.outputs[0],o.inputs[0])
    return s
def mat(name,**k):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    for a,v in k.items():
        s=b.inputs[a.replace('_',' ')]; s.default_value=(*v,1) if isinstance(v,tuple) and len(v)==3 and s.type=='RGBA' else v
    return m,m.node_tree,b
def area(loc,to,size,power,color=(1,1,1),sy=None,cam=True):
    l=bpy.data.lights.new('a','AREA'); l.energy=power; l.color=color; l.size=size
    if sy: l.shape='RECTANGLE'; l.size_y=sy
    o=bpy.data.objects.new('a',l); bpy.context.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False; return o
def camera(loc,to,lens,fstop=None,focus=None):
    c=bpy.data.cameras.new('c'); c.lens=lens; c.clip_start=.001; o=bpy.data.objects.new('c',c); bpy.context.collection.objects.link(o)
    bpy.context.scene.camera=o; aim(o,loc,to)
    if fstop: c.dof.use_dof=True; c.dof.aperture_fstop=fstop; c.dof.focus_distance=focus or (Vector(to)-Vector(loc)).length
    return o
def aim(o,loc,to):
    o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
def setmesh(o,v,f,smooth=True):
    old=o.data if o else None; me=bpy.data.meshes.new('m'); n=len(f); k=f.shape[1] if n else 3
    me.vertices.add(len(v)); me.vertices.foreach_set('co',np.asarray(v,'f4').ravel())
    me.loops.add(n*k); me.loops.foreach_set('vertex_index',np.asarray(f,'i4').ravel())
    me.polygons.add(n); me.polygons.foreach_set('loop_start',np.arange(0,n*k,k,dtype='i4'))
    if smooth: me.polygons.foreach_set('use_smooth',np.ones(n,bool))
    me.update(calc_edges=True)
    if old:
        for m in old.materials: me.materials.append(m)
        o.data=me; bpy.data.meshes.remove(old); return o
    o=bpy.data.objects.new('o',me); bpy.context.collection.objects.link(o); return o
def attr(me,name,data,kind='FLOAT'):
    a=me.attributes.new(name,kind,'POINT'); a.data.foreach_set('value' if kind=='FLOAT' else 'vector',np.asarray(data,'f4').ravel())
def blur(o,d): # d = displacement per frame; Cycles reads 'velocity' in units per playback second
    attr(o.data,'velocity',np.asarray(d)*24,'FLOAT_VECTOR')
def umbrella(f,n):
    """row-normalised vertex adjacency (one-ring average)"""
    import scipy.sparse as sp
    a=np.concatenate([f[:,0],f[:,1],f[:,2]]); b=np.concatenate([f[:,1],f[:,2],f[:,0]])
    A=sp.csr_matrix((np.ones(2*len(a),'f4'),(np.r_[a,b],np.r_[b,a])),(n,n)); A.data[:]=1
    return sp.diags((1/np.maximum(np.asarray(A.sum(1)).ravel(),1)).astype('f4'))@A
def sharp(A,x,k=20):
    """Removes particle ripple a few edges long. 1-(1-L)^3 with L = k smoothing steps: flat pass band
    (rims, sheets and drops keep their size), steep cut-off."""
    def low(y):
        for _ in range(k): y=y+.5*(A@y-y)
        return y
    x=x.astype('f4'); y=low(x); y=y+low(x-y); return y+low(x-y)
def lathe(prof,n=128):
    p=np.asarray(prof); a=np.linspace(0,2*np.pi,n,endpoint=False); m=len(p)
    v=np.stack([np.outer(np.cos(a),p[:,0]),np.outer(np.sin(a),p[:,0]),np.tile(p[:,1],(n,1))],-1).reshape(-1,3)
    i,j=np.meshgrid(np.arange(n),np.arange(m-1),indexing='ij'); q=(i+1)%n
    return v,np.stack([i*m+j,q*m+j,q*m+j+1,i*m+j+1],-1).reshape(-1,4)
def backdrop(col=(.012,.013,.016),rough=.25,r=6.,z=0,glow=None,back=(0,1)):
    """floor sweeping up into a wall, in metres*unit"""
    prof=[(-r,0),(r*.6,0)]+[(r*.6+.4*r*math.sin(t),.4*r*(1-math.cos(t))) for t in np.linspace(0,math.pi/2,24)]+[(r,r*1.6)]
    v=[];f=[]
    for i,(y,h) in enumerate(prof):
        v+=[(-2*r,y,h+z),(2*r,y,h+z)]
        if i: f.append((2*i-2,2*i-1,2*i+1,2*i))
    o=setmesh(None,np.array(v),np.array(f)); m,nt,b=mat('drop',Base_Color=col,Roughness=rough); o.data.materials.append(m)
    if glow: # soft studio spot on the sweep: colour, strength, centre height, radius (fractions of r)
        N,L=nt.nodes,nt.links; g=N.new('ShaderNodeNewGeometry'); d=N.new('ShaderNodeVectorMath'); d.operation='SUBTRACT'; d.inputs[1].default_value=(0,r,z+glow[2]*r)
        s=N.new('ShaderNodeVectorMath'); s.operation='MULTIPLY'; s.inputs[1].default_value=(.62,1,1); l=N.new('ShaderNodeVectorMath'); l.operation='LENGTH'; mr=N.new('ShaderNodeMapRange'); mr.interpolation_type='SMOOTHERSTEP'
        mr.inputs[1].default_value=0; mr.inputs[2].default_value=glow[3]*r; mr.inputs[3].default_value=glow[1]; mr.inputs[4].default_value=0
        L.new(g.outputs['Position'],d.inputs[0]); L.new(d.outputs[0],s.inputs[0]); L.new(s.outputs[0],l.inputs[0]); L.new(l.outputs['Value'],mr.inputs[0]); L.new(mr.outputs[0],b.inputs['Emission Strength']); b.inputs['Emission Color'].default_value=(*glow[0],1)
    return o,m,nt,b
def shoot(path): bpy.context.scene.render.filepath=path; bpy.ops.render.render(write_still=True)
