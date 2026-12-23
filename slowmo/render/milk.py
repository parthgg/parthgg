from common import *
U=100. # 1 Blender unit = 1 cm
def setup(w,h,spp,d):
    global obj,cam,D; D=d
    reset(w,h,spp)
    c=bpy.context.scene.cycles; c.volume_bounces=0
    backdrop(col=(.010,.012,.017),rough=.22,r=60,z=-.53,glow=((.10,.20,.42),.10,.10,.55))
    # black glazed dish that matches the solver's container (R = 31 mm, floor at 0, lip at 3.2 mm)
    pr=[(0,-.02),(3.1,-.02),(3.12,.38),(3.17,.42),(3.24,.39),(3.27,.2),(2.7,-.35),(2.2,-.5),(0,-.5)]
    v,f=lathe(pr,256); dish=setmesh(None,v,f); m,_,_=mat('dish',Base_Color=(.008,.009,.012),Roughness=.12,Coat_Weight=.6); dish.data.materials.append(m)
    obj=setmesh(None,np.zeros((3,3)),np.array([[0,1,2]])); m,nt,b=mat('milk',Base_Color=(.93,.90,.84),Roughness=.16,IOR=1.35,Subsurface_Weight=1.0,Subsurface_Radius=(1.,.75,.5),Subsurface_Scale=.09)
    obj.data.materials.append(m)
    area((-9,7,8),(0,0,.6),7,2300,(.75,.86,1),sy=9)      # cool back-left rim
    area((9,5,6),(0,0,.6),4,1100,(1,.86,.7),sy=8)         # warm back-right rim
    area((-3,-6,13),(0,0,.4),6,1100)                     # soft top key
    cam=camera((0,-14,5.2),(0,0,.95),75,5.6*1.0,None)
    cam.data.dof.aperture_fstop=.35
def frame(i):
    global obj
    z=np.load(f'{D}/m{i:04d}.npz'); setmesh(obj,z['v']*U,z['f']); blur(obj,z['d']*U)
    t=i/96; a=math.radians(-6+10*t); r=15.8+3.2*t
    aim(cam,(r*math.sin(a),-r*math.cos(a),5.6+.7*t),(0,0,1.0+.75*t)); cam.data.dof.focus_distance=r*.99
