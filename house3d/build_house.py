"""Builds the house from the drawings. All numbers below are FEET, straight off the plans.
   x = left to right along the front, y = 0 at the front wall to 30 at the back, z = 0 at ground finished floor.
   Run:  python build_house.py            -> house.blend, house.glb
"""
import bpy, math, random, os, json
import numpy as np
from mathutils import Vector

OUT = os.path.dirname(os.path.abspath(__file__))
FT = 0.3048
R = random.Random(7)

# levels
ROAD, PORCH, GF, C0, FF, C1, SF, C2 = -1.5, -0.5, 0, 11, 11.5, 22.5, 23, 31

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'IMPERIAL'
scene.unit_settings.length_unit = 'FEET'

cols = {}
def col(name):
    if name not in cols:
        c = bpy.data.collections.new(name); scene.collection.children.link(c); cols[name] = c
    return cols[name]
L0, L1, L2, ENV, LIGHTS = '1_Ground_floor', '2_First_floor', '3_Roof_mumty', '4_Site', '5_Lights'

# ---------------------------------------------------------------- textures + materials
rng = np.random.default_rng(3)
def noise(n, cells, octaves=4):
    out = np.zeros((n, n)); amp = 1
    for o in range(octaves):
        c = cells * 2**o
        g = rng.random((c, c)); g = np.pad(g, ((0, 1), (0, 1)), mode='wrap')
        t = np.linspace(0, c, n, endpoint=False); i = t.astype(int); f = t - i; f = f*f*(3-2*f)
        a = g[np.ix_(i, i)]*(1-f)[None] + g[np.ix_(i, i+1)]*f[None]
        b = g[np.ix_(i+1, i)]*(1-f)[None] + g[np.ix_(i+1, i+1)]*f[None]
        out += amp*(a*(1-f)[:, None] + b*f[:, None]); amp *= .5
    return (out-out.min())/(out.max()-out.min())
def tex(name, rgb):
    n = rgb.shape[0]
    im = bpy.data.images.new(name, n, n)
    px = np.ones((n, n, 4), np.float32); px[..., :3] = np.clip(rgb, 0, 1)
    im.pixels.foreach_set(px.ravel()); im.update(); im.pack(); return im
def hexc(h): return np.array([int(h[i:i+2], 16)/255 for i in (1, 3, 5)])
def lin(c): return tuple(np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4))
def speck(h, amt, cells=8, n=256): return hexc(h)[None, None]*(1-amt/2+amt*noise(n, cells)[..., None])
def tiles(h, grout, k, amt=.08, n=512, g=3):
    a = speck(h, amt, 6, n); s = n//k
    for i in range(k):
        for j in range(k): a[i*s:(i+1)*s, j*s:(j+1)*s] *= 1+rng.uniform(-.035, .035)
    for i in range(k): a[i*s:i*s+g] = hexc(grout); a[:, i*s:i*s+g] = hexc(grout)
    return a
def wood(h, n=256):
    g = noise(n, 4); y = np.linspace(0, 1, n, endpoint=False)[None]
    return hexc(h)[None, None]*(.78+.4*(np.sin((y*14+g*1.6)*2*np.pi)*.5+.5)*.6+.12*rng.random((1, n)))[..., None]

mats, uvscale = {}, {}
def mat(name, colr, rough=.7, metal=0, img=None, size=4, emit=0, alpha=1):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']; c = (*lin(hexc(colr)), 1)
    b.inputs['Base Color'].default_value = c; m.diffuse_color = c
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit: b.inputs['Emission Color'].default_value = c; b.inputs['Emission Strength'].default_value = emit
    if alpha < 1: b.inputs['Alpha'].default_value = alpha
    if img is not None:
        t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = tex('T_'+name, img); t.location = (-350, 200)
        m.node_tree.links.new(t.outputs[0], b.inputs['Base Color'])
    mats[name] = m; uvscale[name] = size; return m

mat('Ext_paint', '#b3c0be', .85, img=speck('#b3c0be', .06, 5), size=9)
mat('Charcoal', '#3b423f', .6)
mat('White_trim', '#f1f1ec', .55)
mat('Maroon_louvre', '#6b1f22', .45, img=wood('#742327'), size=3)
mat('Int_paint', '#ece3cd', .9)
mat('Ceiling', '#f6f3ea', .9)
mat('Floor_tile', '#d9d2c4', .22, img=tiles('#dad3c6', '#b3aa9a', 2), size=4)
mat('Bath_tile', '#9fb3b5', .25, img=tiles('#a9bcbd', '#e4e8e6', 4), size=4)
mat('Porch_tile', '#a99c86', .5, img=tiles('#a99b85', '#7d725f', 4, .15), size=4)
mat('Roof_finish', '#b5afa3', .9, img=tiles('#b9b3a6', '#989286', 4, .2), size=8)
mat('Stair_marble', '#ded8ca', .3)
mat('Door_wood', '#6a3d25', .45, img=wood('#7a4528'), size=2.5)
mat('Door_frame', '#4a2817', .5)
mat('Alu_black', '#1c1d1d', .35, .6)
mat('Glass_amber', '#b98a4a', .06, .0, alpha=.42)
mat('Steel', '#c4ccd4', .25, .9)
mat('Slate_a', '#59656a', .85); mat('Slate_b', '#46525a', .85); mat('Slate_c', '#6d7776', .85); mat('Slate_ochre', '#b98d4c', .85)
mat('Lamp', '#fff0cf', .5, emit=14)
mat('Fabric_grey', '#7d8488', .95); mat('Fabric_blue', '#3f5870', .95); mat('Fabric_rust', '#a5583a', .95)
mat('Linen', '#f0ece2', .95); mat('Furn_wood', '#8a5f3c', .5, img=wood('#94683f'), size=2.5)
mat('Counter', '#33363a', .2); mat('Cabinet', '#b9a486', .5); mat('Ceramic', '#fafaf7', .12); mat('Screen', '#0c0d10', .15)
mat('Rug', '#8b3a34', 1); mat('Rug_green', '#3f6350', 1)
mat('Asphalt', '#3d3e40', .9, img=speck('#434446', .35, 32), size=8)
mat('Kerb', '#7f8784', .8, img=tiles('#7f8784', '#5c6360', 4, .2), size=4)
mat('Block_wall', '#6f7a76', .9, img=tiles('#727d79', '#4f5855', 2, .25), size=5)
mat('Earth', '#8d8672', 1, img=speck('#918a74', .3, 16), size=12)
mat('Leaf', '#4f7a33', .8); mat('Leaf_dark', '#37602a', .8); mat('Bark', '#5d4a38', .9)

