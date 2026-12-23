"""Popcorn lobes -> flake meshes, hull shards and kernel poses. usage: popmesh.py simdir outdir part nparts"""
import sys,os,numpy as np
from skimage.measure import marching_cubes
from scipy.spatial import cKDTree
from scipy.ndimage import map_coordinates,gaussian_filter
S,O,part,NP=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); os.makedirs(O,exist_ok=True)
n=34; raw=np.fromfile(S+'/meta.bin'); NK=len(raw)//(2+3*n); pop,size=raw[:2*NK].reshape(NK,2).T; rest=raw[2*NK:].reshape(NK,n,3)
X=np.stack([np.fromfile(f'{S}/k{f:04d}.bin').reshape(NK,n,8) for f in range(97)])
# billowy cellular noise volumes (tileable)
def cells(res,cnt,seed):
    r=np.random.default_rng(seed); p=r.random((cnt,3)); t=cKDTree(p,boxsize=1.); g=(np.stack(np.meshgrid(*[np.arange(res)/res]*3,indexing='ij'),-1)).reshape(-1,3)
    d=t.query(g,workers=1)[0].reshape(res,res,res)*cnt**(1/3); return d
N1,N2=cells(64,40,1),cells(96,420,2)
def samp(N,p): return map_coordinates(N,(p*N.shape[0]).T%N.shape[0],order=1,mode='grid-wrap')
def kabsch(a,b): # rotation taking a to b
    a=a-a.mean(0);b=b-b.mean(0);u,_,vt=np.linalg.svd(a.T@b);d=np.sign(np.linalg.det(vt.T@u.T));return vt.T@np.diag([1,1,d])@u.T
def flake(c,r,seed,grow):
    """implicit smooth union of lobes in the local frame"""
    R=np.abs(c).max()+r.max()*1.35; m=int(np.clip(2*R/.00019,48,168)); ax=np.linspace(-R,R,m); P=np.stack(np.meshgrid(ax,ax,ax,indexing='ij'),-1).reshape(-1,3).astype('f4')
    k=.00055*(.35+.65*grow); A=np.zeros((m,m,m),'f4'); h=ax[1]-ax[0]
    for ci,ri in zip(c,r): # each lobe only touches its own box
        w=ri+7*k; s0=np.clip(((ci-w+R)/h).astype(int),0,m); s1=np.clip(((ci+w+R)/h).astype(int)+2,0,m); g=[ax[s0[d]:s1[d]]-ci[d] for d in range(3)]
        q=np.sqrt(g[0][:,None,None]**2+g[1][None,:,None]**2+g[2][None,None,:]**2); A[s0[0]:s1[0],s0[1]:s1[1],s0[2]:s1[2]]+=np.exp(np.minimum(-(q-ri*1.02)/k,40))
    acc=A.ravel()
    sd=-k*np.log(acc+1e-30); near=np.abs(sd)<.0045
    q=P[near]/.0125+seed*.37; d=(.62-samp(N1,q*.55))*.0028+(.55-samp(N2,q*.62+.3))*.0015
    sd[near]-=d*grow; v,t,_,_=marching_cubes(gaussian_filter(sd.reshape(m,m,m),.6),0.); return v*(2*R/(m-1))-R,t
def shape(f,q):
    s=X[f,q]; x=s[:,:3]; com=x.mean(0); R=kabsch(rest[q],x); return s,x,com,R
cache={}
def make(f,q):
    s,x,com,R=shape(f,q); age=f*.003-pop[q]
    if age<=0: return None
    g=float(np.clip(age/.03,0,1)); final=age>.075
    if final and q in cache: v,t,c,ref=cache[q]; R2=kabsch(ref,x); return (v@R2.T+com),t,c,R
    loc=(x-com)@R; v,t=flake(loc,s[:,3],q,g)
    d=np.sqrt(((v[:,None]-loc[None,26:])**2).sum(-1)).min(1); c=np.clip(1-(d-.0034)/.0020,0,1)
    if final: cache[q]=(v,t,c,loc)
    return (v@R.T+com),t,c,R
def one(f):
    V=[];T=[];C=[];Q=[];W=[];nv=0;pose=np.zeros((NK,16))
    for q in range(NK):
        s,x,com,R=shape(f,q); pose[q]=[f*.003>pop[q],size[q],*com,*R.ravel(),0,0]
        r=make(f,q)
        if r: V.append(r[0]);T.append(r[1]+nv);C.append(r[2]); Q.append((r[0]-com)@R+q*.031); W.append(X[f,q][cKDTree(x).query(r[0],k=5)[1],5:].mean(1)*.003);nv+=len(r[0])
    z=dict(pose=pose,x=X[f][:,:,:4])
    if V: z.update(v=np.concatenate(V).astype('f4'),f=np.concatenate(T).astype('i4'),c=np.concatenate(C).astype('f4'),loc=np.concatenate(Q).astype('f4'),d=np.concatenate(W).astype('f4'))
    np.savez(f'{O}/m{f:04d}.npz',pop=pop,**z)
fr=[int(a) for a in sys.argv[5:]] or range(part*96//NP,(part+1)*96//NP)
for f in fr: one(f)
