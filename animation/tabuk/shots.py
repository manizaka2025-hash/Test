"""All shots. Each builder gets t(id)/e(id) = start/end of a voice line relative to the shot, D = duration."""
from lib import *
from fastblit import finish,xfade
from timeline import T0,T1,SC,TOTAL
ROBES=["#c9b18a","#8a5a3a","#6f7f6c","#b89468","#5c4a3e","#d8cdb0","#7a6a50"]; CLK=[None,"#7a2f28","#2f4a58",None,"#3f4a30","#8a6a2c",None]; TUR=["#e6d9bd","#f0e8d4","#c9a878","#d8d0c0","#b8a488"]
def crowd(c,t,n,seed,fx,y,s,speed=0,rim="#ffe0a8",dim=None,amt=0,camels=.4,banners=.12,spears=.35,flip=False,wrap=None,gap=1.0):
    """walking column; fx(i)=home x, y(x)=ground"""
    r=np.random.default_rng(seed); dr=-1 if flip else 1
    for i in range(n):
        q=r.random(8); x=fx(i)+dr*speed*t+q[0]*20*s
        if wrap: x=(x-wrap[0])%(wrap[1]-wrap[0])+wrap[0]
        yy=y(x); m=lambda k:mix(k,dim,amt) if dim else k; rm=mix(rim,dim,amt*.6) if dim else rim
        ph=t*(speed/(17*s) if speed else 0)*1.0+q[1]*6.28; mv=speed>0
        if x<-PX-200 or x>W+PX+200: continue
        if q[2]<camels: camel(c,x,yy,s*.98,ph*.8,m(["#5a3a22","#7a5230","#8f6a42"][int(q[3]*3)]),rm,load=q[4]<.5,rider=m(ROBES[int(q[5]*7)]) if q[4]>.6 else None,flip=flip,moving=mv,cloth=m(["#8c2f28","#2f5a5a","#7a4a1c"][int(q[6]*3)]),dark=m("#2e1c10"))
        else:
            ck=CLK[int(q[4]*7)]; b=q[5]<banners
            person(c,x,yy,s*(.95+.1*q[6]),ph,m(ROBES[int(q[3]*7)]),rm,moving=mv,flip=flip,turban=m(TUR[int(q[7]*5)]),cloak=m(ck) if ck else None,staff=(125 if q[6]<.5 else 100) if (q[5]<banners+spears and not b) else None,banner=m(["#26402e","#e8dcc0","#1f1a18"][int(q[6]*3)]) if b else None,skin=m(SKIN),sway=t*2)
def town(c,y,n,seed,x0,x1,smin,smax,cols,palms=.5,lights=0,pal=("#2f4a26","#7f8f3c")):
    r=np.random.default_rng(seed); w=(x1-x0)/n
    for i in range(n):
        x=x0+w*i+r.uniform(-.1,.1)*w; h=r.uniform(smin,smax); yy=y(x) if callable(y) else y
        if r.random()<palms: palm(c,x+w*r.uniform(0,1),yy+4,h*r.uniform(1.3,2.0),int(r.integers(99)),pal[0],pal[1],mix(cols[1],"#000000",.3),cols[2])
        house(c,x,yy+6,w*r.uniform(.75,1.1),h,*cols,seed=int(r.integers(999)),lights=int(r.random()<lights)+int(r.random()<lights*.5))
def fgdune(col="#1c0f0a",y=1010,seed=8,rim=None): return lambda c:ground(c,dune_f(y,55,420,seed,.5),col,mix(col,"#000000",.5),rim,tex=0)

def s_open(t,e,D):
    r1=ridge_f(640,150,420,3); r2=dune_f(690,60,420,5,.7); r3=dune_f(790,55,520,2,.8); r4=dune_f(930,60,480,7,.7)
    def cam(x):
        k=ease(e("o3")-.6,e("o3")+4.0,x); a=dolly(D,(-160,40,0,0),(150,10,.20,0))(x); return (a[0],a[1]-430*k,a[2]*(1-.3*k),a[3])
    def title(c,x):
        a=e("o3")+1.6; k=ss(a,a+1.6,x); 
        text(c,"TABUK",960,300,190,"caps","#ffe9c2",k,ls=34+26*(1-k)+3*(x-a),blur=(1-k)*14)
        k=ss(a+1.0,a+2.2,x); text(c,"غزوة تبوك",960,425,84,"ar","#e9b768",k,blur=(1-k)*8)
        k=ss(a+1.7,a+2.8,x); text(c,"THE ARMY OF HARDSHIP",960,500,30,"caps","#fff3dc",k*.9,ls=12)
    return Shot([
     L(40,lambda c:sky(c,["#070a1c","#101a3c","#2c3260","#7a4a5e","#d88a56"],[0,.35,.6,.78,.95]),lambda c,x:(stars(c,x,340,1,560),moon(c,1430,60,38,.35))),
     L(16,None,title),
     L(12,lambda c:(ground(c,r1,"#4a3450","#8a4f55","#b87468",tex=.4),fog(c,690,220,"#e8a078",.5)),blur=1.5),
     L(6,lambda c:(ground(c,r2,"#6a3f3e","#4a2a34","#e8a070"),dune_faces(c,r2,"#241226",seed=1,a=.5)),lambda c,x:(crowd(c,x,46,4,lambda i:-900+i*62,lambda q:r2(q)+4,.26,14,"#f0a870","#3a2430",.75,camels=.45),fog(c,740,150,"#d08868",.35,x))),
     L(3.4,lambda c:(ground(c,r3,"#5a3232","#2c1622","#ffb070"),dune_faces(c,r3,"#140816",seed=5,a=.6)),lambda c,x:crowd(c,x,26,9,lambda i:-1500+i*125,lambda q:r3(q)+6,.72,30,"#ffb878","#241420",.62,camels=.5,banners=.2)),
     L(1.9,lambda c:(ground(c,r4,"#2e1820","#120810","#c87850"),dune_faces(c,r4,"#080408",seed=6,a=.6)),lambda c,x:motes(c,x,40,2,"#ffcf98",.35)),
     L(1.0,fgdune("#0a0508",1060,4),blur=7)],cam)

def s_market(t,e,D):
    g=lambda x:760+fbm(x/300,2,2)*8; c1=("#e0ad6c","#a8683c","#ffe6b0"); c2=("#d09656","#7e4a2a","#ffdc9c"); c3=("#b87a44","#5a3220","#ffcc88")
    def street(c):
        ground(c,lambda x:820+fbm(x/200,4,2)*6,"#c98f54","#7a4a2a","#ffe0a0")
        for k in range(26): r=np.random.default_rng(k); c.drawOval(skia.Rect.MakeXYWH(r.uniform(-300,2200),r.uniform(850,1080),r.uniform(20,90),r.uniform(3,8)),P("#6a3c20",.35))
    def left(c):
        house(c,-330,905,560,560,*c3,seed=4,awn="#8c2f28"); house(c,1560,905,640,610,*c3,seed=12,awn="#2f5a5a")
        for i,h in enumerate((70,95,60)): jar(c,300+i*62,912,h)
        for i in range(3): sack(c,1400+i*70,915,72+i*8)
    def trade(c,x):
        camel(c,1190,935,1.5,x*.6,"#7a5230","#ffd898",load=1,moving=False,flip=True,cloth="#2f5a5a")
        camel(c,1500,945,1.55,x*.6+2,"#5a3a22","#ffd898",load=1,moving=False,flip=True)
        k=ss(t("m2")-.2,t("m2")+.4,x)*(1-ss(e("m3"),e("m3")+.5,x)); ar=20+k*(92+22*sin(x*3.1))
        person(c,900,950,2.7,0,"#2f5a5a","#ffe2a8",False,True,"#e8b04a","#7a2f28",arm=ar,bow=k*4*sin(x*4))
        for i,(px,f,rb) in enumerate(((560,0,"#c9b18a"),(440,0,"#8a5a3a"),(690,0,"#d8cdb0"),(330,0,"#6f7f6c"))): person(c,px,944+i%2*12,2.45+.1*(i%3),0,rb,"#ffe2a8",False,False,TUR[i],CLK[i+1],arm=8,bow=3*sin(x*1.2+i)+k*4,veil=i==3)
    return Shot([
     L(40,lambda c:(sky(c,["#5f8fa8","#a8c0b0","#f4d9a0","#f8c878"],[0,.3,.62,.85]),glow(c,1500,430,900,"#fff0c0",.7))),
     L(14,lambda c:(ground(c,ridge_f(600,110,380,6),"#c99c78","#e0b484","#ffe8c0",tex=.4),fog(c,650,200,"#ffe6b8",.7)),blur=1.5),
     L(9,lambda c:(town(c,g,13,3,-380,2300,90,170,c1,.75,pal=("#5a7040","#a8a858")),fog(c,740,170,"#ffe0a8",.55)),lambda c,x:birds(c,x,500,330,9,2,.7,"#5a3a28")),
     L(5,lambda c:(town(c,lambda x:820,8,8,-380,2300,190,310,c2,.6),),lambda c,x:(crowd(c,x,9,21,lambda i:200+i*190,lambda q:836,1.25,16,camels=.15,banners=0,spears=.1,wrap=(-300,2200)),rays(c,1700,-120,1500,"#ffdf9c",.24,x,8,(95,165)))),
     L(3.2,lambda c:(street(c),left(c)),trade),
     L(2,None,lambda c,x:motes(c,x,60,3,"#fff0c8",.6,18,-8)),
     L(1.15,lambda c:(c.drawPath(path([(-400,-240),(760,-240),(700,60),(560,30),(420,75),(280,35),(130,85),(-20,45),(-400,110)]),P("#4a1814")),jar(c,1830,1180,330,"#4a2414","#a86838")),lambda c,x:lamp(c,1650,190,1.5,x,-400,False),blur=6)],
     dolly(D,(-190,10,-.05,.3),(150,-10,.24,-.3)))

