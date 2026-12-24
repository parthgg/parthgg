"""Original soundtrack: synthesised 'Jingle Bells' (1857, public domain) plus interface sounds."""
import numpy as np, wave, os
R=48000; D=32.0; N=int(R*D); rng=np.random.default_rng(7)
mus=np.zeros((N,2)); wet=np.zeros((N,2)); sfx=np.zeros((N,2))
def add(bus,s,t,g=1,pan=0):
    i=int(t*R); 
    if i>=N or i<0: return
    s=s[:N-i]; bus[i:i+len(s),0]+=s*g*np.sqrt((1-pan)/2); bus[i:i+len(s),1]+=s*g*np.sqrt((1+pan)/2)
T=lambda d:np.arange(int(d*R))/R
f=lambda m:440*2**((m-69)/12)
def fade(s,a=.003,b=.02):
    n,m=int(a*R),int(b*R); s=s.copy(); s[:n]*=np.linspace(0,1,n); s[-m:]*=np.linspace(1,0,m); return s
def bell(m,d=1.6,b=1):
    t=T(d); h=f(m); return fade(sum(a*np.sin(2*np.pi*h*k*t)*np.exp(-t*q) for k,a,q in[(1,1,3),(2,.45*b,4.5),(3.01,.22*b,7),(5.4,.12*b,12)]))
def pluck(m,d=.5):
    t=T(d); h=f(m); return fade(sum(np.sin(2*np.pi*h*k*t)/k**1.5*np.exp(-t*(6+2.5*k)) for k in range(1,8)))
def pad(m,d):
    t=T(d); h=f(m); s=sum(np.sin(2*np.pi*h*(1+c)*k*t+c*900)/k**2 for k in(1,2,3) for c in(-.002,0,.0023))/3
    return s*np.minimum(1,t/.15)*np.minimum(1,(d-t)/.25)
def noise(d,lo,hi):
    n=int(d*R); X=np.fft.rfft(rng.standard_normal(n)); q=np.fft.rfftfreq(n,1/R); X[(q<lo)|(q>hi)]=0; s=np.fft.irfft(X,n); return s/np.abs(s).max()
def sweep(a,b,d): t=T(d); return np.sin(2*np.pi*a*d/np.log(b/a)*((b/a)**(t/d)-1))
def whoosh(d,lo=300,hi=5000): t=T(d); return noise(d,lo,hi)*np.sin(np.pi*t/d)**2
def click(): return fade(noise(.03,1500,7000)*np.exp(-T(.03)*180),.0005,.005)
def kick(): t=T(.3); return fade(np.sin(2*np.pi*(48*t+3.2*(1-np.exp(-t*28))))*np.exp(-t*11))
def sleigh(d=.12): t=T(d); return fade(noise(d,5500,13000)*np.exp(-t*32)+.25*np.sin(2*np.pi*7300*t)*np.exp(-t*30))
def err(): t=T(.32); return fade((np.sin(2*np.pi*311*t)+.8*np.sin(2*np.pi*330*t)+.4*np.sin(2*np.pi*155*t))*np.exp(-t*9))
def thud(): t=T(.35); return fade(np.sin(2*np.pi*70*t)*np.exp(-t*14)+.25*noise(.35,80,900)*np.exp(-t*30))
# --- act 1: tidy little pizzicato tune that dies when the file freezes
beat=.4; intro=[(0,76),(1,76),(2,76),(4,76),(5,76),(6,76)]
for b,m in intro: add(mus,pluck(m),.3+b*beat,.30,.1)
for b in range(7): add(mus,pluck(48 if b%2==0 else 55),.3+b*beat,.22,-.1)
t=T(.75); g=f(79)*2**(-2.6*(t/.75)**1.4); add(mus,fade(np.sin(2*np.pi*np.cumsum(g)/R)*(1-t/.75)),3.1,.22)
# --- chaos: ticking minor pulse that speeds up
tt,k=4.2,0
while tt<9.95:
    q=(tt-4.2)/5.75; add(mus,pluck([45,45,46,45,48,46][k%6],.3),tt,.24+.2*q); add(mus,pluck([69,68][k%2],.2),tt+.09,.05+.10*q,.4*(-1)**k); tt+=.36-.2*q; k+=1