# ---------------------------------------------------------------- mesh helpers
def link(name, verts, faces, fmats, c, origin=(0, 0, 0), smooth=False):
    """verts in feet; fmats = material name per face (or a single name)"""
    if isinstance(fmats, str): fmats = [fmats]*len(faces)
    me = bpy.data.meshes.new(name)
    o = Vector(origin)
    me.from_pydata([tuple((Vector(v)-o)*FT) for v in verts], [], faces)
    names = list(dict.fromkeys(fmats))
    for n in names: me.materials.append(mats[n])
    uv = me.uv_layers.new(name='UVMap')
    for p, mn in zip(me.polygons, fmats):
        p.material_index = names.index(mn); p.use_smooth = smooth
        s = uvscale[mn]; n = p.normal; a = max(range(3), key=lambda i: abs(n[i]))
        for li in p.loop_indices:
            v = verts[me.loops[li].vertex_index]
            uv.data[li].uv = [(v[1]/s, v[2]/s), (v[0]/s, v[2]/s), (v[0]/s, v[1]/s)][a]
    ob = bpy.data.objects.new(name, me); ob.location = o*FT; col(c).objects.link(ob); return ob

BF = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
COLL = {'shells': [], 'boxes': [], 'treads': []}     # plan-space collision data for the walk mode (collide.json)
class Batch:
    """collects boxes / prisms and joins them into one object"""
    def __init__(s): s.v, s.f, s.m, s.b = [], [], [], []
    def box(s, x0, x1, y0, y1, z0, z1, m):
        x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1)); k = len(s.v); s.b.append([round(q, 3) for q in (x0, x1, y0, y1, z0, z1)])
        s.v += [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        s.f += [tuple(i+k for i in q) for q in BF]; s.m += [m]*6; return s
    def prism(s, poly, zb, zt, m):
        """poly counter-clockwise; zb, zt number or per-vertex list"""
        n = len(poly); k = len(s.v)
        zb = zb if isinstance(zb, (list, tuple)) else [zb]*n; zt = zt if isinstance(zt, (list, tuple)) else [zt]*n
        s.v += [(*p, z) for p, z in zip(poly, zb)] + [(*p, z) for p, z in zip(poly, zt)]
        s.f += [tuple(k+i for i in reversed(range(n))), tuple(k+n+i for i in range(n))]
        s.f += [(k+i, k+(i+1) % n, k+n+(i+1) % n, k+n+i) for i in range(n)]; s.m += [m]*(n+2); return s
    def cyl(s, a, b, r, m, n=10):
        a, b = Vector(a), Vector(b); d = (b-a).normalized(); u = d.orthogonal().normalized(); w = d.cross(u); k = len(s.v)
        for c in (a, b):
            for i in range(n):
                t = 2*math.pi*i/n; s.v.append(tuple(c+r*(math.cos(t)*u+math.sin(t)*w)))
        s.f += [(k+i, k+(i+1) % n, k+n+(i+1) % n, k+n+i) for i in range(n)]
        s.f += [tuple(k+i for i in reversed(range(n))), tuple(k+n+i for i in range(n))]; s.m += [m]*(n+2); return s
    def done(s, name, c, bevel=0, origin=(0, 0, 0)):
        o = link(name, s.v, s.f, s.m, c, origin)
        if not any(k in name for k in ('_D_', 'slate', 'discs', 'soffit', 'Site_ground', 'Site_road')): COLL['boxes'] += s.b
        if bevel:
            b = o.modifiers.new('Bevel', 'BEVEL'); b.width = bevel*FT; b.segments = 2; b.limit_method = 'ANGLE'
            for p in o.data.polygons: p.use_smooth = True
            w = o.modifiers.new('WN', 'WEIGHTED_NORMAL'); w.keep_sharp = True
        return o

def solid(name, ops, classify, c):
    """One watertight mesh from ordered add/cut boxes: no booleans, no overlapping faces."""
    ax = [np.array(sorted({round(v, 4) for o in ops for v in o[1+2*a:3+2*a]})) for a in range(3)]
    S = np.zeros([len(a)-1 for a in ax], bool)
    for o in ops:
        sl = tuple(slice(int(np.searchsorted(ax[a], round(o[1+2*a], 4))), int(np.searchsorted(ax[a], round(o[2+2*a], 4)))) for a in range(3))
        S[sl] = o[0]
    COLL['shells'].append([[int(o[0]), *map(float, o[1:])] for o in ops])
    P = np.pad(S, 1); vid, V, F, M = {}, [], [], []
    def vert(i, j, k):
        if (i, j, k) not in vid: vid[i, j, k] = len(V); V.append((float(ax[0][i]), float(ax[1][j]), float(ax[2][k])))
        return vid[i, j, k]
    Q = {(-1, 0, 0): [(0,0,0),(0,0,1),(0,1,1),(0,1,0)], (1, 0, 0): [(1,0,0),(1,1,0),(1,1,1),(1,0,1)],
         (0, -1, 0): [(0,0,0),(1,0,0),(1,0,1),(0,0,1)], (0, 1, 0): [(0,1,0),(0,1,1),(1,1,1),(1,1,0)],
         (0, 0, -1): [(0,0,0),(0,1,0),(1,1,0),(1,0,0)], (0, 0, 1): [(0,0,1),(1,0,1),(1,1,1),(0,1,1)]}
    for i, j, k in np.argwhere(S):
        for d, q in Q.items():
            if P[i+1+d[0], j+1+d[1], k+1+d[2]]: continue
            F.append([vert(i+a, j+b, k+e) for a, b, e in q])
            ce = [(ax[0][i]+ax[0][i+1])/2, (ax[1][j]+ax[1][j+1])/2, (ax[2][k]+ax[2][k+1])/2]
            for a in range(3):
                if d[a]: ce[a] = ax[a][[i, j, k][a]+(d[a] > 0)] + .05*d[a]
            M.append(classify(ce, d))
    return link(name, V, F, M, c)

# ---------------------------------------------------------------- plan
SHAFT_A = (7.625, 12.25, 24.75, 29.25)      # OPEN 4'-7.5"
SHAFT_B = (32.25, 36.75, .75, 3.125)        # OPEN 4'-6" x 2'-4.5"
BATHS = [(.75, 7.25, 24.75, 29.25), (29.75, 36.75, 24.25, 29.25), (32.25, 36.75, 3.5, 10.5)]
def inr(p, r, e=0): return r[0]-e <= p[0] <= r[1]+e and r[2]-e <= p[1] <= r[3]+e
def interior(p): return .75 < p[0] < 36.75 and .75 < p[1] < 29.25 and not inr(p, SHAFT_A) and not inr(p, SHAFT_B)
def cls(zf):
    def f(p, d):
        if not interior(p): return 'Kerb' if d[2] > 0 and p[2] < 1 else 'Ext_paint'
        if d[2] > 0 and p[2] < zf+.2:
            if any(inr(p, b) for b in BATHS): return 'Bath_tile'
            if zf == GF and p[0] < 12.25 and p[1] < 12.25: return 'Porch_tile'
            return 'Floor_tile'
        return 'Ceiling' if d[2] < 0 else 'Int_paint'
    return f

DH = 7.0  # door head
def shell(z0, zc, first):
    """walls shared by both floors, then the openings"""
    A = lambda *b: (True, *b, z0, zc)
    w = [A(0, 37.5, 29.25, 30), A(0, .75, 0, 30), A(36.75, 37.5, 0, 30), A(0, 37.5, 0, .75),        # 9" outer walls
         A(12.25, 13, 0, 30), A(24.5, 25.25, 6.375 if first else 0, 30),                             # 9" spine walls
         A(0, 13, 12.25, 13), A(12.25, 25.25, 17, 17.75),
         A(7.25, 7.625, 24.375, 29.25), A(.75, 12.25, 24.375, 24.75),                                # 4.5" partitions
         A(25.25, 36.75, 23.875, 24.25), A(29.375, 29.75, 24.25, 29.25),
         A(25.25, 36.75, 10.5, 10.875), A(31.875, 32.25, .75, 10.5), A(32.25, 36.75, 3.125, 3.5)]
    if first: w += [A(13, 31.875, 6.375, 6.75), A(21, 21.375, .75, 6.375)]
    f = FF if first else GF
    X = lambda x0, x1, y0, y1, a, b: (False, x0, x1, y0, y1, f+a, f+b)
    w += [X(1, 3.5, 24.375, 24.75, 0, DH), X(8.4, 11.9, 12.25, 13, 0, DH), X(20.5, 24, 17, 17.75, 0, DH),
          X(24.5, 25.25, 11.3, 14.8, 0, DH), X(33.9, 36.4, 10.5, 10.875, 0, DH), X(12.25, 13, 7.8, 11.8, 0, 8),
          X(24.5, 25.25, 26.5, 28.75, 0, DH), X(29.375, 29.75, 26.25, 28.75, 0, DH),
          X(24.5, 25.25, 7.2, 10.2, 0, DH),                                                         # kitchen door / prayer opening
          X(7.25, 7.625, 26, 28, 4.5, DH), X(12.25, 13, 24.75, 29.25, 3, DH+.5), X(8, 12, 24.375, 24.75, 3, DH+.5),
          X(36.75, 37.5, 25.6, 28.1, 4.5, DH), X(36.75, 37.5, 15, 20, 3, 8), X(36.75, 37.5, 4.7, 7.2, 4.5, DH),
          X(31.875, 32.25, .75, 3.125, 3.5, DH)]
    if first:
        w += [X(17.6, 20.6, 6.375, 6.75, 0, DH), X(21.45, 24.45, 6.375, 6.75, 0, DH),
              X(16.4, 20.4, 0, .75, 3.5, 8), X(26.4, 30.4, 0, .75, 3.5, 8), X(3.75, 9.25, 0, .75, 0, 8)]
    else:
        w += [X(16.25, 21.25, 0, .75, 2, 8), X(26.6, 30.6, 0, .75, 3.5, 8), X(32.6, 34.2, 3.125, 3.5, 4.5, DH),
              (False, .75, 12.25, 0, .75, PORCH, C0-.75)]                                             # porch mouth under 9" beam
    return w
WELL = [(.75, 4.25, .75, 8.75), (4.25, 7.25, .75, 4.25)]
def holes(z0, z1, stairs=True): return [(False, *h, z0, z1) for h in [SHAFT_A, SHAFT_B]+(WELL if stairs else [])]

solid('GF_Shell', [(True, 0, 37.5, 0, 30, ROAD, GF)] + [(False, .75, 12.25, 0, 12.25, PORCH, GF)] + shell(GF, C0, False), cls(GF), L0)
solid('FF_Shell', [(True, 0, 37.5, 0, 30, C0, FF)] + holes(C0, FF) + shell(FF, C1, True), cls(FF), L1)

# roof slab, 3'-6" parapet with the 4'-8" x 2'-0" notch, mumty 11'-6" x 11'-6"
PT = SF+3.5
MUMTY_DOOR_EAST = False     # the mumty plan puts the door in the back wall; the old render shows it on the right-hand wall
rf = [(True, 0, 37.5, 0, 30, C1, SF)] + holes(C1, SF)
rf += [(True, 0, 37.5, 29.25, 30, SF, PT), (True, 0, .75, 13, 30, SF, PT), (True, 36.75, 37.5, 0, 30, SF, PT), (True, 13, 37.5, 0, .75, SF, PT),
       (True, 13, 32.25, -.375, 0, C1+.4, PT)]                                                       # face over the balcony stands proud
rf += [(False, 20.125, 25.125, -.375, .75, PT-2, PT)]
rf += [(True, 7.25, 13, 24.375, 24.75, SF, PT-.5), (True, 7.25, 7.625, 24.375, 29.25, SF, PT-.5), (True, 12.25, 12.625, 24.375, 29.25, SF, PT-.5),
       (True, 31.875, 32.25, .75, 3.5, SF, PT-.5), (True, 31.875, 36.75, 3.125, 3.5, SF, PT-.5)]
rf += [(False, 12.625, 13, 24.375, 24.75, SF, PT-.5)]
rf += [(True, 0, .75, 0, 13, SF, C2), (True, 12.25, 13, 0, 13, SF, C2), (True, 0, 13, 0, .75, SF, C2), (True, 0, 13, 12.25, 13, SF, C2),
       (False, 3.75, 9.25, 0, .75, SF+1.2, SF+6.7)]
rf += [(False, 12.25, 13, 8.4, 11.4, SF, SF+DH)] if MUMTY_DOOR_EAST else [(False, 8.4, 11.9, 12.25, 13, SF, SF+DH)]
def rcls(p, d):
    if .75 < p[0] < 12.25 and .75 < p[1] < 12.25: return 'Floor_tile' if d[2] > 0 and p[2] < SF+.2 else 'Int_paint'
    if d[2] < 0 and p[2] < SF and interior(p): return 'Ceiling'
    if d[2] > 0 and p[2] < SF+.2: return 'Roof_finish'
    return 'Ext_paint'
solid('RF_Shell_parapet_mumty', rf, rcls, L2)

b = Batch(); C = 'Charcoal'; o = .08; t = .167     # 2" dark coping that follows the notch
b.box(13, 20.125-t, -.375-o, .75+o, PT, PT+t, C).box(25.125+t, 32.25+o, -.375-o, .75+o, PT, PT+t, C).box(32.25+o, 37.5+o, -o, .75+o, PT, PT+t, C)
b.box(20.125-t, 20.14, -.375-o, .75+o, PT-1.985, PT+t, C).box(25.11, 25.125+t, -.375-o, .75+o, PT-1.985, PT+t, C).box(20.125-t, 25.125+t, -.375-o, .75+o, PT-2-t, PT-1.985, C)
b.box(36.75-o, 37.5+o, .75+o, 30+o, PT, PT+t, C).box(-o, 36.75-o, 29.25-o, 30+o, PT, PT+t, C).box(-o, .75+o, 13, 29.25-o, PT, PT+t, C)
b.done('RF_Coping', L2)

b = Batch()     # mumty roof: 1'-3" fascia, 1'-6" overhang right and back, 9" fin on the left
b.box(0, 14.5, -.75, 14.5, C2, C2+1.25, C); b.done('RF_Mumty_roof', L2)
Batch().box(.02, 14.45, -.7, -.001, C2-.04, C2, 'White_trim').box(13.001, 14.45, -.001, 14.45, C2-.04, C2, 'White_trim').box(.02, 13.001, 13.001, 14.45, C2-.04, C2, 'White_trim').box(.75, 12.25, .75, 12.25, C2-.04, C2, 'Ceiling').done('RF_Mumty_soffit', L2)
Batch().box(0, .62, -.75, 0, SF, C2, C).box(.62, .75, -.72, 0, SF, C2-.04, 'White_trim').done('RF_Fin', L2)
Batch().box(0, .62, -.75, 0, FF, SF, C).box(.62, .75, -.72, 0, FF, SF, 'White_trim').done('FF_Fin', L1)

# ---------------------------------------------------------------- balcony frames (front as drawn; right side mirrors it)
B0, B1, OP, TP = C0, C0+2, FF+9.5, C1+.4     # band 2'-0", soffit 9'-6" above the slab
def rail(b, p, q, z, h=2.3, step=3.2, bars=4):
    p, q = Vector((*p, z)), Vector((*q, z)); n = max(1, round((q-p).length/step)); up = Vector((0, 0, 1))
    for i in range(n+1): a = p.lerp(q, i/n); b.cyl(a, a+up*h, .06, 'Steel')
    for i in range(bars): a = up*(h*(i+1)/bars); b.cyl(p+a, q+a, .075 if i == bars-1 else .045, 'Steel')
def frame(T, length, slab0, name, slat0, ret0):
    """T maps (along, out, z) boxes into place; along runs 0..length, out is distance from the wall"""
    b = Batch(); bx = lambda a0, a1, o0, o1, z0, z1, m: b.box(*T(a0, a1, o0, o1), z0, z1, m)
    bx(0, length-.75, 0, 2, B0, FF, C); bx(0, length-.75, 1.65, 2, FF, B1, C); bx(0, .35, 0, 1.65, FF, B1, C)
    bx(0, length-.75, 1.55, 2.12, B1, B1+.375, 'White_trim'); bx(0, .45, 0, 1.55, B1, B1+.375, 'White_trim')
    bx(length-.75, length, 0, 2, B0, TP, C)                                                         # closed end
    bx(length-1.125, length-.75, 0, 2.25, B1+.375, OP, 'White_trim')
    bx(slab0, length-.75, 0, 2.25, OP, OP+.42, 'White_trim')
    bx(slab0+.375, length-.75, 1.65, 2, OP+.42, TP, C); bx(slab0+.375, slab0+.725, 0, 1.65, OP+.42, TP, C)
    b.done(name+'_frame', L1)
    b = Batch()
    for i in range(4):
        a = slat0+i*.875
        b.box(*T(a, a+.5, 2.13, 2.63), B0, SF, 'Maroon_louvre'); b.box(*T(a, a+.5, 0, 2.13), SF-.5, SF, 'Maroon_louvre')
        b.box(*T(a, a+.5, 0, 2.13), B0-.02, B0-.3, 'Maroon_louvre')
    b.done(name+'_louvres', L1, .02)
    b = Batch(); at = lambda a, o_: ((lambda r: (r[0], r[2]))(T(a, a, o_, o_)))
    rail(b, at(.2, 1.83), at(slat0-.05, 1.83), B1+.375); rail(b, at(slat0+3.2, 1.83), at(length-1.2, 1.83), B1+.375); rail(b, at(.2, .1), at(.2, 1.83), B1+.375)
    b.done(name+'_railing', L1)
frame(lambda a0, a1, o0, o1: (a0, a1, -o1, -o0), 32.25, 16, 'FF_Front_balcony', 12.75, 0)
frame(lambda a0, a1, o0, o1: (37.5+o0, 37.5+o1, 30-a1, 30-a0), 19.5, 4.5, 'FF_Side_frame', .75, 0)
b = Batch(); rail(b, (20.2, .2), (25.05, .2), PT-2, 1.9, 1.7); b.done('RF_Notch_railing', L2)

# ---------------------------------------------------------------- windows + doors
def window(name, c, axis, a0, a1, z0, z1, face, sign, panes=2, trim=True, depth=.75):
    """axis 'x': runs along x, outside face at y=face, outward = sign*y"""
    def bx(b, p0, p1, d0, d1, q0, q1, m):
        d0, d1 = face+sign*d0, face+sign*d1
        b.box(p0, p1, d0, d1, q0, q1, m) if axis == 'x' else b.box(d0, d1, p0, p1, q0, q1, m)
    b = Batch(); w = .375
    if trim:
        lo = z0-w if trim is True else z0
        bx(b, a0-w, a0, -.1, .2, lo, z1+w, C); bx(b, a1, a1+w, -.1, .2, lo, z1+w, C); bx(b, a0, a1, -.1, .2, z1, z1+w, C)
        if trim is True: bx(b, a0, a1, -.1, .2, z0-w, z0, C)
    m = 'Alu_black'; i0, i1 = -depth*.62, -depth*.62+.18; g = .13
    bx(b, a0, a0+g, i0, i1, z0, z1, m); bx(b, a1-g, a1, i0, i1, z0, z1, m); bx(b, a0+g, a1-g, i0, i1, z0, z0+g, m); bx(b, a0+g, a1-g, i0, i1, z1-g, z1, m)
    for i in range(1, panes): a = a0+(a1-a0)*i/panes; bx(b, a-.07, a+.07, i0, i1, z0+g, z1-g, m)
    b.done(name, c)
    if trim == 'open':      # full-height terrace unit: the middle pane slides, it is the only way onto the balcony
        w3 = (a1-a0)/3
        b = Batch(); bx(b, a0+g, a0+w3, i0+.07, i0+.1, z0+g, z1-g, 'Glass_amber'); bx(b, a1-w3, a1-g, i0+.07, i0+.1, z0+g, z1-g, 'Glass_amber'); b.done(name+'_glass', c)
        b = Batch(); bx(b, a0+w3+.07, a1-w3-.07, i0+.01, i0+.05, z0+g, z1-g, 'Glass_amber'); b.done('FF_D_terrace_slide', c)
        return
    b = Batch(); bx(b, a0+g, a1-g, i0+.07, i0+.1, z0+g, z1-g, 'Glass_amber'); b.done(name+'_glass', c)
window('GF_W_lounge', L0, 'x', 16.25, 21.25, 2, 8, 0, -1); window('GF_W_kitchen', L0, 'x', 26.6, 30.6, 3.5, 8, 0, -1)
window('FF_W_kitchen1', L1, 'x', 16.4, 20.4, FF+3.5, FF+8, 0, -1); window('FF_W_kitchen2', L1, 'x', 26.4, 30.4, FF+3.5, FF+8, 0, -1)
window('FF_W_terrace', L1, 'x', 3.75, 9.25, FF, FF+8, 0, -1, 3, 'open'); window('RF_W_mumty', L2, 'x', 3.75, 9.25, SF+1.2, SF+6.7, 0, -1, 3)
for c, n, f in ((L0, 'GF', GF), (L1, 'FF', FF)):
    window(n+'_W_bed_side', c, 'y', 15, 20, f+3, f+8, 37.5, 1); window(n+'_W_bath_back', c, 'y', 25.6, 28.1, f+4.5, f+7, 37.5, 1)
    window(n+'_W_bath_side', c, 'y', 4.7, 7.2, f+4.5, f+7, 37.5, 1)
    window(n+'_W_bed_shaft', c, 'y', 24.75, 29.25, f+3, f+7.5, 12.25, -1, 2, False); window(n+'_W_drawing_shaft', c, 'x', 8, 12, f+3, f+7.5, 24.75, 1, 2, False, .375)
    window(n+'_W_bath_shaft', c, 'y', 26, 28, f+4.5, f+7, 7.625, 1, 1, False, .375); window(n+'_W_kitchen_shaft', c, 'y', .75, 3.125, f+3.5, f+7, 32.25, 1, 1, False, .375)
window('GF_W_bath_vent', L0, 'x', 32.6, 34.2, 4.5, 7, 3.125, -1, 1, False, .375)

def door(name, c, axis, a0, a1, f, w0, w1, hinge, swing, deg=78, h=DH):
    """wall occupies w0..w1 across; leaf hinged at end a0 or a1, swings to the + or - side. Object origin sits on the hinge."""
    b = Batch(); g = .15
    P = lambda p0, p1, d0, d1, q0, q1, m, B: B.box(p0, p1, d0, d1, q0, q1, m) if axis == 'x' else B.box(d0, d1, p0, p1, q0, q1, m)
    lo, hi = w0-.04, w1+.04
    P(a0, a0+g, lo, hi, f, f+h, 'Door_frame', b); P(a1-g, a1, lo, hi, f, f+h, 'Door_frame', b); P(a0+g, a1-g, lo, hi, f+h-g, f+h, 'Door_frame', b); b.done(name+'_frame', c)
    for hz, L in ([(a0+g, a1-a0-2*g)] if hinge == 'a' else [(a1-g, -(a1-a0-2*g))] if hinge == 'b' else [(a0+g, (a1-a0)/2-g-.01), (a1-g, -(a1-a0)/2+g+.01)]):
        b = Batch(); d = (w1 if swing > 0 else w0); t0, t1 = d-swing*.15, d; s = 1 if L > 0 else -1
        P(hz, hz+L, t0, t1, f+.03, f+h-g-.02, 'Door_wood', b)
        k = abs(L)
        for q0, q1 in ((.5, 2.7), (3.3, h-.7)):
            for e, e2 in ((t0-swing*.04, t0), (t1, t1+swing*.04)): P(hz+s*.35, hz+s*(k-.35), e, e2, f+q0, f+q1, 'Door_frame', b)
        for e, e2 in ((t0-swing*.14, t0), (t1, t1+swing*.14)): P(hz+s*(k-.25), hz+s*(k-.12), e, e2, f+2.75, f+3.3, 'Steel', b)
        org = (hz, d, f) if axis == 'x' else (d, hz, f)
        ob = b.done(name+'_leaf', c, origin=org)
        sg = s*swing if axis == 'x' else -s*swing
        ob.rotation_euler[2] = math.radians(deg)*sg
for c, n, f in ((L0, 'GF', GF), (L1, 'FF', FF)):
    door(n+'_D_drawing', c, 'x', 8.4, 11.9, f, 12.25, 13, 'b', 1); door(n+'_D_bed1', c, 'x', 20.5, 24, f, 17, 17.75, 'b', 1)
    door(n+'_D_bed2', c, 'y', 11.3, 14.8, f, 24.5, 25.25, 'a', 1); door(n+'_D_bath_side', c, 'x', 33.9, 36.4, f, 10.5, 10.875, 'b', -1)
    door(n+'_D_main', c, 'y', 7.8, 11.8, f, 12.25, 13, 'double', 1, 70 if f else 25, 8)
    door(n+'_D_bath_left', c, 'x', 1, 3.5, f, 24.375, 24.75, 'a', 1); door(n+'_D_bath_back', c, 'y', 26.25, 28.75, f, 29.375, 29.75, 'b', 1)
door('GF_D_kitchen', L0, 'y', 7.2, 10.2, GF, 24.5, 25.25, 'b', 1)
door('FF_D_kitchen1', L1, 'x', 17.6, 20.6, FF, 6.375, 6.75, 'b', -1); door('FF_D_kitchen2', L1, 'x', 21.45, 24.45, FF, 6.375, 6.75, 'a', -1)
if MUMTY_DOOR_EAST: door('RF_D_mumty', L2, 'y', 8.4, 11.4, SF, 12.25, 13, 'b', 1, 0)
else: door('RF_D_mumty', L2, 'x', 8.4, 11.9, SF, 12.25, 13, 'b', -1, 60)

# ---------------------------------------------------------------- stair: 3 winders, 6 treads, 3 winders, 4 treads = 17 risers
def stair(name, c, z0, z1):
    k = 3.5*math.tan(math.radians(30)); P, Q = (4.25, 8.75), (4.25, 4.25); n = 17; r = (z1-z0)/n
    tr = [([P, (4.25, 12.25), (4.25-k, 12.25)], [1, 0, 2]), ([P, (4.25-k, 12.25), (.75, 12.25), (.75, 8.75+k)], [1, 0, 1, 2]), ([P, (.75, 8.75+k), (.75, 8.75)], [1, 0, 2])]
    for i in range(6): y = 8.75-.75*i; tr.append(([(4.25, y), (.75, y), (.75, y-.75), (4.25, y-.75)], [0, 0, 2, 2]))
    tr += [([Q, (.75, 4.25), (.75, 4.25-k)], [1, 0, 2]), ([Q, (.75, 4.25-k), (.75, .75), (4.25-k, .75)], [1, 0, 1, 2]), ([Q, (4.25-k, .75), (4.25, .75)], [1, 0, 2])]
    for i in range(4): x = 4.25+.75*i; tr.append(([(x, 4.25), (x, .75), (x+.75, .75), (x+.75, 4.25)], [0, 0, 2, 2]))
    b = Batch()
    for i, (poly, e) in enumerate(tr):
        top = z0+r*(i+1)
        b.prism(poly, [max(z0, top-.45-r+r*q/2) for q in e], top, 'Stair_marble')
        COLL['treads'].append([[list(p) for p in poly], top-.45-r, top])
    b.done(name, c)
    b = Batch(); up = Vector((0, 0, 2.8))       # inner handrail
    pts = [Vector((4.15, 8.75-.75*i-.35, z0+r*(4+i))) for i in range(6)] + [Vector((4.25+.75*i+.35, 4.15, z0+r*(13+i))) for i in range(4)]
    for p in pts: b.cyl(p, p+up, .045, 'Steel')
    for s in (pts[:6], pts[6:]):
        for h in (1, .66, .33): b.cyl(s[0]+up*h, s[-1]+up*h, .06 if h == 1 else .03, 'Steel')
    b.cyl(pts[5]+up, pts[6]+up, .06, 'Steel')
    b.done(name+'_handrail', c)
stair('GF_Stair', L0, PORCH, FF); stair('FF_Stair', L1, FF, SF)
b = Batch(); rail(b, (4.35, 8.7), (4.35, 4.35), SF, 3); rail(b, (4.35, 4.35), (7.2, 4.35), SF, 3); b.done('RF_Stairwell_railing', L2)

# ---------------------------------------------------------------- slate cladding (real stones)
def slate(b, put, L, z0, z1):
    z = z0
    while z < z1-.02:
        h = min(R.uniform(.17, .27), z1-z); h = z1-z if z1-z-h < .1 else h; a = 0
        while a < L-.01:
            w = min(R.uniform(.45, 1.25), L-a); w = L-a if L-a-w < .25 else w
            m = 'Slate_ochre' if R.random() < .17 else R.choice(['Slate_a', 'Slate_a', 'Slate_b', 'Slate_c'])
            put(b, a+.006, a+w-.006, R.uniform(.07, .2), z+.006, z+h-.006, m); a += w
        z += h
front = lambda x: lambda b, a0, a1, d, q0, q1, m: b.box(x+a0, x+a1, -d, .02, q0, q1, m)
side = lambda b, a0, a1, d, q0, q1, m: b.box(37.48, 37.5+d, a0, a1, q0, q1, m)
NZ0, NZ1, NX, NY = 3.125, 3.125+16.54, 37.5-3.58, 2.75
for nm, c, a, z in (('GF_Corner_slate', L0, NZ0+.25, C0), ('FF_Corner_slate', L1, C0, NZ1-.25)):
    b = Batch(); slate(b, front(NX+.25), 3.33, a, z); slate(b, side, NY-.25, a, z); b.done(nm, c)
for nm, c, a, z in (('GF_Corner_frame', L0, NZ0, C0), ('FF_Corner_frame', L1, C0, NZ1)):
    b = Batch(); w = 'White_trim'; b.box(NX, NX+.25, -.36, 0, a, z, w).box(37.5, 37.86, NY-.25, NY, a, z, w)
    e = (a, a+.25) if c == L0 else (z-.25, z)
    b.box(NX+.25, 37.86, -.36, 0, *e, w).box(37.5, 37.86, 0, NY-.25, *e, w); b.done(nm, c)
b = Batch(); slate(b, front(3.375), 6.25, FF+8.375, SF); b.done('FF_Tower_slate', L1)
b = Batch(); slate(b, front(3.375), 6.25, SF, SF+.825); b.done('RF_Tower_slate', L2)

# ---------------------------------------------------------------- furniture (positions from the plan where drawn; sofas, TV, fixtures are staging)
def bed(c, n, x, y, f, w=5.2, L=6.4, fab='Fabric_blue'):
    b = Batch(); b.box(x, x+w, y-L, y, f+.3, f+1, 'Furn_wood').box(x-.1, x+w+.1, y-.25, y, f+.1, f+3.6, 'Furn_wood').done(n+'_bed_base', c, .03)
    b = Batch(); b.box(x+.1, x+w-.1, y-L+.1, y-.27, f+1, f+1.75, 'Linen').box(x+.02, x+w-.02, y-L+.03, y-2.6, f+1.05, f+1.85, fab)
    for i in (0, 1): b.box(x+.35+i*(w/2-.05), x+w/2-.2+i*(w/2-.05), y-1.75, y-.45, f+1.76, f+2.2, 'Linen')
    b.done(n+'_bedding', c, .12)
    b = Batch()
    for sx in (x-1.75, x+w+.25): b.box(sx, sx+1.5, y-1.5, y, f, f+1.6, 'Furn_wood').cyl((sx+.75, y-.75, f+1.6), (sx+.75, y-.75, f+2.2), .08, 'Steel').cyl((sx+.75, y-.75, f+2.2), (sx+.75, y-.75, f+2.95), .38, 'Linen', 20)
    b.done(n+'_side_tables', c)
def sofa(c, n, x0, x1, y0, y1, f, back, fab):
    b = Batch(); b.box(x0, x1, y0, y1, f+.25, f+1.35, fab); t = .6
    B = {'w': (x0, x0+t, y0, y1), 'e': (x1-t, x1, y0, y1), 'n': (x0, x1, y1-t, y1), 's': (x0, x1, y0, y0+t)}
    b.box(*B[back], f+.25, f+2.7, fab)
    for s in ('ns' if back in 'we' else 'we'): q = list(B[s]); b.box(*q, f+.25, f+1.95, fab)
    b.done(n, c, .1)
def wardrobe(b, x0, x1, y0, y1, f, along):
    b.box(x0, x1, y0, y1, f, f+7, 'Cabinet'); L = (y1-y0) if along == 'y' else (x1-x0); k = max(2, round(L/1.6))
    for i in range(1, k):
        if along == 'y': y = y0+L*i/k; b.box(x1, x1+.03, y-.03, y+.03, f+.2, f+6.8, 'Furn_wood')
        else: x = x0+L*i/k; b.box(x-.03, x+.03, y1, y1+.03, f+.2, f+6.8, 'Furn_wood')
def bath(b, tx, ty, d, bx, by, f):
    """toilet at (tx,ty) facing d; basin centred at bx,by"""
    dx, dy = d; b.box(tx-.35-abs(dy)*.35, tx+.35+abs(dy)*.35, ty-.35-abs(dx)*.35, ty+.35+abs(dx)*.35, f+.9, f+2.6, 'Ceramic')
    cx, cy = tx+dx*1.1, ty+dy*1.1; b.cyl((cx, cy, f), (cx, cy, f+1.1), .45, 'Ceramic', 20).cyl((cx, cy, f+1.1), (cx, cy, f+1.3), .68, 'Ceramic', 24)
    b.box(bx-.8, bx+.8, by-.75, by+.75, f, f+2.5, 'Cabinet').box(bx-.85, bx+.85, by-.8, by+.8, f+2.5, f+2.7, 'Ceramic').cyl((bx, by, f+2.7), (bx, by, f+3.05), .5, 'Ceramic', 24)
for c, n, f in ((L0, 'GF', GF), (L1, 'FF', FF)):
    bed(c, n+'_bed1', 15, 29.2, f, fab='Fabric_blue' if not f else 'Fabric_rust'); bed(c, n+'_bed2', 29.6, 23.8, f, w=5, fab='Fabric_grey')
    b = Batch(); wardrobe(b, 25.27, 27, 18.4, 23.85, f, 'y'); wardrobe(b, 25.3, 29.35, 24.27, 25.9, f, 'x'); b.done(n+'_wardrobes', c)
    b = Batch(); bath(b, 5, 28.8, (0, -1), 1.75, 28.3, f); bath(b, 35.9, 27.0, (-1, 0), 33.6, 25.1, f); bath(b, 36.3, 6.4, (-1, 0), 33.2, 4.4, f); b.done(n+'_bath_fixtures', c, .04)
    b = Batch(); b.box(3.2, 9.6, 13.8, 19.8, f+.005, f+.05, 'Rug').done(n+'_drawing_rug', c)
    sofa(c, n+'_drawing_sofa', .9, 3.7, 13.4, 20, f, 'w', 'Fabric_grey'); sofa(c, n+'_drawing_sofa2', 8, 11.4, 21.4, 24.2, f, 'n', 'Fabric_grey')
    Batch().box(5, 7.4, 15.2, 18.4, f+1.2, f+1.35, 'Furn_wood').box(5.2, 5.4, 15.4, 15.6, f+.05, f+1.2, 'Furn_wood').box(7, 7.2, 15.4, 15.6, f+.05, f+1.2, 'Furn_wood').box(5.2, 5.4, 18, 18.2, f+.05, f+1.2, 'Furn_wood').box(7, 7.2, 18, 18.2, f+.05, f+1.2, 'Furn_wood').done(n+'_drawing_table', c, .02)
    y0, y1 = (2.2, 6.9) if not f else (11.9, 16.6)
    if not f:
        sofa(c, n+'_lounge_sofa', 13.15, 15.9, 1.2, 7.3, f, 'w', 'Fabric_rust')
        b = Batch(); b.box(23.1, 24.45, 1.6, 6.9, f+.3, f+1.6, 'Furn_wood').box(24.38, 24.46, 2, 6.5, f+2.6, f+5.1, 'Screen').done(n+'_tv', c)
        Batch().box(16.4, 21.6, 1.4, 7.1, f+.005, f+.05, 'Rug_green').done(n+'_lounge_rug', c)
        Batch().box(17.6, 19.6, 3, 5.6, f+1.15, f+1.3, 'Furn_wood').cyl((18.6, 4.3, f+.05), (18.6, 4.3, f+1.15), .35, 'Furn_wood', 16).done(n+'_lounge_table', c)
    else:
        sofa(c, n+'_lounge_sofa', 13.2, 19.6, 14.1, 16.9, f, 'n', 'Fabric_rust')
        Batch().box(14.2, 18.6, 9.4, 13.4, f+.005, f+.05, 'Rug_green').box(15.3, 17.6, 10.6, 12.4, f+1.15, f+1.3, 'Furn_wood').cyl((16.45, 11.5, f+.05), (16.45, 11.5, f+1.15), .35, 'Furn_wood', 16).done(n+'_lounge_table', c)
        Batch().box(13.05, 17.2, 6.8, 8, f+.3, f+1.6, 'Furn_wood').box(13.4, 17, 6.77, 6.85, f+2.5, f+4.7, 'Screen').done(n+'_tv', c)
def kitchen(c, n, runs, f, hob, sink):
    b = Batch()
    for r in runs: b.box(*r, f, f+2.75, 'Cabinet').box(r[0]-.0, r[1]+.0, r[2], r[3], f+2.75, f+2.92, 'Counter')
    x, y = hob; b.box(x-1, x+1, y-.7, y+.7, f+2.92, f+2.97, 'Screen')
    for i in (-.5, .5): b.cyl((x+i, y, f+2.97), (x+i, y, f+3.05), .28, 'Steel', 16)
    x, y = sink; b.box(x-.75, x+.75, y-.55, y+.55, f+2.92, f+2.95, 'Steel').cyl((x, y-.6, f+2.95), (x, y-.6, f+3.9), .06, 'Steel').done(n, c)
kitchen(L0, 'GF_kitchen', [(29.9, 31.85, 2.8, 10.45), (25.27, 31.85, .77, 2.8)], GF, (30.9, 7), (28.6, 1.7))
kitchen(L1, 'FF_kitchen1', [(13.02, 20.98, .77, 2.8)], FF, (14.6, 1.8), (18.4, 1.7)); kitchen(L1, 'FF_kitchen2', [(21.4, 31.85, .77, 2.8)], FF, (23.4, 1.8), (28.4, 1.7))
Batch().box(26.6, 28.5, 7.4, 10, FF+.005, FF+.05, 'Rug_green').box(29.2, 31.1, 7.4, 10, FF+.005, FF+.05, 'Rug').done('FF_prayer_mats', L1)

# ---------------------------------------------------------------- site
b = Batch()
b.box(-500, 540, -400, -3.2, ROAD-.3, ROAD, 'Asphalt').done('Site_road', ENV)
Batch().box(-500, 540, -3.2, 900, ROAD-.35, ROAD-.02, 'Earth').done('Site_ground', ENV)
b = Batch(); b.box(12.6, 41, -3.2, 0, ROAD-.1, ROAD+.5, 'Kerb').box(37.5, 41, 0, 32, ROAD-.1, ROAD+.5, 'Kerb').done('Site_footpath', ENV, .03)
Batch().prism([(.2, -4.2), (12.6, -4.2), (12.6, 0), (.2, 0)], ROAD-.1, [ROAD+.02, ROAD+.02, PORCH, PORCH], 'Kerb').done('Site_porch_ramp', ENV)
Batch().box(-45, -.05, .8, 1.5, ROAD, 6.5, 'Block_wall').box(-45, -.05, .7, 1.6, 6.5, 6.75, 'Kerb').done('Site_neighbour_wall', ENV)
def tree(n, x, y, h, r, leaves):
    b = Batch(); b.cyl((x, y, ROAD), (x+.3, y, h*.55), .38, 'Bark', 12)
    for i in range(6): a = i*1.05; b.cyl((x+.2, y, h*.42), (x+math.cos(a)*r*.6, y+math.sin(a)*r*.6, h*.72), .14, 'Bark', 8)
    b.done(n+'_trunk', ENV)
    blobs = [(x+R.uniform(-.6, .6)*r, y+R.uniform(-.6, .6)*r, h*.72+R.uniform(-.45, .6)*r, r*R.uniform(.4, .62)) for _ in range(13)]
    V, F, M = [], [], []
    for i in range(leaves):
        cx, cy, cz, br = R.choice(blobs); d = Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))).normalized()*br*R.uniform(.72, 1.05)
        p = Vector((cx, cy, cz))+d; u = Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))).normalized(); w = u.orthogonal().normalized(); s = R.uniform(.24, .46); k = len(V)
        V += [tuple(p-u*s), tuple(p+w*s*.5), tuple(p+u*s), tuple(p-w*s*.5)]; F.append((k, k+1, k+2, k+3)); M.append(R.choice(['Leaf', 'Leaf', 'Leaf_dark']))
    link(n+'_leaves', V, F, M, ENV)
