"""Animation: pure functions of time -> rigid transforms per bone (rest space -> world)."""
import numpy as np
from scipy.interpolate import PchipInterpolator as PC
from sdf import rot
from bodies import DB,GB,DS,DH,GS,GH
from groom import TIE
FPS=60;NF=600
def key(*kv): t,v=zip(*kv); return PC(t,v,extrapolate=False) if 0 else (lambda f:(lambda x:f(np.clip(x,t[0],t[-1])))) (PC(t,np.array(v,float)))
def T(p): m=np.eye(4);m[:3,3]=p;return m
def Rm(r,piv=(0,0,0),to=None):
    m=np.eye(4);m[:3,:3]=r;piv=np.asarray(piv,float);m[:3,3]=(piv if to is None else np.asarray(to))-r@piv;return m
ap=lambda M,p:M[:3,:3]@np.asarray(p,float)+M[:3,3]
un=lambda v:v/max(np.linalg.norm(v),1e-9)
def arc(a,b):
    a,b=un(a),un(b);c=a@b;v=np.cross(a,b)
    if c<-.9999: return -np.eye(3)
    K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);return np.eye(3)+K+K@K/(1+c)
def limb(R0,a,b,A,B): 
    """segment rest a->b to posed A->B carrying parent rotation R0 with minimal twist"""
    a,b=np.array(a,float),np.array(b,float);r=arc(R0@(b-a),B-A)@R0;return Rm(r,a,A)
def ik(S,W,l1,l2,pole):
    d=W-S;D=np.linalg.norm(d);D2=min(D,(l1+l2)*.997);u=d/D; x=(l1*l1-l2*l2+D2*D2)/(2*D2);h=np.sqrt(max(l1*l1-x*x,0))
    p=pole-(pole@u)*u; return S+u*x+un(p)*h, S+u*D2
def look(fr,tgt,ymax,pmax,gain=1.):
    d=un(tgt);y=np.degrees(np.arctan2(d[0],-d[1]));p=np.degrees(np.arcsin(np.clip(d[2],-1,1)))
    s=lambda a,m:m*np.tanh(a*gain/m); return fr@rot('z',s(y,ymax))@rot('x',-s(p,pmax))
# ------------------------------------------------------------------ keys
PSI_D,PSI_G=66.,-62.
DPOS=np.array([-.24,.05,0.])
fwd=np.array([np.sin(np.radians(PSI_D)),-np.cos(np.radians(PSI_D)),0])
rk=key((0,.47),(.9,.47),(1.25,.45),(1.8,.41),(2.3,.40),(4.3,.40),(4.75,.36),(5.05,.38),(6.0,.38),(6.3,.38),(6.9,.38),(7.3,.35),(8.2,.345),(8.8,.335),(10,.335))
zk=key((0,.47),(.9,.475),(1.2,.455),(1.75,.95),(2.25,1.50),(2.55,1.47),(3.3,1.51),(4.2,1.50),(4.72,1.27),(5.02,1.50),(5.35,1.47),(5.75,1.46),(6.08,1.22),(6.55,1.37),(7.0,1.35),(7.35,1.33),(8.2,1.07),(8.5,1.055),(10,1.06))
pit=key((0,6),(.9,8),(1.2,-4),(1.7,10),(2.3,50),(3.2,48),(4.3,48),(4.72,36),(5.1,22),(5.45,30),(5.85,44),(6.1,36),(6.6,50),(7.1,42),(8.2,14),(10,14))
yaw=key((0,PSI_G),(1.3,PSI_G),(2.3,PSI_G+10),(5,PSI_G+8),(7.3,PSI_G+6),(8.3,-34),(10,-34))
rol=key((0,0),(1.2,0),(2.0,-6),(2.75,15),(3.5,-9),(4.15,12),(4.7,0),(5.4,-7),(6.0,0),(6.7,9),(7.3,-3),(8.2,0),(8.9,3),(9.6,-3),(10,-2))
swy=key((0,0),(2.1,0),(2.75,-.04),(3.5,.022),(4.15,-.03),(4.7,0),(6.1,0),(6.7,-.03),(7.3,0),(10,0))
rise=key((0,50),(.9,50),(1.2,45),(1.9,70),(2.4,82),(4.3,81),(4.72,68),(5.02,85),(5.7,80),(6.08,66),(6.55,79),(7.3,77),(8.3,70),(10,70))
lean=key((0,33),(.9,33),(1.2,37),(1.8,8),(2.3,-5),(4.3,-4),(4.72,5),(5.02,-7),(5.75,-3),(6.08,7),(6.6,-3),(7.3,-1),(8.3,4),(10,5))
T0,T1=5.02,5.80;TH=.34
def toss(t):
    if not T0<t<T1: return 0.
    u=(t-T0)/(T1-T0); return TH*(4*u*(1-u))**1.5
