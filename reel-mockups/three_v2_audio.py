"""3D reel score: toy-box marimba groove; every letter, brick, gear and bounce sounds when it lands on screen."""
from sfx_kit import *
def n_(d): return r.standard_normal(int(d*SR))
PENT=[0,3,5,7,10,12,15,17,19,22,24,27]
def thock(b,m=60,g=1,p=0,body=1):                                    # solid plastic letter landing
    t=T(.22);f=hz(m);fx.add((np.sin(2*np.pi*np.cumsum(f*(1+.5*np.exp(-t/.006)))/SR)*np.exp(-t/.035)+.35*np.sin(2*np.pi*2.7*f*t)*np.exp(-t/.012)+bp(n_(.22),1400,6000)*np.exp(-t/.0025)*.5+body*np.sin(2*np.pi*95*t)*np.exp(-t/.03)*.5),b,.40*g,p,.16)
def clack(b,g=1,p=0): t=T(.07);fx.add(bp(n_(.07),1800,5200)*np.exp(-t/.004)+.6*np.sin(2*np.pi*(820+200*r.random())*t)*np.exp(-t/.009),b,.42*g,p,.1)
def popp(b,g=1,p=0,m=64): t=T(.12);f=hz(m);fx.add(np.sin(2*np.pi*np.cumsum(f*(.6+1.1*np.minimum(1,t/.04)))/SR)*np.exp(-t/.028)*np.minimum(1,t/.002),b,.42*g,p,.2)
def whsh(b,d=.3,g=.4,up=True,p=0): x=fade(nsweep(d,500 if up else 4500,4500 if up else 500,.55)*np.sin(np.pi*T(d)/d)**.8);wide(x,b,g,.15) if p==0 else fx.add(x,b,g,p,.15)
def boingy(b,m=50,g=.4,p=0): t=T(.5);f=hz(m)*(1+.35*np.exp(-t/.09)*np.cos(2*np.pi*9*t));fx.add(np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/.13)*np.minimum(1,t/.003),b,g,p,.2)
def bell(b,m,g=.12,p=0,d=1.1): fx.add(glass(m,d),b,g,p,.6)
def ratch(b,n,step,g=.3,p=0,m=72): [clack(b+q*step,g*(.8+.3*(q%2)),p) for q in range(n)]
def land(s,n,mv,st=.05,d=.62,g=1,root=62):                           # same clock as anim() in main.js
    for k in range(n):
        pan=-.6+1.2*k/max(1,n-1);t0=s+k*st;m=root+PENT[(k*2)%8]
        if mv=='drop': thock(t0+.364*d,m-7,g,pan);thock(t0+.727*d,m,.3*g,pan,0)
        elif mv=='flip': clack(t0+.13*d,.8*g,pan);thock(t0+.28*d,m,.5*g,pan,.4)
        elif mv=='spin': popp(t0+.12*d,.7*g,pan,m)
        elif mv=='rise': popp(t0+.1*d,.8*g,pan,m)
        elif mv=='zoom': thock(t0+.38*d,m-12,.85*g,pan)
    if mv in('zoom','spin'): whsh(s-.05,(n*st+d)*B*.7,.32*g)
