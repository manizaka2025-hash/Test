"""2.5D engine + illustrated props. Screen-space authoring: a layer at depth d is painted as seen from the
home camera; moving the camera re-projects it with true perspective: s = d/(d-cz), parallax = cam/d."""
import math,os,functools,numpy as np,skia,uharfbuzz as hb
from scipy.ndimage import zoom,gaussian_filter
from fastblit import blit,extents
W,H=1920,1080; PX,PY=380,240
WORK=os.environ.get("TABUK_WORK",".")
sin,cos,pi=math.sin,math.cos,math.pi
def C(h,a=1.0):
    if isinstance(h,int): return h
    h=h.lstrip("#"); return skia.Color(int(h[:2],16),int(h[2:4],16),int(h[4:6],16),int(max(0,min(1,a))*255))
def mix(a,b,t):
    a,b=a.lstrip("#"),b.lstrip("#"); t=max(0,min(1,t))
    return "#"+"".join("%02x"%round(int(a[i:i+2],16)*(1-t)+int(b[i:i+2],16)*t) for i in (0,2,4))
def cl(x,a=0.,b=1.): return max(a,min(b,x))
def ss(a,b,t):
    x=cl((t-a)/(b-a)); return x*x*(3-2*x)
def ease(a,b,t):
    x=cl((t-a)/(b-a)); return x*x*x*(x*(6*x-15)+10)
def P(col=None,a=1.0,**k):
    p=skia.Paint(AntiAlias=True,**k)
    if col is not None: p.setColor(C(col,a))
    return p
def lin(x0,y0,x1,y1,cols,pos=None): return skia.GradientShader.MakeLinear([(x0,y0),(x1,y1)],cols,pos)
def rad(x,y,r,cols,pos=None): return skia.GradientShader.MakeRadial((x,y),r,cols,pos)
def path(pts,close=True,smooth=False):
    p=skia.Path(); p.moveTo(*pts[0])
    if smooth:
        n=len(pts)
        for i in range(n if close else n-1):
            a,b,c,d=[pts[(i+k)%n] if close else pts[max(0,min(n-1,i+k))] for k in (-1,0,1,2)]
            p.cubicTo(b[0]+(c[0]-a[0])/6,b[1]+(c[1]-a[1])/6,c[0]-(d[0]-b[0])/6,c[1]-(d[1]-b[1])/6,*c)
    else:
        for q in pts[1:]: p.lineTo(*q)
    if close: p.close()
    return p
@functools.lru_cache(64)
def _n1(seed): return np.random.default_rng(seed).random(4096)
def n1(x,seed=0):
    r=_n1(seed); i=math.floor(x); f=x-i; f=f*f*(3-2*f); return (r[i%4096]*(1-f)+r[(i+1)%4096]*f)*2-1
def fbm(x,seed=0,o=4): return sum(n1(x*2**k,seed+k)*.5**k for k in range(o))
@functools.lru_cache(None)
def cloud(seed=0,w=1024,h=512,base=4,gain=.55):
    r=np.random.default_rng(seed); a=np.zeros((h,w),np.float32)
    for k in range(6):
        nx,ny=base*2**k,max(2,base*2**k//2); g=r.random((ny,nx),dtype=np.float32); g=np.pad(g,((0,1),(0,1)),mode="wrap")
        z=zoom(g,((h+1)/(ny+1),(w+1)/(nx+1)),order=1)[:h,:w]; a+=z*gain**k
    a=(a-a.min())/(a.max()-a.min()); return a
def alpha_img(a):
    b=(np.clip(a,0,1)*255).astype(np.uint8); return skia.Image.fromarray(np.repeat(b[...,None],4,2).copy(),colorType=skia.kRGBA_8888_ColorType)
def _np_img(rgba): return skia.Image.fromarray(np.ascontiguousarray(rgba),colorType=skia.kRGBA_8888_ColorType)
@functools.lru_cache(None)
def fog_img(seed=3):
    a=cloud(seed); yy=np.linspace(-1,1,a.shape[0])[:,None]; a=np.clip((a-.35)*1.7,0,1)*np.clip(1-yy**2,0,1)**1.3
    x=np.ones(a.shape+(4,),np.float32)*255; x[...,3]*=a; return _np_img(x.astype(np.uint8))   # unpremul white
@functools.lru_cache(None)
def tex_shader():
    a=cloud(11,1024,1024,32,.8); g=np.random.default_rng(5).normal(0,1,(1024,1024)); a=(a-a.mean())/a.std()*.6+gaussian_filter(g,.7)*1.1
    x=np.zeros((1024,1024,4),np.uint8); x[...,:3]=np.where(a>0,255,0)[...,None]; x[...,3]=np.clip(np.abs(a)*14,0,60)
    return _np_img(x).makeShader(skia.TileMode.kMirror,skia.TileMode.kMirror)
def textured(c,p,amt=1.0):
    c.save(); c.clipPath(p,skia.ClipOp.kIntersect,True); q=skia.Paint(Shader=tex_shader()); q.setAlphaf(amt); c.drawPaint(q); c.restore()
def lit(c,p,base,rim,dx=-2,dy=2,shader=None):
    """fill with a sun-side rim: rim colour, then body shifted away from the light inside the same silhouette"""
    c.drawPath(p,P(rim)); c.save(); c.clipPath(p,skia.ClipOp.kIntersect,True); c.translate(dx,dy)
    q=P(base); 
    if shader: q.setShader(shader)
    c.drawPath(p,q); c.restore()
def glow(c,x,y,r,col,a=1.0,add=True):
    q=skia.Paint(AntiAlias=True,Shader=rad(x,y,r,[C(col,a),C(col,a*.35),C(col,a*.08),C(col,0)],[0,.25,.6,1]))
    if add: q.setBlendMode(skia.BlendMode.kPlus)
    c.drawCircle(x,y,r,q)
def sky(c,cols,pos=None):
    q=skia.Paint(Shader=lin(0,-PY,0,H,[C(x) for x in cols],pos),Dither=True); c.drawRect(skia.Rect(-PX*2,-PY*2,W+PX*2,H+PY*2),q)
def ground(c,f,top,bot,rim=None,step=8,tex=1.0,depth=420,x0=-PX,x1=W+PX):
    pts=[(x,f(x)) for x in range(x0,x1+step,step)]; ym=min(y for _,y in pts)
    p=path([(x0,H+PY)]+pts+[(x1+step,H+PY)]); c.drawPath(p,P(Shader=lin(0,ym,0,ym+depth,[C(top),C(bot)]),Dither=True))
    if tex: textured(c,p,tex)
    if rim:
        l=path(pts,False); c.save(); c.clipPath(p,skia.ClipOp.kIntersect,True)
        c.drawPath(l,P(rim,.25,Style=skia.Paint.kStroke_Style,StrokeWidth=22,MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,8)))
        c.drawPath(l,P(rim,.9,Style=skia.Paint.kStroke_Style,StrokeWidth=3)); c.restore()
