"""Cut a convex orange into an EXACT number of pieces with axis-aligned planes.
Writes one npz per stage: polygon soup (unshared verts), piece ids, cut planes."""
import numpy as np, sys, os, time
from multiprocessing import Pool
W = os.environ.get("ORANGE_WORK", "work")
FRUIT = os.environ.get("FRUIT", "orange")
MELON = FRUIT == "watermelon"
PINE = FRUIT == "pineapple"; POW = 2.5          # pineapple: barrel-shaped super-ellipsoid + leaf crown
R = np.array([1.36, 1.0, .97]) if MELON else np.array([1.08, .80, .78]) if PINE else np.array([1.0, 1.0, 0.95])     # ellipsoid radii; stem axis = X
TARGETS = [2, 4, 100, 1000, 10000, 50000] if MELON else [1, 2, 4, 100, 10000, 1000000, 10000000] if PINE else [2, 4, 50, 500, 1000, 10000]

def cells(px, py, pz):
    """occupied grid cells (analytic: nearest point of the cell to the centre is inside)"""
    def near(p, r):
        e = np.concatenate([[-r], p, [r]]); lo, hi = e[:-1], e[1:]
        return np.where((lo < 0) & (hi > 0), 0, np.minimum(abs(lo), abs(hi))) / r
    nx, ny, nz = near(px, R[0]), near(py, R[1]), near(pz, R[2])
    if PINE: return nx[:, None, None]**POW + (ny[None, :, None]**2 + nz[None, None]**2)**(POW/2)
    return (nx[:, None, None]**2 + ny[None, :, None]**2 + nz[None, None]**2)

def planes(n, r, off, s):
    """n planes, evenly spaced over +-s*r, shifted by off cells"""
    if n == 0: return np.zeros(0)
    d = 2*s*r/(n+1)
    return -s*r + d*(np.arange(1, n+1) + off)

def find(N, target=None):
    target = target or N
    if N == 2: return [np.array([0.]), np.zeros(0), np.zeros(0)]
    if N == 4: return [np.array([0.]), np.array([0.]), np.zeros(0)]
    if N == 50: return [planes(4, 1, 0, 1)*.98, planes(4, 1, 0, 1)*.98, np.array([0.])]
    if MELON: return find_aspect(N, target)
    rng = np.random.default_rng(N); best = None
    n0 = (N/0.62)**(1/3)
    for _ in range(60000 if N < 5000 else 25000):
        n = [int(round(n0 + (rng.integers(-2, 3) if N < 5000 else rng.integers(-1, 2)))) - 1 for _ in range(3)]
        p = [planes(k, r, o, s) for k, r, o, s in zip(n, R, rng.uniform(-.3, .3, 3), rng.uniform(.95, 1.0, 3))]
        c = cells(*p)
        if (c < 1).sum() != target: continue
        # prefer grids whose smallest sliver is not microscopic, and near-cubic cells
        q = (1 - c[c < 1].max()) - .004*np.ptp(n)
        if best is None or q > best[0]: best = (q, p)
    print(N, "score", best[0], [len(x) for x in best[1]]); return best[1]

def find_aspect(N, target):
    """as find(), but with cut counts proportional to the radii so pieces stay near-cubic"""
    rng = np.random.default_rng(target); best = None; k = R/np.prod(R)**(1/3); n0 = (N/0.60)**(1/3)*k
    tol = 0 if N < 5000 else 25; end = time.time()+(12 if N < 5000 else 25)
    while time.time() < end:
        n = [max(1, int(round(a*(rng.uniform(.75, 1.2) if N < 5000 else rng.uniform(.93, 1.07))))-1) for a in n0]
        p = [planes(c, r, o, s) for c, r, o, s in zip(n, R, rng.uniform(-.3, .3, 3), rng.uniform(.95, 1.0, 3))]
        c = cells(*p); got = (c < 1).sum()
        if abs(got-target) > tol: continue
        side = 2*R/(np.array(n)+1); q = (1-c[c < 1].max()) - .15*(side.max()/side.min()-1)
        if best is None or q > best[0]: best = (q, p)
    print(N, "score", best[0], [len(x) for x in best[1]], flush=True); return best[1]

def volume(ps):
    return sum(np.einsum('i,ki->', q[0], np.cross(q[1:-1], q[2:]))/6 for _, q in ps)