def geo(lon,lat): return 960+(lon-37.0)*92,560-(lat-28.2)*104
def s_map(t,e,D):
    red=[(35,29.5),(34.6,28.0),(35.6,27.3),(36.5,26.0),(37.2,25.0),(38.0,24.1),(38.5,23.0),(39.1,21.5),(39.4,19)]; west=[(37.2,19),(36.9,21),(35.5,24),(34,26.6),(33.4,27.9),(32.6,29.8),(33.0,29.3),(34.25,27.75),(34.9,29.45)]
    med=[(24,31.4),(29,31),(31,31.5),(32.3,31.2),(34.2,31.3),(34.9,32.8),(35.5,33.9),(35.9,35.5),(36,37),(30,37),(24,37)]
    pl=dict(M=(39.6,24.47),J=(37.95,26.8),T=(36.57,28.38),B=(35.93,31.95)); road=[geo(*q) for q in (pl["M"],(39.0,25.3),(38.3,26.1),pl["J"],(37.6,27.5),(37.0,27.9),pl["T"])]
    sp=path(road,False,True); pm=skia.PathMeasure(sp,False); Ln=pm.getLength()
    ink=lambda w=3,a=.8:P("#4a2a16",a,Style=skia.Paint.kStroke_Style,StrokeWidth=w)
    def sheet(c):
        r=np.random.default_rng(3); ed=[]
        for k in range(60): ed.append((-330+k*43,-190+r.uniform(-8,8)))
        for k in range(30): ed.append((2250+r.uniform(-8,8),-190+k*49))
        for k in range(60): ed.append((2250-k*43,1270+r.uniform(-8,8)))
        for k in range(30): ed.append((-330+r.uniform(-8,8),1270-k*49))
        p=path(ed); c.drawPath(p,P("#000000",.7,MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,30))); c.drawPath(p,P(Shader=rad(960,500,1500,[C("#ecd3a0"),C("#d6b078"),C("#94653a")],[0,.55,1]))); textured(c,p,2.2)
        for s in (red+west,med):
            q=path([geo(*z) for z in s],True,True); c.drawPath(q,P("#5f8a8a",.55)); textured(c,q,1.5); c.drawPath(q,ink(4)); 
            for k in (1,2): c.save(); c.clipPath(q,skia.ClipOp.kIntersect,True); c.drawPath(q,ink(4+k*16,.12)); c.restore()
        for k in range(150):
            lo,la=r.uniform(38.5,50),r.uniform(20,33); x,y=geo(lo,la)
            if abs(la-24.5)<.8 and lo<41: continue
            c.drawPath(path([(x-14,y),(x,y-5),(x+14,y)],False,True),ink(1.6,.35))
        text(c,"RED SEA",*geo(36.35,23.6),30,"caps","#2c4a4c",.8,ls=8,shadow=0); text(c,"ARABIA",*geo(43.6,26.6),64,"caps","#6a3e1e",.45,ls=34,shadow=0)
    def pop(c):   # stand-up paper mountains
        r=np.random.default_rng(8)
        for lo,la in [(36.2,27.3),(36.9,26.7),(37.4,25.9),(38.3,25.0),(35.6,28.7),(35.75,30.4),(40.4,26.3),(41.5,27.4),(40.9,25.4),(38.9,28.7),(39.9,29.6)]:
            x,y=geo(lo,la); s=r.uniform(34,56); q=path([(x-s,y),(x-s*.45,y-s*.7),(x-s*.2,y-s*.5),(x+s*.15,y-s*1.15),(x+s*.55,y-s*.5),(x+s,y)]); c.drawPath(q,P("#000000",.4,MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,7))); lit(c,q,"#a87848","#f4dcae",-5,2); textured(c,q,1.5); c.drawPath(q,ink(2))
    def mark(c,k,x,when,name,sub=None,green=True,al=1):
        a=ss(when,when+.7,x); X,Y=geo(*pl[k])
        if a<=0: return
        col="#1f4a34" if green else "#7a1c18"; c.save(); c.translate(X,Y); c.scale(a,a)
        house(c,-26,0,52,40,"#e8cfa0","#a87848","#fff0cc",3,door=True); c.drawPath(path([(-14,-39),(0,-62),(14,-39)],True,True),P(col)); c.restore()
        text(c,name,X+44*al,Y-6,34,"caps","#3a1c0c",a,ls=4,align=-1 if al>0 else 1,shadow=0)
        if sub: text(c,sub,X+44*al,Y+24,25,"ital","#5a3018",a,align=-1 if al>0 else 1,shadow=0)
    def dynm(c,x):
        k=ss(t("p1")+.4,t("p1")+5,x); X,Y=geo(36,34.2); R=150+430*k
        c.save(); c.translate(X,Y); c.scale(1.5,.85); c.drawCircle(0,0,R,P(None,Shader=rad(0,0,R,[C("#8c1a16",.75*k),C("#8c1a16",.5*k),C("#8c1a16",0)],[0,.6,1]))); c.restore()
        q=skia.Path(); 
        for j in range(3):
            v=ss(t("p1")+1.5+j*.3,t("p1")+4+j*.3,x); x0,y0=geo(34.6+j*1.6,32.75); x1,y1=geo(35.6+j*.75,31.0-.3*j); xx,yy=x0+(x1-x0)*v,y0+(y1-y0)*v
            c.drawLine(x0,y0,xx,yy,P("#7a1c18",.8*v,Style=skia.Paint.kStroke_Style,StrokeWidth=11)); an=math.atan2(y1-y0,x1-x0)
            c.drawPath(path([(xx+cos(an)*26,yy+sin(an)*26),(xx+cos(an+2.3)*24,yy+sin(an+2.3)*24),(xx+cos(an-2.3)*24,yy+sin(an-2.3)*24)]),P("#7a1c18",v))
        text(c,"BYZANTINE EMPIRE",*geo(37.6,33.25),44,"caps","#fbe6c4",k,ls=10,shadow=.5)
        v=ease(t("p2")+3.2,e("p3")-1.2,x)
        if v>0:
            seg=skia.Path(); pm.getSegment(0,Ln*v,seg,True)
            c.drawPath(seg,P("#fff0c0",.5,Style=skia.Paint.kStroke_Style,StrokeWidth=16,MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,8))); c.drawPath(seg,P("#1f4a34",1,Style=skia.Paint.kStroke_Style,StrokeWidth=7,PathEffect=skia.DashPathEffect.Make([20,11],0)))
            pos,_=pm.getPosTan(Ln*v); glow(c,pos.x(),pos.y(),60,"#ffe090",.8); camel(c,pos.x(),pos.y()+4,.34,x*5,"#3a2212","#8a5a30",flip=True,load=1)
    def cam(x):
        k=ease(t("p1")+3.4,t("p2")+2.5,x); m=ease(t("p2")+3.5,e("p3"),x); cx=-150+k*(690)+m*(-430); cy=-720+k*1220+m*(-560); return cx,cy*.86,.55+.75*k+.22*m,-1.2+k*2-m*.8
    return Shot([
     L(6,lambda c:c.drawPaint(P(Shader=rad(960,540,1700,[C("#3a2214"),C("#0c0604")])))),
     L(4,sheet,dynm),
     L(3.86,pop),
     L(3.82,None,lambda c,x:(mark(c,"M",x,t("p2")+1.6,"MADINAH"),mark(c,"J",x,t("p3")+1.2,"AL-HIJR"),mark(c,"T",x,e("p3")-1.7,"TABUK",None,True,-1),mark(c,"B",x,t("p1")+2.6,"BALQA",None,False))),
     L(2.6,None,lambda c,x:(glow(c,300,980,1100*(1+.05*fbm(x*4,2)),"#ff9a40",.20),motes(c,x,40,6,"#ffdca0",.4,10,-10)))],cam)

def s_harvest(t,e,D):
    g=dune_f(720,25,500,3,.3)
    def cracked(c):
        ground(c,lambda x:800+fbm(x/260,5,3)*10,"#e0b070","#9a6234","#fff0c0"); r=np.random.default_rng(4)
        for i in range(120):
            y=830+400*r.random()**1.4; k=(y-780)/300; x=r.uniform(-380,2300); pts=[(x,y)]
            for j in range(5): x+=r.uniform(20,70)*k+8; pts.append((x,y+r.uniform(-14,14)*k))
            c.drawPath(path(pts,False),P("#5a3018",.55,Style=skia.Paint.kStroke_Style,StrokeWidth=1+3*k))
    def folk(c,x):
        a=ss(t("h2")-1.4,t("h2")+.4,x)
        for i in range(11):
            r=np.random.default_rng(60+i); px=560+i*82+r.uniform(-20,20); st=(1-ease(t("h2")-2.5,t("h2")+1.5+i*.12,x)); xx=px+(i-5)*170*st; mv=0<st<1
            person(c,xx,905+r.uniform(-14,22),1.75+r.uniform(-.1,.1),x*6+i,ROBES[i%7],"#fff0c0",mv,i>5 if not mv else i<5,TUR[i%5],CLK[(i*3)%7],staff=110 if i%4==1 else None,veil=i in(2,8))
    def over(c,x):
        a=t("h3")+1.6; k=ss(a,a+1,x)*(1-ss(D-1.0,D-.2,x))
        text(c,"جيش العسرة",960,330,140,"ar","#4a1a0a",k,blur=(1-k)*10,shadow=0); text(c,"THE ARMY OF HARDSHIP",960,415,38,"caps","#4a1a0a",k,ls=13,shadow=0)
    return Shot([
     L(40,lambda c:(sky(c,["#c98a3c","#f0be68","#fbe2a6","#fff0c8"],[0,.35,.65,.85]),glow(c,1180,190,1000,"#fff6d8",.8)),lambda c,x:(c.drawCircle(1180,190,92+2*sin(x*2),P("#fffbe8")),rays(c,1180,190,1500,"#fff0c0",.16,x,14,(0,360),9))),
     L(14,lambda c:(ground(c,ridge_f(660,110,420,12),"#e0b078","#f4d49a",tex=.3),fog(c,700,200,"#fff0cc",.8)),blur=2),
     L(8,lambda c:([palm(c,-300+i*170+(i%3)*40,775,230+(i*53)%80,i,"#7a8448","#c0b060","#8a6038","#d8a868") for i in range(16)],ground(c,g,"#e8bc7c","#c08a50","#fff2cc"),fog(c,770,130,"#ffe8b8",.6))),
     L(4.4,cracked,lambda c,x:[palm(c,q[0],q[1],q[2],q[3],"#4f6a30","#a8a848","#5a3c24","#c89058",True,sin(x*.9+q[3])*.25) for q in ((150,850,440,3),(420,835,360,7),(1560,845,410,9),(1800,860,480,5),(2080,850,400,11),(-120,850,420,2))]),
     L(3.0,None,folk),
     L(2.2,None,lambda c,x:motes(c,x,60,8,"#fff4d0",.6,26,-14)),
     L(1.25,None,lambda c,x:[palm(c,q[0],q[1],q[2],q[3],"#1c2a14","#4a5a24","#24160c","#6a4424",True,sin(x*.7+q[3])*.2,lean=q[4]) for q in ((-90,1250,1130,21,.12),(2060,1300,1220,24,-.10))],blur=4)],
     dolly(D,(-130,-70,-.05,-.3),(140,40,.2,.3)),over)

