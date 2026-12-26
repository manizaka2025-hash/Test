"""Vintage-luxury cut of the coaching reel: old-TV speaker + engraved paper collage.
usage: make_luxury.py SOURCE.mp4 AUDIO_FROM.mp4 OUT.mp4 [--frames a,b,.. --sheet x.jpg]"""
import argparse,subprocess,math,os,sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
import vintage as v
from vintage import W,H
cv2.setNumThreads(1); HERE=os.path.dirname(os.path.abspath(__file__))
ap=argparse.ArgumentParser(); [ap.add_argument(x) for x in('src','aud','out')]; ap.add_argument('--frames'); ap.add_argument('--sheet'); a=ap.parse_args()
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
def line(words,font,size,y,style,align='c',x=W/2):
    """style: ink | gold (on paper) | white | glow (gold on TV)"""
    while True:
        f=ImageFont.truetype(FN[font],size); tr=TR[font]*size; pos=[];cur=0
        for w,t in words:
            g=[];c0=cur
            for n,c in enumerate(w):
                g.append((c,cur)); cur+=(f.getlength(w[n:n+2])-f.getlength(w[n+1:n+2]) if n+1<len(w) else f.getlength(c))+tr
            pos.append((g,t,c0,cur)); cur+=size*.27
        tot=pos[-1][3]
        if tot<=940: break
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
SP=dict(bust=load('bust',1560),globe=load('globe',760),key=load('key',860,1),hands=load('hands',880),trophy=load('trophy',930,1),stopwatch=load('stopwatch',720),
 register=load('register',760),glove=load('glove',860),ring=load('ring',640,1),child=load('child',900,0,.885),watch=load('watch',800,1))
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
    e=ease(p); cv2.line(im,(x,int(y-e*1500)),(x,int(y+e*1700)),INK,2,cv2.LINE_AA); cv2.line(im,(int(x-e*260),y),(int(x+e*260),y),INK,2,cv2.LINE_AA)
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
        q=np.stack([cx+sx*(200+u*420),cy+sx*(260+u**2*900)],-1); cv2.polylines(im,[np.int32(q)],False,INK,2,cv2.LINE_AA)
        q=np.stack([cx+sx*(200+u**2*200),cy+sx*(260+u*900)],-1); cv2.polylines(im,[np.int32(q)],False,GO,3,cv2.LINE_AA)
def chevrons(im,t):
    """soft dark arrow heads in opposite corners, as in the reference"""
    w=math.sin(t*.05)*8
    for (x,y,s,b) in((70,96,1,3),(W-66,H-110,-1,3)):
        L=np.zeros((420,420),np.float32); c=210
        for q in((150,18+w),(18-w,165)): cv2.line(L,(c,c),(int(c+s*q[0]),int(c+s*q[1])),1,40,cv2.LINE_AA)
        L=cv2.GaussianBlur(L,(0,0),b); x0,y0=x-c,y-c
        X0,Y0,X1,Y1=max(x0,0),max(y0,0),min(x0+420,W),min(y0+420,H); q=L[Y0-y0:Y1-y0,X0-x0:X1-x0][...,None]
        r=im[Y0:Y1,X0:X1]; r[:]=r*(1-q*.92)+np.float32([22,24,28])*q*.92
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
    f=ImageFont.truetype(FN['sans'],400); m=Image.new('L',(W,520)); ImageDraw.Draw(m).text((-40,400),word,font=f,fill=255,anchor='ls')
    return y,cv2.GaussianBlur(np.asarray(m,np.float32)/255,(0,0),6)[...,None]*np.linspace(1,.15,520,dtype=np.float32)[:,None,None]
def draw_ghost(im,g,p,t):
    y,m=g; r=im[y:y+520]; r*=1-.17*ease(p)*np.roll(m,int(-t*2.2),1)
# ---------------------------------------------------------------- scenes
PAPER=[v.paper(1),v.paper(5)[:, ::-1].copy()]
L=line; S=[]
def tv(t0,t1,ws,on=0): S.append(dict(k='tv',a=t0,b=t1,w=[x for l in ws for x in l],on=on))
def pg(t0,t1,ws,fn,bg=0): S.append(dict(k='pg',a=t0,b=t1,w=[x for l in ws for x in l],fn=fn,bg=bg))
c=[s[2] for s in shots]; T=lambda t:int(round(tl(t)))-1
tv(0,c[1],[L([('If',10.95),("you're",11.04)],'italb',80,1290,'white'),L([('here',11.28),('right',11.48),('now,',11.72)],'sansi',134,1408,'glow')],on=1)
G1=ghost('CURIOUS',150)
def f1(im,u,t):
    draw_ghost(im,G1,u/12,u); cross(im,(u-4)/16,930,300); e=ease(u/15)
    put(im,SP['bust'],W/2-10,1570+(1-e)*760-u*1.2,1+.0011*u,0,(1-e)*14)
