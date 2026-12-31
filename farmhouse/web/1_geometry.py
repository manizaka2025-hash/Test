"""Interactive model, step 1: realise the scene, simplify, merge into bake groups.  python 1_geometry.py villa.blend out_dir"""
import bpy, sys, json, os, math, numpy as np, time
from mathutils import Matrix, Vector
src, out = sys.argv[1:3]; t0 = time.time(); log = lambda *a: print(f"[{time.time()-t0:5.1f}]", *a, flush=True)
bpy.ops.wm.open_mainfile(filepath=src); sc = bpy.context.scene
LEAF = lambda n: n.startswith('l_') or n in ('bark', 'bark_palm', 'orange_t')
GLASS = {'glass', 'glass_clear', 'glass_solid', 'water', 'sheer'}; GLOW = {'bulb', 'opal', 'flame', 'poollight', 'clock'}
scat = {o.name for o in bpy.data.objects if any(m.type == 'NODES' for m in o.modifiers)}
for n in scat: bpy.data.objects[n].hide_viewport = True   # tiles, ridges and planting are exported as instances in step 3
dg = bpy.context.evaluated_depsgraph_get(); log('depsgraph')
cache, items, veg, lights = {}, [], [], []
def mesh_of(ob):
    k = ob.original.name
    if k not in cache:
        me = bpy.data.meshes.new_from_object(ob, depsgraph=dg); me.name = "W_"+k; cache[k] = me
    return cache[k]
for i in dg.object_instances:
    ob = i.object; par = i.parent.original.name if i.is_instance and i.parent else None
    if par in scat or ob.original.name in scat: continue
    if ob.type == 'LIGHT': lights.append((ob.original.data, i.matrix_world.copy())); continue
    if ob.type not in ('MESH', 'CURVE'): continue
    n = ob.original.name
    if n in ('terrain', 'lawn_base'): continue
    me = mesh_of(ob)
    if len(me.polygons): items.append((n, i.matrix_world.copy(), me))
log('items', len(items), 'meshes', len(cache), 'lights', len(lights))
def stats(me):
    me.calc_loop_triangles(); a = np.empty(len(me.polygons)); me.polygons.foreach_get('area', a); return len(me.loop_triangles), a.sum()
# simplify dense soft/turned pieces once per source mesh
st = {}; dsc = bpy.data.scenes.new("dec"); todo = []
for k, me in cache.items():
    if not len(me.polygons): continue
    n, a = stats(me); st[k] = (n, a); mats = [m.name for m in me.materials if m]
    if not any(LEAF(m) for m in mats) and n > 44:
        tgt = 44 if k.startswith('box') else max(24, min(n, 640*a**.5+36, 2600)) if not k.startswith(('wall', 'plate', 'slabs', 'arch')) else n
        if tgt < n*.85: o = bpy.data.objects.new("dec", me); dsc.collection.objects.link(o); o.modifiers.new("d", 'DECIMATE').ratio = tgt/n; todo.append((k, o))
bpy.context.window.scene = dsc; dg2 = bpy.context.evaluated_depsgraph_get(); log('to simplify', len(todo))
for k, o in todo: cache[k] = bpy.data.meshes.new_from_object(o.evaluated_get(dg2)); st[k] = stats(cache[k])
bpy.context.window.scene = sc; bpy.data.scenes.remove(dsc); bpy.data.batch_remove([o for _, o in todo])
log('decimated')
bpy.data.batch_remove([o for o in sc.objects if o.name not in scat and o.type != 'CAMERA' and o.name not in ('terrain', 'lawn_base')]); log('cleared')
C = bpy.data.collections.new("Web"); sc.collection.children.link(C)
G = {k: [] for k in ('floor', 'inside', 'outside', 'far', 'verts')}; meta = {'veg': [], 'glass': [], 'glow': []}
OUTM = {'plaster', 'limestone', 'travertine', 'terracotta', 'mosaic', 'copper', 'iron', 'teak', 'teak_y', 'outdoor', 'shutter', 'gravel_base', 'beam_y', 'soil', 'plaster_warm', 'bronze', 'door'}
for n, m, me0 in items:
    me = cache[n]
    mats = [x.name for x in me.materials if x]; m0 = mats[0] if mats else ''
    if any(LEAF(x) for x in mats): o = bpy.data.objects.new("V_"+n, me); o.matrix_world = m; C.objects.link(o); meta['veg'].append((n, [list(r) for r in m])); continue
    o = bpy.data.objects.new("X_"+n, me); o.matrix_world = m; C.objects.link(o)
    if m0 in GLASS: o['g'] = 'glass'; o.name = 'GLASS_'+m0; continue
    if m0 in GLOW: o.name = 'GLOW_'+m0; continue
    t, a = st[n]; s = abs(m.determinant())**(1/3); a *= s*s; nv = len(me.vertices)
    if n.split('.')[0] == 'slabs': g = 'floor'
    elif a > .05 and a/nv > .0022: g = 'outside' if m0 in OUTM else 'inside'
    else: g = 'verts'
    c = m @ me.vertices[0].co
    if g != 'floor' and (abs(c.x) > 28 or c.y < -28 or c.y > 25): g = 'far'
    G[g].append(o)
for d, m in lights: o = bpy.data.objects.new("L_"+d.name, d); o.matrix_world = m; C.objects.link(o)
for n in scat: bpy.data.objects[n].hide_viewport = False
bpy.context.view_layer.update(); log('placed')
for n in scat: bpy.data.objects[n].hide_set(True)
for g, os_ in G.items():
    # real merged meshes, world space
    bpy.ops.object.select_all(action='DESELECT')
    for o in os_:
        o.data = o.data.copy() if o.data.users > 1 else o.data; o.select_set(True)
    bpy.context.view_layer.objects.active = os_[0]; bpy.ops.object.join(); j = bpy.context.view_layer.objects.active; j.name = "WEB_"+g; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    import bmesh; bm = bmesh.new(); bm.from_mesh(j.data)   # drop faces resting on the ground or a floor
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z < -.9 and (f.calc_center_median().z < .06 or 4.4 < f.calc_center_median().z < 4.66 and g == 'verts')], context='FACES'); bm.to_mesh(j.data); bm.free()
    n, a = stats(j.data); log(g, len(os_), 'tris', n, 'verts', len(j.data.vertices), 'area', round(a), 'mats', len(j.data.materials))
json.dump(meta, open(out+'/veg.json', 'w')); bpy.ops.outliner.orphans_purge(do_recursive=True) if False else None
bpy.ops.wm.save_as_mainfile(filepath=out+'/web.blend', compress=False); log('saved')
