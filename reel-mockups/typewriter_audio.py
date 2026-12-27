"""Typewriter reel score. The machine is the drum kit: every strike comes from the picture's own cue sheet."""
import audio
audio.KIT_END=43; audio.KIT_GAP=(32.7,33)
from sfx_kit import *
from type_plan import L,hits,CUTS,GAP as CUTGAP
def n_(d): return r.standard_normal(int(d*SR))
for _m in(mu,fx): _m.add=(lambda f:lambda x,b,*k:f(x,max(0.,b),*k))(_m.add)   # nothing may start before frame 0
def modes(d,fs,ds,gs): t=T(d);return sum(g_*np.sin(2*np.pi*f*t+r.random()*6)*np.exp(-t/q) for f,q,g_ in zip(fs,ds,gs))
# ---------- the machine ----------
def strike(b,g=1.,p=0.,size=1.,esc=True):
    v=1+.07*(r.random()-.5);g=g*(.88+.24*r.random())
    t=T(.06);fx.add((np.sin(2*np.pi*140*v*t)*np.exp(-t/.014)+bp(n_(.06),500,1800)*np.exp(-t/.006)*.5),b-.034/B,.20*g,p,.03)              # key bottoms out
    fx.add(fade(bp(n_(.028),2500,7000)*np.linspace(0,1,int(.028*SR))**2),b-.03/B,.10*g,p,.02)                                           # typebar in the air
    d=.16;t=T(d);x=bp(n_(d),1500,9000)*np.exp(-t/.0016)*1.5+bp(n_(d),500,2400)*np.exp(-t/.0065)*1.1                                       # slug through ribbon into paper
    x+=modes(d,np.array([1130,1870,2960,4310])*v,(.016,.011,.008,.005),(.34,.26,.2,.12))+modes(d,np.array([205,330])*v,(.030*size,.018),(.95*size,.5))
    fx.add(np.tanh(1.5*x)*.8,b,.62*g,p,.13)
    fx.add(modes(.4,np.array([610,944,1523])*v,(.10,.07,.05),(.05,.035,.02)),b,.55*g,-p*.6,.35)                                           # frame rings on
    if esc: t=T(.03);fx.add(bp(n_(.03),2800,7500)*np.exp(-t/.0018)+.5*np.sin(2*np.pi*3300*v*t)*np.exp(-t/.003),b+.030/B,.26*g,p+.1,.05)   # escapement tick
def slam(b,g=1.): strike(b,1.3*g,0,2.2);fx.add(impact(.55),b,.95*g,0,.28);t=T(.5);fx.add(np.sin(2*np.pi*np.cumsum(52+90*np.exp(-t/.02))/SR)*np.exp(-t/.12),b,.7*g,0,.1)
def bell(b,g=.3,p=.35):
    t=T(2.2);x=sum(a_*np.sin(2*np.pi*f*t)*np.exp(-t/q) for f,a_,q in((2349,1,.55),(2353.5,.6,.5),(6312,.42,.16),(11800,.16,.05),(4698,.12,.3)));fx.add(x*np.minimum(1,t/.0006)+bp(n_(2.2),4000,12000)*np.exp(-t/.001)*.5,b,g,p,.45)
def ratchet(b,n,step,g=.3,p=.3,up=0):
    for q in range(n): t=T(.03);f=(1500+up*q*60)*(1+.05*r.random());fx.add(bp(n_(.03),f,f*3)*np.exp(-t/.0028)+.5*np.sin(2*np.pi*f*.55*t)*np.exp(-t/.005),b+q*step,g*(.8+.4*r.random()),p,.08)
