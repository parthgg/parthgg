import bpy,math,random,os,glob
from mathutils import Vector,Matrix,Euler,noise
R='/tmp/claude-0/s/405145028845/scratchpad/';A=R+'assets/'
C=bpy.context;D=bpy.data
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    w=D.worlds.new('W');C.scene.world=w
    try:w.use_nodes=True
    except:pass
def link(o):C.scene.collection.objects.link(o);return o
def mesh(name,v,f,mat=None,smooth=False,uv=None):
    m=D.meshes.new(name);m.from_pydata(v,[],f);m.update()
    if uv:
        l=m.uv_layers.new(name='UVMap')
        for p in m.polygons:
            for li in p.loop_indices:l.data[li].uv=uv[m.loops[li].vertex_index]
    if smooth:
        for p in m.polygons:p.use_smooth=True
    if mat:m.materials.append(mat)
    return link(D.objects.new(name,m))
def mat(name,color=(.8,.8,.8),rough=.5,metal=0,**k):
    m=D.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'] if 'Principled BSDF' in m.node_tree.nodes else None
    b.inputs['Base Color'].default_value=(*color,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    for a,v in k.items():
        b.inputs[a.replace('_',' ')].default_value=v
    return m
def bs(m):return m.node_tree.nodes['Principled BSDF']
def emis(name,color,s):
    return mat(name,(0,0,0),Emission_Color=(*color,1),Emission_Strength=s)
def img(p,nc=False):
    i=D.images.load(p,check_existing=True)
    if nc:i.colorspace_settings.name='Non-Color'
    return i
def pbr(tex,scale=1,name=None,coord='Object',box=True,tint=None,rmul=None,bump=1.0,hue=None):
    m=mat(name or tex);n=m.node_tree.nodes;l=m.node_tree.links;b=bs(m)
    tc=n.new('ShaderNodeTexCoord');mp=n.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(scale,)*3 if not isinstance(scale,tuple) else scale
    l.new(tc.outputs[coord],mp.inputs[0])
    def im(k,nc):
        t=n.new('ShaderNodeTexImage');t.image=img(f'{A}tex/{tex}/{k}.jpg',nc)
        if box:t.projection='BOX';t.projection_blend=.2
        l.new(mp.outputs[0],t.inputs[0]);return t
    d=im('diffuse',0);out=d.outputs[0]
    if tint:
        x=n.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;l.new(out,x.inputs[6]);x.inputs[7].default_value=(*tint,1);out=x.outputs[2]
    l.new(out,b.inputs['Base Color'])
    r=im('rough',1);ro=r.outputs[0]
    if rmul:
        q=n.new('ShaderNodeMath');q.operation='MULTIPLY';q.inputs[1].default_value=rmul;l.new(ro,q.inputs[0]);ro=q.outputs[0]
    l.new(ro,b.inputs['Roughness'])
    if os.path.exists(f'{A}tex/{tex}/displacement.jpg'):
        h=im('displacement',1);bp=n.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.6*bump;bp.inputs['Distance'].default_value=.02/ (scale if not isinstance(scale,tuple) else scale[0]);l.new(h.outputs[0],bp.inputs['Height']);l.new(bp.outputs[0],b.inputs['Normal'])
    return m
def gltf(name,scale=10,loc=(0,0,0),rot=0):
    b4=set(D.objects);bpy.ops.import_scene.gltf(filepath=f'{A}mod/{name}/{name}.gltf')
    new=[o for o in D.objects if o not in b4];e=link(D.objects.new(name+'_root',None))
    for o in new:
        if o.parent is None:o.parent=e
    e.scale=(scale,)*3;e.location=loc;e.rotation_euler=(0,0,rot);return e,[o for o in new if o.type=='MESH']
def box(name,size,loc,m,bev=.01,rot=0):
    x,y,z=[s/2 for s in size];v=[(a,b,c) for a in(-x,x) for b in(-y,y) for c in(-z,z)]
    f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)];o=mesh(name,v,f,m);o.location=loc;o.rotation_euler=(0,0,rot)
    if bev:
        q=o.modifiers.new('b','BEVEL');q.width=bev;q.segments=2
    return o
