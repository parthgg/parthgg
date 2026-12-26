"""The Last Boat - 17-bar waltz in D, 90 bpm (bar = 2 s). Cuts: run @12s, boat @20s, return @26s."""
import mido,subprocess,wave,numpy as np
SF='/usr/share/sounds/sf2/FluidR3_GM.sf2';SR=44100;T=34.0;N=int(T*SR);rg=np.random.default_rng(5)
nm={'C':0,'C#':1,'D':2,'Eb':3,'E':4,'F':5,'F#':6,'G':7,'G#':8,'A':9,'Bb':10,'B':11}
def m(s):return nm[s[:-1]]+12*(int(s[-1])+1)
B=2/3
# melody: (note,beats) per bar. One motif (falling F#-E-D-A) stated, lifted, answered, brought home.
MEL=['F#5:2 E5:1','D5:2 A4:1','B4:1.5 D5:.5 E5:1','E5:3','F#5:2 A5:1','B5:1.5 A5:.5 E5:1',
 'F#5:1 B5:1 A5:1','G5:1.5 F#5:.5 D5:1','A5:2 F#5:1','E5:3',
 'B5:2 A5:1','A5:1.5 F#5:.5 D5:1','G5:1 F#5:1 E5:1',
 'F#5:2 E5:1','D5:2 A4:1','B4:1 C#5:1 E5:1','D5:3']
CH=[('D2','A3 D4 F#4 E4'),('B2','F#3 B3 D4 A3'),('G2','D3 B3 D4 F#4'),('A2','E3 A3 D4 E4'),('F#2','A3 D4 F#4 A3'),('G2','D3 B3 D4 E4'),
 ('B2','F#3 B3 D4 F#4'),('G2','D3 B3 D4 G4'),('D2','A3 D4 F#4 A4'),('A2','E3 A3 C#4 E4'),
 ('G2','D3 B3 D4 G4'),('F#2','A3 D4 F#4 A3'),('E2','B3 E4 G4 B3'),
 ('B2','F#3 B3 D4 A3'),('G2','D3 B3 D4 F#4'),('A2','E3 G3 C#4 E4'),('D2','A3 D4 F#4 A3')]
ST=['F#3 A3 D4','F#3 B3 D4','G3 B3 D4','E3 A3 D4','F#3 A3 D4','G3 B3 E4','F#3 B3 D4','G3 B3 D4','A3 D4 F#4','A3 C#4 E4','B3 D4 G4','A3 D4 F#4','G3 B3 E4','F#3 B3 D4','G3 B3 D4','G3 C#4 E4','F#3 A3 D4']
def mel(bars):
    for b in bars:
        t=b*2.
        for q in MEL[b].split():
            n,d=q.split(':');yield b,t,m(n),float(d)*B;t+=float(d)*B
def stem(name,prog,ev,cc=()):
    f=mido.MidiFile(ticks_per_beat=480);tr=mido.MidiTrack();f.tracks.append(tr);tr.append(mido.MetaMessage('set_tempo',tempo=500000));E=[(0,mido.Message('program_change',program=prog))]
    for t,c,v in cc:E.append((t,mido.Message('control_change',control=c,value=int(v))))
    for t,n,d,v in ev:E.append((max(0,t),mido.Message('note_on',note=n,velocity=int(np.clip(v,1,127)))));E.append((max(0,t)+d,mido.Message('note_off',note=n,velocity=0)))
    E.sort(key=lambda x:(x[0],x[1].type!='note_off'));p=0
    for t,x in E:k=round(t*960);tr.append(x.copy(time=k-p));p=k
    f.save(f'out/{name}.mid');subprocess.run(['fluidsynth','-ni','-q','-R','0','-C','0','-g','.6','-r',str(SR),'-F',f'out/{name}.wav',SF,f'out/{name}.mid'],check=True,stdout=subprocess.DEVNULL)
    w=wave.open(f'out/{name}.wav');a=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2)/32768.;o=np.zeros((N,2))
    for i in range(0,len(a),N):q=a[i:i+N];o[:len(q)]+=q     # tails wrap round the loop
    return o
