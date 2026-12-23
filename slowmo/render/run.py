"""run.py shot datadir outdir width spp threads frame [frame ...] | a:b:step"""
import sys,os,importlib; sys.path.insert(0,os.path.dirname(__file__))
import bpy,time,common
shot,data,out,w,spp,th=sys.argv[1:4]+[int(x) for x in sys.argv[4:7]]
fr=[]
for a in sys.argv[7:]: fr+=list(range(*map(int,a.split(':')))) if ':' in a else [int(a)]
m=importlib.import_module(shot); m.setup(w,w*9//16,spp,data); r=bpy.context.scene.render; r.threads_mode='FIXED'; r.threads=th
os.makedirs(out,exist_ok=True)
for i in fr:
    p=f'{out}/{i:04d}.png'
    if os.path.exists(p) and w==1920: continue
    t=time.time(); m.frame(i); common.shoot(p.replace('.png','.tmp.png')); os.replace(p.replace('.png','.tmp.png'),p); print('FRAME',i,round(time.time()-t,1),flush=True)