def s_giving(t,e,D):
    def wall(c):
        c.drawRect(skia.Rect(-400,360,2320,900),P(Shader=lin(0,360,0,880,[C("#4a3a38"),C("#7a4e34")]))); textured(c,path([(-400,360),(2320,360),(2320,900),(-400,900)]),1.6)
        c.drawLine(-400,360,2320,360,P("#b08a78",Style=skia.Paint.kStroke_Style,StrokeWidth=5))
        for i in range(-3,20): 
            for j in range(4): c.drawLine(-400+0,470+j*110,2320,470+j*110,P("#2c1a14",.25,Style=skia.Paint.kStroke_Style,StrokeWidth=2)); c.drawLine(i*150+(j%2)*75,360+j*110,i*150+(j%2)*75,470+j*110,P("#2c1a14",.2,Style=skia.Paint.kStroke_Style,StrokeWidth=2))
    def pillars(xs,w,col,rim):
        def f(c):
            for x in xs:
                p=path([(x-w*.5,-260),(x+w*.5,-260),(x+w*.6,1330),(x-w*.6,1330)]); lit(c,p,col,rim,-w*.12,0,lin(x-w*.5,0,x+w*.5,0,[C(mix(col,"#000000",.45)),C(col)]))
                for k in range(44): c.drawLine(x-w*.55,-250+k*36,x+w*.55,-238+k*36,P("#140a06",.55,Style=skia.Paint.kStroke_Style,StrokeWidth=w*.05))
        return f
    def roof(c):
        for i in range(34):
            c.save(); c.translate(-380+i*82,-150); c.rotate(70+(i*37)%40); frond(c,330,40,"#2a2a16","#6a5a2a",20,3); c.restore()
        c.drawRect(skia.Rect(-400,-260,2320,-70),P("#1e120a"))
    def cloth(c):
        ground(c,lambda x:838,"#9a6a40","#3a2014",tex=1.4); c.drawPath(path([(420,905),(1500,905),(1690,1050),(230,1050)]),P("#7a2f28")); c.drawPath(path([(450,915),(1470,915),(1640,1038),(280,1038)]),P("#d8b070",1,Style=skia.Paint.kStroke_Style,StrokeWidth=5)); textured(c,path([(420,905),(1500,905),(1690,1050),(230,1050)]),1.6)
    items=[("g1",2.0,"sack",560,960,130),("g1",2.5,"jar",660,950,120),("g1",3.0,"sack",470,985,115),("g1",3.6,"box",740,975,90),("g2",.8,"sack",850,950,140),("g2",1.1,"jar",930,940,140),("g2",1.4,"sack",1010,955,130),("g2",1.7,"box",1090,985,100),("g2",2.0,"jar",780,1000,95),("g2",2.3,"sack",900,1000,105)]
    def goods(c,x):
        for ln,o,k,px,py,h in sorted(items,key=lambda q:q[4]):
            a=x-t(ln)-o
            if a<0: continue
            v=cl(a/.45); y=py-(1-v*v)*0-(260*(1-v)**1.0 if v<1 else 0)-abs(sin(cl((a-.45)/.3)*pi))*9; al=cl(a/.2)
            c.drawOval(skia.Rect(px-h*.45,py-8,px+h*.45,py+10),P("#1a0806",.5*v)); c.saveLayerAlpha(None,int(255*al))
            if k=="sack": sack(c,px,y,h)
            elif k=="jar": jar(c,px,y,h)
            else: lit(c,path([(px-h*.6,y),(px-h*.6,y-h*.6),(px-h*.45,y-h*.78),(px+h*.45,y-h*.78),(px+h*.6,y-h*.6),(px+h*.6,y)]),"#5a3820","#e0a860",-3,3); c.drawRect(skia.Rect(px-h*.6,y-h*.55,px+h*.6,y-h*.48),P("#c89848"))
            c.restore()
        r=np.random.default_rng(7); s0=t("g4")+.5    # Uthman's thousand dinars
        for i in range(330):
            st=s0+r.uniform(0,2.6); rr=math.sqrt(r.random()); an=r.uniform(0,6.28); lx=1290+cos(an)*rr*150; hh=(1-rr)*95*cl((st-s0)/2.0+.1); ly=985+sin(an)*rr*22-hh; a=x-st; jx=r.uniform(-40,40); w=r.uniform(6,9); kk=r.random()
            if a<0: continue
            f=cl(a/.55); X=1290+jx*(1-f)+(lx-1290)*f; Y=ly-(1-f*f)*620; q=abs(cos(a*17+i)) if f<1 else .42
            c.drawOval(skia.Rect(X-w,Y-w*q,X+w,Y+w*q),P(["#f0b030","#ffd868","#c88418"][i%3])); 
            if f>=1 and sin(x*3+i*2.3)>.97: glow(c,X,Y,24,"#fff0b0",.9)
        k=ss(s0,s0+1.5,x); glow(c,1290,940,420,"#ffb840",.28*k)
        a=t("g5")+2.0; k=ss(a,a+.9,x)            # Abu Aqil's dates
        if k>0:
            glow(c,640,1032,330,"#ffe2a0",.5*k); c.saveLayerAlpha(None,int(255*k)); y=1052-(1-k)*30
            c.drawPath(path([(585,y-26),(695,y-26),(676,y),(604,y)],smooth=False),P("#9a7a48"))
            for i in range(24): rr=np.random.default_rng(i); c.drawOval(skia.Rect.MakeXYWH(590+rr.uniform(0,88),y-42+rr.uniform(0,14)-(1-abs(i%12-6)/6)*10,17,11),P(["#6a2a10","#8a3c14","#a8501c"][i%3]))
            c.restore()
    def givers(c,x):
        for i,(px,f) in enumerate(((60,0),(190,0),(330,0),(1600,1),(1730,1),(1850,1),(-60,0),(1990,1))): person(c,px,900+(i%2)*18,2.3,0,ROBES[(i*2)%7],"#ffb868",False,bool(f),TUR[i%5],CLK[(i+2)%7],arm=10+(35 if i in(2,3) else 0),bow=8+2*sin(x+i),veil=i in(1,5))
    return Shot([
     L(30,lambda c:sky(c,["#0a1030","#1c2a54","#4a4a70"],[0,.5,.9]),lambda c,x:(stars(c,x,240,6,500),moon(c,520,120,30,.4))),
     L(12,lambda c:[palm(c,q,420,h,i,"#141e24","#38484c","#14100e","#4a3c38") for i,(q,h) in enumerate(((120,330),(420,260),(1300,350),(1600,280),(1980,320)))]),
     L(8,wall,lambda c,x:[lamp(c,q,470,.8,x+q,-100) for q in (480,1420)]),
     L(5.5,pillars((-60,330,700,1220,1590,1980),46,"#4a2e1c","#d08a4c")),
     L(4,cloth,givers), L(3.4,None,goods), L(3.0,roof,lambda c,x:lamp(c,960,330,1.35,x,-150)),
     L(2,None,lambda c,x:motes(c,x,50,5,"#ffcf88",.5,8,-9)), L(1.25,pillars((-130,2050),190,"#120a06","#5a3218"),blur=7)],
     dolly(D,(-120,-40,0,0),(60,330,.50,.2)),
     lambda c,x:quote(c,x,t("g3"),e("g3")+.9,["“I left them Allah, and His Messenger.”"],"ABU BAKR  ·  JAMI’ AT-TIRMIDHI 3675",y=640,size=66,dark=.7))

def s_excuses(t,e,D):
    q0=t("e4"); hot=lambda x:ss(q0-.5,q0+1.6,x)
    def outside(c): sky(c,["#e8b058","#fbe0a0","#fff4d4"],[.1,.5,.8]); ground(c,dune_f(560,30,300,4,.6),"#f0c480","#d09a58","#fffbe0"); fog(c,560,160,"#fff4d8",.7)
    def room(c):
        p=skia.Path(); p.addRect(skia.Rect(-400,-260,2320,900)); 
        for cx in (560,960,1360):
            a=skia.Path(); a.addRoundRect(skia.Rect(cx-125,170,cx+125,900),125,125); a2=skia.Path(); a2.addRect(skia.Rect(cx-125,640,cx+125,960)); p=skia.Op(p,skia.Op(a,a2,skia.PathOp.kDifference_PathOp),skia.PathOp.kDifference_PathOp)
            c.drawPath(a,P("#ffd890",1,Style=skia.Paint.kStroke_Style,StrokeWidth=16))
        c.drawPath(p,P(Shader=lin(0,0,0,900,[C("#1c2e34"),C("#2e4244")]))); textured(c,p,1.3)
        for cx in (560,960,1360): c.drawRect(skia.Rect(cx-150,636,cx+150,654),P("#e8b870"))
        for i in range(-6,44): c.drawPath(path([(i*60,700),(i*60+30,680),(i*60+60,700),(i*60+30,720)]),P("#a86c38",.55,Style=skia.Paint.kStroke_Style,StrokeWidth=3))
        ground(c,lambda x:800,"#33393a","#120f12",tex=1)
        for cx in (560,960,1360): c.drawPath(path([(cx-110,805),(cx+110,805),(cx+20,1010),(cx-330,1010)]),P("#ffd890",.20,MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,8)))
    def lounge(c,x):
        for (a,b,h,col) in ((230,640,80,"#6a2a34"),(1130,1640,84,"#2a5058")):
            q=path([(a,935),(a-14,935-h*.6),(a+40,935-h),(b-40,935-h),(b+14,935-h*.6),(b,935)],smooth=True); lit(c,q,col,"#c89a68",-2,4)
            for k in range(5): c.drawLine(a+40+k*(b-a-80)/4,935-h,a+40+k*(b-a-80)/4,935,P("#d8a860",.35,Style=skia.Paint.kStroke_Style,StrokeWidth=3))
        s1=ss(t("e2")-.2,t("e2")+.3,x)*(1-ss(e("e2"),e("e2")+.4,x)); s2=ss(t("e3")-.2,t("e3")+.3,x)*(1-ss(e("e3"),e("e3")+.4,x))
        person(c,430,915,3.5,0,"#7a5a6a","#e8c088",False,False,"#d8b060","#4a2a40",seated=True,arm=20+s1*(75+16*sin(x*5)),bow=-5+s1*4*sin(x*4))
        person(c,1390,915,3.6,0,"#4a6a60","#e8c088",False,True,"#e0d0b0","#2a3a44",seated=True,arm=22+s2*(60+14*sin(x*4.4)),bow=-6+s2*4*sin(x*4))
        c.drawOval(skia.Rect(780,930,1060,970),P("#8a5a2c")); c.drawOval(skia.Rect(790,928,1050,960),P("#b8803c"))
        for i in range(22): r=np.random.default_rng(i); c.drawCircle(920+r.normal(0,45),930-abs(r.normal(0,16)),13,P(["#6a2438","#8a3048","#7a8a34","#b8621c"][i%4]))
    def fan(c,x):
        c.save(); c.translate(1660,1090); c.rotate(-108+10*sin(x*2.1)); frond(c,640,60,"#0e1a16","#26382c",26,6); c.restore(); jar(c,190,1190,380,"#141a1c","#4a5a58")
    return Shot([
     L(30,outside,lambda c,x:(crowd(c,x,20,31,lambda i:200+i*85,lambda q:600,.5,10,"#fff0c8","#e8c080",.4,camels=.3,banners=.2),)),
     L(20,None,lambda c,x:(c.drawRect(skia.Rect(-900,-600,2800,1500),P(Shader=lin(0,100,0,800,[C("#5a0c04"),C("#e8400c"),C("#ffb030")]))),[glow(c,300+i*150+40*sin(x+i),640+30*sin(x*3+i),230*(1+.25*fbm(x*3,i)),"#ffb040",.6) for i in range(10)]),a=hot),
     L(7,room,lambda c,x:rays(c,1100,100,1500,mix("#ffe0a0","#ff4a10",hot(x)),.13+.14*hot(x),x,6,(95,150))),
     L(4,None,lounge),
     L(3.5,None,lambda c,x:c.drawPaint(P("#1a0200",.55*hot(x)))),
     L(2.4,None,lambda c,x:motes(c,x,110,9,"#ff9a40",.9,30,-150,1.5,4),a=hot),
     L(1.4,None,fan,blur=6)],
     dolly(D,(-90,0,0,0),(80,20,.42,0)),
     lambda c,x:quote(c,x,q0,D-.5,["“Say: the fire of Hell is far hotter.","If only they could understand.”"],"QUR’AN 9:81",y=440,size=70,dark=.75))

