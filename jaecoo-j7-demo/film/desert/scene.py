# bv/bin/python scene.py <D> <mode still|anim> <scale%> <samples> <outdir> <worker> <workers> [frames f,f,..]
import bpy,sys,json,base64,os,math,time
import numpy as np
from mathutils import Vector,Matrix,Euler
D=os.path.dirname(os.path.abspath(__file__))+'/';PH=D+'../ph/'
REEL,MODE,SC,SPP,OUT,WI,WN=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),sys.argv[5],int(sys.argv[6]),int(sys.argv[7])
FR=[int(x) for x in sys.argv[8].split(',')] if len(sys.argv)>8 else None
os.makedirs(OUT,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;C=S.collection
from shots import *
rng=np.random.default_rng(11)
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
def dunes(x,y):
    """wind-built dunes either side of a flat corridor: long windward face, sharp crest, short slip face"""
    v=np.abs(y-path(x));wx=(fbm(x*.006+3,y*.006,3)-.5)*90;wy=(fbm(x*.005+40,y*.005+9,3)-.5)*70
    def ridge(L,ang,o):
        c,s_=np.cos(ang),np.sin(ang);p=((x+wx)*c+(y+wy)*s_)/L+o+(fbm(x*.9/L+o,y*.9/L,2)-.5)*1.1;u=p-np.floor(p);k=.74;h=np.where(u<k,(u/k)**1.35,np.clip((1-u)/(1-k),0,1));return h*(.35+.9*fbm(x*.7/L+o*3,y*.7/L,2))
    h=ridge(62,1.05,.3)*7.5*ss(16,70,v)+ridge(190,.75,.1)*26*ss(60,230,v)+ridge(480,1.2,.6)*70*ss(260,900,v)
    return h
def base(x,y):
    v=np.abs(y-path(x));h=(fbm(x*.035,y*.035,3)-.5)*1.4*ss(5,26,v)+(fbm(x*.16,y*.22,4)-.5)*(.07+.30*ss(2.6,8,v))
    w=fbm(x*.5+fbm(x*.3,y*.3,2)*2,y*1.1,4);h+=ss(.5,.75,w)*.035*ss(1.2,3.,v)
    return h+(fbm(x*2.3,y*3.1,3)-.5)*.018+dunes(x,y)
SINK=.035
def tracks(x,y,h,xc):
    """tyre ruts behind the car, whose centre is at path position xc"""
    v=y-path(x);b=ss(.0,.25,(xc+1.33+.10)-x)
    n=fbm(x*7,y*7,3)-.5;n2=fbm(x*2.2,y*9,3)-.5;r=0*x
    for c in(-.80,.80):
        d=np.abs(v-c+n2*.05);r+=-(SINK+.008*np.sin(x*2*np.pi/.07)*ss(.13,.06,d))*ss(.18,.105,d)+(.012+.06*n)*np.exp(-((d-.25)/.10)**2)
    return h+r*b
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
SAND=(.60,.375,.20);DUST=(.60,.42,.265)
def sandmat(name,fine=True):
    k=N(name);g=k.n('ShaderNodeNewGeometry').outputs['Position'];b=k.n('ShaderNodeBsdfPrincipled');b.inputs['Roughness'].default_value=.85;b.inputs['Specular IOR Level'].default_value=.12
    c=k.noise(g,.11,4,.6);c2=k.noise(g,1.7,6,.7);gr=k.noise(g,60,3,.7)
    col=k.mix(k.ramp(c,.3,.7),(.52,.315,.165),(.66,.43,.245));col=k.mix(k.math('MULTIPLY',k.ramp(c2,.52,.72),.45),col,(.40,.235,.125));col=k.mix(k.math('MULTIPLY',k.ramp(gr,.60,.74),.5),col,(.26,.16,.095));k.l(col,b.inputs['Base Color'])
    # wind ripples: crests every 11 cm, wandering and forking
    mp=k.n('ShaderNodeMapping');mp.inputs['Rotation'].default_value=(0,0,.5);k.l(g,mp.inputs[0]);wv=k.n('ShaderNodeTexWave',wave_type='BANDS',bands_direction='X',wave_profile='SIN');wv.inputs['Scale'].default_value=2.7;wv.inputs['Distortion'].default_value=5.5;wv.inputs['Detail'].default_value=3;wv.inputs['Detail Scale'].default_value=.35;k.l(mp.outputs[0],wv.inputs[0])
    am=k.ramp(k.noise(g,.5,3),.38,.62);h=k.math('ADD',k.math('MULTIPLY',k.math('MULTIPLY',wv.outputs[1],am),.014),k.math('ADD',k.math('MULTIPLY',k.noise(g,38,5,.75),.008),k.math('MULTIPLY',k.noise(g,7,4,.6),.022)))
    q=k.n('ShaderNodeBump');q.inputs['Strength'].default_value=.75;q.inputs['Distance'].default_value=1.;k.l(h,q.inputs['Height']);k.l(q.outputs[0],b.inputs['Normal']);k.l(b.outputs[0],k.o.inputs[0]);return k.m
SNOW=sandmat('sand')
def rockify(m):
    """scanned rock: warmed up, with sand lying on the tops"""
    t=m.node_tree;b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED');k=N.__new__(N);k.m=m;k.t=t
    src=b.inputs['Base Color'].links[0].from_socket if b.inputs['Base Color'].links else None;hs=k.n('ShaderNodeHueSaturation');hs.inputs['Saturation'].default_value=.8;hs.inputs['Value'].default_value=.62
    if src:k.l(src,hs.inputs['Color'])
    wm=k.n('ShaderNodeMixRGB',blend_type='MULTIPLY');wm.inputs[0].default_value=.8;wm.inputs[2].default_value=(1,.74,.53,1);k.l(hs.outputs[0],wm.inputs[1])
    ge=k.n('ShaderNodeNewGeometry');sp=k.n('ShaderNodeSeparateXYZ');k.l(ge.outputs['Normal'],sp.inputs[0]);n=k.noise(ge.outputs['Position'],5.,6,.65)
    f=k.ramp(k.math('ADD',sp.outputs[2],k.math('MULTIPLY',k.math('SUBTRACT',n,.5),1.5)),.72,1.05);k.l(k.mix(f,wm.outputs[0],SAND),b.inputs['Base Color']);b.inputs['Roughness'].default_value=.85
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
            tr=k.n('ShaderNodeBsdfTransparent');tr.inputs[0].default_value={'glass':(.075,.085,.085,1),'privacy':(.03,.033,.035,1),'lens':(.93,.94,.95,1),'lensR':(.55,.03,.03,1),'panoglass':(.10,.12,.13,1)}[nm];gl=k.n('ShaderNodeBsdfGlossy');gl.inputs['Roughness'].default_value=.015;fr=k.n('ShaderNodeFresnel');fr.inputs[0].default_value=1.5;mx=k.n('ShaderNodeMixShader');k.l(fr.outputs[0],mx.inputs[0]);k.l(tr.outputs[0],mx.inputs[1]);k.l(gl.outputs[0],mx.inputs[2]);sh=mx.outputs[0]
        elif m['op']<1:
            tr=k.n('ShaderNodeBsdfTransparent');mx=k.n('ShaderNodeMixShader');mx.inputs[0].default_value=m['op'];k.l(tr.outputs[0],mx.inputs[1]);k.l(sh,mx.inputs[2]);sh=mx.outputs[0]
        if nm not in('leather','soft','headliner','carpet','ambient','piping','stitch','perf','mirror','wood','trim','ledW'):
            sn=k.n('ShaderNodeSeparateXYZ');k.l(ge.outputs['Normal'],sn.inputs[0]);sp=k.n('ShaderNodeSeparateXYZ');k.l(P,sp.inputs[0]);nz,z,x=sn.outputs[2],sp.outputs[2],sp.outputs[0]
            big=k.noise(P,2.1,5,.62,(.45,1.5,1));fi=k.noise(P,26,5,.75);nn=k.math('ADD',k.math('MULTIPLY',big,.68),k.math('MULTIPLY',fi,.32))
            top=k.math('MULTIPLY',k.math('MULTIPLY',k.ramp(nz,.3,.95),k.ramp(nn,.36,.70)),.22)                              # lying on roof and bonnet
            lo=k.math('MULTIPLY',k.ramp(z,1.05,.25),.40);sp2=k.noise(P,9,6,.8);low=k.ramp(k.math('ADD',k.math('ADD',k.math('MULTIPLY',sp2,.6),k.math('MULTIPLY',big,.4)),lo),.60,.98)  # thrown up on sills, arches, bumper
            f=k.math('MAXIMUM',top,low)
            if nm in('glass','privacy','lens','lensR','panoglass'):f=k.math('MULTIPLY',k.math('MAXIMUM',top,k.math('MULTIPLY',low,.35)),.55 if nm!='panoglass' else .85)
            if nm=='rubber':f=k.math('ADD',k.math('MULTIPLY',f,.5),.22)
            sb=k.n('ShaderNodeBsdfPrincipled');sb.inputs['Base Color'].default_value=(*DUST,1);sb.inputs['Roughness'].default_value=.9;bu=k.n('ShaderNodeBump');bu.inputs['Strength'].default_value=.25;bu.inputs['Distance'].default_value=.006;k.l(fi,bu.inputs['Height']);k.l(bu.outputs[0],sb.inputs['Normal'])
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
car,wheels=carbuild(((.006,.0065,.007),.35))
# ---------- terrain ----------
X0,X1=-150.,1560.
def lat(a,b,d0,gr,mx=9):
    r=[a];d=d0
    while r[-1]<b:r.append(r[-1]+d);d=min(d*gr,mx)
    r[-1]=b;return np.array(r)
def xs(f,c):return np.concatenate([np.arange(X0,XS-9,c),np.arange(XS-9,XE+16,f),np.arange(XE+16,X1,c)])   # fine only where time nearly stops
gx=xs(.04,.20);cw=2.6;gv=np.arange(-cw,cw+.001,cw/56)
xx,vv=np.meshgrid(gx,gv);yy=vv+path(xx);hb=base(xx,yy);strip=mesh('strip',np.stack([xx,yy,hb],-1).reshape(-1,3),gridF(len(gx),len(gv)));strip.data.materials.append(SNOW)
gs=xs(.07,.6)
for s in(-1,1):
    l=lat(gv[-1],240,cw/56,1.03,1.6)*s;x2,v2=np.meshgrid(gs,l);y2=v2+path(x2);h2=base(x2,y2)
    h2[0]=np.interp(gs,gx,hb[-1 if s>0 else 0]);F=gridF(len(gs),len(l));o=mesh('side',np.stack([x2,y2,h2],-1).reshape(-1,3),F if s>0 else F[:,::-1]);o.data.materials.append(SNOW)
def farland():
    n=1000;u=np.linspace(-1,1,n);g=u*1900+np.sign(u)*np.abs(u)**4*3600;X,Y=np.meshgrid(g+700,g);v=np.abs(Y-path(X));ins=(X>X0)&(X<X1);H=base(X,Y)
    d=np.hypot(X-700,Y);R=fbm(X*.0011+5,Y*.0011+3,6);H=H+ss(2300,4300,d)*(ss(.42,.62,R)*330+R*60)            # far tablelands
    H=np.where(ins&(v<255),H-.6,H);cx,cv,ci=X[:-1,:-1].ravel(),v[:-1,:-1].ravel(),0;keep=~((cx>X0+15)&(cx<X1-25)&(cv<215));o=mesh('far',np.stack([X,Y,H],-1).reshape(-1,3),gridF(n,n)[keep]);o.data.materials.append(SNOW)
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
EY=np.array([list(shot(q/8)['eye']) for q in range(N_FR*8)]);EY=EY[np.argsort(EY[:,0])];EYX=EY[:,0]
print('CLEAR ground',(EY[:,2]-base(EY[:,0],EY[:,1])).min())
def put(x,y,s,i=None,L=RK,sink=(.18,.42)):
    j=max(np.searchsorted(EYX,x-3)-1,0);e_=EY[j:np.searchsorted(EYX,x+3)+1]
    if len(e_) and ((np.hypot(e_[:,0]-x,e_[:,1]-y)<s*.75+.55)&(e_[:,2]<s*1.1+.5)).any():return     # keep the drone's line clear
    if XS-11<x<XE+12 and s>.32 and abs(y-float(path(x)))<10.3:return          # and nothing between it and the car on the orbit
    me,lo,hi=L[rng.integers(len(L)) if i is None else i%len(L)];o=bpy.data.objects.new('rk',me);C.objects.link(o);z=float(base(np.array([x]),np.array([y]))[0]);q=rng.uniform(*sink);o.location=(x,y,z+s*(-lo-(hi-lo)*q));o.scale=(s*rng.uniform(.8,1.25),s*rng.uniform(.8,1.2),s*rng.uniform(.75,1.05));t_=.25 if L is RK else .06;o.rotation_euler=(rng.uniform(-t_,t_),rng.uniform(-t_,t_),rng.uniform(0,6.3))
SH=[]
for a in['wild_rooibos_bush','shrub_03','shrub_04','dry_branches_medium_01']:
    pre=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=PH+a+'/'+a+'.gltf')
    for o in set(bpy.data.objects)-pre:
        if o.type!='MESH':bpy.data.objects.remove(o);continue
        me=o.data;me.transform(o.matrix_world);v=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',v);v=v.reshape(-1,3);c=(v.min(0)+v.max(0))/2;c[2]=v[:,2].min();sz=(v.max(0)-v.min(0)).max();v=(v-c)/sz;me.vertices.foreach_set('co',v.ravel());me.update()
        for m in me.materials:      # parched: pull the greens to straw
            if m.get('ok'):continue
            m['ok']=1;t=m.node_tree;b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED');L_=b.inputs['Base Color'].links
            if L_:
                src=L_[0].from_socket;h=t.nodes.new('ShaderNodeHueSaturation');h.inputs['Saturation'].default_value=.45;h.inputs['Value'].default_value=2.6;t.links.new(src,h.inputs['Color']);w_=t.nodes.new('ShaderNodeMixRGB');w_.blend_type='MULTIPLY';w_.inputs[0].default_value=1;w_.inputs[2].default_value=(1,.74,.46,1);t.links.new(h.outputs[0],w_.inputs[1]);t.links.new(w_.outputs[0],b.inputs['Base Color'])
        print(a,len(me.polygons));SH.append((me,0.,float(v[:,2].max())));bpy.data.objects.remove(o)
