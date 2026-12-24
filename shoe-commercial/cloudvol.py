"""Volumetric cloudscape at shoe scale (cm). Ray-marched, multiple-scattering approximation, split at the shoe's depth
so vapour really passes in front of, around and behind the product."""
import numpy as np,os
from numba import njit,prange
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
TEX=os.environ.get('TEXDIR','/tmp/claude-0/s/839492634861/scratchpad/tex')
def _worley(n,cells,seed):
    r=np.random.default_rng(seed);g=np.stack(np.meshgrid(*[np.arange(cells)]*3,indexing='ij'),-1).reshape(-1,3);p=((g+r.random(g.shape))/cells)%1
    a=(np.arange(n)+.5)/n;q=np.stack(np.meshgrid(a,a,a,indexing='ij'),-1).reshape(-1,3);d,_=cKDTree(p,boxsize=1).query(q,workers=-1);return np.clip(1-d*cells/1.05,0,1).reshape(n,n,n).astype('f')
def noises():
    f=TEX+'/cloudnoise.npz'
    if not os.path.exists(f):
        n=128;w=[_worley(n,c,c) for c in(4,8,16,32)]
        def pf(s,seed):
            g=gaussian_filter(np.random.default_rng(seed).standard_normal((n,n,n)).astype('f'),s,mode='wrap');return g/g.std()
        A=w[0]*.55+w[1]*.28+w[2]*.12+w[3]*.05+.045*pf(9,1);B=w[1]*.42+w[2]*.33+w[3]*.25+.05*pf(3,2)
        nz=lambda x:((x-x.mean())/x.std()).astype('f')
        m=1024;H=np.zeros((m,m));r=np.random.default_rng(5)
        for s,a in((60,1.),(24,.55),(10,.28)):
            g=gaussian_filter(r.standard_normal((m,m)),s,mode='wrap');H+=a*g/g.std()
        np.savez(f,A=nz(A),B=nz(B),H=(H/H.std()).astype('f'))
    z=np.load(f);return z['A'],z['B'],z['H']
@njit(fastmath=True,inline='always')
def t3(G,x,y,z):
    x*=128.;y*=128.;z*=128.;fx=np.floor(x);fy=np.floor(y);fz=np.floor(z);u=x-fx;v=y-fy;w=z-fz;i=int(fx)&127;j=int(fy)&127;k=int(fz)&127;a=(i+1)&127;b=(j+1)&127;c=(k+1)&127
    return ((G[i,j,k]*(1-u)+G[a,j,k]*u)*(1-v)+(G[i,b,k]*(1-u)+G[a,b,k]*u)*v)*(1-w)+((G[i,j,c]*(1-u)+G[a,j,c]*u)*(1-v)+(G[i,b,c]*(1-u)+G[a,b,c]*u)*v)*w
@njit(fastmath=True,inline='always')
def t2(G,x,y):
    x*=1024.;y*=1024.;fx=np.floor(x);fy=np.floor(y);u=x-fx;v=y-fy;i=int(fx)&1023;j=int(fy)&1023;a=(i+1)&1023;b=(j+1)&1023
    return (G[i,j]*(1-u)+G[a,j]*u)*(1-v)+(G[i,b]*(1-u)+G[a,b]*u)*v
