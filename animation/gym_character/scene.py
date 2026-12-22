import bpy,sys,os,math,numpy as np
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
import style
from style import *
HERE=os.path.dirname(os.path.abspath(__file__)); rng=np.random.default_rng(7)
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; COL=S.collection
nrm=lambda a:a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
# ---------------------------------------------------------------- data (Blender space, 1 unit = 10 cm)
B,F,K,Ce,Re=style.styled(); mask=lambda k:np.linalg.norm(tgt(k),axis=1)
lip=mask('mouth/mouth-upperlip-volume-incr')+mask('mouth/mouth-lowerlip-volume-incr'); lip=np.clip(lip/lip.max()*2.2,0,1)
B=conv(B);K={k:conv(d) for k,d in K.items()};Ce={s:conv(c) for s,c in Ce.items()}
HF=[q for q in F['body'] if B[q,2].min()>5.75 and abs(B[q,0]).max()<1.15]; HU=np.unique(np.concatenate(HF))
PIV=np.array([0,-.35,6.9]); HS=1.15
def slim(p):   # slimmer neck
    w=ss(6.3,6.8,p[:,2])*(1-ss(7.0,7.35,p[:,2]+.45*np.clip(-(p[:,1]+.4),-.6,1)));c=np.array([0,-.15])
    q=p.copy();q[:,:2]=c+(q[:,:2]-c)*(1-.17*w)[:,None];return q
B=slim(B)
def headw(p): return ss(6.35,7.2,p[...,2])
def rotm(yaw,pitch,roll): # degrees; pitch>0 looks down; yaw>0 turns to +x
    return np.array(Matrix.Rotation(math.radians(yaw),3,'Z')@Matrix.Rotation(math.radians(pitch),3,'X')@Matrix.Rotation(math.radians(roll),3,'Y'))
def headxf(p,M,w=None):
    d=p-PIV; q=d@(M.T)*HS
    if w is None:return PIV+q
    return p+w[:,None]*(PIV+q-p)
# ---------------------------------------------------------------- helpers
def newmesh(n,v,f,mat,sub=0,smooth=True):
    m=bpy.data.meshes.new(n);m.from_pydata(np.asarray(v).tolist(),[],[list(map(int,q)) for q in f]);o=bpy.data.objects.new(n,m);COL.objects.link(o)
    if smooth:m.polygons.foreach_set('use_smooth',[True]*len(m.polygons))
    if sub:md=o.modifiers.new('s','SUBSURF');md.levels=md.render_levels=sub
    if mat:m.materials.append(mat)
    return o
def reidx(f):
    u=np.unique(np.concatenate(f));ix=np.full(len(B),-1);ix[u]=range(len(u));return u,[ix[q] for q in f]
def mat(n,col=(.5,.5,.5),rough=.5,metal=0.,**kw):
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    for k,v in kw.items():b.inputs[k.replace('_',' ')].default_value=v
    return m,m.node_tree,b
def N(t,ty,**kw):
    n=t.nodes.new(ty)
    for k,v in kw.items():
        if k[0]=='i' and k[1:].isdigit():n.inputs[int(k[1:])].default_value=v
        else:setattr(n,k,v)
    return n