def s_weepers(t,e,D):
    r1=ridge_f(600,120,420,15); g=dune_f(760,30,600,3,.3); g2=dune_f(850,26,700,9,.3)
    def walkers(c,x):
        for i in range(7):
            px=560+i*150+(i%2)*36; k=ss(e("e5")-1.4+i*.12,e("e5")-.4+i*.12,x); mv=x>e("e5")-.6+i*.12; dx=max(0,x-(e("e5")-.6+i*.12))*27
            person(c,px+dx*1.0,g2(px)+58+(i%2)*14,2.0,dx*.075,["#8f8068","#75604c","#6a6a5c"][i%3],"#ffb890",mv,not mv and True or False,TUR[(i*2)%5],None,bow=6+22*k,arm=12,veil=False)
    return Shot([
     L(40,lambda c:(sky(c,["#2a3050","#5a4a6a","#b86a5c","#f0a868"],[0,.35,.65,.85]),glow(c,420,600,800,"#ffc080",.6))),
     L(13,lambda c:(ground(c,r1,"#6a4a60","#a86a60","#e89a78",tex=.4),fog(c,690,200,"#f0a880",.55)),blur=1.5),
     L(7,lambda c:(town(c,g,9,14,1150,2300,70,130,("#a87058","#5a3438","#ffc090"),.8,.5,("#3a4034","#7a6a48")),ground(c,g,"#8a5648","#5a3438","#ffb080"),dune_faces(c,g,"#2c1624",seed=3)),lambda c,x:crowd(c,x,18,41,lambda i:-560+i*52,lambda q:g(q)+4,.42,9,"#ffb888","#5a3438",.45,flip=True)),
     L(3.6,lambda c:(ground(c,g2,"#7a4638","#2e1820","#ffa878"),dune_faces(c,g2,"#1c0c14",seed=8)),walkers),
     L(2,None,lambda c,x:(fog(c,960,260,"#d89078",.35,x,30),motes(c,x,40,3,"#ffd0a0",.4,30))),
     L(1.1,fgdune("#160a0c",1040,12),blur=6)],
     dolly(D,(-90,0,0,0),(150,-20,.3,0)),
     lambda c,x:quote(c,x,t("e6"),D-.7,["“They turned back, their eyes overflowing with tears,","grieved that they had nothing to spend.”"],"QUR’AN 9:92",y=230,size=58,dark=.4))

def s_march(t,e,D):
    r1=ridge_f(620,100,460,5); a=dune_f(690,55,500,11,.8); b=dune_f(790,50,620,4,.8); g=dune_f(925,34,800,6,.6)
    return Shot([
     L(40,lambda c:(sky(c,["#a8481c","#e88a34","#fbc868","#fff0b8"],[0,.35,.65,.88]),glow(c,1330,420,1100,"#fff0b0",.85)),lambda c,x:(c.drawCircle(1330,430,130,P("#fffae0")),rays(c,1330,430,1700,"#ffe8a0",.14,x,16,(0,360),8))),
     L(15,lambda c:(ground(c,r1,"#d88a4c","#f0b468",tex=.3),fog(c,690,210,"#ffdc98",.75)),blur=2),
     L(8,lambda c:(ground(c,a,"#dc924c","#b8683a","#fff0b0"),dune_faces(c,a,"#7a3418",seed=4,a=.5)),lambda c,x:(crowd(c,x,64,2,lambda i:-1400+i*46,lambda q:a(q)+3,.27,14,"#ffe0a0","#b0602c",.5,camels=.45),fog(c,760,130,"#ffcf88",.45,x,20))),
     L(4.6,lambda c:(ground(c,b,"#c87238","#8a4422","#ffe098"),dune_faces(c,b,"#5a2410",seed=9,a=.5)),lambda c,x:(crowd(c,x,34,5,lambda i:-1700+i*98,lambda q:b(q)+6,.66,27,"#ffd890","#7a3a1a",.3,camels=.45,banners=.18),fog(c,850,130,"#f0a860",.4,x,30,4))),
     L(2.5,lambda c:(ground(c,g,"#a8562a","#4a2012","#ffd080"),dune_faces(c,g,"#3a140a",seed=1,a=.6)),lambda c,x:(crowd(c,x,13,77,lambda i:-1500+i*250,lambda q:g(q)+14,1.75,62,"#ffdc98",camels=.42,banners=.2),fog(c,1000,190,"#e09850",.4,x,70,5))),
     L(1.7,None,lambda c,x:motes(c,x,90,3,"#fff0c0",.7,120,-6)),
     L(1.0,fgdune("#2a1008",1075,16),blur=7)],
     dolly(D,(-260,40,-.12,.4),(190,-10,.26,-.3)))

def s_garden(t,e,D):
    def outside(c): sky(c,["#f0b860","#fde6a8","#fff8dc"],[.1,.5,.8]); ground(c,dune_f(600,30,400,3,.7),"#f4cc88","#d8a060","#fffce8"); fog(c,600,200,"#fff6d8",.8)
    def lattice(c):
        for x in (330,700,1240,1610): lit(c,path([(x-15,80),(x+15,80),(x+17,900),(x-17,900)]),"#4a3420","#e8b870",-6,0)
        for y in (110,150): c.drawRect(skia.Rect(-400,y,2320,y+16),P("#4a3420"))
        ground(c,lambda x:812+fbm(x/120,3,2)*5,"#4a5a2c","#1c2412","#c8c860",tex=1.2)
        for i in range(260): r=np.random.default_rng(i); x=r.uniform(-380,2300); y=812+r.uniform(0,60); c.drawLine(x,y,x+r.uniform(-8,8),y-r.uniform(12,34),P(["#6a8034","#8a9a40","#3a4c20"][i%3],Style=skia.Paint.kStroke_Style,StrokeWidth=3))
    def leaves(seed,n,y0,y1,s,cols):
        def f(c):
            r=np.random.default_rng(seed)
            for i in range(n):
                x=r.uniform(-380,2300); y=y0+(y1-y0)*r.random()**1.8; a=r.uniform(-40,40); z=s*r.uniform(.6,1.3); c.save(); c.translate(x,y); c.rotate(a+90)
                p=path([(0,0),(z*.45,-z*.5),(z*1.1,-z*.12),(z*1.6,0),(z*1.1,z*.12),(z*.45,z*.5)],smooth=True); lit(c,p,cols[i%len(cols)],mix(cols[i%len(cols)],"#f0f0a0",.45),-2,2); c.drawLine(0,0,z*1.4,0,P("#1a2410",.4,Style=skia.Paint.kStroke_Style,StrokeWidth=1.5)); c.restore()
        return f
    def still(c,x):
        c.drawPath(path([(620,905),(1330,905),(1430,1000),(520,1000)]),P("#7a2f38")); c.drawPath(path([(650,915),(1300,915),(1385,990),(565,990)]),P("#e0b870",1,Style=skia.Paint.kStroke_Style,StrokeWidth=4))
        jar(c,790,955,190,"#b0683c","#ffd898"); jar(c,900,965,120,"#8a4a2c","#ffd898")
        for i in range(3):  # cool drops sliding
            u=((x*.35+i*.37)%1); c.drawCircle(765+i*26,955-150+u*130,3.4,P("#e8f8ff",.8*(1-u)))
        c.drawOval(skia.Rect(990,935,1250,975),P("#8a5a2c")); c.drawOval(skia.Rect(1000,932,1240,966),P("#c89048"))
        for i in range(26): r=np.random.default_rng(i+5); c.drawOval(skia.Rect.MakeXYWH(1110+r.normal(0,42),925-abs(r.normal(0,12)),24,15),P(["#6a2a10","#8a3c14","#d8b078"][i%3]))
        for i in range(3): v=(x*.4+i*.33)%1; c.drawCircle(1180+sin(x*2+i)*9,915-v*120,10+v*24,P("#ffffff",.11*(1-v)))
    k=lambda x:ease(t("a3")+2.6,e("a3")+.6,x)
    def cam(x): q=k(x); a=dolly(D,(-120,40,0,0),(60,0,.35,0))(x); return a[0],a[1]-90*q,a[2]+1.55*q,0
    return Shot([
     L(30,outside,lambda c,x:(c.drawCircle(960,250,90,P("#fffdf0")),glow(c,960,250,900,"#fff4c8",.7),crowd(c,x,16,3,lambda i:500+i*50,lambda q:612,.22,7,"#e8b870","#d8a868",.5,camels=.5))),
     L(6.5,lambda c:(lattice(c),leaves(2,150,80,330,62,["#4a6a2c","#6a8a34","#38541f"])(c)),lambda c,x:rays(c,1000,60,1300,"#fff0b0",.2,x,8,(50,130))),
     L(4.6,None,still),
     L(3,None,lambda c,x:motes(c,x,50,4,"#f8ffc8",.6,8,6)),
     L(2.2,leaves(7,80,-200,110,130,["#1c3014","#26401a","#152410"]),blur=4,off=lambda x:(sin(x*.8)*6,sin(x*.6)*4))],cam,
     lambda c,x:c.drawPaint(P("#fff6dc",ss(D-1.3,D-.1,x))))

def s_rider(t,e,D):
    g=lambda x:640+fbm(x/500,3,2)*6; f=dune_f(900,24,700,5,.4)
    def rider(c,x):
        k=ease(0,D,x); s=.16+.50*k; X=1010-70*k; Y=652+40*k; w=1-ss(D*.5,D*.95,x)
        for i in range(26):   # heat-shimmer: horizontal slices wobble
            y0=Y-300*s+i*(300*s+8)/26; h=(300*s+8)/26; dx=sin(x*5+i*.9)*(5*w+.4)*(.4+i/26); c.save(); c.clipRect(skia.Rect(0,y0,W,y0+h+.6)); c.translate(dx,0); camel(c,X,Y,s,x*5,mix("#5a3a22","#e0b878",.45*w),"#ffe8b8",rider=mix("#e0d0a8","#e8c890",.4*w),cloth=mix("#2f5a5a","#e0b878",.4*w),flip=True); c.restore()
        c.save(); c.translate(0,2*Y+4); c.scale(1,-1); c.saveLayerAlpha(None,int(60*w)); camel(c,X+sin(x*4)*4,Y,s,x*5,"#8a6238","#ffe8b8",rider="#d8c090",flip=True); c.restore(); c.restore()
    return Shot([
     L(40,lambda c:(sky(c,["#e0a850","#f8d890","#fff2cc","#fffbe8"],[0,.35,.6,.8]),glow(c,960,330,900,"#ffffff",.6))),
     L(16,lambda c:(ground(c,ridge_f(630,60,520,9),"#f0cc90","#fbe6b8",tex=.2)),blur=4),
     L(9,lambda c:ground(c,g,"#fbe2ac","#e0ac68",tex=.8),lambda c,x:(rider(c,x),[c.drawOval(skia.Rect(500+i*170+sin(x+i)*14,664+i%3*9,760+i*170,669+i%3*9),P("#fffdf0",.5)) for i in range(6)],fog(c,650,90,"#fff8e0",.5,x,16))),
     L(3.4,lambda c:(ground(c,f,"#d89a58","#8a5230","#fff0c0"),dune_faces(c,f,"#7a4020",seed=2,a=.3))),
     L(2.6,None,lambda c,x:[person(c,px,985+(i%2)*26,2.9,0,ROBES[i%7],"#fff4d0",False,px>960,TUR[i%5],CLK[(i+1)%7],staff=[None,130,None][i%3],arm=(118 if i==2 else 0),bow=-3+sin(x+i)) for i,px in enumerate((120,300,470,1430,1610,1790))]),
     L(1.4,None,lambda c,x:motes(c,x,60,3,"#fffbe0",.7,60),blur=1.5)],
     dolly(D,(-90,0,0,0),(60,-20,.5,0)))

