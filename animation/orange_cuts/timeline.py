"""Single source of truth for timing: used by the sim, the renderer, the overlay and the audio."""
import numpy as np, os
W = os.environ.get("ORANGE_WORK", "work")
FPS = 30
from cut_orange import R, MELON, PINE
X0 = -.45 if PINE else 0.            # shift so body + crown sit centred
DUST = 1000000                         # from here on: sand solver + point cloud
RZ = float(R[2]); RX = float(R[0])
#    N      len  first cut, last cut, release, rewind start, gap
S = [(2,     138, 34,  34,  37,  118, .02),
     (4,     147, 26,  56,  60,  127, .02),
     (50,    180, 20,  88,  98,  160, .040),
     (500,   195, 18,  98,  110, 174, .014),
     (1000,  195, 16,  98,  110, 174, .012),
     (10000, 285, 18,  146, 162, 262, .0062)]
if MELON:
    S = [(2, 138, 34, 34, 37, 118, .02), (4, 147, 26, 56, 60, 127, .02), (100, 175, 18, 86, 96, 156, .034),
         (1000, 190, 16, 96, 107, 170, .013), (10000, 205, 16, 104, 116, 184, .0065), (50000, 285, 16, 152, 166, 262, .0042)]
if PINE:
    S = [(2, 135, 34, 34, 37, 116, .02), (4, 145, 26, 56, 60, 126, .02), (100, 175, 18, 88, 98, 156, .032),
         (10000, 190, 16, 98, 108, 170, .0062), (1000000, 200, 16, 104, 114, 179, 0.), (10000000, 295, 16, 156, 170, 270, 0.)]
KEYS = "N len c0 c1 rel rew gap".split()
STAGES = []; _t = 0
for s in S:
    d = dict(zip(KEYS, s)); d['start'] = _t; _t += d['len']; STAGES.append(d)
TOTAL = _t
sm = lambda x: (lambda c: c*c*(3-2*c))(np.clip(x, 0, 1))
PASSGAP = 7

def simframes(st):      # 50k bodies: Bullet needs >10 GB beyond ~62 frames, and the pile has settled by then
    fr = st['rew']-st['rel']+2; return min(fr, 62) if st['N'] >= 50000 else fr

def load(st):
    if 'cuts' in st: return st
    dust = st['N'] >= DUST
    if dust: z = np.load(f"{W}/d{st['N']}.npz"); st.update({k: z[k] for k in ('px', 'py', 'pz', 'cnt', 's', 'lo')}); z = np.load(f"{W}/s1.npz"); st.update({k: z[k] for k in z.files if k not in ('px', 'py', 'pz')})
    else: z = np.load(f"{W}/s{st['N']}.npz"); st.update({k: z[k] for k in z.files})
    P = [(0, d) for d in st['px']] + [(1, d) for d in st['py']] + [(2, d) for d in st['pz'][::-1]]
    n = len(P); span = st['c1']-st['c0']; ax = np.array([a for a, _ in P])
    breaks = np.concatenate([[0], np.cumsum(ax[1:] != ax[:-1])])
    free = span - PASSGAP*(breaks[-1] if n > 4 else 0)
    u = (np.arange(n)/max(n-1, 1))**.78
    st['ct'] = st['c0'] + free*u + (PASSGAP*breaks if n > 4 else 0)
    keep = np.unique(np.r_[np.arange(0, n, max(1, int(np.ceil(n/(span/1.7))))), np.flatnonzero(np.r_[True, ax[1:] != ax[:-1]]), n-1]) if n > 140 else np.arange(n)
    st['vt'] = st['ct'][keep]; st['vc'] = [P[i] for i in keep]        # the strokes you can see/hear (max ~1 per 1.7 frames)
    st['cuts'] = P; st['cax'] = ax; st['cpos'] = np.array([d for _, d in P])
    st['sim'] = None
    f = f"{W}/sim{st['N']}.bin"
    need = simframes(st)*st['N']*28
    if os.path.exists(f) and os.path.getsize(f) == need: st['sim'] = np.fromfile(f, 'f4').reshape(-1, st['N'], 7)
    return st

