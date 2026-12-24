"""comp.py layers_dir out_dir shot f0,f1,step [scale] : volumetrics, optical blur, film response -> graded PNG"""
import sys,os,time,glob,numpy as np,OpenEXR,bpy
from scipy.ndimage import gaussian_filter as gf,minimum_filter,zoom,map_coordinates
import cloudvol as C
IN,OUTD,SH=sys.argv[1:4];f0,f1,fs=[int(q) for q in sys.argv[4].split(',')];SC=float(sys.argv[5]) if len(sys.argv)>5 else .75
os.makedirs(OUTD,exist_ok=True);A,B,H=C.noises();sky=None;sc=bpy.context.scene
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.render.image_settings.file_format='PNG'
EXPO={'run':.02,'land':.02,'hero':.0,'leap':.1,'street':.2,'room':.1,'macro':.1,'step':.1}
def rs(a,h,w):
    if a.shape[:2]==(h,w):return a
    y=(np.arange(h)+.5)*a.shape[0]/h-.5;x=(np.arange(w)+.5)*a.shape[1]/w-.5;Y,X=np.meshgrid(y,x,indexing='ij');g=lambda q:map_coordinates(q,[Y,X],order=1,mode='nearest')
    return g(a) if a.ndim==2 else np.stack([g(a[...,k]) for k in range(a.shape[2])],-1)
def read(p):
    ch={k:v for q in OpenEXR.File(p,separate_channels=True).parts for k,v in q.channels.items()};g=lambda k:next(v.pixels for n,v in ch.items() if n.endswith(k)).astype('f')
    return np.stack([g('Combined.R'),g('Combined.G'),g('Combined.B'),g('Combined.A')],-1),next(v.pixels for n,v in ch.items() if n.endswith('Depth.Z') or n.endswith('Depth.V')).astype('f')
def split_depth(z,a,fo):
    '''depth at which the vapour is cut into front/behind layers: continuous across the silhouette, so no fringes'''
    from scipy.ndimage import distance_transform_edt as edt
    m=(a>.6)&(z<1e8)
    if m.sum()<50:return np.full(z.shape,1e9,'f')
    ds,ix=edt(~m,return_indices=True);q=np.minimum(z,1e4)[tuple(ix)];q=gf(q,2.)*(ds<3)+gf(q,14.)*(ds>=3);return (q+.8).astype('f')
def clean_alpha(a,rgb,r=3,eps=2e-5):
    """colour-guided filter: premultiplied colour is (coverage x surface colour), so coverage is locally linear in the
    already denoised colour. Removes sampling noise while every edge stays exactly where the colour edge is."""
    from scipy.ndimage import uniform_filter as uf
    B_=lambda q:uf(q,2*r+1);I=np.clip(rgb,0,4).astype('f8');p=a.astype('f8');mI=np.stack([B_(I[...,k]) for k in range(3)],-1);mp=B_(p);cov=np.stack([B_(I[...,k]*p) for k in range(3)],-1)-mI*mp[...,None];Sg=np.empty(p.shape+(3,3))
    for i in range(3):
        for j in range(3):Sg[...,i,j]=B_(I[...,i]*I[...,j])-mI[...,i]*mI[...,j]+(eps if i==j else 0)
    A_=np.linalg.solve(Sg,cov[...,None])[...,0];b_=mp-(A_*mI).sum(-1);q=sum(B_(A_[...,k])*I[...,k] for k in range(3))+B_(b_)
    lo,hi=B_((p>.999)*1.)>.999,B_((p<.001)*1.)>.999;q=np.where(lo,1,np.where(hi,0,q));return np.clip(q,0,1).astype('f')
def varblur(img,coc):
    lv=[0,1.2,2.6,5.2,10.];st=[img]+[gf(img,(s,s,0)) for s in lv[1:]];o=np.zeros_like(img);c=np.clip(coc,0,lv[-1])
    for i in range(len(lv)-1):
        w=np.clip((c-lv[i])/(lv[i+1]-lv[i]),0,1);m=((c>=lv[i])&(c<lv[i+1]) if i<len(lv)-2 else c>=lv[i])[...,None];o+=m*(st[i]*(1-w[...,None])+st[i+1]*w[...,None])
    return o
def save(rgb,p,ex):
    h,w=rgb.shape[:2];im=bpy.data.images.new('o',w,h,float_buffer=True);im.colorspace_settings.name='Linear Rec.709';b=np.ones((h,w,4),'f');b[...,:3]=np.clip(rgb,0,60)[::-1];im.pixels.foreach_set(b.ravel());im.update();sc.view_settings.exposure=ex;im.save_render(p,scene=sc);bpy.data.images.remove(im)
