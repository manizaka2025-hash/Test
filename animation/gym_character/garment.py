import bpy,json,numpy as np,sys
import style
from style import *
V,F=load_obj(); 
B,F,K,C,Rr=style.styled()
def joint(n):
    q=np.unique(np.concatenate(F[n]));return B[q].mean(0)
W=json.load(open(R+'rigs/standard/weights.default.json'))['weights']
def wsum(side):
    w=np.zeros(len(B))
    for k,l in W.items():
        if k.endswith('.'+side) and any(t in k for t in('upperarm','lowerarm','wrist','finger','metacarpal')):
            for i,x in l:w[i]+=x
    return np.clip(w,0,1)
WL,WR=wsum('L'),wsum('R')
JL,JR=joint('joint-l-shoulder'),joint('joint-r-shoulder');print(JL,joint('joint-l-elbow'))
# smooth weights for soft shoulders
import scipy.sparse as sp
def smooth(w,faces,it):
    e=np.array([(a,b) for q in faces for a,b in zip(q,q[1:]+q[:1])]);e=np.vstack([e,e[:,::-1]])
    A=sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(len(B),)*2).tocsr();A.data[:]=1;D=np.maximum(np.asarray(A.sum(1)).ravel(),1)
    for _ in range(it):w=(A@w)/(D if w.ndim==1 else D[:,None])
    return w
def pose(v,t,wl,wr):
    a=np.radians(36)*t;out=v.copy()
    for w,J,s in((wl,JL,-1),(wr,JR,1)):
        th=s*a*w;d=out-J;c,n=np.cos(th),np.sin(th)
        out=J+np.stack([c*d[:,0]-n*d[:,1],n*d[:,0]+c*d[:,1],d[:,2]],-1)
    return out
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
    body=F['body'];wl,wr=smooth(WL,body,3),smooth(WR,body,3)
    def fac(v0,ymin,f):return [q for q in f if v0[q,1].min()>ymin]
    def mk(n,v,f):
        u=np.unique(np.concatenate(f));ix=np.full(len(v),-1);ix[u]=range(len(u));m=bpy.data.meshes.new(n)
        m.from_pydata(conv(v[u]).tolist(),[],[ix[q].tolist() for q in f]);o=bpy.data.objects.new(n,m);S.collection.objects.link(o);return o,u
    hand=lambda q:max(np.abs(B[q,0]))>4.6
    bf=[q for q in body if B[q,1].min()>.0 and not hand(q)]
    bo,bu=mk('body',B,bf)
    # garment: body torso+sleeves, smoothed then inflated
    nl=lambda p:6.72-.32*ss(-.2,.9,p[:,2])   # neckline height, lower in front
    gf=[q for q in bf if (B[q,1]-nl(B[q])).max()<0]
    # keep only the outer shell connected
    G=smooth(B,gf,10);
    m,_=mk('t',G,gf);me=m.data;
    # restore volume by inflation along normals
    N=np.zeros_like(B);nn=np.empty(len(me.vertices)*3);me.vertices.foreach_get('normal',nn);nn=nn.reshape(-1,3)
    N[_]=np.stack([nn[:,0],nn[:,2],-nn[:,1]],-1);bpy.data.objects.remove(m)
    arm=np.clip(WL+WR,0,1);G=G+N*(.20+.06*arm)[:,None]
    G=np.where((np.arange(len(B))<0)[:,None],B,G)
    go,gu=mk('hoodie',G,gf)
    # denser cloth
    bpy.context.view_layer.objects.active=go;go.select_set(True)
    sm=go.modifiers.new('s','SUBSURF');sm.levels=1;bpy.ops.object.modifier_apply(modifier='s')
    gv=np.empty(len(go.data.vertices)*3);go.data.vertices.foreach_get('co',gv);gv=gv.reshape(-1,3)
    print('cloth verts',len(gv))
    # body anim: two shape keys
    bo.shape_key_add(name='b');k=bo.shape_key_add(name='down');k.data.foreach_set('co',conv(pose(B,1,wl,wr)[bu]).ravel().astype('f'))
    for f,v in((1,0),(24,1)):k.value=v;k.keyframe_insert('value',frame=f)
    co=bo.modifiers.new('c','COLLISION');bo.collision.thickness_outer=.03;bo.collision.cloth_friction=8
    vg=go.vertex_groups.new(name='pin')
    zz=gv[:,2];top=nl(np.stack([gv[:,0],zz,-gv[:,1]],-1));
    for i in np.where((zz>top-.10)&(abs(gv[:,0])<1.1)|(zz<.35))[0]:vg.add([int(i)],1.0,'REPLACE')
    c=go.modifiers.new('cl','CLOTH');s=c.settings;s.quality=5;s.mass=.35;s.vertex_group_mass='pin'
    s.tension_stiffness=25;s.compression_stiffness=25;s.shear_stiffness=8;s.bending_stiffness=1.2;s.air_damping=2
    s.effector_weights.gravity=1;c.collision_settings.distance_min=.03;c.collision_settings.collision_quality=2
    c.collision_settings.use_self_collision=True;c.collision_settings.self_distance_min=.03
    s.shrink_min=-.10 # extra fabric -> folds
    c.point_cache.frame_end=80;S.frame_end=80
    for f in range(1,56):(S.frame_set(f),print(f,flush=True) if f%10==0 else 0)
    dg=bpy.context.evaluated_depsgraph_get();ev=go.evaluated_get(dg).to_mesh()
    o=np.empty(len(ev.vertices)*3);ev.vertices.foreach_get('co',o);o=o.reshape(-1,3)
    fs=np.array([list(p.vertices) for p in ev.polygons]);print(o.min(0),o.max(0),np.isnan(o).any())
    np.savez('hoodie.npz',v=o,f=fs,v0=gv)