gate=lambda t,a,b,w=.2:float(np.clip((t-a)/w,0,1)**2*(3-2*np.clip((t-a)/w,0,1))*(1-np.clip((t-b)/w,0,1)**2*(3-2*np.clip((t-b)/w,0,1))))
cup=key((0,0),(1.5,0),(2.4,20),(5.0,22),(5.45,28),(6.1,20),(7.2,14),(8.2,0),(10,0))
# camera: distance, target, side
cdist=key((0,3.5),(1.1,3.5),(2.3,4.05),(4.6,4.1),(5.3,4.45),(6.2,4.1),(7.3,3.5),(8.7,2.25),(10,2.02))
ctz=key((0,.71),(1.1,.71),(2.3,1.30),(4.6,1.31),(5.3,1.46),(6.2,1.33),(7.3,1.24),(8.7,1.21),(10,1.22))
ctx=key((0,.03),(2.3,-.06),(7.3,-.08),(8.7,-.10),(10,-.10)); caz=key((0,-7),(5,3),(10,8)); chz=key((0,.78),(2.4,1.02),(7,1.1),(8.7,1.24),(10,1.25))
def camera(t):
    a=np.radians(caz(t));tg=np.array([ctx(t),0,ctz(t)]);d=cdist(t);p=np.array([tg[0]+d*np.sin(a),-d*np.cos(a),chz(t)]);return p,tg
# expressions: dad (blink,jaw,smile), girl
dj=key((0,-.1),(.5,.1),(1.2,-.35),(1.9,.35),(2.6,.1),(3.4,.3),(4.2,.05),(4.72,-.3),(5.2,.6),(5.8,.5),(6.2,.0),(7,.25),(8.2,-.2),(8.8,-.30),(10,-.25))
gj=key((0,.0),(.4,.3),(.8,.0),(1.2,-.2),(1.9,.6),(2.7,.25),(3.2,.55),(3.8,.2),(4.7,-.1),(5.2,.75),(5.8,.6),(6.3,.1),(6.8,.5),(7.4,.2),(8.2,-.1),(8.6,-.3),(9.1,.15),(9.5,-.1),(10,.0))
def blinks(t,L): return max([0]+[np.exp(-((t-b)/.055)**2) if t<b else np.exp(-((t-b)/.085)**2) for b in L])
db=lambda t:max(blinks(t,[.75,2.55,4.0,7.2]),.18+.10*gate(t,2.4,4.6,.4),1.0*gate(t,8.55,12,.3),.38*gate(t,7.9,12,.4))
gb=lambda t:max(blinks(t,[1.15,2.9,4.65,7.5]),.08,1.0*gate(t,8.45,12,.28),.3*gate(t,7.9,12,.4),.12*gate(t,5,6))
dbr=key((0,.02),(1.2,-.02),(1.9,.07),(3,.03),(4.7,-.01),(5.2,.11),(5.9,.08),(6.3,.02),(8.3,.03),(8.9,.05),(10,.04))
gbr=key((0,.03),(1.2,.0),(1.9,.08),(3,.04),(4.7,.03),(5.25,.12),(5.9,.08),(6.4,.03),(8.6,.05),(10,.05))

SHIFT=lambda t:np.zeros(3)
def girl_chest(t,air=True):
    p=DPOS+fwd*rk(t)+np.array([swy(t)*fwd[0]*.5+swy(t),swy(t)*-.3,0]);p[2]=zk(t)
    if t<1.25: p[2]+=.035*abs(np.sin(np.pi*t/.42))**1.6*gate(t,-1,.95,.25)
    if t>8.4: p[2]+=.004*np.sin(2*np.pi*(t-8.4)/.5)*gate(t,8.6,9.6,.3)
    p=p+SHIFT(t)
    if air: p[2]+=toss(t)
    R=rot('z',yaw(t))@rot('y',rol(t))@rot('x',pit(t)); return Rm(R,(0,0,.46),p)
