"""Podcast v2 score: a recording booth. Warm keys and a shuffled beat, with booth hardware as the effects."""
from sfx_kit import *
# ---------- building blocks ----------
def button(b,g=1,p=0):                                               # tape-deck key: press, latch, spring
    t=T(.12);n=r.standard_normal(len(t));fx.add(np.sin(2*np.pi*np.cumsum(85+90*np.exp(-t/.012))/SR)*np.exp(-t/.03)+bp(n,500,2600)*np.exp(-t/.007)*.9,b,.7*g,p,.07)
    for d,f,q in((.045,1700,.35),(.075,3100,.18)): t=T(.05);fx.add(bp(r.standard_normal(len(t)),f*.7,f*1.5)*np.exp(-t/.005),b+d/B,q*g,p,.07)
VOW={'uh':(640,1190,2390),'m':(260,1050,2200),'ah':(760,1250,2500),'eh':(560,1750,2500),'oh':(480,850,2400)}
def voice(v,f0,d,fall=.12,end=None):                                 # small formant voice; harmonics shaped by vowel resonances
    t=T(d);f=f0*(1-fall*t/d)*(1+.012*np.sin(2*np.pi*5.5*t));ph=2*np.pi*np.cumsum(f)/SR;mixv=np.clip((t/d-.5)/.15,0,1) if end else np.zeros(len(t));y=np.zeros(len(t))
    for h in range(1,int(4200/f0)):
        w=lambda F:sum(gn/(1+((h*f0-F0)/bw)**2) for F0,gn,bw in zip(F,(1,.55,.22),(85,110,170)))
        y+=np.sin(h*ph)*((1-mixv)*w(VOW[v])+mixv*(w(VOW[end])*.7 if end else 0))/h**.35
    return fade(y/np.abs(y).max(),.02,.05)
def babble(b0,b1,f0,p,g):                                            # muffled talk, no words
    b=b0
    while b<b1-.1:
        d=.07+.08*r.random();fx.add(filt(voice(list(VOW)[r.integers(5)],f0*(.9+.3*r.random()),d,.05),1900,'low'),b,g,p,.1);b+=d/B+.05+.08*r.random()
def fader(b,m,p,g=.2):                                               # slide, then it seats on a pitch
    fx.add(fade(nsweep(.13,900,2800,.4)),b,g*.8,p,.05);t=T(.3);fx.add((np.sin(2*np.pi*hz(m)*t)+.3*np.sin(2*np.pi*3*hz(m)*t))*np.exp(-t/.08)*np.minimum(1,t/.003),b+.17,g,p,.35);key(b+.17,g*1.2,p)
def cup(b,g=.6): t=T(.3);fx.add(filt(r.standard_normal(len(t)),420,'low')*np.exp(-t/.05)*2+np.sin(2*np.pi*70*t)*np.exp(-t/.06),b,g,0,.05)       # headphones close
def plosive(b,g=.8): t=T(.35);fx.add(np.sin(2*np.pi*np.cumsum(34+55*np.exp(-t/.05))/SR)*np.exp(-t/.09)+filt(r.standard_normal(len(t)),260,'low')*np.exp(-t/.06)*1.5,b,g,0,.05)
# ---------- MUSIC ----------
R=58;ch=[0,3,7,10,14];prog=[0,-4,-2,-5]
def chord(b,root,g=.16,d=1.3):
    for i,c in enumerate((0,7,10,15)): mu.add(pluck(root+c,d*.35,'keys'),b+i*.03,g,-.5+.33*i,.45)