def dune_f(base,amp,wl,seed,sharp=.0):
    def f(x):
        v=fbm(x/wl+seed*7.3,seed,3); s=1-abs(sin(x/wl*1.3+seed)); return base-amp*(v*.6+s*sharp)
    return f
def dune_faces(c,f,shade,n=9,seed=0,a=.35,x0=-PX,x1=W+PX):
    """wind-carved shadow faces falling off the crest"""
    r=np.random.default_rng(seed)
    for i in range(n):
        x=x0+(x1-x0)*(i+r.random())/n; w=r.uniform(260,620); d=r.uniform(120,330)
        crest=[(x+k*w/14,f(x+k*w/14)) for k in range(15)]
        low=[(x+w*(1-.12)-k*w/10*.8,f(x+w-k*w/10)+d*sin(pi*(k+.6)/11)**.8+4) for k in range(11)]
        y=f(x+w/2); c.drawPath(path(crest+low),P(None,Shader=lin(x,y,x+w*.35,y+d,[C(shade,a),C(shade,0)])))
def ridge_f(base,amp,wl,seed): return lambda x: base-amp*(abs(fbm(x/wl+seed*3.1,seed,5))*1.1+.25*n1(x/wl/2.5,seed+9))
# ---------------------------------------------------------------- props
def camel(c,x,y,s,ph=0,body="#5a3a22",rim="#c98b4a",load=None,flip=False,rider=None,moving=True,cloth="#8c2f28",dark=None):
    dark=dark or mix(body,"#000000",.35); c.save(); c.translate(x,y); c.scale(-s if flip else s,s); bob=sin(ph*2)*1.6 if moving else 0
    def leg(hx,off,front,col):
        a=ph+off; sw=sin(a) if moving else 0; lift=max(0,cos(a))*9 if moving else 0
        kx=hx+sw*11+(3 if front else -4); ky=-58-lift*.5; fx=hx+sw*25; fy=-3-lift
        c.drawPath(path([(hx-11,-112+bob),(hx+11,-112+bob),(kx+5.5,ky),(fx+4,fy-4),(fx+8,fy+2),(fx-6,fy+2),(fx-3.5,fy-6),(kx-5.5,ky)],smooth=False),P(col))
        c.drawCircle(kx,ky,5.8,P(col)); c.drawOval(skia.Rect(fx-7,fy-3,fx+10,fy+4),P(col))
    leg(50,pi+.35,True,dark); leg(-50,pi,False,dark)
    c.save(); c.translate(0,bob); nod=sin(ph*2+1)*2.2 if moving else sin(ph*.5)*1.5
    tail=path([(-76,-128),(-86,-112),(-84,-84),(-80,-84),(-79,-108),(-70,-120)],smooth=True); c.drawPath(tail,P(dark))
    b=path([(-78,-122),(-68,-146),(-42,-152),(-26,-176),(-6,-190),(12,-178),(26,-154),(48,-144),(66,-134),(82,-128),(94,-140),(102,-166),(109,-192+nod),
            (122,-203+nod),(134,-202+nod),(154,-192+nod),(163,-183+nod),(158,-176+nod),(140,-177+nod),(127,-176+nod),(121,-156),(113,-126),(94,-106),(70,-98),(40,-92),(4,-88),(-34,-93),(-62,-98)],smooth=True)
    lit(c,b,body,rim,-1.5,2.5); c.drawPath(path([(116,-200+nod),(111,-207+nod),(121,-204+nod)]),P(body))
    c.drawLine(140,-198+nod,136,-178+nod,P(dark,Style=skia.Paint.kStroke_Style,StrokeWidth=2)); c.restore()
    leg(58,.35,True,body); leg(-58,0,False,body)
    c.save(); c.translate(0,bob)
    if load or rider:
        sd=path([(-36,-160),(-8,-194),(22,-162),(30,-112),(-40,-112)],smooth=False); lit(c,sd,cloth,mix(cloth,rim,.7),-1.5,2)
        for k in range(8): c.drawLine(-38+k*9.5,-112,-38+k*9.5,-103,P(mix(cloth,"#e0b060",.5),Style=skia.Paint.kStroke_Style,StrokeWidth=2))
        c.drawLine(-39,-122,29,-122,P(mix(cloth,"#e0b060",.6),Style=skia.Paint.kStroke_Style,StrokeWidth=3))
    if load:
        for (lx,ly,lw,lh,cc) in [(-46,-168,44,48,"#a5784a"),(4,-170,42,52,"#7d5a3a"),(-26,-206,52,30,"#93683e")]:
            cc=mix(cc,body,.45); lit(c,path([(lx,ly+lh*.3),(lx+lw*.2,ly),(lx+lw*.8,ly),(lx+lw,ly+lh*.35),(lx+lw*.92,ly+lh),(lx+lw*.08,ly+lh)],smooth=True),cc,mix(cc,rim,.6),-1.5,2)
            c.drawLine(lx+lw*.5,ly,lx+lw*.5,ly+lh,P(dark,Style=skia.Paint.kStroke_Style,StrokeWidth=1.6))
    c.restore()
    if rider:
        c.save(); c.translate(-6,-172+bob); c.rotate(sin(ph*2)*1.5); person(c,0,18,.82,0,rider,rim,moving=False,seated=True); c.restore()
    c.restore()
