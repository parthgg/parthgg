import numpy as np,sys,os,math,subprocess
from PIL import Image,ImageDraw,ImageFont,ImageFilter
S=__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/';W,H=1920,1080
CUT=[0,53,107,160,300];rg=np.random.default_rng(1)
eo=lambda x,p=4:1-(1-max(0,min(1,x)))**p
F=lambda w,s:ImageFont.truetype(S+f'fonts/U{w}.ttf',s)
def raw(s,f):
    p=lambda q:next((x for x in (f'{S}{d}_{q+10:04d}.{e}' for d,e in ((f'fr/s{s}','png'),(f'frames/s{s}','jpg'))) if os.path.exists(x)),f'missing shot {s} frame {q}')
    if os.path.exists(p(f)):return np.asarray(Image.open(p(f)).convert('RGB').resize((W,H),Image.LANCZOS),np.float32)/255
    if s==4 and os.path.exists(p(f-1)):
        a=raw(4,f-1);return (a+raw(4,f+1))/2 if os.path.exists(p(f+1)) else a
    raise FileNotFoundError(p(f))
yy,xx=np.mgrid[0:H,0:W];vig=(1-.38*np.clip((((xx-W/2)/(W/2))**2*.55+((yy-H/2)/(H/2))**2*.45),0,1)**1.5)[...,None].astype(np.float32)
leak=np.exp(-(((xx-W*.6)/620)**2+((yy+60)/330)**2))[...,None].astype(np.float32)
grain=[rg.normal(0,.008,(H,W,1)).astype(np.float32) for _ in range(6)]
def grade(a,g):
    im=Image.fromarray((np.clip(a-.55,0,1)*255/.45).clip(0,255).astype(np.uint8)).resize((480,270)).filter(ImageFilter.GaussianBlur(12)).resize((W,H),Image.BICUBIC)
    a=a+np.asarray(im,np.float32)/255*.10
    a=a+(.10*leak*np.array([1,.93,.85],np.float32))*(1-a)
    a=a*vig;a=np.clip(a,0,1);a=a*.86+.14*(a*a*(3-2*a));a=np.clip(a*1.05,0,1);return np.clip(a+grain[g%6],0,1)
CR=(255,240,214)
def panel():
    pw,ph=860,216;SS=2;im=Image.new('RGBA',(pw*SS,ph*SS));d=ImageDraw.Draw(im);st=14
    pts=[(0,ph)]+[(0,st*4),(st,st*4),(st,st*2),(st*2,st*2),(st*2,st),(st*4,st),(st*4,0)]+[(pw,0),(pw,ph)]
    d.polygon([(x*SS,y*SS) for x,y in pts],fill=CR+(255,));q=[(min(pw,x+5) if x<pw else pw,(y+0) if y<ph else ph-5) for x,y in pts]
    d.polygon([(x*SS,y*SS) for x,y in q],fill=(20,36,176,255));return im.resize((pw,ph),Image.LANCZOS)
PAN=panel()
def emblem(p,rot):
    s=150;k=3;im=Image.new('RGBA',(s*k,s*k));d=ImageDraw.Draw(im);c=s*k/2;n=20
    for i in range(n):
        if i/n>p:break
        a=2*math.pi*i/n-math.pi/2+rot;r1,r2=c*.76,c*(.96 if i%5 else 1.0);d.line((c+r1*math.cos(a),c+r1*math.sin(a),c+r2*math.cos(a),c+r2*math.sin(a)),fill=CR+(255,),width=6*k//2)
    z=eo(p*1.4,3);a,b=c*.17*z,c*.52*z
    if z>0:
        d.rounded_rectangle((c-b,c-a,c+b,c+a),8,fill=(255,196,20,255));d.rounded_rectangle((c-a,c-b,c+a,c+b),8,fill=(255,196,20,255))
    return im.resize((s,s),Image.LANCZOS)
def overlay(a,f):
    if f<22:return a
    im=Image.fromarray((a*255).astype(np.uint8)).convert('RGBA');x0=int(round(1060+(1-eo((f-24)/20,4))*900));y0=580
    if x0<W:
        sh=Image.new('RGBA',(W,H));sh.paste((40,4,0,150),(x0+4,y0+22,W,y0+216+22));im=Image.alpha_composite(im,sh.filter(ImageFilter.GaussianBlur(22)))
        P=PAN.copy();d=ImageDraw.Draw(P)
        for s,fn,y,st,c in(('PARTHGG',F(900,80),112,30,CR),("Game on. Player one, you're up.",F(500,26),166,36,(170,190,255))):
            L=Image.new('RGBA',P.size);k=eo((f-st)/16,4);X=62+46*(1-k);tr=5 if fn.size>50 else .5
            for ch in s:ImageDraw.Draw(L).text((X,y),ch,font=fn,fill=c+(255,),anchor='ls');X+=fn.getlength(ch)+tr
            m=Image.new('L',P.size);ImageDraw.Draw(m).rectangle((0,0,40+int(600*k),216),fill=255);L.putalpha(Image.fromarray(np.minimum(np.asarray(L.getchannel('A')),np.asarray(m))));P=Image.alpha_composite(P,L)
        d=ImageDraw.Draw(P);h=int(68*eo((f-34)/14));
        if h>1:d.line((636,108-h,636,108+h),fill=(130,150,240,255),width=2)
        if f>=36:P.alpha_composite(emblem(min(1,(f-36)/18),(f-36)*.012),(670,33))
        lay=Image.new('RGBA',(W,H));lay.paste(P,(x0,y0));im=Image.alpha_composite(im,lay)
    s='One more try. One more level. One more friend on the couch.';n=int((f-48)*1.8)
    if n>0:ImageDraw.Draw(im).text((1068,838),s[:n],font=F(700,21),fill=CR+(255,),anchor='lm')
    return np.asarray(im.convert('RGB'),np.float32)/255
def frame(g):
    s=max(i for i in range(4) if g>=CUT[i]);f=g-CUT[s]
    if s==3:f=min(f,139)
    a=raw(s+1,f)
    if s<3 and CUT[s+1]-g<=3:t=(3-(CUT[s+1]-g)+.5)/6;a=a*(1-t)+raw(s+2,g-CUT[s+1])*t
    if s>0 and f<=2:t=(3+f+.5)/6;a=a*t+raw(s,g-CUT[s-1])*(1-t)
    d=min(abs(g+.5-c) for c in CUT[1:4])
    if d<8:
        r=30*(1-d/8)**1.4;a=np.asarray(Image.fromarray((a*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)),np.float32)/255;a=a+(1-a)*.16*(1-d/8)**2
    a=grade(a,g)
    return overlay(a,f) if s==3 else a
if __name__=='__main__':
    if sys.argv[1]=='still':
        for g in map(int,sys.argv[2:]):Image.fromarray((frame(g)*255).astype(np.uint8)).save(f'{S}c{g}.png')
    else:
        a,b=int(sys.argv[2]),int(sys.argv[3]);p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','24','-i','-','-c:v','libx264','-crf','8','-preset','veryfast','-pix_fmt','yuv420p','-threads','1',f'{S}part{a:03d}.mp4'],stdin=subprocess.PIPE)
        for g in range(a,b):p.stdin.write((frame(g)*255).astype(np.uint8).tobytes())
        p.stdin.close();p.wait()
