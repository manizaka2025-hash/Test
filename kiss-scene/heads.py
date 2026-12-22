"""Head sculpts. Unit space: head radius ~1, front=-Y, up=+Z, character-left=+X."""
import numpy as np
from sdf import *

DAD=dict(eye=(.32,-.625,.10),er=.285,lid=1.09,open=(51,39,30),mz=-.50,mw=.40,mu=.10,md=.27,my=-.80,
         az0=4)
GIRL=dict(eye=(.365,-.60,.0),er=.315,lid=1.08,open=(52,42,34),mz=-.50,mw=.29,mu=.075,md=.21,my=-.80,
         az0=5)

def eye_ang(p,C,s):
    q=p-V(C['eye'][0]*s,C['eye'][1],C['eye'][2]); r=L(q)
    az=np.degrees(np.arctan2(q[...,0]*s,-q[...,1]))-C['az0']
    el=np.degrees(np.arcsin(np.clip(q[...,2]/np.maximum(r,1e-6),-1,1)))
    return q,r,az,el
def lid_edges(az,C):
    w,u,l=C['open']; t=np.clip(1-(np.abs(az)/w)**2.2,0,1)**.6
    return u*t+2, -l*t+2
_pc={}
def polysdf(name,pts,lo,hi,n=360):
    """signed distance field of a closed 2D contour, cached on a grid"""
    if name not in _pc:
        from skimage.draw import polygon2mask
        gx=np.linspace(lo[0],hi[0],n);gy=np.linspace(lo[1],hi[1],n);G=np.stack(np.meshgrid(gx,gy,indexing='ij'),-1).reshape(-1,2)
        from scipy.spatial import cKDTree
        P=np.concatenate([pts,pts[:1]]);seg=np.linalg.norm(np.diff(P,axis=0),axis=1);t=np.r_[0,np.cumsum(seg)]
        tt=np.linspace(0,t[-1],6000);D=np.stack([np.interp(tt,t,P[:,i]) for i in(0,1)],-1)
        d=cKDTree(D).query(G)[0].reshape(n,n)
        from matplotlib.path import Path
        d[Path(P).contains_points(G).reshape(n,n)]*=-1
        _pc[name]=(d.astype(f32),np.array(lo),(np.array(hi)-lo)/(n-1))
    d,lo_,st=_pc[name]
    return lambda x,y:map_coordinates(d,[(np.asarray(x)-lo_[0])/st[0],(np.asarray(y)-lo_[1])/st[1]],order=1,mode='nearest').astype(f32)
def mouth2d(x,z,C):
    w=C['mw'];u=np.sin(np.linspace(-np.pi/2,np.pi/2,60))
    zu=C['mz']+C['mu']*u**2; zl=zu-C['md']*np.clip(1-np.abs(u)**2.2,0,1)**.55-.012
    P=np.concatenate([np.stack([u*w,zu],-1),np.stack([u*w,zl],-1)[::-1]])
    return polysdf(('m',w),P,(-1.6,-1.8),(1.6,.9),500)(x,z)
def eye2d(az,el,C):
    w=C['open'][0];a=np.sin(np.linspace(-np.pi/2,np.pi/2,60))*w;u,l=lid_edges(a,C)
    P=np.concatenate([np.stack([a,u],-1),np.stack([a,l],-1)[::-1]])
    return polysdf(('e',w,C['er']),P,(-180,-90),(180,90),500)(az,el)

