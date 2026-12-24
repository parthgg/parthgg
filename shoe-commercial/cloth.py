"""Garments with real cloth physics. drape(run,tag) takes the posed runner, simulates shorts then singlet over the moving body
(Blender cloth solver, metres, own process) and swaps the stiff patterns for the simulated fabric. Results are cached per shot."""
import sys,os,subprocess,hashlib,numpy as np,bpy
TEX=os.environ.get('CACHE','/tmp/claude-0/s/839492634861/scratchpad/tex');K=44
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def margin(P):
    x,y,z=P.T;ay=np.abs(y);arm=24-13*ss(41,57,z)-ay;nz=(z-72)/9*(1-.45*ss(2,9,x));nk=(np.sqrt((y/7.6)**2+nz**2)-1)*7;return np.minimum(np.minimum(arm,nk),z-9)
def evalmesh(o,co,lv,frames=None):
    """subdivided positions of a pattern/skin for a list of control-cage frames"""
    m=o.data.copy();q=bpy.data.objects.new('tmp',m);bpy.context.collection.objects.link(q);sb=q.modifiers.new('s','SUBSURF');sb.levels=lv;out=[];F=rest=None
    for X in co:
        m.vertices.foreach_set('co',np.asarray(X,'f').ravel());m.update();q.update_tag();dg=bpy.context.evaluated_depsgraph_get();dg.update();e=q.evaluated_get(dg).to_mesh();v=np.empty(len(e.vertices)*3,'f');e.vertices.foreach_get('co',v);out.append(v.reshape(-1,3).copy())
        if F is None:
            F=np.empty(len(e.loops),int);e.loops.foreach_get('vertex_index',F);F=F.reshape(-1,4);a=e.attributes['rest'];rest=np.empty(len(e.vertices)*3,'f');a.data.foreach_get('vector',rest);rest=rest.reshape(-1,3).copy()
    bpy.data.objects.remove(q);bpy.data.meshes.remove(m);return np.array(out),F,rest
def calm(X,n=5):
    """remove solver jitter: symmetric (lag-free) temporal filter on the motion relative to the garment's centre, stronger only where a vertex flickers"""
    c=X.mean(1,keepdims=True);Y=X-c
    for _ in range(n):
        A=np.zeros_like(Y);A[1:-1]=.25*(Y[2:]-2*Y[1:-1]+Y[:-2]);m=np.linalg.norm(A,axis=2);m[1:-1]=np.maximum(np.maximum(m[:-2],m[2:]),m[1:-1]);Y=Y+A*np.clip((m-.08)/.25,0,1)[...,None]
    return Y+c
def drape(run,tag):
    obs={q['name']:q for q in run.obs};key=hashlib.md5(b''.join(obs[n]['fr'][i].astype('f4').tobytes() for n in('shorts','singlet') if n in obs for i in range(0,len(obs[n]['fr']),4))).hexdigest()[:12];out=f'{TEX}/cloth_{tag}_{key}.npz'      # delete the cache by hand after changing solver settings
    if os.environ.get('MIGRATE'):
        import glob;os.rename(glob.glob(f'{TEX}/cloth_{tag}_*.npz')[0],out)
    if not os.path.exists(out):
        A=run.args;n=len(A);h0=A[0][0];v=A[1][0]-A[0][0];c0=(run.J['R'][0]+run.J['L'][0])/2;neu={k:run.J[k][2]-c0 for k in A[0][1]};NU=dict(spine=(0,0,0),neck=(0,0,0),R=(0,40,14,0,0,10),L=(0,40,14,0,0,10));u1={**NU,**A[0][5]}
        keep={k:len(q['fr']) for k,q in obs.items()};L=lambda a,b,t:tuple(np.array(a,float)*(1-t)+np.array(b,float)*t)
        for i in range(K):                                                           # ease from the rest stance into the first frame, arriving at its speed
            t=float(ss(0,.8,i/K));j=K-i;h=h0-v*(j if j<12 else 6+j/2.);run.pose(h,{k:h+neu[k]*(1-t)+(A[0][1][k]-h0)*t for k in neu},A[0][2]*t,A[0][3]*t,A[0][4]*t,{k:L(NU[k],u1[k],t) for k in NU},rec=False)
        D={}
        for k,q in obs.items():
            pre=q['fr'][keep[k]:];q['fr']=q['fr'][:keep[k]];X,F,r=evalmesh(q['o'],pre+q['fr'],1)
            if k=='skin_body':                                                        # collide only with what the clothes can touch
                w=np.abs(r[:,1]);ok=(r[:,2]>run.hem-14)&(r[:,2]<72)&(w<30-.25*np.clip(r[:,2]-30,0,40));f=F[ok[F].all(1)];ids,inv=np.unique(f,return_inverse=True);X,F,r=X[:,ids],inv.reshape(-1,4),r[ids]
            if k!='skin_body':
                ok=(margin(r)>-1.7) if k=='singlet' else r[:,2]>run.hem-1.6
                f=F[ok[F].all(1)];ids,inv=np.unique(f,return_inverse=True);X,F,r=X[:,ids],inv.reshape(-1,4),r[ids]
            D[k+'_X'],D[k+'_F'],D[k+'_r']=X/100,F,r
        p=f'{TEX}/cloth_in_{tag}_{os.getpid()}.npz';np.savez(p,**D);subprocess.run([sys.executable,os.path.abspath(__file__),p,out],check=True,stdout=subprocess.DEVNULL);os.remove(p)
    D=np.load(out)
    import bmesh                                                                    # skin well under the clothes is not rendered, so it can never show through
    q=obs['skin_body'];P=run.V[q['ids']];hid=((P[:,2]>run.hem+8)&(P[:,2]<30)&(np.abs(P[:,1])<27))|((margin(P)>4)&(P[:,2]<62) if 'singlet' in obs else False);bm=bmesh.new();bm.from_mesh(q['o'].data);bm.verts.ensure_lookup_table();bmesh.ops.delete(bm,geom=[f for f in bm.faces if all(hid[v.index] for v in f.verts)],context='FACES_ONLY');bm.to_mesh(q['o'].data);bm.free()
    for k in('shorts','singlet'):
        q=obs.get(k)
        if q is None:continue
        o=q['o'];mat=o.data.materials[0];run.obs.remove(q);bpy.data.objects.remove(o);X,F,r=calm(D[k+'_X']),D[k+'_F'],D[k+'_r'];m=bpy.data.meshes.new(k);m.from_pydata(r.tolist(),[],F.tolist());m.polygons.foreach_set('use_smooth',np.ones(len(F),bool));a=m.attributes.new('rest','FLOAT_VECTOR','POINT');a.data.foreach_set('vector',r.ravel().astype('f'));m.materials.append(mat)
        o=bpy.data.objects.new(k,m);bpy.context.collection.objects.link(o);mc=o.modifiers.new('mc','MESH_CACHE');sb=o.modifiers.new('sub','SUBSURF');sb.levels=sb.render_levels=2;so=o.modifiers.new('sol','SOLIDIFY');so.thickness=.10;so.offset=1;run.extra.append(dict(fr=list(X),name=k,mc=mc))
