"""Combustion grids -> OpenVDB with emission colour baked from soot blackbody. usage: vdb.py simdir outdir frames..."""
import sys,os,numpy as np,bpy
import glob; sys.path+=[os.path.dirname(p) for p in glob.glob(os.path.join(os.path.dirname(os.path.dirname(np.__file__)),'bpy/*/python/lib/*/site-packages/openvdb.*.so'))]  # bundled with bpy
import openvdb
S,O=sys.argv[1:3]; os.makedirs(O,exist_ok=True); fr=[]
for a in sys.argv[3:]: fr+=list(range(*map(int,a.split(':')))) if ':' in a else [int(a)]
for f in fr:
    b=open(f'{S}/g{f:04d}.bin','rb'); n,_,nz=np.fromfile(b,'i4',3); Z,So,M=np.fromfile(b,'f4').reshape(3,n,n,nz); vx=.064/n*100
    T=np.where(Z<.14,Z/.14,1-(Z-.14)/.86*.8); K=300+T*1750
    e=So*np.exp(-24000/np.maximum(K,400)+24000/2050)           # Wien-law soot luminosity
    hot=np.clip((K-1150)/900,0,1)*(So>1e-4)
    zmm=(np.arange(nz)+.5)*.064/n-.020
    blue=np.exp(-((Z-.115)/.04)**2)*np.clip(1-So*6,0,1)*np.exp(-np.clip(zmm+.001,0,1)/.007)*(Z>.02)
    G=[]
    for name,g,tol in (('flame',e,2e-3),('hot',hot,1e-2),('blue',blue,1e-2),('smoke',M*np.clip(1-e*2,0,1),4e-3)):
        w=openvdb.FloatGrid(); w.copyFromArray(np.where(g<tol,0,g).astype('f4'),tolerance=0.); w.transform=openvdb.createLinearTransform(vx); w.transform.postTranslate((-3.2+vx/2,-3.2+vx/2,-2.0+vx/2)); w.name=name; w.gridClass=openvdb.GridClass.FOG_VOLUME; G.append(w)
    openvdb.write(f'{O}/f{f:04d}.vdb',grids=G)
    c=np.array([(e.sum((1,2))*np.arange(n)).sum(),(e.sum((0,2))*np.arange(n)).sum(),(e.sum((0,1))*np.arange(nz)).sum()])/(e.sum()+1e-9)
    np.save(f'{O}/l{f:04d}.npy',np.r_[(c+.5)*vx+[-3.2,-3.2,-2.0],e.sum()*vx**3])