SKIN="#6b4630"
def person(c,x,y,s,ph=0,robe="#c9b18a",rim="#ffe0a8",moving=True,flip=False,turban="#e6d9bd",cloak=None,staff=None,seated=False,arm=0,bow=0,veil=False,skin=SKIN,banner=None,sway=0):
    """faceless robed figure, feet at y, 100 units tall"""
    c.save(); c.translate(x,y); c.scale(-s if flip else s,s); dk=mix(robe,"#000000",.38)
    sw=sin(ph) if moving else 0; bob=-abs(cos(ph))*1.6 if moving else 0
    if not seated:
        for o in (1,-1):
            fx=o*sw*11+o*2; c.drawPath(path([(o*2-3,-26),(o*2+3,-26),(fx+3,-4),(fx+9,-.5),(fx-3,0),(fx-3,-6)]),P(mix(skin,"#000000",.35)))
    c.translate(0,bob)
    if bow: c.translate(0,-40); c.rotate(0); c.translate(0,40)
    if staff:
        c.drawLine(17+sw*3,-2,15,-staff,P("#3a2616",Style=skia.Paint.kStroke_Style,StrokeWidth=2))
        if staff>105: c.drawPath(path([(15,-staff-13),(18,-staff),(12,-staff)]),P("#b9b3a4"))
    if banner:
        c.drawLine(17,-2,15,-150,P("#3a2616",Style=skia.Paint.kStroke_Style,StrokeWidth=2.2)); w=ph*1.3+sway
        top=[(15-k*7,-149+sin(w-k*.55)*k*.55) for k in range(9)]; bot=[(15-k*7,-117+sin(w-k*.55+.3)*k*.6) for k in range(8,-1,-1)]
        lit(c,path(top+bot),banner,mix(banner,rim,.5),1,2)
    h=-10 if not seated else -14; f=sw*3
    body=path([(-10,-80),(0,-85),(10,-80),(13,-62),(13,-38),(17+f,h),(6,h+2),(-6+f*.5,h+1),(-16+f,h),(-13,-38),(-14,-62)],smooth=True) if not seated else \
         path([(-10,-80),(0,-85),(10,-80),(13,-60),(20,-42),(30,-34),(28,-20),(8,-16),(-14,-18),(-15,-40),(-14,-62)],smooth=True)
    lit(c,body,robe,rim,-1.6,1.6,lin(0,-85,0,0,[C(robe),C(dk)]))
    for k in (-6,0,6): c.drawLine(k,-54,k*1.5+f,h-3,P(dk,.55,Style=skia.Paint.kStroke_Style,StrokeWidth=1.2))
    c.drawLine(-13,-47,13,-47,P(dk,Style=skia.Paint.kStroke_Style,StrokeWidth=2.6))
    if cloak:
        k2=mix(cloak,"#000000",.35); lit(c,path([(-9,-82),(2,-85),(4,-70),(-1,-40),(-4+f,h-6),(-20+f*1.6,h-4),(-17,-50)],smooth=True),cloak,mix(cloak,rim,.6),-1.4,1.5,lin(0,-85,0,0,[C(cloak),C(k2)]))
    def limb(a,col):   # a: degrees, 0=down 90=forward 180=up
        r=math.radians(a); ex,ey=3+sin(r)*17,-74+cos(r)*17; r2=math.radians(a+18); hx,hy=ex+sin(r2)*15,ey+cos(r2)*15
        pp=path([(3,-74),(ex,ey),(hx,hy)],False); c.drawPath(pp,P(col,Style=skia.Paint.kStroke_Style,StrokeWidth=8,StrokeCap=skia.Paint.kRound_Cap,StrokeJoin=skia.Paint.kRound_Join)); c.drawCircle(hx+sin(r2)*3,hy+cos(r2)*3,3,P(skin))
    limb(arm if arm else (35 if (staff or banner) else sw*22+6),mix(robe,"#000000",.14))
    c.save(); c.translate(0,-84); c.rotate(bow); c.translate(0,84)
    if veil:
        lit(c,path([(-1,-104),(8,-99),(9,-90),(12,-74),(15,-52),(-15,-46),(-12,-74),(-10,-94)],smooth=True),turban,mix(turban,rim,.6),-1.5,1.5); c.drawOval(skia.Rect(2.5,-99,8.5,-88),P(skin))
    else:
        c.drawRect(skia.Rect(-3.5,-88,3.5,-80),P(mix(skin,"#000000",.25))); c.drawOval(skia.Rect(-6,-101,7,-85),P(skin))
        t2=mix(turban,"#000000",.28)
        c.drawPath(path([(-6,-97),(-9,-86),(-12,-70),(-8,-69),(-4,-86)],smooth=True),P(t2))
        lit(c,path([(-9,-96),(-6,-105),(1,-108),(8,-104),(9.5,-97),(4,-96),(-3,-94)],smooth=True),turban,mix(turban,rim,.7),-1.4,1.4)
        c.drawPath(path([(-8,-98),(0,-102),(8,-103)],False,True),P(t2,.8,Style=skia.Paint.kStroke_Style,StrokeWidth=1.3))
    c.restore(); c.restore()