def sphere(nu, nv):
    polys = []
    th = np.linspace(0, np.pi, nv+1); ph = np.linspace(0, 2*np.pi, nu, endpoint=False)
    e = 2/POW if PINE else 1.; C = np.sign(np.cos(th))*abs(np.cos(th))**e; Sn = abs(np.sin(th))**e; Sn[[0, -1]] = 0
    P = lambda i, j: R*np.array([C[i], Sn[i]*np.cos(ph[j % nu]), Sn[i]*np.sin(ph[j % nu])])
    for i in range(nv):
        for j in range(nu):
            q = [P(i, j), P(i+1, j), P(i+1, j+1), P(i, j+1)]
            if i == 0: q = q[1:]
            if i == nv-1: q = [q[0], q[1], q[3]]
            q = np.array(q)
            if np.dot(np.cross(q[1]-q[0], q[2]-q[0]), q[0]) < 0: q = q[::-1]
            polys.append((0, q))
    return polys

XE = 1.0                                # the crown comes off here (first/last x cut)
def leaf(k, n=64, seg=12):
    """frames of one crown leaf: centre line, side vector, normal, half width, half thickness"""
    rng = np.random.default_rng(1000+k); u = k/(n-1.); a = k*2.39996+rng.normal(0, .06); er = np.array([0, np.cos(a), np.sin(a)]); et = np.array([0, -np.sin(a), np.cos(a)]); ex = np.array([1., 0, 0])
    L = (1.02-.50*u**1.2)*rng.uniform(.9, 1.05); s = np.linspace(0, 1, seg+1); phi = np.radians(4+30*u)+np.radians(12+58*u)*s**1.4
    ds = L/seg; x = XE-.02+.05*(1-u)+np.r_[0, np.cumsum(np.cos((phi[1:]+phi[:-1])/2))*ds]; r = .03+.27*u+np.r_[0, np.cumsum(np.sin((phi[1:]+phi[:-1])/2))*ds]
    c = x[:, None]*ex + r[:, None]*er; nrm = -np.sin(phi)[:, None]*ex + np.cos(phi)[:, None]*er; w = (.062+.022*u)*(1-s**2.2)**.9*(.75+.6*s*(1-s)*2)+.0015
    return c, et, nrm, w, .011*(1-.7*s)