def side(a,b,p):return rng.choice([-1,1])*(a+rng.random()**p*(b-a))
for i in range(9000):x=rng.uniform(X0,X1);put(x,float(path(x))+side(2.9,15,1.4),.06+.36*rng.random()**4)
for i in range(1500):x=rng.uniform(X0,X1);put(x,float(path(x))+side(8.5,60,1.4),.3+1.9*rng.random()**4)
for i in range(2600):x=rng.uniform(X0,X1);put(x,float(path(x))+side(6.9,40,1.5),.35+.85*rng.random()**1.5,None,SH,(.0,.06))
for i in range(900):x=rng.uniform(XS-8,XE+14);put(x,float(path(x))+side(1.3,9,1.1),.015+.07*rng.random()**3)     # gravel where the shot slows down
for x,v,q in((XS-7,12.6,1.7),(XS+6,-13.2,2.1),(XS+15,12.,2.3),(XE+9,-12.8,1.5)):put(x,float(path(x))+v,q)
# stones flung by the tyres: real geometry, only while time is slow enough to see them
ico=[]
for i in range(8):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1);o=bpy.context.object;v=np.array([x.co[:] for x in o.data.vertices]);F=np.array([p.vertices[:] for p in o.data.polygons]);r_=np.random.default_rng(i);n_=r_.normal(size=(7,3));n_/=np.linalg.norm(n_,axis=1)[:,None]
    for a_ in n_:d_=v@a_;v-=np.maximum(d_-r_.uniform(.45,.8),0)[:,None]*a_
    ico.append((v*r_.uniform(.7,1.2,3),F));bpy.data.objects.remove(o)
