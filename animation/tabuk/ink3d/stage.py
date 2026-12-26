"""Blender side: scene helpers, greyscale render + 2x line passes, ink compositor."""
import bpy,sys,os,math,time,numpy as np
from mathutils import Vector
from sculpt import *
W,H=1920,1080
IDS={}
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); IDS.clear(); s=bpy.context.scene; s.render.engine="CYCLES"; s.cycles.device="CPU"; s.render.threads_mode="AUTO"; s.view_settings.view_transform="Standard"; w=bpy.data.worlds.new("w"); s.world=w; w.use_nodes=True; return s
_M={}
def mat(name,g,rough=.8,emit=0,noise=0.,nscale=6.,bump=0.):
    k=name+str(g)
    if k in bpy.data.materials: return bpy.data.materials[k]
    m=bpy.data.materials.new(k); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; b=n["Principled BSDF"]; b.inputs["Base Color"].default_value=(g,g,g,1); b.inputs["Roughness"].default_value=rough; b.inputs["Specular IOR Level"].default_value=.25
    if emit: b.inputs["Emission Color"].default_value=(1,1,1,1); b.inputs["Emission Strength"].default_value=emit
    if noise or bump:
        t=n.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value=nscale; t.inputs["Detail"].default_value=7; c=n.new("ShaderNodeTexCoord"); l.new(c.outputs["Object"],t.inputs["Vector"])
        if noise: r=n.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value=.3; r.inputs["From Max"].default_value=.7; r.inputs["To Min"].default_value=g*(1-noise); r.inputs["To Max"].default_value=g*(1+noise); l.new(t.outputs["Fac"],r.inputs["Value"]); l.new(r.outputs["Result"],b.inputs["Base Color"])
        if bump: q=n.new("ShaderNodeBump"); q.inputs["Strength"].default_value=bump; q.inputs["Distance"].default_value=.05; l.new(t.outputs["Fac"],q.inputs["Height"]); l.new(q.outputs["Normal"],b.inputs["Normal"])
    return m
_cnt=[10]
def mesh(v,f,m,loc=(0,0,0),rz=0,sc=1,id=None,smooth=True,name="o"):
    me=bpy.data.meshes.new(name); v=np.asarray(v,np.float32)
    if isinstance(f,np.ndarray):
        f=f.astype(np.int32); n=len(f); k=f.shape[1]; me.vertices.add(len(v)); me.vertices.foreach_set("co",v.ravel()); me.loops.add(n*k); me.loops.foreach_set("vertex_index",f.ravel()); me.polygons.add(n); me.polygons.foreach_set("loop_start",np.arange(n,dtype=np.int32)*k); me.update(calc_edges=True); me.validate()
    else: me.from_pydata(v.tolist(),[],f); me.update()
    if smooth: me.polygons.foreach_set("use_smooth",[True]*len(me.polygons))
    me.materials.append(m); return inst(me,loc,rz,sc,id)
def inst(me,loc=(0,0,0),rz=0,sc=1,id=None):
    o=bpy.data.objects.new(me.name,me); bpy.context.collection.objects.link(o); o.location=loc; o.rotation_euler=(0,0,rz) if not isinstance(rz,tuple) else rz; o.scale=(sc,)*3 if not isinstance(sc,tuple) else sc
    if id is None: _cnt[0]+=1; id=_cnt[0]
    o.pass_index=id; return o
TONE=dict(skin=.30,skin2=.24,eye=.80,dark=.012,hair=.015,hair2=.03,turban=.72,turban2=.66,robe=.42,cloak=.07,belt=.06,camel=.24,cloth=.05,sack=.33)
RED=1000   # pass index reserved for the accent
def group(parts,loc=(0,0,0),rz=0,sc=1,tones=None,red=(),cache={}):
    obs=[]; T=dict(TONE); T.update(tones or {})
    for k,(v,f) in parts.items():
        b=k.replace("h_","").split("_")[0]; key=(id(parts),k,T.get(b,.3)); m=mat(b,T.get(b,.3),noise=.18 if b in("camel","sack","robe","cloak") else 0,nscale=9)
        if key in cache and cache[key].name in bpy.data.objects: o=inst(cache[key].data,loc,rz,sc)
        else: o=mesh(v,f,m,loc,rz,sc,name=k); cache[key]=o
        if b in red: o.pass_index=RED
        obs.append(o)
    return obs
def sun(az,el,strength,ang=.6):
    l=bpy.data.lights.new("sun","SUN"); l.energy=strength; l.angle=math.radians(ang); o=bpy.data.objects.new("sun",l); bpy.context.collection.objects.link(o); d=Vector((math.cos(math.radians(az))*math.cos(math.radians(el)),math.sin(math.radians(az))*math.cos(math.radians(el)),math.sin(math.radians(el)))); o.rotation_euler=d.to_track_quat("Z","Y").to_euler(); return o
