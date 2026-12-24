"""studio check of the athlete: test_body.py out.png  (three views of one pose)"""
import sys,bpy,numpy as np,time
bpy.ops.wm.read_factory_settings(use_empty=True)
import shoe,body
from mathutils import Vector
MT=shoe.mats();R=body.Runner(MT,'RL',True,True)
UP=dict(spine=(10,-12,3),neck=(-14,8,0),R=(-48,14,82,8,20,38),L=(48,12,92,22,10,38))
h=np.array([0,0,95.]);R.pose(h,{'R':h+[34,-8,-46],'L':h+[-62,8,-46]},lean=12,yaw=6,roll=-2,up=UP)
a=R.args[0];R.crophair();R.hairkey(1)
for _ in range(9):R.pose(h,a[1],lean=12,yaw=6,roll=-2,up=UP)
import cloth;t=time.time();cloth.drape(R,'tb');print('SIM',time.time()-t)
R.finish('tb',0)
sc=bpy.context.scene;w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.35,.42,.55,1);w.node_tree.nodes['Background'].inputs[1].default_value=.7
l=bpy.data.lights.new('s','SUN');l.energy=4.5;l.angle=.02;o=bpy.data.objects.new('s',l);o.rotation_euler=(.7,-.5,.4);sc.collection.objects.link(o)
c=bpy.data.cameras.new('c');c.lens=70;c.clip_end=9999;co=bpy.data.objects.new('c',c);sc.collection.objects.link(co);sc.camera=co;r=sc.render;r.engine='CYCLES';sc.cycles.samples=12;sc.cycles.use_denoising=True;r.resolution_x=560;r.resolution_y=800;r.threads_mode='FIXED';r.threads=4;r.use_persistent_data=True;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.frame_set(9)
for i,(az,el) in enumerate([(205,-8),(270,3),(150,18)]):
    a,e=np.radians([az,el]);T=Vector((0,0,105));co.location=T+Vector((np.cos(a)*np.cos(e),np.sin(a)*np.cos(e),np.sin(e)))*420;co.rotation_euler=(T-co.location).to_track_quat('-Z','Y').to_euler();r.filepath=f'{sys.argv[1]}_{i}.png';bpy.ops.render.render(write_still=True)
