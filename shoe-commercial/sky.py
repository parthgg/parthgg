"""Own volumetric cloud ray-marcher (numba) -> equirect sky panorama. Nothing external."""
import numpy as np,sys,time,os
from numba import njit,prange
from scipy.ndimage import zoom,gaussian_filter
S='/tmp/claude-0/s/839492634861/scratchpad/tex/';W=int(sys.argv[1]);H=W//2
SUN_AZ,SUN_EL=np.radians(20),np.radians(34);SUN=np.array([np.cos(SUN_AZ)*np.cos(SUN_EL),np.sin(SUN_AZ)*np.cos(SUN_EL),np.sin(SUN_EL)])
rng=np.random.default_rng(7)
def noise(sh,cell):
    n=[int(np.ceil(s/cell))+3 for s in sh];z=zoom(rng.random(n).astype('f'),cell,order=2)[:sh[0],:sh[1],:sh[2]];return (z-z.mean())/z.std()
@njit(parallel=True,fastmath=True)
def blobs(sh,P):
    D=np.full(sh,-9.,np.float32)
    for i in prange(sh[0]):
        for j in range(sh[1]):
            for k in range(sh[2]):
                b=-9.
                for q in range(len(P)):
                    d=1-np.sqrt((i-P[q,0])**2+(j-P[q,1])**2+(k-P[q,2])**2)/P[q,3]
                    if d>b:b=d
                D[i,j,k]=b
    return D
def cloud(sh,nb,flat):
    P=[]
    for k in range(nb):
        h=rng.random()**1.3*(.55 if flat else 1);sp=1-h*(.72 if flat else .5);r=sh[2]*rng.uniform(.10,.24)*(1-.3*h)*(1.2 if flat else 1)
        P.append((sh[0]/2+rng.normal()*sh[0]*.16*sp,sh[1]/2+rng.normal()*sh[1]*.15*sp,sh[2]*(.2+.62*h),r))
    P=np.array(P)
    # small surface puffs seeded on the big ones -> cauliflower look
    Q=[]
    for p in P:
        for _ in range(26):
            v=rng.normal(size=3);v[2]=abs(v[2])*1.1;v/=np.linalg.norm(v);r=p[3]*rng.uniform(.2,.42);Q.append((*(p[:3]+v*p[3]*.92),r))
    f=np.maximum(blobs(sh,P),blobs(sh,np.array(Q))*.45)
    f+=sum(a*(.75-np.abs(noise(sh,q))) for q,a in((18,.16),(9,.13),(4.5,.11),(2.3,.07)))
    X=[np.arange(s,dtype='f') for s in sh];bz=np.clip((X[2]-sh[2]*.12)/(sh[2]*.1),0,1);f=f-(1-bz)[None,None]*.8
    for a in range(3):
        e=np.minimum(X[a],sh[a]-1-X[a])/8;f=np.minimum(f,(e-.05).reshape([-1 if q==a else 1 for q in range(3)]))
    return np.clip(f*3.2,0,1).astype('f')
@njit(fastmath=True)
def tri(G,x,y,z):
    a,b,c=G.shape
    if x<0 or y<0 or z<0 or x>=a-1 or y>=b-1 or z>=c-1:return 0.
    i,j,k=int(x),int(y),int(z);u,v,w=x-i,y-j,z-k
    return ((G[i,j,k]*(1-u)+G[i+1,j,k]*u)*(1-v)+(G[i,j+1,k]*(1-u)+G[i+1,j+1,k]*u)*v)*(1-w)+((G[i,j,k+1]*(1-u)+G[i+1,j,k+1]*u)*(1-v)+(G[i,j+1,k+1]*(1-u)+G[i+1,j+1,k+1]*u)*v)*w