def s_hijr(t,e,D):
    def cliff(seed,base,amp,col,lt,rim,holes):
        def f(c):
            r=np.random.default_rng(seed); prof=lambda x:base-amp*(.55+.45*math.tanh(3*fbm(x/420+seed,seed,3)))-12*n1(x/40,seed)
            ground(c,prof,lt,col,rim,tex=1.6,depth=600); c.save(); c.clipPath(path([(q,prof(q)) for q in range(-380,2320,10)]+[(2320,1400),(-380,1400)]),skia.ClipOp.kIntersect,True)
            for k in range(26):
                y=base-amp+k*(amp+260)/26; c.drawPath(path([(x,y+fbm(x/300+k,seed+k,2)*16) for x in range(-380,2320,40)],False),P(mix(col,"#000000",.4),.22,Style=skia.Paint.kStroke_Style,StrokeWidth=r.uniform(2,7)))
            c.restore()
            for x,w,h,yb in holes: tomb(c,x,yb,w,h,col,mix(col,"#1a0806",.6),lt)
        return f
    sil=lambda x:865+fbm(x/300,8,2)*8
    walls=[path([(-420,-260),(330,-260),(270,60),(350,330),(250,640),(330,1000),(260,1330),(-420,1330)],smooth=False),path([(2340,-260),(1640,-260),(1700,120),(1610,420),(1700,760),(1620,1330),(2340,1330)],smooth=False)]
    def near(c):
        for p in walls: c.drawPath(p,P(Shader=lin(0,-200,0,1300,[C("#5a2418"),C("#240c0a")]))); textured(c,p,2)
    return Shot([
     L(40,lambda c:(sky(c,["#6a5a78","#c08a80","#f4c898","#ffe4b4"],[0,.35,.65,.85]),glow(c,1050,380,900,"#fff0c8",.6))),
     L(16,lambda c:(cliff(5,700,260,"#c88468","#eab890","#ffe0b8",[(560,90,150,700),(780,70,120,700),(1240,100,170,700)])(c),fog(c,690,260,"#ffdcb0",.7)),blur=1),
     L(9,lambda c:(cliff(8,790,430,"#a85438","#e08a5c","#ffd0a0",[(330,190,330,790),(1330,210,370,790),(1000,110,190,790),(1600,150,260,790)])(c),ground(c,lambda x:785,"#d89060","#a85c3c",tex=1),fog(c,790,200,"#ffc898",.5)),lambda c,x:rays(c,1250,-160,1700,"#ffe0b0",.26,x,9,(50,140),9)),
     L(5,lambda c:ground(c,sil,"#b8683e","#6a3220","#ffc890"),lambda c,x:(crowd(c,x,30,8,lambda i:-1400+i*120,lambda q:sil(q)+22,.82,36+16*ss(t("j2")+3.5,t("j2")+5,x)*0,"#ffd0a0","#6a3220",.25,camels=.4,banners=.05,spears=.2),fog(c,930,170,"#e8a878",.4,x,40))),
     L(2.8,lambda c:(tomb(c,-250,1130,560,1010,"#8a3c28","#2c0f0c","#c87850"),tomb(c,1640,1130,600,1080,"#8a3c28","#2c0f0c","#c87850"))),
     L(2,None,lambda c,x:(fog(c,1010,260,"#c88058",.4,x,55,6),motes(c,x,60,4,"#ffdcb0",.6,60))),
     L(1.15,near,blur=7)],
     dolly(D,(-110,-30,-.12,0),(90,30,.30,.2)),
     lambda c,x:quote(c,x,t("j2"),e("j2")-5.0,["“Do not enter these dwellings, unless you are weeping.”"],"REPORTED FROM THE PROPHET ﷺ  ·  BUKHARI 4419" if False else "BUKHARI 4419",y=930,size=52))

def s_rain(t,e,D):
    dk=lambda x:ease(t("r3")+2.6,t("r3")+6.6,x); rn=lambda x:ss(t("r4")-.5,t("r4")+1.6,x); fl=t("r3")+5.6
    def flash(x): return sum(max(0,1-(x-f)/.35)*(1 if x>=f else 0)*(.6+.4*sin(x*90)) for f in (fl,fl+.42,t("r4")+2.6))
    g=dune_f(740,30,460,14,.6); g2=lambda x:850+fbm(x/300,6,3)*14
    def camp(c):
        ground(c,g2,"#b8844e","#5a3420","#f0c888"); r=np.random.default_rng(4)
        for i in range(110):
            y=885+360*r.random()**1.3; k=(y-840)/280; x=r.uniform(-380,2300); pts=[(x,y)]
            for j in range(5): x+=r.uniform(20,70)*k+8; pts.append((x,y+r.uniform(-14,14)*k))
            c.drawPath(path(pts,False),P("#3a1c10",.6,Style=skia.Paint.kStroke_Style,StrokeWidth=1+3*k))
        for q in ((190,320,210),(520,250,160),(1560,340,220),(1890,280,180)): tent(c,q[0],872,q[1],q[2],"#6a4a34","#d8a870")
    def folk(c,x):
        u=ss(t("r4")-.6,t("r4")+1.0,x)
        for i,px in enumerate((700,850,1010,1170,1330)):
            if i in(1,3): person(c,px,955,2.1,0,ROBES[i],"#f0d0a0",False,i>2,TUR[i],None,seated=True,bow=26-36*u,arm=20+120*u)
            else: person(c,px,960,2.1,0,ROBES[i],"#f0d0a0",False,i>2,TUR[i],CLK[i],bow=20-32*u,arm=15+125*u)
        camel(c,380,950,1.25,x*.4,"#7a5230","#e8c088",moving=False); camel(c,1640,950,1.3,x*.4+1,"#5a3a22","#e8c088",moving=False,flip=True)
    def clouds(seed,y,h,col,a,v): return lambda c,x:(fog(c,y,h,col,a*dk(x),x,v,seed,900),fog(c,y-80,h*.8,mix(col,"#000000",.3),a*dk(x),x,v*1.4,seed+1))
    def rain(seed,n,ln,w,al,sp):
        def f(c,x):
            k=rn(x)
            if k<=0: return
            r=np.random.default_rng(seed); q=P("#cfe0f0",al*k,Style=skia.Paint.kStroke_Style,StrokeWidth=w)
            for i in range(int(n*k)): X=r.uniform(-PX,W+PX); Y=(r.uniform(0,1700)+x*sp*r.uniform(.85,1.15))%1700-PY-100; c.drawLine(X-Y*.08,Y,X-(Y+ln)*.08,Y+ln,q)
        return f
    def splash(c,x):
        k=rn(x); r=np.random.default_rng(2)
        for i in range(9): X=r.uniform(100,1800); Y=r.uniform(985,1070); w=r.uniform(120,330)*ss(t("r4")+.5,D,x); c.drawOval(skia.Rect(X-w/2,Y-w*.05,X+w/2,Y+w*.05),P("#8fa8c0",.55))
        for i in range(70):
            u=(x*2.3+r.random())%1; X=r.uniform(-200,2100); Y=r.uniform(900,1090); c.drawOval(skia.Rect(X-u*20,Y-u*4,X+u*20,Y+u*4),P("#e0ecf8",.7*(1-u)*k,Style=skia.Paint.kStroke_Style,StrokeWidth=1.6))
    return Shot([
     L(40,lambda c:(sky(c,["#b06a2c","#e0a050","#f4cc80","#fbe4a8"],[0,.35,.65,.85]),glow(c,960,300,900,"#fff0c0",.6)),lambda c,x:c.drawCircle(960,290,86,P("#fffbe4",1-dk(x)))),
     L(38,lambda c:sky(c,["#141c2c","#2c3a50","#5a6878","#8a8a88"],[0,.35,.65,.9]),a=dk),
     L(20,None,clouds(3,230,900,"#8290a4",.8,40)),L(14,None,clouds(7,110,760,"#1c2430",.95,70)),
     L(13,None,lambda c,x:c.drawPaint(P("#dfe8ff",.55*cl(flash(x))))),
     L(12,lambda c:(ground(c,ridge_f(660,110,420,17),"#c08a58","#e0b078",tex=.4),fog(c,710,160,"#f0cc90",.6)),blur=1.5),
     L(8,lambda c:(ground(c,g,"#c89458","#a06838","#f8d898"),dune_faces(c,g,"#6a3a1c",seed=4))),
     L(6,None,rain(1,650,60,1.4,.45,1500)),
     L(4.4,camp,folk),
     L(4.3,None,splash),
     L(3.4,None,lambda c,x:c.drawPaint(P("#18263c",.58*dk(x)))),
     L(2.4,None,rain(2,420,130,2.2,.5,2300)),
     L(2.2,None,lambda c,x:motes(c,x,70,4,"#ffe8b8",.7,80),a=lambda x:1-dk(x)),
     L(1.3,None,rain(3,60,220,5,.25,3300),blur=2)],
     lambda x:(lambda k,m:(-90+140*x/D,120*k*(1-m)*-3.0+40*m,.05+.25*x/D,0))(ease(t("r3")+.4,t("r3")+4.6,x),ease(t("r4")-1.3,t("r4")+1.5,x)),
     lambda c,x:quote(c,x,t("r2"),e("r2")+.3,["“We thought our necks would break.”"],"UMAR IBN AL-KHATTAB  ·  IBN HIBBAN",y=930,size=52))

