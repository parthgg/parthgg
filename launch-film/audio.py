# Original soundtrack, 120 BPM, synthesized. Chords follow the game's own theme (Dm Bb F C).
import numpy as np
from scipy.signal import butter,sosfilt
from scipy.io import wavfile
SR=48000;D=16.;N=int(SR*D);rg=np.random.default_rng(7);T=lambda d:np.arange(int(d*SR))/SR
mus=np.zeros((N+SR*3,2));fx=np.zeros_like(mus)
def add(b,x,t,g=1,p=0):
    i=int(t*SR);n=min(len(x),len(b)-i);b[i:i+n,0]+=x[:n]*g*np.sqrt((1-p)/2)*1.41;b[i:i+n,1]+=x[:n]*g*np.sqrt((1+p)/2)*1.41
flt=lambda x,f,k='low',o=2:sosfilt(butter(o,f,k,fs=SR,output='sos'),x)
nz=lambda d:rg.normal(size=int(d*SR));mf=lambda m:440*2**((m-69)/12)
def env(x,dec,a=.003):t=np.arange(len(x))/SR;return x*np.exp(-t*dec)*np.minimum(1,t/a)*np.minimum(1,(len(x)/SR-t)/.01)
def sq(f,d,dec=6,duty=.25):t=T(d);return env(flt(np.where((f*t)%1<duty,1.,-1.),min(8000,f*8)),dec)
def saw(f,d,dec=3,cut=2600):t=T(d);return env(flt(sum(2*((f*(1+k*.006)*t+k*.31)%1)-1 for k in(-1,0,1))/3,cut),dec,.008)
def sweep(a,b,d,dec=4,tri=0):
    f=a*(b/a)**(T(d)/d);p=np.cumsum(f)/SR;x=np.sin(2*np.pi*p);return env(2/np.pi*np.arcsin(x) if tri else x,dec)
def kick():t=T(.35);return np.tanh(2.4*np.sin(2*np.pi*(48*t+100*(1-np.exp(-t*34))/34*2))*np.exp(-t*9))
def snare():return env(flt(nz(.22),(900,6500),'band'),17,.001)*.9+env(np.sin(2*np.pi*190*T(.22)),26)*.6
def hat(d=.05,k=70):return env(flt(nz(d),8000,'high'),k,.001)
def crash():return env(flt(nz(1.),1100),5)*1.1+env(flt(nz(1.),(1500,5000),'band'),11)*.6+sweep(100,30,1.,4)*1.2
def whoosh(d=.55):
    t=T(d);x=nz(d);e=np.sin(np.pi*t/d)**2;return (flt(x,(400,1400),'band')*(1-t/d)+flt(x,(1400,5200),'band')*(t/d))*e
CH=[(38,[62,65,69,72]),(34,[62,65,70,74]),(41,[60,65,69,72]),(36,[60,64,67,72])]
# bars are 2 s; the count-in is 1.5 s so the groove starts on GO
def bar(t0,c,beats=4,full=1,lift=0):
    r,ns=c
    for b in range(beats):
        t=t0+b*.5;add(mus,kick(),t,.62)
        if b%2: add(mus,snare(),t,.42)
        for h in (0,.125,.25,.375): add(mus,hat(.09 if h==.25 else .05,28 if h==.25 else 70),t+h,.20 if h==.25 else .10,.25)
        for h,o in ((0,0),(.25,12),(.375,0)): add(mus,saw(mf(r+o),.2,9,900),t+h,.55)
    for i in range(beats*4):
        n=ns[[0,2,1,3,2,3,1,2][i%8]]+12+lift;add(mus,sq(mf(n),.2,11),t0+i*.125,.115,(-1)**i*.45)
    for n in ns: add(mus,saw(mf(n),beats*.5,.7,1900),t0,.085,(n%3-1)*.6)
MEL=[[(0,74),(.375,77),(.75,81),(1.25,79),(1.5,77)],[(0,74),(.375,77),(.75,82),(1.25,81),(1.5,77)],[(0,72),(.375,77),(.75,81),(1.25,84),(1.5,81)],[(0,72),(.375,76),(.75,79),(1.25,84),(1.5,79)]]
bar(1.5,CH[0],3)
for t0,i in ((3,0),(5,1),(7,2),(9,3),(11,1)):
    bar(t0,CH[i])
    if t0!=5 and t0!=9:
        for o,n in MEL[i]: add(mus,sq(mf(n),.34,6,.5),t0+o,.17)
