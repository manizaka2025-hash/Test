"""Step 2: UV atlases.  python 2_uv.py out_dir"""
import bpy, bmesh, sys, time, math, numpy as np
d = sys.argv[1]; t0 = time.time(); bpy.ops.wm.open_mainfile(filepath=d+'/web.blend'); sc = bpy.context.scene
def sel(o):
    bpy.ops.object.select_all(action='DESELECT'); o.hide_set(False); o.select_set(True); bpy.context.view_layer.objects.active = o
# floors: keep top faces only, one planar chart per 3 m strip-free rectangle
o = bpy.data.objects['WEB_floor']; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z < .5], context='FACES'); bm.to_mesh(o.data); bm.free(); me = o.data
P = np.empty(len(me.vertices)*3, 'f'); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3); lv = np.empty(len(me.loops), 'i'); me.loops.foreach_get('vertex_index', lv)
mi = np.empty(len(me.polygons), 'i'); me.polygons.foreach_get('material_index', mi); ls = np.empty(len(me.polygons), 'i'); me.polygons.foreach_get('loop_start', ls); lt = np.empty(len(me.polygons), 'i'); me.polygons.foreach_get('loop_total', lt)
key = np.repeat(mi*1000+np.round(P[lv[ls]][:, 2]*5).astype(int), lt); L = P[lv]; rects = []
for k in np.unique(key):
    m = key == k; lo, hi = L[m].min(0), L[m].max(0); print('floor chart', me.materials[k//1000].name if k >= 0 else k, lo.round(1), hi.round(1)); rects.append((k, m, lo, hi))
def pack(W):
    x = y = h = 0; pos = []
    for k, m, lo, hi in sorted(rects, key=lambda r: -(r[3]-r[2])[1]):
        w, l = (hi-lo)[:2]+.3
        if x+w > W: x = 0; y += h; h = 0
        if w > W: return None
        pos.append((x, y, m, lo)); x += w; h = max(h, l)
    return pos if y+h <= W else None
W = 20
while not (pos := pack(W)): W += .5
uv = np.zeros((len(me.loops), 2), 'f')
for x, y, m, lo in pos: uv[m] = (L[m][:, :2]-lo[:2]+(x+.15, y+.15))/W
for u in list(me.uv_layers): me.uv_layers.remove(u)
me.uv_layers.new(name='bake').data.foreach_set('uv', uv.ravel()); print('floor atlas', W, 'm')
from mathutils.bvhtree import BVHTree
from mathutils import Vector
VV, FF, off = [], [], 0
for g in ('floor', 'inside', 'outside', 'far'):
    me = bpy.data.objects['WEB_'+g].data; P = np.empty(len(me.vertices)*3, 'f'); me.vertices.foreach_get('co', P); me.calc_loop_triangles(); T = np.empty(len(me.loop_triangles)*3, 'i'); me.loop_triangles.foreach_get('vertices', T); VV.append(P.reshape(-1, 3)); FF.append(T.reshape(-1, 3)+off); off += len(P)//3
bvh = BVHTree.FromPolygons(np.concatenate(VV).tolist(), np.concatenate(FF).tolist()); rg = np.random.default_rng(1); print('bvh', round(time.time()-t0), flush=True)
D = rg.normal(size=(20, 3)); D /= np.linalg.norm(D, axis=1)[:, None]; D = [Vector(x) for x in D]
def hidden(f):
    n = f.normal; vs = [v.co for v in f.verts]; c = f.calc_center_median()
    for p in [c]+[c*.25+v*.75 for v in vs[:6]]:
        p = p+n*.003
        for d in D:
            d = d if d.dot(n) > 0 else -d; d = (d+n*.15).normalized(); h = bvh.ray_cast(p, d, .45)
            if h[0] is None: return False
    return True
for g, mg in (('inside', .0004), ('outside', .0003), ('far', .0008)):
    o = bpy.data.objects['WEB_'+g]
    bm = bmesh.new(); bm.from_mesh(o.data); bad = [f for f in bm.faces if f.calc_area() > .012 and hidden(f)]; print(g, 'hidden faces', len(bad), 'area', round(sum(f.calc_area() for f in bad))); bmesh.ops.delete(bm, geom=bad, context='FACES'); bm.to_mesh(o.data); bm.free()
    for u in list(o.data.uv_layers): o.data.uv_layers.remove(u)
    o.data.uv_layers.new(name='bake'); sel(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=mg, area_weight=0, correct_aspect=False, scale_to_bounds=False); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, rotate_method='CARDINAL', scale=True, margin_method='FRACTION', margin=mg, shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT')
    me = o.data; u = np.empty(len(me.loops)*2, 'f'); me.uv_layers['bake'].data.foreach_get('uv', u); u = u.reshape(-1, 2); me.calc_loop_triangles(); T = np.empty(len(me.loop_triangles)*3, 'i'); me.loop_triangles.foreach_get('loops', T); q = u[T.reshape(-1, 3)]; e = q[:, 1]-q[:, 0]; f = q[:, 2]-q[:, 0]; a = np.abs(e[:, 0]*f[:, 1]-e[:, 1]*f[:, 0]).sum()/2
    ar = np.empty(len(me.polygons)); me.polygons.foreach_get('area', ar); print(g, round(time.time()-t0), 's fill', round(float(a), 2), 'px/m at 4096:', round(4096*math.sqrt(a/ar.sum())), flush=True)
bpy.ops.wm.save_as_mainfile(filepath=d+'/web2.blend'); print('saved', round(time.time()-t0))
