"""Furniture, fixtures and joinery prefabs. Front faces -Y, origin on the floor."""
from core import *
C = math.cos; S = math.sin; rad = math.radians

def sim(ob, frames, colliders=(), pressure=None, q=6, mass=.3, pin=None, stiff=8, bend=.4, name="cloth"):
    sc = bpy.context.scene; cm = ob.modifiers.new("cl", 'CLOTH'); s = cm.settings; s.quality = q; s.mass = mass; s.tension_stiffness = stiff; s.compression_stiffness = stiff; s.bending_stiffness = bend; s.air_damping = 2
    if pressure: s.use_pressure = True; s.uniform_pressure_force = pressure; s.effector_weights.gravity = 0; s.shrink_min = -.08
    cm.collision_settings.use_self_collision = False; cm.collision_settings.distance_min = .012
    for c in colliders: c.modifiers.new("co", 'COLLISION'); c.collision.thickness_outer = .012; c.collision.cloth_friction = 12
    cm.point_cache.frame_end = frames
    for f in range(1, frames+1): sc.frame_set(f)
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.name = name; sc.frame_set(1); return me

def grid(n, m, sx, sy, z=0):
    V = [((i/n-.5)*sx, (j/m-.5)*sy, z) for i in range(n+1) for j in range(m+1)]; F = [(i*(m+1)+j, (i+1)*(m+1)+j, (i+1)*(m+1)+j+1, i*(m+1)+j+1) for i in range(n) for j in range(m)]; return V, F

SOFT = {}
def make_soft():
    with into("SIM"):
        for nm, sx, sy in (("pillow_sq", .52, .52), ("pillow_re", .60, .38), ("pillow_bed", .74, .50)):
            n = 34; V, F = grid(n, n, sx, sy); k = len(V); idx = lambda i, j: i*(n+1)+j; mp = {}
            V2 = list(V); 
            for i in range(n+1):
                for j in range(n+1):
                    if i in (0, n) or j in (0, n): mp[idx(i, j)] = idx(i, j)
                    else: mp[idx(i, j)] = len(V2); x, y, _ = V[idx(i, j)]; V2.append((x, y, -.004))
            V2 = [(x+R.gauss(0, .0008), y+R.gauss(0, .0008), z+(.004 if q < k else 0)) for q, (x, y, z) in enumerate(V2)]
            o = obj(nm, npmesh(nm, V2, F+[tuple(mp[q] for q in f[::-1]) for f in F]), 'linen'); me = sim(o, 26, pressure=5.5, bend=.15, stiff=14, name=nm); me.shade_smooth(); SOFT[nm] = me
        # duvet over mattress
        bed = box(0, 0, 0, 1.98, 2.08, .30, 'linen', .09); V, F = grid(110, 88, 2.75, 1.9, .36)
        V = [(x+R.gauss(0, .003), y, z+.018*S(x*7+y*3)*S(y*6)) for x, y, z in V]; o = obj("duvet", npmesh("duvet", V, F), 'linen')
        fl = box(0, 0, -.5, 6, 6, .1, 'linen'); SOFT["duvet"] = sim(o, 42, (bed, fl), q=7, mass=.5, stiff=12, bend=2.0, name="duvet")
        V, F = grid(80, 34, 2.5, .75, .42); V = [(x+R.gauss(0, .003), y+.03*S(x*5), z+.012*S(x*9+y*5)) for x, y, z in V]; o2 = obj("throw", npmesh("throw", V, F), 'linen'); SOFT["throw"] = sim(o2, 40, (bed, fl), mass=.4, bend=.5, name="throw")
    for me in SOFT.values(): me.shade_smooth()
    c = bpy.data.collections["SIM"]
    for o in list(c.objects): bpy.data.objects.remove(o)
    bpy.data.collections.remove(c)

def soft(nm, mat, x, y, z, rot=(0, 0, 0), s=(1, 1, 1), thick=0):
    o = obj(nm, SOFT[nm].copy(), mat, (x, y, z), tuple(rad(a) for a in rot)); o.scale = s
    if thick: md = o.modifiers.new("t", 'SOLIDIFY'); md.thickness = thick; md.offset = 1
    md = o.modifiers.new("s", 'SUBSURF'); md.levels = md.render_levels = 1; return o

def curtain(name, w, h, mat, seed=1, folds=None):
    rg = random.Random(seed); n = int(w*90); m = 14; V = []; f = folds or w*8.5; ph = [rg.uniform(0, 6) for _ in range(4)]
    for j in range(m+1):
        z = h*(1-j/m); t = j/m; am = .035+.022*t
        for i in range(n+1):
            x = w*i/n; V.append((x-w/2+.012*S(x*9+z*1.7+ph[0]), am*S(2*pi*f*x/w+.55*S(x*5+ph[1])+.3*t*S(x*3+ph[2]))+.01*S(z*2.3+x*4), z))
    F = [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(m) for i in range(n)]
    with asset(name): obj(name, npmesh(name, V, F), mat)

def books(x0, x1, y, z, hmax, seed, d=.2):
    rg = random.Random(seed); x = x0; pal = ['linen_white', 'linen_rust', 'linen_blue', 'linen_grey', 'linen_olive', 'linen_sand', 'black', 'paper', 'linen']
    while x < x1-.05:
        w = rg.uniform(.018, .05); h = min(hmax, rg.uniform(.19, .31)); dd = rg.uniform(.15, d); tl = 0 if rg.random() < .88 else rad(rg.uniform(4, 9))
        box(x+w/2, y-d/2+dd/2, z, w, dd, h, rg.choice(pal), .0025, rot=(0, tl, 0)); x += w+.0015+(h*S(tl))

def vase(x, y, z, h, mat, k=0):
    P = [[(0, 0), (.28, 0), (.42, .18), (.5, .45), (.40, .72), (.18, .86), (.16, .95), (.21, 1), (.185, 1), (.14, .94), (.0, .9)], [(0, 0), (.2, 0), (.24, .3), (.30, .7), (.26, .95), (.29, 1), (.26, 1), (.22, .94), (0, .9)], [(0, 0), (.3, 0), (.55, .25), (.62, .5), (.5, .8), (.36, .95), (.40, 1), (.36, 1), (.3, .94), (0, .9)]][k]
    # smooth profile
    q = np.array(P); t = np.linspace(0, len(P)-1, 46); from_ = [(float(np.interp(a, range(len(P)), q[:, 0])), float(np.interp(a, range(len(P)), q[:, 1]))) for a in t]
    for _ in range(2): from_ = [from_[0]]+[((from_[i-1][0]+2*from_[i][0]+from_[i+1][0])/4, (from_[i-1][1]+2*from_[i][1]+from_[i+1][1])/4) for i in range(1, len(from_)-1)]+[from_[-1]]
    return lathe([(a*h, b*h) for a, b in from_], mat, (x, y, z), angle=80)

def branch_stems(x, y, z, h, seed, mat='l_olive', n=6):
    import veg; rg = random.Random(seed); br, P, D = [], [], []
    for i in range(n):
        a = rg.uniform(0, 6.3); l = rg.uniform(.15, .5); pts = [Vector((x, y, z)) + Vector((C(a)*l*t*t*h, S(a)*l*t*t*h, h*t)) for t in np.linspace(0, 1, 7)]; br.append((pts, [.004*(1-.7*t) for t in np.linspace(0, 1, 7)]))
        for k in range(38):
            t = rg.uniform(2, 6); j = min(5, int(t)); P.append(pts[j].lerp(pts[j+1], t-j)); D.append((rg.gauss(0, 1), rg.gauss(0, 1), .8))
    veg.tubemesh(br, 'bark', 'stems'); veg.leaves('stemleaf', np.array(P), np.array(D), .075, .02, mat)

