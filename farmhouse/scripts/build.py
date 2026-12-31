"""Villa + 5-acre estate.  +Y = north (entrance), -Y = south (garden, pool).
Plot 115 x 176 m = 20,240 m2 = 5.0 acres (40 kanal).  Built pad 46 x 44 m = 2,024 m2 = 4 kanal."""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import *
import mats, veg, furn
T0 = time.time()
def log(*a): print(f"[{time.time()-T0:6.1f}s]", *a, flush=True)
C = math.cos; S = math.sin; rad = math.radians
ROT90 = Matrix.Rotation(rad(90), 4, 'X')          # drawing plane XY -> XZ
def vplate(out, holes, t, mat, y, bev=.004): return plate(out, holes, t, mat, Matrix.Translation((0, y, 0)) @ ROT90, bev)

# ------------------------------------------------------------------ joinery
_u = {}
def unit(kind, w, sill, spring, rise):
    """Window/door prefab. x along wall, outside face y=0, outside = -Y."""
    key = f"{kind}_{w:.2f}_{sill:.2f}_{spring:.2f}_{rise}"
    if key in _u: return key
    _u[key] = 1; r = w/2 if rise is None else rise; A = lambda dw, ds=0, dt=0: arch(0, w+dw, sill-ds, spring+dt, rise=(None if rise is None else 0))
    with asset(key):
        tw = .17; door = kind in ('french', 'oak', 'garage')
        if kind != 'tower': vplate(A(2*tw, 0 if door else .0, tw if rise == 0 else 0), [A(-.012, -.0 if not door else .5, 0)] if not door else [arch(0, w-.012, sill+.012, spring, rise=(None if rise is None else 0))], .10, 'limestone', .015, .012)
        if rise is None and kind != 'tower': plate([(-.10, 0), (.10, 0), (.14, .30), (-.14, .30)], [], .15, 'limestone', Matrix.Translation((0, .0, spring+r-.03)) @ ROT90, .012)
        if not door: rbox(-w/2-.24, -.11, sill-.09, w/2+.24, .22, sill, 'limestone', .014)
        else: rbox(-w/2, -.02, sill-.06, w/2, .36, sill+.005, 'limestone', .004)
        fy = .17; f = .055
        if kind in ('oak', 'garage'):
            n = max(6, int(w/.16)); a = vplate(A(-.02), [], .06, 'door', fy, .003); hgt = lambda x: spring+(math.sqrt(max(0, (w/2-.03)**2-x*x)) if rise is None else 0)
            for i in range(n):
                x = -w/2+w*(i+.5)/n; box(x, fy-.04, sill+.02, w/n-.008, .03, hgt(abs(x)+w/n/2)-sill-.03, 'door', .006)
            for z in np.arange(sill+.35, spring+.1, .62):
                box(0, fy-.062, z, w-.10, .012, .07, 'iron', .003)
                for i in range(n*2): x = -w/2+.09+(w-.18)*i/(n*2-1); ball(x, fy-.07, z+.035, .013, 'iron', (1, .7, 1), 10)
            box(0, fy-.055, sill, .014, .02, spring-sill+(r-.05 if rise is None else 0), 'black', 0)
            if kind == 'oak': [(tube([(s*.13, fy-.06, 1.0), (s*.13, fy-.12, 1.03), (s*.13, fy-.12, 1.32), (s*.13, fy-.06, 1.35)], .013, 'brass'), lathe([(.05, -.008), (.065, -.008), (.065, .008), (.05, .008), (.05, -.008)], 'brass', (s*.42, fy-.085, 1.55), 32, rot=(rad(90), 0, 0))) for s in (-1, 1)]
            return key
        fm = 'bronze'; vplate(A(-.004), [arch(0, w-2*f, sill+f, spring-(f if rise == 0 else 0), rise=(None if rise is None else 0))], .085, fm, fy, .006)
        ri = w/2-f; top = lambda x: spring+(math.sqrt(max(0, ri*ri-x*x)) if rise is None else -f)
        if kind == 'tower':
            for z in np.arange(sill+.08, spring+r-.06, .075):
                hw = ri if z < spring else math.sqrt(max(0, ri*ri-(z+.03-spring)**2)); box(0, fy, z, 2*hw, .012, .07, 'shutter', .002, rot=(rad(38), 0, 0))
            return key
        vplate(arch(0, w-2*f+.02, sill+f-.01, spring-(f-.01 if rise == 0 else 0), rise=(None if rise is None else 0)), [], .006, 'glass', fy+.005, .0005)
        leafs = 2 if w > 1.25 else 1; vb = []
        if leafs == 2: box(0, fy, sill+f, .10, .07, (spring if rise is None else spring-f)-sill-f, fm, .006); vb = [-ri/2, ri/2] if w > 1.6 else []
        if rise is None: box(0, fy, spring-.035, 2*ri, .075, .07, fm, .006); [tube([(.02*C(a), fy, spring+.02*S(a)), (ri*C(a), fy, spring+ri*S(a))], .012, fm) for a in np.linspace(0, pi, 6)[1:-1]]; tube([(ri*.45*C(a), fy, spring+ri*.45*S(a)) for a in np.linspace(0, pi, 24)], .012, fm)
        for x in vb: box(x, fy, sill+f, .024, .045, (spring if rise is None else spring-f)-sill-f, fm, .004)
        if door:
            box(0, fy, sill+f-.01, 2*ri, .07, .20, fm, .006)
            for s in (-1, 1): box(s*.05, fy-.045, sill+1.0, .025, .012, .20, 'brass', .003); tube([(s*.05, fy-.05, sill+1.1), (s*.05, fy-.085, sill+1.1), (s*.05+s*.11, fy-.085, sill+1.1)], .008, 'brass'); box(s*.05, fy+.045, sill+1.0, .025, .012, .20, 'brass', .003); tube([(s*.05, fy+.05, sill+1.1), (s*.05, fy+.085, sill+1.1), (s*.05+s*.11, fy+.085, sill+1.1)], .008, 'brass')
        z0 = sill+(.25 if door else f); hh = spring-z0; nb = max(1, round(hh/.62))
        for k in range(1, nb): box(0, fy, z0+hh*k/nb-.012, 2*ri, .045, .024, fm, .004)
        if kind.endswith('sh') or (door and rise == 0):          # louvred shutters folded back on the wall
            sw = w/2; hs = spring-sill
            for s in (-1, 1):
                cx = s*(w/2+tw+.02+sw/2)
                for e in (-1, 1): box(cx+e*(sw/2-.035), -.065, sill+.01, .07, .036, hs-.02, 'shutter', .004)
                for z in (sill+.01, sill+hs*.5-.04, spring-.09): box(cx, -.065, z, sw-.13, .034, .08, 'shutter', .003)
                for z in np.arange(sill+.12, spring-.11, .042): box(cx, -.065, z, sw-.14, .007, .046, 'shutter', .001, rot=(rad(35), 0, 0))
                [box(s*(w/2+tw+.02), -.05, z, .09, .012, .03, 'iron', .002) for z in (sill+.3, spring-.35)]
    return key

def ewall(p0, p1, z0, z1, ops=(), inner=True, skirt=(0,), inmat='plaster_in'):
    """Exterior wall, line = outside face, CCW. ops: (centre, w, sill, spring, rise, kind)."""
    o = [q[:5] for q in ops]; wall(p0, p1, z0, z1, .28, 'plaster', o, -.14)
    if inner: wall(p0, p1, z0, z1, .10, inmat, o, -.33, .004)
    d = Vector((p1[0]-p0[0], p1[1]-p0[1])); L = d.length; d /= L; ang = math.degrees(math.atan2(d.y, d.x)); n = Vector((d.y, -d.x))
    for q in ops:
        if q[5]: p = Vector(p0)+d*q[0]; place(unit(q[5], q[1], q[2], q[3], q[4]), p.x, p.y, 0, ang)
    if inner:
        for zf in skirt:
            cuts = sorted((q[0]-q[1]/2, q[0]+q[1]/2) for q in ops if abs(q[2]-zf) < .12); a = .38
            for c0, c1 in cuts+[(L-.38, L)]:
                if c0-a > .05: m = Vector(p0)+d*(a+c0)/2-n*.39; box(m.x, m.y, zf, c0-a, .022, .14, 'white_lacq', .006, rot=(0, 0, rad(ang)))
                a = c1

