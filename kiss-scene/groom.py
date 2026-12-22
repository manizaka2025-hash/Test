"""Strand grooming in unit head space."""
import numpy as np
from scipy.spatial import cKDTree
from sdf import smooth
nrm=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def roots(v,mask,n,rng):
    i=np.flatnonzero(mask); return v[rng.choice(i,n)]+rng.normal(0,.008,(n,3))
def grow(r,dirf,ln,samp,grad,off,n=9,lift=.8,rng=None):
    P=[r-grad(r)*.02]; p=r.copy(); st=(ln/(n-1))[:,None]
    for i in range(1,n):
        s=i/(n-1); g=grad(p); d=nrm(nrm(dirf(p,s))+g*lift*(1-s)**2); p=p+d*st
        sd=samp(p); tgt=off*min(1,s*2.2); p=p+grad(p)*np.maximum(tgt-sd,0)[:,None]
        P.append(p.copy())
    return np.stack(P,1)
def clump(P,k,amt,rng,power=1.5):
    g=rng.choice(len(P),k,replace=False); _,j=cKDTree(P[g,0]).query(P[:,0]); G=P[g][j]
    s=np.linspace(0,1,P.shape[1])**power; return P+(G-P)*(s*amt)[None,:,None]
def frizz(P,a,rng):
    s=np.linspace(0,1,P.shape[1])[None,:,None]; return P+rng.normal(0,a,(len(P),1,3))*s+rng.normal(0,a*.25,P.shape)*s
def hairline(p,kind):
    y=p[:,1]; a=np.abs(p[:,0])
    if kind=='dad': zh=np.interp(y,[-1,-.66,-.5,-.36,-.22,-.05,.24,.34,.6,1.2],[.84,.80,.66,.42,.0,.02,.10,-.30,-.48,-.50])
    else: zh=np.interp(y,[-1,-.66,-.5,-.34,-.2,-.02,.24,.34,.6,1.2],[.72,.68,.50,.16,-.12,.02,-.02,-.36,-.48,-.50])
    return p[:,2]-zh
def dad_hair(v,samp,grad,rng,N):
    hl=hairline(v,'dad'); m=(hl>0)&(samp(v)>-.01)&~((np.abs(v[:,0])>.88)&(np.abs(v[:,1]-.14)<.24)&(v[:,2]<.27))
    r=roots(v,m,N,rng); top=smooth(r[:,2],.62,.92); fr=smooth(-r[:,1],-.15,.62)*top
    def D(p,s):
        side=np.stack([p[:,0]*0,p[:,0]*0+.85,p[:,0]*0-.5],-1)
        tp=np.stack([.62-.0*p[:,0]+.0*s,.50+.35*s-fr*.55*(1-s),.10+fr*1.35*(1-s*1.15)],-1)
        return side*(1-top[:,None])+tp*top[:,None]
    ln=(.19+.26*top+.24*fr)*rng.uniform(.8,1.08,N)
    P=grow(r,D,ln,samp,grad,.045+.10*top+.05*fr,11,.9)
    return frizz(clump(P,260*max(1,N//12000),.72,rng),.010,rng)
TIE=np.array([.74,.34,.66])
def girl_hair(v,samp,grad,rng,N):
    hl=hairline(v,'girl'); m=(hl>0)&~((np.abs(v[:,0])>.88)&(np.abs(v[:,1]-.12)<.24)&(v[:,2]<.16))
    r=roots(v,m,N,rng); sg=np.where(r[:,0]>=0,1.,-1.)[:,None]; T=TIE*np.array([1,1,1])*np.concatenate([sg,sg*0+1,sg*0+1],1)
    T=T+rng.normal(0,.035,(N,3)); n=11;P=[r-grad(r)*.02]
    h=rng.uniform(.03,.085,N)
    for i in range(1,n):
        s=i/(n-1);e=s; p=r*(1-e)+T*e; 
        for _ in range(4):
            sd=samp(p);p=p+grad(p)*((h*min(1,s*4)-sd)*(1. if s<.93 else .5))[:,None]
        P.append(p)
    return frizz(clump(np.stack(P,1),160,.45,rng,1.),.006,rng)
def girl_fringe(v,samp,grad,rng,N):
    m=(hairline(v,'girl')>0)&(v[:,1]<-.28)&(np.abs(v[:,0])<.50)&(v[:,2]>.70)
    r=roots(v,m,N,rng)
    def D(p,s): return np.stack([.50*np.sign(r[:,0]+.16)*(.35+s)+r[:,0]*.4,-.55+.2*s+0*r[:,0],-.45-.75*s+0*r[:,0]],-1)
    ln=(.30+.36*smooth(r[:,2],.7,1.05))*rng.uniform(.85,1.05,N)
    P=grow(r,D,ln,samp,grad,rng.uniform(.05,.10,N),10,.6); return frizz(clump(P,46,.85,rng,1.2),.006,rng)
def pigtail(rng,N,sgn):
    """local to the tie; outward=+x*sgn. plump, springy tuft with curled tips"""
    a=rng.uniform(0,2*np.pi,N);q=np.sqrt(rng.uniform(0,1,N)); s=np.linspace(0,1,15)[None]
    c=np.stack([.52*np.sin(s*1.75),.10*s,.20*np.sin(s*2.6)-.50*s**2.0],-1)     # centre curve
    R=(.05+.20*np.sin(np.pi*np.clip(s*.93+.03,0,1))**.8*(1-.25*s))
    l=rng.uniform(.82,1.06,N)[:,None]
    P=c*l[...,None]+np.stack([.45*np.cos(a)[:,None]*0+q[:,None]*np.sin(a)[:,None]*R*.55,q[:,None]*np.cos(a)[:,None]*R,q[:,None]*np.sin(a)[:,None]*R*.85],-1)
    P=clump(P,34,.0,rng); g=rng.choice(N,30,replace=False);_,j=cKDTree(P[g,7]).query(P[:,7]);t=(s[0]**1.6*.72)[None,:,None];P=P+(P[g][j]-P)*t
    cu=(s[0]**3)[None,:]; ph=j*1.7; P[...,2]+=cu*.13*np.cos(ph)[:,None]*0+cu*.10; P[...,0]+=cu*.09*np.sin(ph)[:,None]
    P[...,0]*=sgn; return frizz(P,.006,rng)
def brow(v,samp,grad,rng,N,kind):
    if kind=='dad': X=np.array([.10,.24,.42,.60]);Z=np.array([.500,.535,.535,.43]);w=.036;l=.13
    else: X=np.array([.18,.30,.46,.60]);Z=np.array([.475,.505,.50,.43]);w=.018;l=.12
    u=rng.uniform(0,1,N)**.9; x=np.interp(u,[0,.33,.66,1],X);tz=np.interp(x,X,Z); ta=np.interp(u,[0,.15,.6,1],[.75,1,.9,.25])
    x0=x;z=tz+rng.uniform(-1,1,N)*w*ta; y=np.full(N,-1.4)
    p=np.stack([x0,y,z],-1)
    for _ in range(40): p[:,1]+=np.maximum(samp(p),0)*.8
    def D(p,s): return np.stack([.9+0*x,.25+0*x,(1-u)*.55-.30-(z-tz)/w*.30],-1)
    P=grow(p,D,l*rng.uniform(.7,1.1,N),samp,grad,np.full(N,.035),6,.55); return frizz(P,.004,rng)
