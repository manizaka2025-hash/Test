"""Bodies, clothes and hands, in metres. Front=-Y. Every part returns verts, tris, colours, knit-uv, and bone weights."""
import numpy as np
from sdf import *
# ---------- skeletons (rest): name -> (head, tail, influence radius) ----------
def sym(d):
    o={}
    for k,(a,b,r) in d.items():
        if k.endswith('.L'):
            o[k]=(a,b,r); o[k[:-1]+'R']=((-a[0],a[1],a[2]),(-b[0],b[1],b[2]),r)
        else: o[k]=(a,b,r)
    return o
DB=sym({'hips':((0,-.027,.47),(0,-.027,.60),.15),'spine':((0,-.027,.60),(0,-.01,.76),.15),'chest':((0,-.01,.76),(0,0,.99),.16),
 'neck':((0,.015,1.0),(0,.02,1.10),.08),'head':((0,.0,1.12),(0,0,1.40),.16),
 'uarm.L':((.20,0,.955),(.22,-.31,.93),.065),'farm.L':((.22,-.31,.93),(.22,-.62,.93),.05),'hand.L':((.22,-.62,.93),(.22,-.79,.93),.045),
 'thigh.L':((.105,-.10,.085),(.105,-.027,.494),.09),'shin.L':((.115,-.10,.075),(.115,.32,.06),.075),'foot.L':((.115,.32,.06),(.115,.46,.05),.05)})
GB=sym({'hips':((0,0,.27),(0,0,.33),.08),'spine':((0,0,.33),(0,0,.41),.08),'chest':((0,0,.41),(0,0,.52),.08),
 'neck':((0,.005,.535),(0,.01,.58),.04),'head':((0,0,.60),(0,0,.85),.13),
 'uarm.L':((.08,0,.505),(.180,0,.515),.034),'farm.L':((.180,0,.515),(.272,0,.52),.028),'hand.L':((.272,0,.52),(.335,0,.52),.025),
 'thigh.L':((.05,0,.27),(.056,-.004,.165),.05),'shin.L':((.056,-.004,.165),(.058,0,.055),.036),'foot.L':((.058,0,.05),(.060,-.075,.025),.03)})
DS=.170;DH=(0,-.012,1.285); GS=.140;GH=(0,-.005,.715)   # head scale / centre

def weights(v,B,names,s,div=None):
    D=np.stack([cap(v,B[n][0],B[n][1],0.)/B[n][2] for n in names],-1)
    D-=D.min(-1,keepdims=True); w=np.exp(-(D/s)**2); w[w<.02]=0; return w/w.sum(-1,keepdims=True)
def knit(v,B,names):
    D=np.stack([cap(v,B[n][0],B[n][1],0.)/B[n][2] for n in names],-1);k=D.argmin(-1);o=np.zeros((len(v),3))
    for i,n in enumerate(names):
        a=np.array(B[n][0]);b=np.array(B[n][1]);t=(b-a)/np.linalg.norm(b-a)
        u=np.cross(t,[.31,.2,.93] if abs(t[2])<.7 else [0,1,0]);u/=np.linalg.norm(u);w=np.cross(t,u)
        m=k==i;q=v[m]-a; ang=np.arctan2(q@w,q@u); limb=n[1:4]=='arm';o[m]=np.stack([ang*(.058 if limb else B[n][2]),q@t+(a[2] if abs(t[2])>.7 else 0)+(.311 if n[0]=='f' else 0),np.zeros(m.sum())],-1)
    return o
def noise(p,f,seed=0):
    r=np.random.RandomState(seed);o=0
    for i in range(5):
        d=r.normal(size=3);d/=np.linalg.norm(d);o=o+np.sin((p@d.astype(f32))*f*r.uniform(.6,1.5)+r.uniform(0,6.3)+1.3*np.sin((p@r.normal(size=3).astype(f32))*f*.5))
    return o/5