def shafts(d,z,h,w):
    """sun beams through the window: analytic visibility test along each view ray"""
    p,R=d['pc'],d['Rc'];tv=18/float(d['lens']);a,e=np.radians(d['sunae']);s=np.array([np.cos(a)*np.cos(e),np.sin(a)*np.cos(e),np.sin(e)]);x=(2*(np.arange(w)+.5)/w-1)*tv*w/h;y=(1-2*(np.arange(h)+.5)/h)*tv;X,Y=np.meshgrid(x,y);v=np.stack([X,Y,-np.ones_like(X)],-1)@R.T
    n=72;o=np.zeros((h,w),'f');zz=np.minimum(z,330.);j=np.random.default_rng(0).random((h,w))
    for i in range(n):
        q=p+v*(zz*(i+j)/n)[...,None];k=(265-q[...,0])/s[0];wy=q[...,1]+s[1]*k;wz=q[...,2]+s[2]*k;m=(wy>-262)&(wy<-8)&(wz>62)&(wz<252)
        for c in(-198,-135,-72):m&=np.abs(wy-c)>3.
        for c in(126,190):m&=np.abs(wz-c)>2.6
        o+=m*(q[...,1]<120)*zz/n
    c=float(v.reshape(-1,3).mean(0)@s)/np.linalg.norm(v.reshape(-1,3).mean(0));return gf(o,1.6)*.00062
for f in range(f0,f1,fs):
    p=f'{IN}/{SH}_{f:03d}';o=f'{OUTD}/{SH}_{f:03d}.png'
    if os.path.exists(o) or not os.path.exists(p+'.npz'):continue
    t=time.time();d=dict(np.load(p+'.npz'));rgba,z=read(p+'.exr');h,w=z.shape;rgba[...,3]=clean_alpha(rgba[...,3],rgba[...,:3]) if SH in('land','run','hero','leap') else 1;z=np.where(np.isfinite(z)&(z<6e4),z,1e9)
    ap=float(d['lens'])/10/float(d['fstop']);fo=float(d['focus']);cocpx=lambda q,hh:ap*(float(d['lens'])/10)/max(fo-5,1)*np.abs(q-fo)/np.maximum(q,1)/3.6*hh*.30   # gaussian sigma of the blur disc
    if SH in('land','run','hero','leap'):
        if sky is None:sky=np.load(C.TEX+'/sky.npy')
        a,e=np.radians(d['sunae']);sun=np.array([np.cos(a)*np.cos(e),np.sin(a)*np.cos(e),np.sin(e)]);tv=18/float(d['lens'])
        bg=C.skylook(sky,w,h,d['Rc'],tv,float(d['rot']))*{'leap':1.0}.get(SH,.80);bg=varblur(bg,np.full((h,w),float(cocpx(1e9,h))))
        if 'lane' in d:
            hh,ww=int(h*SC),int(w*SC);T=lambda k:(f-k)/24.;pr=[]
            for x,y,dp,k in d['prints']:
                q=T(k)
                if q>-.03 and abs(x-d['pc'][0])<420:
                    s_=np.clip((q+.03)/.16,0,1);s_=s_*s_*(3-2*s_);q=max(q,0);pr.append((x,y,dp*s_,1.05+1.9*(1-np.exp(-2.4*q)),1.0*np.exp(-1.5*q)+.30))
            pf=[]
            for q in d['puff']:
                u=T(q[0])
                if u>0 and abs(q[1]-d['pc'][0])<300:
                    k=(1-np.exp(-3.1*u))/3.1;al=.25*min(u*14,1)*np.exp(-2.6*u)
                    if al>.012:pf.append((q[1]+q[4]*k,q[2]+q[5]*k,q[3]+q[6]*k*1.2-2.*u*u,q[7]+q[8]*(1-np.exp(-1.9*u)),al))
            pr=np.array(pr,float).reshape(-1,5);pf=np.array(pf,float).reshape(-1,5)
            zs=split_depth(z,rgba[...,3],fo);yi=((np.arange(hh)+.5)*h/hh).astype(int);xi=((np.arange(ww)+.5)*w/ww).astype(int);zs=zs[yi][:,xi];shm,so,su,sv=C.shadowmap(d['geo'],sun);F=Bk=0;ZM=0
            for i,k in enumerate('ab'):
                X=C.march(ww,hh,d['p'+k],d['R'+k],tv,zs,A,B,H,d['lane'],pr,pf,sun,shm,so,su,sv,np.array([1.,.885,.76])*1.22,np.array([.25,.36,.58])*.74,np.array([.46,.64,.95])*.8,f*2+i,f*.00035,.30);F=F+X[0]/2;Bk=Bk+X[1]/2;ZM=ZM+X[2]/2
            F,Bk,ZM=rs(F,h,w),rs(Bk,h,w),rs(gf(ZM,2),h,w);F=gf(F,(.6,.6,0));Bk=gf(Bk,(.6,.6,0));co=cocpx(ZM,h);F=varblur(F,co);Bk=varblur(Bk,co)
            bg=Bk[...,:3]+(1-Bk[...,3:])*bg;fg=rgba[...,:3]+(1-rgba[...,3:])*bg;out=F[...,:3]+(1-F[...,3:])*fg
        else:out=rgba[...,:3]+(1-rgba[...,3:])*bg
    else:
        out=rgba[...,:3]
        if SH in('room','macro','step'):out=out+rs(shafts(d,z[::4,::4],h//4,w//4),h,w)[...,None]*np.array([1.,.80,.56])*1.0
        if SH=='street':hz=1-np.exp(-np.minimum(z,3000)/5200);out=out*(1-hz[...,None])+hz[...,None]*np.array([.95,.80,.62])
    save(out,o,EXPO[SH]);print('C',SH,f,round(time.time()-t,1),flush=True)