@njit(fastmath=True)
def dens(x,y,z,A,B,H,P,pr,pf,drift,lod):
    # P: x0,x1,y0,y1 of the calm lane, transition, level, swell amplitude, billow amplitude
    dx=max(P[0]-x,0.,x-P[1]);dy=max(P[2]-y,0.,y-P[3]);r=np.sqrt(dx*dx+dy*dy);k=min(max(r/P[4],0.),1.);k=k*k*(3-2*k)
    h=P[5]+k*(P[6]*t2(H,x/5200.+.13,y/5200.+.37)+P[8])
    for q in range(len(pr)):                              # footprints: pressed core, pushed-up expanding rim
        ex=(x-pr[q,0]-13.5)/17.;ey=(y-pr[q,1])/8.5;e=np.sqrt(ex*ex+ey*ey)
        if e<5.:
            a=pr[q,2];h+=-a*np.exp(-e*e*e*.8)+a*pr[q,4]*np.exp(-((e-pr[q,3])/.42)**2)
    T=9.+13.*k;f=(h-z)/T
    if f<-3.2-0*k: 
        if len(pf)==0:return 0.
    d=0.
    if f>-3.2:
        amp=P[7]*(.74+.26*k)
        d=f+amp*(.62*t3(A,x/170.+drift,y/170.,z/170.)+.34*t3(A,x/61.+.3,y/61.+drift,z/61.))
        if lod<2:d+=amp*.20*t3(B,x/34.,y/34.,z/34.-drift)
        if lod<1:d+=.13*t3(B,x/11.3,y/11.3,z/11.3)
        if f<-1.1:d-=(-f-1.1)*.55                             # no detached crumbs
        d*=1.15
    for q in range(len(pf)):                              # thrown vapour
        ax=x-pf[q,0];ay=y-pf[q,1];az=z-pf[q,2];rr=pf[q,3];s2=ax*ax+ay*ay+az*az
        if s2<rr*rr*2.6:
            e=(1-np.sqrt(s2)/rr)*1.1+.42*t3(B,ax/36.+q*.37,ay/36.+q*.61,az/36.)+(.22*t3(B,x/12.,y/12.,z/12.) if lod<2 else 0.)
            if e>0:d=max(d,0.)+min(e,1.)*pf[q,4]
    return min(max(d,0.),1.)
@njit(fastmath=True,inline='always')
def hg(c,g):return (1-g*g)/(1+g*g-2*g*c)**1.5
@njit(parallel=True,fastmath=True)
def march(W,HH,cam,R,tanv,split,A,B,H,P,pr,pf,sun,shm,sh0,shu,shv,suncol,amb,hz,seed,drift,sig):
    """-> front rgba, back rgba (premultiplied)"""
    F=np.zeros((HH,W,4),np.float32);Bk=np.zeros((HH,W,4),np.float32);Zm=np.zeros((HH,W),np.float32);asp=W/HH
    for j in prange(HH):
        for i in range(W):
            sx=(2*(i+.5)/W-1)*tanv*asp;sy=(1-2*(j+.5)/HH)*tanv;l=1/np.sqrt(sx*sx+sy*sy+1);d0=(R[0,0]*sx+R[0,1]*sy-R[0,2])*l;d1=(R[1,0]*sx+R[1,1]*sy-R[1,2])*l;d2=(R[2,0]*sx+R[2,1]*sy-R[2,2])*l
            c=d0*sun[0]+d1*sun[1]+d2*sun[2];p0=.72*hg(c,.55)+.28*hg(c,-.15);p1=.7*hg(c,.3)+.3;zs=split[j,i]/l   # planar z -> ray distance
            jit=(52.9829189*((.06711056*(i+5.588*seed)+.00583715*(j+5.588*seed))%1))%1
            t=6.+jit*1.2;tr=1.;r=g=b=0.;back=False;trf=1.;tc=-9.;tau=0.;zz=0.;ww=0.;top=P[5]+P[6]*2.6+P[8]+60.
            if cam[2]>top and d2<0:t=max(t,(cam[2]-top)/-d2)
            while t<7000. and tr>.006:
                if not back and t>=zs:
                    F[j,i,0]=r;F[j,i,1]=g;F[j,i,2]=b;F[j,i,3]=1-tr;trf=tr;r=g=b=0.;tr=1.;back=True
                x=cam[0]+d0*t;y=cam[1]+d1*t;z=cam[2]+d2*t
                if z>top and d2>0:break
                st=max(.8,.0075*t);lod=0 if t<240 else 1 if t<620 else 2
                D=dens(x,y,z,A,B,H,P,pr,pf,drift,lod)/(1+t/1500.)
                if D<=.002:t+=st*1.5;continue
                if not back and t+st>zs:st=max(zs-t,.02)
                if t>=tc:                                             # light changes slowly along the ray: refresh every other step
                  tau=0.;ls=2.2;lt=ls*(.4+.6*jit);tc=t+st*1.5
                  for q in range(5):
                    tau+=dens(x+sun[0]*lt,y+sun[1]*lt,z+sun[2]*lt,A,B,H,P,pr,pf,drift,2)*ls*1.35;ls*=2.05;lt+=ls*.8
                  tau*=sig
                # product shadow
                ax=x-sh0[0];ay=y-sh0[1];az=z-sh0[2];u=(ax*shu[0]+ay*shu[1]+az*shu[2])*2+shm.shape[1]/2;v=(ax*shv[0]+ay*shv[1]+az*shv[2])*2+shm.shape[0]/2;s=0.
                if 0<=u<shm.shape[1]-1 and 0<=v<shm.shape[0]-1:s=shm[int(v),int(u)]
                sh=1-.86*s;ab=np.exp(-D*sig*st)
                sc=sh*(1.05*np.exp(-tau)*p0+.42*np.exp(-tau*.30)*p1+.13*np.exp(-tau*.08))+.03*s
                pw=1-.55*np.exp(-D*4.)                               # darker, crisper creases between billows
                up=min(max((z-P[5]+26.)/58.,0.),1.);am=(.25+.75*up)*(1-.35*s);w=tr*(1-ab);hzf=1-np.exp(-t/4200.);zz+=w*t;ww+=w
                cr=sc*suncol[0]*pw+am*amb[0];cg=sc*suncol[1]*pw+am*amb[1];cb=sc*suncol[2]*pw+am*amb[2]
                r+=w*(cr*(1-hzf)+hz[0]*hzf);g+=w*(cg*(1-hzf)+hz[1]*hzf);b+=w*(cb*(1-hzf)+hz[2]*hzf);tr*=ab;t+=st
            Zm[j,i]=zz/ww if ww>.02 else 7000.
            if not back:
                if zs<7000.:pass
                F[j,i,0]=r;F[j,i,1]=g;F[j,i,2]=b;F[j,i,3]=1-tr
            else:Bk[j,i,0]=r;Bk[j,i,1]=g;Bk[j,i,2]=b;Bk[j,i,3]=1-tr
    return F,Bk,Zm
