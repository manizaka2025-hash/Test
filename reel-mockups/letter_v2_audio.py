"""Letter v2 score: 1970s Rhodes groove; every typed character in the picture is a typewriter strike here."""
from sfx_kit import *
# same typing clock as letter.js
def clock(i): n=sum(len(x) for x in TXT[i].split('|'));l=LEN[i];return n,min(n*.05,.42 if l==1 else l*.45)
def strike(b,g=1,p=0):                                               # type slug on platen: snap, wood knock, frame ring
    t=T(.09);v=.8+.35*r.random();n=r.standard_normal(len(t));f=310+50*r.random()
    fx.add(bp(n,1800,6500)*np.exp(-t/.0022)*1.1+bp(n,350,1500)*np.exp(-t/.009)*.9+.6*np.sin(2*np.pi*f*t)*np.exp(-t/.012)+.05*np.sin(2*np.pi*(2750+200*r.random())*t)*np.exp(-t/.03),b,.34*g*v,p,.10)
def bell(b,g=.2): t=T(1.3);fx.add((np.sin(2*np.pi*2093*t)+.5*np.sin(2*np.pi*2093*2.76*t)*np.exp(-t/.08)+.25*np.sin(2*np.pi*4190*t))*np.exp(-t/.32),b,g,.45,.45)
def carriage(b,g=1):                                                 # ratchet zip, stop, paper rolls up
    for q in range(8): t=T(.02);fx.add(bp(r.standard_normal(len(t)),1500,5200)*np.exp(-t/.003),b+q*.026,.26*g,.6-.15*q,.05)
    t=T(.14);fx.add(np.sin(2*np.pi*np.cumsum(80+80*np.exp(-t/.015))/SR)*np.exp(-t/.03)+bp(r.standard_normal(len(t)),500,2200)*np.exp(-t/.008)*.7,b+.21,.55*g,-.3,.08);paper(b,.2,.17*g)
