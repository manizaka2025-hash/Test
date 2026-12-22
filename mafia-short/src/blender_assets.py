#!/usr/bin/env python3
"""Model and render every 'photo' cutout in greyscale with alpha.
Usage: blender_assets.py OUT_DIR [name name ...]"""
import sys, math, random
import numpy as np, bpy
from mathutils import Vector
from skimage.measure import marching_cubes
OUT = sys.argv[1]; WANT = sys.argv[2:]
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
S = None

# ---------------------------------------------------------------- scene helpers
def reset():
    global S
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S = bpy.context.scene
    S.render.engine = "CYCLES"; c = S.cycles
    c.samples = 16; c.use_denoising = True; c.max_bounces = 4
    S.render.film_transparent = True
    S.view_settings.view_transform = "Standard"
    S.render.image_settings.color_mode = "RGBA"
    w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1)
    world(.25)
def world(v): S.world.node_tree.nodes["Background"].inputs[1].default_value = v
def mat(v, rough=.7, metal=0, bump=0, scale=20, emit=0, var=0):
    m = bpy.data.materials.new("m"); m.use_nodes = True; n = m.node_tree; b = n.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (v, v, v, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (1, 1, 1, 1); b.inputs["Emission Strength"].default_value = emit
    if bump or var:
        t = n.nodes.new("ShaderNodeTexCoord"); x = n.nodes.new("ShaderNodeTexNoise")
        x.inputs["Scale"].default_value = scale; x.inputs["Detail"].default_value = 8
        n.links.new(t.outputs["Object"], x.inputs["Vector"])
        if bump:
            u = n.nodes.new("ShaderNodeBump"); u.inputs["Strength"].default_value = bump
            n.links.new(x.outputs[0], u.inputs["Height"]); n.links.new(u.outputs[0], b.inputs["Normal"])
        if var:
            r = n.nodes.new("ShaderNodeMapRange"); r.inputs[1].default_value = .3; r.inputs[2].default_value = .7
            r.inputs[3].default_value = max(0, v - var); r.inputs[4].default_value = v + var
            n.links.new(x.outputs[0], r.inputs[0]); n.links.new(r.outputs[0], b.inputs["Base Color"])
    return m
def add(o, m=None, bevel=0, smooth=False):
    if o.name not in S.collection.objects: S.collection.objects.link(o)
    if m: o.data.materials.append(m)
    if bevel:
        b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = 3
    if smooth:
        for p in o.data.polygons: p.use_smooth = True
    return o
def mesh(v, f, m=None, smooth=False, bevel=0):
    me = bpy.data.meshes.new("x"); me.from_pydata([tuple(map(float, a)) for a in v], [], [tuple(map(int, a)) for a in f]); me.update()
    return add(bpy.data.objects.new("x", me), m, bevel, smooth)
def box(c, s, m, bevel=0, rot=(0, 0, 0)):
    x, y, z = [a / 2 for a in s]
    v = [(i, j, k) for i in (-x, x) for j in (-y, y) for k in (-z, z)]
    o = mesh(v, [(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)], m, bevel=bevel)
    o.location = c; o.rotation_euler = rot; return o
def lathe(prof, m, n=64, twist=0, ridge=0, nr=0, loc=(0, 0, 0), smooth=True):
    """prof = [(r, z)...]"""
    P = np.array(prof, float); V = []; L = len(P)
    for i, (r, z) in enumerate(P):
        for j in range(n):
            a = 2 * math.pi * j / n; rr = r * (1 + ridge * math.cos(nr * a + twist * i / L))
            V.append((rr * math.cos(a), rr * math.sin(a), z))
    F = [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for i in range(L-1) for j in range(n)]
    F += [tuple(range(n))[::-1], tuple((L-1)*n+j for j in range(n))]
    o = mesh(V, F, m, smooth); o.location = loc; return o
def rod(a, b, r, m, n=20):
    a, b = Vector(a), Vector(b); o = lathe([(r, 0), (r, (b-a).length)], m, n, smooth=False)
    o.location = a; o.rotation_euler = (b-a).to_track_quat("Z", "Y").to_euler(); return o
def text(s, loc, size, m, ext=.02):
    c = bpy.data.curves.new("t", "FONT"); c.body = s; c.size = size; c.extrude = ext
    c.align_x = "CENTER"; c.font = bpy.data.fonts.load(FONT)
    o = bpy.data.objects.new("t", c); S.collection.objects.link(o); c.materials.append(m)
    o.location = loc; o.rotation_euler = (math.pi/2, 0, 0); return o
def light(loc, power, size=1., target=(0, 0, 0)):
    l = bpy.data.lights.new("l", "AREA"); l.energy = power; l.size = size
    o = bpy.data.objects.new("l", l); S.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(target)-Vector(loc)).to_track_quat("-Z", "Y").to_euler()
def sun(rot, e):
    l = bpy.data.lights.new("s", "SUN"); l.energy = e; l.angle = .05
    o = bpy.data.objects.new("s", l); S.collection.objects.link(o); o.rotation_euler = [math.radians(a) for a in rot]
def shoot(name, loc, target, res, lens=50, ortho=None):
    c = bpy.data.cameras.new("c"); c.lens = lens; c.clip_end = 5000
    if ortho: c.type = "ORTHO"; c.ortho_scale = ortho
    o = bpy.data.objects.new("c", c); S.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(target)-Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    S.camera = o; S.render.resolution_x, S.render.resolution_y = res
    S.render.filepath = f"{OUT}/{name}.png"; bpy.ops.render.render(write_still=True); print("rendered", name, flush=True)

