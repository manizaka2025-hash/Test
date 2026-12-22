"""Builds scene.blend.  python build.py OUT.blend [quality 0..1]"""
import sys,time,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np
from mathutils import Matrix,Vector
from sdf import *
import heads as H,bodies as B,groom as G,motion as M
OUT=sys.argv[1];Q=float(sys.argv[2]) if len(sys.argv)>2 else 1.
rng=np.random.default_rng(7);t0=time.time()
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;col=sc.collection
def link(n,d,par=None):
    o=bpy.data.objects.new(n,d);col.objects.link(o)
    if par: o.parent=par
    return o
# ------------------------------------------------------------ materials
def mat(name,base=(.8,.8,.8),rough=.5,attr=None,**kw):
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*base,1);b.inputs['Roughness'].default_value=rough
    for k,v in kw.items(): b.inputs[k.replace('_',' ')].default_value=v
    if attr: a=nt.nodes.new('ShaderNodeAttribute');a.attribute_name=attr;nt.links.new(a.outputs['Color'],b.inputs['Base Color'])
    return m,nt,b
def bump(nt,b,sock,strength,dist):
    n=nt.nodes.new('ShaderNodeBump');n.inputs['Strength'].default_value=strength;n.inputs['Distance'].default_value=dist;nt.links.new(sock,n.inputs['Height']);nt.links.new(n.outputs[0],b.inputs['Normal'])
def math(nt,op,a,b=None):
    n=nt.nodes.new('ShaderNodeMath');n.operation=op
    for i,x in enumerate((a,b)):
        if x is None: continue
        if isinstance(x,(int,float)): n.inputs[i].default_value=x
        else: nt.links.new(x,n.inputs[i])
    return n.outputs[0]
def nz(nt,scale,vec=None,detail=2):
    n=nt.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail
    if vec: nt.links.new(vec,n.inputs['Vector'])
    return n.outputs[0]
def uvw(nt,name='kuv'):
    a=nt.nodes.new('ShaderNodeAttribute');a.attribute_name=name;return a.outputs['Vector']
def skin(name,rad):
    m,nt,b=mat(name,rough=.43,attr='col',Subsurface_Weight=.22,Subsurface_Scale=rad,Coat_Weight=.10,Coat_Roughness=.32)
    b.inputs['Subsurface Radius'].default_value=(1.,.32,.16);b.inputs['Specular IOR Level'].default_value=.45
    v=uvw(nt,'rest'); bump(nt,b,nz(nt,900,v,1),.10,.0006); return m
def knitm(name,w,h,depth):
    """V-shaped stockinette stitches driven by limb-aligned coordinates"""
    m,nt,b=mat(name,rough=.85,attr='col',Sheen_Weight=.35,Sheen_Roughness=.4)
    s=nt.nodes.new('ShaderNodeSeparateXYZ');nt.links.new(uvw(nt),s.inputs[0])
    u=math(nt,'MULTIPLY',s.outputs[0],1/w);v=math(nt,'MULTIPLY',s.outputs[1],1/h)
    fu=math(nt,'ABSOLUTE',math(nt,'SUBTRACT',math(nt,'FRACT',u),.5))              # 0 centre ..0.5 edge
    ph=math(nt,'FRACT',math(nt,'SUBTRACT',v,math(nt,'MULTIPLY',fu,1.5)))
    st=math(nt,'SINE',math(nt,'MULTIPLY',ph,np.pi)); cu=math(nt,'SINE',math(nt,'MULTIPLY',fu,2*np.pi))
    ht=math(nt,'MULTIPLY',math(nt,'POWER',st,.6),math(nt,'POWER',math(nt,'MAXIMUM',cu,.0),.6)); bump(nt,b,ht,.9,depth)
    a=[n for n in nt.nodes if n.type=='ATTRIBUTE' and n.attribute_name=='col'][0]
    mx=nt.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1
    r=math(nt,'ADD',math(nt,'MULTIPLY',ht,.6),.5);nt.links.new(a.outputs['Color'],mx.inputs[6]);nt.links.new(r,mx.inputs[7]);nt.links.new(mx.outputs[2],b.inputs['Base Color']);return m