def paper(b,d,g,p=0): n=int(d*SR);e=np.interp(np.arange(n),np.linspace(0,n,26),r.random(26)**2);wide(fade(bp(r.standard_normal(n),900,6000)*e,.01,.03),b,g,.1)
def pencil(b,d,g=.2,rate=9,p=0): t=T(d*B);fx.add(fade(bp(r.standard_normal(len(t)),1400,5200)*np.abs(np.sin(np.pi*rate*t))**.7,.01,.03),b,g,p,.08)
def stamp(b,g=1): t=T(.3);fx.add(np.sin(2*np.pi*np.cumsum(58+110*np.exp(-t/.018))/SR)*np.exp(-t/.06)+filt(r.standard_normal(len(t)),1400,'low')*np.exp(-t/.016)*1.5+bp(r.standard_normal(len(t)),2500,6000)*np.exp(-t/.004)*.4,b,.85*g,0,.14)
# ---------- MUSIC: warm electric piano, round bass, tambourine ----------
CH=[(50,(0,7,10,14,17)),(43,(12,16,22,24,28)),(48,(0,7,11,14,16)),(45,(0,7,10,12,15))]      # Dm9 G7 Cmaj9 Am7
def rh(m_,b,g,d=.5,p=0): t=T(2.2);f=hz(m_);wob=1+.0022*np.sin(2*np.pi*.9*(t+b*B));ph=2*np.pi*np.cumsum(f*wob)/SR;mu.add(np.sin(ph+1.3*np.exp(-t/.25)*np.sin(ph)+.25*np.exp(-t/.03)*np.sin(14*ph))*np.exp(-t/d)*np.minimum(1,t/.003)*(1+.2*p*np.sin(2*np.pi*4.6*t)),b,g,p,.35)
def comp(s,e,g,busy=True):
    for b in range(s,e,2):
        root,iv=CH[((b)//4)%4]
        for o,q in ((0,1),(1.58,.6)) if busy else ((0,1),):
            if b+o<e: [rh(root+c+(12 if root<46 else 0),b+o+i*.02,g*q*.6,.55,-.6+.3*i) for i,c in enumerate(iv[1:])]
def groove(s,e,g=1):
    for b in range(s,e):
        j=(b-s)%4;root=CH[(b//4)%4][0]-12+(12 if CH[(b//4)%4][0]<46 else 0)
        if j in(0,2): mu.add(filt(kick(),1500,'low'),b,.6*g,0,.02)
        if j%2: mu.add(filt(clap(),2600,'low'),b,.40*g,.05,.22)
        for q in(0,.29,.54,.79): t=T(.07);mu.add(filt(r.standard_normal(len(t)),6500,'high')*np.exp(-t/(.022 if q==.54 else .01)),b+q,.10*g*(1.5 if q==.54 else 1),.4,.05)
        for o,c,d in ((0,0,.22),(.79,12 if j==1 else 7,.09)) : t=T(.6);f=hz(root+c);mu.add(filt(np.sin(2*np.pi*f*t)+.4*np.sin(4*np.pi*f*t)*np.exp(-t/.08),900,'low')*np.exp(-t/d)*np.minimum(1,t/.004),b+o,.34*g,0,.02)
comp(0,8,.13,False);comp(8,15,.15);[rh(m_,15+i*.05,.15,1.3,-.6+.3*i) for i,m_ in enumerate((57,60,64,67,72))]
groove(20,47,.8);comp(20,47,.15)
lead=[(0,77),(.79,76),(1.5,72),(3,69),(4,74),(5.5,71),(6.29,67),(8,76),(9.5,74),(10.29,71),(12,72),(13.5,69)]
for b,n in lead:
    if 24+b<40: rh(n,24+b,.12,.4,.4)
for i in range(8): mu.add(kick(),48+i/2,.45)
groove(52,68,1);comp(52,68,.17);[rh(n,52+b,.15,.4,.4) for b,n in lead];[rh(m_,68+i*.06,.17,1.5,-.6+.3*i) for i,m_ in enumerate((50,57,60,64,69))];[rh(m_,72+i*.06,.15,1.4,-.6+.3*i) for i,m_ in enumerate((48,55,59,62,67))]
n=int((END*B-.1)*SR);mu.add(filt(r.standard_normal(n),2500,'low'),0,.0035,0,0)                    # tape hiss, then record crackle
for _ in range(230): t=T(.006);mu.add(bp(r.standard_normal(len(t)),1200,6000)*np.exp(-t/.0008),r.random()*75,.05+.16*r.random()**4,r.random()*1.4-.7,.02)
# ---------- SFX ----------
paper(-0.0,.45,.3);
for i,b in enumerate(ST):
    if i in(0,21,22,25): continue
    carriage(b-.02,.7 if LEN[i]==1 else .95)
for i in range(26):                                                  # typing, character by character
    if TXT[i] and i not in(4,6,7,10,22,25):
        n,td=clock(i);txt=TXT[i].replace('|','')
        for q in range(n):
            if txt[q]!=' ': strike(ST[i]+q/n*td+(.03 if i else 0),1 if n<14 else .8,-.55+1.1*q/n)
        if LEN[i]>=3: bell(ST[i]+td+.12,.13)
bell(3.7,.10)
# um, uh: said, then struck out by the editor's pencil
fx.add(voice('uh',118,.20,.08,'m'),1.0,.34,-.35,.08);fx.add(voice('uh',186,.12,.1),1.2,.28,.35,.08);pencil(1.36,.3,.55,17,-.2);pencil(1.72,.22,.4,12,.4)
# tidy: five loose letters land, then two ruled lines
for q in range(5): strike(4.55+q*.3,1.2,-.6+.3*q);fx.add(glass(62+[0,4,7,11,14][q],.6),4.55+q*.3,.09,-.6+.3*q,.5)
pencil(6,.7,.3,1.2);wide(glass(76),6.6,.12,.7)
stamp(9.02,1);[fx.add(glass(m_,.8),9.05+i*.08,.09,-.4+.3*i,.6) for i,m_ in enumerate((69,74,77))]
# arc: five painted stripes sweep over as a rising and falling run
wide(fade(nsweep(.65,500,3600,.6)*np.sin(np.pi*T(.65)/.65)),11,.36,.25)
for q in range(17): m_=[62,64,67,69,72,74,76,79,81,79,76,74,72,69,67,64,62][q];rh(m_,11.03+q*.072,.0,.1);t=T(.5);fx.add((np.sin(2*np.pi*hz(m_)*t)+.3*np.sin(8*np.pi*hz(m_)*t)*np.exp(-t/.03))*np.exp(-t/.10)*np.minimum(1,t/.002),11.03+q*.072,.17,-.9+1.8*q/16,.5)
stamp(12.3,.7)
# stay: big stamp, room goes quiet, one pen line drawn slowly around the word, a clock ticks
stamp(15.03,1.25);fx.add(impact(.4),15,.6,0,.3);pencil(15.55,3.2,.17,2.2,.1)
for q in range(8): strike(16+q*.5,.30 if q%2 else .45,.3*(-1)**q)
wide(glass(76,1.6),18.9,.11,.9)
# inside the longer lines: small gestures so the hold breathes
for b in(23.2,27,30.6,34.8,38.6,60.6,66.2): fx.add(glass([81,84,86,88][int(b)%4],.9),b,.07,.5*(-1)**int(b),.9)
for b in(30.9,34.4,38.9,64.9): paper(b,.3,.08)
# open: envelope slides in, flap lifts, card comes out
paper(41,.35,.55);t=T(.12);stamp(41.35,.45);paper(41.5,.5,.4);wide(fade(nsweep(.55,350,4200,.6)*np.linspace(0,1,int(.55*SR))**1.5),41.4,.28,.25);[wide(glass(m_,1.4),42.0+i*.09,.10,.8) for i,m_ in enumerate((69,74,77,81))];bell(42.1,.10)
# build: paper bars stack
for q in range(8): m_=[62,64,67,69,72,74,76,79][q];t=T(.3);fx.add((np.sin(2*np.pi*hz(m_)*t)+.3*np.sin(6*np.pi*hz(m_)*t))*np.exp(-t/.07)*np.minimum(1,t/.003),44.05+q*.17,.2,-.7+.2*q,.35);stamp(44.05+q*.17,.22)
# tension: the typist loses it; strikes double and double again under a rise
b=45.6
while b<47.98: u=(b-45.6)/2.4;strike(b,.45+.7*u,r.random()*1.4-.7);b+=.25*(1-u)**1.4+.045
t=T(7.7*B);u=t/t[-1];wide(sum(np.sin(2*np.pi*np.cumsum(v*2**(u*2))/SR) for v in(73.4,110,146.8))*u**2.3*.4,44,.28,.2);wide(nsweep(7.7*B,500,7500,.9)*np.linspace(0,1,int(7.7*B*SR))**3,44,.40,.2)
# stamps slammed down one after another
cuts=[48,48.5,49,49.5]+[50+i/4 for i in range(7)]
for k,b in enumerate(cuts): stamp(b,1.05);fx.add(impact(.16+.02*k),b,.42,0,.1);paper(b,.07,.3);t=T(.35);f=hz([62,69,74,77][k%4]+(12 if k>7 else 0));fx.add((np.sin(2*np.pi*f*t)+.3*np.sin(6*np.pi*f*t))*np.exp(-t/.06),b,.14,(-1)**k*.4,.3)
x=glass(81,1.2)[::-1];x=x[-int(.7*SR):];wide(x*np.linspace(0,1,len(x))**2,51.75-.7/B,.26,0)
# payoff: hit, brass chord with a swell, bell tree
fx.add(impact(1.1),52,1.2,0,.35);stamp(52,1.1);t=T(2.8);br_=sum(np.tanh(1.8*np.sin(2*np.pi*np.cumsum(hz(m_)*(1+dd)*(1+.004*np.sin(2*np.pi*5.2*t)*np.minimum(1,t/.8)))/SR)) for m_ in(38,50,57,60,64,69) for dd in(.0018,-.0022))/10
wide(filt(br_,2300,'low')*np.minimum(1,t/.025)*np.exp(-t/.85),52,.55,.4);[wide(glass(m_,1.8),52+i*.075,.09,.9) for i,m_ in enumerate((86,84,81,77,74,72,69,74,77,81))]
for b in(54.5,56.5): paper(b,.3,.09)
# DM: envelope lands, postmark, three typed dots, rubber stamp, address, signature
D=68;paper(D,.4,.5);stamp(D+.4,.8);stamp(D+.75,.75)
for q in range(3): strike(D+.35+.95*(2*q+.0)/5.99+.02,1.2,-.4+.3*q)
stamp(D+1.5,1.5);fx.add(impact(.3),D+1.5,.6);wide(glass(74,1.5),D+1.55,.22,.7);wide(glass(81,1.8),D+1.77,.24,.8)
[strike(D+2.4+q*1.7/17,.95,-.6+1.2*q/16) for q in range(17)];bell(D+4.1,.2);pencil(D+4.2,1.0,.3,6,.2);wide(glass(76,1.8),D+5.2,.12,.9);wide(glass(81,1.8),D+5.2,.10,.9);carriage(END-1.0,.8)
master('letter_v2',([0,14.9,15,19.9,20,43.9,44,51.7,52,52.6,57.5,58,67.9,68,76],[1.2,1.2,1,1,1.6,1.6,1.05,1.0,.75,.95,1.2,1.6,1.6,1.1,1.1]))