def emis(n,col,e):
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;t.nodes.clear();a=N(t,'ShaderNodeEmission');a.inputs[0].default_value=(*col,1);a.inputs[1].default_value=e;o=N(t,'ShaderNodeOutputMaterial');t.links.new(a.outputs[0],o.inputs[0]);m.cycles.emission_sampling='NONE';return m
# ---------------------------------------------------------------- skin
m_skin,t,b=mat('skin',rough=.42,Subsurface_Weight=.55,Subsurface_Scale=.10,Specular_IOR_Level=.42,Coat_Weight=.06,Coat_Roughness=.3)
b.inputs['Subsurface Radius'].default_value=(1,.32,.16)
at=N(t,'ShaderNodeAttribute',attribute_name='col');tc=N(t,'ShaderNodeTexCoord');nz=N(t,'ShaderNodeTexNoise');nz.inputs['Scale'].default_value=2.3;nz.inputs['Detail'].default_value=4
mx=N(t,'ShaderNodeMixRGB',blend_type='MULTIPLY');mx.inputs[0].default_value=.35;L=t.links.new
rp=N(t,'ShaderNodeValToRGB');rp.color_ramp.elements[0].color=(.72,.62,.58,1);rp.color_ramp.elements[1].color=(1.1,1.05,1.0,1);rp.color_ramp.elements[0].position=.3;rp.color_ramp.elements[1].position=.7
L(at.outputs['Color'],mx.inputs[1]);L(nz.outputs[0],rp.inputs[0]);L(rp.outputs[0],mx.inputs[2]);L(mx.outputs[0],b.inputs['Base Color'])
fn=N(t,'ShaderNodeTexNoise');fn.inputs['Scale'].default_value=55;bp=N(t,'ShaderNodeBump');bp.inputs['Strength'].default_value=.06;bp.inputs['Distance'].default_value=.02;L(fn.outputs[0],bp.inputs['Height']);L(bp.outputs[0],b.inputs['Normal'])
hu,hf=reidx(HF); head=newmesh('head',B[hu],hf,m_skin,sub=2)
def gauss(c,s):return np.exp(-(((B-np.array(c))/np.array(s))**2).sum(1))
nose=B[np.argmin(np.where((abs(B[:,0])<.05)&(B[:,2]>7.6)&(B[:,2]<8),B[:,1],9))];print('nose',nose)
earc=np.array([.80,-.52,7.98])
red=np.clip(.42*gauss(nose,(.2,.25,.2))+.55*gauss((.46,-1.2,7.82),(.26,.5,.2))+.55*gauss((-.46,-1.2,7.82),(.26,.5,.2))+.7*gauss(earc,(.16,.4,.4))+.7*gauss(earc*[-1,1,1],(.16,.4,.4)),0,1)
sk=np.array([.52,.285,.18]);col=sk*(1-red[:,None])+np.array([.56,.150,.085])*red[:,None]
col=col*(1-.75*lip[:,None])+np.array([.40,.115,.08])*.75*lip[:,None]
# ---------------------------------------------------------------- scalp / hairline
def hairline(p):
    y=p[:,1];ax=abs(p[:,0]);xs=[-1.6,-1.30,-1.12,-.98,-.86,-.72,-.50,-.25,.0,.4,.9]
    hs=[8.86,8.80,8.72,8.52,8.18,7.92,8.2,8.0,7.70,7.40,7.25];return np.interp(y,xs,hs)
tri=np.array([t for q in hf for t in((q[0],q[1],q[2]),(q[0],q[2],q[3]))]) if len(hf[0])==4 else None
Hv=B[hu];ta,tb,tc_=Hv[tri[:,0]],Hv[tri[:,1]],Hv[tri[:,2]]
bvh=BVHTree.FromPolygons(Hv.tolist(),tri.tolist())
def sample(n):
    cr=np.cross(tb-ta,tc_-ta);a=np.linalg.norm(cr,axis=1);c=(ta+tb+tc_)/3
    earr=np.minimum(np.linalg.norm((c-earc)/[.22,.30,.36],axis=1),np.linalg.norm((c-earc*[-1,1,1])/[.22,.30,.36],axis=1))
    hl=hairline(c);a=a*(c[:,2]>hl-.12)*(earr>1)
    i=rng.choice(len(a),n,p=a/a.sum());u,v=rng.random((2,n));k=u+v>1;u[k],v[k]=1-u[k],1-v[k]
    p=ta[i]+u[:,None]*(tb-ta)[i]+v[:,None]*(tc_-ta)[i];nn=nrm(cr[i]);h=hairline(p)+rng.normal(0,.02,n)
    ok=p[:,2]>h;return p[ok],nn[ok]
hm=ss(-.03,.05,B[:,2]-hairline(B))*(np.minimum(np.linalg.norm((B-earc)/[.22,.30,.36],axis=1),np.linalg.norm((B-earc*[-1,1,1])/[.22,.30,.36],axis=1))>1)
col=col*(1-.97*hm[:,None])+np.array([.012,.008,.006])*.97*hm[:,None]
ca=head.data.color_attributes.new('col','FLOAT_COLOR','POINT');ca.data.foreach_set('color',np.c_[col[hu],np.ones(len(hu))].ravel())
# hair
def curvesobj(n,P,R,m): # P (n,k,3) R (n,k)
    c=bpy.data.hair_curves.new(n);c.add_curves([P.shape[1]]*len(P));c.attributes['position'].data.foreach_set('vector',P.astype('f').ravel())
    r=c.attributes.get('radius') or c.attributes.new('radius','FLOAT','POINT');r.data.foreach_set('value',R.astype('f').ravel())
    c.materials.append(m);o=bpy.data.objects.new(n,c);COL.objects.link(o);return o
