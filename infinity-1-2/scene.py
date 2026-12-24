"""Choreography + frame renderer.  usage: scene.py LIBDIR OUT (still T.. | clip F0 F1)"""
import sys, os, json, ctypes, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
FPS, W, H, L, D = 30, 1080, 1920, 3.7, 10.0
VO = json.load(open(f"{HERE}/vo.json")); T = [l["t0"] for l in VO["lines"]]; E = [l["t1"] for l in VO["lines"]]
CUTS = [(E[4]-.85, 1.5, "1.5"), (E[5]-1.15, 1.25, "1.25"), (E[6]-1.45, 1.125, "1.125")]
S2 = "14142135623730950488016887242096980785696718753769480731766797379907324784621"
rng = np.random.default_rng(12)
def sm(a, b, x): x = np.clip((x-a)/(b-a), 0, 1); return x*x*x*(x*(6*x-15)+10)
def pop(a, t, d=.55):                      # overshoot scale-in
    x = np.clip((t-a)/d, 0, 1); return 0 if x <= 0 else 1+2.2*(x-1)**3+1.2*(x-1)**2
def pulse(a, t, d=.5): return float(np.exp(-(t-a)/d)) if t >= a else 0.
def key(t, ks):                            # monotone cubic keys
    from scipy.interpolate import PchipInterpolator as P
    x, y = zip(*ks); return float(P(x, y)(np.clip(t, x[0], x[-1])))
def C(h): v = np.array([int(h[i:i+2], 16) for i in (0, 2, 4)])/255.; return v**2.2
TEAL, BLUE, CORAL, GOLD, VIO, PINK, GREEN, CYAN, IVORY = map(C, ("1fb5b0", "2f6fd6", "f25a36", "ffa21f", "8a5cf0", "e8579f", "7ccf5a", "4fd0f0", "fff0d2"))
ORNG = C("ff6a4a")
def pack(p, r, c, e=0):
    n = len(p); o = np.empty((n, 8), 'f'); o[:, :3] = p; o[:, 3] = r; o[:, 4:7] = c; o[:, 7] = e; return o
def jit(c, n, a=.16): return np.clip(np.asarray(c)*(1+rng.normal(0, a, (n, 1)))+rng.normal(0, .015, (n, 3)), .01, 1)

