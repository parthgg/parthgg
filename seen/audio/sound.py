"""Soundtrack: I Got a Stick (Kevin MacLeod, arr. Bryan Teoh) cut on its own beats, recorded effects placed on the picture, and the voice. Writes audio/mix.wav"""
import numpy as np, soundfile as sf, os, subprocess
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly
D=os.path.dirname(os.path.abspath(__file__)); SR=48000; DUR=31; N=int((DUR+.5)*SR); rs=np.random.RandomState(4); BT=.49587
K=lambda n:.08+n*BT
def filt(x,f,k='low',o=2): return sosfilt(butter(o,f,k,fs=SR,output='sos'),x,axis=0)
pan2=lambda p:np.array([np.cos((p+1)*np.pi/4),np.sin((p+1)*np.pi/4)])*1.414
F=np.zeros((N,2)); WET=np.zeros((N,2)); V=np.zeros((N,2))
def add(b,x,t,g=1):
    i=int(t*SR)
    if i<0: x=x[-i:]; i=0
    x=x[:N-i]; b[i:i+len(x)]+=x*g
_c={}
def clip(n):
    if n not in _c:
        x,sr=sf.read(f'{D}/sfx/{n}.wav',always_2d=True); w=min(2400,len(x)); e=max(np.sqrt(np.mean(x[k:k+w]**2)) for k in range(0,max(1,len(x)-w+1),480)); m=np.abs(x).max(1)
        x=x/max(e,1e-6)*.2; x*=min(1,.95/np.abs(x).max()); _c[n]=(x,int(np.argmax(m>.12*m.max())),int(np.argmax(np.convolve(m,np.ones(480)/480,'same'))))
    return _c[n]
def fx(n,t,g=1,pan=0,at='on',rate=1,d=None,out=.04,lp=None,wet=.12):
    x,on,pk=clip(n); off={'on':on,'peak':pk}[at]
    if d: x=x[:int(d*SR)+off]
    if rate!=1: u=np.arange(int((len(x)-1)/rate))*rate; x=np.stack([np.interp(u,np.arange(len(x)),x[:,c]) for c in(0,1)],1); off=int(off/rate)
    if lp: x=filt(x,lp,o=4)
    x=x.copy(); k=min(int(out*SR),len(x)); x[-k:]*=np.linspace(1,0,k)[:,None]**1.5; x=x*pan2(pan)*g; add(F,x,t-off/SR); add(WET,x,t-off/SR,wet)
R=rs.uniform
POP=(2358,2354,2364,2356)
def whoosh(t,g=.5,p=0,n=1490,r=1): fx(n,t,g,p,at='peak',rate=r)
def type_(a,b,n,g=.2,p=0):
    for i in range(n): fx(1125,a+(b-a)*(i+R(-.2,.2))/n,g*R(.75,1.1),p,rate=R(.9,1.15),d=.1,wet=.04)
def flood(t,p=0): fx(2582,t-.03,.9,p); fx('drop_003',t+.02,.7,p,rate=.6,wet=.3); fx(3115,t+.05,.55,p); fx(563,t+.02,.55,d=.9,out=.5); fx(2604,t+.3,.35,at='peak',d=1.3,out=.5)
# 01 the word
for i in range(8): fx('scratch_001',.05+i*.07,.16,-.8+.22*i,rate=1.2)
for i in range(4): fx(2182,.50+i*.17,.42,-.3+.2*i,rate=.8+.09*i,d=.16,wet=.15); whoosh(.40+i*.17,.16,-.3+.2*i,166,1.5)
fx('maximize_003',1.02,.4,.2); fx(3005,1.32,.55); fx(3005,1.38,.45,.2,rate=1.15); fx('select_002',1.74,.3); fx(2354,2.04,.7,.35); fx('tick_001',2.32,.35,.5)
fx('select_002',2.74,.3); flood(K(6),.4)
# 02 the email, then the awful one
whoosh(3.75,.4); fx('bookPlace1',4.0,.5)
for i in range(4): fx('maximize_006',4.18+i*.12,.26,(.3,.3,.3,.3)[i],rate=1.1+.1*i); fx(POP[i],4.64+i*.11,.42,rate=.9+.1*i)
whoosh(5.72,.55,0,166,.9); 
for i in range(4): fx(2585 if 0 else 'tick_004',5.34+i*.02,.4,(-.5,.5,-.5,.5)[i])
for i in range(20): fx('pluck_001',6.02+i*.018,.2,-.5+.05*i,rate=.9+.05*i)
fx('error_004',6.28,.55,.4); fx('bong_001',6.3,.5,.4); fx('question_003',6.56,.45,.4)
for i in range(5): fx('bookFlip2',6.34+i*.1,.28,-.3,rate=1.2)
for i in range(30): fx(('bookPlace1','bookFlip1',2380)[i%3],6.9+i*.026+R(0,.02),.30-.004*i,R(-.9,.9),rate=R(.85,1.25),d=.3,out=.1)
whoosh(7.25,.5,0,2604,1.1); flood(K(16))
# 03 chase
for i in range(5): fx(2182,8.66+i*.055,.45,-.4+.2*i,rate=.62+.05*i,d=.2,wet=.15)
for i in range(26):
    t=8.95+i*.052
    if t<10.3: fx(('footstep00','footstep02','footstep05','footstep07')[i%4],t,.34,R(-.5,.5),rate=R(1.25,1.6),d=.14,wet=.06)
