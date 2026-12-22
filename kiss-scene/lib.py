"""Materials, mesh and eye helpers (from dad-daughter/build.py)."""
import bpy,numpy as np
from sdf import *
import groom as G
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