@functools.lru_cache(None)
def _fr(seed,n=13):
    r=np.random.default_rng(seed); return [(-pi/2+(i-(n-1)/2)*(2.75*pi/2/(n-1))*1.12+r.uniform(-.09,.09),r.uniform(.85,1.12),r.uniform(.3,.6)) for i in range(n)]
def frond(c,L,droop,col,rim,wl=26,w=2.2):
    """one arched palm leaf along +x from the origin"""
    N=wl; pts=[(L*k/N,-L*.30*sin(k/N*pi*.62)+L*droop*(k/N)**2.3) for k in range(N+1)]
    q=skia.Path(); q2=skia.Path()
    for k in range(3,N):
        x,y=pts[k]; tx,ty=pts[k+1][0]-x,pts[k+1][1]-y; m=math.hypot(tx,ty); tx,ty=tx/m,ty/m; l=L*.24*sin(pi*(k/N)**.75)+L*.03
        for sg,dst in ((1,q),(-1,q2)):
            ex,ey=x+tx*l*.75-sg*ty*l*.62,y+ty*l*.75+sg*tx*l*.62+l*.18; dst.moveTo(x-tx*w,y-ty*w); dst.lineTo(ex,ey); dst.lineTo(x+tx*w,y+ty*w); dst.close()
    c.drawPath(q,P(col)); c.drawPath(q2,P(rim)); c.drawPath(path(pts,False),P(mix(col,rim,.5),Style=skia.Paint.kStroke_Style,StrokeWidth=w*1.1))
def palm(c,x,y,h,seed=0,col="#2f4a26",rim="#7f8f3c",trunk="#4a3422",trim="#a87a48",dates=False,sway=0,lean=None,grow=1.0):
    r=np.random.default_rng(seed); lean=r.uniform(-.14,.14) if lean is None else lean; h*=grow; tx=x+h*lean; w=max(h*.028,2)
    def at(k): return x+(tx-x)*k**1.6+sway*k*k*h*.02,y-h*k
    L=[at(k/20) for k in range(21)]; pw=lambda k:w*(1.25-.5*k/20)
    t=path([(a-pw(i),b) for i,(a,b) in enumerate(L)]+[(a+pw(i),b) for i,(a,b) in list(enumerate(L))[::-1]]); lit(c,t,trunk,trim,-w*.5,0)
    for i in range(1,20): a,b=L[i]; c.drawLine(a-pw(i),b,a+pw(i),b+w*.5,P(mix(trunk,"#000000",.4),Style=skia.Paint.kStroke_Style,StrokeWidth=max(1,w*.22)))
    R=h*.42 if grow==1 else h*.42; tx,ty=L[-1]
    for a,m,d in _fr(seed):
        c.save(); c.translate(tx,ty); fl=cos(a)<0; ang=math.degrees(a); 
        if fl: c.scale(-1,1); ang=180-ang
        if ang>180: ang-=360
        c.rotate(ang+sin(sway*1.7+a*3)*1.6); frond(c,R*m,d*max(.25,cos(math.radians(ang))),col,rim,18 if h<260 else 26,max(1.2,h*.0042)); c.restore()
    if dates:
        for k in range(5):
            dx=(k-2)*w*2.3; 
            for j in range(26): rr=np.random.default_rng(k*50+j); c.drawCircle(tx+dx+rr.normal(0,w*.75),ty+w*2.2+rr.uniform(0,w*6)+abs(k-2)*w,w*.42,P(["#8a3b12","#b8621c","#d98a2b"][j%3]))
