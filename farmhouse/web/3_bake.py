"""Step 3: bake.  python 3_bake.py out_dir albedo|light group size spp"""
import bpy, sys, os, time, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))+'/../scripts'); import shots
d, kind, g, size, spp = sys.argv[1:6]; size, spp = int(size), int(spp); t0 = time.time()
bpy.ops.wm.open_mainfile(filepath=d+'/web2.blend'); sc = bpy.context.scene; shots.apply('01_pool_hero')
if g == 'lawn': o = bpy.data.objects['lawn_base']; o.name = 'WEB_lawn'
o = bpy.data.objects['WEB_'+g]; me = o.data; sc.cycles.use_adaptive_sampling = False; sc.cycles.samples = spp; sc.cycles.use_denoising = False; sc.cycles.sample_clamp_indirect = 4; sc.cycles.sample_clamp_direct = 0
for x in bpy.data.objects:
    if x.name.startswith('V_') or x.type == 'LIGHT': x.hide_render = False
if g == 'lawn':
    bpy.data.objects['lawn_grass'].hide_render = True
    import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z < .5], context='FACES'); bm.to_mesh(me); bm.free()
    while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
    P = np.empty(len(me.loops), 'i'); me.loops.foreach_get('vertex_index', P); V = np.empty(len(me.vertices)*3, 'f'); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3)[P]; json_lo = V.min(0); uv = (V[:, :2]-V[:, :2].min(0))/(V[:, 1].max()-V[:, 1].min()); me.uv_layers.new(name='bake').data.foreach_set('uv', uv.ravel().astype('f'))
for m in bpy.data.materials:
    if not m.node_tree: continue
    p = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if not p: continue
    if kind == 'light':
        for i in ('Metallic',):
            for l in list(p.inputs[i].links): m.node_tree.links.remove(l)
            p.inputs[i].default_value = 0
    elif m.name in [q.name for q in me.materials if q]:
        b = p.inputs['Base Color']; e = p.inputs['Emission Color']; p.inputs['Emission Strength'].default_value = 1
        for l in list(p.inputs['Emission Strength'].links): m.node_tree.links.remove(l)
        if b.links: m.node_tree.links.new(b.links[0].from_socket, e)
        else:
            for l in list(e.links): m.node_tree.links.remove(l)
            e.default_value = b.default_value
bpy.ops.object.select_all(action='DESELECT'); o.hide_set(False); o.hide_render = False; o.select_set(True); bpy.context.view_layer.objects.active = o
b = sc.render.bake; b.use_pass_direct = b.use_pass_indirect = True; b.use_pass_color = False; b.margin = 8; b.margin_type = 'EXTEND'; b.use_clear = True
kw = dict(type='EMIT') if kind == 'albedo' else dict(type='DIFFUSE')
if g == 'verts':
    a = me.color_attributes.new('bk', 'FLOAT_COLOR', 'POINT'); me.color_attributes.active_color = a; b.target = 'VERTEX_COLORS'; bpy.ops.object.bake(target='VERTEX_COLORS', **kw); A = np.empty(len(me.vertices)*4, 'f'); a.data.foreach_get('color', A); np.save(f'{d}/{g}_{kind}.npy', A.reshape(-1, 4)[:, :3].astype('f2'))
else:
    im = bpy.data.images.new('bk', size, size, alpha=False, float_buffer=True)
    for m in me.materials:
        n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = im; m.node_tree.nodes.active = n
        for q in m.node_tree.nodes: q.select = q == n
    me.uv_layers.active = me.uv_layers['bake']; bpy.ops.object.bake(**kw); A = np.empty(size*size*4, 'f'); im.pixels.foreach_get(A); np.save(f'{d}/{g}_{kind}.npy', A.reshape(size, size, 4)[:, :, :3].astype('f2'))
print('DONE', kind, g, round(time.time()-t0), 's', 'mean', A.reshape(-1, 4)[:, :3].mean(0), 'pct', np.percentile(A.reshape(-1, 4)[:, 1], [5, 50, 95, 99.9]), flush=True)
