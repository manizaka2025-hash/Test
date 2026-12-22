"""3 s cheek-kiss scene, 24 fps, 720x1280.
python kiss.py OUTDIR frames(e.g. 0,30 or 0-71:2) [samples] [scale%] [quality] [threads] [save.blend]
Every frame is posed in numpy (pure functions of time), then rendered with Cycles."""
import sys,os,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
import heads as H
from mathutils import Matrix,Vector
from scipy.interpolate import PchipInterpolator as PC
a_=sys.argv[1:]+['']*8
OUT=a_[0];FR=[]
for s_ in a_[1].split(','):
    r,_,st=s_.partition(':');lo,_,hi=r.partition('-');FR+=range(int(lo),int(hi or lo)+1,int(st or 1))
SPP=int(a_[2] or 12);PCT=int(a_[3] or 100);Q=float(a_[4] or 1);TH=int(a_[5] or 4)
rng=np.random.default_rng(11);t0=time.time();FPS=24
nrm=G.nrm;un=lambda v:np.asarray(v,float)/np.linalg.norm(v)
def key(*kv):
    t,v=zip(*kv);f=PC(t,np.array(v,float));return lambda x:f(np.clip(x,t[0],t[-1]))
def fr(R,o):
    m=np.eye(4);m[:3,:3]=R;m[:3,3]=o;return m
ap=lambda M,p:np.asarray(p,float)@M[:3,:3].T+M[:3,3]
inv=np.linalg.inv
def att(yaw,pitch,roll): return rot('z',yaw)@rot('x',-pitch)@rot('y',roll)
# ================================================================ timing
CONT=(1.50,1.86)                                             # lips on cheek
kis=key((0,0),(.80,0),(1.0,-.06),(1.50,1),(1.86,1),(2.30,.05),(2.6,0),(3,0))
m_yaw=key((0,72),(.9,72),(1.5,80),(1.86,80),(2.35,70),(3,72));m_pit=key((0,-13),(.9,-13),(1.5,-24),(1.86,-24),(2.35,-9),(3,-13));m_rol=key((0,0),(.9,0),(1.5,-7),(1.86,-7),(2.4,2),(3,0))
w_yaw=key((0,-38),(.9,-38),(1.5,-15),(1.9,-13),(2.4,-34),(3,-38));w_pit=key((0,17),(.9,17),(1.5,9),(1.9,10),(2.4,16),(3,17));w_rol=key((0,-7),(.9,-7),(1.5,9),(1.68,13),(1.9,10),(2.4,-5),(3,-7))
puff=key((0,1),(1.45,1),(1.62,.25),(1.9,0),(2.3,0),(2.58,1.1),(2.75,1),(3,1))
w_sm=key((0,0),(1.6,0),(1.9,1),(2.3,1),(2.5,0),(3,0));m_sm=key((0,0),(1.9,0),(2.2,.8),(2.6,.35),(3,0))
puck=key((0,.1),(1.05,.1),(1.4,1),(1.84,1),(1.95,.2),(2.2,0),(3,.1))
bl=lambda t,L:max(np.exp(-((t-b)/(.05 if t<b else .08))**2) for b in L)
cl=lambda t,a,b,w:float(smooth(np.float64(t),a,a+w)*(1-smooth(np.float64(t),b,b+w)))
m_bl=lambda t:max(.20,bl(t,[.36]),cl(t,1.22,1.88,.2))
w_bl=lambda t:max(.16*(1-w_sm(t)),bl(t,[.80]),cl(t,1.47,1.84,.12),.35*w_sm(t),bl(t,[2.45]))
w_ang=key((0,1),(1.45,1),(1.65,-.3),(2.3,-.4),(2.55,1),(3,1));m_br=key((0,.0),(.45,.055),(.9,.03),(1.5,-.01),(2.1,.03),(2.6,.09),(2.85,.03),(3,0))
tap=lambda t:sum(np.exp(-((t-b)/.055)**2) for b in(.16,.42,2.62,2.86))
rel=lambda t:cl(t,1.15,2.3,.3)
# ================================================================ rest layout (world metres; camera looks along +Y)
SM,SW=.124,.107
HM0=np.array([-.140,.035,.300]);HW0=np.array([.100,-.030,.150])
NM=np.array([-.185,.060,.135]);NW=np.array([.125,.015,-.020]);YM,YW=50,-24
BM=fr(rot('z',YM),NM);BW=fr(rot('z',YW),NW)
CM=dict(eye=(.32,-.68,.09),er=.285,lid=1.10,open=(50,34,24),mz=-.55,mw=.25,mu=.02,md=.1,az0=4)
CW=dict(eye=(.35,-.66,.03),er=.300,lid=1.08,open=(51,40,28),mz=-.53,mw=.19,mu=.02,md=.1,az0=5)
# ================================================================ heads
def face(kind):
    C=CM if kind=='m' else CW;e=C['eye'];er=C['er']
    def base(p):
        ax=p.copy();ax[...,0]=np.abs(ax[...,0])
        if kind=='m':
            d=ell(p,(0,.12,.30),(.84,.98,.92));d=su(d,ell(p,(0,-.20,-.42),(.62,.66,.62)),.32)
            d=su(d,cap(ax,(.52,.02,-.55),(.18,-.60,-.95),.15,.11),.24);d=su(d,ell(p,(0,-.66,-.93),(.22,.16,.13)),.18)
            d=su(d,sphere(ax,(.40,-.60,-.24),.23),.32);d=su(d,cap(ax,(.10,-.84,.37),(.46,-.68,.36),.085,.06),.26)
            d=su(d,cap(p,(0,.20,-.6),(0,.34,-1.9),.40,.42),.2)
        else:
            d=ell(p,(0,.10,.26),(.90,.98,.92));d=su(d,ell(p,(0,-.20,-.36),(.66,.66,.54)),.35)
            d=su(d,ell(p,(0,-.66,-.84),(.17,.16,.12)),.24);d=su(d,sphere(ax,(.42,-.55,-.30),.27),.34)
            d=su(d,cap(p,(0,.16,-.5),(0,.24,-1.9),.27,.30),.18)
        d=su(d,sphere(ax,e,er*C['lid']),.15)
        if kind=='m':
            d=su(d,cap(p,(0,-.86,.20),(0,-1.07,-.17),.070,.100),.13);d=su(d,ell(p,(0,-1.09,-.19),(.110,.105,.098)),.08)
            d=su(d,ell(ax,(.100,-.97,-.225),(.068,.10,.065)),.05);d=ss(d,ell(ax,(.058,-1.02,-.298),(.034,.055,.04)),.035)
        else:
            d=su(d,cap(p,(0,-.88,.0),(0,-1.02,-.18),.045,.075),.13);d=su(d,sphere(p,(0,-1.055,-.18),.085),.07)
            d=su(d,ell(ax,(.075,-.98,-.21),(.052,.065,.048)),.05);d=ss(d,ell(ax,(.042,-1.03,-.272),(.022,.036,.026)),.03)
        R=rot('z',24)@rot('x',-10);ec=(.82,.16,-.02) if kind=='m' else (.87,.16,-.08);k=.92 if kind=='m' else .78
        ear=ell(ax,(ec[0]+.07,ec[1],ec[2]),(.07,.19*k,.27*k),R);ear=su(ear,ell(ax,(ec[0]+.05,ec[1]-.05,ec[2]-.21*k),(.06,.09,.09)),.08)
        ear=ss(ear,ell(ax,(ec[0]+.15,ec[1]-.015,ec[2]+.03),(.07,.115*k,.175*k),R),.05);ear=su(ear,ell(ax,(ec[0]+.07,ec[1]-.03,ec[2]-.02),(.045,.045,.10),R),.05)
        return su(d,ear,.07),ax
    ys=np.linspace(-1.3,-.4,900);q=np.zeros((900,3),f32);q[:,1]=ys;q[:,2]=C['mz'];yl=ys[np.argmax(base(q)[0]<0)];C['my']=yl
    w=C['mw'];z=C['mz'];kk=1. if kind=='w' else .85
    def f(p):
        d,ax=base(p);bow=.32*np.clip(np.abs(p[...,0]),0,.5)**2*4*.3
        up=ell(ax,(w*.36,yl+.035,z+.052*kk),(w*.62,.070,.058*kk),rot('y',14));up=su(up,ell(p,(0,yl+.030,z+.040*kk),(w*.35,.07,.045*kk)),.03)
        lo=ell(p,(0,yl+.040,z-.058*kk),(w*.70,.078,.066*kk))
        d=su(d,up,.035);d=su(d,lo,.035)
        gr=np.minimum(cap(ax,(0,yl-.045,z+.004),(w*.55,yl+.0,z-.004),.012),cap(ax,(w*.55,yl+.0,z-.004),(w*1.0,yl+.085,z+.012),.012,.008));d=ss(d,gr,.022)
        q,r,az,el=H.eye_ang(ax,C,1);op=np.radians(H.eye2d(az,el,C))*np.minimum(r,1);op=np.where(q[...,1]>0,1.,op)
        d=ss(d,op,.020);return np.maximum(d,-sphere(ax,e,er*1.004))
    return f,C