m_hair=bpy.data.materials.new('hair');m_hair.use_nodes=True;t=m_hair.node_tree;t.nodes.clear();h=N(t,'ShaderNodeBsdfHairPrincipled');h.parametrization='MELANIN'
for k,v in(('Melanin',.80),('Melanin Redness',.50),('Roughness',.28),('Radial Roughness',.35),('Random Color',.25),('Random Roughness',.2)):h.inputs[k].default_value=v
t.links.new(h.outputs[0],N(t,'ShaderNodeOutputMaterial').inputs[0])
def pushout(P,off):
    s=P.shape;q=P.reshape(-1,3)
    for i,p in enumerate(q):
        l,n_,_,d=bvh.find_nearest(p.tolist())
        sd=(Vector(p.tolist())-l).dot(n_)
        if sd<off:q[i]=np.array(l+n_*off)
    return q.reshape(s)
KN=12;T=np.linspace(0,1,KN)
def longhair(nstr=42000,nlock=230):
    P0,N0=sample(nstr*3)
    top=ss(8.62,8.80,P0[:,2]+.10*ss(-.6,.6,P0[:,1])*0);keep=top>.5;P0,N0=P0[keep][:nstr],N0[keep][:nstr]
    # farthest point locks
    g=[0];d=np.full(len(P0),9.)
    for _ in range(nlock-1):d=np.minimum(d,np.linalg.norm(P0-P0[g[-1]],axis=1));g.append(int(np.argmax(d*rng.uniform(.75,1,len(d)))))
    G=P0[g];GN=N0[g];n=len(G);fr=ss(-.2,-1.25,G[:,1]) if False else 1-ss(-1.30,-.35,G[:,1])
    side=np.clip(G[:,0]/.8,-1,1)
    rnd=rng.normal(0,1,(n,3))
    d0=nrm(GN*(.80+.05*fr)[:,None]+np.array([.42,-1,.25])*(.72-.22*fr)[:,None]+rnd*np.array([.34,.2,.22])+np.stack([side*.25,0*side,0*side],1))
    Ln=(.64-.12*fr)*rng.uniform(.8,1.25,n)
    grav=np.stack([.10*rnd[:,1]+.05,-.30*np.ones(n)+.16*fr,-(.50+.75*fr)*rng.uniform(.55,1.25,n)],1)
    gd=G[:,None]+Ln[:,None,None]*(d0[:,None]*T[None,:,None]+grav[:,None]*(T**2.1)[None,:,None])
    # flick at the tips
    gd+=(Ln*.12)[:,None,None]*np.stack([rnd[:,2],-.4*np.ones(n),.7+.4*rnd[:,0]],1)[:,None]*(T**5)[None,:,None]
    yy=gd[...,1];gd[...,1]=np.where(yy<-1.55,-1.55+(yy+1.55)*.45,yy)
    gd=pushout(gd,.05)
    kd=KDTree(n);[kd.insert(p.tolist(),i) for i,p in enumerate(G)];kd.balance()
    own=np.array([kd.find(p.tolist())[1] for p in P0])
    ln=rng.uniform(.80,1.,len(P0));tt=T[None]*ln[:,None]
    gi=gd[own];x=tt*(KN-1);i0=np.clip(x.astype(int),0,KN-2);fx=(x-i0)[...,None];ii=np.arange(len(P0))[:,None]
    c=gi[ii,i0]*(1-fx)+gi[ii,i0+1]*fx
    cl=.80*ss(.15,1.0,tt);off=(P0-G[own])[:,None]*(1-cl)[...,None]*(1+.55*np.sin(np.pi*np.clip(tt*1.3,0,1)))[...,None]
    P=c+off+rng.normal(0,.010,(len(P0),1,3))*tt[...,None]
    P=pushout(P,.012);R=.0052*(1-T[None]**2.2*.85)*np.ones((len(P0),1));return P,R
def shorthair(n=60000):
    P0,N0=sample(n);k=P0[:,2]<8.86;P0,N0=P0[k],N0[k]
    f=ss(7.3,8.75,P0[:,2]);L_=(.035+.17*f**1.6)*rng.uniform(.7,1.2,len(P0))
    back=ss(-.6,.4,P0[:,1]);D=nrm(np.stack([0*f,.45+0*f,-.8-.3*back],1)+rng.normal(0,.18,(len(P0),3)))
    D=D-(D*N0).sum(1,keepdims=True)*N0;D=nrm(D+N0*.55);TT=np.linspace(0,1,4)
    P=P0[:,None]+L_[:,None,None]*(D[:,None]*TT[None,:,None]-N0[:,None]*.25*(TT**2)[None,:,None]);return P,.0045*(1-.7*TT[None])*np.ones((len(P0),1))
