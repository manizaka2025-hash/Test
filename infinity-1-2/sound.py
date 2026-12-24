"""Synthesised score + SFX, locked to vo.json. usage: sound.py OUT_DIR -> music.wav sfx.wav (48k stereo)"""
import sys, json, os, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
O = sys.argv[1]; V = json.load(open(os.path.dirname(os.path.abspath(__file__))+"/vo.json")); T = [l["t0"] for l in V["lines"]]; E = [l["t1"] for l in V["lines"]]
sr = 48000; N = int(V["dur"]*sr); t = np.arange(N)/sr; g = np.random.default_rng(4)
bp = lambda x, a, b: sosfilt(butter(2, [a, b], 'band', fs=sr, output='sos'), x); lp = lambda x, a: sosfilt(butter(2, a, fs=sr, output='sos'), x)
sm = lambda a, b, x: (lambda u: u*u*(3-2*u))(np.clip((x-a)/(b-a), 0, 1))
f0 = lambda m: 440*2**((m-69)/12)
# --- pad: one slow chord per scene
ch = [(0, [38, 45, 57, 60, 64]), (T[4]-.4, [36, 43, 55, 60, 64]), (T[7]-.3, [41, 48, 57, 60, 67]), (T[9]-.3, [38, 45, 57, 65, 69]), (T[11]-.4, [34, 41, 53, 62, 65]), (T[13]-.4, [31, 43, 55, 58, 65]), (T[15]-.3, [36, 43, 58, 63, 67]), (T[17]-.4, [33, 45, 57, 60, 64]), (T[18]-.4, [38, 45, 57, 62, 66, 69])]
mu = np.zeros((N, 2))
for i, (a, ns) in enumerate(ch):
    b = ch[i+1][0] if i+1 < len(ch) else V["dur"]; i0, i1 = max(0, int((a-.8)*sr)), min(N, int((b+1.2)*sr)); q = t[i0:i1]; env = sm(a-.8, a+1.2, q)*(1-sm(b-.4, b+1.2, q))
    for n in ns:
        for c in (0, 1):
            for d in (-.06, .05): 
                ph = 2*np.pi*f0(n+d*(1 if c else -1.2))*q+g.uniform(0, 6); vib = .75+.25*np.sin(2*np.pi*(.11+.03*c)*q+n)
                mu[i0:i1, c] += env*vib*sum(np.sin(k*ph)/k**1.9 for k in (1, 2, 3, 4))*(.05 if n > 50 else .085)
# soft pulse arpeggio: DNA machinery ticking
beat = 60/92/2; k = 0
for i, (a, ns) in enumerate(ch):
    b = ch[i+1][0] if i+1 < len(ch) else V["dur"]-2.5
    for s in np.arange(np.ceil(max(a, T[2])/beat)*beat, b, beat):
        n = ns[2+k % (len(ns)-2)]+12; j = int(s*sr); L = min(int(.5*sr), N-j); q = np.arange(L)/sr; x = np.sin(2*np.pi*f0(n)*q)*np.exp(-q*9)*.05*(1+.5*(k % 4 == 0)); p = .5+.35*np.sin(k*1.7)
        mu[j:j+L, 0] += x*(1-p); mu[j:j+L, 1] += x*p; k += 1
fx = np.zeros((N, 2))
def add(at, x, vol=1., pan=.5):
    j = int(at*sr); 
    if j < 0: x = x[-j:]; j = 0
    x = x[:max(0, N-j)]; fx[j:j+len(x), 0] += x*vol*np.sqrt(1-pan); fx[j:j+len(x), 1] += x*vol*np.sqrt(pan)
