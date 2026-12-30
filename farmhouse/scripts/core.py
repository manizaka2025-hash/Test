"""Modelling helpers: everything is real-world metres, built through bpy's data API."""
import bpy, bmesh, math, random, warnings
import numpy as np
from mathutils import Vector, Matrix, Euler
warnings.filterwarnings("ignore", category=DeprecationWarning)
R = random.Random(7)
NP = np.random.default_rng(7)
pi = math.pi
CUR = [None]            # collection receiving new objects
MATS = {}

def coll(name, link=True):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if link and c.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(c)
    return c

class into:
    """with into('Name'): new objects go in that scene collection."""
    def __init__(s, name, link=True): s.c = coll(name, link)
    def __enter__(s): s.p = CUR[0]; CUR[0] = s.c; return s.c
    def __exit__(s, *a): CUR[0] = s.p

def asset(name):
    """Unlinked collection used as an instanced prefab."""
    return into(name, link=False)

def place(name, x, y, z=0, rz=0, s=1.0):
    e = bpy.data.objects.new("i_" + name, None)
    e.instance_type = 'COLLECTION'; e.instance_collection = bpy.data.collections[name]
    e.empty_display_size = .2
    e.location = (x, y, z); e.rotation_euler = (0, 0, math.radians(rz))
    e.scale = (s, s, s) if not isinstance(s, tuple) else s
    CUR[0].objects.link(e); return e

def M(m): return MATS[m] if isinstance(m, str) else m

def obj(name, data, mat=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    o = bpy.data.objects.new(name, data)
    if mat is not None and data is not None: data.materials.clear(); data.materials.append(M(mat))
    o.location = loc; o.rotation_euler = rot
    CUR[0].objects.link(o); return o

def finish(me, angle=35):
    me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(angle)); me.update(); return me

def npmesh(name, V, F, attrs=None, smooth=True):
    V = np.asarray(V, np.float32); F = np.asarray(F, np.int32); k = F.shape[1]
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel())
    me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.ravel())
    me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, k, dtype=np.int32))
    me.update(calc_edges=True)
    for a, d in (attrs or {}).items():
        at = me.attributes.new(a, 'FLOAT', 'POINT'); at.data.foreach_set("value", np.asarray(d, np.float32))
    me.shade_smooth() if smooth else me.shade_flat()
    me.validate(); return me

def rz(v, a):
    c, s = math.cos(a), math.sin(a); return (v[0]*c - v[1]*s, v[0]*s + v[1]*c, v[2])