def carriage(b,d=.30,g=1.):                                          # lever, zip across, hard stop
    ratchet(b,2,.045,.42*g,-.6);n=int(d*B*SR);t=np.arange(n)/SR;f=np.linspace(38,75,n);pan=np.linspace(-.7,.7,n);z=bp(r.standard_normal(n),700,4200)*(.25+np.maximum(0,np.sin(2*np.pi*np.cumsum(f)/SR))**6)*np.sin(np.pi*np.linspace(.08,1,n))**.6
    for s in(-1,1): fx.add(fade(z*np.clip(.5+.5*s*pan,0,1)),b+.06,.62*g,s*.9,.10)
    e=b+.06+d;t=T(.2);fx.add(np.sin(2*np.pi*np.cumsum(88+90*np.exp(-t/.012))/SR)*np.exp(-t/.04)+modes(.2,(260,470,1240),(.03,.022,.012),(.5,.3,.2))+bp(n_(.2),900,4500)*np.exp(-t/.004),e,.80*g,.35,.16)
def paperzip(b,d,g=.5,up=1): n=int(d*B*SR);x=bp(r.standard_normal(n),900,7000)*np.repeat(r.random(n//120+1)**2,120)[:n]*np.sin(np.pi*np.linspace(.05,1,n))**.5;wide(fade(x),b,g,.12);ratchet(b,max(3,int(d/.028)),.028,.30,.6,up)
# ---------- MUSIC: a small room, upright bass, brushes, vibraphone. D minor ----------
CH=[(38,(53,57,60,64)),(43,(53,58,62,65)),(45,(55,58,61,64)),(38,(53,57,60,65))]                                  # Dm9 Gm7 A7b9 Dm
WALK=[(0,7,10,12),(0,3,7,10),(0,4,7,1),(0,-2,-5,-1)]
def bass(m,b,g=.5,d=.34): t=T(1.);f=hz(m);x=sum(np.sin(2*np.pi*f*h*t*(1+.0006*h*h))*np.exp(-t*h**.7/d)/h**1.25 for h in range(1,8));mu.add(fade((x+bp(n_(1.),300,1400)*np.exp(-t/.006)*.5)*np.minimum(1,t/.004)),b,g,-.05,.07)
def vib(m,b,g=.12,p=0,d=.9): t=T(2.4);f=hz(m);mu.add(fade((np.sin(2*np.pi*f*t)+.22*np.sin(2*np.pi*3.98*f*t)*np.exp(-t/.12)+.05*np.sin(2*np.pi*9.8*f*t)*np.exp(-t/.03))*(1+.28*np.sin(2*np.pi*5.3*t))*np.exp(-t/d)*np.minimum(1,t/.002),.001,.1),b,g,p,.5)
def brush(b,g=.2,l=.2): n=int(l*SR);x=bp(r.standard_normal(n),1800,8500)*np.sin(np.pi*np.linspace(0,1,n)**.5);mu.add(x,b,g,.25,.12)
def tap(b,g=.4): t=T(.14);mu.add(bp(n_(.14),900,6500)*np.exp(-t/.022)+.5*np.sin(2*np.pi*185*t)*np.exp(-t/.02),b,g,-.1,.2)
def ride(b,g=.1): t=T(.6);mu.add(filt(n_(.6),6500,'high')*np.exp(-t/.09)*.5+modes(.6,(3400,4720,6130,7900),(.12,.1,.09,.07),(.1,.09,.08,.06)),b,g,.4,.12)
def band(s,e,g=1.):
    for b in range(s,e):
        j=(b-s)%4;root,vo=CH[((b-s)//4)%4];w=WALK[((b-s)//4)%4][j];bass(root+w,b,.52*g)
        if j==3: bass(root+w,b+.67,.28*g,.16)
        ride(b,.24*g);j%2 and (ride(b+.67,.16*g),tap(b,.34*g));brush(b,.13*g,.24);j in(0,2) and mu.add(kick(),b,.34*g,0,.03)
        if j==0: [vib(m,b+.02*i,.075*g,-.5+.33*i) for i,m in enumerate(vo)]
        if j==2: [vib(m,b+.67+.02*i,.055*g,-.5+.33*i,.4) for i,m in enumerate(vo[1:])]
band(4,28);[bass(38+q,28+q*.25,.45,.14) for q in range(4)];band(33,41,.9)
MEL=[(5.5,74),(5.75,77),(9,81),(9.33,79),(9.67,77),(12.5,74),(14.6,81),(14.9,82),(18,77),(20,79),(23.4,74),(25.8,84),(28,81)]
[vib(m,b,.13,.25*(-1)**i) for i,(b,m) in enumerate(MEL)]
[vib(m,41+i*.09,.13,-.5+.25*i,1.4) for i,m in enumerate((50,57,60,65,69,76))];bass(38,41,.55,.9)
mu.add(filt(n_((END-.2)*B),1600,'low'),0,.004,0,0)
# ---------- SFX ----------
pan=lambda l,j:-.6+1.2*(j+.5)/max(8,len(l['t']))
paperzip(-.0,.01,.01)
last={}
for b,i,j,c in hits:
    l=L[i]
    if l['k']=='slam': slam(b,1.15 if l['r'] else 1);continue
    big=l['p']>=1;small=l['p']<.4
    strike(b,1.25 if big else .62 if small else 1.0+.12*(j==0),pan(l,j)*(.4 if big else 1),1.7 if big else .7 if small else 1.1)
    if big: fx.add(impact(.35),b,.75,0,.2);t=T(.12);fx.add(fade(np.sin(2*np.pi*1000*t)),b,.05,0,.2)
for i,l in enumerate(L):
    if l['k']=='art':                                                # a whole row at machine-gun speed
        for q in range(4): strike(l['b']+q*.031,.34+.05*(q==0),-.6+.4*q,.5,False)
        ratchet(l['b']+.1,1,.02,.3,.6)
    if i and l['k']!='slam' and L[i-1]['k']!='slam':
        lead=.03 if l['k']=='art' and L[i-1]['k']=='art' else .42
        if lead>.1:
            far=l['y']-L[i-1]['y']>4;carriage(l['b']-lead,.24,.95 if l['p']>.4 or far else .7)
            if far: paperzip(l['b']-lead,.34,.55)
for b in(5.12,7.42,8.9,14.4,19.9,25.68): bell(b,.14)
bell(34.92,.12);bell(39.2,.30);bell(39.2+.5,.10,-.4)
# on air: relay, hum, triple bell
[bell(28.4+q*.125,.26-.03*q,.35*(-1)**q) for q in range(4)];ratchet(26.1,3,.05,.5,0)
# montage: the frenzy. Every cut has its own piece of hardware on top of a rolling typist
q=29.
while q<CUTGAP-.01: strike(q,.52+.28*((q-29)/3.7),-.7+1.4*r.random(),.8,False);q+=.125
n=int((CUTGAP-29)*B*SR);x=nsweep(n/SR,300,7000,.8)*np.linspace(0,1,n)**3;wide(fade(x,.05,.004),29,.42,.2);t=np.arange(n)/SR;u=t/t[-1];wide(sum(np.sin(2*np.pi*np.cumsum(f*2**(u*1.5))/SR) for f in(73.4,110,155.6))*u**2.2*.4,29,.30,.2)
for k,b in enumerate(CUTS):
    fx.add(impact(.22+.03*k),b,.72,0,.14)
    if k in(0,8): [strike(b+z*.06,.8,-.5+.3*z) for z in range(3)]
    if k in(1,7,10): paperzip(b,.16,.7)
    if k in(3,5,9): strike(b,1.5,0,2.4)
    if k==2: ratchet(b,7,.05,.5,.2,1)
    if k==4: ratchet(b,8,.04,.4,-.4);wide(fade(nsweep(.18,500,2600,.5)),b,.3)
    if k==6: bell(b,.5,0);bell(b+.12,.4,0)
t=T(.10);fx.add(fade(np.sin(2*np.pi*np.cumsum(95*np.exp(-t/.05))/SR)*np.exp(-t/.03)),CUTGAP,.5,0,0)
# last page: three slams, then the signature line; the sheet is pulled
[wide(glass(m,1.6),34+z*.08,.07,.8) for z,m in enumerate((74,77,81,86))]
paperzip(41.72,.62,1.0);t=T(.6);wide(fade(nsweep(.42,500,6500,.5)),41.8,.55,.25);strike(42.42,.9,0,2.)
master('typewriter',([0,28.9,29,32.6,33,41,43],[1.3,1.3,.95,.85,1.2,1.3,1.3]))
