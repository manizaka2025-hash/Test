"""Botanical generators -> real leaf geometry, instanced."""
from core import *

def unit(a): return a/np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)

def leaves(name, P, D, L, W, mat, droop=.15, cup=.18, roll=None, U=None, rnd=None):
    """n leaves: 5 verts / 4 tris, creased midrib and curved tip."""
    n = len(P); D = unit(D); L = np.broadcast_to(L, n)[:, None]; W = np.broadcast_to(W, n)[:, None]
    U = np.tile([0, 0, 1.], (n, 1)) + NP.normal(0, .45, (n, 3)) if U is None else U
    S = unit(np.cross(D, U)); N = np.cross(S, D)
    b = P; l = P + D*L*.45 - S*W/2 + N*W*cup; r = P + D*L*.45 + S*W/2 + N*W*cup; m = P + D*L*.5; t = P + D*L + np.array([0, 0, -1.])*L*droop
    V = np.stack([b, l, r, m, t], 1).reshape(-1, 3); k = np.arange(n)[:, None]*5
    F = np.concatenate([k+[0, 3, 1], k+[0, 2, 3], k+[1, 3, 4], k+[3, 2, 4]])
    rn = NP.random(n) if rnd is None else rnd
    return obj(name, npmesh(name, V, F, {"rnd": np.repeat(rn, 5)}), mat)

def tubemesh(branches, mat, name="wood", sides=None, rough=0):
    V, F = [], []
    for pts, rad in branches:
        k = sides or (14 if rad[0] > .08 else 8 if rad[0] > .02 else 4); b = len(V); n = len(pts)
        for i in range(n):
            d = Vector(pts[min(i+1, n-1)]) - Vector(pts[max(i-1, 0)]); q = d.to_track_quat('Z', 'Y')
            for j in range(k):
                a = 2*pi*j/k; rr = rad[i]*(1+rough*(math.sin(3*a+i*.7)+.6*math.sin(5*a-i*.45)))
                V.append(Vector(pts[i]) + q @ Vector((rr*math.cos(a), rr*math.sin(a), 0)))
        for i in range(n-1):
            for j in range(k): F.append((b+i*k+j, b+i*k+(j+1) % k, b+(i+1)*k+(j+1) % k, b+(i+1)*k+j))
    return obj(name, npmesh(name, V, F), mat)

def tree(name, seed, trunk=1.2, r0=.16, lens=(1.3, .9, .55, .32), kids=(5, 5, 6, 5), spread=.75, up=.25, twist=.25, leaf=(.05, .012), nleaf=40, mat='l_olive', stems=1, fruit=None, wood_rough=.12, droop=.15, lw=.0):
    rg = random.Random(seed); br, LP, LD = [], [], []; tips = []
    def grow(p, d, L, r, lv):
        n = 7 if lv == 0 else 5; pts = [p.copy()]; rad = [r*(1.35 if lv == 0 else 1)]; q = p.copy(); d = d.copy()
        for i in range(n):
            d = (d + Vector((rg.gauss(0, twist), rg.gauss(0, twist), rg.gauss(0, twist*.6)+up*.22))*(.45)).normalized(); q = q + d*L/n
            pts.append(q.copy()); rad.append(r*(1-.45*(i+1)/n) if lv < len(kids) else r*(1-.8*(i+1)/n))
        br.append((pts, rad))
        if lv >= len(kids):
            for i in range(nleaf):
                t = rg.random()*.98*n; j = int(t); a = pts[j].lerp(pts[j+1], t-j)
                LP.append(a); LD.append(d*.7 + Vector((rg.gauss(0, 1), rg.gauss(0, 1), rg.gauss(0, .7)-lw))); 
            tips.append(q); return
        for i in range(kids[lv]):
            t = (rg.uniform(.35, 1) if lv else rg.uniform(.7, 1))*n; j = min(int(t), n-1); a = pts[j].lerp(pts[j+1], t-j)
            az = 2*pi*(i+rg.random()*.7)/kids[lv]; o = d.orthogonal().normalized(); o.rotate(d.to_track_quat('Z', 'Y').__class__(d, az))
            nd = (d*(1-spread*.55) + o*spread*rg.uniform(.7, 1.25)).normalized()
            grow(a, nd, lens[lv]*rg.uniform(.7, 1.25), rad[j]*rg.uniform(.42, .62), lv+1)
    for s in range(stems):
        a = 2*pi*s/max(stems, 1)+seed; o = Vector((math.cos(a), math.sin(a), 0))*(r0*.9 if stems > 1 else 0)
        grow(o, Vector((o.x*1.6, o.y*1.6, 1)).normalized(), trunk*rg.uniform(.85, 1.15), r0*(1 if stems == 1 else .72), 0)
    with asset(name):
        tubemesh(br, 'bark', name+"_w", rough=wood_rough)
        P, D = np.array(LP), np.array(LD); n = len(P)
        leaves(name+"_l", P, D, NP.uniform(.7, 1.25, n)*leaf[0], NP.uniform(.8, 1.2, n)*leaf[1], mat, droop)
        if fruit:
            m, rad, cnt = fruit
            for i, q in enumerate(rg.sample(tips, min(cnt, len(tips)))): ball(q.x, q.y, q.z-rad*1.3, rad*rg.uniform(.85, 1.1), m, n=12)
    # joined prefab for scatter
