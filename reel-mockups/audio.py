"""Original music + SFX for the five mockups. Everything is synthesised; nothing is sampled.
112.5 BPM, 18 beats. 0-3 hook | 3-7 name | 7-11 roles | 11-13 quarter-beat montage | 13 hit + tail"""
import json, sys, wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
SR=44100; B=60/112.5; N=int(18*B*SR); rng=np.random.default_rng(7)
def env(n,a,d): t=np.arange(n)/SR; return np.minimum(t/max(a,1e-4),1)*np.exp(-t/d)
def filt(x,f,kind): return sosfilt(butter(2,f,kind,fs=SR,output='sos'),x)
def hz(m): return 440*2**((m-69)/12)
def noise(d): return rng.standard_normal(int(d*SR))
class Mix:
    def __init__(s): s.dry=np.zeros((N,2)); s.wet=np.zeros((N,2))
    def add(s,x,beat,g=1,pan=0,send=.15):
        i=int(beat*B*SR); x=x[:max(0,N-i)]*g
        st=np.stack([x*np.sqrt((1-pan)/2),x*np.sqrt((1+pan)/2)],1)
        s.dry[i:i+len(x)]+=st; s.wet[i:i+len(x)]+=st*send
    def out(s):
        n=int(1.8*SR); ir=np.stack([filt(noise(1.8),5000,'low') for _ in 'LR'],1)*np.exp(-np.arange(n)/SR/.4)[:,None]
        ir/=np.sqrt((ir**2).sum(0)); w=fftconvolve(s.wet,ir,axes=0)[:N]
        y=s.dry+w; y=np.tanh(y*1.15); y*=.89/np.abs(y).max()
        f=int(.35*SR); y[-f:]*=np.linspace(1,0,f)[:,None]; return y
def pluck(m,d=.16,kind='mallet'):
    n=int(.9*SR); t=np.arange(n)/SR; f=hz(m)
    if kind=='mallet': x=np.sin(2*np.pi*f*t)+.35*np.sin(2*np.pi*4*f*t)*np.exp(-t/.03)
    elif kind=='fm': x=np.sin(2*np.pi*f*t+2.2*np.exp(-t/.06)*np.sin(2*np.pi*2*f*t))
    elif kind=='keys': x=np.sin(2*np.pi*f*t+1.1*np.exp(-t/.18)*np.sin(2*np.pi*f*t))*(1+.18*np.sin(2*np.pi*5*t)); d*=2.2
    elif kind=='glass': x=np.sin(2*np.pi*f*2*t)*.7+.35*np.sin(2*np.pi*5.4*f*t)*np.exp(-t/.08)+.3*np.sin(2*np.pi*f*t); d*=2.6
    elif kind=='bounce': x=np.sin(2*np.pi*np.cumsum(f*(1+.25*np.exp(-t/.02)))/SR)+.2*np.sin(4*np.pi*f*t)
    elif kind=='wood': x=np.sin(2*np.pi*f*t)*.8+.6*np.sin(2*np.pi*2.76*f*t)*np.exp(-t/.02)+.2*rng.standard_normal(n)*np.exp(-t/.006)
    else: x=np.sign(np.sin(2*np.pi*f*t))*.35; x=filt(x,3500,'low')
    return x*env(n,.002,d)
def tick(f=7000,d=.012): return filt(noise(.08),[f*.8,min(f*1.3,20000)],'band')*env(int(.08*SR),.0005,d)
def kick(g=1): n=int(.4*SR);t=np.arange(n)/SR; return np.sin(2*np.pi*np.cumsum(46+120*np.exp(-t/.025))/SR)*env(n,.001,.13)*g
def clap(): return filt(noise(.25),[900,4500],'band')*env(int(.25*SR),.001,.05)
def whoosh(d=.45,lo=400,hi=5000):
    x=noise(d);n=len(x);p=np.linspace(0,1,n);a=filt(x,[lo,lo*3],'band');b=filt(x,[hi/2,hi],'band')
    return (a*(1-p)+b*p)*np.sin(np.pi*p**1.6)**2
def riser(d):
    n=int(d*SR);p=np.linspace(0,1,n);w=noise(d);t=np.arange(n)/SR
    return filt(w,2500,'high')*p**3*.5+np.sin(2*np.pi*np.cumsum(180*4**p)/SR)*p**2*.25*(.6+.4*np.sin(2*np.pi*t*(1/B)*4))