def g3(v,c,r): return np.exp(-(((v-np.array(c))/np.array(r))**2).sum(-1))
def k_puff(v,C):
    o=np.zeros_like(v)
    for s in(1,-1):
        c=np.array([s*.47,-.60,-.45]);w=g3(v,c,(.34,.42,.27));d=nrm(v-np.array([s*.10,-.15,-.42]));o+=d*(w*.30)[:,None]
    lip=g3(v,(0,C['my'],C['mz']),(.24,.2,.14));o[:,1]-=.06*lip;o[:,0]-=v[:,0]*.22*lip;o[:,2]+=.03*lip;return o
def k_puck(v,C):
    lip=g3(v,(0,C['my'],C['mz']),(.26,.22,.17));o=np.zeros_like(v);o[:,0]=-v[:,0]*.42*lip;o[:,1]=-.10*lip;o[:,2]=(v[:,2]-C['mz'])*.25*lip;return o
def k_smile(v,C):
    o=np.zeros_like(v);s=np.sign(v[:,0]);ax=np.stack([np.abs(v[:,0]),v[:,1],v[:,2]],-1);w=C['mw']
    g=g3(ax,(w,C['my']+.08,C['mz']),(.15,.25,.13));o[:,0]+=s*.10*g;o[:,2]+=.095*g;o[:,1]+=.03*g
    g=g3(ax,(.44,-.70,-.24),(.22,.3,.18));o[:,2]+=.06*g;o[:,1]-=.05*g;return o
def dentf(v,c,r,n,a): return -np.asarray(n)*(np.exp(-((v-c)**2).sum(-1)/r**2)*a)[:,None]
skinm={'m':skin('m_skin',.020),'w':skin('w_skin',.017)}
SK={'m':np.array((.60,.31,.185)),'w':np.array((.70,.385,.255))}
DEF=[]                                                      # (object, setter(t)) list
def upd(o,fn): DEF.append((o,fn))
def setco(o,v): o.data.vertices.foreach_set('co',np.asarray(v,'f4').ravel());o.data.update()
def setcv(o,P): o.data.attributes['position'].data.foreach_set('vector',np.asarray(P,'f4').ravel());o.data.update_tag()
# ---- head transforms (his lips are solved onto her cheek)
def HW(t):
    k=kis(t);o=HW0+np.array([.0,.0,.006*np.sin(2*np.pi*t/3)])+k*np.array([.004,.0,.012])+np.array([.012,0,-.004])*cl(t,1.48,1.8,.14)
    return fr(att(w_yaw(t),w_pit(t),w_rol(t))*SW,o)
CHK=np.array([-.62,-.66,-.44])
def HMt(t):
    R=att(m_yaw(t),m_pit(t),m_rol(t));k=kis(t);c=ap(HW(t),CHK)
    tgt=c-R@np.array([0,CM['my']-.115,CM['mz']])*SM
    return fr(R*SM,HM0+np.array([0,0,.004*np.sin(2*np.pi*t/3+1)])+(tgt-HM0)*k)
def shear(p,N,d): return p+np.asarray(d)*smooth(p[...,2]-N[2],-.62,.0)[...,None]
dM=lambda t:(HMt(t)[:3,3]-HM0)*.62
dW=lambda t:(HW(t)[:3,3]-HW0)*.6
def hairline_m(p):
    y=p[:,1];zh=np.interp(y,[-1,-.70,-.5,-.34,-.2,-.02,.28,.38,.6,1.3],[.80,.76,.60,.34,-.22,-.06,.06,-.40,-.62,-.66]);return p[:,2]-zh
def hairline_w(p):
    y=p[:,1];zh=np.interp(y,[-1,-.70,-.5,-.32,-.16,.0,.26,.36,.6,1.3],[.76,.72,.54,.20,-.14,-.0,-.0,-.36,-.5,-.52]);return p[:,2]-zh
