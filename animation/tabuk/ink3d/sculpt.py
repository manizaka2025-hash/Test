"""Procedural sculpting: signed-distance shapes -> meshes. Metres, z up, characters face +x."""
import numpy as np
from skimage.measure import marching_cubes
from scipy.interpolate import PchipInterpolator
def prof_(z,zs,rs): return PchipInterpolator(zs,rs)(np.clip(z,zs[0],zs[-1])).astype(np.float32)
V=lambda *a:np.array(a,float)
def smin(a,b,k):
    h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
class S:
    """accumulates primitives on a grid"""
    def __init__(s,lo,hi,res):
        s.lo,s.res=np.array(lo,float),res; n=[int(np.ceil((h-l)/res))+1 for l,h in zip(lo,hi)]
        s.x,s.y,s.z=np.meshgrid(*[l+np.arange(k)*res for l,k in zip(lo,n)],indexing="ij",sparse=False); s.x,s.y,s.z=[a.astype(np.float32) for a in(s.x,s.y,s.z)]; s.d=np.full(s.x.shape,9.,np.float32)
    def ell(s,c,r,rot=None):
        x,y,z=s.x-c[0],s.y-c[1],s.z-c[2]
        if rot is not None: x,y,z=[rot[0][i]*x+rot[1][i]*y+rot[2][i]*z for i in range(3)]
        k0=np.sqrt((x/r[0])**2+(y/r[1])**2+(z/r[2])**2)+1e-6; k1=np.sqrt((x/r[0]**2)**2+(y/r[1]**2)**2+(z/r[2]**2)**2)+1e-6; return k0*(k0-1)/k1
    def cone(s,a,b,ra,rb):
        a,b=np.array(a,float),np.array(b,float); u=b-a; L=(u@u)+1e-9; t=np.clip(((s.x-a[0])*u[0]+(s.y-a[1])*u[1]+(s.z-a[2])*u[2])/L,0,1)
        return np.sqrt((s.x-a[0]-t*u[0])**2+(s.y-a[1]-t*u[1])**2+(s.z-a[2]-t*u[2])**2)-(ra+(rb-ra)*t)
    def add(s,d,k=.03): s.d=smin(s.d,d,k) if k else np.minimum(s.d,d); return s
    def cut(s,d,k=.01): s.d=-smin(-s.d,d,k); return s
    def limit(s,d): s.d=np.maximum(s.d,d); return s
    def mesh(s):
        if s.d.min()>0 or s.d.max()<0: raise ValueError("empty")
        d=np.pad(s.d,1,constant_values=1.); v,f,_,_=marching_cubes(d,0); return (v-1)*s.res+s.lo,f[:,::-1]
def noise3(x,y,z,seed=0):
    r=np.random.default_rng(seed); o=0
    for i in range(5): k=r.normal(0,1,3); k*=1.7**i/np.linalg.norm(k); o=o+np.sin(k[0]*x+k[1]*y+k[2]*z+r.uniform(0,6.28))/1.35**i
    return o/2.6