def house(c,x,y,w,h,col,shade,rim,seed=0,lights=0,door=True,awn=None):
    r=np.random.default_rng(seed); j=lambda:r.uniform(-3,3); p=path([(x+j(),y),(x+j()+w*.02,y-h+j()),(x+w*.3,y-h-3+j()),(x+w-w*.02+j(),y-h+j()),(x+w+j(),y)])
    c.drawPath(p,P(Shader=lin(x,y-h,x+w,y,[C(col),C(shade)]))); textured(c,p,.9)
    c.drawLine(x+w*.02,y-h,x+w*.98,y-h,P(rim,Style=skia.Paint.kStroke_Style,StrokeWidth=max(2,h*.014)))
    for k in range(int(w/38)): c.drawCircle(x+22+k*38,y-h*.87,max(2,h*.013),P(mix(shade,"#000000",.45)))
    dk=mix(shade,"#000000",.6)
    if door:
        dx=x+w*r.uniform(.15,.6); dw=min(w*.24,h*.3); dh=h*.48; q=skia.Path(); q.addRoundRect(skia.Rect(dx,y-dh,dx+dw,y+dw),dw*.45,dw*.45); c.save(); c.clipRect(skia.Rect(x,y-h,x+w,y)); c.drawPath(q,P(dk)); c.restore()
        if awn:
            n=6; aw=dw*1.7; ax=dx-dw*.35; ay=y-dh*1.12
            for k in range(n): c.drawPath(path([(ax+k*aw/n,ay),(ax+(k+1)*aw/n,ay),(ax+(k+1)*aw/n*1.0+(k+1-n/2)*3,ay+dh*.3),(ax+k*aw/n+(k-n/2)*3,ay+dh*.3)]),P(awn if k%2 else "#e2cfa4"))
    for k in range(r.integers(1,4)):
        wx=x+w*(.12+.28*k+r.uniform(0,.08)); wy=y-h*r.uniform(.6,.74); ww=h*.09; on=k<lights
        c.drawRect(skia.Rect(wx,wy,wx+ww,wy+ww*1.5),P("#ffc766" if on else dk))
        if on: glow(c,wx+ww/2,wy+ww*.7,ww*5,"#ff9a3c",.5)
def tent(c,x,y,w,h,col="#7a4b2e",rim="#e0a868",stripe="#e8d6b0"):
    p=path([(x-w/2,y),(x-w*.30,y-h*.72),(x-w*.02,y-h),(x+w*.27,y-h*.74),(x+w/2,y)]); lit(c,p,col,rim,-2,3,lin(x-w/2,y-h,x+w/2,y,[C(mix(col,rim,.35)),C(mix(col,"#000000",.4))]))
    c.save(); c.clipPath(p,skia.ClipOp.kIntersect,True)
    for k in (-.34,-.16,.14,.32): c.drawPath(path([(x+k*w*.5,y-h),(x+k*w*.5+w*.03,y-h),(x+k*w*1.35+w*.05,y),(x+k*w*1.35,y)]),P(stripe,.45))
    c.drawPath(path([(x-w*.03,y-h*.82),(x-w*.12,y),(x+w*.09,y)]),P("#1a0f0a",.85)); c.restore()
    for sg in (-1,1): c.drawLine(x+sg*w*.29,y-h*.73,x+sg*w*.64,y,P(rim,.6,Style=skia.Paint.kStroke_Style,StrokeWidth=1.5))
def jar(c,x,y,h,col="#a55a32",rim="#f0b070"):
    p=path([(x-h*.13,y),(x-h*.33,y-h*.45),(x-h*.16,y-h*.8),(x-h*.19,y-h),(x+h*.19,y-h),(x+h*.16,y-h*.8),(x+h*.33,y-h*.45),(x+h*.13,y)],smooth=True); lit(c,p,col,rim,-h*.03,h*.02,lin(x-h*.3,0,x+h*.35,0,[C(mix(col,"#000000",.5)),C(col)]))
    for k in (.52,.58): c.drawPath(path([(x-h*.3,y-h*k),(x,y-h*(k-.04)),(x+h*.3,y-h*k)],False,True),P(mix(col,"#000000",.45),Style=skia.Paint.kStroke_Style,StrokeWidth=h*.015))