def head(kind):
    man=kind=='m';fn,C=face(kind);S=SM if man else SW;B=BM if man else BW;N=NM if man else NW
    v,f,samp,grad=mesh(fn,(-1.15,-1.45,-1.85),(1.15,1.25,1.35),.0165/Q**.5);print(kind,'head',len(v),round(time.time()-t0,1),flush=True)
    c=np.tile(SK[kind],(len(v),1));ax=np.stack([np.abs(v[:,0]),v[:,1],v[:,2]],-1)
    def tint(w,cc,a):
        nonlocal c;w=np.clip(w,0,1)[:,None]*a;c=c*(1-w)+np.array(cc)*w
    red=(.78,.17,.12);tint(g3(ax,(.50,-.75,-.34),(.27,.5,.20)),red,.24 if man else .60);tint(g3(ax,(0,-1.12,-.19),(.15,.2,.13)),red,.30);tint(smooth(ax[:,0],.88,.98),red,.3)
    tint(g3(ax,(C['eye'][0],-.9,C['eye'][2]+.05),(.28,.4,.20)),(.36,.12,.07),.22 if man else .38)
    zz=v[:,2]-C['mz'];w=C['mw'];kk=.85 if man else 1.
    lipd=np.maximum(np.abs(v[:,0])/(w*.98),0)**2+(np.where(zz>0,zz/(.098*kk),zz/(.118*kk)))**2;tint((1-smooth(lipd,.75,1.05))*(v[:,1]<C['my']+.12),(.56,.20,.15) if man else (.74,.17,.16),.6 if man else .8)
    if man:
        bz=np.interp(ax[:,0],[0,.22,.32,.55,.75,.9],[-.36,-.40,-.60,-.50,-.25,0.]);bd=smooth(bz-v[:,2],-.05,.12)*smooth(-v[:,1],-.15,.05)*smooth(v[:,2]+.3*np.clip(-v[:,1],0,1),-1.05,-.85)*smooth(lipd,1.,1.4);tint(bd,(.115,.062,.045),.62)
        hl=hairline_m(v);tint(smooth(hl,-.03,.08)*(1-smooth(ax[:,0],.80,.85)),(.03,.014,.008),.95)
    else: hl=hairline_w(v);tint(smooth(hl,-.09,.05)*(1-smooth(ax[:,0],.86,.91)),(.05,.022,.012),.95)
    KP,KU,KS,K5,K1=k_puff(v,C),k_puck(v,C),k_smile(v,C),H.blink(v,C,.5),H.blink(v,C,1.)
    nb=np.array([0,.34 if man else .24,-1.75]);NB=fr(rot('z',YM if man else YW)*S,N-rot('z',YM if man else YW)@nb*S)   # neck base glued to the body
    nk=np.maximum(smooth(v[:,2],-1.55,-.85),smooth(-v[:,1],.30,.50))
    o=me(kind+'_head',v,f,skinm[kind],c)
    def bk(t,a,b): x=(m_bl if man else w_bl)(t);h=1-abs(2*x-1);return h*a+max(0,2*x-1)*b
    def expr(t,A=(KP,KU,KS,K5,K1),vv=v): 
        d=bk(t,A[3],A[4])
        if man: return d+A[1]*puck(t)+A[2]*m_sm(t)
        return d+A[0]*puff(t)+A[2]*w_sm(t)
    hf=HMt if man else HW;df=dM if man else dW
    def pose(t):
        u=v+expr(t)
        if not man:
            k=cl(t,CONT[0]-.05,CONT[1],.06)
            if k: u=u+dentf(v,CHK,.20,nrm(CHK-np.array([-.1,-.15,-.4])),.10*k)
            fk=1-rel(t);u=u+dentf(v,FNG,.13,FNN,(.035+.075*tap(t))*fk)
        a=ap(hf(t),u);b=ap(NB,u)+df(t);return a*nk[:,None]+b*(1-nk)[:,None]
    upd(o,lambda o,t:setco(o,pose(t)))
    E=link(kind+'_hs',None);upd(E,lambda o,t:setattr(o,'matrix_world',Matrix(hf(t).tolist())))
    # eyes
    ev,ef,ec,cv=eye_mesh(C,*(((.20,.085,.03),(.05,.018,.007)) if man else ((.40,.18,.06),(.09,.032,.012))))
    for s in(1,-1):
        ey=link(f'{kind}_eye{s}',None,E);me(f'{kind}_ball{s}',ev,ef,m_eye,ec,par=ey);co=me(f'{kind}_cor{s}',cv,ef,m_cor,par=ey);co.visible_shadow=False
        def gz(o,t,s=s):
            M=hf(t);tg=ap(HW(t),(0,-.8,.05)) if man else ap(HMt(t),(0,-.85,.05))
            if man: k=cl(t,.50,.86,.08);tg=tg*(1-k)+np.array([.25,-1.6,.2])*k             # guilty glance to camera
            d=ap(inv(M),tg)-np.array([0,C['eye'][1],C['eye'][2]]);d=un(d);y=np.degrees(np.arctan2(d[0],-d[1]));p=np.degrees(np.arcsin(d[2]))
            y=25*np.tanh(y/25);p=15*np.tanh(p/15);R=rot('z',y-s*2)@rot('x',-p);o.matrix_local=Matrix(fr(R,np.array([C['eye'][0]*s,C['eye'][1],C['eye'][2]])).tolist())
        upd(ey,gz)
    # lashes
    V_=[];F_=[];An=[];nl=46 if man else 80
    for s in(1,-1):
        for a in np.linspace(-C['open'][0]*.8,C['open'][0]*.97,nl):
            up=H.lid_edges(np.array([a]),C)[0][0];az,el=np.radians(a+C['az0']),np.radians(up-.6);u=np.array([np.sin(az)*np.cos(el)*s,-np.cos(az)*np.cos(el),np.sin(el)])
            b=np.array([C['eye'][0]*s,C['eye'][1],C['eye'][2]])+u*C['er']*1.065;L_=(.045 if man else .135)*(.5+.6*np.clip((a+35)/80,0,1))*rng.uniform(.88,1.08)
            side=un(np.cross(u,[0,0,1.]));out=un(u+np.array([s*.55*np.clip((a+10)/50,-.4,1),0,-.12]))
            for q in np.linspace(0,1,6):
                p=b+out*L_*q+np.array([0,0,1])*L_*.55*q**2.2;ww=.012*(1-q)**.9+.0005;V_+=[p-side*ww,p+side*ww,p+np.array([0,0,ww*1.2])];An+=[b]*3
            k=len(V_)-18
            for q in range(5):
                for j in range(3):F_.append([k+q*3+j,k+q*3+(j+1)%3,k+q*3+3+(j+1)%3,k+q*3+3+j])
    V_=np.array(V_);An=np.array(An);B5,B1=H.blink(An,C,.5),H.blink(An,C,1.);lo=me(kind+'_lash',V_,F_,mat('lash',(.012,.007,.005),.4)[0],par=E)
    upd(lo,lambda o,t:setco(o,V_+bk(t,B5,B1)))
    # brows
    hm=hairm(kind+'_hair',(.012,.0055,.003),(.070,.029,.012)) if man else hairm(kind+'_hair',(.012,.005,.003),(.060,.024,.011))
    nb_=2200 if man else 1700;X=np.array([.10,.24,.42,.60]);Z=np.array([.415,.455,.46,.36]) if man else np.array([.445,.475,.50,.42]);wd=.046 if man else .032
    u=rng.uniform(0,1,nb_)**.9;x=np.interp(u,[0,.33,.66,1],X);tz=np.interp(x,X,Z);z=tz+rng.uniform(-1,1,nb_)*wd*np.interp(u,[0,.15,.6,1],[.8,1,.85,.2]);P=np.stack([x,np.full(nb_,-1.4),z],-1)
    for _ in range(40):P[:,1]+=np.maximum(samp(P),0)*.8
    D=lambda p,s:np.stack([.9+0*x,.25+0*x,(1-u)*.5-.28-(z-tz)/wd*.3],-1);P=G.frizz(G.grow(P,D,.12*rng.uniform(.7,1.1,nb_),samp,grad,np.full(nb_,.03),6,.5),.004,rng)
    for s in(1,-1):
        bo=curves(f'{kind}_brow{s}',P*[s,1,1],.0055*S*0+.0058,hm,E)
        def br(o,t,s=s):
            a=0 if man else w_ang(t);q=P.copy();e=1-smooth(q[...,0],.08,.55);q[...,2]+=(m_br(t)*(1 if s<0 else .5) if man else -.115*a*e+.05*(1-a)*.5+.03*a*(1-e));q[...,1]-=.03*max(a,0)*e+.0;q[...,0]-=.03*max(a,0)*e;q=q*[s,1,1]
            setcv(o,q)
        upd(bo,br)
    return dict(v=v,samp=samp,grad=grad,E=E,hm=hm,C=C)
