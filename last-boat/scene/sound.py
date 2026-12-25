"""Original score + foley, all synthesised. Timeline = edit with 0.4s dissolves."""
import numpy as np,wave
SR=44100;X=.4;D=[11.8,6.4,6.8,6.6];st=[0];[st.append(st[-1]+d-X) for d in D[:-1]];T=st[-1]+D[-1];N=int(T*SR);L=np.zeros(N);R=np.zeros(N);wetL=np.zeros(N);wetR=np.zeros(N);rg=np.random.default_rng(3)
def add(x,t,g=1,p=0,wet=.3):
    i=int(t*SR);
    if i<0:x=x[-i:];i=0
    x=x[:max(0,N-i)]*g;a=(p+1)*np.pi/4;L[i:i+len(x)]+=x*np.cos(a);R[i:i+len(x)]+=x*np.sin(a);wetL[i:i+len(x)]+=x*np.cos(a)*wet;wetR[i:i+len(x)]+=x*np.sin(a)*wet
def bp(n,lo,hi,seed=0):
    f=np.fft.rfft(np.random.default_rng(seed).normal(0,1,n));q=np.fft.rfftfreq(n,1/SR);f*=1/(1+(lo/np.maximum(q,1))**4)/(1+(q/hi)**4);x=np.fft.irfft(f,n);return x/np.abs(x).max()
def env(n,pts):return np.interp(np.arange(n)/SR,[p[0] for p in pts],[p[1] for p in pts])
def santoor(f,d=3.0,b=1):
    t=np.arange(int(d*SR))/SR;x=sum(a*np.exp(-t*(1.1+.8*k)*(.8 if f<300 else 1))*np.sin(2*np.pi*f*k*(1+.0004*k*k)*t+k) for k,a in((1,1),(2,.55*b),(3,.38*b),(4,.16),(5,.12),(7,.05)));y=sum(np.exp(-t*1.4)*np.sin(2*np.pi*f*1.003*k*t)*.3 for k in(1,2));h=bp(len(t),1800,6000,int(f))*np.exp(-t*160)*.25;return(x+y+h)*np.minimum(1,t*900)*.3
def pad(f,d,a=1.5,r=2):
    t=np.arange(int(d*SR))/SR;x=sum(np.sin(2*np.pi*f*q*k*t+k*q*9+.5*np.sin(2*np.pi*.17*t+k))/k**1.7 for q in(.997,1,1.003) for k in(1,2,3,4));return x*np.clip(t/a,0,1)*np.clip((d-t)/r,0,1)*.1
D3=146.83;n=lambda s:D3*2**(s/12)   # Yaman-ish: Sa Re Ga tMa Pa Dha Ni
mel=[(.3,12,.5),(1.15,16,.45),(1.9,19,.5),(2.9,18,.55),(3.55,23,.4),(4.1,24,.5),(5.0,12,.7),(5.35,16,.5),(5.7,18,.5),(6.05,19,.55),(6.4,21,.5),(6.75,23,.55),(7.1,24,.7),(7.8,28,.5),(8.5,26,.5),(9.2,24,.55),(9.9,23,.45),(10.6,19,.5)]
r0=st[1];pat=[12,19,16,19,14,19,18,19,16,23,21,23,19,24,23,26,24,28]
for i,s in enumerate(pat):mel.append((r0+.35+i*.35,s,.34+.12*(i%2==0)))
e0=st[2];mel+=[(e0+.2,24,.75),(e0+1.1,23,.5),(e0+1.9,19,.55),(e0+2.8,21,.55),(e0+3.6,18,.5),(e0+4.3,16,.55),(e0+5.2,19,.5),(e0+6.0,14,.45)]
f0=st[3];mel+=[(f0+.5+i*.21,s,.4) for i,s in enumerate([28,26,24,23,21,19,18,16,14,12])]+[(f0+3.2,7,.5),(f0+4.75,12,.8),(f0+5.0,19,.5),(f0+5.3,24,.45)]
for i,(t,s,g) in enumerate(mel):add(santoor(n(s)),t,g*.55,.35*np.sin(i*1.9),.5)
for t,d,ch in((0,5.6,(0,7)),(4.8,7,(-12,0,7,16)),(r0,6.9,(-12,-5,2,7)),(e0,7.2,(-12,0,4,11,16)),(f0,6.4,(-12,0,7,12))):
    for k,s in enumerate(ch):add(pad(n(s),d),t,.62,(-1)**k*.45,.6)
