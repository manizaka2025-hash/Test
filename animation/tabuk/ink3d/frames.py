"""frames.py NAME OUTDIR [scale] : the five look-dev key frames"""
from stage import *
from bpy_extras.object_utils import world_to_camera_view as w2c
name,O=sys.argv[1],sys.argv[2]; SC=float(sys.argv[3]) if len(sys.argv)>3 else 1.0; rs=np.random.default_rng(5); s=reset(); hq=SC>.75
def proj(p): bpy.context.view_layer.update(); q=w2c(s,s.camera,Vector(p)); return q.x*W*SC,(1-q.y)*H*SC
def yx(): h,w=int(H*SC),int(W*SC); return np.mgrid[0:h,0:w].astype(np.float32)
def shot(**k): render(O+"/"+name,40 if hq else 16,scale=SC,bounces=4); ink(O+"/"+name,O+"/"+name+".png",**k)
def pole(x,y,z,h,L=1.9,Hh=1.1,rz=0,seed=0,red=True):
    p,f=lathe([(.022,0),(.022,h),(.05,h+.02),(.0,h+.22)],10); mesh(p,f,mat("wood",.10),(x,y,z)); v,f=banner(L,Hh,seed); o=mesh(v,f,mat("flag",.3),(x,y,z+h-.05),rz,id=RED if red else None); return o
def rider(x,y,z,rz,seed,ph,load=False,tones=None):
    group(CAM[(int(ph*10)%4,load)],(x,y,z),rz,tones=dict(camel=[.24,.17,.32][seed%3],**(tones or {})))
    if not load: group(SEAT[seed%2],(x+.0*math.cos(rz)-.05*math.cos(rz),y-.05*math.sin(rz),z+2.02),rz,.92,tones=dict(robe=[.55,.12][seed%2]))