# ---------------------------------------------------------------- SDF sculpting
class G:
    def __init__(s, lo, hi, h):
        s.lo, s.h = np.array(lo), h
        s.x, s.y, s.z = np.meshgrid(*[np.arange(a, b, h, dtype="f4") for a, b in zip(lo, hi)], indexing="ij")
    def ell(s, c, r):
        q = np.sqrt(((s.x-c[0])/r[0])**2 + ((s.y-c[1])/r[1])**2 + ((s.z-c[2])/r[2])**2); return (q-1)*min(r)
    def cone(s, a, b, ra, rb):
        a, b = np.array(a, float), np.array(b, float); d = b-a
        t = np.clip(((s.x-a[0])*d[0]+(s.y-a[1])*d[1]+(s.z-a[2])*d[2])/(d@d), 0, 1)
        return np.sqrt((s.x-a[0]-t*d[0])**2+(s.y-a[1]-t*d[1])**2+(s.z-a[2]-t*d[2])**2)-(ra+(rb-ra)*t)
    def mesh(s, d, m):
        if d.min() >= 0: return None      # part lies outside this crop
        d = np.pad(d, 1, constant_values=1.)
        v, f, _, _ = marching_cubes(d, 0, spacing=(s.h,)*3); return mesh(v+s.lo-s.h, f[:, ::-1], m, True)
def U(k, *ds):
    r = ds[0]
    for d in ds[1:]:
        h = np.clip(.5+.5*(d-r)/k, 0, 1); r = d+(r-d)*h-k*h*(1-h)
    return r

def head(g, c=(0, 0, 1.62), old=True):
    x, y, z = c; E = lambda o, r: g.ell((x+o[0], y+o[1], z+o[2]), r)
    C = lambda a, b, ra, rb: g.cone((x+a[0], y+a[1], z+a[2]), (x+b[0], y+b[1], z+b[2]), ra, rb)
    d = U(.03, E((0, .012, .03), (.076, .096, .098)), E((0, -.03, -.055), (.054, .06, .058)))
    d = U(.02, d, C((-.045, -.062, -.012), (.045, -.062, -.012), .02, .02))          # cheekbones
    d = U(.015, d, C((-.04, -.078, .036), (.04, -.078, .036), .013, .013))           # brow
    for s in (-1, 1):
        d = -U(.012, -d, E((s*.031, -.098, .014), (.019, .02, .012)))                # sockets
        d = U(.004, d, E((s*.031, -.074, .013), (.0135, .0135, .0125)))              # eyeballs
        d = U(.006, d, E((s*.079, .012, .0), (.009, .02, .033)))                     # ears
        d = -U(.008, -d, C((s*.026, -.1, -.022), (s*.04, -.088, -.052), .0035, .003))  # folds
        d = U(.008, d, E((s*.013, -.101, -.022), (.009, .012, .009)))
    d = U(.01, d, C((0, -.088, .026), (0, -.113, -.016), .008, .013))                # nose
    d = U(.006, d, C((-.018, -.086, -.047), (.018, -.086, -.047), .006, .006), C((-.015, -.085, -.058), (.015, -.085, -.058), .007, .007))
    d = U(.02, d, E((0, -.072, -.088), (.022, .022, .018)))                          # chin
    return U(.03, d, C((0, .02, -.06), (0, .03, -.17), .048, .058))                 # neck
def man(h=.006, hat="cap", coat=.035, lo=(-.45, -.3, 0), hi=(.45, .3, 1.85), skin=.42, facing=True):
    g = G(lo, hi, h); x, y, z = g.x, g.y, g.z
    g.mesh(head(g), mat(skin*.5, .6, bump=.25, scale=140, var=.05))
    a = np.interp(z, [.3, .7, 1.05, 1.3, 1.44], [.265, .235, .205, .225, .15]); b = a*np.interp(z, [.3, 1.05, 1.44], [.66, .66, .62])
    th = np.arctan2(y, x); fold = .011*np.sin(th*9+2*np.sin(z*3))*np.clip((1.05-z)*1.6, 0, 1) + .003*np.sin(z*38+3*np.sin(th*2))*np.clip((z-.9)*2, 0, 1)
    body = np.maximum((np.sqrt((x/a)**2+(y/b)**2)-1)*b+fold, np.maximum(.3-z, z-1.47))
    arms = [g.cone((s*.03, .0, 1.455), (s*.19, .005, 1.395), .062, .072) for s in (-1, 1)]
    for s in (-1, 1):
        w = .003*np.sin(z*60+x*30)
        arms += [U(.02, g.cone((s*.2, .005, 1.39), (s*.27, .03, 1.13), .073, .06), g.cone((s*.27, .03, 1.13), (s*.265, -.045, .86), .058, .052))+w]
    c = U(.045, body, arms[0], arms[1]); c = U(.02, c, arms[2], arms[3])
    front = np.where((y < 0) & (z < 1.36), np.abs(x-.012)-.0025, 1); c = np.maximum(c, -np.maximum(front, -(c+.012)))    # opening
    col = np.maximum(np.abs(np.sqrt((x/.095)**2+((y-.02)/.095)**2)-1-(z-1.45)*1.2)*.095-.009, np.abs(z-1.485)-.05)   # turned-up collar
    col = np.maximum(col, -(np.abs(x)-.03-(z-1.43)*.4+np.where(y < 0, 0, 1)))
    c = U(.008, c, col)
    for s in (-1, 1):                                                             # lapels
        c = U(.004, c, np.maximum(np.maximum(np.abs(x-s*(.02+(z-1.15)*.28))-.03*np.clip((z-1.12)*4, 0, 1), body-.009), np.maximum(1.13-z, np.maximum(z-1.43, y))))
    g.mesh(c, mat(coat, .85, bump=.35, scale=260, var=coat*.3))
    g.mesh(U(.03, g.cone((-.05, -.045, 1.455), (.05, -.045, 1.455), .04, .04), g.cone((0, -.06, 1.44), (0, -.115, 1.33), .04, .03))+.0012*np.sin(x*120+z*90), mat(.4, .9, bump=.3, scale=200))
    L = [g.cone((s*.1, 0, .06), (s*.1, 0, .45), .06, .085) for s in (-1, 1)]
    g.mesh(U(.01, *L)+.0015*np.sin(z*50), mat(.04, .8))
    g.mesh(U(.005, *[g.ell((s*.105, -.05, .035), (.05, .135, .045)) for s in (-1, 1)]), mat(.02, .2))
    g.mesh(U(.01, *[U(.01, g.ell((s*.263, -.06, .8), (.03, .042, .055)), g.cone((s*.24, -.085, .8), (s*.24, -.095, .755), .012, .01)) for s in (-1, 1)]), mat(.03, .4))
    for k in range(3): 
        for s in (-1, 1): lathe([(0, 0), (.013, 0), (.013, .005), (0, .006)], mat(.2, .3), 20, loc=(s*.05+.012, -.152+.006*k, 1.1-.15*k)).rotation_euler = (math.pi/2, 0, 0)
    if hat: cap(g, hat)