def lp(x,fc,hp=0):
    F=np.fft.rfft(x,axis=0);q=np.fft.rfftfreq(len(x),1/SR)[:,None];F*=1/np.sqrt(1+(q/fc)**4)
    if hp:F*=(q/hp)**2/np.sqrt(1+(q/hp)**4)
    return np.fft.irfft(F,len(x),axis=0)
h=lambda s=.008:float(rg.normal(0,s))
# piano: soft left-hand waltz arpeggio + melody
ev=[]
for b,(bs,ns) in enumerate(CH):
    t=b*2.;q=[m(x) for x in ns.split()];lv=[30,30,31,29,33,33,36,37,39,36,40,38,34,31,29,28,26][b];ev.append((t+h(),m(bs),1.95,lv+6))
    if b==16:
        for i,x in enumerate(q[:3]):ev.append((t+.10*i+.05,x,2.2,lv))
        continue
    for i,x in zip((1,2,3,4,5),(q[0],q[1],q[2],q[3],q[1])):ev.append((t+i*B/2+h(),x,(2-i*B/2)*.96,lv-3+3*(i in(2,4))+rg.integers(-2,3)))
for b,t,n,d in mel([*range(0,6),*range(13,17)]):ev.append((t+h(.012)+.015,n,d*1.08,54+(b in(4,5))*6-(b>13)*5-(b==16)*4+rg.integers(-3,4)))
for b,t,n,d in mel([10,11,12]):ev.append((t+.02+h(),n-12,d*1.05,40))
pcc=[(b*2.+.02,64,0) for b in range(17)]+[(b*2.+.07,64,110) for b in range(17)]
piano=lp(stem('st_piano',0,ev,pcc),2600)
# flute (bansuri register) joins with her
fe=[];cc=[]
for b,t,n,d in mel(range(6,13)):
    if n>=m('A4'):n-=12 if b<10 else 0
    fe.append((t+.03+h(.012),n,d*.98,62+(b>=10)*4))
for i in range(int(14.5/.05)):
    t=12+i*.05;u=(t-12)/14;cc.append((t,11,60+45*np.sin(np.pi*min(1,u))**.8+6*np.sin(t*2.1)));cc.append((t,1,8+26*np.clip(((t%2)-.8)/1.0,0,1)))
flute=lp(stem('st_flute',73,fe,cc),3400,180)
# strings: held voices, slow swells
se=[];cc=[]
for b,c in enumerate(ST):
    for x in c.split():se.append((b*2.-.12 if b else 0,m(x),2.3,46))
dyn=[.10,.16,.24,.30,.40,.50,.58,.66,.76,.72,.95,.92,.74,.55,.40,.30,.16]
for i in range(int(T/.05)):t=i*.05;cc.append((t,11,20+90*np.interp(t,np.arange(17)*2+1,dyn)))
strings=lp(stem('st_str',49,se,cc),2300,130)
cel=stem('st_cello',42,[(b*2.+.02,m(n),1.98,44) for b,n in zip(range(6,16),['B2','G2','D3','A2','G2','F#2','E2','B2','G2','A2'])],[(0,11,70)]);cel=lp(cel,1200)
# music-box answer on the final bars, tiny
bx=lp(stem('st_box',10,[(b*2.+B*2+.02,m(n),1.2,30) for b,n in((3,'A5'),(14,'F#5'),(15,'G5'),(16,'A5'))]+[(32+B,m('F#5'),2,28),(32+2.4*B,m('D6'),2,26)]),5000)
def nz(x,db):return x/np.sqrt((x**2).mean())*10**(db/20)
piano=nz(piano,-20);flute=nz(flute,-27.5);strings=nz(strings,-28.5);cel=nz(cel,-33);bx=nz(bx,-41)
# ---- foley, quiet, under the music
import importlib.util,re
F=np.zeros((N,2))
def bp(n,lo,hi,s):
    f=np.fft.rfft(np.random.default_rng(s).normal(0,1,n));q=np.fft.rfftfreq(n,1/SR);f*=1/(1+(lo/np.maximum(q,1))**4)/(1+(q/hi)**4);x=np.fft.irfft(f,n);return x/np.abs(x).max()