chunk=bpy.data.objects.new('chunks',bpy.data.meshes.new('chunks'));C.objects.link(chunk);CM=sandmat('chunk')
def chunks(s):
    old=chunk.data;k=float(ss(.55,.12,s['rate']))
    if k<=0:chunk.hide_render=True;return
    chunk.hide_render=False;Q=where(born(s['w'],'chunk'),s['w'],'chunk');e=np.array(s['eye']);d=np.linalg.norm(Q[:,:3]-e,axis=1);Q=Q[(Q[:,3]<1)&(Q[:,2]>.0)&(d>.75)&(np.hypot(Q[:,0]-s['xc'],Q[:,1]-s['P'][1])<16)];V_=[];F_=[];n=0
    for q in Q:
        v,F=ico[int(q[4]*7919)%8];U=q[4:];sz=(.004+.021*U[5]**4)*k;w_=s['w']*(U[6]*60-30)+U[0]*9;R_=Euler((w_,w_*.7+U[1]*6,U[2]*6)).to_matrix();V_.append(v@np.array(R_).T*sz+q[:3]);F_.append(F+n);n+=len(v)
    me=bpy.data.meshes.new('chunks');V_=np.concatenate(V_);F_=np.concatenate(F_);me.vertices.add(len(V_));me.vertices.foreach_set('co',V_.astype(np.float32).ravel());me.loops.add(F_.size);me.loops.foreach_set('vertex_index',F_.ravel().astype(np.int32));me.polygons.add(len(F_));me.polygons.foreach_set('loop_start',np.arange(0,F_.size,3,dtype=np.int32));me.update(calc_edges=True);me.materials.append(CM);chunk.data=me;bpy.data.meshes.remove(old)
