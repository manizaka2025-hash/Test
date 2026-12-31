# bv/bin/python scene.py <reel A|B> <mode still|anim> <scale%> <samples> <outdir> <worker> <workers> [frames f,f,..]
import bpy,sys,json,base64,os,math,time
import numpy as np
from mathutils import Vector,Matrix,Euler
D=os.path.dirname(os.path.abspath(__file__))+'/';PH=D+'../ph/'
REEL,MODE,SC,SPP,OUT,WI,WN=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),sys.argv[5],int(sys.argv[6]),int(sys.argv[7])
FR=[int(x) for x in sys.argv[8].split(',')] if len(sys.argv)>8 else None
os.makedirs(OUT,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;C=S.collection
from shots import *
rng=np.random.default_rng(7 if REEL=='A' else 21)
# ---------- noise ----------
_P=np.random.default_rng(3).random((512,512)).astype(np.float32)
def vn(x,y):
    xi=np.floor(x).astype(np.int64);yi=np.floor(y).astype(np.int64);fx=(x-xi).astype(np.float32);fy=(y-yi).astype(np.float32);fx=fx*fx*fx*(fx*(fx*6-15)+10);fy=fy*fy*fy*(fy*(fy*6-15)+10)
    a=_P[yi&511,xi&511];b=_P[yi&511,(xi+1)&511];c=_P[(yi+1)&511,xi&511];d=_P[(yi+1)&511,(xi+1)&511];return (a+(b-a)*fx)+((c+(d-c)*fx)-(a+(b-a)*fx))*fy
def fbm(x,y,o=5,g=.5,l=2.03):
    s=0;a=1;n=0
    for i in range(o):
        s=s+a*vn(x+i*17.3,y+i*31.7);n+=a;a*=g;c,sn=.8,.6;x,y=(x*c-y*sn)*l,(x*sn+y*c)*l
    return s/n
def ss(a,b,x):
    t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def base(x,y):
    h=(fbm(x*.035,y*.035,3)-.5)*1.1*ss(3,30,np.abs(y-path(x)))+(fbm(x*.16,y*.22,4)-.5)*.30
    w=fbm(x*.5+fbm(x*.3,y*.3,2)*2,y*1.6,4);h+=ss(.45,.75,w)*.055                       # wind-cut ridges
    return h+(fbm(x*2.3,y*3.1,3)-.5)*.022
SINK=.085
def tracks(x,y,h,xc):
    """ruts and thrown snow behind the car, whose centre is at path position xc"""
    v=y-path(x);b=ss(.0,.25,(xc+1.33+.10)-x);r=0*x
    n=fbm(x*7,y*7,3)-.5;n2=fbm(x*2.2,y*9,3)-.5
    for c in(-.80,.80):
        d=np.abs(v-c+n2*.05);r+=-(SINK+.012*np.sin(x*2*np.pi/.055)*ss(.13,.06,d))*ss(.175,.105,d)+(.05+.10*n)*np.exp(-((d-.235)/.075)**2)+(.05*np.maximum(n,0))*np.exp(-((d-.42)/.17)**2)
    r+=-.02*ss(.62,.4,np.abs(v))+.05*n*ss(.75,.3,np.abs(v))
    return h*1.0+r*b
def mesh(name,V,F,smooth=True,uv=None):
    me=bpy.data.meshes.new(name);me.vertices.add(len(V));me.vertices.foreach_set('co',V.astype(np.float32).ravel());k=F.shape[1]
    me.loops.add(F.size);me.loops.foreach_set('vertex_index',F.ravel().astype(np.int32));me.polygons.add(len(F));me.polygons.foreach_set('loop_start',np.arange(0,F.size,k,dtype=np.int32))
    me.update(calc_edges=True)
    if smooth:me.polygons.foreach_set('use_smooth',np.ones(len(F),bool))
    if uv is not None:me.uv_layers.new().data.foreach_set('uv',uv.astype(np.float32).ravel())
    o=bpy.data.objects.new(name,me);C.objects.link(o);return o
def gridF(nx,ny):
    i=np.arange(nx*ny).reshape(ny,nx);return np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)