def iwall(p0, p1, z0, z1, t, ops=(), mat='plaster_in', case=True):
    wall(p0, p1, z0, z1, t, mat, [q[:5] for q in ops], 0, .006)
    d = Vector((p1[0]-p0[0], p1[1]-p0[1])); L = d.length; d /= L; n = Vector((d.y, -d.x)); ang = math.atan2(d.y, d.x); m4, _ = wall_mtx(p0, p1)
    cuts = sorted((q[0]-q[1]/2, q[0]+q[1]/2) for q in ops if q[2] <= z0+.4); a = 0
    for c0, c1 in cuts+[(L, L)]:
        for s in (-1, 1):
            if c0-a > .05: m = Vector(p0)+d*(a+c0)/2+n*s*(t/2+.011); box(m.x, m.y, z0+.3 if z0 < 0 else z0, c0-a, .022, .14, 'white_lacq', .006, rot=(0, 0, ang))
        a = c1
    if case:
        for q in ops: plate(arch(q[0], q[1]+.02, q[2], q[3], rise=q[4]), [arch(q[0], q[1]-.10, q[2]-.0+.001, q[3]-(.05 if q[4] == 0 else 0), rise=q[4])], t+.05, 'stone_in', m4, .008)

# ------------------------------------------------------------------ roofs
def tiles_prefab():
    with asset("tileset"):
        for up in (1, 0):
            V, F = [], []; n = 9; L = .46; nl = 5
            for lay in (0, 1):
                for i in range(nl):
                    t = i/(nl-1); r = (.098-.018*t if up else .080+.018*t)-lay*.013; y = L*(t-.5)
                    for j in range(n+1): a = pi*j/n; V.append((r*C(a), y, (r*S(a)*.82 if up else -r*S(a)*.62+.055)))
            k = n+1
            for lay in (0, 1):
                b = lay*nl*k
                for i in range(nl-1):
                    for j in range(n): q = (b+i*k+j, b+i*k+j+1, b+(i+1)*k+j+1, b+(i+1)*k+j); F.append(q if (lay == 0) == bool(up) else q[::-1])
            o2 = nl*k
            for i in (0, nl-1): F += [(i*k+j, i*k+j+1, o2+i*k+j+1, o2+i*k+j) for j in range(n)]
            obj("tile"+"ab"[1-up], finish(npmesh("tile", V, F), 50), 'tile')
    with asset("ridgeset"):
        V, F = [], []; n = 10
        for i in range(4):
            t = i/3; r = .135-.02*t
            for j in range(n+1): a = pi*(j/n*1.1-.05); V.append((r*C(a), .5*(t-.5), r*S(a)*.8))
        for i in range(3):
            for j in range(n): F.append((i*(n+1)+j, i*(n+1)+j+1, (i+1)*(n+1)+j+1, (i+1)*(n+1)+j))
        obj("ridge", npmesh("ridge", V, F), 'tile').modifiers.new("s", 'SOLIDIFY').thickness = .014

def hiproof(x0, x1, y0, y1, z, tan=.364, skip=None, wall_top=None, oh=.6, corbel=True):
    """Tile-by-tile barrel-tile hip roof over eave rectangle; skip(x,y)->True removes tiles."""
    skip = skip or (lambda x, y: False); hx, hy = (x1-x0)/2, (y1-y0)/2; h = min(hx, hy); cx, cy = (x0+x1)/2, (y0+y1)/2; top = z+h*tan
    if hx > hy: A, B = Vector((x0+h, cy, top)), Vector((x1-h, cy, top))
    else: A, B = Vector((cx, y0+h, top)), Vector((cx, y1-h, top))
    c = [Vector((x0, y0, z)), Vector((x1, y0, z)), Vector((x1, y1, z)), Vector((x0, y1, z))]
    lo = lambda x, y: z+tan*min(x-x0, x1-x, y-y0, y1-y)
    P, Rt, I = [], [], []; al = math.atan(tan); sl = math.sqrt(1+tan*tan)
    for a, b, inw, ang in ((c[0], c[1], (0, 1), 0), (c[1], c[2], (-1, 0), 90), (c[2], c[3], (0, -1), 180), (c[3], c[0], (1, 0), 270)):
        L = (b-a).length; d = (b-a)/L; iv = Vector((*inw, 0)); run = h; nu = int(L/.215); nv = int(run*sl/.36)
        for i in range(nu+1):
            for j in range(nv+1):
                s = j*.36/sl+.14; 
                for up in (1, 0):
                    u = (i+.5*up)*L/nu; q = a+d*u+iv*s
                    if min(q.x-x0, x1-q.x, q.y-y0, y1-q.y) < s-.10 or s > run or u > L or skip(q.x, q.y): continue
                    zz = z+s*tan+.045+.012; P.append((q.x+R.gauss(0, .004), q.y+R.gauss(0, .004), zz+R.gauss(0, .003))); Rt.append((al+.035+R.gauss(0, .012), R.gauss(0, .02), rad(ang)+R.gauss(0, .02))); I.append(1-up if True else 0)
    # Object order in collection: tilea (cover) then tileb (pan)
    scatter("tileset", P, Rt, None, np.array(I), "tiles")
    P, Rt = [], []
    for a, b in ((c[0], A if hx > hy or True else A), (c[1], B if hx > hy else A), (c[2], B), (c[3], A if hx > hy else B), (A, B)):
        d = b-a; L = d.length
        if L < .1: continue
        n = int(L/.42)
        for i in range(n+1):
            q = a+d*min(1, (i*.42+.2)/L)
            if skip(q.x, q.y): continue
            e = d.to_track_quat('Y', 'Z').to_euler(); P.append(q+Vector((0, 0, .10))); Rt.append((e.x+.03, e.y, e.z+R.gauss(0, .02)))
    if P: scatter("ridgeset", P, Rt, None, np.zeros(len(P), int), "ridge")
    # deck (solid under the tiles), clipped on a fine grid
    gx = np.linspace(x0+.03, x1-.03, max(8, int((x1-x0)/.2))); gy = np.linspace(y0+.03, y1-.03, max(8, int((y1-y0)/.2))); V = [(x, y, lo(x, y)-.005) for x in gx for y in gy]; m = len(gy)
    F = [(i*m+j, (i+1)*m+j, (i+1)*m+j+1, i*m+j+1) for i in range(len(gx)-1) for j in range(m-1) if not skip((gx[i]+gx[i+1])/2, (gy[j]+gy[j+1])/2)]
    o = obj("deck", npmesh("deck", V, F, smooth=False), 'terracotta'); s_ = o.modifiers.new("s", 'SOLIDIFY'); s_.thickness = .05; s_.offset = -1
    # rafter tails, cornice, gutter
    for a, b, inw, ang in ((c[0], c[1], (0, 1), 0), (c[1], c[2], (-1, 0), 90), (c[2], c[3], (0, -1), 180), (c[3], c[0], (1, 0), 270)):
        L = (b-a).length; d = (b-a)/L; iv = Vector((*inw, 0)); n = int(L/.62); run = []
        for i in range(n):
            q = a+d*(i+.5)*L/n+iv*(oh/2+.06)
            if skip(q.x, q.y): continue
            box(q.x, q.y, z-.20+(oh/2)*tan, .10, oh+.02, .13, 'beam_y', .012, rot=(al, 0, rad(ang)))
        for i in range(int(L/.5)+1):
            q = a+d*min(L, i*.5)-iv*.07; run.append((q.x, q.y, z-.015) if not skip(q.x+iv.x*.3, q.y+iv.y*.3) else None)
        seg = []
        for q in run+[None]:
            if q: seg.append(q)
            else:
                if len(seg) > 1: g = tube([seg[0], seg[-1]], .058, 'copper', res=4); g.data.fill_mode = 'FULL'
                seg = []
        run = []
        for i in range(int(L/.5)+1):
            q = a+d*max(oh-.10, min(L-oh+.10, i*.5))+iv*(oh-.06); run.append(q if not skip(q.x, q.y) else None)
        seg = []
        for q in run+[None]:
            if q is not None: seg.append(q)
            else:
                if len(seg) > 1:
                    m_ = (seg[0]+seg[-1])/2; l_ = (seg[-1]-seg[0]).length
                    for dz, w_, h_ in ((-.30, .10, .10), (-.21, .20, .09)): box(m_.x, m_.y, z+dz, l_+.04, w_+.04, h_, 'limestone', .02, rot=(0, 0, rad(ang)))
                seg = []