def offsets(st, t, scale=1.):
    """cells spread apart by one gap per finished cut"""
    out = np.zeros((st['N'], 3))
    for a, key in enumerate(['px', 'py', 'pz']):
        m = st['cax'] == a
        if not m.any(): continue
        o = np.argsort(st['cpos'][m]); w = sm((t - st['ct'][m][o])/4.)*st['gap']
        c = np.concatenate([[0], np.cumsum(w)]); v = c[st['idx'][:, a]]
        out[:, a] = v - (0 if a == 2 else c[-1]/2)
    return out*scale

def n_pieces(st, t):
    if 'cnt' in st: k = int((st['ct'] <= t).sum()); return int(st['cnt'][k]), k
    g = np.zeros(st['N'], dtype=np.int64)
    for a in range(3):
        m = st['cax'] == a; o = np.argsort(st['cpos'][m]); made = (st['ct'][m][o] <= t).astype(int)
        g = g*128 + np.concatenate([[0], np.cumsum(made)])[st['idx'][:, a]]
    return len(np.unique(g)), int((st['ct'] <= t).sum())

def qmul(a, b):
    w, x, y, z = np.moveaxis(a, -1, 0); W_, X, Y, Z = np.moveaxis(b, -1, 0)
    return np.stack([w*W_-x*X-y*Y-z*Z, w*X+x*W_+y*Z-z*Y, w*Y-x*Z+y*W_+z*X, w*Z+x*Y-y*X+z*W_], -1)
def qrot(q, v):
    u = q[..., 1:]; t = 2*np.cross(u, v); return v + q[..., :1]*t + np.cross(u, t)
def arc(a, b, k):
    a = a/np.linalg.norm(a); b = b/np.linalg.norm(b); x = np.cross(a, b); s = np.linalg.norm(x)
    th = np.arctan2(s, a@b)*k; return np.concatenate([[np.cos(th/2)], np.sin(th/2)*x/s])

def spring(t):       # 0 -> 1, damped wobble; t in frames after release
    t = max(t, 0)/FPS; return 1 - np.exp(-4.2*t)*(np.cos(8*t)+.52*np.sin(8*t))

def opened(st, k):
    """hand-animated fall-open for halves / quarters"""
    q, p = [], []; k_ = k
    for i, c in enumerate(st['cen']):
        sg = np.sign(c)
        if PINE:                      # split lengthways: halves/quarters roll their long faces up to camera
            sy = 1 if st['idx'][i][1] else -1; sx = 0 if st['N'] == 2 else (1 if st['idx'][i][0] else -1)
            a = np.array([0, -sy, 0]); b = np.array([0, -.42, .91]) if sy > 0 else np.array([0, -.30, .95]); d = np.array([sx*.30, sy*.84, 0]); sg = np.array([sx, sy, 0])
        elif st['N'] == 2: a = np.array([-sg[0], 0, 0]); b = np.array([-sg[0]*.22, -.66, .72]); d = np.array([sg[0]*(1.10 if MELON else 1.04), 0, 0])
        elif PINE: k_ = k
        else: a = np.array([-sg[0], -sg[1], 0]); b = np.array([-sg[0]*.10, -.42-.1*sg[1], .85]); d = np.array([sg[0]*(1.16 if MELON else .98), sg[1]*.80, 0])
        qi = arc(a, b, k_); v = st['v'][np.isin(st['pid_v'], i)][::3]
        z = -qrot(qi[None], v)[:, 2].min(); q.append(qi)
        p.append(np.array([d[0]*k_, d[1]*k_, z]) + np.array([sg[0], sg[1] if st['N'] == 4 or PINE else 0, 0])*st['gap']/2 + [X0, 0, 0])
    return np.array(p), np.array(q)

def dust_frame(st, t):
    """which sand-sim frame is on screen (None = still a solid fruit)"""
    if st['N'] < DUST or t < st['rel']: return None
    nf = {1000000: 66, 10000000: 84}[st['N']]; s = min(t-st['rel'], nf-1)
    if t >= st['rew']:
        u = (t-st['rew'])/(st['len']-2-st['rew']); s = s*(1-sm(u/.8))
        if u >= .8: return None
    return int(round(s))

