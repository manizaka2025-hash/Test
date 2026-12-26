"""Vintage-luxury cut of the coaching reel: old-TV speaker + engraved paper collage.
usage: make_luxury.py SOURCE.mp4 AUDIO_FROM.mp4 OUT.mp4 [--frames a,b,.. --sheet x.jpg]"""
import argparse,subprocess,math,os,sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
import vintage as v
from vintage import W,H
cv2.setNumThreads(1); HERE=os.path.dirname(os.path.abspath(__file__))
ap=argparse.ArgumentParser(); [ap.add_argument(x) for x in('src','aud','out')]; ap.add_argument('--frames'); ap.add_argument('--sheet'); ap.add_argument('--zone',default='reels',choices=['reels','shorts']); ap.add_argument('--guides',action='store_true'); a=ap.parse_args()
# platform-safe rectangle in a 1080x1920 frame: Reels 14% top / 35% bottom / 6% sides, Shorts 288/672/48/192 px
ZL,ZT,ZR,ZB=dict(reels=(65,269,1015,1248),shorts=(48,288,888,1248))[a.zone]; CX=(ZL+ZR)//2; ZW=ZR-ZL
FPS=30000/1001; F=lambda t:int(round(t*FPS))
# identical trim to make_reel.py so the finished audio lines up: (in, out, framing scale, head x)
SH=[(10.94,11.97,1.00,968),(11.99,13.60,1.24,960),(13.60,16.09,1.00,944),(16.35,18.22,1.22,968),(18.92,20.24,1.00,956),(20.24,22.28,1.26,938),
 (22.46,25.00,1.0,952),(25.06,26.12,1.22,954),(26.40,27.47,1.0,942),(27.50,29.39,1.24,932),(29.79,31.06,1.00,948),(31.06,33.40,1.26,976)]
shots=[];o=0
for s,e,z,cx in SH: shots.append((F(s),F(e)-F(s),o,z,cx)); o+=F(e)-F(s)
TOTAL=o+20      # hold the last frame's scene before the tube switches off
def tl(t):
    for f0,n,o,_,_ in shots:
        if f0-1<=t*FPS<f0+n: return o+t*FPS-f0
    raise ValueError(t)
ease=lambda p:1-(1-min(max(p,0),1))**4
# ---------------------------------------------------------------- text
FN=dict(sans='/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',sansi='/usr/share/fonts/truetype/liberation/LiberationSans-BoldItalic.ttf',
 serif=HERE+'/assets/fonts/PlayfairDisplay_400Regular.ttf',ital=HERE+'/assets/fonts/PlayfairDisplay_400Regular_Italic.ttf',italb=HERE+'/assets/fonts/PlayfairDisplay_700Bold_Italic.ttf',black=HERE+'/assets/fonts/PlayfairDisplay_900Black_Italic.ttf')
TR=dict(sans=-.045,sansi=-.045,serif=-.02,ital=-.015,italb=-.012,black=-.02)
def ramp(w,stops):
    u=np.linspace(0,1,w); return np.stack([np.interp(u,np.linspace(0,1,len(stops)),[s[i] for s in stops]) for i in range(3)],-1).astype(np.float32)[None]