def skylook(sky,W,HH,R,tanv,rot):
    x=(2*(np.arange(W)+.5)/W-1)*tanv*W/HH;y=(1-2*(np.arange(HH)+.5)/HH)*tanv;X,Y=np.meshgrid(x,y);d=np.stack([X,Y,-np.ones_like(X)],-1)@R.T;d/=np.linalg.norm(d,axis=-1,keepdims=True)
    from scipy.ndimage import map_coordinates
    az=np.arctan2(d[...,1],d[...,0])-np.radians(rot);h,w=sky.shape[:2];u=((.5-az/(2*np.pi))%1)*w-.5;v=(.5-np.arcsin(np.clip(d[...,2],-1,1))/np.pi)*h-.5
    return np.stack([map_coordinates(sky[...,k],[v,u],order=1,mode='grid-wrap') for k in range(3)],-1).astype('f')
def shadowmap(pts,sun,size=300):
    """splat evaluated shoe/leg vertices along the sun direction (0.5 cm texels)"""
    u=np.cross([0,0,1.],sun);u/=np.linalg.norm(u);v=np.cross(sun,u);m=np.zeros((size,size),'f')
    if len(pts)==0:return m,np.zeros(3),u,v
    o=pts.mean(0);q=pts-o;a=(q@u*2+size/2).astype(int);b=(q@v*2+size/2).astype(int);k=(a>=0)&(a<size)&(b>=0)&(b<size);m[b[k],a[k]]=1
    from scipy.ndimage import binary_closing
    m=binary_closing(m>0,iterations=3).astype('f');return gaussian_filter(m,1.6),o,u,v