# ------------------------------------------------------------------ house
def house():
    G0, G1, U0, U1 = -.3, 4.6, 4.6, 8.0
    bays = [2.2+4.4*i for i in range(5)]
    with into("House_Shell"):
        dr = lambda c, w=2.5, s=2.35: (c, w, .012, s, None, 'french'); up = lambda c: (c, 1.5, 4.62, 7.05, 0, 'french')
        ewall((-11, 2), (11, 2), G0, U1, [dr(b) for b in bays]+[up(b) for b in bays], skirt=(0, 4.6))
        ewall((11, 2), (11, 14), G0, U1, [(3.6, 2.4, .012, 2.3, None, None), (6, 1.1, 5.6, 7.0, 0, None)][:1], skirt=(4.6,))
        w = lambda c: (c, 1.5, .85, 2.55, None, 'win')
        ewall((11, 14), (-11, 14), G0, U1, [(11, 1.9, .012, 2.35, None, 'oak'), w(14.8), w(20.2), w(2.4), w(5.6)]+[(c, 1.2, 5.5, 7.05, 0, 'winsh') for c in (2.6, 6.8, 11, 15.2, 19.4)], skirt=(0, 4.6))
        ewall((-11, 14), (-11, 2), G0, U1, [(2.6, 1.1, .012, 2.2, 0, None)], skirt=(4.6,))
        # west wing (master suite) / east wing (kitchen + family)
        ws = [(5, 2.6, .012, 2.35, None, 'french'), (1.9, 1.2, .75, 2.35, None, 'win'), (8.1, 1.2, .75, 2.35, None, 'win')]
        for sg in (-1, 1):
            x0, x1 = (-21, -11) if sg < 0 else (11, 21)
            ewall((x0, -4), (x1, -4), G0, G1, ws)
            if sg < 0:
                ewall((-11, -4), (-11, 2.0), G0, G1, [(3.0, 1.3, .75, 2.35, None, 'win')]); ewall((-11, 12), (-21, 12), G0, G1, [])
                ewall((-21, 12), (-21, -4), G0, G1, [(3.5, 2.0, .62, 2.3, None, 'win'), (9.6, 1.2, .75, 2.35, None, 'win'), (13.6, 1.2, .75, 2.35, None, 'win')])
            else:
                ewall((21, -4), (21, 12), G0, G1, [(3, 1.5, .75, 2.35, None, 'win'), (7.2, 2.5, .012, 2.35, None, 'french'), (12.4, 1.5, 1.0, 2.35, None, 'win')]); ewall((21, 12), (11, 12), G0, G1, []); ewall((11, 2.0), (11, -4), G0, G1, [(3.0, 1.3, .75, 2.35, None, 'win')])
        wall((-11.05, 12), (-11.05, 2.004), G0, 4.4, .10, 'plaster_in', [(.6, 1.1, .012, 2.2, 0)], 0); wall((11.05, 2.004), (11.05, 12), G0, 4.4, .10, 'plaster_in', [(3.596, 2.4, .012, 2.3, None)], 0)
        # loggia arcade
        A = [(b, 3.5, -.2, 2.25, None) for b in bays]; wall((-11, -2), (11, -2), G0, 4.75, .52, 'plaster', A, -.26, .012)
        for b in bays:
            m, _ = wall_mtx((-11, -2.0), (11, -2.0)); plate(archring(b, 3.49, 3.86, 2.25), [], .60, 'limestone', m @ Matrix.Translation((0, 0, -.26)), .014)
        for i in range(6):
            x = -11+4.4*i; w_ = .9 if 0 < i < 5 else .45; cx = x if 0 < i < 5 else x+(.225 if i == 0 else -.225)
            rbox(cx-w_/2-.05, -1.95-.60, -.06, cx+w_/2+.05, -1.95+.05+.48-.0, .34, 'limestone', .016) if False else rbox(cx-w_/2-.045, -2.05, -.06, cx+w_/2+.045, -1.43, .32, 'limestone', .016)
            rbox(cx-w_/2-.06, -2.06, 2.12, cx+w_/2+.06, -1.42, 2.25, 'limestone', .018)
        rbox(-11.0, -2.10, 4.30, 11.0, -1.96, 4.42, 'limestone', .02); rbox(-11, -2.14, 4.72, 11, -1.40, 4.80, 'limestone', .015)
        rbox(-10.98, -1.9, 4.32, 10.98, 2.0, 4.52, 'plaster_warm', 0); [box(-10.6+.88*i, -.0, 4.08, .15, 3.4, .22, 'beam_y', .012) for i in range(25)]
        slabs([(-11, -1.4, 11, 1.98)], .3, .3, 'terracotta', 4.60, bond=.5)
        rail = [[(x, -1.77, 4.88), (x, -1.77, 5.68)] for x in np.arange(-10.9, 10.95, .115)]; tubes(rail, .0075, 'iron')
        [rbox(-10.98, -1.80, z, 10.98, -1.74, z+.035, 'iron', .004) for z in (4.86, 5.68)]; [rbox(x-.03, -1.80, 4.80, x+.03, -1.74, 5.76, 'iron', .004) for x in np.arange(-11+.05, 11, 2.19)]
        for x in np.arange(-10.9+.0575, 10.9, .23): lathe([(.03, -.007), (.042, -.007), (.042, .007), (.03, .007), (.03, -.007)], 'iron', (x, -1.77, 5.58), 14, rot=(rad(90), 0, 0))
        # tower
        tx0, tx1, ty0, ty1, tz = -11, -6.2, 2, 6.8, 12.1; L = 4.8
        to = [(L/2+k*1.15, .74, 10.25, 11.1, None, 'tower') for k in (-1, 0, 1)]
        for a, b in (((tx0, ty0), (tx1, ty0)), ((tx1, ty0), (tx1, ty1)), ((tx1, ty1), (tx0, ty1)), ((tx0, ty1), (tx0, ty0))): ewall(a, b, 8.001, tz, to, inner=False)
        for z, e in ((8.35, .05), (10.02, .07)): plate(rect(tx0-e, ty0-e, tx1+e, ty1+e), [], .11, 'limestone', Matrix.Translation((0, 0, z)), .02)
        # chimneys
        for x, y, z, h in ((-10.2, 9.4, 7.8, 2.9), (17.5, 9.8, 4.6, 3.2)):
            box(x, y, z, .95, .75, h, 'plaster', .015); box(x, y, z+h, 1.12, .92, .09, 'limestone', .015); [box(x+a*.33, y+b*.24, z+h+.09, .14, .14, .28, 'plaster', .01) for a in (-1, 1) for b in (-1, 1)]; box(x, y, z+h+.37, 1.15, .95, .07, 'limestone', .015); scatter("ridgeset", [(x, y+.24*k, z+h+.47) for k in (-1, 0, 1)], [(0, 0, rad(90))]*3, 1.3, np.zeros(3, int))
    with into("Roofs"):
        intw = lambda x, y: tx0-.02 < x < tx1+.02 and ty0-.02 < y < ty1+.02
        hiproof(-11.6, 11.6, 1.4, 14.6, 7.98, skip=lambda x, y: (x < tx1+.02 and y < ty1+.02) or (x < tx0 and y < ty1)); hiproof(tx0-.6, tx1+.6, ty0-.6, ty1+.6, tz)
        cut = lambda x, y: abs(x) < 11.02 and y > -2.15
        hiproof(-21.6, -10.4, -4.6, 12.6, 4.52, skip=cut); hiproof(10.4, 21.6, -4.6, 12.6, 4.52, skip=cut)
        hiproof(11.4, 22.6, 13.6, 21.6, 3.72, skip=lambda x, y: x < 11.02 or (y < 12.7))
    with into("House_Shell"):
        # garage annex + entrance porch
        for a, b, o in (((12, 14), (22, 14), []), ((22, 14), (22, 21), [(3.5, 1.1, 1.2, 2.2, 0, 'winsh')]), ((22, 21), (12, 21), [(2.7, 3.0, .012, 1.9, None, 'garage'), (7.3, 3.0, .012, 1.9, None, 'garage')]), ((12, 21), (12, 14), [])): ewall(a, b, G0, 3.8, o, inner=False)
        for a, b, o in (((2.7, 14), (2.7, 17), [(1.5, 1.7, -.2, 2.3, None, None)]), ((2.7, 17), (-2.7, 17), [(2.7, 2.8, -.2, 2.2, None, None)]), ((-2.7, 17), (-2.7, 14), [(1.5, 1.7, -.2, 2.3, None, None)])): wall(a, b, G0, 4.5, .4, 'plaster', [q[:5] for q in o], -.2, .012)
        m, _ = wall_mtx((2.7, 17), (-2.7, 17)); plate(arch(2.7, 3.2, .02, 2.2), [arch(2.7, 2.79, .03, 2.2)], .5, 'limestone', m @ Matrix.Translation((0, 0, -.2)), .014)
        rbox(-2.85, 14, 4.5, 2.85, 17.15, 4.62, 'limestone', .02); rbox(-2.6, 14, 4.2, 2.6, 16.9, 4.34, 'plaster_warm', 0); [box(-2.2+.88*i, 15.4, 4.0, .14, 2.9, .2, 'beam_y', .01) for i in range(6)]
        rbox(-2.8, 14, -.30, 2.8, 17.2, -.03, 'travertine', .01); rbox(-3.2, 17.2, -.30, 3.2, 17.65, -.17, 'travertine', .01)
        for x in (-1.9, 1.9): place("lantern", x, 17.02, 2.55, 180)
        for x in bays[1:-1]: pass
        for i in range(1, 5): place("lantern", -11+4.4*i, -2.02, 2.75)
        for x in (-13.35, -18.65, 13.35, 18.65): place("lantern", x+0, -4.02, 3.05) if False else None
        for x in (-19.6+.0, -12.4, 12.4, 19.6): pass
    with into("Interior_Build"):
        slab = [rect(3.4, 9.5, 10.62, 11.4)]; plate(rect(-10.9, 2.1, 10.9, 13.9), slab, .36, 'ceiling', Matrix.Translation((0, 0, 4.39)), .002); rbox(-10.9, 2.1, 7.70, 10.9, 13.9, 7.95, 'ceiling', 0)
        rbox(-20.9, -3.9, 4.2, -11.1, 11.9, 4.5, 'ceiling', 0); rbox(11.1, -3.9, 4.2, 20.9, 11.9, 4.5, 'ceiling', 0)
        rbox(-21, -4, -.4, 21, 12, -.032, 'limestone', 0); rbox(-11, 2, -.4, 11, 14, -.031, 'limestone', 0)
        slabs([(-10.7, 2.3, 10.7, 13.75), (11, -3.7, 20.7, 11.7)], .9, .9, 'floor_stone', 0, gap=.003, bev=.0015, tilt=.0003); slabs([(-20.7, 5.0, -11.0, 11.7)], .6, 1.2, 'floor_stone', 0, gap=.003, bev=.0015, tilt=.0003)
        slabs([(-20.7, -3.7, -11, 5.0)], 1.9, .18, 'oak_floor', 0, bond='r', gap=.0012, bev=.0015, tilt=.0004); slabs([(-10.7, 2.3, 10.7, 9.5), (-10.7, 9.5, 3.4, 11.4), (-10.7, 11.4, 10.7, 13.7)], 1.9, .18, 'oak_floor', 4.61, bond='r', gap=.0012, bev=.0015, tilt=.0004)
        # partitions
        for sgn, ops in ((-1, [(4.6, 2.8, -.02, 2.3, None)]), (1, [(3.4, 2.4, -.02, 2.3, None), (8.55, 1.6, -.02, 2.4, None)])): iwall((sgn*2.2, 2.3), (sgn*2.2, 13.7), G0, 4.25, .22, ops)
        iwall((2.3, 9.2), (10.7, 9.2), G0, 4.25, .2, []); iwall((-20.7, 5.0), (-11.05, 5.0), G0, 4.25, .22, [(8.4, 1.1, -.02, 2.3, 0)])
        for a, b, o in (((-2.6, 2.3), (-2.6, 9.1), []), ((3.2, 2.3), (3.2, 9.1), []), ((-10.7, 9.1), (10.7, 9.1), [(4, .95, 4.6, 6.8, 0), (10.8, .95, 4.6, 6.8, 0), (17, .95, 4.6, 6.8, 0)])): wall(a, b, 4.55, 7.75, .16, 'plaster_in', o)
        # beams
        [box(-6.45, 2.38+.6+1.17*i, 3.94, 8.4, .20, .27, 'beam', .014) for i in range(10)]; [box(6.6, 2.9+1.17*i, 3.94, 8.6, .20, .27, 'beam', .014) for i in range(6)]
        [box(16, -3.3+1.25*i, 3.94, 9.3, .20, .27, 'beam', .014) for i in range(13)]; [box(-16, -3.3+1.25*i, 3.94, 9.3, .20, .27, 'beam', .014) for i in range(7)]
        # marble wainscot in the master bath
        for p0, p1, o in (((-20.62, 11.7), (-20.62, 5.1), [(3.2, 2.36, .50, 2.3, None)]), ((-11.1, 5.1), (-11.1, 11.0), [])): m_, L_ = wall_mtx(p0, p1); q_ = plate(rect(0, 0, L_, 1.25), [arch(3.2, 2.06, .53, 1.5, rise=0)] if False else [], .03, 'calacatta', m_, .003) if not o else [plate(rect(a_, 0, b_, h_), [], .03, 'calacatta', m_, .003) for a_, b_, h_ in ((0, 2.0, 1.25), (2.0, 4.4, .50), (4.4, L_, 1.25))]
        m_, L_ = wall_mtx((-11.1, 11.6), (-20.6, 11.6)); plate(rect(0, 0, L_, 1.17), [], .03, 'calacatta', m_, .003)
        # stair
        for i in range(26): rbox(3.2+.28*i, 9.55, .177*i-.0, 3.2+.28*(i+1)+.03, 11.3, .177*(i+1), 'floor_stone' if False else 'stone_in', .008)
        tubes([[(3.34+.28*i, 11.27, .177*(i+1)), (3.34+.28*i, 11.27, .177*(i+1)+.9)] for i in range(26)], .008, 'iron'); tube([(3.2, 11.27, 1.05), (3.34+.28*25, 11.27, 5.5)], .022, 'walnut')
        # curtains
        furn.curtain("cur_s", .62, 3.35, 'linen_white', 1); furn.curtain("cur_s2", .75, 3.35, 'sheer', 2); furn.curtain("cur_w", .5, 3.35, 'linen', 3)
        def cur(x, y, w_, rz_, nm="cur_s", z=.02):
            a = rad(rz_); tube([(x-C(a)*(w_/2+.55), y-S(a)*(w_/2+.55), 3.42), (x+C(a)*(w_/2+.55), y+S(a)*(w_/2+.55), 3.42)], .014, 'brass')
            for s in (-1, 1): place(nm, x+C(a)*s*(w_/2+.22), y+S(a)*s*(w_/2+.22), z, rz_+(0 if s > 0 else 180)); ball(x+C(a)*s*(w_/2+.57), y+S(a)*s*(w_/2+.57), 3.42, .03, 'brass')
        for b in (0, 1, 3, 4): cur(-11+bays[b], 2.52, 2.5, 0)
        cur(-16, -3.46, 2.6, 0, "cur_s2"); cur(16, -3.46, 2.6, 0); [cur(-20.46, y, 1.2, 90, "cur_w") for y in (-1.6, 2.4)]; cur(20.46, 3.2, 2.5, 90)

