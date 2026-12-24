"""Score and sound for "One Take", synthesised and timed to the camera."""
import sys,numpy as np
from scipy.signal import fftconvolve,butter,sosfilt
from scipy.io import wavfile
SR=48000;DUR=16.5;N=int(SR*(DUR+3));r=np.random.default_rng(25);mix=np.zeros((N,2));wet=np.zeros((N,2))
def put(b,t,x,g=1,pan=0): i=int(t*SR);x=x[:max(0,len(b)-i)];b[i:i+len(x),0]+=x*g*np.sqrt((1-pan)/2);b[i:i+len(x),1]+=x*g*np.sqrt((1+pan)/2)
def bp(x,lo,hi): return sosfilt(butter(2,[lo,min(hi,SR*.49)],'band',fs=SR,output='sos'),x)
def T(d): return np.arange(int(d*SR))/SR
def hz(m): return 440*2**((m-69)/12)
def box(m,d=2.6):
    f=hz(m);t=T(d);y=sum(a*np.sin(2*np.pi*f*k*t+r.random())*np.exp(-q*t) for k,a,q in((1,1,1.5),(2,.18,2.6),(3.01,.1,4),(5.42,.16,9),(9.1,.05,18)) if f*k<20000);return (y+bp(r.normal(size=len(t)),3000,9000)*np.exp(-t*220)*.25)*np.minimum(1,t/.0015)
def note(t,m,g=.12,p=0,w=.6): x=box(m);put(mix,t,x,g*.6,p);put(wet,t,x,g*w,p)
def strings(t0,ms,d,g,att=.7,rel=.8):
    t=T(d);e=np.clip(t/att,0,1)**1.5*np.clip((d-t)/rel,0,1)
    for i,m in enumerate(ms):
        for v in(-1,0,1):
            f=hz(m)*(1+v*.0032);ph=2*np.pi*np.cumsum(f*(1+.0025*np.sin(2*np.pi*(5+v*.3)*t+i)))/SR;y=sum(np.sin(k*ph+r.random()*6)/k**1.5 for k in range(1,9) if f*k<9000);put(mix,t0,y*e,g*.5,v*.6);put(wet,t0,y*e,g*.6,-v*.6)
# hallway wind, latch, creak
t=T(3.0);put(mix,0,bp(r.normal(size=len(t)),120,480)*(.6+.4*np.sin(2*np.pi*.5*t))*np.clip((3-t)/1.2,0,1),.030)
t=T(.12);put(mix,.66,bp(r.normal(size=len(t)),900,5000)*np.exp(-t*60),.35);put(mix,.70,np.sin(2*np.pi*170*t)*np.exp(-t*45),.25)
t=T(1.7);rate=np.interp(t,[0,.4,1.1,1.7],[34,62,88,38])*(1+.12*np.sin(2*np.pi*2.3*t));ph=np.cumsum(rate)/SR;tick=np.exp(-((ph%1)*13));cr=sum(bp(tick*r.normal(1,.25,len(t)),f*.94,f*1.06)*g for f,g in((520,1),(870,.8),(1430,.6),(2300,.35)))*np.sin(np.pi*t/1.7)**.7;put(mix,.78,cr,.50,-.2);put(wet,.78,cr,.35)
# warm room opens up
strings(1.1,(48,55,60,64),5.6,.0085,1.6,1.2)
# hero bauble: tap, roll, clinks on its neighbours, stop
def clink(t0,f,g,p=0):
    t=T(.8);y=sum(a*np.sin(2*np.pi*f*k*t+r.random()*6)*np.exp(-t*q) for k,a,q in((1,1,9),(2.31,.6,14),(3.9,.4,20),(5.6,.2,28)) if f*k<18000);put(mix,t0,y,g,p);put(wet,t0,y,g*.6,p)