def s_spring(t,e,D):
    G=lambda x:ease(t("s3")+1.6,e("s3")+.9,x); F=lambda x:ease(t("s2")+3.2,t("s2")+5.8,x); g=dune_f(720,28,500,6,.5); r1=ridge_f(620,130,430,21)
    def rocks(c):
        ground(c,lambda x:830+fbm(x/260,7,3)*14,"#b88460","#5a3a34","#ffd8a8"); r=np.random.default_rng(12)
        for (x,y,w,h) in ((700,905,330,190),(1010,890,270,150),(520,940,240,120),(1190,925,220,110),(860,870,240,200)):
            pts=[(x-w/2,y),(x-w*.46,y-h*.5),(x-w*.2,y-h*.95),(x+w*.1,y-h),(x+w*.38,y-h*.7),(x+w/2,y)]; p=path(pts); lit(c,p,"#8a5a48","#ffd0a0",-6,5,lin(x-w/2,y-h,x+w/2,y,[C("#6a4038"),C("#a87058")])); textured(c,p,1.6)
    def water(c,x):
        k=F(x); w=5+58*k; X=900
        fall=path([(X-w*.45,812),(X-w*.2,796),(X+w*.25,794),(X+w*.45,810),(X+w*.6+4,905),(X+w*1.1+10,945),(X-w*1.1-8,945),(X-w*.6-4,905)]); c.drawPath(fall,P(None,Shader=lin(0,800,0,945,[C("#e8fbff",.95),C("#7fc0cc",.95)])))
        c.save(); c.clipPath(fall,skia.ClipOp.kIntersect,True)
        for i in range(int(4+16*k)): xx=X+(((i*.618)%1)-.5)*w*2; o=(x*(1.2+i%3*.3)+i*.37)%1; c.drawLine(xx,790+o*160,xx,830+o*160,P("#ffffff",.8,Style=skia.Paint.kStroke_Style,StrokeWidth=2+k*2))
        c.restore(); pw=70+900*k; ph=8+70*k; Y=965+10*k
        c.drawOval(skia.Rect(X-pw,Y-ph*.5,X+pw,Y+ph),P(None,Shader=lin(0,Y-ph,0,Y+ph,[C("#f4d0a8"),C("#4f98a8")])))
        for i in range(8): u=(x*.45+i/8)%1; c.drawOval(skia.Rect(X-pw*u,Y-ph*.42*u+ph*.12,X+pw*u,Y+ph*.72*u+ph*.12),P("#ffffff",.42*(1-u),Style=skia.Paint.kStroke_Style,StrokeWidth=2.5))
        glow(c,X,880,200+260*k,"#e8fcff",.10+.18*k)
        for i in range(int(40*k)): u=(x*1.6+i*.13)%1; an=(i*2.4)%3.14; c.drawCircle(X+cos(an)*u*130,935-sin(an)*u*70+u*u*60,3.2*(1-u)+.6,P("#ffffff",.8*(1-u)))
    def grove(xs,y,h,seed,col,rim,del0):
        def f(c,x):
            for i,px in enumerate(xs):
                k=ease(t("s3")+1.4+del0+(i*.37)%1.3,t("s3")+3.0+del0+(i*.37)%1.3,x)
                if k>.02: palm(c,px,y+((i*31)%24),h*(.85+((i*17)%10)/30),seed+i,col,rim,"#5a3c24","#e8b070",i%2==0 and h>250 and k>.7,sin(x+i)*.2,grow=k)
        return f
    def grass(c,x):
        k=G(x); r=np.random.default_rng(3)
        if k<=0: return
        c.drawPath(path([(-400,905)]+[(q,905+fbm(q/200,3)*12) for q in range(-400,2400,60)]+[(2330,1330),(-400,1330)]),P("#4a6a30",.55*k))
        for i in range(620): X=r.uniform(-380,2300); Y=885+r.uniform(0,230); h=r.uniform(14,46)*k*(Y/960); c.drawLine(X,Y,X+sin(x*1.6+X*.01)*6+r.uniform(-6,6),Y-h,P(["#6a8c38","#8aa84a","#48682a","#a8b858"][i%4],Style=skia.Paint.kStroke_Style,StrokeWidth=3.4)); 
        for i in range(70): X=r.uniform(-380,2300); Y=890+r.uniform(0,190); c.drawCircle(X,Y-20*k,5.5*k,P(["#f4e0a0","#e87858","#ffffff"][i%3]))
    return Shot([
     L(40,lambda c:(sky(c,["#3f5a80","#a08aa0","#f0b090","#ffe0b0"],[0,.35,.62,.82]),glow(c,1350,560,1000,"#ffe8b8",.8)),lambda c,x:(birds(c,x,300,420,8,5,.7,"#4a3038",40),rays(c,1350,600,1500,"#ffe8b0",.14,x,10,(180,360)))),
     L(14,lambda c:(ground(c,r1,"#8a6a80","#d89a88","#ffd0a8",tex=.4),fog(c,690,200,"#ffd8b0",.65)),blur=1.5),
     L(8,lambda c:(ground(c,g,"#c8906c","#a06a50","#ffe4b8"),dune_faces(c,g,"#5a3038",seed=2)),lambda c,x:grove([-250+i*135 for i in range(19)],745,170,40,"#4a6440","#b0a860",.4)(c,x)),
     L(6,lambda c:[tent(c,q[0],q[1],q[2],q[3]) for q in ((180,810,250,150),(420,800,190,115),(1450,805,260,160),(1700,812,220,130),(1930,806,240,150))],lambda c,x:crowd(c,x,9,12,lambda i:120+i*215,lambda q:826,.95,0,camels=.3,banners=.2)),
     L(5,None,grove([-160,60,250,1290,1480,1660,1850,2060],850,330,70,"#3f5c2a","#a8b050",.0)),
     L(3.8,rocks,lambda c,x:(grass(c,x),water(c,x))),
     L(2,None,lambda c,x:motes(c,x,50,3,"#fff0c8",.6,14,-8)),
     L(1.2,None,lambda c,x:[(c.save(),c.translate(*q[:2]),c.rotate(q[2]),frond(c,520*G(x)+1,60,"#12200e","#34481c",26,5),c.restore()) for q in ((-60,1130,-50),(-120,1010,-20),(1990,1140,-128),(2060,1000,-158))] if G(x)>.02 else None,blur=5)],
     dolly(D,(-60,80,.5,0),(70,-30,-.12,0)),
     lambda c,x:quote(c,x,t("s3")+2.0,D-.5,["“If you live long enough, you will see","this place filled with gardens.”"],"MUSLIM 706",y=200,size=56,dark=.45))

def s_horizon(t,e,D):
    a,b=t("z1"),e("z1")+.6; day=lambda x:3.0*ease(a+1.0,b,x)+.18*0   # three days wheel past
    def skyd(c,x):
        d=(day(x)+.30)%1; n=ss(.52,.68,d)*(1-ss(.90,1.0,d)); w=max(0,1-abs(d-.52)/.14)+max(0,1-abs(d-.97)/.09)+max(0,1-(d+.03)/.09)*0; w=cl(w)
        cs=[mix(mix(p,q,w),z,n) for p,q,z in (("#4f88a8","#5a4a70","#080c20"),("#a8c4b8","#c06a58","#18224a"),("#f4e0b0","#f8b468","#3a3c64"))]; sky(c,cs,[0,.45,.8]); 
        if n>.05: stars(c,x,200,8,600,n)
        an=pi*(1-d/.56); sx,sy=960-820*cos(pi-an),640-520*sin(an) if d<.6 else 900
        if d<.6: glow(c,sx,sy,600,"#fff0c0",.6); c.drawCircle(sx,sy,54,P("#fffae4"))
        if n>.05: u=(d-.55)/.42; moon(c,260+1400*u,560-400*sin(pi*cl(u)),34,.3)
    def night(x): d=(day(x)+.30)%1; return ss(.52,.68,d)*(1-ss(.90,1.0,d))
    g0=lambda x:640+fbm(x/600,4,2)*5; g=dune_f(735,22,600,9,.5); g2=lambda x:880+fbm(x/300,2,3)*12
    def camp(c):
        ground(c,g2,"#b8804c","#4a2a1c","#ffe0a0")
        for q in ((-60,400,260),(1980,420,280)): tent(c,q[0],910,q[1],q[2])
        for i in range(7): x=1530+i*36; c.drawLine(x,960,x-60+i*18,640,P("#3a2414",Style=skia.Paint.kStroke_Style,StrokeWidth=6)); c.drawPath(path([(x-60+i*18,612),(x-53+i*18,645),(x-67+i*18,645)]),P("#c8c0b0"))
    def folk(c,x):
        for i,px in enumerate((420,560,1290)): person(c,px,955+i*8,2.5,0,ROBES[i*2],"#ffe8b8",False,i==2,TUR[i],CLK[i+1],staff=130 if i!=1 else None,bow=-2+sin(x*.8+i),arm=0)
        person(c,250,970,2.7,0,"#5c4a3e","#ffe8b8",False,False,TUR[1],"#7a2f28",banner="#26402e",sway=x*2.4)
        k=night(x)
        if k>.02:
            for i in range(3): c.drawPath(path([(880-26+i*14,985),(880-20+i*16+sin(x*9+i)*6,985-60-14*sin(x*7+i*2)),(880+4+i*14,985)],smooth=True),P(["#ff7a20","#ffc040","#ff9a30"][i],k))
            glow(c,880,950,620,"#ff8a30",.55*k)
        c.drawLine(840,990,925,978,P("#2a1810",Style=skia.Paint.kStroke_Style,StrokeWidth=12)); c.drawLine(842,978,922,991,P("#3a2214",Style=skia.Paint.kStroke_Style,StrokeWidth=12))
    def over(c,x):
        k=ss(a+2.2,a+2.8,x)*(1-ss(b-.1,b+.6,x)); n=int(round(1+19*ease(a+1.6,b-.7,x)))
        text(c,f"DAY {n}",960,210,54,"caps","#fff3dc",k,ls=14)
        for i in range(20): c.drawLine(960-190+i*20,245,960-190+i*20,268,P("#ffe2a8",k*(1 if i<n else .22),Style=skia.Paint.kStroke_Style,StrokeWidth=4))
    return Shot([
     L(40,None,skyd), L(18,lambda c:ground(c,g0,"#d8a870","#e8c088",tex=.4),blur=1),
     L(9,lambda c:(ground(c,g,"#d09a5c","#a06a3c","#ffe8b0"),dune_faces(c,g,"#6a3a20",seed=2,a=.3))),
     L(4,camp,folk), L(3.4,None,lambda c,x:c.drawPaint(P("#0a1230",.58*night(x)))),
     L(3.3,None,lambda c,x:glow(c,880,950,520,"#ff8a30",.35*night(x))),
     L(1.6,None,lambda c,x:motes(c,x,50,3,"#fff0c8",.6,50))],
     dolly(D,(-80,-40,0,0),(80,0,.42,0)),over)

