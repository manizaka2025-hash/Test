#!/usr/bin/env python3
"""Score + sound design for the Men's Therapy Online neon film. Original music synthesised here; UI sounds from the earshot bank.
Writes output/music.wav, output/sfx.wav (stems) and output/mix.wav (48 kHz stereo)."""
import numpy as np, subprocess, os, tempfile, sys
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, fftconvolve
SR=48000; DUR=28; N=int(SR*DUR); rng=np.random.default_rng(21)
hz=lambda m:440*2**((m-69)/12)
def filt(x,f,k='low',o=2): return sosfilt(butter(o,f,k,fs=SR,output='sos'),x,axis=0)
def add(b,x,t,g=1,pan=0):
    i=int(t*SR)
    if x.ndim==1: x=np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)*1.2
    if i<0: x=x[-i:]; i=0
    x=x[:max(0,N-i)]; b[i:i+len(x)]+=x*g
# ---- music: 120 bpm, one bar = 2 s, bar lines at -.9+2i: the ring burst (3.1), calendar (7.1) and end card (25.1) hit downbeats
def pad(notes,d,bright):
    t=np.arange(int(SR*(d+1.2)))/SR; o=np.zeros((len(t),2))
    for m in notes:
        for det,p in((-.07,-.6),(.0,0),(.07,.6)):
            f=hz(m+det); ph=rng.random()*6.28
            s=sum(np.sin(2*np.pi*f*k*t+ph*k)/k**1.7 for k in range(1,9) if f*k<9000)
            o+=np.stack([s*(1-p)/2,s*(1+p)/2],1)
    e=np.clip(t/.5,0,1)*np.clip((d+1.2-t)/1.2,0,1)
    return filt(o*e[:,None],bright)*.05
def pluck(m,d=1.4):
    t=np.arange(int(SR*d))/SR; f=hz(m)
    return (np.sin(2*np.pi*f*t)*np.exp(-t*4)+.18*np.sin(2*np.pi*f*2*t)*np.exp(-t*7)+.10*np.sin(2*np.pi*f*5.4*t)*np.exp(-t*30))*np.clip(t/.002,0,1)
def bass(m,d):
    t=np.arange(int(SR*d))/SR; f=hz(m); return np.tanh(1.5*(np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t)))*np.clip(t/.01,0,1)*np.clip((d-t)/.08,0,1)*.6
def kick():
    t=np.arange(int(SR*.32))/SR; return np.sin(2*np.pi*(48*t+(110/28)*(1-np.exp(-28*t))))*np.exp(-t*11)
def noise(d,lo,dec):
    t=np.arange(int(SR*d))/SR; return filt(rng.standard_normal(len(t)),lo,'high')*np.exp(-t*dec)
CH=dict(Dm=(38,[50,53,57,64]),Bb=(46,[50,53,58,62]),F=(41,[48,53,57,60]),C=(36,[48,52,55,62]),Gm=(43,[50,55,58,62]),A=(45,[49,52,57,64]))
seq=['Dm','Dm','Bb','F','Dm','C','Gm','Bb','F','Dm','Bb','F','C','Dm','F']  # bar i starts at -.9+2i
dry=np.zeros((N,2)); wet=np.zeros((N,2)); drums=np.zeros((N,2)); low=np.zeros((N,2))
def glass(m,d=1.6): # struck-glass bell to match the bead
    t=np.arange(int(SR*d))/SR; f=hz(m); return sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t*k) for r,a,k in((1,1,3.4),(2.76,.22,7),(5.4,.09,14),(.5,.25,3)))*np.clip(t/.0015,0,1)
def glass(m,d=1.8):
    t=np.arange(int(SR*d))/SR; f=hz(m); return sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t*k) for r,a,k in((1,1,3),(2.76,.18,7),(5.4,.07,14),(.5,.3,2.6)))*np.clip(t/.0015,0,1)
def seqr(m,d,br): # filtered saw pulse, the engine of the night scenes
    t=np.arange(int(SR*d))/SR; f=hz(m); x=sum(np.sin(2*np.pi*f*k*t)/k*np.exp(-t*(3+k*br)) for k in range(1,14)); return x*np.clip(t/.003,0,1)*np.clip((d-t)/.03,0,1)*.5
def boom(d=2.6):
    t=np.arange(int(SR*d))/SR; return (np.sin(2*np.pi*(34*t+1.6*(1-np.exp(-t*16))))*np.exp(-t*1.7)+.25*filt(rng.standard_normal(len(t)),500)*np.exp(-t*7))*np.clip(t/.004,0,1)
for t0,g in [(.5,.30),(3.1,.62),(11.1,.34),(20.9,.30),(24.2,.55)]: add(wet,boom(),t0,g)
for i,c in enumerate(seq):
    t0=-.9+2*i; r,n=CH[c]; add(wet,pad(n,2,[500,700,900,1200,1300,1100,1500,1700,1300,1500,1700,1900,1900,1500,1100][i]),t0,1.15)
    beat=4<=i<8 or 9<=i<12
    if beat:
        for b in (0,1): add(drums,kick(),t0+b,.50)
        add(drums,kick(),t0+1.75,.26)
        for b in (.5,1.5): add(drums,noise(.20,1100,22),t0+b,.11,.05)
        for k in range(8): add(drums,noise(.04,8500,80),t0+k*.25+.125,.05,.4*(-1)**k)
        for k in range(8): add(low,bass(r if r<44 else r-12,.22),t0+k*.25,.30 if k%4 else .42)
    else: add(low,bass(r if r<44 else r-12,1.95),t0,.30)
    if i>=2:
        up=[0,12,7,12,15 if c in('Dm','Gm') else 16,12,7,12]
        for k in range(16):
            if (i in (8,12,13,14)) and k%2: continue
            g=(.17 if beat else .11)*(1 if k%4==0 else .7); add(wet if k%3 else dry,seqr(r+12+up[k%8]+(12 if r<40 else 0),.24,1.2+1.0*np.cos(i*.9+k*.2)),t0+k*.125,g,.55*np.sin(k*1.7+i))
