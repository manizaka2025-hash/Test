"""Mix v2 score: one beat, a different instrument every line, and a real-world noise for every kind of paper and type."""
from sfx_kit import *
from mix_plan import plan
def n_(d): return r.standard_normal(int(d*SR))
# ---------- foley, one per style ----------
def f_torn(b,g,p): d=.17;x=bp(n_(d),700,7500);k=np.repeat(r.random(len(x)//150+1)**2.2,150)[:len(x)];fx.add(fade(x*k*np.linspace(.5,1.2,len(x)),.002,.012),b-.10,.95*g,p,.08);slap(b,g*.7,p)
def slap(b,g,p): t=T(.12);fx.add(np.sin(2*np.pi*np.cumsum(95+130*np.exp(-t/.01))/SR)*np.exp(-t/.022)+bp(n_(.12),900,5200)*np.exp(-t/.006),b,.62*g,p,.09)
def f_fat(b,g,p): t=T(.22);fx.add(np.sin(2*np.pi*np.cumsum(260+520*np.exp(-((t-.035)/.03)**2))/SR)*np.exp(-t/.06)*np.minimum(1,t/.002),b,.42*g,p,.18);slap(b,g*.4,p)
def f_marker(b,g,p):
    for q in range(3): t=T(.085);f=1500+500*np.sin(np.pi*t/.085)+q*160;fx.add(fade(bp(n_(.085),1600,5200)*.8+.10*np.sin(2*np.pi*np.cumsum(f)/SR),.012,.02),b+q*.17,.34*g,p+.1*q,.07)
def f_crt(b,g,p): t=T(.13);fx.add(fade(np.sign(np.sin(2*np.pi*np.where(t<.05,660,990)*t))*.3,.002,.02),b,.20*g,p,.2);fx.add(np.sin(2*np.pi*70*T(.2))*np.exp(-T(.2)/.05),b,.5*g,p,.05);fx.add(fade(bp(n_(.1),2500,8000)*np.exp(-T(.1)/.03)),b,.3*g,p,.05)
def strike(b,g=1,p=0): t=T(.08);fx.add(bp(n_(.08),1800,6500)*np.exp(-t/.0022)*1.1+bp(n_(.08),350,1500)*np.exp(-t/.009)*.9+.6*np.sin(2*np.pi*330*t)*np.exp(-t/.012),b,.4*g*(.8+.3*r.random()),p,.08)
def f_type(b,g,p): [strike(b+q*.105,g,p-.2+.1*q) for q in range(4)]
def f_dymo(b,g,p): strike(b,.5*g,p);t=T(.1);fx.add(np.sin(2*np.pi*150*t)*np.exp(-t/.02)+bp(n_(.1),1200,3600)*np.exp(-t/.011),b+.13,.7*g,p,.07);[key(b+.2+q*.045,.16*g,p) for q in range(4)]
def f_serif(b,g,p):                                                   # camera shutter: mirror, curtain, wind-on
    for o,lo,a_ in((0,1500,.8),(.075,2300,.6)): t=T(.05);fx.add(bp(n_(.05),lo,lo*3.2)*np.exp(-t/.006)+.4*np.sin(2*np.pi*190*t)*np.exp(-t/.01),b+o/B,a_*g*.75,p,.14)
    x=bp(n_(.14),1800,4200)*(.5+.5*np.sign(np.sin(2*np.pi*62*T(.14))));fx.add(fade(x,.01,.03),b+.24,.12*g,p,.05)
def f_outline(b,g,p): [fx.add(glass(74+q*5,.3),b+q*.06,.13*g,p+.2*(q-1),.3) for q in range(3)];slap(b,.5*g,p)
def f_sticker(b,g,p): x=fade(nsweep(.11,900,5200,.4)*np.linspace(.2,1,int(.11*SR)));fx.add(x,b-.2,.42*g,p,.06);t=T(.09);fx.add(np.sin(2*np.pi*np.cumsum(420+900*t/.09)/SR)*np.exp(-t/.022),b,.5*g,p,.12)
def f_film(b,g,p): [fx.add(bp(n_(.03),1300,4800)*np.exp(-T(.03)/.004),b+q*.085,.42*g*(1-.1*q),p,.05) for q in range(6)];slap(b,.5*g,p)
def f_ransom(b,g,p): [fx.add(snip(),b-.12+q*.12,.30*g,p-.25+.25*q,.10) for q in range(2)];[slap(b+q*.085,g*(.55-.06*q),-.5+.33*q) for q in range(4)]
FO={k[2:]:v for k,v in globals().items() if k.startswith('f_')}
# ---------- MUSIC: same groove, new instrument each line ----------
R=50;PR=[0,3,-2,5];KIN=['keys','wood','fm','bounce','glass','mallet','sq','keys']
def chop(b,k,g,o=0):                                                  # chord stab, cut short like a sampler
    root=R+PR[int(b//4)%4]+12+o
    for i,c in enumerate((0,7,10,15)): x=pluck(root+c,.22,k);x=fade(x[:int(.24*SR)],.001,.03);mu.add(x,b,g*(.7 if k=='sq' else 1),-.45+.3*i,.22)
def groove(s,e,g=1):
    for b in range(s,e):
        j=(b-s)%4
        for o in((0,.62) if j==0 else(.5,) if j==2 else(.81,) if j==1 else()): mu.add(kick(),b+o,.72*g,0,.02)
        if j%2: x=clap();mu.add(x,b,.62*g,.05,.12);t=T(.16);mu.add(np.sin(2*np.pi*190*t)*np.exp(-t/.04),b,.35*g,0,.05)
        for q in range(4): mu.add(tick(6200,.02 if q==2 else .009),b+q/4+(.045 if q%2 else 0),(.34 if q%2==0 else .20)*g,.3*(-1)**q,.03)
        t=T(.5);f=hz(R-12+PR[(b//4)%4]);bs=filt(np.tanh(2.4*np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t)),900,'low')
        for o,d in((0,.16),(.62,.10)) if j%2==0 else((.31,.08),(.81,.10)): mu.add(bs*np.exp(-t/d)*np.minimum(1,t/.004),b+o,.42*g,0,.01)
HOOK=[0,None,7,10,None,12,10,7]
for i,p in enumerate(plan):
    if i==21: continue
    k=KIN[i%8];s,e=p['s'],p['e']
    if i in(10,25): e=s+1
    for b in range(s,e):
        chop(b,k,.17)
        if b%2==0: chop(b+.62,KIN[(i+3)%8],.10,12)
        for q in(0,1):
            m=HOOK[(2*b+q)%8]
            if m is not None and i>1: mu.add(pluck(R+24+PR[(b//4)%4]+m,.12,KIN[(i+2)%8]),b+q/2+(.045 if q else 0),.12,.35*(-1)**q,.3)
groove(0,15,.8);groove(20,47,.95);[mu.add(kick(),48+q/2,.6) for q in range(8)];groove(52,68,1.05);groove(70,75,.55)
for b in range(70,75): chop(b,KIN[b%8],.13)
for _ in range(180): mu.add(bp(n_(.006),1200,6000)*np.exp(-T(.006)/.0008),r.random()*75,.05+.13*r.random()**4,r.random()*1.4-.7,.02)
# ---------- SFX: straight from the cue sheet ----------
for i,p in enumerate(plan):
    s=p['s'];nw=len(p['words'])
    for j,(w,_,st) in enumerate(p['words']): FO[st](max(.0,s+p['enter'][j])+(.1 if i==0 else 0),1.0 if nw<3 else .8,(-.35+.7*j/max(1,nw-1)) if nw>1 else 0)
    for b,j,st in p['swaps']: FO[st](s+b,.85,.35*(-1)**j)
    if i and i!=21: fx.add(impact(.16),s,.42,0,.08)
    if i in(4,10,12,16,24): f_torn(s+.05,.8,0);wide(fade(nsweep(.22,500,4200,.6)),s,.3,.1)
for q in range(4): x=bp(n_(.10),900,4600);fx.add(fade(x,.02,.04),q*.25,.34,-.5+(q%2),.06)                                    # broom
for q in range(4): fx.add(snip(),1.25+q*.18,.42,(-1)**q*.3,.12)
fx.add(fade(voice('uh',150,.14)),1.4,.16,-.3,.1)
[fx.add(fade(np.sin(2*np.pi*1500*T(.06)),.003,.02),3.25+q*.4,.14,.3,.15) for q in(0,1)]                                       # camera REC
for q in range(12): slap(4.35+q*.13,.62,-.6+.4*(q%4));fx.add(glass(62+[0,3,5,7,10,12,15,17,19,22,24,27][q],.3),4.35+q*.13,.11,-.6+.4*(q%4),.3)
fx.add(impact(.3),6.4,.6);f_marker(6.4,1,0)
[f_fat(9.3+q*.3,.7,-.6+.4*q) for q in range(4)]
wide(fade(nsweep(.75,350,5000,.5)*np.sin(np.pi*T(.75)/.75)**.7),11,.5,.3)
for q in range(9): fx.add(pluck(62+[0,3,5,7,10,12,15,17,19][q],.12,'fm'),11.05+q*.1,.17,-.8+.2*q,.4)
slap(13.45,1,0)
for q in range(4): f_fat(14+q*.25,.6,-.4+.25*q)                                                                                # face parts swap
# stay: tape brake, then only the scene changes; a slide projector clunks on each beat
t=T(.6);p_=t/t[-1];wide(fade(np.tanh(2*np.sin(2*np.pi*np.cumsum(420*(1-p_)**1.8+26)/SR))*(1-p_)**.6),15,.30,.15);fx.add(impact(.5),15,.8,0,.3)
for b in(16,17,18,19): f_dymo(b,1.1,0);slap(b,1.2,0);x=fade(nsweep(.16,600,3000,.5));fx.add(x,b-.28,.3,.3*(-1)**b,.1)
f_marker(15.6,1.1,-.2);f_marker(16.1,1.0,.3);f_marker(18.35,1,-.4);wide(fade(nsweep(.8*B,500,6500,.5)*np.linspace(0,1,int(.8*B*SR))**2),19.2,.34,.2)
f_marker(22.2,.8,.2);f_sticker(21.4,.8,.4);[fx.add(snip(),27+.6+q*.25,.3,.4,.1) for q in range(4)]
for q in range(9): fx.add(pluck(62+[0,3,5,7,10,12,15,17,19][q],.1,'wood'),32.2+q*.28,.13,-.8+.2*q,.35)
f_marker(37,1,-.3);[fx.add(glass(80+q%3*4,.5),37.8+q*.08,.07,-.7+.2*q,.6) for q in range(8)]
# open: the page rips in two, top to bottom
d=.62;x=bp(n_(d),600,8000);k=np.repeat(r.random(len(x)//190+1)**2,190)[:len(x)];wide(fade(x*k*np.linspace(.6,1.3,len(x)),.004,.03),41.45,.95,.15);fx.add(impact(.65),41.5,.95,0,.3);[wide(glass(m,1.2),41.6+q*.08,.13,.8) for q,m in enumerate((74,77,81,86))]
for q in range(5): slap(44+q*.25,.9,-.4+.2*q);fx.add(pluck(62+[0,3,7,10,15][q],.14,'bounce'),44+q*.25,.2,-.4+.2*q,.2)
t=T(3.7*B);u=t/t[-1];wide(nsweep(3.7*B,400,8000,.8)*u**3,44.0+.0,.32,.2);wide(np.sin(2*np.pi*np.cumsum(110*2**(u*2))/SR)*u**2.4*.5,44,.28,.2)
for q in range(9): fx.add(bp(n_(.02),1500,5000)*np.exp(-T(.02)/.003),47+.95*(1-(1-q/9)**.6),.4,(-1)**q*.4,.05)                   # fuse ticks close up
# montage: a different object hits on every cut
MS=['serif','outline','film','fat','ransom','dymo','outline','serif','crt','sticker','torn']
for k,b in enumerate([48,48.5,49,49.5]+[50+q/4 for q in range(7)]): FO[MS[k]](b,1.05,(-1)**k*.35);fx.add(impact(.2+.02*k),b,.7,0,.12);chop(b,KIN[k%8],.2,12 if k>6 else 0)
x=glass(82,1.2)[::-1];x=x[-int(.6*SR):];wide(x*np.linspace(0,1,len(x))**2,51.75-.6/B,.26,0)
# payoff
fx.add(impact(1.2),52,1.35,0,.35);t=T(2.);wide(filt(sum(np.tanh(2*np.sin(2*np.pi*hz(m)*t*(1+dd))) for m in(38,50,57,62,65) for dd in(.002,-.003))/10,1800,'low')*np.exp(-t/.6)*np.minimum(1,t/.008),52,.5,.35);[wide(glass(m,1.8),52+q*.08,.12,.9) for q,m in enumerate((74,77,81,86,89,93))]
for q in range(12): f_fat(52.15+q*.1,.38,-.8+1.6*r.random())
f_marker(55.4,1.1,0);f_marker(55.9,1.0,.2)
for q in range(3): fx.add(pluck(74+[0,3,7][q],.3,'glass'),58+q*.25,.2,-.4+.4*q,.5)
# DM
D=68;fx.add(impact(.6),D,.9,0,.35)
for b in(D+.02,D+.72): t=T(.42*B+.03);wide(fade((np.sin(2*np.pi*440*t)+np.sin(2*np.pi*480*t)+.4*np.sin(2*np.pi*1320*t))*(.75+.25*np.sign(np.sin(2*np.pi*22*t))),.004,.04),b,.16,.35)
f_ransom(D+.35,1,0);f_torn(D+1.5,1.1,0);wide(glass(81,1.4),D+1.52,.3,.7);wide(glass(86,1.6),D+1.72,.28,.8)
f_outline(D+2.5,.9,0);f_crt(D+3.5,.9,0);f_fat(D+4.5,1.2,0)
[strike(D+2.4+q*1.5/17,.85,-.6+1.2*q/16) for q in range(17)];f_marker(D+4.05,.9,-.3);f_marker(D+4.55,.9,.3);f_sticker(D+5,1,.5);f_sticker(D+5.25,1,-.5);wide(glass(77,1.6),D+5.3,.14,.9);wide(glass(86,1.6),D+5.3,.10,.9)
f_serif(END-.75,1.3,0)
master('mix_v2',([0,14.9,15,19.9,20,43.9,44,51.7,52,52.6,57.5,58,67.9,68,76],[1.15,1.15,1,1,1.5,1.5,1.1,.95,.75,.95,1.2,1.5,1.5,1.1,1.1]))