whoosh(9.1,.3,-.3,166,1.2); fx('scratch_004',10.0,.9,-.4,rate=.75); fx('scratch_004',10.18,.8,.3,rate=.7); whoosh(10.25,.45,.2,1490,1.1)
for i in range(5): fx('minimize_006',10.8+(4-i)*.055,.30,-.4+.2*i,rate=.8+.06*i)
fx('drop_003',11.3,.3,rate=.5)
# 04 the mark lands in the silence, and winks
fx(2182,11.56,1.0,rate=.5,d=.35,wet=.35); fx(563,11.56,.6,d=.8,out=.5,wet=.25); fx('glass_001',12.06,.6,.15,rate=1.3,wet=.55)
for i in range(4): fx(POP[i],K(25)+.04+i*.06,.45,.1+.15*i,rate=.9+.09*i)
fx('confirmation_001',K(25),.35,wet=.3); fx('select_002',13.07,.3); fx('glass_001',13.76,.3,rate=1.5,wet=.4)
fx(2582,14.5,.7); whoosh(14.82,.5,.5); fx('bookPlace1',14.86,.4,.3); fx(2182,15.42,.5,.6,rate=.75,d=.25)
# 05 the cards
for k in (30,33.5,37): whoosh(K(k)-.03,.5,0,166,.95); fx('bookPlace1',K(k)+.27,.5,rate=.8)
type_(15.5,16.15,16,.24,-.3); type_(K(33.5)+.53,K(33.5)+1.2,14,.24,-.3)
for i in range(4): fx('footstep02',K(33.5)+.1+i*.24,.22,-.3+.1*i,rate=1.5)
for i in range(5): fx(2354,K(37)+.30+i*.19,.45,-.2+.1*i,rate=.9+.09*i)
for i in range(14): fx('tick_002',K(37)+.4+1.4*(i/14)**.8,.24,.4,rate=.9+.03*i)
# 06 the steps and the app
whoosh(20.15,.5,0,1490,.9); fx(2354,19.98,.3,.5,rate=.9); fx(2182,20.42,.45,-.6,rate=.8,d=.25); fx(2354,24.72,.3,-.6,rate=.9); fx(2356,25.24,.4,-.6,rate=1.4)
for i,t in enumerate((20.25,21.42,22.5,23.5)): fx('bookPlace1',t+.22,.5,(-.3,.4,-.4,.4)[i],rate=.9+.06*i); i and whoosh(t,.35,(0,.4,-.4,.4)[i],166,1.1)
for i in range(4): fx('pluck_002',20.72+i*.28,.42,-.3+.2*i,rate=(1,1.26,1.5,2)[i]*.8,wet=.25)
for i in range(3): fx('scratch_001',21.88+i*.42,.34,.4,rate=.8); fx(POP[i],22.2+i*.42,.32,.5,rate=1+.1*i)
type_(22.65,24.4,34,.2,-.4); fx(2356,24.03,.4,-.3)
for i in range(16): fx('tick_001',23.66+1.0*(i/16)**1.3,.28,.5-.02*i,rate=1.3-.03*i)
fx('confirmation_001',24.72,.35,.4,wet=.25)
whoosh(25.3,.6,0,1490,.85); fx('open_002',25.45,.4); fx(563,25.62,.4,d=.7,out=.4)
for i,t in enumerate((25.27,25.64,25.97)): fx(2358,t+.08,.42,(.2,-.2,.2)[i],rate=1+.1*i)
fx('confirmation_002',26.25,.4,wet=.3); whoosh(26.5,.35,.3,2604,1.2); flood(K(54),.4)
# 07 the end
whoosh(27.15,.45,-.1,1490,.95); fx(2182,27.5,.7,-.2,rate=.55,d=.3,wet=.3)
for i in range(4): fx(POP[i],27.55+i*.06,.34,.1+.15*i,rate=.9+.09*i)
fx(2582,28.78,.95); fx(563,K(58),.8,d=1.3,out=.8,wet=.3); fx('glass_001',K(58)+.02,.55,-.1,rate=1.25,wet=.6); fx('confirmation_002',K(58)+.05,.4,wet=.4); fx('glass_001',30.15,.28,-.1,rate=1.5,wet=.5)
# --- music: beats 12-36 (its own stop is the silence the mark lands in), 37-45, 9-17, then 37 to its own last hit
m=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',D+'/music.mp3','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float)
at=lambda n:.36+n*BT; M=np.zeros((N,2)); h=int(.008*SR)
for a,b,src in((0,25,12),(25,33,37),(33,41,9),(41,70,37)):
    t0=0 if a==0 else K(a)-.03; t1=K(b)-.03; s0=at(src)+(t0-K(a)); i0=int((t0)*SR); n=int((t1-t0)*SR)+2*h; x=m[max(0,int(s0*SR)-h):][:n].copy(); x[:2*h]*=np.sin(np.linspace(0,np.pi/2,2*h))[:,None]
    if b<70: x[-2*h:]*=np.cos(np.linspace(0,np.pi/2,2*h))[:,None]
    p=max(0,i0-h); x=x[:N-p]; M[p:p+len(x)]+=x