def poses(st, t):
    """piece transforms at (float) stage frame t: world = P + rot(Q, v_rest), v_rest about the orange centre"""
    if 'pid_v' not in st: st['pid_v'] = np.repeat(st['pid'], st['n'])
    n = st['N']; base = np.array([X0, 0, RZ])
    if n >= DUST: return base[None], np.array([[1., 0, 0, 0]])
    I = np.tile([1., 0, 0, 0], (n, 1))
    if t < st['rel']: return offsets(st, t) + base, I
    end = st['rew'] - st['rel']; s = t - st['rel']
    if t >= st['rew']:
        u = (t-st['rew'])/(st['len']-2-st['rew']); s = end*(1-sm(u/.74))
        if u >= .74: return offsets(st, st['rel'], 1-sm((u-.74)/.26)) + base, I
    if n <= 4: return opened(st, spring(s) if t < st['rew'] else spring(end)*s/end)
    k = len(st['sim'])-1.; k0 = k-11
    if k < end and s > k0: s = k0 + 11*(1-np.exp(-(s-k0)/11))      # short sim: ease the last drift to rest
    s = min(s, k-.001); i = int(s); f = s-i
    A, B = st['sim'][i], st['sim'][i+1]; qa, qb = A[:, 3:], B[:, 3:]
    qb = qb*np.where((qa*qb).sum(1) < 0, -1, 1)[:, None]; q = qa*(1-f)+qb*f
    q = (q/np.linalg.norm(q, axis=1, keepdims=True)).astype(float); p = (A[:, :3]*(1-f)+B[:, :3]*f).astype(float)
    return p - qrot(q, st['cen']), q          # sim bodies are centred on 'cen'

# ---- knife: local X = blade length (handle at +X), local -Z = edge ----
def _q(ax, ang): ax = np.array(ax, float); return np.concatenate([[np.cos(ang/2)], np.sin(ang/2)*ax])
Qk = [_q([0, 0, 1], -np.pi/2), np.array([1., 0, 0, 0]), _q([1, 0, 0], np.pi/2)]
PARK = np.array([5.5, -3.0, 5.5])
def knife_at(st, a, d, lift):
    """edge position for a cut (lift 0 = through, 1 = fully clear)"""
    if a == 0: return np.array([d + X0, -.25, .012 + 2.15*lift])
    if a == 1: return np.array([.12 if PINE else .25, d, .012 + 2.15*lift])
    return np.array([.25 + 3.3*lift, 1.12 - 1.3*lift, RZ + d + .06*lift]) if not (MELON or PINE) else np.array([.05 + 3.8*lift, 1.12 - 1.3*lift, RZ + d + .06*lift])
def knife(st, t):
    ct, P = st['vt'], st['vc']; n = len(P)
    if t <= ct[0]:
        u = np.clip((t-(ct[0]-14))/14, 0, 1); a, d = P[0]; top = knife_at(st, a, d, 1.)
        if u < .6: k = sm(u/.6); return PARK*(1-k)+top*k, Qk[a]
        k = ((u-.6)/.4)**2; return knife_at(st, a, d, 1-k), Qk[a]
    if t >= ct[-1]:
        k = sm((t-ct[-1]-1)/11); a, d = P[-1]; b = knife_at(st, a, d, 0)
        up = np.array([0, 0, 2.6*sm(k*1.6)]) if a < 2 else np.array([3.6*sm(k*1.6), -1.2*sm(k*1.6), 0])
        return b + up + k**2*(PARK-b), Qk[a]
    i = int(np.searchsorted(ct, t, 'right'))-1; dt = ct[i+1]-ct[i]; u = (t-ct[i])/dt
    (a, d), (a2, d2) = P[i], P[i+1]; h = min(1., .35+dt/12)
    if a == a2:
        h = max(h, .55); L = h*np.sin(np.pi*u**.85)**.8; k = sm((u-.25)/.5); return knife_at(st, a, d*(1-k)+d2*k, L), Qk[a]
    k = sm(u); q = Qk[a]*(1-k) + Qk[a2]*k; q /= np.linalg.norm(q)
    p = knife_at(st, a, d, 1.)*(1-k)+knife_at(st, a2, d2, 1.)*k
    if u < .3: p = knife_at(st, a, d, sm(u/.3))*(1-k)+knife_at(st, a2, d2, 1.)*k
    if u > .75: p = knife_at(st, a2, d2, 1-((u-.75)/.25)**2)
    return p, q

