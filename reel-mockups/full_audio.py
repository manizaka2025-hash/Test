"""Full reel score: 60 beats @112.5 BPM (32 s). The music follows the tension curve on screen."""
import json, sys, wave, numpy as np
import audio as a
a.N=int(60*a.B*a.SR); from audio import *
K=sys.argv[1] if len(sys.argv)>1 else 'arc'          # arc | waveform | keyframe | cutpaste | broadcast
I,R,ch,mot=S['timeline' if K=='arc' else K]; prog=[0,-4,-2,-5]; third=16 if K in('keyframe','cutpaste') else 15
RUN=[0,2,4,7,9,12,14,16,19,21,24,28] if third==16 else [0,3,5,7,10,12,15,17,19,22,24,27]
BR=R-24; BR+=12 if BR<36 else 0; m=a.Mix()
_pl=pluck
def pluck(n,d=.16,kind=None): return _pl(n,d,kind or I)
def cat(*xs):
    y=np.zeros(max(len(x) for x in xs))
    for x in xs: y[:len(x)]+=x
    return y
def snip():                                              # each concept cuts with its own sound
    if K=='waveform': return cat(whoosh(.12,200,3000)*1.2,kick(.5)[:9000],tick(4200,.01)*.6)
    if K=='keyframe': return cat(boing(420,760,.22)*.55,tick(6000,.008)*.8)
    if K=='cutpaste': return cat(rip(.16)*1.0,a.snip()*.7)
    if K=='broadcast': return cat(filt(noise(.12),1500,'high')*env(int(.12*SR),.001,.04)*.7,beep(2000,.03)*.3)
    if K=='podcast': return cat(filt(kick(.9),900,'low'),tick(1500,.012)*1.1,np.r_[np.zeros(2600),tick(2400,.01)*.9])      # tape-deck button
    if K=='studio': return cat(filt(kick(.8),1200,'low'),filt(noise(.09),[700,3200],'band')*env(int(.09*SR),.0005,.018)*1.1,np.r_[np.zeros(1900),tick(1900,.02)*.9],hum(.35)*.35)   # breaker + filament
    return a.snip()
def hum(d): n=int(d*SR);t=np.arange(n)/SR; return sum(np.sin(2*np.pi*100*h*t)/h for h in(1,2,3,5,7))*np.exp(-t/(d*.5))*np.minimum(1,t/.02)*.4
def pad(root,beats,g,b):
    n=int(beats*B*SR);t=np.arange(n)/SR;x=sum(np.sin(2*np.pi*hz(root+c)*t*(1+d))for c in(0,7,12,third)for d in(-.002,.002))/8
    m.add(filt(x,1800,'low')*np.minimum(1,np.minimum(t/.25,(t[-1]-t)/.35)),b,g,0,.6)