Q = lambda d: np.arange(int(d*sr))/sr
def blip(n, d=.35): q = Q(d); return (np.sin(2*np.pi*f0(n)*q)+.4*np.sin(4.02*np.pi*f0(n)*q))*np.exp(-q*14)*np.minimum(1, q/.002)
def bubble(f, d=.12): q = Q(d); return np.sin(2*np.pi*np.cumsum(f*(1+q/d*1.1))/sr)*np.exp(-q*28)*np.minimum(1, q/.003)
def whoosh(d, lo=200, hi=2600): q = Q(d); n = g.normal(0, 1, len(q)); e = np.sin(np.pi*(q/d)**1.4)**2; w = (q/d)**1.5; return (bp(n, lo, lo*3)*(1-w)+bp(n, hi*.5, hi)*w)*e
def boom(d=1.6): q = Q(d); return np.sin(2*np.pi*np.cumsum(38+70*np.exp(-q*16))/sr)*np.exp(-q*2.8)
def snap(): q = Q(.25); return bp(g.normal(0, 1, len(q)), 900, 5000)*np.exp(-q*38)*1.5+np.sin(2*np.pi*170*q)*np.exp(-q*24)
for a, n in ((.15, 62), (T[1]-.35, 69)): add(a+.1, boom(1.2), .3); add(a+.1, blip(n+12, .8), .13)
add(T[1]-.7, whoosh(1.5), .16); add(T[2]-.1, whoosh(1.8, 150, 1500), .14)
add(T[3]+.1, boom(2), .5); [add(T[3]+.1+i*.07, blip([62, 65, 69, 72, 74, 77, 81][i], .5), .07, .3+.06*i) for i in range(7)]
add(T[4]-.5, whoosh(2., 120, 900), .25, .4)
for i, c in enumerate((E[4]-.85, E[5]-1.15, E[6]-1.45)): add(c, snap(), .42); add(c, boom(1.), .38); add(c+.05, blip(74+[0, 5, 9][i], .9), .12); add(c+.65, whoosh(.7), .1)
add(T[7]-.1, whoosh(1.8), .2, .6); pent = [62, 65, 67, 69, 72, 74, 77, 79, 81, 84]
for lv in range(2, 7):
    for i in range(1, 2**lv, 2): add(T[7]+.9+(lv-2)*.75+.35*i/2**lv, blip(pent[(i//2+lv) % 10]+(12 if lv > 4 else 0), .2), .09/lv**.8, i/2**lv)
# the dive: shepard-like riser + whoosh per decade
a, b = T[9]-.3, T[11]-.2; q = Q(b-a); u = q/(b-a); sh = sum(np.sin(2*np.pi*np.cumsum(55*2**((o+u*5) % 7))/sr)*np.sin(np.pi*((o+u*5) % 7)/7)**2 for o in range(7)); add(a, sh*np.sin(np.pi*np.clip(u, 0, 1)**.8)**.7, .05)
for at in (T[9]+.6, T[9]+1.3, T[9]+2.3, T[9]+2.95, T[9]+3.35, T[9]+3.8, T[10]+1.5, T[10]+2.8): add(at-.3, whoosh(.75, 250, 3500), .2, g.uniform(.3, .7))
add(E[9]-.45, boom(2), .5)
add(T[11]-.6, whoosh(1.4, 90, 700), .3); add(T[11]+.4, boom(), .3)
from scipy.interpolate import PchipInterpolator as P                # bead pops: same emission curve as scene.py
kx, ky = zip(*[(E[11]-2.0, 0), (E[11], 5), (T[12]+1, 7.6), (T[13], 21), (T[13]+1.2, 25)]); tt = np.linspace(kx[0], T[13]-.1, 4000); nn = P(kx, ky)(tt)
for k in range(0, int(nn[-1])+1): at = tt[np.searchsorted(nn, k+.15)]; add(at, bubble(330*2**(int(("1141421356237309504880168872")[k % 28])/12)), .22, .5+.12*np.sin(k)); add(at, snap(), .035)
for i in range(5): add(T[13]+1.0+i*.3, bubble(300+60*i), .16, .25); add(T[14]+1.75+i*.5, snap(), .1, .6); add(T[14]+1.8+i*.5, blip(pent[i]+12, .3), .07, .65); add(T[15]-.75+i*.28, blip(74+[0, 3, 7, 10, 14][i], .6), .1, .4+.06*i)
for c in range(7): add(T[15]+.55+c*.12, bubble(420+40*c), .13, .3+.06*c)
add(T[16]-1.2, whoosh(1.4, 150, 2000), .2); add(T[16]+.25, boom(2.4), .6); [add(T[16]+.3, blip(n, 1.6), .06) for n in (67, 70, 74, 79)]
add(T[17]-.6, whoosh(1.6, 120, 1200), .24)
for i in range(7): add(T[17]+.15+i*.28, blip(69+[0, 2, 3, 5, 7, 8, 10][i], .4), .1/(1+.35*i), .55+.03*i)
add(T[18]-.8, whoosh(1.8, 200, 3000), .28); add(T[18]+.8, boom(2), .4)
add(T[19]+.55, blip(74, 1.2), .14, .3); add(T[19]+1.15, blip(81, 1.4), .14, .7); add(T[19]+1.2, boom(2.6), .5); [add(T[19]+1.25+i*.09, blip(n, 1.8), .06, .3+.08*i) for i, n in enumerate((74, 78, 81, 86, 90))]
for s in g.uniform(0, V["dur"], 90): add(s, bubble(g.uniform(180, 700)), g.uniform(.008, .025), g.random())  # cytoplasm
q = Q(2.6); ir = np.stack([lp(g.normal(0, 1, len(q)), 5200)*np.exp(-q*2.6) for _ in 'LR'], 1); ir /= np.sqrt((ir**2).sum(0))
rev = lambda x, w: x+w*np.stack([fftconvolve(x[:, c], ir[:, c])[:N] for c in (0, 1)], 1)
mu, fx = rev(mu, .5), rev(fx, .35); fade = (sm(0, .5, t)*(1-sm(V["dur"]-1.4, V["dur"]-.02, t)))[:, None]
for n, x, pk in (("music", mu, .5), ("sfx", fx, .7)): x = x*fade; sf.write(f"{O}/{n}.wav", x/np.abs(x).max()*pk, sr, subtype="PCM_24")
