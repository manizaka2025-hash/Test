"""Broadcast v2: 76 beats (40.5 s). Separate MUSIC and SFX buses; music ducks under the effects.
All synthesised. Every effect is placed from the same beat list the picture uses."""
import json, wave, numpy as np
import audio as a
END=76; a.N=int(END*a.B*a.SR); from audio import *
r=np.random.default_rng(21); N=a.N
TXT=['CLEAN','CUTS','MAKE A','VIDEO','TIDY.','A','STORY','ARC','MAKES','PEOPLE','STAY.',"I'M A",'CONTENT|STRATEGIST','AND','VIDEO|EDITOR','WHO SHAPES|FOOTAGE','AROUND|NARRATIVE|ARCS','AND VIEWER|PSYCHOLOGY:','HOW TO','WHEN|TO BUILD','TENSION','','AND WHERE|TO PAY|IT OFF.',"WOULD|YOU LIKE A|FEW IDEAS","ON HOW I'D|APPROACH|ONE OF YOUR|VIDEOS?",'DM NOW']
LEN=[1,1,1,1,4,1,2,2,1,1,5,1,3,1,3,4,4,4,4,3,1,4,6,4,6,8]; ST=np.r_[0,np.cumsum(LEN)][:-1]
C=dict(cut=1,tidy=4,arc=11,stay=15,open=40,build=44,tens=47,mont=48,pay=52,q1=58,q2=62,dm=68)
mu,fx=a.Mix(),a.Mix()
T=lambda d:np.arange(int(d*SR))/SR
def bp(x,lo,hi): return filt(x,[lo,hi],'band')
def fade(x,i=.003,o=.01): n=len(x);e=np.minimum(1,np.minimum(np.arange(n)/(i*SR+1),(n-np.arange(n))/(o*SR+1))); return x*e
def wide(x,b,g=1,send=.2,d=.011):                                   # decorrelated stereo: opposite sides a few ms apart
    fx.add(x,b,g*.75,-.85,send); fx.add(np.r_[np.zeros(int(d*SR)),x],b,g*.75,.85,send)
def sweep(f0,f1,d,shape=1.): t=T(d);p=(t/d)**shape; return np.sin(2*np.pi*np.cumsum(f0*(f1/f0)**p)/SR)
def nsweep(d,f0,f1,q=.5):                                            # noise with a moving filter, block by block, cross-faded
    n=int(d*SR);w=1024;h=w//2;x=r.standard_normal(n+w);y=np.zeros(n+w);win=np.hanning(w);fr=np.fft.rfftfreq(w,1/SR)
    for i in range(0,n,h):
        f=f0*(f1/f0)**(i/n);S=np.fft.rfft(x[i:i+w]*win)*np.exp(-(np.log2((fr+1)/f)/q)**2);y[i:i+w]+=np.fft.irfft(S,w)
    y=y[:n];return y/(np.abs(y).max()+1e-9)
def impact(size=1.):                                                 # transient + body + sub + air tail
    d=.5+1.6*size;t=T(d);sub_=np.sin(2*np.pi*np.cumsum(38+95*np.exp(-t/.045))/SR)*np.exp(-t/(.16+.45*size))
    body=bp(r.standard_normal(len(t)),110,700)*np.exp(-t/.07)*.9; clk=filt(r.standard_normal(len(t)),2500,'high')*np.exp(-t/.006)*.8
    return fade(np.tanh(1.6*(sub_+body*.7))*.8+clk*.5)
def channel(b,g=1,note=0):                                           # knob clunk > static > the tuner locks with a soft tone
    t=T(.09);fx.add(np.sin(2*np.pi*(170*np.exp(-t/.03)+70)*t)*np.exp(-t/.022)+bp(r.standard_normal(len(t)),900,3800)*np.exp(-t/.005)*.8,b,.6*g,0,.06)
    wide(fade(nsweep(.13,7500,2200,.8)*np.exp(-T(.13)/.045)),b+.015,.30*g,.12)
    t=T(.35);f=hz(71+note);fx.add((np.sin(2*np.pi*f*t)+.4*np.sin(2*np.pi*2.01*f*t))*np.exp(-t/.07)*np.minimum(1,t/.004),b+.07,.10*g,.25,.6)