def box(x, y, z, sx, sy, sz, mat, bev=.004, rot=(0, 0, 0), seg=2, name="box"):
    """Centre x,y; z = bottom."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    b = min(bev, min(sx, sy, sz)*.45)
    if b > 0: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=b, segments=seg, profile=.6, affect='EDGES')
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); finish(me)
    return obj(name, me, mat, (x, y, z + sz/2), rot)

def rbox(x0, y0, z0, x1, y1, z1, mat, bev=.004, **k):
    return box((x0+x1)/2, (y0+y1)/2, z0, x1-x0, y1-y0, z1-z0, mat, bev, **k)

def lathe(prof, mat, loc=(0, 0, 0), n=48, rot=(0, 0, 0), name="lathe", angle=40, scale=(1, 1)):
    V, F = [], []; m = len(prof)
    for i in range(n):
        a = 2*pi*i/n
        for r, z in prof: V.append((max(r, 1e-5)*math.cos(a)*scale[0], max(r, 1e-5)*math.sin(a)*scale[1], z))
    for i in range(n):
        for j in range(m-1):
            a, b = i*m+j, ((i+1) % n)*m+j; F.append((a, b, b+1, a+1))
    me = npmesh(name, V, F); finish(me, angle); return obj(name, me, mat, loc, rot)

def cyl(x, y, z, r, h, mat, bev=.003, n=40, rot=(0, 0, 0), r2=None):
    r2 = r if r2 is None else r2; b = min(bev, r*.4, h*.4)
    return lathe([(0, 0), (r-b, 0), (r, b), (r2, h-b), (r2-b, h), (0, h)], mat, (x, y, z), n, rot, "cyl", 50)

def ball(x, y, z, r, mat, s=(1, 1, 1), n=32):
    p = [(r*math.sin(pi*i/20)*1, -r*math.cos(pi*i/20)*s[2]) for i in range(21)]
    return lathe(p, mat, (x, y, z), n, name="ball", angle=180, scale=(s[0], s[1]))

def tube(pts, r, mat, bez=False, cyc=False, taper=None, res=6, name="tube"):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'
    cu.bevel_depth = r; cu.bevel_resolution = res; cu.use_fill_caps = True; cu.resolution_u = 14
    if bez:
        sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts)-1)
        for i, (b, p) in enumerate(zip(sp.bezier_points, pts)):
            b.co = p; b.handle_left_type = b.handle_right_type = 'AUTO'
            if taper: b.radius = taper[i]
    else:
        sp = cu.splines.new('POLY'); sp.points.add(len(pts)-1)
        for i, (b, p) in enumerate(zip(sp.points, pts)):
            b.co = (*p, 1); 
            if taper: b.radius = taper[i]
    sp.use_cyclic_u = cyc; sp.use_smooth = True
    return obj(name, cu, mat)

def tubes(lines, r, mat, res=2, name="tubes"):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = res; cu.use_fill_caps = True
    for pts in lines:
        sp = cu.splines.new('POLY'); sp.points.add(len(pts)-1)
        for b, p in zip(sp.points, pts): b.co = (*p, 1)
    return obj(name, cu, mat)

def plate(outline, holes, thick, mat, mtx=None, bev=.006, name="plate", angle=30):
    """2D outline with holes, extruded; local XY is the drawing plane, Z the thickness (centred)."""
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'
    b = min(bev, thick*.4); cu.extrude = thick/2 - b; cu.bevel_depth = b; cu.bevel_resolution = 1; cu.offset = -b
    for poly in [outline] + list(holes):
        sp = cu.splines.new('POLY'); sp.points.add(len(poly)-1); sp.use_cyclic_u = True
        for q, p in zip(sp.points, poly): q.co = (p[0], p[1], 0, 1)
    t = bpy.data.objects.new("t", cu)
    me = bpy.data.meshes.new_from_object(t); bpy.data.objects.remove(t); bpy.data.curves.remove(cu)
    me.name = name
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.normal_update()
    flat = [i for i, e in enumerate(bm.edges) if len(e.link_faces) != 2 or (abs(e.link_faces[0].normal.z) > .999) != (abs(e.link_faces[1].normal.z) > .999)]
    bm.to_mesh(me); bm.free(); finish(me, angle)
    at = me.attributes.get("sharp_edge") or me.attributes.new("sharp_edge", 'BOOLEAN', 'EDGE')      # keep big faces truly flat
    for i in flat: at.data[i].value = True
    o = obj(name, me, mat)
    if mtx is not None: o.matrix_world = mtx
    return o

def wall_mtx(p0, p1):
    d = Vector((p1[0]-p0[0], p1[1]-p0[1], 0)); L = d.length; d /= L
    up = Vector((0, 0, 1)); n = d.cross(up)
    m = Matrix((d, up, n)).transposed().to_4x4(); m.translation = (p0[0], p0[1], 0); return m, L

def rect(x0, y0, x1, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]

def arch(c, w, sill, spring, n=28, rise=None):
    r = w/2; rise = r if rise is None else rise
    if rise <= 0: return rect(c-r, sill, c+r, spring)
    return [(c-r, sill), (c+r, sill)] + [(c+r*math.cos(pi*i/n), spring+rise*math.sin(pi*i/n)) for i in range(n+1)]

def archring(c, w0, w1, spring, n=28):
    a = [(c+w1/2*math.cos(pi*i/n), spring+w1/2*math.sin(pi*i/n)) for i in range(n+1)]
    return a+[(c+w0/2*math.cos(pi*i/n), spring+w0/2*math.sin(pi*i/n)) for i in range(n, -1, -1)]

def wall(p0, p1, z0, z1, t, mat, ops=(), off=0, bev=.008):
    """Wall whose centreline is p0->p1 (+off along normal). ops: (centre, w, sill, spring, rise|None)."""
    m, L = wall_mtx(p0, p1)
    if off: m.translation += m.to_3x3() @ Vector((0, 0, off))
    return plate(rect(.004, z0, L-.004, z1), [arch(o[0], o[1], o[2], o[3], rise=o[4] if len(o) > 4 else None) for o in ops], t, mat, m, bev, "wall")

def cushion(x, y, z, sx, sy, sz, mat, n=26, e=.32, puff=.12, rot=(0, 0, 0), noise=.006, seed=0, name="cushion"):
    """Soft upholstered block: subdivided superellipsoid with crown and wrinkle noise. z=bottom."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=2); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=n, use_grid_fill=True)
    r = min(sx, sy, sz)*e; h = Vector((sx/2, sy/2, sz/2)); rng = random.Random(seed*13+int(sx*100)+int(sy*77))
    ph = [rng.uniform(0, 6.3) for _ in range(6)]
    for v in bm.verts:
        p = Vector((v.co.x*h.x, v.co.y*h.y, v.co.z*h.z))
        q = Vector([max(-(h[i]-r), min(h[i]-r, p[i])) for i in range(3)])
        d = p-q; p = q + (d.normalized()*r if d.length > 1e-6 else d)
        u, w, k = v.co.x, v.co.y, v.co.z
        fu, fw, fk = 1-u*u, 1-w*w, 1-k*k
        p.z += puff*sz*(fu*fw)**.5*k; p.x += puff*sz*.5*(fw*fk)**.5*u; p.y += puff*sz*.5*(fu*fk)**.5*w
        nz = math.sin(p.x*23+ph[0]+3*math.sin(p.y*7+ph[1]))*math.sin(p.y*19+ph[2]+2*math.sin(p.x*9+ph[3]))
        p += v.co.normalized()*noise*nz; v.co = p
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.shade_smooth()
    return obj(name, me, mat, (x, y, z+sz/2), rot)