# fingertip contact on her (screen-right) cheek, puffed
FNG=np.array([.60,-.66,-.36]);FNN=un(FNG-np.array([.1,-.15,-.42]))
hm_=head('m');hw_=head('w')
_i=np.argmin(((hw_['v']-FNG)**2).sum(-1));FNG=hw_['v'][_i];_i=np.argmin(((hw_['v']-CHK)**2).sum(-1));CHK=hw_['v'][_i]
# ================================================================ hair
def perp(P):
    T=nrm(np.gradient(P,axis=1));a=nrm(np.cross(T,np.array([.3,.2,.93])));return T,a,np.cross(T,a)
def children(GP,n,r,rng,tipr=.35):
    """strands inside each guide lock"""
    N,K,_=GP.shape;T,a,b=perp(GP);s=np.linspace(0,1,K);j=np.repeat(np.arange(N),n);ph=rng.uniform(0,2*np.pi,N*n);q=np.sqrt(rng.uniform(0,1,N*n))
    pr=(np.minimum(1,.55+s*3)*(1-(1-tipr)*s**2.2))[None,:]*(np.broadcast_to(r,(N,))[j]*q)[:,None]
    return GP[j]+a[j]*(np.cos(ph)[:,None]*pr)[...,None]+b[j]*(np.sin(ph)[:,None]*pr)[...,None]
def hair_m(h):
    v,samp,grad=h['v'],h['samp'],h['grad'];m=(hairline_m(v)>0)&~((np.abs(v[:,0])>.80)&(np.abs(v[:,1]-.16)<.24)&(v[:,2]<.26));N=300
    from scipy.spatial import cKDTree
    c=v[m][rng.permutation(m.sum())[:9000]];pk=[0];d=np.linalg.norm(c-c[0],axis=1)
    for _ in range(N-1):i=d.argmax();pk.append(i);d=np.minimum(d,np.linalg.norm(c-c[i],axis=1))
    r=c[pk];top=smooth(r[:,2],.45,.95);fr_=smooth(-r[:,1],.1,.6)*top;K=26
    sw=np.stack([.35+rng.normal(0,.25,N),-.15-.9*fr_+(1-top)*.7+rng.normal(0,.35,N),.10*top-.5*(1-top)+rng.normal(0,.2,N)],-1)
    ln=(.36+.32*top+.12*fr_)*rng.uniform(.85,1.15,N);P=G.grow(r,lambda p,s:sw,ln,samp,grad,.05+.07*top+.04*fr_,K,.45)
    T,a,b=perp(P);s=np.linspace(0,1,K);tr=rng.uniform(1.1,1.7,N)*np.where(rng.random(N)<.5,-1,1)*(.7+.3*top);ph=rng.uniform(0,6.28,N)
    A=(.050+.045*top)[:,None]*np.minimum(1,s*2.5)[None];an=ph[:,None]+2*np.pi*tr[:,None]*s[None]
    P=P+a*(A*np.cos(an))[...,None]+b*(A*np.sin(an))[...,None]
    for i in range(3,K):
        sd=samp(P[:,i]);P[:,i]+=grad(P[:,i])*np.maximum(.03-sd,0)[:,None]
    C_=children(P,int(150*Q),.058+.036*top,rng,.40);C_=G.frizz(C_,.006,rng);curves('m_hair',C_,.0050/Q**.5,h['hm'],h['E'])
    # short under-layer hides the scalp
    r=G.roots(v,m,int(9000*Q),rng);tp=smooth(r[:,2],.5,.9);U=G.grow(r,lambda p,s:np.stack([p[:,0]*0+.2,p[:,1]*0+.6-1.2*tp,p[:,0]*0-.4],-1),rng.uniform(.14,.24,len(r)),samp,grad,.03+.03*tp,8,.5);curves('m_under',G.frizz(U,.02,rng),.0060/Q**.5,h['hm'],h['E'])