def cap(g, hat="cap", c=(0, 0, 0), m=None):
    x, y, z = g.x-c[0], g.y-c[1], g.z-c[2]; o = lambda p: (p[0]+c[0], p[1]+c[1], p[2]+c[2])
    m = m or mat(.09, .9, bump=.4, scale=230, var=.05)
    if hat == "cap":
        d = U(.03, np.maximum(g.ell(o((0, .012, 1.68)), (.088, .11, .075)), 1.662-z), g.ell(o((0, -.012, 1.722)), (.108, .132, .036)))
        d = U(.012, d, g.ell(o((0, -.112, 1.683)), (.08, .062, .009))) + .0015*np.sin(np.arctan2(y, x)*8)
        g.mesh(d, m)
    elif hat == "hood":
        d = np.maximum(U(.05, g.ell(o((0, .02, 1.65)), (.115, .135, .15)), g.ell(o((0, .05, 1.5)), (.14, .12, .1))), -g.ell(o((0, -.12, 1.63)), (.078, .13, .11)))
        g.mesh(d+.003*np.sin(z*50+x*20), m)
def keylights(side=1, k=1., t=(0, 0, 1.5)):
    light((side*1.6, -1.6, 2.9), 90*k, .5, t); light((-side*1.8, .7, 1.9), 70*k, .6, t); world(.12)

A = {}
def asset(f): A[f.__name__] = f; return f

@asset
def boss_bust():
    man(.0032, lo=(-.34, -.25, 1.1), hi=(.34, .25, 1.8)); keylights(1, .8)
    shoot("boss_bust", (.35, -2.4, 1.6), (0, 0, 1.49), (1300, 1300), 125)
@asset
def boss_full():
    man(.006); keylights(1, 1.1, (0, 0, 1.1)); light((0, -3, .6), 40, 2, (0, 0, .8))
    shoot("boss_full", (.5, -5, 1.2), (0, 0, .9), (900, 1700), 95)
@asset
def boss_back():
    man(.006); light((1.6, 2, 2.9), 90, .6, (0, 0, 1.2)); light((-1.8, 1, 1.9), 130, .6, (0, 0, 1.2)); world(.1)
    shoot("boss_back", (.6, 5, 1.3), (0, 0, .9), (900, 1700), 95)
@asset
def walker():
    man(.006, hat="hood", coat=.02); light((1.8, 2, 2.9), 60, .4, (0, 0, 1.2)); light((-1.8, 1, 1.9), 60, .4, (0, 0, 1.2)); world(.06)
    shoot("walker", (.6, 5, 1.3), (0, 0, .9), (900, 1700), 95)
@asset
def guard():
    man(.006, hat=None, coat=.02, skin=.4); keylights(-1, 1.1, (0, 0, 1.1)); shoot("guard", (-.9, -5, 1.2), (0, 0, .9), (900, 1700), 95)
@asset
def rival():
    man(.0032, hat=None, coat=.02, lo=(-.34, -.25, 1.1), hi=(.34, .25, 1.8), skin=.3); light((-1.8, .9, 1.9), 120, .4, (0, 0, 1.5)); light((1.5, 1, 2.2), 60, .4, (0, 0, 1.5)); world(.05)
    shoot("rival", (-.4, -2.4, 1.6), (0, 0, 1.49), (1100, 1100), 125)
@asset
def capx():
    g = G((-.16, -.2, 1.62), (.16, .16, 1.8), .002); cap(g); light((.6, -.6, 2.5), 14, .3, (0, 0, 1.7)); light((-.8, .4, 2), 9, .3, (0, 0, 1.7)); world(.3)
    shoot("cap", (.4, -.9, 2.15), (0, -.02, 1.69), (1100, 800), 85)