def furnish():
    with into("Furniture_Ground"):
        # living
        place("fireplace", -10.62, 7.4, 0, 90); place("rug", -6.75, 7.4, .003, 90); place("sofa3", -4.35, 7.4, .012, -90); place("sofa2", -6.9, 4.55, .012, 180); place("barcelona", -7.6, 10.2, .012, 8); place("barcelona", -6.2, 10.25, .012, -8); place("noguchi", -6.75, 7.4, .018, 80)
        place("sidetable", -4.55, 5.25, .012); place("tablelamp", -4.55, 5.25, .51); place("arco", -3.35, 8.95, 0, 192); place("shelf", -6.5, 13.6, 0); place("figpot", -9.9, 11.2, 0, 0, 1.15); place("figpot", -9.75, 3.2, 0, 60)
        place("ringlight", -6.7, 7.2, 3.94); place("console", -2.55, 11.0, 0, -90); place("art0", -2.32, 11.0, 1.25, -90); place("art2", -10.61, 3.9, 1.35, 90) if False else None; place("art1", -10.61, 11.6, 1.5, 90)
        place("pacha", -8.5, 4.9, .012, 150) if False else None
        # hall
        place("rug3", 0, 7.4, .003); place("console", -1.85, 11.4, 0, 90); place("art2", -2.08, 11.4, 1.3, 90); place("ringlight", 0, 8, 4.2); place("figpot", 1.6, 13, 0, 30)
        # dining
        place("rug", 6.6, 5.8, .003, 0); place("dtable", 6.6, 5.8, .012); [place("wishbone", 6.6-1.28+.64*i+R.uniform(-.03, .03), 5.8+s*.80+R.uniform(-.03, .03), .018, (180 if s < 0 else 0)+R.uniform(-4, 4)) for i in range(5) for s in (-1, 1)]
        [place("artichoke", 6.6+s*.85, 5.8, 3.94) for s in (-1, 1)]; place("console", 6.6, 8.85, 0, 0); place("art1", 6.6, 9.09, 1.5, 0); place("figpot", 10, 8.4, 0, 100); place("figpot", 3.0, 8.5, 0, 200)
        # kitchen + family
        place("kitchen_back", 16, 11.6); place("island", 16, 8.35); [place("stool", 14.8+.8*i, 7.55, 0, 180+R.uniform(-10, 10)) for i in range(4)]; [place("ph5", 15+1.0*i, 8.3, 3.94) for i in range(3)]; place("fridgewall", 11.1, 9.0, 0, 90)
        place("rtable", 18.6, 3.2, 0, 0, .95); [place("wishbone", 18.6+.82*C(a), 3.2+.82*S(a), .0, math.degrees(a)-90+R.uniform(-5, 5)) for a in (.6, 2.2, 3.75, 5.3)]; place("ph5", 18.6, 3.2, 3.94)
        place("rug", 15.5, -.9, .003, 0); place("sofa3", 15.2, .75, .012, 0); place("ctable", 15.2, -.95, .018); place("pacha", 13.4, -1.8, .015, 125); place("pacha", 17.3, -1.9, .015, -130); place("figpot", 12, -3.1, 0, 0, 1.1); place("tv", 11.1, -1.0, .9, 90) if False else None
        # master
        place("rug", -16, 2.6, .003, 0); place("bed", -16, 3.62, .01); [place("night", -16+s*1.55, 4.55, .005) for s in (-1, 1)]; place("bench", -16, 2.05, .018); place("pacha", -19.3, 1.9, .0, -60); place("sidetable", -19.9, 1.2); place("pacha", -18.6, -2.3, 0, -35); place("dresser", -11.42, -.0, 0, -90) if False else None; place("art3", -16, 4.88, 1.75); place("ringlight", -16, 1.2, 4.25, 0, .8); place("figpot", -20, .4, 0, 30)
        # bath
        place("tub", -19.35, 8.5, 0, 90); place("vanity", -15.6, 11.6); place("shower", -12.0, 11.6); place("wc", -12.0, 5.12, 0, 180); place("towelrail", -14.9, 5.13, 1.35, 180); place("figpot", -18.0, 11.0, 0, 0, 1.0); place("rug2", -15.6, 10.05, .003, 0, .52); place("rug2", -17.9, 8.5, .003, 90, .42); place("art0", -20.61, 10.6, 1.35, 90, .62); place("sidetable", -18.55, 9.75, 0, 0, .95); place("bench", -14.2, 7.6, 0, 90, .8); place("ringlight", -17.6, 8.5, 4.2, 0, .7)
    with into("Furniture_Upper"):
        for x in (-6.7, .3, 7.0): place("bed", x, 7.8, 4.62); place("rug", x, 6.6, 4.613, 0, .75); [place("night", x+s*1.5, 8.7, 4.61) for s in (-1, 1)]; place("bench", x, 6.2, 4.62); place("ringlight", x, 5.5, 7.7, 0, .7); place("art1", x, 9.0, 6.4)
        [place("cur_s", -8.8+4.4*i+s*1.02, 2.5, 4.64, 0, (1, 1, .84)) for i in range(5) for s in (-1, 1)]

