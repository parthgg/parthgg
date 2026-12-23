"""Finish for "One Take": exposure ride, star filter, bloom, grade, light-written title, encode.
post.py frames out.mp4 [audio.wav]   env: STILL=a,b  PREVIEW=step"""
import sys,os,subprocess,numpy as np
from multiprocessing import Pool
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import gaussian_filter
D,OUT=sys.argv[1:3];AUD=sys.argv[3] if len(sys.argv)>3 else None;FPS=60;NF=990;W,H=1080,1350
HERE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));PV=int(os.environ.get('PREVIEW','1'))
def load(f):
    # the camera has all but settled after 14.2 s: every second frame is traced and neighbours are blended
    if PV==1 and f>=852 and not os.environ.get('RAW'):
        w={k:3-abs(k-f) for k in range(max(852,f-2),min(988,f+2)+1) if k%2==0};return sum(raw(k)*v for k,v in w.items())/sum(w.values())
    return raw(f)
def raw(f):
    f=f//PV*PV;b=open(f'{D}/T{f:04d}.h16','rb').read();w,h=np.frombuffer(b[:8],'i4');x=np.frombuffer(b[8:],'f2').reshape(h,w,3).astype('f4')
    if h!=H: x=x/(1+x);x=np.stack([np.asarray(Image.fromarray(x[...,c]).resize((W,H),Image.LANCZOS)) for c in range(3)],2);x=np.clip(x,0,.985);x=x/(1-x)
    return np.maximum(x,0)
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def expo(t): return np.interp(t,[0,1.2,2.4,4,6,6.8,7.6,10.4,11,11.3,12.5,14,16.5],[8.5,7.5,5.8,6.0,6.0,4.6,3.2,3.2,3.7,2.9,3.0,3.2,3.2])
def text(t,font,size,tr,y):
    S=3;f=ImageFont.truetype(f'{HERE}/work/{font}.ttf',size*S);im=Image.new('L',(W*S,H*S));d=ImageDraw.Draw(im)
    if tr==0: d.text((W*S/2,y*S),t,font=f,fill=255,anchor='ms',stroke_width=S)
    else:
        ws=[f.getlength(c) for c in t];x=(W*S-sum(ws)-tr*S*(len(t)-1))/2
        for c,w in zip(t,ws): d.text((x,y*S),c,font=f,fill=255,anchor='ls');x+=w+tr*S
    return np.asarray(im.resize((W,H),Image.LANCZOS)).astype('f4')/255
TX=None
yy,xx=np.mgrid[0:H,0:W].astype('f4');rad=np.hypot((xx-W/2)/(W/2),(yy-H/2)/(H/2)*.95);VIG=(1-.36*np.clip((rad-.45)/1.0,0,1)**1.7)[...,None]
LOW=ss(930,1160,yy)[...,None]
def up(a): return np.stack([np.asarray(Image.fromarray(a[...,k].astype('f4')).resize((W,H),Image.BICUBIC)) for k in range(3)],2)
def curve(x): a,b,c,d,e=2.51,.03,2.43,.59,.14;x=np.maximum(x,0)*.6;return np.clip(x*(a*x+b)/(x*(c*x+d)+e),0,1)
def frame(i):
    global TX
    t=i/FPS;x=load(i)*expo(t)*np.array([.90,1.0,1.17],'f4')
    if t>13.0:
        if TX is None: TX=text('Merry Christmas','GreatVibes',160,0,1140),text('PARTH SACHDEVA','Cormorant',34,9,1226),text('MOTION GRAPHIC DESIGNER','Cormorant',21,7,1268)
        SH=gaussian_filter(TX[0]+TX[1]*.8+TX[2]*.8,22)[...,None];SH=np.clip(SH*2.2,0,1);x=x*(1-.62*ss(13.1,14.1,t)*LOW)*(1-.72*ss(13.2,14.2,t)*SH);u=(t-13.35)/1.35;head=70+u*960
        m=TX[0]*np.clip((head-xx-(yy-1090)*.25)/36,0,1);hot=1+7*np.exp(-np.clip(head-xx,0,None)/75)*(1-ss(1.0,1.25,u));sh=1+.9*np.exp(-((xx-(t-15.2)*1500-(yy-1100)*.4)/70)**2)
        m=m[...,None];x=x*(1-m)+m*np.array([2.3,1.45,.60],'f4')*(hot*sh)[...,None]
        if 0<u<1.12:    # sparks thrown off the writing point
            r=np.random.default_rng(7);n=240;b=r.uniform(0,1.05,n);age=u-b;ok=(age>0)&(age<.42)
            px=70+b*960+r.normal(0,26,n)*(1+age*3);py=1085+60*np.sin(b*21)+r.normal(0,20,n)*(1+age*4)+age**2*420
            for X,Y,A in zip(px[ok],py[ok],age[ok]):
                X,Y=int(X),int(Y)
                if 2<X<W-3 and 2<Y<H-3: x[Y-1:Y+2,X-1:X+2]+=np.array([[.3,.6,.3],[.6,1,.6],[.3,.6,.3]],'f4')[...,None]*np.array([26,15,5],'f4')*(1-A/.42)**2
        for T,a,b,col in((TX[1],14.7,15.3,(1.7,1.4,1.0)),(TX[2],14.95,15.5,(1.15,.95,.70))): m=(T*ss(a,b,t))[...,None];x=x*(1-m)+m*np.array(col,'f4')
    q=np.minimum(x,40);sm=q[:H//2*2,:W//2*2].reshape(H//2,2,W//2,2,3).mean((1,3))
    fl=1+1.0*ss(11,11.05,t)*(1-ss(11.3,12.6,t))
    sq=sm[:H//4*2,:W//4*2].reshape(H//4,2,W//4,2,3).mean((1,3));g=.009*gaussian_filter(sq,(3,3,0))*np.array([1.35,.95,.75],'f4')+.006*gaussian_filter(sq,(13,13,0))+.006*fl*gaussian_filter(sq,(44,44,0))
    x=(x*.95+up(g))*VIG
    y=curve(x);l=(y@np.array([.2126,.7152,.0722],'f4'))[...,None];y=np.clip(l+(y-l)*.96,0,1)
    y=np.where(y<=.0031308,y*12.92,1.055*np.power(np.maximum(y,1e-6),1/2.4)-.055)+np.array([.003,.007,.014],'f4')*(1-l)**6
    r=np.random.default_rng(i);n=(gaussian_filter(r.normal(0,1,(H,W)).astype('f4'),.65)*2)[...,None];y=y+n*(.005+.008*np.sqrt(l)*(1-l))
    return (np.clip(y,0,1)*255+r.random((H,W,1),'f4')).clip(0,255).astype('u1').tobytes()
if __name__=='__main__':
    if os.environ.get('STILL'):
        for i in map(int,os.environ['STILL'].split(',')): Image.frombytes('RGB',(W,H),frame(i)).save(f'{OUT}_{i:04d}.png')
        sys.exit()
    cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-']+(['-i',AUD] if AUD else [])+['-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset',os.environ.get('PRESET','slow'),'-crf',os.environ.get('CRF','15'),'-profile:v','high','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart']+(['-c:a','aac','-b:a','256k'] if AUD else [])+[OUT]
    p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    with Pool(4) as pool:
        for b in pool.imap(frame,range(NF),chunksize=2): p.stdin.write(b)
    p.stdin.close();p.wait();print(NF,'frames rc',p.returncode)