def hair_w(h,torso):
    v,samp,grad=h['v'],h['samp'],h['grad'];m=(hairline_w(v)>0)&(v[:,2]>-.45);N=330;K=46
    c=v[m][rng.permutation(m.sum())[:9000]];pk=[0];d=np.linalg.norm(c-c[0],axis=1)
    for _ in range(N-1):i=d.argmax();pk.append(i);d=np.minimum(d,np.linalg.norm(c-c[i],axis=1))
    r=c[pk];M0=HW(0.);Mi=inv(M0);dn=un(M0[:3,:3].T@np.array([0,0,-1.]));prt=.22;sg=np.where(r[:,0]>prt*smooth(-r[:,1],-.6,.3),1.,-1.)
    lay=rng.uniform(.05,.24,N);front=smooth(-r[:,1],-.1,.55);L_=rng.uniform(3.2,4.3,N)*(1-.12*front);st=L_/(K-1);p=r.copy();P=[r-grad(r)*.03]
    for i in range(1,K):
        s=i/(K-1);g=grad(p);wr=smooth(p@dn,.05,.55)                                       # 0 on the crown, 1 once past the ears
        lt=1-smooth(np.abs(p[:,0]),.35,.88);sd_=np.stack([sg*lt,.12+.85*front*(1-smooth(p[:,1],-.45,.05)),0*sg],-1);sd_[:,2]=.25*front*(s<.12)
        d=nrm(sd_*(1-wr)[:,None]+dn*(.30+1.0*(1-lt)+1.2*wr)[:,None]+np.stack([sg*.05,.12*(1-front)*wr,0*sg],-1))
        d=nrm(d-g*np.minimum(0,(d*g).sum(-1))[:,None]*.9);p=p+d*st[:,None]
        for _ in range(2):
            ins=(np.abs(p)<np.array([1.13,1.2,1.3])).all(-1)&(p[:,2]>-1.0);sd=np.where(ins,samp(p),1.);gg=grad(p);p=p+np.where(ins[:,None],gg*np.maximum(lay*min(1,s*7)+.02-sd,0)[:,None],0)
            # keep the face open
            fz=(p[:,1]<-.30)&(np.abs(p[:,0])<.80)&(p[:,2]<.50)&(p[:,2]>-1.1);p[:,0]+=np.where(fz,sg*(.80-np.abs(p[:,0]))*.45,0);p[:,1]+=np.where(fz,.05,0)
        q=ap(M0,p);dd=torso(q.astype(f32));e=.004;gr=np.stack([torso((q+x).astype(f32))-torso((q-x).astype(f32)) for x in np.eye(3)*e],-1);gr=nrm(gr);q=q+gr*np.maximum(.010+lay*.07-dd,0)[:,None];p=ap(Mi,q);P.append(p.copy())
    P=np.stack(P,1);s=np.linspace(0,1,K)
    for _ in range(3):P[:,2:-1]=.25*P[:,1:-2]+.5*P[:,2:-1]+.25*P[:,3:]
    T,a,b=perp(P);ph=1.3*r[:,1]+sg*1.2+rng.normal(0,.55,N);wv=rng.uniform(2.3,2.9,N);A=(.03+.10*smooth(s,.15,.5))[None];an=ph[:,None]+2*np.pi*wv[:,None]*s[None]
    P=P+a*(A*np.cos(an))[...,None]+b*(A*.8*np.sin(an))[...,None]
    C_=children(P,int(150*Q),np.full(N,.105),rng,.35);C_=G.frizz(C_,.026,rng);o=curves('w_hair',C_,.0052/Q**.5,h['hm'])
    o.data.attributes['radius'].data.foreach_set('value',(np.tile(.0052/Q**.5*(.3+.7*(1-s**2.5)),len(C_))*SW).astype('f4'))
    W0=ap(M0,C_);wt=(1-smooth(s,.22,.62))[None,:,None]
    upd(o,lambda o,t:setcv(o,ap(HW(t),C_)*wt+(W0+dW(t))*(1-wt)))
# ================================================================ bodies (local: neck base origin, front -Y)
def hand(q,mode,idx=1):
    """wrist at origin, fingers -Y, palm -X, index finger at +Z*idx (unit = metres, adult male size)"""
    q=q.copy();q[...,2]*=idx;d=cap(q,(0,.026,0),(0,-.005,0),.023,.026);d=su(d,ell(q,(.002,-.050,0),(.021,.050,.042)),.022)
    for i,(z,yo,l) in enumerate([(.031,0,.95),(.011,-.005,1.03),(-.010,-.003,.97),(-.029,.006,.80)]):
        a=(.004,-.088+yo,z)
        if mode=='point' and i==0: b=(.004,-.122,z*.9);c=(.000,-.146,z*.82);e=(-.003,-.166,z*.75)
        else: b=(-.012,-.088-.026*l+yo,z*1.02);c=(-.038,-.088-.022*l+yo,z);e=(-.044,-.074-.004*l+yo,z*.98)
        r=.0112 if i<3 else .0100;fg=np.minimum(np.minimum(cap(q,a,b,r*1.06,r),cap(q,b,c,r,r*.96)),cap(q,c,e,r*.96,r*.80));d=su(d,su(fg,sphere(q,(a[0]+.003,a[1]+.004,a[2]),r*1.05),.006),.007)
        if mode=='point' and i==0:d=su(d,ell(q,(.0035,-.168,z*.75),(.0035,.0085,.0066)),.0015)
    th=su(cap(q,(-.010,-.018,.032),(-.034,-.046,.040),.0155,.0135),cap(q,(-.034,-.046,.040),(-.052,-.074,.020),.013,.0105),.008);return su(d,th,.012)
def noise(p,f,seed=0):
    r=np.random.RandomState(seed);o=0
    for i in range(5):
        d=un(r.normal(size=3));o=o+np.sin((p@d.astype(f32))*f*r.uniform(.6,1.5)+r.uniform(0,6.3)+1.3*np.sin((p@r.normal(size=3).astype(f32))*f*.5))
    return o/5
# --- man
Sr,El,Wr=np.array([-.172,.0,-.080]),np.array([-.222,.035,-.335]),np.array([-.125,-.165,-.385])
def m_torso(p):
    a=p.copy();a[...,0]=np.abs(a[...,0]);d=ell(p,(0,.0,-.19),(.168,.112,.20));d=su(d,ell(p,(0,.0,-.48),(.150,.105,.30)),.10)
    return su(d,cap(a,(.03,.01,-.022),(.158,.005,-.070),.045,.054),.07)