# ---------- light ----------
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;t=w.node_tree;bg=t.nodes['Background'];tc=t.nodes.new('ShaderNodeTexCoord');mp=t.nodes.new('ShaderNodeMapping');mp.inputs['Rotation'].default_value=(0,0,2.2736-SUN_AZ)
en=t.nodes.new('ShaderNodeTexEnvironment');en.image=bpy.data.images.load(PH+'hdri/table_mountain_2_puresky.hdr');cl=t.nodes.new('ShaderNodeVectorMath');cl.operation='MINIMUM';cl.inputs[1].default_value=(9,8.2,6.6);wm=t.nodes.new('ShaderNodeVectorMath');wm.operation='MULTIPLY';wm.inputs[1].default_value=(1.10,1.0,.88)
t.links.new(tc.outputs['Generated'],mp.inputs[0]);t.links.new(mp.outputs[0],en.inputs[0]);t.links.new(en.outputs[0],cl.inputs[0]);t.links.new(cl.outputs[0],wm.inputs[0]);t.links.new(wm.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=2.1
sl=bpy.data.lights.new('sun','SUN');so=bpy.data.objects.new('sun',sl);C.objects.link(so);sl.energy=5.2;sl.angle=.012;sl.color=(1,.77,.50);so.rotation_euler=Vector(SUN).to_track_quat('Z','Y').to_euler()
# ---------- camera and render ----------
cd=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cd);C.objects.link(co);S.camera=co;cd.sensor_fit='VERTICAL';cd.clip_end=6000;cd.clip_start=.05;cd.dof.use_dof=True
R=S.render;R.engine='CYCLES';R.resolution_x,R.resolution_y,R.resolution_percentage=1080,1920,SC;R.fps=24;cy=S.cycles;cy.device='CPU';cy.samples=SPP;cy.use_adaptive_sampling=True;cy.adaptive_threshold=.03;cy.max_bounces=6;cy.diffuse_bounces=2;cy.glossy_bounces=3;cy.transparent_max_bounces=12;cy.transmission_bounces=2;cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE';cy.denoising_input_passes='RGB_ALBEDO_NORMAL';cy.sample_clamp_indirect=4;cy.sample_clamp_direct=60;cy.caustics_reflective=cy.caustics_refractive=False
R.use_motion_blur=True;R.use_persistent_data=True;R.threads_mode='FIXED';R.threads=4
S.view_settings.view_transform='Raw';vl=S.view_layers[0];vl.use_pass_z=True;im=R.image_settings
try:im.media_type='MULTI_LAYER_IMAGE'
except Exception:pass
im.file_format='OPEN_EXR_MULTILAYER';im.color_depth='16';im.exr_codec='ZIPS'
def key(o,f):o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_quaternion' if o.rotation_mode=='QUATERNION' else 'rotation_euler',frame=f)
def pose(f,df=0,lq=None):
    s=shot(f+df);c=s['car'];car.location=c[:3];car.rotation_euler=c[3:];w0=shot(f)['wheel'] if df else s['wheel'];d=min(max(s['wheel']-w0,-2.5),2.5)   # past a third of a turn the blur is complete; keep it solvable
    for w_ in wheels:w_.rotation_euler=(0,(w0%6.283185)+d,0)
    q=s['rot']
    if lq is not None and q.dot(lq)<0:q=-q
    co.location=s['eye'];co.rotation_quaternion=q;cd.angle=s['fov'];cd.dof.focus_distance=s['focus'];cd.dof.aperture_fstop=s['fstop'];return s
