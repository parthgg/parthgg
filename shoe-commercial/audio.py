"""Fully synthesised 20 s soundtrack + sound design, 120 bpm (cuts land on beats)."""
import numpy as np, sys
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
SR = 48000; T = 20.0; n = int(SR*T); rng = np.random.default_rng(3); BEAT = .5
mix = np.zeros((n, 2)); duck = np.ones(n); wet = np.zeros((n, 2))
def filt(x, f, k='low', o=2): return sosfilt(butter(o, np.array(f)/(SR/2), k, output='sos'), x, axis=0)
def put(x, t, g=1., pan=0., rev=0.):
    i = int(t*SR)
    if i < 0: x = x[-i:]; i = 0
    x = x[:max(0, n-i)]
    if not len(x): return
    s = np.stack([x*np.sqrt((1-pan)/2), x*np.sqrt((1+pan)/2)], 1)*1.414 if x.ndim == 1 else x
    mix[i:i+len(s)] += s*g; wet[i:i+len(s)] += s*g*rev
def tt(d): return np.arange(int(d*SR))/SR
def kick():
    t = tt(.42); f = 47+105*np.exp(-t*34); return np.tanh(np.sin(2*np.pi*np.cumsum(f)/SR)*1.6)*np.exp(-t*8.5)+.25*rng.normal(size=len(t))*np.exp(-t*420)
def clap():
    t = tt(.3); e = sum(np.exp(-np.clip(t-d, 0, None)*(160 if d < .02 else 22))*(t >= d) for d in (0, .010, .021)); return filt(rng.normal(size=len(t))*e, [900, 6500], 'band')*.55
def hat(d=.05): t = tt(.2); return filt(rng.normal(size=len(t)), 7500, 'high')*np.exp(-t/d*1.6)
def saw(f, t, ph=0): return 2*((f*t+ph) % 1)-1
def pad(chord, d, cut):
    t = tt(d); o = np.zeros((len(t), 2))
    for f in chord:
        for k, det in enumerate((-.007, -.003, .002, .006)):
            o[:, k % 2] += saw(f*(1+det), t, rng.random())
    e = np.clip(t/.05, 0, 1)*np.clip((d-t)/.12, 0, 1); return filt(o*e[:, None], cut)/len(chord)
def pluck(f, d=.42):
    t = tt(d); c = 2.2*np.exp(-t*13); return np.sin(2*np.pi*f*t+c*np.sin(2*np.pi*f*2*t))*np.exp(-t*8.5)*np.clip(t/.003, 0, 1)