def column(f,xs,rz,every=3,sd=0,off=.0):
    for i,x in enumerate(xs):
        y=off+rs.uniform(-.5,.5); k=i%every
        if k==0: rider(x,y,f(x,y),rz,i+sd,(i*.37)%.4,load=(i//every)%2==1)
        else: group(WALK[(i+sd)%3],(x,y,f(x,y)),rz,rs.uniform(.97,1.06),tones=dict(robe=[.5,.2,.62][i%3],cloak=.06))
def cast(cams=True):
    global CAM,SEAT,WALK
    CAM={(k,l):camel(k*1.57,res=.022,load=l) for k in range(4) for l in(False,True)} if cams else {}
    SEAT=[person(.014,"sit",seed=i,arms=((.38,-.10,.42),(.38,.10,.42)),headkw=dict(face=False,res=.006)) for i in range(2)]
    WALK=[person(.014,seed=10+i,cloak=i!=1,step=.9,arms=((.24,-.27,.98),(.05,.30,.92)),lean=.05,headkw=dict(face=False,res=.006)) for i in range(3)]
Q=.008 if hq else .012
if name=="1_march":
    cast(); dn=lambda x,y:2.2*np.sin(x*.045+.6)*np.cos(y*.05+.4)+1.5*np.sin(x*.021-y*.052+1.)+5.5*np.exp(-((y-62-6*np.sin(x*.05))/17)**2)+12*np.exp(-((y-150-14*np.sin(x*.025+1))/34)**2)
    def path_y(x): return 17+5*np.sin(x*.075+.5)
    def base(x,y): return dn(x,y)
    def g(x,y):
        x,y=np.asarray(x,float),np.asarray(y,float); r=.028*(1-np.abs(np.sin(2.6*(y+.9*np.sin(x*.55)+.5*np.sin(x*.23+y*.3)))))*np.clip(1-y/45,0,1); return base(x,y)+r
    v,f=grid(g,-34,34,-9,40,900,800) if hq else grid(g,-34,34,-9,40,400,360); mesh(v,f,mat("sand",.40,noise=.08,nscale=2),id=1); v,f=grid(lambda x,y:base(x,y)-.04*(y<40.2),-170,170,39.8,240,420,260); mesh(v,f,mat("sand",.40,noise=.08,nscale=2),id=1)
    G=lambda x,y:float(base(x,y))
    for i,x in enumerate(np.arange(-15,17,2.75)):
        y=path_y(x)+rs.uniform(-.3,.3); a=math.atan(5*.075*math.cos(x*.075+.5))
        if i%2==0: rider(x,y,G(x,y),a,i,(i*.37)%.4,load=i%4==2)
        else: group(WALK[i%3],(x,y,G(x,y)),a,tones=dict(robe=[.5,.2,.62][i%3]))
    for i,x in enumerate(np.arange(-44,46,3.4)): y=60-6*0+6*np.sin(x*.05); rider(x,y,G(x,y)-.1,.1,i,(i*.3)%.4,load=i%3==0) if i%2 else group(WALK[i%3],(x,y,G(x,y)-.05),.1)
    cx,cy=0.,-5.6; cz=G(cx,cy)+1.05
    hero=person(Q,seed=21,cloak=True,step=.5,arms=((.30,-.30,1.18),(.16,.36,1.0)),headkw=dict(face=False),curl=1.3); hx,hy=-1.75,-1.35; hz=G(hx,hy); group(hero,(hx,hy,hz),.95,tones=dict(robe=.5,cloak=.05))
    R=np.array([hx+.30*math.cos(.95)+.30*math.sin(.95),hy+.30*math.sin(.95)-.30*math.cos(.95)]); pole(R[0],R[1],hz,2.95,1.75,.95,math.pi-.45,2.2)
    h2=person(Q,seed=22,cloak=False,step=.8,arms=((.26,-.27,1.0),(.1,.30,.95)),headkw=dict(face=False)); group(h2,(2.9,1.6,G(2.9,1.6)),1.15,tones=dict(robe=.22))
    cam((cx,cy,cz),(.35,12,G(0,12)+2.6),30); sp=(40,190,24); sun(math.degrees(math.atan2(sp[1],sp[0])),9.5,3.3,.8); world(.16,.36); X,Y=proj((cx+sp[0]*5,cy+sp[1]*5,cz+190*5*math.tan(math.radians(9.5))))
    y,x=yx(); r=np.hypot(x-X,y-Y)/SC; sk=.30+.42*np.exp(-r/520)+.22*np.exp(-r/170); an=np.arctan2(y-Y,x-X); sk=sk+.035*np.sin(an*26+2*np.sin(an*5))*np.exp(-r/900); d=np.clip((128-r)/2,0,1); sk=sk*(1-d)+.985*d
    shot(exposure=1.15,contrast=1.30,fog=(24,120,.70),sky=sk,glow=.22)
elif name=="2_giving":
    fl,f=grid(lambda x,y:.006*np.sin(x*9)*np.sin(y*8),-14,14,-8,9,200,120); mesh(fl,f,mat("floor",.20,noise=.25,nscale=3,bump=.3))
    for i in range(9):
        for j in range(5): mesh(*box(-13.5+i*3+(j%2)*1.5-1.48,-13.5+i*3+(j%2)*1.5+1.48,8.4+rs.uniform(-.03,.03),9,j*.62+.01,j*.62+.61),mat("brick",.20,noise=.2,nscale=4),id=50+(i+j)%2)
    for x,y in((-4.6,4.6),(-1.5,5.0),(1.75,5.0),(5.0,4.6),(-5.6,1.2),(6.0,1.0)):
        p=[(.24*(1+.10*(k%2)),k*.17) for k in range(34)]; v,ff=lathe(p,20); mesh(v,ff,mat("trunk",.12),(x,y,0))
    for q in(4.7,1.1): mesh(*box(-14,14,q-.13,q+.13,4.55,4.8),mat("beam",.09))
    for i in range(16): mesh(*box(-9+i*1.2-.07,-9+i*1.2+.07,-2,8.5,4.8,4.94),mat("beam",.09))
    for x,h,k in((-8,8.5,1),(-3,7.6,2),(4.2,8.8,3),(9,8,4)): v,ff=palm(h,k); mesh(v,ff,mat("palm",.05),(x,13,0))
    c,f=grid(lambda x,y:.02+.012*np.sin(x*3+y*2),-2.9,2.9,-1.7,1.6,60,40); mesh(c,f,mat("rug",.05)); 
    for q in(.18,.30): 
        for a in(box(-2.9+q,2.9-q,-1.7+q,-1.7+q+.04,.03,.045),box(-2.9+q,2.9-q,1.6-q-.04,1.6-q,.03,.045),box(-2.9+q,-2.9+q+.04,-1.7+q,1.6-q,.03,.045),box(2.9-q-.04,2.9-q,-1.7+q,1.6-q,.03,.045)): mesh(*a,mat("trim",.5))
    K=[sack(i) for i in range(3)]; jv,jf=lathe(JAR)
    for i,(x,y,z,q) in enumerate(((-2.0,.7,0,1.15),(-1.25,.95,0,1.3),(-.45,.9,0,1.2),(-1.65,.05,0,1.0),(-.85,.25,0,1.1),(-1.2,.55,.78,.9))): mesh(*K[i%3],mat("sack",.34,noise=.15),(x,y,z+.03),i*1.3,q)
    for i,(x,y,q) in enumerate(((.35,1.0,1.35),(-2.75,.45,1.0),(.10,.35,.95),(2.75,1.2,1.1))): mesh(jv,jf,mat("jar",.14+.06*(i%2)),(x,y,.03),0,q)
    mesh(*box(2.15,2.85,.25,.75,.03,.46),mat("chest",.10)); mesh(*box(2.13,2.87,.23,.77,.46,.54),mat("chest2",.2))
    cv,cf=lathe([(0,0),(.05,0),(.05,.011),(0,.011)],14); me=None
    for i in range(620 if hq else 420):   # coins
        r=1-math.sqrt(1-rs.random()); r=math.sqrt(rs.random())*.72; a=rs.uniform(0,6.28); z=.03+.36*max(0,1-r/.72)**1.1; o=mesh(cv,cf,mat("coin",.95,.6),(1.25+r*math.cos(a),.25+.8*r*math.sin(a),z),(rs.normal(0,.35),rs.normal(0,.35),0),smooth=False,id=100) if me is None else inst(me,(1.25+r*math.cos(a),.25+.8*r*math.sin(a),z),(rs.normal(0,.35),rs.normal(0,.35),0),id=100); me=o.data
    dv,df=lathe([(0,0),(.17,.0),(.27,.05),(.29,.075),(.27,.075),(.17,.025),(0,.02)],40); mesh(dv,df,mat("dish",.30),(-.28,-1.95,.0),0,1.0)
    a=np.linspace(0,np.pi,9); dt,tf=lathe([(.021*math.sin(t)**.8,-.038*math.cos(t)) for t in a],12); me=None
    for i in range(46): r=.17*math.sqrt(rs.random()); q=rs.uniform(0,6.28); o=(mesh(dt,tf,mat("date",.3,.35),(0,0,0),id=RED) if me is None else inst(me,id=RED)); me=o.data; o.location=(-.28+r*math.cos(q),-1.95+r*math.sin(q),.05+.085*max(0,1-(r/.17)**2)*rs.random()**.4); o.rotation_euler=(1.4+rs.normal(0,.3),rs.normal(0,.3),rs.uniform(0,6.28))
    P=[person(.011,seed=30+i,cloak=i%2==0,arms=[((.26,-.12,1.02),(.27,.10,1.02)),((.10,-.27,.92),(.10,.27,.92)),((.36,-.16,1.10),(.34,.16,1.08))][i%3],headkw=dict(face=False),pitch=.22) for i in range(4)]
    for i,(x,y) in enumerate(((-4.0,2.5),(-3.3,3.3),(-2.35,3.1),(3.35,2.7),(4.15,3.2),(2.5,3.5),(5.0,2.5),(-5.0,3.2))): group(P[i%4],(x,y,0),math.atan2(.3-y,0-x)+.9*(1 if x<0 else -1),rs.uniform(.96,1.07),tones=dict(robe=[.45,.16,.6,.3][i%4],cloak=[.05,.10][i%2]))
    lv,lf=lathe([(0,0),(.09,0),(.16,.12),(.13,.30),(.05,.40),(.02,.44),(0,.44)],6); mesh(lv,lf,mat("lamp",.9,emit=5),(-.1,1.9,2.55),smooth=False); mesh(*box(-.108,-.092,1.892,1.908,2.98,4.6),mat("beam",.09))
    area((-.1,1.9,2.45),(0,0,0),.10,620,"POINT"); area((-3.2,-4.4,2.6),(-.3,-1.8,0),.5,70); area((1.4,-1.2,2.6),(1.25,.3,0),.3,55); area((6,-6,7),(0,2,0),2,60); world(.012,.05)
    cam((-.55,-4.15,1.02),(.05,1.2,.56),25); y,x=yx(); sk=.05+.12*np.clip(y/(500*SC),0,1); st=rs.random(sk.shape)>(.9996 if hq else .9990); sk=sk+st*.6
    shot(exposure=1.25,contrast=1.12,sky=sk,glow=.35)
elif name=="3_excuses":
    cast(); Hh,Wd=4.2,13.; wins=(-3.4,0.,3.4)
    cu=bpy.data.curves.new("wall","CURVE"); cu.dimensions="2D"; cu.fill_mode="BOTH"; cu.extrude=.28
    def ring(p): q=cu.splines.new("POLY"); q.points.add(len(p)-1); [setattr(q.points[i],"co",(a,b,0,1)) for i,(a,b) in enumerate(p)]; q.use_cyclic_u=True
    ring([(-Wd/2,0),(Wd/2,0),(Wd/2,Hh),(-Wd/2,Hh)]); arch=lambda c,w,z0,z1:[(c-w,z0)]+[(c-w*math.cos(t),z1+w*1.15*math.sin(t)) for t in np.linspace(0,math.pi,28)]+[(c+w,z0)]
    for c in wins: ring(arch(c,.86,.95,2.45))
    cu.materials.append(mat("wall",.17,noise=.25,nscale=2.5,bump=.35)); o=bpy.data.objects.new("wall",cu); bpy.context.collection.objects.link(o); o.rotation_euler=(math.pi/2,0,0); o.location=(0,4,0); o.pass_index=20
    for c in wins:
        for k,w_ in enumerate((.98,1.10)):
            a=arch(c,w_,.95,2.45); b=arch(c,w_-.08,.95,2.45); v=[(x,3.70-.02*k,z) for x,z in a]+[(x,3.70-.02*k,z) for x,z in b]; n=len(a); mesh(v,[(i,i+1,n+i+1,n+i) for i in range(n-1)],mat("trim",.33),smooth=False)
        mesh(*box(c-1.1,c+1.1,3.45,4.1,.86,.96),mat("sill",.25))
    fl,f=grid(lambda x,y:0*x,-9,9,-7,4.2,3,3); mesh(fl,f,mat("floor2",.13,.55,noise=.3,nscale=2,bump=.15)); mesh(*box(-6.7,-6.5,-7,4,0,Hh),mat("wall",.17,noise=.25,nscale=2.5,bump=.35)); mesh(*box(6.5,6.7,-7,4,0,Hh),mat("wall",.17,noise=.25,nscale=2.5,bump=.35)); mesh(*box(-7,7,-7,4.2,Hh,Hh+.2),mat("ceil",.07))
    for i in range(12): mesh(*box(-6.5+i*1.15,-6.3+i*1.15,-7,3.8,Hh-.22,Hh),mat("beam",.06))
    c,f=grid(lambda x,y:.02+.008*np.sin(x*7),-3.4,3.4,-1.6,1.7,80,30); mesh(c,f,mat("rug",.06)); 
    for q in(.15,.27): [mesh(*a,mat("trim",.33)) for a in(box(-3.4+q,3.4-q,-1.6+q,-1.56+q,.028,.04),box(-3.4+q,3.4-q,1.66-q,1.7-q,.028,.04),box(-3.4+q,-3.36+q,-1.6+q,1.7-q,.028,.04),box(3.36-q,3.4-q,-1.6+q,1.7-q,.028,.04))]
    C=cushion(1.9,1.25,.30); B=cushion(1.0,.62,.34,3)
    for x,rz in((-1.95,.12),(1.95,-.10)): mesh(*C,mat("cush",.09),(x,.35,.03),rz)
    mesh(*B,mat("cush2",.30),(-2.62,.55,.33),1.35); mesh(*B,mat("cush2",.30),(2.68,.55,.33),1.75); mesh(*B,mat("cush3",.14),(-2.70,.55,.60),1.4,.92)
    big=person(Q,"sit",girth=1.42,seed=41,arms=((.50,-.34,.40),(.36,.34,.34)),yaw=-.12,pitch=.02,lean=-.06,curl=.3,headkw=dict(jaw=1.22,lid=.80,scowl=-.6,beard=.9,nose=1.15)); group(big,(-1.75,.15,.31),-.80,1.22,tones=dict(robe=.42,turban=.75))
    thin=person(Q,"sit",girth=.82,seed=42,arms=((.36,-.34,.33),(.48,.34,.46)),yaw=.12,pitch=-.03,lean=-.04,curl=.9,headkw=dict(jaw=.86,lid=.62,scowl=.9,beard=1.35,nose=1.35)); group(thin,(1.75,.15,.31),math.pi+.80,1.18,tones=dict(robe=.20,turban=.6))
    tv,tf=lathe([(0,0),(.32,0),(.34,.04),(.10,.08),(.07,.20),(.12,.26),(.62,.31),(.66,.36),(.62,.36),(.1,.32),(0,.31)],48); mesh(tv,tf,mat("tray",.28,.4),(0,.05,.03)); a=np.linspace(0,np.pi,12); pv,pf=lathe([(.085*math.sin(t),-.08*math.cos(t)) for t in a]+[(.02,.10),(.03,.12)],20)
    for i,(x,y,z) in enumerate(((-.1,0,0),(.09,.08,0),(.08,-.12,0),(-.12,.18,0),(0,.03,.13),(.27,.0,0))): mesh(pv,pf,mat("fruit",[.25,.12,.4][i%3]),(x,.05+y,.44+z),i)
    jv,jf=lathe(JAR); mesh(jv,jf,mat("jar",.16),(-4.6,1.9,0),0,1.7); mesh(jv,jf,mat("jar",.16),(-3.95,2.3,0),0,1.15); mesh(jv,jf,mat("jar",.16),(5.0,2.0,0),0,1.5)
    # outside: the army leaves without them, one red banner
    gz=lambda x,y:-.6+.9*np.sin(x*.05+1)*np.clip((y-20)/30,0,1)+3.2*np.exp(-((y-75-5*np.sin(x*.05))/18)**2); v,f=grid(gz,-120,120,4.6,170,200,200); mesh(v,f,mat("sand",.62),id=1)
    for i,x in enumerate(np.arange(-15,16,1.9)): y=30+1.2*math.sin(x*.2); rider(x,y,float(gz(x,y)),0,i,(i*.3)%.4,load=i%4==2) if i%2==0 else group(WALK[i%3],(x,y,float(gz(x,y))),0)
    x0=.7; group(WALK[0],(x0,26,float(gz(x0,26))),0); pole(x0+.3,26,float(gz(x0,26)),4.2,3.0,1.7,0,1.)
    sun(68,33,5.5,.5); area((0,-6.2,3.4),(0,1,.6),2.4,95); area((-5.5,-3,2.4),(-1.9,.3,.9),1.0,75); area((5.5,-3,2.4),(1.9,.3,.9),1.0,65); world(.5,.8,.35)
    cam((.0,-4.6,1.45),(0,3,1.40),27)
    def post(c,k):  # window shafts, painted
        X,Y=proj((9,26,22)); y,x=k["y"],k["x"]; sh=0
        for wx in wins:
            A=[proj((wx+a,4,z)) for a,z in((-.86,3.2),(.86,3.2),(.86,1.0),(-.86,1.0))]; B=[proj((wx+a-1.35,4-3.1,z-2.15)) for a,z in((-.86,3.2),(.86,3.2),(.86,1.3),(-.86,1.3))]
            from PIL import Image,ImageDraw; from scipy.spatial import ConvexHull; from scipy.ndimage import gaussian_filter as G; pt=np.array(A+B); hu=ConvexHull(pt).vertices; im=Image.new("L",(c.shape[1],c.shape[0])); ImageDraw.Draw(im).polygon([tuple(pt[i]) for i in hu],fill=255); sh=sh+G(np.asarray(im,float)/255,7*SC)
        ins=(k["D"]<9)[...,None]; return c+.085*np.clip(sh,0,1.4)[...,None]*ins*(1-c)
    y,x=yx(); shot(exposure=1.25,contrast=1.12,sky=.93+0*y,fog=(14,60,.95),glow=.25,post=post)
elif name=="4_hijr":
    cast()
    def cliff(P,N,U,L,Hh,seed,nx,nz):
        """vertical strata wall: origin P, along U, bulging along N"""
        a=np.linspace(0,L,nx); b=np.linspace(-1,Hh,nz); A,B=np.meshgrid(a,b,indexing="ij"); st=noise3(A*.05,B*.5,0*A,seed); d=2.4*noise3(A*.10,B*.05,0*A,seed+1)+.95*tri(B*2.1+3*noise3(A*.05,B*.2,0*A,seed+2))+.35*st+.25*noise3(A*.8,B*.5,0*A,seed+3)+B*-.06; top=Hh-3.5+3.5*noise3(A*.10,0*A,0*A,seed+4); B2=np.minimum(B,top); v=np.stack([P[i]+U[i]*A+N[i]*d for i in(0,1)]+[B2],-1).reshape(-1,3); i=np.arange((nx-1)*nz).reshape(nx-1,nz)[:,:-1].ravel(); mesh(v,np.stack([i,i+nz,i+nz+1,i+1],1),mat("rock",.30,noise=.22,nscale=.6,bump=.4))
    def tomb(x,y,rz,w,h,depth=3.2):
        """Nabataean facade facing local -y, x centred"""
        ob=[]; a=lambda *q,m=("tomb",.42):ob.append(mesh(*box(*q),mat(*m,noise=.10,nscale=1.2),(x,y,0),rz,smooth=False,id=70+len(ob)%3)); hw=w/2
        a(-hw,hw,0,depth,0,h*.80); n=5; sw=hw*.88/n
        for k in range(n):
            for q in(-1,1): x0=q*(hw-k*sw); x1=q*(hw-(k+1)*sw); a(min(x0,x1),max(x0,x1),0,depth,h*.80,h*.80+(n-k)*h*.036)
        for z,t,o in((.795,.016,.28),(.755,.022,.16),(.655,.018,.24),(.605,.026,.14)): a(-hw-o,hw+o,-o,depth*.5,h*z,h*(z+t))
        for c in(-.44,-.19,.19,.44): a(w*c-w*.042,w*c+w*.042,-.16,.2,0,h*.585); a(w*c-w*.060,w*c+w*.060,-.24,.2,h*.565,h*.60); a(w*c-w*.055,w*c+w*.055,-.22,.2,0,h*.03)
        a(-w*.115,-w*.075,-.22,.2,0,h*.36); a(w*.075,w*.115,-.22,.2,0,h*.36); a(-w*.13,w*.13,-.26,.2,h*.36,h*.385)
        v=[(-w*.14,-.24,h*.385),(w*.14,-.24,h*.385),(0,-.24,h*.455),(-w*.14,.1,h*.385),(w*.14,.1,h*.385),(0,.1,h*.455)]; mesh(v,[(0,1,2),(0,2,5,3),(1,4,5,2)],mat("tomb",.42,noise=.10,nscale=1.2),(x,y,0),rz,smooth=False); mesh(*box(-w*.075,w*.075,-.03,.02,0,h*.36),mat("void",.004),(x,y,0),rz,smooth=False)
    g=lambda x,y:.10*np.sin(x*.5)*np.cos(y*.4)+.05*np.sin(x*1.7+y); v,f=grid(g,-40,40,-6,90,400,480); mesh(v,f,mat("sand",.40,noise=.12,nscale=.8,bump=.2),id=1)
    hz=(500,520) if hq else (260,240)
    cliff((11.5,-4),(-1,0),(0,1),75,30,3,*hz); cliff((-11.5,-4),(1,0),(0,1),75,27,9,*hz); cliff((-34,62),(0,-1),(1,0),70,24,5,*hz)
    tomb(8.7,15.5,-math.pi/2,8.2,14.5); tomb(8.9,27,-math.pi/2,7.4,12.5); tomb(8.6,38,-math.pi/2,8,15.5); tomb(-1.2,57,0,11,17.5,5); tomb(-9.0,34,math.pi/2,8,13.5); tomb(9,51,0,6.5,10,5)
    for i,y in enumerate(np.arange(9,50,2.35)):
        x=-.4+4.6*math.sin((y-9)*.135); a=math.pi/2-math.atan(.62*math.cos((y-9)*.135))
        rider(x,y,0,a,i,(i*.3)%.4,load=i%4==2) if i%2==1 else group(WALK[i%3],(x+rs.uniform(-.6,.6),y,0),a,tones=dict(robe=[.55,.2,.62][i%3]))
    group(WALK[1],(1.7,7.4,0),1.5,tones=dict(robe=.5)); group(WALK[2],(-2.6,6.6,0),1.62,tones=dict(robe=.16)); o=group(WALK[0],(-.35,8.0,0),1.55); pole(-.1,8.3,0,3.9,2.7,1.3,math.pi*.97,.4)
    cam((-1.9,-3.0,1.9),(1.0,24,6.4),25); sun(203,47,4.6,.5); world(.12,.24); y,x=yx(); X,Y=proj((-10,60,40)); r=np.hypot(x-X,y-Y)/SC; sk=.72+.2*np.exp(-r/500)
    def post(c,k):
        X,Y=proj((-26,30,42)); an=np.arctan2(k["y"]-Y,k["x"]-X); r=np.hypot(k["x"]-X,k["y"]-Y)/SC; ry=np.clip(np.sin(an*31+np.sin(an*9)*2)-.1,0,1)*np.clip((an-.25)*3,0,1)*np.clip((1.25-an)*3,0,1); return c+.10*ry[...,None]*(1-c)*np.clip((k["D"]-6)/25,0,1)[...,None]
    shot(exposure=1.1,contrast=1.28,fog=(22,80,.74,.85),sky=sk,glow=.18,post=post)
elif name=="5_kaab":
    g=lambda x,y:.02*np.sin(x*5+y)*np.sin(y*3); v,f=grid(g,-6,6,-6,34,160,500); mesh(v,f,mat("dirt",.26,.6,noise=.25,nscale=2.5,bump=.4),id=1)
    def bldg(x0,x1,y0,y1,h,k):
        m=mat("mud",.24,noise=.22,nscale=1.6,bump=.5); nx=2; lo,hi=(x0,x1)
        mesh(*box(x0,x1,y0,y1,0,h),m,id=30+k%5); mesh(*box(x0-.10,x1+.10,y0-.10,y1+.10,h,h+.16),m,id=36+k%3)
        for i in range(int((y1-y0)/.62)): q=y0+.35+i*.62; xx=x1 if x1<=0 else x0; v,ff=lathe([(.055,0),(.055,.5),(0,.5)],8); mesh(roty(v,-math.pi/2 if x1>0 else math.pi/2),ff,mat("beam",.07),(xx,q,h-.38))
    for i,(y0,y1,h,x) in enumerate(((-5,1.6,6.6,-1.55),(1.8,7.4,5.2,-1.75),(7.6,13,7.0,-1.5),(13.2,19,5.6,-1.7),(19.2,27,6.6,-1.6))): bldg(-7,x,y0,y1,h,i)
    for i,(y0,y1,h,x) in enumerate(((-5,2.6,5.7,1.6),(2.8,8.6,7.3,1.45),(8.8,14.4,5.4,1.7),(14.6,21,6.9,1.5),(21.2,27,5.6,1.65))): bldg(x,7,y0,y1,h,i+2)
    bldg(-7,7,27.2,31,4.6,1)
    def win(x,y,z,s,red=False,w=.62,h=.95):
        d=-1 if x>0 else 1; mesh(*box(x-.02,x+.02,y-w/2,y+w/2,z,z+h),mat("red" if red else "void",.5 if red else .004,emit=.9 if red else 0),id=RED if red else None,smooth=False)
        for k in range(5): q=y-w/2+w*k/4; mesh(*box(x+d*.03-.02,x+d*.03+.02,q-.018,q+.018,z,z+h),mat("beam",.04),smooth=False)
        for z_ in(z-.05,z+h): mesh(*box(x-.10,x+.10,y-w/2-.08,y+w/2+.08,z_,z_+.07),mat("sill",.3),smooth=False)
    win(-1.75,4.6,2.7,1); win(-1.55,-.2,3.2,1); win(1.45,5.8,3.2,1); win(1.6,.9,2.5,1); win(-1.5,10.2,3.6,1); win(1.7,11.6,2.6,1); win(1.5,17.4,3.4,1)
    for x,y in((-1.75,6.4),(1.45,3.9),(-1.5,12.0)): d=1 if x<0 else -1; mesh(*box(x-.03,x+.03,y-.5,y+.5,0,2.05),mat("door",.05),smooth=False); mesh(*box(x-.1,x+.1,y-.62,y+.62,2.05,2.22),mat("sill",.3),smooth=False)
    # end of the alley: one lit red doorway
    mesh(*box(-.62,.62,27.10,27.16,0,2.5),mat("red",.5,emit=1.3),id=RED,smooth=False); area((0,26.6,1.4),(0,10,0),.8,45); jv,jf=lathe(JAR); mesh(jv,jf,mat("jar",.15),(-1.25,2.6,0),0,.8); mesh(jv,jf,mat("jar",.15),(1.15,7.7,0),0,1.1)
    P=[person(Q,seed=51+i,cloak=True,step=.7,arms=((.18,-.25,.95),(.24,.22,1.0)),headkw=dict(face=False),pitch=.12) for i in range(3)]
    group(P[0],(-.78,5.0,0),1.72,1.03,tones=dict(robe=.4,cloak=.10)); group(P[1],(.72,6.6,0),1.40,1.0,tones=dict(robe=.2,cloak=.16)); group(P[2],(-.35,11.5,0),1.55,1.0,tones=dict(robe=.3,cloak=.08))
    # the man himself stays off-screen: only his shadow enters the lane
    for o in group(person(.012,seed=60,cloak=True,arms=((.16,-.26,.92),(.16,.26,.92)),headkw=dict(face=False),pitch=.35),(.25,-4.0,0),1.57): o.visible_camera=False
    area((.42,-10.,3.2),(0,4,.3),.05,5200,"SPOT"); L=bpy.data.lights[-1]; [setattr(l,"spot_size",math.radians(52)) for l in bpy.data.lights if l.type=="SPOT"]
    sun(163,50,2.6,.5); world(.02,.05); cam((0,-3.1,2.35),(0,9,1.75),24)
    y,x=yx(); X,Y=.565*W*SC,.115*H*SC; r=np.hypot(x-X,y-Y)/SC; sk=.10+.20*np.exp(-r/260); d=np.clip((50-r)/1.5,0,1)*(1-np.clip((47-np.hypot(x-X-24*SC,y-Y+10*SC)/SC)/1.5,0,1)); sk=sk*(1-d)+.97*d; st=(rs.random(sk.shape)>(.9995 if hq else .999)); sk=np.maximum(sk,st*.65)
    shot(exposure=1.15,contrast=1.12,sky=sk,glow=.2,fog=(12,60,.30))