pg(c[1],c[2],[L([('it',12.02),('means',12.10),('that',12.28),("you're",12.46)],'serif',66,430,'ink'),L([('curious',12.60)],'black',176,585,'gold'),L([('or',12.94),('intrigued',13.18)],'ital',66,668,'ink')],f1)
def f2(im,u,t):
    grid(im,u/18,W/2,935); e=ease(u/14); flakes(im,u+20) if u>14 else None
    put(im,SP['globe'],W/2,935+(1-e)*140,(.72+.28*e)*(1+.0016*u),-16*(1-e)+u*.06,(1-e)*16,min(1,u/4+.2))
pg(c[2],c[3],[L([('about',13.62),('either',13.96)],'ital',70,330,'ink'),L([('growing',14.38)],'black',168,470,'gold'),L([('your',14.84),('existing',15.02)],'serif',68,1395,'ink'),L([('coaching',15.28),('practice',15.58)],'sans',122,1510,'ink')],f2,1)
def f3(im,u,t):
    curves(im,u/16,W/2,930); e=ease(u/12); put(im,SP['key'],W/2,930-(1-e)*200,1+.002*u,34-60*(1-e)+u*.15,(1-e)*16,min(1,u/4+.2))
k3=T(17.04)
pg(c[3],k3,[L([('or',16.37)],'ital',84,400,'ink'),L([('starting',16.44),('one',16.78)],'black',150,1500,'gold')],f3)
k4=T(19.40)
tv(k3,c[4],[L([('and',17.04),('that',17.26)],'italb',80,1290,'white'),L([('tells',17.44),('me',17.68)],'sansi',140,1412,'glow'),L([('something.',17.84)],'italb',80,1492,'white')])
tv(c[4],k4,[L([('You',18.92),('and',19.08),('I',19.16)],'sansi',150,1400,'glow'),L([('have',19.28)],'italb',80,1485,'white')])
def f5(im,u,t):
    brackets(im,u/12,110,300,W-110,1560); e=ease(u/10); put(im,SP['hands'],W/2,930,(1.35-.35*e)*(1+.002*u),-4*(1-e),(1-e)*16,min(1,u/3+.3))
pg(k4,c[5],[L([('something',19.40)],'serif',96,520,'ink'),L([('in',19.68),('common',19.86)],'black',150,1395,'gold')],f5,1)
tv(c[5],c[6],[L([('and',20.26),('that',20.36),('is',20.54),('that',20.76),('you',21.16),('like',21.40),('to',21.62)],'italb',72,1290,'white'),L([('help',21.76),('people,',21.90)],'sansi',146,1415,'glow')])
k6=T(24.40)
def f6(im,u,t):
    cross(im,u/16,92,1180); flakes(im,u*1.4); e=ease(u/14); put(im,SP['trophy'],W/2,965+(1-e)*520,1+.0014*u,3*math.sin(u*.05),(1-e)*14)
pg(c[6],k6,[L([('that',22.48),('you',22.62),('want',22.78),('to',22.87),('help',22.94),('people',23.18)],'serif',62,345,'ink'),L([('have',23.42)],'ital',68,428,'ink'),L([('better',23.62)],'black',150,1610,'gold','r',540),L([('results,',23.94)],'sans',116,1610,'ink','l',574)],f6)
def f7(im,u,t):
    e=ease(u/11); ring_(im,u/20,W/2,940,455,u); put(im,SP['stopwatch'],W/2,940,(.6+.4*e)*(1+.002*u),14-40*(1-e),(1-e)*16,min(1,u/3+.3))
pg(k6,c[7],[L([('better',24.40)],'black',150,390,'gold'),L([('performance,',24.52)],'sans',124,1560,'ink')],f7,1)
def f8(im,u,t):
    grid(im,u/14,W/2,930); e=ease(u/11); put(im,SP['register'],W/2-(1-e)*620,930,1+.002*u,-10*(1-e),(1-e)*14)