tree('Site_tree', -9, 6, 23, 7.5, 9000)
b = Batch(); b.box(-46, -20, 14, 48, ROAD, 17, 'Block_wall').box(-46.5, -19.5, 13.5, 48.5, 17, 17.8, 'Kerb').done('Site_neighbour_house', ENV)

# ---------------------------------------------------------------- lights
lamps = Batch(), Batch(), Batch()
def down(k, x, y, z, w=55, tilt=0):
    lamps[k].cyl((x, y, z-.05), (x, y, z), .2, 'Lamp', 16)
    l = bpy.data.lights.new('Down', 'SPOT'); l.energy = w; l.color = (1, .74, .42); l.spot_size = 2.1; l.spot_blend = .8; l.shadow_soft_size = .05
    ob = bpy.data.objects.new('Downlight', l); ob.location = Vector((x, y, z-.12))*FT; ob.rotation_euler[0] = tilt; col(LIGHTS).objects.link(ob)
for x in (2.6, 6.5, 10.4): down(2, x, -.38, C2-.04, 40)
for y in (1, 5, 9, 12.8): down(2, 13.75, y, C2-.04, 40)
for x in (18.6, 23.4, 28.2): down(1, x, -1.1, OP)
for x in (2.5, 8, 13.5+3.2, 21, 25.3, 29.8): down(1, x, -1, B0)
for y in (13.5, 18, 22.5): down(1, 38.6, y, OP); down(1, 38.6, y, B0)
for p in ((35.7, -.27), (37.77, 1.3)): down(1, *p, NZ1-.27, 14)
down(1, 8, 6, C0, 70)
for k, (c, n) in enumerate(((L0, 'GF'), (L1, 'FF'), (L2, 'RF'))):
    if lamps[k].v: lamps[k].done(n+'_Downlight_discs', c)