def pose(t):
    D={};G={}
    C=girl_chest(t);Rg=C[:3,:3]
    # --- girl spine
    hb=PIT_LAG(t)
    piv=GB['spine'][0];sp=C@Rm(rot('x',hb*.4),GB['chest'][0]);hp=sp@Rm(rot('x',hb*.6),piv)
    G['chest']=C;G['spine']=sp;G['hips']=hp
    # --- dad body
    D0=Rm(rot('z',PSI_D),(0,0,0),DPOS); th=np.radians(rise(t));sway=np.degrees(np.arctan2(swy(t),1.))*3.2
    hip=np.array([0,-.10+.4155*np.cos(th),.085+.4155*np.sin(th)]); r0=np.array(DB['thigh.L'][1])*[0,1,1]
    dr=hip-r0; ln=lean(t)+.7*np.sin(2*np.pi*t/2.6)
    Hp=D0@T(dr)@Rm(rot('y',-sway*.3)@rot('x',ln*.35),r0)
    Sp=Hp@Rm(rot('y',-sway*.35)@rot('x',ln*.4),DB['spine'][0]); Ch=Sp@Rm(rot('y',-sway*.35)@rot('x',ln*.25),DB['chest'][0])
    D.update(hips=Hp,spine=Sp,chest=Ch)
    for s,k in((1,'L'),(-1,'R')):
        kn=np.array([.105*s,-.10,.085]); a=np.degrees(th)-79.86; D['thigh.'+k]=D0@Rm(rot('x',a),kn);D['shin.'+k]=D0;D['foot.'+k]=D0
    # --- heads
    cam,_=camera(t)
    nk=ap(Ch,DB['neck'][0]);hd0=ap(Ch,DH);gh0=ap(C,GH)
    cz=.24-.13*gate(t,7.8,11,.8); td=gh0*(1-cz)+cam*cz if t<8 else gh0*(1-cz)+cam*cz
    close=gate(t,7.6,11,.8)
    RD=look(Ch[:3,:3],Ch[:3,:3].T@(td-hd0),62,40,1.)@rot('y',-6*close+3*np.sin(t*1.9)); 
    tg=hd0*(1-cz)+cam*cz
    RG=look(Rg,Rg.T@(tg-gh0),58,40,1.)@rot('y',7*close*0+4*np.sin(t*2.3+1)-6*close)
    if t<0: pass
    sn=gate(t,7.75,11,.85)
    if sn>0:
        wg=2.2*np.sin(2*np.pi*(t-8.5)/.75)*gate(t,8.6,9.6,.3)
        RD=_half(RD,rot('z',20)@rot('x',2)@rot('y',8+wg),sn);RG=_half(RG,rot('z',-15)@rot('x',-3)@rot('y',-11+wg),sn)
    Hn=(0,.01,1.10);Gn=(0,.004,.575)
    n2=arc((0,0,1.),RD@[0,0,1.]) ;D['neck']=Rm(_half(Ch[:3,:3],RD),DB['neck'][0],nk);D['head']=Rm(RD,Hn,ap(D['neck'],Hn))
    G['neck']=Rm(_half(Rg,RG),GB['neck'][0],ap(C,GB['neck'][0]));G['head']=Rm(RG,Gn,ap(G['neck'],Gn))
    # nose-to-nose: slide girl's head exactly onto dad's
    # --- dad arms: hands hold the virtual chest frame (follows girl except while she's in the air)
    K=girl_chest(t,False); op=gate(t,T0-.03,T1-.10,.12)
    for s,k in((1,'L'),(-1,'R')):
        W0=np.array(DB['hand.L'][0])*[s,1,1]
        w=np.array([-s*(.113+.030*op),-.088-.01*op,.452]); 
        H=K@T(w)@Rm(rot('z',180+s*(4+10*op))@rot('x',-10+0*op)@rot('y',s*cup(t)*.25))@T(-W0)
        S=ap(Ch,np.array(DB['uarm.L'][0])*[s,1,1]); W=ap(H,W0)
        pole=D0[:3,:3]@np.array([s*.75,.1,-.75]); E,W2=ik(S,W,.3117,.31,pole); 
        RR=Ch[:3,:3]; D['uarm.'+k]=limb(RR,np.array(DB['uarm.L'][0])*[s,1,1],np.array(DB['uarm.L'][1])*[s,1,1],S,E)
        D['farm.'+k]=limb(D['uarm.'+k][:3,:3],np.array(DB['farm.L'][0])*[s,1,1],W0,E,W2)
        H=T(W2-W)@H; D['hand.'+k]=H; D['ev']=D.get('ev',0)+(W2-W)/2;D['err']=max(D.get('err',0),np.linalg.norm(W-W2))
    # --- girl arms
    fl=gate(t,1.7,8.6,.6);hug=gate(t,7.95,11,.7);air=gate(t,5.0,5.9,.2)
    for s,k in((1,'L'),(-1,'R')):
        ph=0 if s>0 else .5
        e=np.radians((-6+13*np.sin(2*np.pi*(t*1.9+ph)))*(1-fl)+(14+8*np.sin(2*np.pi*(t*.9+ph*.6))+air*28+air*10*np.sin(t*21+ph))*fl); 
        sw=np.radians(26*(1-fl)+(-6-6*np.sin(t*3+ph))*fl); f=lambda e,w:np.array([s*np.cos(e)*np.cos(w),-np.cos(e)*np.sin(w),np.sin(e)])
        be=np.radians(24*(1-fl)+10*fl+7*np.sin(t*7+ph));bs=np.radians(20*(1-fl)+4*fl)
        a=np.array(GB['uarm.L'][0])*[s,1,1];b=np.array(GB['farm.L'][0])*[s,1,1];c=np.array(GB['hand.L'][0])*[s,1,1]
        S=ap(C,a);E=S+Rg@f(e,sw)*.1005;W=E+Rg@f(e+be,sw+bs)*.0921
        hw=ap(D['head'],np.array(DH)+DS*(np.array([.62,-1.0,-.62]) if s>0 else np.array([.30,-.95,-1.62]))); E2,W2=ik(S,hw+0*W,.1005,.0921,Rg@np.array([s*.9,.1,-.5]))
        Eb=E*(1-hug)+E2*hug;E=S+un(Eb-S)*.1005;Wb=W*(1-hug)+W2*hug;W=E+un(Wb-E)*.0921
        G['uarm.'+k]=limb(Rg,a,b,S,E);G['farm.'+k]=limb(G['uarm.'+k][:3,:3],b,c,E,W)
        wv=np.radians(16*np.sin(2*np.pi*(t*2.3+ph))*(1-hug)); G['hand.'+k]=G['farm.'+k]@Rm(rot('y',np.degrees(wv)-10*s),c)
        # legs
        ki=np.sin(2*np.pi*(t*1.55+ph)); up=gate(t,1.45,8.0,.5);am=(22+10*air)*up
        q=4*(1-up)+(-4+am*ki)*up+hug*(14+7*np.sin(2*np.pi*(t*1.1+ph))); kn=6+(24-20*np.sin(2*np.pi*(t*1.55+ph)-.9)+12*air)*up+hug*(26+14*np.sin(2*np.pi*(t*1.1+ph)-.8))
        if t<1.2: b_=abs(np.sin(np.pi*t/.42))**1.6*gate(t,-1,.95,.25);q+=14*b_;kn+=30*b_
        a=np.array(GB['thigh.L'][0])*[s,1,1];b=np.array(GB['shin.L'][0])*[s,1,1];c=np.array(GB['foot.L'][0])*[s,1,1]
        Th=hp@Rm(rot('y',-s*(5+4*up))@rot('x',-q),a);Sh=Th@Rm(rot('x',kn),b);G['thigh.'+k]=Th;G['shin.'+k]=Sh
        G['foot.'+k]=Sh@Rm(rot('x',(q-kn)*(1-up)*(1-hug)+up*(18+10*np.sin(2*np.pi*(t*1.55+ph)-1.4))),c)
    return D,G