for t0,m in [(.6,81),(1.6,77),(3.1,86),(4.1,81),(5.1,84),(7.1,89),(7.6,86),(8.6,81),(11.1,86),(12.1,82),(13.1,86),(16.1,84),(17.1,81),(18.1,86),(21.1,89),(21.6,86),(22.1,93),(23.1,88),(25.1,89),(25.6,86),(26.6,93)]: add(wet,glass(m),t0,.11,.4*np.sin(m))
ti=np.arange(int(SR*2.6))/SR; ir=np.stack([rng.standard_normal(len(ti)) for _ in'LR'],1)*np.exp(-ti*2.6)[:,None]; ir=filt(filt(ir,4500),220,'high'); ir/=np.sqrt((ir**2).sum(0))
rev=lambda x:np.stack([fftconvolve(x[:,c],ir[:,c])[:N] for c in(0,1)],1)
# sidechain pump from the kick
duck=np.ones(N)
for i in list(range(4,8))+list(range(9,12)):
    for b in [0,1]:
        a=int((-.9+2*i+b)*SR); t=np.arange(int(.4*SR))/SR; duck[a:a+len(t)]=np.minimum(duck[a:a+len(t)],1-.42*np.exp(-t*8))
music=(dry+wet*.9+rev(dry*.5+wet)*.55)*duck[:,None]+low*duck[:,None]*.8+drums+rev(drums)*.06
tt=np.arange(N)/SR; music*=np.interp(tt,[0,2.8,3.1,6.9,7.1,14.9,15.3,16.9,17.1,22.8,23.3,24.9,25.1,28],[.45,.6,.72,.66,1,1,.6,.75,1.08,1.08,.62,.7,.95,.9])[:,None]
fade=np.ones(N); k=int(2.6*SR); fade[-k:]=np.linspace(1,0,k)**1.5; music*=fade[:,None]; music=filt(music,28,'high'); music/=np.abs(music).max()
# ---- sound design, times are film seconds; whooshes are placed so their peak lands mid-morph
cues=[] # (sound, time of its loudest moment, gain dB, options)
for w,t,g in [('whoosh_big/swell',3.02,-13),('swipe/velvet',6.62,-14),('whoosh_fast/sleeve',11.05,-14),('swipe/glide',15.6,-14),('swipe/velvet',20.45,-14),('whoosh_big/swell',24.1,-13)]: cues.append((w,t,g,'--dur 1.3 --apex 0.65'))
for p,t,g in [('deep',.5,-14),('deep',7.15,-16),('round',8.3,-20),('round',11.6,-16),('round',16.15,-16),('deep',20.98,-15),('deep',24.6,-15),('round',25.7,-18)]: cues.append(('pro_pop_in/'+p,t,g,''))
for i in range(6): cues.append(('ui_pop/step',12.15+i*.13,-21,f'--seed {i%4+1}'))      # free times
for i in range(11): cues.append((['typing_key/laptop','typing_key/light'][i%2],16.72+i*.082,-23+(i*5%3),f'--seed {i%5+1}'))   # typing the name
for i in range(16): cues.append((['typing_key/laptop','typing_key/light'][i%2],17.93+i*.0625,-23+(i*5%3),f'--seed {i%5+1}'))  # typing the email
for i in range(4): cues.append(('ui_pop/soft',21.55+i*.12,-22,f'--seed {i+1}'))         # coaches
for t in (9.92,14.32,19.62): cues+=[('pro_click/soft',t,-10,''),('tap/soft',t+.01,-14,'')]
cues+=[('pro_riser/air_gate',2.85,-22,''),('shimmer/m3',1.8,-26,''),('notify/m0',20.98,-14,'--pitch D5'),('notify/m2',21.11,-14,'--pitch A5'),('shimmer/m3',21.5,-27,''),('logo_sting/soft_bloom',24.75,-14,''),('pro_click/soft',26.62,-12,''),('tap/soft',26.63,-16,'')]
tmp=tempfile.mkdtemp(); cache={}
from concurrent.futures import ThreadPoolExecutor
def ren(k):
    f=f"{tmp}/{abs(hash(k))}.wav"; subprocess.run([os.path.expanduser('~/.local/bin/earshot'),'sfx','render',k[0],'-o',f,*k[1].split()],check=True,capture_output=True)
    x=subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac','2','-ar',str(SR),'-'],check=True,capture_output=True).stdout
    return k,np.frombuffer(x,'<f4').reshape(-1,2).astype(float)
with ThreadPoolExecutor(3) as ex: cache=dict(ex.map(ren,sorted({(c[0],c[3]) for c in cues})))
sfx=np.zeros((N,2))
for s,t,g,o in cues:
    x=cache[(s,o)]; pk=np.abs(x).max(1).argmax()/SR; add(sfx,x,t-pk,10**(g/20))
sfx=sfx+rev(sfx)*.10; f2=np.ones(N); k=int(1.2*SR); f2[-k:]=np.linspace(1,0,k); sfx*=f2[:,None]
music*=10**(-9/20); mix=np.tanh((music+sfx)*1.05)
for n,x in(('music',music),('sfx',sfx),('mix',mix)): wavfile.write(f'output/{n}.wav',SR,(np.clip(x,-1,1)*32767).astype('<i2'))
print('cues',len(cues),'sfx peak',np.abs(sfx).max(),'mix peak',np.abs(mix).max())