def key(b,g=.1,p=0):                                                 # one teletype strike
    t=T(.035);f=2300+r.random()*900;fx.add((bp(r.standard_normal(len(t)),1500,6500)*np.exp(-t/.003)+.5*np.sin(2*np.pi*f*t)*np.exp(-t/.006)+.5*np.sin(2*np.pi*240*t)*np.exp(-t/.007)),b,g*(.8+.4*r.random()),p,.08)
def glass(m,d=1.2): t=T(d*2);f=hz(m);return fade((np.sin(2*np.pi*f*t)+.45*np.sin(2*np.pi*2.756*f*t)*np.exp(-t/.12)+.2*np.sin(2*np.pi*5.404*f*t)*np.exp(-t/.05))*np.exp(-t/(d*.4)),.002,.05)
# ---------- MUSIC (kept simple so the effects read) ----------
R=59;ch=[0,3,7,10];prog=[0,-4,-2,-5]
def pad(root,beats,g,b):
    t=T(beats*B);x=[sum(np.sin(2*np.pi*hz(root+c)*t*(1+d*s)) for c in(0,7,12,15) for d in(.0015,-.0022))/8 for s in(1,-1)]
    e=np.minimum(1,np.minimum(t/.3,(t[-1]-t)/.4));[mu.add(filt(v,1600,'low')*e,b,g,p,.5) for v,p in zip(x,(-.8,.8))]
