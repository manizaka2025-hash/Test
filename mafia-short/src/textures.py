"""Turn renders and flat art into printed-paper cutouts: halftone, grain, scissor-cut border, soft shadow."""
import json, cv2, numpy as np
from engine import Tex, RED, CREAM, INK
APT_WIN = (424, 446, 494, 558)   # px rect of one lit window inside the cropped facade
rng = np.random.RandomState(5)
def fbm(w, h, base=4, octv=6, seed=0, gain=.55):
    r = np.random.RandomState(seed); a = np.zeros((h, w), "f4"); g, s = 1, 0
    for o in range(octv):
        n = base*2**o; a += g*cv2.resize(r.rand(int(n*h/w)+2, n+2).astype("f4"), (w, h), interpolation=cv2.INTER_CUBIC); s += g; g *= gain
    return a/s
def paper(w, h, col, seed=0, vig=.35, contrast=.35, crease=True):
    n = fbm(w, h, 3, 8, seed, .62); n = (n-n.mean())/n.std(); a = 1+contrast*.22*n
    r = np.random.RandomState(seed+1); a += r.normal(0, .035, (h, w))
    fib = np.zeros((h, w), "f4")
    for _ in range(500):
        p = r.rand(2)*[w, h]; th = r.rand()*6.28; L = r.uniform(8, 40); cv2.line(fib, tuple(int(v) for v in p), (int(p[0]+L*np.cos(th)), int(p[1]+L*np.sin(th))), float(r.uniform(-.12, .1)), 1, cv2.LINE_AA)
    a += fib
    if crease:
        for k in range(5):
            m = np.zeros((h, w), "f4"); p = r.rand(4)*[w, h, w, h]; d = np.array([p[2]-p[0], p[3]-p[1]]); d /= np.linalg.norm(d)+1e-6
            q0, q1 = p[:2]-d*4000, p[:2]+d*4000; cv2.line(m, tuple(int(v) for v in q0), tuple(int(v) for v in q1), 1., 3, cv2.LINE_AA)
            a += cv2.GaussianBlur(m, (0, 0), 1.5)*.12-np.roll(cv2.GaussianBlur(m, (0, 0), 5), 5, 1)*.18
    y, x = np.mgrid[-1:1:h*1j, -1:1:w*1j]; a *= 1-vig*np.clip(x**2+y**2, 0, 2)*.6
    return np.clip(np.array(col, "f4")*a[..., None], 0, 255).astype("u1")
def solid(rgb): return Tex(np.dstack([rgb, np.full(rgb.shape[:2], 255, "u1")]))
def halftone(g, period=7., ang=.6, k=.5):
    h, w = g.shape; y, x = np.mgrid[:h, :w].astype("f4"); c, s = np.cos(ang)*np.pi/period*1.41, np.sin(ang)*np.pi/period*1.41
    d = (np.cos(x*c+y*s)*np.cos(-x*s+y*c)+1)/2
    return np.clip(g*(1-k)+k*np.clip((g-d)*3.2+.5, 0, 1), 0, 1)
def premul(rgb, a): return np.dstack([np.clip(rgb*a[..., None], 0, 255), a*255]).astype("u1")
def finish(rgb, a, border=0, shadow=22, sop=.55, seed=0, bcol=(244, 238, 224)):
    """rgb 0..255 float, a 0..1; adds white cut border, then a baked soft shadow"""
    pad = int(border+shadow*2.6)+4; rgb = np.pad(rgb, ((pad, pad), (pad, pad), (0, 0))); a = np.pad(a, pad)
    if border:
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*border+1,)*2); hard = (a > .4).astype("u1"); b = cv2.dilate(hard, k)
        cs, _ = cv2.findContours(b, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); b = np.zeros_like(b)
        cs2 = [cv2.approxPolyDP(c, border*.28, True) for c in cs]; cv2.drawContours(b, [c for c in cs2 if len(c) > 2], -1, 255, -1, cv2.LINE_AA)
        # fill (CCOMP + even-odd) can drop pixels covered by art: union them back
        b = np.maximum(b/255., a).astype("f4"); n = 1+.03*np.random.RandomState(seed).normal(0, 1, b.shape)
        rgb = rgb*a[..., None]+np.array(bcol, "f4")*n[..., None]*(1-a[..., None]); a = b
    sh = cv2.GaussianBlur(np.roll(a.astype("f4"), (int(shadow*.7), int(shadow*.45)), (0, 1)), (0, 0), shadow*.75)*sop if shadow else a*0
    A = a+sh*(1-a); return Tex(np.dstack([np.clip(rgb*a[..., None], 0, 255), A*255]).astype("u1"), pad)
def crop(im, m=2):
    ys, xs = np.where(im[..., 3] > 8); return im[max(0, ys.min()-m):ys.max()+m, max(0, xs.min()-m):xs.max()+m]