def rotz(p,a): c,s=np.cos(a),np.sin(a); return p@np.array([[c,s,0],[-s,c,0],[0,0,1]])
def roty(p,a): c,s=np.cos(a),np.sin(a); return p@np.array([[c,0,-s],[0,1,0],[s,0,c]])
def tri(a): return 2*np.abs((a/(2*np.pi))%1-.5)*2-1
# ------------------------------------------------------------------ people
def head(res=.004,face=True,beard=1.0,nose=1.0,seed=0,style="turban",jaw=1.0,scowl=0.,smile=0.,lid=.45):
    """origin at skull centre. returns {material:(v,f)}"""
    out={}; s=S((-.19,-.17,-.25),(.24,.17,.17),res)
    s.add(s.ell(V(-.012,0,.02),V(.108,.082,.112)),0); s.add(s.ell(V(.035,0,-.055),V(.072,.064*jaw,.075)),.03); s.add(s.cone(V(-.03,0,-.09),V(-.045,0,-.24),.052,.06),.03)
    if face:
        s.add(s.cone(V(.088,0,.018),V(.142*(.9+.1*nose),0,-.034),.013,.0215*nose),.016); s.add(s.cone(V(.142*(.9+.1*nose),0,-.034),V(.10,0,-.046),.017*nose,.014),.012)
        for q in(-1,1):
            s.add(s.ell(V(.118,q*.017,-.038),V(.016,.012,.011)),.008); s.add(s.ell(V(.068,q*.044,-.022),V(.034,.028,.026)),.02)
            s.cut(s.ell(V(.107,q*.036,.014),V(.026,.026,.017)),.012); s.add(s.cone(V(.098,q*.012,.034),V(.078,q*.062,.036),.012,.010),.012); s.add(s.ell(V(-.02,q*.086,-.008),V(.022,.011,.034)),.008)
        s.add(s.ell(V(.103,0,-.076),V(.014,.026,.007)),.008); s.add(s.ell(V(.100,0,-.090),V(.014,.022,.009)),.008)
    out["skin"]=s.mesh()
    if face:
        e=S((.05,-.07,-.02),(.12,.07,.05),.002)
        for q in(-1,1): e.add(e.ell(V(.081,q*.036,.013),V(.0185,.0185,.0165)),0)
        out["eye"]=e.mesh(); e=S((.05,-.07,-.02),(.12,.07,.05),.002)
        for q in(-1,1): d=e.ell(V(.081,q*.036,.013),V(.0205,.0205,.0185)); e.add(np.maximum(d,-(e.z-(.013+.017*(1-2*lid*.8))-(-scowl)*q*0)),0)
        out["skin2"]=e.mesh(); e=S((.07,-.07,-.02),(.12,.07,.05),.002)
        for q in(-1,1): e.add(e.ell(V(.0965,q*.034,.010),V(.0045,.0085,.0085)),0)
        out["dark"]=e.mesh()
        b=S((.03,-.10,.01),(.14,.10,.09),.0025)
        for q in(-1,1): b.add(b.cone(V(.110,q*.012,.047-.012*scowl),V(.098,q*.043,.060+.004*scowl),.0065,.0065),.004); b.add(b.cone(V(.098,q*.043,.060+.004*scowl),V(.066,q*.072,.046),.0065,.003),.004)
        for q in(-1,1): b.add(b.ell(V(.05,0,-.5),V(.01,.01,.01)),0)
        out["hair"]=b.mesh()
    if beard:
        b=S((-.08,-.13,-.30),(.17,.13,.02),.0035)
        for q in(-1,1): b.add(b.cone(V(-.012,q*.076,-.005),V(.03,q*.062,-.085),.013,.027),.02); b.add(b.cone(V(.120,q*.006,-.060),V(.088,q*.046,-.085),.010,.007),.01)
        b.add(b.ell(V(.058,0,-.115),V(.055,.058,.040)),.03); b.add(b.cone(V(.065,0,-.12),V(.075,0,-.12-.085*beard),.044,.016),.03)
        if face: b.cut(b.ell(V(.113,0,-.083),V(.03,.027,.012)),.008)
        a=np.arctan2(b.y,b.x+.03); b.d+=.0035*tri(a*26+b.z*30+3*noise3(b.x*20,b.y*20,b.z*8,seed)); out["hair2"]=b.mesh()
    # turban / head-cloth
    t=S((-.24,-.20,-.10),(.19,.20,.24),res)
    if style=="turban":
        t.add(t.ell(V(-.018,0,.075),V(.118,.10,.095)),0)
        for i,(tl,zz,R,r_) in enumerate([(.20,.052,.112,.030),(-.14,.080,.110,.032),(.26,.103,.098,.032),(-.05,.128,.078,.032),(.12,.148,.052,.030)]):
            x=t.x+.018; z=t.z-zz-tl*x*(.9); th=np.arctan2(t.y*1.13,x); rr=np.sqrt(x**2+(t.y*1.13)**2)
            t.add(np.sqrt((rr-R)**2+(z-.010*np.sin(th*1+i*1.7))**2)-r_*(1+.10*np.sin(3*th+i)),.0055)
        t.d+=.0022*tri(np.arctan2(t.z-.08,np.hypot(t.x,t.y))*22+2*np.arctan2(t.y,t.x))
        t.limit(-(t.z-.018-.12*np.clip(-t.x,0,1)*0+.35*np.clip(-t.x-.02,0,1))); 
        t.add(t.cone(V(-.115,.03,.03),V(-.165,.045,-.09),.026,.030),.02)
    out["turban"]=t.mesh()
    if style=="turban":   # hanging tail
        t=S((-.26,-.05,-.42),(-.08,.14,.06),.005); t.add(t.cone(V(-.13,.04,.02),V(-.175,.05,-.16),.03,.036),0); t.add(t.cone(V(-.175,.05,-.16),V(-.165,.055,-.37),.036,.042),.03); t.d=np.maximum(t.d,np.abs(t.x+.155-.05*t.z*0+.012*np.sin(t.y*90))-.016)+.002*tri(t.y*330); out["turban2"]=t.mesh()
    return out
