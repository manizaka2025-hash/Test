#!/usr/bin/env python3
"""Synthesize score + sound design, duck under the VO, master to -14 LUFS.  make_audio.py WORK_DIR OUT.wav"""
import sys, json, os, subprocess, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
WD, OUT = sys.argv[1:3]; SR = 48000; END = 50.07; N = int(END*SR); R = np.random.RandomState(1)
SHOTS = [30.12+.19*i for i in range(6)]
tt = lambda d: np.arange(int(d*SR))/SR
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], "band", fs=SR, output="sos"), x)
def lp(x, f, o=2): return sosfilt(butter(o, f, "low", fs=SR, output="sos"), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, "high", fs=SR, output="sos"), x)
nz = lambda d: R.normal(0, 1, int(d*SR))
B = {k: np.zeros((N+SR*4, 2)) for k in ("music", "fx", "send")}
def put(x, t, g=1., pan=0., bus="fx", send=.25):
    i = int(t*SR)
    if i < 0: x = x[-i:]; i = 0
    p = np.array([np.cos((pan+1)*np.pi/4), np.sin((pan+1)*np.pi/4)])*1.41; y = x[:, None]*p*g; B[bus][i:i+len(y)] += y[:len(B[bus])-i]; B["send"][i:i+len(y)] += y[:len(B["send"])-i]*send
def norm(x): return x/np.abs(x).max()
def boom(d=1.6, f=46): t = tt(d); return norm(np.sin(2*np.pi*(f*t+38*(1-np.exp(-t*26))/26*1.6))*np.exp(-t*3.2)+.25*lp(nz(d), 900)*np.exp(-t*45))
def thud(): t = tt(.35); return norm(np.sin(2*np.pi*(72*t+2.5*(1-np.exp(-t*40))))*np.exp(-t*16)+.7*bp(nz(.35), 300, 3500)*np.exp(-t*70))
def paper(d=.28): t = tt(d); e = np.interp(t, [0, .04, d], [0, 1, 0])**1.5; return norm(bp(nz(d), 1800, 9000)*e*(.5+.5*np.abs(lp(nz(d), 60)*9).clip(0, 1.5)))
def whoosh(d=.8, pk=.6, lo=200, hi=3500):
    t = tt(d); e = np.where(t < d*pk, (t/(d*pk))**2.5, np.exp(-(t-d*pk)*9)); y = np.zeros(len(t)); n = nz(d)
    for k in range(8): c = lo*(hi/lo)**(k/7); y += bp(n, c*.8, c*1.25)*np.exp(-((np.log(lo*(hi/lo)**np.clip(e, 0, 1))-np.log(c))**2)*2)
    return norm(y*e)
def riser(d): t = tt(d)/d; return norm((bp(nz(d), 400, 7000)*.5+np.sin(2*np.pi*np.cumsum(110+330*t**2)/SR)*.25)*t**3)
def shot():  # suppressed: air cough + bolt clack
    d = .3; t = tt(d); y = lp(nz(d), 2600)*np.exp(-t*38)+.9*np.sin(2*np.pi*95*t)*np.exp(-t*30); c = bp(nz(d), 2500, 7000)*np.exp(-np.abs(t-.045)*160)*.8; return norm(np.tanh((y+c)*1.6))
