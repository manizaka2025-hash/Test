"""Synthesises the ad soundtrack: variation 2, 38 s, 120 BPM, circular so it loops. Writes stems + mix."""
import numpy as np, wave
SR=48000; T=38; N=SR*T; rng=np.random.default_rng(7)
mus=np.zeros((N,2)); sfx=np.zeros((N,2)); rev={'m':np.zeros((N,2)),'s':np.zeros((N,2))}
def tt(d): return np.arange(int(d*SR))/SR
HOLD=[(3.76,1.5),(5.6,1.5),(6.77,1),(7.27,1),(8.26,1),(10.85,3),(14.6,2),(16.7,1.5),(17.7,.5),(18.7,1)]
def add(bus,t,x,g=1,pan=0,send=0,real=False):
    if bus=='s' and not real: t+=sum(d for s,d in HOLD if t>s)   # effects are written in story time
    i=(int(round(t*SR))+np.arange(len(x)))%N
    st=np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)*g*1.2
    np.add.at({'m':mus,'s':sfx}[bus],i,st)
    if send: np.add.at(rev[bus],i,st*send)
def band(x,lo,hi):
    f=np.fft.rfftfreq(len(x),1/SR); X=np.fft.rfft(x)
    return np.fft.irfft(X/(1+(f/hi)**4)**.5*((f/lo)**2/(1+(f/lo)**4)**.5 if lo else 1),len(x))
def edge(x,a=.004,r=.02):
    n=int(a*SR);m=int(r*SR);x=x.copy();x[:n]*=np.linspace(0,1,n);x[-m:]*=np.linspace(1,0,m);return x
hz=lambda m:440*2**((m-69)/12)
def keys(m,d=2.2,b=1.):          # soft electric piano
    t=tt(d);f=hz(m);return edge(np.sin(2*np.pi*f*t+b*np.exp(-t*5)*np.sin(2*np.pi*f*2*t))*np.exp(-t*1.7),.005,.2)
def marimba(m):
    t=tt(.7);f=hz(m);return edge(np.sin(2*np.pi*f*t)*np.exp(-t*8)+.3*np.sin(2*np.pi*f*3.93*t)*np.exp(-t*26),.002,.05)
def bass(m,d):
    t=tt(d);f=hz(m);return edge(np.tanh(1.5*np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t))*np.exp(-t*1.5),.006,.05)
def kick():
    t=tt(.35);return edge(np.sin(2*np.pi*(48*t+9*(1-np.exp(-t*28))/2.8))*np.exp(-t*11),.001,.05)
def noise(d): return rng.standard_normal(int(d*SR))
def hat(d=.05): t=tt(d);return edge(band(noise(d),7000,15000)*np.exp(-t*75),.001,.01)
def clap(): t=tt(.2);return edge(band(noise(.2),900,5200)*(np.exp(-t*28)+.6*np.exp(-np.abs(t-.012)*300)),.001,.03)
# ---- music
CH=[(41,[65,69,72,76]),(43,[67,71,74,76]),(40,[64,67,71,74]),(45,[64,67,69,72])]
ORD=[0,1,2,3]*4+[0,2,3]
for bar in range(19):
    t0=bar*2;root,ch=CH[ORD[bar]];full=1<=bar<18 and bar!=16
    for j,(o,g) in enumerate([(0,1),(.75,.6),(1.5,.45)] if full else [(0,1)]):
        for k,m in enumerate(ch): add('m',t0+o+k*.008,keys(m),.075*g,(k-1.5)*.25,.35)
    pat=[0,2,1,3,2,0,3,1]
    for s in range(8):
        if s in(3,6) and bar%2==0: continue
        add('m',t0+s*.25,marimba(ch[pat[s]]+12),.085*(1 if s%2==0 else .65),.45*(-1)**s,.45)
    if full:
        for o,d,m in[(0,.7,root),(.75,.45,root),(1.25,.3,root+12),(1.5,.45,root+7)]: add('m',t0+o,bass(m,d),.2)
        for b in range(4): add('m',t0+b*.5,kick(),.5)
        for b in(1,3): add('m',t0+b*.5,clap(),.13,0,.25)
    if 1<=bar<18:
        for s in range(8): add('m',t0+s*.25,hat(),.10 if s%2 else .045,.3)
