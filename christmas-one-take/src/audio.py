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
# tune: pickup bars of "We Wish You a Merry Christmas" on a music box
B=.215;G,A_,B_,C,D_,E,F_,Fs=79,81,83,84,86,88,89,90
seq=[(0,G),(2,C),(4,C),(5,D_),(6,C),(7,B_),(8,A_),(10,A_),(12,A_)]
for q,m in seq: note(2.45+q*B,m,.11,r.uniform(-.2,.2))
for q,m in((2,60),(4,64),(6,67),(8,65),(10,69)): note(2.45+q*B,m,.055,-.2)
# dive under, riser
t=T(1.9);w=bp(r.normal(size=len(t)),250,3800)*np.sin(np.pi*np.clip(t/1.9,0,1))**2;put(mix,5.5,w,.085);put(wet,5.5,w,.05)
# lights catch in a wave: accelerating rising bells
pent=[60,62,64,67,69];tt=6.45;i=0
while tt<10.9:
    m=pent[i%5]+12*(i//5);u=(tt-6.45)/4.45;m=60+12*min(3.2,i/11);k=int(m);k=min((p+12*o for p in pent for o in range(5)),key=lambda z:abs(z-(62+36*u+r.uniform(-3,3))));note(tt,k,.040+.055*u,r.uniform(-.8,.8),.9);tc=T(.03);put(mix,tt,bp(r.normal(size=len(tc)),2500,9000)*np.exp(-tc*200),.05,r.uniform(-.8,.8));i+=1;tt+=.155-.095*u
strings(6.5,(41,53,57,60,65),2.4,.012,1.0,.5);strings(8.6,(43,55,59,62,67,71),2.45,.018,1.1,.15)
t=T(4.4);u=t/4.4;put(mix,6.6,bp(r.normal(size=len(t)),700,9000)*u**3.4,.085);put(mix,6.6,np.sin(2*np.pi*np.cumsum(55+75*u**2)/SR)*u**2.2,.10)
# star
S0=11.0;t=T(2.6);put(mix,S0,np.sin(2*np.pi*(41*t+22*(1-np.exp(-t*8))/8*1.6))*np.exp(-t*1.9),.42);strings(S0,(36,48,55,60,64,67,72,76),2.6,.026,.04,1.0)
for k,m in enumerate((72,76,79,84,88,91,96)): note(S0+k*.028,m,.13,-.6+.2*k,1.0)
t=T(3);sh=sum(np.sin(2*np.pi*f*t+r.random()*6)*(1+np.sin(2*np.pi*r.uniform(3,9)*t)) for f in r.uniform(4200,12500,26))*np.exp(-t*1.6);put(mix,S0,sh,.0065,.3);put(wet,S0,sh,.008,-.3)
for k in range(1,6): note(S0+.05+k*.92,96+(k%2)*7,.045,.3,1)
t=T(1.6);put(mix,11.95,bp(r.normal(size=len(t)),200,2600)*np.sin(np.pi*t/1.6)**2,.10)
# finale: "...we wish you a merry Christmas, and a happy new year"
b=12.55
for q,m in((0,G),(1.4,E),(2.8,E),(3.5,F_),(4.2,E),(4.9,D_),(5.6,C),(7.0,A_),(8.4,G),(9.1,G),(9.8,A_),(11.2,D_),(12.6,B_),(14.0,C)): note(b+q*.2,m,.13,r.uniform(-.25,.25),.8);note(b+q*.2,m-12,.05,0,.6)
strings(12.75,(48,55,64,67),1.0,.015,.15,.3);strings(13.65,(45,57,60,64),.8,.015,.15,.3);strings(14.3,(41,53,60,69),.6,.015,.12,.2);strings(14.75,(43,55,62,65,71),.7,.017,.12,.15);strings(15.35,(36,48,55,64,67,72,76),1.9,.024,.06,1.2)
for k in range(9): t=T(.4);y=sum(np.sin(2*np.pi*f*t+r.random()*6) for f in r.uniform(5200,11500,9))*np.exp(-t*15);put(mix,12.55+k*.4,y,.0045 if k%2 else .003,.3);put(wet,12.55+k*.4,y,.003,-.3)
t=T(1.4);put(mix,13.35,sum(np.sin(2*np.pi*f*t+r.random()*6)*(r.random()+np.sin(2*np.pi*r.uniform(6,15)*t)) for f in r.uniform(5000,13000,18))*np.sin(np.pi*t/1.4),.004)
# hearth
nz=bp(r.normal(size=N),90,420)*.009;cr=np.zeros(N)
for i in r.integers(0,N-4000,170): k=r.integers(60,500);cr[i:i+k]+=r.normal(size=k)*np.exp(-np.arange(k)/k*5)*r.uniform(.05,1)**3
put(mix,0,(nz+bp(cr,900,7500)*.07)*np.interp(np.arange(N)/SR,[0,1,2.6,20],[.05,.15,1,1]))
t=T(2.6);ir=np.stack([bp(r.normal(size=len(t)),220,8500)*np.exp(-t*2.7)*np.minimum(1,t/.012) for _ in(0,1)],1);ir/=np.sqrt((ir**2).sum(0))
out=mix+.5*np.stack([fftconvolve(wet[:,c],ir[:,c])[:N] for c in(0,1)],1);n=int(DUR*SR);out=out[:n];k=int(.45*SR);out[-k:]*=np.linspace(1,0,k)[:,None]**1.3
print('raw peak',np.abs(out).max());out=np.tanh(out/np.abs(out).max()*2.3);out*=.80/np.abs(out).max();wavfile.write(sys.argv[1],SR,(out*32767).astype('i2'))
