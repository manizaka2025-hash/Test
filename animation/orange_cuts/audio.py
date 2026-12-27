"""Procedural ASMR sound design, driven by the real cut times and simulated impacts. -> sfx.wav (48k stereo)"""
import numpy as np, sys, os
from scipy.signal import butter, sosfilt
from scipy.io import wavfile
import timeline as T
SR = 48000; rng = np.random.default_rng(7); L = int(T.TOTAL/T.FPS*SR); mix = np.zeros((L+SR*3, 2))
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, min(hi, 23000)], 'band', fs=SR, output='sos'), x)
def add(x, t, g=1., pan=0.):
    i = int(t*SR); a = max(0, -i); x = x[a:]; i = max(i, 0); a = (pan+1)*np.pi/4; x = x[:len(mix)-i]
    mix[i:i+len(x)] += (x*g)[:, None]*[np.cos(a)*1.414, np.sin(a)*1.414]
tt = lambda d: np.arange(int(d*SR))/SR
nz = lambda d: rng.normal(size=int(d*SR))
def thunk(p=1.):
    t = tt(.22); f = 75+95*np.exp(-t*60); b = np.sin(2*np.pi*np.cumsum(f*p)/SR)*np.exp(-t*24)
    w = sum(np.sin(2*np.pi*k*p*t+i)*np.exp(-t*(70+20*i))*.3 for i, k in enumerate((410, 730, 1190)))
    return b*.8+w+bp(nz(.22), 1800, 7000)*np.exp(-t*260)*.8