def head_sdf(kind):
    C=DAD if kind=='dad' else GIRL
    def f(p):
        ax=p.copy();ax[...,0]=np.abs(ax[...,0])
        x,z=p[...,0],p[...,2]
        if kind=='dad':
            d=ell(p,(0,.10,.27),(.90,1.0,.93))
            d=su(d,ell(p,(0,-.16,-.45),(.70,.70,.62)),.35)
            d=su(d,ell(p,(0,-.52,-.90),(.36,.30,.22)),.28)     # chin
            d=su(d,sphere(ax,(.42,-.58,-.30),.28),.34)         # cheek
            d=su(d,cap(ax,(.10,-.80,.38),(.46,-.68,.40),.09,.05),.34)  # brow
            d=su(d,cap(p,(0,.16,-.6),(0,.30,-1.75),.44,.47),.22)
        else:
            d=ell(p,(0,.08,.22),(.97,1.0,.92))
            d=su(d,ell(p,(0,-.14,-.38),(.80,.72,.55)),.35)
            d=su(d,ell(p,(0,-.62,-.80),(.24,.22,.15)),.22)
            d=su(d,sphere(ax,(.46,-.52,-.40),.30),.36)
            d=su(d,cap(p,(0,.12,-.6),(0,.18,-1.55),.31,.34),.18)
        # eye bags/lids: shell around the eyeball fused in the face
        e=C['eye'];er=C['er']
        d=su(d,sphere(ax,e,er*C['lid']),.16)
        # nose
        if kind=='dad':
            d=su(d,cap(p,(0,-.86,.10),(0,-1.08,-.20),.085,.135),.13)
            d=su(d,ell(p,(0,-1.12,-.215),(.148,.14,.128)),.08)
            d=su(d,ell(ax,(.128,-1.0,-.255),(.085,.12,.08)),.06)
            d=ss(d,ell(ax,(.075,-1.07,-.36),(.042,.06,.05)),.04)
        else:
            d=su(d,cap(p,(0,-.86,-.05),(0,-.98,-.20),.06,.09),.13)
            d=su(d,sphere(p,(0,-1.015,-.215),.105),.07)
            d=su(d,ell(ax,(.09,-.95,-.24),(.062,.07,.055)),.05)
            d=ss(d,ell(ax,(.048,-1.0,-.315),(.025,.04,.03)),.03)
        # ears
        R=rot('z',24)@rot('x',-10)
        ec=(.90,.14,-.03) if kind=='dad' else (.93,.12,-.12)
        k=1. if kind=='dad' else .92
        ear=ell(ax,(ec[0]+.07,ec[1],ec[2]),(.075,.19*k,.27*k),R)
        ear=su(ear,ell(ax,(ec[0]+.05,ec[1]-.05,ec[2]-.21*k),(.07,.10,.10)),.08)
        ear=ss(ear,ell(ax,(ec[0]+.155,ec[1]-.015,ec[2]+.03),(.075,.115*k,.175*k),R),.05)
        ear=su(ear,ell(ax,(ec[0]+.07,ec[1]-.03,ec[2]-.02),(.045,.045,.11),R),.05)
        d=su(d,ear,.07)
        # smile folds + mouth
        m=mouth2d(x,z,C); front=p[...,1]<-.2
        face=d.copy()
        lip=np.sqrt(np.maximum(m,-.02)**2*.8+np.minimum(np.abs(face+.012),1)**2)-(.052 if kind=='dad' else .047)
        d=np.where(front,su(d,lip,.06),d)
        cav=np.maximum(m,p[...,1]+.28)
        d=ss(d,cav,.035)
        # carve eyes
        q,r,az,el=eye_ang(ax,C,1)
        op=np.radians(eye2d(az,el,C))*np.minimum(r,1)
        op=np.where(q[...,1]>0,1.,op)
        d=ss(d,op,.022)
        d=np.maximum(d,-(sphere(ax,e,er*1.004)))
        return d
    return f,C

# ---- expression deltas (unit space) ----
def jaw(p,C,amt):
    """rotate the lower face about the jaw hinge; amt>0 opens"""
    x,y,z=p.T; u=np.clip(np.abs(x)/C['mw'],0,1);o=np.clip(np.abs(x)/C['mw']-.8,0,1)
    mid=C['mz']+C['mu']*u**2-C['md']*.42*np.clip(1-u**2,0,1)
    w=smooth(mid-z,-.05-.22*o,.09+.25*o)*smooth(-y,-.35,.25)*(1-smooth(-z,1.0,1.35)*smooth(y,-.75,-.35))
    w*=1-.75*smooth(np.abs(x),C['mw']*.7,C['mw']*1.9)*smooth(z,-.75,-.45)
    a=amt*.30*w; hy,hz=.15,-.25; dy,dz=y-hy,z-hz
    c,s=np.cos(a),np.sin(a)
    return np.stack([x*0,dy*c-dz*s*1-dy, dz*c+dy*s-dz],-1)
def smile(p,C,amt):
    x,y,z=p.T;o=np.zeros_like(p);s=np.sign(x);ax=np.abs(x)
    g=np.exp(-((ax-C['mw'])**2+(z-C['mz']-C['mu'])**2+(y+.75)**2*.6)/.045)
    o[:,0]+=s*.07*g;o[:,2]+=.07*g;o[:,1]+=.03*g
    g=np.exp(-((ax-.46)**2+(z+.24)**2+(y+.72)**2)/.05)
    o[:,2]+=.05*g;o[:,1]-=.04*g;return o*amt
def blink(p,C,amt):
    """slide upper lid down along the eyeball (exact spherical path)"""
    o=np.zeros_like(p)
    for s in (1,-1):
        q,r,az,el=eye_ang(p.astype(f32),C,s)
        w,uo,lo_=C['open'];up,lo=lid_edges(az,C); up=np.where(np.abs(az)<w*1.02,up,2); lo=np.where(np.abs(az)<w*1.02,lo,2)
        R=C['er']; near=(1-smooth(r,R*1.13,R*1.42))*(q[:,1]<R*.25)*(1-smooth(np.abs(az),w*1.05,w*1.9))
        meet=lo+(up-lo)*.56
        top=82.
        tu=up+(meet-up)*amt; t=(el-up)/np.maximum(top-up,1)
        mid=(up+lo)/2
        new=np.where(el>=up, tu+t*(top-tu), np.where(el>mid,tu+(el-up),el))
        new=np.where(el>=top,el,new)
        tl=lo+(meet-lo)*amt*.9; new=np.where(el<=mid,np.where(el<lo, el+(tl-lo)*np.clip((el+80)/np.maximum(lo+80,1),0,1),el+(tl-lo)),new)
        e2=np.radians(el+(new-el)*near); cr=np.cos(np.radians(el));k=np.cos(e2)/np.maximum(cr,1e-3)
        rr=r*(1+.012*near*amt)
        t=np.stack([q[:,0]*k,q[:,1]*k,r*np.sin(e2)],-1)*(rr/np.maximum(r,1e-6))[:,None]
        o+=np.where((near>0)[:,None],t-q,0)
    return o
