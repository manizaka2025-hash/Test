"""Prepares the walk-through: cleans the shells, adds lightmap UVs, bakes Cycles light for day and evening, exports viewer files.
   python bake_tour.py [day:gf eve:pff ...]   (no arguments = everything)"""
import bpy, sys, os, base64
import numpy as np
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__)); V = os.path.join(here, 'viewer')
Q = {'gf': (1024, 110), 'ff': (1024, 110), 'rf': (1024, 110), 'pgf': (1024, 90), 'pff': (1024, 90), 'prf': (1024, 40)}     # lightmap size, samples (denoised afterwards)

def fill(a, m):
    """push-pull: spreads baked colour into the empty gaps so neither the denoiser nor mipmaps pull in black"""
    m = m.astype(np.float32)[..., None]; P = [(a*m, m)]
    while P[-1][0].shape[0] > 1:
        c, w = P[-1]; n = c.shape[0]//2; P.append(tuple(x.reshape(n, 2, n, 2, -1).sum((1, 3)) for x in (c, w)))
    out = P[-1][0]/np.maximum(P[-1][1], 1e-6)
    for c, w in reversed(P[:-1]): out = np.where(w > 0, c/np.maximum(w, 1e-6), out.repeat(2, 0).repeat(2, 1))
    return out.astype(np.float32)
def smooth(srgb8):
    """edge-preserving pass for the last fine grain on big flat walls (shadow edges and island borders stay sharp)"""
    import cv2
    x = np.ascontiguousarray(srgb8, np.float32)
    for r in (13, 13, 9): x = cv2.bilateralFilter(x, -1 if r < 0 else r, 20, r/2.5)
    return (x+.5).clip(0, 255).astype(np.uint8)
def denoise(a):
    """Intel Open Image Denoise from the library bundled with bpy"""
    import ctypes as C
    d = next(os.path.join(p, 'bpy', 'lib') for p in sys.path if os.path.exists(os.path.join(p, 'bpy', 'lib', 'libOpenImageDenoise.so.2'))); L = C.CDLL(os.path.join(d, 'libOpenImageDenoise.so.2')); vp, z = C.c_void_p, C.c_size_t
    L.oidnNewDevice.restype = L.oidnNewFilter.restype = vp; L.oidnNewFilter.argtypes = [vp, C.c_char_p]
    L.oidnSetSharedFilterImage.argtypes = [vp, C.c_char_p, vp, C.c_int, z, z, z, z, z]; L.oidnSetFilterBool.argtypes = [vp, C.c_char_p, C.c_bool]
    for f in ('oidnCommitDevice', 'oidnCommitFilter', 'oidnExecuteFilter'): getattr(L, f).argtypes = [vp]
    L.oidnGetDeviceError.argtypes = [vp, C.POINTER(C.c_char_p)]
    dev = L.oidnNewDevice(1); L.oidnCommitDevice(dev); f = L.oidnNewFilter(dev, b'RT'); L.oidnSetFilterBool(f, b'hdr', True)
    a = np.ascontiguousarray(a, np.float32); o = np.zeros_like(a); h, w = a.shape[:2]
    for n, x in ((b'color', a), (b'output', o)): L.oidnSetSharedFilterImage(f, n, x.ctypes.data, 3, w, h, 0, 0, 0)
    L.oidnCommitFilter(f); L.oidnExecuteFilter(f); e = C.c_char_p()
    if L.oidnGetDeviceError(dev, C.byref(e)): raise RuntimeError(e.value)
    return o
bpy.ops.wm.open_mainfile(filepath=os.path.join(here, 'house.blend')); s = bpy.context.scene; FT = .3048
FL = ['1_Ground_floor', '2_First_floor', '3_Roof_mumty']; ALL = FL+['4_Site']
live = lambda o: any(k in o.name for k in ('glass', 'slate', 'discs', 'railing', 'handrail', 'terrace_slide'))
def pick(obs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
pick([o for n in FL for o in bpy.data.collections[n].objects]); bpy.ops.object.convert(target='MESH')     # apply bevels

cut = bpy.data.materials.new('Wall_cut'); cut.use_nodes = True
cut.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.05, .06, .055, 1)
groups = {'gf': [bpy.data.objects['GF_Shell']], 'ff': [bpy.data.objects['FF_Shell']], 'rf': [bpy.data.objects['RF_Shell_parapet_mumty']]}
for (k, (o,)), top in zip(groups.items(), (11, 22.5, None)):
    me = o.data
    if top:                                          # wall tops hidden under the slab above: shown as dark cut lines when a floor is lifted off
        me.materials.append(cut); i = len(me.materials)-1
        for p in me.polygons:
            if p.normal.z > .9 and abs(p.center.z/FT-top) < .02: p.material_index = i
    pick([o]); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.dissolve_limited(angle_limit=.01, delimit={'MATERIAL', 'NORMAL'}); bpy.ops.object.mode_set(mode='OBJECT')