def squish(d=.16, p=1.):
    t = tt(d); g = np.repeat(rng.random(len(t)//180+1)**2.5, 180)[:len(t)]; g = np.convolve(g, np.ones(60)/60, 'same')
    e = np.minimum(t/.006, 1)*np.exp(-t*4.2/d)
    return (bp(nz(d), 500*p, 2600*p)*1.6*g + bp(nz(d), 3000*p, 9000)*.8*g**2 + bp(nz(d), 180, 500)*.6)*e
def shing(d=.35):
    t = tt(d); return sum(np.sin(2*np.pi*f*t+rng.random()*6)*np.exp(-t*(9+i*3)) for i, f in enumerate((3120, 4730, 6890, 9350)))*.12*np.minimum(t/.004, 1)
def whoosh(d, up=True, lo=300, hi=3500):
    n = nz(d); u = np.linspace(0, 1, len(n)); u = u if up else 1-u; o = np.zeros(len(n)); K = 10
    for k in range(K):
        c = lo*(hi/lo)**(k/(K-1)); o += bp(n, c*.8, c*1.25)*np.exp(-((u*(K-1)-k)/1.1)**2)
    return o*np.sin(np.pi*np.linspace(0, 1, len(n))**(1.4 if up else .7))**1.2
TH = [thunk(p*(.72 if T.MELON else 1)) for p in np.linspace(.92, 1.25, 12)]; SQ = [squish(.16, p) for p in np.linspace(.9, 1.3, 16)]
def crack(d=.28):      # rind splitting: burst of sharp clicks that thins out
    x = np.zeros(int(d*SR)); k = (rng.random(70)**2.2*(len(x)-400)).astype(int); x[k] = rng.normal(size=70); return bp(x, 700, 7500)*9*np.exp(-tt(d)*7)
def tick(size):      # wet cube landing: smaller = higher + shorter
    d = .012+.05*size; t = tt(d*2); f = 260/(size+.12)*rng.uniform(.8, 1.25)
    return (np.sin(2*np.pi*f*t*(1-.3*t/d))*.7+bp(nz(d*2), 900, 6000)*.7)*np.exp(-t/d*4)
for st in T.STAGES:
    T.load(st); s0 = st['start']/T.FPS; ct = s0+st['vt']/T.FPS; n = len(ct); N = st['N']
    add(whoosh(.34, False), ct[0]-.36, .5, .3); add(shing(), ct[0]-.30, .35, .3)
    for i, c in enumerate(ct):
        u = i/max(n-1, 1); dt = ct[min(i+1, n-1)]-c if i < n-1 else 1; g = np.clip(.45+dt*1.6, .42, 1.)
        add(TH[int(u*11)], c, .85*g, rng.uniform(-.15, .15)); add(SQ[rng.integers(4)+int(u*11)], c-.035, 1.1*g, rng.uniform(-.3, .3))
    add(whoosh(.3, True), ct[-1]+.08, .35, .4)
    m0 = s0+st['rel']/T.FPS; rw = s0+st['rew']/T.FPS; end = s0+st['len']/T.FPS; A = int(m0*SR)
    if T.MELON or T.PINE:
        for c in ct[:3]: add(crack(), c-.02, .8)
        add(crack(.4), m0+.02, .8)
    if N <= 4:
        for k in range(N): add(thunk(.8), m0+.30+.045*k, .55, (-.4, .4)[k % 2]); add(squish(.3, .7), m0+.02+.03*k, .7, (-.4, .4)[k % 2])
    elif N >= T.DUST:              # sand pour
        t = tt(2.2); e = np.minimum(t/.12, 1)*np.exp(-np.maximum(t-.35, 0)*2.6); add(bp(nz(2.2), 1800, 11000)*e*(1+.35*np.convolve(rng.normal(size=len(t)), np.ones(900)/30, 'same')), m0, .55); add(bp(nz(2.2), 160, 700)*e, m0, .5)
        for _ in range(1500): add(tick(.03*rng.uniform(.5, 2)), m0+abs(rng.normal(.55, .35)), .10*rng.uniform(.4, 1.3), rng.uniform(-.8, .8))
        add(squish(.6, .7), m0, .6); add(thunk(.7), m0+.28, .8)
    else:
        P = st['sim'][:, :, :3]; vz = np.diff(P[:, :, 2], axis=0); F = np.argmin(vz, axis=0); B = np.arange(N); ok = vz[F, B] < -.02; F, B = F[ok], B[ok]   # landing = end of each piece's fastest fall
        hit = (vz[1:]-vz[:-1] > .035) & (vz[:-1] < -.03); f2, b2 = np.nonzero(hit); F, B = np.r_[F, f2], np.r_[B, b2]      # plus later bounces/tumbles
        print(N, "impacts", len(F)); cap = 1500
        if len(F) > cap: k = rng.choice(len(F), cap, replace=False); F, B = F[k], B[k]
        size = (2.2/N)**(1/3); g = .55/np.sqrt(max(len(F), 60)/60)
        for f, b in zip(F, B): add(tick(size*rng.uniform(.7, 1.3)), m0+(f+1+rng.random())/T.FPS, g*rng.uniform(.4, 1.3), np.clip(P[f, b, 0]/3, -.8, .8))
        add(squish(.6, .7), m0, .8); add(thunk(.7), m0+.28, .8); d = 1.0      # slump of the whole pile
        t = tt(1.4); add(bp(nz(1.4), 250, 1800+N/4)*np.minimum(t/.15, 1)*np.exp(-t*3.2), m0+.05, .30)
    a = int(m0*SR); seg = mix[a:int(rw*SR)][::-1].copy(); m = int((end-rw-.12)*SR)       # reverse-tape rewind
    ix = np.linspace(0, len(seg)-1, m).astype(int); i0 = int(rw*SR); mix[i0:i0+m] += seg[ix]*.45*np.linspace(.4, 1, m)[:, None]
    add(whoosh(end-rw, True, 250, 5000), rw, .9); add(thunk(1.1), end-.09, .35)
room = sosfilt(butter(2, 220, 'low', fs=SR, output='sos'), rng.normal(size=(L, 2)), axis=0)*.02
x = mix[:L]
for d, g in ((.013, .16), (.021, .12), (.034, .08), (.055, .05)): k = int(d*SR); y = np.zeros_like(x); y[k:] = x[:-k][:, ::-1]*g; x = x+y
x = x+room; x = np.tanh(x/np.percentile(np.abs(x), 99.9)*1.1)*.84
assert np.isfinite(x).all(); wavfile.write(sys.argv[1], SR, (x*32767).astype('i2')); print("peak", abs(x).max(), "len", len(x)/SR)