# ---------- dad ----------
def dad_sweater(h):
    def body(p):
        a=p.copy();a[...,0]=np.abs(a[...,0])
        d=ell(p,(0,-.02,.62),(.165,.135,.16))
        d=su(d,ell(p,(0,-.005,.84),(.185,.13,.20)),.12)
        d=su(d,cap(a,(.04,0,.985),(.17,0,.955),.062,.068),.08)
        arm=su(cap(a,(.19,0,.955),(.22,-.31,.93),.068,.056),cap(a,(.22,-.31,.93),(.22,-.58,.93),.056,.046),.03)
        d=su(d,arm,.05)
        # soft folds: elbows, armpits, waist
        el=np.exp(-((a[...,1]+.29)/.10)**2)*(a[...,0]>.13); wa=np.exp(-((p[...,2]-.60)/.08)**2)*(a[...,0]<.17)
        d=d+.0045*noise(p*V(1,1,2.2),42,3)*(.25+wa+el)
        return d,a
    def f(p):
        d,a=body(p)
        d=su(d,cap(a,(.22,-.565,.93),(.22,-.595,.93),.050,.049),.008)      # cuffs
        hem=np.maximum(d-.007,np.abs(p[...,2]-.500)-.026); d=np.maximum(d,.50-p[...,2]); d=su(d,hem,.010)
        q=p-V(0,.012,1.035); q=q@rot('x',-12).astype(f32); r=np.sqrt(q[...,0]**2+(q[...,1]*1.05)**2)
        col=np.sqrt((r-.090)**2+(q[...,2]*.62)**2)-.0155                      # ribbed collar
        d=su(d,col,.012)
        d=ss(d,cap(p,(0,.01,1.0),(0,.02,1.3),.080),.008)
        d=si(d,-p[...,1]-.606,.010)
        d=np.maximum(d,-(cap(a,(.22,-.55,.93),(.22,-.75,.93),.036)))
        return d
    v,t,_,_=mesh(f,(-.33,-.65,.45),(.33,.18,1.10),h)
    n=['hips','spine','chest','uarm.L','uarm.R','farm.L','farm.R']
    base=V(.018,.155,.19);cr=V(.80,.66,.44);co=np.tile(base,(len(v),1))
    torso=(np.abs(v[:,0])<.155)|(v[:,1]>.0); a=np.abs(v[:,0])
    st=lambda x,c,w:smooth(x,c-w,c-w+.003)*(1-smooth(x,c+w-.003,c+w))
    armz=(v[:,1]<-.12)&((a>.15)|(v[:,1]<-.19))
    s=np.where(armz,0,1)*(st(v[:,2],.80,.028)+st(v[:,2],.735,.008)+st(v[:,2],.865,.008))
    s2=armz*(st(v[:,1],-.20,.024)+st(v[:,1],-.145,.0))
    m=np.clip(s+s2,0,1)[:,None]; co=co*(1-m)+cr*m
    rib=((v[:,1]<-.555)|(v[:,2]<.525)|((np.hypot(v[:,0],v[:,1]-.01)<.113)&(v[:,2]>1.0)))[:,None]
    co=np.where(rib,V(.012,.105,.135),co)
    W=weights(v,DB,n,.55); 
    return v,t,co,knit(v,DB,n),(n,W)
def dad_jeans(h):
    def f(p):
        a=p.copy();a[...,0]=np.abs(a[...,0])
        d=ell(p,(0,-.027,.50),(.162,.135,.12))
        d=su(d,cap(a,(.095,-.03,.48),(.108,-.095,.10),.102,.078),.06)
        sh=cap(a,(.112,-.10,.082),(.115,.27,.068),.075,.060)
        d=su(d,sh,.035)
        kn=np.exp(-(L(a-V(.108,-.08,.13))/.11)**2)
        d=d+.005*noise(p*V(1,1,1.6),46,8)*(.35+1.3*kn)
        d=su(d,cap(a,(.115,.262,.068),(.115,.285,.067),.066),.006)
        d=np.maximum(d,p[...,2]-.555); d=np.maximum(d,.004-p[...,2])
        return d
    v,t,_,_=mesh(f,(-.24,-.22,-.01),(.24,.37,.60),h)
    n=['hips','thigh.L','thigh.R','shin.L','shin.R'];W=weights(v,DB,n,.5)
    # keep legs on their own side
    W[:,[1,3]]*=smooth(v[:,0],-.03,.03)[:,None];W[:,[2,4]]*=smooth(-v[:,0],-.03,.03)[:,None];W/=W.sum(-1,keepdims=True)
    co=np.tile(V(.045,.085,.20),(len(v),1)); fade=np.exp(-(L(np.abs(v)-V(.108,.14,.12))/.10)**2)[:,None]
    co=co*(1+.9*fade); a=np.abs(v[:,0]);seam=np.exp(-((v[:,1]+.03-(v[:,2]<.3)*.0)/.0035)**2)*(v[:,2]>.18)
    co=co*(1-.45*seam[:,None]); co=np.where((v[:,1]>.258)[:,None],V(.16,.24,.38),co)
    return v,t,co,v.copy(),(n,W)