# ---------- MUSIC: marimba, upright-ish bass, claps and shaker, F minor pentatonic family ----------
R=53;PR=[0,-4,3,-2]
def mar(m,b,g,p=0,d=.16): mu.add(pluck(m,d,'mallet')+.5*pluck(m,d*.7,'wood'),b,g,p,.22)
def groove(s,e,g=1,mel=True):
    for b in range(s,e):
        j=(b-s)%4;ro=R+PR[(b//4)%4]
        mu.add(kick(),b,.62*g if j in(0,2) else .0,0,.02)
        if j==1: mu.add(kick(),b+.67,.42*g,0,.02)
        if j%2: mu.add(clap(),b,.42*g,.05,.18);mu.add(clap(),b+.012,.25*g,-.4,.18)
        for q,a_ in((0,.16),(.34,.09),(.67,.2)): mu.add(tick(7200,.014),b+q,a_*g,.4,.03)
        t=T(.45);f=hz(ro-12 if ro>50 else ro)
        for o,mm,d in((0,1,.13),(.67,1.5 if j%2 else 2,.08)): mu.add(filt(np.sin(2*np.pi*f*mm*t)+.5*np.sin(4*np.pi*f*mm*t)*np.exp(-t/.05),900,'low')*np.exp(-t/d)*np.minimum(1,t/.003),b+o,.46*g,0,.02)
        for o,cs in((0,(0,7)),(.67,(3,10))) if j%2==0 else((.34,(7,12)),(.67,(3,10))): [mar(ro+12+c,b+o,.15*g,-.4+.8*i) for i,c in enumerate(cs)]
        if mel:
            for q,o in enumerate((0,.34,.67)):
                h=[0,None,7,10,7,None,5,3,None,0,3,None,7,5,3,None][(3*b+q)%16]
                if h is not None: mar(R+24+h+(PR[(b//4)%4] if h==0 else 0),b+o,.13*g,.35*(-1)**q)
groove(0,15,.85);groove(20,47,.95);groove(52,68,1.05);groove(70,75,.6,False)
[mu.add(kick(),48+q/2,.55) for q in range(8)]
for q,m in enumerate((65,68,72,77,80)): mar(m,15+q*.04,.2,-.5+.25*q,.5);mar(m,68+q*.04,.2,-.5+.25*q,.5)
# ---------- SFX, phrase by phrase (start beats from ST) ----------
for i,b in enumerate(ST):
    if i not in(0,21): fx.add(impact(.14),b,.34,0,.06)
land(-.0,5,'drop',.04,.5);whsh(.32,.32,.5);[bell(.42+q*.07,86+PENT[q],.09,(-1)**q*.5,.7) for q in range(4)]
for q in range(3): fx.add(snip(),1.02+q*.14,.5,.3-.3*q,.12)
fx.add(rip(.16),1.42,.4,0,.1);land(1,4,'rise',.02,.3,.5);thock(1.62,50,.9)
land(2-.12,5,'drop',.035,.5,.7);[(thock(2+q*.16-.1+.146,55+PENT[q],.9,.2*(-1)**q),clack(2+q*.16-.1+.15,.9)) for q in range(4)]
land(3-.12,5,'flip',.04,.5);ratch(3.05,14,.065,.22,.3)
land(4-.12,5,'drop',.05,.6,.8)
for i in range(20): b=4.45+i*.075+.36;p=-.7+.35*(i%5);thock(b,58+PENT[(i//5)*2+i%5],.6,p,.5);clack(b,.35,p)
for k in range(5): clack(4.5+k*.28+.2,.9,-.4+.2*k)
bell(6.55,82,.14);bell(6.65,89,.12)
for b in(6,7): [mar(65+PENT[q],b+q*.06,.17,-.6+.2*q) for q in range(7)]
whsh(7.95,.35,.5);thock(8.3,41,1.3);boingy(8.32,46,.4)
[whsh(9.15+q*.38,.18,.28,True,(-1)**q*.4) for q in range(4)];land(9.05,5,'rise',.07,.7);[popp(9.35+q*.16,.7,-.6+.4*q,70+PENT[q]) for q in range(4)];[bell(9.45+q*.16,80+PENT[q],.07,-.6+.4*q) for q in range(4)]
whsh(10.95,.5,.42);land(11.2,3,'drop',.1,.6)
for q in range(15): m=62+PENT[int(round(np.sin(q/14*np.pi)*9))];t=T(.18);fx.add(np.sin(2*np.pi*hz(m)*t)*np.exp(-t/.05)*np.minimum(1,t/.002),11.4+q*.092,.18,-.85+1.7*q/14,.35)
boingy(12.8,57,.35,.6)
land(13-.12,5,'flip',.035,.5);ratch(13.02,9,.105,.6,-.3);ratch(13.07,9,.105,.35,.4)
land(14-.12,6,'drop',.03,.45,.6);[(popp(14+(q%4)*.25+.02*q,.42,-.7+.175*q,62+PENT[q%8])) for q in range(9)]
# stay: burst, then time stops
fx.add(impact(.8),15,1.0,0,.35);whsh(15,.35,.7);land(14.9,5,'zoom',.03,.45,.8)
t=T(1.0);p_=t/t[-1];wide(fade(np.sin(2*np.pi*np.cumsum(520*(1-p_)**2+30)/SR)*(1-p_)**.8),15.3,.28,.3)
t=T(4.0*B);wide(fade(sum(np.sin(2*np.pi*hz(m)*t*(1+.0015*np.sin(2*np.pi*.7*t+m))) for m in(65,72,77,80,84))*.2,.5,.3),15.7,.13,.9)
for q in range(14): bell(15.9+q*.27,89+PENT[(q*5)%7],.035,np.sin(q*1.1)*.9,.8)
for b in(16,17,18,19): t=T(.3);fx.add(np.sin(2*np.pi*np.cumsum(44+34*np.exp(-t/.03))/SR)*np.exp(-t/.09),b,.5,0,.15);fx.add(tick(3800,.01),b+.5,.3,.3,.4)
x=nsweep(.6*B,500,7000,.6)*np.linspace(0,1,int(.6*B*SR))**2;wide(fade(x),19.4,.6,.2)
land(20-.12,4,'drop',.04,.5);boingy(20.02,55,.3);boingy(20.5,58,.25);thock(20.3,48,.8)
land(21-.1,7,'drop',.04,.5,.8);land(21.35,10,'drop',.03,.5,.7)
[thock(21.8+q*.35,60+PENT[q],.6,(-1)**q*.5) for q in range(5)];whsh(22,.25,.3);thock(22.5,46,1.2,.1);clack(22.5,1);thock(22.0+1.42-1+.22+.0,52,.0);thock(22.64,43,1.1,.4);clack(22.86,.7,.5);clack(22.96,.4,.5)
whsh(23.95,.25,.35);land(23.9,3,'spin',.06,.6,.9);boingy(24.05,53,.35)
land(25-.1,5,'flip',.05,.5);land(25.35,6,'flip',.04,.5);[(whsh(25.02+q*.07,.12,.16,True,(-1)**q*.6),clack(25.2+q*.07,.6,(-1)**q*.5)) for q in range(8)]
ratch(25.4,11,.14,.13);[fx.add(snip(),26.8+q*.16,.5,.1,.1) for q in range(2)];thock(27.05,60,.9)
land(28-.1,9,'drop',.035,.5,.7);land(28.5,7,'drop',.04,.5,.8);ratch(28.1,42,.09,.12,.2);[(whsh(28+k-.05,.5,.30,k%2==0),boingy(28+k,48+PENT[k],.26)) for k in range(4)]
for i,n in enumerate((6,9,4)): land(32+i*.38,n,'spin',.045,.6,.9,60+3*i);bell(32.1+i*.38,77+PENT[i*2],.12,-.4+.4*i)
for q in range(7): x=fade(nsweep(.3,700,1800,.4)*np.sin(np.pi*T(.3)/.3));fx.add(x,32.6+q*.48,.24,.8*(-1)**q,.2)               # balls orbiting past
land(36-.1,9,'rise',.035,.5,.7);land(36.5,11,'rise',.035,.5,.7);[popp(36-.05+q*.03,.4,-.7+.35*(q%5),60+PENT[(q%5)+(q//5)*2]) for q in range(15)]
[ (clack(b,.7,-.3),clack(b+.1,.6,.3),popp(b+.08,.4,0,76)) for b in(38,)];[boingy(36.6+q*1.0,60+PENT[q*2],.14,(-1)**q*.6) for q in range(3)]
land(40-.1,5,'drop',.05,.5);[clack(41.02+q*.12,.9,.4) for q in range(4)]                                                      # handle rattles
t=T(.8);f=170+90*np.sin(np.pi*t/.8)+18*np.sign(np.sin(2*np.pi*31*t));wide(fade(filt(np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*.4,1700,'low')*np.exp(-t/.4),.03,.1),41.48,.10,.3)    # door creak
fx.add(impact(.65),41.55,1.0,0,.35);whsh(41.5,.45,.6);[bell(41.6+q*.08,77+PENT[q],.14,-.6+.24*q,1.4) for q in range(6)]
land(44-.1,4,'drop',.05,.5,.8);land(44.35,6,'drop',.04,.5,.7)
for i in range(15): b=43.9+i*.17+.146;thock(b,50+PENT[min(11,i*11//14)],.85,-.5+.5*(i%3));clack(b+.01,.7,-.5+.5*(i%3))
# balloon squeaks up and up, then nothing
t=T(.95*B);u=t/t[-1];sq=np.sin(2*np.pi*np.cumsum(700*2**(u*1.5)*(1+.05*np.sign(np.sin(2*np.pi*(18+30*u)*t))))/SR)*(.3+.7*u);wide(fade(sq*(.6+.4*np.sin(2*np.pi*(18+30*u)*t)),.02,.004),47,.20,.12);x=nsweep(3.8*B,350,7500,.8)*np.linspace(0,1,int(3.8*B*SR))**3;wide(fade(x,.05,.004),44.1,.45,.2)
for q in range(8): thock(47+q/8,45+q,.5+.05*q)
# product shots
cuts=[48,48.5,49,49.5]+[50+q/4 for q in range(7)]
for k,b in enumerate(cuts):
    fx.add(impact(.22+.02*k),b,.75,0,.12);P=(-1)**k*.35;whsh(b-.06,.12,.35,True)
    if k in(0,): t=T(.3);fx.add(np.sin(2*np.pi*70*t)*np.exp(-t/.05)+bp(n_(.3),200,900)*np.exp(-t/.03),b,.6,P,.1)
    if k==1: thock(b,45,1);clack(b+.12,.8,P)
    if k==2: x=fade(bp(n_(.16),600,3000)*np.sin(2*np.pi*14*T(.16)));fx.add(x,b,.6,P,.05)
    if k==3: popp(b,1,P,58);popp(b+.18,.7,P,70)
    if k in(4,8): ratch(b,4,.055,.8,P)
    if k in(5,7,9): bell(b,79+k,.3,P);bell(b+.06,86+k,.2,-P)
    if k==6: fx.add(snip(),b,.8,P,.1);fx.add(snip(),b+.11,.7,-P,.1)
    if k==10: t=T(.22);fx.add(fade(np.sin(2*np.pi*np.cumsum(500+900*t/.22)/SR)),b,.22,P,.1)
# pop: the payoff
t=T(.25);fx.add(bp(n_(.25),500,9000)*np.exp(-t/.012)*1.8+filt(n_(.25),500,'low')*np.exp(-t/.03)*2,52,1.0,0,.4);fx.add(impact(1.2),52,1.25,0,.35)
t=T(2.);wide(filt(sum(np.tanh(1.7*np.sin(2*np.pi*hz(m)*t*(1+dd))) for m in(41,53,60,65,68,72) for dd in(.002,-.002))/12,2600,'low')*np.exp(-t/.6)*np.minimum(1,t/.012),52,.55,.4);[bell(52+q*.07,77+PENT[q],.14,-.8+.18*q,1.8) for q in range(10)]
for i,n in enumerate((8,5,6)): land(52+i*.45,n,'zoom',.02,.5,.8,60)
for q in range(26): b=52.6+r.random()*4.6;m=93+r.integers(8);bell(b,m,.05+.05*r.random(),r.random()*1.6-.8,.35);bell(b+.05,m+5,.05,r.random()*1.6-.8,.3)      # coins
for i,n in enumerate((8,8,5)):
    land(58+i*.38,n,'flip',.035,.5,.8);b=58+i*.5;clack(b,1,-.6+.6*i);t=T(.7);fx.add(fade(sum(np.sin(2*np.pi*120*h*t)/h for h in(1,2,3))*np.exp(-t/.25)),b,.08,-.6+.6*i,.1);bell(b+.12,82+PENT[i*2],.16,-.6+.6*i,1.3)
for b in(60,61): [bell(b+q*.05,82+PENT[q*2],.07,-.6+.6*q) for q in range(3)]
for i,(n,mv) in enumerate(zip((2,3,3,8,3,2,4,7),('drop','flip','spin','rise')*2)): land(62+i*.25-(0 if i else .1),n,mv,.03,.5,.85,58+PENT[i%5])
for i in range(3): thock(63.4+i*.25+.22,46+PENT[i],1.1,-.6+.6*i);boingy(63.4+i*.25+.24,50+PENT[i],.2,-.6+.6*i)
for b in(64,65,66,67): clack(b+.86,.9,.55);bell(b+.5,84,.03)
# DM now
D=68;popp(D+.03,1,0,60);boingy(D+.2,50,.35)
for q in range(5): popp(D+.25+q*.23,.42,-.25+.25*(q%3),74+PENT[q%3])
t=T(.1);thock(D+1.48,41,1.5);clack(D+1.49,1.3);clack(D+1.6,.8);fx.add(impact(.6),D+1.5,.9,0,.3);whsh(D+1.5,.4,.45);[bell(D+1.55+q*.12,[77,84,89][q],.3,-.4+.4*q,1.6) for q in range(3)]
for q in range(17): clack(D+2.4+q*.1,.62,-.6+1.2*q/16);thock(D+2.42+q*.1,65+PENT[q%8],.28,-.6+1.2*q/16,0)
land(D+4,15,'drop',.035,.6,.55);bell(D+5.1,77,.16,-.3,1.8);bell(D+5.1,84,.14,.3,1.8);bell(D+5.2,89,.1,0,1.8)
whsh(END-.75,.35,.35,False);thock(END-.42,41,1)
master('three_v2',([0,14.9,15,19.9,20,43.9,44,51.7,52,52.6,57.5,58,67.9,68,76],[1.15,1.15,1,1,1.45,1.45,1.1,1.0,.75,.95,1.2,1.35,1.45,1.15,1.15]))