def rifle(at=(0, 0, 0)):
    """silenced special rifle, muzzle toward -X"""
    e = []; k = mat(.035, .38, .6, bump=.1, scale=120); w = mat(.05, .6, bump=.2, scale=80); a = lambda o: e.append(o)
    def tube(x0, x1, r, z, m=k): a(rod((x0, 0, z), (x1, 0, z), r, m, 40))
    tube(-.44, -.06, .021, 0); tube(-.455, -.44, .017, 0); tube(-.07, -.05, .024, 0)
    for i in range(9): tube(-.42+.035*i, -.417+.035*i, .0222, 0)
    a(box((.09, 0, 0), (.3, .042, .055), k, .008)); a(box((.09, 0, .03), (.28, .03, .02), k, .008)); a(box((-.0, 0, -.028), (.14, .046, .035), w, .012))
    a(box((.075, 0, -.105), (.05, .024, .15), k, .005, (0, .14, 0))); a(box((.185, 0, -.075), (.036, .032, .11), w, .012, (0, -.35, 0)))
    a(box((.137, 0, -.048), (.07, .01, .004), k)); a(box((.12, 0, -.035), (.005, .006, .025), k))
    for z in (.012, -.018): a(rod((.23, 0, z), (.44, 0, z-.012), .006, k))
    a(box((.445, 0, -.02), (.016, .03, .12), w, .006))
    s = lathe([(0, 0), (.025, 0), (.027, .01), (.027, .06), (.017, .09), (.017, .2), (.023, .22), (.023, .27), (.02, .28), (0, .28)], k, 48); s.rotation_euler = (0, math.pi/2, 0); s.location = (-.02, 0, .085); a(s)
    a(rod((.1, 0, .085), (.1, 0, .115), .012, k)); a(box((.1, 0, .055), (.06, .02, .03), k, .004))
    r = bpy.data.objects.new("r", None); S.collection.objects.link(r)
    for o in e: o.parent = r
    r.location = at; return r
@asset
def rifle_side():
    rifle(); light((-.3, -1, 1.2), 22, .3); light((.6, .4, .9), 30, .2); light((-.6, -.8, -.5), 6, .5); world(.5)
    shoot("rifle", (-.35, -1.9, .35), (0, 0, -.02), (1700, 700), 68)
def chair(m=None):
    m = m or mat(.45, .3, .9); w = mat(.3, .6, bump=.3, scale=30)
    for y in (-.2, .2):
        rod((-.22, y, 0), (.2, y, .85), .012, m); rod((.24, y, 0), (-.18, y, .47), .012, m)
    for z, x in ((.12, -.16), ): rod((x, -.2, z), (x, .2, z), .009, m)
    rod((.17, -.2, .1), (.17, .2, .1), .009, m)
    box((0, 0, .47), (.4, .4, .025), w, .01); box((.165, 0, .76), (.02, .42, .17), w, .008, (0, .46, 0))
@asset
def chairx():
    chair(); light((-1.2, -1, 1.8), 60, .4, (0, 0, .4)); light((1, 1, 1.4), 60, .3, (0, 0, .4)); world(.35)
    shoot("chair", (-1.6, -2.4, 1.25), (0, 0, .42), (1000, 1200), 88)
@asset
def sniper():
    g = G((-.75, -.35, 0), (.45, .35, 1.5), .006); x, y, z = g.x, g.y, g.z; w = .004*np.sin(z*45+x*35)
    hip, ch, sh = (.05, 0, .55), (-.03, 0, .9), (-.09, 0, 1.04)
    t = U(.05, g.cone(hip, ch, .15, .15), g.cone(ch, (-.09, -.1, 1.04), .15, .085), g.cone(ch, (-.09, .1, 1.04), .15, .085))
    for s in (-1, 1): t = U(.03, t, g.cone((.03, s*.09, .54), (-.4, s*.13, .53), .09, .07), g.cone((-.4, s*.13, .53), (-.36-.05*s, s*.14, .1), .068, .055))
    t = U(.02, t, g.cone((-.09, -.17, 1.04), (-.12, -.22, .82), .065, .055), g.cone((-.12, -.22, .82), (-.25, -.04, .93), .052, .04))
    t = U(.02, t, g.cone((-.09, .16, 1.04), (-.32, .16, .85), .065, .052), g.cone((-.32, .16, .85), (-.48, .03, .97), .05, .038))
    g.mesh(t+w, mat(.025, .9, bump=.35, scale=200))
    hd = U(.05, g.ell((-.16, 0, 1.2), (.125, .105, .135)), g.cone((-.06, 0, 1.06), (-.12, 0, 1.12), .11, .1))
    g.mesh(np.maximum(hd, -g.ell((-.28, 0, 1.19), (.12, .075, .095)))+.003*np.sin(z*60), mat(.03, .9, bump=.35, scale=200))
    g.mesh(g.ell((-.17, 0, 1.19), (.085, .07, .1)), mat(.05, .7))
    g.mesh(U(.01, g.ell((-.27, -.02, .95), (.045, .03, .04)), g.ell((-.5, .01, .985), (.05, .035, .03))), mat(.02, .5))
    g.mesh(U(.01, *[g.ell((-.42-.05*s, s*.14, .04), (.13, .05, .05)) for s in (-1, 1)]), mat(.02, .3))
    rifle((-.42, 0, 1.02)); chair()
    light((-2.2, -.7, 2.0), 110, .5, (-.2, 0, .9)); light((1.2, .9, 1.8), 45, .4, (0, 0, .9)); light((-1, -3, 1), 14, 1, (0, 0, .8)); world(.1)
    shoot("sniper", (-.7, -4.6, 1.15), (-.28, 0, .68), (1400, 1500), 100)
@asset
def casings():
    b = mat(.62, .22, .95, bump=.05, scale=60)
    prof = [(0, 0), (.0045, 0), (.005, .0006), (.005, .0015), (.0042, .002), (.0042, .003), (.005, .0036), (.0049, .036), (.0047, .0385), (.0042, .0385), (.0042, .03), (0, .03)]
    prof = [(r*20, z*20) for r, z in prof]
    for i, rot in enumerate([(70, 20, 0), (110, -40, 20), (35, 55, 0)]):
        reset(); b = mat(.62, .22, .95); o = lathe(prof, b, 96); o.rotation_euler = [math.radians(a) for a in rot]
        o.location = -(o.rotation_euler.to_matrix() @ Vector((0, 0, .38)))
        light((-1.5, -1.5, 2), 60, .6); light((2, -.5, .5), 40, .3); light((0, 1.5, -1), 40, .5); world(.6)
        shoot(f"casing{i}", (0, -4, .6), (0, 0, 0), (700, 700), 120)