def dad_socks(h):
    def f(p):
        a=p.copy();a[...,0]=np.abs(a[...,0])
        d=su(cap(a,(.115,.26,.066),(.115,.34,.06),.044,.046),ell(a,(.115,.40,.045),(.046,.10,.040)),.03)
        return np.maximum(d,.003-p[...,2])
    v,t,_,_=mesh(f,(-.19,.2,-.01),(.19,.53,.13),h)
    s=((v[:,1]*34)%1<.5)[:,None]; co=np.where(s,V(.80,.30,.12),V(.82,.72,.55))
    n=['foot.L','foot.R'];W=np.stack([v[:,0]>0,v[:,0]<=0],-1)*1.; return v,t,co,v.copy(),(n,W)
def dad_hands(h):
    """relaxed grip: fingers -Y curling toward the midline, thumb up"""
    w=V(.22,-.62,.93)
    F=[(.034,.0),(.012,-.006),(-.011,-.004),(-.032,.006)]; Ln=[.92,1.,.95,.78]
    def f(p):
        q=p.copy();q[...,0]=np.abs(q[...,0]);q=q-w        # x: away from midline(+), fingers -y
        d=cap(q,(0,.10,0),(0,-.005,0),.028,.030)
        d=su(d,ell(q,(.002,-.050,0),(.024,.052,.046)),.022)
        d=su(d,ell(q,(-.006,-.035,.026),(.020,.034,.020)),.018)
        for (z,yo),l in zip(F,Ln):
            a=(.004,-.088+yo,z);b=(-.006,-.088-.034*l+yo,z*1.13);c=(-.028,-.088-.056*l+yo,z*1.16);e=(-.050,-.088-.062*l+yo,z*1.15)
            fg=np.minimum(np.minimum(cap(q,a,b,.0125,.0118),cap(q,b,c,.0118,.0112)),cap(q,c,e,.0112,.0100))
            kn=sphere(q,(a[0]+.004,a[1]+.004,a[2]),.0125)
            d=su(d,su(fg,kn,.006),.009)
            nd=ell(q,(e[0]+.002,e[1]-.0085,e[2]),(.0085,.0032,.0065)); d=su(d,nd,.0015)
        th=su(cap(q,(-.010,-.018,.036),(-.024,-.046,.066),.0165,.0145),cap(q,(-.024,-.046,.066),(-.038,-.072,.078),.0142,.0115),.008)
        return su(d,th,.014)
    v,t,_,_=mesh(f,(-.27,-.79,.85),(.27,-.48,1.03),h*.62)
    co=np.tile(V(*DSKIN),(len(v),1)); q=np.abs(v[:,0])-.22; tip=smooth(-(v[:,1]+.62),.085,.15)[:,None]
    co=co*(1-tip*.5)+V(.66,.25,.16)*tip*.5
    n=['farm.L','farm.R','hand.L','hand.R']; k=smooth(-v[:,1],.60,.64); l=v[:,0]>0
    return v,t,co,v.copy(),(n,np.stack([(1-k)*l,(1-k)*~l,k*l,k*~l],-1))
DSKIN=(.62,.315,.185); GSKIN=(.70,.375,.235)
# ---------- girl ----------
def g_core(p):
    a=p.copy();a[...,0]=np.abs(a[...,0])
    d=ell(p,(0,-.008,.40),(.080,.074,.10)); d=su(d,ell(p,(0,0,.475),(.080,.062,.062)),.05)
    return d,a