def whoosh(d, up=True, lo=300, hi=5200):
    t = tt(d); x = rng.normal(size=len(t)); p = t/d; p = p if up else 1-p; o = np.zeros_like(x); B = 2048
    for i in range(0, len(t), B//2):
        s = x[i:i+B]
        if len(s) < 64: break
        c = lo*(hi/lo)**p[i]; w = np.hanning(len(s)); X = np.fft.rfft(s); fr = np.fft.rfftfreq(len(s), 1/SR); o[i:i+B] += np.fft.irfft(X*np.exp(-(np.log((fr+1)/c)/.55)**2), len(s))*w
    return o/np.abs(o).max()*np.sin(np.pi*np.clip(p, 0, 1)**(1.7))**1.3
def step(kind):
    t = tt(.3)
    if kind == 'wood': return np.sin(2*np.pi*92*t)*np.exp(-t*30)+.5*np.sin(2*np.pi*214*t)*np.exp(-t*48)+.35*filt(rng.normal(size=len(t)), 2600)*np.exp(-t*85)
    if kind == 'road': return .8*filt(rng.normal(size=len(t)), [180, 3600], 'band')*np.exp(-t*48)*2+.6*np.sin(2*np.pi*78*t)*np.exp(-t*34)
    return filt(rng.normal(size=len(t)), 950)*np.exp(-t*15)*np.clip(t/.012, 0, 1)*2.2+.7*np.sin(2*np.pi*56*t)*np.exp(-t*16)
# ---- structure (seconds): room 0-3, macro 3-5, step 5-6.5, street 6.5-8.5, leap 8.5-10, land 10-12, run 12-14.5, hero 14.5-17.5, end 17.5-20
A = lambda m: 440*2**((m-69)/12)
prog = [[57, 60, 64, 67], [53, 57, 60, 64], [60, 64, 67, 71], [55, 59, 62, 69]]      # Am7 Fmaj7 Cmaj7 G(add)
K = kick()
def on(t): return not (8.5 <= t < 10.0) and t < 17.5
for i in range(40):
    t = i*BEAT
    if on(t) and (t >= 3.0 or i % 2 == 0):
        put(K, t, .80 if t >= 5 else .55); a = int(t*SR); d = tt(.34); duck[a:a+len(d)] = np.minimum(duck[a:a+len(d)], 1-.62*np.exp(-d*11))
    if on(t) and t >= 5.0 and i % 2 == 1: put(clap(), t, .50, rev=.25)
    if on(t) and t >= 3.0:
        for q, g in ((.25, .20), (.125, .07), (.375, .10)): put(hat(.05 if q == .25 else .025), t+q+(.012 if q != .25 else 0), g, .25)
mus = np.zeros((n, 2))
def pm(x, t, g):
    i = int(t*SR); x = x if x.ndim == 2 else np.stack([x, x], 1); x = x[:n-i]; mus[i:i+len(x)] += x*g
for b in range(10):
    t = b*2.0; ch = prog[b % 4]
    if t >= 18: ch = prog[0]
    cut = 700 if t < 2 else 1100 if t < 5 else 2300 if t < 8 else 1500 if t < 10 else 3400 if t < 16 else 1400
    pm(pad([A(m) for m in ch]+[A(ch[0]+12)], 2.05, cut), t, .34)
    if 4 <= t < 8.0 or 10 <= t < 17:                                     # rolling bass
        for q in range(8):
            if q in (0, 2, 3, 5, 6, 7):
                d = tt(.23); f = A(ch[0]-24 if q != 6 else ch[0]-12); w = filt(np.tanh(1.8*np.sin(2*np.pi*f*d)+.5*saw(f, d)), 520)*np.exp(-d*5)*np.clip(d/.004, 0, 1)*np.clip((.23-d)/.02, 0, 1); pm(w, t+q*.25, .46)
mix += mus*duck[:, None]; wet += mus*.12
arp = [0, 2, 1, 3, 2, 1, 3, 2]
for i in range(80):
    t = i*.25
    if 3 <= t < 8.5 or 10 <= t < 17.5:
        ch = prog[int(t//2) % 4]; put(pluck(A(ch[arp[i % 8]]+(24 if i % 8 in (3, 6) else 12))), t, .15 if t < 10 else .19, .5*np.sin(i*1.7), .55)
# ---- sound design locked to picture
f24 = 1/24
put(step('wood'), 5+9*f24, .9, rev=.12)
for p in (0, .5):                                                         # contact = integer gait phase
    for k in range(4):
        t = (k-.80-p)*21*f24
        if 0 <= t < 2: put(step('road'), 6.5+t, .55, .2 if p else -.2, .05)
        t = (k-.72-p)*30*f24
        if 0 <= t < 2.5: put(step('cloud'), 12+t, .62, .2 if p else -.2, .35)
for t, d, g in ((2.55, .55, .30), (4.6, .45, .28), (6.0, .6, .42), (8.05, .55, .45), (11.7, .4, .28), (14.1, .5, .28)): put(whoosh(d), t, g, rev=.2)
r = tt(1.5); put(filt(rng.normal(size=len(r)), [500, 9000], 'band')*(r/1.5)**2.4, 8.5, .20, rev=.3)              # riser under the leap
f = 180*2**(r/1.5*2); put(np.sin(2*np.pi*np.cumsum(f)/SR)*(r/1.5)**2*.5, 8.5, .20, rev=.4)
b = tt(2.2); boom = np.sin(2*np.pi*np.cumsum(34+46*np.exp(-b*9))/SR)*np.exp(-b*2.1)
IMP = 10+15*f24; put(boom, IMP, .75); put(step('cloud'), IMP, .9, rev=.7); put(whoosh(1.0, False, 250, 3800), IMP-.05, .34, rev=.5)
put(whoosh(.9), 16.75, .42, rev=.4); put(boom, 17.5, .85, rev=.1)
for m, d in ((69, 0), (76, .06), (81, .12), (88, .2)): put(pluck(A(m), 2.2)*1., 17.5+d, .22, rev=1.)
# airy wind once we're above the clouds
w = filt(rng.normal(size=(n, 2)), [250, 1400], 'band'); tx = np.arange(n)/SR; w *= (np.interp(tx, [0, 8.5, 9.6, 14, 17, 18.5, 20], [0, 0, .05, .035, .03, .012, 0])*(1+.4*np.sin(tx*1.9)))[:, None]; mix += w
# reverb, glue, fades
L = int(2.4*SR); ir = rng.normal(size=(L, 2))*np.exp(-np.arange(L)/SR*2.9)[:, None]; ir = filt(filt(ir, 5200), 260, 'high'); ir /= np.sqrt((ir**2).sum(0))
mix += np.stack([fftconvolve(wet[:, c], ir[:, c])[:n] for c in (0, 1)], 1)*.75
mix = filt(mix, 28, 'high'); mix = np.tanh(mix/np.percentile(np.abs(mix), 99.7)*1.15)*.9
fd = np.interp(tx, [0, .03, 19.0, 20], [0, 1, 1, 0]); mix *= fd[:, None]
wavfile.write(sys.argv[1], SR, (mix*32767*.92).astype('int16'))
