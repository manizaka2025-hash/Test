"""Procedural creatures -> work/*.mesh  (no imported models).
Vertex record: rest xyz, part, u, v   part: 0 body 1 fin 2 eye"""
import numpy as np, os, sys
from scipy.interpolate import PchipInterpolator as P
W=os.environ.get('BW_WORK','work'); os.makedirs(W,exist_ok=True)

def save(name,V,F):
    V=np.asarray(V,np.float32);F=np.asarray(F,np.int64).copy()
    # consistent outward winding, per closed part and side
    pt=V[F[:,0],3];sd=np.sign(V[F].mean(1)[:,1])
    for m in [pt==0]+[(pt==2)&(sd==s) for s in(1,-1)]:
        G=F[m];q=V[:,:3]-V[G,:3].mean((0,1))
        if np.einsum('ij,ij->',q[G[:,0]],np.cross(q[G[:,1]],q[G[:,2]]))<0:F[m]=G[:,::-1]
    F=F.astype(np.uint32)
    with open(f'{W}/{name}.mesh','wb') as f:
        np.array([len(V),len(F)],np.int32).tofile(f);V.tofile(f);F.tofile(f)
    print(name,len(V),'verts',len(F),'tris')
def grid(n,m,wrap=False,off=0):
    F=[]
    mm=m if wrap else m-1
    i,j=np.meshgrid(np.arange(n-1),np.arange(mm),indexing='ij');i=i.ravel();j=j.ravel();k=(j+1)%m
    a,b,c,d=i*m+j,(i+1)*m+j,(i+1)*m+k,i*m+k
    return np.concatenate([np.stack([a,b,c],1),np.stack([a,c,d],1)])+off

FISH=dict(
 sardine=dict(
  top=[(0,.004),(.015,.016),(.05,.030),(.10,.045),(.2,.066),(.36,.080),(.55,.070),(.72,.043),(.82,.027),(.87,.027)],
  bot=[(0,.006),(.015,.017),(.05,.034),(.10,.053),(.2,.078),(.36,.094),(.55,.080),(.72,.047),(.82,.028),(.87,.027)],
  wid=[(0,.005),(.015,.013),(.05,.026),(.10,.036),(.2,.047),(.36,.052),(.55,.043),(.72,.024),(.82,.011),(.87,.004)],
  eye=(.082,.010,.0195), oper=.225, mouth=.062),
 tuna=dict(
  top=[(0,.004),(.02,.018),(.08,.048),(.18,.088),(.34,.122),(.5,.112),(.68,.066),(.8,.026),(.88,.011),(.91,.012)],
  bot=[(0,.006),(.02,.020),(.08,.052),(.18,.095),(.34,.128),(.5,.116),(.68,.066),(.8,.026),(.88,.011),(.91,.012)],
  wid=[(0,.005),(.02,.015),(.08,.040),(.18,.070),(.34,.090),(.5,.082),(.68,.048),(.8,.022),(.88,.014),(.91,.006)],
  eye=(.082,.008,.0125), oper=.235, mouth=.085))

def fin(V,F,base0,base1,tip0,tip1,nr=10,nt=8,curve=0.,notch=0.,sweep=0.):
    """ruled fin: rays from base line (0->1) to tip line; notch shortens middle rays"""
    b0,b1,t0,t1=[np.array(a,float) for a in(base0,base1,tip0,tip1)]
    off=len(V)
    for i in range(nr):
        a=i/(nr-1);b=b0+(b1-b0)*a;t=t0+(t1-t0)*a
        L=(1-notch*np.sin(np.pi*a))*(.78+.22*np.sin(np.pi*(.08+.84*a))**.7 if nr>4 else 1)*(1-.10*np.sin(np.pi*a))
        for j in range(nt):
            s=j/(nt-1);p=b+(t-b)*s*L;p=p+np.array([sweep,0,0])*s*s+np.array([0,curve,0])*s*s
            V.append([*p,1,a,s*L])
    F.extend(grid(nr,nt,off=off).tolist())