def girl_tee(h):
    def f(p):
        d,a=g_core(p)
        sl=cap(a,(.07,0,.50),(.150,0,.512),.040,.041); sl=np.maximum(sl,a[...,0]-.150-0*p[...,2])
        d=su(d,sl,.03)
        d=d+.0016*noise(p,95,4)*(a[...,0]>.05)
        d=su(d,np.maximum(np.abs(cap(a,(.05,0,.51),(.16,0,.513),.040))-.0025,np.abs(a[...,0]-.146)-.006),.004)
        q=p-V(0,.004,.540);r=np.sqrt(q[...,0]**2+q[...,1]**2);d=su(d,np.sqrt((r-.050)**2+(q[...,2]*.8)**2)-.0075,.008)
        return ss(d,cap(p,(0,0,.578),(0,.01,.7),.0435),.004)
    v,t,_,_=mesh(f,(-.18,-.11,.32),(.18,.11,.57),h*.5)
    s=smooth(np.abs(((np.where(np.abs(v[:,0])>.082,np.abs(v[:,0])*1.0+.006,v[:,2]))*42)%1-.5),.22,.27)[:,None]
    co=V(.84,.76,.62)*(1-s)+V(.72,.10,.085)*s
    co=np.where(((np.hypot(v[:,0],v[:,1])<.060)&(v[:,2]>.525))[:,None]|(np.abs(v[:,0])>.1405)[:,None],V(.72,.10,.085),co)
    co=np.where(((np.hypot(v[:,0],v[:,1]-.003)<.0425)&(v[:,2]>.52))[:,None],V(*GSKIN),co)
    n=['spine','chest','uarm.L','uarm.R'];return v,t,co,knit(v,GB,n),(n,weights(v,GB,n,.45))
def girl_overalls(h):
    def f(p):
        d0,a=g_core(p); z=p[...,2]
        hp=ell(p,(0,.006,.305),(.094,.090,.082)); hp=su(hp,d0-.004,.03)
        leg=cap(a,(.047,0,.27),(.060,-.002,.150),.058,.047)
        d=su(hp,leg,.025)
        cr=np.exp(-((z-.30)/.045)**2); d=d+.0022*noise(p*V(1,1,1.7),75,5)*(.3+cr)
        cut=np.where(p[...,1]<0,.485,.455); bw=.052+np.clip(.40-z,0,.1)*1.6
        bib=np.maximum(z-cut,np.where(z>.385,(a[...,0]-bw)*.8,-1.))
        d=si(d,bib,.008)
        d=np.maximum(d,.150-z)
        d=su(d,np.maximum(np.abs(cap(a,(.055,0,.21),(.060,-.002,.13),.053,.050))-.004,np.abs(z-.160)-.013),.005)   # rolled cuffs
        d=ss(d,cap(a,(.056,0,.20),(.060,-.002,.08),.040),.004)
        # straps
        xs=.036+.018*np.clip((z-.47)/.05,0,1)
        stp=np.maximum(np.abs(su(d0,ell(a,(.05,0,.505),(.05,.045,.036)),.03)-.004)-.0035,np.abs(a[...,0]-xs)-.012); stp=np.maximum(stp,.43-z)
        d=su(d,stp,.004)
        # pocket
        pk=np.maximum(np.abs(d0-.0105)-.003,box(p,(0,-.07,.425),(.030,.05,.022),.008)); d=su(d,pk,.003)
        for z_ in (.468,): d=su(d,ell(a,(.036,-.071,z_),(.0095,.0065,.0095)),.001)
        return d
    v,t,_,_=mesh(f,(-.125,-.12,.13),(.125,.115,.56),h*.48)
    base=V(.90,.47,.035);co=np.tile(base,(len(v),1));a=np.abs(v)
    st=lambda x:np.exp(-(x/.0012)**2)
    s=st(v[:,2]-.476)*(v[:,1]<0)*(a[:,0]<.055)+st(np.abs(np.abs(v[:,0])-.0255)+0)*(np.abs(v[:,2]-.425)<.019)*(v[:,1]<0)+st(np.abs(v[:,2]-.4075))*(a[:,0]<.026)*(v[:,1]<0)
    co=co*(1-np.clip(s,0,1)[:,None]*.35); 
    co=np.where((L(a-V(.036,.073,.468))<.0112)[:,None],V(.55,.06,.05),co); co=np.where((v[:,2]<.174)[:,None],V(.95,.66,.22),co)
    # heart on the pocket
    X=v[:,0]/.0125;Z=(v[:,2]-.424)/.0125; hrt=(X*X+Z*Z-1)**3-X*X*Z**3<0
    co=np.where((hrt&(v[:,1]<-.05))[:,None],V(.72,.08,.09),co)
    n=['hips','spine','chest','thigh.L','thigh.R'];W=weights(v,GB,n,.5)
    W[:,3]*=smooth(v[:,0],-.02,.02);W[:,4]*=smooth(-v[:,0],-.02,.02);W/=W.sum(-1,keepdims=True);return v,t,co,v.copy(),(n,W)