def s_peace(t,e,D):
    names=[("AYLAH",4.0),("JARBA",4.8),("ADHRUH",5.45)]; q=t("z2")
    def table(c):
        p=path([(-400,430),(2320,430),(2320,1330),(-400,1330)]); c.drawPath(p,P(Shader=lin(0,430,0,1100,[C("#7a4a2a"),C("#2a140c")]))); textured(c,p,2)
        for k in range(7): c.drawLine(-400,470+k*k*17,2320,470+k*k*17,P("#1a0c06",.4,Style=skia.Paint.kStroke_Style,StrokeWidth=3))
    def scrolls(c,x):
        for i,(n,o) in enumerate(names):
            X=480+i*480; a=ease(q+1.6+i*.35,q+3.2+i*.35,x); h=20+380*a; y=360
            c.drawRect(skia.Rect(X-165,y+20,X+185,y+h+40),P("#000000",.45,MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,16)))
            p=path([(X-165,y),(X+165,y),(X+165,y+h),(X-165,y+h)]); c.drawPath(p,P(Shader=lin(X-165,0,X+165,0,[C("#cfa870"),C("#f0dcb0"),C("#d8b880")]))); textured(c,p,1.8)
            c.save(); c.clipPath(p); r=np.random.default_rng(i)
            text(c,n,X,y+92,40,"caps","#4a2412",1,ls=8,shadow=0)
            for k in range(5): 
                yy=y+140+k*32; xx=X-120
                while xx<X+110: w=r.uniform(14,46); c.drawPath(path([(xx,yy),(xx+w*.3,yy-7),(xx+w*.6,yy+3),(xx+w,yy-2)],False,True),P("#5a3420",.6,Style=skia.Paint.kStroke_Style,StrokeWidth=2.6)); xx+=w+9
            c.restore()
            for yy in (y,y+h): lit(c,path([(X-185,yy-14),(X+185,yy-14),(X+185,yy+14),(X-185,yy+14)]),"#8a5a34","#f0c890",-2,5); [c.drawCircle(X+s*192,yy,17,P("#5a3018")) for s in (-1,1)]
            st=q+o; k=cl((x-st)/.22)
            if k>0:
                z=1+1.8*(1-k); c.save(); c.translate(X+92,y+335); c.scale(z,z); pts=[((42+4*sin(j*2.7+i))*cos(j/16*6.283),(42+4*sin(j*2.7+i))*sin(j/16*6.283)) for j in range(16)]
                lit(c,path(pts,smooth=True),"#8c1f1c","#f07a60",-2,3); c.drawCircle(0,0,28,P("#5a100e",1,Style=skia.Paint.kStroke_Style,StrokeWidth=3)); c.drawPath(path([(-12,8),(-4,-12),(4,4),(13,-10)],False,True),P("#f0a080",.8,Style=skia.Paint.kStroke_Style,StrokeWidth=3)); c.restore()
    def branch(c):
        c.save(); c.translate(1660,1010); c.rotate(-160)
        c.drawPath(path([(0,0),(150,-20),(330,10),(520,-30)],False,True),P("#4a3a1c",Style=skia.Paint.kStroke_Style,StrokeWidth=9))
        for i in range(16):
            c.save(); c.translate(40+i*31,-14+10*sin(i*.6)); c.rotate((-55 if i%2 else 55)); lit(c,path([(0,0),(30,-13),(82,0),(30,13)],smooth=True),"#5f7a44","#c8d090",-1,3); c.restore()
        c.restore()
    return Shot([
     L(20,lambda c:(sky(c,["#e0a860","#f8dca0"],[0,.6]),[tent(c,i*330-200,440,300,220) for i in range(9)],fog(c,430,240,"#fff0c8",.5)),blur=9),
     L(6,table), L(5.6,None,scrolls), L(5.2,branch), L(4,None,lambda c,x:(rays(c,1900,-300,2100,"#ffe8b0",.2,x,7,(110,170)),motes(c,x,50,3,"#fff0c8",.6,10,-7))),
     L(1.6,lambda c:(jar(c,-10,1300,560,"#2a140c","#8a5230"),),blur=9)],
     dolly(D,(-150,60,0,-.8),(120,-20,.9,.5)),
     lambda c,x:text(c,"T R E A T I E S   O F   P E A C E",960,160,38,"caps","#4a1a0a",ss(e("z2")-1.6,e("z2")-.6,x),shadow=0))

def s_return(t,e,D):
    g=dune_f(740,30,560,13,.5); h=dune_f(830,46,700,3,.6); g2=dune_f(935,36,760,10,.5); k0=t("t3")-1.2
    def kids(c,x):
        for i in range(12):
            r=np.random.default_rng(i+3); st=k0+r.uniform(0,1.8); u=x-st; X=2250+r.uniform(0,260)-max(0,u)*r.uniform(250,320); stop=780+i*62; mv=X>stop; X=max(X,stop); hop=0 if mv else abs(sin(x*6+i))*16
            person(c,X,g2(X)+30+(i%3)*18-hop,1.15+r.uniform(0,.35),x*13+i,["#d8a040","#a83c30","#3f7a78","#e8dcc0","#7a5a8a"][i%5],"#fff0c0",mv,True,["#f0e8d4","#8c2f28","#e8c070"][i%3],arm=(60+30*sin(x*8+i)) if mv else 150+18*sin(x*9+i),veil=i%4==1)
    return Shot([
     L(40,lambda c:(sky(c,["#4a7a9a","#a8b8a8","#fad890","#ffc070"],[0,.35,.65,.85]),glow(c,500,470,1100,"#fff0c0",.85)),lambda c,x:(c.drawCircle(500,470,90,P("#fffbe0")),birds(c,x,900,380,12,4,.8,"#5a4030",-34),rays(c,500,470,1700,"#ffe8a8",.15,x,14,(0,360)))),
     L(15,lambda c:(ground(c,ridge_f(640,150,400,25),"#a88a78","#e8b880","#ffe0a8",tex=.4),fog(c,700,190,"#ffe4ac",.7)),blur=1.5),
     L(9,lambda c:(town(c,g,16,31,700,2300,75,140,("#ecc083","#b07845","#fff0c0"),.95,pal=("#4a6a34","#a0a850")),[palm(c,820+i*92,748,130+(i*37)%70,i,"#3f5c2a","#98a448","#5a3c24","#d8a060") for i in range(16)],ground(c,g,"#d8a462","#a87040","#fff0b8"),fog(c,760,130,"#ffe0a0",.45))),
     L(5.4,lambda c:(ground(c,h,"#c88a4c","#7e4a28","#ffe8a8"),dune_faces(c,h,"#5a2c14",seed=5)),lambda c,x:(crowd(c,x,30,6,lambda i:-2300+i*98,lambda q:h(q)+6,.78,42,"#ffe4a8","#8a5228",.15,camels=.45,banners=.25),fog(c,890,140,"#ffd088",.4,x,40))),
     L(3,lambda c:(ground(c,g2,"#a8682f","#4a2814","#ffe098"),dune_faces(c,g2,"#3a180a",seed=7)),kids),
     L(1.8,None,lambda c,x:motes(c,x,70,3,"#fff0c0",.7,50)),
     L(1.15,None,lambda c,x:palm(c,-60,1290,1150,33,"#1a2a12","#4a5a20","#20140a","#6a4020",False,sin(x*.7)*.2,lean=.13),blur=5)],
     dolly(D,(-150,10,-.08,0),(190,0,.28,0)),
     lambda c,x:quote(c,x,t("t2"),e("t2")+.4,["“You did not cross a single valley,","but they were with you.”"],"BUKHARI 4423",y=170,size=56,dark=.4))

def s_kaab(t,e,D):
    # an alley whose walls close in; passers-by who do not turn; fifty moons
    cl0=lambda x:ease(t("k3")-1,e("k5")+.3,x)
    def wall(side,w,col,lt,seed,lights):
        def f(c):
            x0=-420 if side<0 else 2340; x1=w if side<0 else 1920-w; p=path([(x0,-260),(x1,-120 if seed%2 else -60),(x1+(6*side),1330),(x0,1330)]); c.drawPath(p,P(Shader=lin(x1,0,x1+side*700,0,[C(lt),C(col)]))); textured(c,p,1.6)
            c.drawLine(x1,-120,x1+6*side,1330,P("#b8c4e8",.55,Style=skia.Paint.kStroke_Style,StrokeWidth=4)); r=np.random.default_rng(seed)
            for k in range(2):
                wx=x1+side*(80+k*190); wy=230+k*60+seed*13%90; q=skia.Path(); q.addRoundRect(skia.Rect(min(wx,wx+side*90),wy,max(wx,wx+side*90),wy+150),44,44); c.drawPath(q,P("#0a0a14" if k>=lights else "#d88a3c"))
                for j in range(1,4): c.drawLine(min(wx,wx+side*90)+j*22,wy,min(wx,wx+side*90)+j*22,wy+150,P("#241a1c",Style=skia.Paint.kStroke_Style,StrokeWidth=5))
        return f
    def sh(k): return lambda x,s=1:(k*cl0(x),0)
    def passers(c,x):
        for i in range(7):
            st=1.0+i*3.7; u=x-st; X=(250+u*105) if i%2 else (1670-u*105)
            if 0<u<15: person(c,X,905+(i%3)*14,2.15,u*3.3,mix(ROBES[i%7],"#1c2444",.62),"#8a9cd0",True,i%2==0,mix(TUR[i%5],"#2a3460",.5),mix(CLK[1+i%2],"#141a34",.6),skin="#241c24",bow=9)
    def moons(c,x):
        n=50*ease(t("k3"),e("k5")-.6,x); k0=ss(t("k3")-.2,t("k3")+.8,x)*(1-ss(e("k5")+.2,e("k5")+1.2,x))
        for i in range(50):
            X=960-24.5*22+i*22; a=.16+.84*cl(n-i); ph=(i%29)/29; c.drawCircle(X,120,7,P("#ffe9c0",a*k0)) ; off=cos(ph*2*pi)*0+(ph*2-1)*14
            if i<n: c.save(); q=skia.Path(); q.addCircle(X,120,7.4); c.clipPath(q,skia.ClipOp.kIntersect,True); c.drawCircle(X+off,120,7.2,P("#0c1024",.88*k0)); c.restore()
        text(c,f"NIGHT {max(1,int(round(n)))}",960,175,28,"caps","#dfe6ff",k0,ls=8)
        quote(c,x,t("k2"),e("k2")+.3,["“By Allah, I had no excuse.”"],"KA’B IBN MALIK  ·  BUKHARI 4418",y=930,size=58)
        quote(c,x,t("k5"),D-.6,["“The earth, for all its vastness,","closed in upon them.”"],"QUR’AN 9:118",y=880,size=62)
    return Shot([
     L(40,lambda c:sky(c,["#060a1e","#101c40","#2c3c68","#50587c"],[0,.4,.7,.9]),lambda c,x:(stars(c,x,300,12,700),moon(c,960,350,44,.25+.5*cl0(x)))),
     L(14,lambda c:(ground(c,ridge_f(600,150,300,33),"#1c2648","#2c3a62","#5a6a9a",tex=.4),town(c,lambda x:700,9,5,500,1420,90,150,("#3a4468","#1c2440","#8a9cd0"),.5,.25,("#141c30","#2c3a50")),fog(c,690,160,"#5a6a98",.5)),blur=1),
     L(9,lambda c:(wall(-1,560,"#1a2040","#3c4870",3,0)(c),wall(1,560,"#141a34","#2c365c",4,0)(c)),off=None),
     L(7,None,None),
     L(6,lambda c:ground(c,lambda x:830,"#3a4468","#0c1022","#7a8cc0",tex=1.3),passers),
     L(5,wall(-1,360,"#141830","#333e64",5,1),lambda c,x:glow(c,200,350,360,"#ff9a40",.4),off=lambda x:(290*cl0(x),0)),
     L(5,wall(1,360,"#10142a","#28325a",8,0),off=lambda x:(-290*cl0(x),0)),
     L(3,wall(-1,150,"#0c0f22","#222a4a",7,0),off=lambda x:(400*cl0(x),0)),
     L(3,wall(1,150,"#0a0c1c","#1c2342",10,0),off=lambda x:(-400*cl0(x),0)),
     L(2.6,None,lambda c,x:(fog(c,960,300,"#4a5a90",.30,x,16),person(c,960,1010,3.0,0,"#4a4a5c","#b8c8f8",False,False,"#8a8ea8","#1c2238",bow=14+2*sin(x*.7),skin="#241c24",arm=6) if False else None)),
     L(1.25,wall(-1,-60,"#04050c","#0a0d1c",11,0),blur=8,off=lambda x:(380*cl0(x),0)),
     L(1.25,wall(1,-60,"#04050c","#0a0d1c",12,0),blur=8,off=lambda x:(-380*cl0(x),0))],
     dolly(D,(-60,10,0,0),(50,-20,.38,.5)),moons)