def room(x, y, z, w, s=3):
    l = bpy.data.lights.new('Room', 'AREA'); l.energy = w; l.size = s*FT; l.color = (1, .8, .55)
    ob = bpy.data.objects.new('Room_light', l); ob.location = Vector((x, y, z-.15))*FT; col(LIGHTS).objects.link(ob)
for zc in (C0, C1):
    for x, y in ((6.5, 18.5), (18.7, 23.5), (31, 17), (34.5, 7), (4, 27), (33, 26.8), (18.7, 11)): room(x, y, zc, 45)
room(18.7, 4, C0, 60); room(28.5, 8.6, C1, 35, 1.5); room(28.5, 5, C0, 60); room(17, 3.6, C1, 55); room(26.5, 3.6, C1, 55); room(8.5, 7, C1, 60); room(8, 8, C2, 60)

sun = bpy.data.lights.new('Sun', 'SUN'); sun.angle = math.radians(1.2); so = bpy.data.objects.new('Sun', sun); col(LIGHTS).objects.link(so)
so.rotation_euler = Vector((-.62, .85, -.8)).to_track_quat('-Z', 'Y').to_euler()

# ---------------------------------------------------------------- cameras
def cam(name, pos, target, lens, shift=0, level=False):
    c = bpy.data.cameras.new(name); c.lens = lens; c.shift_y = shift; ob = bpy.data.objects.new(name, c); scene.collection.objects.link(ob)
    p, t = Vector(pos)*FT, Vector(target)*FT
    if level: t.z = p.z
    ob.location = p; ob.rotation_euler = (t-p).to_track_quat('-Z', 'Y').to_euler(); return ob