def leaves(n=64):
    out = []
    for k in range(n):
        c, et, nr, w, h = leaf(k); fold = .45*w
        ring = np.stack([c+w[:, None]*et+fold[:, None]*nr, c+h[:, None]*nr, c-w[:, None]*et+fold[:, None]*nr, c-h[:, None]*nr], 1)
        ring[..., 2] = np.maximum(ring[..., 2], -R[2]+.012+.01*(k % 3)/3); ps = []
        for i in range(len(c)-1):
            for j in range(4): q = np.array([ring[i, j], ring[i, (j+1) % 4], ring[i+1, (j+1) % 4], ring[i+1, j]]); ps.append((3, q))
        out.append((np.sign(c[len(c)//2, 1]) or 1, ps))
    return out

def find_pine(N, pool):
    """body grid whose pieces left of XE number N-1; everything right of XE is the crown piece"""
    rng = np.random.default_rng(N); side0 = (np.prod(R)*4.6/N)**(1/3); best = []; end = time.time()+(6 if N < 5000 else 14); extra = 0 if N < 5000 else N//80
    while time.time() < end:
        sd = side0*rng.uniform(.88, 1.4); n = [max(2, int(round((R[0]+XE)/sd))), max(2, int(round(2*R[1]/sd*rng.uniform(.93, 1.07)))), max(2, int(round(2*R[2]/sd*rng.uniform(.93, 1.07))))]
        dx = (XE+R[0]*.99)/n[0]; px = XE-dx*np.arange(n[0]); px = px[px > -R[0]*.985][::-1]
        py, pz = [planes(k-1, r, o, s) for k, r, o, s in zip(n[1:], R[1:], rng.uniform(-.25, .25, 2), rng.uniform(.94, 1., 2))]
        c = cells(px, py, pz)[:-1]; got = (c < 1).sum()
        if abs(got-(N-1)-extra) > (0 if N < 5000 else 15): continue
        best.append((1-c[c < 1].max(), px, py, pz))
    best.sort(key=lambda b: -b[0]); print(N, "candidates", len(best)); return best

def pine_out(N, px, py, pz, pool):
    body = sphere(128, 64); lv = leaves()
    if N == 1: return [(0, 0, 0, body+sum((p for _, p in lv), []))]
    slabs = rec(body, 0, px); out = sum(pool.map(work, [(i, p, py, pz) for i, p in (slabs if N <= 4 else slabs[:-1])]), [])
    if N <= 4:
        for sy, ps in lv:
            for q in range(len(out)):
                if out[q][0] == len(px) and out[q][1] == (1 if sy > 0 else 0): out[q] = (*out[q][:3], out[q][3]+ps)
        return out
    if len(out) > N-1:
        vol = np.array(pool.map(volume, [o[3] for o in out], chunksize=500)); keep = np.sort(np.argsort(-vol)[:N-1]); print("  dropped", len(out)-N+1, f"slivers = {np.sort(vol)[:len(out)-N+1].sum()/vol.sum()*100:.5f}%"); out = [out[i] for i in keep]
    return out+[(len(px), len(py)//2, len(pz)//2, slabs[-1][1]+sum((p for _, p in lv), []))]

def dust(N):
    """1M+ pieces: no polygons, just the exact occupied cells of the cut grid (body + crown)"""
    tot = 3.05; lo = np.array([-R[0], -R[1], -R[2]]); hi = np.array([2.06, R[1], .80]); s = (tot/N)**(1/3); best = None
    LF = [leaf(k) for k in range(64)]
    def occ(s):
        n = np.ceil((hi-lo)/s).astype(int); p = [lo[a]+s*np.arange(1, n[a]) for a in range(3)]; near = []
        for a in range(3): e0 = lo[a]+s*np.arange(n[a]); e1 = e0+s; near.append(np.where((e0 < 0) & (e1 > 0), 0, np.minimum(abs(e0), abs(e1)))/R[a])
        c = (near[0][:, None, None]**POW + (near[1][None, :, None]**2+near[2][None, None]**2)**(POW/2)).astype('f4'); o = c < 1; g = np.zeros_like(o)
        for c_, et, nr, w, h in LF:                                    # voxelise the leaves
            m = int(np.linalg.norm(np.diff(c_, axis=0), axis=1).sum()/s*2.2); u = np.linspace(0, len(w)-1, m); I = lambda A: np.stack([np.interp(u, np.arange(len(w)), A[:, q]) for q in range(3)], 1)
            C, Nr, Wd, Hh = I(c_), I(nr), np.interp(u, np.arange(len(w)), w), np.interp(u, np.arange(len(w)), h); v = np.linspace(-1, 1, int(.2/s*1.3)); k = np.linspace(-1, 1, max(2, int(.022/s*2)))
            P = C[:, None, None]+(Wd[:, None]*v)[..., None, None]*et+((.45*Wd[:, None]*abs(v))[..., None]+(Hh[:, None]*(1-.8*abs(v)))[..., None]*k)[..., None]*Nr[:, None, None]
            P[..., 2] = np.maximum(P[..., 2], -R[2]+.01); q = ((P.reshape(-1, 3)-lo)/s).astype(int); q = q[((q >= 0) & (q < n)).all(1)]; g[q[:, 0], q[:, 1], q[:, 2]] = True
        return o, g & ~o, c, p
    a, b = s*.8, s*1.25
    for _ in range(12):
        m = (a+b)/2; o, g, c, p = occ(m); k = int(o.sum()+g.sum())
        if k >= N: a = m; best = (m, o, g, c, p, k)
        else: b = m
        if k >= N and k < N*1.002: break
    s, o, g, c, p, k = best; x = np.argwhere(o); order = np.argsort(-c[o])[:k-N]; x = x[order]; o[x[:, 0], x[:, 1], x[:, 2]] = False
    full = o | g; id_ = np.argwhere(full); assert len(id_) == N
    xy = full.any(2); cx = np.arange(1, full.shape[0]+1); A = np.logical_or.accumulate(xy[:, ::-1], 1)[:, ::-1]; indiv = np.r_[0, np.cumsum(xy.sum(0))]
    cy = [indiv[j]+A[:, j].sum() for j in range(1, xy.shape[1])]; B = np.logical_or.accumulate(full, 2); zt = np.cumsum(full.sum((0, 1))[::-1]); nz = full.shape[2]
    cz = [zt[k-1]+B[:, :, nz-1-k].sum() for k in range(1, nz)]; cnt = np.r_[cx, cy, cz].astype('i8'); assert cnt[-1] == N, cnt[-1]
    np.savez(f"{W}/d{N}.npz", op=(lo+s*(id_+.5)).astype('f4'), leaf=g[full], s=s, lo=lo, px=p[0], py=p[1], pz=p[2], cnt=cnt)
    print(N, "dust pieces", len(id_), "leaf", int(g.sum()), "dropped", k-N, "side %.5f" % s, "cuts", sum(map(len, p)), [len(q) for q in p], flush=True)

def split(polys, ax, d):
    """split a convex polyhedron; returns (below, above), capping the cut (mat 1)"""
    lo, hi, rim = [], [], []
    for m, q in polys:
        s = q[:, ax] - d; s[abs(s) < 1e-7] = 0
        if (s == 0).sum() == 2: rim += list(q[s == 0])      # plane runs exactly along an edge
        if (s <= 1e-9).all(): lo.append((m, q)); continue
        if (s >= -1e-9).all(): hi.append((m, q)); continue
        a, b = [], []; n = len(q)
        for i in range(n):
            j = (i+1) % n
            if s[i] <= 0: a.append(q[i])
            if s[i] >= 0: b.append(q[i])
            if s[i] == 0: rim.append(q[i])
            if s[i]*s[j] < 0:
                x = q[i] + (q[j]-q[i])*(s[i]/(s[i]-s[j])); x[ax] = d
                a.append(x); b.append(x); rim.append(x)
        if len(a) > 2: lo.append((m, np.array(a)))
        if len(b) > 2: hi.append((m, np.array(b)))
    if len(rim) > 2:
        r = np.array(rim); u, v = [k for k in range(3) if k != ax]
        c = r.mean(0); r = r[np.argsort(np.arctan2(r[:, v]-c[v], r[:, u]-c[u]))]
        keep = np.linalg.norm(r - np.roll(r, 1, 0), axis=1) > 1e-7; r = r[keep]
        if len(r) > 2:
            f = np.cross(r[1]-r[0], r[2]-r[0])
            if len(r) > 3: f = sum(np.cross(r[i]-c, r[(i+1) % len(r)]-c) for i in range(len(r)))
            if f[ax] < 0: r = r[::-1]
            lo.append((1, r)); hi.append((1, r[::-1]))
    return lo, hi

def rec(polys, ax, ps, base=0):
    """balanced slicing -> [(slab index, polys)]"""
    if not polys: return []
    if len(ps) == 0: return [(base, polys)]
    k = len(ps)//2; a, b = split(polys, ax, ps[k])
    return rec(a, ax, ps[:k], base) + rec(b, ax, ps[k+1:], base+k+1)

def work(a):
    i, polys, py, pz = a
    return [(i, j, k, p) for j, q in rec(polys, 1, py) for k, p in rec(q, 2, pz)]

def stage(N, pool, target=None, tries=0):
    if N >= 1000000: return dust(N)
    drop = MELON and N >= 5000          # big grids: cut a few extra, then discard the thinnest invisible slivers
    if PINE:
        if N <= 4: cand = [(0, np.zeros(0) if N < 4 else np.array([0.]), np.array([0.]) if N > 1 else np.zeros(0), np.zeros(0))]
        else: cand = find_pine(N, pool)
        for _, px, py, pz in cand[:40]:
            out = pine_out(N, px, py, pz, pool)
            if len(out) == N: break
    if not PINE: px, py, pz = find(N, target or (N+N//160 if drop else None))
    if not PINE:
        nu, nv = (128, 64) if N < 5000 or MELON else (96, 48)
        slabs = rec(sphere(nu, nv), 0, px)
        out = sum(pool.map(work, [(i, p, py, pz) for i, p in slabs]), [])
    if drop and len(out) > N:
        vol = np.array(pool.map(volume, [o[3] for o in out], chunksize=500)); keep = np.sort(np.argsort(-vol)[:N])
        gone = np.sort(vol)[:len(out)-N]; print(f"  dropped {len(gone)} slivers = {gone.sum()/vol.sum()*100:.5f}% of the fruit"); out = [out[i] for i in keep]
    if len(out) != N and tries < 12 and not PINE:   # facets lose a few slivers: aim higher and re-cut
        print("  got", len(out), "-> retry", flush=True)
        return stage(N, pool, (target or N) + N - len(out), tries+1)
    V, off, mat, pid, idx, cen = [], [], [], [], [], []
    for n, (i, j, k, ps) in enumerate(out):
        idx.append((i, j, k)); allv = np.concatenate([q for _, q in ps])
        cen.append((allv.min(0)+allv.max(0))/2)
        for m, q in ps: V.append(q); off.append(len(q)); mat.append(m); pid.append(n)
    print(N, "pieces:", len(out), "cuts:", len(px)+len(py)+len(pz), "polys:", len(V), "verts:", sum(off), flush=True)
    np.savez(f"{W}/s{N}.npz", v=np.concatenate(V).astype('f4'), n=np.array(off), mat=np.array(mat), pid=np.array(pid),
             idx=np.array(idx), cen=np.array(cen), px=px, py=py, pz=pz)
    assert len(out) == N, (N, len(out))

if __name__ == "__main__":
    os.makedirs(W, exist_ok=True)
    with Pool(4) as pool:
        for N in (map(int, sys.argv[1:]) if sys.argv[1:] else TARGETS): stage(N, pool)
