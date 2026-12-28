import numpy as np, cv2, math
def H(h): h=h.lstrip('#'); return np.array([int(h[i:i+2],16)/255 for i in (0,2,4)],np.float32)
def mix(a,b,t): return a*(1-t)+b*t
def cr(P,closed=False,n=10):
    P=np.array(P,float); N=len(P); out=[]
    for i in range(N if closed else N-1):
        if closed: a,b,c,d=P[i-1],P[i],P[(i+1)%N],P[(i+2)%N]
        else: a,b,c,d=P[max(i-1,0)],P[i],P[i+1],P[min(i+2,N-1)]
        t=np.linspace(0,1,n,endpoint=False)[:,None]
        out.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t**2+(-a+3*b-3*c+d)*t**3))
    if not closed: out.append(P[-1:])
    return np.vstack(out)
def bz(a,b,c,d,n=14):
    t=np.linspace(0,1,n)[:,None]; a,b,c,d=[np.array(q,float) for q in (a,b,c,d)]
    return a*(1-t)**3+3*b*t*(1-t)**2+3*c*t*t*(1-t)+d*t**3
def tf(P,x=0,y=0,s=1,r=0,fx=1,sy=1):
    P=np.array(P,float)*[fx,sy]; c,q=math.cos(math.radians(r)),math.sin(math.radians(r))
    return P@np.array([[c,q],[-q,c]])*s+[x,y]
def ell(x,y,rx,ry,r=0,n=40):
    t=np.linspace(0,2*math.pi,n,endpoint=False); return tf(np.c_[rx*np.cos(t),ry*np.sin(t)],x,y,1,r)
