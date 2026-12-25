import sys,numpy as np
from PIL import Image,ImageFilter
def grade(i,o,c=1.0,warm=.0):
    im=Image.open(i).convert('RGB');a=np.asarray(im).astype(float)/255;W=im.width
    hi=np.clip((a.max(2,keepdims=True)-.72)/.28,0,1)*a;hb=Image.fromarray((hi*255).astype('uint8'));b=sum(np.asarray(hb.filter(ImageFilter.GaussianBlur(W*s))).astype(float)/255*w for s,w in((.008,.35),(.03,.35),(.08,.3)))
    a=1-(1-a)*(1-np.clip(b*.55,0,1));l=a.mean(2,keepdims=True)
    s=a*a*(3-2*a);a=a*(1-.55*c)+s*.55*c
    l=a.mean(2,keepdims=True);a=l+(a-l)*1.16
    a+=(np.array([.045,.008,-.035])*l+np.array([-.014,.0,.018])*(1-l))*(1+warm)
    h,w=a.shape[:2];y,x=np.mgrid[0:h,0:w];v=1-.26*np.clip((((x/w-.5)*1.5)**2+((y/h-.5)*1.5)**2),0,1);a*=v[...,None]
    a+=np.random.default_rng(1).normal(0,.010,(h,w,1));Image.fromarray((np.clip(a,0,1)*255).astype('uint8')).save(o)
if __name__=='__main__':grade(sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]))