def sim(inp,out):
    import struct
    D=np.load(inp);bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;n=D['skin_body_X'].shape[0];sc.frame_start=1;sc.frame_end=n;sc.render.fps=24;sc.gravity=(0,0,-9.81);tmp=[];res={}
    def add(k,X,F):
        m=bpy.data.meshes.new(k);m.from_pydata(X[0].tolist(),[],F.tolist());m.polygons.foreach_set('use_smooth',np.ones(len(F),bool));o=bpy.data.objects.new(k,m);sc.collection.objects.link(o);p=f'{inp}.{k}.pc2';tmp.append(p);open(p,'wb').write(struct.pack('<12siiffi',b'POINTCACHE2\0',1,X.shape[1],1.,1.,len(X))+X.astype('<f4').tobytes())
        mc=o.modifiers.new('mc','MESH_CACHE');mc.cache_format='PC2';mc.filepath=p;mc.frame_start=1;mc.interpolation='LINEAR';mc.forward_axis='POS_Y';mc.up_axis='POS_Z';return o
    def collider(o,th):o.modifiers.new('c','COLLISION');o.collision.thickness_outer=th;o.collision.thickness_inner=.02;o.collision.cloth_friction=8
    collider(add('body',D['skin_body_X'],D['skin_body_F']),.0025)
    for k in('shorts','singlet'):
        if k+'_X' not in D:continue
        F,r=D[k+'_F'],D[k+'_r'];o=add(k,D[k+'_X'],F);z=r[:,2];w=ss(20,26,z) if k=='shorts' else ss(55,63,z);g=o.vertex_groups.new(name='pin')
        for i in np.nonzero(w>0)[0]:g.add([int(i)],float(w[i]),'REPLACE')
        c=o.modifiers.new('cloth','CLOTH');s=c.settings;s.quality=9;s.mass=.12 if k=='singlet' else .16;s.tension_stiffness=s.compression_stiffness=14;s.shear_stiffness=4;s.bending_stiffness=.035 if k=='singlet' else .08;s.tension_damping=s.compression_damping=5;s.bending_damping=.5;s.air_damping=1.5;s.vertex_group_mass='pin';s.pin_stiffness=6
        cs=c.collision_settings;cs.collision_quality=4;cs.distance_min=.0025;cs.use_self_collision=True;cs.self_distance_min=.002;c.point_cache.frame_start=1;c.point_cache.frame_end=n;X=[]
        import time;t0=time.time()
        for f in range(1,n+1):
            if f%10==0:print(k,len(r),f,round(time.time()-t0,1),file=sys.stderr,flush=True)
            sc.frame_set(f);e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());v=np.empty(len(e.data.vertices)*3,'f');e.data.vertices.foreach_get('co',v);X.append(v.reshape(-1,3).copy())
        X=np.array(X);assert np.isfinite(X).all();res[k+'_X']=(X[K:]*100).astype('f4');res[k+'_F'],res[k+'_r']=F,r
        o.modifiers.remove(c);bpy.data.objects.remove(o)
        if k=='shorts' and 'singlet_X' in D:collider(add('shortsc',X,F),.002)
    np.savez(out+'.tmp.npz',**res);os.replace(out+'.tmp.npz',out)
    for p in tmp:os.remove(p)
if __name__=='__main__':sim(*sys.argv[1:3])