def camera(st, t):
    """returns (yaw deg, elev deg, visible width, look-at z)"""
    wide = {2: 4.75, 4: 4.5, 50: 4.9, 500: 4.9, 1000: 4.9, 10000: 5.1}.get(st['N'], 5) if not MELON else {2: 5.0, 4: 5.3}.get(st['N'], 5.7); tight = 3.75 if MELON else 3.15
    if PINE: wide = {2: 4.5, 4: 5.0, 100: 5.3, 10000: 5.5, 1000000: 6.1, 10000000: 6.7}[st['N']]; tight = 4.05
    k = sm((t-st['rel']+2)/(20 if st['N'] >= DUST else 30 if st['N'] > 4 else 15))*(1-sm((t-st['rew'])/(st['len']-st['rew'])))
    el = {2: 44, 4: 46}.get(st['N'], 31) if PINE else {2: 34, 4: 38}.get(st['N'], 31); u = t/st['len']
    push = .25*sm(u/.4)*(1-sm((t-st['rew'])/(st['len']-st['rew'])))      # slow push during the cutting
    late = max(0, t-st['rel']-30)*.003*k
    w = (tight-push)*(1-k) + (wide-late)*k
    sway = np.sin(2*np.pi*u)*3.0
    imp = sum(np.exp(-(t-c)/2.2)*np.sin((t-c)*2.4) for c in [st['rel']+7] if t > c) if st['N'] > 4 else 0
    st['camx'] = -.38*k if st['N'] >= DUST else 0.
    return 24+sway, 27+(el-27)*k + .22*imp, w, .82*(1-k)+.5*k

if __name__ == "__main__":      # run the sims, all stages at once
    import subprocess, sys, struct
    P = {50: (40, .75, .9, 13), 500: (30, .62, .9, 13), 1000: (24, .58, .9, 13), 10000: (8, .50, .9, 13)}; pr = []
    if PINE: P = {100: (36, .6, .9, 13), 10000: (8, .45, .9, 13)}
    if MELON: P = {100: (36, .55, .9, 13), 1000: (24, .45, .9, 13), 10000: (8, .38, .9, 13), 50000: (8, .36, .9, 13)}
    for st in STAGES:
        N = st['N']
        if N < 50 or N >= DUST or (len(sys.argv) > 1 and str(N) not in sys.argv[1:]): continue
        load(st); pos = offsets(st, 1e9) + st['cen'] + [X0, 0, RZ]; pv = np.repeat(st['pid'], st['n'])
        with open(f"{W}/hull{N}.bin", 'wb') as f:
            f.write(struct.pack('i', N)); b = np.searchsorted(pv, np.arange(N+1))
            for i in range(N):
                v = np.unique(np.round(st['v'][b[i]:b[i+1]], 6), axis=0) - st['cen'][i]; e = np.ptp(v, axis=0)
                if len(v) > 40: v = v[np.unique(np.argmax(v @ np.random.default_rng(1).normal(size=(3, 60)), axis=0))]
                f.write(struct.pack('4fi', *pos[i], np.prod(e)*.6, len(v))); f.write(v.astype('f4').tobytes())
        sub, bu, up, g = P[N]; fr = simframes(st)
        pr.append(subprocess.Popen([f"{W}/sim", f"{W}/hull{N}.bin", f"{W}/sim{N}.bin", *map(str, (fr, sub, bu, up, g, N))]))
    for p in pr: assert p.wait() == 0
    for st in STAGES:
        if st['N'] < 50 or st['N'] >= DUST: continue
        s = np.fromfile(f"{W}/sim{st['N']}.bin", 'f4').reshape(-1, st['N'], 7); e = s[-1, :, :3]
        print(st['N'], "finite", np.isfinite(s).all(), "|xy| p50/p95/max", np.round(np.percentile(np.hypot(e[:, 0], e[:, 1]), [50, 95, 100]), 2),
              "z min/max", e[:, 2].min().round(2), e[:, 2].max().round(2), "end speed", np.abs(s[-1, :, :3]-s[-2, :, :3]).max().round(3))