def motif(s,e,g,up=0):
    m=[0,None,None,2,3,None,1,None]
    for i in range(int(2*s),int(2*e)):
        d=m[i%8]
        if d is not None: mu.add(pluck(R+prog[(i//16)%4]+ch[d]+up,.16,'pulse'),i/2,g,[-.45,.45][i%2],.4)
def drums(s,e,g=1):
    for b in range(s,e):
        mu.add(kick(),b,.55*g,0,.02)
        if (b-s)%2: mu.add(clap(),b,.26*g,0,.3)
        for q in(.25,.5,.75): mu.add(tick(8200,.013),b+q,(.24 if q==.5 else .13)*g,.4,.05)
        t=T(.42);f=hz(35+prog[(b//8)%4]);mu.add(filt(np.tanh(2*np.sin(2*np.pi*f*t)),900,'low')*np.exp(-t/.16),b+.5,.26*g,0,.02)
motif(0,8,.2);pad(47,4,.35,8);motif(8,15,.24);pad(47,5,.6,15)
drums(20,40,.75);motif(20,40,.24);[pad(47+prog[(b//8)%4],4,.3,b) for b in range(24,40,4)]
drums(40,47,.6);motif(40,47,.2);pad(47,7,.35,40)
for i in range(8): mu.add(kick(),48+i/2 if i<4 else 50+(i-4)/2,.5)
pad(47,8,.55,52);drums(53,68,.9);motif(52,68,.22,12);motif(52,68,.18);[pad(47+prog[(b//8)%4],4,.32,b) for b in(60,64)]
pad(47,7.4,.6,68);motif(68,72,.16)
# ---------- SFX ----------
# picture tube wakes up: relay, degauss "bwong", flyback whine
fx.add(impact(.25),0,.6,0,.2);t=T(.9);wide((np.sin(2*np.pi*50*t)+.5*np.sin(2*np.pi*150*t))*np.exp(-t/.22)*(1+.4*np.sin(2*np.pi*13*t)),0,.32,.3);fx.add(fade(sweep(3000,11000,.7,.4),.05,.4),0,.018,.3,.3)
for i,b in enumerate(ST):                                            # channel change on each new line
    if i in(0,21,22): continue
    channel(b,.75 if i<11 else .95,[0,3,7,10,12][i%5])
for i,b in enumerate(ST):                                            # teletype follows the letters as they appear
    if TXT[i] and i not in(1,4,7,10,20,25):
        for j,w in enumerate(TXT[i].split('|')):
            n=min(8,len(w));[key(b+j*.12+q*.3/n,.26,-.45+.9*q/max(1,n-1)) for q in range(n)]
# "cuts": shear and splice
fx.add(fade(nsweep(.16,2500,10500,.35)),1,.65,-.4,.12);t=T(.25);fx.add((np.sin(2*np.pi*3140*t)+.6*np.sin(2*np.pi*5230*t))*np.exp(-t/.045),1.05,.17,.3,.5);fx.add(impact(.15),1.02,.55);fx.add(fade(nsweep(.18,900,3200,.5)),1.42,.28,.4,.1);key(1.8,.5)
# "tidy.": the static finds its signal, then locks
x=nsweep(2*B,9000,1400,1.3);t=T(2*B)[:len(x)];wide(fade(x*(1-t/t[-1])**1.3*(.6+.4*np.sign(np.sin(2*np.pi*(9+20*t)*t))),.01,.05),4,.42,.15);fx.add(fade(sweep(2400,988,1.8*B,.5)*np.linspace(.2,1,len(sweep(2400,988,1.8*B)))),4.1,.05,0,.3)
fx.add(impact(.2),6,.6);wide(glass(83),6,.17,.7);wide(glass(90),6.12,.10,.7)
# "arc": one pixel-column at a time, panned across, pitch drawing the same arc
sc=[0,3,5,7,10]
for q in range(27):
    h=np.sin((q+.5)/27*np.pi);s=round(h*13);m=59+12*(s//5)+sc[s%5];t=T(.16);fx.add((np.sign(np.sin(2*np.pi*hz(m)*t))*.3+np.sin(2*np.pi*hz(m+12)*t))*np.exp(-t/.035)*np.minimum(1,t/.002),11+q/27,.15,-.9+1.8*q/26,.45)
for j in range(3): fx.add(impact(.12),11.3+j*.25,.42,(j-1)*.5,.2);fx.add(glass(71+[0,3,7][j],.6),11.3+j*.25,.12,(j-1)*.5,.6)
# "stay.": tape brake, deck clunk, then paused-tape flutter and a slow pulse
t=T(.75);p=t/t[-1];wide(fade(np.tanh(2*np.sin(2*np.pi*np.cumsum(420*(1-p)**1.8+24)/SR))*(1-p)**.6),15,.34,.15);fx.add(impact(.5),15,.8,0,.3);key(15.9,.7)
t=T(3.6*B);fl=bp(r.standard_normal(len(t)),350,1500)*(.5+.5*np.sin(2*np.pi*7.5*t))**3;wide(fade(fl,.3,.4),16,.035,.2)
for b in(16.5,17.75,19): 
    for o,g in((0,.42),(.33,.28)): t=T(.3);fx.add(np.sin(2*np.pi*np.cumsum(44+30*np.exp(-t/.03))/SR)*np.exp(-t/.08),b+o,g,0,.12)
wide(fade(nsweep(.9*B,500,6500,.5)*np.linspace(0,1,int(.9*B*SR))**2),19.1,.4,.2)
# soft air into each of the long lines, so the longer holds still move
for b in(21,25,28,32,36,40,58,62): wide(fade(nsweep(.42,300,4200,.55)*np.linspace(0,1,int(.42*SR))**2.2,.02,.02),b-.42/B,.26,.25)
for b,m in((23,83),(27,86),(30,83),(34,88),(38,86),(60,86),(65,90)): fx.add(glass(m,.9),b,.10,.6*(-1)**b,.9)
for i,b in enumerate((21,25,28,32,36)): fx.add(impact(.22),b,.45)
for b in(30.5,34.5,38.5,56,60.5,64.5,66.5):                           # a tracking line rolls through while you read
    wide(fade(nsweep(.5,3800,1100,.45)*np.sin(np.pi*T(.5)/.5)**2,.05,.05),b,.13,.3);key(b+.5,.2,.5)
for b in(63,64,65,66): fx.add(fade(np.sin(2*np.pi*[988,1175,1319,1480][int(b)-63]*T(.05)),.002,.02),b+.5,.10,-.5+.33*(b-63),.7)
# "how to open,": the tube blooms open
wide(fade(nsweep(.6*B*1.7,250,8500,.7),.01,.25),41,.6,.35);fx.add(impact(.6),41,.85,0,.3);[wide(glass(m,1.4),41.05+i*.06,.09,.8) for i,m in enumerate((71,78,83,87))]
# "to build": every meter column steps up
for q in range(12): m=59+[0,3,5,7,10,12,15,17,19,22,24,27][q];t=T(.2);fx.add((np.sin(2*np.pi*hz(m)*t)+.35*np.sin(2*np.pi*hz(m)*3*t))*np.exp(-t/.05),44+q*.12,.17,-.7+1.4*q/11,.3);key(44+q*.12,.22,-.7+1.4*q/11)
d=6.7*B*.55;t=T(7.7*B);p=t/t[-1]                                   # riser from "when" to the black gap: three stacked rising tones + air
n=len(t);wide(sum(np.sin(2*np.pi*np.cumsum(f*2**(p*2))/SR)*w for f,w in((110,.5),(165,.35),(221,.3)))*p**2.2*(.7+.3*np.sin(2*np.pi*np.cumsum(4+14*p)/SR)),44,.30,.2);wide(nsweep(7.7*B,600,9000,.9)[:n]*p[:n]**3,44,.5,.2)
# "tension": the signal breaks up in stutters, alarm underneath
for q in range(16): 
    if r.random()<.8: L=.02+.03*r.random();fx.add(fade(np.sign(sweep(300+r.random()*2500,200+r.random()*3000,L)),.001,.002),47+q/16,.16,r.random()*1.6-.8,.1)
for q in range(4): t=T(.09);fx.add(fade(np.sin(2*np.pi*740*t)+.5*np.sin(2*np.pi*1110*t)),47+q/4,.16,0,.2)
# montage: each picture has its own hit
cuts=[48,48.5,49,49.5]+[50+i/4 for i in range(7)]
for k,b in enumerate(cuts):
    fx.add(impact(.22+.02*k),b,.62,0,.12);P=(-1)**k*.5
    if k%4==0: t=T(.12);fx.add(fade(np.sin(2*np.pi*1000*t)),b,.2,0,.1)                       # colour bars: line-up tone
    if k%4==1: fx.add(fade(sweep(900,110,.16,.6)),b,.34,P,.2)                                 # giant letter: drop
    if k%4==2: wide(fade(filt(r.standard_normal(int(.13*SR)),1200,'high')*.4,.001,.03),b,.5,.1) # snow
    if k%4==3: [fx.add(fade(np.sin(2*np.pi*f*T(.022)),.001,.002),b+i*.045,.17,P,.1) for i,f in enumerate((1200,2200,1200,1750,2200))]  # data burst
x=glass(83,1.2)[::-1];x=x[-int(.7*SR):];wide(x*np.linspace(0,1,len(x))**2,51.75-.7/B,.3,0)    # reversed suck into silence
# PAYOFF
fx.add(impact(1.25),52,1.35,0,.35);t=T(2.4);br=sum(np.tanh(3*np.sin(2*np.pi*hz(m)*t*(1+dd))) for m in(35,47,54) for dd in(.002,-.003))/6;wide(filt(br,1100,'low')*np.exp(-t/.7)*np.minimum(1,t/.01),52,.5,.35)
wide(filt(r.standard_normal(int(2.6*SR)),3500,'high')*np.exp(-T(2.6)/.6),52,.13,.5);[wide(glass(m,2.2),52+i*.09,.13,.9) for i,m in enumerate((71,75,78,83,87,90))]
for q in range(8): fx.add(fade(np.sin(2*np.pi*1480*T(.03))),52.03+q*.25,.07*(1-q/10),.5*(-1)**q,.3)  # flashing frame
fx.add(impact(.3),58,.5);fx.add(impact(.3),62,.5)
# DM: box draws, dots bounce, message lands, handle types, name resolves
D=68;fx.add(impact(.55),D,.8,0,.35);fx.add(fade(sweep(400,1500,.4*B)),D+.2,.08,0,.2)
for q in range(4):
    b=D+.3+q*.35
    if b<D+1.45: t=T(.09);fx.add(fade(sweep(520+90*(q%3),760+90*(q%3),.07)),b,.2,-.4+.4*(q%3),.3)
wide(glass(83,1.5),D+1.5,.34,.7);wide(glass(90,1.8),D+1.72,.34,.8);fx.add(impact(.2),D+1.5,.6)
[key(D+2.4+q*1.7/17,.30,-.6+1.2*q/16) for q in range(17)];[key(D+4+q/17,.2,-.6+1.2*q/16) for q in range(17)]
wide(glass(78,1.8),D+5.05,.16,.9);wide(glass(83,1.8),D+5.05,.12,.9)
t=T(.42);fx.add(fade(sweep(9000,60,.34,.45)),END-.8,.22,0,.3);fx.add(impact(.2),END-.8,.55,0,.2);fx.add(fade(np.sin(2*np.pi*60*t)*np.exp(-t/.1)),END-.55,.4)
# ---------- MIX ----------
def bus(m,dec):
    n=int(2.4*SR);ir=np.stack([bp(r.standard_normal(n),250,7500) for _ in'LR'],1)*np.exp(-T(2.4)/dec)[:,None];ir[:int(.012*SR)]=0;ir/=np.sqrt((ir**2).sum(0));return m.dry+fftconvolve(m.wet,ir,axes=0)[:N]
M,X=bus(mu,.4),bus(fx,.6)
au=np.interp(np.arange(N)/SR/B,[0,14.9,15,19.9,20,43.9,44,51.7,52,52.6,57.5,58,67.9,68,76],[1,1,1,1,1.7,1.7,1.1,1.1,.72,.9,1.2,1.7,1.7,1.05,1.05])
X*=au[:,None]
e=np.abs(X).max(1);k=int(.006*SR);e=np.maximum.reduceat(e,np.arange(0,N,k));g=np.zeros(len(e));v=0.
for i,q in enumerate(e): v=max(q,v*np.exp(-k/SR/.14));g[i]=1-.62*min(1,v/.6)
g=np.interp(np.arange(N),np.arange(len(g))*k,g);M*=.62*g[:,None]
Y=M+X*1.0;i,j=int(51.75*B*SR),int(52*B*SR);Y[i:j]*=np.linspace(1,0,j-i)[:,None]**8
Y=np.tanh(Y*1.75);Y=Y-np.stack([filt(Y[:,c],24,'low') for c in(0,1)],1);Y*=.84/np.abs(Y).max();Y[-int(.05*SR):]*=np.linspace(1,0,int(.05*SR))[:,None]
def save(p,y):
    with wave.open(p,'wb') as w: w.setparams((2,2,SR,0,'NONE',''));w.writeframes((np.clip(y,-1,1)*32767).astype('<i2').tobytes())
save('output/broadcast_v2.wav',Y);save('output/broadcast_v2_sfx_only.wav',X*.84/np.abs(X).max())
mono=np.abs(Y).max(1);h=SR//120;json.dump([round(float(v),3) for v in mono[:N//h*h].reshape(-1,h).max(1)],open('output/broadcast_v2.env.json','w'))
rm=lambda z,b,l:float(np.sqrt((z[int(b*B*SR):int((b+l)*B*SR)]**2).mean()))
print('dur',N/SR,'| rms/4b mix',[round(rm(Y,b,4),2) for b in range(0,76,4)]);print('sfx-music dB',[round(20*np.log10(rm(X,b,4)/rm(M,b,4))) for b in range(0,76,4)]);print('L/R corr',round(float(np.corrcoef(Y.T)[0,1]),2),'crest dB',round(float(20*np.log10(np.abs(Y).max()/np.sqrt((Y**2).mean()))),1))