_scat = {}
def scatter_group(cname):
    """One node group per prefab collection."""
    if cname in _scat: return _scat[cname]
    g = bpy.data.node_groups.new("Scatter_"+cname, 'GeometryNodeTree')
    itf = g.interface
    itf.new_socket("Geometry", in_out='INPUT', socket_type='NodeSocketGeometry')
    itf.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N = g.nodes.new; i, o = N('NodeGroupInput'), N('NodeGroupOutput')
    ci = N('GeometryNodeCollectionInfo'); ci.transform_space = 'ORIGINAL'
    ci.inputs['Separate Children'].default_value = True; ci.inputs['Reset Children'].default_value = True
    ins = N('GeometryNodeInstanceOnPoints'); ins.inputs['Pick Instance'].default_value = True
    def attr(n, t):
        a = N('GeometryNodeInputNamedAttribute'); a.data_type = t; a.inputs['Name'].default_value = n; return a.outputs[0]
    L = g.links.new
    L(i.outputs[0], ins.inputs['Points']); ci.inputs['Collection'].default_value = bpy.data.collections[cname]; L(ci.outputs[0], ins.inputs['Instance'])
    L(attr("idx", 'INT'), ins.inputs['Instance Index']); L(attr("rot", 'FLOAT_VECTOR'), ins.inputs['Rotation'])
    L(attr("scl", 'FLOAT_VECTOR'), ins.inputs['Scale']); L(ins.outputs[0], o.inputs[0])
    _scat[cname] = g; return g