clink(1.31,1650,.12);t=T(.14);put(mix,1.305,np.sin(2*np.pi*210*t)*np.exp(-t*48),.10);t=T(5.3);sp=np.interp(t,[0,.03,1.6,3.6,4.8,5.3],[0,1,.95,.8,.35,0]);roll=bp(r.normal(size=len(t)),110,700)*(.55+.45*np.sin(2*np.pi*np.cumsum(sp*5.6)/SR))*sp**1.2;put(mix,1.31,roll,.11);tk=np.zeros(len(t))
for i in np.cumsum(r.exponential(.11,40)):
    if i<4.5: k=int(i*SR);n=min(700,len(t)-k);tk[k:k+n]+=np.exp(-np.arange(n)/110)*r.normal(size=n)*r.uniform(.2,1)
put(mix,1.31,bp(tk,500,3500)*sp,.09)
for a,f,p in((2.55,2100,.4),(3.15,1500,-.5),(3.7,2480,.5),(4.25,1850,-.4),(4.75,2900,.3),(5.3,1700,-.3),(6.15,1400,.1)): clink(a,f,.045,p)
# score: "We Wish You a Merry Christmas" (traditional), one unbroken take. Beat unit = eighth note; the last bar of the
# verse lands on the star (11.0 s), the closing line runs under the title and its last note lands at 15.3 s.
S0=11.0;B=(15.3-S0)/24;TQ=S0-44*B;at=lambda q:TQ+q*B
verse=[(0,79),(2,84),(4,84),(5,86),(6,84),(7,83),(8,81),(10,81),(12,81),(14,86),(16,86),(17,88),(18,86),(19,84),(20,83),(22,79),(24,79),
 (26,88),(28,88),(29,89),(30,88),(31,86),(32,84),(34,81),(36,79),(37,79),(38,81),(40,86),(42,83),(44,84)]
coda=[(48,79)]+[(q+24,m) for q,m in verse if q>=26]
lvl=lambda q:float(np.interp(at(q),[2.4,5.5,7,10.9,11,13,15.3],[.115,.115,.12,.15,.155,.145,.16]))
def tine(q,m,g,pan=0): x=box(m,1.6)*np.exp(-T(1.6)*1.2);put(mix,at(q),x,g*.6,pan);put(wet,at(q),x,g*.7,pan)
def lead(q,m,g,L,pan=0,w=.45):  # damped as the next tooth is plucked, so every melody note speaks
    x=box(m,1.9);t=T(1.9);x=x*np.exp(-t*.5)*np.exp(-np.maximum(0,t-L)*9);put(mix,at(q),x,g*.6,pan);put(wet,at(q),x,g*w,pan)
tune=verse+coda
for (q,m),(qn,_) in zip(tune,tune[1:]+[(80,0)]):
    g=lvl(q)*1.5;L=min(qn-q,4)*B;lead(q,m,g,L,r.uniform(-.1,.1))
    if at(q)>6.3: lead(q,m+12,g*.26*min(1,(at(q)-6.3)/2+.3),L,r.uniform(-.4,.4),.6)
    if at(q)>S0-.1: lead(q,m-12,g*.30,L)
