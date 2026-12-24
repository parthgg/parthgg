"""20 s score: music-box 'Silent Night' (1818, public domain), fire, paper and bell sounds. All synthesised."""
import numpy as np, wave, os
H=os.path.dirname(os.path.abspath(__file__)); R=48000; D=20.0; N=int(R*D); rng=np.random.default_rng(3)
dry=np.zeros((N,2)); wet=np.zeros((N,2))
def add(b,s,t,g=1,pan=0):
    i=int(t*R); s=s[:max(0,N-i)]; b[i:i+len(s),0]+=s*g*np.sqrt((1-pan)/2); b[i:i+len(s),1]+=s*g*np.sqrt((1+pan)/2)
T=lambda d:np.arange(int(d*R))/R; f=lambda m:440*2**((m-69)/12)
def edge(s,a=.004,b=.05):
    s=s.copy(); n,m=int(a*R),int(b*R); s[:n]*=np.linspace(0,1,n); s[-m:]*=np.linspace(1,0,m); return s
def box(m,d=2.4): t=T(d); h=f(m); return edge(sum(a*np.sin(2*np.pi*h*k*t)*np.exp(-t*q) for k,a,q in[(1,1,2.3),(2,.18,4),(4.07,.16,9),(6.9,.05,16)]),.002)
def pad(m,d):
    t=T(d); h=f(m); s=sum(np.sin(2*np.pi*h*(1+c)*k*t+c*700+k)/k**2.2 for k in(1,2,3,4) for c in(-.0025,0,.003))/3; return s*np.minimum(1,t/.7)*np.minimum(1,(d-t)/.7)
def noise(d,lo,hi):
    n=int(d*R); X=np.fft.rfft(rng.standard_normal(n)); q=np.fft.rfftfreq(n,1/R); X[(q<lo)|(q>hi)]=0; s=np.fft.irfft(X,n); return s/np.abs(s).max()
# room: low fire rumble and crackle
r=noise(D,40,420)*(1+.4*np.sin(T(D)*2.1)); add(dry,r,0,.035)
for _ in range(120):
    d=rng.uniform(.004,.02); add(dry,noise(d,1200,9000)*np.exp(-np.linspace(0,6,int(d*R))),rng.uniform(.1,19.2),rng.uniform(.01,.07),rng.uniform(0,.8))
# paper and pencil over the list, whoosh of the move, twine and tag
for t0,d in((.35,.35),(2.6,.28)): add(dry,noise(d,1500,8000)*np.sin(np.pi*T(d)/d)**2*(.6+.4*np.sin(T(d)*190)),t0,.035,-.3)
sw=lambda d,lo,hi:noise(d,lo,hi)*np.sin(np.pi*T(d)/d)**2
add(wet,sw(2.4,150,1500),4.1,.055)
for t0 in(8.1,8.28,8.52,8.9): add(dry,sw(.2,700,5000),t0,.09)
for h,t0 in((74,9.45),(79,9.55),(86,9.65)): add(wet,box(h,2.5),t0,.11)
# opening: three hesitant, unresolved notes; the tune only starts once the tag says Emma
for t0,m in((.5,67),(1.25,69),(1.6,67),(2.35,64),(5.0,67),(5.75,69),(6.1,67),(6.85,63)): add(wet,box(m),t0,.13,-.1)
add(wet,pad(48,5),.2,.05); add(wet,pad(55,5),.2,.035); add(wet,pad(45,4.6),4.6,.05); add(wet,pad(51,4.4),4.8,.03)
B=.42; S=9.9 # one bar = 3 beats
mel=[(0,67,1.5),(1.5,69,.5),(2,67,1),(3,64,3),(6,67,1.5),(7.5,69,.5),(8,67,1),(9,64,3),(12,74,2),(14,74,1),(15,71,3),(18,72,2),(20,72,1),(21,67,3)]
for b,m,_ in mel: add(wet,box(m+12),S+b*B,.17,.1); add(wet,box(m),S+b*B,.10,-.15)
for bar,(root,ch) in enumerate([(48,(60,64,67)),(48,(60,64,67)),(48,(60,64,67)),(48,(60,64,67)),(43,(59,62,67)),(43,(59,62,65)),(48,(60,64,67))]):
    t0=S+bar*3*B; g=.035+.008*bar; L=3*B+.6 if bar<6 else D-t0
    for m in(root,root+7,*ch): add(wet,pad(m,L),t0,g,(m-60)/22)
    for i in range(6): add(wet,box((root+12,*ch,ch[1],ch[0])[i%6],1.4),t0+i*B/2,.035,.4 if i%2 else -.4)
for i in range(16): add(wet,box(84+[0,4,7,12][i%4]+12*(i//8%2),1),9.9+i*.17,.022,rng.uniform(-.7,.7)) # lights climbing the tree
for i,m in enumerate((79,84,88,91)): add(wet,box(m,3),12.6+i*.07,.07,-.3+.2*i) # star
for i,m in enumerate((60,64,67,72,76,84)): add(wet,box(m,2.4),18.0+i*.06,.09,-.4+.16*i)
def rev(x):
    n=int(2.4*R); e=np.exp(-np.arange(n)/R*2.6); o=np.zeros_like(x); L=N+n
    for c in(0,1): ir=rng.standard_normal(n)*e; ir/=np.sqrt((ir**2).sum()); o[:,c]=np.fft.irfft(np.fft.rfft(x[:,c],L)*np.fft.rfft(ir,L),L)[:N]
    return o
x=dry+wet+.42*rev(wet+.2*dry); x=np.tanh(x*1.9); x[-int(1.1*R):]*=np.linspace(1,0,int(1.1*R))[:,None]; x*=.84/np.abs(x).max()
w=wave.open(f'{H}/../build/real.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(R); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
