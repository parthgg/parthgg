import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
SR=48000;D=12.5;N=int(SR*D);bt=60/108;rg=np.random.default_rng(3)
L=np.zeros((N+SR*3,2))
def add(x,t,g=1,p=0):
    i=int(t*SR)
    if i<0:x=x[-i:];i=0
    n=min(len(x),len(L)-i);L[i:i+n,0]+=x[:n]*g*np.sqrt((1-p)/2)*1.2;L[i:i+n,1]+=x[:n]*g*np.sqrt((1+p)/2)*1.2
T=lambda d:np.arange(int(d*SR))/SR
def flt(x,f,k='low',o=2):return sosfilt(butter(o,f,k,fs=SR,output='sos'),x)
mf=lambda m:440*2**((m-69)/12)
def pulse(f,d,duty=.25,dec=6):
    t=T(d);ph=(f*t)%1;x=np.where(ph<duty,1.,-1.);return flt(x,min(7000,f*9))*np.exp(-t*dec)*np.minimum(1,t*400)*np.minimum(1,(d-t)*200)
def saw(f,d,det=.006):
    t=T(d);return sum(2*((f*(1+k*det)*t+k*.31)%1)-1 for k in(-1,0,1))/3
def kick():
    t=T(.4);return np.tanh(2.2*np.sin(2*np.pi*(48*t+ 95*(1-np.exp(-t*32))/32*2))*np.exp(-t*9))
def clap():
    t=T(.3);x=flt(rg.normal(size=len(t)),(900,6000),'band');e=sum(np.exp(-np.maximum(0,t-d)*(40 if d<.02 else 16))*(t>=d) for d in(0,.011,.024));return x*e*.6
def hat(d=.05):t=T(d);return flt(rg.normal(size=len(t)),8000,'high')*np.exp(-t*70)
def whoosh(d,up=True):
    t=T(d);x=rg.normal(size=len(t));u=t/d;out=np.zeros(len(t));B=[400,900,1800,3600,7000]
    for i,b in enumerate(B):out+=flt(x,(b*.7,b*1.3),'band')*np.exp(-((u if up else 1-u)*5-i-.3)**2)
    return out*np.sin(np.pi*u)**1.2
def boom():t=T(1.4);return np.sin(2*np.pi*(38*t+30*(1-np.exp(-t*12))/12))*np.exp(-t*3.2)+flt(rg.normal(size=len(t)),500)*np.exp(-t*9)*.8
def pop(f=420):t=T(.12);return np.sin(2*np.pi*(f*t+f*3*t*t*3))*np.exp(-t*32)*np.minimum(1,t*900)
def coinS():return np.concatenate([pulse(988,.07,.5,3),pulse(1319,.42,.5,8)])
def click():t=T(.09);return flt(rg.normal(size=len(t)),(1200,5000),'band')*np.exp(-t*80)*1.6+np.sin(2*np.pi*170*t)*np.exp(-t*45)
# harmony per bar (Am F C G feel, in D minor): Dm Bb F C Dm-ish end
ch=[(50,[62,65,69,72]),(46,[62,65,70,74]),(41,[60,65,69,72]),(48,[60,64,67,72]),(46,[62,65,70,74]),(50+3,[65,69,72,77])]
bar=4*bt
# bars: 0 intro,1,2 groove, final from bar3 (6.67s)
duck=np.ones(len(L))
K=[]
for b in range(5):
    for q in(0,1.5,2,3.5) if b else (0,2.0):K.append(b*bar+q*bt)
K=[k for k in K if k<9.9]
for k in K:
    add(kick(),k,.75);i=int(k*SR);n=int(.22*SR);duck[i:i+n]=np.minimum(duck[i:i+n],.35+.65*np.linspace(0,1,n)**.7)
M=L.copy();L[:]=0
for b in range(5):
    r,c=ch[b];t0=b*bar;end=b==4
    for m in c:
        d=bar if not end else 2.6;x=saw(mf(m),d);x=flt(x,700+500*b if not end else 2200);t=T(d);x*=np.minimum(1,t*30)*(np.minimum(1,(d-t)*20) if not end else np.exp(-t*1.1));add(x,t0,.11,(m%5-2)/4)
    if not end:
        for s in range(8):
            f=mf(r-12+(12 if s in(3,6) else 0));x=flt(saw(f,bt/2,.002),500)*np.exp(-T(bt/2)*3);
            if b or s>=4:add(x,t0+s*bt/2,.42)
        for s in range(16):
            if b==0 and s<6:continue
            m=c[[0,2,1,3,2,3,1,2][s%8]]+12*(1+(s%16 in(7,14)));add(pulse(mf(m),bt/4*1.5,.25 if b%2 else .125),t0+s*bt/4,.1,.5*(-1)**s)
    else:
        for i,m in enumerate((65,69,72,77,81,84,89)):add(pulse(mf(m),.7,.25,5),t0+i*bt/4,.11,.4*(-1)**i)
        x=flt(saw(mf(41),2.6,.003),420)*np.exp(-T(2.6)*1.4);add(x,t0,.5)
L*=duck[:,None]
L+=M
for b in range(1,4):
    for q in(1,3):add(clap(),b*bar+q*bt,.42)
    for s in range(16):add(hat(.05 if s%4!=2 else .12),b*bar+s*bt/4,.1+.07*(s%4==2),.25)
f=lambda n:n/24
# sfx: shot starts 0,53,107,160
add(whoosh(.9),-.15,.35,-.3);add(whoosh(.6),f(10),.3);add(click(),f(20),.9);add(boom(),f(20),.35);add(pulse(mf(74),.1),f(22),.15);add(pulse(mf(86),.35,.5),f(22)+.09,.14)
for i in range(9):add(pop(300+rg.integers(0,500)),f(21)+i*.05,.16,rg.uniform(-.7,.7))
for c in(53,107,160):add(whoosh(.75),f(c)-.45,.5);add(boom(),f(c),.45 if c<160 else .8)
xf=lambda F:-7.5+6*(1-(1-min(1,(F+12)/52))**2.2)
for i in range(4):
    F=next((F for F in range(-3,55) if xf(F)+.3>=-3.6+i*.78),None)
    if F is not None:add(coinS(),f(53+F),.13,-.3+.25*i)
beat=13.333
for ph,p in((0,0),(1,.4),(2,-.4),(3,.2)):
    for F in range(0,53):
        q=(F+beat*ph/2)/beat/2
        if int(q)!=int((F-1+beat*ph/2)/beat/2) or (F==0 and ph==0):add(pop(330+90*ph),f(107+F),.42,p)
add(whoosh(.55),f(186)-.3,.42,.6);add(click(),f(196),.45,.4)
# room
ir=rg.normal(size=(int(1.4*SR),2))*np.exp(-np.arange(int(1.4*SR))/SR*4.5)[:,None];ir=np.stack([flt(ir[:,c],(250,6500),'band') for c in(0,1)],1);ir/=np.sqrt((ir**2).sum(0))
wet=np.stack([fftconvolve(L[:,c],ir[:,c])[:len(L)] for c in(0,1)],1)
X=(L+.16*wet)[:N];X=np.stack([flt(X[:,c],30,'high') for c in(0,1)],1);X=np.tanh(X/np.abs(X).max()*2.0)
t=np.arange(N)/SR;X*=np.clip((D-t)/1.3,0,1)[:,None]**1.2;X*=.89/np.abs(X).max()
wavfile.write(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/soundtrack.wav',SR,(X*32767).astype(np.int16))