hero = cam('Cam_hero', (46, -47, 4.5), (17, 6, 0), 28, .17, True)
cam('Cam_back', (72, 78, 46), (18, 14, 11), 38)
cam('Cam_front', (18.5, -66, 5), (18.5, 0, 0), 30, .18, True)
cam('Cam_aerial', (62, -44, 52), (18, 12, 13), 29)
cam('Cam_plan', (18.75, 5, 78), (18.75, 14.2, 0), 29)
rig = bpy.data.objects.new('Orbit_rig', None); rig.location = Vector((18.75, 13, 0))*FT; scene.collection.objects.link(rig)     # 12 s orbit, ready to render
oc = cam('Cam_orbit', (18.75, -52, 24), (18.75, 13, 13), 28); mw = oc.location-rig.location; oc.parent = rig; oc.location = mw
scene.frame_end = 360; scene.render.fps = 30
for f, a in ((1, -25), (361, 335)):
    rig.rotation_euler[2] = math.radians(a); rig.keyframe_insert('rotation_euler', index=2, frame=f)
try:
    fc = rig.animation_data.action.layers[0].strips[0].channelbags[0].fcurves
    for k in fc[0].keyframe_points: k.interpolation = 'LINEAR'
except Exception as e: print('orbit easing left as default', e)
scene.camera = hero