def motif(s,e,g,up=0):
    m=[0,None,2,None,3,None,1,2]
    for i in range(int(2*s),int(2*e)):
        d=m[i%8]
        if d is not None: mu.add(pluck(R+prog[(i//16)%4]+ch[d]+up,.2,'keys'),i/2+(.08 if i%2 else 0),g,[-.35,.35][i%2],.3)
def drums(s,e,g=1):
    for b in range(s,e):
        j=(b-s)%4
        if j in(0,2): mu.add(kick(),b,.62*g,0,.02)
        if j==2: mu.add(kick(),b+.58,.35*g,0,.02)
        if j%2: mu.add(filt(clap(),3200,'low'),b,.42*g,.05,.25)
        for q in(0,.58): mu.add(tick(4600,.016),b+q,(.24 if q else .14)*g,.35,.04)
        t=T(.5);f=hz(34+prog[(b//8)%4]);mu.add(filt(np.tanh(1.6*np.sin(2*np.pi*f*t)),600,'low')*np.exp(-t/.22),b+(.58 if j==1 else 0),.30*g,0,.01)
for b in(0,4,8,11): chord(b,R-12+(0 if b<8 else -4))
motif(0,15,.17);chord(15,R-12,.2,3)
drums(20,47,.8);motif(20,47,.17);[chord(b,R-12+prog[(b//8)%4],.13) for b in range(20,47,4)]
for i in range(8): mu.add(kick(),48+i/2,.5)
drums(52,68,1);motif(52,68,.17,12);[chord(b,R-12+prog[(b//8)%4],.17) for b in range(52,68,4)];chord(68,R-12,.2,3);motif(69,72,.12);chord(72,R-12,.16,3)
n=len(T(END*B-.1));mu.add(bp(r.standard_normal(n),250,3500),0,.004,0,0)                           # booth tone
# ---------- SFX ----------
button(0,1.1);[fx.add(fade(np.sin(2*np.pi*f*T(.1))+.25*np.sin(4*np.pi*f*T(.1)),.003,.02),b,.17,.3,.25) for b,f in((.1,880),(.36,1320))];plosive(.02,.6)
for i,b in enumerate(ST):                                            # every new line: button plus a soft booth tone
    if i in(0,18,21,22): continue
    button(b,.75,(-1)**i*.15);t=T(.4);f=hz(70+[0,3,7,10,12][i%5]);fx.add((np.sin(2*np.pi*f*t)+.3*np.sin(6*np.pi*f*t)*np.exp(-t/.03))*np.exp(-t/.09)*np.minimum(1,t/.004),b+.06,.10,.25,.6)
for i,b in enumerate(ST):                                            # soft keys follow the letters
    if TXT[i] and i not in(4,7,10,20,25):
        for j,w in enumerate(TXT[i].split('|')):
            n=min(8,len(w));[key(b+j*.12+q*.3/n,.17,-.45+.9*q/max(1,n-1)) for q in range(n)]
# "cuts": the um and uh are spoken, sliced, and fall away
fx.add(voice('uh',118,.20,.08,'m'),1.02,.42,-.35,.08);fx.add(voice('uh',186,.13,.1),1.27,.36,.35,.08)
fx.add(fade(nsweep(.09,3000,11000,.35)),1.36,.75,0,.1);t=T(.2);fx.add((np.sin(2*np.pi*3140*t)+.6*np.sin(2*np.pi*5230*t))*np.exp(-t/.035),1.4,.16,.2,.4)
wide(fade(sweep(700,120,.17)),1.42,.09,.1);button(1.66,1.0);fx.add(impact(.12),1.66,.5)
for q,m in enumerate((58,65,61,68,63)): fader(2+q*.11,m,-.6+.3*q,.16)
button(3,.4);[fx.add(fade(np.sin(2*np.pi*1980*T(.05)),.002,.01),3.3+q*.17,.10,.2,.2) for q in(0,1)]   # camera finds focus
# "tidy.": eighteen clips snap onto the grid, rising in pitch
wide(fade(nsweep(.9*B,700,3500,.6)*np.sin(np.pi*T(.9*B)/(.9*B))),4.2,.20,.2)
for q in range(9):
    b=4.62+q*.12;m=58+[0,3,5,7,10,12,15,17,19][q];t=T(.18);key(b,.42,-.8+.2*q);key(b+.03,.3,-.8+.2*q);fx.add((np.sin(2*np.pi*hz(m)*t)+.4*np.sin(2*np.pi*2.01*hz(m)*t))*np.exp(-t/.05),b,.20,-.8+.2*q,.35)
fx.add(impact(.22),5.85,.7);button(5.85,1);wide(glass(82),5.87,.15,.7);wide(glass(89),5.99,.09,.7)
# "story": cassette goes in, reels start to turn
button(9.12,.9,-.2);t=T(1.4*B);wh=bp(r.standard_normal(len(t)),500,1700)*(.55+.45*np.sin(2*np.pi*np.cumsum(5+6*t/t[-1])/SR));wide(fade(wh,.1,.2),9.3,.09,.1);[key(9.4+q*.13,.13,.3) for q in range(11)]
# "arc": the needle swings up the dial, ratcheting, overshoots, settles
for q in range(22):
    u=q/21;b=11.05+.62*u**1.6;key(b,.16+.14*u,-.8+1.6*u)
t=T(1.7*B);u=t/t[-1];ps=1-np.exp(-6.5*u)*np.cos(13*u);tone=np.sin(2*np.pi*np.cumsum(220*2**(ps*1.25))/SR);wide(fade((tone+.3*np.sin(3*2*np.pi*np.cumsum(220*2**(ps*1.25))/SR))*np.exp(-t/.45),.01,.1),11.05,.20,.4)
for j in range(3): b=11.25+j*.2;fx.add(impact(.14),b,.5,(j-1)*.5,.15);fx.add(glass(70+[0,3,7][j],.6),b,.12,(j-1)*.5,.6)
# "people": host, then guest
babble(14.05,14.5,112,-.6,.26);babble(14.52,14.98,190,.6,.24)
# "stay.": tape brake, headphones close over the ears, and the listener line never drops
t=T(.75);p=t/t[-1];wide(fade(np.tanh(2*np.sin(2*np.pi*np.cumsum(400*(1-p)**1.8+24)/SR))*(1-p)**.6),15,.30,.15);cup(15.05,.9);fx.add(impact(.45),15,.7,0,.3)
for q in range(36): t=T(.05);fx.add(fade(np.sin(2*np.pi*hz(82+(q%12==11)*5)*t)*np.exp(-t/.015),.001,.005),15.3+q*.1,.075,-.8+1.6*q/35,.25)
for b in(16.5,17.75,19):
    for o,g in((0,.42),(.33,.28)): t=T(.3);fx.add(np.sin(2*np.pi*np.cumsum(44+30*np.exp(-t/.03))/SR)*np.exp(-t/.08),b+o,g,0,.1)
wide(glass(77,1.6),18.95,.10,.9);wide(fade(nsweep(.9*B,500,6500,.5)*np.linspace(0,1,int(.9*B*SR))**2),19.1,.36,.2)
# long lines: air into each, one matching gesture inside each
for b in(21,25,28,32,36,40,58,62): wide(fade(nsweep(.42,300,4200,.55)*np.linspace(0,1,int(.42*SR))**2.2,.02,.02),b-.42/B,.20,.25);fx.add(impact(.2),b,.42)
for q in range(4): t=T(.2);fx.add(np.sin(2*np.pi*hz(70-[0,2,5,7][q])*t)*np.exp(-t/.06),21.05+q*.12,.2,-.4+.25*q,.35)      # strategy bars stack
button(25.5,.7,.2);wide(glass(82,.9),25.55,.08,.8)                                                              # play
babble(28.4,29.5,112,-.75,.17);babble(29.7,30.9,190,.75,.16);fader(31.1,65,0,.14)                                     # one track, then the other
for q in range(30): m=58+[0,3,5,7,10][round(np.sin((q+.5)/30*np.pi)*12)%5]+12*(round(np.sin((q+.5)/30*np.pi)*12)//5);t=T(.14);fx.add(np.sin(2*np.pi*hz(m)*t)*np.exp(-t/.04)*np.minimum(1,t/.002),32.1+q*.035,.13,-.9+1.8*q/29,.45)   # arc drawn in notes
wide(glass(85,1.2),34.3,.08,.9)
for q in range(3): t=T(.9);wide(fade(np.sin(2*np.pi*(740+110*q)*t)*np.exp(-t/.22),.004,.1),36.3+q*.75,.11,.9)               # thoughts ping outward
# "how to open,": dead sign hums, flickers, then we are on air
t=T(1.0*B);wide(fade(sum(np.sin(2*np.pi*120*h*t)/h for h in(1,2,3,5)),.1,.02),40,.07,.1);button(40,.6)
for b,g in((41,.8),(41.16,1.1)): fx.add(fade(nsweep(.05,2500,7000,.8)),b,.4*g,0,.1);button(b,.8*g);t=T(.12);fx.add(fade(sum(np.sin(2*np.pi*120*h*t)/h for h in(1,3,5,7))),b,.18*g)
fx.add(impact(.6),41.16,.85,0,.3);wide(fade(nsweep(.5,250,7500,.7),.01,.25),41.1,.45,.35);[wide(glass(m,1.4),41.2+i*.07,.10,.8) for i,m in enumerate((70,77,82))];t=T(1.8*B);wide(fade(sum(np.sin(2*np.pi*120*h*t)/h for h in(1,2,3)),.02,.5),41.2,.03,.1)
# "to build": eight faders pushed up
for q in range(8): fader(44+q*.17,58+[0,3,5,7,10,12,15,17][q],-.7+.2*q,.2)
# mic feedback grows out of the build and howls into the cut
t=T(7.72*B);u=t/t[-1];f=880*2**(.35*u);ph=2*np.pi*np.cumsum(f*(1+.004*np.sin(2*np.pi*6*t)))/SR;hw=(np.sin(ph)+.35*np.sin(2*ph)+.12*np.sin(3*ph))*u**3.2;wide(fade(hw,.1,.004),44,.13,.5)
wide(nsweep(7.72*B,500,8000,.9)*np.linspace(0,1,int(7.72*B*SR))**3,44,.42,.2);wide(sum(np.sin(2*np.pi*np.cumsum(v*2**(u*2))/SR) for v in(87,131))*u**2.2*.5,44,.26,.2)
for q in range(10): t=T(.05);fx.add(fade(np.sin(2*np.pi*(740 if q<6 else 1480)*t),.002,.01),47+q*.095,.13 if q<6 else .17,-.7+.15*q,.1)       # clip lights
for q in range(8): key(47+q/8,.3,r.random()-.5)
# montage: each icon makes its own noise
cuts=[48,48.5,49,49.5]+[50+i/4 for i in range(7)]
for k,b in enumerate(cuts):
    fx.add(impact(.2+.02*k),b,.6,0,.12);P=(-1)**k*.4;q=k%6
    if q==0: plosive(b,.8)
    if q==1: cup(b,.9)
    if q==2: button(b,1.3,P);button(b+.12,.8,P)
    if q==3: fx.add(voice('eh',150+60*(k>6),.12,-.2),b,.42,P,.1)
    if q==4: [key(b+i*.025,.4,-.6+.2*i) for i in range(7)];fx.add(fade(sweep(300,900,.12)),b,.2,P,.2)
    if q==5: [fader(b+i*.03,58+[0,7,12][i],-.5+.5*i,.2) for i in range(3)]
x=glass(82,1.2)[::-1];x=x[-int(.7*SR):];wide(x*np.linspace(0,1,len(x))**2,51.75-.7/B,.28,0)
# PAYOFF: impact, warm brass-like chord, and the room applauds
fx.add(impact(1.25),52,1.3,0,.35);t=T(2.4);br=sum(np.tanh(2.2*np.sin(2*np.pi*hz(m)*t*(1+dd))) for m in(34,46,53,58) for dd in(.002,-.003))/8;wide(filt(br,1000,'low')*np.exp(-t/.75)*np.minimum(1,t/.01),52,.5,.35);[wide(glass(m,2.2),52+i*.09,.12,.9) for i,m in enumerate((70,74,77,82,86,89))]
def applause(side):
    n=int(5.6*B*SR);y=np.zeros(n+4000)
    for _ in range(620): i=int(n*r.random()**1.35);L=int(.028*SR);c=.7+1.1*r.random();y[i:i+L]+=bp(r.standard_normal(L),800*c,2300*c)*np.exp(-np.arange(L)/SR/.0055)*(.3+.7*r.random())
    t=np.arange(len(y))/SR;return fade(y*np.minimum(1,t/.25)*np.minimum(1,(t[-1]-t)/1.3),.01,.05)
for p in(-.75,.75): fx.add(applause(p),52.25,.30,p,.35)
for q in range(1,7): t=T(.4);fx.add(np.sin(2*np.pi*np.cumsum(48+30*np.exp(-t/.04))/SR)*np.exp(-t/.11),52+q*.5,.26*(1-q/9),0,.1)          # rings
# questions
fx.add(fade(sweep(420,980,.09)),58.15,.22,.4,.3);[fx.add(fade(sweep(560+70*q,760+70*q,.06)),58.6+q*.45,.13,.25+.15*q,.3) for q in range(3)]
for i,b in enumerate((62.5,63.5,64.5,65.5)): fx.add(glass([70,74,77,82][i],.8),b,.09,-.5+.33*i,.8);key(b,.15,-.5+.33*i)
# DM: line 1 rings, gets picked up, message lands
D=68;fx.add(impact(.5),D,.7,0,.35);
for b,d in((D+.15,.30),(D+.85,.28)): t=T(d);wide(fade((np.sin(2*np.pi*440*t)+np.sin(2*np.pi*480*t)+.3*np.sin(2*np.pi*1320*t))*(.75+.25*np.sign(np.sin(2*np.pi*22*t))),.004,.03),b,.12,.35)
button(D+1.42,1.2);wide(glass(82,1.5),D+1.5,.32,.7);wide(glass(89,1.8),D+1.72,.32,.8);fx.add(impact(.2),D+1.5,.6)
[key(D+2.4+q*1.7/17,.27,-.6+1.2*q/16) for q in range(17)];[key(D+4+q/17,.18,-.6+1.2*q/16) for q in range(17)]
wide(glass(77,1.8),D+5.05,.15,.9);wide(glass(82,1.8),D+5.05,.12,.9)
button(END-.85,1.2);fx.add(fade(sweep(9000,60,.34,.45)),END-.8,.15,0,.3);fx.add(impact(.2),END-.8,.5,0,.2)
master('podcast_v2',([0,14.9,15,19.9,20,43.9,44,51.7,52,52.6,57.5,58,67.9,68,76],[1.05,1.05,1,1,1.65,1.65,1.1,1.05,.72,.9,1.2,1.65,1.65,1.05,1.05]))
