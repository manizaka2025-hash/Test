"""render.py scene.blend outdir start end step [samples] [scale%] [threads]"""
import bpy,sys,os,time
a=sys.argv[1:];bpy.ops.wm.open_mainfile(filepath=a[0]);sc=bpy.context.scene
if len(a)>5: sc.cycles.samples=int(a[5])
if len(a)>6: sc.render.resolution_percentage=int(a[6])
if len(a)>7: sc.render.threads_mode='FIXED';sc.render.threads=int(a[7])
os.makedirs(a[1],exist_ok=True)
for f in range(int(a[2]),int(a[3])+1,int(a[4])):
    p=os.path.join(a[1],f'{f:04d}.png')
    if os.path.exists(p): continue
    t=time.time();open(p,'w').close();sc.frame_set(f);sc.render.filepath=p[:-4]+'.tmp.png';bpy.ops.render.render(write_still=True);os.replace(p[:-4]+'.tmp.png',p);print('FRAME',f,round(time.time()-t,1),flush=True)