HP,HR=longhair();SP,SR=shorthair()
o_long=curvesobj('long',HP,HR,m_hair);o_short=curvesobj('short',SP,SR,m_hair)
# brows bound to skin
def brow(sg,n=1500):
    u=rng.beta(1.0,1.15,n);x=sg*(.13+.50*u);z=np.interp(u,[0,.35,.65,1],[8.385,8.44,8.455,8.385])
    wd=np.interp(u,[0,.12,.55,1],[.034,.046,.036,.012]);z=z+wd*rng.uniform(-1,1,n)
    P0=[];ND=[];
    for a,c in zip(x,z):
        l,nn,_,_=bvh.ray_cast((a,-4,c),(0,1,0));P0.append(l);ND.append(nn)
    P0,ND=np.array(P0),np.array(ND);D=np.stack([sg*(.55+.6*u),0*u,(.75-1.25*u)+rng.normal(0,.12,n)],1)
    D=D-(D*ND).sum(1,keepdims=True)*ND;D=nrm(nrm(D)+.42*ND);L_=np.interp(u,[0,.4,1],[.10,.13,.07])*rng.uniform(.7,1.1,n);TT=np.linspace(0,1,5)
    P=P0[:,None]+ND[:,None]*.004+L_[:,None,None]*(D[:,None]*TT[None,:,None]-ND[:,None]*.38*(TT**2)[None,:,None])
    return P0,P,.0066*(1-.75*TT[None]**2)*np.ones((n,1))
bs=[brow(1),brow(-1)];BR0=np.concatenate([q[0] for q in bs]);BP=np.concatenate([q[1] for q in bs]);BRR=np.concatenate([q[2] for q in bs])
from scipy.spatial import cKDTree
dd,ii=cKDTree(Hv).query(BR0,k=6);ww=1/(dd+.01)**2;ww/=ww.sum(1,keepdims=True)
BK={k:(d[hu][ii]*ww[...,None]).sum(1) for k,d in K.items()}
o_brow=curvesobj('brow',BP,BRR,m_hair)
# lashes
m_lash,_,_=mat('lash',(.012,.007,.006),.5)
lf=[q for s in'lr' for n in('2',) for q in F[f'helper-{s}-eyelashes-{n}']];
print("lash z",len(lf),np.mean([B[q,2].mean() for q in lf]),Ce["l"][2])
lu,lff=reidx(lf);lash=newmesh('lash',B[lu],lff,m_lash,1)
LC=np.array([Ce['l'] if p[0]>0 else Ce['r'] for p in B[lu]]);LR=Re['l']*1.03
def lashfix(v):
    d=v-LC;r=np.linalg.norm(d,axis=1,keepdims=True);q=LC+d*(LR+.35*(r-LR))/r;q[:,2]-=.018;return q