def _half(A,B,u=.45):
    from scipy.spatial.transform import Rotation as Ro,Slerp
    return Slerp([0,1],Ro.from_matrix([A,B]))(u).as_matrix()
def PIT_LAG(t):
    v=(pit(t+.02)-pit(t-.12))/.14; return float(np.clip(-.12*v,-22,22)-9*gate(t,2.0,7.6,.6)*np.cos(t*3.1)*.6-8*gate(t,5,5.9))
def pigtail_sim(heads,dt=1/FPS):
    """damped pendulum for each pigtail; returns per frame 3x3 rotations in head space"""
    out=[]
    for s in(1,-1):
        rd=un(np.array([s*.8,.12,-.38])); tie=np.array(GH)+GS*TIE*[s,1,1]
        P=np.array([ap(h,tie) for h in heads]);T_=np.array([h[:3,:3]@rd for h in heads])
        A=np.gradient(np.gradient(P,dt,axis=0),dt,axis=0); from scipy.ndimage import gaussian_filter1d as gf;A=np.clip(gf(A,2,axis=0),-14,14)
        d=T_[0].copy();v=np.zeros(3);o=[]
        for i in range(len(P)):
            for _ in range(8):
                tg=un(T_[i]+np.array([0,0,-.22])); a=170*(tg-d)-8.5*v-A[i]*7.5; v+=a*dt/8;d=d+v*dt/8;n=un(d);v-=(v@n)*n;d=n
            h=heads[i][:3,:3].T; o.append(arc(rd,h@d))
        out.append(np.array(o))
    return out
