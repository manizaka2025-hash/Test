"""python render.py scene.blend outdir WxH samples shot [shot...]"""
import bpy, sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import shots
blend, out, res, spp, *names = sys.argv[1:]; bpy.ops.wm.open_mainfile(filepath=os.path.abspath(blend)); sc = bpy.context.scene; W, H = map(int, res.split('x'))
for n in names or shots.SHOTS:
    t = time.time(); shots.apply(n); r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, 100; sc.cycles.samples = int(spp); r.image_settings.file_format = 'PNG'; r.image_settings.color_depth = '16'; r.filepath = os.path.join(os.path.abspath(out), n+'.png'); bpy.ops.render.render(write_still=True); print("DONE", n, round(time.time()-t), 's', flush=True)
