"""Soundtrack: original music and effects synthesised here, plus the voice lines. Writes audio/mix.wav"""
import numpy as np, soundfile as sf, os
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly, sawtooth
D=os.path.dirname(os.path.abspath(__file__)); SR=48000; N=int(28.2*SR); rs=np.random.RandomState(4)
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
def sweep(d,f0,f1,up=True,q=.6):
    n=noise(d);out=np.zeros_like(n);st=512;u=np.arange(0,len(n),st);zi=None
    spec=np.zeros_like(n);
    for i in u:
        v=i/len(n);f=f0*(f1/f0)**v;s=butter(2,[f*(1-q/2),min(f*(1+q),22000)],'band',fs=SR,output='sos')
        if zi is None: zi=np.zeros((s.shape[0],2))
        out[i:i+st],zi=sosfilt(s,n[i:i+st],zi=zi)
    v=np.linspace(0,1,len(n));e=v**2.2 if up else (1-v)**1.6*np.minimum(1,v*30);return fade(out/np.max(np.abs(out))*e)
def whoosh(d=.36): a=sweep(d*.55,300,3800,True);b=sweep(d*.6,3800,240,False);return np.concatenate([a,b])
def clickdn(): t=T(.05);return filt(noise(.05),1800,'high')*np.exp(-t/.0016)*.9+np.sin(2*np.pi*1900*t)*np.exp(-t/.004)*.7+np.sin(2*np.pi*240*t)*np.exp(-t/.012)*.8
def clickup(): t=T(.05);return filt(noise(.05),2600,'high')*np.exp(-t/.0013)*.8+np.sin(2*np.pi*2900*t)*np.exp(-t/.004)*.7+np.sin(2*np.pi*420*t)*np.exp(-t/.009)*.6
def boom(d=1.8,f=38): t=T(d);return np.tanh(2.2*np.sin(2*np.pi*(f*t+70*.05*(1-np.exp(-t/.05))))*np.exp(-t/(d*.28)))+.5*filt(noise(d),1400)*np.exp(-t/.09)
def blip(f,d=.07,g=1): t=T(d);return fade(np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t),.001,.01)*np.exp(-t/(d*.3))*g
def bell(f,d=1.4): t=T(d);return fade(sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t/(d*q)) for r,a,q in((1,1,.3),(2.01,.45,.2),(3.02,.25,.12),(5.1,.12,.06))),.001,.05)
def both(x,t,g,pan=0,w=.35): add(B['fx'],x,t,g,pan);add(B['wet'],x,t,g*w,pan)
# --- harmony: one chord a bar (2 s)
CH=[(45,[57,60,64,71]),(41,[57,60,65,69]),(45,[57,60,64,69]),(41,[57,60,64,69]),(38,[57,62,65,69]),(40,[56,59,64,71]),(40,[56,62,64,71]),(41,[57,60,65,72]),(43,[59,62,67,74]),(48,[60,64,67,72]),(43,[59,62,67,74]),(41,[57,60,65,72]),(48,[60,64,67,74]),(48,[60,64,67,72])]
ch=lambda t:CH[min(int(t//2),13)]
# energy map: kick, hats, bass, arp
def on(t,*r): return any(a-1e-6<=t<b-1e-6 for a,b in r)
kicks=[]
for i in range(56*4):
    t=i*.125;r,c=ch(t);q=i%4
    if q==0 and on(t,(0,1.5),(5,8.5),(11.5,13),(14,17.5),(19,21.5)): add(B['drum'],kick(),t,.85);kicks.append(t)
    if i%8==4 and on(t,(5,8.5),(14,17.5),(19,21.5)): add(B['drum'],clap(),t,.34);add(B['wet'],clap(),t,.06)
    if on(t,(.5,1.5),(5,8.5),(11.5,13.2),(14,17.5),(19,21.5)): add(B['drum'],hat(),t,(.2,.1,.24,.1)[q],.25)
    if q==2 and on(t,(6,8.5),(14,17.5),(19,21.5)): add(B['drum'],hat(1),t,.16,-.2)
    if on(t,(0,1.5),(5,8.5),(11.5,13),(14,17.5),(19,21.5)) and i%8 in(0,2,3,6): add(B['bass'],bass(r-12 if r>43 else r,.24),t,.62)
    if on(t,(0,1.5),(4.9,8.5),(11.4,13.2),(14,17.5),(19,21.6),(22.4,24.7)):
        n=c[(0,2,1,3,2,3,1,2)[i%8]]+(12 if i%16>7 else 0);br=1500+1700*on(t,(14,17.5),(19,21.6));g=.30 if not on(t,(22.4,24.7)) else .2
        x=pluck(n,.45,br);p=.45*(-1)**i;add(B['pluck'],x,t,g,p);add(B['wet'],x,t+.0,g*.3,p);add(B['pluck'],x,t+.375,g*.28,-p)
for a,b,cut,g in((0,2.5,900,.5),(4.9,8.5,1100,.5),(8.5,10.3,500,.6),(11.4,13.3,900,.5),(14,17.5,2200,.62),(19,21.6,2800,.7),(22.3,24.8,1000,.45)):
    t=a
    while t<b-1e-6:
        e=min(b,(t//2+1)*2);x=pad(ch(t)[1],e-t+.12,cut);add(B['pad'],x,t,g);add(B['wet'],x,t,g*.25);t=e
# inside the click: held breath
t=T(2.6);dr=(np.sin(2*np.pi*55*t)+.5*np.sin(2*np.pi*55.4*t)+.25*np.sin(2*np.pi*110.3*t))*np.minimum(1,t/.5)*np.minimum(1,(2.6-t)/.2);add(B['bass'],dr,2.45,.20)
t=T(1.6);dr=(np.sin(2*np.pi*49*t)+.4*np.sin(2*np.pi*98.4*t))*np.minimum(1,t/.3)*np.minimum(1,(1.6-t)/.08);add(B['bass'],dr,17.42,.26)
# --- effects, on the picture
last=4
for k in range(0,int(1.1*200)):
    tt=k/200;u=min(1,(tt+.1)/1.2);n=round(4+43*(1-(1-u)**3))
    if n!=last: last=n;both(blip(900+n*14,.05),tt,.10,(-1)**n*.5,.5)
both(blip(1976,.22),1.12,.16);both(blip(2637,.3),1.2,.14)
t_=T(.5);sh=filt(noise(.5),2200,'high')*np.exp(-t_/.09);both(sh,1.5,.20,0,.5);both(boom(.7,60),1.5,.35)
for i in range(16): both(blip(rs.uniform(2400,6500),.06),1.5+rs.rand()*.35,.05,rs.uniform(-.9,.9),.6)
both(whoosh(.4),1.55,.14,.3);both(blip(520,.12),1.92,.2)
both(sweep(.9,200,5000),1.6,.10)
both(clickdn(),2.49,.95,.1,.9);both(boom(1.5,42),2.5,.42)
both(sweep(1.45,160,7000),3.42,.30);both(whoosh(.5),4.6,.28)
for i in range(6):
    s=5.12+i*.37;both(sweep(.30,1500+150*i,5200,True,.3),s,.085,-.2+.1*i);both(blip(m2f(76+[0,3,5,7,10,12][i]),.16),s+.3,.2,-.45,.6)
both(blip(m2f(93),.3),7.3,.13);both(whoosh(.55),7.62,.3);both(boom(.9,55),8.44,.34);both(whoosh(.9),8.5,.16)
t=T(.44);f=1500*(.14)**(t/.44);both(np.sin(2*np.pi*np.cumsum(f)/SR)*(t/.44)**1.5*.5+sweep(.44,4000,400,True)*.7,9.965,.25)
both(boom(2.4,34),10.4,1.0,0,.5);cr=filt(noise(.9),700,'high')*np.exp(-T(.9)/.10);both(cr,10.4,.34,0,.8);both(bell(m2f(57),1.2),10.44,.10)
for i in range(22): both(blip(rs.uniform(500,1400),.05),10.5+rs.rand()*.5,.05,rs.uniform(-1,1),.6)
both(sweep(.5,300,4000),10.92,.16)
for i in range(24):
    s=11.52+i*.0675;both(blip(m2f(69+i),.055),s,.15,-.5 if i<12 else .5,.35);both(clickdn(),s,.12,0,.2)
    if i%4==3: both(boom(.25,90),s,.24)
both(sweep(1.5,300,7000),11.8,.12);both(boom(1.0,46),13.3,.5)
for m in(56,64,68,71,76): both(bell(m2f(m),1.3),13.3,.07,0,.9)
both(whoosh(.5),13.72,.24)
for i,s in enumerate((14.0,14.5,15.0,15.5)):
    both(boom(.35,62),s,.36)
    if i: both(whoosh(.34),s-.2,.30,(.5,.5,0)[i-1])
for m in(81,88): both(bell(m2f(m),.7),14.3,.10)
both(filt(noise(.16),1200)*np.exp(-T(.16)/.03),14.72,.34);
for s,f in((15.04,880),(15.2,1175),(15.34,1318)): both(blip(f,.11),s,.20,.3)
both(whoosh(.9),15.95,.28)
for i in range(18): both(blip(m2f(72+[0,4,7,12,16][i%5]),.06),16.0+i*.06,.06,rs.uniform(-.8,.8),.5)
both(whoosh(.5),17.4,.25);both(sweep(1.1,5000,250,False),17.6,.14);both(sweep(.9,150,2500),18.05,.10)
both(clickup(),18.99,1.0,.1,.9);both(boom(1.2,48),19.0,.5)
for m in(60,67,72,76,79): both(bell(m2f(m),1.8),19.02,.075,0,1)
both(sweep(.34,2000,6000,True,.3),19.04,.08);both(whoosh(.8),19.72,.26)
for i in range(70):
    d=i/70;both(clickdn(),20.47+d*.85+rs.rand()*.02,.07+.05*d,rs.uniform(-1,1),.3)
both(sweep(.75,300,8000),21.5,.30);both(boom(.6,58),22.26,.35)
for a,b,g in((22.55,23.3,.05),(23.5,24.25,.05),(24.25,24.46,.07)):
    x=filt(filt(noise(b-a),2600,'high'),7500);tt=T(b-a);x=x[:len(tt)]*(.45+.55*np.abs(np.sin(tt*34)));both(fade(x,.02,.04),a,g,0,.3)
both(sweep(.3,400,5000),24.52,.16);both(boom(2.6,36),24.82,.8,0,.6)
for m in(48,55,60,64,67,74): both(bell(m2f(m),3.0),24.9,.085,0,1)
x=pad([48,55,60,64,67,74],3.1,1400);e=np.linspace(1,0,len(x))[:,None]**.7;add(B['pad'],x*e,24.85,.6);add(B['wet'],x*e,24.85,.2)
for s,m in((25.22,72),(25.46,67),(26.57,79)): both(bell(m2f(m),.9),s,.14,0,.7)
both(clickdn(),27.2,.34,.1,.6);both(clickup(),27.32,.34,.1,.6)
# --- voice
VO=dict(a1=.1,a2=1.3,b=2.62,c=3.5,d=5.72,d2=6.8,e=8.98,f=10.68,g=11.45,h=13.3,i1=14.02,i2=14.52,i3=15.02,i4=15.52,j=16.25,k=19.14,l=20.0,m=22.52,n=23.5,o=25.06,p=25.72)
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
mix=np.stack([filt(mix[:,i],28,'high') for i in(0,1)],1)[:28*SR]
mix[-int(.35*SR):]*=np.linspace(1,0,int(.35*SR))[:,None];mix=np.tanh(mix*1.15)/1.05;mix/=max(1,np.abs(mix).max()/.97)
sf.write(f'{D}/mix.wav',mix,SR,subtype='PCM_24');print('peak',np.abs(mix).max())
r=lambda x:20*np.log10(np.sqrt(np.mean(x**2))+1e-9)
bed=(mix-np.pad(B['vo'],((0,0),(0,0)))[:28*SR]*2.0)
for k,s in VO.items():
    n=len(sf.read(f'{D}/vo/{k}.wav')[0])*2;i=int(s*SR);print(k,'voice-bed dB %.1f'%(r(B['vo'][i:i+n]*2.0)-r(bed[i:i+n])),end='; ')
