"""Score and sound design, synthesised from scratch and timed to the edit."""
import sys,numpy as np
from scipy.signal import fftconvolve,butter,sosfilt
from scipy.io import wavfile
SR=48000;DUR=890/60;N=int(SR*DUR)+SR*3;r=np.random.default_rng(12)
IMP=(180+42)/60;REW=440/60;ASM=(440+130*((269-52)/259)**(1/1.35))/60;DD=570/60;SLIP=(134-30)/60;CATCH=DD+44/60
mix=np.zeros((N,2));wet=np.zeros((N,2))
def put(b,t,x,g=1,pan=0):
    i=int(t*SR)
    if i<0: x=x[-i:];i=0
    x=x[:max(0,len(b)-i)];b[i:i+len(x),0]+=x*g*np.sqrt((1-pan)/2);b[i:i+len(x),1]+=x*g*np.sqrt((1+pan)/2)
def bp(x,lo,hi): return sosfilt(butter(2,[lo,min(hi,SR*.49)],'band',fs=SR,output='sos'),x)
def box(m,d=2.6):   # music-box tine
    f=440*2**((m-69)/12);t=np.arange(int(d*SR))/SR;y=np.zeros_like(t)
    for k,a,q in((1,1,1.5),(2.0,.18,2.6),(3.01,.10,4),(5.42,.16,9),(9.1,.05,18)): y+=a*np.sin(2*np.pi*f*k*t+r.random())*np.exp(-q*t)
    y+=bp(r.normal(size=len(t)),3000,9000)*np.exp(-t*220)*.25
    return y*np.minimum(1,t/.0015)
def note(t,m,g=.16,p=0): x=box(m);put(mix,t,x,g*.6,p);put(wet,t,x,g*.6,p)
q=.215;E,G,C,Dn,F=88,91,84,86,89
for t,m in((0,E),(1,E),(2,E),(4,E),(5,E),(6,E),(8,E),(9,G)): note(.05+t*q,m,.15,r.uniform(-.2,.2))
for t,m in((0,72),(2,76),(4,72),(6,76),(8,72)): note(.05+t*q,m,.07,-.15)
# cord creaks, slips, falls
t=np.arange(int(.5*SR))/SR;put(mix,SLIP+.05,bp(r.normal(size=len(t)),900,5200)*np.sin(np.pi*t/.5)**2*(.5+.5*np.sin(2*np.pi*31*t)),.035)
t=np.arange(int(1.45*SR))/SR;f=np.linspace(0,1,len(t));wh=sum(bp(r.normal(size=len(t)),200*k,520*k)*np.sin(np.pi*np.clip(f*1.02,0,1))**2/k for k in(1,2,3));put(mix,IMP-1.42,wh,.10);put(wet,IMP-1.42,wh,.10)
# glass: hundreds of small struck modes, dense at contact then scattering in slow motion
gl=np.zeros((int(5*SR),2))
def shard(f,d):
    t=np.arange(int(d*SR))/SR;y=0
    for k in(1,1.58,2.24,2.92,3.6): 
        if f*k<17000: y=y+r.uniform(.3,1)/k*np.sin(2*np.pi*f*k*t+r.random()*6)*np.exp(-t*r.uniform(5,11)*k/d*.8)
    return y*np.minimum(1,t/.0006)
for i in range(520):
    a=r.random();ti=.0+r.exponential(.035) if a<.35 else r.exponential(.55)+.03
    if ti<4: put(gl,ti,shard(np.exp(r.uniform(np.log(1500),np.log(8200))),r.uniform(.12,.75)),r.uniform(.02,.12)*np.exp(-ti*.75),r.uniform(-.9,.9))