def hand(p,d,curl=.5,up=(0,0,1),side=1):
    """palm at p pointing along d"""
    d=np.array(d,float); d/=np.linalg.norm(d); w=np.cross(d,up); w/=np.linalg.norm(w)+1e-9; n=np.cross(w,d); s=S(p-V(.15,.15,.15),p+V(.15,.15,.15),.004)
    s.add(s.cone(p-d*.05,p+d*.0,.027,.034),0); s.add(s.cone(p+d*.0-w*.016,p+d*.03-w*.022,.024,.02),.02); s.add(s.cone(p+w*.016,p+d*.03+w*.022,.024,.02),.02)
    for i in range(4):
        o=w*(i-1.5)*.019; a=p+d*.045+o; b=a+(d*np.cos(curl*.7)-n*np.sin(curl*.7))*(.040+.006*(i in(1,2))); c=b+(d*np.cos(curl*1.8)-n*np.sin(curl*1.8))*.036; s.add(s.cone(a,b,.0105,.0095),.009); s.add(s.cone(b,c,.0095,.0075),.005)
    a=p-d*.005-w*side*.03; b=a+d*.035-w*side*.026; s.add(s.cone(a,b,.013,.011),.014); s.add(s.cone(b,b+d*.032-w*side*.004,.011,.0085),.006); return s.mesh()
