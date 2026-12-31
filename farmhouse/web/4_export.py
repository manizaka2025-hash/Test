"""Step 4: compact binary for the viewer.  python 4_export.py villa.blend work_dir out_dir      (needs scipy, pillow)"""
import bpy, bmesh, sys, json, math, time, numpy as np
from mathutils import Matrix, Euler, Vector
from mathutils.bvhtree import BVHTree
from scipy.spatial import cKDTree
villa, d, out = sys.argv[1:4]; t0 = time.time(); rg = np.random.default_rng(3); log = lambda *a: print(f"[{time.time()-t0:5.1f}]", *a, flush=True)
bpy.ops.wm.open_mainfile(filepath=villa); doors = [(o.instance_collection.name, *[round(x, 3) for x in o.matrix_world.translation], round(o.matrix_world.to_euler().z, 3)) for o in bpy.context.scene.objects if o.name.startswith(('i_french', 'i_oak'))]
bpy.ops.wm.open_mainfile(filepath=d+'/web2.blend'); log('open')
blob, man = bytearray(), {'meshes': [], 'inst': []}
def put(a):
    while len(blob) % 4: blob.append(0)
    o = len(blob); blob.extend(a.tobytes()); return [o, a.size]
yup = lambda a: np.c_[a[:, 0], a[:, 2], -a[:, 1]]
def arrays(me):
    me.calc_loop_triangles(); g = lambda c, k, n, t='f': (lambda a: (c.foreach_get(k, a), a.reshape(-1, n) if n > 1 else a)[1])(np.empty(len(c)*n, t))
    return dict(V=g(me.vertices, 'co', 3), LV=g(me.loops, 'vertex_index', 1, 'i'), N=g(me.corner_normals, 'vector', 3), T=g(me.loop_triangles, 'loops', 3, 'i'), TM=g(me.loop_triangles, 'material_index', 1, 'i'))
enc = lambda L: np.sqrt(np.clip(L, 0, 30)/(np.clip(L, 0, 30)+.25))          # HDR light → 8 bit; viewer: t=e²; L=.25t/(1-t)
srgb = lambda c: np.clip(c, 0, 1)**(1/2.2)
MR = dict(brass=(.28, 1), bronze=(.42, .85), chrome=(.12, 1), copper=(.5, 1), steel=(.48, 1), iron=(.5, .6), mirror=(.03, 1), calacatta=(.18, 0), nero=(.15, 0), viola=(.18, 0), emperador=(.18, 0), floor_stone=(.38, 0), stone_in=(.4, 0), oak_floor=(.38, 0), oak=(.5, 0), oak_z=(.5, 0), walnut=(.42, 0), walnut_z=(.42, 0), ceramic=(.14, 0), basin=(.3, 0), cab=(.45, 0), leather=(.42, 0), mosaic=(.15, 0), screen=(.08, 0), black=(.4, 0), white_lacq=(.35, 0), egg=(.5, 0), travertine=(.62, 0), limestone=(.75, 0))
DET = dict(gravel_base=1, plaster=2, plaster_warm=2, boucle=3, terracotta=2, limestone=2, travertine=2, linen=3, linen_blue=3, linen_grey=3, linen_olive=3, linen_rust=3, linen_sand=3, linen_white=3, outdoor=3, throw=3, towel=3, rug=3, soil=1)
def emit(name, P, N, T, extra, **info):
    """extra: dict attr -> (array, normalised). Weld identical corners, quantise."""
    lo, hi = P.min(0), P.max(0); sp = np.maximum(hi-lo, 1e-4); q = np.round((P-lo)/sp*65535).astype(np.uint16); n = np.round(np.clip(N, -1, 1)*127).astype(np.int8)
    rec = np.concatenate([q.view(np.uint8).reshape(len(q), -1), n.view(np.uint8)]+[a.reshape(len(q), -1).copy().view(np.uint8).reshape(len(q), -1) for a in extra.values()], 1); rec = np.ascontiguousarray(rec); _, ix, inv = np.unique(rec.view([('', rec.dtype)]*rec.shape[1]).ravel(), return_index=True, return_inverse=True)
    T = inv[T].reshape(-1, 3); T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]; nv = len(ix)
    order = np.full(nv, -1); f = T.ravel(); u, first = np.unique(f, return_index=True); u = u[np.argsort(first)]; order[u] = np.arange(len(u)); ix = ix[u]; T = order[T]; nv = len(u)
    pad = lambda a: np.concatenate([a, np.zeros((len(a), 1), a.dtype)], 1)
    e = dict(name=name, lo=lo.tolist(), sp=sp.tolist(), n=nv, tris=len(T), pos=put(pad(q[ix])), nor=put(pad(n[ix])), idx=put(T.astype(np.uint32 if nv > 65535 else np.uint16)), i32=nv > 65535, attr={}, **info)
    for k, a in extra.items():
        a = a[ix]; w = a.shape[1]; a = pad(a) if w == 3 else a; e['attr'][k] = put(a)+[a.shape[1], a.dtype.name]
    man['meshes'].append(e); log(name, 'verts', nv, 'tris', len(T)); return e