def motif(s,e,g,up=0):
    for i in range(int(s*2),int(e*2)):
        d=mot[i%8]
        if d is not None: m.add(pluck(R+prog[(i//16)%4]+ch[d]+up,.15),i/2,g,[-.3,.3][i%2],.35)
def drums(s,e,g=1):
    for b in range(s,e):
        m.add(kick(),b,.6*g,0,.02)
        if b%2: m.add(clap(),b,.32*g,0,.25)
        for q in(.25,.5,.75): m.add(tick({'keyframe':9000,'cutpaste':5200,'broadcast':8200,'podcast':4800,'studio':10500}.get(K,7400),.014),b+q+(.06 if K in('cutpaste','podcast') and q!=.5 else 0),(.3 if q==.5 else .18)*g,.35,.05)
        n=int(.42*SR);t=np.arange(n)/SR;f=hz(BR+prog[(b//8)%4]);m.add(np.tanh(2*np.sin(2*np.pi*f*t))*env(n,.004,.16),b+.5,.26*g,0,.03)
# tidy: dry, metronomic
for b in range(0,8): m.add(tick(3200,.01),b,.5,0,.03); m.add(tick(5200,.007),b+.5,.25,.2,.03)
motif(0,8,.26)
for i in range(4): m.add(tick(1800+500*i,.012),4+.25*i,.7,(i-1.5)*.3)
# arc: warmth arrives, then the reel holds its breath on "stay."
pad(50,5,.5,8); motif(8,15,.3); m.add(whoosh(1.0,250,3500),11,.7)
for i in range(12): m.add(pluck(R+RUN[i],.1),11+i/6,.2,-.6+i*.11,.4)
m.add(sub(2.4),15,.8); m.add(kick(),15,.6); pad(50,5,.8,15)
for i,b in enumerate((16.5,18)): m.add(pluck(R+12+[0,7][i],.7),b,.2,.2,.9)
# who I am
drums(20,32,.75); motif(20,32,.3); pad(46,4,.35,24); pad(48,4,.35,28)
# open / tension
m.add(whoosh(.8,200,6000),31.6,.8); motif(32,35,.3); drums(32,35,.6)
m.add(riser(6.7*B),35,.9,0,.2)
b=35.
while b<41.7:
    p=(b-35)/6.7; m.add(tick(6000+3000*p),b,.2+.35*p,(.4 if int(b*8)%2 else -.4)); m.add(pluck(R+round(p*12),.05),b,.12+.2*p,0,.2); b+=.5 if p<.35 else .25 if p<.75 else .125
for b in range(35,38): m.add(kick(),b,.7)
for i in range(4): m.add(kick(),38+i/2,.8); m.add(snip(),38+i/2,.6)
for i in range(7): m.add(snip(),40+i/4,.7,(-1)**i*.4); m.add(kick(),40+i/4,.6)
# payoff
m.add(sub(2.6),42,1.1,0,.1); m.add(kick(),42,1); m.add(clap(),42,.7,0,.9); pad(50,8,.6,42)
drums(43,52,1); motif(42,52,.3,12); motif(42,52,.22)
m.add(riser(2*B),50,.5)
# DM
m.add(sub(2.4),52,.9); m.add(clap(),52,.5,0,.8); pad(50,7.5,.7,52); motif(52,56,.24)
for q,f in((53.5,86),(53.75,93)): m.add(pluck(f,.12,'fm'),q,.3,0,.4)
for i in range(4): m.add(pluck(R-12+ch[i],1.1),56,.25,(i-1.5)*.4,.8)
for i in range(16): m.add(tick(3500,.008),54.5+i*.1,.25)
for c in [1,2,3,4,8,9,11,13,14,20,21,23,24,26,28,30,32,35,37,46,49]: m.add(snip(),c,.6,.2,.12)
if K=='keyframe':
    for q,g in((15.5,.5),(16.25,.35),(16.75,.22),(17.1,.12)): m.add(boing(700,260,.3),q,g,.2,.3)      # ball lands as the full stop
if K=='cutpaste':
    for q in(15.5,16,16.5,17): m.add(rip(.12),q,.4,.3); m.add(kick(.4),q,.4)                          # tape goes on
    m.add(rip(.5),33,1.0,0,.3)
if K=='waveform':
    for i in range(16): m.add(tick(2200+i*60,.009),4+i*.12,.4,0,.03)
if K=='broadcast':
    m.add(filt(noise(8),[2500,6000],'band'),0,.012); m.add(filt(noise(1.0),900,'high')*np.linspace(1,0,SR)**2,4,.35)
    n=int(.4*SR); m.add(np.sin(2*np.pi*np.cumsum(9000*np.exp(-np.arange(n)/SR/.07)+60)/SR)*env(n,.001,.12),59.2,.4)
if K=='podcast':
    m.add(filt(noise(31),[300,5000],'band'),0,.006)                                        # tape bed
    for i in range(34): m.add(tick(2500+rng.random()*3000,.004),rng.random()*58,.22,rng.random()-.5,.02)
    for q in(0,20,33): m.add(beep(880,.1),q,.16); m.add(beep(1320,.12),q+.22,.14)           # record arm / on air
    n=int(.7*SR);p=np.linspace(0,1,n); m.add(np.sin(2*np.pi*np.cumsum(330*(1-p)**1.5+30)/SR)*(1-p)*.8,15,.35)   # tape stop on "stay."
    for q in(52.4,52.9): m.add(sum(beep(f,.2) for f in(440,480))*.5,q,.22)                  # line 1 ringing
if K=='studio':
    for b,d in((0,2),(4,3),(15,4),(52,5)): m.add(hum(d),b,.16)
    x=hum(3.6)[::-1]; m.add(x,35,.5)                                                       # mains hum climbs with the tension
    for b in(38,38.5,39,39.5,40,40.5,41,41.5): m.add(filt(noise(.3),1200,'high')*env(int(.3*SR),.0005,.05),b,.5,0,.5)   # flash pops
    n=int(1.6*SR);p=np.linspace(0,1,n); m.add(np.sin(2*np.pi*np.cumsum(3000+6000*p**.5)/SR)*p*np.sin(np.pi*p),36.5,.05)
    for i in range(5): m.add(snip(),42+i*.11,.8-.1*i,(i-2)*.4,.4)
y=m.out(); out='arc' if K=='arc' else K+'_full'
i=int(41.75*B*SR); j=int(42*B*SR); y[i:j]*=np.linspace(1,0,j-i)[:,None]**6      # the gap before the hit
with wave.open(f'output/{out}.wav','wb') as w: w.setparams((2,2,SR,0,'NONE','')); w.writeframes((y*32767).astype('<i2').tobytes())
mono=np.abs(y).max(1);h=SR//120;json.dump([round(float(v),3) for v in mono[:len(mono)//h*h].reshape(-1,h).max(1)],open(f'output/{out}.env.json','w'))
print(out,'rms/4beats',[round(float(np.sqrt((y[int(b*B*SR):int((b+4)*B*SR)]**2).mean())),2) for b in range(0,60,4)])