def line(words,font,size,y,style,align='c',x=None):
    """style: ink | gold (on paper) | white | glow (gold on TV)"""
    x=CX if x is None else x
    while True:
        f=ImageFont.truetype(FN[font],size); tr=TR[font]*size; pos=[];cur=0
        for w,t in words:
            g=[];c0=cur
            for n,c in enumerate(w):
                g.append((c,cur)); cur+=(f.getlength(w[n:n+2])-f.getlength(w[n+1:n+2]) if n+1<len(w) else f.getlength(c))+tr
            pos.append((g,t,c0,cur)); cur+=size*.27
        tot=pos[-1][3]
        if tot<=ZW-56: break
        size-=2
    x0={'c':x-tot/2,'r':x-tot,'l':x}[align]; out=[]
    y0,y1=int(y-size*1.25),int(y+size*.55); full={'gold':ramp(W,[(14,78,132)]*2),'glow':None}.get(style)
    for g,t,_,_ in pos:
        m=Image.new('L',(W,y1-y0)); d=ImageDraw.Draw(m)
        for c,gx in g: d.text((x0+gx,y-y0),c,font=f,fill=255,anchor='ls')
        A=np.asarray(m,np.float32)/255; u=np.clip((np.arange(W)-x0)/tot,0,1)
        k={'gold':[(16,82,136),(58,150,206),(20,92,150)],'glow':[(62,176,226),(170,240,255),(60,164,222)],'ink':[(20,22,26)]*2,'white':[(255,255,255)]*2}[style]
        col=np.stack([np.interp(u,np.linspace(0,1,len(k)),[c[i] for c in k]) for i in range(3)],-1).astype(np.float32)[None]
        if style=='gold':                                    # foil: lighter top edge, grain
            col=col*np.interp(np.arange(y1-y0),[size*.35,size*1.25],[1.25,.86]).astype(np.float32)[:,None,None]
        G=cv2.GaussianBlur(A,(0,0),18)*.75+cv2.GaussianBlur(A,(0,0),6)*.5 if style in('glow','white') else None
        ys,xs=np.nonzero(A>.04); assert xs.min()>=ZL and xs.max()<=ZR and ys.min()+y0>=ZT and ys.max()+y0<=ZB,('text outside zone',words,xs.min(),xs.max(),ys.min()+y0,ys.max()+y0)
        out.append((tl(t),y0,A,col,G,np.float32([30,150,215]) if style=='glow' else np.float32([120,130,140])))
    return out
def draw_words(im,ws,t):
    for t0,y0,A,col,G,gc in ws:
        p=(t-t0+2)/6
        if p<=0: continue
        p=min(p,1); e=1-(1-p)**2; y=y0+int(round((1-e)*22)); A_=A if p==1 else cv2.GaussianBlur(A,(0,0),.1+8*(1-e))
        r=im[y:y+A.shape[0]]
        if G is not None: r[:]=255-(255-r)*(1-(G*e*.6)[...,None]*gc/255)
        al=(A_*e)[...,None]; r[:]=r*(1-al)+col*al
# ---------------------------------------------------------------- cutouts
def specs(c,h):
    """gold round spectacles on the bust, drawn 2x in the crop's own pixels"""
    k=2; m=np.zeros((h.shape[0]*k,h.shape[1]*k),np.float32); L=m.copy(); hi=m.copy()
    q=lambda p:(int(p[0]*k),int(p[1]*k)); l,r=(294,368),(453,336); ang=-11.4
    for p,rx in((l,72),(r,66)):
        cv2.ellipse(L,q(p),(rx*k,66*k),ang,0,360,1,-1,cv2.LINE_AA); cv2.ellipse(m,q(p),(rx*k,66*k),ang,0,360,1,9*k,cv2.LINE_AA)
        cv2.ellipse(hi,q((p[0]-18,p[1]-20)),(34*k,30*k),ang,185,265,1,7*k,cv2.LINE_AA)
    cv2.ellipse(m,q((376,346)),(17*k,13*k),ang,180,360,1,8*k,cv2.LINE_AA)
    cv2.line(m,q((224,380)),q((206,372)),1,9*k,cv2.LINE_AA); cv2.line(m,q((518,322)),q((534,316)),1,9*k,cv2.LINE_AA)
    m,L,hi=[cv2.resize(i,(h.shape[1],h.shape[0]),interpolation=cv2.INTER_AREA)[...,None] for i in(m,L,hi)]
    g=c[...,:3]; g=g*(1-L*.72)+np.float32([20,120,190])*L*.72*(.45+.75*g.mean(-1,keepdims=True)/255)
    sh=cv2.GaussianBlur(np.roll(m[...,0],7,0),(0,0),4)[...,None]; g=g*(1-.5*sh)
    yy=np.mgrid[0:h.shape[0],0:h.shape[1]][0][...,None]; met=np.float32([70,180,232])*(.75+.45*np.sin(yy*.09+1))
    g=g*(1-m)+met*m; g=g+hi*105
    return np.dstack([np.clip(g,0,255),c[...,3]])
def load(n,size,gold=0,crop=1.0):
    c=cv2.imread(f'{HERE}/assets/cutouts/{n}.png',-1); ys,xs=np.nonzero(c[...,3]>40); c=c[ys.min():ys.max()+1,xs.min():xs.max()+1]; c=c[:int(len(c)*crop)]
    e=v.engrave(c,gold)
    if n=='bust': e=specs(e,c)
    s=size/max(c.shape[:2]); e[...,:3]*=e[...,3:]/255                # premultiplied
    return cv2.resize(e,None,fx=s,fy=s,interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC)