w = bpy.data.worlds.new('Sky'); scene.world = w; w.use_nodes = True
sky = w.node_tree.nodes.new('ShaderNodeTexSky'); sky.sun_disc = False; sky.sun_elevation = math.radians(38); sky.sun_rotation = math.radians(144)
w.node_tree.links.new(sky.outputs[0], w.node_tree.nodes['Background'].inputs[0])
scene.render.engine = 'CYCLES'; scene.view_settings.view_transform = 'AgX'
scene.render.resolution_x, scene.render.resolution_y = 1920, 1080
hero.data.clip_end = 2000
for c_ in bpy.data.cameras: c_.clip_end = 2000
scene.cycles.use_denoising = True; scene.cycles.samples = 128

w.node_tree.nodes['Background'].inputs[1].default_value = .12; sun.energy = 3.2; sun.color = (1, .93, .82)

if __name__ == '__main__':
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'house.blend'), compress=True)
    # GLB: one empty per floor so floors can be moved or hidden as a unit
    for n in (L0, L1, L2, ENV):
        e = bpy.data.objects.new(n, None); scene.collection.objects.link(e)
        for ob in col(n).objects: ob.parent = e
    bpy.ops.object.select_all(action='DESELECT')
    for n in (L0, L1, L2, ENV):
        bpy.data.objects[n].select_set(True)
        for ob in col(n).objects: ob.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'house.glb'), use_selection=True, export_apply=True, export_animations=False, export_cameras=False, export_lights=False)
    json.dump(COLL, open(os.path.join(OUT, 'collide.json'), 'w'), separators=(',', ':'))
    print('polys', sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'), 'objects', len(bpy.data.objects))