def s_dawn(t,e,D):
    u=lambda x:ease(.5,e("d2")+3.5,x); b=t("d2"); mt=lambda x:690-430*math.exp(-((x-1130)/330)**2)-150*math.exp(-((x-620)/240)**2)-26*fbm(x/90,6,4)-8*n1(x/22,3)
    def roofs(c):
        r=np.random.default_rng(6)
        for i in range(8): x=-380+i*340; h=r.uniform(230,340); house(c,x,1330,330,h+300,"#a86a58","#4a2c3c","#ffc898",seed=i+40,lights=i%3==0,door=False)
    return Shot([
     L(40,lambda c:sky(c,["#0c1434","#2c3460","#6a5478","#b87a78"],[0,.35,.65,.9]),lambda c,x:stars(c,x,260,3,560,1-u(x))),
     L(39,lambda c:sky(c,["#4a78a8","#c0a8a8","#ffc088","#ffe6a8"],[0,.35,.62,.8]),a=u),
     L(30,None,lambda c,x:(lambda y,k:(glow(c,1130,y,1300,"#ffe0a0",.8*k),c.drawCircle(1130,y,105,P("#fffbe4",k)),rays(c,1130,y,2000,"#ffeab0",.24*k,x,18,(180,360),8)))(430-240*u(x),ss(.1,.7,u(x)))),
     L(12,lambda c:(ground(c,mt,"#6a4660","#a8685c","#ffd8a0",tex=1.2,depth=460),dune_faces(c,mt,"#2c1634",14,4,.4),fog(c,720,190,"#ffc8a0",.6)),lambda c,x:(lambda z:[c.save(),c.clipPath(path([(q,mt(q)) for q in range(-380,2300,20)]+[(2300,-400),(-380,-400)])),[c.drawCircle(1130,265,60+(x-b-i*.35)*620,P("#fff2c8",.5*cl(1-(x-b-i*.35)/1.7),Style=skia.Paint.kStroke_Style,StrokeWidth=5,MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,4))) for i in range(3) if x>b+i*.35],c.restore()])(0)),
     L(8,lambda c:(town(c,lambda x:770,15,17,-380,2300,90,170,("#c8866a","#6a4250","#ffdcb0"),.8,.2,("#3a4438","#8a8450")),fog(c,760,150,"#ffc8a0",.4)),lambda c,x:(birds(c,max(0,x-b),500,730,16,3,1.0,"#3a2430",170) if x>b-.2 else None,birds(c,max(0,x-b-.3),900,740,14,9,1.2,"#3a2430",130) if x>b else None)),
     L(4.4,roofs,lambda c,x:(c.drawPath(path([(790,950),(1130,950),(1190,1010),(740,1010)]),P("#2f5a5a")),c.drawPath(path([(810,957),(1112,957),(1160,1003),(772,1003)]),P("#f0c880",1,Style=skia.Paint.kStroke_Style,StrokeWidth=4)),lamp(c,1290,975,.8,x,935,True),jar(c,660,1000,110))),
     L(2,None,lambda c,x:motes(c,x,70,3,"#fff0c0",.7*u(x),16,-14)),
     L(1.25,None,lambda c,x:palm(c,1990,1300,1130,29,"#1c1c1c","#5a4a2c","#1c1010","#8a5030",True,sin(x*.8)*.25,lean=-.12),blur=5)],
     dolly(D,(-90,90,0,0),(70,-60,.42,0)),
     lambda c,x:(quote(c,x,t("d2"),e("d2")+.9,["“O Ka’b ibn Malik! Rejoice!”"],None,y=930,size=66),quote(c,x,e("d4")-6.2,D-.7,["“Rejoice, in the best day you have seen","since your mother gave birth to you.”"],"BUKHARI 4418",y=880,size=56)))

def s_close(t,e,D):
    g=dune_f(660,40,520,19,.7); g2=dune_f(760,60,820,4,.7); f=lambda x:900+fbm(x/600,4,2)*18; u=lambda x:ss(e("c2")+.8,e("c2")+3.0,x)
    def steps(c):
        ground(c,f,"#b8744a","#4a2620","#ffd8a0"); r=np.random.default_rng(1)
        for j in range(9):
            for i in range(34):
                z=i/34; y=905+270*z**1.7; X=960+(j-4)*(16+120*z)+sin(i*.6+j)*12*z+(9+16*z)*(1 if i%2 else -1); s=.25+1.5*z; q=skia.Rect(X-9*s,y-3.4*s,X+9*s,y+3.4*s); c.drawOval(q,P("#2c120e",.55)); c.drawArc(q,20,140,False,P("#ffd8a0",.45,Style=skia.Paint.kStroke_Style,StrokeWidth=1.2*s))
    def over(c,x):
        quote(c,x,t("c2")+.0,e("c2")+1.3,["“O you who believe. Be mindful of Allah,","and be with those who are truthful.”"],"QUR’AN 9:119",y=330,size=66,dark=.5)
        c.drawPaint(P("#0a0608",.80*u(x))); a=ss(e("c2")+1.9,e("c2")+3.2,x)
        text(c,"غزوة تبوك",960,310,96,"ar","#e9b768",a); text(c,"TABUK  ·  9 AH",960,395,40,"caps","#fff3dc",a,ls=14)
        for i,l in enumerate(["Qur’an 9:81, 9:92, 9:117–119  (meanings, rendered in English)","Sahih al-Bukhari 4415–4418, 4419, 4423, 4427, 4668   ·   Sahih Muslim 706, 2769","Jami’ at-Tirmidhi 3675, 3701   ·   Ibn Hibban   ·   Ibn Ishaq / Ibn Hisham   ·   Ibn Sa’d"]): text(c,l,960,520+i*46,31,"serif","#fff3dc",a*.85)
        text(c,"The Prophet (peace be upon him) is not depicted. All figures shown are faceless and symbolic.",960,730,31,"ital","#e8c27a",a)
        c.drawPaint(P("#000000",ss(D-1.6,D-.2,x)))
    return Shot([
     L(40,lambda c:(sky(c,["#24305c","#7a6a8a","#f0a880","#ffe0a8"],[0,.35,.62,.8]),glow(c,960,600,1000,"#ffe8b0",.9)),lambda c,x:(c.drawCircle(960,600-50*ss(0,D,x),80,P("#fffbe4")),stars(c,x,120,3,300,.7),rays(c,960,600,1700,"#ffe8b0",.15,x,16,(180,360)))),
     L(14,lambda c:(ground(c,ridge_f(650,80,430,29),"#a87078","#e8a888","#ffd8b0",tex=.3),fog(c,680,150,"#ffd8a8",.7)),blur=1.5),
     L(8,lambda c:(ground(c,g,"#c88a60","#8a5444","#ffe8b0"),dune_faces(c,g,"#4a2434",seed=3,a=.45)),lambda c,x:crowd(c,x,26,14,lambda i:500+i*44,lambda q:g(q)+3,.26,9,"#ffe0a8","#6a3a34",.5,camels=.45)),
     L(5.5,lambda c:(ground(c,g2,"#b87450","#6a3a34","#ffd8a0"),dune_faces(c,g2,"#3a1824",seed=6,a=.5))),
     L(3.4,steps,lambda c,x:fog(c,930,140,"#ffc890",.3,x,20)),
     L(1.8,None,lambda c,x:motes(c,x,60,3,"#ffeec0",.6,26,-6)), L(1.0,fgdune("#1c0c0c",1090,22),blur=7)],
     dolly(D,(0,60,.4,0),(0,-120,-.25,0)),over)

# ---- edit decision list: (builder, scene, start, end)
_t=lambda s,k:SC[s][k]
EDL=[(s_open,_t("open",0),_t("open",1)),(s_market,_t("market",0),_t("market",1)),(s_map,_t("map",0),_t("map",1)),(s_harvest,_t("harvest",0),_t("harvest",1)),(s_giving,_t("giving",0),_t("giving",1)),
 (s_excuses,_t("excuses",0),T1["e4"]+.7),(s_weepers,T1["e4"]+.7,_t("excuses",1)),(s_march,_t("march",0),T0["a2"]-.4),(s_garden,T0["a2"]-.4,T1["a3"]+.6),(s_rider,T1["a3"]+.6,_t("march",1)),
 (s_hijr,_t("hijr",0),_t("hijr",1)),(s_rain,_t("rain",0),_t("rain",1)),(s_spring,_t("spring",0),_t("spring",1)),(s_horizon,_t("horizon",0),T0["z2"]-.2),(s_peace,T0["z2"]-.2,_t("horizon",1)),
 (s_return,_t("return",0),_t("return",1)),(s_kaab,_t("kaab",0),_t("kaab",1)),(s_dawn,_t("dawn",0),_t("dawn",1)),(s_close,_t("close",0),_t("close",1))]
XF=.9   # crossfade length, centred on cuts
@functools.lru_cache(3)
def get(i):
    f,a,b=EDL[i]; a0=max(0,a-XF/2); D=min(TOTAL,b+XF/2)-a0
    s=f(lambda k:T0[k]-a0,lambda k:T1[k]-a0,D); s.layers=[l for l in s.layers if l.st or l.dyn]; s.t0,s.D=a0,D; return s
@functools.lru_cache(None)
def post():
    y,x=np.mgrid[0:H,0:W]; r=np.hypot(x-W/2,y-H/2)/1240; v=np.clip((r-.55)/.45,0,1); g=gaussian_filter(np.random.default_rng(0).normal(0,1,(1290,2048)),.6)
    return ((1-.55*v)*256).astype(np.int32),np.clip(g/g.std()*2.6,-9,9).round().astype(np.int32)
B2=np.zeros((H,W,4),np.uint8); S2=wrap_np(B2)
def frame(S,buf,T,n):
    act=[i for i,(f,a,b) in enumerate(EDL) if a-XF/2<=T<b+XF/2]; S.getCanvas().clear(C("#000000"))
    for j,i in enumerate(act):
        s=get(i); x=T-s.t0; Z,b=(S,buf) if j==0 else (S2,B2); c=Z.getCanvas()
        if j: c.clear(C("#000000"))
        render(c,s,x,b)
        if s.over: s.over(c,x)
        if j: xfade(buf,B2,ss(0,XF,x))
    v,g=post(); finish(buf,v,g,(n*389)%1290,(n*773)%2048)
    k=1-ss(0,1.8,T)
    if k>0: S.getCanvas().drawPaint(P("#000000",k))
