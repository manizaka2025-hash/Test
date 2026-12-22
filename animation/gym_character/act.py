# ---------------------------------------------------------------- performance (24 fps)
import argparse
ap=argparse.ArgumentParser();ap.add_argument('--shot',default='A');ap.add_argument('--frames',default='0');ap.add_argument('--scale',type=int,default=50);ap.add_argument('--spp',type=int,default=24);ap.add_argument('--out',default=HERE+'/out');ap.add_argument('--mod',default='0/1')
A=ap.parse_args(); FPS=24
def key(f,*ks): # smooth keyframes [(frame,value)]
    ks=list(ks)
    if f<=ks[0][0]:return ks[0][1]
    for (a,x),(b,y) in zip(ks,ks[1:]):
        if f<=b:u=(f-a)/(b-a);u=u*u*(3-2*u);return x+(y-x)*u
    return ks[-1][1]
def blink(f,*t):
    v=0
    for c in t:v=max(v,key(f,(c-3,0),(c,1),(c+1,1),(c+6,0)))
    return v
LEN={'A':108,'B':96}
def perf(shot,f):
    s=f/FPS;br=math.sin(2*math.pi*(s/3.6)-.6);d={}
    if shot=='A':   # doubt -> decision, profile
        det=key(f,(58,0),(76,1));dbt=1-det
        yaw=key(f,(0,-6),(40,-3),(80,-9))+.5*math.sin(s*1.1);pit=key(f,(0,9),(44,11),(56,11.5),(78,-1),(100,1.5))+.35*br;rol=1.5*dbt
        bl=blink(f,20,55);gx=key(f,(0,0),(26,0),(30,-7),(60,-7),(64,0));gz=key(f,(0,-9),(56,-9),(66,2))
        smile=key(f,(84,0),(106,1))
    else:           # face-on, looks up into camera line
        det=key(f,(34,0),(52,1));dbt=1-det
        yaw=key(f,(0,-14),(26,-13),(50,-22),(90,-24))+.4*math.sin(s*1.2);pit=key(f,(0,13),(24,14),(48,-1),(70,2.5),(84,1))+.35*br;rol=key(f,(0,-3),(50,1.5))
        bl=blink(f,27,78);gx=key(f,(0,4),(26,4),(34,0));gz=key(f,(0,-13),(26,-13),(36,0));smile=key(f,(62,0),(86,1))
    lid=np.clip(.02+.010*-gz+.06*det-.08*smile*0,0,1);lid=lid+(1-lid)*bl
    for a in('left','right'):
        d[f'eye-{a}-closure']=lid;d[f'eyebrows-{a}-inner-up']=1.5*dbt+.15+.1*bl;d[f'eyebrows-{a}-down']=.45*det+.12*bl;d[f'nose-{a}-dilatation']=.5*max(br,0)*det+.2
    d['mouth-compression']=.25*det*(1-smile)+.12*dbt;d['mouth-depression']=.30*dbt;d['mouth-corner-puller']=.04+.36*smile
    return dict(w=d,yaw=yaw,pitch=pit,roll=rol,gx=gx,gz=gz,br=br*(1+.5*key(f,(50,0),(62,1),(90,0))),sway=math.sin(s*1.7)*.02)
def cam(shot,f):
    n=LEN[shot]-1;u=f/n;e=u*u*(3-2*u)*.5+u*.5
    if shot=='A':
        y=.15-1.7*e;return dict(loc=(-13.6+1.1*e,y,7.55),tgt=(0,y*.35-.92,7.42+.03*e),lens=74,fst=.22)
    a=math.radians(-34+7*e);R_=9.6-1.5*e;return dict(loc=(R_*math.sin(a),-.9-R_*math.cos(a),7.75),tgt=(-.02,-.6,7.62+.12*e),lens=64,fst=.22)