DN=np.array(DH)+DS*np.array([0,-1.27,-.21]);GN=np.array(GH)+GS*np.array([0,-1.115,-.21])
def solve():
    """nudge the girl so dad's arms always reach, and noses really touch at the end"""
    global SHIFT
    from scipy.ndimage import gaussian_filter1d as gf
    ts=np.linspace(0,10,201);S=np.zeros((201,3))
    for it in range(9):
        f=PC(ts,S);SHIFT=lambda t,f=f:f(np.clip(t,0,10))
        for i,t in enumerate(ts):
            D,G=pose(t);b=gate(t,7.7,11,.8)
            S[i]+=1.25*D['ev']*(1-b)
            if b>0:
                g=ap(D['head'],DH)+np.array([.268,-.045,-.035+.004*np.sin(2*np.pi*(t-8.5)/.75)*gate(t,8.6,9.6,.3)])-ap(G['head'],GH); S[i]=S[i]*(1-b)+b*(S[i]+.8*g)
        S=gf(S,1.0,axis=0,mode='nearest')
    f=PC(ts,S);SHIFT=lambda t,f=f:f(np.clip(t,0,10));return S
if __name__=='__main__':
    S=solve();print('max shift',np.abs(S).max(0))
    print([(round(t,2),round(pose(t)[0]['err'],3)) for t in np.arange(0,10,.1) if pose(t)[0]['err']>.006])
    for t in(0,2.4,3.5,5.4,8.6,9.05,9.8):
        D,G=pose(t);print(t,'heads',ap(D['head'],DH).round(2),ap(G['head'],GH).round(2),'noses',ap(D['head'],DN).round(3),ap(G['head'],GN).round(3),'foot',ap(G['foot.L'],(.058,-.02,0)).round(3),'chests',(ap(D['chest'],(0,0,.85))-ap(G['chest'],(0,0,.46))).round(2))
    sh=[(round(t,2),round(float(np.linalg.norm(ap(D['head'],DH)-ap(G['head'],GH))),3)) for t in np.arange(0,8,.1) for D,G in [pose(t)]]
    print('closest heads',sorted(sh,key=lambda x:x[1])[:12])
    P=np.array([np.r_[ap(pose(t)[1]['head'],GH),ap(pose(t)[0]['hand.L'],(.22,-.6,.93)),ap(pose(t)[1]['foot.L'],(.05,0,0))] for t in np.arange(0,10,1/60)]);A=np.abs(np.diff(P,2,axis=0)).max(1)
    print('jerkiest frames',[(int(i),round(float(A[i]),4)) for i in np.argsort(-A)[:12]])
