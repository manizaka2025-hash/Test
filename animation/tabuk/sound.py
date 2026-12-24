"""Sound design, fully synthesised (no samples, no melodic instruments): VO bus with rooms, SFX/ambience bus,
score bus = wordless 'vocal' drone + frame drum (daff). 48k stereo stems + ducked master."""
import sys,os,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,sosfiltfilt,fftconvolve,resample_poly
from script import *
from timeline import *
SR=48000; N=int(TOTAL*SR)+SR; R=np.random.default_rng(1); OUT=sys.argv[1]
def bus(): return np.zeros((N,2),np.float32)
def bp(x,a,b,o=2): return sosfilt(butter(o,[a,b],"band",fs=SR,output="sos"),x,axis=0)
def lp(x,f,o=2): return sosfilt(butter(o,f,"low",fs=SR,output="sos"),x,axis=0)
def hp(x,f,o=2): return sosfilt(butter(o,f,"high",fs=SR,output="sos"),x,axis=0)
def pan(x,p): a=(p+1)*np.pi/4; return np.stack([x*np.cos(a),x*np.sin(a)],1).astype(np.float32)
def add(b,x,t,g=1.0,p=0.0):
    if x.ndim==1: x=pan(x,p)
    i=int(t*SR); 
    if i<0: x=x[-i:]; i=0
    n=min(len(x),N-i); 
    if n>0: b[i:i+n]+=x[:n]*g