def person(res=.011,pose="stand",arms=((.18,-.25,.95),(.18,.25,.95)),seed=0,girth=1.0,cloak=False,step=0.,headkw=None,yaw=0.,pitch=0.,curl=.6,lean=0.):
    r=np.random.default_rng(seed); out={}; hk=dict(seed=seed); hk.update(headkw or {})
    sh=1.43 if pose=="stand" else .62; hz=sh+.265
    if pose=="stand": z0,prof=.03,[(0,.265),(.25,.235),(.6,.19),(.95,.165*girth),(1.05,.168*girth),(1.25,.185),(1.40,.165),(1.47,.10),(1.52,.055),(1.6,.02)]
    else: z0,prof=0,[(0,.25*girth),(.12,.235*girth),(.3,.205*girth),(.45,.195),(.58,.165),(.66,.10),(.71,.055),(.8,.02)]
    hi=(.62,.62,sh+.18) if pose=="stand" else (.75,.75,sh+.18)
    ext=max([.45]+[abs(a[0])+.1 for a in arms]); s=S((-.42,-.72,-.02),(max(ext,hi[0]),.72,hi[2]),res)
    lx=lean*np.clip(s.z/sh,0,2)**1.3; th=np.arctan2(s.y*.86,s.x-lx); rho=np.hypot(s.x-lx,s.y*.86); zz=s.z
    R=prof_(zz,[p[0] for p in prof],[p[1] for p in prof]); belt=.98 if pose=="stand" else .22
    n1=noise3(np.cos(th)*2.2,np.sin(th)*2.2,zz*1.6,seed); low=np.clip((belt-zz)/belt,0,1); upz=np.clip((zz-belt)/(sh-belt),0,1)
    pl=tri(9*th+2.2*n1+seed); R=R*(1+.17*low**.7*pl+.06*low*tri(17*th+3*n1))+.010*tri(26*zz+6*np.sin(th+seed)+4*n1)*(1-low)*np.clip(1.15-upz,0,1)+step*.10*low*np.cos(th)
    if pose=="stand": R=R-.018*np.exp(-((zz-belt)/.022)**2)
    s.add((rho-R)*.62,0)
    if pose=="stand": s.d+=.012*np.exp(-((np.abs(s.y)-.02-.10*np.clip((zz-1.22)/.3,0,1))/.007)**2)*((zz>1.02)&(s.x>lx+.03)&(zz<1.5))   # wrapped collar
    if pose=="stand": s.limit(-(zz-z0-.02*np.cos(5*th+seed)))
    else:   # cross-legged
        for q in(-1,1): s.add(s.cone(V(.02,q*.12,.13),V(.36,q*.42,.15),.135*girth**.5,.105),.07); s.add(s.cone(V(.36,q*.42,.14),V(.44,-q*.02,.075),.10,.075),.05)
        s.d+=.011*tri(20*noise3(s.x*2,s.y*2,s.z*2.2,seed+3))*np.clip((.34-zz)/.2,0,1); s.limit(-zz)
    hands=[]
    for q,h in zip((-1,1),arms):
        a=V(lean,q*.165,sh-.05); h=np.array(h,float); m=(a+h)/2; L=np.linalg.norm(h-a); dn=V(-.35,q*.65,-.75); dn-=((h-a)@dn)/L**2*(h-a); dn/=np.linalg.norm(dn)+1e-9; e=m+dn*np.sqrt(max(.0008,.30**2-(L/2)**2)); w=h-(h-e)/np.linalg.norm(h-e)*.06
        s.add(s.cone(a,e,.078,.066),.045); s.add(s.cone(e,w,.066,.088),.03); hands.append((h,h-e,q))
        ax=(s.x-w[0])*(h-e)[0]+(s.y-w[1])*(h-e)[1]+(s.z-w[2])*(h-e)[2]
        near=np.exp(-((s.x-e[0])**2+(s.y-e[1])**2+(s.z-e[2])**2)/.03); s.d+=.010*near*tri(55*np.sqrt((s.x-a[0])**2+(s.y-a[1])**2+(s.z-a[2])**2)+3*n1)
    out["robe"]=s.mesh()
    for i,(h,d,q) in enumerate(hands): out[f"skin_h{i}"]=hand(h,d,curl,side=q)
    if pose=="stand":
        b=S((-.3,-.3,belt-.06),(.3,.3,belt+.06),.006); th=np.arctan2(b.y*.86,b.x); lx=lean*np.clip(b.z/sh,0,2)**1.3; rho=np.hypot(b.x-lx,b.y*.86); b.add(np.maximum(np.abs(rho-.165*girth)-.016-.003*tri(b.z*260+4*th),np.abs(b.z-belt)-.036),0); out["belt"]=b.mesh()
        f=S((-.2,-.25,0),(.42,.25,.14),.006)
        for q in(-1,1): x=.03+q*step*.16; f.add(f.cone(V(x-.03,q*.09,.05),V(x+.14,q*.10,.028),.045,.03),0)
        f.limit(-f.z); out["dark_f"]=f.mesh()
    if cloak:
        c=S((-.60,-.52,.05),(.30,.52,sh+.08),res); lx=lean*np.clip(c.z/sh,0,2)**1.3; th=np.arctan2(c.y,-(c.x-lx)); rho=np.hypot((c.x-lx)*.95,c.y*.88); n=noise3(np.cos(th)*2,np.sin(th)*2,c.z*1.3,seed+7); l=np.clip((sh-c.z)/sh,0,1)
        R=prof_(c.z,[0,.4,1.0,1.3,sh,sh+.05],[.40,.36,.275,.245,.185,.10])*(1+(.02+.11*l)*tri(8*th+2.4*n)+.03*l*tri(15*th+n))
        d=np.abs(rho-R)-.011; op=1.75-.35*l+.12*n; c.add(np.maximum.reduce([d*.6,(np.abs(th)-op)*.2,-(c.z-.12-.03*np.sin(4*th))]),0); out["cloak"]=c.mesh()
    H=head(**hk)
    for k,(v,f) in H.items(): out["h_"+k]=(rotz(roty(v*1.13,pitch),yaw)+V(lean*1.12+.01,0,hz),f)
    return out