cd=bpy.data.cameras.new('c');cd.sensor_fit='VERTICAL';cd.sensor_height=36;cam_=bpy.data.objects.new('c',cd);COL.objects.link(cam_);S.camera=cam_;cd.dof.use_dof=True;cd.dof.aperture_blades=0
hwH=headw(B[hu]);hwL=np.ones(len(lu));tail=lambda P:P.reshape(-1,3)
def setmesh(o,v):o.data.vertices.foreach_set('co',v.astype('f').ravel());o.data.update()
def setcur(o,P):o.data.attributes['position'].data.foreach_set('vector',P.astype('f').ravel());o.data.update_tag()
def breathe(v,b):
    w=ss(3.2,5.0,v[:,2])*(1-ss(6.0,7.2,v[:,2]));o=v.copy();o[:,1]-=w*.045*b*ss(.6,-.8,v[:,1]);o[:,2]+=.028*b*ss(3.5,5.6,v[:,2]);return o
def pose_frame(shot,f):
    p=perf(shot,f);V=B+sum(w*K[k] for k,w in p['w'].items());M=rotm(p['yaw'],p['pitch'],p['roll'])
    setmesh(head,headxf(V[hu],M,hwH));setmesh(lash,headxf(lashfix(V[lu]),M))
    bd=sum(w*BK[k] for k,w in p['w'].items());setcur(o_brow,headxf(tail(BP+bd[:,None]),M))
    sw=np.array([.6,.4,.3])*p['sway'];dyaw=perf(shot,f)['yaw']-perf(shot,f-3)['yaw'];dp=p['pitch']-perf(shot,f-3)['pitch']
    lag=np.array([-dyaw*.006,0,dp*.010])
    setcur(o_long,headxf(tail(HP+(sw+lag)*(T**2)[None,:,None]),M));setcur(o_short,headxf(tail(SP),M))
    for s,o in eyes.items():
        G=rotm(p['gx'],-p['gz'],0);MM=np.eye(4);MM[:3,:3]=M@G*(Re[s]*HS);MM[:3,3]=headxf(Ce[s][None],M)[0];o.matrix_world=Matrix(MM.tolist())
    setmesh(hoodie,breathe(HDV,p['br']));setmesh(o_hood,breathe(hv,p['br']))
    for c in cords:c.location=(0,-.03*p['br'],.02*p['br'])
    c=cam(shot,f);cam_.location=c['loc'];d=Vector(c['tgt'])-Vector(c['loc']);cam_.rotation_euler=d.to_track_quat('-Z','Y').to_euler();cd.lens=c['lens']
    e=headxf(Ce['r'][None],M)[0];dirn=d.normalized();cd.dof.focus_distance=(Vector(e.tolist())-Vector(c['loc'])).dot(dirn)-.12;cd.dof.aperture_fstop=c['fst']
R_=S.render;R_.engine='CYCLES';cy=S.cycles;cy.samples=A.spp;cy.use_adaptive_sampling=True;cy.adaptive_threshold=.05;cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE'
cy.max_bounces=4;cy.diffuse_bounces=2;cy.glossy_bounces=3;cy.transmission_bounces=2;cy.sample_clamp_indirect=3;cy.caustics_reflective=cy.caustics_refractive=False;cy.seed=0
R_.use_persistent_data=True;R_.resolution_x,R_.resolution_y=1080,1920;R_.resolution_percentage=A.scale;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=0
S.cycles_curves.shape='RIBBONS'
R_.image_settings.file_format='PNG'
if A.shot=='B':
    for o in list(COL.objects):
        if o.name.startswith('db') or (o.location.x<-3 and o.location.x>-5 and o.name.startswith('Cube')):o.hide_render=True
    bpy.data.objects['a'].location
fr=[];
for q in A.frames.split(','):
    if '-' in q:a,z=map(int,q.split('-'));fr+=range(a,z)
    elif q=='all':fr+=range(LEN[A.shot])
    else:fr.append(int(q))
i,n=map(int,A.mod.split('/'));os.makedirs(A.out,exist_ok=True);import time
for f in fr[i::n]:
    fp=f'{A.out}/{A.shot}_{f:04d}.png'
    if os.path.exists(fp) and os.path.getsize(fp)>0:continue
    t0=time.time();pose_frame(A.shot,f);cy.seed=0;R_.filepath=fp;bpy.ops.render.render(write_still=True);print('DONE',fp,round(time.time()-t0,1),flush=True)