def sack(c,x,y,h,col="#a8834f",rim="#f0c98a"):
    p=path([(x-h*.42,y),(x-h*.45,y-h*.45),(x-h*.14,y-h*.82),(x-h*.2,y-h),(x+h*.2,y-h),(x+h*.12,y-h*.82),(x+h*.45,y-h*.42),(x+h*.4,y)],smooth=True); lit(c,p,col,rim,-h*.03,h*.03,lin(x-h*.4,0,x+h*.4,0,[C(mix(col,"#000000",.5)),C(col)])); textured(c,p)
    c.drawLine(x-h*.14,y-h*.82,x+h*.13,y-h*.82,P("#4a2f1a",Style=skia.Paint.kStroke_Style,StrokeWidth=h*.05))
def lamp(c,x,y,s=1,t=0,top=-600,flame=True):
    c.drawLine(x,top,x,y-40*s,P("#1c120c",Style=skia.Paint.kStroke_Style,StrokeWidth=2.5*s)); fl=1+.10*fbm(t*5+x,3)
    if flame: glow(c,x,y,330*s*fl,"#ff9838",.42*fl); glow(c,x,y,90*s*fl,"#ffd890",.7)
    c.drawPath(path([(x-22*s,y-14*s),(x-30*s,y+10*s),(x-14*s,y+30*s),(x+14*s,y+30*s),(x+30*s,y+10*s),(x+22*s,y-14*s),(x,y-42*s)],smooth=False),P("#5a3414",.75))
    for k in (-20,0,20): c.drawLine(x+k*s,y-14*s,x+k*.7*s,y+30*s,P("#2a180c",Style=skia.Paint.kStroke_Style,StrokeWidth=3*s))
    if flame: c.drawPath(path([(x-7*s,y+18*s),(x+sin(t*9)*2*s,y-14*s*fl),(x+7*s,y+18*s)],smooth=True),P("#fff0c0"))
def tomb(c,x,y,w,h,base,shade,light,seed=0):
    """Nabataean rock-cut facade (Al-Hijr)"""
    p=path([(x,y),(x+w*.03,y-h),(x+w*.97,y-h),(x+w,y)]); c.drawPath(p,P(Shader=lin(x,y-h,x+w*.9,y,[C(light),C(base)]))); textured(c,p,1.2)
    S=lambda cc,wd:P(cc,Style=skia.Paint.kStroke_Style,StrokeWidth=wd)
    c.drawLine(x+w*.03,y-h,x+w*.03,y,S(shade,w*.03))
    n=5; sx=w*.94/2/(n+.3)   # crow-steps
    for sg in (0,1):
        for k in range(n):
            xx=x+w*.03+k*sx if sg==0 else x+w*.97-(k+1)*sx; top=y-h+h*.035*k; c.drawRect(skia.Rect(xx,top,xx+sx,y-h+h*.19),P(mix(light,"#ffffff",.12) if sg==0 else mix(light,shade,.35)))
    c.drawPath(path([(x+w*.03+n*sx,y-h+h*.19),(x+w*.5,y-h+h*.17),(x+w*.97-n*sx,y-h+h*.19),(x+w*.97-n*sx,y-h-2),(x+w*.03+n*sx,y-h-2)]),P(shade))
    for yy,t in ((.20,.030),(.27,.018),(.36,.026)): c.drawRect(skia.Rect(x,y-h+h*yy,x+w,y-h+h*(yy+t)),P(light)); c.drawRect(skia.Rect(x,y-h+h*(yy+t),x+w,y-h+h*(yy+t*1.8)),P(shade,.75))
    for px in (.06,.30,.62,.86): c.drawRect(skia.Rect(x+w*px,y-h*.6,x+w*(px+.08),y),P(Shader=lin(x+w*px,0,x+w*(px+.08),0,[C(light),C(shade)]))); c.drawRect(skia.Rect(x+w*(px-.012),y-h*.625,x+w*(px+.092),y-h*.595),P(light))
    d0,d1=x+w*.42,x+w*.58; c.drawPath(path([(d0-w*.035,y-h*.37),(x+w*.5,y-h*.45),(d1+w*.035,y-h*.37)]),P(light)); c.drawRect(skia.Rect(d0-w*.02,y-h*.37,d1+w*.02,y),P(shade)); c.drawRect(skia.Rect(d0,y-h*.345,d1,y),P("#120806"))
def stars(c,t,n=260,seed=1,ymax=700,a=1.0):
    r=np.random.default_rng(seed); xs=r.uniform(-PX,W+PX,n); ys=r.uniform(-PY,ymax,n); m=r.random(n)**3; q=P("#fff4dd")
    for x,y,k,i in zip(xs,ys,m,range(n)): q.setAlphaf(cl(a*(.25+.75*k)*(1-.7*max(0,y)/ymax)*(.75+.25*sin(t*2+i)))); c.drawCircle(x,y,.7+1.7*k,q)
def moon(c,x,y,r,phase=.3,col="#fff3d6"):
    glow(c,x,y,r*6,"#a9b8e8",.28); p=skia.Path(); p.addCircle(x,y,r); q=skia.Path(); q.addCircle(x+r*phase*2,y-r*phase*.6,r*.98)
    c.drawPath(skia.Op(p,q,skia.PathOp.kDifference_PathOp) if phase<1 else p,P(col))