for q, n in zip(('pgf', 'pff', 'prf'), FL): groups[q] = [o for o in bpy.data.collections[n].objects if not live(o) and o.name not in ('GF_Shell', 'FF_Shell', 'RF_Shell_parapet_mumty')]
for k, obs in groups.items():
    for o in obs: o.data.uv_layers.new(name='Light'); o.data.uv_layers.active = o.data.uv_layers['Light']
    pick(obs); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0); bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=False, margin_method='FRACTION', margin=(2.5 if k[0] == 'p' else 5)/Q[k][0])
    bpy.ops.object.mode_set(mode='OBJECT')
    print('atlas', k, len(obs), sum(len(o.data.polygons) for o in obs), flush=True)

# export first (originals keep their own names, doors keep their hinges)
for n in ALL:
    e = bpy.data.objects.new(n, None); s.collection.objects.link(e)
    for o in bpy.data.collections[n].objects: o.parent = e
for k, obs in groups.items():
    for o in obs: o['atlas'] = k
for o in bpy.data.objects:
    if o.type == 'MESH': o.data.uv_layers.active = o.data.uv_layers[0]; o.data.uv_layers[0].active_render = True
pick([o for n in ALL for o in bpy.data.collections[n].objects])
for n in ALL: bpy.data.objects[n].select_set(True)
glb = os.path.join(here, 'house_tour.glb')
bpy.ops.export_scene.gltf(filepath=glb, use_selection=True, export_animations=False, export_cameras=False, export_lights=False, export_extras=True, export_image_format='JPEG', export_jpeg_quality=88)
open(os.path.join(V, 'house.js'), 'w').write('// house_tour.glb as base64, so the page also works on a public link\nexport default "'+base64.b64encode(open(glb, 'rb').read()).decode()+'";\n')
os.remove(glb)

for q in ('pgf', 'pff', 'prf'): pick(groups[q]); bpy.ops.object.join(); groups[q] = [bpy.context.view_layer.objects.active]
for l in bpy.data.lights:
    if l.name.startswith('Room'): l.color = (1, .89, .74)          # whiter lamps read better at eye level
s.cycles.use_adaptive_sampling = False; s.cycles.max_bounces = 7; s.cycles.diffuse_bounces = 6; s.cycles.sample_clamp_indirect = 4; s.cycles.use_denoising = False
b = s.render.bake; b.use_pass_direct = b.use_pass_indirect = True; b.use_pass_color = False; b.margin = 3; b.margin_type = 'EXTEND'
img = bpy.data.images.new('LM', 1024, 1024, alpha=True, float_buffer=True); img.colorspace_settings.name = 'Non-Color'
for m in bpy.data.materials:
    if m.use_nodes: t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = img; m.node_tree.nodes.active = t
for o in [x[0] for x in groups.values()]: o.data.uv_layers.active = o.data.uv_layers['Light']
bg = s.world.node_tree; sky = next(n for n in bg.nodes if n.type == 'TEX_SKY'); sun = bpy.data.objects['Sun']
for mood in ('day', 'eve'):
    if mood == 'eve': sky.sun_elevation = -.03; bg.nodes['Background'].inputs[1].default_value = .9; sun.data.energy = 0
    for k, (o,) in groups.items():
        if len(sys.argv) > 1 and f'{mood}:{k}' not in sys.argv[1:]: continue
        SIZE, s.cycles.samples = Q[k]; img.pixels.foreach_set(np.zeros(SIZE*SIZE*4, np.float32)); img.update()
        lo, hi = {'gf': (-9, 11), 'pgf': (-9, 11), 'ff': (-9, 22.6), 'pff': (11, 22.6), 'rf': (11, 99), 'prf': (22.6, 99)}[k]     # only the lamps that reach it (a slab is also the ceiling below)
        for l in bpy.data.objects:
            if l.type == 'LIGHT' and l.data.type != 'SUN': l.hide_render = not lo <= l.location.z/FT < hi
        pick([o]); bpy.ops.object.bake(type='DIFFUSE')
        a = np.empty(SIZE*SIZE*4, np.float32); img.pixels.foreach_get(a); a = a.reshape(SIZE, SIZE, 4)[::-1]; cov = a[..., 3] > 0; a = a[..., :3]
        if cov.mean() > .99: cov = a.sum(2) > 0                       # some meshes report full alpha; unlit gaps are exactly zero
        lit = a[cov]; print('coverage', cov.mean().round(3), flush=True); print(mood, k, 'median', np.median(lit, 0).round(3), 'p99', np.percentile(lit, 99, 0).round(2), flush=True)
        a = denoise(fill(a, cov))
        q = (np.sqrt(np.clip(a/4, 0, 1))*255+.5).astype(np.uint8)
        Image.fromarray(q if k[0] == 'p' else smooth(q)).save(os.path.join(V, f'light_{mood}_{k}.jpg'), quality=90, subsampling=0)
print('BAKED')