# ---------- models ----------
def tile(nb=130, k=7, rr=1.):              # one 10-rung, full-turn DNA tile, length 1 along y
    Rr = .155; bb = []
    for ph, col, col2 in ((0, TEAL, BLUE), (2.35, CORAL, PINK)):
        u = np.repeat((np.arange(nb)+.5)/nb, k); n = len(u); a = 2*np.pi*u+ph
        ph2 = np.sin(u*2*np.pi*20)*.5+.5; d = rng.normal(0, 1, (n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; d *= .017+.012*ph2[:, None]
        p = np.c_[Rr*np.cos(a), u, Rr*np.sin(a)]+d
        bb.append(pack(p, rng.uniform(.0085, .0145, n)*rr, jit(col, n)*(1-ph2[:, None]*.75)+jit(col2, n)*ph2[:, None]*.75))
    rg = []; pal = [(GOLD, GREEN), (PINK, CYAN), (GREEN, GOLD), (CYAN, PINK)]
    for i in range(10):
        a = 2*np.pi*i/10; A = np.array([np.cos(a), 0, np.sin(a)])*Rr; B = np.array([np.cos(a+2.35), 0, np.sin(a+2.35)])*Rr
        c1, c2 = pal[rng.integers(4)]; v = (B-A)/np.linalg.norm(B-A); s = np.cross(v, [0, 1, 0]); m = 15
        for c, w0, w1 in ((c1, .09, .48), (c2, .52, .91)):
            w = np.tile(np.linspace(w0, w1, m), 4); off = np.repeat([-.021, -.007, .007, .021], m); n = len(w)
            p = A+(B-A)*w[:, None]+s*off[:, None]+rng.normal(0, .0022, (n, 3)); p[:, 1] += i/10
            rg.append(pack(p, rng.uniform(.0095, .0125, n)*rr, jit(c, n)))
    return np.concatenate(bb), np.concatenate(rg)
BB, RG = tile(); BBl, RGl = tile(40, 3, 1.75); RGl = RGl[::3]
F = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"; _g = {}
def text(s, h, col=IVORY, em=.35, layers=3):  # numerals built from atoms, centred, cap height h
    kk = (s, layers)
    if kk not in _g:
        f = ImageFont.truetype(F, 200); w = int(f.getlength(s))+20; im = Image.new("L", (w, 300)); ImageDraw.Draw(im).text((10, 20), s, 255, f)
        a = np.array(im); ys = np.where(a.any(1))[0]; f1 = ImageDraw.Draw(im).textbbox((10, 20), "1", f); cap = f1[3]-f1[1]; mid = (f1[1]+f1[3])/2
        g = 8.6; P = []
        for l in range(layers):
            yy, xx = np.mgrid[0:300/g/.866, 0:w/g]; x = (xx+(yy % 2)*.5+l*.33)*g; y = (yy+l*.4)*g*.866
            xi, yi = np.clip(x, 0, w-1).astype(int), np.clip(y, 0, 299).astype(int); ok = a[yi, xi] > 128
            P.append(np.c_[(x[ok]-w/2)/cap, -(y[ok]-mid)/cap, np.full(ok.sum(), -l*.055)])
        p = np.concatenate(P); r = np.random.default_rng(1); _g[kk] = (p+r.normal(0, .006, p.shape), r.uniform(.036, .048, len(p)), r.normal(1, .08, (len(p), 1)))
    p, r, j = _g[kk]; return pack(p*h, r*h, np.clip(col*j, 0, 1), em)
def lump(n, R, r0, c1, c2, seed, squash=(1, 1, 1)):
    g = np.random.default_rng(seed); i = np.arange(n)+.5; ph = np.arccos(1-2*i/n); th = np.pi*(1+5**.5)*i
    d = np.c_[np.cos(th)*np.sin(ph), np.cos(ph), np.sin(th)*np.sin(ph)]; d += g.normal(0, 1.1/n**.5, d.shape); d /= np.linalg.norm(d, axis=1)[:, None]; f = sum(np.sin(d@g.normal(0, 3.2, 3)+g.uniform(0, 6)) for _ in range(5))/5
    m = np.clip(sum(np.sin(d@g.normal(0, 2.2, 3)+g.uniform(0, 6)) for _ in range(3))/2+.5, 0, 1)[:, None]
    p = d*(R*(1+.28*f+g.normal(0, .025, n)))[:, None]*np.array(squash); return pack(p, r0*g.uniform(.75, 1.25, n), np.clip((c1*(1-m)+c2*m)*g.normal(1, .13, (n, 1)), .01, 1))
def ring(n=2600):
    g = np.random.default_rng(5); a = g.uniform(0, 2*np.pi, n); b = g.uniform(0, 2*np.pi, n); lob = np.cos(a*6)
    tr = .36*(1+.22*lob+.12*np.sin(b*3+a*4)); R = 1.36+.05*lob; p = np.c_[(R+tr*np.cos(b))*np.cos(a), 1.25*tr*np.sin(b), (R+tr*np.cos(b))*np.sin(a)]
    m = (.5+.5*lob)[:, None]; return pack(p, g.uniform(.06, .105, n), np.clip((VIO*(1-m)+PINK*m*.8)*g.normal(1, .12, (n, 1)), .01, 1))
RING = ring(); POLY = np.concatenate([lump(2600, 1.45, .105, VIO, BLUE, 3, (1.15, .72, .9))])
BEAD = [lump(150, .4, .078, c*.75, c*.45, 9) for c in (BLUE, TEAL, VIO, CORAL, PINK, GREEN*.8, CYAN*.7, BLUE*.8+VIO*.3, CORAL*.8, TEAL*.7)]
PLATE = (lambda n: (lambda a, r: pack(np.c_[r*np.cos(a), np.random.default_rng(2).normal(0, .016, n), r*np.sin(a)], np.random.default_rng(3).uniform(.045, .07, n), jit(GOLD, n)))(np.arange(n)*2.39996, .84*np.sqrt((np.arange(n)+.5)/n)))(420)
BG = [(lump(520, g*.9, .115*g, c*.42, c*.2, 40+i, (1, rng.uniform(.6, 1.1), rng.uniform(.7, 1))), np.array([x, y, z]), i) for i, (g, x, y, z, c) in enumerate(
      (rng.uniform(.5, 1.5), rng.uniform(-7, 7), rng.uniform(-11, 11), rng.uniform(-13, -5), [TEAL, BLUE, VIO, CORAL, PINK][i % 5]) for i in range(34))]
ION = dict(a=rng.uniform(0, 6.28, 260), r=rng.uniform(1.6, 5.5, 260), z=rng.uniform(-5, 3.0, 260), f=rng.random(260), s=rng.uniform(.018, .06, 260), c=np.array([[TEAL, CYAN, GOLD, VIO][i % 4] for i in range(260)]))

def rot(a, ax):
    c, s = np.cos(a), np.sin(a); return np.array({'x': [[1, 0, 0], [0, c, -s], [0, s, c]], 'y': [[c, 0, s], [0, 1, 0], [-s, 0, c]], 'z': [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[ax])
def place(a, p=(0, 0, 0), s=1., M=None, rs=1., em=None, col=None):
    o = a.copy(); q = a[:, :3]*s; o[:, :3] = (q if M is None else q@M.T)+np.asarray(p); o[:, 3] *= s*rs
    if em is not None: o[:, 7] = em
    if col is not None: o[:, 4:7] = col
    return o

# ---------- camera on the number line ----------
fr = [float("."+S2[k+1:k+18]) for k in range(20)]; T9 = T[9]
DV = [(T9-.7, 0), (T9+.45, .25), (T9+1.75, 2), (T9+2.95, 3), (E[9]-.05, 5.95), (T[10]+.7, 6.2), (T[10]+2.0, 7.3), (E[10]+.5, 9.0), (E[10]+3, 10.4)]
def cam(t):                               # zoom exponent z, centre offset (units of current zoom)
    if t < T9-.7:
        z = key(t, [(0, .52), (1.2, .5), (T[1]+.5, .45), (T[2]+1.3, 0), (T[4]+.3, 0), (CUTS[0][0], .0), (CUTS[0][0]+1.0, .16), (CUTS[1][0]+.35, .2), (CUTS[2][0], .36), (E[6]+.3, .38), (T[7]+1.9, 0), (T9, 0)])
        v = key(t, [(0, .93), (1.3, 1.0), (T[1]+.6, 1.97), (T[2]+.1, 2.0), (T[2]+1.5, 1.5), (CUTS[0][0]+.2, 1.5), (CUTS[1][0]-.1, 1.3), (CUTS[2][0], 1.16), (E[6]+.3, 1.16), (T[7]+1.9, 1.5), (T9, 1.5)])
        return z, (v-1-fr[0])*10**z
    z = key(t, DV); k = int(z); u = z-k; a, b = .5-fr[k], (.5-fr[k+1])*.1
    return z, (b+(a-b)*(10**-u-.1)/.9)*10**u

def strand(out, t, z, o, x0, gone):
    spin = .35*t+z*1.1; rs = 1-gone; rungs = sm(T[3]-.1, T[3]+1.0, t); kids = sm(T[7]-.2, T[7]+1.6, t)
    flash = pulse(T[3]+.2, t, .7)
    for k in range(max(0, int(z)-1), int(z)+3):
        q = L*10**(z-k)
        if q < .16 or q > 34: continue
        near = 1-sm(12, 30, q); far = sm(.16, .4, q); a = rs*near*far*(1 if k == 0 else kids if t < T9 else 1)
        if a < .02: continue
        bb, rg = (BB, RG) if q > .8 else (BBl, RGl); M = rot(spin*(1 if k % 2 == 0 else -1)+k*1.3, 'y')
        y0 = (-fr[k]*10**(z-k)-o)*L+.45
        for j in range(int(np.floor((-6-y0)/q)), int(np.ceil((6-y0)/q))):
            p = (x0, y0+j*q, -5*gone)
            out.append(place(bb, p, q, M, a))
            g = place(rg, p, q, M, a)
            if k == 0 and rungs < 1:
                u = rg[:, 1]+j; keep = np.minimum(abs(u), abs(u-1)) < .04
                r = np.clip(rungs*2.2-abs(u-.5)*1.2, 0, 1) if j == 0 else np.zeros(len(rg)); g[:, 3] *= np.where(keep, 1, r)
            if k == 0 and flash > .02: g[:, 7] = flash*1.6
            out.append(g)
    return spin
def labels(out, t, z, o, x0, gone):
    if t < T9-.4:                          # big 1 and 2, then tuck to the ends
        tuck = sm(T[4]-.4, T[4]+.9, t); h = (1.22*(1-tuck)+.62*tuck)
        for v, s, ta in ((0, "1", .15), (1, "2", T[1]-.35)):
            y = ((v-fr[0])*10**z-o)*L+.45; sc = pop(ta, t, .7)*(1-sm(T9-.9, T9-.4, t)); em = .08+.7*pulse(T[v]+(.6 if v == 0 else .75), t, .5)
            if sc > .01 and abs(y) < 6: out.append(place(text(s, h*sc, GOLD if v == 0 else ORNG, em), (x0+1.3*tuck, y, .155*L*10**z+.55), M=rot(.13*np.sin(t*.9+v), 'y')))
    for tc, v, s in CUTS:
        if t < tc-.1 or t > T[7]+1.4: continue
        y = ((v-1-fr[0])*10**z-o)*L+.45; sc = pop(tc+.08, t)*(1-sm(T[7]+.5, T[7]+1.3, t))
        newer = any(t > c[0] > tc for c in CUTS); 
        if sc > .01: out.append(place(text(s, .5*sc*(.8 if newer else 1), IVORY if newer else GOLD, .1+1.0*pulse(tc, t, .5)), (1.72-.19*len(s), y+.02, .155*L*10**z+.35), M=rot(-.12, 'y')))
    if t >= T9-.7:
        for k in range(max(0, int(z)-1), int(z)+2):
            w = np.exp(-((z-k)/.33)**4)*(1-gone)*sm(T9-.7, T9-.2, t)
            if w < .03: continue
            for e in (0, 1):
                base = int(S2[:k+1])+e; s = str(base); s = s[0]+("."+s[1:] if k else ""); y = ((e-fr[k])*10**(z-k)-o)*L+.45+(.12 if e else -.12)
                h = min(.62, 3.15/(.8*len(s)-.35))*10**((z-k)*.6)
                if abs(y) < 5: out.append(place(text(s, h*w, GOLD if e == 0 else ORNG, .15), (0, y, 1.3), M=rot(.1*np.sin(t), 'y')))
def sceneline(out, t):
    if t > T[11]+.3: return
    z, o = cam(t); x0 = -.62*(sm(T[4]-.2, T[4]+1.2, t)-sm(T[7], T[7]+1.5, t)); gone = sm(T[11]-.75, T[11]+.2, t)
    sp = strand(out, t, z, o, x0, gone); labels(out, t, z, o, x0, gone)
    # cut plates
    for tc, v, s in CUTS:
        a = pop(tc, t, .4)*(1-sm(T9-.8, T9-.1, t))
        if a > .01: out.append(place(PLATE, (x0, ((v-1-fr[0])*10**z-o)*L+.45, 0), a*(1 if v == 1.5 else .97), rot(sp, 'y'), em=.1+2.*pulse(tc, t, .35)))
    if T[7] < t < T9:                      # dyadic cascade
        for lv in range(2, 7):
            for i in range(1, 2**lv, 2):
                ta = T[7]+.9+(lv-2)*.75+.35*i/2**lv; a = pop(ta, t, .4)*(1-sm(T9-.8, T9-.1, t))
                if a > .01: g = place(PLATE, (x0, ((i/2**lv-fr[0])*10**z-o)*L+.45, 0), a*(1-.06*lv), rot(sp+i, 'y'), rs=[1, 1, .9, .8, .7, .62, .55][lv], em=.05+1.6*pulse(ta, t, .4), col=[GOLD, CORAL, PINK, CYAN, GREEN][lv-2]); g[:, 1] = (g[:, 1]-g[:, 1].mean())*.3+g[:, 1].mean(); out.append(g)
    # cutting enzyme
    if T[4]-.6 < t < T[7]+1.6:
        val = lambda v: ((v-1-fr[0])*10**z-o)*L+.45
        c = [x[0] for x in CUTS]; s1, s2 = sm(c[0]+.75, c[1]-.15, t), sm(c[1]+.7, c[2]-.15, t)
        y = val(1.5)*(1-s1)+val(1.25)*s1; y = y*(1-s2)+val(1.125)*s2
        y += 6.5*(1-sm(T[4]-.6, c[0]-.15, t))+8*sm(T[7]-.1, T[7]+1.5, t); y += sum(.62*sm(x+.1, x+.6, t)*(1-sm(x+.75, x+1.1, t))*0 for x in c)
        q = sum(np.exp(-((t-x)/.13)**2) for x in c); g = place(RING, (0, 0, 0), .9-.12*q, rot(t*1.6, 'y')); up = np.sign(g[:, 1]); 
        g[:, 1] += up*.16*(1-q)*(.6+.4*np.sin(t*5)); g[:, 7] = .45*q; g[:, :3] = g[:, :3]@rot(.16, 'x').T+[x0, y, 0]; out.append(g)

def scenedigits(out, t):
    a, b = T[11]-.55, T[13]+1.2
    if not a < t < b: return
    i = sm(a, a+1.1, t); g = sm(T[13]-.3, T[13]+1.0, t); y = -1.75-6*(1-i)-7*g; t0 = E[11]-2.0
    n = key(t, [(t0, 0), (E[11], 5), (T[12]+1, 7.6), (T[13], 21), (b, 25)]); br = 1+.035*np.sin(t*2*np.pi*2.4)
    M = rot(.5*np.sin(t*.6), 'y')@rot(.05*np.sin(t*7), 'z'); em = .12*max(0, np.sin(n*2*np.pi)) if n > 0 else 0
    out.append(place(POLY, (0, y, -.2), br, M, em=em))
    R = rot(np.pi/2, 'z')@rot(t*1.0, 'y')     # template strand threading the enzyme
    for j in range(-3, 4): 
        x = (j-(t*.22) % 1)*2.6+1.3
        if abs(x) < 7: 
            for m in (BB, RG): out.append(place(m, (x+0, y-.1, -.5), 2.6, R))
    seq = "1."+S2[1:]
    for k in range(int(n)+1):
        d = n-k; yy = y+.55+d*.74
        if d <= 0 or yy > 5.2 or k >= len(seq): continue
        gr = sm(0, .9, d)*(1-g); x = .62*np.sin(d*.72+.4)*sm(.3, 2, d); zz = .75+.5*np.cos(d*.72)-.12*d; c = seq[k]; fl = 1.3*np.exp(-d*1.1)
        out.append(place(BEAD[int(c) if c != "." else 0], (x, yy, zz), gr*(1.0 if c != "." else .5), rot(t+k, 'y')@rot(k, 'x'), em=fl*.6))
        if c != ".": out.append(place(text(c, .46*gr, IVORY, .2+fl), (x, yy, zz+.52*gr)))
        if d > 1: # linker atoms to the next bead
            f = np.linspace(.3, .7, 4)[:, None]; e = d-1; q = np.array([.62*np.sin(e*.72+.4)*sm(.3, 2, e), yy-.74, .75+.5*np.cos(e*.72)-.12*e]); out.append(pack(np.array([x, yy, zz])*(1-f)+q*f, .1*gr, GOLD*.8, .1))

ROWS = ["1.73205", "1.50000", "1.14159", "1.61803", "1.25992"]
NEW = "1."+"".join(str((int(r[i+2])+1) % 10) for i, r in enumerate(ROWS)); ADV = .385
def scenecantor(out, t):
    a, b = T[13]+.4, T[17]+.4
    if not a < t < b: return
    g = sm(T[17]-.55, T[17]+.3, t); Y = [2.25-.78*i for i in range(5)]; M = rot(.1*np.sin(t*.7), 'y'); P = []
    big = sm(T[16]-.5, T[16]+.5, t)
    for i, r in enumerate(ROWS):
        ta = T[13]+.9+i*.3; tb = T[14]+1.75+i*.5; s = pop(ta, t, .6)
        if s > .01:
            P.append(place(BEAD[[1, 0, 2, 4, 3][i]], (-1.68, Y[i], 0), s*.86, rot(t*.6+i, 'y'), em=.5*pulse(tb, t))); P.append(place(text(str(i+1), .4*s, IVORY, .2), (-1.68, Y[i], .48)))
        f = np.clip((t-tb+.25)/.4, 0, 1)
        if f > 0: x = np.linspace(-1.2, -1.2+.42*f, 6); P.append(pack(np.c_[x, Y[i]+.03*np.sin(x*20+t*4), 0*x], .05, GOLD, .4+1.5*pulse(tb, t)))
        for c, ch in enumerate(r):
            s = pop(tb+.05+c*.035, t, .45); 
            if s <= .01: continue
            x = -.58+c*ADV; td = T[15]-.75+i*.28; dg = c == i+2 and t > td; dim = 1-.6*sm(T[15]-.8, T[15]-.2, t)*(not dg)-.25*big*(not dg)
            P.append(place(BEAD[0][::2], (x, Y[i], -.42), s*.62, rot(c*2.+t*.3, 'y'), rs=1.25, col=BLUE*.35*dim))
            P.append(place(text(ch, .4*s*(1+.35*pulse(td, t, .3)*dg), GOLD if dg else IVORY*dim, (.5+1.6*pulse(td, t, .4)) if dg else .1*dim), (x, Y[i], .1)))
    for q in P: q[:, 2] -= 5.5*big; q[:, 1] += 1.1*big; q[:, 4:7] *= 1-.45*big
    yn = -1.72+big*1.55; zn = .5+1.1*big
    for c, ch in enumerate(NEW):               # the number the list missed
        tc = T[15]+.55+c*.12; s = pop(tc, t, .5)
        if s > .01:
            x = (c-3)*ADV*(1+.06*big)+.3*(1-big); s2 = s*(1+.08*big); y = yn+.04*np.sin(t*3+c*.7)
            P.append(place(BEAD[3][::1], (x, y, zn-.45), s2*.7, rot(c+t*.8, 'y'), rs=1.1, em=.12+.6*pulse(T[16]+.3, t, .6))); P.append(place(text(ch, .46*s2, IVORY, .08+.8*pulse(tc, t, .4)+.5*pulse(T[16]+.3, t, .6)), (x, y, zn+.05)))
    for q in P: q[:, :3] = q[:, :3]@M.T*(1-.3*g)+[0, 0, -9*g]; q[:, 3] *= (1-g); out.append(q)

NT = 12
_u = np.concatenate([np.concatenate([BB, RG]) for _ in range(NT)]); _s = np.repeat(np.arange(NT), len(BB)+len(RG))+_u[:, 1]
def sceneinf(out, t):
    a = T[17]-.5
    if t < a: return
    i = sm(a, a+1.0, t); m = sm(T[18]-.75, T[18]+1.0, t); s = _s/NT
    def curve(s):
        w = 2*np.pi*s-np.pi/2+.12*np.sin(t*.5)*0; d = 1+np.sin(w)**2; f = np.stack([1.72*np.cos(w)/d, .35+1.72*1.55*np.sin(w)*np.cos(w)/d, .34*np.sin(w)], 1)
        q = np.maximum(s, 0)+np.minimum(s, 0)*.001; q = np.where(q < 1e-6, 1e-6+(s+1)*1e-6, q); l = np.stack([-1.5+2.3*q+.55*np.sin(q*6), -2.85+5.0*q**.62, 3.4-24*q**1.5], 1); return l*(1-m)+f*m
    sc = 2.3*(1-m)+.92*m; h = 1e-3; p = curve(s); d = curve(s+h)-curve(np.maximum(s, h)-h); d /= np.linalg.norm(d, axis=1)[:, None]+1e-9+1e-9
    n1 = np.cross(d, [.0, .15, 1.]); n1 /= np.linalg.norm(n1, axis=1)[:, None]; n2 = np.cross(d, n1); an = t*1.1; c, sn = np.cos(an), np.sin(an)
    x, y = _u[:, 0]*c-_u[:, 2]*sn, _u[:, 0]*sn+_u[:, 2]*c; o = _u.copy(); o[:, :3] = p+(n1*x[:, None]+n2*y[:, None])*sc; o[:, 3] *= sc*i*1.05
    run = ((s*2-t*.55) % 1); o[:, 7] = 1.5*np.exp(-((run-.5)/.07)**2)*(.5+.5*m)   # light travelling along the strand
    M = rot(.16*np.sin(t*.8)*m, 'y'); o[:, :3] = o[:, :3]@M.T; out.append(o)
    for i2 in range(7):                        # counting numbers marching to the horizon
        s1 = pop(T[17]+.1+i2*.28, t, .5)*(1-sm(T[18]-.8, T[18]-.1, t)); q = curve(np.array([.1+.105*i2]))[0]
        if s1 > .01: out.append(place(text(str(i2+1), .56*s1, [GOLD, ORNG][i2 % 2] if i2 < 2 else IVORY, .15+.8*pulse(T[17]+.1+i2*.28, t, .4)), q+[.95-.05*i2, .15, .3]))
    for v, tx, x, col in (("1", T[19]+.55, -.98, GOLD), ("2", T[19]+1.15, .98, ORNG)):
        s1 = pop(tx, t, .6)
        if s1 > .01: out.append(place(text(v, .92*s1, col, .1+1.1*pulse(tx, t, .5)), (x, .35, .15), M=M))

def ambient(out, t):
    z = cam(min(t, T[11]+.4))[0]
    for a, p, i in BG:
        q = p+[.5*np.sin(t*.13+i), .6*np.sin(t*.11+i*2), 0]; q[1] = (q[1]-t*.12*(1+i % 3)+11) % 22-11; out.append(place(a, q, 1, rot(t*.12+i, 'y')@rot(i, 'x')))
    f = (ION['f']+z+t*.012) % 1; k = 10**(f-.5)*.75; w = np.sin(np.pi*f)
    p = np.c_[np.cos(ION['a']+t*.03)*ION['r']*k+.06*np.sin(t*1.7+ION['f']*40), np.sin(ION['a']+t*.03)*ION['r']*k*1.5+.06*np.cos(t*1.3+ION['f']*50), ION['z']]
    out.append(pack(p, ION['s']*w*(.7+.5*k), ION['c'], .5))

lib = ctypes.CDLL(f"{sys.argv[1]}/librender.so") if len(sys.argv) > 1 else None
def frame(t, SS=2):
    out = []; ambient(out, t); sceneline(out, t); scenedigits(out, t); scenecantor(out, t); sceneinf(out, t); a = np.ascontiguousarray(np.concatenate(out), 'f')
    sw = [.045*np.sin(t*.5), .03*np.sin(t*.37+1)]; a[:, :3] = a[:, :3]@(rot(sw[0], 'y')@rot(sw[1], 'x')).T
    fade = float(sm(0, .7, t)*(1-sm(VO["dur"]-.7, VO["dur"]-.05, t))); mood = sm(T[15]-1, T[16], t)-sm(T[17], T[18], t)
    A = np.array([.016, .085, .125])*(1-mood)+np.array([.075, .035, .12])*mood; B = np.array([.004, .010, .030])
    p = np.array([D, 1.25, 9.1, .026, 1.05*fade, .085, *A, *B, int(t*FPS)], 'f'); img = np.empty((H, W, 3), 'u1'); P = lambda x, c: x.ctypes.data_as(ctypes.POINTER(c))
    lib.render(P(a, ctypes.c_float), len(a), W, H, SS, P(p, ctypes.c_float), P(img, ctypes.c_uint8)); return img
if __name__ == "__main__":
    o, mode = sys.argv[2:4]
    if mode == "still":
        import time
        for t in sys.argv[4:]: c = time.time(); Image.fromarray(frame(float(t))).save(f"{o}/s_{float(t):05.1f}.png"); print(t, round(time.time()-c, 2), flush=True)
    else:
        a, b = int(sys.argv[4]), int(sys.argv[5]); f = f"{o}/c_{a:05d}.mp4"
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-threads", "1", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-preset", "veryfast", "-crf", "11", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", f+".part.mp4"], stdin=subprocess.PIPE)
        for i in range(a, b): ff.stdin.write(frame(i/FPS).tobytes())
        ff.stdin.close(); assert ff.wait() == 0; os.rename(f+".part.mp4", f)