for t in(5.0,e0+.15,f0+4.75):q=np.arange(int(2.2*SR))/SR;add(np.sin(2*np.pi*(48+30*np.exp(-q*14))*q)*np.exp(-q*2.3),t,.42,0,.2)
# --- foley
def paper(t,d,g,seed):
    m=int(d*SR);x=bp(m,900,8000,seed);c=np.zeros(m);r=np.random.default_rng(seed)
    for _ in range(int(d*42)):i=r.integers(0,m);k=min(m-i,int(.018*SR));c[i:i+k]+=r.random()*np.exp(-np.arange(k)/(.004*SR))
    add(.30*x*(.16+c)*env(m,[(0,0),(.05,1),(d*.7,.8),(d,0)]),t,g,.1,.15)
paper(2.85,.7,.42,1);paper(3.5,.95,.55,2);paper(4.1,1.0,.5,3);paper(f0+3.0,.7,.42,4);paper(f0+3.5,.8,.48,5);paper(f0+4.2,.5,.4,6)
for i in range(90):   # card buildings ticking up
    t=5.05+3.3*(i/90)**.9+rg.normal(0,.03);q=np.arange(int(.05*SR))/SR;add(np.sin(2*np.pi*rg.uniform(700,2300)*q)*np.exp(-q*110),t,.055,rg.uniform(-.7,.7),.3);add(np.sin(2*np.pi*rg.uniform(700,2000)*q)*np.exp(-q*110),f0+.6+2.2*(i/90),.035,rg.uniform(-.7,.7),.3)
m=int(2.4*SR);add(bp(m,250,2200,9)*env(m,[(0,0),(.9,1),(2.4,0)]),5.0,.10,.3,.4)
m=int(1.6*SR);add(bp(m,200,1500,10)*env(m,[(0,0),(1.2,1),(1.6,0)]),st[1]-1.2,.20,0,.4)
m=int((D[1]+D[2])*SR);w=bp(m,120,750,11)*(.6+.4*np.sin(np.arange(m)/SR*.9));e=env(m,[(0,0),(.6,1),(D[1]+D[2]-1,1),(D[1]+D[2]-.4,0)]);add(w*e,r0,.10,-.2,.2)
lap=bp(m,300,1600,12)*np.clip(np.sin(np.arange(m)/SR*2*np.pi*.55),0,1)**3;add(lap*env(m,[(0,0),(3,.3),(6.5,1),(12.5,1),(12.9,0)]),r0,.16,.35,.2)
k=0;t=.12
while t<5.6: # footsteps on pavers
    q=np.arange(int(.09*SR))/SR;x=bp(len(q),180,2600,50+k)*np.exp(-q*62)+.7*np.sin(2*np.pi*95*q)*np.exp(-q*50);add(x,r0+t,.30*(1-.6*max(0,(t-3.2)/2.4)),-.25+.1*(-1)**k,.18);t+=.35;k+=1
def honk(t,g,p,f):
    q=np.arange(int(.24*SR))/SR;ff=f*(1+.16*np.sin(np.pi*q/.24));ph=2*np.pi*np.cumsum(ff)/SR;add(sum(np.sin(ph*j)/j for j in range(1,8))*np.sin(np.pi*q/.24)**.7,t,g,p,1.1)
for a,b,c,d in((r0+1.6,.016,.5,430),(r0+1.95,.013,.55,470),(e0+1.5,.03,-.2,420),(e0+1.85,.026,-.1,455),(e0+2.5,.022,.1,440),(e0+4.4,.013,.3,430)):honk(a,b,c,d)
t=.5
while t<6.2: # pedals: soft creak + paddle wash
    q=np.arange(int(.32*SR))/SR;add(bp(len(q),250,1300,int(t*99))*np.sin(np.pi*q/.32)**2,e0+t,.10,0,.2);t+=.75
# reverb
m=int(2.6*SR);q=np.arange(m)/SR
def conv(x,s):
    h=np.random.default_rng(s).normal(0,1,m)*np.exp(-q*2.6);h[:int(.012*SR)]=0;h=np.convolve(h,np.ones(6)/6,'same');h/=np.sqrt((h**2).sum());k=N+m;return np.fft.irfft(np.fft.rfft(x,k)*np.fft.rfft(h,k),k)
rl,rr=conv(wetL,1),conv(wetR,2)
for a,r in((L,rl),(R,rr)):a+=.55*r[:N];a[:m]+=.55*r[N:N+m]   # tail wraps into the loop start
s=np.stack([L,R],1);s=np.tanh(s/np.abs(s).max()*.7);s*=.84/np.abs(s).max();f=int(.02*SR);s[:f]*=np.linspace(0,1,f)[:,None];s[-f:]*=np.linspace(1,0,f)[:,None]
w=wave.open('out/score.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((s*32767).astype('<i2').tobytes());w.close();print('len',T,'starts',st)