t=np.arange(int(.35*SR))/SR;put(gl,0,bp(r.normal(size=len(t)),1800,14000)*np.exp(-t*26),.35);put(gl,0,bp(r.normal(size=len(t)),350,1500)*np.exp(-t*40),.5)
def add(b,t,x,g): i=int(t*SR);n=min(len(x),len(b)-i);b[i:i+n]+=x[:n]*g
add(mix,IMP,gl,.62);add(wet,IMP,gl,.55)
t=np.arange(int(2.2*SR))/SR;bm=np.sin(2*np.pi*(38*t+26*(1-np.exp(-t*7))/7*1.6))*np.exp(-t*2.3);put(mix,IMP,bm,.50)
# suspended air while time stands still
t=np.arange(int((REW-IMP+.6)*SR))/SR;pad=sum(np.sin(2*np.pi*f*t+p)*(1+.4*np.sin(2*np.pi*v*t+p)) for f,p,v in((220,0,.3),(329.6,1,.23),(493.9,2,.37),(659.3,3,.19),(987.8,4,.31)));env=np.clip(t/1.6,0,1)**2*np.clip((t[-1]-t)/.6,0,1);put(mix,IMP,pad*env,.016,-.3);put(wet,IMP,pad*env,.03,.3)
# rewind: the same glass, backwards, accelerating into silence at the moment it is whole
L=ASM-REW+.02;x=gl[:int(3.6*SR)][::-1];n=int(L*SR);u=np.linspace(0,1,n);pos=(u**1.0*.35+u**2.2*.65)*(len(x)-2);rv=np.stack([np.interp(pos,np.arange(len(x)),x[:,c]) for c in(0,1)],1)*(u[:,None]**1.1)
add(mix,REW,rv,.75);add(wet,REW,rv,.35)
sw=bp(r.normal(size=n),500,7000)*u**3.2;put(mix,REW,sw,.09);tt=np.arange(n)/SR;put(mix,REW,np.sin(2*np.pi*np.cumsum(60+150*u**2)/SR)*u**2,.13)
c=shard(2350,1.4);put(mix,ASM,c,.10);put(wet,ASM,c,.2)
# return: the tune finishes the phrase it dropped
for t0,m,g in((0,C,.13),(.22,Dn,.13),(.50,E,.19)): note(CATCH+t0,m,g)
for i,m in enumerate((60,67,72,76,79)): note(CATCH+.50+i*.035,m,.085,-.4+.2*i)
b=CATCH+1.45
for t0,m,g in((0,F,.11),(.24,F,.11),(.48,F,.11),(.66,F,.09),(.84,F,.11),(1.08,E,.11),(1.32,E,.12),(1.62,G,.12),(1.90,G,.12),(2.16,F,.11),(2.44,Dn,.11),(2.80,C,.18)): note(b+t0,m,g,r.uniform(-.25,.25))
for t0,ms in((0,(65,69)),(1.08,(60,67)),(1.62,(67,71)),(2.80,(48,60,64,67,72))):
    for i,m in enumerate(ms): note(b+t0+i*.02,m,.075,-.3+.2*i)
for k in range(9):  # sleigh-bell shimmer under the reveal
    t=np.arange(int(.5*SR))/SR;y=sum(np.sin(2*np.pi*f*t+r.random()*6) for f in r.uniform(5200,11500,9))*np.exp(-t*13);put(mix,CATCH+.5+k*.43,y,.0035,.3);put(wet,CATCH+.5+k*.43,y,.004,-.3)
# hearth: soft crackle and room tone
nz=bp(r.normal(size=N),90,420)*.010;cr=np.zeros(N)
for i in r.integers(0,N-4000,150): k=r.integers(60,500);cr[i:i+k]+=r.normal(size=k)*np.exp(-np.arange(k)/k*5)*r.uniform(.05,1)**3
cr=bp(cr,900,7500);duck=np.interp(np.arange(N)/SR,[0,IMP-.3,IMP+.4,ASM,DD+.4,DUR],[1,.8,.1,.1,1,1]);put(mix,0,(nz+cr*.07)*duck,1)
# room: decorrelated exponential impulse response
t=np.arange(int(2.8*SR))/SR;ir=np.stack([bp(r.normal(size=len(t)),250,8500)*np.exp(-t*2.6)*np.minimum(1,t/.012) for _ in(0,1)],1);ir/=np.sqrt((ir**2).sum(0))
out=mix+.55*np.stack([fftconvolve(wet[:,c],ir[:,c])[:N] for c in(0,1)],1);n=int(890*SR/60);out=out[:n];out[-int(.5*SR):]*=np.linspace(1,0,int(.5*SR))[:,None]**1.3
out=np.tanh(out/np.abs(out).max()*1.9);out*=.76/np.abs(out).max();wavfile.write(sys.argv[1],SR,(out*32767).astype('i2'));print('audio',len(out)/SR,'s; impact',round(IMP,2),'whole',round(ASM,2),'catch',round(CATCH,2))
