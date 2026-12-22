"""Small signed-distance-field sculpting toolkit (numpy + marching cubes)."""
import numpy as np
from skimage.measure import marching_cubes
from scipy.ndimage import map_coordinates
f32=np.float32
def V(*a): return np.array(a,f32)
def L(p): return np.sqrt((p*p).sum(-1))
def sphere(p,c,r): return L(p-V(*c))-r
def ell(p,c,r,rot=None):
    q=p-V(*c)
    if rot is not None: q=q@np.asarray(rot,f32)      # world->local (rot columns = local axes)
    r=V(*r); k0=L(q/r); k1=L(q/(r*r)); return k0*(k0-1)/np.maximum(k1,1e-6)
def cap(p,a,b,ra,rb=None):
    rb=ra if rb is None else rb
    a=V(*a);b=V(*b);ba=b-a;pa=p-a
    h=np.clip((pa@ba)/(ba@ba),0,1)
    return L(pa-h[...,None]*ba)-(ra+(rb-ra)*h)
def box(p,c,h,r=0.):
    q=np.abs(p-V(*c))-V(*h)+r
    return L(np.maximum(q,0))+np.minimum(q.max(-1),0)-r
def su(a,b,k):
    h=np.maximum(k-np.abs(a-b),0)/k; return np.minimum(a,b)-h*h*k*.25
def si(a,b,k): return -su(-a,-b,k)
def ss(a,b,k): return si(a,-b,k)
def rot(ax,deg):
    a=np.radians(deg);c,s=np.cos(a),np.sin(a)
    return np.array({'x':[[1,0,0],[0,c,-s],[0,s,c]],'y':[[c,0,s],[0,1,0],[-s,0,c]],'z':[[c,-s,0],[s,c,0],[0,0,1]]}[ax])
def smooth(x,a,b):
    t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def mesh(fn,lo,hi,h):
    """Polygonise fn over a box. returns verts, tris, sampler(p)->sdf"""
    lo=np.array(lo,float);hi=np.array(hi,float);n=np.ceil((hi-lo)/h).astype(int)+1
    ax=[(lo[i]+h*np.arange(n[i])).astype(f32) for i in range(3)]
    vol=np.empty(n,f32)
    Y,Z=np.meshgrid(ax[1],ax[2],indexing='ij')
    B=24
    for i in range(0,n[0],B):
        xs=ax[0][i:i+B]
        p=np.empty((len(xs),)+Y.shape+(3,),f32); p[...,0]=xs[:,None,None];p[...,1]=Y;p[...,2]=Z
        vol[i:i+B]=fn(p)
    v,f,_,_=marching_cubes(vol,0.,spacing=(h,h,h),gradient_direction='ascent')
    def samp(p): return map_coordinates(vol,((np.asarray(p)-lo)/h).T,order=1,mode='nearest')
    def grad(p,e=None):
        e=e or h*1.5; p=np.asarray(p,float); g=np.stack([samp(p+d)-samp(p-d) for d in np.eye(3)*e],-1)
        return g/np.maximum(np.linalg.norm(g,axis=-1,keepdims=True),1e-9)
    return v+lo,f,samp,grad