def area(loc,to,size,power,kind="AREA"):
    l=bpy.data.lights.new("a",kind); l.energy=power
    if kind=="AREA": l.size=size
    else: l.shadow_soft_size=size
    o=bpy.data.objects.new("a",l); bpy.context.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(loc)-Vector(to)).to_track_quat("Z","Y").to_euler(); return o
def cam(loc,to,lens=35,roll=0):
    c=bpy.data.cameras.new("c"); c.lens=lens; c.clip_end=4000; o=bpy.data.objects.new("c",c); bpy.context.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(loc)-Vector(to)).to_track_quat("Z","Y").to_euler(); o.rotation_euler.rotate_axis("Z",math.radians(roll)); bpy.context.scene.camera=o; return o
def world(top,hor,strength=1.):
    n=bpy.context.scene.world.node_tree; N=n.nodes; bg=N["Background"]; tc=N.new("ShaderNodeTexCoord"); sp=N.new("ShaderNodeSeparateXYZ"); r=N.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value=0; r.inputs["From Max"].default_value=.55; r.inputs["To Min"].default_value=hor; r.inputs["To Max"].default_value=top; n.links.new(tc.outputs["Generated"],sp.inputs[0]); n.links.new(sp.outputs["Z"],r.inputs["Value"]); n.links.new(r.outputs["Result"],bg.inputs["Color"]); bg.inputs["Strength"].default_value=strength
def grid(f,x0,x1,y0,y1,nx,ny):
    x=np.linspace(x0,x1,nx); y=np.linspace(y0,y1,ny); X,Y=np.meshgrid(x,y,indexing="ij"); Z=f(X,Y); v=np.stack([X,Y,Z],-1).reshape(-1,3); i=np.arange((nx-1)*ny).reshape(nx-1,ny)[:,:-1].ravel(); return v,np.stack([i,i+ny,i+ny+1,i+1],1)
