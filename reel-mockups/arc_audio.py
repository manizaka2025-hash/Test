"""Full reel score: 60 beats @112.5 BPM (32 s). The music follows the tension curve on screen."""
import json, wave, numpy as np
import audio as a
a.N=int(60*a.B*a.SR); from audio import *
m=a.Mix(); R=62; mot=[0,None,2,1,None,3,2,None]; ch=[0,3,7,10]; prog=[0,-4,-2,-5]
def pad(root,beats,g,b):
    n=int(beats*B*SR);t=np.arange(n)/SR;x=sum(np.sin(2*np.pi*hz(root+c)*t*(1+d))for c in(0,7,12,15)for d in(-.002,.002))/8
    m.add(filt(x,1800,'low')*np.minimum(1,np.minimum(t/.25,(t[-1]-t)/.35)),b,g,0,.6)
def motif(s,e,g,up=0):
    for i in range(int(s*2),int(e*2)):
        d=mot[i%8]
        if d is not None: m.add(pluck(R+prog[(i//16)%4]+ch[d]+up,.15),i/2,g,[-.3,.3][i%2],.35)
def drums(s,e,g=1):
    for b in range(s,e):
        m.add(kick(),b,.6*g,0,.02)
        if b%2: m.add(clap(),b,.32*g,0,.25)
        for q in(.25,.5,.75): m.add(tick(7400,.014),b+q,(.3 if q==.5 else .18)*g,.35,.05)
        n=int(.42*SR);t=np.arange(n)/SR;f=hz(38+prog[(b//8)%4]);m.add(np.tanh(2*np.sin(2*np.pi*f*t))*env(n,.004,.16),b+.5,.26*g,0,.03)
# tidy: dry, metronomic
for b in range(0,8): m.add(tick(3200,.01),b,.5,0,.03); m.add(tick(5200,.007),b+.5,.25,.2,.03)
motif(0,8,.26)
for i in range(4): m.add(tick(1800+500*i,.012),4+.25*i,.7,(i-1.5)*.3)
# arc: warmth arrives, then the reel holds its breath on "stay."
pad(50,5,.5,8); motif(8,15,.3); m.add(whoosh(1.0,250,3500),11,.7)
for i in range(12): m.add(pluck(R+[0,3,5,7,10,12,15,17,19,22,24,27][i],.1),11+i/6,.2,-.6+i*.11,.4)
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
y=m.out()
i=int(41.75*B*SR); j=int(42*B*SR); y[i:j]*=np.linspace(1,0,j-i)[:,None]**6      # the gap before the hit
with wave.open('output/arc.wav','wb') as w: w.setparams((2,2,SR,0,'NONE','')); w.writeframes((y*32767).astype('<i2').tobytes())
mono=np.abs(y).max(1);h=SR//120;json.dump([round(float(v),3) for v in mono[:len(mono)//h*h].reshape(-1,h).max(1)],open('output/arc.env.json','w'))
print('arc rms/4beats',[round(float(np.sqrt((y[int(b*B*SR):int((b+4)*B*SR)]**2).mean())),2) for b in range(0,60,4)])