def load(p): im = cv2.imread(p, -1); return crop(cv2.cvtColor(im, cv2.COLOR_BGRA2RGBA))
def photo(p, border=9, gamma=.8, lo=.02, hi=.8, ht=.45, period=6., dark=(14, 13, 16), light=(238, 232, 220), shadow=22, seed=0, maxs=1700):
    im = load(p); k = min(1, maxs/max(im.shape[:2])); im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    a = im[..., 3]/255.; g = cv2.cvtColor(im[..., :3], cv2.COLOR_RGB2GRAY)/255.
    g = np.clip((g-lo)/(hi-lo), 0, 1)**gamma; g = np.clip(g+np.random.RandomState(seed).normal(0, .045, g.shape), 0, 1)
    g = halftone(g.astype("f4"), period, k=ht); d, l = np.array(dark, "f4"), np.array(light, "f4")
    return finish(d+(l-d)*g[..., None], a.astype("f4"), border, shadow, seed=seed)
def flat(p, shadow=10, wear=0., border=0, sop=.45, ragged=False):
    im = load(p).astype("f4"); a = im[..., 3]/255.; h, w = a.shape
    if ragged:                                                  # torn left/right/top/bottom edges
        n = (fbm(w, h, 40, 4, w)-.5)*34; y, x = np.mgrid[:h, :w]; e = np.minimum(np.minimum(x, w-x), np.minimum(y, h-y)); a = a*np.clip((e-9+n)*.6, 0, 1)
        im[..., :3] = np.where((e+n < 20)[..., None], 246., im[..., :3])
    if wear: a = a*np.clip((fbm(w, h, 60, 4, w+7)-.5+(1-wear)*.32)*9+.5, 0, 1)
    rgb = im[..., :3]*(1+.05*np.random.RandomState(3).normal(0, 1, (h, w, 1)))*(.93+.14*fbm(w, h, 6, 5, 11)[..., None])
    return finish(rgb, a.astype("f4"), border, shadow, sop)

