"""Particles -> smooth triangle mesh. usage: mesh.py indir outdir spacing voxel iso first last step"""
import sys,subprocess,numpy as np,os,tempfile
from skimage.measure import marching_cubes
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter,distance_transform_edt
ind,out,sp,vx,iso=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]),float(sys.argv[5])
a,b,st=map(int,sys.argv[6:9]); os.makedirs(out,exist_ok=True)
surf=os.environ['SURF']; tmp=tempfile.mktemp(dir=out,suffix='.f32')
for f in range(a,b,st):
    subprocess.run([surf,f'{ind}/p{f:04d}.bin',tmp,str(sp),str(vx)],check=True)
    with open(tmp,'rb') as F:
        g=np.fromfile(F,'i4',3); lo=np.fromfile(F,'f4',3); h=np.fromfile(F,'f4',1)[0]; d=np.fromfile(F,'f4').reshape(g)
    d=np.minimum(d,1.4); 
    if len(sys.argv)>10: # seal pinholes in thin films: morphological closing with a ball, only above the pool surface
        R=float(sys.argv[9]); k0=max(0,int((float(sys.argv[10])-lo[2])/h)); D=d[:,:,k0:]; m=int(R)+3
        film=np.pad(D>.24,m); gap=distance_transform_edt(distance_transform_edt(~film)<=R)
        new=(gap>R)&~film; thick=(gap>R-1.6)&(distance_transform_edt(~new)<=2.2)
        c=(slice(m,-m),)*3; D[...]=np.where(thick[c],np.maximum(D,.8),D)
    d=gaussian_filter(d,1.1)
    v,t,n,_=marching_cubes(d,iso)
    v=(v*h+lo).astype('f4'); P=np.fromfile(f'{ind}/p{f:04d}.bin','f4').reshape(-1,3); W=np.fromfile(f'{ind}/d{f:04d}.bin','f4').reshape(-1,3)
    # displacement per frame at each vertex: mean of the 4 nearest particles
    d=W[cKDTree(P[::2]).query(v,k=4,workers=1)[1]*2].mean(1)
    np.savez(f'{out}/m{f:04d}.npz',v=v,f=t.astype('i4'),d=d)
os.remove(tmp)