def rope_seat(sx, sy, z, mat='rope'):
    ln = []
    for i in range(34):
        t = i/33-.5; 
        ln.append([(t*sx*(1 if True else 1), -sy/2, z), (t*sx*.35, 0, z-.022), (t*sx, sy/2, z)]) ; ln.append([(-sx/2, t*sy, z+.002), (0, t*sy*.35, z-.02), (sx/2, t*sy, z+.002)])
    tubes(ln, .0042, mat, 1)

def build():
    make_soft()
    # ---------- living ----------
    def sofa(name, w, seats, mat='linen', depth=1.02, cush=('linen_rust', 'linen_olive', 'linen_white'), arms=True):
        with asset(name):
            box(0, .02, .10, w, depth-.04, .13, mat, .02); cushion(0, depth/2-.12, .16, w, .24, .54, mat, e=.3, puff=.05)
            for s in ((-1, 1) if arms else ()): cushion(s*(w/2-.11), -.02, .16, .22, depth-.06, .44, mat, e=.32, puff=.05, seed=s)
            iw = (w-(.46 if arms else .02))/seats
            for i in range(seats):
                x = -iw*seats/2+iw*(i+.5); cushion(x, -.12, .225, iw-.012, depth-.24, .22, mat, e=.30, puff=.16, seed=i, noise=.005); cushion(x, depth/2-.31, .44, iw-.03, .23, .46, mat, e=.42, puff=.3, seed=i+7, rot=(rad(-13), 0, 0), noise=.009)
            x0 = w/2-.42
            for i, (x, m, nm) in enumerate(((-x0, cush[0], "pillow_sq"), (-x0+.36, cush[1], "pillow_re"), (x0, cush[2], "pillow_sq"))): soft(nm, m, x, -.02-.05*i, .66 if nm == "pillow_sq" else .60, (72, 0, (12, 4, -14)[i]), (1, 1, 1.15))
            for sx in (-1, 1):
                for sy in (-1, 1): box(sx*(w/2-.12), sy*(depth/2-.12), 0, .05, .05, .10, 'bronze')
    sofa("sofa3", 3.1, 3); sofa("sofa2", 2.4, 2, 'linen', cush=('linen_olive', 'linen_sand', 'linen_rust')); sofa("sofa_out", 2.6, 3, 'outdoor', .95, ('linen_blue', 'linen_white', 'linen_blue'))
    with asset("pacha"):   # low boucle lounge chair (Gubi Pacha type)
        cushion(0, -.05, .05, .84, .80, .20, 'boucle', e=.48, puff=.18); cushion(0, -.12, .23, .76, .70, .21, 'boucle', e=.48, puff=.22); cushion(0, .30, .22, .86, .34, .48, 'boucle', e=.48, puff=.3, rot=(rad(-14), 0, 0))
        for s in (-1, 1): cushion(s*.40, .02, .20, .22, .62, .30, 'boucle', e=.49, puff=.2)
    with asset("barcelona"):
        for s in (-1, 1):
            x = s*.33; a = [(x, .40, 0), (x, .13, .24), (x, -.14, .36), (x, -.40, .40)]; b = [(x, -.36, 0), (x, -.05, .20), (x, .22, .48), (x, .40, .82)]
            for q in (a, b):
                t = tube(q, .5, 'chrome', bez=True); t.data.bevel_mode = 'ROUND'; t.data.bevel_depth = 0; t.data.extrude = .017; t.data.dimensions = '3D'; t.modifiers.new("s", 'SOLIDIFY').thickness = .012; t.data.twist_mode = 'Z_UP'
        for y, z in ((-.36, .40), (.36, .76), (.12, .33)): tube([(-.34, y, z), (.34, y, z)], .007, 'chrome')
        for (sy, y, z, r) in ((.60, -.08, .355, rad(-6)), (.58, .33, .43, rad(68))):
            n = 60; V, F = [], []
            for sd in (1, -1):
                for i in range(n+1):
                    for j in range(n+1):
                        u, v = i/n-.5, j/n-.5; e = (1-(2*abs(u))**10)*(1-(2*abs(v))**10); tf = (abs(S(pi*5*(u+.5)))*abs(S(pi*4*(v+.5))))**.35; V.append((u*.74, v*sy, sd*(.03+.03*tf)*max(e, 0)**.5))
            for q in range(2):
                for i in range(n):
                    for j in range(n): b = q*(n+1)**2+i*(n+1)+j; f = (b, b+n+1, b+n+2, b+1); F.append(f if q == 0 else f[::-1])
            obj("bc", npmesh("bc", V, F), 'leather', (0, y, z+(.0 if r < 0 else .24)), (r, 0, 0)) if r < 0 else obj("bc", npmesh("bc", V, F), 'leather', (0, y-.05, .69), (r, 0, 0))
    with asset("noguchi"):
        pts = [(.64*C(a)*(1+.10*C(3*a+.4)), .46*S(a)*(1+.10*C(3*a+.4))) for a in np.linspace(0, 2*pi, 72, False)]; plate(pts, [], .019, 'glass_solid', Matrix.Translation((0, 0, .395)), .006)
        for r, mir in ((0, 1), (200, 1)):
            o = plate([(-.42, 0), (-.30, 0), (-.05, .10), (.22, .035), (.40, .0), (.47, .06), (.40, .15), (.22, .22), (.12, .34), (.03, .375), (-.03, .33), (-.02, .24), (-.18, .16), (-.36, .09)], [], .042, 'walnut', None, .012); bv = o.modifiers.new("sb", 'SUBSURF'); bv.levels = bv.render_levels = 0
            o.matrix_world = Matrix.Rotation(rad(r+20), 4, 'Z') @ Matrix.Rotation(rad(90), 4, 'X') @ Matrix.Translation((0, .005, .10))
        for i, (m, w) in enumerate((('linen_sand', .30), ('linen_white', .27), ('linen_rust', .23))): box(-.2+.01*i, .05, .405+.028*i, w, w*.76, .027, m, .002, rot=(0, 0, .2+.12*i))
        vase(.24, -.06, .405, .17, 'ceramic', 2); branch_stems(.24, -.06, .56, .38, 3)
        cyl(.02, -.22, .405, .055, .018, 'brass'); cyl(.02, -.22, .423, .036, .07, 'candle')
    with asset("ctable"):   # travertine drum coffee table
        cyl(0, 0, 0, .55, .30, 'emperador', .012, 80); cyl(.62, .42, 0, .32, .42, 'travertine', .012, 64); vase(-.12, .1, .30, .22, 'terracotta', 2); branch_stems(-.12, .1, .48, .5, 9)
        for i, m in enumerate(('linen_blue', 'paper', 'linen_rust')): box(.2, -.15, .30+.03*i, .3-.03*i, .23-.02*i, .03, m, .002, rot=(0, 0, .3+.1*i))
        lathe([(0, .008), (.10, .012), (.15, .045), (.155, .045), (.105, .004), (0, 0)], 'brass', (.62, .42, .42)) 
    with asset("arco"):   # Flos-Arco-type arc lamp
        box(0, 0, 0, .24, .18, .55, 'calacatta', .012); tube([(0, 0, .5), (0, 0, 1.5), (.35, 0, 2.15), (1.05, 0, 2.42), (1.75, 0, 2.28), (2.05, 0, 2.02)], .012, 'steel', bez=True)
        prof = [(.02, .20), (.09, .185), (.14, .13), (.16, .05), (.162, 0), (.158, 0), (.155, .05), (.135, .125), (.085, .178), (0, .19)]; lathe(prof, 'chrome', (2.08, 0, 1.80)); ball(2.08, 0, 1.88, .045, 'bulb'); light_pt(2.08, 0, 1.78, 18)
    with asset("sidetable"): cyl(0, 0, 0, .16, .02, 'brass'); cyl(0, 0, .02, .013, .46, 'brass'); cyl(0, 0, .48, .23, .02, 'nero', .005, 64)
    with asset("tablelamp"): vase(0, 0, 0, .36, 'ceramic', 0); cyl(0, 0, .35, .008, .08, 'brass'); lathe([(.13, .62), (.19, .40), (.187, .40), (.127, .62)], 'sheer', (0, 0, 0)); ball(0, 0, .48, .03, 'bulb'); light_pt(0, 0, .5, 9)
    for nm, w, d in (("rug", 5.2, 3.6), ("rug2", 3.4, 2.6), ("rug3", 2.6, 4.6)):
        with asset(nm):
            o = box(0, 0, 0, w, d, .016, 'rug', .006); tubes([[(-w/2-R.uniform(.05, .08), -d/2+d*i/150+R.uniform(-.006, .006), .003), (-w/2, -d/2+d*i/150, .008)] for i in range(151)]+[[(w/2+R.uniform(.05, .08), -d/2+d*i/150+R.uniform(-.006, .006), .003), (w/2, -d/2+d*i/150, .008)] for i in range(151)], .0022, 'linen_white', 1)
    with asset("fireplace"):   # carved limestone, against wall at +Y=0 plane
        for s in (-1, 1): rbox(s*.95-.16, -.32, 0, s*.95+.16, 0, 1.18, 'stone_in', .02); rbox(s*.95-.20, -.36, 0, s*.95+.20, 0, .14, 'stone_in', .015); rbox(s*.95-.19, -.35, 1.05, s*.95+.19, 0, 1.14, 'stone_in', .02)
        plate([(-1.13, 1.14), (1.13, 1.14), (1.13, 1.52), (-1.13, 1.52)], [], .33, 'stone_in', Matrix.Translation((0, -.165, 0)) @ Matrix.Rotation(rad(90), 4, 'X'), .015); rbox(-1.3, -.46, 1.52, 1.3, 0, 1.60, 'stone_in', .02); rbox(-1.22, -.40, 1.46, 1.22, 0, 1.53, 'stone_in', .02)
        # chimney breast tapering to the ceiling
        V = [(-1.0, -.20, 1.60), (1.0, -.20, 1.60), (1.0, 0, 1.60), (-1.0, 0, 1.60), (-.72, -.19, 4.25), (.72, -.19, 4.25), (.75, 0, 4.25), (-.75, 0, 4.25)]; obj("breast", npmesh("b", V, [(0, 1, 5, 4), (1, 2, 6, 5), (3, 0, 4, 7)], smooth=False), 'plaster_in')
        rbox(-.79, -.03, 0, .79, -.01, 1.14, 'black'); rbox(-1.35, -.75, -.0, 1.35, 0, .035, 'nero', .006)
        for s in (-1, 1): tube([(s*.38, -.30, .04), (s*.38, -.30, .22)], .012, 'iron'); 
        tubes([[(-.4, -.30+.0, .14), (.4, -.30, .14)], [(-.4, -.12, .14), (.4, -.12, .14)]]+[[(-.38+.095*i, -.32, .145), (-.38+.095*i, -.08, .145)] for i in range(9)], .008, 'iron')
        for i, (x, y, z, r) in enumerate(((-.05, -.24, .20, 5), (.04, -.13, .20, -7), (0, -.18, .29, 24))): cyl(x-.32*C(rad(r)), y-.32*S(rad(r)), z, .055, .64, 'bark', rot=(0, rad(90), rad(r)))
        for i in range(16):
            x = R.uniform(-.26, .26); h = R.uniform(.12, .34)*(1-abs(x)*1.6); lathe([(0, 0), (.028, .04), (.03, .09), (.018, .6*h+.05), (.0, h+.08)], 'flame', (x, R.uniform(-.24, -.12), .27), 8, angle=180)
        light_pt(0, -.3, .42, 22, (1, .42, .13), .12)
        vase(-1.0, -.31, 1.60, .42, 'terracotta', 0); vase(-.66, -.33, 1.60, .24, 'ceramic', 2); vase(.95, -.31, 1.60, .34, 'nero', 1); branch_stems(.95, -.31, 1.9, .55, 5)
        for i, h in enumerate((.12, .2, .16)): cyl(.42+.12*i, -.33-.03*(i % 2), 1.60, .034, h, 'candle')
    for i, (w, h) in enumerate(((1.5, 1.9), (1.8, 1.25), (1.0, 1.3), (1.8, 1.25))):
        with asset(f"art{i}"):
            box(0, -.02, 0, w-.05, .022, h, f'art{min(i, 2)}', .001)
            for s in (-1, 1): box(s*w/2, -.022, -.02, .025, .045, h+.04, 'oak_z')
            for z in (-.02, h-.005): box(0, -.022, z, w, .045, .025, 'oak')
    with asset("shelf"):   # built-in 2.6 m bookcase
        W, H, D = 2.6, 2.9, .36
        for x in np.linspace(-W/2, W/2, 4): box(x, -D/2, 0, .035, D, H, 'oak_z')
        zs = [0.02, .72, 1.12, 1.52, 1.92, 2.34, H-.035]
        for z in zs: box(0, -D/2, z, W, D, .032, 'oak')
        rbox(-W/2, -.02, 0, W/2, 0, H, 'oak')
        for i in range(3): box(-W/2+W/3*(i+.5), -D+.008, .06, W/3-.045, .02, .65, 'oak_z', .003); cyl(-W/2+W/3*(i+.5)+.3, -D-.012, .42, .008, .03, 'brass', rot=(rad(90), 0, 0))
        sd = 0
        for j in range(1, 6):
            for i in range(3):
                x0 = -W/2+W/3*i+.03; x1 = x0+W/3-.06; z = zs[j]+.033; sd += 1; k = (i*2+j*3) % 5
                if k in (0, 3): books(x0, x1-.05*R.random(), -.16, z, .34, sd)
                elif k == 1: books(x0, x0+.42, -.16, z, .34, sd); vase(x1-.17, -.18, z, .25, ('ceramic', 'terracotta', 'nero')[sd % 3], sd % 3)
                elif k == 2: vase(x0+.2, -.18, z, .28, ('terracotta', 'ceramic')[sd % 2], sd % 3); [box(x1-.2, -.17, z+.035*q, .28-.03*q, .2, .034, ('linen_white', 'linen_blue', 'linen_sand')[q], .002, rot=(0, 0, .1*q)) for q in range(3)]
                else: books(x0+.35, x1, -.16, z, .34, sd); lathe([(0, .01), (.09, .015), (.13, .06), (.135, .06), (.095, 0), (0, 0)], 'brass', (x0+.17, -.17, z))
        light_area(0, -D+.03, H-.045, W-.1, .02, 6, name="shelfled")
    with asset("console"):
        box(0, 0, .82, 1.9, .42, .05, 'calacatta', .006)
        for s in (-1, 1): box(s*.72, 0, 0, .30, .30, .82, 'calacatta', .01)
        vase(-.6, 0, .87, .46, 'terracotta', 0); branch_stems(-.6, 0, 1.25, .8, 12, n=9); [box(.45, 0, .87+.035*i, .34-.03*i, .25, .034, m, .002, rot=(0, 0, .1*i)) for i, m in enumerate(('linen_grey', 'linen_white', 'linen_rust'))]; lathe([(0, .01), (.11, .015), (.17, .07), (.175, .07), (.115, 0), (0, 0)], 'brass', (0.02, 0, .87))
    with asset("ringlight"):   # forged-iron ring chandelier, hangs from z=0 downward
        for rr, z in ((.72, -1.55), (.42, -1.15)):
            lathe([(rr-.012, z), (rr+.012, z), (rr+.012, z+.05), (rr-.012, z+.05), (rr-.012, z)], 'iron', n=96); n = 12 if rr > .5 else 8
            for i in range(n):
                a = 2*pi*i/n; x, y = rr*C(a), rr*S(a); cyl(x, y, z+.05, .034, .012, 'iron', n=16); cyl(x, y, z+.06, .013, .11, 'candle', n=16); lathe([(0, 0), (.012, .012), (.014, .03), (.006, .055), (0, .07)], 'bulb', (x, y, z+.172), 12, angle=180)
        tubes([[(.72*C(a), .72*S(a), -1.5), (.42*C(a), .42*S(a), -1.12), (0, 0, -.55)] for a in np.linspace(0, 2*pi, 4, False)], .007, 'iron'); cyl(0, 0, -.6, .012, .6, 'iron'); cyl(0, 0, -.04, .08, .04, 'iron'); light_pt(0, 0, -1.3, 70, r=.5)
    with asset("tv"): box(0, -.02, 0, 1.9, .03, 1.08, 'black', .004); box(0, -.0365, .008, 1.884, .002, 1.064, 'screen', 0)
    with asset("figpot"): lathe([(0, 0), (.20, 0), (.24, .05), (.27, .38), (.28, .42), (.255, .42), (.245, .36), (0, .36)], 'basin'); cyl(0, 0, .34, .24, .03, 'soil'); place("fig", 0, 0, .36)
    # ---------- dining ----------
    with asset("dtable"):
        L = 3.4; W = 1.12; pts = [(math.copysign(abs(C(a))**.42, C(a))*L/2, math.copysign(abs(S(a))**.42, S(a))*W/2) for a in np.linspace(0, 2*pi, 96, False)]; plate(pts, [], .05, 'oak', Matrix.Translation((0, 0, .725)), .014)
        for s in (-1, 1): lathe([(.0, 0), (.33, 0), (.33, .03), (.22, .16), (.16, .36), (.2, .58), (.30, .70), (0, .70)], 'oak_z', (s*.95, 0, 0), 64, angle=70)
        for i in range(5):
            for s in (-1, 1):
                x = -1.28+.64*i; y = s*.36; lathe([(0, .004), (.09, .006), (.135, .02), (.137, .023), (.09, .011), (0, .010)], 'basin', (x, y, .75)); lathe([(0, .004), (.06, .006), (.10, .018), (.102, .021), (.06, .011), (0, .010)], 'ceramic', (x, y, .763))
                box(x-.19, y, .75, .10, .2, .008, 'linen_sand', .003, rot=(0, 0, .04)); [box(x-.19+q, y, .759, .008, .18, .003, 'brass', .001) for q in (-.015, .015)]; box(x+.175, y, .75, .008, .2, .003, 'brass', .001)
                lathe([(0, 0), (.035, 0), (.034, .003), (.004, .008), (.0035, .085), (.022, .105), (.038, .14), (.034, .20), (.0325, .20), (.036, .14), (.02, .108), (0, .10)], 'glass_solid', (x+.17, y-s*.17, .75), 24)
        vase(0, 0, .75, .26, 'terracotta', 2); branch_stems(0, 0, .97, .55, 21, n=11)
        for x in (-.75, -.6, .62, .8): cyl(x, .02*(x > 0), .75, .028, .02, 'brass', n=24); cyl(x, .02*(x > 0), .77, .011, .24, 'candle', n=16)
    with asset("wishbone"):   # Wegner CH24 type
        m = 'oak_z'; fr = [(-.235, -.21), (.235, -.21)]; bk = [(-.20, .19), (.20, .19)]
        for x, y in fr: tube([(x*1.08, y-.02, 0), (x, y, .22), (x*.98, y, .44)], .017, m, taper=(.75, 1, .85))
        for s in (-1, 1): tube([(s*.21, .23, 0), (s*.205, .19, .25), (s*.215, .175, .45), (s*.262, .10, .60), (s*.268, .02, .70)], .017, m, bez=True, taper=(.75, 1, 1.05, .9, .75))
        arc = [(.285*C(a), .235*S(a)-.02, .70+.035*max(0, S(a))) for a in np.linspace(rad(-22), rad(202), 26)]; tube(arc, .0155, m, taper=[.8+.5*S(pi*i/25) for i in range(26)])
        tube([(0, .185, .43), (0, .205, .55), (-.055, .225, .66), (-.085, .215, .725)], .011, m, bez=True); tube([(0, .185, .43), (0, .205, .55), (.055, .225, .66), (.085, .215, .725)], .011, m, bez=True)
        for a, b, z in ((fr[0], fr[1], .425), (bk[0], bk[1], .425), (fr[0], bk[0], .43), (fr[1], bk[1], .43), (bk[0], bk[1], .22), (fr[0], bk[0], .19), (fr[1], bk[1], .19)): tube([(*a, z), (*b, z)], .0105, m)
        rope_seat(.46, .40, .438)
    with asset("artichoke"):   # PH Artichoke type, 72 copper leaves; origin = ceiling, body centre at -1.35
        V, F = [], []
        for r_ in range(12):
            ph = rad(-64+r_*12.2); r0 = .33*C(ph)+.03; z0 = -1.35-.31*S(ph) if False else -1.35+.31*S(ph)
            for k in range(6):
                a0 = 2*pi*(k+.5*(r_ % 2))/6; w = .30*max(.35, C(ph))+.05; b = len(V)
                for i in range(7):
                    for j in range(3):
                        u = (i/6-.5); t = j/2; rr = r0-.01+.055*t; aa = a0+u*w/max(r0, .08)*(1-.25*t*abs(u*2)); V.append((rr*C(aa), rr*S(aa), z0-.075*t-.02*(2*u)**2*t+.03))
                for i in range(6):
                    for j in range(2): q = b+i*3+j; F.append((q, q+3, q+4, q+1))
        o = obj("arti", npmesh("arti", V, F), 'copper'); o.modifiers.new("s", 'SOLIDIFY').thickness = .0016; ball(0, 0, -1.35, .10, 'opal', n=24); cyl(0, 0, -1.1, .02, .12, 'brass'); tube([(0, 0, -1.0), (0, 0, 0)], .003, 'black'); cyl(0, 0, -.03, .06, .03, 'brass'); light_pt(0, 0, -1.72, 30, r=.12)
    with asset("ph5"):   # PH5 type
        for pr in ([(.02, .0), (.10, -.01), (.20, -.055), (.25, -.10), (.248, -.103), (.198, -.06), (.02, -.004)], [(.06, .075), (.12, .06), (.155, .025), (.153, .022), (.118, .055), (.06, .07)], [(.03, .13), (.075, .115), (.10, .09), (.098, .087), (.07, .11), (.03, .126)], [(.055, -.15), (.10, -.125), (.13, -.09), (.128, -.093), (.098, -.129), (.055, -.154)]): lathe(pr, 'white_lacq', (0, 0, -1.35), 72)
        cyl(0, 0, -1.40, .05, .10, 'opal'); cyl(0, 0, -1.25, .022, .06, 'copper'); tube([(0, 0, -1.2), (0, 0, 0)], .003, 'black'); cyl(0, 0, -.03, .05, .03, 'white_lacq'); light_pt(0, 0, -1.55, 16)
        tubes([[(.05*C(a), .05*S(a), -1.26), (.12*C(a), .12*S(a), -1.3), (.24*C(a), .24*S(a), -1.45)] for a in (0, 2.09, 4.19)], .003, 'brass')
    # ---------- kitchen ----------
    def shaker(x, z, w, h, y=-.62, knob='h', mat='cab', d=.02):
        """framed door/drawer front with handle"""
        g = .0025; fw = .062 if h > .2 else .035; plate(rect(x-w/2+g, z+g, x+w/2-g, z+h-g), [rect(x-w/2+fw, z+fw, x+w/2-fw, z+h-fw)], d, mat, Matrix.Translation((0, y-d/2, 0)) @ Matrix.Rotation(rad(90), 4, 'X'), .002); rbox(x-w/2+fw-.004, y-.010, z+fw-.004, x+w/2-fw+.004, y, z+h-fw+.004, mat, .001)
        if knob == 'h': zz = z+h-.05 if h > .3 else z+h/2; tube([(x-.07, y-d, zz), (x-.07, y-d-.028, zz), (x+.07, y-d-.028, zz), (x+.07, y-d, zz)], .005, 'brass')
        elif knob: xx = x+knob*(w/2-.04); tube([(xx, y-d, z+h*.35), (xx, y-d-.028, z+h*.35), (xx, y-d-.028, z+h*.35+.16), (xx, y-d, z+h*.35+.16)], .005, 'brass')
    def base(x0, x1, unitw=.6, drawers=(0, 2)):
        rbox(x0, -.60, .10, x1, 0, .87, 'cab', .002); rbox(x0, -.55, 0, x1, 0, .10, 'black'); n = max(1, round((x1-x0)/unitw)); w = (x1-x0)/n
        for i in range(n):
            x = x0+w*(i+.5)
            if i % 3 in drawers: shaker(x, .72, w, .15); shaker(x, .42, w, .30); shaker(x, .11, w, .31)
            else: shaker(x, .11, w, .76, knob=(1 if i % 2 else -1))
    with asset("range"):  # 48in pro range, Wolf-type with red knobs
        W = 1.22; rbox(-W/2, -.66, .12, W/2, 0, .90, 'steel', .004); rbox(-W/2, -.70, .755, W/2, -.62, .875, 'steel', .012); rbox(-W/2, -.60, .02, W/2, -.02, .12, 'black')
        for i in range(8): x = -W/2+.09+i*(W-.18)/7; cyl(x, -.70, .815, .027, .012, 'steel', rot=(rad(90), 0, 0)); cyl(x, -.71, .815, .022, .034, 'red', .004, rot=(rad(90), 0, 0))
        for x, w in ((-.27, .64), (.35, .48)):
            rbox(x-w/2+.02, -.675, .20, x+w/2-.02, -.655, .72, 'steel', .006); rbox(x-w/2+.09, -.678, .30, x+w/2-.09, -.672, .56, 'screen', .003); tube([(x-w/2+.06, -.725, .665), (x+w/2-.06, -.725, .665)], .013, 'steel'); [tube([(x+s*(w/2-.09), -.67, .665), (x+s*(w/2-.09), -.725, .665)], .008, 'steel') for s in (-1, 1)]
        rbox(-W/2+.02, -.60, .90, W/2-.02, -.04, .912, 'black', .003); ln = []
        for k in range(3):
            cx = -.4+.4*k; ln += [[(cx-.18, y, .945), (cx+.18, y, .945)] for y in (-.57, -.44, -.32, -.20, -.07)]+[[(x, -.57, .945), (x, -.07, .945)] for x in (cx-.18, cx-.06, cx+.06, cx+.18)]
            for y in (-.45, -.19): cyl(cx, y, .912, .055, .018, 'black'); cyl(cx, y, .93, .035, .008, 'brass')
        tubes(ln, .007, 'iron'); rbox(-W/2, -.03, .90, W/2, 0, .98, 'steel', .004)
        lathe([(0, 0), (.13, 0), (.14, .012), (.14, .13), (.143, .135), (.134, .135), (.134, .015), (0, .01)], 'copper', (.0, -.19, .952)); [tube([(s*.14, -.19-.03, 1.05), (s*.185, -.22, 1.055), (s*.185, -.16, 1.055), (s*.14, -.16, 1.05)], .006, 'brass', bez=True) for s in (-1, 1)]
    with asset("hood"):   # plaster hood with oak rail; z=0 at rail bottom (1.75 above floor)
        rbox(-.80, -.58, 0, .80, 0, .14, 'oak', .008); V = [(-.76, -.54, .14), (.76, -.54, .14), (.76, 0, .14), (-.76, 0, .14), (-.42, -.36, 1.1), (.42, -.36, 1.1), (.42, 0, 1.1), (-.42, 0, 1.1), (-.38, -.33, 2.5), (.38, -.33, 2.5), (.38, 0, 2.5), (-.38, 0, 2.5)]
        obj("hoodb", npmesh("h", V, [(0, 1, 5, 4), (1, 2, 6, 5), (3, 0, 4, 7), (4, 5, 9, 8), (5, 6, 10, 9), (7, 4, 8, 11)], smooth=False), 'plaster_in').modifiers.new("b", 'BEVEL').width = .03; light_area(0, -.3, -.01, .9, .1, 9); rbox(-.7, -.5, .0, .7, -.06, .01, 'steel')
    def faucet(x, y, z, m='brass', h=.42, reach=.21): cyl(x, y, z, .025, .05, m); tube([(x, y, z), (x, y, z+h*.72), (x, y-reach*.28, z+h*.97), (x, y-reach*.75, z+h*.93), (x, y-reach, z+h*.62)], .0125, m, bez=True); tube([(x+.02, y, z+.04), (x+.085, y, z+.075)], .006, m)
    with asset("kitchen_back"):   # 6.6 m run, range at centre
        base(-3.3, -.62); base(.62, 3.3); place("range", 0, 0)
        for a, b in ((-3.3, -.615), (.615, 3.3)): rbox(a, -.645, .87, b, 0, .90, 'calacatta', .004)
        rbox(-3.3, -.02, .90, 3.3, 0, 1.78, 'calacatta', .001); place("hood", 0, 0, 1.75)
        for a, b in ((-3.3, -1.0), (1.0, 3.3)):
            rbox(a, -.24, 1.78, b, 0, 1.825, 'oak', .006)
            for q in np.linspace(a+.2, b-.2, 3): tube([(q, -.01, 1.62), (q, -.19, 1.775)], .009, 'brass')
            x = a+.12; k = 0
            while x < b-.12:
                k += 1; t = (k*7+int(a)) % 4
                if t == 0: [lathe([(0, .004), (.08, .006), (.13, .018), (.13, .022), (0, .010)], 'basin', (x+.03, -.12, 1.825+.012*q)) for q in range(7)]; x += .32
                elif t == 1: vase(x, -.12, 1.825, .24, ('terracotta', 'ceramic')[k % 2], k % 3); x += .27
                elif t == 2: [lathe([(0, 0), (.03, 0), (.045, .05), (.047, .09), (.044, .09), (.04, .05), (0, .006)], 'ceramic', (x+.1*q, -.12, 1.825), 24) for q in range(3)]; x += .38
                else: cyl(x, -.12, 1.825, .05, .17, 'glass_solid'); cyl(x, -.12, 1.995, .052, .02, 'oak'); x += .2
        for i, (x, w, h) in enumerate(((-1.0, .24, .36), (-1.12, .3, .42), (-1.3, .22, .30))): box(x, -.06-.03*i, .90, w, .018, h, ('oak_z', 'walnut_z', 'calacatta')[i], .006, rot=(rad(-7), 0, 0))
        cyl(.95, -.16, .90, .06, .16, 'basin'); [tube([(.95+.02*C(i), -.16+.02*S(i), .95), (.95+.06*C(i*1.3), -.16+.05*S(i*1.3), 1.20+.02*(i % 3))], .006, ('oak_z', 'walnut_z', 'brass')[i % 3]) for i in range(6)]
        [cyl(1.2+.09*i, -.12, .90, .032, .22+.04*(i % 2), 'glass_solid', r2=.03) for i in range(3)]; lathe([(0, .02), (.07, .02), (.15, .08), (.155, .08), (.08, 0), (0, 0)], 'walnut', (-2.2, -.30, .90)); [ball(-2.2+dx, -.30+dy, .96+dz, .037, 'lemon', (1.2, 1, 1), 20) for dx, dy, dz in ((0, 0, .02), (.07, .02, .01), (-.06, .04, .01), (.01, -.07, .01), (.02, .03, .07))]
        rbox(1.85, -.42, .90, 2.25, -.08, 1.22, 'steel', .02); lathe([(0, 0), (.04, 0), (.035, .06), (.05, .08), (0, .08)], 'black', (2.05, -.46, 1.02), 20); tube([(2.05, -.44, 1.18), (2.05, -.50, 1.17), (2.05, -.50, 1.12)], .01, 'chrome'); cyl(2.05, -.5, .92, .035, .07, 'ceramic', n=24)   # espresso machine
        place("herb", 2.8, -.2, 1.02); lathe([(0, 0), (.07, 0), (.095, .15), (.085, .15), (.08, .13), (0, .13)], 'terracotta', (2.8, -.2, .90))
    with asset("fridgewall"):   # integrated columns, 48in glass/steel door pair + tall oven bank
        rbox(-1.5, -.66, 0, 1.5, 0, 2.7, 'cab', .003); [shaker(x, 2.12, .75, .56, y=-.66, knob=0) for x in (-1.12, -.37, .37, 1.12)]
        for x, w in ((-.37, .73), (-1.12, .73)): rbox(x-w/2, -.69, .12, x+w/2, -.655, 2.1, 'steel', .005); s = 1 if x < -.7 else -1; tube([(x+s*.30, -.745, .75), (x+s*.30, -.745, 1.75)], .014, 'steel'); [tube([(x+s*.30, -.69, z), (x+s*.30, -.745, z)], .009, 'steel') for z in (.82, 1.68)]
        for z in (.55, 1.22): rbox(.10, -.685, z, .74+.0, -.655, z+.62, 'steel', .005); rbox(.16, -.688, z+.07, .68, -.683, z+.44, 'screen', .002); tube([(.18, -.735, z+.50), (.66, -.735, z+.50)], .011, 'steel'); [tube([(x, -.685, z+.50), (x, -.735, z+.50)], .007, 'steel') for x in (.2, .64)]; rbox(.32, -.6885, z+.55, .52, -.685, z+.595, 'clock', 0)
        shaker(.42, .12, .64, .42, y=-.66); [shaker(1.12, z, .72, h, y=-.66, knob=k) for z, h, k in ((.12, .85, -1), (.98, 1.12, -1))]
    with asset("island"):   # 3.4 x 1.25
        L, W = 3.4, 1.25; rbox(-L/2+.05, -W/2+.38, .10, L/2-.05, W/2-.03, .86, 'oak_z', .003); rbox(-L/2+.1, -W/2+.42, 0, L/2-.1, W/2-.08, .10, 'black'); rbox(-L/2, -W/2, .86, L/2, W/2, .92, 'calacatta', .006)
        for s in (-1, 1): rbox(s*(L/2-.03)-.03, -W/2+.01, 0, s*(L/2-.03)+.03, W/2-.01, .86, 'calacatta', .004)
        for i in range(24): x = -L/2+.13+i*(L-.26)/23; box(x, -W/2+.375, .11, .07, .02, .74, 'oak_z', .008)
        rbox(.35, -.05, .9205, 1.05, .38, .9225, 'steel', .001); rbox(.37, -.03, .92, 1.03, .36, .9232, 'screen', 0); faucet(.70, .46, .92)
        lathe([(0, .02), (.10, .02), (.22, .10), (.225, .10), (.11, 0), (0, 0)], 'basin', (-.75, .05, .92), 56); [ball(-.75+dx, .05+dy, .985+dz, .042, m, (1, 1, .95), 20) for dx, dy, dz, m in ((0, 0, .02, 'orange'), (.09, .02, .02, 'orange'), (-.08, .05, .02, 'lemon'), (.01, -.09, .02, 'orange'), (-.06, -.06, .02, 'orange'), (.04, .03, .085, 'orange'), (.05, .09, .02, 'lemon'))]
        box(-.05, .1, .92, .5, .3, .025, 'walnut', .008, rot=(0, 0, .15)); ball(-.12, .1, .985, .07, 'terracotta', (1.5, .8, .7)); box(.12, .06, .945, .28, .018, .002, 'steel', .0005, rot=(0, 0, .5)); vase(-1.35, .2, .92, .3, 'ceramic', 0); branch_stems(-1.35, .2, 1.18, .6, 31, n=9)
    with asset("stool"):
        cushion(0, 0, .64, .44, .42, .09, 'leather', e=.45, puff=.12); tube([(-.21, .17, .72), (-.20, .215, .88), (0, .24, .91), (.20, .215, .88), (.21, .17, .72)], .012, 'walnut', bez=True)
        for sx in (-1, 1):
            for sy in (-1, 1): tube([(sx*.235, sy*.22, 0), (sx*.17, sy*.16, .65)], .014, 'walnut_z', taper=(.75, 1.1))
        for a, b in (((-.22, -.2), (.22, -.2)), ((-.22, .2), (.22, .2)), ((-.22, -.2), (-.22, .2)), ((.22, -.2), (.22, .2))): tube([(*a, .22), (*b, .22)], .008, 'brass')
    with asset("rtable"): cyl(0, 0, .70, .75, .035, 'oak', .012, 96); lathe([(0, 0), (.36, 0), (.36, .025), (.12, .10), (.065, .3), (.07, .55), (.22, .70), (0, .70)], 'oak_z', n=64, angle=70); vase(0, 0, .735, .24, 'terracotta', 0); branch_stems(0, 0, .95, .5, 77, n=8)
    # ---------- bedroom ----------
    with asset("bed"):   # head at +Y
        box(0, 0, .10, 2.12, 2.16, .20, 'linen_sand', .03); [box(sx*.9, sy*.9, 0, .06, .06, .10, 'walnut_z') for sx in (-1, 1) for sy in (-1, 1)]; cushion(0, 0, .28, 2.0, 2.1, .27, 'linen_white', e=.35, puff=.03, noise=.002)
        for i in range(6): cushion(-1.35+.54*i, 1.16, .10, .54, .15, 1.16, 'linen_sand', e=.4, puff=.25, noise=.004, seed=i)
        soft("duvet", 'linen_white', 0, -.22, .255, thick=.030); soft("throw", 'throw', 0, -.62, .283, (0, 0, 3), thick=.012)
        for s in (-1, 1): soft("pillow_bed", 'linen_white', s*.48, .84, .72, (58, 0, s*3), (1.05, 1.05, 1.1)); soft("pillow_bed", 'linen', s*.47, .67, .74, (54, 0, -s*4), (1, 1, 1.1)); soft("pillow_sq", 'linen_olive', s*.36, .50, .75, (56, 0, s*6), (.95, .95, 1.1))
        soft("pillow_re", 'linen_rust', 0, .33, .70, (50, 0, 2), (1, 1, 1.15))
    with asset("night"):
        box(0, 0, .10, .62, .44, .42, 'walnut', .006); [box(0, -.225, z, .60, .012, .19, 'walnut', .003) for z in (.12, .32)]; [tube([(-.06, -.24, z), (.06, -.24, z)], .006, 'brass') for z in (.22, .42)]; [box(sx*.27, sy*.18, 0, .03, .03, .1, 'brass') for sx in (-1, 1) for sy in (-1, 1)]
        cyl(.10, .06, .52, .075, .012, 'brass'); tube([(.10, .06, .53), (.10, .06, .92)], .006, 'brass'); ball(.0, .06, .90, .095, 'opal'); light_pt(0, -.06, .78, 7); [box(-.14, -.08, .52+.026*i, .2, .15, .025, m, .002, rot=(0, 0, .2-.2*i)) for i, m in enumerate(('linen_blue', 'paper'))]; vase(-.18, .1, .52, .15, 'ceramic', 2)
    with asset("bench"): cushion(0, 0, .30, 1.6, .5, .17, 'boucle', e=.4, puff=.1); box(0, 0, .26, 1.5, .4, .05, 'walnut'); [box(s*.6, 0, 0, .05, .38, .27, 'walnut_z') for s in (-1, 1)]
    with asset("dresser"):
        box(0, 0, .16, 1.8, .48, .66, 'walnut', .006); [box(-.6+.6*i, -.245, .18+.21*j, .59, .014, .20, 'walnut', .003) for i in range(3) for j in range(3)]; [cyl(-.6+.6*i, -.265, .28+.21*j, .01, .02, 'brass', rot=(rad(90), 0, 0)) for i in range(3) for j in range(3)]; [cyl(sx*.8, sy*.18, 0, .012, .16, 'brass', r2=.02) for sx in (-1, 1) for sy in (-1, 1)]; place("tablelamp", -.6, 0, .82); vase(.55, 0, .82, .32, 'terracotta', 0); branch_stems(.55, 0, 1.1, .5, 55)
    # ---------- bath ----------
    with asset("tub"):   # stone-resin freestanding oval
        prof = [(0, .10), (.30, .10), (.37, .14), (.43, .34), (.465, .56), (.468, .575), (.462, .58), (.445, .58), (.44, .57), (.405, .34), (.345, .17), (.28, .13), (0, .125)]; out = [(0, 0), (.36, 0), (.38, .03), (.445, .40), (.467, .575)]
        lathe(prof, 'basin', n=96, scale=(1.9, .86), angle=60); lathe(out, 'basin', n=96, scale=(1.9, .86), angle=60); cyl(0, 0, .128, .03, .006, 'brass')
        o = lathe([(0, .44), (.428, .44)], 'glass_solid', n=96, scale=(1.9, .86))
        tube([(.0, .52, 0), (.0, .52, .95), (0, .47, 1.02), (0, .30, 1.02), (0, .28, .96)], .014, 'brass', bez=False); cyl(0, .52, 0, .05, .015, 'brass'); tube([(-.09, .52, .80), (.09, .52, .80)], .016, 'brass'); [cyl(s*.13, .52, .785, .022, .03, 'brass') for s in (-1, 1)]; tube([(.09, .5, .8), (.13, .48, .5), (.10, .50, .3), (.12, .5, .62), (.1, .47, .86)], .006, 'brass', bez=True); tube([(.1, .47, .84), (.1, .45, 1.03)], .012, 'brass')
        soft("throw", 'towel', .62, 0, .28, (0, 0, 90), (.42, .55, .9), .008); box(-.2, 0, .585, .22, .86, .02, 'teak_y', .006); [cyl(-.2, y, .605, .03, h, m, n=24) for y, h, m in ((-.2, .09, 'candle'), (.0, .14, 'glass_solid'), (.12, .06, 'terracotta'))]
    with asset("vanity"):   # 2.4 m double
        box(0, -.28, .36, 2.4, .54, .44, 'oak', .004); [box(-.9+.6*i, -.555, .37, .59, .016, .42, 'oak', .003) for i in range(4)]; box(0, -.285, .80, 2.44, .57, .05, 'viola', .005); box(0, -.012, .85, 2.44, .024, .32, 'viola', .002)
        for s in (-1, 1):
            x = s*.6; lathe([(0, .02), (.12, .025), (.185, .07), (.20, .13), (.205, .132), (.21, .13), (.195, .06), (.13, 0), (0, 0)], 'ceramic', (x, -.30, .85), 64); cyl(x, -.30, .872, .02, .004, 'brass')
            tube([(x, -.02, 1.06), (x, -.19, 1.06), (x, -.20, 1.045)], .011, 'brass'); cyl(x, -.024, 1.06, .028, .012, 'brass', rot=(rad(90), 0, 0)); [(cyl(x+q, -.024, 1.06, .024, .03, 'brass', rot=(rad(90), 0, 0)), tube([(x+q-.03, -.06, 1.06), (x+q+.03, -.06, 1.06)], .006, 'brass')) for q in (-.11, .11)]
            pts = arch(0, .78, 1.24, 1.98); plate(pts, [], .012, 'mirror', Matrix.Translation((x, -.02, 0)) @ Matrix.Rotation(rad(90), 4, 'X'), .003); plate(arch(0, .81, 1.225, 1.98), [arch(0, .77, 1.245, 1.98)], .03, 'brass', Matrix.Translation((x, -.016, 0)) @ Matrix.Rotation(rad(90), 4, 'X'), .003)
        for x in (-1.12, 0, 1.12): cyl(x, -.05, 1.72, .035, .02, 'brass', rot=(rad(90), 0, 0)); tube([(x, -.05, 1.72), (x, -.11, 1.72), (x, -.11, 1.76)], .006, 'brass'); ball(x, -.11, 1.84, .065, 'opal'); light_pt(x, -.24, 1.84, 5)
        cyl(.1, -.2, .85, .032, .15, 'terracotta'); cyl(.2, -.18, .85, .028, .12, 'glass_solid'); vase(-.05, -.16, .85, .2, 'ceramic', 0); branch_stems(-.05, -.16, 1.02, .3, 88, n=5); [cushion(-1.0+.0*i, -.3, .85+.045*i, .2, .3, .05, 'towel', n=10, e=.45) for i in range(3)]
    with asset("wc"): cushion(0, -.33, .16, .37, .56, .26, 'ceramic', e=.45, puff=.02, noise=0); cushion(0, -.33, .40, .375, .53, .035, 'ceramic', e=.48, puff=.02, noise=0); box(0, -.008, .95, .24, .012, .16, 'brass')
    with asset("shower"):   # walk-in glass + brass set, wall at +Y
        box(-.9, -.75, .02, .012, 1.5, 2.2, 'glass_clear', .001); tube([(-.9, -1.5, 2.22), (-.9, 0, 2.22)], .012, 'brass'); tube([(0, 0, 2.25), (0, -.42, 2.25), (0, -.42, 2.19)], .011, 'brass'); cyl(0, -.42, 2.17, .15, .012, 'brass', n=64); box(.0, -.006, 1.05, .12, .012, .28, 'brass'); [cyl(0, -.012, z, .024, .035, 'brass', rot=(rad(90), 0, 0)) for z in (1.12, 1.25)]; tube([(.35, -.03, .9), (.35, -.03, 1.6)], .009, 'brass'); tube([(.35, -.05, 1.5), (.33, -.12, 1.0), (.2, -.05, .85), (.05, -.02, 1.0)], .006, 'brass', bez=True); cyl(.35, -.07, 1.5, .025, .16, 'brass', rot=(rad(25), 0, 0))
    with asset("towelrail"): tube([(-.4, -.07, 0), (.4, -.07, 0)], .009, 'brass'); [tube([(s*.38, 0, 0), (s*.38, -.07, 0)], .008, 'brass') for s in (-1, 1)]; [cushion(s*.18, -.07, -.62+.1*(s > 0), .30, .045, .64-.1*(s > 0), 'towel', n=18, e=.45, puff=.1) for s in (-1, 1)]
    # ---------- outdoor ----------
    with asset("lounger"):   # teak + cushion, head at +Y
        L = 2.05
        for s in (-1, 1): box(s*.33, 0, .22, .05, L, .06, 'teak_y'); [box(s*.33, y, 0, .05, .06, .24, 'teak_y') for y in (-.9, .75)]
        [box(0, -.98+.075*i, .25, .62, .055, .022, 'teak', .003) for i in range(17)]; cushion(0, -.36, .285, .64, 1.32, .10, 'outdoor', e=.42, puff=.12, noise=.004); a = rad(34)
        for i in range(10): d = .04+.075*i; box(0, .32+d*C(a), .26+d*S(a), .62, .055, .022, 'teak', .003, rot=(a, 0, 0))
        cushion(0, .32+.40*C(a)-.05, .29+.40*S(a)-.02, .64, .80, .10, 'outdoor', e=.42, puff=.12, rot=(a, 0, 0), noise=.004); soft("pillow_re", 'linen_blue', 0, .32+.56*C(a)-.06, .29+.56*S(a)+.12, (34, 0, 0), (.9, .8, 1))
        cushion(.1, -.8, .385, .42, .30, .06, 'towel', n=14, e=.47)
    with asset("umbrella"):
        cyl(0, 0, 0, .30, .07, 'nero', .01); cyl(0, 0, .07, .028, 2.75, 'teak_y'); V, F = [], []; n = 8; m = 10
        for i in range(n*8):
            a = 2*pi*i/(n*8); sg = abs(S(a*n/2)); 
            for j in range(m+1): t = j/m; r = 1.75*t*(1-.055*sg*t); V.append((r*C(a), r*S(a), 2.86-.52*t-.03*S(pi*t)*(1-sg)+.05*sg*S(pi*t)*0))
        for i in range(n*8):
            for j in range(m): a_, b_ = i*(m+1)+j, ((i+1) % (n*8))*(m+1)+j; F.append((a_, b_, b_+1, a_+1))
        rim = len(V); V += [(V[i*(m+1)+m][0]*1.0, V[i*(m+1)+m][1]*1.0, V[i*(m+1)+m][2]-.15-.02*S(i*1.1)) for i in range(n*8)]; F += [(i*(m+1)+m, ((i+1) % (n*8))*(m+1)+m, rim+(i+1) % (n*8), rim+i) for i in range(n*8)]
        o = obj("canopy", npmesh("canopy", V, F), 'sheer'); o.modifiers.new("s", 'SOLIDIFY').thickness = .002; tubes([[(0, 0, 2.83), (1.7*C(a), 1.7*S(a), 2.32)] for a in np.linspace(0, 2*pi, 8, False)]+[[(0, 0, 2.1), (.9*C(a), .9*S(a), 2.55)] for a in np.linspace(0, 2*pi, 8, False)], .009, 'teak'); ball(0, 0, 2.9, .04, 'teak')
    with asset("egg"):   # ceramic kamado (Big Green Egg type)
        lathe([(0, 0), (.16, 0), (.25, .12), (.30, .30), (.305, .42), (.28, .425), (0, .42)], 'egg', (0, 0, .35), 64, angle=50); lathe([(.31, 0), (.312, .05), (.30, .055)], 'steel', (0, 0, .755), 64); lathe([(.305, 0), (.29, .13), (.21, .28), (.08, .37), (.07, .37), (.07, .42), (.085, .43), (0, .44)], 'egg', (0, 0, .80), 64, angle=50); tube([(-.14, -.30, .87), (-.14, -.38, .88), (.14, -.38, .88), (.14, -.30, .87)], .012, 'teak'); [tube([(.26*C(a), .26*S(a), 0), (.26*C(a), .26*S(a), .5)], .012, 'iron') for a in (.8, 2.35, 3.9, 5.5)]; cyl(0, -.31, .98, .035, .02, 'white_lacq', rot=(rad(75), 0, 0))
    for nm, h, r in (("potL", .75, .42), ("potM", .52, .30), ("potS", .34, .19)):
        with asset(nm): lathe([(0, 0), (r*.55, 0), (r*.6, .02), (r*.93, h*.55), (r*.98, h*.82), (r*.92, h*.88), (r*1.04, h*.92), (r*1.04, h), (r*.93, h), (r*.86, h*.85), (0, h*.85)], 'terracotta', angle=30, n=64); cyl(0, 0, h*.83, r*.87, .03, 'soil')
    with asset("pot_olive"): place("potL", 0, 0, 0, 0, 1.15); place("citrus1", 0, 0, .70, 0, .62)
    with asset("pot_agave"): place("potM", 0, 0); place("agave0", 0, 0, .42)
    with asset("pot_ball"): place("potM", 0, 0); place("boxball", 0, 0, .40, 0, .8)
    with asset("pot_lav"): place("potS", 0, 0); place("lav0", 0, 0, .26, 0, .7)
    with asset("odtable"):
        [box(0, -.45+.1*i, .72, 2.8, .092, .035, 'teak', .004) for i in range(10)]; [box(s*1.1, t*.36, 0, .09, .09, .72, 'teak_y', .006) for s in (-1, 1) for t in (-1, 1)]; [box(0, t*.36, .62, 2.3, .05, .09, 'teak') for t in (-1, 1)]; lathe([(0, .02), (.10, .02), (.20, .09), (.205, .09), (.11, 0), (0, 0)], 'terracotta', (0, 0, .755)); [ball(dx, dy, .82, .036, 'lemon', (1.2, 1, 1), 16) for dx, dy in ((0, 0), (.08, .02), (-.07, .04), (.01, -.08))]; [(cyl(x, y, .755, .034, .11, 'glass_solid', n=24), lathe([(0, .004), (.09, .006), (.135, .02), (.137, .023), (0, .010)], 'basin', (x-.2, y, .755))) for x in (-1, -.35, .35, 1) for y in (-.32, .32)]
    with asset("ochair"):
        [tube([(sx*.25, -.24, 0), (sx*.25, -.24, .64), (sx*.27, .22, .66)], .014, 'teak_y') for sx in (-1, 1)]; [tube([(sx*.25, .28, 0), (sx*.24, .22, .45), (sx*.24, .30, .86)], .014, 'teak_y') for sx in (-1, 1)]; cushion(0, -.01, .42, .48, .46, .07, 'outdoor', e=.45, puff=.12)
        tubes([[(-.24, .22+.08*t, .46+.40*t), (.24, .22+.08*t, .46+.40*t)] for t in np.linspace(.1, 1, 26)], .005, 'rope', 1); [tube([(-.25, y, .40), (.25, y, .40)], .011, 'teak') for y in (-.22, .22)]
    with asset("lantern"):   # wall lantern, wall at +Y
        box(0, -.01, -.12, .10, .02, .30, 'iron'); tube([(0, -.02, .10), (0, -.10, .17), (0, -.20, .13)], .008, 'iron', bez=True); [tube([(sx*.075, -.20+sy*.075, -.26), (sx*.085, -.20+sy*.085, .0)], .006, 'iron') for sx in (-1, 1) for sy in (-1, 1)]; box(0, -.20, -.27, .17, .17, .015, 'iron'); lathe([(.135, 0), (.10, .03), (.04, .10), (.012, .12), (0, .13)], 'iron', (0, -.20, 0), 4, rot=(0, 0, rad(45)), angle=20); [box(0, -.20+s*.08, -.25, .15, .003, .25, 'glass_clear', 0) for s in (-1, 1)]; [box(s*.08, -.20, -.25, .003, .15, .25, 'glass_clear', 0) for s in (-1, 1)]; cyl(0, -.20, -.255, .02, .08, 'candle', n=16); ball(0, -.20, -.14, .022, 'bulb'); light_pt(0, -.20, -.10, 14)
    with asset("firepit"):
        lathe([(.42, 0), (.75, 0), (.75, .36), (.80, .36), (.80, .42), (.55, .42), (.55, .20), (0, .20)], 'limestone', n=64, angle=30); [cyl(-.3*C(a), -.3*S(a), .26+.03*i, .05, .6, 'bark', rot=(0, rad(80), a)) for i, a in enumerate((0, .8, 1.7, 2.6))]; [lathe([(0, 0), (.04, .05), (.045, .12), (.02, h*.6), (0, h)], 'flame', (R.gauss(0, .12), R.gauss(0, .12), .30), 8, angle=180) for h in (.3, .5, .42, .36, .55, .25, .4)]; light_pt(0, 0, .75, 60, (1, .45, .15), .2)