def birds(c,t,x,y,n=9,seed=0,s=1,col="#2a1a14",v=60):
    r=np.random.default_rng(seed)
    for i in range(n):
        bx=x+r.uniform(-160,160)*s+t*v*r.uniform(.85,1.15); by=y+r.uniform(-60,60)*s-t*v*.18+sin(t+i)*6; f=sin(t*9+i*1.7)*7*s
        c.drawPath(path([(bx-13*s,by-f),(bx-5*s,by-2*s),(bx,by),(bx+5*s,by-2*s),(bx+13*s,by-f)],False,True),P(col,Style=skia.Paint.kStroke_Style,StrokeWidth=2.4*s))
def motes(c,t,n=50,seed=0,col="#ffe2b0",a=.5,vx=30,vy=-6,r0=1,r1=3.5,y0=-100,y1=H+100):
    r=np.random.default_rng(seed); q=P(col); w=W+2*PX
    for i in range(n):
        x=(r.uniform(0,w)+t*vx*r.uniform(.5,1.6))%w-PX; y=y0+(r.uniform(0,y1-y0)+t*vy*r.uniform(.5,1.6)+sin(t*.7+i)*14)%(y1-y0); q.setAlphaf(cl(a*r.uniform(.3,1)*(.6+.4*sin(t*1.3+i*2)))); c.drawCircle(x,y,r.uniform(r0,r1),q)
def rays(c,*a,**k):
    if DIRECT[0] is None: return _rays(c,*a,**k)
    lowres(c.getTotalMatrix(),lambda q:_rays(q,*a,**k),DIRECT[0],1.0,True)
def fog(c,y,h,col,a,t=0,v=14,seed=3,x0=0):
    if DIRECT[0] is None: return _fog(c,y,h,col,a,t,v,seed,x0)
    if a>.004: lowres(c.getTotalMatrix(),lambda q:_fog(q,y,h,col,a,t,v,seed,x0),DIRECT[0])
def _rays(c,x,y,L,col,a,t=0,n=9,spread=(20,160),w=7,seed=0):
    r=np.random.default_rng(seed); q=P(None,Shader=rad(x,y,L,[C(col,a),C(col,a*.5),C(col,0)],[0,.35,1]),BlendMode=skia.BlendMode.kPlus,MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,14))
    for i in range(n):
        an=math.radians(spread[0]+(spread[1]-spread[0])*(i+r.uniform(.1,.9))/n+sin(t*.17+i*2)*1.6); hw=math.radians(w*r.uniform(.3,1)/2)
        c.drawPath(path([(x,y),(x+L*cos(an-hw),y+L*sin(an-hw)),(x+L*cos(an+hw),y+L*sin(an+hw))]),q)
def _fog(c,y,h,col,a,t=0,v=14,seed=3,x0=0):
    q=skia.Paint(ColorFilter=skia.ColorFilters.Blend(C(col),skia.BlendMode.kSrcIn)); q.setAlphaf(a); im=fog_img(seed); w=2700
    o=((t*v+x0)%w)-w-PX
    for k in range(3): c.drawImageRect(im,skia.Rect(o+k*w,y-h/2,o+(k+1)*w+1,y+h/2),skia.SamplingOptions(skia.FilterMode.kLinear),q)
# ---------------------------------------------------------------- type
FN={k:WORK+"/fonts/f%d.ttf"%i for k,i in dict(ital=1,serif=2,bold=3,ar=4,caps=5,naskh=6).items()}
@functools.lru_cache(None)
def face(k): return skia.Typeface.MakeFromFile(FN[k])
@functools.lru_cache(None)
def hbf(k): return hb.Font(hb.Face(hb.Blob.from_file_path(FN[k])))
@functools.lru_cache(256)
def shape(txt,k,size,ls=0):
    b=hb.Buffer(); b.add_str(txt); b.guess_segment_properties(); f=hbf(k); hb.shape(f,b,{"liga":ls==0}); u=size/f.face.upem; x=0; g=[];p=[]
    for i,q in zip(b.glyph_infos,b.glyph_positions): g.append(i.codepoint); p.append((x+q.x_offset*u,-q.y_offset*u)); x+=q.x_advance*u+ls
    return g,p,x-ls
def text(c,txt,x,y,size,k="serif",col="#fff3dc",a=1.0,ls=0,align=0,shadow=.6,blur=0):
    g,p,w=shape(txt,k,size,ls); ox=x-(w/2 if align==0 else (w if align>0 else 0)); bl=skia.TextBlobBuilder(); bl.allocRunPos(skia.Font(face(k),size),g,[skia.Point(*q) for q in p]); b=bl.make()
    if a<=.003: return w
    if shadow: c.drawTextBlob(b,ox,y+size*.03,P("#000000",a*shadow,MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,size*.16)))
    q=P(col,a); 
    if blur>.2: q.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,blur))
    c.drawTextBlob(b,ox,y,q); return w
