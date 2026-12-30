"""python render.py <camera> <day|dusk> <out.png> [samples] [width] [hide collections, comma separated]"""
import bpy, sys, os
from mathutils import Vector
a = sys.argv[1:]; here = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.open_mainfile(filepath=os.path.join(here, 'house.blend')); s = bpy.context.scene
s.camera = bpy.data.objects[a[0]]; s.cycles.samples = int(a[3]) if len(a) > 3 else 128
if len(a) > 4: s.render.resolution_x = int(a[4]); s.render.resolution_y = int(int(a[4])*9/16)
for n in (a[5].split(',') if len(a) > 5 else []): bpy.data.collections[n].hide_render = True
bg = s.world.node_tree; sky = next(n for n in bg.nodes if n.type == 'TEX_SKY'); sun = bpy.data.objects['Sun']
if a[1] == 'dusk':
    sky.sun_elevation = -.03; bg.nodes['Background'].inputs[1].default_value = .9; sun.data.energy = 0
s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .03; s.cycles.max_bounces = 6
s.render.filepath = os.path.abspath(a[2]); bpy.ops.render.render(write_still=True)