def sub(d=2.2): n=int(d*SR);t=np.arange(n)/SR; return np.sin(2*np.pi*np.cumsum(43.6+50*np.exp(-t/.07))/SR)*env(n,.002,.75)
def snip(): x=np.zeros(int(.12*SR)); a=tick(5200,.01);b=tick(8200,.018); x[:len(a)]+=a; i=int(.035*SR); x[i:i+len(b)]+=b*1.3; return x
def beep(f,d=.12): n=int(d*SR); return np.sin(2*np.pi*f*np.arange(n)/SR)*np.minimum(1,np.minimum(np.arange(n),n-np.arange(n))/200)
def rip(d=.28): x=filt(noise(d),[1200,7000],'band'); g=np.repeat(rng.random(int(len(x)/180)+1),180)[:len(x)]; return x*g**2*np.linspace(.4,1,len(x))*np.where(np.arange(len(x))>len(x)-300,0,1)
def boing(f0,f1,d=.3): n=int(d*SR);t=np.arange(n)/SR; f=f1+(f0-f1)*np.exp(-t/.05)*np.cos(2*np.pi*11*t); return np.sin(2*np.pi*np.cumsum(f)/SR)*env(n,.003,.12)
S={ # instrument, root, chord degrees, motif (8th-note steps, None = rest)
 'timeline':('mallet',62,[0,3,7,10],[0,None,2,1,None,3,2,None]),
 'waveform':('fm',57,[0,5,7,12],[0,0,None,2,None,1,None,3]),
 'keyframe':('bounce',64,[0,4,7,11],[0,2,None,3,None,2,1,None]),
 'cutpaste':('wood',60,[0,2,7,9],[0,None,1,0,2,None,3,1]),
 'podcast':('keys',58,[0,3,7,10],[0,None,2,None,3,None,1,2]),
 'studio':('glass',55,[0,3,7,14],[0,None,None,2,None,3,None,1]),
 'broadcast':('pulse',59,[0,3,5,10],[0,None,None,2,3,None,1,None])}
def make(k):
    inst,root,ch,mot=S[k]; m=Mix()
    for i in range(22):                                   # motif; thins out before the drop
        d=mot[i%8]
        if d is not None and i<20: m.add(pluck(root+ch[d]+(12 if i%16>11 else 0),.15,inst),i/2,.34,[-.3,.3][i%2],.35)
    for i in range(0,44):
        if i%4!=0 and i/4>2.9: m.add(tick(7000+600*(i%3)),i/4,.22+.1*(i%4==2),.35*(-1)**i,.05)
    for b in (3,4,5,6,7,8,9,10): m.add(kick(),b,.45,0,.02)
    for b in (4,6,8,10): m.add(clap(),b,.28,0,.25)
    m.add(riser(2*B),9,.75,0,.2)
    for q in range(8):
        b=11+q/4; m.add(tick(9000),b,.5,(-1)**q*.4); m.add(snip(),b,.5,(-1)**q*.3,.15)
        m.add(pluck(root+12+ch[(q*3)%4],.07,inst),b,.22,0,.3)
    for b in (11,11.5,12,12.5): m.add(kick(),b,.95,0,.02)
    for b in (11.5,12.5): m.add(clap(),b,.45,0,.3)
    for i,c in enumerate(ch): m.add(pluck(root-12+c,1.0,inst),13,.28,(i-1.5)*.4,.8); m.add(pluck(root+c,.5,inst),14+i/2,.16,0,.8)
    m.add(sub(),13,1.0,0,.1); m.add(kick(),13,.8); m.add(clap(),13,.5,0,.8)
    m.add(whoosh(B,300,7000),12.05,.5)
    cuts=[0,1,3,4,5,6,7,8,9,10]
    if k=='timeline':
        for b in cuts: m.add(snip(),b,.8,.2,.15)
        for i in range(12): m.add(tick(3500,.008),14+i*.12,.35)
    if k=='waveform':
        for i in range(12): m.add(tick(2600+i*120,.009),i*.2,.5,0,.05)
        for b in (3,7,8,9,10): m.add(whoosh(.35,150,1800),b-.3,.8); m.add(sub(.5),b,.45)
    if k=='keyframe':
        m.add(boing(300,620,.5),1,.5)
        for i in range(3): m.add(boing(880,330+90*i,.35),4+i,.45,(i-1)*.4,.3)
        for b in (7,8,9,10): m.add(whoosh(.3,600,6000),b-.35,.7); m.add(boing(500,760),b+.1,.3)
    if k=='cutpaste':
        for b in cuts: m.add(rip(.2),b-.05 if b else 0,.55,(-1)**b*.4,.1); m.add(filt(kick(),700,'low'),b,.35)
        for i in range(5): m.add(snip(),.3+i*.45,.6,.3-.15*i)
    if k=='broadcast':
        for b in (0,1,2): m.add(beep(1000),b,.3,0,.1)
        hum=filt(noise(17*B),[2500,6000],'band'); m.add(hum,0,.012)
        for b in (3,7,8,9,10): m.add(filt(noise(.14),1500,'high')*env(int(.14*SR),.001,.06),b,.55); m.add(beep(2000,.03),b+.25,.2)
        n=int(.4*SR); m.add(np.sin(2*np.pi*np.cumsum(9000*np.exp(-np.arange(n)/SR/.07)+60)/SR)*env(n,.001,.12),17,.4)
    return m.out()
if __name__=='__main__':
    k=sys.argv[1]; y=make(k)
    with wave.open(f'output/{k}.wav','wb') as w: w.setparams((2,2,SR,0,'NONE','')); w.writeframes((y*32767).astype('<i2').tobytes())
    mono=np.abs(y).max(1); h=SR//120; p=mono[:N//h*h].reshape(-1,h).max(1)
    json.dump([round(float(v),3) for v in p],open(f'output/{k}.env.json','w'))
    print(k,'peak',mono.max().round(3),'beat-rms',[round(float(np.sqrt((y[int(b*B*SR):int((b+1)*B*SR)]**2).mean())),2) for b in range(18)])