def rm(me, A):
    m = [x.name for x in me.materials]; t = np.array([[MR.get(x, (.85, 0))[0]*255, MR.get(x, (.85, 0))[1]*255, DET.get(x, 0)*60, 255 if x == 'mirror' else 0] for x in m]).astype(np.uint8); L = np.zeros((len(A['LV']), 4), np.uint8); L[A['T'].ravel()] = np.repeat(t[A['TM']], 3, 0); return L
def stitch(P, N, T, ex, lim=.2):
    """Split triangles whose open edges have other vertices lying on them (T-junctions show as light leaks)."""
    for it in range(4):
        _, w = np.unique(np.round(P, 4), axis=0, return_inverse=True); w = w.ravel(); E = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); tri = np.tile(np.arange(len(T)), 3); opp = np.concatenate([T[:, 2], T[:, 0], T[:, 1]]); W = np.sort(w[E], 1); _, inv, cnt = np.unique(W[:, 0].astype(np.int64)*(w.max()+1)+W[:, 1], return_inverse=True, return_counts=True); op = cnt[inv.ravel()] == 1
        bv = np.unique(E[op]); _, k = np.unique(w[bv], return_index=True); Q = P[bv[k]]; L = np.linalg.norm(P[E[:, 1]]-P[E[:, 0]], axis=1); c = np.where(op & (L > lim))[0]; tree = cKDTree(Q); done = set(); newT = []; kill = []; add = {q: [] for q in ('P', 'N')}; adx = {q: [] for q in ex}; n0 = len(P); n = n0
        for e in c:
            if tri[e] in done: continue
            a, b, o = E[e, 0], E[e, 1], opp[e]; d = P[b]-P[a]; l = L[e]; cand = Q[tree.query_ball_point((P[a]+P[b])/2, l/2+.001)]; t = (cand-P[a])@d/l/l; dist = np.linalg.norm(cand-P[a]-t[:, None]*d, axis=1); t = np.unique(np.round(t[(dist < .0012) & (t*l > .002) & ((1-t)*l > .002)], 5))
            if not len(t): continue
            done.add(tri[e]); kill.append(tri[e]); ids = [a]
            for x in t:
                add['P'].append(P[a]+x*d); add['N'].append(N[a]*(1-x)+N[b]*x)
                for q in ex: adx[q].append((ex[q][a].astype(float)*(1-x)+ex[q][b].astype(float)*x).round().astype(ex[q].dtype) if q == 'uv' else ex[q][a])
                ids.append(n); n += 1
            ids.append(b); newT += [(ids[i], ids[i+1], o) for i in range(len(ids)-1)]
        if not kill: break
        P = np.concatenate([P, np.array(add['P'], P.dtype)]); N = np.concatenate([N, np.array(add['N'], N.dtype)]); ex = {q: np.concatenate([ex[q], np.array(adx[q], ex[q].dtype)]) for q in ex}; m = np.ones(len(T), bool); m[kill] = False; T = np.concatenate([T[m], np.array(newT)]); log('  stitched', len(kill))
    return P, N, T, ex
