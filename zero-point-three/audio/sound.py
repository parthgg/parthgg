"""Soundtrack: music synthesised here, sound effects from Mixkit (audio/get_sfx.py), plus the voice lines. Writes audio/mix.wav"""
import numpy as np, soundfile as sf, os
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly, sawtooth
D=os.path.dirname(os.path.abspath(__file__)); SR=48000; DUR=44.9; N=int((DUR+.2)*SR); rs=np.random.RandomState(4)
import re
MAP=[list(map(float,p.split(','))) for p in re.findall(r'\[(-?[\d.]+,[\d.]+)\]',open(f'{D}/../src/timing.js').read().split('MAP=')[1].split('];')[0]+']')]
def _film():
    # same monotone cubic as src/timing.js, tabulated so story time can be turned back into real time
    a=np.array(MAP);h=np.diff(a[:,1]);d=np.diff(a[:,0])/h;m=np.r_[d[0],[0 if x*y<=0 else (3*p+3*q)/((2*q+p)/x+(q+2*p)/y) for x,y,p,q in zip(d,d[1:],h,h[1:])],d[-1]]
    T=np.linspace(0,a[-1,1],200001);i=np.clip(np.searchsorted(a[:,1],T,'right')-1,0,len(h)-1);u=(T-a[i,1])/h[i];v=1-u
    return T,(1+2*u)*v*v*a[i,0]+u*v*v*h[i]*m[i]+u*u*(3-2*u)*a[i+1,0]-u*u*v*h[i]*m[i+1]
_T,_S=_film()
def R_(t): return float(np.interp(t,_S,_T))
def T(d): return np.arange(int(d*SR))/SR
def filt(x,f,k='low',o=2): return sosfilt(butter(o,f,k,fs=SR,output='sos'),x)
def noise(d): return rs.randn(int(d*SR))
def add(bus,x,t,g=1,pan=0):
    i=int(t*SR)
    if i<0: x=x[-i:]; i=0
    x=x[:N-i]
    if x.ndim==1: x=np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)*1.2
    bus[i:i+len(x)]+=x*g
B={k:np.zeros((N,2)) for k in('drum','bass','pad','pluck','fx','wet','vo')}
m2f=lambda m:440*2**((m-69)/12)
def fade(x,a=.003,r=.01):
    n,k=int(a*SR),int(r*SR);x=x.copy();x[:n]*=np.linspace(0,1,n);x[-k:]*=np.linspace(1,0,k);return x
# --- instruments
def kick(): t=T(.34);return np.sin(2*np.pi*(46*t+ (150-46)*.028*(1-np.exp(-t/.028))))*np.exp(-t/.11)+.25*filt(noise(.34),3000,'high')*np.exp(-t/.004)
def hat(o=0): d=.16 if o else .05;t=T(d);return filt(noise(d),8500,'high',4)*np.exp(-t/(.05 if o else .013))
def clap(): t=T(.22);e=sum(np.where(t>=q,np.exp(-(t-q)/.012),0) for q in(0,.011,.021))*.5+np.exp(-t/.06)*.5;return filt(filt(noise(.22),900,'high'),6500)*e
def bass(m,d): t=T(d);f=m2f(m);x=sawtooth(2*np.pi*f*t)*.5+np.sin(2*np.pi*f*t);x=filt(x,420);return fade(np.tanh(1.5*x)*np.exp(-t/.35),.004,.02)
def pluck(m,d=.5,br=2600): t=T(d);f=m2f(m);x=sum(sawtooth(2*np.pi*f*(1+q)*t+i) for i,q in enumerate((-.004,0,.0045)))/3;a=filt(x,br)*np.exp(-t/.07)+filt(x,700)*np.exp(-t/.2)*.8;return fade(a,.002,.02)
def pad(ms,d,cut=1500):
    t=T(d);L=np.zeros(len(t));R=np.zeros(len(t))
    for m in ms:
        for i,q in enumerate((-.006,-.002,.003,.0065)):
            w=sawtooth(2*np.pi*m2f(m)*(1+q)*t+rs.rand()*6);(L if i%2 else R)[:]+=w
    x=np.stack([filt(L,cut),filt(R,cut)],1)/(len(ms)*2);a=min(.12,d/4);e=np.minimum(1,t/a)*np.minimum(1,(d-t)/.15);return x*e[:,None]