# ------------------------------------------------------------------ site
def steps_z(x, y): return -.35
def site():
    PX, PY0, PY1 = 57.5, -100, 76
    with into("Pool_Terrace"):
        px0, px1, py0, py1 = -7, 7, -17, -10.5; c = .42; W = -.13
        slabs([(-23, -22, 23, py0-c), (-23, py0-c, px0-c, py1+c), (px1+c, py0-c, 23, py1+c), (-23, py1+c, 23, -4), (-11, -4, 11, 2.0)], .9, .6, 'travertine', -.03, t=.035, gap=.006)
        slabs([(px0-c, py0-c, px1+c, py0+.03), (px0-c, py1-.03, px1+c, py1+c)], .7, .5, 'limestone', -.018, t=.055, gap=.004, bond=0, bev=.012); slabs([(px0-c, py0+.03, px0+.03, py1-.03), (px1-.03, py0+.03, px1+c, py1-.03)], .5, .65, 'limestone', -.018, t=.055, gap=.004, bond=0, bev=.012)
        plate(rect(-23, -22, 23, 13.8), [rect(px0-.05, py0-.05, px1+.05, py1+.05)], .30, 'limestone', Matrix.Translation((0, 0, -.215)), .01)
        d = -1.75; V = [(x, y, z) for z in (-.06, d) for x, y in rect(px0, py0, px1, py1)]; obj("shell", npmesh("shell", V, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], smooth=False), 'mosaic')
        rbox(px0-.004, py0-.004, d+.002 if False else d-.01, px1+.004, py1+.004, W, 'water', 0)
        [light_area(x, py0+.03, -.8, .22, .22, 40, (.7, .93, 1), (rad(90), 0, rad(180)), "poolL") for x in (-4.6, 0, 4.6)]
        tubes([[(px1-1.0+.0, py1+.35, -.02), (px1-1.0, py1+.35, .70), (px1-1.0, py1+.1, .85), (px1-1.0, py1-.2, .70), (px1-1.0, py1-.25, -1.2)], [(px1-1.55, py1+.35, -.02), (px1-1.55, py1+.35, .70), (px1-1.55, py1+.1, .85), (px1-1.55, py1-.2, .70), (px1-1.55, py1-.25, -1.2)]], .019, 'chrome', 4)
        for y0, y1, z in ((-22.45, -22, -.14), (-22.9, -22.45, -.25)): slabs([(-6, y0, 6, y1+.02)], 1.0, 1.0, 'travertine', z, t=.14, bond=0, bev=.012)
        for x in (-5.0, -3.7, 3.7, 5.0): place("lounger", x, -8.3+R.uniform(-.06, .06), -.03, R.uniform(-3, 3))
        for x in (-4.35, 4.35): place("umbrella", x, -7.4, -.03, 11); place("sidetable", x, -8.1, -.03, 0, .85)
        # loggia
        place("sofa_out", -6.6, .9, -.03); place("rug2", -6.6, -.35, -.028, 0, .95); place("ctable", -6.75, -.55, -.03, 0, .8); place("pacha", -4.6, -.4, -.03, -75); place("pacha", -8.7, -.4, -.03, 80)
        place("odtable", 6.6, .0, -.03); [place("ochair", 6.6-1.0+.67*i, s*.72, -.03, (180 if s < 0 else 0)+R.uniform(-5, 5)) for i in range(4) for s in (-1, 1)]
        for x in (-10.3, 10.3): place("pot_olive", x, 1.1, -.03, R.uniform(0, 360))
        for x in (-2.2, 2.2): place("pot_ball", x, 1.2, -.03)
        # courtyard + terrace pots
        for x, y, n in ((-10.2, -3.2, "pot_olive"), (10.2, -3.2, "pot_olive"), (-13.0, -4.75, "pot_ball"), (13.0, -4.75, "pot_ball"), (-19.0, -4.75, "pot_ball"), (19, -4.75, "pot_ball"), (-9, -9.2, "pot_agave"), (9, -9.2, "pot_agave"), (-9.3, -8.4, "pot_lav"), (9.4, -8.5, "pot_lav"), (-9.3, -2.9, "pot_lav"), (9.2, -2.8, "pot_agave"), (-6.8, -21.3, "pot_agave"), (6.8, -21.3, "pot_agave"), (-7.5, -21.5, "pot_lav"), (7.5, -21.5, "pot_lav")): place(n, x, y, -.03, R.uniform(0, 360), R.uniform(.92, 1.08))
        # pergola + summer kitchen
        for x in (-21.2, -17.8, -14.4):
            for y in (-17.0, -11.4): box(x, y, -.03, .42, .42, 2.75, 'plaster', .015); box(x, y, -.03, .52, .52, .22, 'limestone', .015); box(x, y, 2.62, .52, .52, .10, 'limestone', .015)
        [box(-17.8, y, 2.72, 7.9, .18, .24, 'beam', .015) for y in (-17.0, -11.4)]; [box(-21.4+.55*i, -14.2, 2.96, .10, 6.9, .17, 'beam_y', .012) for i in range(14)]; tubes([[(-21.7, y, 3.15), (-14.1, y, 3.15)] for y in np.arange(-17.4, -10.9, .45)], .018, 'beam')
        place("odtable", -17.4, -14.2, -.03, 90); [place("ochair", -17.4+s*.72, -14.2-1.0+.67*i, -.03, (90 if s < 0 else -90)+R.uniform(-5, 5)) for i in range(4) for s in (-1, 1)]
        rbox(-22.6, -16.9, -.03, -21.85, -11.5, .84, 'plaster', .01); rbox(-22.65, -16.95, .84, -21.80, -11.45, .90, 'nero', .006); place("egg", -21.3, -10.4, -.03, 90); rbox(-22.4, -14.9, .905, -21.95, -13.7, .915, 'steel', .003); tubes([[(-22.36, y, .93), (-21.99, y, .93)] for y in np.arange(-14.85, -13.72, .045)], .006, 'steel'); vase(-22.2, -12.2, .90) if False else None
        # fire lounge
        place("firepit", 16.5, -14, -.03); place("sofa_out", 16.5, -11.7, -.03, 0); place("sofa_out", 19.0, -14.1, -.03, -90); place("pacha", 14.5, -15.6, -.03, 135); place("pacha", 15.9, -16.6, -.03, 165); place("pot_olive", 21.6, -11.2, -.03); place("pot_olive", 21.6, -17.8, -.03, 90)
    with into("Entrance"):
        for x in (-3.6, 3.6): place("pot_olive", x, 18.0, -.32, 0, 1.15)
        lathe([(1.9, 0), (2.5, 0), (2.5, .10), (2.42, .14), (2.42, .5), (2.55, .54), (2.55, .62), (2.2, .62), (2.2, .18), (0, .18)], 'limestone', (0, 33, -.32), 96, angle=30); lathe([(0, .52), (2.21, .52)], 'water', (0, 33, -.32), 64)
        lathe([(.42, .1), (.42, .55), (.3, .62), (.18, .8), (.14, 1.1), (.2, 1.3), (.3, 1.36), (1.05, 1.62), (1.1, 1.70), (1.04, 1.70), (.4, 1.5), (.16, 1.52), (.11, 1.9), (.15, 2.05), (.52, 2.22), (.55, 2.28), (.5, 2.28), (.1, 2.18), (.07, 2.4), (.10, 2.5), (0, 2.6)], 'limestone', (0, 33, -.32), 64, angle=35)
        rings = lambda r, w_: [(0+(r+R.uniform(-.0, w_))*C(a), 33+(r+R.uniform(0, w_))*S(a), 0) for a in np.linspace(0, 2*pi, int(2*pi*r/.11), False)]
        with asset("cobbleset"): [cushion(0, 0, 0, .10, .10, .08, 'cobble', n=6, e=.4, puff=.1, noise=.006, seed=i, name=f"cob{i}") for i in range(5)]
        with asset("pebbleset"): [ball(0, 0, 0, .009, 'gravel', (1, R.uniform(.6, .95), R.uniform(.45, .7)), 7) for i in range(6)]
        P = [(x, y, -.375) for r_ in (2.75, 2.86, 11.8, 11.91, 12.02) for x, y, _ in rings(r_, .0) if not (y > 44 and abs(x) < 3)]+[(s*(3.1+.11*k), y, -.375) for s in (-1, 1) for k in range(3) for y in np.arange(44.6, 75, .11)]; scatter("cobbleset", P, np.c_[np.zeros((len(P), 2)), NP.uniform(-.1, .1, len(P))])
        cyl(0, 33, -.40, 12.0, .065, 'gravel_base', 0, 128); rbox(-3.1, 44, -.40, 3.1, 76.5, -.336, 'gravel_base', 0); rbox(-12, 17.6, -.41, 12, 27, -.337, 'gravel_base', 0); rbox(12, 21.0, -.41, 22, 30, -.338, 'gravel_base', 0)
        n = 60000; q = NP.uniform(-1, 1, (n, 2))*[12, 14]+[0, 31]; k = (np.hypot(q[:, 0], q[:, 1]-33) < 11.7) | (q[:, 1] < 27); q = q[k & (np.hypot(q[:, 0], q[:, 1]-33) > 3) & (q[:, 1] > 17.7)]; scatter("pebbleset", np.c_[q, np.full(len(q), -.331)], NP.uniform(0, 6, (len(q), 3)), NP.uniform(.6, 1.7, len(q)))
    with into("Site"):
        plate(rect(-PX, PY0, PX, PY1), [rect(-9, -19, 9, -8)], .06, 'ground', Matrix.Translation((0, 0, -.39)), 0).name = "lawn_base"
        # perimeter wall, coping, piers, gate
        for (a, b) in (((-PX, PY0), (PX, PY0)), ((PX, PY0), (PX, PY1)), ((PX, PY1), (3.6, PY1)), ((-3.6, PY1), (-PX, PY1)), ((-PX, PY1), (-PX, PY0))):
            wall(a, b, -.5, 1.75, .25, 'plaster', [], 0); m, L = wall_mtx(a, b); plate(rect(0, 1.75, L, 1.83), [], .36, 'limestone', m, .012); n = int(L/8); d = (Vector(b)-Vector(a))/n
            for i in range(n+1): p = Vector(a)+d*i; box(p.x, p.y, -.5, .5, .5, 2.55, 'plaster', .012); box(p.x, p.y, 2.05, .64, .64, .10, 'limestone', .015)
        for s in (-1, 1): box(s*3.6, PY1, -.5, .9, .9, 3.6, 'plaster', .015); box(s*3.6, PY1, 3.1, 1.1, 1.1, .16, 'limestone', .02); ball(s*3.6, PY1, 3.55, .30, 'limestone'); place("lantern", s*3.6, PY1-.46, 2.0); tubes([[(s*(.05+.12*i), PY1, -.25), (s*(.05+.12*i), PY1, 2.0+.6*(i/26)**2)] for i in range(27)], .011, 'iron'); [rbox(min(s*.02, s*3.15), PY1-.025, z, max(s*.02, s*3.15), PY1+.025, z+.05, 'iron') for z in (-.2, .9, 1.9)]
        # paths: stepping slabs across the lawn
        path = [(-.0+.9*S(i*.16), -23.6-.78*i, 0) for i in range(48)]
        for x, y, _ in path: box(x, y, -.37, 1.25+R.uniform(-.05, .05), .55, .05, 'travertine', .01, rot=(0, 0, R.uniform(-.04, .04)))
        # raised kitchen-garden beds
        for i in range(3):
            for j in range(4):
                x, y = 29+4.6*i, 1+3.6*j
                for s in (-1, 1): box(x, y+s*.65, -.36, 3.4, .06, .42, 'teak', .006); box(x+s*1.67, y, -.36, .06, 1.3, .42, 'teak_y', .006)
                rbox(x-1.65, y-.63, -.36, x+1.65, y+.63, -.02, 'soil', .01); [place("herb", x-1.35+.45*k, y+t*.3, -.0, R.uniform(0, 360), R.uniform(.7, 1.5)) for k in range(7) for t in (-1, 1)]
        for k in range(9): pass
    log("site hard")
    with into("Planting"):
        mask = lambda x, y: ((np.abs(x) < 23.05) & (y > -22.05) & (y < 14.2)) | ((np.abs(x) < 12.1) & (y > 14) & (y < 27)) | ((x > 11.9) & (x < 22.2) & (y > 13) & (y < 30)) | (np.hypot(x, y-33) < 12.15) | ((np.abs(x) < 3.4) & (y > 43)) | ((np.abs(x) < 6.05) & (y > -22.95) & (y < -22)) | ((x > 27.2) & (x < 40) & (y > .2) & (y < 12.6))
        gx, gy = np.meshgrid(np.arange(-56.9, 57, .97), np.arange(-99.4, 75.6, .97)); x, y = gx.ravel(), gy.ravel()
        # subdivide near hard edges so blades meet paving cleanly
        def clear(x, y, h): return ~(mask(x-h, y-h) | mask(x+h, y-h) | mask(x-h, y+h) | mask(x+h, y+h) | mask(x, y))
        big = clear(x, y, .56); P = np.c_[x[big], y[big], np.full(big.sum(), -.36)]; sc = np.c_[np.ones((len(P), 2)), NP.uniform(.75, 1.15, len(P))]
        xs, ys = x[~big], y[~big]; o_ = np.array([(a*.97/4, b*.97/4) for a in (-1.5, -.5, .5, 1.5) for b in (-1.5, -.5, .5, 1.5)]); X = (xs[:, None]+o_[:, 0]).ravel(); Y = (ys[:, None]+o_[:, 1]).ravel(); k = clear(X, Y, .125); P2 = np.c_[X[k], Y[k], np.full(k.sum(), -.36)]; s2 = np.c_[np.full((len(P2), 2), .27), NP.uniform(.75, 1.05, len(P2))]
        A = np.concatenate([P, P2]); st = np.array([(p[0], p[1]) for p in path]); dmin = np.min(np.hypot(A[:, 0, None]-st[:, 0], (A[:, 1, None]-st[:, 1])*1.8), 1); sA = np.concatenate([sc, s2]); sA[dmin < .62, 2] *= .55
        scatter("grassset", A, np.c_[np.zeros((len(A), 2)), NP.integers(0, 4, len(A))*pi/2], sA, name="lawn_grass"); log("grass", len(A))
        J = lambda n, r=(.88, 1.15): NP.uniform(*r, n)
        # lavender and roses at the terrace edge
        L = [(s*x, -22.55-.42*k, -.36) for s in (-1, 1) for k in (0, 1) for x in np.arange(6.6, 22.8, .46)]+[(s*23.5, y, -.36) for s in (-1, 1) for y in np.arange(-21.8, -4, .5)]; L = [(a+R.gauss(0, .05), b+R.gauss(0, .05), c_) for a, b, c_ in L]; scatter("S_lav", L, scl=J(len(L), (.85, 1.25)))
        L = [(s*24.3, y, -.36) for s in (-1, 1) for y in np.arange(-21.4, -4, .95)]+[(s*x, 14.6, -.36) for s in (-1,) for x in np.arange(4, 10.8, .95)]; scatter("S_rose", L, scl=J(len(L), (.8, 1.15)))
        # hedges: motor court, garden rooms, perimeter
        a = np.linspace(0, 2*pi, 80, False); L = [(12.7*C(t), 33+12.7*S(t), -.36, t+pi/2) for t in a if abs(12.7*C(t)) > 4.0 and not (33+12.7*S(t) < 30 and True)]+[(s*3.9, y, -.36, pi/2) for s in (-1, 1) for y in np.arange(46.5, 74, 1.0)]+[(s*x, -48, -.36, 0) for s in (-1, 1) for x in np.arange(3, 26, 1.0)]+[(s*26, y, -.36, pi/2) for s in (-1, 1) for y in np.arange(-47.5, -24, 1.0)]
        scatter("S_hedge", [q[:3] for q in L], [(0, 0, q[3]) for q in L], np.c_[np.full(len(L), 1.03), J(len(L), (.96, 1.04)), J(len(L), (.96, 1.04))])
        L = [(s*(PX-1.0), y, -.36, pi/2) for s in (-1, 1) for y in np.arange(PY0+1, PY1, 1.05)]+[(x, PY0+1, -.36, 0) for x in np.arange(-PX+1, PX, 1.05)]+[(x, PY1-1, -.36, 0) for x in np.arange(-PX+1, PX, 1.05) if abs(x) > 5]; scatter("S_hedgetall", [q[:3] for q in L], [(0, 0, q[3]) for q in L], np.c_[np.full(len(L), 1.05), J(len(L)), J(len(L), (1.0, 1.3))])
        # cypress sentinels / allee
        L = [(s*25.2, y) for s in (-1, 1) for y in ((-3.2, -.6, 13.4) if s > 0 else (-3.2, -.6, 2, 13.4))]+[(s*6.0, y) for s in (-1, 1) for y in np.arange(48, 75, 4.2)]+[(-11.8+.0, 15.6), (24.5, 23), (24.5, 26)]+[(s*27.5, -48) for s in (-1, 1)]+[(s*2.2, -61.6) for s in (-1, 1)]+[(-23.9, y) for y in (12.5,)]; scatter("S_cyp", [(x_, y_, -.36) for x_, y_ in L], scl=np.c_[J(len(L)), J(len(L)), J(len(L), (.78, 1.12))])
        # specimen olives, orchard, grove, shade belt
        L = [(-15.5, -30, 1.35), (15, -33, 1.45), (-20, -41, 1.2), (21.5, -42.5, 1.2), (-15.5, 24, 1.3), (-20, 46, 1.2), (16, 40, 1.35), (-19, 34, 1.2)]+[(x_+R.gauss(0, .3), y_+R.gauss(0, .3), R.uniform(1.0, 1.35)) for x_ in np.arange(-51, -29, 7) for y_ in np.arange(-92, -26, 7.3)]; scatter("S_olive", [(a_, b_, -.38) for a_, b_, _ in L], scl=[q[2] for q in L])
        L = [(x_+R.gauss(0, .15), y_+R.gauss(0, .15), -.37) for x_ in np.arange(31, 54, 4.6) for y_ in np.arange(-92, -26, 4.7)]+[(x_, -88+0*x_, -.37) for x_ in np.arange(-18, 19, 5.2)]; scatter("S_cit", L, scl=J(len(L), (1.0, 1.4)))
        L = [(x_+R.gauss(0, 1.2), 0+y_+R.gauss(0, 1.2)) for x_ in (-51, -42, -33) for y_ in np.arange(-10, 72, 10.5)]+[(x_+R.gauss(0, 1.2), y_+R.gauss(0, 1.2)) for x_ in (47, 53) for y_ in np.arange(-12, 72, 10)]+[(30, 27), (33, 40), (26, 50), (38, 56), (30, 66), (-24, 48), (-22, 60), (-14, 68), (18, 62), (-28, 20)]+[(x_, -96) for x_ in np.arange(-50, 51, 12.5)]; L = [q for q in L if not (26 < q[0] < 42 and -2 < q[1] < 15)]; scatter("S_shade", [(a_, b_, -.4) for a_, b_ in L], scl=J(len(L), (.85, 1.3)))
        for x_, y_, i in ((-11.6, -19.6, 0), (12.4, -19.6, 1), (-26.8, -23.6, 1), (27, -23.8, 0), (-10.4, 22.5, 0), (9.6, 22.5, 1)): place(f"palm{i}", x_, y_, -.36, R.uniform(0, 360), R.uniform(.9, 1.05))
        for x_ in (-11.6, 12.4): plate([(x_+.62*C(a_), -19.6+.62*S(a_)) for a_ in np.linspace(0, 2*pi, 40, False)], [[(x_+.5*C(a_), -19.6+.5*S(a_)) for a_ in np.linspace(0, 2*pi, 40, False)]], .10, 'limestone', Matrix.Translation((0, 0, -.0)), .015); cyl(x_, -19.6, -.05, .5, .05, 'soil', 0)
        # bougainvillea: arcade corners, wing walls, pergola canopy
        L, Q = [], []
        def climb(pts, sc_=(.75, 1.05)):
            for p in pts: L.append(p); Q.append((R.uniform(-.2, .2), R.uniform(-.2, .2), R.uniform(0, 6.28))); 
        def vine(x, y, z0, z1, dx=0): tubes([[(x+dx*t+.05*S(t*9+k), y+.03*C(t*7+k), z0+(z1-z0)*t) for t in np.linspace(0, 1, 16)] for k in range(3)], .016, 'bark')
        for s in (-1, 1): vine(s*10.75, -2.2, -.3, 4.4); climb([(s*(10.7-.1*k*(k % 2)), -2.25, 1.7+.42*k) for k in range(7)]); climb([(s*(10.4-.62*k), -2.2-.05*(k % 2), 4.45+.12*S(k*1.7)) for k in range(6 if s < 0 else 4)])
        vine(-20.6, -4.2, -.3, 3.6); climb([(-20.6+.25*S(k), -4.25, 1.6+.45*k) for k in range(6)]); climb([(-20.2+.6*k, -4.3, 4.05+.1*S(k*2)) for k in range(4)])
        vine(20.7, -4.2, -.3, 3.4); climb([(20.6-.2*S(k), -4.25, 1.9+.45*k) for k in range(5)])
        scatter("S_boug", L, Q, J(len(L), (.62, 1.0))); vine(-14.4, -17.3, -.03, 3.1); vine(-21.2, -11.1, -.03, 3.1)
        L = [(R.uniform(-21.6, -14.2), R.uniform(-17.4, -11.0), 3.26+R.uniform(-.05, .15)) for _ in range(26)]; scatter("S_bougtop", L, scl=J(len(L), (.75, 1.1)))
        L = [(x_, y_, -.34) for x_, y_ in [(s*24.6, -23.2+0*k) for s in (-1, 1) for k in (1,)]]; [place("agave1", a_, b_, c_, R.uniform(0, 360), 1.3) for a_, b_, c_ in L]
        # flower beds against the wings (gravel mulch pockets) on side elevations
        L = [(s*21.9, y_, -.05) for s in (-1, 1) for y_ in np.arange(-3, 12, .6)]; scatter("S_lav", L, scl=J(len(L), (1, 1.4)))
        # fallen leaves / petals on terrace
        with asset("litter"): veg.leaves("lt0", np.zeros((1, 3)), np.array([[1., 0, .1]]), .06, .022, 'l_tree', .0, .3); veg.leaves("lt1", np.zeros((1, 3)), np.array([[1., 0, .2]]), .035, .028, 'l_boug', .0, .5)
        n = 520; q = np.c_[NP.uniform(-22, 22, n), NP.uniform(-21.8, -4.3, n)]; w_ = NP.random(n) < .45; q[w_] = np.c_[NP.normal(-17.8, 3, w_.sum()), NP.normal(-14, 3, w_.sum())]; q = q[~((np.abs(q[:, 0]) < 7.1) & (q[:, 1] > -17.1) & (q[:, 1] < -10.4)) & (q[:, 1] < -4.2) & (q[:, 1] > -21.9) & (np.abs(q[:, 0]) < 22.8)]
        scatter("litter", np.c_[q, np.full(len(q), -.026)], np.c_[NP.normal(0, .2, (len(q), 2)), NP.uniform(0, 6.3, len(q))])
    with into("Landscape"):
        n = 220; e = np.sign(np.linspace(-1, 1, n))*np.abs(np.linspace(-1, 1, n))**2.2*6500
        def hgt(x, y):
            d = np.maximum(np.maximum(np.abs(x)-58, np.maximum(-101-y, y-77)), 0); k = np.clip(d/500, 0, 1)**1.4; f = 0
            for i, (a_, l_) in enumerate(((70, 1100), (34, 480), (11, 190), (3, 70))): f = f+a_*(np.sin(x/l_*2.1+i*1.7+1.3*np.sin(y/l_*1.3+i))*np.cos(y/l_*1.9+i*2.3+1.1*np.sin(x/l_*1.7))+.55)
            r = np.hypot(x, y); far = np.clip((r-2200)/2600, 0, 1)**1.3*(330+170*np.sin(np.arctan2(y, x)*7+1)+110*np.sin(np.arctan2(y, x)*17)+60*np.sin(np.arctan2(y, x)*39+r/300)); return -.45-.15*(d > 0)+k*np.maximum(f, -6)+far
        X, Y = np.meshgrid(e, e, indexing='ij'); V = np.c_[X.ravel(), Y.ravel(), hgt(X, Y).ravel()]; F = np.array([(i*n+j, (i+1)*n+j, (i+1)*n+j+1, i*n+j+1) for i in range(n-1) for j in range(n-1) if not (abs(e[i]) < 50 and abs(e[j]) < 65)]); obj("terrain", npmesh("terrain", V, F), 'hills')
        m = 5200; a_ = NP.uniform(0, 2*pi, m); r_ = 70+NP.beta(1.1, 2.4, m)*1100; x_, y_ = r_*np.cos(a_), r_*np.sin(a_)*1.15; cl = np.sin(x_/90+1)*np.cos(y_/75)+.5*np.sin(x_/33)*np.sin(y_/29+2); k = ((np.abs(x_) > 63) | (y_ > 83) | (y_ < -106)) & (cl > -.35); x_, y_ = x_[k], y_[k]; z_ = hgt(x_, y_)-.3; kd = NP.random(len(x_))
        for nm, q, sr in (("S_shade", kd < .62, (.8, 1.7)), ("S_olive", (kd >= .62) & (kd < .88), (1.1, 1.8)), ("S_cyp", kd >= .88, (.8, 1.3))): scatter(nm, np.c_[x_[q], y_[q], z_[q]], scl=J(q.sum(), sr))
    log("planting")

def main(out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mats.make_all(); log("materials"); veg.build_all(); log("vegetation"); furn.build(); tiles_prefab(); log("furniture"); house(); log("house"); furnish(); site(); log("site")
    import shots; shots.setup(); bpy.context.scene["credits"] = "Procedural Mediterranean farmhouse"
    bpy.ops.wm.save_as_mainfile(filepath=out, compress=True); log("saved", os.path.getsize(out)//2**20, "MB", len(bpy.data.objects), "objects")
if __name__ == "__main__": main(sys.argv[-1])