def fish(kind,n,m,fr):
    c=FISH[kind];T,B,Wd=[P(*zip(*c[k])) for k in('top','bot','wid')]
    end=c['top'][-1][0]
    u=end*(np.linspace(0,1,n)**1.35);ph=np.linspace(0,2*np.pi,m,endpoint=False)
    V=[]
    for x in u:
        t,b,w=T(x),B(x),Wd(x)
        for p in ph:
            s,co=np.sin(p),np.cos(p)
            z=(t if s>0 else b)*np.sign(s)*abs(s)**.95; y=w*np.sign(co)*abs(co)**.85
            v=s
            # gill cover ledge, curved like a real operculum
            xo=c['oper']-.035*(v+.15)**2
            k=1+.055*np.exp(-np.clip(xo-x,0,1)/.05)*(x<xo)*(1-abs(v)**4)*(x>.04)-.03*np.exp(-((x-xo-.004)/.005)**2)
            # mouth crease + jaw
            if x<c['mouth']:
                zm=-.30-.35*x/c['mouth'];k*=1-.09*np.exp(-((v-zm)/.10)**2)*(1-(x/c['mouth'])**4)
            # orbit bulge
            ex,ez,er=c['eye'];d=np.hypot(x-ex,z-ez)/er
            y*=1+.05*np.exp(-(d/1.3)**2)
            V.append([x,y*k,z*(1+(k-1)*.4),0,x,v])
    F=grid(n,m,True).tolist()
    # eyes: shallow domes
    ex,ez,er=c['eye'];ne=max(6,m//4)
    i=np.argmin(abs(u-ex));t=T(ex);w=float(Wd(ex))
    y0=w*(1-min(1,(ez/t))**2)**.45
    for sg in(1,-1):
        off=len(V)
        for a in np.linspace(0,1,ne):
            for q in np.linspace(0,2*np.pi,2*ne,endpoint=False):
                r=er*np.sin(a*np.pi/2)
                x_=ex+r*np.cos(q);z_=ez+r*np.sin(q)
                h_=float(T(x_)) if z_>0 else float(B(x_));q_=min(abs(z_)/h_,1)**(1/.95)
                sf=float(Wd(x_))*np.sqrt(max(0,1-q_*q_))**.85*(1+.05*np.exp(-(r/er/1.3)**2))
                yy=sf*1.055+er*(.24*np.cos(a*np.pi/2)-.05)
                V.append([x_,sg*yy,z_,2,a,q])
        F+=grid(ne,2*ne,True,off).tolist()
    t,b=T,B
    if kind=='sardine':
        fin(V,F,(.40,0,t(.40)*.96),(.53,0,t(.53)*.96),(.475,0,.165),(.565,0,.092),fr,6)
        fin(V,F,(.70,0,-b(.70)*.95),(.80,0,-b(.80)*.95),(.735,0,-.070),(.825,0,-.040),fr,4)
        for s in(1,-1):
            fin(V,F,(.235,s*.034,-.060),(.250,s*.028,-.076),(.375,s*.062,-.088),(.325,s*.052,-.112),fr,6,curve=s*.012)
            fin(V,F,(.50,s*.014,-.082),(.53,s*.010,-.081),(.570,s*.026,-.100),(.555,s*.016,-.108),fr,4)
            fin(V,F,(.845,0,s*.026),(.872,0,0),(1.0,0,s*.125),(.925,0,s*.014),fr*2,8)
    else:
        fin(V,F,(.33,0,t(.33)*.95),(.47,0,t(.47)*.95),(.42,0,.215),(.50,0,.128),fr,6)
        fin(V,F,(.53,0,t(.53)*.93),(.60,0,t(.60)*.93),(.68,0,.235),(.625,0,.115),fr,8,sweep=.03)
        fin(V,F,(.58,0,-b(.58)*.93),(.65,0,-b(.65)*.93),(.73,0,-.225),(.67,0,-.10),fr,8,sweep=.03)
        for x in np.linspace(.67,.86,8):
            for s,fn in((1,t),(-1,b)): fin(V,F,(x,0,s*fn(x)*.9),(x+.012,0,s*fn(x+.012)*.9),(x+.024,0,s*(fn(x)+.018)),(x+.026,0,s*(fn(x)+.004)),3,3)
        for s in(1,-1):
            fin(V,F,(.255,s*.076,-.012),(.275,s*.072,-.034),(.47,s*.125,-.048),(.43,s*.110,-.056),fr,8,curve=s*.015)
            fin(V,F,(.27,s*.022,-.112),(.30,s*.020,-.114),(.37,s*.035,-.165),(.34,s*.025,-.15),fr,4)
            fin(V,F,(.885,0,s*.010),(.915,0,0),(1.0,0,s*.170),(.945,0,s*.012),fr*2,10,sweep=.012)
    return V,F

# ------------------------------------------------------------------ humpback, implicit surface -> marching cubes
def whale(h):
    from skimage.measure import marching_cubes
    prof=np.array([ # x, half width, up, down, centre z
     (0,.10,.05,.10,.10),(.12,.50,.17,.34,.09),(.5,.88,.32,.62,.06),(1.2,1.10,.50,.88,.03),(2.2,1.22,.74,1.12,0),(3.2,1.34,1.00,1.34,0),
     (4.4,1.48,1.24,1.50,0),(5.6,1.46,1.32,1.46,0),(7.0,1.24,1.20,1.20,.03),(8.4,.90,.98,.86,.08),(9.8,.54,.70,.54,.12),(11.0,.29,.45,.35,.14),(12.0,.17,.25,.21,.14),(12.7,.07,.08,.08,.14)])
    X=np.arange(-.15,13.6,h);Y=np.arange(-.03,5.6,h);Z=np.arange(-2.2,1.9,h)
    I=[P(prof[:,0],prof[:,i],extrapolate=False) for i in range(1,5)]
    xs=np.clip(X,0,12.7);w,u,d,c=[i(xs).astype(np.float32)[:,None,None] for i in I]
    x=X.astype(np.float32)[:,None,None];y=Y.astype(np.float32)[None,:,None];z=Z.astype(np.float32)[None,None,:]
    zz=z-c;hh=np.where(zz>0,u,d)
    # mouth: rostrum narrower than the lower jaw, crease dipping to the corner under the eye
    zm=.16+.10*np.sin(np.clip(x/3.1,0,1)*np.pi)-.62*np.clip((x-1.9)/1.25,0,1)**2
    jaw=1/(1+np.exp((zz-zm)/.028)); mk=np.clip((3.2-x)/.5,0,1)*np.clip(x/.15,0,1)
    ww=w*(1+mk*(.055*jaw-.075*(1-jaw)*np.exp(-np.clip(zz-zm,0,9)/.5)-.055*np.exp(-((zz-zm)/.035)**2)))
    q=((np.abs(y)/ww)**2.25+(np.abs(zz)/hh)**2.25)**(1/2.25)
    D=(q-1)*np.minimum(ww,hh)*.92+np.maximum(0,-x)+np.maximum(0,x-12.7)
    def smin(a,b,k):
        e=np.clip(.5+.5*(b-a)/k,0,1);return b*(1-e)+a*e-k*e*(1-e)
    # dorsal hump/fin
    xs_=8.35+.55*np.clip((z-1.0)/.55,0,1)
    df=np.sqrt(((x-xs_)/(.62*np.clip(1.62-z,.05,1)**.7))**2+(y/.085)**2)-1
    D=smin(D,np.maximum(np.maximum(df*.085,z-1.52),.55-z),.12)
    # flipper: span axis out/back/down, scalloped leading edge
    root=np.array([3.75,1.12,-.62]);ax=np.array([.42,.87,-.26]);ax/=np.linalg.norm(ax)
    ch=np.array([1,0,0])-ax[0]*ax;ch/=np.linalg.norm(ch);th=np.cross(ax,ch)
    rx,ry,rz=x-root[0],y-root[1],z-root[2]
    s=rx*ax[0]+ry*ax[1]+rz*ax[2];cc=rx*ch[0]+ry*ch[1]+rz*ch[2];tt=rx*th[0]+ry*th[1]+rz*th[2]
    S=4.0;sn=np.clip(s/S,0,1)
    cw=(.31+.08*np.sin(sn*np.pi))*np.sqrt(np.clip(1-sn**3.2,0,1))+.01
    knob=.050*np.abs(np.sin(sn*np.pi*5.2+.4))**1.5*(sn>.12)*(1-sn*.4)
    cen=.16*np.sin(sn*2.6)+.18*sn**2
    cn=cc-cen
    lead=np.where(cn<0,cw*.95+knob,cw)
    foil=np.sqrt((cn/lead)**2+(tt/(.135*(1-.72*sn)*np.sqrt(np.clip(1.02-(cn/lead).clip(-1,1)**2*.4,0,1))))**2)-1
    D=smin(D,foil*.12+np.maximum(0,-s-.25)*.8+np.maximum(0,s-S),.20)
    # flukes: swept foil with notch and serrated trailing edge
    sp=np.clip(y/2.15,0,1)
    le=11.85+1.25*sp**1.15;te=12.72+.42*np.sin(np.clip(sp,0,1)*np.pi*.85)+.18*sp-.16*np.exp(-(y/.09)**2)+.022*np.sin(y*21)*np.sin(y*7.3)
    te=np.maximum(te,le+.02);mid=(le+te)/2;hc=(te-le)/2
    fl=np.sqrt(((x-mid)/hc)**2+((z-.14-.10*sp**2)/(.085*(1-.65*sp)+.008))**2)-1
    D=smin(D,fl*.07+np.maximum(0,y-2.15),.10)
    # tubercles on rostrum, lips, chin
    r=np.random.default_rng(3);tb=[]
    for xx in np.linspace(.3,2.5,9): tb.append((xx,0,.055))
    for row,(f,z0) in enumerate(((.45,0),(.82,0))):
        for xx in np.linspace(.35+.1*row,2.5,9): tb.append((xx+r.uniform(-.05,.05),f,.05))
    for xx,f,rad in tb:
        a=[float(i(xx)) for i in I];yy=a[0]*f*.9;zt=a[3]+a[1]*(1-f**2.25*.8)**(1/2.25)*.985
        ix=slice(*np.searchsorted(X,[xx-.35,xx+.35]));iy=slice(*np.searchsorted(Y,[yy-.35,yy+.35]));iz=slice(*np.searchsorted(Z,[zt-.35,zt+.35]))
        dd=np.sqrt((x[ix]-xx)**2+(y[:,iy]-yy)**2+(z[:,:,iz]-zt)**2)-rad
        D[ix,iy,iz]=smin(D[ix,iy,iz],dd,.06)
    for k in range(16):
        xx=r.uniform(.25,2.4);a=[float(i(xx)) for i in I];zt=float(np.interp(xx,X,zm.ravel() if zm.size==len(X) else zm[:,0,0]))-r.uniform(.12,.3)
        yy=a[0]*1.05*(1-(abs(zt)/a[2])**2.25)**(1/2.25);zt+=a[3]
        dd=np.sqrt((x-xx)**2+(y-yy)**2+(z-zt)**2)-.032 if False else None
        ix=slice(*np.searchsorted(X,[xx-.3,xx+.3]));iy=slice(*np.searchsorted(Y,[yy-.3,yy+.3]));iz=slice(*np.searchsorted(Z,[zt-.3,zt+.3]))
        dd=np.sqrt((x[ix]-xx)**2+(y[:,iy]-yy)**2+(z[:,:,iz]-zt)**2)-.034
        D[ix,iy,iz]=smin(D[ix,iy,iz],dd,.05)
    # brow + eye socket
    e=np.array(EYE);dd=np.sqrt((x-e[0])**2+(y-e[1])**2+(z-e[2])**2)
    D=D-.075*np.exp(-(dd/.26)**2)+.05*np.exp(-(dd/.075)**2)
    # mirror
    D=np.concatenate([D[:,:1:-1][:, :-0 or None],D[:,1:]],1) if False else D
    V,F,_,_=marching_cubes(D.astype(np.float32),0,spacing=(h,h,h))
    V+=np.array([X[0],Y[0],Z[0]])
    V[:,1]=np.where(V[:,1]<.004,np.minimum(V[:,1],0),V[:,1])
    V2=V*[1,-1,1];n=len(V)
    s=(V-root)@ax
    fw=np.clip((s+.05)/.9,0,1);fw=fw*fw*(3-2*fw)
    sv=np.clip(s/S,0,1);cv=(V-root)@ch-(.16*np.sin(sv*2.6)+.18*sv**2);tv=(V-root)@th
    rad=np.sqrt((cv/.56)**2+(tv/.34)**2);k=np.clip((1.5-rad)/.5,0,1);fw=fw*k*k*(3-2*k)
    tv=(V-root)@th
    A=np.concatenate([np.c_[V,np.zeros(n),fw,np.clip(s/S,0,1)],np.c_[V2,np.zeros(n),-fw,np.clip(s/S,0,1)]])
    F=np.concatenate([F[:,::-1],F+n]);
    A=A.tolist();F=F.tolist()
    for sg in(1,-1):
        off=len(A)
        for a in np.linspace(0,np.pi,14):
            for q in np.linspace(0,2*np.pi,20,endpoint=False):
                A.append([e[0]+.062*np.sin(a)*np.cos(q),sg*(e[1]-.012+.060*np.cos(a)),e[2]+.050*np.sin(a)*np.sin(q),2,0,0])
        F+=grid(14,20,True,off).tolist()
    return A,F
EYE=(3.02,1.235,-.20)
if __name__=='__main__':
    which=sys.argv[1]
    if which=='fish':
        for nm,k,a in(('sardine0','sardine',(170,72,18)),('sardine1','sardine',(44,20,7)),('sardine2','sardine',(18,10,3)),('tuna','tuna',(170,72,16))): save(nm,*fish(k,*a))
    else: save('whale',*whale(float(sys.argv[2])))