# --- harmony: one chord a bar (2 s)
Am,F_,C_,G_=(45,[57,60,64,71]),(41,[57,60,65,69]),(48,[60,64,67,72]),(43,[59,62,67,74])
CH=[Am,F_,Am,F_,Am,(38,[57,62,65,69]),(40,[56,59,64,71]),(40,[56,62,64,71]),F_,G_,C_,Am,G_,F_,(45,[57,60,64,67]),F_,C_,G_,F_,Am,G_,C_,C_]
ch=lambda t:CH[min(int(t//2),22)]
# energy map: kick, hats, bass, arp
def on(t,*r): return any(a-1e-6<=t<b-1e-6 for a,b in r)
kicks=[]
for i in range(89*4):
    t=i*.125;r,c=ch(t);q=i%4
    if q==0 and on(t,(0,2),(6,12),(16,17.5),(19,31),(33,36.5)): add(B['drum'],kick(),t,.85);kicks.append(t)
    if i%8==4 and on(t,(6,12),(19,31),(33,36.5)): add(B['drum'],clap(),t,.34);add(B['wet'],clap(),t,.06)
    if on(t,(.5,2),(6,12),(16,18),(19,31),(33,36.5)): add(B['drum'],hat(),t,(.2,.1,.24,.1)[q],.25)
    if q==2 and on(t,(7.5,12),(20,31),(33,36.5)): add(B['drum'],hat(1),t,.16,-.2)
    if on(t,(0,2),(6,12),(16,17.5),(19,31),(33,36.5)) and i%8 in(0,2,3,6): add(B['bass'],bass(r-12 if r>43 else r,.24),t,.62)
    if on(t,(0,2),(6,12),(16,18),(19,31),(33,36.6),(37.5,41.5)):
        n=c[(0,2,1,3,2,3,1,2)[i%8]];br=950+750*on(t,(19,31),(33,36.6));g=.21 if not on(t,(37.5,41.5)) else .15
        x=pluck(n,.45,br);p=.45*(-1)**i;add(B['pluck'],x,t,g,p);add(B['wet'],x,t+.0,g*.3,p);add(B['pluck'],x,t+.375,g*.28,-p)
for a,b,cut,g in((0,3,900,.5),(6,12,1100,.5),(12,14.4,500,.6),(14.6,16,1300,.5),(16,18.6,900,.5),(19,31,2200,.62),(33,36.7,2800,.7),(37.5,41.7,1000,.45)):
    t=a
    while t<b-1e-6:
        e=min(b,(t//2+1)*2);x=pad(ch(t)[1],e-t+.12,cut);add(B['pad'],x,t,g);add(B['wet'],x,t,g*.25);t=e
# --- effects: Mixkit recordings, placed on the picture
_c={}
def clip(i):
    if i not in _c:
        x,sr=sf.read(f'{D}/sfx/{i}.wav');assert sr==SR;h=480;m=np.abs(x).max(1);e=np.sqrt(np.array([np.mean(x[k:k+2400]**2) for k in range(0,max(1,len(x)-2400),h)]))
        _c[i]=(x/e.max()*.25,int(np.argmax(m>.12*m.max())),int(np.argmax(np.convolve(m,np.ones(h)/h,'same'))))
    return _c[i]
def fx(i,t,g=1,pan=0,at='on',rate=1,a=0,d=None,out=.04,lp=None,wet=.12):
    """Put clip i at real time t; at='on' lines up its first sound, 'peak' its loudest moment, None its start. a/d trim, rate pitches."""
    x,on_,pk=clip(i);off={'on':on_,'peak':pk,None:0}[at]-int(a*SR);x=x[int(a*SR):]
    if d: x=x[:int(d*SR)+max(0,off)]
    if rate!=1: n=int(len(x)/rate);u=np.arange(n)*rate;x=np.stack([np.interp(u,np.arange(len(x)),x[:,c]) for c in(0,1)],1);off=int(off/rate)
    if lp: x=np.stack([filt(x[:,c],lp,o=4) for c in(0,1)],1)
    x=x.copy();n=min(int(out*SR),len(x));x[-n:]*=np.linspace(1,0,n)[:,None]**1.5;x[:48]*=np.linspace(0,1,48)[:,None]
    x=x*np.array([np.cos((pan+1)*np.pi/4),np.sin((pan+1)*np.pi/4)])*1.414*g
    add(B['fx'],x,t-off/SR);add(B['wet'],x,t-off/SR,wet)
R=R_
# the queue piles up, lands, shatters
for i,q in enumerate((.08,.36,.62,.86)): fx(1104 if i%2 else 2380,q,.62+.08*i,(-1)**i*.45,rate=1+.06*i)
fx(2356,R(1.12),.6);fx(759,2.0,.95,wet=.25);fx(2299,2.0,.7)
# the press; time stops
fx(2582,2.99,1.0);fx(1143,3.0,.95,d=1.5,out=.6,wet=.3);fx(490,3.75,.8);fx(490,4.65,.9)
fx(1493,5.95,.7,at='peak',wet=.2)
# the eye opens, looks left, right, left, right, blinks once, and we fall into it
fx(3220,6.15,.42,d=1.2,out=.6,wet=.25);fx(490,6.2,.7)
for q,p,rt in((7.33,-.45,.78),(8.3,.45,.74),(9.4,-.45,.78),(10.48,.45,.74)): fx(166,q,.34,p,at='peak',rate=rt,lp=2600,wet=.2)
fx(1104,9.62,.42,rate=.8);fx(2356,10.0,.28)
fx(1493,11.5,.65,at='peak',wet=.2);fx(2604,10.9,.55,d=1.1,out=.5);fx(563,11.75,.8,d=.9,out=.6,wet=.2);fx(2299,11.75,.55)
# the block falls and hits
fx(2625,14.4,.45,at='peak');fx(563,14.5,1.5,d=1.3,out=.7,wet=.3);fx(2299,14.5,1.0);fx(2908,14.5,1.35,d=1.9,out=.9,wet=.3);fx(756,14.52,.75,wet=.25);fx(759,14.52,.22,lp=3500)
# 24 rules, like a dial
for i in range(24):
    q=R(11.52+i*.0675);fx(2585,q,.42+.01*i,-.45 if i<12 else .45,rate=.92+.012*i,d=.12,wet=.05)
    if i%4==3: fx(2299,q,.28,rate=1.15,d=.25,out=.15)
fx(2858,17.98,.95);fx(563,18,.85,d=1.0,out=.5,wet=.25)
# Clear comes apart into dots, and the spark writes the word in them; it lands like coins
fx(3115,18.66,.6);fx(2299,19,.55)
for i in range(26): fx(1125,18.72+i*.04,.20+.007*i,-.7+i*.055,rate=.9+.022*i,d=.1)
fx(1993,19.5,1.0,.35);fx(2364,19.74,.4,.5)
# into the full stop, out of the drawer front; it rolls open and the order drops in
fx(1490,20.42,.62,.3,at='peak');fx(2299,20.5,.5);fx(1530,20.74,.8,.25,rate=.72,wet=.2);fx(2858,21.36,.38,.25);fx(2380,21.3,.6,.3);fx(2995,21.72,.75,.3)
# into the white of the order, out of a chat bubble; the chat fills up
fx(166,22.42,.62,at='peak');fx(2354,22.56,.6,-.2)
for i,q in enumerate((.18,.28,.36,.45,.54,.64,.74,.86)): fx((2358,2364,2356)[i%3],22.5+q,.30+.02*(i%3),(-.5,.1,.5,-.3,.3)[i%5],rate=.9+.07*(i%4))
# Shipped: door, pull away, cruise, brakes
fx(166,24.36,.65,at='peak');fx(2299,24.5,.6);fx(1564,24.68,.8,-.2)
TRUCK=(1.0,3.0,5.05) # where in each recording to start
def drive(i,a,t0,t1,g,pan,fi=.25,fo=.5,lp=None):
    x=clip(i)[0][int(a*SR):int((a+t1-t0)*SR)];x=x/np.sqrt(np.mean(x**2))*.16;n=len(x);t=np.arange(n)/SR
    if lp: x=np.stack([filt(x[:,c],lp,o=4) for c in(0,1)],1)
    e=np.minimum(1,t/fi)*np.minimum(1,(n/SR-t)/fo);p=np.linspace(*pan,n);x=x*e[:,None]*np.stack([np.cos((p+1)*np.pi/4),np.sin((p+1)*np.pi/4)],1)*1.414*g
    add(B['fx'],x,t0);add(B['wet'],x,t0,.08)
drive(1617,TRUCK[0],24.6,26.9,1.1,(-.3,.1),.15,.7);drive(1621,TRUCK[1],26.3,28.35,1.0,(.1,.4),.6,.6,3000);drive(1626,TRUCK[2],27.75,29.05,.8,(.35,.5),.4,.45,2200)
fx(3005,28.62,.7,.45)
# back out, and the finger lifts
fx(2604,29,.5,d=1.5,out=.6);fx(1490,R(17.45),.7,at='peak');fx(490,31.55,.8);fx(490,32.3,.9)
fx(2585,32.99,1.0);fx(563,33,.9,d=1.2,out=.6,wet=.3)
fx(3220,34,.55,wet=.2)
# the wall flips over
for i in range(56): d=i/56;fx((2585,1125,1104)[i%3],R(20.47+d*.85)+rs.rand()*.02,.22+.16*d,rs.uniform(-.9,.9),rate=rs.uniform(.85,1.15),d=.12,wet=.1)
fx(1492,37.38,.7,at='peak');fx(2299,R(22.26),.6)
# the closing line
fx(3005,37.58,.55,-.35);fx(2356,37.78,.55,.15);fx(2582,38.18,1.0,.1);fx(2299,38.19,.65)
for i in range(5): fx(2182,38.42+i*.06,.42,-.4+i*.2,rate=.85+.07*i,d=.16,wet=.15)
fx(2380,39.24,.45);fx(166,39.48,.5,at='peak',rate=.85)
for i in range(10): fx(1125,39.72+i*.032,.24,-.4+i*.08,rate=.95+.02*i,d=.1)
for i in range(4): fx(2182,40.26+i*.07,.45,-.3+i*.2,rate=.55+.04*i,d=.2,wet=.2)
fx(2358,40.62,.6,.4)
fx(1490,41.62,.6,at='peak');fx(563,42,1.1,d=1.3,out=.7,wet=.3);fx(1143,42,1.0,d=2.2,out=1.0,wet=.35)
fx(2582,R(27.3),.4)
x=pad([48,55,60,64,67,74],2.9,1400);e=np.linspace(1,0,len(x))[:,None]**.7;add(B['pad'],x*e,42.0,.8);add(B['wet'],x*e,42.0,.25)
# --- voice
VO=dict(a1=0.12,a2=1.55,b=3.15,c=4.25,d=7.15,d2=9.95,e=12.65,f=14.85,g=16.1,h=18.02,i1=19.04,i2=20.56,i3=22.56,i4=24.54,q=26,j=29.35,k=33.15,l=34.45,m=37.72,n=39.6,o=42.25,p=42.93)
for k,s in VO.items():
    a,sr=sf.read(f'{D}/vo/{k}.wav');a=resample_poly(a,SR,sr);a=filt(a,85,'high');a=a/np.sqrt(np.mean(a[np.abs(a)>.02]**2))*.15
    a=np.tanh(a*1.5)/1.35;a=a+.22*filt(a,4200,'high');add(B['vo'],fade(a,.004,.03),s,.95*{'f':1.35,'o':1.3}.get(k,1));add(B['wet'],a,s,.05)
# --- mix
duck=np.ones(N)
for k in kicks: i=int(k*SR);e=1-.62*np.exp(-T(.3)/.085);duck[i:i+len(e)]=np.minimum(duck[i:i+len(e)],e[:N-i])
ve=np.abs(B['vo']).max(1);w=int(.06*SR);ve=np.convolve(ve,np.ones(w)/w,'same');ve=filt(ve,6);vd=1-.68*np.clip(ve/.05,0,1)
ir=rs.randn(int(1.9*SR),2)*np.exp(-np.arange(int(1.9*SR))/SR/.42)[:,None];ir=np.stack([filt(filt(ir[:,i],5200),260,'high') for i in(0,1)],1);ir/=np.sqrt((ir**2).sum(0))
wet=np.stack([fftconvolve(B['wet'][:,i],ir[:,i])[:N] for i in(0,1)],1)
mus=(B['pad']*.34+B['pluck']*.62+B['bass']*.5)*duck[:,None]+B['drum']*.62
mix=mus*vd[:,None]*.85+B['fx']*.72*(1-.95*(1-vd))[:,None]+wet*.55*(1-.8*(1-vd))[:,None]+B['vo']*2.0
mix=np.stack([filt(mix[:,i],28,'high') for i in(0,1)],1)[:int(DUR*SR)]
mix[-int(.35*SR):]*=np.linspace(1,0,int(.35*SR))[:,None];mix=np.tanh(mix*1.15)/1.05;mix/=max(1,np.abs(mix).max()/.97)
if os.environ.get('STEMS'): sf.write(f'{D}/fx.wav',(B['fx']*.72*1.15)[:int(DUR*SR)],SR,subtype='FLOAT');sf.write(f'{D}/mus.wav',(mus*.85*1.15)[:int(DUR*SR)],SR,subtype='FLOAT')
sf.write(f'{D}/mix.wav',mix,SR,subtype='PCM_24');print('peak',np.abs(mix).max())
r=lambda x:20*np.log10(np.sqrt(np.mean(x**2))+1e-9)
bed=(mix-np.pad(B['vo'],((0,0),(0,0)))[:int(DUR*SR)]*2.0)
for k,s in VO.items():
    n=len(sf.read(f'{D}/vo/{k}.wav')[0])*2;i=int(s*SR);print(k,'voice-bed dB %.1f'%(r(B['vo'][i:i+n]*2.0)-r(bed[i:i+n])),end='; ')