def vee(p): z=p[...,2];return (np.abs(p[...,0])-(.062*np.clip((z+.27)/.25,0,1.15)))*.9
def m_jacket(p):
    a=p.copy();a[...,0]=np.abs(a[...,0]);t=m_torso(p)-.007;arm=su(cap(p,Sr,El,.060,.047),cap(p,El,Wr,.047,.037),.03);al=su(cap(p,(.172,0,-.08),(.20,.03,-.34),.060,.047),cap(p,(.20,.03,-.34),(.19,-.06,-.6),.047,.038),.03)
    el=np.exp(-(L(p-V(*El))/.075)**2);sh=np.exp(-(L(p-V(-.15,-.04,-.16))/.07)**2);d=su(t,np.minimum(arm,al),.028)+.0030*noise(p*V(1,1,1.8),48,3)*(.3+1.5*el+.8*sh)
    f=p[...,1]<.0;v_=vee(p);op=np.where(f,v_,1.);d=ss(d,op,.004)
    d=np.maximum(d,-cap(p,(0,.01,-.03),(0,.0,.2),.066));z=p[...,2]
    wd=.052*np.clip((z+.28)/.17,0,1)*np.clip((.02-z)/.05,.0,1)+.004
    lp=np.maximum(np.maximum(t-.0065,-(t+.004)),np.maximum(-v_,v_-wd));no=box(p*V(1,0,1)+0*p,(-.115,0,-.088),(.03,1,.0035));no2=box(p*V(1,0,1),(.115,0,-.088),(.03,1,.0035));lp=np.maximum(lp,-np.minimum(no,no2));lp=np.where(f,lp,1.);d=su(d,lp,.003)
    r=np.sqrt(p[...,0]**2+(p[...,1]-.012)**2);bc=np.maximum(np.sqrt((r-.072)**2+((z-.0)*.35)**2)-.008,-p[...,1]-.02);d=su(d,bc,.010)
    sl=np.maximum(np.abs(p[...,0])-.0014,v_*0+z+.27);d=np.where(f,ss(d,np.maximum(sl,-t-.012),.004),d)
    d=np.maximum(d,-cap(p,Wr+un(Wr-El)*-.03,Wr+un(Wr-El)*.1,.030));d=np.maximum(d,(p-V(*(Wr+un(Wr-El)*.005)))@V(*un(Wr-El))*(L(p-V(*Wr))<.09)-1.*(L(p-V(*Wr))>=.09));return np.maximum(d,-.72-z)
def m_shirt(p):
    d=m_torso(p);z=p[...,2];r=np.sqrt(p[...,0]**2+((p[...,1]-.012)*1.02)**2);h=.030-.35*np.clip(-p[...,1],0,.1)
    cb=np.maximum(np.abs(r-.0575-.10*np.clip(h-z,0,.06))-.0035,np.maximum(z-h,-z-.035));d=np.maximum(d,-cap(p,(0,.012,-.02),(0,.012,.2),.054));d=su(d,cb,.005)
    a=p.copy();a[...,0]=np.abs(a[...,0]);tri=np.maximum(np.maximum(-a[...,0]+.012+(-.004-z)*.5,(a[...,0]-.056)),np.maximum(-z-.052+.2*a[...,0],z-.012));fl=np.maximum(np.maximum(np.abs(m_torso(p)-.010)-.003,tri),p[...,1]+.02);d=su(d,fl,.005)
    u=un(Wr-El);cf=np.maximum(np.abs(cap(p,Wr-u*.04,Wr+u*.05,.0305))-.0025,(p-V(*(Wr+u*.018)))@V(*u));return np.maximum(np.minimum(d,cf),-.5-z)
def m_tie(p):
    t=m_torso(p);z=p[...,2];w=.0135+.075*np.clip(-z-.045,0,.3)*1.0*.9;b=np.maximum(np.maximum(np.abs(t-.007)-.0045,np.abs(p[...,0])-np.minimum(w,.036)),np.maximum(p[...,1],z+.035));b=np.maximum(b,-.42-z)
    zc=-.030;ax_=np.array([0,-.0,zc]);y=np.linspace(-.2,0,300);q=np.zeros((300,3),f32);q[:,1]=y;q[:,2]=zc;ys=y[np.argmax(m_torso(q)<0)];return su(b,ell(p,(0,ys-.012,zc),(.017,.013,.018)),.006)
def body(name,fn,lo,hi,h,mt,colr,B,df,uv=None,extra=None):
    v,f,_,_=mesh(fn,lo,hi,h/Q**.5);c=colr(v) if callable(colr) else np.tile(np.array(colr,float),(len(v),1));w=ap(B,v);o=me(name,w,f,mt,c,uv(v) if uv else v,rest=v);N=B[:3,3]
    upd(o,lambda o,t:setco(o,(extra(w,v,t) if extra else shear(w,N,df(t)))));print(name,len(v),round(time.time()-t0,1),flush=True);return o
wool=twill('wool',260,.0005,.75,.22)
body('jacket',m_jacket,(-.31,-.24,-.73),(.28,.16,.06),.0034,wool,(.011,.018,.050),BM,dM)
body('shirt',m_shirt,(-.24,-.27,-.52),(.20,.15,.05),.0025,mat('shirt',rough=.7,attr='col')[0],(.80,.79,.77),BM,dM)
body('tie',m_tie,(-.05,-.16,-.43),(.05,.02,.0),.0024,twill('tiem',330,.0003,.45,.10),(.012,.020,.060),BM,dM)
u_=un(Wr-El);xb=un(np.array([-1.,-.15,.10])-u_*(np.array([-1.,-.15,.10])@u_));Rh=np.stack([xb,-u_,np.cross(xb,-u_)],1);MH=fr(Rh,Wr+u_*.022)
# camera sees the back of his right hand; index on top
idx=1 if (Rh[:,2]@np.array([0,0,1.]))>0 else -1
def m_hand(p): return hand(((p-V(*MH[:3,3]))@MH[:3,:3].astype(f32)),'fist',idx)
hc=MH[:3,3]-MH[:3,1]*.05
def hcol(sk):
    return lambda v:np.tile(sk,(len(v),1))
body('m_hand',m_hand,hc-.15,hc+.15,.0026,skinm['m'],hcol(SK['m']),BM,dM)
# keys
metal=mat('metal',(.62,.60,.55),.25,Metallic=1.)[0];gold=mat('gold',(.90,.55,.20),.2,Metallic=1.)[0];fob=mat('fob',(.012,.012,.014),.3)[0]
kp=ap(BM,ap(MH,np.array([-.035,-.085,-.030*1])));kp=np.array([kp[0],kp[1]-.022,kp[2]-.026]);KE=link('keys',None);KE.scale=(1.3,)*3
def kobj(fn,lo,hi,mt,par,h=.0011):
    v,f,_,_=mesh(fn,lo,hi,h);return me('key',v,f,mt,par=par)
def keyf(p):
    d=np.maximum(np.sqrt(p[...,0]**2+(p[...,2]+.012)**2)-.0115,np.abs(p[...,1])-.0011);d=np.maximum(d,-(np.sqrt(p[...,0]**2+(p[...,2]+.006)**2)-.0032));b=box(p,(0,0,-.040),(.0036,.0010,.020),.0006);t=(np.sin(p[...,2]*900)*.0012)
    return np.minimum(d,np.maximum(b,p[...,0]-.0022-t))