def kingprof(top=True):
    return [(0,0),(.36,0),(.37,.05),(.34,.12),(.35,.17),(.29,.24),(.2,.33),(.15,.5),(.125,.8),(.12,1.0),(.2,1.03),(.21,1.07),(.15,1.1),(.17,1.14),(.13,1.17),(.15,1.3),(.21,1.5),(.2,1.54),(.1,1.6),(.05,1.63),(0,1.64)]
def king(m, loc=(0, 0, 0), rot=(0, 0, 0)):
    p = bpy.data.objects.new("k", None); S.collection.objects.link(p)
    for o in (lathe(kingprof(), m, 72), box((0, 0, 1.74), (.05, .05, .24), m, .008), box((0, 0, 1.76), (.17, .05, .05), m, .008)): o.parent = p
    p.location = loc; p.rotation_euler = rot
def pawn(m, loc=(0, 0, 0)):
    lathe([(0,0),(.29,0),(.3,.05),(.27,.12),(.22,.2),(.13,.32),(.095,.6),(.17,.63),(.17,.67),(.1,.7)]+[(.17*math.sin(a), .83-.17*math.cos(a)) for a in np.linspace(.6, 3.14, 16)], m, 64, loc=loc)
def chesslight(): light((2, -2.5, 3.5), 220, .6, (0, 0, .8)); light((-2.5, 1, 2), 260, .5, (0, 0, .8)); world(.25)
@asset
def king_up(): king(mat(.03, .18)); chesslight(); shoot("king", (0, -5, 1.5), (0, 0, .93), (900, 1500), 78)
@asset
def king_down(): king(mat(.03, .18), (-.9, 0, .33), (.2, math.radians(83), .25)); chesslight(); shoot("king_down", (0, -5, 2.2), (0, 0, .28), (1600, 900), 75)
@asset
def pawnx(): pawn(mat(.7, .3)); chesslight(); shoot("pawn", (0, -5, 1.4), (0, 0, .5), (700, 1000), 110)
@asset
def board():
    a, b = mat(.02, .15), mat(.6, .2)
    for i in range(8):
        for j in range(8): box((i-3.5, j-3.5, -.05), (1, 1, .1), a if (i+j) % 2 else b)
    box((0, 0, -.12), (8.6, 8.6, .16), mat(.05, .3), .05)
    light((3, -3, 6), 500, 1); light((-5, 4, 3), 500, 1); world(.4); shoot("board", (0, -12, 5.2), (0, 0, 0), (1800, 900), 48)

# ---------------------------------------------------------------- architecture
def window(x, z, w, h, y, fr, gl, sill=True, arch=False):
    box((x, y, z), (w, .02, h), gl)
    for dx in (-w/2, 0, w/2): box((x+dx, y, z), (.07, .1, h+.07), fr)
    for dz in (-h/2, h*.22, h/2): box((x, y, z+dz), (w+.07, .1, .07), fr)
    for dx in (-w/2-.16, w/2+.16): box((x+dx, y-.02, z), (.14, .1, h+.3), fr)
    if sill: box((x, y-.1, z-h/2-.14), (w+.6, .28, .1), fr)
    box((x, y-.1, z+h/2+.24), (w+.7, .3, .12), fr)
def facade(cols, rows, W, H, wall, lit=.2, seed=1, z0=0):
    R = random.Random(seed); fr = mat(.62, .8); dk = mat(.03, .1); li = mat(.8, emit=2.2)
    box((0, 1, z0+H/2), (W, 2, H), wall)
    for i in range(cols):
        for j in range(rows):
            window((i-(cols-1)/2)*W/cols, z0+(j+.55)*H/rows, W/cols*.42, H/rows*.55, -.02, fr, li if R.random() < lit else dk)
    for j in range(1, rows): 
        if j % 2: box((0, -.06, z0+j*H/rows-.1), (W, .2, .12), fr)
    box((0, -.2, z0+H), (W+.7, .9, .35), fr); box((0, -.1, z0+H-.35), (W+.3, .5, .2), fr)
    for i in range(int(W/.6)): box((-W/2+.3+i*.6, -.3, z0+H-.27), (.16, .4, .22), fr)
def daylight(): sun((50, 0, -40), 2.6); world(.45)
@asset
def apartment():
    facade(6, 7, 17, 24, mat(.3, .9, bump=.3, scale=6, var=.1), .22, 4); box((0, 1, 12), (17.2, 1.8, 23.8), mat(.3))
    for i in (1, 4):
        for j in (2, 4):
            x, z = (i-2.5)*17/6, (j+.2)*24/7
            box((x, -.6, z), (2.3, 1.2, .15), mat(.5))
            for k in range(12): box((x-1.05+k*.19, -1.15, z+.5), (.04, .04, .9), mat(.05))
            box((x, -1.15, z+.97), (2.3, .08, .07), mat(.05))
    box((5, 2, 25), (1.2, 1, 2), mat(.2, bump=.3)); box((-4, 2, 24.8), (.8, .8, 1.6), mat(.2, bump=.3))
    for x in (0, 2, -6): rod((x, 1, 24), (x, 1, 27.5), .04, mat(.05)); 
    daylight(); shoot("apartment", (-9, -52, 9), (0, 0, 12.6), (1500, 2000), 58)
