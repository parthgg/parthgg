import sys,os,time;sys.path.insert(0,os.path.dirname(__file__))
import bpy,numpy as np;from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
import shoe
m=shoe.mats();a=shoe.build(m,False,'A');shoe.fuzz(m,a);b=shoe.build(m,True,'B');b.location=(0,-17,0)
c=shoe.build(m,False,'C');shoe.pose(c,flex=.8);c.location=(4,20,12);c.rotation_euler=(np.radians(80),0,0)
sc=bpy.context.scene
bpy.ops.mesh.primitive_plane_add(size=600);bpy.context.object.data.materials.append(shoe.simple('fl',(.5,.5,.5),.6))
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.6,.7,.9,1);w.node_tree.nodes['Background'].inputs[1].default_value=.5
s=bpy.data.lights.new('s','SUN');s.energy=3.2;s.angle=.02;so=bpy.data.objects.new('s',s);so.rotation_euler=(.7,.3,.4);sc.collection.objects.link(so)
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);sc.collection.objects.link(co);sc.camera=co;cam.lens=60
sc.render.engine='CYCLES';sc.cycles.samples=14;sc.cycles.use_denoising=True;sc.render.resolution_x=800;sc.render.resolution_y=580;sc.render.use_persistent_data=True
sc.view_settings.view_transform='AgX'
for i,(p,t) in enumerate([((20,-75,28),(13,-8,8)),((55,-55,22),(14,-8,7)),((14,-34,12),(16,-17,6)),((14,70,16),(14,10,10))]):
    co.location=p;co.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler();T=time.time();sc.render.filepath=f'/tmp/claude-0/s/839492634861/scratchpad/out/s{i}.png';bpy.ops.render.render(write_still=True);print('T',i,time.time()-T)