for a,y,z in((-16,-.004,0),(3,.0,-.003),(20,.004,0)):
    e=link('k',None,KE);e.rotation_euler=(0,np.radians(a),np.radians(a*1.5));e.location=(0,y,-.020+z);kobj(keyf,(-.014,-.003,-.064),(.014,.003,.002),metal,e)
e=link('k',None,KE);e.location=(.020,.008,-.018);e.rotation_euler=(0,-.35,0);kobj(lambda p:box(p,(0,0,-.026),(.0125,.005,.024),.0045),(-.016,-.008,-.054),(.016,.008,.002),fob,e)
bpy.ops.mesh.primitive_torus_add(major_radius=.0145,minor_radius=.0010,major_segments=40,minor_segments=8);o=bpy.context.object;o.parent=KE;o.rotation_euler=(np.pi/2,0,.2);o.location=(0,0,-.010);o.data.materials.append(metal)
def kset(o,t): o.location=shear(kp,NM,dM(t));o.rotation_euler=(0,.10*np.sin(2*np.pi*t/.75)*(.4+cl(t,.9,2.4,.3)),0)
upd(KE,kset)
# --- woman
def w_torso(p):
    a=p.copy();a[...,0]=np.abs(a[...,0]);d=ell(p,(0,-.006,-.17),(.128,.100,.15));d=su(d,ell(p,(0,-.0,-.42),(.145,.118,.30)),.12);return su(d,cap(a,(.03,.008,-.028),(.112,.005,-.062),.034,.044),.06)
Mw0=HW(0.);tipw=ap(Mw0,FNG+k_puff(FNG[None],CW)[0]*1.)
fd=un(np.array([-.30,.34,.89]));bk_=np.array([.35,-.80,.2]);bk_=un(bk_-fd*(bk_@fd));hs=.80;RW=np.stack([bk_,-fd,np.cross(bk_,-fd)],1)*hs
LT=np.array([-.003,-.1745,.0235]);wrw=tipw-RW@LT;MHW=fr(RW,wrw);Bi=inv(BW);wl=ap(Bi,wrw);SL=np.array([.122,.0,-.068]);EL=np.array([.172,-.085,-.295]);uw=un(wl-EL)
def w_sweater(p):
    d=w_torso(p)-.006;ar=su(cap(p,SL,EL,.050,.056),cap(p,EL,wl-uw*.035,.056,.044),.035);al=su(cap(p,(-.122,0,-.068),(-.165,.0,-.31),.050,.054),cap(p,(-.165,.0,-.31),(-.15,-.055,-.52),.054,.042),.035)
    el=np.exp(-(L(p-V(*EL))/.08)**2);d=su(d,al,.03)+.0042*noise(p*V(1,1,1.7),42,5)*.45
    z=p[...,2];r=np.sqrt(p[...,0]**2+((p[...,1]-.006)*.95)**2);d=np.maximum(d,-cap(p,(0,-.004,-.022),(0,.0,.2),.047));d=su(d,np.sqrt((r-.055)**2+((z+.008-.38*(p[...,1]))*.75)**2)-.0105,.010)
    return np.maximum(d,-.70-z)
def w_sleeve(p):
    ar=su(cap(p,SL,EL,.052,.056),cap(p,EL,wl-uw*.035,.056,.044),.035);el=np.exp(-(L(p-V(*EL))/.08)**2);d=ar+.0045*noise(p*V(1,1,1.4),42,6)*(.45+1.*el)
    d=su(d,cap(p,wl-uw*.040,wl-uw*.004,.0315,.0290),.012);return np.maximum(d,-cap(p,wl-uw*.02,wl+uw*.1,.0225))
_pa=un(np.cross(uw,[.35,-.94,0.]))
def sluv(v): return np.stack([v@_pa,v@uw,0*v[:,0]],-1)
def ribm(name):
    m,nt,b=mat(name,rough=.9,attr='col',Sheen_Weight=.5,Sheen_Roughness=.45);s=nt.nodes.new('ShaderNodeSeparateXYZ');nt.links.new(uvw(nt),s.inputs[0]);u,v_=s.outputs[0],s.outputs[1]
    r=math(nt,'ABSOLUTE',math(nt,'SINE',math(nt,'MULTIPLY',u,np.pi/.0085)));st=math(nt,'SINE',math(nt,'ADD',math(nt,'MULTIPLY',v_,2*np.pi/.0052),math(nt,'MULTIPLY',r,2.4)));ht=math(nt,'ADD',math(nt,'POWER',r,.7),math(nt,'MULTIPLY',st,.16));ht=math(nt,'ADD',ht,math(nt,'MULTIPLY',nz(nt,700,uvw(nt,'rest'),2),.35));bump(nt,b,ht,.85,.0032)
    a=[n for n in nt.nodes if n.type=='ATTRIBUTE' and n.attribute_name=='col'][0];mx=nt.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1;nt.links.new(a.outputs['Color'],mx.inputs[6]);nt.links.new(math(nt,'ADD',math(nt,'MULTIPLY',r,.42),.66),mx.inputs[7]);nt.links.new(mx.outputs[2],b.inputs['Base Color']);return m
def suv(v):
    segs=[((0,0,0),(0,0,-.7),.13),(SL,EL,.05),(EL,wl,.05),((-.122,0,-.068),(-.165,0,-.31),.05),((-.165,0,-.31),(-.15,-.055,-.52),.05)];D=np.stack([cap(v.astype(f32),a,b,0.)/r for a,b,r in segs],-1);k=D.argmin(-1);o=np.zeros((len(v),3))
    for i,(a,b,r) in enumerate(segs):
        a=np.array(a,float);t=un(np.array(b)-a);u=un(np.cross(t,[0,1,0]));w=np.cross(t,u);m=k==i;q=v[m]-a;o[m]=np.stack([np.arctan2(q@w,q@u)*r,q@t,0*q[:,0]],-1)
    return o
elw=ap(BW,EL)
def armpose(w,t,ramp):
    """tap / release: swing the forearm about the elbow; keep fingertip glued to the cheek"""
    tc=ap(HW(t),FNG+(k_puff(FNG[None],CW)[0]*puff(t)));dl=tc-tipw;tp=tap(t);r=rel(t)
    dl=dl*1.+RWn*(.011*(1-min(tp,1))*(1-r)-.0*tp)+np.array([.030,-.028,-.030])*r
    return w+dl*ramp[:,None]
RWn=Mw0[:3,:3]@FNN/SW
def swp(w,v,t):
    p=(v-EL)@uw/np.linalg.norm(wl-EL);d1=cap(v.astype(f32),EL,wl,0.);d2=np.minimum(cap(v.astype(f32),(0,0,-.05),(0,0,-.6),.10),cap(v.astype(f32),SL,EL,.0));r=smooth(p,.0,1.);b=shear(w,NW,dW(t));return armpose(w,t,r)-w+b