def env(n,a,r): e=np.ones(n,np.float32); a=min(int(a*SR),n//2); r=min(int(r*SR),n//2); e[:a]=np.sin(np.linspace(0,np.pi/2,a))**2; e[n-r:]=np.cos(np.linspace(0,np.pi/2,r))**2; return e
def ir(T,bright=6000,pre=.01,seed=0):
    r=np.random.default_rng(seed); n=int(T*1.2*SR); t=np.arange(n)/SR; x=r.normal(0,1,(n,2))*np.exp(-6.9*t/T)[:,None]; x=hp(lp(x,bright),180); x=np.vstack([np.zeros((int(pre*SR),2)),x]); return x/np.sqrt((x**2).sum(0)).mean()
def rev(x,h): 
    if x.ndim==1: x=pan(x,0)
    return np.stack([fftconvolve(x[:,c],h[:,c]) for c in (0,1)],1).astype(np.float32)
def slow(n,rate,seed,lo=0.,hi=1.):
    r=np.random.default_rng(seed); k=int(n/SR*rate)+4; return (lo+(hi-lo)*np.interp(np.arange(n)/SR*rate,np.arange(k),r.random(k))).astype(np.float32)
# ------------------------------------------------ dialogue
ROOM=dict(dry=(ir(.5,5000),.05),hall=(ir(2.6,4200,.03,1),.30),street=(ir(.7,5500,.012,2),.16),room=(ir(.9,3800,.012,3),.18),mountain=(ir(3.6,3200,.09,4),.55))
PANS=dict(T=.12,Y1=-.28,Y2=.30,C=.15)
vo=bus()
for _,_,_,ls in SCENES:
    for id,sp,tx,_ in ls:
        x,sr=sf.read(f"{W}/vo/{id}.wav"); x=resample_poly(x,2,1); x=hp(x,75)
        x=x+.22*bp(x,2500,6500)                                 # presence
        if sp in("Q","N"): x=x+.18*bp(x,110,240)                # warmth
        if sp=="C": x=hp(x,260)*1.0
        e=np.sqrt(np.maximum(lp(x**2,12),0)+1e-9); x=x*np.minimum(1,(.09/np.maximum(e,.012))**.35)   # gentle levelling
        act=np.abs(x)>.02; x=x/np.sqrt((x[act]**2).mean())*.105
        h,wet=ROOM[CAST[sp]["room"]]; p=PANS.get(sp,0); d=pan(x,p)*(.9 if sp=="C" else 1); add(vo,d,T0[id]); add(vo,rev(d,h),T0[id],wet)
        if sp=="C":
            for k,(dl,g,pp) in enumerate(((.42,.32,-.7),(.86,.17,.7),(1.4,.09,-.3))): add(vo,pan(lp(x,2600-k*600),pp),T0[id]+dl,g)
# ------------------------------------------------ sfx generators
def noise(d,s=0): return np.random.default_rng(s).normal(0,1,int(d*SR)).astype(np.float32)
def wind(d,s=0,f=420,strong=1.0):
    n=int(d*SR); o=[]
    for c in (0,1):
        x=noise(d,s*10+c); g1=slow(n,.35,s*7+c)**1.5; a=bp(x,f*.35,f)*g1*1.6; b=bp(x,f*1.3,f*2.4)*slow(n,.6,s*7+5+c)**2.5*.8; o.append(a+b+lp(x,130)*.7*slow(n,.3,s+9))
    return np.stack(o,1).astype(np.float32)*.16*strong*env(n,1.2,1.2)[:,None]
def step(s,soft=1): d=.16; x=noise(d,s); t=np.arange(len(x))/SR; return (bp(x,260,1700)*np.exp(-t*34)*.5+bp(x,1800,5200)*np.exp(-((t-.03)/.022)**2)*.16)*soft
def march(b,t0,t1,rate,g,s=0):
    r=np.random.default_rng(s); t=t0
    while t<t1: k=np.clip((t-t0)/1.2,0,1)*np.clip((t1-t)/1.2,0,1); add(b,step(int(r.integers(1e6))),t+r.normal(0,.05),g*k*r.uniform(.5,1),r.uniform(-.9,.9)); t+=1/rate*r.uniform(.6,1.4)
def bell(f=1900,s=0): t=np.arange(int(.9*SR))/SR; return sum(np.sin(2*np.pi*f*m*t+i)*a*np.exp(-t*d) for i,(m,a,d) in enumerate(((1,.5,7),(2.76,.28,11),(5.4,.14,19))))*.3
def bells(b,t0,t1,g,s=0):
    r=np.random.default_rng(s); t=t0
    while t<t1: k=np.clip((t-t0)/1,0,1)*np.clip((t1-t)/1,0,1); add(b,bell(r.choice([1500,1780,2100])),t,g*k*r.uniform(.4,1),r.uniform(-.7,.7)); t+=r.uniform(.35,1.5)
def groan(s=0,f=92,d=1.5):   # camel
    n=int(d*SR); t=np.arange(n)/SR; r=np.random.default_rng(s); f0=f*(1+.28*np.sin(np.pi*t/d))*(1+.03*slow(n,24,s,-1,1)); ph=np.cumsum(f0)/SR; x=2*(ph%1)-1; x=x*(1+.6*np.sin(2*np.pi*27*t))+r.normal(0,.25,n); return (bp(x,280,620)+.6*bp(x,850,1500))*env(n,.18,.5)*.3
def fire(d,s=0):
    n=int(d*SR); r=np.random.default_rng(s); x=bp(noise(d,s),90,480)*.16*slow(n,5,s,.5,1)
    for _ in range(int(d*11)): i=r.integers(0,n-2000); m=r.integers(120,900); x[i:i+m]+=r.normal(0,1,m)*np.exp(-np.arange(m)/m*5)*r.uniform(.05,.4)
    return hp(x,80)*env(n,1,1)
def crickets(d,s=0):
    n=int(d*SR); t=np.arange(n)/SR; o=0
    for k,(f,rt) in enumerate(((4300,2.3),(4750,1.7),(3900,2.9))): o=o+np.sin(2*np.pi*f*t)*(np.sin(2*np.pi*26*t)>0)*np.clip(np.sin(2*np.pi*rt*t+k)*4,0,1)*slow(n,.4,s+k)
    return lp(o,6500)*.035*env(n,1.5,1.5)
def birdsong(d,s=0,dens=1.6):
    n=int(d*SR); x=np.zeros(n); r=np.random.default_rng(s)
    for _ in range(int(d*dens)):
        i=r.integers(0,max(1,n-SR)); f=r.uniform(2300,4600)
        for k in range(r.integers(2,6)):
            m=int(r.uniform(.04,.1)*SR); t=np.arange(m)/m; j=i+int(k*.12*SR)
            if j+m<n: x[j:j+m]+=np.sin(2*np.pi*np.cumsum(f*(1+r.uniform(-.25,.3)*t))/SR)*np.sin(np.pi*t)*r.uniform(.2,1)
    return x*.07
def rain(d,s=0): n=int(d*SR); o=[bp(noise(d,s+c),700,7500)*.20+bp(noise(d,s+5+c),150,600)*.12+hp(noise(d,s+8+c),2500)*(noise(d,s+20+c)>3.1)*2.2 for c in (0,1)]; return np.stack(o,1).astype(np.float32)*env(n,2.0,2.0)[:,None]
def thunder(d=6,s=0): n=int(d*SR); t=np.arange(n)/SR; x=noise(d,s); return lp(lp(x,110)*(np.exp(-t*.75)*slow(n,7,s,.2,1))*4.2+bp(x,150,900)*np.exp(-t*5)*.7,1500)*np.minimum(1,t*30)*env(n,.005,2)
def water(d,s=0,f=1.0):
    n=int(d*SR); x=np.zeros(n); r=np.random.default_rng(s)
    for _ in range(int(d*42)):
        m=int(r.uniform(.02,.07)*SR); i=r.integers(0,n-m); t=np.arange(m)/SR; f0=r.uniform(500,1700)*f; x[i:i+m]+=np.sin(2*np.pi*(f0*t+f0*4*t*t))*np.exp(-t*70)*np.minimum(1,t*600)*r.uniform(.1,.7)
    return x*.16
def rush(d,s=0): n=int(d*SR); return np.stack([bp(noise(d,s+c),350,4200)*slow(n,6,s+c,.7,1) for c in (0,1)],1)*.13*env(n,1.4,1.5)[:,None]
def whoosh(d=1.6,s=0,f=700): n=int(d*SR); t=np.linspace(0,1,n); return (bp(noise(d,s),f*.4,f*1.6)+.5*bp(noise(d,s+1),f*1.6,f*4)*t)*np.sin(np.pi*t)**2*.30
def thud(f=70,d=.5,s=0): t=np.arange(int(d*SR))/SR; return np.sin(2*np.pi*(f*t+f*.35*(1-np.exp(-t*30))/30*2))*np.exp(-t*11)*.8+lp(noise(d,s),700)*np.exp(-t*45)*.6
def coin(s): r=np.random.default_rng(s); t=np.arange(int(.35*SR))/SR; f=r.uniform(3200,5200); return sum(np.sin(2*np.pi*f*m*t)*a for m,a in((1,.5),(1.52,.35),(2.31,.2)))*np.exp(-t*r.uniform(14,30))*.16
def murmur(d,s=0):     # crowd bed from the film's own cast, scrambled beyond intelligibility
    n=int(d*SR); r=np.random.default_rng(s); o=np.zeros((n+SR*2,2),np.float32); src=[resample_poly(sf.read(f"{W}/vo/{i}.wav")[0],2,1) for i in("m2","m3","e2","a3","k2","r2","p1")]
    for _ in range(int(d*7)):
        x=src[r.integers(len(src))]; m=int(r.uniform(.35,.8)*SR); i=r.integers(0,len(x)-m); y=x[i:i+m][::-1 if r.random()<.5 else 1]*env(m,.1,.12); y=resample_poly(y,int(r.integers(85,118)),100); j=r.integers(0,n); k=min(len(y),len(o)-j); o[j:j+k]+=pan(y[:k],r.uniform(-.9,.9))
    return lp(rev(o[:n],ROOM["street"][0])[:n]*.5+o[:n]*.25,1900)*.5*env(n,1,1)[:,None]
fx=bus(); A=lambda s:SC[s][0]; Z=lambda s:SC[s][1]
def bed(x,s,g,t=None): add(fx,x,(A(s) if t is None else t)-.5,g)
L_=lambda a,b:b-a+1.0
bed(wind(L_(*SC["open"]),1,380),"open",.9); bed(crickets(L_(*SC["open"]),1),"open",.7); march(fx,A("open"),Z("open"),7,.16,1); bells(fx,A("open")+1,Z("open"),.05,1); add(fx,groan(1),2.2,.10,-.5)
bed(murmur(L_(*SC["market"]),1),"market",.55); bed(birdsong(L_(*SC["market"]),2),"market",.5); bells(fx,A("market"),Z("market"),.07,2); add(fx,groan(2),A("market")+.9,.22,.5); add(fx,groan(5,80),T1["m3"]+.2,.2,.6)
bed(fire(L_(*SC["map"]),1),"map",.35); bed(wind(L_(*SC["map"]),2,300),"map",.45); add(fx,whoosh(2.2,1,450),A("map")-.7,.8); add(fx,thunder(6,3),T0["p1"]+1.6,.40)
for k in range(3): add(fx,thud(62,.6,k),T0["p1"]+1.7+k*.5,.35)
for i in range(26): add(fx,step(900+i),T0["p2"]+3.6+i*.30,.13,.4-i*.03)
bed(wind(L_(*SC["harvest"]),3,520),"harvest",.65); bed(bp(noise(L_(*SC["harvest"]),77),2500,7000)*slow(int(L_(*SC["harvest"])*SR),.5,3)**2*.03,"harvest",1); march(fx,T0["h2"]-2.5,T0["h2"]+1.5,8,.18,5); bed(birdsong(L_(*SC["harvest"]),9,.6),"harvest",.35)
n=int(L_(*SC["harvest"])*SR); t=np.arange(n)/SR; bed(np.sin(2*np.pi*5200*t)*(.5+.5*np.sin(2*np.pi*48*t))*slow(n,.3,8)**2*.012*env(n,2,2),"harvest",1)   # cicada heat
bed(crickets(L_(*SC["giving"]),4),"giving",.5); bed(fire(L_(*SC["giving"]),5),"giving",.22); bed(murmur(L_(*SC["giving"]),6),"giving",.20)
for l,o in (("g1",2.0),("g1",2.5),("g1",3.0),("g1",3.6),("g2",.8),("g2",1.1),("g2",1.4),("g2",1.7),("g2",2.0),("g2",2.3)): add(fx,thud(88,.35,int(o*10)),T0[l]+o+.44,.32,-.3); add(fx,step(int(o*99)),T0[l]+o+.44,.5,-.3)
r=np.random.default_rng(7)
for i in range(150): add(fx,coin(i),T0["g4"]+.5+.5+r.uniform(0,2.6),.22*r.uniform(.4,1),r.uniform(.1,.6))
add(fx,step(5,1.5),T0["g5"]+2.5,.8,-.3)
cut=T1["e4"]+.7
add(fx,wind(cut-A("excuses")+1,5,260),A("excuses")-.5,.35); add(fx,water(cut-A("excuses")+1,3)*.6,A("excuses")-.5,.35); d=T1["e4"]-T0["e4"]+3; add(fx,fire(d,9)*2.2+lp(noise(d,9),160)*.5*env(int(d*SR),1.4,1.4),T0["e4"]-1,.8); add(fx,whoosh(2,4,300),T0["e4"]-1.4,.8)
add(fx,wind(L_(cut,Z("excuses")),6,330),cut-.5,.9); march(fx,T1["e5"]-.8,Z("excuses"),4.5,.26,8)
m1=T0["a2"]-.4; m2=T1["a3"]+.6; add(fx,wind(L_(A("march"),m1),7,520),A("march")-.5,.8); march(fx,A("march"),m1,16,.34,9); bells(fx,A("march"),m1,.12,4); [add(fx,groan(10+i,80+9*i),A("march")+.6+i*2.7,.26,(-.6,.5,-.1)[i]) for i in range(3)]; add(fx,murmur(m1-A("march"),12),A("march"),.18)
add(fx,birdsong(L_(m1,m2),12,2.2),m1-.5,.6); add(fx,water(L_(m1,m2),5),m1-.5,.5); add(fx,wind(L_(m1,m2),9,700)*.5,m1-.5,.5); add(fx,wind(3.2,19,800,1.6),m2-2.2,.9)
add(fx,wind(L_(m2,Z("march")),8,600),m2-.5,1.0); [add(fx,step(700+i),m2+1+i*.42,.10+i*.014,.1) for i in range(int((Z("march")-m2-1)/.42))]; bells(fx,m2+3,Z("march"),.05,8)
bed(wind(L_(*SC["hijr"]),10,240,1.5),"hijr",1.25); march(fx,A("hijr"),T0["j2"]+4,8,.18,10); march(fx,T0["j2"]+4,Z("hijr"),15,.24,11)
for i in range(5): add(fx,rev(step(300+i,1.5),ROOM["mountain"][0]),A("hijr")+1+i*3.1,.35,(-.8,.7)[i%2])
bed(wind(T0["r4"]-A("rain")+2,11,620,1.2),"rain",1.0); f=T0["r3"]+5.6; add(fx,thunder(7,1),f+.25,.95); add(fx,thunder(7,2),T0["r4"]+2.8,1.0); add(fx,thunder(6,6),T0["r3"]+3.0,.35); add(fx,rain(Z("rain")-T0["r4"]+2.2,1),T0["r4"]-.3,1.0); add(fx,murmur(4.5,31),T0["r4"]+.6,.35)
bed(birdsong(L_(*SC["spring"]),20,1.6),"spring",.55); bed(water(L_(*SC["spring"]),21,1.2),"spring",.55); add(fx,rush(Z("spring")-T0["s2"]-2.6,3),T0["s2"]+3.1,.95); add(fx,whoosh(2.4,8,900),T0["s2"]+2.7,.6); add(fx,birdsong(Z("spring")-T0["s3"]-1,23,3.0),T0["s3"]+1.5,.6)
h1=T0["z2"]-.2; add(fx,wind(L_(A("horizon"),h1),12,360),A("horizon")-.5,1.0); add(fx,fire(L_(A("horizon"),h1),14),A("horizon")-.5,.4)
for i in range(3): add(fx,crickets(1.7,30+i),A("horizon")+3.0+i*1.55,.8)
for n_ in range(20): add(fx,thud(150,.12,n_),T0["z1"]+1.7+n_*.19,.07)
add(fx,wind(L_(h1,Z("horizon")),13,300),h1-.5,.4); add(fx,birdsong(L_(h1,Z("horizon")),33,.9),h1-.5,.4)
for o in (1.6,1.95,2.3): add(fx,whoosh(.9,int(o*10),1600),h1+.2+o,.3)
for i,o in enumerate((4.0,4.8,5.45)): add(fx,thud(74,.45,i),T0["z2"]+o+.2,.75,(-.4,0,.4)[i])
bed(wind(L_(*SC["return"]),15,420),"return",.6); march(fx,A("return"),Z("return"),13,.26,14); bells(fx,A("return"),Z("return"),.12,9); bed(birdsong(L_(*SC["return"]),41,1.4),"return",.45); add(fx,groan(22),A("return")+1,.2,-.6)
km=murmur(Z("return")-T0["t3"]+1.6,44); km=resample_poly(km,2,3,axis=0)*1.6; add(fx,km,T0["t3"]-1,.7); march(fx,T0["t3"]-1.2,Z("return"),18,.28,15)
bed(wind(L_(*SC["kaab"]),16,230),"kaab",.9); bed(crickets(L_(*SC["kaab"]),50),"kaab",.35)
for i in range(7):
    for k in range(9):
        t_=A("kaab")+1.0+i*3.7+k*.5
        if t_<Z("kaab"): add(fx,rev(step(1200+i*9+k,1.2),ROOM["room"][0]),t_,.26*np.sin(np.pi*(k+.5)/9),(-.8+1.6*k/8)*(1 if i%2 else -1))
bed(wind(L_(*SC["dawn"]),17,330),"dawn",.45); add(fx,birdsong(L_(*SC["dawn"])+0,52,2.4)*np.clip(np.linspace(.2,2,int(L_(*SC["dawn"])*SR)),0,1),A("dawn")-.5,.75)
r=np.random.default_rng(3)
for i in range(70): add(fx,bp(noise(.07,i),500,2600)*np.hanning(int(.07*SR)),T0["d2"]+.05+r.gamma(2,.5),.22*r.uniform(.3,1),r.uniform(-.8,.9))
bed(wind(L_(*SC["close"]),18,340),"close",1.0); march(fx,A("close"),A("close")+12,5,.10,17)
# ------------------------------------------------ score: wordless hum choir + daff
def hum(f,d,s=0,vow=(420,900,2400)):
    n=int(d*SR); t=np.arange(n)/SR; r=np.random.default_rng(s); o=np.zeros((n,2))
    for v in range(5):
        vib=1+.004*np.sin(2*np.pi*r.uniform(4.4,5.6)*t+r.uniform(0,6))*np.clip(t/2,0,1)+.003*slow(n,1.5,s*9+v,-1,1); ph=2*np.pi*np.cumsum(f*(1+r.normal(0,.0022))*vib)/SR; x=sum(np.sin(k*ph)/k**1.15 for k in range(1,13) if k*f<5000)
        o+=pan(x+.08*r.normal(0,1,n),r.uniform(-.8,.8))
    y=bp(o,vow[0]*.6,vow[0]*1.5)+.35*bp(o,vow[1]*.8,vow[1]*1.25)+.08*bp(o,vow[2]*.8,vow[2]*1.2)+.35*lp(o,240); return y*.05*env(n,min(2.2,d/3),min(2.6,d/3))[:,None]
def daff(dum=True,s=0):
    t=np.arange(int(.7*SR))/SR; x=noise(.7,s)
    return (np.sin(2*np.pi*(92*t-1.2*np.exp(-t*28)))*np.exp(-t*8)*.9+bp(x,200,900)*np.exp(-t*40)*.5) if dum else (bp(x,900,3800)*np.exp(-t*48)*.55+np.sin(2*np.pi*260*t)*np.exp(-t*36)*.3)
mu=bus(); D3=146.83; st=lambda k:D3*2**(k/12)
def pad(t0,t1,notes,g,ov=1.6,vow=(420,900,2400)):
    for i,k in enumerate(notes): add(mu,hum(st(k),t1-t0+2*ov,int(t0*7)+i,vow),t0-ov,g*(.9 if i==0 else .62))
def prog(t0,t1,ch,g,**k):
    d=(t1-t0)/len(ch)
    for i,c in enumerate(ch): pad(t0+i*d,t0+(i+1)*d,c,g,**k)
AH=(720,1150,2700); s_=lambda n:SC[n]
def groove(t0,t1,bpm,g,pat="D.tkD.k.",fade=1.5):
    q=60/bpm/2; i=0; t=t0
    while t<t1:
        c=pat[i%len(pat)]; k=min(1,(t-t0)/fade+.15)*min(1,(t1-t)/fade)
        if c!=".": add(mu,daff(c=="D",i),t+np.random.default_rng(i).normal(0,.006),g*k*{"D":1,"t":.55,"k":.36}[c]*(.9+.2*((i*7)%5)/5),{"D":0,"t":-.25,"k":.25}[c])
        i+=1; t+=q
prog(.8,Z("open"),[(-12,-5,0),(-12,-4,3),(-12,-5,0,7)],.9); groove(T1["o3"]-.2,Z("open")+.4,84,.42); add(mu,thud(48,1.4),T1["o3"]+1.4,.9)
prog(*s_("market"),[(-12,0),(-11,1),(-12,0)],.42); groove(A("market")+.5,Z("market"),96,.13,"D.k.tk.k")
prog(*s_("map"),[(-12,-11),(-12,-5),(-12,-7),(-12,-5,0)],.8); groove(T0["p2"]+3,Z("map"),88,.33)
prog(*s_("harvest"),[(-12,-5),(-14,-7),(-12,-4),(-12,-5,3)],.6)
prog(A("giving"),T0["g3"]-.6,[(-12,-5),(-9,-2,3)],.55); prog(T0["g3"]-.6,Z("giving"),[(-12,0,7),(-9,3,7),(-7,0,5),(-12,-5,0)],.72,vow=AH)
prog(A("excuses"),T0["e4"]-.6,[(-12,-11)],.35); prog(T0["e4"]-.6,cut,[(-24,-12,-11,-6)],1.1); prog(cut,Z("excuses"),[(-12,-5,3),(-14,-7,2),(-16,-4,0)],.75,vow=AH)
prog(A("march"),m1,[(-12,-5,0),(-14,-7,2)],.8); groove(A("march")+.2,m1,92,.5); prog(m1,m2,[(-9,-2,3),(-7,0,5),(-12,-11)],.42); prog(m2,Z("march"),[(-12,-5),(-9,3,7),(-7,0,5)],.6,vow=AH); groove(T0["a4"]+1,Z("march"),92,.2,"D...k.t.")
prog(*s_("hijr"),[(-24,-12,-11),(-23,-11,-6),(-24,-12,-5)],.95)
prog(A("rain"),T0["r3"],[(-12,-11)],.55); prog(T0["r3"],T0["r4"],[(-12,-5,3),(-14,-2,5)],.75,vow=AH); prog(T0["r4"],Z("rain"),[(-12,0,4,7)],.95,vow=AH)
prog(A("spring"),T0["s2"]+3,[(-12,-5,0)],.5); prog(T0["s2"]+3,Z("spring"),[(-12,0,4,7),(-7,0,5,9),(-12,4,7,12)],.75,vow=AH)
prog(*s_("horizon"),[(-12,-5),(-14,-7),(-12,0,4),(-7,0,5)],.55)
prog(*s_("return"),[(-12,0,4),(-7,0,5),(-5,2,7),(-12,0,4,7)],.7,vow=AH); groove(A("return")+.5,T0["t2"]-.5,96,.3); groove(T0["t3"]-1.2,Z("return")+.3,104,.5,"D.tkDDtk")
prog(*s_("kaab"),[(-12,-5),(-12,-9),(-14,-11),(-16,-9),(-17,-12,-11)],.62)
prog(A("dawn"),T0["d2"],[(-12,-5)],.45); prog(T0["d2"],Z("dawn"),[(-12,0,4,7),(-7,0,5,9),(-5,2,7,11),(-12,4,7,12)],.95,vow=AH); add(mu,thud(50,1.5),T0["d2"],.6)
prog(A("close"),T1["c2"]+1,[(-12,0,4),(-15,-3,0),(-7,0,5),(-12,-5,0,7)],.7,vow=AH); prog(T1["c2"]+1,TOTAL-.5,[(-12,0,7,12)],.8); groove(T1["c2"]+1.6,TOTAL-2.5,84,.25)
mu=mu+rev(mu,ir(3.2,3600,.03,9))[:N]*.42
for k,x in (("vo",vo),("fx",fx),("mu",mu)): np.save(f"{OUT}/raw_{k}.npy",x.astype(np.float32))
