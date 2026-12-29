"""Builds basin.blend + FBX/GLB/OBJ exports + preview renders.  pip install bpy; python build_basin.py [--no-export]"""
import bpy, bmesh, math, os, sys
from math import sin, cos, pi, tau
from mathutils import Vector
OUT = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.unit_settings.system = 'METRIC'; S.unit_settings.length_unit = 'MILLIMETERS'

def coll(n):
    c = bpy.data.collections.new(n); S.collection.children.link(c); return c
C_BASIN, C_TAP, C_WATER, C_SET = map(coll, ("Basin", "Tap", "Water", "Preview Set"))

def mat(name, color, rough, metal=0, **kw):
    m = bpy.data.materials.new(name)
    if not m.node_tree: m.use_nodes = True
    p = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value = (*color, 1)
    p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal
    for k, v in kw.items(): p.inputs[k.replace('_', ' ')].default_value = v
    m.diffuse_color = (*color, 1); return m
CERAMIC = mat("Ceramic", (.86, .85, .82), .12, Coat_Weight=.5)
CHROME = mat("Chrome", (.78, .79, .8), .1, 1)
WATER = mat("Water", (.75, .92, .95), .02, Transmission_Weight=1, IOR=1.33)
COUNTER = mat("Counter", (.075, .095, .085), .38)
WALL = mat("Backdrop", (.42, .47, .43), .8)