@njit(parallel=True,fastmath=True)
def shadow(G,d,sc):
    a,b,c=G.shape;T=np.zeros((a//2+1,b//2+1,c//2+1),np.float32)
    for i in prange(T.shape[0]):
        for j in range(T.shape[1]):
            for k in range(T.shape[2]):
                s=0.;t=1.5
                while t<130:
                    st=1.5+t*.06;x,y,z=2*i+d[0]*t,2*j+d[1]*t,2*k+d[2]*t
                    if x<0 or y<0 or z<0 or x>a or y>b or z>c:break
                    s+=tri(G,x,y,z)*st;t+=st
                T[i,j,k]=s
    return T
@njit(fastmath=True)
def hg(c,g):return (1-g*g)/(1+g*g-2*g*c)**1.5
@njit(parallel=True,fastmath=True)
def march(W,H,y1,Gs,Ts,I,sun,sky):
    O=np.zeros((y1,W,4),np.float32);n=len(I)
    for y in prange(y1):
        el=np.pi*(.5-(y+.5)/H)
        for x in range(W):
            az=2*np.pi*(.5-(x+.5)/W);d0,d1,d2=np.cos(az)*np.cos(el),np.sin(az)*np.cos(el),np.sin(el)
            cs=d0*sun[0]+d1*sun[1]+d2*sun[2];p0=.75*hg(cs,.45)+.25*hg(cs,-.2);p1=.8*hg(cs,.25)+.2;p2=1.
            r=g=b=0.;tr=1.
            for q in range(n):                         # already sorted near -> far
                k,ca,sa,lx,ly,lz,s=int(I[q,0]),I[q,1],I[q,2],I[q,3],I[q,4],I[q,5],I[q,6];G=Gs[k];T=Ts[q];a,bb,c=G.shape
                ox=(-lx*ca-ly*sa)/s+a/2;oy=(lx*sa-ly*ca)/s+bb/2;oz=-lz/s
                dx=(d0*ca+d1*sa)/s;dy=(-d0*sa+d1*ca)/s;dz=d2/s
                t0,t1=0.,1e9
                for o,dd,L in((ox,dx,a-1.),(oy,dy,bb-1.),(oz,dz,c-1.)):
                    if abs(dd)<1e-9:dd=1e-9
                    u,v=-o/dd,(L-o)/dd
                    if u>v:u,v=v,u
                    t0=max(t0,u);t1=min(t1,v)
                if t0>=t1:continue
                h=((x*73856093^y*19349663)&1023)/1023.;st=.9*s;t=t0+h*st
                dist=np.sqrt(lx*lx+ly*ly);haze=np.exp(-dist/5200.)
                while t<t1 and tr>.004:
                    X,Y,Z=ox+dx*t,oy+dy*t,oz+dz*t;D=tri(G,X,Y,Z)
                    if D<.004: t+=st*1.6;continue
                    tau=tri(T,X/2,Y/2,Z/2)*.42;ab=np.exp(-D*.42*st/s)
                    sc=1.15*np.exp(-tau)*p0+.62*np.exp(-tau*.28)*p1+.36*np.exp(-tau*.07)*p2
                    am=.32+.68*(Z/c);w=tr*(1-ab)
                    cr=sc*1.0*.78+am*.30;cg=sc*.925*.78+am*.40;cb=sc*.83*.78+am*.58
                    r+=w*(cr*haze+(1-haze)*sky[0]);g+=w*(cg*haze+(1-haze)*sky[1]);b+=w*(cb*haze+(1-haze)*sky[2]);tr*=ab;t+=st
            O[y,x,0]=r;O[y,x,1]=g;O[y,x,2]=b;O[y,x,3]=1-tr
    return O
if __name__=='__main__':
    t=time.time();specs=[((190,150,130),44,0),((230,180,84),60,1),((140,130,175),50,0)];G=[cloud(*s) for s in specs];print('grids',time.time()-t)
    I=[]
    def put(k,az,dist,z,s):
        a=np.radians(az);r=rng.uniform(0,6.28);I.append((k,np.cos(r),np.sin(r),np.cos(a)*dist,np.sin(a)*dist,z,s))
    for n,dist,z,s in((12,430,-150,1.05),(15,760,-185,1.6),(18,1300,-230,2.3),(20,2300,-280,3.6)):
        for q in range(n): put(1,360*q/n+rng.uniform(-9,9)+dist,dist*rng.uniform(.85,1.2),z,s*rng.uniform(.85,1.15))
    # hero towers. directions used by the film: +Y (az 90) and -Y (az -90)
    for az,k,dist,s in((66,2,1250,1.9),(118,0,1050,1.5),(98,0,2300,2.0),(140,2,1700,2.0),(44,0,1500,1.5),(-62,2,1300,1.8),(-88,0,2400,2.1),(-116,0,1100,1.5),(-140,2,1700,1.8),(10,0,2000,1.7),(182,2,1700,2.0),(-20,2,2000,1.8)):put(k,az,dist*.62,-150,s*1.05)
    I=np.array(sorted(I,key=lambda q:q[3]**2+q[4]**2));T=[]
    for q in I:
        d=np.array([SUN[0]*q[1]+SUN[1]*q[2],-SUN[0]*q[2]+SUN[1]*q[1],SUN[2]]);T.append(shadow(G[int(q[0])],d,1.))
    print('shadow',time.time()-t);y1=int(H*.68);O=march(W,H,y1,tuple(G),tuple(T),I,SUN,np.array([.50,.68,.95]));print('march',time.time()-t)
    el=np.pi*(.5-(np.arange(H)+.5)/H);az=2*np.pi*(.5-(np.arange(W)+.5)/W);E,A=np.meshgrid(el,az,indexing='ij')
    cs=np.cos(E)*np.cos(A)*SUN[0]+np.cos(E)*np.sin(A)*SUN[1]+np.sin(E)*SUN[2];h=np.clip(np.sin(E),0,1)[...,None]
    zen,hor=np.array([.014,.105,.46]),np.array([.34,.60,1.0]);sky=zen+(hor-zen)*np.exp(-h*4.6);sky=sky*(1+.0*cs[...,None])+np.array([1,.85,.65])*(.22*np.exp((cs-1)*9)+.7*np.exp((cs-1)*90))[...,None]
    low=np.clip(-np.sin(E)*5,0,1)[...,None];sky=sky*(1-low)+np.array([.62,.72,.88])*low
    np.save(S+'sky_clear.npy',sky[::4,::4].astype('f'))
    sky[:y1]=sky[:y1]*(1-O[...,3:])+O[...,:3];np.save(S+'sky.npy',sky.astype('f'));print('done',time.time()-t)
    from PIL import Image
    v=np.clip(sky*.9,0,None);v=np.clip((v*(2.51*v+.03))/(v*(2.43*v+.59)+.14),0,1)**(1/2.2);Image.fromarray((v*255).astype('uint8')[:int(H*.7)]).resize((2048,int(2048*H*.7/W))).save(S+'../out/sky.png')