car.rotation_mode='XYZ';co.rotation_mode='QUATERNION'
for o in wheels:o.rotation_mode='XYZ'
for f in(FR if FR else [f for f in [*range(0,N_FR,4),*range(2,N_FR,4),*range(1,N_FR,2)] if f%WN==WI]):
    o_=OUT+'/%04d.exr'%f
    if os.path.exists(o_) and not FR:continue
    t0=time.time();lq=None
    for o in(car,co,*wheels):o.animation_data_clear()
    for df in(-1,0,1):
        s=pose(f,df,lq);lq=co.rotation_quaternion.copy()
        for o in(car,co,*wheels):key(o,f+df)
    for o in(car,co,*wheels):
        a=o.animation_data.action
        try:cs=a.fcurves
        except AttributeError:cs=a.layers[0].strips[0].channelbags[0].fcurves
        for c_ in cs:
            for kp in c_.keyframe_points:kp.interpolation='LINEAR'
    S.frame_set(f);s=shot(f);cd.angle=s['fov'];cd.dof.focus_distance=s['focus'];cd.dof.aperture_fstop=s['fstop'];chunks(s);cy.samples=SPP if s['rate']>.3 else int(SPP*1.6)
    a_=np.abs(gx-s['xc'])<90;h=hb.copy();h[:,a_]=tracks(xx[:,a_],yy[:,a_],hb[:,a_],s['xc']);strip.data.vertices.foreach_set('co',np.stack([xx,yy,h],-1).astype(np.float32).ravel());strip.data.update()
    R.motion_blur_shutter=shutter(s['rate']);R.motion_blur_position='START'
    R.filepath=o_+'.tmp.exr';bpy.ops.render.render(write_still=True);os.replace(o_+'.tmp.exr',o_);print('FR',f,round(time.time()-t0,1),flush=True)