def chop(P, N, T, ex, lim=9.):
    """Halve very long triangles (they rasterise badly edge-on)."""
    while True:
        L = np.stack([np.linalg.norm(P[T[:, i]]-P[T[:, (i+1) % 3]], axis=1) for i in range(3)], 1); k = np.where(L.max(1) > lim)[0]
        if not len(k): return P, N, T, ex
        j = L[k].argmax(1); a, b, c = T[k, j], T[k, (j+1) % 3], T[k, (j+2) % 3]; n = len(P)+np.arange(len(k)); P = np.concatenate([P, (P[a]+P[b])/2]); N = np.concatenate([N, (N[a]+N[b])/2]); ex = {q: np.concatenate([v, ((v[a].astype(float)+v[b])/2).round().astype(v.dtype) if q == 'uv' else v[a]]) for q, v in ex.items()}; T = np.concatenate([np.delete(T, k, 0), np.c_[a, n, c], np.c_[n, b, c]])
def house(P):
    x, y, z = P.T; r = (np.abs(x) < 21) & (y > -4) & (y < 12) | (np.abs(x) < 11) & (y > 2) & (y < 14); r &= ~((np.abs(x) < 11.05) & (y < 1.75)); return r & (z > -.05) & (z < 8)
soup = []; pts = None
for g in ('floor', 'inside', 'outside', 'far', 'verts'):
    me = bpy.data.objects['WEB_'+g].data; A = arrays(me); P = A['V'][A['LV']]; soup.append((A['V'], A['LV'][A['T']])); ex = {'rm': rm(me, A)}
    if g != 'verts':
        uv = np.empty(len(me.loops)*2, 'f'); me.uv_layers['bake'].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); ex['uv'] = np.round(np.clip(uv, 0, 1)*65535).astype(np.uint16)
        parts = [(g, slice(None))]
        if g == 'floor':     # close the 7 mm joints: grow each slab a little, texture coordinates follow
            VV8 = A['V']
            from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
            t = A['LV'][A['T']]; n_, lab = connected_components(coo_matrix((np.ones(len(t)*2), (np.r_[t[:, 0], t[:, 1]], np.r_[t[:, 1], t[:, 2]])), (len(VV8),)*2), False); lo = np.full((n_, 2), 1e9); hi = -lo; np.minimum.at(lo, lab, VV8[:, :2]); np.maximum.at(hi, lab, VV8[:, :2]); shift = np.sign(VV8[:, :2]-((lo+hi)/2)[lab])*.0045
            i = np.argmax(np.ptp(P[A['T']][:, :, 0], axis=1)); a, b = A['T'][i][np.argmin(P[A['T'][i], 0])], A['T'][i][np.argmax(P[A['T'][i], 0])]; k = (uv[b, 0]-uv[a, 0])/(P[b, 0]-P[a, 0]); P = P.copy(); P[:, :2] += shift[A['LV']]; uv = uv+shift[A['LV']]*k; ex['uv'] = np.round(np.clip(uv, 0, 1)*65535).astype(np.uint16)
        if g == 'floor': cen = P[A['T']].mean(1); inn = house(cen); parts = [('floor_in', inn), ('floor_out', ~inn)]
        N_, T_ = A['N'], A['T']
        if g == 'outside':    # pendant leaves are smaller than a texel: give each vertical band one clean copper sample
            ci = [i for i, x in enumerate(me.materials) if x.name == 'copper']; q = np.unique(T_[np.isin(A['TM'], ci)]); q = q[(np.abs(P[q, 1]-5.8) < .7) & (P[q, 2] > 2) & (P[q, 2] < 4.2)]; al, li = np.load(d+'/outside_albedo.npy', mmap_mode='r'), np.load(d+'/outside_light.npy', mmap_mode='r'); tx = lambda im, u: np.array(im[np.clip((u[:, 1]*im.shape[0]).astype(int), 0, im.shape[0]-1), np.clip((u[:, 0]*im.shape[1]).astype(int), 0, im.shape[1]-1)]).astype('f')
            u0 = uv[q]; ca, cl = tx(al, u0), tx(li, u0); ok = np.abs(ca-(.62, .36, .23)).sum(1) < .15; lum = cl.sum(1); ok &= (lum > .25) & (lum < 1.6); good = u0[ok][np.argsort(lum[ok])]; print('copper loops', len(q), 'clean', ok.sum(), 'light', lum[ok].max() if ok.any() else None, np.median(ca, 0))
            if len(good):
                fl = np.zeros(len(P), bool); fl[q] = True; tr = T_[fl[T_].all(1)]; zc = P[tr].mean(1)[:, 2]; r = np.clip(1-(zc-zc.min())/(np.ptp(zc)+1e-6), 0, 1); k = np.clip((.35+.5*r+rg.uniform(-.12, .12, len(tr)))*(len(good)-1), 0, len(good)-1).astype(int); uv = uv.copy(); uv[tr] = good[k][:, None]; ex['uv'] = np.round(np.clip(uv, 0, 1)*65535).astype(np.uint16); ex['rm'] = ex['rm'].copy(); ex['rm'][q] = (120, 0, 0, 0)
        if g in ('inside', 'outside'): P, N_, T_, ex = stitch(P, N_, T_, ex)
        if g in ('far', 'outside'): P, N_, T_, ex = chop(P, N_, T_, ex)
        for n, s in parts: emit(n, yup(P), yup(N_), T_[s], ex, tex=g, indoor=n in ('inside', 'floor_in'))
    else:
        al, li = np.load(d+'/verts_albedo.npy').astype('f'), np.load(d+'/verts_light.npy').astype('f'); pts = (A['V'], li)
        E = np.empty(len(me.edges)*2, 'i'); me.edges.foreach_get('vertices', E); E = E.reshape(-1, 2); s = li.copy(); c = np.ones(len(li)); np.add.at(s, E[:, 0], li[E[:, 1]]*.5); np.add.at(s, E[:, 1], li[E[:, 0]]*.5); np.add.at(c, E.ravel(), .5); li = s/c[:, None]      # one smoothing pass hides bake noise
        ex['col'] = np.round(srgb(al)[A['LV']]*255).astype(np.uint8); ex['lit'] = np.round(enc(li)[A['LV']]*255).astype(np.uint8); inn = house(P[A['T']].mean(1))
        emit('things_in', yup(P), yup(A['N']), A['T'][inn], ex, indoor=True); emit('things_out', yup(P), yup(A['N']), A['T'][~inn], ex, indoor=False)