def box(x0,x1,y0,y1,z0,z1): return np.array([(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)],float),[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
def exr(p):
    import OpenEXR
    with OpenEXR.File(p) as f: return {k:np.array(c.pixels) for k,c in f.channels().items()}
def render(out,samples=48,bounces=4,scale=1.0):
    s=bpy.context.scene; vl=s.view_layers[0]; r=s.render; r.resolution_x,r.resolution_y=W,H; r.image_settings.file_format="OPEN_EXR_MULTILAYER"; r.image_settings.color_depth="32"; r.film_transparent=False
    s.cycles.samples=samples; s.cycles.use_adaptive_sampling=True; s.cycles.adaptive_threshold=.03; s.cycles.use_denoising=True; s.cycles.max_bounces=bounces; r.resolution_percentage=int(100*scale); t=time.time()
    r.filepath=out+"_b.exr"; bpy.ops.render.render(write_still=True); t1=time.time()
    vl.use_pass_normal=vl.use_pass_z=vl.use_pass_object_index=True; s.cycles.max_bounces=0; s.cycles.samples=1; s.cycles.use_denoising=False; s.cycles.use_adaptive_sampling=False; s.cycles.filter_width=.01; r.resolution_percentage=int(200*scale)
    for l in bpy.data.lights: l.energy=0
    r.filepath=out+"_p.exr"; bpy.ops.render.render(write_still=True); print("RENDER beauty %.0fs passes %.0fs"%(t1-t,time.time()-t1),flush=True)
# ------------------------------------------------------------------ ink
def ink(out,png,exposure=1.0,gamma=1.0,contrast=1.0,line=1.0,fog=None,sky=None,glow=.0,hatch=.85,red=(.86,.04,.03),post=None,label=None,far=None):
    from scipy.ndimage import gaussian_filter as G,zoom,maximum_filter,minimum_filter,map_coordinates
    from PIL import Image
    b=exr(out+"_b.exr"); p=exr(out+"_p.exr"); get=lambda d,s:next(np.asarray(v) for k,v in d.items() if k.endswith(s))
    def rgb(d,nm):
        for k,v in d.items():
            if nm in k and v.ndim==3: return v[...,:3]
        ks=[k for k in d if nm in k]; ks=sorted(ks,key=lambda k:"RGBXYZ".find(k[-1])); return np.stack([d[k] for k in ks[:3]],-1)
    L=rgb(b,"Combined").mean(-1); N=rgb(p,"Normal"); zk=[k for k in p if "Depth" in k][0]; D=p[zk]; D=D[...,0] if D.ndim==3 else D; ik=[k for k in p if "IndexOB" in k][0]; I=p[ik]; I=(I[...,0] if I.ndim==3 else I).round(); h2,w2=D.shape; h,w=L.shape
    rng=np.random.default_rng(2); D=np.where(D>3000,3000,D); lD=np.log(D)
    # edges at 2x: silhouettes (heavy), object changes (medium), creases (fine, tapering with distance)
    def g(a): return np.maximum(np.abs(np.roll(a,-1,0)-a),np.abs(np.roll(a,-1,1)-a))
    q=1/D; curv=(np.abs(np.roll(q,-1,0)+np.roll(q,1,0)-2*q)+np.abs(np.roll(q,-1,1)+np.roll(q,1,1)-2*q))/q   # 1/z is linear on planes: no false lines at grazing angles
    lone=lambda m:m&(G(m.astype(np.float32),2.2)>.10)
    sil=lone(curv>.05)|((I==0)!=(np.roll(I,-1,0)==0))|((I==0)!=(np.roll(I,-1,1)==0)); obj=(g(I)>0); dn=np.sqrt(((np.roll(N,-2,0)-N)**2).sum(-1)+((np.roll(N,-2,1)-N)**2).sum(-1)); near=np.clip(14/D,.0,1)**.5; cre=np.clip((dn-.34)/.5,0,1)*(.25+.75*near)
    for a in(sil,obj,cre): a[:3]=0;a[-3:]=0;a[:,:3]=0;a[:,-3:]=0
    wid=G(rng.normal(0,1,(h2,w2)),28); wid=np.clip(wid/wid.std()*.35+1,.3,1.8)       # hand pressure
    wd=(1.35*line*wid*(.45+.75*near)); s1=G(sil.astype(np.float32),1.7); s2=G(obj.astype(np.float32),1.05); s3=G(cre.astype(np.float32),.8)
    ln=np.clip(s1*2.7*wd,0,1)+np.clip(s2*1.7*wd,0,1)*.9+np.clip(s3*1.25*wd,0,1)*.75; ln=np.clip(ln*1.5-.12,0,1)
    jx=G(rng.normal(0,1,(h2,w2)),9)*14; jy=G(rng.normal(0,1,(h2,w2)),9)*14; yy,xx=np.mgrid[0:h2,0:w2]; ln=map_coordinates(ln,[yy+jy,xx+jx],order=1,mode="nearest")   # slight wobble
    dw=lambda a:a.reshape(h,2,w,2).mean((1,3)); ln=dw(ln); Dl=dw(D); red_m=dw((I==1000).astype(np.float32)); skym=dw((I==0).astype(np.float32))
    v=np.maximum(L*exposure,0); v=v/(1+.35*v); v=np.clip(v,0,1)**(1/2.2*gamma)
    v=np.clip(.5+(v-.5)*contrast,0,1)
    if sky is not None: v=v*(1-skym)+sky*skym
    if fog: f=1-np.exp(-np.maximum(Dl-fog[0],0)/fog[1]); f=f*(1-skym)*fog[3] if len(fog)>3 else f*(1-skym); v=v*(1-f)+fog[2]*f; ln=ln*(1-.85*f)
    # pencil: two hatch directions that only live in the darks, following a paper tooth
    y,x=np.mgrid[0:h,0:w]; tooth=G(rng.normal(0,1,(h,w)),.7); tooth/=tooth.std(); warp=G(rng.normal(0,1,(h,w)),40); warp=warp/warp.std()*7
    st=lambda a,per:np.sin((x*np.cos(a)+y*np.sin(a)+warp)*2*np.pi/per)
    brk=G(rng.normal(0,1,(h,w)),(2,2)); brk/=brk.std(); h1=np.clip(st(2.25,6.2)+.35*brk,0,1); h2_=np.clip(st(1.05,6.8)+.35*brk,0,1); sv=G(v,2); d1=np.clip((.50-sv)/.30,0,1)*np.clip(sv/.10,0,1); d2=np.clip((.27-sv)/.15,0,1)*np.clip(sv/.10,0,1)
    v=v*(1-hatch*(.20*h1*d1+.22*h2_*d2)*(1-skym)); v=v+.012*tooth*(.4+v)
    if glow: v=v+glow*np.maximum(G(v,30)-.45,0)
    v=np.clip(v,0,1); rgb_=np.stack([v,v*.988,v*.965],-1); 
    lum=np.clip(.30+1.0*v,0,1.25)[...,None]; rd=np.clip(np.array(red)[None,None]*lum*1.05+np.clip(v-.75,0,1)[...,None]*.25,0,1); m=np.clip(red_m,0,1)[...,None]; rgb_=rgb_*(1-m)+rd*m
    if post is not None: rgb_=post(rgb_,dict(D=Dl,sky=skym,red=red_m,x=x,y=y,v=v))
    rgb_=rgb_*(1-ln[...,None]*.96)+np.array([.02,.018,.018])*ln[...,None]*.96
    vg=np.clip((np.hypot((x-w/2)/w*1.05,(y-h/2)/h*1.0)-.42)/.42,0,1)[...,None]; rgb_=rgb_*(1-.50*vg); rgb_+=(rng.normal(0,.010,(h,w)))[...,None]
    Image.fromarray((np.clip(rgb_,0,1)*255+.5).astype(np.uint8)).save(png)