# ------------------------------------------------------------------ camel
def camel(phase=None,res=.018,load=False,saddle=True,seed=0):
    out={}; s=S((-1.25,-.55,-.02),(2.15,.55,2.55),res); w=phase is not None
    s.add(s.ell(V(0,0,1.42),V(.80,.33,.38)),0); s.add(s.ell(V(.52,0,1.40),V(.36,.29,.42)),.12); s.add(s.ell(V(-.62,0,1.45),V(.34,.27,.35)),.12); s.add(s.cone(V(-.05,0,1.66),V(-.10,0,2.04),.25,.10),.16)
    nk=[(.74,1.46,.21),(1.02,1.24,.155),(1.28,1.30,.125),(1.45,1.60,.105),(1.50,1.96,.098)]
    for a,b in zip(nk,nk[1:]): s.add(s.cone(V(a[0],0,a[1]),V(b[0],0,b[1]),a[2],b[2]),.09)
    s.add(s.ell(V(1.53,0,2.07),V(.15,.098,.115)),.05); s.add(s.cone(V(1.60,0,2.07),V(1.86,0,1.985),.082,.060),.05); s.add(s.ell(V(1.90,0,1.955),V(.055,.055,.052)),.03); s.add(s.cone(V(1.62,0,2.0),V(1.84,0,1.915),.05,.036),.03)
    for q in(-1,1): s.add(s.cone(V(1.44,q*.075,2.14),V(1.40,q*.115,2.23),.030,.012),.02); s.add(s.ell(V(1.62,q*.075,2.12),V(.035,.022,.022)),.015); s.cut(s.ell(V(1.945,q*.028,1.975),V(.014,.009,.012)),.006)
    s.cut(s.cone(V(1.74,-.09,1.955),V(1.74,.09,1.955),.006,.006),.004)
    for x,q,o in((.56,-1,0),(.56,1,np.pi),(-.62,-1,.35),(-.62,1,np.pi+.35)):
        sw=np.sin(phase+o) if w else .05*q; lf=max(0,np.cos(phase+o))*.13 if w else 0; fr=x>0; y=q*.165
        k=V(x+sw*.17+(.04 if fr else -.02),y,.74+lf*.4); an=V(x+sw*.36+(-.02 if fr else .02)-lf*.5,y,.14+lf); h=V(x,y,1.28)
        if not fr: hk=V(x-.10+sw*.22,y,.72+lf*.4); s.add(s.cone(h,V(x+.10+sw*.10,y,1.02),.20,.125),.08); s.add(s.cone(V(x+.10+sw*.10,y,1.02),hk,.12,.066),.05); s.add(s.cone(hk,an,.064,.046),.03)
        else: s.add(s.cone(h,k,.165,.076),.08); s.add(s.ell(k,V(.08,.07,.085)),.03); s.add(s.cone(k,an,.060,.045),.03)
        s.add(s.cone(an,an+V(.02,0,-.07),.052,.055),.03); s.add(s.ell(an+V(.055,0,-.105),V(.125,.088,.05)),.03)
    s.add(s.cone(V(-.92,0,1.52),V(-1.04,0,1.12),.035,.022),.05); s.add(s.cone(V(-1.04,0,1.12),V(-1.03,0,.92),.03,.045),.02)
    n=noise3(s.x*9,s.y*9,s.z*9,seed); s.d+=.007*tri(6*n)*((s.z>1.0)&(s.x<1.35)); body=s.d.copy(); s.limit(-s.z); out["camel"]=s.mesh()
    if saddle or load:
        s.d=np.maximum.reduce([np.abs(body-.035)-.022,np.abs(s.x+.04)-.50+.02*np.sin(s.z*20),-(s.z-1.12-.02*tri(s.x*60))]); s.d=s.d+.006*tri(s.z*42); out["cloth"]=s.mesh()
    if load:
        l=S((-.75,-.85,.95),(.65,.85,2.75),.018)
        for x,y,z,a,b,c in((-.30,-.52,1.55,.30,.20,.34),(.24,-.50,1.52,.27,.20,.30),(-.30,.52,1.55,.30,.20,.34),(.24,.50,1.52,.27,.20,.30),(-.05,0,2.20,.42,.30,.22)): l.add(l.ell(V(x,y,z),V(a,b,c)),.015)
        n=noise3(l.x*4,l.y*4,l.z*4,3); l.d+=.013*tri(9*n)
        for x in(-.30,.24,-.12,.06): l.d=np.where((np.abs(l.x-x)<.02),l.d+.028,l.d)
        out["sack"]=l.mesh()
    return out
