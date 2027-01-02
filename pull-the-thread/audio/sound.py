"""Soundtrack: Rainbows (Kevin MacLeod) cut on its own bar lines, recorded effects placed on the picture, and the voice. Writes audio/mix.wav"""
import numpy as np, soundfile as sf, os, subprocess
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly
D=os.path.dirname(os.path.abspath(__file__)); SR=48000; DUR=44; N=int((DUR+.5)*SR); rs=np.random.RandomState(4); BAR=240/110
B=lambda n:n*BAR-.091; PULL=B(6)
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
def sew(a,b,g,p0=0,p1=0,step=.131):   # one prick of the needle and one pull of thread per stitch
    for i,t in enumerate(np.arange(a,b,step)):
        p=p0+(p1-p0)*(t-a)/(b-a); fx(('tick_001','tick_002','tick_004')[i%3],t,g*R(.8,1.1),p,rate=R(.7,.85),wet=.08); fx(('scratch_001','scratch_002','scratch_003')[i%3],t+.05,g*.34*R(.7,1.1),p,rate=R(.8,1.1),wet=.05,lp=6000)
        if i%3==1: fx(('cloth4','cloth2')[i%2],t,g*.3,p,rate=R(1.1,1.35))
def rustle(a,b,n,g0,g1,w=.5):
    for i in range(n): u=(i+R(0,.7))/n; fx(('cloth1','cloth2','cloth3','cloth4','clothBelt2')[i%5],a+(b-a)*u,g0+(g1-g0)*u,R(-w,w),rate=R(.8,1.15))