pg(c[7],c[8],[L([('maybe',25.08),('in',25.28),('their',25.58)],'ital',74,410,'ink'),L([('business,',25.68)],'black',168,1470,'gold')],f8)
def f9(im,u,t):
    brackets(im,u/10,150,470,W-150,1390); e=ease(u/11); put(im,SP['glove'],W/2+(1-e)*620,925,(1+.002*u),16-6*e,(1-e)*14)
pg(c[8],c[9],[L([('maybe',26.42),('in',26.58),('their',26.76)],'ital',74,410,'ink'),L([('health',26.84),('and',27.02),('fitness,',27.16)],'black',140,1530,'gold')],f9,1)
k9=T(28.36)
def f10(im,u,t):
    e=ease(u/11); ring_(im,u/16,W/2,930,440,u); put(im,SP['ring'],W/2,930-(1-e)*420,1+.002*u,-20*(1-e),(1-e)*14)
pg(c[9],k9,[L([('maybe',27.52),('in',27.66),('their',27.80)],'ital',74,390,'ink'),L([('relationship',27.88)],'black',150,1540,'gold')],f10)
def f11(im,u,t):
    curves(im,u/16,W/2,930); e=ease(u/11); put(im,SP['child'],W/2,900+(1-e)*420,1+.002*u,0,(1-e)*14)
pg(k9,c[10],[L([('or',28.36),('in',28.54),('their',28.62)],'ital',74,370,'ink'),L([('parenting',28.70),('style.',28.96)],'black',146,1500,'gold')],f11,1)
tv(c[10],c[11],[L([('Ultimately,',29.81)],'sansi',146,1310,'glow'),L([('what',30.28),('you',30.36),('want',30.50),('to',30.59),('do',30.68),('is',30.88)],'italb',80,1405,'white')])
G12=ghost('QUALITY',140)
def f12(im,u,t):
    draw_ghost(im,G12,u/14,u); e=ease(u/14); ring_(im,(u-3)/30,W/2,960,500,u); flakes(im,u*.8+60); put(im,SP['watch'],W/2,960+(1-e)*160,(.7+.3*e)*(1+.0012*u),6*math.sin(u*.06)-18*(1-e),(1-e)*16,min(1,u/3+.3))
pg(c[11],TOTAL,[L([('help',31.10),('people',31.28)],'serif',84,300,'ink'),L([('have',31.52),('a',31.78)],'ital',70,390,'ink'),L([('better',31.96),('quality',32.28)],'black',160,1600,'gold'),L([('of',32.80),('life.',32.96)],'sans',96,1712,'ink')],f12)
# ---------------------------------------------------------------- footage
g0=shots[0][0]; g1=shots[-1][0]+shots[-1][1]
raw=subprocess.run(['ffmpeg','-v','error','-i',a.src,'-vf',f'trim=start_frame={g0}:end_frame={g1},setpts=PTS-STARTPTS','-fps_mode','passthrough','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=-1,check=True).stdout
SRC=np.frombuffer(raw,np.uint8).reshape(-1,1080,1920,3)
def speaker(t):
    f0,n,o,z,cx=next(s for s in shots if s[2]<=t<s[2]+s[1]); z=z*1.05*(1+.03*(t-o)/n); k=H/1080*z; cy=540/z+(18 if z>1.1 else 0)
    return cv2.warpAffine(SRC[f0-g0+t-o],np.float32([[k,0,W/2-k*cx],[0,k,H/2-k*cy]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101)
yn=np.linspace(-1,1,H,dtype=np.float32)[:,None,None]
def frame(t):
    s=next(s for s in S if s['a']<=t<s['b']); u=t-s['a']; left=s['b']-t
    if s['k']=='tv':
        im=v.grade(speaker(t)); im*=1-.42*np.clip((yn+.02)*2.4,0,1); draw_words(im,s['w'],t); st,sc=1.0,1.0
    else:
        im=PAPER[s['bg']].copy(); s['fn'](im,u,t); chevrons(im,t); draw_words(im,s['w'],t); st,sc=.45,.42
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
 '-c:v','libx264','-preset','veryfast','-crf','21','-maxrate','15M','-bufsize','30M','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-af','apad','-c:a','aac','-b:a','256k','-t',f'{TOTAL/FPS:.4f}','-movflags','+faststart',a.out],stdin=subprocess.PIPE)
with ThreadPoolExecutor(4) as ex:
    for i in range(0,TOTAL,16):
        for im in ex.map(frame,range(i,min(TOTAL,i+16))): p.stdin.write(im.tobytes())
p.stdin.close(); assert p.wait()==0