def girl_limbs(h):
    def f(p):
        a=p.copy();a[...,0]=np.abs(a[...,0])
        d=su(cap(a,(.10,0,.508),(.180,0,.515),.031,.030),cap(a,(.180,0,.515),(.262,0,.52),.031,.021),.012)
        d=su(d,cap(a,(.264,0,.52),(.272,0,.52),.0205),.008)
        q=a-V(.272,0,.52)
        d=su(d,ell(q,(.022,0,0),(.025,.0235,.0135)),.010)
        for i,(y,l,an) in enumerate([(-.0165,.9,-20),(-.0055,1.,-5),(.0060,.97,9),(.0165,.8,24)]):
            c,s=np.cos(np.radians(an)),np.sin(np.radians(an)); b=(.036,y,.001)
            m=(.036+.017*l*c,y+.017*l*s,.001);e=(.036+.029*l*c,y+.029*l*s,-.005)
            d=su(d,np.minimum(cap(q,b,m,.0072,.0069),cap(q,m,e,.0069,.0060)),.0045)
        d=su(d,cap(q,(.008,-.016,-.001),(.028,-.037,-.004),.0085,.0065),.007)
        # legs, feet
        lg=su(cap(a,(.055,0,.20),(.057,-.004,.155),.041,.036),cap(a,(.057,-.001,.12),(.058,.004,.05),.036,.024),.02)
        ft=su(ell(a,(.058,-.022,.022),(.029,.050,.022)),ell(a,(.058,.018,.024),(.024,.026,.024)),.015)
        lg=su(lg,ft,.016)
        for x,y,r in [(.043,-.072,.0125),(.0565,-.072,.0090),(.0665,-.068,.0082),(.0755,-.062,.0076),(.0830,-.054,.0070)]:
            lg=su(lg,ell(a,(x,y,.0125),(r*.9,r*1.25,r)),.005)
        lg=np.maximum(lg,.002-p[...,2])
        return np.minimum(d,lg)
    v,t,_,_=mesh(f,(-.35,-.10,-.01),(.35,.06,.56),h*.55)
    n=['uarm.L','farm.L','hand.L','thigh.L','shin.L','foot.L'];s=v[:,0]>0;w=v.copy();w[:,0]=np.abs(w[:,0])
    W=weights(w,GB,n,.5); up=v[:,2]>.35; W[:,3:]*=~up[:,None];W[:,:3]*=up[:,None];W/=W.sum(-1,keepdims=True)
    N=n+[x[:-1]+'R' for x in n];W=np.concatenate([W*s[:,None],W*~s[:,None]],-1)
    co=np.tile(V(*GSKIN),(len(v),1));pk=np.maximum.reduce([smooth(w[:,0],.295,.335)*up,np.exp(-(L(w-V(.056,-.035,.165))/.022)**2),smooth(-v[:,1],.05,.08)*~up,np.exp(-(L(w-V(.18,.03,.515))/.02)**2)])[:,None]
    co=co*(1-.45*pk)+V(.80,.24,.17)*.45*pk
    return v,t,co,v.copy(),(N,W)