def add(x,t,g,p=0):
    i=int(t*SR);x=x[:max(0,N-i)]*g;a=(p+1)*np.pi/4;F[i:i+len(x),0]+=x*np.cos(a);F[i:i+len(x),1]+=x*np.sin(a)
def paper(t,d,g,s):
    k=int(d*SR);x=bp(k,700,5000,s);r=np.random.default_rng(s);c=np.zeros(k)
    for _ in range(int(d*30)):i=r.integers(0,k);z=min(k-i,700);c[i:i+z]+=r.random()*np.exp(-np.arange(z)/160)
    add(x*(.25+.6*c)*np.sin(np.pi*np.arange(k)/k)**.6,t,g,.1)
A,R,E,Z=0,12.,20.,26.
for a in((2.9,.7,.05,1),(3.65,1.0,.06,2),(4.15,1.0,.06,3),(Z+3.0,1.0,.05,4),(Z+3.7,1.0,.055,5),(Z+4.4,.6,.04,6)):paper(*a)
for i in range(70):q=np.arange(2600)/SR;add(np.sin(2*np.pi*rg.uniform(600,1500)*q)*np.exp(-q*120),5.2+3.3*(i/70),.006,rg.uniform(-.7,.7))
k=int(14.2*SR);tt=np.arange(k)/SR;ed=np.interp(tt,[0,1,13.2,14.2],[0,1,1,0]);add(bp(k,110,600,11)*ed*(.7+.3*np.sin(tt*.8)),R,.030,-.2);add(bp(k,250,1200,12)*np.interp(tt,[0,5,9,13.4,14.2],[0,.4,1,1,0])*np.clip(np.sin(2*np.pi*.4*tt),0,1)**2,R,.040,.3)
dd=lambda t:2.42*(min(t,4.9)+((np.clip(t,4.9,6.5)-4.9)-(np.clip(t,4.9,6.5)-4.9)**2/3.2));lst=0
for i in range(int(6.5*200)):
    t=i/200;q=int(dd(t)/(2.42*.35)+.45)
    if q>lst and t<6.3:lst=q;z=np.arange(3800)/SR;add(bp(3800,150,1700,60+q)*np.exp(-z*70)+.5*np.sin(2*np.pi*85*z)*np.exp(-z*55),R+t,.050*(1-.45*t/6.4),-.25+.08*(-1)**q)
def honk(t,g,p,f):
    q=np.arange(int(.26*SR))/SR;ph=2*np.pi*np.cumsum(f*(1+.14*np.sin(np.pi*q/.26)))/SR;add(sum(np.sin(ph*j)/j**1.4 for j in range(1,6))*np.sin(np.pi*q/.26),t,g,p)
for a in((E+1.3,.012,-.2,410),(E+1.65,.010,.1,440),(E+2.7,.009,.2,425),(E+4.0,.005,.3,415)):honk(*a)
F=2.0*lp(F,5500)
# ---- hall
L=int(3.2*SR);q=np.arange(L)/SR
def rev(x,s):
    o=np.zeros_like(x)
    for c in(0,1):
        w=np.random.default_rng(s+c).normal(0,1,L)*np.exp(-q*2.1);w[:int(.022*SR)]=0;w=lp(w[:,None],3000)[:,0];w/=np.sqrt((w**2).sum());o[:,c]=np.fft.irfft(np.fft.rfft(x[:,c],N)*np.fft.rfft(w,N),N)
    return o
mus=piano+flute+strings+cel+bx;wet=rev(piano*.8+flute*1.3+strings+cel*.6+bx*1.5+F*.5,3);x=mus+.42*wet+F
x*=10**(-1.5/20)/np.abs(x).max()
open('out/stems.txt','w').write('\n'.join(f'{n} {20*np.log10(np.sqrt((s**2).mean())):.1f}' for n,s in(('piano',piano),('flute',flute),('str',strings),('foley',F),('mix',x))))
w=wave.open('out/score.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(x,-1,1)*32767).astype('<i2').tobytes());w.close()
