"""Cut a convex orange into an EXACT number of pieces with axis-aligned planes.
Writes one npz per stage: polygon soup (unshared verts), piece ids, cut planes."""
import numpy as np, sys, os, time
from multiprocessing import Pool
W = os.environ.get("ORANGE_WORK", "work")
FRUIT = os.environ.get("FRUIT", "orange")
MELON = FRUIT == "watermelon"
R = np.array([1.36, 1.0, .97]) if MELON else np.array([1.0, 1.0, 0.95])     # ellipsoid radii; stem axis = X
TARGETS = [2, 4, 100, 1000, 10000, 50000] if MELON else [2, 4, 50, 500, 1000, 10000]

def cells(px, py, pz):
    """occupied grid cells (analytic: nearest point of the cell to the centre is inside)"""
    def near(p, r):
        e = np.concatenate([[-r], p, [r]]); lo, hi = e[:-1], e[1:]
        return np.where((lo < 0) & (hi > 0), 0, np.minimum(abs(lo), abs(hi))) / r
    nx, ny, nz = near(px, R[0]), near(py, R[1]), near(pz, R[2])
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
    P = lambda i, j: R*np.array([np.cos(th[i]), np.sin(th[i])*np.cos(ph[j % nu]), np.sin(th[i])*np.sin(ph[j % nu])])
    for i in range(nv):
        for j in range(nu):
            q = [P(i, j), P(i+1, j), P(i+1, j+1), P(i, j+1)]
            if i == 0: q = q[1:]
            if i == nv-1: q = [q[0], q[1], q[3]]
            q = np.array(q)
            if np.dot(np.cross(q[1]-q[0], q[2]-q[0]), q[0]) < 0: q = q[::-1]
            polys.append((0, q))
    return polys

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
    drop = MELON and N >= 5000          # big grids: cut a few extra, then discard the thinnest invisible slivers
    px, py, pz = find(N, target or (N+N//160 if drop else None))
    nu, nv = (128, 64) if N < 5000 or MELON else (96, 48)
    slabs = rec(sphere(nu, nv), 0, px)
    out = sum(pool.map(work, [(i, p, py, pz) for i, p in slabs]), [])
    if drop and len(out) > N:
        vol = np.array(pool.map(volume, [o[3] for o in out], chunksize=500)); keep = np.sort(np.argsort(-vol)[:N])
        gone = np.sort(vol)[:len(out)-N]; print(f"  dropped {len(gone)} slivers = {gone.sum()/vol.sum()*100:.5f}% of the fruit"); out = [out[i] for i in keep]
    if len(out) != N and tries < 12:   # facets lose a few slivers: aim higher and re-cut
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