# glass, water, glowing parts: merged in world space by kind
gl = {}
for o in bpy.data.objects:
    if o.name.startswith(('GLASS_', 'GLOW_')): gl.setdefault(o.name.split('.')[0], []).append(o)
for k, os_ in gl.items():
    Ps, Ns, Ts, off = [], [], [], 0
    for o in os_:
        A = arrays(o.data); M = np.array(o.matrix_world); R = np.linalg.inv(M[:3, :3]).T; P = A['V'][A['LV']]@M[:3, :3].T+M[:3, 3]; N = A['N']@R.T; N /= np.linalg.norm(N, axis=1)[:, None]+1e-9; Ps.append(P); Ns.append(N); Ts.append(A['T']+off); off += len(P)
    P = np.concatenate(Ps); emit(k, yup(P), yup(np.concatenate(Ns)), np.concatenate(Ts), {}, kind=k)
# lawn + hills
me = bpy.data.objects['lawn_base'].data; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z < .5], context='FACES'); bmesh.ops.triangulate(bm, faces=bm.faces[:]); [bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > 12], cuts=1, use_grid_fill=False) and bmesh.ops.triangulate(bm, faces=bm.faces[:]) for _ in range(6)]; bm.to_mesh(me); bm.free(); A = arrays(me); P = A['V'][A['LV']]; V = A['V']; uv = (P[:, :2]-V[:, :2].min(0))/(V[:, 1].max()-V[:, 1].min()); P = P+np.array(bpy.data.objects['lawn_base'].matrix_world)[:3, 3]; emit('lawn', yup(P), yup(A['N']), A['T'], {'uv': np.round(np.clip(uv, 0, 1)*65535).astype(np.uint16)}, kind='lawn')
o = bpy.data.objects['terrain']; dm = o.modifiers.new('d', 'DECIMATE'); dm.ratio = .35; me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); A = arrays(me); emit('hills', yup(A['V'][A['LV']]), yup(A['N']), A['T'], {}, kind='hills')
# ---------- planting ----------
TILE = dict(solid=0, broad=1, olive=2, cyp=3, boug=4, lav=5, rose=6, box=7)
COL = dict(l_olive=(.125, .15, .085), l_citrus=(.04, .11, .02), l_tree=(.06, .115, .022), l_cypress=(.026, .056, .018), l_box=(.045, .10, .02), l_boug=(.58, .035, .20), l_palm=(.07, .12, .035), l_agave=(.14, .21, .165), l_fig=(.025, .085, .016), l_white=(.85, .83, .78), l_core=(.012, .024, .008), bark=(.17, .125, .085), bark_palm=(.20, .145, .095), orange=(.75, .26, .02), lemon=(.80, .55, .04), tile=(.50, .20, .115))
KT = dict(l_olive='olive', l_citrus='broad', l_tree='broad', l_cypress='cyp', l_box='box', l_boug='boug', l_white='rose')
def tileuv(t, uv): return ((np.array([t % 4, t//4])+.02+.96*uv)/(4, 2))
def split(me):
    A = arrays(me); r = {}
    for i in np.unique(A['TM']): r.setdefault(me.materials[i].name, []).append(A['T'][A['TM'] == i])
    return A, {k: np.concatenate(v) for k, v in r.items()}
def proto(name, me, K=None, size=.5, wood=600, quads=False, whole=False, hemi=.35):
    A, S = split(me); P, N, UV, C, AO, T = [], [], [], [], [], []; off = 0; V = A['V'][A['LV']]
    lo, hi = V.min(0), V.max(0); cen = (lo+hi)/2; half = (hi-lo)/2+1e-6
    def add(p, n, uv, c, ao, t):
        nonlocal off; P.append(p); N.append(n); UV.append(uv); C.append(np.broadcast_to(np.asarray(c, 'f'), (len(p), 3))); AO.append(ao); T.append(t+off); off += len(p)
    for m, t in S.items():
        if m == 'l_lav' or m == 'l_lavg' : continue
        if m in KT and not quads and not whole:
            k = K if not isinstance(K, dict) else K[m]; c = V[t].mean(1); ar = np.linalg.norm(np.cross(V[t[:, 1]]-V[t[:, 0]], V[t[:, 2]]-V[t[:, 0]]), axis=1); j = rg.choice(len(c), k, p=ar/ar.sum()); c = c[j]; q = (c-cen)/half; r = np.linalg.norm(q, axis=1); outw = q/half; outw /= np.linalg.norm(outw, axis=1)[:, None]+1e-9
            rn = rg.normal(size=(k, 3)); rn /= np.linalg.norm(rn, axis=1)[:, None]; nn = outw+rn*.9; nn /= np.linalg.norm(nn, axis=1)[:, None]; a = np.cross(nn, rg.normal(size=(k, 3))); a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(nn, a); s = size*rg.uniform(.7, 1.25, k)[:, None]/2
            if m == 'l_cypress': b = np.tile([0, 0, 1.], (k, 1))+rn*.25; b /= np.linalg.norm(b, axis=1)[:, None]; a = np.cross(b, nn); a /= np.linalg.norm(a, axis=1)[:, None]
            p = np.stack([c-a*s-b*s, c+a*s-b*s, c+a*s+b*s, c-a*s+b*s], 1).reshape(-1, 3); sn = outw*.8+(0, 0, hemi)+rn*.35; sn /= np.linalg.norm(sn, axis=1)[:, None]; uv = np.tile(tileuv(TILE[KT[m]], np.array([[0, 1], [1, 1], [1, 0], [0, 0.]])), (k, 1))
            depth = np.clip((r-.35)/.6, 0, 1); ao = np.repeat((.38+.62*depth)*(.72+.28*np.clip((q[:, 2]+1)/2, 0, 1)), 4); jit = np.repeat(rg.uniform(.78, 1.22, k), 4)[:, None]
            add(p, np.repeat(sn, 4, 0), uv, np.clip(np.array(COL[m])*jit, 0, 1), ao, (np.arange(k)[:, None]*4+np.array([[0, 1, 2, 0, 2, 3]])).reshape(-1, 3))
        elif m in ('orange', 'lemon'):
            c = V[t].mean(1); from scipy.cluster.vq import kmeans2; c = kmeans2(c, 44, seed=1, minit='++')[0]; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=.045); iv = np.array([v.co[:] for v in bm.verts]); it = np.array([[v.index for v in f.verts] for f in bm.faces])
            for x in c: add(iv+x, iv/.045, np.tile(tileuv(0, np.array([.5, .5])), (len(iv), 1)), COL[m], np.full(len(iv), .9), it)
        else:
            u, inv = np.unique(A['LV'][t], return_inverse=True); vv = A['V'][u]; tt = inv.reshape(-1, 3)
            if quads and m.startswith('l_') and m != 'l_core':    # each leaflet → folded diamond
                from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
                n, lab = connected_components(coo_matrix((np.ones(len(tt)*2), (np.r_[tt[:, 0], tt[:, 1]], np.r_[tt[:, 1], tt[:, 2]])), (len(vv),)*2), False); p = []; nr = []
                for i in range(n):
                    w = vv[lab == i]
                    if len(w) < 4: continue
                    c = w.mean(0); _, _, X = np.linalg.svd(w-c, full_matrices=False); e = (w-c)@X.T; a0, a1 = e[:, 0].min(), e[:, 0].max(); b1 = np.abs(e[:, 1]).max(); mid = c+X[0]*(a0*.45+a1*.55); nz = X[2]*(1 if X[2][2] > 0 else -1); p += [c+X[0]*a0, mid+X[1]*b1*1.05, c+X[0]*a1, mid-X[1]*b1*1.05]; nr += [nz]*4
                p = np.array(p); k = len(p)//4; add(p, np.array(nr), np.tile(tileuv(0, np.array([.5, .5])), (len(p), 1)), np.array(COL[m])*np.repeat(rg.uniform(.75, 1.3, k), 4)[:, None], np.tile([.6, .95, 1, .95], k), (np.arange(k)[:, None]*4+np.array([[0, 1, 2, 0, 2, 3]])).reshape(-1, 3)); continue
            nm = bpy.data.meshes.new('t'); nm.from_pydata(vv.tolist(), [], tt.tolist()); nm.shade_smooth()
            if len(tt) > wood*2 and m == 'bark':      # keep the main limbs, drop twigs the leaf cards hide
                from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
                n, lab = connected_components(coo_matrix((np.ones(len(tt)*2), (np.r_[tt[:, 0], tt[:, 1]], np.r_[tt[:, 1], tt[:, 2]])), (len(vv),)*2), False); fl = lab[tt[:, 0]]; cnt = np.bincount(fl, minlength=n); ar = np.linalg.norm(np.cross(vv[tt[:, 1]]-vv[tt[:, 0]], vv[tt[:, 2]]-vv[tt[:, 0]]), axis=1); sz = np.bincount(fl, ar, n); od = np.argsort(-sz); ok = od[np.cumsum(cnt[od]) < max(wood*2.5, cnt[od[0]]+1)]; tt = tt[np.isin(fl, ok)]; u2, i2 = np.unique(tt, return_inverse=True); vv = vv[u2]; tt = i2.reshape(-1, 3); nm = bpy.data.meshes.new('t'); nm.from_pydata(vv.tolist(), [], tt.tolist()); nm.shade_smooth()
            if len(tt) > wood: 
                bm = bmesh.new(); bm.from_mesh(nm); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.004); bm.to_mesh(nm); bm.free(); x = bpy.data.objects.new('t', nm); scr.collection.objects.link(x); x.modifiers.new('d', 'DECIMATE').ratio = min(1, wood/max(1, len(nm.polygons))); bpy.context.window.scene = scr; dg = bpy.context.evaluated_depsgraph_get(); nm = bpy.data.meshes.new_from_object(x.evaluated_get(dg)); bpy.data.objects.remove(x)
            nm.calc_loop_triangles(); B = arrays(nm); vn = np.zeros_like(B['V']); np.add.at(vn, B['LV'], B['N']); vn /= np.linalg.norm(vn, axis=1)[:, None]+1e-9; add(B['V'], vn, np.tile(tileuv(0, np.array([.5, .5])), (len(vn), 1)), COL.get(m, (.3, .3, .3)), np.full(len(vn), .8), B['LV'][B['T']])
    if any(m == 'l_lav' for m in S):
        for a in np.arange(5)*math.pi/5: 
            c, s = math.cos(a)*.38, math.sin(a)*.38; o = rg.uniform(-.06, .06, 2); add(np.array([[-c+o[0], -s+o[1], 0], [c+o[0], s+o[1], 0], [c*1.15+o[0], s*1.15+o[1], .64], [-c*1.15+o[0], -s*1.15+o[1], .64]]), np.tile([0, 0, 1.], (4, 1)), tileuv(TILE['lav'], np.array([[0, 1], [1, 1], [1, 0], [0, 0.]])), (1, 1, 1), np.array([.45, .45, 1, 1]), np.array([[0, 1, 2], [0, 2, 3]]))
    P = np.concatenate(P); n = np.concatenate(N); col = np.concatenate([srgb(np.concatenate(C)), np.concatenate(AO)[:, None]], 1)
    return emit('P_'+name, yup(P), yup(n), np.concatenate(T), {'uv': np.round(np.concatenate(UV)*65535).astype(np.uint16), 'col': np.round(np.clip(col, 0, 1)*255).astype(np.uint8)}, kind='plant')
scr = bpy.data.scenes.new('scr'); main = bpy.context.window.scene
Y = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.]]); Yi = np.linalg.inv(Y)
def inst(name, Ms, lit=None):
    Ms = np.asarray(Ms, float); Q = (Y@Ms@Yi)[:, :3, :].astype('f'); L = np.full((len(Ms), 3), -1, 'f') if lit is None else lit.astype('f'); man['inst'].append(dict(mesh='P_'+name, n=len(Ms), m=put(Q), l=put(L)))