def join_asset(src, dst):
    """Join a prefab into one object so it can be a scatter child of collection dst."""
    objs = list(bpy.data.collections[src].objects); bm_all = []
    c = coll(dst, False); mats = []; V, F3, F4, A, mi3, mi4 = [], [], [], [], [], []; off = 0
    for o in objs:
        me = o.data if o.type == 'MESH' else bpy.data.meshes.new_from_object(o)
        mw = np.array(o.matrix_basis); v = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3]
        a = np.zeros(len(v), np.float32)
        if "rnd" in me.attributes: me.attributes["rnd"].data.foreach_get("value", a)
        k = len(mats); mats.append(me.materials[0])
        me.calc_loop_triangles(); t = np.empty(len(me.loop_triangles)*3, np.int32); me.loop_triangles.foreach_get("vertices", t); t = t.reshape(-1, 3)
        V.append(v); A.append(a); F3.append(t+off); mi3.append(np.full(len(t), k, np.int32)); off += len(v)
    me = npmesh(dst+"_"+src, np.concatenate(V), np.concatenate(F3), {"rnd": np.concatenate(A)})
    for m in mats: me.materials.append(m)
    mi = np.concatenate(mi3); 
    if len(mi) == len(me.polygons): me.polygons.foreach_set("material_index", mi)
    o = bpy.data.objects.new(me.name, me); c.objects.link(o); return o

def cypress(name, seed, H=9, Rm=.75, n=90000):
    rg = np.random.default_rng(seed); t = rg.beta(1.05, 1.35, n); a = rg.uniform(0, 2*pi, n)
    prof = Rm*np.power(np.clip(t*5+.35, 0, 1), .6)*np.power(np.clip(1-t, 0, 1), .62)
    lob = 1+.13*np.sin(a*3+t*17+seed)+.10*np.sin(a*5-t*31)+.07*np.sin(a*9+t*60)
    r = prof*lob*(1-.38*rg.random(n)**2.2); P = np.c_[r*np.cos(a), r*np.sin(a), .25+t*H]
    D = np.c_[np.cos(a)*.42, np.sin(a)*.42, np.ones(n)] + rg.normal(0, .28, (n, 3))
    with asset(name):
        leaves(name+"_l", P, D, rg.uniform(.07, .16, n), rg.uniform(.014, .024, n), 'l_cypress', -.05, .3)
        core = [(0, .2)]+[(Rm*.66*min(1, x*5+.35)**.6*(1-x)**.62, .25+x*H) for x in np.linspace(0, .97, 24)]; o = lathe(core, 'l_core', n=20); o.name = name+"_c"
        cyl(0, 0, 0, .11, .6, 'bark')