body('sweater',w_sweater,(-.24,-.24,-.71),(.26,.15,.12),.0040,ribm('rib'),(.72,.54,.36),BW,dW,suv)
body('sleeve',w_sleeve,(-.05,-.26,-.40),(.30,.10,.14),.0036,bpy.data.materials['rib'],(.72,.54,.36),BW,dW,sluv,swp)
HWb=lambda p:hand((p-V(*wrw))@(RW/hs**2).astype(f32),'point',1)*hs
v,f,_,_=mesh(HWb,wrw-.17,wrw+.17,.0024/Q**.5);c=np.tile(SK['w'],(len(v),1));tipd=smooth(-np.linalg.norm(v-tipw,axis=1),-.05,-.0)[:,None];c=c*(1-.35*tipd)+np.array([.80,.24,.17])*.35*tipd
nl_=ap(MHW,(.0045,-.169,.0235));nd=smooth(-np.linalg.norm((v-nl_),axis=1),-.0068,-.0052)[:,None];c=c*(1-nd)+np.array([.62,.08,.09])*nd
oh=me('w_hand',v,f,skinm['w'],c);upd(oh,lambda o,t,v=v:setco(o,armpose(v,t,np.ones(len(v)))))
bpy.ops.mesh.primitive_torus_add(major_radius=.125,minor_radius=.020,major_segments=48,minor_segments=12)
hoop=bpy.context.object;hoop.data.materials.append(gold);bpy.ops.object.shade_smooth();hoop.parent=hw_['E'];hoop.location=(.955,.09,-.43);hoop.rotation_euler=(np.pi/2,0,1.1)
hair_m(hm_);print('hair m',round(time.time()-t0,1),flush=True)
hair_w(hw_,lambda q:w_torso(((q-V(*NW))@rot('z',YW).astype(f32)))-.012);print('hair w',round(time.time()-t0,1),flush=True)
# ================================================================ set: walnut door, stone reveal
def wood():
    m,nt,b=mat('walnut',rough=.42,Coat_Weight=.12,Coat_Roughness=.35);tc=nt.nodes.new('ShaderNodeTexCoord');mp=nt.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(9,9,.7);nt.links.new(tc.outputs['Object'],mp.inputs[0])
    n=nz(nt,2.2,mp.outputs[0],8);mp2=nt.nodes.new('ShaderNodeMapping');mp2.inputs['Scale'].default_value=(120,120,2.5);nt.links.new(tc.outputs['Object'],mp2.inputs[0]);g=nz(nt,2,mp2.outputs[0],4)
    f=math(nt,'ADD',math(nt,'MULTIPLY',math(nt,'FRACT',math(nt,'MULTIPLY',n,5)),.45),math(nt,'MULTIPLY',g,.55));r=nt.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(.010,.004,.0022,1);r.color_ramp.elements[1].color=(.062,.026,.013,1);nt.links.new(f,r.inputs[0]);nt.links.new(r.outputs[0],b.inputs['Base Color']);bump(nt,b,g,.25,.001);return m
wd=wood();st=mat('stone',(.52,.40,.29),.8)[0]
def bx(c,h,mt,bev=.004):
    bpy.ops.mesh.primitive_cube_add(size=2,location=c);o=bpy.context.object;o.scale=h;bpy.ops.object.transform_apply(location=False,scale=True);o.data.materials.append(mt);m=o.modifiers.new('b','BEVEL');m.width=bev;m.segments=3;return o
Y=.42
bx((-.03,Y,0),(.125,.02,1.2),wd);bx((-.245,Y,0),(.085,.02,1.2),wd);bx((.40,Y,0),(.30,.02,1.2),wd);bx((0,Y+.03,0),(1,.01,1.2),mat('gap',(.004,.002,.001),.9)[0]);bx((-.60,Y-.06,0),(.245,.08,1.2),st,.012)
# ================================================================ light, camera
def area(n,loc,tgt,size,pw,colr):
    l=bpy.data.lights.new(n,'AREA');l.size=size;l.energy=pw;l.color=colr;o=link(n,l);o.location=loc;o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler();return o
area('key',(.95,-1.05,.85),(0,0,.12),.55,23,(1,.72,.46));area('fill',(-1.1,-1.3,.25),(0,0,.1),1.2,5.0,(1,.80,.66));area('rim',(-.55,.33,.95),(-.05,0,.25),.3,5.5,(1,.70,.42));area('rim2',(.62,.34,.7),(.12,0,.12),.3,4.5,(1,.66,.36))
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.32,.22,.16,1);w.node_tree.nodes['Background'].inputs[1].default_value=.35
cam=bpy.data.cameras.new('cam');co=link('camera',cam);sc.camera=co;cam.sensor_fit='VERTICAL';cam.dof.use_dof=True;cam.dof.aperture_fstop=2.2;cam.lens=70;cam.sensor_height=36
def cset(o,t):
    k=key((0,0),(1.6,1),(3,0))(t);D=2.02-.12*k;tg=np.array([.0-.0*k,0,.035+.018*k]);p=tg+np.array([.05,-D,.03]);o.location=p;o.rotation_euler=Vector(tg-p).to_track_quat('-Z','Y').to_euler();cam.dof.focus_distance=D-.08
upd(co,cset)
r=sc.render;r.engine='CYCLES';r.resolution_x,r.resolution_y=720,1280;r.resolution_percentage=PCT;r.fps=FPS;r.threads_mode='FIXED';r.threads=TH;r.use_persistent_data=False
c=sc.cycles;c.device='CPU';c.samples=SPP;c.use_adaptive_sampling=False;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_input_passes='RGB_ALBEDO_NORMAL';c.max_bounces=4;c.diffuse_bounces=2;c.glossy_bounces=2;c.transparent_max_bounces=6;c.caustics_reflective=False;c.caustics_refractive=False;c.sample_clamp_indirect=4;sc.cycles_curves.shape='RIBBONS'
v=sc.view_settings;v.view_transform='AgX';v.look='AgX - Medium High Contrast';v.exposure=.75
os.makedirs(OUT,exist_ok=True)
for i in FR:
    p=os.path.join(OUT,f'{i:04d}.png')
    t1=time.time()
    for o,fn in DEF: fn(o,i/FPS)
    if a_[6]: bpy.ops.wm.save_as_mainfile(filepath=a_[6],compress=True)
    r.filepath=p;bpy.ops.render.render(write_still=True);print('FRAME',i,round(time.time()-t1,1),flush=True)