def lathe(prof,n=48):
    v=[];f=[]; m=len(prof)
    for r,z in prof:
        for k in range(n): a=2*np.pi*k/n; v.append((r*np.cos(a),r*np.sin(a),z))
    for i in range(m-1):
        for k in range(n): f.append((i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k))
    return np.array(v),f
JAR=[(0,0),(.10,0),(.12,.02),(.20,.18),(.245,.34),(.23,.46),(.15,.57),(.105,.62),(.10,.68),(.135,.71),(.13,.73),(.095,.71),(.08,.6),(.0,.55)]
def sack(seed=0):
    s=S((-.42,-.42,-.02),(.42,.42,.80),.012); th=np.arctan2(s.y,s.x); n=noise3(s.x*4,s.y*4,s.z*4,seed); R=prof_(s.z,[0,.12,.30,.48,.58,.62,.72,.76],[.24,.32,.31,.20,.085,.075,.15,.13])*(1+.07*n+(.05+.12*np.clip((s.z-.4)/.2,0,1))*tri(9*th+3*n)); s.add((np.hypot(s.x,s.y)-R)*.55,0); s.limit(-s.z); s.limit(s.z-.74-.02*np.sin(5*th)); return s.mesh()
def cushion(L=1.8,Wd=.9,H=.26,seed=0):
    s=S((-L/2-.08,-Wd/2-.08,-.02),(L/2+.08,Wd/2+.08,H+.1),.015); q=((np.abs(s.x)/(L/2))**5+(np.abs(s.y)/(Wd/2))**5+(np.abs(s.z-H/2)/(H/2))**2.6)**.25-1; n=noise3(s.x*3,s.y*3,s.z*3,seed); s.d=(q*.12+.008*tri(8*n)+.01*np.exp(-((np.abs((s.x*2.2)%1-.5)-.0)/.06)**2)).astype(np.float32); s.limit(-s.z); return s.mesh()

def palm(h=6,seed=0,n=15):
    r=np.random.default_rng(seed); v=[];f=[]
    pts=[(.05*h*(t**2)*np.cos(seed),.05*h*(t**2)*np.sin(seed),h*t) for t in np.linspace(0,1,34)]
    for i,p in enumerate(pts):
        R=(.20-.07*i/33)*(1+.12*(i%2))
        for k in range(10): a=k*.6283; v.append((p[0]+R*np.cos(a),p[1]+R*np.sin(a),p[2]))
    for i in range(33):
        for k in range(10): f.append((i*10+k,i*10+(k+1)%10,(i+1)*10+(k+1)%10,(i+1)*10+k))
    top=np.array(pts[-1])
    for j in range(n):
        az=j*2.4+r.uniform(-.2,.2); el=r.uniform(.05,1.15); L=h*r.uniform(.36,.46); d=np.array([np.cos(az),np.sin(az),0]); sd=np.array([-np.sin(az),np.cos(az),0]); q=[]
        for t in np.linspace(0,1,24): q.append(top+d*L*t*np.cos(el*(1-t*.5))+np.array([0,0,L*(np.sin(el)*t-.85*t**2.2)]))
        for i in range(2,23):
            t=i/23; w=L*.23*np.sin(np.pi*t**.7)+.05; T=(q[i+1]-q[i-1]); T/=np.linalg.norm(T)
            for sg in(-1,1): b=len(v); e=q[i]+T*w*.7+sd*sg*w*.75+np.array([0,0,-w*.35]); v+=[q[i]-T*.035,q[i]+T*.05,e]; f.append((b,b+1,b+2))
    return np.array([tuple(a) for a in v]),f
def banner(L=1.9,Hh=1.1,seed=0,n=60):
    """cloth streaming along -x from pole at origin"""
    u,w=np.meshgrid(np.linspace(0,1,n),np.linspace(0,1,24),indexing="ij"); y=.30*u**.8*np.sin(7.5*u+1.6*w+seed)+.10*u*np.sin(15*u-3*w); z=-w*Hh*(1-.12*u)-.28*u**1.6+.07*u*np.sin(9*u+seed); x=-L*u*(.93+.05*np.sin(5*w))
    v=np.stack([x,y,z],-1).reshape(-1,3); i=np.arange((n-1)*24).reshape(n-1,24)[:,:-1].ravel(); return v,np.stack([i,i+24,i+25,i+1],1)