# ---------------------------------------------------------------- eyes
m_eye,t,b=mat('eye',rough=.12,Coat_Weight=1.,Coat_Roughness=.02,Subsurface_Weight=.15,Subsurface_Scale=.03);L=t.links.new
tc=N(t,'ShaderNodeTexCoord');sx=N(t,'ShaderNodeSeparateXYZ');L(tc.outputs['Object'],sx.inputs[0])
cm=N(t,'ShaderNodeCombineXYZ');L(sx.outputs[0],cm.inputs[0]);L(sx.outputs[2],cm.inputs[2]);ln=N(t,'ShaderNodeVectorMath',operation='LENGTH');L(cm.outputs[0],ln.inputs[0])
rp=N(t,'ShaderNodeValToRGB');cr=rp.color_ramp;cr.interpolation='LINEAR'
W_=(.80,.74,.68,1);st=[(0,(.002,.002,.002,1)),(.215,(.002,.002,.002,1)),(.245,(.16,.045,.010,1)),(.40,(.34,.125,.032,1)),(.50,(.20,.06,.015,1)),(.545,(.025,.010,.006,1)),(.59,W_),(1,(.72,.52,.45,1))]
while len(cr.elements)<len(st):cr.elements.new(.5)
for e,(p,c) in zip(cr.elements,st):e.position=p;e.color=c
L(ln.outputs['Value'],rp.inputs[0])
nz=N(t,'ShaderNodeTexNoise');an=N(t,'ShaderNodeVectorMath',operation='NORMALIZE');L(cm.outputs[0],an.inputs[0]);nz.inputs['Scale'].default_value=9;L(an.outputs[0],nz.inputs['Vector'])
mr=N(t,'ShaderNodeMapRange');mr.inputs[1].default_value=.3;mr.inputs[2].default_value=.7;mr.inputs[3].default_value=.65;mr.inputs[4].default_value=1.2;L(nz.outputs[0],mr.inputs[0])
lt=N(t,'ShaderNodeMath',operation='LESS_THAN',i1=.55);L(ln.outputs['Value'],lt.inputs[0]);mm=N(t,'ShaderNodeMixRGB',blend_type='MULTIPLY');L(lt.outputs[0],mm.inputs[0]);L(rp.outputs[0],mm.inputs[1]);L(mr.outputs[0],mm.inputs[2]);L(mm.outputs[0],b.inputs['Base Color'])
em=N(t,'ShaderNodeMixRGB',blend_type='MULTIPLY');em.inputs[0].default_value=1;L(mm.outputs[0],em.inputs[1]);L(lt.outputs[0],em.inputs[2]);L(em.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=.025
eyes={}
for s in'lr':
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=40,radius=1);o=bpy.context.object;o.name='eye_'+s;bpy.ops.object.shade_smooth();o.data.materials.append(m_eye);eyes[s]=o
# ---------------------------------------------------------------- hoodie
m_cl,t,b=mat('cloth',(.028,.031,.027),.9,Sheen_Weight=.35,Sheen_Roughness=.45);b.inputs['Sheen Tint'].default_value=(1,.75,.55,1);L=t.links.new
tc=N(t,'ShaderNodeTexCoord');wv=N(t,'ShaderNodeTexNoise');wv.inputs['Scale'].default_value=38;wv.inputs['Detail'].default_value=3;bp=N(t,'ShaderNodeBump');bp.inputs['Strength'].default_value=.35;bp.inputs['Distance'].default_value=.02
L(tc.outputs['Object'],wv.inputs[0]);L(wv.outputs[0],bp.inputs['Height']);L(bp.outputs[0],b.inputs['Normal'])
hd=np.load(HERE+'/hoodie.npz');HDV=hd['v'].astype(float);hoodie=newmesh('hoodie',HDV,hd['f'],m_cl,1)
def hood(nu=96,nv=28):
    th=np.linspace(0,2*np.pi,nu,endpoint=False);ph=np.linspace(0,2*np.pi,nv,endpoint=False);V=[]
    r2=np.random.default_rng(3);am=[(r2.uniform(.4,1),r2.integers(3,11),r2.integers(1,4),r2.uniform(0,6.28)) for _ in range(9)]
    for a in th:
        bk=.5-.5*np.cos(a)            # 0 front .. 1 back
        c=np.array([.80*np.sin(a)*(1+.10*bk),-.10-.86*np.cos(a)+.18*bk,6.22+.50*ss(0,.55,bk)+.10*bk])
        out=nrm(np.array([np.sin(a),-np.cos(a),0.]))
        ra=.13+.20*ss(.02,.45,bk)+.12*bk;rb=.17+.20*ss(.05,.6,bk)+.16*ss(.6,1,bk)
        tilt=np.radians(38-10*bk);e1=out*np.cos(tilt)-np.array([0,0,1])*np.sin(tilt);e2=out*np.sin(tilt)+np.array([0,0,1])*np.cos(tilt)
        for p in ph:
            n=sum(w*np.sin(k*a+m*p+o) for w,k,m,o in am)/9
            rr=1+.20*n*(.4+.6*bk)+.10*np.cos(2*p)
            V.append(c+e1*(rb*1.25*np.cos(p)*rr+.05*bk)+e2*(ra*np.sin(p)*rr))
    Fq=[(i*nv+j,((i+1)%nu)*nv+j,((i+1)%nu)*nv+(j+1)%nv,i*nv+(j+1)%nv) for i in range(nu) for j in range(nv)];return np.array(V),Fq
hv,hfq=hood();o_hood=newmesh('hood',hv,hfq,m_cl,1)
m_cord,_,_=mat('cord',(.42,.33,.25),.8)
hbv=BVHTree.FromPolygons(HDV.tolist(),hd['f'].tolist());cords=[]
for sg in(1,-1):
    pts=[]
    for q in np.linspace(0,1,14):
        x=sg*(.20+.06*q+.02*np.sin(6*q+sg));z=6.12-1.25*q*(1 if sg>0 else .86);h_=hbv.ray_cast((x,-6,z),(0,1,0))[0];pts.append((x,(h_.y if h_ else -1.2)-.05-.10*(1-q)**4,z))
    c=bpy.data.curves.new('cord','CURVE');c.dimensions='3D';c.bevel_depth=.030;c.bevel_resolution=4;sp_=c.splines.new('NURBS');sp_.points.add(len(pts)-1)
    for p,q in zip(sp_.points,pts):p.co=(*q,1)
    sp_.use_endpoint_u=True;c.materials.append(m_cord);o=bpy.data.objects.new('cord',c);COL.objects.link(o);cords.append(o)
exec(open(HERE+'/env.py').read())
exec(open(HERE+'/act.py').read())