for i in range(8): add(mus,sq(mf([72,76,79,84,76,79,84,88][i]),.24,9,.5),9+i*.25,.2,(-1)**i*.3); add(fx,env(flt(nz(.09),(1200,5000),'band'),60,.001),9+i*.25,.35)
for i in range(8): add(mus,snare(),12+i*.125,.10+.035*i)
bar(13,CH[0],3)
for n in (38,50,62,65,69,74): add(mus,saw(mf(n),1.6,2.2,2600),14.5,.13,(n%3-1)*.4)
for o,n in ((0,74),(.25,77),(.5,81),(.75,86)): add(mus,sq(mf(n),.5,5,.5),13+o,.2)
for i,n in enumerate((74,77,81,86)): add(mus,sq(mf(n),.7,5,.5),14.5+i*.0625,.15)
add(mus,kick(),14.5,.7)
# effects on picture
for i in range(3): add(fx,sq(440,.22,9,.5),i*.5,.34);add(fx,kick(),i*.5,.4)
add(fx,sq(880,.6,4,.5),1.5,.36);add(fx,crash(),1.5,.28)
def engine(d,f0,f1):
    t=T(d);f=f0+(f1-f0)*(t/d)**.7;p=np.cumsum(f)/SR;x=2*(p%1)-1+.6*(2*((p*.5)%1)-1);return np.tanh(flt(x+.12*nz(d),1500)*1.5)
e=engine(1.5,70,190);t=T(1.5);add(fx,e*(.15+.85*np.exp(-((t-.95)/.28)**2)),1.5,.34)       # pack passes the camera
e=engine(1.5,60,66);add(fx,e*np.minimum(1,T(1.5)*4),0,.10)                                  # grid idle
t=T(2.);sk=flt(nz(2.),(1250,2300),'band',3)*(.7+.3*np.sin(2*np.pi*7*t))*np.minimum(1,t*8)*np.minimum(1,(2-t)*4);add(fx,sk,3,.17)
for tt,f in((3.48,880),(4.28,1175)): add(fx,sweep(f,f*1.01,.28,9,1),tt,.36);add(fx,sweep(f*1.5,f*1.51,.28,9,1),tt+.05,.22)
add(fx,crash(),5.48,.62);add(fx,sweep(240,60,.9,2.5),5.55,.3)
for i,f in enumerate((392,523,784)): add(fx,saw(f,.4,7,4000),5.6+i*.08,.18)
add(fx,sweep(180,900,.55,3,1),7.2,.34);add(fx,sweep(360,1400,.55,3,1),7.2,.2);add(fx,crash(),7.89,.42);add(fx,crash(),8.75,.25)
for w in(3,7,11,13): add(fx,whoosh(),w-.3,.42)
for d in(.02,.1,.18): add(fx,sweep(300,620,.14,14),11.08+d,.3)
add(fx,crash(),13.22,.34);add(fx,sweep(70,38,1.2,3),13.22,.6)
add(fx,sweep(320,700,.14,14),13.95,.3);add(fx,env(flt(nz(.08),(1200,5000),'band'),70,.001),15.,.5)
for o,f in((.02,988),(.09,1319)): add(fx,sq(f,.32,9,.5),15.+o,.2)
# duck the slow-motion crash moment so the hit lands
g=np.ones(len(mus));t=np.arange(len(mus))/SR;g*=1-.5*np.clip(1-np.abs(t-5.85)/.4,0,1)
m=mus*g[:,None]*.8+fx*.85;m=np.stack([flt(m[:,c],30,'high') for c in(0,1)],1)[:N]
m=np.tanh(m*1.15);m*=np.minimum(1,(D-np.arange(N)/SR)/.35)[:,None];m*=.89/np.abs(m).max()
wavfile.write('soundtrack.wav',SR,(m*32767).astype(np.int16))
for a in range(0,16,2): print(a,round(20*np.log10(np.sqrt((m[a*SR:(a+2)*SR]**2).mean())),1),end=' | ')