def twill(name,scale,dist,rough=.8,var=.35):
    m,nt,b=mat(name,rough=rough,attr='col',Sheen_Weight=.15); v=uvw(nt,'rest')
    w=nt.nodes.new('ShaderNodeTexWave');w.bands_direction='DIAGONAL';w.inputs['Scale'].default_value=scale;nt.links.new(v,w.inputs['Vector'])
    n=nz(nt,55,v,4); bump(nt,b,math(nt,'ADD',math(nt,'MULTIPLY',w.outputs['Fac'],.5),n),.5,dist)
    a=[x for x in nt.nodes if x.type=='ATTRIBUTE' and x.attribute_name=='col'][0]
    mx=nt.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1
    r=math(nt,'ADD',math(nt,'MULTIPLY',n,var*2),1-var);nt.links.new(a.outputs['Color'],mx.inputs[6]);nt.links.new(r,mx.inputs[7]);nt.links.new(mx.outputs[2],b.inputs['Base Color']);return m
def hairm(name,c1,c2,rough=.50,spec=.32):
    m,nt,b=mat(name,rough=rough);b.inputs['Specular IOR Level'].default_value=spec
    i=nt.nodes.new('ShaderNodeHairInfo');r=nt.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(*c1,1);r.color_ramp.elements[1].color=(*c2,1)
    f=math(nt,'ADD',math(nt,'MULTIPLY',i.outputs['Random'],.65),math(nt,'MULTIPLY',i.outputs['Intercept'],.35));nt.links.new(f,r.inputs[0]);nt.links.new(r.outputs[0],b.inputs['Base Color'])
    b.inputs['Sheen Weight'].default_value=.0; return m
