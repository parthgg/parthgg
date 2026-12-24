import numpy as np,time;import cloudvol as C
from PIL import Image
A,B,H=C.noises();sky=np.load(C.TEX+'/sky.npy');W,HH=540,960
def look(p,t):
    f=np.array(t,float)-p;f/=np.linalg.norm(f);r=np.cross(f,[0,0,1]);r/=np.linalg.norm(r);return np.stack([r,np.cross(r,f),-f],1)
ims=[]
for cam,tg,rot in(((30,-95,17),(13,0,12),150),((-55,-95,26),(0,0,14),120)):
    cam=np.array(cam,float);R=look(cam,tg);tanv=18/50;az,el=np.radians(20+rot),np.radians(34);sun=np.array([np.cos(az)*np.cos(el),np.sin(az)*np.cos(el),np.sin(el)])
    P=np.array([-60,90,-130,10,110,-3.,24,1.25,4.]);x=np.array([[0,0,2.5,1.5,.5]]);pf=np.zeros((0,5));split=np.full((HH,W),1e9,'f');shm,o,u,v=C.shadowmap(np.zeros((0,3)),sun)
    for k in(0,):
        t=time.time();F,Bk=C.march(W,HH,cam,R,tanv,split,A,B,H,P,x,pf,sun,shm,o,u,v,np.array([1.,.90,.78])*.95,np.array([.25,.36,.58]),np.array([.50,.68,.95]),0,0.,.22)
        print(time.time()-t)
    s=C.skylook(sky,W,HH,R,tanv,rot);o_=F[...,:3]+(1-F[...,3:])*s;v=o_*.72;ims.append(np.clip((v*(2.51*v+.03))/(v*(2.43*v+.59)+.14),0,1)**(1/2.2))
Image.fromarray((np.hstack(ims)*255).astype('uint8')).save(C.TEX+'/../out/c.jpg',quality=95)