@asset
def rowhouse():
    facade(8, 4, 24, 15, mat(.5, .9, bump=.3, scale=6, var=.1), .3, 9); daylight(); shoot("rowhouse", (10, -52, 5), (0, 0, 7.6), (2000, 1350), 62)
def restaurant(open_):
    wall = mat(.36, .9, bump=.4, scale=5, var=.08); fr = mat(.6, .8); dk = mat(.03, .1); li = mat(.8, emit=2.5); wood = mat(.06, .4, bump=.3, scale=9)
    for x, w in ((-4.1, 6), (4.1, 6)): box((x, 1, 2.6), (w, 2, 5.2), wall)
    box((0, 1, 4.3), (2.4, 2, 1.8), wall); box((0, 1, 8), (14.2, 2, 5.6), wall)
    for i in range(5): window((i-2)*2.7, 7.9, 1.25, 2.6, -.02, fr, li if i in (0, 3) else dk)
    for x in (-4.4, 4.4): window(x, 2.35, 2.5, 2.4, -.02, fr, li)
    for i in range(7): 
        for x in (-6.9, 6.9): box((x, -.05, .4+i*.75), (.6+.25*(i % 2), .2, .65), fr, .04)
    box((0, -.15, 5.15), (14.6, .6, .3), fr); box((0, -.2, 10.9), (14.8, .9, .4), fr)
    box((0, -.25, 4.25), (4.4, .3, .95), mat(.02, .3), .03); text("РЕСТОРАН", (0, -.42, 3.98), .74, mat(.9, emit=1.6))
    box((0, 1.9, 1.7), (2.4, .1, 3.4), mat(.9, emit=3.2 if open_ else .0)); box((0, 1, .02), (2.4, 2, .05), mat(.4))
    for s in (-1, 1):
        o = box((0, 0, 0), (1.12, .1, 3.2), wood, .02); a = (math.radians(100) if open_ else 0)*s
        o.location = (s*(1.18-.56*math.cos(a)), -.1-.56*abs(math.sin(a)), 1.7); o.rotation_euler = (0, 0, a)
        box((s*1.27, -.1, 1.75), (.16, .3, 3.5), fr)
        box((s*1.75, -.4, 2.9), (.28, .28, .5), mat(.9, emit=5), .03); box((s*1.75, -.2, 3.2), (.1, .5, .06), mat(.02))
        if not open_:
            for z in (1, 2.4): box((s*.6, -.17, z), (.7, .04, 1.0), mat(.12, .3), .02)
            box((s*.12, -.2, 1.65), (.04, .08, .4), mat(.7, .2, 1))
    box((0, -.9, -.12), (3.6, 1.6, .24), mat(.5, bump=.3), .02); box((0, -1.4, -.3), (4.6, 2.4, .2), mat(.45, bump=.3), .02)
    sun((50, 0, 35), 1.3); world(.25)
    shoot("restaurant_open" if open_ else "restaurant", (0, -30, 2.8), (0, 0, 5.2), (1500, 1300), 70)
@asset
def rest_open(): restaurant(True)
@asset
def rest_closed(): restaurant(False)
@asset
def tower():
    w = mat(.5, .9, bump=.2, scale=3, var=.08); dk = mat(.06, .2); sp = mat(.4, .4, .5)
    def tier(cx, W, D, z, H):
        box((cx, 0, z+H/2), (W, D, H), w); n = max(2, int(W/2.1))
        for i in range(n):
            x = cx-W/2+(i+.5)*W/n; box((x, -D/2-.02, z+H/2), (.85, .1, H*.93), dk)
            for k in range(int(H/2.6)): box((x, -D/2-.05, z+k*2.6+.3), (1.1, .16, .9), w)
        for i in range(n+1): box((cx-W/2+i*W/n, -D/2-.2, z+H/2+.3), (.45, .5, H+.6), w)
        box((cx, 0, z+H), (W+1, D+1, .9), w)
        for sx in (-1, 1):
            for sy in (-1, 1): lathe([(.9, 0), (.9, 1.6), (.5, 2.2), (.12, 5), (0, 5.2)], w, 12, loc=(cx+sx*W/2*.94, sy*D/2*.9, z+H))
    tier(-17, 15, 13, 0, 36); tier(17, 15, 13, 0, 36); tier(-26, 9, 11, 0, 22); tier(26, 9, 11, 0, 22)
    tier(0, 22, 18, 0, 62); tier(0, 16, 14, 62, 17); tier(0, 11, 10, 79, 12); tier(0, 7, 7, 91, 9)
    lathe([(3.4, 100), (3, 104), (1.7, 107), (1.1, 113), (.5, 124), (.15, 134), (0, 135)], sp, 8, smooth=False)
    v = [(math.sin(i*math.pi/5)*(2.4 if i % 2 == 0 else 1), 0, 137+math.cos(i*math.pi/5)*(2.4 if i % 2 == 0 else 1)) for i in range(10)]
    mesh(v+[(0, -.6, 137)], [(i, (i+1) % 10, 10) for i in range(10)], mat(.8, .3))
    sun((55, 0, -45), 3); world(.4); shoot("tower", (-60, -330, 30), (0, 0, 70), (1100, 1900), 78)