def scat(cn):
    R = []
    for o in bpy.data.objects:
        for m in o.modifiers:
            if m.type == 'NODES' and m.node_group.name == 'Scatter_'+cn:
                me = o.data; g = lambda k, w, f, t: (lambda a: (me.attributes[k].data.foreach_get(f, a), a.reshape(-1, w))[1])(np.empty(len(me.vertices)*w, t)); p, r, s, i = g('position', 3, 'vector', 'f'), g('rot', 3, 'vector', 'f'), g('scl', 3, 'vector', 'f'), g('idx', 1, 'value', 'i')
                for a in range(len(p)): R.append((int(i[a, 0]), Matrix.LocRotScale(p[a], Euler(r[a]), s[a])))
    return R
kd = cKDTree(pts[0][::3]); KL = pts[1][::3]
CFG = dict(S_shade=dict(K=1100, size=.95, wood=900), S_olive=dict(K=900, size=.55, wood=800), S_cit=dict(K=420, size=.42, wood=300), S_cyp=dict(K=800, size=.55, wood=200), S_hedge=dict(K=240, size=.30), S_hedgetall=dict(K=300, size=.42), S_boug=dict(K=dict(l_boug=620, l_box=150), size=.27, wood=120), S_bougtop=dict(K=dict(l_boug=900, l_box=120), size=.30, wood=120), S_rose=dict(K=dict(l_box=150, l_white=70), size=.24), S_lav=dict(K=0), tileset=dict(whole=True, wood=16), ridgeset=dict(whole=True, wood=14))
LOD = dict(S_shade=dict(K=75, size=2.6, wood=60), S_olive=dict(K=55, size=1.7, wood=40), S_cyp=dict(K=60, size=1.5, wood=20))
for cn, cf in CFG.items():
    obs = sorted(bpy.data.collections[cn].objects, key=lambda o: o.name); R = scat(cn); isn = lambda r: abs(r[1].translation.x) < 68 and -112 < r[1].translation.y < 88; near = [r for r in R if isn(r)]; far = [r for r in R if not isn(r) and r[1].translation.xy.length < 620]
    for i, o in enumerate(obs):
        ms = [np.array(m) for j, m in near if j % len(obs) == i]
        if ms: proto(o.name, o.data, **cf); inst(o.name, ms)
        ms = [np.array(m) for j, m in far if j % len(obs) == i]
        if ms and cn in LOD: proto(o.name+'_far', o.data, **LOD[cn]); inst(o.name+'_far', ms)
    log(cn, len(near), 'far', len(far))