# harmony per bar, first bar is the introduction: bass on one, plucked chord on two and three
C_=(48,(60,64,67));F1=(41,(60,65,69));D7=(50,(60,62,66));G7=(43,(59,62,65));E7=(40,(59,62,64,68));Am=(45,(60,64,69));Dm=(50,(62,65,69))
bars=[C_,C_,F1,D7,G7,E7,Am,Dm,C_,E7,Am,Dm]
for i,(bs,ch) in enumerate(bars):
    q0=-4+6*i;g=lvl(q0)*.55;split=ch is Dm[1]
    tine(q0,bs+12,g*.9);tine(q0,bs,g*.55)
    for k,q in enumerate((q0+2,q0+4)):
        for m in (G7[1] if split and k else ch): tine(q,m,g*.42,-.3+.5*k)
    if split: tine(q0+4,43+12,g*.7)
    full=np.interp(at(q0),[4.5,7,11,15],[.0035,.007,.011,.011]);d=6*B
    for a,b_,(bb,cc) in (((0,4,Dm),(4,6,G7)) if split else ((0,6,(bs,ch)),)): strings(at(q0+a)-.05,(bb,)+tuple(cc)+((cc[-1]+12,) if at(q0)>8.5 else ()),(b_-a)*B+.22,full,.12,.22)
    if at(q0)>5.8:  # tree lights twinkle on the beat, on notes of the chord, climbing with the camera
        for k in range(12):
            tq=at(q0+k*.5)
            if tq<S0-.05: lift=12*int(1+2.2*(tq-5.8)/5.2);m=ch[k%len(ch)]+lift;m+=12*max(0,-(-(91-m)//12));tine((tq-TQ)/B,m,.015+.02*(tq-5.8)/5.2,r.uniform(-.8,.8))
for q in range(20,68,2):  # sleigh bells
    t=T(.35);y=sum(np.sin(2*np.pi*f*t+r.random()*6) for f in r.uniform(5200,11500,9))*np.exp(-t*16);g=.0045*min(1,(q-18)/14)*(1 if (q-2)%6==0 else .6);put(mix,at(q),y,g,.3);put(wet,at(q),y,g*.7,-.3)
strings(at(68)-.03,(36,48,55,60,64,67,72,76),2.2,.021,.05,1.3)  # last chord rings to the end
for k,m in enumerate((36,48,55,60,64,67,72,76,84)): note(at(68)+k*.022,m,.075,-.5+.12*k,1.0)
# dive under, riser
t=T(1.9);w=bp(r.normal(size=len(t)),250,3800)*np.sin(np.pi*np.clip(t/1.9,0,1))**2;put(mix,5.5,w,.085);put(wet,5.5,w,.05)
# lights: air swelling towards the star
t=T(4.4);u=t/4.4;put(mix,6.6,bp(r.normal(size=len(t)),700,9000)*u**3.4,.038);put(mix,6.6,np.sin(2*np.pi*np.cumsum(55+75*u**2)/SR)*u**2.2,.022)
# star
t=T(2.6);put(mix,S0,np.sin(2*np.pi*(41*t+22*(1-np.exp(-t*8))/8*1.6))*np.exp(-t*2.6),.26)
for k,m in enumerate((72,76,79,84,88,91,96)): note(S0+k*.028,(m if m<80 else m+12),.055,-.6+.2*k,1.0)
t=T(3);sh=sum(np.sin(2*np.pi*f*t+r.random()*6)*(1+np.sin(2*np.pi*r.uniform(3,9)*t)) for f in r.uniform(4200,12500,26))*np.exp(-t*1.6);put(mix,S0,sh,.0065,.3);put(wet,S0,sh,.008,-.3)
t=T(1.6);put(mix,11.95,bp(r.normal(size=len(t)),200,2600)*np.sin(np.pi*t/1.6)**2,.10)
# title sparkle
t=T(1.4);put(mix,13.35,sum(np.sin(2*np.pi*f*t+r.random()*6)*(r.random()+np.sin(2*np.pi*r.uniform(6,15)*t)) for f in r.uniform(5000,13000,18))*np.sin(np.pi*t/1.4),.004)
# hearth
nz=bp(r.normal(size=N),90,420)*.009;cr=np.zeros(N)
for i in r.integers(0,N-4000,170): k=r.integers(60,500);cr[i:i+k]+=r.normal(size=k)*np.exp(-np.arange(k)/k*5)*r.uniform(.05,1)**3
put(mix,0,(nz+bp(cr,900,7500)*.07)*np.interp(np.arange(N)/SR,[0,1,2.6,20],[.05,.15,1,1]))
t=T(2.6);ir=np.stack([bp(r.normal(size=len(t)),220,8500)*np.exp(-t*2.7)*np.minimum(1,t/.012) for _ in(0,1)],1);ir/=np.sqrt((ir**2).sum(0))
out=mix+.5*np.stack([fftconvolve(wet[:,c],ir[:,c])[:N] for c in(0,1)],1);n=int(DUR*SR);out=out[:n];k=int(.75*SR);out[-k:]*=np.cos(np.linspace(0,np.pi/2,k))[:,None]**1.5
print('raw peak',np.abs(out).max());out=np.tanh(out/np.abs(out).max()*1.5);out*=.62/np.abs(out).max();wavfile.write(sys.argv[1],SR,(out*32767).astype('i2'))