SP=dict(bust=load('bust',640,0,.60),globe=load('globe',500),key=load('key',640,1),hands=load('hands',min(800,ZW-100)),trophy=load('trophy',600,1),stopwatch=load('stopwatch',440),
 register=load('register',560),glove=load('glove',600),ring=load('ring',430,1),child=load('child',620,0,.885),watch=load('watch',450,1))
SP['bust']*=np.interp(np.arange(len(SP['bust'])),[len(SP['bust'])-110,len(SP['bust'])-8],[1,0]).astype(np.float32)[:,None,None]
# graphics exist only inside the zone, feathering out before its edge
_d=np.minimum.reduce([v.xx-ZL,ZR-v.xx,v.yy-ZT,ZB-v.yy]); ZMASK=np.clip((_d-2)/22,0,1)[...,None]
def put(im,sp,cx,cy,sc=1,rot=0,blur=0,alpha=1,shadow=.55):
    h,w=sp.shape[:2]; c,s=math.cos(math.radians(rot))*sc,math.sin(math.radians(rot))*sc
    M=np.float32([[c,-s,cx-c*w/2+s*h/2],[s,c,cy-s*w/2-c*h/2]])
    L=cv2.warpAffine(sp,M,(W,H),flags=cv2.INTER_LINEAR)
    if blur>.4: L=cv2.GaussianBlur(L,(0,0),blur)
    A=L[...,3]/255*alpha
    q=cv2.resize(A,(W//4,H//4),interpolation=cv2.INTER_AREA)
    q=cv2.warpAffine(q,np.float32([[1,0,11],[0,1,14]]),(W//4,H//4)); q=.6*cv2.GaussianBlur(q,(0,0),9)+.4*cv2.GaussianBlur(q,(0,0),3)
    im*=1-shadow*cv2.resize(q,(W,H))[...,None]*np.float32([1,.95,.90])
    im*=1-A[...,None]; im+=L[...,:3]*alpha
# ---------------------------------------------------------------- decor (p = 0..1 draw-on)
INK=(30,34,40); GO=(34,112,170)
def cross(im,p,x,y):
    e=ease(p); cv2.line(im,(x,int(y-e*1500)),(x,int(y+e*1700)),INK,2,cv2.LINE_AA); cv2.line(im,(int(x-e*88),y),(int(x+e*88),y),INK,2,cv2.LINE_AA)
    r=34*e; pts=[]
    for i in range(8):
        q=r if i%2==0 else r*.22; pts.append((x+q*math.cos(i*math.pi/4),y+q*math.sin(i*math.pi/4)))
    cv2.fillPoly(im,[np.int32(pts)],GO,cv2.LINE_AA)
def grid(im,p,cx,cy,n=11,g=74):
    for i in range(n):
        for j in range(n):
            d=math.hypot(i-n//2,j-n//2)/(n/2); q=min(max(p*2.2-d,0),1)*max(0,1.08-d)
            if q>.02:
                x,y=int(cx+(i-n//2)*g),int(cy+(j-n//2)*g); r=im[y-37:y+38,x-37:x+38]
                if r.shape[:2]!=(75,75): continue
                k=1-.55*q; r[37,::3]*=k; r[::3,37]*=k; r[35:40,35:40]*=1-.8*q
def ring_(im,p,cx,cy,r,t):
    n=90; e=ease(p)
    for i in range(int(n*e*.94)):
        b=math.radians(i*360/n-90+t*.5); c,s=math.cos(b),math.sin(b); cv2.line(im,(int(cx+c*r),int(cy+s*r)),(int(cx+c*(r+15)),int(cy+s*(r+15))),GO if i%15==0 else INK,6 if i%15==0 else 4,cv2.LINE_AA)
def brackets(im,p,x0,y0,x1,y1):
    e=ease(p); d=int(70*(1-e)); l=78
    for x,y,sx,sy in((x0-d,y0-d,1,1),(x1+d,y0-d,-1,1),(x0-d,y1+d,1,-1),(x1+d,y1+d,-1,-1)):
        cv2.line(im,(x,y),(x+sx*l,y),INK,4,cv2.LINE_AA); cv2.line(im,(x,y),(x,y+sy*l),INK,4,cv2.LINE_AA)
def curves(im,p,cx,cy):
    e=ease(p); u=np.linspace(0,e,60)
    for sx in(-1,1):
        q=np.stack([cx+sx*(200+u*420),cy-(260+u**2*900)],-1); cv2.polylines(im,[np.int32(q)],False,INK,2,cv2.LINE_AA)
        q=np.stack([cx+sx*(200+u**2*200),cy-(260+u*900)],-1); cv2.polylines(im,[np.int32(q)],False,GO,3,cv2.LINE_AA)
def chevrons(im,t):
    """small dark arrow heads in the zone's upper corners"""
    w=math.sin(t*.05)*3
    for x,sx in((ZL+34,1),(ZR-34,-1)):
        for q in((62,6+w),(6-w,68)): cv2.line(im,(x,ZT+34),(int(x+sx*q[0]),int(ZT+34+q[1])),(24,26,30),15,cv2.LINE_AA)
rs=np.random.default_rng(11); FL=[dict(x=rs.uniform(0,W),y=rs.uniform(-200,H),vx=rs.normal(0,3),vy=rs.uniform(9,24),s=rs.uniform(14,64),a=rs.uniform(0,6),w=rs.normal(0,.16),z=rs.random()) for _ in range(20)]
def flakes(im,t,gold=True):
    L=np.zeros((H//2,W//2,4),np.float32)
    for f in FL:
        y=(f['y']+f['vy']*t)%(H+300)-150; x=f['x']+f['vx']*t; b=f['a']+f['w']*t; q=[]
        for i,(dx,dy) in enumerate(((-1,-.6),(1,-.8),(.8,.7),(-.9,.8))):
            dx*=abs(math.cos(b*1.7))*.8+.2; q.append(((x+f['s']*(dx*math.cos(b)-dy*math.sin(b)))/2,(y+f['s']*(dx*math.sin(b)+dy*math.cos(b)))/2))
        k=.95+.25*math.sin(b*2.3); c=(60*k,165*k,222*k) if f['z']>.35 else (150+40*k,172+40*k,182+40*k)
        cv2.fillPoly(L,[np.int32(q)],(*c,1.0),cv2.LINE_AA)
    L=cv2.resize(cv2.GaussianBlur(L,(0,0),1.6),(W,H)); A=L[...,3:]; im*=1-A; im+=np.clip(L[...,:3],0,255)
def ghost(word,y):
    f=ImageFont.truetype(FN['sans'],int(300*(ZW-130)/ImageFont.truetype(FN['sans'],300).getlength(word))); m=Image.new('L',(W,520)); ImageDraw.Draw(m).text((CX,300),word,font=f,fill=255,anchor='ms')   # whole word fits the zone
    return y,cv2.GaussianBlur(np.asarray(m,np.float32)/255,(0,0),6)[...,None]*np.linspace(1,.15,520,dtype=np.float32)[:,None,None]
def draw_ghost(im,g,p,t):
    y,m=g; r=im[y:y+520]; r*=1-.17*ease(p)*np.roll(m,int(18-min(t,90)*.4),1)
# ---------------------------------------------------------------- scenes (every coordinate derives from the safe zone)
PAPER=[v.paper(1),v.paper(5)[:, ::-1].copy()]
L=line; S=[]
def tv(t0,t1,ws,on=0): S.append(dict(k='tv',a=t0,b=t1,w=[x for l in ws for x in l],on=on))
def pg(t0,t1,ws,fn,bg=0): S.append(dict(k='pg',a=t0,b=t1,w=[x for l in ws for x in l],fn=fn,bg=bg))
c=[s[2] for s in shots]; T=lambda t:int(round(tl(t)))-1
Y1,Y2,Y3=ZT+78,ZT+196,ZT+268            # top text baselines
YB=ZB-62                                 # bottom text baseline
C1,C2,C3=ZB-222,ZB-122,ZB-46             # captions over the speaker
def app(e): return dict(sc=.62+.38*e,bl=(1-e)*16)
tv(0,c[1],[L([('If',10.95),("you're",11.04)],'italb',66,C1+36,'white'),L([('here',11.28),('right',11.48),('now,',11.72)],'sansi',124,C2+50,'glow')],on=1)
G1=ghost('CURIOUS',ZT+20)
def f1(im,u,t):
    draw_ghost(im,G1,u/12,u); cross(im,(u-4)/16,ZR-70,ZT+60); e=ease(u/15)
    put(im,SP['bust'],CX,ZB-318+(1-e)*330-u*.35,1+.0006*u,0,(1-e)*14)
pg(c[1],c[2],[L([('it',12.02),('means',12.10),('that',12.28),("you're",12.46)],'serif',58,Y1-6,'ink'),L([('curious',12.60)],'black',140,Y2-4,'gold'),L([('or',12.94),('intrigued',13.18)],'ital',56,Y3-4,'ink')],f1)
def f2(im,u,t):
    y=ZT+486; grid(im,u/18,CX,y,9,64); e=ease(u/14); flakes(im,u+20) if u>14 else None
    put(im,SP['globe'],CX,y+(1-e)*90,(.72+.28*e)*(1+.0009*u),-16*(1-e)+u*.06,(1-e)*16,min(1,u/4+.2))
pg(c[2],c[3],[L([('about',13.62),('either',13.96)],'ital',60,Y1-6,'ink'),L([('growing',14.38)],'black',138,Y2,'gold'),L([('your',14.84),('existing',15.02)],'serif',58,YB-108,'ink'),L([('coaching',15.28),('practice',15.58)],'sans',112,YB,'ink')],f2,1)
def f3(im,u,t):
    y=ZT+455; curves(im,u/16,CX,y); e=ease(u/12); put(im,SP['key'],CX,y-(1-e)*90,1+.0015*u,34-60*(1-e)+u*.15,(1-e)*16,min(1,u/4+.2))
k3=T(17.04)
pg(c[3],k3,[L([('or',16.37)],'ital',76,Y1+6,'ink'),L([('starting',16.44),('one',16.78)],'black',132,YB,'gold')],f3)
k4=T(19.40)
tv(k3,c[4],[L([('and',17.04),('that',17.26)],'italb',66,C1,'white'),L([('tells',17.44),('me',17.68)],'sansi',126,C2,'glow'),L([('something.',17.84)],'italb',66,C3,'white')])
tv(c[4],k4,[L([('You',18.92),('and',19.08),('I',19.16)],'sansi',132,C2,'glow'),L([('have',19.28)],'italb',66,C3,'white')])
def f5(im,u,t):
    brackets(im,u/12,ZL+34,ZT+34,ZR-34,ZB-20); e=ease(u/10); put(im,SP['hands'],CX,ZT+505,(1.18-.18*e)*(1+.0012*u),-4*(1-e),(1-e)*16,min(1,u/3+.3))
pg(k4,c[5],[L([('something',19.40)],'serif',88,ZT+180,'ink'),L([('in',19.68),('common',19.86)],'black',136,YB-28,'gold')],f5,1)
tv(c[5],c[6],[L([('and',20.26),('that',20.36),('is',20.54),('that',20.76),('you',21.16),('like',21.40),('to',21.62)],'italb',60,C1+36,'white'),L([('help',21.76),('people,',21.90)],'sansi',130,C2+50,'glow')])
k6=T(24.40)
def f6(im,u,t):
    cross(im,u/16,ZL+90,ZT+560); flakes(im,u*1.4); e=ease(u/14); put(im,SP['trophy'],CX,ZT+478+(1-e)*230,1+.0008*u,3*math.sin(u*.05),(1-e)*14)
pg(c[6],k6,[L([('that',22.48),('you',22.62),('want',22.78),('to',22.87)],'serif',58,Y1-10,'ink'),L([('help',22.94),('people',23.18),('have',23.42)],'ital',58,Y1+58,'ink'),L([('better',23.62)],'black',126,YB,'gold','r',CX+4),L([('results,',23.94)],'sans',98,YB,'ink','l',CX+32)],f6)
def f7(im,u,t):
    y=ZT+500; e=ease(u/11); ring_(im,u/20,CX,y,284,u); put(im,SP['stopwatch'],CX,y,(.6+.4*e)*(1+.0012*u),14-40*(1-e),(1-e)*16,min(1,u/3+.3))
pg(k6,c[7],[L([('better',24.40)],'black',140,ZT+150,'gold'),L([('performance,',24.52)],'sans',112,YB,'ink')],f7,1)
def side(im,n,u,y,sgn,rot): e=ease(u/11); put(im,SP[n],CX+sgn*(1-e)*150,y,1+.0014*u,rot*(1-e),(1-e)*18,min(1,u/4+.2))
def f8(im,u,t): grid(im,u/14,CX,ZT+460,9,64); side(im,'register',u,ZT+460,-1,-10)
pg(c[7],c[8],[L([('maybe',25.08),('in',25.28),('their',25.58)],'ital',66,Y1+8,'ink'),L([('business,',25.68)],'black',146,YB,'gold')],f8)
def f9(im,u,t): brackets(im,u/10,CX-300,ZT+130,CX+300,ZB-196); side(im,'glove',u,ZT+448,1,16)
pg(c[8],c[9],[L([('maybe',26.42),('in',26.58),('their',26.76)],'ital',66,Y1,'ink'),L([('health',26.84),('and',27.02),('fitness,',27.16)],'black',128,YB,'gold')],f9,1)
k9=T(28.36)
def f10(im,u,t):
    y=ZT+462; e=ease(u/11); ring_(im,u/16,CX,y,300,u); put(im,SP['ring'],CX,y-(1-e)*110,1+.0014*u,-20*(1-e),(1-e)*14,min(1,u/4+.2))
pg(c[9],k9,[L([('maybe',27.52),('in',27.66),('their',27.80)],'ital',66,Y1,'ink'),L([('relationship',27.88)],'black',134,YB,'gold')],f10)
def f11(im,u,t):
    y=ZT+462; curves(im,u/16,CX,y); e=ease(u/11); put(im,SP['child'],CX,y+(1-e)*120,1+.0012*u,0,(1-e)*14,min(1,u/4+.2))
pg(k9,c[10],[L([('or',28.36),('in',28.54),('their',28.62)],'ital',66,Y1,'ink'),L([('parenting',28.70),('style.',28.96)],'black',132,YB,'gold')],f11,1)
tv(c[10],c[11],[L([('Ultimately,',29.81)],'sansi',132,C2-30,'glow'),L([('what',30.28),('you',30.36),('want',30.50),('to',30.59),('do',30.68),('is',30.88)],'italb',66,C3-14,'white')])
G12=ghost('QUALITY',ZT+20)
def f12(im,u,t):
    y=ZT+478; draw_ghost(im,G12,u/14,u); e=ease(u/14); ring_(im,(u-3)/30,CX,y,282,u); flakes(im,u*.8+60); put(im,SP['watch'],CX,y+(1-e)*90,(.7+.3*e)*(1+.0006*u),6*math.sin(u*.06)-18*(1-e),(1-e)*16,min(1,u/3+.3))
pg(c[11],TOTAL,[L([('help',31.10),('people',31.28)],'serif',66,Y1-14,'ink'),L([('have',31.52),('a',31.78)],'ital',58,Y1+52,'ink'),L([('better',31.96),('quality',32.28)],'black',134,YB-68,'gold'),L([('of',32.80),('life.',32.96)],'sans',84,ZB-34,'ink')],f12)
# ---------------------------------------------------------------- footage
g0=shots[0][0]; g1=shots[-1][0]+shots[-1][1]
raw=subprocess.run(['ffmpeg','-v','error','-i',a.src,'-vf',f'trim=start_frame={g0}:end_frame={g1},setpts=PTS-STARTPTS','-fps_mode','passthrough','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=-1,check=True).stdout
SRC=np.frombuffer(raw,np.uint8).reshape(-1,1080,1920,3)
PADT=260
def speaker(t):
    f0,n,o,z,cx=next(s for s in shots if s[2]<=t<s[2]+s[1]); k=(1.36 if z<1.1 else 1.47)*(1+.02*(t-o)/n); fr=SRC[f0-g0+t-o]
    top=cv2.GaussianBlur(fr[:10].mean(0,keepdims=True).astype(np.float32),(0,0),40,sigmaY=1); ext=np.repeat(top,PADT,0)*np.linspace(.8,1,PADT,dtype=np.float32)[:,None,None]
    f=fr.astype(np.float32); w=np.linspace(0,1,14,dtype=np.float32)[:,None,None]; f[:14]=top*(1-w)+f[:14]*w
    dy=ZT+26-52*k; im=cv2.warpAffine(np.vstack([ext,f]),np.float32([[k,0,CX-k*cx],[0,k,dy-PADT*k]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    e=dy+1080*k; im*=np.clip((e-20-v.yy)/330,0,1)[...,None]**.8; return im
yn=np.linspace(-1,1,H,dtype=np.float32)[:,None,None]
def frame(t):
    s=next(s for s in S if s['a']<=t<s['b']); u=t-s['a']; left=s['b']-t
    if s['k']=='tv':
        im=v.grade(speaker(t)); im*=1-.70*np.clip((v.yy-(ZB-370))/190,0,1)[...,None]; st,sc=1.0,1.0
    else:
        base=PAPER[s['bg']]; im=base.copy(); s['fn'](im,u,t); (None if s['fn'] in(f1,f3,f5,f11,f12) else chevrons(im,t)); im=base*(1-ZMASK)+im*ZMASK; st,sc=.45,.42
    # channel change: picture rolls and drops into static around every cut
    d=0
    if s['a']>0 and u<4: d=1-u/4
    if left<=2 and s['b']<TOTAL: d=max(d,(3-left)/3)
    if d>0:
        r=np.random.default_rng(t*7+1); im=np.roll(im,int((1 if u<4 else -1)*d**2*620),0)
        n=cv2.resize(r.random((H//4,W//6)).astype(np.float32),(W,H),interpolation=cv2.INTER_NEAREST)[...,None]*np.float32([190,222,238])
        m=(.12+.55*(np.sin(yn*7+r.uniform(0,6))>.1))*d; im=im*(1-m)+n*m
        for _ in range(int(9*d)):
            y=int(r.integers(0,H-130)); h=int(r.integers(20,130)); im[y:y+h]=np.roll(im[y:y+h],int(r.normal(0,170)*d),1)
    draw_words(im,s['w'],t)                                     # after the picture roll, so text never leaves the zone
    if a.guides: cv2.rectangle(im,(ZL,ZT),(ZR,ZB),(80,255,80),4)
    im=v.crt(im,t,strength=st*(1+1.4*d),scan=sc,ca=(5 if s['k']=='tv' else 2.4)+16*d)
    # tube power-on / power-off
    p=1
    if t<7: p=(t+1)/8
    if TOTAL-t<=7: p=min(p,(TOTAL-t-1)/7)
    if p<1:
        hgt=max(.004,ease(max(0,(p-.3)/.7))) ; wid=max(.02,min(1,p/.3)); nh,nw=max(4,int(H*hgt)),max(6,int(W*wid)); q=cv2.resize(im,(nw,nh),interpolation=cv2.INTER_AREA)
        b=np.zeros_like(im); y,x=(H-nh)//2,(W-nw)//2; b[y:y+nh,x:x+nw]=np.clip(q+230*(1-hgt)**2,0,255); g=cv2.resize(cv2.GaussianBlur(cv2.resize(b,(W//8,H//8),interpolation=cv2.INTER_AREA),(0,0),7),(W,H)); im=np.clip(b+g*.8*(1-hgt),0,255)
    return im.astype(np.uint8)
print('frames',TOTAL,[(s['k'],s['a'],s['b']) for s in S])
if a.frames:
    fs=range(0,TOTAL,int(a.frames[1:])) if a.frames[0]=='/' else [int(x) for x in a.frames.split(',')]
    with ThreadPoolExecutor(4) as ex: I=list(ex.map(lambda t:cv2.resize(frame(t),(270,480),interpolation=cv2.INTER_AREA),fs))
    while len(I)%8: I.append(I[0]*0)
    cv2.imwrite(a.sheet,np.vstack([np.hstack(I[i:i+8]) for i in range(0,len(I),8)])); sys.exit()
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30000/1001','-i','-','-i',a.aud,'-map','0:v','-map','1:a','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
 '-c:v','libx264','-preset','veryfast','-crf','19','-maxrate','22M','-bufsize','44M','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-af','apad','-c:a','aac','-b:a','256k','-t',f'{TOTAL/FPS:.4f}','-movflags','+faststart',a.out],stdin=subprocess.PIPE)
with ThreadPoolExecutor(4) as ex:
    for i in range(0,TOTAL,16):
        for im in ex.map(frame,range(i,min(TOTAL,i+16))): p.stdin.write(im.tobytes())
p.stdin.close(); assert p.wait()==0