def tink(f): t = tt(.7); return norm(sum(a*np.sin(2*np.pi*f*m*t+i)*np.exp(-t*(7+4*i)) for i, (m, a) in enumerate(((1, 1), (1.52, .6), (2.41, .5), (3.3, .3)))))
def tick(hi=1): t = tt(.06); return norm(bp(nz(.06), 2200*hi, 5200*hi)*np.exp(-t*140)+.5*np.sin(2*np.pi*1900*hi*t)*np.exp(-t*120))
def note(m, d=3.): f = 440*2**((m-69)/12); t = tt(d); return sum(np.sin(2*np.pi*f*h*np.sqrt(1+.0004*h*h)*t)*np.exp(-t*(1.1+.55*h))/h**1.25 for h in range(1, 9))*np.minimum(1, t*300)
# ---- score: low drone, felt-piano motif, pulse
t = tt(END)
def pad(ms, a, b, g):
    d = b-a; x = tt(d); e = np.minimum(1, x/1.2)*np.minimum(1, (d-x)/1.2)
    for side in (-1, 1):
        y = sum(2*((x*440*2**((m-69)/12)*(1+side*.0022*(k+1)) + .3*k) % 1)-1 for m in ms for k in range(2)); y = lp(y, 420+160*np.sin(a), 4)*e; i = int(a*SR); B["music"][i:i+len(y), (side+1)//2] += y*g
P = [([38, 45, 50, 53], 0, 8.8), ([34, 41, 50, 53], 7.8, 13.6), ([31, 43, 46, 50], 12.6, 17.4), ([33, 45, 49, 52], 16.4, 22.2), ([38, 45, 50, 53], 21.2, 27.8), ([32, 44, 50, 53], 26.8, 31.4), ([38, 45, 50], 31.6, 35.9), ([34, 41, 46, 53], 34.9, 41.4), ([33, 45, 49, 52], 40.4, 46.6), ([38, 45, 50, 53], 45.6, END)]
for m, a, b in P: pad(m, a, b, .035)
seq = [62, 65, 69, 68, 65, 62, 61, 57]
b = .0; i = 0
while b < END-.4:
    q = 1.0 if (b < 13 or 31.4 < b < 35 or b > 45.6) else .5
    if not 29.4 < b < 31.7: put(note(seq[i % 8]+(0 if i % 16 < 8 else -12)), b, .085, pan=.35*np.sin(i), bus="music", send=.8)
    i += 1; b += q
for b in np.arange(13.1, 29.3, .5): put(boom(.4, 52)*np.exp(-tt(.4)*5), b, .3, bus="music", send=.05); put(tick(1.6), b+.25, .035, pan=.4, bus="music")
for b in np.arange(35.3, 45.5, .5): put(boom(.4, 52)*np.exp(-tt(.4)*5), b, .27, bus="music", send=.05); put(tick(1.6), b+.25, .035, pan=-.4, bus="music")
w = bp(nz(END), 250, 900)*(.6+.4*np.sin(t*.9))*.03; B["fx"][:N] += np.stack([w, np.roll(w, 900)], 1)*np.interp(t, [0, 7.5, 8.5, 16, 17, 21, 45, 46.5, END], [1, 1, .2, .2, .7, .6, .1, 1, 1])[:, None]
# ---- hits, moves, props (times match scenes.py)
for x, g in ((.25, .7), (8.2, .9), (12.95, .8), (20.42, .8), (27.5, .5), (31.8, .75), (35.0, .6), (38.95, .8), (40.9, .7), (45.0, .9)): put(boom(), x, g*.62)
for x in (7.0, 8.55, 9.1, 11.35, 13.35, 14.95, 17.95, 18.13, 18.31, 20.42, 22.15, 25.0, 26.05, 31.85, 33.55, 36.3, 37.4, 38.97, 40.0, 41.6, 42.95, 45.0): put(thud(), x+.03, .42, pan=.2*np.sin(x*9))
for x in (.22, 5.5, 8.3, 8.4, 9.1, 13.0, 13.1, 16.75, 17.1, 18.85, 22.1, 24.15, 25.08, 26.2, 27.5, 27.62, 28.95, 33.1, 35.3, 39.35, 40.5, 41.35): put(paper(), x, .2, pan=.5*np.sin(x*5))
for x, d in ((8.2, .9), (12.95, .8), (16.7, .9), (21.65, 1.0), (24.3, .6), (27.5, .8), (31.6, .7), (39.6, 1.), (40.8, .6), (45.85, .6), (49.8, 1.4)): put(whoosh(d), x-d*.6, .38, send=.4)
for x, d in ((8.15, 2.2), (30.1, 2.4), (21.4, 1.2)): put(riser(d), x-d, .13)
for i in range(4): put(tick(1.2 if i % 2 else 1.), 27.55+i*.45, .35, send=.5)
put(bp(nz(.5), 300, 1400)*np.exp(-np.abs(tt(.5)-.12)*14)*.35+.4*np.sin(2*np.pi*np.cumsum(260+60*np.sin(tt(.5)*25))/SR)*np.exp(-np.abs(tt(.5)-.2)*16)*.3, 28.9, .4)
for x in (28.9, 29.12, 29.6, 29.82): put(boom(.4, 50)*np.exp(-tt(.4)*7), x, .5)
for i, x in enumerate(SHOTS): put(shot(), x, .62, pan=.12*(-1)**i, send=.7); put(boom(.5, 58), x, .3)
for i in range(6):
    f = 2900+R.uniform(-500, 700)
    for k, dt in enumerate((0, .13, .21, .26)): put(tink(f*(1+.02*k)), 31.78+.09*i+dt*R.uniform(.9, 1.2), .13*.55**k, pan=R.uniform(-.7, .7), send=.6)
r = nz(.6); x = tt(.6); put(norm(hp(r, 1500)*np.repeat(R.rand(61), 480)[:len(x)]**2*np.minimum(1, x*30)*np.exp(-x*3)), 34.95, .5)
for i, x in enumerate(np.arange(47.1, 49.4, .6)): put(norm(bp(nz(.16), 500, 3800)*np.sin(np.pi*tt(.16)/.16)**2), x, .16*(1-i*.17), pan=-.2)   # steps in snow
# ---- mix
ir = nz(2.2)*np.exp(-tt(2.2)*2.8); ir2 = nz(2.2)*np.exp(-tt(2.2)*2.8)
rev = np.stack([fftconvolve(hp(B["send"][:, c], 180), k)[:len(B["send"])] for c, k in enumerate((ir, ir2))], 1)/np.sqrt((ir**2).sum())
vo, sr = sf.read(f"{WD}/vo.wav"); v = np.zeros(N+SR*4); v[:min(len(vo), N)] = vo[:N]
env = np.sqrt(np.maximum(lp(v**2, 5), 0)); duck = 1/(1+np.clip(np.abs(env)*9, 0, 1.4))
silence = np.interp(np.arange(len(v))/SR, [29.95, 30.08, 31.4, 31.75], [1, .25, .25, 1])          # hole in the score for the shots
mix = B["music"]*.85*(duck*silence)[:, None]+(B["fx"]+rev*.5)*(duck**.9)[:, None]+v[:, None]*1.5
mix = np.tanh(mix*.8)/.8; mix = mix[:N]; f = int(.012*SR); mix[:f] *= np.linspace(0, 1, f)[:, None]; mix[-f:] *= np.linspace(1, 0, f)[:, None]
sf.write(f"{WD}/mix.wav", mix/np.abs(mix).max()*.7, SR)
def master(g):   # static gain into a true-peak-safe limiter
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f"{WD}/mix.wav", "-af", f"acompressor=threshold=-20dB:ratio=2:attack=20:release=200,volume={g}dB,aresample=192000,alimiter=limit=0.84:level=0:attack=3:release=60,aresample=48000", "-c:a", "pcm_s24le", OUT], check=True)
    e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", OUT, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    s = e[e.rindex("Summary"):]; return float(s.split("I:")[1].split()[0]), float(s.split("Peak:")[1].split()[0])
g = 0.
for _ in range(4): I, pk = master(g); g += -14-I
I, pk = master(g); print("LUFS", I, "true peak", pk)
for n, x in (("vo", v[:, None]*[1.5, 1.5]), ("music", B["music"]*.85), ("sfx", B["fx"]+rev*.5)): sf.write(f"{WD}/stem_{n}.wav", np.clip(x[:N]*.6, -1, 1), SR, subtype="PCM_24")
b = lambda x: 20*np.log10(np.sqrt((x**2).mean())+1e-9); sp = env[:N] > .03
print("speech-active dB: vo %.1f, bed %.1f" % (b(v[:N][sp]*1.5), b((mix-v[:N, None]*1.5)[sp])))