@asset
def basil():
    w = mat(.4, .9, bump=.3, scale=2, var=.1); l = mat(.75, .6); d = mat(.13, .6)
    def onion(x, y, z, r, tw, m, nr=8):
        lathe([(r*.62, z-r*2.6), (r*.62, z-.35*r), (r*.75, z-.3*r), (r*.66, z-.2*r)], w, 24, loc=(x, y, 0), smooth=False)
        for i in range(8): 
            a = i*math.pi/4; box((x+r*.62*math.cos(a), y+r*.62*math.sin(a), z-1.4*r), (r*.16, r*.16, r*1.3), mat(.03))
        t = np.linspace(0, 1, 40); R = r*np.interp(t, [0, .12, .3, .45, .62, .78, .9, 1], [.62, .88, 1, .93, .6, .25, .08, .03])
        lathe(list(zip(R, z-.2*r+t*r*2.3)), m, 160, tw, .055, nr, (x, y, 0))
        rod((x, y, z+2*r), (x, y, z+3*r), r*.03, l, 8); box((x, y, z+2.75*r), (r*.5, .06*r, .06*r), l)
    lathe([(4.5, 0), (4.5, 20), (5, 20.5), (4.2, 21), (1.1, 38), (1.5, 38.5), (1.1, 39)], w, 8, smooth=False, loc=(0, 0, 0)); onion(0, 0, 41, 1.8, 0, l, 10)
    for i, (x, y, z, r, tw, m) in enumerate([(-10, -2, 24, 3.6, 9, l), (10, -2, 25, 3.7, -9, d), (-5.5, -8, 17, 2.9, 0, d), (5.5, -8, 18.5, 3, 12, l), (0, -10, 13, 2.4, -14, l), (-14, -5, 13, 2.3, 8, l), (14, -5, 14, 2.4, 0, l)]):
        onion(x, y, z, r, tw, m, 10); box((x, y, z/2-r*1.1), (r*1.5, r*1.5, z-r*2), w)
        for k in range(3): lathe([(r*(.95-.1*k), z-r*(2.7-.35*k)), (r*(1-.1*k), z-r*(2.55-.35*k)), (r*.7, z-r*(2.4-.35*k))], l, 8, loc=(x, y, 0), smooth=False)
    box((0, -4, 3), (32, 14, 6), w)
    for i in range(12): box((-14+i*2.55, -11.05, 2.6), (1.4, .2, 3.6), mat(.05)); lathe([(.7, 0), (.7, .2)], mat(.05), 24, loc=(-14+i*2.55, -10.95, 4.4)).rotation_euler = (math.pi/2, 0, 0)
    sun((50, 0, -45), 3); world(.4); shoot("basil", (8, -110, 8), (0, 0, 23.5), (1400, 1900), 70)
@asset
def mosque():
    w = mat(.5, .9, bump=.2, scale=2, var=.06); g = mat(.3, .5); hs = lambda r, z, x=0, y=0, s=.8: lathe([(r*math.cos(a), z+r*s*math.sin(a)) for a in np.linspace(0, 1.57, 24)], g, 48, loc=(x, y, 0))
    box((0, 0, 6), (34, 26, 12), w); box((0, 0, 14), (24, 22, 5), w); lathe([(9.6, 16), (9.6, 19.5), (10, 19.7)], w, 40, smooth=False); hs(9.5, 19.5)
    for x, y in ((0, -9), (-10, -4), (10, -4)): hs(6.2, 13.5, x, y, .75)
    for x in (-14, 14): hs(3.4, 12, x, -9); 
    for i in range(20):
        a = i*math.pi/10; box((9.65*math.cos(a), 9.65*math.sin(a), 18), (.8, .8, 1.8), mat(.04))
    for r in range(2):
        for i in range(11): box((-15+i*3, -13.05, 3+r*5), (1.3, .2, 2.8), mat(.04))
    rod((0, 0, 27), (0, 0, 30), .12, g)
    for x, y in ((-20, -12), (20, -12), (-15, 14), (15, 14)):
        lathe([(1.4, 0), (1.4, 10), (1, 11), (1, 24), (1.7, 25), (1.7, 26.2), (.9, 26.3), (.9, 34), (1.5, 35), (1.5, 36), (.8, 36.1), (.8, 41), (1, 41.2), (0, 50)], w, 20, loc=(x, y, 0), smooth=False)
    sun((50, 0, -40), 3); world(.4); shoot("mosque", (15, -150, 10), (0, 0, 23), (1700, 1700), 92)
@asset
def stairwell():
    """landing wall with a real window hole, stairs and rail"""
    p = mat(.2, .85, bump=.5, scale=5, var=.09); lo = mat(.09, .6, bump=.4, scale=6, var=.03); fr = mat(.5, .7, bump=.3)
    for x, w in ((-2.6, 3), (2.6, 3)): box((x, 0, 3), (w, .3, 6), p); box((x, -.02, .75), (w, .32, 1.5), lo)
    box((0, 0, .55), (2.2, .3, 1.1), p); box((0, -.02, .55), (2.2, .32, 1.1), lo); box((0, 0, 4.8), (2.2, .3, 2.4), p)
    for x in (-1.08, 0, 1.08): box((x, 0, 2.35), (.09, .16, 2.5), fr)
    for z in (1.12, 2.8, 3.58): box((0, 0, z), (2.2, .16, .09), fr)
    box((0, -.2, 1.08), (2.5, .5, .08), fr, .01)
    box((0, -2, -.1), (8.2, 4.4, .2), mat(.22, .7, bump=.4, scale=8, var=.08))
    for i in range(6): box((2.9, -.3, .3+i*.1), (.9, .1, .05), mat(.4, .5))   # radiator-ish
    for i in range(9): box((3.35-.0*i, -.32, .5), (.02, .02, .02), fr)
    for i in range(12): box((2.45+i*.085, -.28, .55), (.055, .16, .75), mat(.45, .5), .02)
    light((-.6, 3, 5), 900, 1.2, (0, -2.5, 0)); light((0, -5, 4), 60, 2, (0, 0, 2)); world(.18)
    shoot("stairwell", (0, -9, 2.0), (0, 0, 2.35), (1500, 2100), 60)