# ---- effects
def whoosh(t,d,lo=250,hi=3800,g=.2,p0=0,p1=0,peak=.55,real=False):
    n=int(d*SR);x=noise(d);u=np.arange(n)/n;env=np.where(u<peak,(u/peak)**2.2,((1-u)/(1-peak))**1.6)
    lows=band(x,lo*.5,lo*2);mid=band(x,lo*2,hi*.5);top=band(x,hi*.5,hi*1.6)
    y=(lows+mid*env+1.2*top*env**2)*env;y/=np.abs(y).max();add('s',t,y,g,(p0+p1)/2,.3,real)
def pop(t,f=620,g=.16,pan=0):
    x=tt(.12);add('s',t,edge(np.sin(2*np.pi*(f*x+f*.5*(1-np.exp(-x*60))/60*1.5))*np.exp(-x*38),.001,.02),g,pan,.25)
def tap(t):
    x=tt(.06);add('s',t,edge(band(noise(.06),1200,5000)*np.exp(-x*110)*.5+np.sin(2*np.pi*230*x)*np.exp(-x*70),.001,.01),.26,0,.12)
whoosh(1.75,1.2,g=.2)
for i in range(6): pop(3+i*.08,560*2**([0,2,4,7,9,12][i]/12),.13,[-.4,.4,.4,-.4,-.4,.4][i])
for d,g in((0,.4),(.07,.28)):                                 # shutter
    x=tt(.05);add('s',4+d,edge(band(noise(.05),1800,9000)*np.exp(-x*120),.001,.01),g,0,.15)
whoosh(4.1,.6,400,3000,.11)
for i in range(6): pop(4.72+i*.065,900+i*50,.055)
for t in(5.85,7,7.5,8.5,17,18,19): tap(t)
for t in(5.95,17,18): whoosh(t,.6,500,4000,.08)
whoosh(8.45,1.15,180,3500,.22)
for i,n in enumerate([0,4,7]): pop(9.75+i*.125,620*2**(n/12),.13)
pop(10.125,560,.13);pop(10.25,930,.13)
x=tt(.3);add('s',10.375,edge(np.sin(2*np.pi*(190*x-120*x*x))*np.exp(-x*12),.002,.05),.24,.3,.2)  # must cook
whoosh(10.95,.7,300,2600,.12,.3,.9)
whoosh(11.9,1.1,200,3500,.2)
for i in range(7): pop(12.55+i*.07,430+i*35,.07,(-1)**i*.3)
x=tt(1.);add('s',12.95,edge(sum(a*np.sin(2*np.pi*f*x)*np.exp(-x*d) for f,a,d in((2093,.5,7),(3520,.3,10),(5587,.18,15))),.001,.1),.09,0,.6) # plate
whoosh(14.95,1.1,220,3500,.18)
whoosh(18.95,1.15,140,5000,.32,peak=.8)
x=tt(1.4);add('s',20,edge(np.sin(2*np.pi*(44*x+3*(1-np.exp(-x*18))))*np.exp(-x*3.2),.002,.2),.42)
for k,m in enumerate((77,81,84,88)): add('s',20+k*.05,marimba(m)[:],.11,(k-1.5)*.3,.7)
whoosh(20.25,.9,400,3200,.08);tap(21.5)
whoosh(22.4,1.45,200,3800,.2,peak=.6);pop(23.78,700,.13)
for t in (3.15,4.75,6.85,9.8,11.5,13.1,16.9,18.4,23.65,27.6): whoosh(t,.75,160,1900,.085,real=True)   # camera moves
# ---- circular reverb, sidechain, master
n=int(1.5*SR);t=np.arange(n)/SR
ir=np.zeros((N,2))
for c in(0,1): ir[:n,c]=band(rng.standard_normal(n)*np.exp(-t*4.5),300,6500)
ir/=np.sqrt((ir**2).sum(0))
wet=lambda b:np.fft.irfft(np.fft.rfft(b,axis=0)*np.fft.rfft(ir,axis=0),N,axis=0)
mus+=wet(rev['m'])*.55; sfx+=wet(rev['s'])*.5
mix=mus+sfx; G=10**(-1.5/20)/np.abs(np.tanh(mix*1.25)).max()
def save(name,x):
    with wave.open(name,'wb') as w:
        w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(x,-1,1)*32767).astype('<i2').tobytes())
save('out/v2_mix.wav',np.tanh(mix*1.25)*G); save('out/v2_stem_music.wav',mus*1.1); save('out/v2_stem_sfx.wav',sfx*1.1)
print('stem peaks',np.abs(mus*1.1).max(),np.abs(sfx*1.1).max(),'loop step',np.abs(mix[0]-mix[-1]).max())