def lathe(name,prof,m,seg=48,loc=(0,0,0)):
    v=[];f=[]
    for r,z in prof:
        for i in range(seg):
            a=2*math.pi*i/seg;v.append((r*math.cos(a),r*math.sin(a),z))
    for j in range(len(prof)-1):
        for i in range(seg):f.append((j*seg+i,j*seg+(i+1)%seg,(j+1)*seg+(i+1)%seg,(j+1)*seg+i))
    o=mesh(name,v,f,m,True);o.location=loc;return o
def area(loc,target,size,power,color=(1,1,1),sy=None,shape='RECTANGLE'):
    l=D.lights.new('a','AREA');l.shape=shape;l.size=size;l.size_y=sy or size;l.energy=power;l.color=color
    o=link(D.objects.new('a',l));o.location=loc;aim(o,target);return o
def point(loc,p,color=(1,1,1),r=.05):
    l=D.lights.new('p','POINT');l.energy=p;l.color=color;l.shadow_soft_size=r;o=link(D.objects.new('p',l));o.location=loc;return o
def aim(o,t):
    o.rotation_euler=(Vector(t)-Vector(o.location)).to_track_quat('-Z','Y').to_euler()
def cam(loc,t,lens=50,f=2.8,focus=None):
    c=D.cameras.new('c');c.lens=lens;c.sensor_fit='VERTICAL';c.sensor_height=36;c.clip_end=5000;o=link(D.objects.new('c',c));o.location=loc;aim(o,t)
    c.dof.use_dof=True;c.dof.aperture_fstop=f;c.dof.focus_distance=(Vector(focus or t)-Vector(loc)).length;C.scene.camera=o;return o
def world(h=None,s=1,rot=0,color=None):
    w=C.scene.world;n=w.node_tree.nodes;l=w.node_tree.links;bg=n.get('Background') or n.new('ShaderNodeBackground')
    o=next((x for x in n if x.type=='OUTPUT_WORLD'),None) or n.new('ShaderNodeOutputWorld');l.new(bg.outputs[0],o.inputs[0])
    bg.inputs[1].default_value=s
    if color:bg.inputs[0].default_value=(*color,1);return
    e=n.new('ShaderNodeTexEnvironment');e.image=img(f'{A}hdr/{h}.hdr');m=n.new('ShaderNodeMapping');t=n.new('ShaderNodeTexCoord');m.inputs['Rotation'].default_value=(0,0,rot)
    l.new(t.outputs['Generated'],m.inputs[0]);l.new(m.outputs[0],e.inputs[0]);l.new(e.outputs[0],bg.inputs[0])
def render(path,w=720,h=1280,spp=64,look='AgX - Medium High Contrast',exp=0,bounces=6,vol=0):
    import time
    s=C.scene;s.render.engine='CYCLES';c=s.cycles;c.device='CPU';c.samples=spp;c.use_adaptive_sampling=True;c.adaptive_threshold=.03;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE'
    c.max_bounces=bounces;c.diffuse_bounces=3;c.glossy_bounces=4;c.transmission_bounces=6;c.volume_bounces=vol;c.caustics_reflective=False;c.caustics_refractive=False;c.sample_clamp_indirect=6
    s.render.resolution_x=w;s.render.resolution_y=h;s.view_settings.view_transform='AgX'
    try:s.view_settings.look=look
    except Exception as e:print(e)
    s.view_settings.exposure=exp;s.render.filepath=path;s.render.image_settings.file_format='PNG'
    t=time.time();bpy.ops.render.render(write_still=True);print('RENDER',path,round(time.time()-t,1),'s')