# ---------- materials ----------
class N:
    def __init__(s,name):
        s.m=bpy.data.materials.new(name);s.m.use_nodes=True;s.t=s.m.node_tree;s.t.nodes.clear();s.o=s.n('ShaderNodeOutputMaterial')
    def n(s,k,**kw):
        q=s.t.nodes.new(k)
        for a,v in kw.items():
            if a.startswith('i_'):
                key=a[2:].replace('_',' ');q.inputs[int(key) if key.isdigit() else key].default_value=v
            else:setattr(q,a,v)
        return q
    def l(s,a,b):s.t.links.new(a,b)
    def math(s,op,a,b=None,clamp=False):
        q=s.n('ShaderNodeMath',operation=op,use_clamp=clamp)
        for i,v in enumerate((a,b)):
            if v is None:continue
            if isinstance(v,(int,float)):q.inputs[i].default_value=v
            else:s.l(v,q.inputs[i])
        return q.outputs[0]
    def noise(s,vec,scale,detail=4,rough=.55,st=None):
        if st:
            mp=s.n('ShaderNodeMapping');mp.inputs['Scale'].default_value=st;s.l(vec,mp.inputs[0]);vec=mp.outputs[0]
        q=s.n('ShaderNodeTexNoise');q.inputs['Scale'].default_value=scale;q.inputs['Detail'].default_value=detail;q.inputs['Roughness'].default_value=rough;s.l(vec,q.inputs['Vector']);return q.outputs[0]
    def ramp(s,v,a,b):
        q=s.n('ShaderNodeMapRange',interpolation_type='SMOOTHSTEP');q.inputs[1].default_value=a;q.inputs[2].default_value=b;s.l(v,q.inputs[0]);return q.outputs[0]
    def mix(s,f,a,b):
        q=s.n('ShaderNodeMixRGB');s.l(f,q.inputs[0]) if not isinstance(f,float) else setattr(q.inputs[0],'default_value',f)
        for i,v in((1,a),(2,b)):
            if isinstance(v,tuple):q.inputs[i].default_value=(*v,1)
            else:s.l(v,q.inputs[i])
        return q.outputs[0]
SNOWC=(.86,.89,.93)
def snowmat(name):
    k=N(name);g=k.n('ShaderNodeNewGeometry').outputs['Position'];b=k.n('ShaderNodeBsdfPrincipled');b.inputs['Roughness'].default_value=.62;b.inputs['Specular IOR Level'].default_value=.25
    f=k.noise(g,38,5,.7);m=k.noise(g,7,4,.6,(1,1.6,1));c=k.noise(g,.45,3);k.l(k.mix(k.ramp(c,.3,.7),(.80,.845,.90),(.88,.905,.94)),b.inputs['Base Color'])
    h=k.math('ADD',k.math('MULTIPLY',f,.012),k.math('MULTIPLY',m,.045));q=k.n('ShaderNodeBump');q.inputs['Strength'].default_value=.55;q.inputs['Distance'].default_value=1.;k.l(h,q.inputs['Height']);k.l(q.outputs[0],b.inputs['Normal']);k.l(b.outputs[0],k.o.inputs[0]);return k.m
SNOW=snowmat('snow')
def rockify(m):
    """scanned rock: colder, darker, with snow lying on the tops"""
    t=m.node_tree;b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED');k=N.__new__(N);k.m=m;k.t=t
    src=b.inputs['Base Color'].links[0].from_socket if b.inputs['Base Color'].links else None;hs=k.n('ShaderNodeHueSaturation');hs.inputs['Saturation'].default_value=.22;hs.inputs['Value'].default_value=.50
    if src:k.l(src,hs.inputs['Color'])
    ge=k.n('ShaderNodeNewGeometry');sp=k.n('ShaderNodeSeparateXYZ');k.l(ge.outputs['Normal'],sp.inputs[0]);n=k.noise(ge.outputs['Position'],5.,6,.65)
    f=k.ramp(k.math('ADD',sp.outputs[2],k.math('MULTIPLY',k.math('SUBTRACT',n,.5),1.5)),.42,.66);k.l(k.mix(f,hs.outputs[0],SNOWC),b.inputs['Base Color']);b.inputs['Roughness'].default_value=.8
    for l in list(b.inputs['Metallic'].links):t.links.remove(l)
    b.inputs['Metallic'].default_value=0