def quote(c,t,t0,t1,lines,ref=None,y=850,size=54,k="ital",x=W/2,col="#fff3dc",dark=.55,speed=.085):
    """word-by-word reveal, screen space"""
    a=ss(t0-.3,t0+.4,t)*(1-ss(t1,t1+.7,t))
    if a<=0: return
    n=len(lines); hh=size*1.22*n+(60 if ref else 0); yc=y+hh/2-size
    c.save(); c.translate(x,yc); c.scale(1,.30); c.drawCircle(0,0,1150,P(None,Shader=rad(0,0,1150,[C("#000000",a*dark),C("#000000",a*dark*.75),C("#000000",0)],[0,.45,1]))); c.restore()
    i=0
    for j,l in enumerate(lines):
        ws=l.split(" "); sp=shape(" ",k,size)[2]; wd=[shape(w,k,size)[2] for w in ws]; xx=x-(sum(wd)+sp*(len(ws)-1))/2
        for w,d in zip(ws,wd):
            r=ss(t0+i*speed*2,t0+i*speed*2+.6,t); text(c,w,xx,y+j*size*1.22+(1-r)*12,size,k,col,a*r,align=-1,blur=(1-r)*6); xx+=d+sp; i+=1
    if ref: text(c,ref,x,y+n*size*1.22+14,24,"caps","#e8c27a",a*ss(t0+.8,t0+1.6,t),ls=3)
# ---------------------------------------------------------------- compositor
def wrap_np(b): return skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(b.shape[1],b.shape[0],skia.kRGBA_8888_ColorType,skia.kPremul_AlphaType),b,b.strides[0])
DIRECT=[None]   # frame buffer while a dynamic layer may bypass skia for big soft elements
Q=4; _sb=np.zeros((H//Q+2,W//Q+2,4),np.uint8); _ss=wrap_np(_sb)
def lowres(m,fn,buf,alpha=1.0,plus=False,blur=0):
    """draw fn at quarter resolution under matrix m, then upsample straight into the frame"""
    c=_ss.getCanvas(); c.clear(0); c.save(); c.translate(1,1); c.scale(1/Q,1/Q); c.concat(m)
    if blur: c.saveLayer(None,skia.Paint(ImageFilter=skia.ImageFilters.Blur(blur,blur)))
    d,DIRECT[0]=DIRECT[0],None; fn(c); DIRECT[0]=d
    if blur: c.restore()
    c.restore(); blit(buf,_sb,1/Q,0.,0.,1/Q,1.,1.,alpha,plus)
class L:
    def __init__(s,d,st=None,dyn=None,blur=0,a=None,off=None): s.d,s.st,s.dyn,s.blur,s.a,s.off,s.im=d,st,dyn,blur,a,off,None
    def build(s):
        if s.st and s.im is None:
            f=skia.Surface(W+2*PX,H+2*PY)
            with f as c:
                c.translate(PX,PY)
                if s.blur: c.saveLayer(None,skia.Paint(ImageFilter=skia.ImageFilters.Blur(s.blur,s.blur)))
                s.st(c)
                if s.blur: c.restore()
            s.im=_arr(f)
def _arr(f):
    a=np.zeros((H+2*PY,W+2*PX,4),np.uint8); f.readPixels(skia.ImageInfo.Make(W+2*PX,H+2*PY,skia.kRGBA_8888_ColorType,skia.kPremul_AlphaType),a,a.strides[0],0,0); return a,extents(a)
def render(c,shot,t,buf):
    cx,cy,cz,roll=shot.cam(t); cx+=fbm(t*.13,41,2)*9; cy+=fbm(t*.11,42,2)*6; roll+=fbm(t*.09,43,2)*.12
    c.save(); c.translate(W/2,H/2); c.rotate(roll); c.translate(-W/2,-H/2)
    for l in shot.layers:
        a=1.0 if l.a is None else cl(l.a(t))
        if a<=.004: continue
        s=l.d/(l.d-cz) if l.d-cz>.05 else 20
        c.save(); c.translate(W/2-cx*s/l.d,H/2-cy*s/l.d); c.scale(s,s); c.translate(-W/2,-H/2)
        if l.off: c.translate(*l.off(t))
        m=c.getTotalMatrix()
        if l.st:
            l.build(); im,ex=l.im; iv=skia.Matrix(); m.invert(iv); blit(buf,im,iv.getScaleX(),iv.getSkewY(),iv.getSkewX(),iv.getScaleY(),iv.getTranslateX()+PX,iv.getTranslateY()+PY,a,False,ex)
        if l.dyn:
            if l.blur: lowres(m,lambda q:l.dyn(q,t),buf,a,False,l.blur)
            elif a<1: c.saveLayerAlpha(None,int(a*255)); l.dyn(c,t); c.restore()
            else: DIRECT[0]=buf; l.dyn(c,t); DIRECT[0]=None
        c.restore()
    c.restore()
class Shot:
    def __init__(s,layers,cam,over=None,grade=None): s.layers,s.cam,s.over,s.grade=layers,cam,over,grade
def dolly(D,a,b,mid=None):
    def f(t):
        k=.5-.5*cos(pi*cl(t/D)); k=.35*k+.65*cl(t/D)     # nearly linear: never fully stops
        return tuple(p+(q-p)*k for p,q in zip(a,b))
    return f
