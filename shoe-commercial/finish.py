"""grade + transitions + end card + mux.  finish.py frames_dir audio.wav out.mp4"""
import sys,os,subprocess,numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont,ImageFilter
D,AU,OUT=sys.argv[1:4];W,H=1080,1920;sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
seq=[(s,f) for s,n in(('room',72),('macro',48),('step',36),('street',48),('leap',36),('land',48),('run',60),('hero',72)) for f in range(n)]+[('end',f) for f in range(60)]
assert len(seq)==480
miss=[q for q in seq if q[0]!='end' and not os.path.exists(f'{D}/{q[0]}_{q[1]:03d}.png')]
if miss and '--draft' not in sys.argv: sys.exit(f'missing {len(miss)} frames, first {miss[0]}')
y,x=np.mgrid[-1:1:H*1j,-1:1:W*1j];VIG=(1-.13*np.clip((x*x*.7+y*y)-.45,0,None))[...,None].astype('f')
G=[np.random.default_rng(i).normal(0,1,(H,W,1)).astype('f') for i in range(6)]
F='/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf';F2='/usr/share/fonts/opentype/inter/Inter-Medium.otf';INK=(20,21,26);OR=(238,98,30)
def endcard(f):
    k=2;im=Image.new('RGB',(W*k,H*k),(250,248,245));d=ImageDraw.Draw(im);cx,cy=W*k//2,int(H*k*.415);e=1-(1-np.clip((f-2)/16,0,1))**3;r=118*k
    m=Image.new('L',im.size,0);q=ImageDraw.Draw(m);q.ellipse([cx-r,cy-r,cx+r,cy+r],fill=255)
    for zz,w in((.20,.078),(-.146,.117),(-.512,.166)):q.rectangle([0,cy-(zz+w/2)*r,W*k,cy-(zz-w/2)*r],fill=0)
    L=r*1.75*e
    for zz,w,a,b in((.47,.156,1.8,.80),(.03,.244,2.4,.95),(-.32,.224,1.5,.92)):
        x1=cx-b*r;x0=x1-(a*r)*e*.62;q.polygon([(x0,cy-(zz-.01)*r),(x1,cy-(zz+w/2)*r),(x1,cy-(zz-w/2)*r)],fill=255)
    im.paste(INK,(0,0),m.point(lambda v:int(v*min(1,e*1.6))))
    def txt(s,font,sz,yy,c,a,tr):
        fo=ImageFont.truetype(font,sz*k);ws=[fo.getlength(ch)+tr*k for ch in s];xx=cx-(sum(ws)-tr*k)/2;la=Image.new('L',im.size,0);z=ImageDraw.Draw(la)
        for ch,w_ in zip(s,ws):z.text((xx,yy*k),ch,font=fo,fill=int(255*a),anchor='ls');xx+=w_
        im.paste(c,(0,0),la)
    a=float(sm(8,20,f));txt('VAYU',F,132,1118+int(26*(1-a)),INK,a,10);b=float(sm(17,29,f));txt('leave the ground',F2,42,1206+int(18*(1-b)),OR,b,1.5)
    return np.asarray(im.resize((W,H),Image.LANCZOS),'f')/255
def frame(i):
    s,f=seq[i]
    if s=='end':
        o=endcard(f)
        if f<6:o=o+(1-o)*(1-f/6)
    else:
        p=f'{D}/{s}_{f:03d}.png'
        if not os.path.exists(p):p=min((q for q in os.listdir(D) if q.startswith(s)),key=lambda q:abs(int(q[-7:-4])-f),default=None);p=p and f'{D}/{p}'
        if not p:return (np.zeros((H,W,3),'uint8')).tobytes()
        im=Image.open(p).convert('RGB').resize((W,H),Image.LANCZOS);im=im.filter(ImageFilter.UnsharpMask(1.6,55,2))
        bl=np.asarray(im.resize((W//8,H//8),Image.BOX).filter(ImageFilter.GaussianBlur(9)).resize((W,H),Image.BICUBIC),'f')/255;o=np.asarray(im,'f')/255
        o=1-(1-o)*(1-np.clip(bl-.72,0,1)*.38)                                   # highlight bloom
        o=o+.10*(o-.5)*(1-np.abs(2*o-1))*2                                      # gentle S-curve
        l=(o@np.array([.2126,.7152,.0722],'f'))[...,None];sat={'leap':1.18,'land':1.32,'run':1.32,'hero':1.32,'street':1.10}.get(s,1.06);o=l+(o-l)*sat
        o=o*VIG+G[i%6]*.0115*(1-.5*l)
        w=0.
        if s=='leap':w=float(sm(25,35,f))                                       # up through the cloud...
        if s=='land':w=1-float(sm(-1,7,f))                                      # ...and out on top
        if s=='hero':w=float(sm(60,71,f))
        if w:o=o*(1-w)+np.array([1,.995,.985])*w+bl*w*(1-w)*.5
        if i<8:o=o*float(sm(-2,8,i))
    return (np.clip(o,0,1)*255+.5).astype('uint8').tobytes()
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-i',AU,'-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','16','-maxrate','22M','-bufsize','30M','-profile:v','high','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-t','20','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
with ThreadPoolExecutor(3) as ex:
    for k in range(0,480,12):
        for b in ex.map(frame,range(k,k+12)):p.stdin.write(b)
p.stdin.close();sys.exit(p.wait())