# ---------- the car ----------
def carbuild(paint):
    mats=json.load(open(D+'car/mats.json'));ms=json.load(open(D+'car/mesh.json'));bm={}
    body=bpy.data.objects.new('car',None);C.objects.link(body);wh=[]
    for i in range(4):
        e=bpy.data.objects.new('w%d'%i,None);C.objects.link(e);e.parent=body;e.location=((1.33,-1.342)[i//2],(.0,.0)[i%2],.365);wh.append(e)
    for nm,m in mats.items():
        k=N('c_'+nm);ge=k.n('ShaderNodeNewGeometry');P=k.n('ShaderNodeAttribute',attribute_name='pos').outputs['Vector'];c=tuple(m['color'])
        lin=lambda a:tuple(x**2.2 for x in a)
        c=lin(c);b=k.n('ShaderNodeBsdfPrincipled');b.inputs['Roughness'].default_value=max(m['rough'],.03);b.inputs['Metallic'].default_value=m['metal'];b.inputs['Coat Weight'].default_value=m['cc'];b.inputs['Coat Roughness'].default_value=.03
        if nm=='paint':c=paint[0];b.inputs['Metallic'].default_value=paint[1];b.inputs['Roughness'].default_value=.35
        b.inputs['Base Color'].default_value=(*c,1);sh=b.outputs[0]
        if m.get('map'):
            p=D+'car/%s.png'%nm
            if not os.path.exists(p) or 1:open(p,'wb').write(base64.b64decode(m['map'].split(',')[1]))
            im=k.n('ShaderNodeTexImage',image=bpy.data.images.load(p));k.l(im.outputs[0],b.inputs['Base Color'])
            if m['basic']:k.l(im.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=.5
        if nm in('ledW','ledR'):b.inputs['Emission Color'].default_value=(1,.97,.92,1) if nm=='ledW' else (1,.03,.02,1);b.inputs['Emission Strength'].default_value=26. if nm=='ledW' else 5.
        if nm in('glass','privacy','lens','lensR','panoglass'):
            tr=k.n('ShaderNodeBsdfTransparent');tr.inputs[0].default_value={'glass':(.36,.42,.42,1),'privacy':(.10,.11,.12,1),'lens':(.93,.94,.95,1),'lensR':(.55,.03,.03,1),'panoglass':(.10,.12,.13,1)}[nm];gl=k.n('ShaderNodeBsdfGlossy');gl.inputs['Roughness'].default_value=.015;fr=k.n('ShaderNodeFresnel');fr.inputs[0].default_value=1.5;mx=k.n('ShaderNodeMixShader');k.l(fr.outputs[0],mx.inputs[0]);k.l(tr.outputs[0],mx.inputs[1]);k.l(gl.outputs[0],mx.inputs[2]);sh=mx.outputs[0]
        elif m['op']<1:
            tr=k.n('ShaderNodeBsdfTransparent');mx=k.n('ShaderNodeMixShader');mx.inputs[0].default_value=m['op'];k.l(tr.outputs[0],mx.inputs[1]);k.l(sh,mx.inputs[2]);sh=mx.outputs[0]
        if nm not in('leather','soft','headliner','carpet','ambient','piping','stitch','perf','mirror','wood','trim','ledW'):
            sn=k.n('ShaderNodeSeparateXYZ');k.l(ge.outputs['Normal'],sn.inputs[0]);sp=k.n('ShaderNodeSeparateXYZ');k.l(P,sp.inputs[0]);nz,z,x=sn.outputs[2],sp.outputs[2],sp.outputs[0]
            big=k.noise(P,2.1,5,.62,(.55,1.5,1));fi=k.noise(P,26,5,.75);nn=k.math('ADD',k.math('MULTIPLY',big,.68),k.math('MULTIPLY',fi,.32))
            top=k.math('MULTIPLY',k.ramp(nz,.72,.95),k.ramp(nn,.48,.62))                              # lying on roof and bonnet
            lo=k.math('MULTIPLY',k.ramp(z,1.0,.30),.25);sp2=k.noise(P,9,6,.8);low=k.ramp(k.math('ADD',k.math('ADD',k.math('MULTIPLY',sp2,.6),k.math('MULTIPLY',big,.4)),lo),.66,.75)  # thrown up on sills, arches, bumper
            f=k.math('MAXIMUM',top,low)
            if nm in('glass','privacy','lens','lensR','panoglass'):f=k.math('MULTIPLY',k.math('MAXIMUM',top,k.math('MULTIPLY',low,.35)),.55 if nm!='panoglass' else .85)
            if nm=='rubber':f=k.math('MULTIPLY',f,.8)
            sb=k.n('ShaderNodeBsdfPrincipled');sb.inputs['Base Color'].default_value=(*SNOWC,1);sb.inputs['Roughness'].default_value=.75;bu=k.n('ShaderNodeBump');bu.inputs['Strength'].default_value=.6;bu.inputs['Distance'].default_value=.02;k.l(fi,bu.inputs['Height']);k.l(bu.outputs[0],sb.inputs['Normal'])
            mx=k.n('ShaderNodeMixShader');k.l(f,mx.inputs[0]);k.l(sh,mx.inputs[1]);k.l(sb.outputs[0],mx.inputs[2]);sh=mx.outputs[0]
        k.l(sh,k.o.inputs[0]);bm[nm]=k.m
    f32=lambda s:np.frombuffer(base64.b64decode(s),np.float32)
    groups={}
    for a in ms:
        if a['part'] in('turbo','intake','engine','dht','bay'):continue
        P=f32(a['P']).reshape(-1,3);Nn=f32(a['N']).reshape(-1,3);P=np.stack([P[:,0],-P[:,2],P[:,1]],1);Nn=np.stack([Nn[:,0],-Nn[:,2],Nn[:,1]],1);U=f32(a['U']).reshape(-1,2) if a['U'] else None
        if a['part']=='wheels':
            cx=P[:,0].reshape(-1,3).mean(1);q=cx<0
            for i in(0,1):
                s=np.repeat(q==bool(i),3)
                if s.any():groups.setdefault((a['mat'],'w%d'%(i*2)),[]).append((P[s]-np.array([(1.33,-1.342)[i],0,.365]),Nn[s],None))
        else:groups.setdefault((a['mat'],'b'),[]).append((P,Nn,U))
    for (mt,g),L in groups.items():
        P=np.concatenate([l[0] for l in L]);Nn=np.concatenate([l[1] for l in L]);U=np.concatenate([l[2] for l in L]) if all(l[2] is not None for l in L) else None
        o=mesh('c_%s_%s'%(mt,g),P,np.arange(len(P)).reshape(-1,3),True,U)
        if not mats[mt]['flat']:o.data.normals_split_custom_set(Nn)
        at=o.data.attributes.new('pos','FLOAT_VECTOR','POINT');Q=P.copy();Q[:,2]+=0 if g=='b' else 0;Q=Q if g=='b' else np.stack([Q[:,0]+3*int(g[1]),Q[:,1]+np.where(Q[:,1]>0,2,-2),Q[:,2]*.12+.70],1);at.data.foreach_set('vector',Q.astype(np.float32).ravel());o.data.materials.append(bm[mt]);o.parent=body if g=='b' else wh[int(g[1])]
    return body,[wh[0],wh[2]]
car,wheels=carbuild(PAINT[REEL])
# ---------- terrain ----------
X0,X1=XR
def lat(a,b,d0,gr):
    r=[a];d=d0
    while r[-1]<b:r.append(r[-1]+d);d*=gr
    r[-1]=b;return np.array(r)
gx=np.arange(X0,X1,.045 if MODE=='anim' or SC>=60 else .06);cw=2.3;gv=np.arange(-cw,cw+.001,cw/50)
xx,vv=np.meshgrid(gx,gv);yy=vv+path(xx);hb=base(xx,yy);strip=mesh('strip',np.stack([xx,yy,hb],-1).reshape(-1,3),gridF(len(gx),len(gv)));strip.data.materials.append(SNOW)
gs=gx
for s in(-1,1):
    l=lat(gv[-1],60,cw/50,1.022)*s;x2,v2=np.meshgrid(gs,l);y2=v2+path(x2);h2=base(x2,y2);F=gridF(len(gs),len(l));o=mesh('side',np.stack([x2,y2,h2],-1).reshape(-1,3),F if s>0 else F[:,::-1]);o.data.materials.append(SNOW)
# ---------- far land ----------
def farland():
    n=1100;u=np.linspace(-1,1,n);gx_=np.sign(u)*(np.abs(u)**2.2)*2600;X,Y=np.meshgrid(gx_,gx_);d=np.hypot(X,Y);H=(fbm(X*.035,Y*.035,3)-.5)*1.1*ss(3,30,np.abs(Y-path(X)))-.35*ss(75,50,np.maximum(np.abs(X-(X0+X1)/2)*.8,np.abs(Y)))
    R=0;a=1;fx,fy=X*.0016+5,Y*.0016+3
    wx,wy=fbm(fx*2,fy*2,4)-.5,fbm(fx*2+9,fy*2+4,4)-.5
    R=1.15*fbm(fx*.8+wx*.5,fy*.8+wy*.5,3)
    for i in range(6):
        r=1-np.sqrt((2*vn(fx*1.6+wx*.7+i*7,fy*1.6+wy*.7+i*3)-1)**2+.012);R=R+a*.42*r*np.clip(R,0,1);a*=.42;fx*=2.07;fy*=2.07
    H=H+ss(*MTN['ring'],d)*(R*MTN['h']-MTN['off'])+(fbm(X*.012,Y*.012,4)-.5)*7*ss(90,400,d)
    F=gridF(n,n)
    cx=X[:-1,:-1].ravel();cy=Y[:-1,:-1].ravel();keep=~((cx>X0+6)&(cx<X1-9)&(np.abs(cy)<50));o=mesh('far',np.stack([X,Y,H],-1).reshape(-1,3),F[keep])
    k=N('far');ge=k.n('ShaderNodeNewGeometry');P=ge.outputs['Position'];sp=k.n('ShaderNodeSeparateXYZ');k.l(ge.outputs['Normal'],sp.inputs[0]);pz=k.n('ShaderNodeSeparateXYZ');k.l(P,pz.inputs[0])
    n1=k.noise(P,.035,9,.68,(1,1,2.2));n2=k.noise(P,.35,6,.7,(1,1,3))
    # bare rock on steep, wind-scoured ground; more of it the higher it goes
    v=k.math('ADD',k.math('ADD',k.math('MULTIPLY',n1,1.0),k.math('MULTIPLY',n2,.35)),k.math('MULTIPLY',k.math('SUBTRACT',1.,sp.outputs[2]),1.0));hi=k.math('MULTIPLY',k.ramp(pz.outputs[2],2.,40.),.17)
    f=k.ramp(k.math('ADD',v,hi),MTN['rk'],MTN['rk']+.09);col=k.mix(f,SNOWC,(.055,.06,.068))
    if REEL=='B':   # cloud shadow lying over the hills
        cs=k.math('MULTIPLY',k.ramp(k.noise(P,.0016,3,.5),.26,.48),k.ramp(pz.outputs[2],3.,24.));col=k.mix(k.math('MULTIPLY',cs,.62),col,(.085,.17,.27))
    b=k.n('ShaderNodeBsdfDiffuse');k.l(col,b.inputs[0]);bu=k.n('ShaderNodeBump');bu.inputs['Strength'].default_value=.5;bu.inputs['Distance'].default_value=2.;k.l(k.noise(P,.16,7,.65),bu.inputs['Height']);k.l(bu.outputs[0],b.inputs['Normal']);k.l(b.outputs[0],k.o.inputs[0]);o.data.materials.append(k.m)
farland()
# ---------- rocks ----------
RK=[]
for a in['boulder_01','namaqualand_boulder_02','namaqualand_boulder_03','namaqualand_boulder_04','namaqualand_boulder_05','namaqualand_boulder_06','rock_07','rock_09']:
    pre=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=PH+a+'/'+a+'.gltf')
    for o in set(bpy.data.objects)-pre:
        if o.type!='MESH':bpy.data.objects.remove(o);continue
        me=o.data;me.transform(o.matrix_world);v=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',v);v=v.reshape(-1,3);c=(v.min(0)+v.max(0))/2;s=(v.max(0)-v.min(0)).max();v=(v-c)/s;me.vertices.foreach_set('co',v.ravel());me.update();
        for m in me.materials:
            if not m.get('ok'):rockify(m);m['ok']=1
        RK.append((me,float(v[:,2].min()),float(v[:,2].max())));bpy.data.objects.remove(o)
def put(x,y,s,i=None):
    me,lo,hi=RK[rng.integers(len(RK)) if i is None else i%len(RK)];o=bpy.data.objects.new('rk',me);C.objects.link(o);z=float(base(np.array([x]),np.array([y]))[0]);o.location=(x,y,z+s*(-lo-(hi-lo)*rng.uniform(.18,.42)));o.scale=(s*rng.uniform(.8,1.25),s*rng.uniform(.8,1.2),s*rng.uniform(.75,1.05));o.rotation_euler=(rng.uniform(-.25,.25),rng.uniform(-.25,.25),rng.uniform(0,6.3))
rocks(put,rng,path)
# ---------- light ----------
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;t=w.node_tree;bg=t.nodes['Background'];L=LIGHT[REEL];tc=t.nodes.new('ShaderNodeTexCoord');sp=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(tc.outputs['Generated'],sp.inputs[0]);cr=t.nodes.new('ShaderNodeValToRGB');t.links.new(sp.outputs[2],cr.inputs[0]);e=cr.color_ramp.elements;e[0].position=0;e[0].color=(*L['hor'],1);e[1].position=1;e[1].color=(*L['top'],1);q=e.new(.18);q.color=(*L['mid'],1)
no=t.nodes.new('ShaderNodeTexNoise');mp=t.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1,1,4.5);t.links.new(tc.outputs['Generated'],mp.inputs[0]);t.links.new(mp.outputs[0],no.inputs['Vector']);no.inputs['Scale'].default_value=2.2;no.inputs['Detail'].default_value=8;mr=t.nodes.new('ShaderNodeMapRange');t.links.new(no.outputs[0],mr.inputs[0]);mr.inputs[1].default_value=.3;mr.inputs[2].default_value=.7;mr.inputs[3].default_value=1-L['cl'];mr.inputs[4].default_value=1+L['cl'];mu=t.nodes.new('ShaderNodeVectorMath');mu.operation='SCALE';t.links.new(cr.outputs[0],mu.inputs[0]);t.links.new(mr.outputs[0],mu.inputs['Scale']);t.links.new(mu.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=L['sky']
sl=bpy.data.lights.new('sun','SUN');so=bpy.data.objects.new('sun',sl);C.objects.link(so);sl.energy=L['sun'];sl.angle=L['ang'];sl.color=L['sc'];so.rotation_euler=Vector(L['dir']).to_track_quat('Z','Y').to_euler()
# ---------- camera and render ----------
cd=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cd);C.objects.link(co);S.camera=co;cd.sensor_fit='VERTICAL';cd.clip_end=6000;cd.clip_start=.05;cd.dof.use_dof=True
R=S.render;R.engine='CYCLES';R.resolution_x,R.resolution_y,R.resolution_percentage=1080,1920,SC;R.fps=24;cy=S.cycles;cy.device='CPU';cy.samples=SPP;cy.use_adaptive_sampling=True;cy.adaptive_threshold=.03;cy.max_bounces=6;cy.diffuse_bounces=2;cy.glossy_bounces=3;cy.transparent_max_bounces=12;cy.transmission_bounces=2;cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE';cy.denoising_input_passes='RGB_ALBEDO_NORMAL';cy.sample_clamp_indirect=4;cy.sample_clamp_direct=60;cy.caustics_reflective=cy.caustics_refractive=False
R.use_motion_blur=True;R.motion_blur_shutter=.5;R.use_persistent_data=True;R.threads_mode='FIXED';R.threads=4
S.view_settings.view_transform='Raw';vl=S.view_layers[0];vl.use_pass_z=True;im=R.image_settings
try:im.media_type='MULTI_LAYER_IMAGE'
except Exception:pass
im.file_format='OPEN_EXR_MULTILAYER';im.color_depth='16';im.exr_codec='ZIPS'
def key(o,f):o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_euler',frame=f)
def pose(f,k):
    s=shot(REEL,f/24,k);c=s['car'];car.location=c[:3];car.rotation_euler=c[3:];
    for w_,r in zip(wheels,s['wheel']):w_.rotation_euler=(0,r,0)
    co.location=s['eye'];co.rotation_euler=s['rot'];cd.angle=s['fov'];cd.dof.focus_distance=s['focus'];cd.dof.aperture_fstop=s['fstop'];return s
for o in(car,co,*wheels):o.rotation_mode='XYZ'
list_=FR if FR else [f for f in range(N_FR) if f%WN==WI]
for f in list_:
    o_=OUT+'/%04d.exr'%f
    if os.path.exists(o_) and not FR:continue
    t0=time.time()
    for o in(car,co,*wheels):o.animation_data_clear()
    for df in(-1,0,1):
        s=pose(f+df,cutof(REEL,f))   # same shot either side, so blur never reaches across a cut
        for o in(car,co,*wheels):key(o,f+df)
    for o in(car,co,*wheels):
        a=o.animation_data.action
        try:cs=a.fcurves
        except AttributeError:cs=a.layers[0].strips[0].channelbags[0].fcurves
        for c_ in cs:
            for kp in c_.keyframe_points:kp.interpolation='LINEAR'
    S.frame_set(f);s=pose(f,cutof(REEL,f));
    h=tracks(xx,yy,hb,s['xc']);strip.data.vertices.foreach_set('co',np.stack([xx,yy,h],-1).astype(np.float32).ravel());strip.data.update()
    R.motion_blur_shutter=.5
    R.filepath=o_+'.tmp.exr';bpy.ops.render.render(write_still=True);os.replace(o_+'.tmp.exr',o_);print('FR',f,round(time.time()-t0,1),flush=True)