POP=(2358,2354,2364,2356)
# A: the first message is sewn; the rest arrive
sew(.12,2.1,.62,-.3,.1); fx('cloth1',2.15,.35,.2)
for i,t in enumerate((2.14,2.42,2.62,2.78,2.92,3.05,3.18)): fx(POP[i%4],t+.1,.62-.03*i,(.1,-.4,-.3,.5,.6,.5,.3)[i],rate=.92+.05*i); fx('cloth4',t+.3,.25,(.1,-.4,-.3,.5,.6,.5,.3)[i])
for i in range(24): fx(POP[i%4],2.84+i*.06+R(0,.15),.34-.005*i,R(-.9,.9),rate=R(.85,1.35),wet=.2)
# B: threads wind into the knot; the count is sewn
rustle(4.0,8.8,22,.22,.5,.6); fx(2604,5.5,.45,d=1.6,out=.8,at='peak',lp=2500)
sew(6.3,7.6,.34,-.7,-.3,.11); sew(7.6,8.4,.26,-.6,-.1,.11)
# C: the needle finds the loose end
fx(1490,9.2,.3,.4,at='peak',rate=.75,lp=5000); fx('drawKnife2',10.1,.42,.35,wet=.3); fx('metalClick',10.93,.5,.15,wet=.3); fx('glass_001',10.99,.42,.2,wet=.5,rate=1.25)
for t,n,g in((11.5,'creak2',.3),(12.05,'creak1',.38),(12.5,'creak3',.5)): fx(n,t,g,.1,rate=.8,wet=.2)
rustle(11.3,12.9,6,.12,.35,.3); fx(1493,PULL-.12,.55,at='peak',d=2.5)
# D: pull
fx(563,PULL,1.05,d=1.2,out=.7,wet=.25); fx(3115,PULL+.05,.6,.3); fx('clothBelt',PULL,.9,-.2); fx('glass_001',PULL,.3,.3,wet=.5,rate=1.5)
rustle(PULL+.1,16.8,26,.52,.3,.7)
for i in range(6): fx(1490,PULL+.5+i*.42,.26,-.5+.2*i,at='peak',rate=.85+.07*i,lp=7000)
for x in(930,1180,1330,1480,1800,1900,2080): fx(POP[x//10%4],PULL+.65+(x-760)/620,.4,.3,rate=R(.9,1.2))
for i in range(6): fx('pluck_002',15.34+i*.16,.5,-.35+.14*i,rate=(1,1.122,1.26,1.498,1.682,2)[i]*.75,wet=.3)
for i in range(22): fx('tick_002',16.4+2.5*(i/22)**.8,.24,-.3,rate=.9+.02*i)
fx('confirmation_001',18.95,.34,-.3,wet=.3)
# E: the needle draws the chart; the cause is sewn
rustle(18.9,20.2,4,.2,.3,.3); sew(19.9,22.3,.4,-.2,.3,.145); fx(1490,22.75,.45,.3,at='peak',rate=1.1); fx('cloth1',22.5,.45,.3)
for i in range(3): fx(POP[i],22.1+i*.22,.45,(-.1,.2,.5)[i],rate=.95+.1*i)
sew(22.35,23.7,.34,-.1,.5,.12)
# F: the phone
fx(166,25.45,.5,.3,at='peak',rate=.8); rustle(24.6,26.6,6,.25,.3,.5)
for i in range(6): fx(POP[i%4],25.45+i*.14,.34,(-.6,-.6,-.5,.6,.6,.6)[i],rate=.95+.06*i)
fx('cloth3',26.95,.5,-.2); rustle(27.1,28.0,3,.25,.3,.2); fx('creak3',27.95,.3,rate=.9)
fx('clothBelt',B(13)-.25,.62,.1,rate=1.15); fx(3005,B(13)+.12,.6); fx(2299,B(13)+.15,.5)
fx(2582,B(13)+1.0,.95); fx('confirmation_002',B(13)+1.2,.55,.15,wet=.3)
# G: one button after another
fx(166,30.55,.5,.2,at='peak',rate=.75); rustle(29.6,31.2,5,.25,.3,.5)
pent=[1,1.122,1.26,1.498,1.682,2,2.244,2.52]
for i in range(84): u=i/84; fx(('pluck_001','pluck_002','drop_001',2182)[i%4],31.3+u*2.75+R(0,.03),(.34 if i%4<3 else .13)*(1-.3*u),-.6+1.3*u+R(-.25,.25),rate=pent[int(u*5)+rs.randint(3)]*.8,d=.16,wet=.22)
fx(2604,33.3,.6,at='peak',d=2.6,out=1); fx('confirmation_001',34.4,.32,wet=.4)
# H: the name
fx(166,36.1,.5,.3,at='peak',rate=.75)
for i,t in enumerate((36.7,37.05,37.4,37.75,38.1,38.45,38.8)): fx(('cloth1','clothBelt','cloth3','clothBelt2')[i%4],t,.55,-.5+.16*i,rate=R(.8,.95)); fx('scratch_004',t+.1,.14,-.5+.16*i,rate=.7)
fx(1493,39.15,.4,at='peak',d=2); fx(563,39.2,.8,d=1.3,out=.8,wet=.3); fx('glass_001',39.26,.42,.5,wet=.6,rate=1.25); fx('metalClick',39.2,.3,.5)
sew(40.1,41.35,.34,-.2,.2,.12)
# --- music: bars 34-45 (quiet, then the whole band in on the pull), then bars 90 to the end, same chords, so the track's own ending lands on the name
m=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',D+'/music.mp3','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float)
J=B(12); at=lambda bar:.037+bar*BAR; i0=int((at(34)+.091)*SR); j=int(J*SR); i1=int(at(90)*SR); M=np.zeros((N,2)); h=int(.012*SR)
M[:j+h]=m[i0:i0+j+h]; M[j-h:j+h]*=np.cos(np.linspace(0,np.pi/2,2*h))[:,None]; y=m[i1-h:i1-h+N-j+h].copy(); y[:2*h]*=np.sin(np.linspace(0,np.pi/2,2*h))[:,None]; M[j-h:j-h+len(y)]+=y
M[:int(.05*SR)]*=np.linspace(0,1,int(.05*SR))[:,None]
t=np.arange(N)/SR; M*=np.interp(t,[0,3.5,10.5,PULL-.9,PULL-.12,PULL,44.5],[.95,1.05,.95,.8,.55,1,1])[:,None]
# --- voice
VO=dict(a=.42,b=2.35,c=5.0,d=10.75,e=13.9,f=15.42,g=19.0,h=20.75,i=22.45,n=26.5,j=28.6,k=31.45,l=39.42,m=40.45)
for k,s in VO.items():
    a,sr=sf.read(f'{D}/vo/{k}.wav'); a=resample_poly(a,SR,sr); a=filt(a,85,'high'); a=a/np.sqrt(np.mean(a[np.abs(a)>.02]**2))*.15
    a=np.tanh(a*1.5)/1.35; a=a+.2*filt(a,4200,'high'); q=int(.03*SR); a[-q:]*=np.linspace(1,0,q); a=np.stack([a,a],1); add(V,a,s); add(WET,a,s,.05)
# --- mix: music ducks under the voice, mostly in the range the voice needs
w=int(.12*SR); ve=np.convolve(np.abs(V).max(1),np.ones(w)/w,'same'); ve=filt(ve,5); vd=np.clip(ve/.045,0,1)[:,None]
n=int(1.6*SR); ir=rs.randn(n,2)*np.exp(-np.arange(n)/SR/.34)[:,None]; ir=filt(filt(ir,5200),260,'high'); ir/=np.sqrt((ir**2).sum(0))
wet=np.stack([fftconvolve(WET[:,i],ir[:,i])[:N] for i in(0,1)],1)
mid=filt(filt(M,350,'high'),4500); mus=(M-mid*.35*vd)*(1-.45*vd)
bed=mus*.80+F*.95*(1-.35*vd)+wet*.7*(1-.3*vd); mix=bed+V*1.9
mix=filt(mix,30,'high')[:int(DUR*SR)]; k=int(.5*SR); mix[-k:]*=np.cos(np.linspace(0,np.pi/2,k))[:,None]; mix=np.tanh(mix*1.1)/1.05; mix/=max(1,np.abs(mix).max()/.97)
sf.write(D+'/mix.wav',mix,SR,subtype='PCM_24')
r=lambda x:20*np.log10(np.sqrt(np.mean(x**2))+1e-9)
for k,s in VO.items(): l=len(sf.read(f'{D}/vo/{k}.wav')[0])*2; i=int(s*SR); print(k,'voice over bed %.1f'%(r(V[i:i+l]*1.9)-r(bed[i:i+l])),end='; ')
print();print('sec: music / effects dB',[(s,round(r(mus[s*SR:(s+1)*SR]*.8)),round(r(F[s*SR:(s+1)*SR]*.95))) for s in range(0,44,2)])
