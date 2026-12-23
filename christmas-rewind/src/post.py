"""Edit, rewind, colour finish, title and encode.  post.py frames_dir out.mp4 [audio.wav]"""
import sys,os,subprocess,numpy as np
from multiprocessing import Pool
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import gaussian_filter,zoom
D,OUT=sys.argv[1:3];AUD=sys.argv[3] if len(sys.argv)>3 else None;FPS=60
HERE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A0,A1,B0,B1,NC,ND=30,210,10,270,130,320
def ridx(k): return (B1-1)-(B1-1-B0)*min(1,max(0,k/NC))**1.35
TL=[('A',[(f,1.)]) for f in range(A0,A1)]+[('B',[(f,1.)]) for f in range(B0,B1)]
for k in range(NC):   # rewind: integrate over the real frames the shutter would sweep
    hi,lo=ridx(k),ridx(k+.8);n=8;w={}
    for i in range(n):
        x=hi+(lo-hi)*(i+.5)/n;a=int(x);t=x-a
        for q,m in((a,1-t),(min(a+1,B1-1),t)): w[q]=w.get(q,0)+m/n
    TL.append(('B',[(q,m) for q,m in w.items() if m>.02]))
TL+=[('D',[(f,1.)]) for f in range(ND)]
D0=len(TL)-ND
def load(s,f):
    p=f'{D}/{s}{f:04d}.h16'
    if not os.path.exists(p) and os.environ.get('PREVIEW'): p=f'{D}/{s}{f//2*2:04d}.h16'
    b=open(p,'rb').read();w,h=np.frombuffer(b[:8],'i4');return np.frombuffer(b[8:],'f2').reshape(h,w,3).astype('f4')
W,H=1080,1350
def ss(a,b,x): t=min(1,max(0,(x-a)/(b-a)));return t*t*(3-2*t)
def title():
    S=3;n='Parth Sachdeva';r='MOTION GRAPHIC DESIGNER'
    f1=ImageFont.truetype(HERE+'/work/Cormorant.ttf',78*S);f2=ImageFont.truetype(HERE+'/work/Cormorant.ttf',25*S)
    def line(t,f,tr,y):
        ws=[f.getlength(c) for c in t];tot=sum(ws)+tr*S*(len(t)-1);x=(W*S-tot)/2;im=Image.new('L',(W*S,H*S));d=ImageDraw.Draw(im)
        for c,w in zip(t,ws): d.text((x,y*S),c,font=f,fill=255,anchor='ls');x+=w+tr*S
        return np.asarray(im.resize((W,H),Image.LANCZOS)).astype('f4')/255
    return line(n,f1,2,1212),line(r,f2,8.5,1262)
T=None
def curve(x):
    a,b,c,d,e=2.51,.03,2.43,.59,.14;x=np.maximum(x,0)*.60;return np.clip(x*(a*x+b)/(x*(c*x+d)+e),0,1)
yy,xx=np.mgrid[0:H,0:W].astype('f4');rad=np.hypot((xx-W/2)/(W/2),(yy-H/2)/(H/2)*.95);VIG=(1-.34*np.clip((rad-.45)/1.0,0,1)**1.7)[...,None]
LOW=np.clip((yy-1000)/150,0,1)[...,None]*np.clip((1350-yy)/60,.75,1)[...,None]
def frame(i):
    global T
    s,fr=TL[i];x=sum(load(s,f)*m for f,m in fr)
    if x.shape[0]!=H: x=np.stack([np.asarray(Image.fromarray(x[...,c]).resize((W,H),Image.BICUBIC)) for c in range(3)],2)
    x=np.maximum(x,0)*1.62
    if s=='D':
        if T is None: T=title()
        f=i-D0;k=ss(150,195,f);x=x*(1-.92*k*LOW);col=np.array([1.25,1.02,.72],'f4')
        for t,(a,b) in zip(T,((168,206),(184,222))):
            sweep=np.clip((ss(a-6,b+14,f)*1.5-(xx/W)*.5)/.55,0,1);m=(t*sweep)[...,None];x=x*(1-m)+col*m
    # lens glare and film halation
    c=np.minimum(x,14);sm=c[::4,::4]*.0
    sm=c[:H//4*4,:W//4*4].reshape(H//4,4,W//4,4,3).mean((1,3));g1=gaussian_filter(sm,(4,4,0));g2=gaussian_filter(sm,(18,18,0));g3=gaussian_filter(sm,(48,48,0))
    g=.022*g1*np.array([1.5,.95,.7],'f4')+.018*g2+.020*g3
    g=np.stack([np.asarray(Image.fromarray(g[...,k].astype('f4')).resize((W,H),Image.BICUBIC)) for k in range(3)],2)
    x=(x*.96+g)*VIG
    y=curve(x);l=(y*np.array([.2126,.7152,.0722],'f4')).sum(2,keepdims=True)
    y=np.clip(l+(y-l)*1.06,0,1)
    y=np.where(y<=.0031308,y*12.92,1.055*np.power(np.maximum(y,1e-6),1/2.4)-.055)
    y=y+np.array([.004,.007,.012],'f4')*(1-l)**6            # faintly cool, lifted blacks
    r=np.random.default_rng(i);n=r.normal(0,1,(H,W)).astype('f4');n=(gaussian_filter(n,.65)*2.0)[...,None]
    y=y+n*(.0055+.009*np.sqrt(l)*(1-l))
    return (np.clip(y,0,1)*255+r.random((H,W,1),'f4')).clip(0,255).astype('u1').tobytes()
if __name__=='__main__':
    if os.environ.get('STILL'):
        for i in map(int,os.environ['STILL'].split(',')): Image.frombytes('RGB',(W,H),frame(i)).save(f'{OUT}_{i:04d}.png')
        sys.exit()
    cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-']+(['-i',AUD] if AUD else [])+['-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset',os.environ.get('PRESET','slow'),'-crf',os.environ.get('CRF','15'),'-profile:v','high','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart']+(['-c:a','aac','-b:a','256k'] if AUD else [])+[OUT]
    p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    with Pool(4) as pool:
        for b in pool.imap(frame,range(len(TL)),chunksize=2): p.stdin.write(b)
    p.stdin.close();p.wait();print(len(TL),'frames',len(TL)/FPS,'s rc',p.returncode)