def make(name, verts, faces, c, m, uvs=None, sub=2, origin=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    o = Vector(origin)
    me.from_pydata([Vector(v) - o for v in verts], [], faces)
    if uvs:
        l = me.uv_layers.new(name="UVMap")
        for i, uv in enumerate(u for f in uvs for u in f): l.data[i].uv = uv
    me.materials.append(m); me.shade_smooth()
    ob = bpy.data.objects.new(name, me); ob.location = o; c.objects.link(ob)
    if sub:
        s = ob.modifiers.new("Subdivision", 'SUBSURF'); s.levels = sub; s.render_levels = sub + 1
    return ob

def ringfaces(rings, seg, closed):
    f, uv = [], []; n = rings if closed else rings - 1
    for r in range(n):
        for i in range(seg):
            j, q = (i + 1) % seg, (r + 1) % rings
            f.append((r*seg+i, r*seg+j, q*seg+j, q*seg+i))
            uv.append(((i/seg, r/n), ((i+1)/seg, r/n), ((i+1)/seg, (r+1)/n), (i/seg, (r+1)/n)))
    return f, uv

def lathe(name, prof, c, m, center=(0, 0, 0), seg=24, closed=False, **k):
    """prof = (radius, z) bottom->top on the outside; closed=False gets capped ends."""
    cx, cy, cz = center
    v = [(cx+r*cos(tau*i/seg), cy+r*sin(tau*i/seg), cz+z) for r, z in prof for i in range(seg)]
    f, uv = ringfaces(len(prof), seg, closed)
    if not closed:
        circ = [(.5+.5*cos(tau*i/seg), .5+.5*sin(tau*i/seg)) for i in range(seg)]
        top = (len(prof)-1)*seg
        f += [tuple(reversed(range(seg))), tuple(range(top, top+seg))]; uv += [circ[::-1], circ]
    return make(name, v, f, c, m, uv, origin=center, **k)

# ---------- basin: one closed quad shell (560 x 400 x 140 mm) ----------
sm = lambda a, b, x: (lambda t: t*t*(3-2*t))(min(1, max(0, (x-a)/(b-a))))
KEYS = {"Wider": "w", "Longer front": "l", "Taller": "h", "Squarer": "s"}
def place(ang, a, b, z, t=1, w=0, l=0, h=0, s=0):
    k = sm(.035, .2, a)                       # 0 at the drain, 1 at the walls
    n = 2 + (.3 + 3*s)*k
    r = t*(abs(cos(ang))**n + abs(sin(ang))**n)**(-1/n)
    x, y = r*cos(ang)*a*(1+.35*w*k), r*sin(ang)*b
    if y < 0: y *= 1+.35*l*k                  # grows forward only: tap stays clear
    return (x, y, z + .07*h*sm(.03, .14, z))
PROFILE = [(.023,.023,.001),(.023,.023,.016),(.025,.025,.019),(.032,.032,.020),(.07,.06,.0215),(.15,.105,.027),
 (.215,.15,.046),(.25,.174,.085),(.264,.185,.122),(.2675,.1875,.136),(.274,.194,.140),(.2805,.2005,.136),
 (.279,.199,.122),(.268,.19,.08),(.238,.164,.035),(.196,.134,.009),(.184,.124,.001),(.172,.114,0),(.05,.045,0),(.026,.026,0)]
SEG = 32
def basin_v(**k): return [place(tau*i/SEG, *p, **k) for p in PROFILE for i in range(SEG)]
f, uv = ringfaces(len(PROFILE), SEG, True)
f = [q[::-1] for q in f]; uv = [q[::-1] for q in uv]
basin = make("Basin", basin_v(), f, C_BASIN, CERAMIC, uv)

def add_keys(ob, fn):
    ob.shape_key_add(name="Basis")
    for n, a in KEYS.items():
        kb = ob.shape_key_add(name=n); kb.value = 0
        for d, co in zip(kb.data, fn(**{a: 1})): d.co = Vector(co) - ob.location
add_keys(basin, basin_v)

lathe("Drain Flange", [(.0225,.004),(.0225,.0195),(.031,.0205),(.0315,.0222),(.029,.0232),(.021,.0222),(.019,.0205),(.019,.004)],
      C_BASIN, CHROME, closed=True)
lathe("Drain Plug", [(.006,-.018),(.006,.0),(.0165,.001),(.018,.0025),(.0165,.0045),(.009,.0058),(.003,.006)],
      C_BASIN, CHROME, center=(0, 0, .0225))

# ---------- tap ----------
TY = .25
lathe("Tap Base", [(.027,0),(.028,.001),(.028,.006),(.026,.008),(.0195,.0085),(.019,.010),(.019,.108),(.018,.110),(.012,.1105)],
      C_TAP, CHROME, center=(0, TY, 0))
cu = bpy.data.curves.new("Tap Spout", 'CURVE'); cu.dimensions = '3D'
cu.bevel_depth = .0115; cu.bevel_resolution = 6; cu.resolution_u = 16; cu.use_fill_caps = True
sp = cu.splines.new('BEZIER'); R = .085; K = R*.5523; cy = TY-R
P = [((TY,.10),(TY,.05),(TY,.15)), ((TY,.25),(TY,.20),(TY,.25+K)), ((cy,.25+R),(cy+K,.25+R),(cy-K,.25+R)),
     ((cy-R,.25),(cy-R,.25+K),(cy-R,.246)), ((cy-R,.238),(cy-R,.242),(cy-R,.234))]
sp.bezier_points.add(len(P)-1)
for b, (co, hl, hr) in zip(sp.bezier_points, P):
    b.handle_left_type = b.handle_right_type = 'FREE'
    b.co, b.handle_left, b.handle_right = [(0, *q) for q in (co, hl, hr)]
cu.materials.append(CHROME); C_TAP.objects.link(bpy.data.objects.new("Tap Spout", cu))
lathe("Tap Aerator", [(.0095,.003),(.0095,0),(.012,-.0005),(.0135,.0005),(.0135,.013),(.0125,.0145),(.011,.0148)],
      C_TAP, CHROME, center=(0, cy-R, .230))
# lever: origin on the pivot axis; animate Rotation X
hub = lathe("Tap Handle", [(.013,0),(.0142,.0008),(.0142,.022),(.0132,.0235),(.006,.024)], C_TAP, CHROME, seg=16)
for v in hub.data.vertices: x, y, z = v.co; v.co = (z+.017, y, -x)
lever = lathe("Lever", [(.0045,.008),(.005,.010),(.0042,.075),(.0035,.0775),(.0015,.078)], C_TAP, CHROME, seg=16)
for v in lever.data.vertices: v.co.x += .031
bpy.context.view_layer.objects.active = hub
for o in (hub, lever): o.select_set(True)
bpy.ops.object.join(); hub.location = (0, TY, .075); hub.rotation_euler.x = math.radians(20)

# ---------- water: even quad grid, ready for Wave/Ocean/Displace ----------
N, WA, WB, WZ = 24, .257, .1795, .095
def water_v(**k):
    out = []
    for j in range(N+1):
        for i in range(N+1):
            x, y = 2*i/N-1, 2*j/N-1
            u, v = x*math.sqrt(1-y*y/2), y*math.sqrt(1-x*x/2)
            out.append(place(math.atan2(v, u), WA, WB, WZ, t=math.hypot(u, v), **k))
    return out
f = [(j*(N+1)+i, j*(N+1)+i+1, (j+1)*(N+1)+i+1, (j+1)*(N+1)+i) for j in range(N) for i in range(N)]
uv = [[((v % (N+1))/N, (v//(N+1))/N) for v in q] for q in f]
water = make("Water Surface", water_v(), f, C_WATER, WATER, uv, sub=1)
add_keys(water, water_v)
for n in KEYS:                                 # water follows the basin sliders (no Python drivers)
    d = water.data.shape_keys.key_blocks[n].driver_add("value").driver; d.type = 'SUM'
    var = d.variables.new(); var.targets[0].id_type = 'KEY'
    var.targets[0].id = basin.data.shape_keys; var.targets[0].data_path = f'key_blocks["{n}"].value'
C_WATER.hide_viewport = C_WATER.hide_render = True

# ---------- preview set ----------
def box(name, c, d, m, bev):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c); o = bpy.context.object
    o.name = name; o.scale = d; bpy.ops.object.transform_apply(location=False, rotation=False)
    o.users_collection[0].objects.unlink(o); C_SET.objects.link(o); o.data.materials.append(m)
    b = o.modifiers.new("Bevel", 'BEVEL'); b.width = bev; b.segments = 3
box("Counter", (0, .02, -.02), (3, .7, .04), COUNTER, .003)
box("Backdrop", (0, .42, .5), (4, .1, 3), WALL, .001)
def aim(o, t): o.rotation_euler = (Vector(t)-o.location).to_track_quat('-Z', 'Y').to_euler()
def light(n, loc, size, e, col=(1, 1, 1)):
    l = bpy.data.lights.new(n, 'AREA'); l.size = size; l.energy = e; l.color = col
    o = bpy.data.objects.new(n, l); o.location = loc; C_SET.objects.link(o); aim(o, (0, 0, .1))
light("Key", (-.9, -.5, 1.1), .6, 14, (1, .95, .88)); light("Fill", (1.3, -.9, .7), 1, 6, (.88, .94, 1))
light("Top", (.2, .1, 1.5), .5, 6)
cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera")); C_SET.objects.link(cam)
cam.data.lens = 60; cam.location = (.58, -.98, .95); aim(cam, (0, .04, .09)); S.camera = cam
w = bpy.data.worlds.new("World"); S.world = w
if not w.node_tree: w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (.5, .55, .6, 1)
w.node_tree.nodes['Background'].inputs[1].default_value = .35
S.render.engine = 'CYCLES'; S.cycles.samples = 48; S.cycles.use_denoising = True
S.render.resolution_x, S.render.resolution_y = 1200, 900
S.view_settings.view_transform = 'AgX'
bpy.ops.object.select_all(action='DESELECT'); basin.select_set(True)
bpy.context.view_layer.objects.active = basin
bpy.ops.wm.save_as_mainfile(filepath=f"{OUT}/basin.blend", compress=True)

# ---------- checks ----------
def check(ob):
    dg = bpy.context.evaluated_depsgraph_get(); m = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), depsgraph=dg)
    b = bmesh.new(); b.from_mesh(m); bpy.data.meshes.remove(m)
    dims = [max(v.co[i] for v in b.verts)-min(v.co[i] for v in b.verts) for i in range(3)]
    print("CHECK", ob.name, [round(d*1000) for d in dims], "faces", len(b.faces), "open", sum(not e.is_manifold for e in b.edges),
          "tris/ngons", sum(len(p.verts) != 4 for p in b.faces), "vol", round(b.calc_volume(signed=True)*1e6, 1)); b.free()
for o in list(C_BASIN.objects)+list(C_TAP.objects): check(o)

# ---------- previews ----------
kb = basin.data.shape_keys.key_blocks
def render(n): S.render.filepath = f"{OUT}/previews/{n}.png"; bpy.ops.render.render(write_still=True)
render("basin")
C_WATER.hide_viewport = C_WATER.hide_render = False
for n, v in (("Wider", .5), ("Longer front", .3), ("Taller", .3), ("Squarer", 1)): kb[n].value = v
render("basin_sliders_and_water")
for n in KEYS: kb[n].value = 0

if "--no-export" in sys.argv: sys.exit()

# ---------- exports: subdivision baked, sliders kept as morph targets ----------
def baked(o):
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    return bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)
new = []
for o in [*C_BASIN.objects, *C_TAP.objects, water]:
    n = bpy.data.objects.new(o.name + "_x", baked(o)); n.matrix_world = o.matrix_world.copy()
    S.collection.objects.link(n); new.append((o.name, n))
    if o in (basin, water):
        n.shape_key_add(name="Basis")
        for k in KEYS:
            kb[k].value = 1; m = baked(o); kb[k].value = 0
            t = n.shape_key_add(name=k); t.value = 0
            for d, v in zip(t.data, m.vertices): d.co = v.co
for name, n in new: bpy.data.objects[name].name += "_src"; n.name = name
bpy.ops.object.select_all(action='DESELECT')
for _, n in new: n.select_set(True)
bpy.context.view_layer.objects.active = new[0][1]
bpy.ops.export_scene.gltf(filepath=f"{OUT}/basin.glb", use_selection=True, export_morph=True, export_apply=False)
bpy.ops.export_scene.fbx(filepath=f"{OUT}/basin.fbx", use_selection=True, use_mesh_modifiers=False, apply_scale_options='FBX_SCALE_UNITS')
bpy.data.objects["Water Surface"].select_set(False)
bpy.ops.wm.obj_export(filepath=f"{OUT}/basin.obj", export_selected_objects=True)

# ---------- round trip ----------
for ext, op in (("glb", bpy.ops.import_scene.gltf), ("fbx", bpy.ops.import_scene.fbx), ("obj", bpy.ops.wm.obj_import)):
    bpy.ops.wm.read_factory_settings(use_empty=True); op(filepath=f"{OUT}/basin.{ext}")
    print("ROUNDTRIP", ext, [(o.name, [round(d*1000) for d in o.dimensions], len(o.data.shape_keys.key_blocks) if o.data.shape_keys else 0) for o in bpy.data.objects if o.type == 'MESH'])
bpy.ops.wm.open_mainfile(filepath=f"{OUT}/basin.blend")
print("BLEND", [(o.name, [m.type for m in o.modifiers]) for o in bpy.data.objects])