vg = {}
for o in main.objects:
    if o.name.startswith('V_'): vg.setdefault(o.data.name, []).append(o)
for k, os_ in vg.items():
    cf = dict(K=1100, size=.17) if k == 'W_bb' else dict(K=110, size=.2) if k == 'W_he' else dict(K=420, size=.34) if k == 'W_citrus1_l' else dict(whole=True, wood=700) if 'agave' in k or 'l_core' in [m.name for m in os_[0].data.materials] else dict(quads=True, wood=500)
    if k in ('W_lav0_g', 'W_lav0_s'): continue
    proto(k, os_[0].data, **cf); Ms = [np.array(o.matrix_world) for o in os_]; L = np.full((len(Ms), 3), -1.)
    for i, (m, o) in enumerate(zip(Ms, os_)):
        c = np.array(o.matrix_world@Vector((sum((Vector(b) for b in o.bound_box), Vector())/8))); 
        if abs(c[0]) < 24 and -24 < c[1] < 18 and c[2] < 5 and 'palm' not in k and 'tubes' not in k: ds, j = kd.query([c[0], c[1], max(.3, m[2, 3]+.3)], 500); L[i] = np.percentile(KL[j], 90, axis=0)*1.25 if ds[20] < 1.6 else (.10, .09, .075) if house(c[None])[0] else -1
    inst(k, Ms, L); print('light', k, L.round(2).tolist()[:3]) if k in ('W_bb', 'W_citrus1_l', 'W_fig_l') else None