# --- voice
VO=dict(a=.86,b=2.02,c=3.2,d=5.35,e=8.24,f=12.36,g=15.5,h=17.58,i=20.3,j=21.5,k=22.55,l=23.6,m=26.0,n=28.0)
for k,s in VO.items():
    a,sr=sf.read(f'{D}/vo/{k}.wav'); a=resample_poly(a,SR,sr); a=filt(a,85,'high'); a=a/np.sqrt(np.mean(a[np.abs(a)>.02]**2))*.15
    a=np.tanh(a*1.5)/1.35; a=a+.2*filt(a,4200,'high'); q=int(.03*SR); a[-q:]*=np.linspace(1,0,q); a=np.stack([a,a],1); add(V,a,s); add(WET,a,s,.05)
# --- mix: music ducks under the voice, mostly in the range the voice needs
w=int(.12*SR); ve=np.convolve(np.abs(V).max(1),np.ones(w)/w,'same'); ve=filt(ve,5); vd=np.clip(ve/.045,0,1)[:,None]
n=int(1.6*SR); ir=rs.randn(n,2)*np.exp(-np.arange(n)/SR/.34)[:,None]; ir=filt(filt(ir,5200),260,'high'); ir/=np.sqrt((ir**2).sum(0))
wet=np.stack([fftconvolve(WET[:,i],ir[:,i])[:N] for i in(0,1)],1)
mid=filt(filt(M,350,'high'),4500); mus=(M-mid*.35*vd)*(1-.45*vd)
bed=mus*.50+F*.95*(1-.35*vd)+wet*.7*(1-.3*vd); mix=bed+V*1.9
mix=filt(mix,30,'high')[:int(DUR*SR)]; k=int(.5*SR); mix[-k:]*=np.cos(np.linspace(0,np.pi/2,k))[:,None]; mix=np.tanh(mix*1.1)/1.05; mix/=max(1,np.abs(mix).max()/.97)
sf.write(D+'/mix.wav',mix,SR,subtype='PCM_24')
r=lambda x:20*np.log10(np.sqrt(np.mean(x**2))+1e-9)
for k,s in VO.items(): l=len(sf.read(f'{D}/vo/{k}.wav')[0])*2; i=int(s*SR); print(k,'voice over bed %.1f'%(r(V[i:i+l]*1.9)-r(bed[i:i+l])),end='; ')
print();print('sec: music / effects dB',[(s,round(r(mus[s*SR:(s+1)*SR]*.5)),round(r(F[s*SR:(s+1)*SR]*.95))) for s in range(0,31,2)])