def rect(a,b,c,d): return np.vstack([np.linspace(p,q,12,endpoint=False) for p,q in zip([(a,b),(c,b),(c,d),(a,d)],[(c,b),(c,d),(a,d),(a,b)])])
class Art:
    def __init__(s,W,Hh,S=1,seed=1,paper='#fbf5e8'):
        s.S=S;s.W=int(W*S);s.H=int(Hh*S);s.w=W;s.h=Hh;s.R=np.random.default_rng(seed);s.paper=H(paper)
        s.img=np.ones((s.H,s.W,3),np.float32)*s.paper
        s.lo=s.fbm([5,9,17,33]);s.md=s.fbm([24,48,96,190]);s.wx=s.fbm([40,90,200])-.5;s.wy=s.fbm([40,90,200])-.5
        g=s.R.normal(0,1,(s.H,s.W)).astype(np.float32); p=cv2.GaussianBlur(g,(0,0),1.1*S)*2.2*S+cv2.GaussianBlur(g,(0,0),2.6*S)*3.4*S
        s.grain=np.clip(p,-2,2)
    def fbm(s,fr):
        o=np.zeros((s.H,s.W),np.float32);a=1;T=0
        for f in fr:
            o+=a*cv2.resize(s.R.random((max(3,int(f*s.H/s.W)),f)).astype(np.float32),(s.W,s.H),interpolation=cv2.INTER_CUBIC);T+=a;a*=.55
        o/=T; m,d=o.mean(),o.std(); return np.clip(.5+(o-m)/(d*4.5),0,1)
    def wob(s,P,k):
        P=np.array(P,float)*s.S
        if k:
            xi=np.clip(P[:,0].astype(int),0,s.W-1);yi=np.clip(P[:,1].astype(int),0,s.H-1)
            P=P+np.c_[s.wx[yi,xi],s.wy[yi,xi]]*k*s.S*2
        return P
    def mask(s,polys,wob=1.5,pad=4,clip=None):
        Q=[s.wob(p,wob) for p in polys];A=np.vstack(Q);pad=int(pad*s.S)+2
        x0,y0=np.maximum(np.floor(A.min(0)).astype(int)-pad,0);x1=min(int(A[:,0].max())+pad,s.W);y1=min(int(A[:,1].max())+pad,s.H)
        if x1-x0<2 or y1-y0<2: return None
        m=np.zeros((y1-y0,x1-x0),np.uint8)
        cv2.fillPoly(m,[np.round((q-[x0,y0])*16).astype(np.int32) for q in Q],255,cv2.LINE_AA,4)
        m=m.astype(np.float32)/255
        if clip is not None: m*=clip[y0:y1,x0:x1]
        return m,(slice(y0,y1),slice(x0,x1)),x0,y0
    def fullmask(s,polys,wob=0):
        o=np.zeros((s.H,s.W),np.float32);m=s.mask(polys,wob);o[m[1]]=m[0];return o
    def wash(s,polys,c1,c2=None,g=None,a=1.,body=1.,edge=.35,ew=5,wob=1.5,mott=.35,grain=.06,clip=None,soft=0,blend=.35):
        """one watercolour shape. g=((x,y),(x,y)) gradient axis c1->c2"""
        if isinstance(polys,np.ndarray) or not isinstance(polys[0],np.ndarray): polys=[np.array(polys)]
        r=s.mask(polys,wob,ew+soft*3+2,clip)
        if r is None:return
        m,sl,x0,y0=r
        if soft: m=cv2.GaussianBlur(m,(0,0),soft*s.S)
        c1=H(c1) if isinstance(c1,str) else c1; lo=s.lo[sl];md=s.md[sl]
        if c2 is None: col=c1[None,None]*np.ones((1,1,3),np.float32)
        else:
            c2=H(c2) if isinstance(c2,str) else c2
            if g is None:t=lo
            else:
                (ax,ay),(bx,by)=g;ax,ay,bx,by=[v*s.S for v in(ax,ay,bx,by)];dx,dy=bx-ax,by-ay;L=dx*dx+dy*dy+1e-6
                yy=np.arange(y0,y0+m.shape[0],dtype=np.float32)[:,None];xx=np.arange(x0,x0+m.shape[1],dtype=np.float32)[None]
                t=((xx-ax)*dx+(yy-ay)*dy)/L+(md-.5)*blend
            t=np.clip(t,0,1);t=(t*t*(3-2*t))[...,None];col=c1*(1-t)+c2*t
        # pigment density: >1 darkens & saturates, <1 lets paper through
        d=1+(md-.5)*mott*1.6+s.grain[sl]*grain
        if edge:
            e=m-cv2.GaussianBlur(m,(0,0),ew*s.S*.5);d=d+np.clip(e,0,1)*edge*2.2
        col=np.power(np.clip(col,.02,1),np.clip(d,.3,3)[...,None])
        M=(m*a)[...,None];I=s.img[sl]
        s.img[sl]=I*(1-M)+M*(col*body+(I*col)*(1-body))
    def line(s,P,w=1.5,c='#7a4b3a',a=.8,taper=.6,wob=.6,clip=None,dens=False):
        P=np.array(P,float)
        if len(P)<2:return
        T=np.gradient(P,axis=0);n=np.c_[-T[:,1],T[:,0]]/(np.linalg.norm(T,axis=1)[:,None]+1e-6)
        t=np.linspace(0,1,len(P));k=(1-taper)+taper*np.sin(math.pi*t)**.6;hw=(w/2*k)[:,None]
        s.wash([np.vstack([P+n*hw,(P-n*hw)[::-1]])],c,a=a,edge=0,wob=wob,mott=.25,grain=.04,clip=clip)
    def loop(s,P,w=1.2,c='#7a4b3a',a=.7,wob=1.5,clip=None):
        P=np.vstack([P,P[:2]]);s.line(P,w,c,a,.25,wob,clip)
    GOLD=('#b98a3e','#e2bf78')
    def gold(s,P,w=2,a=1,closed=False,clip=None,wob=.4):
        P=np.array(P,float)
        if closed:P=np.vstack([P,P[:2]])
        T=np.gradient(P,axis=0);n=np.c_[-T[:,1],T[:,0]]/(np.linalg.norm(T,axis=1)[:,None]+1e-6)*w/2
        s.wash([np.vstack([P+n,(P-n)[::-1]])],s.GOLD[0],s.GOLD[1],g=None,a=a,edge=0,wob=wob,mott=.5,clip=clip)
    def dot(s,x,y,r,c,a=1,c2=None,**k): s.wash([ell(x,y,r,r,0,14 if r<8 else 32)],c,c2,a=a,edge=k.pop('edge',.2),wob=k.pop('wob',.6),**k)
    def field(s,stops,blend=.12):
        """vertical wet-in-wet background"""
        y=np.linspace(0,1,s.H,dtype=np.float32)[:,None]+(s.lo-.5)*blend+(s.md-.5)*blend*.35
        ys=[q[0] for q in stops];C=np.array([H(q[1]) for q in stops])
        s.img=np.stack([np.interp(y,ys,C[:,i]) for i in range(3)],-1).astype(np.float32)
        s.img=np.power(s.img,(1+(s.md-.5)*.28+s.grain*.045)[...,None])
    def bloom(s,x,y,rx,ry,c,a=.4,r=0,clip=None):
        yy,xx=np.mgrid[0:s.H,0:s.W].astype(np.float32);xx=xx/s.S-x;yy=yy/s.S-y;q=math.radians(r)
        u=(xx*math.cos(q)+yy*math.sin(q))/rx;v=(-xx*math.sin(q)+yy*math.cos(q))/ry
        d=np.sqrt(u*u+v*v)+(s.lo-.5)*.7+(s.md-.5)*.25;m=np.clip(1-d,0,1);m=m*m*(3-2*m)*a
        if clip is not None:m*=clip
        s.img=s.img*(1-m[...,None])+H(c)*m[...,None]
    def splat(s,x,y,sp,n,c,r=3):
        for _ in range(n):
            q=s.R.normal(0,sp,2);s.dot(x+q[0],y+q[1],s.R.random()**2*r+.6,c,a=.25+.3*s.R.random(),edge=.5)
    def save(s,f):
        o=s.img*(1+s.grain[...,None]*.012);cv2.imwrite(f,(np.clip(o,0,1)[...,::-1]*255+.5).astype(np.uint8))