def palm(name, seed, H=6.5, fronds=58, FL=2.9):
    rg = random.Random(seed); P, D, U, L, W, Rn = [], [], [], [], [], []; ra = []
    lean = rg.uniform(-.3, .3)
    for f in range(fronds):
        az = f*2.39996+rg.uniform(-.12, .12); e = f/fronds; el = math.radians(82-e*118+rg.uniform(-6, 6)); ln = FL*rg.uniform(.85, 1.1)*(.62+.38*min(1, e*3))
        p = Vector((lean+.14*math.cos(az), .14*math.sin(az), H+.25-e*.35)); pts = [p.copy()]; seg = 16; a = el; rnd = min(.93, .15+.7*rg.random()) if e < .93 else 1
        for i in range(seg): 
            p = p + Vector((math.cos(az)*math.cos(a), math.sin(az)*math.cos(a), math.sin(a)))*ln/seg; pts.append(p.copy()); a -= math.radians(4.6*(i/seg+.35)*1.5)
        ra.append((pts, [.026*(1-.88*i/seg) for i in range(seg+1)])); sd = Vector((-math.sin(az), math.cos(az), 0))
        for i in range(74):
            u = (.13+.87*i/74)*seg; j = min(int(u), seg-1); q = pts[j].lerp(pts[j+1], u-j); t = (pts[j+1]-pts[j]).normalized(); up = sd.cross(t); up *= 1 if up.z > 0 else -1
            for sgn in (-1, 1):
                d = t*.62+sd*sgn*.85+up*(.42*rg.uniform(.6, 1.2)); P.append(q); D.append(d); U.append(up); k = math.sin(pi*min(1, .16+.88*i/74))**.6; L.append(.50*k*rg.uniform(.9, 1.1)); W.append(.030); Rn.append(rnd)
    with asset(name):
        tubemesh(ra, 'l_palm', name+"_r", 5); leaves(name+"_l", np.array(P), np.array(D), np.array(L), np.array(W), 'l_palm', .22, .35, U=np.array(U), rnd=np.array(Rn))
        trunk = [([Vector((lean*(z/H)**2, 0, z)) for z in np.linspace(-.1, H+.1, 30)], [.24+.10*math.exp(-z*2)+.015*math.sin(z*9) + (.07 if z > H-.8 else 0) for z in np.linspace(0, H, 30)])]
        tubemesh(trunk, 'bark_palm', name+"_t", 20)
        V, F = [], []; rows = int(H/.085)                                     # boot scars
        for i in range(rows):
            z = i*.085+.05
            for j in range(9):
                a = 2*pi*(j+.5*(i % 2))/9+rg.uniform(-.05, .05); r = .245+.10*math.exp(-z*2)+(.07 if z > H-.8 else 0); cx = lean*(z/H)**2; w = .15; b = len(V); o = rg.uniform(.03, .06)*(1.8 if z > H-1 else 1)
                for da, dz, dr in ((-w*1.6, 0, 0), (w*1.6, 0, 0), (.0, -.03, .012), (-w, .10, o), (w, .10, o), (0, .115, o+.012)): V.append((cx+(r+dr)*math.cos(a+da), (r+dr)*math.sin(a+da), z+dz))
                F += [(b, b+2, b+5), (b, b+5, b+3), (b+2, b+1, b+4), (b+2, b+4, b+5)]
        obj(name+"_b", npmesh(name+"_b", V, F, smooth=False), 'bark_palm')

def blob_leaves(name, seed, rx, ry, rz_, n, L, W, mat, box=False, z0=0, shell=.35, lump=.06):
    rg = np.random.default_rng(seed)
    if box:
        f = rg.integers(0, 5, n); q = rg.uniform(-1, 1, (n, 3)); ax = np.array([0, 0, 1, 1, 2])[f]; sg = np.array([1, -1, 1, -1, 1])[f]; q[np.arange(n), ax] = sg*(1-shell*rg.random(n)**2)
        nr = np.zeros((n, 3)); nr[np.arange(n), ax] = sg; P = q*[rx, ry, rz_] + [0, 0, rz_]
    else:
        nr = unit(rg.normal(0, 1, (n, 3))); P = nr*(1-shell*rg.random(n)**2)[:, None]*[rx, ry, rz_] + [0, 0, rz_]
    P = P + nr*(lump*(np.sin(P[:, 0]*9+seed)+np.sin(P[:, 1]*11+2)+np.sin(P[:, 2]*10)))[:, None]*.5; P[:, 2] = np.maximum(P[:, 2], .01)+z0
    return leaves(name, P, nr*.8+rg.normal(0, .65, (n, 3))+[0, 0, .3], rg.uniform(.7, 1.3, n)*L, rg.uniform(.8, 1.2, n)*W, mat, .1)

def boug(name, seed, rx=.8, ry=.45, rz_=.7, n=5200, frac=.62, hang=.0):
    rg = np.random.default_rng(seed); th = unit(rg.normal(0, 1, (n, 3))); k = 26; c = unit(rg.normal(0, 1, (k, 3)))*rg.uniform(.35, 1, (k, 1))*[rx, ry, rz_]; w = rg.integers(0, k, n)
    P = c[w] + th*rg.uniform(.3, 1, (n, 1))*[.30, .24, .26]; P[:, 2] -= hang*np.abs(rg.normal(0, .35, n)); cb = rg.random(k) < frac+.1
    isb = np.where(cb[w], rg.random(n) < .85, rg.random(n) < .18); D = th+rg.normal(0, .5, (n, 3))
    with asset(name):
        Q, E = P[isb], D[isb]; Q3 = np.repeat(Q, 3, 0); E3 = np.repeat(E, 3, 0)+rg.normal(0, .8, (len(Q)*3, 3)); leaves(name+"_f", Q3, E3, rg.uniform(.028, .042, len(Q3)), .028, 'l_boug', .1, .35, rnd=np.repeat(rg.random(len(Q)), 3))
        leaves(name+"_l", P[~isb], D[~isb], rg.uniform(.04, .07, (~isb).sum()), .032, 'l_box', .15)
        tubes([[Vector((0, 0, -rz_*.8)), Vector(q*.6), Vector(q)] for q in c], .006, 'bark', 1)