for h in(4.2,5.6,7.0,8.1): add(sfx,err(),h,.26); add(sfx,thud(),h,.40)
for i in range(16): add(sfx,click(),7.08+i*.05,.16)
for i in range(18): add(sfx,err()[:int(.14*R)]*np.linspace(1,0,int(.14*R)),8.95+i*.055,.17,(-1)**i*.5)
# --- help
for i in range(5): add(sfx,click(),10.66+i*.09,.30)
add(sfx,fade(sweep(500,900,.12)),11.4,.13)
for i,m in enumerate((72,79)): add(wet,bell(m,1.2),12.0+i*.11,.20)
for h in(12.45,12.85): add(sfx,fade(sweep(620,940,.09)),h,.14)
for c in(1.05,1.17,1.32,2.8,13.5): add(sfx,click(),c,.42)
add(sfx,whoosh(.35),1.3,.15); add(sfx,whoosh(.75,200,3500),13.4,.36)
# --- act 2: the chorus, one bar = 2 s from 13.5
B=.5; S0=13.5
mel=[(0,76,1),(1,76,1),(2,76,2),(4,76,1),(5,76,1),(6,76,2),(8,76,1),(9,79,1),(10,72,1.5),(11.5,74,.5),(12,76,4),
 (16,77,1),(17,77,1),(18,77,1.5),(19.5,77,.5),(20,77,1),(21,76,1),(22,76,1),(23,76,.5),(23.5,76,.5),(24,79,1),(25,79,1),(26,77,1),(27,74,1),(28,72,4)]
for b,m,d in mel:
    add(wet,bell(m,1.7),S0+b*B,.25,.12); add(mus,pluck(m,.5),S0+b*B,.15,-.15)
    if b>=16: add(wet,bell(m+12,1.0,.5),S0+b*B,.07,-.4)
ch=[(48,[60,64,67]),(48,[60,64,67]),(48,[60,64,67]),(48,[60,64,67]),(41,[60,65,69]),(48,[60,64,67]),(43,[59,62,67]),(48,[60,64,67])]
for i,(r,c) in enumerate(ch):
    t0=S0+i*2; lvl=.045+.012*min(i,5)
    if i<7:
        for m in c: add(wet,pad(m,2.1),t0,lvl,(m-64)/14)
        for b in range(4):
            add(mus,pluck(r if b%2==0 else r+7,.5),t0+b*B,.34)
            for m in c: add(mus,pluck(m,.25),t0+b*B+.25,.06,.3)
            add(mus,kick(),t0+b*B,.24 if i>=2 else .13)
        for e in range(8): add(mus,sleigh(),t0+e*.25,.10 if e%2==0 else .055,.35)
add(wet,noise(1.0,4000,14000)*np.exp(-T(1.0)*5),25.5,.10)
for i,m in enumerate((84,88,91,96)): add(wet,bell(m,1.6),25.5+i*.06,.10,-.3+.2*i)
# last chord rings out under the logo
for m in(48,55,60,64,67,72): add(wet,pad(m,4.4)*np.exp(-T(4.4)*.55),27.5,.075,(m-60)/20)
for i,m in enumerate((72,76,79,84)): add(wet,bell(m,2.6),27.5+i*.05,.13)
for i,m in enumerate((79,84,88)): add(wet,bell(m,2.2),28.7+i*.16,.07,.2*i-.2)
# action sounds
add(sfx,thud(),15.08,.30); add(wet,bell(84,1),15.1,.12); add(wet,bell(88,.8),16.5,.10)
for i in range(36): add(sfx,click(),17.85+i*.03,.10,rng.uniform(-.6,.6))
add(sfx,whoosh(.7),19.15,.22); add(sfx,whoosh(3.2,250,1600),20,.07)
add(sfx,whoosh(1.4,800,6000),23.5,.13)
# --- simple stereo reverb, then level
def rev(x):
    n=int(1.6*R); e=np.exp(-np.arange(n)/R*4.2); o=np.zeros_like(x)
    for c in(0,1):
        ir=rng.standard_normal(n)*e; ir/=np.sqrt((ir**2).sum()); L=N+n; o[:,c]=np.fft.irfft(np.fft.rfft(x[:,c],L)*np.fft.rfft(ir,L),L)[:N]
    return o
mix=mus+wet+sfx+.28*rev(wet+.25*mus)
mix[int(3.95*R):int(4.2*R)]*=np.linspace(1,0,int(4.2*R)-int(3.95*R))[:,None]
mix=np.tanh(mix*1.5); mix[-int(.9*R):]*=np.linspace(1,0,int(.9*R))[:,None]**1.5
mix*=.84/np.abs(mix).max()
os.makedirs('build',exist_ok=True)
with wave.open('build/audio.wav','wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(R); w.writeframes((mix*32767).astype('<i2').tobytes())