log('plants done')
# ---------- walkable map ----------
VV = np.concatenate([s[0] for s in soup]); off = np.cumsum([0]+[len(s[0]) for s in soup]); FF = np.concatenate([s[1]+o for s, o in zip(soup, off)]); bvh = BVHTree.FromPolygons(VV.tolist(), FF.tolist()); c = .15; x0, y0, n = -30, -30, 400; nav = []
for zf in (0, 4.615):
    H = np.full((n, n), 255, np.uint8)
    for j in range(n):
        for i in range(n):
            p = Vector((x0+(i+.5)*c, y0+(j+.5)*c, zf+1.7))
            if zf and not (abs(p.x) < 11 and -1.5 < p.y < 14): continue
            h = bvh.ray_cast(p, Vector((0, 0, -1)), 2.3); z = h[0].z-zf if h[0] else (-.33 if zf == 0 and not (-7.1 < p.x < 7.1 and -17.3 < p.y < -9.9) else -9)
            if h[0] and h[1].z < 0: continue
            if -.6 < z < .42:
                q = Vector((p.x, p.y, zf+.9)); s = bvh.ray_cast(q, Vector((1, .013, 0)), 3); s2 = bvh.ray_cast(q, Vector((.013, 1, 0)), 3)
                if (s[0] is None or s[1].x < 0 or s[3] > .65) and (s2[0] is None or s2[1].y < 0 or s2[3] > .65): H[j, i] = int((z+.6)*200)
    for nm, dx, dy, dz, r in doors:
        if abs(dz-zf) > 1.2 and not (zf and 4 < dz < 6): continue
        X, Yy = np.meshgrid(x0+(np.arange(n)+.5)*c-dx, y0+(np.arange(n)+.5)*c-dy); a = X*math.cos(r)+Yy*math.sin(r); b = -X*math.sin(r)+Yy*math.cos(r); H[(np.abs(a) < .62) & (np.abs(b) < .75) & (H == 255)] = 120
    nav.append(H); log('nav', zf, 'free', int((H < 255).sum()))
man['nav'] = dict(x0=x0, y0=y0, c=c, n=n, z=[0, 4.615], data=[put(h) for h in nav]); man['doors'] = doors
import gzip; open(out+'/villa.bin', 'wb').write(gzip.compress(bytes(blob), 9, mtime=0)); json.dump(man, open(out+'/villa.json', 'w')); log('bytes', len(blob), 'mesh tris', sum(m['tris'] for m in man['meshes'] if m.get('kind') != 'plant'), 'plant tris', sum(i['n']*next(m['tris'] for m in man['meshes'] if m['name'] == i['mesh']) for i in man['inst']))
np.savez_compressed(d+'/nav.npz', *nav)