def lavender(name, seed):
    rg = np.random.default_rng(seed); n = 150; a = rg.uniform(0, 2*pi, n); tl = rg.uniform(.1, .62, n); h = rg.uniform(.42, .62, n)
    tip = np.c_[np.cos(a)*tl*h, np.sin(a)*tl*h, h*(1-.35*tl)]; D = unit(tip)
    with asset(name):
        m = 900; b = rg.integers(0, n, m); u = rg.uniform(.02, .55, m)[:, None]; leaves(name+"_g", tip[b]*u, D[b]+rg.normal(0, .35, (m, 3)), rg.uniform(.05, .09, m), .006, 'l_lavg', .05)
        leaves(name+"_s", tip*.3, D, h*.72, .003, 'l_lavg', .0)
        m = 34; b = np.repeat(np.arange(n), m); u = rg.uniform(.80, 1.04, n*m)[:, None]; leaves(name+"_f", tip[b]*u, D[b]*.7+rg.normal(0, .8, (n*m, 3)), .012, .007, 'l_lav', 0, rnd=np.repeat(rg.random(n), m))

def agave(name, seed, s=.55, mat='l_agave', n=46):
    rg = random.Random(seed); V, F, A = [], [], []
    for i in range(n):
        az = i*2.39996; e = i/n; el = math.radians(82-66*e**.8+rg.uniform(-4, 4)); L = s*(.55+.5*e)*rg.uniform(.9, 1.1); b = len(V); r = rg.random(); a = el; p = Vector((0, 0, .04)); sd = Vector((-math.sin(az), math.cos(az), 0))
        for j in range(9):
            t = j/8; w = s*.105*(math.sin(pi*(.18+.80*t))**.8)*(1-t**4) if j < 8 else 0; d = Vector((math.cos(az)*math.cos(a), math.sin(az)*math.cos(a), math.sin(a))); nn = sd.cross(d); nn *= 1 if nn.z > 0 else -1
            V += [p-sd*w+nn*w*.5, p-nn*w*.12, p+sd*w+nn*w*.5]; A += [r]*3; p = p+d*L/8; a += math.radians(3)
        for j in range(8): q = b+j*3; F += [(q, q+1, q+4, q+3), (q+1, q+2, q+5, q+4)]
    with asset(name): obj(name, npmesh(name, V, F, {"rnd": A}), mat)