@asset
def lamp():
    k = mat(.03, .5); lathe([(.16, 0), (.17, .3), (.1, .4), (.07, .9), (.05, 1), (.045, 4)], k, 24); lathe([(.04, 4), (.16, 4.1), (.05, 4.15)], k, 24)
    lathe([(.12, 4.15), (.22, 4.6), (.22, 4.62)], mat(.9, emit=3), 6, smooth=False); lathe([(.27, 4.62), (.1, 4.85), (.02, 5.05)], k, 6, smooth=False)
    daylight(); shoot("lamp", (0, -14, 2.4), (0, 0, 2.55), (500, 1700), 90)
@asset
def car():
    b = mat(.012, .12, .3); gl = mat(.05, .05, .2); ch = mat(.7, .15, 1); W = 1.8
    def ext(pts, w, m, bev, top=0):
        n = len(pts); v = [(x, s*(w/2-(top if z > .95 else 0)), z) for s in (-1, 1) for x, z in pts]
        mesh(v, [tuple(range(n)), tuple(range(2*n-1, n-1, -1))]+[(i, n+i, n+(i+1) % n, (i+1) % n) for i in range(n)], m, bevel=bev)
    ext([(-2.45,.35),(-2.5,.62),(-2.4,.8),(-1.2,.93),(1.7,.95),(2.4,.9),(2.5,.7),(2.45,.35)], W, b, .06)
    ext([(-1.3,.9),(-.5,1.36),(.1,1.44),(.8,1.42),(1.75,.93)], W-.1, b, .05, .2)
    for s in (-1, 1):
        for pts in ([(-1.0,.95),(-.45,1.31),(.1,1.38),(.1,.95)], [(.18,.95),(.18,1.38),(.75,1.36),(1.4,.97)]):
            mesh([(x, s*(W/2-.05-.2*(z-.95)/.45+.012), z) for x, z in pts], [(0,1,2,3)], gl)
        for x in (-1.5, 1.5):
            for r, w, m in ((.36, .24, mat(.02, .8)), (.25, .26, ch)): 
                o = lathe([(0, -w/2), (r, -w/2), (r, w/2), (0, w/2)], m, 40, smooth=False); o.rotation_euler = (math.pi/2, 0, 0); o.location = (x, s*.82, .34)
        box((-2.4, s*.62, .7), (.16, .36, .16), mat(.9, emit=4), .04); box((0, s*.915, .62), (4, .02, .03), ch)
    box((-2.5, 0, .66), (.08, .7, .22), ch, .02)
    for i in range(7): box((-2.55, -.3+i*.1, .66), (.03, .02, .2), b)
    light((-2, -3, 4.5), 380, 3); light((3, 2, 3), 240, 2); light((-6, -1, 1), 90, 1); world(.35); shoot("car", (-7.5, -7.5, 1.5), (0, 0, .68), (1700, 900), 78)
@asset
def clock():
    lathe([(0,-.1),(1.05,-.1),(1.12,0),(1.1,.1),(1.0,.12),(.98,.05),(0,.05)], mat(.05, .25, .5), 96).rotation_euler = (math.pi/2, 0, 0)
    lathe([(0, .05), (.98, .05), (.98, .06), (0, .06)], mat(.85), 96, smooth=False).rotation_euler = (math.pi/2, 0, 0); k = mat(.01)
    for i in range(60):
        a = i*math.pi/30; L = .14 if i % 5 == 0 else .05; box((math.sin(a)*(.92-L/2), -.07, math.cos(a)*(.92-L/2)), (.035 if i % 5 == 0 else .012, .01, L), k, rot=(0, a, 0))
    for a, L, w in ((math.radians(75), .5, .06), (math.radians(180), .78, .04)): box((math.sin(a)*L*.42, -.1, math.cos(a)*L*.42), (w, .015, L), k, rot=(0, a, 0))
    lathe([(0, .06), (.06, .06), (.06, .13), (0, .13)], k, 24).rotation_euler = (math.pi/2, 0, 0)
    light((-2, -3, 3), 170, .8); world(.5); shoot("clock", (.5, -6, .3), (0, 0, 0), (1000, 1000), 90)
@asset
def carnation():
    R = random.Random(2); st = mat(.12, .7)
    for x, h, t in ((-.12, 2.3, -.1), (.12, 2.0, .16)):
        top = Vector((x+t, 0, h)); rod((x*.2, 0, 0), top, .022, st, 10); lathe([(.03, 0), (.075, .06), (.08, .22), (.1, .26)], st, 16, loc=(top.x, 0, h))
        for k in range(46):
            a, e = R.random()*6.28, .15+1.25*(k/46); n = 9; P = [(0, 0, 0)]; rad = .36
            for i in range(n):
                b = (i/(n-1)-.5)*1.1; q = rad*(1+.1*(i % 2)+.05*R.random()); el = e+.15*math.sin(i*2.2)
                P.append((q*math.cos(a+b)*math.cos(el), q*math.sin(a+b)*math.cos(el), q*math.sin(el)))
            o = mesh(P, [(0, i, i+1) for i in range(1, n)], mat(.42+.2*R.random(), .8)); o.location = (top.x, 0, h+.22)
    light((1.5, -2.5, 4), 160, .5, (0, 0, 2)); light((-2, 1, 3), 100, .5, (0, 0, 2)); world(.3); shoot("carnation", (0, -7, 1.9), (0, 0, 1.45), (900, 1500), 72)

for n, f in A.items():
    if not WANT or n in WANT: reset(); f()
