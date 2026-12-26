"""Shared looks: paper canvas, engraved/gold cutouts, old-TV (CRT) treatment."""
import numpy as np, cv2
W,H=1080,1920
_r=np.random.default_rng(7)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
GOLD=np.float32([58,146,196])            # BGR
def fbm(h,w,seed,base=6,octs=5):
    r=np.random.default_rng(seed); o=np.zeros((h,w),np.float32); amp=1; t=0
    for k in range(octs):
        n=base*2**k; g=r.random((max(2,n*h//w),n)).astype(np.float32)
        o+=amp*cv2.resize(g,(w,h),interpolation=cv2.INTER_CUBIC); t+=amp; amp*=.55
    return o/t
def paper(seed=1):
    """warm ivory wall: soft light falloff, plaster bump, stains, palm-like window shadow"""
    b=fbm(H,W,seed,40,4); bump=cv2.Sobel(b,cv2.CV_32F,1,1,ksize=3)*7
    st=fbm(H,W,seed+9,3,4); d=np.hypot((xx-W*.42)/W,(yy-H*.40)/H)
    L=1.02-.34*np.clip(d-.12,0,1)**1.2+bump*.10-(np.clip(st-.55,0,1)*.35)
    im=L[...,None]*np.float32([186,211,224])
    sh=np.zeros((H,W),np.float32)          # palm frond shadow, upper right
    q=lambda t:np.array([W*1.03-t*470-90*t*t,40+t*720])
    for i in range(30):
        t=i/29; b0=q(t)
        for sd in (-1,1):
            a=np.radians(118+sd*52-t*16); l=330*np.sin(np.pi*(.18+.78*t)); d=np.array([np.cos(a),np.sin(a)]); n_=np.array([-d[1],d[0]])
            p=np.array([b0,b0+d*l*.4+n_*7,b0+d*l,b0+d*l*.4-n_*7],np.int32); cv2.fillPoly(sh,[p],1,cv2.LINE_AA)
    sh=cv2.GaussianBlur(sh,(0,0),6)
    return np.clip(im*(1-.13*sh[...,None]),0,255)
def engrave(bgra,gold=0.0,mask=None,seed=3):
    """cutout -> high-contrast antique print: warm mono, line screen, grain, scratches; gold on `mask` or by amount"""
    a=bgra[...,3].astype(np.float32)/255; h,w=a.shape
    g=cv2.cvtColor(bgra[...,:3],cv2.COLOR_BGR2GRAY)
    g=cv2.createCLAHE(3.0,(6,6)).apply(g).astype(np.float32)/255
    v=g[a>.5]; lo,hi=np.percentile(v,[2,98]); g=np.clip((g-lo)/max(.05,hi-lo),0,1)
    g=np.clip(g+1.1*(g-cv2.GaussianBlur(g,(0,0),3)),0,1)
    Y,X=np.mgrid[0:h,0:w].astype(np.float32)
    scr=.5+.5*np.sin((X*.55+Y*.83+14*g)*2*np.pi/6.5)            # engraving lines follow tone
    g=g*(1-.24*(1-g)*scr*1.6)
    r=np.random.default_rng(seed); g+=r.normal(0,.045,(h,w)).astype(np.float32)
    wear=fbm(h,w,seed+2,8,5); g=np.where(wear>.70,g+(wear-.70)*1.6,g)
    sc=np.zeros((h,w),np.float32)
    for _ in range(16):
        p=r.integers(0,[w,h]); q=p+r.normal(0,[w*.05,h*.22]).astype(int)
        cv2.line(sc,tuple(int(i) for i in p),tuple(int(i) for i in q),float(r.uniform(.12,.4)),1,cv2.LINE_AA)
    g=np.clip(g+sc*.5,0,1)[...,None]
    def ramp(stops): return np.stack([np.interp(g[...,0],[0,.35,.7,1],[s[i] for s in stops]) for i in range(3)],-1).astype(np.float32)
    mono=ramp([(16,18,22),(74,82,90),(168,184,194),(232,244,250)])
    au=ramp([(8,22,40),(28,92,148),(84,184,232),(196,240,255)])
    m=np.full((h,w),gold,np.float32) if mask is None else np.maximum(mask.astype(np.float32),gold)
    col=mono*(1-m[...,None])+au*m[...,None]
    return np.dstack([np.clip(col,0,255),a*255]).astype(np.float32)
# ---------- old TV
_k=((xx-W/2)/(W/2))**2,((yy-H/2)/(H/2))**2
_mx=(xx-W/2)*(1+.045*_k[1])+W/2; _my=(yy-H/2)*(1+.030*_k[0])+H/2
_r2=_k[0]*.55+_k[1]*.60; VIG=np.clip(1.06-.62*np.clip(_r2-.25,0,None),0,1)[...,None]
SCAN=(.80+.20*np.sin(yy*2*np.pi/5)**2)[...,None]*1.12
MASKP=np.ones((1,W,3),np.float32)
for c in range(3): MASKP[0,(2-c)::3,c]=1.10; MASKP[0,(1-c)%3::3,c]*=.95
def grade(im):
    """black / gold luxury: warm split-tone, crushed blacks, creamy highlights"""
    x=np.clip(im,0,255)/255; g=(x*np.float32([.114,.587,.299])).sum(-1,keepdims=True)
    g=np.clip((g-.045)*1.16,0,1); g=g*g*(3-2*g)*.55+g*.45
    t=np.stack([np.interp(g[...,0],[0,.25,.55,.85,1],v) for v in ((9,24,82,176,226),(10,46,142,224,246),(13,72,196,250,255))],-1).astype(np.float32)
    return t*.80+x*255*.20
def crt(im,t,strength=1.0,seed=0,scan=1.0,ca=5):
    r=np.random.default_rng(seed*9973+t); s=strength
    im=im.astype(np.float32)
    jit=(np.sin(yy[:,0]*.013+t*.9)*1.6+r.normal(0,.7,H))*s                 # line jitter
    band=(t*23)%(H+500)-250; w=np.exp(-((yy[:,0]-band)/70)**2)
    jit=jit+w*s*(9*np.sin(yy[:,0]*.055+t*1.7)+5*np.sin(yy[:,0]*.13-t))                                  # rolling tear
    mx=_mx+jit[:,None].astype(np.float32)
    ch=[cv2.remap(im[...,c],mx+o,_my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT) for c,o in ((0,ca),(1,0),(2,-ca))]
    im=np.dstack(ch)
    sm=cv2.resize(im,(W//8,H//8),interpolation=cv2.INTER_AREA); im=im+(.30 if scan>.9 else .05)*cv2.resize(cv2.GaussianBlur(np.clip(sm-90,0,None),(0,0),6),(W,H))
    n=cv2.resize(r.normal(0,1,(H//3,W//3)).astype(np.float32),(W,H),interpolation=cv2.INTER_NEAREST)
    im=im*(1+(SCAN-1)*scan)*(1+(MASKP-1)*scan)+(n*13*s)[...,None]+(w*26*s)[:,None,None]
    for _ in range(r.poisson(2.2*s)):                                    # dropouts
        y=int(r.integers(0,H-4)); x=int(r.integers(0,W-80)); im[y:y+3,x:x+int(r.integers(40,420))]+=110
    return np.clip(im*(1+(VIG-1)*(.45+.55*scan))*(1+.035*np.sin(t*2.4)*s),0,255)
