import numpy as np
from numba import njit
@njit(cache=True)
def extents(src):
    """per source row: first/last non-transparent column (for skipping empty texture)"""
    h,w=src.shape[0],src.shape[1]; e=np.zeros((h,2),np.int64)
    for y in range(h):
        a=w; b=-1
        for x in range(w):
            if src[y,x,3]: 
                if a==w: a=x
                b=x
        e[y,0]=a; e[y,1]=b
    return e
@njit(cache=True,fastmath=True,nogil=True,boundscheck=False)
def _blit(D,S,W,H,w,h,ia,ib,ic,idd,ie,iff,al,plus,ext,he):
    """bilinear premultiplied RGBA8 blit on packed uint32. (ia..iff) maps dst pixel centre -> src pixel space."""
    F=65536.0; du=np.int64(ia*F); dv=np.int64(ib*F); M=np.uint32(0xff00ff); mu=(w-1)<<16; mv=(h-1)<<16; c8=np.uint32(8); R=np.uint32(0x800080)
    for y in range(H):
        u0=ia*.5+ic*(y+.5)+ie-.5; v0=ib*.5+idd*(y+.5)+iff-.5; x0=max(0.0,-u0/ia); x1=min(float(W),(w-1.01-u0)/ia); va=min(v0,v0+ib*W); vb=max(v0,v0+ib*W)
        if vb<0 or va>=h-1: continue
        if he:
            a=w; b=-1
            for j in range(max(0,int(va)-1),min(h,int(vb)+3)): a=min(a,ext[j,0]); b=max(b,ext[j,1])
            if b<0: continue
            x0=max(x0,(a-2-u0)/ia); x1=min(x1,(b+2-u0)/ia)
        a0=int(np.ceil(x0)); a1=int(x1); u=np.int64((u0+ia*a0)*F); v=np.int64((v0+ib*a0)*F); o=y*W
        for x in range(a0,a1):
            if u>=0 and v>=0 and u<mu and v<mv:
                k=np.uintp((v>>16)*w+(u>>16)); p0=S[k]; p1=S[k+np.uintp(1)]; q0=S[k+np.uintp(w)]; q1=S[k+np.uintp(w+1)]
                if (p0|p1|q0|q1)!=0:
                    fx=np.uint32((u>>8)&255); fy=np.uint32((v>>8)&255); gx=np.uint32(256-fx); gy=np.uint32(256-fy)
                    # two channels at a time; keep 8 fractional bits through y via split weights
                    w11=np.uint32((fx*fy+np.uint32(128))>>c8); w10=np.uint32(fx-w11); w01=np.uint32(fy-w11); w00=np.uint32(np.uint32(256)-w11-w10-w01)
                    rb=np.uint32(((p0&M)*w00+(p1&M)*w10+(q0&M)*w01+(q1&M)*w11+R)>>c8)&M
                    ga=np.uint32((((p0>>c8)&M)*w00+((p1>>c8)&M)*w10+((q0>>c8)&M)*w01+((q1>>c8)&M)*w11+R)>>c8)&M
                    if al<256: rb=np.uint32((rb*np.uint32(al))>>c8)&M; ga=np.uint32((ga*np.uint32(al))>>c8)&M
                    A=ga>>np.uint32(16); t=np.uintp(o+x)
                    if plus:
                        d=D[t]; r=min(np.uint32(255),(d&np.uint32(255))+(rb&np.uint32(255))); b=min(np.uint32(255),((d>>np.uint32(16))&np.uint32(255))+(rb>>np.uint32(16))); g=min(np.uint32(255),((d>>c8)&np.uint32(255))+(ga&np.uint32(255)))
                        D[t]=np.uint32(0xff000000)|np.uint32(b<<np.uint32(16))|np.uint32(g<<c8)|r
                    elif A==255: D[t]=rb|np.uint32(ga<<c8)
                    elif A>0:
                        d=D[t]; n=np.uint32(255)-A; m=np.uint32(n+(n>>np.uint32(7)))
                        r2=np.uint32(rb+(np.uint32((d&M)*m+R)>>c8&M)); g2=np.uint32((ga&np.uint32(255))+((((d>>c8)&np.uint32(255))*m+np.uint32(128))>>c8))
                        r=min(np.uint32(255),r2&np.uint32(0xffff)); b=min(np.uint32(255),r2>>np.uint32(16)); g=min(np.uint32(255),g2)
                        D[t]=np.uint32(0xff000000)|np.uint32(b<<np.uint32(16))|np.uint32(g<<c8)|r
            u+=du; v+=dv
_NO=np.zeros((1,2),np.int64)
def blit(dst,src,ia,ib,ic,idd,ie,iff,alpha,plus,ext=None):
    H,W=dst.shape[:2]; h,w=src.shape[:2]
    _blit(dst.reshape(-1).view(np.uint32),src.reshape(-1).view(np.uint32),W,H,w,h,ia,ib,ic,idd,ie,iff,int(alpha*256+.5),plus,_NO if ext is None else ext,ext is not None)
@njit(cache=True,fastmath=True,nogil=True)
def finish(d,vig,gr,oy,ox):
    H,W=d.shape[0],d.shape[1]; gh,gw=gr.shape
    for y in range(H):
        G=gr[(y+oy)%gh]; V=vig[y]; D=d[y]
        for x in range(W):
            g=G[(x+ox)&(gw-1)]; k=V[x]
            for c in range(3):
                q=((D[x,c]*k)>>8)+g; D[x,c]=0 if q<0 else (255 if q>255 else q)
@njit(cache=True,fastmath=True,nogil=True)
def xfade(d,s,a):
    k=int(a*256)
    for y in range(d.shape[0]):
        for x in range(d.shape[1]):
            for c in range(3): d[y,x,c]=(d[y,x,c]*(256-k)+s[y,x,c]*k)>>8
