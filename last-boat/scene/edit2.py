import sys,os,subprocess,numpy as np,cv2
from PIL import Image
sys.path.insert(0,'work');from concurrent.futures import ProcessPoolExecutor
cv2.setNumThreads(1)
SRC,FPS,OW,OH,OUT=sys.argv[1],24,1080,1920,sys.argv[2]
D={'S1':12.4,'S3':8.4,'S4':6.4,'S5':8.0};ST={'S1':0,'S3':12.,'S4':20.,'S5':26.};O=list(D);X=.4;T=34.;G=SRC+'_g/';os.makedirs(G,exist_ok=True)
P=dict(S1=(.8,0),S5=(.8,0),S3=(1.3,1.2),S4=(1.3,1.2))
def grade(a,c,warm):
    a=a.astype(np.float32)/255;h,W=a.shape[:2];hi=np.clip((a.max(2,keepdims=True)-.72)/.28,0,1)*a
    b=sum(cv2.GaussianBlur(hi,(0,0),W*s)*w for s,w in((.008,.35),(.03,.35),(.08,.3)));a=1-(1-a)*(1-np.clip(b*.55,0,1));s=a*a*(3-2*a);a=a*(1-.55*c)+s*.55*c
    l=a.mean(2,keepdims=True);a=l+(a-l)*1.16;a=a+(np.array([.045,.008,-.035])*l+np.array([-.014,0,.018])*(1-l))*(1+warm)
    y,x=np.mgrid[0:h,0:W];return np.clip(a*(1-.26*np.clip(((x/W-.5)*1.5)**2+((y/h-.5)*1.5)**2,0,1))[...,None],0,1).astype(np.float32)
def rd(s,i):return cv2.imread(f'{SRC}/{s}_{i:04d}.png')[...,::-1].copy()
def blur(a,b,p):
    """half-shutter motion blur from optical flow; a=this, b=next (p=-1 if b is previous)"""
    g=lambda q:cv2.cvtColor(q,cv2.COLOR_RGB2GRAY);d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);f=d.calc(g(a),g(b),None)*p
    if np.abs(f).max()<.6:return a
    f=cv2.GaussianBlur(f,(0,0),2);h,w=a.shape[:2];y,x=np.mgrid[0:h,0:w].astype(np.float32);o=np.zeros(a.shape,np.float32);K=np.linspace(-.25,.25,9)
    for k in K:o+=cv2.remap(a,(x-f[...,0]*k).astype(np.float32),(y-f[...,1]*k).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return (o/len(K)).round().astype(np.uint8)
def one(q):
    s,i=q;o=f'{G}{s}_{i:04d}.png';p=f'{SRC}/{s}_{i:04d}.png'
    if os.path.exists(o) and os.path.getmtime(o)>os.path.getmtime(p):return
    n=round(D[s]*FPS);a=rd(s,i);j=i+1 if i+1<n and os.path.exists(f'{SRC}/{s}_{i+1:04d}.png') else i-1;a=blur(a,rd(s,j),1 if j>i else -1);r=cv2.resize(grade(a,*P[s]),(OW,OH),interpolation=cv2.INTER_LANCZOS4);r=r+.45*(r-cv2.GaussianBlur(r,(0,0),1.6));cv2.imwrite(o,(np.clip(r,0,1)*255).round().astype(np.uint8)[...,::-1])
if __name__=='__main__':
    J=[(s,i) for s in O for i in range(round(D[s]*FPS)) if os.path.exists(f'{SRC}/{s}_{i:04d}.png')]
    with ProcessPoolExecutor(4) as e:list(e.map(one,J,chunksize=8))
    if OUT=='-':sys.exit()
    assert len(J)==sum(round(D[s]*FPS) for s in O),'frames missing'
    ta=np.asarray(Image.open('out/title.png')).astype(np.float32)/255;rg=np.random.default_rng(1)
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{OW}x{OH}','-r',str(FPS),'-i','-','-i','out/score.wav','-c:v','libx264','-crf','18','-preset','medium','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-vf','scale=out_color_matrix=bt709','-c:a','aac','-b:a','256k','-movflags','+faststart','-t',str(T),OUT],stdin=subprocess.PIPE)
    fr=lambda s,i:cv2.imread(f'{G}{s}_{i:04d}.png')[...,::-1].astype(np.float32)
    for k in range(round(T*FPS)):
        t=k/FPS;a=None
        for s in O:
            i=k-round(ST[s]*FPS)
            if 0<=i<round(D[s]*FPS):
                f=fr(s,i)
                if a is None:a=f
                else:w=min(1,(i+1)/(X*FPS+1));w=w*w*(3-2*w);a=a*(1-w)+f*w+30*np.sin(np.pi*w)*np.array([1,.94,.9])
        u=t-ST['S5']-6.0
        if u>0:q=min(1,u/.7)*min(1,max(0,(1.95-u)/.4));m=ta[...,3:]*q;a=a*(1-m)+ta[...,:3]*255*m
        n=cv2.resize(rg.normal(0,2.6,(OH//2,OW//2)).astype(np.float32),(OW,OH),interpolation=cv2.INTER_LINEAR);p.stdin.write(np.clip(a+n[...,None],0,255).astype(np.uint8).tobytes())
    p.stdin.close();assert p.wait()==0;print('OK',OUT)