def fern_fig(name, seed, n=120, H=1.9):
    """Fiddle-leaf fig, for interiors."""
    rg = random.Random(seed); br, P, D = [], [], []
    for s in range(3):
        a = s*2.1; pts = [Vector((.03*math.cos(a), .03*math.sin(a), 0))]; h = H*rg.uniform(.75, 1)
        for i in range(8): pts.append(pts[-1]+Vector((.05*math.cos(a)+rg.gauss(0, .015), .05*math.sin(a)+rg.gauss(0, .015), h/8)))
        br.append((pts, [.016-.0012*i for i in range(9)]))
        for i in range(n//3): t = 2.2+5.7*i/(n/3); j = min(7, int(t)); q = pts[j].lerp(pts[j+1], t-j); z = i*2.4; P.append(q); D.append((math.cos(z), math.sin(z), rg.uniform(.15, .8)))
    P, D = np.array(P), unit(np.array(D)); V, F, A = [], [], []
    for p, d in zip(P, D):                                     # broad lyrate leaf grid
        S = unit(np.cross(d, [0, 0, 1])); N = np.cross(S, d); L = rg.uniform(.22, .34); b = len(V); r = rg.random()
        for i in range(9):
            t = i/8; w = L*.34*(math.sin(pi*t**.75)**.7)*(1-.35*math.exp(-((t-.42)/.12)**2)); c = p+d*L*(.12+t)-np.array([0, 0, 1])*L*.38*t*t
            for k in (-1, -.5, 0, .5, 1): V.append(c+S*w*k+N*(abs(k)*w*.28+.006*math.sin(t*22+k*3))); A.append(r)
        for i in range(8):
            for k in range(4): q = b+i*5+k; F.append((q, q+1, q+6, q+5))
    with asset(name): tubemesh(br, 'bark', name+"_w"); obj(name+"_l", npmesh(name+"_l", V, F, {"rnd": A}), 'l_fig')

def grass_patch(i, n=7600):
    rg = np.random.default_rng(100+i); P = np.c_[rg.uniform(-.56, .56, (n, 2)), np.zeros(n)]; a = rg.uniform(0, 2*pi, n); h = rg.gamma(9, .0052, n)+.012; ln = rg.uniform(.15, .8, n)*h; w = rg.uniform(.0018, .0036, n)
    d = np.c_[np.cos(a), np.sin(a), np.zeros(n)]; s = np.c_[-np.sin(a), np.cos(a), np.zeros(n)]*w[:, None]; z = np.array([0, 0, 1.])
    m = P+d*(ln*.3)[:, None]+z*(h*.6)[:, None]; t = P+d*ln[:, None]+z*h[:, None]
    V = np.stack([P-s, P+s, m-s*.8, m+s*.8, t], 1).reshape(-1, 3); k = np.arange(n)[:, None]*5; F = np.concatenate([k+[0, 1, 3], k+[0, 3, 2], k+[2, 3, 4]])
    obj(f"grass{i}", npmesh(f"grass{i}", V, F, {"rnd": np.repeat(rg.random(n), 5)}), 'grass')

def build_all():
    for i in range(3): tree(f"olive{i}", 11+i, 1.15, .19, (1.15, .85, .6, .38), (4, 5, 6, 5), .8, .15, .42, (.072, .017), 120, 'l_olive', stems=2+(i % 2), wood_rough=.2, droop=.05)
    for i in range(2): tree(f"citrus{i}", 31+i, .8, .07, (.75, .55, .38, .25), (5, 5, 5, 5), .85, .2, .22, (.085, .042), 40, 'l_citrus', fruit=(('orange', 'lemon')[i], .037 if i == 0 else .03, 80))
    for i in range(3): tree(f"shade{i}", 51+i, 2.6, .26, (2.7, 1.9, 1.15, .6), (6, 5, 6, 6), .78, .22, .2, (.125, .056), 105, 'l_tree', wood_rough=.07, lw=.25)
    for i in range(3): cypress(f"cypress{i}", 5+i, 8.5+i*1.1, .72+.06*i)
    for i in range(2): palm(f"palm{i}", 3+i, 6.2+1.3*i)
    for i in range(3): boug(f"boug{i}", 21+i)
    boug("bougtop", 29, 1.1, .7, .28, 6500, .66, .9)
    for i in range(3): lavender(f"lav{i}", 41+i)
    for i in range(2): agave(f"agave{i}", 61+i, .5+.15*i)
    fern_fig("fig", 71)
    with asset("boxball"): blob_leaves("bb", 1, .42, .42, .40, 15000, .026, .016, 'l_box'); ball(0, 0, .4, .36, 'l_core')
    with asset("hedge"): blob_leaves("hd", 2, .55, .32, .45, 19000, .034, .02, 'l_box', True, lump=.03); box(0, 0, 0, 1.0, .52, .82, 'l_core', .05)
    with asset("hedgetall"): blob_leaves("ht", 3, .56, .42, 1.15, 26000, .06, .032, 'l_citrus', True, lump=.06); box(0, 0, 0, 1.02, .64, 2.1, 'l_core', .05)
    with asset("rosew"): blob_leaves("rw", 4, .42, .42, .36, 3800, .045, .03, 'l_box', lump=.12); blob_leaves("rf", 5, .45, .45, .39, 900, .045, .04, 'l_white', shell=.05, lump=.12)
    with asset("herb"): blob_leaves("he", 6, .18, .18, .15, 700, .05, .025, 'l_box', lump=.05)
    with asset("grassset"):
        for i in range(4): grass_patch(i)
    for k, names in {"S_olive": ["olive0", "olive1", "olive2"], "S_shade": ["shade0", "shade1", "shade2"], "S_cyp": ["cypress0", "cypress1", "cypress2"], "S_cit": ["citrus0", "citrus1"], "S_lav": ["lav0", "lav1", "lav2"], "S_hedge": ["hedge"], "S_hedgetall": ["hedgetall"], "S_boug": ["boug0", "boug1", "boug2"], "S_bougtop": ["bougtop"], "S_rose": ["rosew"]}.items():
        for nm in names:
            join_asset(nm, k)
            if nm not in ("citrus1", "lav0", "boxball"):                # source no longer needed -> keep the .blend small
                for o in list(bpy.data.collections[nm].objects): d = o.data; bpy.data.objects.remove(o); (bpy.data.meshes if isinstance(d, bpy.types.Mesh) else bpy.data.curves).remove(d)
                bpy.data.collections.remove(bpy.data.collections[nm])