def scatter(cname, P, rot=None, scl=None, idx=None, name="scatter"):
    P = np.asarray(P, np.float32).reshape(-1, 3); n = len(P)
    if not n: return
    k = len(bpy.data.collections[cname].objects)
    rot = np.c_[np.zeros((n, 2)), NP.uniform(0, 2*pi, n)] if rot is None else np.asarray(rot)
    scl = np.ones(n) if scl is None else np.asarray(scl, float)*(np.ones(n) if np.ndim(scl) == 0 else 1)
    if scl.ndim == 1: scl = np.repeat(scl[:, None], 3, 1)
    idx = NP.integers(0, k, n) if idx is None else idx
    me = bpy.data.meshes.new(name); me.vertices.add(n); me.vertices.foreach_set("co", P.ravel())
    for a, t, d, f in (("rot", 'FLOAT_VECTOR', rot, "vector"), ("scl", 'FLOAT_VECTOR', scl, "vector"), ("idx", 'INT', idx, "value")):
        at = me.attributes.new(a, t, 'POINT'); at.data.foreach_set(f, np.asarray(d, np.int32 if t == 'INT' else np.float32).ravel())
    o = obj(name, me); md = o.modifiers.new("scatter", 'NODES'); md.node_group = scatter_group(cname)
    return o

def slabs(rects, w, h, mat, z, t=.03, gap=.007, bond=.5, bev=.004, name="slabs", tilt=.0012):
    """Individually laid slabs/planks (merged) with per-slab 'rnd' attribute, chamfered edges, micro lippage."""
    V, F, A = [], [], []
    for (x0, y0, x1, y1) in rects:
        j = 0; y = y0
        while y < y1-1e-4:
            ye = min(y+h, y1); x = x0 - (w*((j*bond) % 1) if bond != 'r' else w*R.random())
            while x < x1-1e-4:
                xe = min(x+w, x1); xs = max(x, x0)
                if xe-xs > .02 and ye-y > .02:
                    b = len(V); g = gap/2; rnd = R.random(); dz = [R.uniform(-tilt, tilt) for _ in range(4)]
                    q = [(xs+g, y+g), (xe-g, y+g), (xe-g, ye-g), (xs+g, ye-g)]
                    qi = [(xs+g+bev, y+g+bev), (xe-g-bev, y+g+bev), (xe-g-bev, ye-g-bev), (xs+g+bev, ye-g-bev)]
                    V += [(*p, z-t) for p in q] + [(*p, z-bev+d) for p, d in zip(q, dz)] + [(*p, z+d) for p, d in zip(qi, dz)]
                    A += [rnd]*12
                    for k in range(4):
                        l = (k+1) % 4; F += [(b+k, b+l, b+4+l, b+4+k), (b+4+k, b+4+l, b+8+l, b+8+k)]
                    F.append((b+8, b+9, b+10, b+11))
                x += w
            y += h; j += 1
    return obj(name, npmesh(name, V, F, {"rnd": A}, smooth=False), mat)

def light_area(x, y, z, sx, sy, power, color=(1, .78, .55), rot=(0, 0, 0), name="area", vis=False):
    l = bpy.data.lights.new(name, 'AREA'); l.shape = 'RECTANGLE'; l.size = sx; l.size_y = sy; l.energy = power; l.color = color
    o = obj(name, l, None, (x, y, z), rot); o.visible_camera = vis; return o

def light_pt(x, y, z, power, color=(1, .72, .45), r=.04, name="pt"):
    l = bpy.data.lights.new(name, 'POINT'); l.energy = power; l.color = color; l.shadow_soft_size = r
    o = obj(name, l, None, (x, y, z)); o.visible_camera = False; return o
def spot(x, y, z, power, tx, ty, tz, color=(1, .75, .5), ang=60, r=.03):
    l = bpy.data.lights.new("spot", 'SPOT'); l.energy = power; l.color = color; l.spot_size = math.radians(ang); l.spot_blend = .7; l.shadow_soft_size = r
    d = Vector((tx-x, ty-y, tz-z)); o = obj("spot", l, None, (x, y, z)); o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; return o