# ------------------------------------------------------------ mesh helpers
def me(name,v,f,mats,c=None,uv=None,rest=None,smooth_=True,par=None):
    m=bpy.data.meshes.new(name);m.from_pydata(np.asarray(v).tolist(),[],np.asarray(f).tolist())
    if smooth_: m.shade_smooth()
    if c is not None:
        a=m.attributes.new('col','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.concatenate([c,np.ones((len(v),1))],1).astype('f4').ravel())
    for n,x in(('kuv',uv),('rest',v if rest is None else rest)):
        if x is not None: a=m.attributes.new(n,'FLOAT_VECTOR','POINT');a.data.foreach_set('vector',np.asarray(x,'f4').ravel())
    m.materials.append(mats);return link(name,m,par)
def bind(o,arm,names,W):
    for i,n in enumerate(names):
        g=o.vertex_groups.new(name=n);w=W[:,i];q=np.round(w,2)
        for x in np.unique(q[q>0]): g.add(np.flatnonzero(q==x).tolist(),float(x),'REPLACE')
    m=o.modifiers.new('arm','ARMATURE');m.object=arm
def skey(o,name,v):
    if not o.data.shape_keys: o.shape_key_add(name='Basis',from_mix=False)
    k=o.shape_key_add(name=name,from_mix=False);k.data.foreach_set('co',np.asarray(v,'f4').ravel());k.slider_min=-2;k.slider_max=2;return k
def curves(name,P,r,mt,par=None,tip=.25):
    N,K,_=P.shape;c=bpy.data.hair_curves.new(name);c.add_curves([K]*N)
    c.attributes['position'].data.foreach_set('vector',P.astype('f4').ravel())
    s=np.linspace(0,1,K);rr=np.tile(r*(tip+(1-tip)*(1-s**2.2)),N); a=c.attributes.get('radius') or c.attributes.new('radius','FLOAT','POINT');a.data.foreach_set('value',rr.astype('f4'))
    c.materials.append(mt);return link(name,c,par)
def ribbons(P,r,rng):
    """strands as thin mesh ribbons (so they can carry shape keys)"""
    N,K,_=P.shape;d=G.nrm(P[:,-1]-P[:,0]);s=G.nrm(np.cross(d,rng.normal(size=(N,3))))[:,None]
    w=(r*np.linspace(1,.15,K))[None,:,None];V_=np.stack([P-s*w,P+s*w],2).reshape(-1,3)
    b=(np.arange(N)[:,None]*K+np.arange(K-1)[None])[...,None]*2;f=(b+np.array([0,1,3,2])).reshape(-1,4);return V_,f
def arm_obj(name,Bn):
    a=bpy.data.armatures.new(name);o=link(name,a);bpy.context.view_layer.objects.active=o;bpy.ops.object.mode_set(mode='EDIT')
    for n,(h,t,_) in Bn.items(): b=a.edit_bones.new(n);b.head=h;b.tail=t
    bpy.ops.object.mode_set(mode='OBJECT');o.hide_render=True;a.display_type='STICK';return o
# ------------------------------------------------------------ animation baking
def fc(ad,path,idx,vals,grp=None):
    c=ad.fcurves.new(path,index=idx) if grp is None else ad.fcurves.new(path,index=idx,action_group=grp)
    n=len(vals);c.keyframe_points.add(n);co=np.empty(2*n);co[::2]=np.arange(1,n+1);co[1::2]=vals;c.keyframe_points.foreach_set('co',co);c.keyframe_points.foreach_set('interpolation',[1]*n);c.update()
def act(idb,name):
    idb.animation_data_create();a=bpy.data.actions.new(name);idb.animation_data.action=a;return a
def bake(o,mats_,name=None,path='',ac=None,grp=None):
    mats_=[Matrix(m.tolist()) for m in mats_]; ac=ac or act(o,o.name); L=np.array([m.to_translation() for m in mats_]);q=[m.to_quaternion() for m in mats_]
    for i in range(1,len(q)):
        if q[i].dot(q[i-1])<0:q[i].negate()
    q=np.array(q)
    for i in range(3): fc(ac,path+'location',i,L[:,i],grp)
    for i in range(4): fc(ac,path+'rotation_quaternion',i,q[:,i],grp)
    if not path:o.rotation_mode='QUATERNION'
M.solve();TS=np.arange(M.NF)/M.FPS;PO=[M.pose(t) for t in TS];print('pose',time.time()-t0,flush=True)
def bake_arm(o,Bn,k):
    ac=act(o,o.name)
    for n in Bn:
        R=np.array(o.data.bones[n].matrix_local);Ri=np.linalg.inv(R);o.pose.bones[n].rotation_mode='QUATERNION'
        bake(o,[Ri@p[k][n]@R for p in PO],path=f'pose.bones["{n}"].',ac=ac,grp=n)
# ------------------------------------------------------------ eyes
def eye_mesh(C,iris_in,iris_out):
    er=C['er'];n,k=96,72;th=np.concatenate([np.linspace(0,46,56),np.linspace(48,180,16)]);ph=np.linspace(0,2*np.pi,n,endpoint=False)
    TH,PH=np.meshgrid(np.radians(th),ph,indexing='ij');r=np.ones_like(TH)*er*.985;d=np.degrees(TH);io=40.
    v=np.stack([np.sin(TH)*np.cos(PH),-np.cos(TH),np.sin(TH)*np.sin(PH)],-1)*r[...,None]
    fl=-np.cos(np.radians(io))*er*.985; ins=1-smooth(d,io-2.5,io+.5); conc=fl*(1-.045*np.cos(np.radians(d*90/io)))+0; v[...,1]=v[...,1]*(1-ins)+(conc+ .0)*ins
    fib=.5+.5*np.sin(PH*23+2*np.sin(PH*7))*np.sin(PH*41+1.3);rad=np.clip((d-17)/(io-17),0,1)[...,None]
    c=np.array(iris_in)*(1-rad)+np.array(iris_out)*rad;c=c*(.72+.55*fib[...,None]);c=c*(1-.88*smooth(d,io-6,io-1.)[...,None])
    c=c*smooth(d,17.5,20)[...,None]+.004*(1-smooth(d,17.5,20)[...,None])
    wh=np.array([.86,.83,.80])*np.ones_like(c);wh=wh*(1-.35*smooth(d,50,85)[...,None])+np.array([.75,.33,.27])*.35*smooth(d,50,85)[...,None]
    a=smooth(d,io-.8,io+1.2)[...,None];c=c*(1-a)+wh*a
    f=[[i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j] for i in range(k-1) for j in range(n)]
    v2=np.stack([np.sin(TH)*np.cos(PH),-np.cos(TH)*(1+.05*(1-smooth(d,0,38))),np.sin(TH)*np.sin(PH)],-1)*er*1.0
    return v.reshape(-1,3),f,c.reshape(-1,3),v2.reshape(-1,3)
m_eye,_nt,_b=mat('eye',rough=.35,attr='col');_b.inputs['Subsurface Weight'].default_value=0
m_cor=bpy.data.materials.new('cornea');m_cor.use_nodes=True;nt=m_cor.node_tree;nt.nodes.remove(nt.nodes['Principled BSDF'])
g=nt.nodes.new('ShaderNodeBsdfGlossy');g.inputs['Roughness'].default_value=.03;tr=nt.nodes.new('ShaderNodeBsdfTransparent');mx=nt.nodes.new('ShaderNodeMixShader');fr=nt.nodes.new('ShaderNodeLayerWeight');fr.inputs[0].default_value=.25
nt.links.new(math(nt,'ADD',math(nt,'MULTIPLY',fr.outputs['Fresnel'],.7),.03),mx.inputs[0]);nt.links.new(tr.outputs[0],mx.inputs[1]);nt.links.new(g.outputs[0],mx.inputs[2]);nt.links.new(mx.outputs[0],nt.nodes['Material Output'].inputs[0])
# ------------------------------------------------------------ character
def character(kind):
    dad=kind=='dad';Bn=B.DB if dad else B.GB;S,HC=(B.DS,B.DH) if dad else (B.GS,B.GH);HC=np.array(HC);kx=0 if dad else 1
    A=arm_obj(kind+'_rig',Bn);bake_arm(A,Bn,kx)
    h=.0052/Q**.5 if dad else .0042/Q**.5
    ms=skin(kind+'_skin',.030 if dad else .026)
    if dad: parts=[('sweater',B.dad_sweater,knitm('knit',.0125,.0095,.0035)),('jeans',B.dad_jeans,twill('denim',160,.0012,.82,.42)),('socks',B.dad_socks,twill('sock',90,.0010)),('hands',B.dad_hands,ms)]
    else: parts=[('tee',B.girl_tee,twill('jersey',240,.0005,.85,.12)),('overalls',B.girl_overalls,twill('corduroy',170,.0009,.8,.09)),('limbs',B.girl_limbs,ms)]
    for n,fn,mt in parts:
        v,f,c,uv,(names,W)=fn(h);o=me(f'{kind}_{n}',v,f,mt,c,uv);bind(o,A,names,W);print(kind,n,len(v),round(time.time()-t0),flush=True)
    # head
    fn,C=H.head_sdf(kind);v,f,samp,grad=mesh(fn,(-1.25,-1.4,-1.62 if dad else -1.5),(1.25,1.25,1.3),.0155/Q**.5)
    sk=np.array(B.DSKIN if dad else B.GSKIN);c=np.tile(sk,(len(v),1));ax=np.abs(v[:,0])
    def tint(w,cc,a): 
        nonlocal c; w=np.clip(w,0,1)[:,None]*a;c=c*(1-w)+np.array(cc)*w
    e2=lambda p,r:np.exp(-(((np.stack([ax,v[:,1],v[:,2]],-1)-np.array(p))/np.array(r))**2).sum(-1))
    red=(.80,.20,.14)
    tint(e2((.52,-.72,-.26),(.26,.5,.20)),red,.42 if dad else .58);tint(e2((0,-1.1,-.22),(.17,.25,.15)),red,.40);tint(smooth(ax,.95,1.05),red,.35)
    tint(e2((C['eye'][0],-.85,C['eye'][2]),(.30,.4,.22)),(.50,.18,.12),.22)
    md=H.mouth2d(v[:,0].astype('f4'),v[:,2].astype('f4'),C); fr_=v[:,1]<-.45
    lipw=fr_*(1-smooth(md,.030,.062)); tint(lipw,(.62,.19,.16) if dad else (.78,.22,.20),.75)
    n_=samp(v+0)*0; inside=(md<-.004)&(v[:,1]>-.93)&(v[:,1]<0)&(v[:,2]>-.95)
    # interior: vertices that face backward/inward around the cavity
    vn=grad(v);dp=np.where(np.abs(md)<.02,1,0)
    ins=(md<.012)&(v[:,1]>-.86); c=np.where(ins[:,None],np.array([.16,.018,.018]),c)
    if dad:
        hl=G.hairline(v,'dad');tint(smooth(hl,-.03,.06),(.05,.025,.015),.95)
        bd=dad_beard_mask(v,md);tint(bd,(.10,.055,.035),.55)
    else:
        tint(smooth(G.hairline(v,'girl'),-.03,.06),(.07,.03,.014),.95)
        r=np.random.default_rng(3)
        for _ in range(9):
            s=r.choice([-1,1]);p=np.array([s*r.uniform(.02,.20),-.9,r.uniform(-.20,-.06)]);w=np.exp(-(((v[:,[0,2]]-p[[0,2]])/r.uniform(.010,.016))**2).sum(-1))*(v[:,1]<-.4);tint(w,(.42,.16,.08),.5)
    o=me(kind+'_head',v*S+HC,f,ms,c,rest=v*S)
    nk=np.maximum(smooth(v[:,2],-1.25,-.80) if dad else smooth(v[:,2],-1.12,-.72),smooth(-v[:,1],.24,.44));cb=(1-smooth(v[:,2],-1.6,-1.25)) if dad else (1-smooth(v[:,2],-1.45,-1.12))
    bind(o,A,['chest','neck','head'],np.stack([cb*(1-nk),(1-cb)*(1-nk),nk],-1))
    def keys(o,v,anc,sc_=None):
        w=(lambda x:x*S+HC) if sc_ is None else sc_
        for n,d in(('jawOpen',H.jaw(anc,C,1.)),('jawClose',H.jaw(anc,C,-1.)),('smile',H.smile(anc,C,1.)),('blinkHalf',H.blink(anc,C,.5)),('blink',H.blink(anc,C,1.))): skey(o,n,w(v+d))
        return o.data.shape_keys
    KS=[keys(o,v,v)]
    # head-space empty
    E=link(kind+'_headspace',None);E.empty_display_size=.05;bake(E,[p[kx]['head']@M.T(HC) for p in PO]);E.scale=(S,)*3
    idn=lambda x:x
    # eyes
    ev,ef,ec,cv=eye_mesh(C,*(((.62,.36,.12),(.20,.085,.03)) if dad else ((.60,.34,.11),(.17,.07,.025))))
    for s in(1,-1):
        ey=link(f'{kind}_eye{s}',None,E);ey.location=(C['eye'][0]*s,C['eye'][1],C['eye'][2]);ey.empty_display_size=.1
        me(f'{kind}_ball{s}',ev,ef,m_eye,ec,par=ey);co=me(f'{kind}_cornea{s}',cv,ef,m_cor,par=ey);co.visible_shadow=False
        R=[]
        for i,t in enumerate(TS):
            hd=PO[i][kx]['head'];ot=PO[i][1-kx]['head'];oH=B.GH if dad else B.DH
            tg=M.ap(ot,oH); 
            w=M.gate(t,8.0,11,.5)*.6; cam=M.camera(t)[0]; pe=M.ap(hd,HC+S*np.array([C['eye'][0]*s,C['eye'][1],C['eye'][2]]))
            near=max(np.linalg.norm(tg-pe),.45); tg=pe+M.un(tg-M.ap(hd,HC+S*np.array([0,C['eye'][1],C['eye'][2]])))*near-(hd[:3,:3]@np.array([1,0,0]))*s*S*C['eye'][0]*.8
            tg=tg*(1-w)+cam*w;d=hd[:3,:3].T@(tg-pe); r=M.look(np.eye(3),d,20,14,.75); m=np.eye(4);m[:3,:3]=r;m[:3,3]=ey.location;R.append(m)
        bake(ey,R)
    # lashes: tapered curved spikes on the upper lid
    V_=[];F_=[];An=[]; nl=60 if dad else 74
    for s in(1,-1):
        for a in np.linspace(-C['open'][0]*.86,C['open'][0]*.95,nl):
            up=H.lid_edges(np.array([a]),C)[0][0];az,el=np.radians(a+C['az0']),np.radians(up-.6);u=np.array([np.sin(az)*np.cos(el)*s,-np.cos(az)*np.cos(el),np.sin(el)])
            e=np.array([C['eye'][0]*s,C['eye'][1],C['eye'][2]]);b=e+u*C['er']*1.065;L=(.060 if dad else .105)*(.6+.55*np.clip((a+35)/80,0,1))*rng.uniform(.88,1.08)
            side=np.cross(u,[0,0,1.]);side/=np.linalg.norm(side);out=G.nrm(u+np.array([s*.42*np.clip((a+10)/50,-.4,1),0,-.12]))
            for q in np.linspace(0,1,6):
                p=b+out*L*q+np.array([0,0,1])*L*.55*q**2.2;w=.0105*(1-q)**.9+.0005
                V_+=[p-side*w,p+side*w,p+np.array([0,0,w*1.2])];An+=[b]*3
            k=len(V_)-18
            for q in range(5):
                for j in range(3): F_.append([k+q*3+j,k+q*3+(j+1)%3,k+q*3+3+(j+1)%3,k+q*3+3+j])
    lm=mat('lash',(.012,.007,.005),.4)[0];V_=np.array(V_);An=np.array(An);KS.append(keys(me(kind+'_lashes',V_,F_,lm,par=E),V_,An,idn))
    # teeth / gums / tongue
    mw=C['mw'];tt=mat('teeth',(.86,.82,.74),.18,Coat_Weight=.4,Subsurface_Weight=.0)[0];nT=8 if dad else 4
    def teeth(p):
        d=np.full(p.shape[:-1],9.,'f4');W=mw*.215 if dad else mw*.36
        for i in range(nT):
            x=(i-(nT-1)/2)*W; big=1. if abs(i-(nT-1)/2)<1 else (.86 if dad else .82); y=(-.835 if dad else -.80)+.95*x*x; z=C['mz']+C['mu']*(x/mw)**2-.005
            an=np.degrees(np.arctan(1.9*x));q=(p-V(x,y,z))@rot('z',an).astype('f4')
            d=su(d,box(q,(0,0,-.012),(W*.485*(big*.5+.5),.030,(.082 if dad else .070)*big),.026),.010)
        return d
    tv,tf,_,_=mesh(teeth,(-.42,-.92,-.80),(.42,-.40,-.30),.007);me(kind+'_teeth',tv,tf,tt,par=E)
    gum=mat('tongue',(.62,.13,.13),.32,Coat_Weight=.5)[0]
    tz=C['mz']-C['md']*.98;ton=lambda p:ss(su(ell(p,(0,-.54,tz-.01),(mw*.60,.26,.080)),ell(p,(0,-.38,tz+.0),(mw*.62,.2,.12)),.08),cap(p,(0,-.95,tz+.115),(0,-.4,tz+.15),.03),.06)
    tv,tf,_,_=mesh(ton,(-.4,-1.,-1.05),(.4,-.1,-.45),.012);o=me(kind+'_tongue',tv,tf,gum,par=E)
    an=np.tile(np.array([0,-.8,C['mz']-C['md']-.12]),(len(tv),1)); 
    skey(o,'jawOpen',tv+H.jaw(an,C,1.)*.9);skey(o,'jawClose',tv+H.jaw(an,C,-1.)*.9);KS.append(o.data.shape_keys)
    # hair
    if dad:
        hm=hairm('dad_hair',(.018,.008,.004),(.085,.036,.014));curves('dad_hair',G.dad_hair(v,samp,grad,rng,int(30000*Q)),.0060/Q**.5,hm,E)
        P=beard(v,md,samp,grad,rng,int(20000*Q));bv,bf=ribbons(P,.0046/Q**.5,rng);o=me('dad_beard',bv,bf,mat('beard',(.040,.018,.009),.5)[0],par=E);KS.append(keys(o,bv,np.repeat(P[:,0],P.shape[1]*2,0),idn))
        bm=hm;nb=1500
    else:
        hm=hairm('girl_hair',(.036,.013,.005),(.17,.068,.022));bm=hm;nb=850
        curves('girl_hair',G.girl_hair(v,samp,grad,rng,int(20000*Q)),.0058/Q**.5,hm,E);curves('girl_fringe',G.girl_fringe(v,samp,grad,rng,int(2600*Q)),.0062/Q**.5,hm,E)
        rots=M.pigtail_sim([p[1]['head'] for p in PO]);bob=mat('bobble',(.75,.05,.09),.22,Coat_Weight=.8)[0];elas=mat('elastic',(.95,.55,.06),.6)[0]
        for s,R in zip((1,-1),rots):
            pv=link(f'pigtail_pivot{s}',None,E);pv.empty_display_size=.1;tie=G.TIE*[s,1,1];ms_=[]
            for r in R: m=np.eye(4);m[:3,:3]=r;m[:3,3]=tie;ms_.append(m)
            bake(pv,ms_);curves(f'pigtail{s}',G.pigtail(rng,int(6500*Q),s),.0062/Q**.5,hm,pv)
            bpy.ops.mesh.primitive_torus_add(major_radius=.075,minor_radius=.034,major_segments=32,minor_segments=14);o=bpy.context.object;o.parent=pv;o.rotation_euler=(0,1.4,0);o.location=(.02*s,0,0);o.data.materials.append(elas);bpy.ops.object.shade_smooth()
            for a in(0,1):
                bpy.ops.mesh.primitive_uv_sphere_add(radius=.088,segments=32,ring_count=16);o=bpy.context.object;o.parent=pv;o.location=(.045*s,-.085+.02*a,.075-.155*a);o.data.materials.append(bob);bpy.ops.object.shade_smooth()
    P=G.brow(v,samp,grad,rng,nb,kind);bf_=M.dbr if dad else M.gbr
    for s in(1,-1):
        o=curves(f'{kind}_brow{s}',P*[s,1,1],.0062 if dad else .0045,bm,E);a=act(o,o.name);u=np.array([bf_(t) for t in TS]);fc(a,'location',2,u*(1.0));fc(a,'location',1,u*.38)
    # expression curves
    J=np.array([(M.dj if dad else M.gj)(t)+.10*np.sin(2*np.pi*4.6*t)*max(0,(M.dj if dad else M.gj)(t))for t in TS]);b=np.array([(M.db if dad else M.gb)(t) for t in TS])
    ch=dict(jawOpen=np.maximum(J,0),jawClose=np.maximum(-J,0),smile=np.clip(.25+.5*b,0,.8),blinkHalf=np.where(b<.5,2*b,2-2*b),blink=np.clip(2*b-1,0,1))
    for ks in KS:
        a=act(ks,ks.name+kind)
        for n,x in ch.items():
            if n in ks.key_blocks: fc(a,f'key_blocks["{n}"].value',0,x)
    print(kind,'done',round(time.time()-t0),flush=True)
def dad_beard_mask(v,md):
    ax=np.abs(v[:,0]);y,z=v[:,1],v[:,2]
    zt=np.interp(ax,[0,.30,.50,.66,.80,.95],[-.38,-.40,-.62,-.56,-.28,.02])
    w=smooth(zt-z,-.02,.07)*smooth(md,.055,.09)*smooth(-y,-.12,.0)*smooth(z+.35*np.clip(-y,0,1),-1.02,-.86); return w*(1-smooth(ax,.80,.88)*smooth(y,-.12,-.02))*(1-(ax<.45)*smooth(z,-.50,-.46))
def beard(v,md,samp,grad,rng,N):
    w=dad_beard_mask(v,md);r=G.roots(v,w>rng.uniform(.05,.9,len(v)),N,rng)
    D=lambda p,s:np.stack([p[:,0]*.35,p[:,0]*0-.12,p[:,0]*0-1.],-1)
    return G.frizz(G.grow(r,D,rng.uniform(.030,.058,N),samp,grad,np.full(N,.022),5,.75),.005,rng)
character('dad');character('girl')
import room;room.build(globals())
# ------------------------------------------------------------ camera
cam=bpy.data.cameras.new('cam');cam.lens=50;co=link('camera',cam);sc.camera=co;MM=[];FD=[]
for t in TS:
    p,tg=M.camera(t);p=p+np.array([.006*np.sin(t*.9),0,.005*np.sin(t*1.3+1)]);q=Vector(tg-p).to_track_quat('-Z','Y').to_matrix().to_4x4();q.translation=Vector(p);MM.append(np.array(q))
    i=round(t*60);fc_=(M.ap(PO[i][0]['head'],B.DH)+M.ap(PO[i][1]['head'],B.GH))/2;FD.append((np.array(q)[:3,2]*-1)@(fc_-p)-.10)
bake(co,MM);cam.dof.use_dof=True;cam.dof.aperture_fstop=1.3;fc(act(cam,'dof'),'dof.focus_distance',0,np.array(FD))
for coll in(bpy.data.objects,bpy.data.shape_keys,bpy.data.cameras):
    for x in coll:
        ad=x.animation_data
        if ad and ad.action and not ad.action_slot: ad.action_slot=ad.action.slots[0]
sc.render.fps=60;sc.frame_start=1;sc.frame_end=M.NF
r=sc.render;r.engine='CYCLES';r.resolution_x,r.resolution_y=1920,1080;r.use_persistent_data=True;r.film_transparent=False
c=sc.cycles;c.device='CPU';c.samples=6;c.use_adaptive_sampling=False;c.denoising_quality='BALANCED';c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_input_passes='RGB_ALBEDO_NORMAL';c.denoising_prefilter='FAST'
c.max_bounces=3;c.diffuse_bounces=1;c.glossy_bounces=1;c.transmission_bounces=2;c.transparent_max_bounces=6;c.caustics_reflective=False;c.caustics_refractive=False;c.sample_clamp_indirect=4;c.sample_clamp_direct=12;c.use_light_tree=False
sc.cycles_curves.shape='RIBBONS'
v=sc.view_settings;v.view_transform='AgX';v.look='AgX - Medium High Contrast';v.exposure=.12
bpy.ops.wm.save_as_mainfile(filepath=OUT,compress=True);print('saved',time.time()-t0)