def build(S, raw, fl):
    T = {}; P = lambda n, f=None, **k: T.__setitem__(n, photo(f"{raw}/{f or n}.png", **k))
    P("bust", "boss_bust", gamma=.85, hi=.5, border=11, ht=.35); P("boss", "boss_full", gamma=.95, hi=.5); P("bossback", "boss_back", gamma=1, hi=.55); P("guard", gamma=1.05, hi=.5)
    P("rival", gamma=.8, hi=.6, border=0, shadow=0); P("walker", gamma=.8, hi=.5, border=0); P("sniper", gamma=1.0, hi=.4, border=10); P("sniper_k", "sniper", gamma=1, hi=1.2, border=0, ht=0)
    P("cap", gamma=.7, hi=.45); P("rifle", gamma=.95, hi=.5, border=11); P("chair", hi=.95, border=11)
    for i in range(3): P(f"casing{i}", border=7, gamma=1.3, hi=1, lo=.2, dark=(92, 58, 12), light=(255, 226, 150), ht=.25)
    for n in ("king", "king_down"): P(n, gamma=.8, hi=.8)
    P("pawn", gamma=1.2, hi=1); P("pawn_k", "pawn", gamma=1.5, hi=4, border=0, ht=.2); P("board", hi=1, gamma=1.1, border=8); P("carnation", hi=.75, dark=(60, 0, 6), light=(255, 70, 70), border=8)
    for n in ("apartment", "rowhouse", "tower", "basil", "mosque"): P(n, gamma=1.05, hi=.85)
    P("rest_open", "restaurant_open", gamma=.95, hi=.8); P("rest", "restaurant", gamma=.95, hi=.8); P("lamp", border=6); P("car", gamma=.6, hi=.6); P("clock", hi=.95)
    P("stairwell", gamma=.75, hi=.55, border=0, shadow=0, ht=.3, light=(214, 214, 208), dark=(10, 11, 14), maxs=2100)
    # punch a real hole in one lit window so the camera can fly through the facade
    m = T["apartment"].mips[0].copy(); p = T["apartment"].pad; x0, y0, x1, y1 = APT_WIN; m[p+y0:p+y1, p+x0:p+x1] = 0
    T["apt_hole"] = Tex(m, p)
    import glob, os
    for p in glob.glob(f"{fl}/*.png"):
        n = os.path.basename(p)[:-4]
        kw = dict(shadow=12)
        if n in ("t_survived", "t_suspended", "t_unknown"): kw = dict(shadow=0, wear=.36)
        elif n in ("t_moskva", "t_ded", "t_hasan", "t_vor", "t_zak", "t_2010", "t_2013", "t_2016"): kw = dict(shadow=0, wear=.42)
        elif n in ("crown", "arrow", "scribble", "xx", "ring", "aim", "reticle") or n.startswith("tally"): kw = dict(shadow=4, sop=.35)
        elif n.startswith("n_"): kw = dict(shadow=26, ragged=True)
        elif n in ("t_chair", "t_rifle", "t_stair", "t_date", "t_tver", "t_rank"): kw = dict(shadow=12, ragged=True)
        T[n] = flat(p, **kw)
    T["sun"] = sun_tex(); T["map"] = flat(f"{fl}/map.png", shadow=40)
    for n, c, s, v in (("bg_cream", (214, 203, 178), 1, .4), ("bg_red", RED, 2, .55), ("bg_ink", (34, 33, 38), 3, .5), ("bg_grey", (150, 146, 138), 4, .5), ("bg_snow", (226, 228, 232), 6, .45), ("bg_wood", (52, 37, 28), 8, .6)): T[n] = solid(paper(1500, 2300, c, s, v))
    T["black"] = solid(np.zeros((64, 64, 3), "u1")); T["white"] = solid(np.full((64, 64, 3), 255, "u1"))
    # soft particles, dust, glow
    y, x = np.mgrid[-1:1:128j, -1:1:128j]; r = np.sqrt(x*x+y*y); g = np.clip(1-r, 0, 1)
    T["flake"] = Tex(premul(np.full((128, 128, 3), 250.), np.clip(g*2.2, 0, 1)**1.2)); T["glow"] = Tex(premul(np.ones((128, 128, 3))*[255, 214, 150], g**2)); T["shade"] = Tex(premul(np.zeros((128, 128, 3)), g**1.2))
    # bullet hole with torn paper rim and cracks
    n = 420; yy, xx = np.mgrid[:n, :n]-n/2; th = np.arctan2(yy, xx); rr = np.hypot(xx, yy); q = np.random.RandomState(9)
    e = sum(q.rand()*np.cos(k*th+q.rand()*6) for k in range(3, 14)); hole = np.clip((38+3*e-rr)*.7, 0, 1); rim = np.clip((66+7*e-rr)*.5, 0, 1); im = np.zeros((n, n, 3), "f4")+246*(.85+.15*np.cos(th*7)[..., None]); a = rim.astype("f4")
    cr = np.zeros((n, n), "f4")
    for k in range(9):
        t0 = q.rand()*6.28; p = np.array([n/2, n/2])
        for j in range(6): p2 = p+np.array([np.cos(t0), np.sin(t0)])*q.uniform(18, 38); cv2.line(cr, tuple(int(v) for v in p), tuple(int(v) for v in p2), 1., max(1, 4-j), cv2.LINE_AA); p = p2; t0 += q.normal(0, .35)
    im = im*(rim*(1-hole))[..., None]; T["hole"] = finish(im/np.maximum(np.maximum(rim, cr), 1e-3)[..., None]*(rim > 0)[..., None], np.maximum(a, cr*.9), 0, 6)
    b = np.zeros((90, 1300, 4), "f4"); x = np.arange(1300)
    T["strip"] = flat_arr(np.full((150, 760, 3), RED, "f4"), 21); T["strip_k"] = flat_arr(np.full((150, 760, 3), INK, "f4"), 22)
    # torn newspaper-ish scraps
    for i, c in enumerate([(226, 214, 186), (40, 39, 44), RED]): T[f"scrap{i}"] = flat_arr(paper(900, 620, c, 30+i, .2).astype("f4"), 40+i, 46)
    # radial halftone dots, black
    n = 1400; yy, xx = np.mgrid[:n, :n].astype("f4"); p = 26; d = np.hypot((xx+yy)/1.414 % p-p/2, (xx-yy)/1.414 % p-p/2); rr = np.hypot(xx-n/2, yy-n/2)/(n/2)
    T["dots"] = Tex(premul(np.zeros((n, n, 3)), np.clip(p*.62*np.clip(1.02-rr, 0, 1)-d+.5, 0, 1))); T["dots_r"] = Tex(premul(np.zeros((n, n, 3))+RED, np.clip(p*.62*np.clip(1.02-rr, 0, 1)-d+.5, 0, 1)))
    T["ground"] = flat_arr(paper(2000, 900, (232, 233, 236), 70, .1, .3).astype("f4"), 71, 60)
    T["line"] = solid(np.zeros((12, 1000, 3), "u1")+np.array(RED, "u1"))
    T["mapinfo"] = json.load(open(f"{fl}/map.json")); return T
def flat_arr(rgb, seed, rag=26):
    h, w = rgb.shape[:2]; n = (fbm(w, h, 24, 5, seed)-.5)*rag*1.6; y, x = np.mgrid[:h, :w]; e = np.minimum(np.minimum(x, w-x), np.minimum(y, h-y)).astype("f4")
    a = np.clip((e-rag*.5+n)*.7, 0, 1); rgb = np.where((e-rag*.5+n < 7)[..., None], 240., rgb*(1+.04*np.random.RandomState(seed).normal(0, 1, (h, w, 1)))); return finish(rgb, a.astype("f4"), 0, 14)
def sun_tex():
    n = 1300; y, x = np.mgrid[:n, :n].astype("f4"); r = np.hypot(x-n/2, y-n/2); g = .15+.95*(y/n); a = np.clip((n/2-6-r)*.6, 0, 1)
    p = 15; d = np.hypot((x+y)/1.414 % p-p/2, (x-y)/1.414 % p-p/2); a *= np.clip((1.35-g)*p*.72-d+.8, 0, 1); return Tex(premul(np.zeros((n, n, 3))+RED, a))
