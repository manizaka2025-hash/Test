#!/usr/bin/env python3
"""Score + sound design for the BetterHelp glass spot. Original music synthesised here; UI sounds from the earshot bank.
Writes output/music.wav, output/sfx.wav (stems) and output/mix.wav (48 kHz stereo)."""
import numpy as np, subprocess, os, tempfile, sys
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, fftconvolve
SR=48000; DUR=20; N=int(SR*DUR); rng=np.random.default_rng(5)
hz=lambda m:440*2**((m-69)/12)
def filt(x,f,k='low',o=2): return sosfilt(butter(o,f,k,fs=SR,output='sos'),x,axis=0)
def add(b,x,t,g=1,pan=0):
    i=int(t*SR)
    if x.ndim==1: x=np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)*1.2
    if i<0: x=x[-i:]; i=0
    x=x[:max(0,N-i)]; b[i:i+len(x)]+=x*g
# ---- music: 120 bpm, one bar = 2 s, bar lines at -.25+2i, so the tap (5.75) and the big landings (3.75, 13.75) hit downbeats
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
CH=dict(D=(38,[57,62,66,69]),Bm=(47,[54,59,62,66]),G=(43,[55,59,62,66]),A=(45,[57,61,64,69]),Em=(40,[55,59,64,66]))
seq=['D','D','G','A','Bm','G','D','A','G','D']  # bar i starts at -.25+2i
dry=np.zeros((N,2)); wet=np.zeros((N,2)); drums=np.zeros((N,2)); low=np.zeros((N,2))
def glass(m,d=1.6): # struck-glass bell to match the bead
    t=np.arange(int(SR*d))/SR; f=hz(m); return sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t*k) for r,a,k in((1,1,3.4),(2.76,.22,7),(5.4,.09,14),(.5,.25,3)))*np.clip(t/.0015,0,1)
for i,c in enumerate(seq):
    t0=-.25+2*i; r,n=CH[c]; add(wet,pad(n,2,[800,900,1300,1500,1500,1900,2000,2300,1700,1300][i]),t0,1.1)
    beat=2<=i<8
    if beat:
        for b,g in [(0,.46),(.75,.34),(1.5,.38)]: add(low,bass(r,.5),t0+b,g)
        add(drums,kick(),t0,.5); add(drums,kick(),t0+1.25,.34)
        add(drums,noise(.14,1900,30),t0+1,.10,.05)
        for k in range(16):
            if k%4!=0: add(drums,noise(.04,8500,85),t0+k*.125,.03 if k%2 else .045,.4*(-1)**k)
    else: add(low,bass(r,1.9),t0,.30)
    arp=n+[n[0]+12,n[1]+12,n[2]+12]; pat=[0,2,4,3,5,2,6,4]
    for k in range(8):
        if (i==0 or i==9) and k%2: continue
        add(wet if k%2 else dry,pluck(arp[pat[k]]+12,1.1),t0+k*.25,.22 if beat else .15,pan=.6*np.sin(k*2.1+i))
for t0,m in [(.55,81),(1.25,86),(3.75,85),(4.75,81),(5.75,86),(7.75,83),(8.25,86),(8.75,90),(9.75,86),(10.75,83),(11.75,85),(12.25,88),(13.75,93),(14.75,90),(15.25,88),(17.25,86),(17.75,90),(18.75,93)]: add(wet,glass(m),t0,.13,.35*np.sin(m))
ti=np.arange(int(SR*2.6))/SR; ir=np.stack([rng.standard_normal(len(ti)) for _ in'LR'],1)*np.exp(-ti*2.6)[:,None]; ir=filt(filt(ir,4500),220,'high'); ir/=np.sqrt((ir**2).sum(0))
rev=lambda x:np.stack([fftconvolve(x[:,c],ir[:,c])[:N] for c in(0,1)],1)
# sidechain pump from the kick
duck=np.ones(N)
for i in range(2,8):
    for b in [0,1.25]:
        a=int((-.25+2*i+b)*SR); t=np.arange(int(.35*SR))/SR; duck[a:a+len(t)]=np.minimum(duck[a:a+len(t)],1-.28*np.exp(-t*9))
music=(dry+wet*.9+rev(dry*.5+wet)*.55)*duck[:,None]+low*duck[:,None]*.8+drums+rev(drums)*.06
fade=np.ones(N); k=int(2.6*SR); fade[-k:]=np.linspace(1,0,k)**1.5; music*=fade[:,None]; music=filt(music,28,'high'); music/=np.abs(music).max()
# ---- sound design, times are film seconds; whooshes are placed so their peak lands mid-morph
cues=[] # (sound, time of its loudest moment, gain dB, options)
for w,t,g in [('whoosh_big/swell',3.30,-14),('swipe/velvet',6.90,-14),('whoosh_fast/sleeve',10.05,-15),('swipe/glide',13.20,-14),('whoosh_big/swell',16.35,-14)]: cues.append((w,t,g,'--dur 1.3 --apex 0.65'))
for p,t,g in [('deep',.45,-14),('round',.95,-18),('round',1.15,-20),('deep',3.75,-15),('round',7.35,-15),('airy',7.55,-19),('deep',13.75,-15),('deep',16.85,-15),('round',17.75,-17)]: cues.append(('pro_pop_in/'+p,t,g,''))
for i in range(4): cues.append(('ui_pop/step',4.0+i*.11,-21,f'--seed {i+1}'))      # answers land
for i in range(4): cues.append(('swish/soft',10.05+i*.16,-22,f'--seed {i+1}'))      # cascade cards arrive
for i,t in enumerate((11.0,11.55,12.0)): cues.append(('drip/tiny',t,-20,f'--seed {i+1}')) # bead bounces down them
cues+=[('pro_click/soft',5.76,-10,''),('tap/soft',5.77,-14,''),('drip/tiny',5.79,-19,'--seed 4'),('notify/m0',7.75,-14,'--pitch D5'),('notify/m2',7.88,-14,'--pitch A5'),
 ('shimmer/m3',1.9,-26,''),('shimmer/m3',8.3,-27,''),('notify/mid_tine',14.5,-18,'--pitch D5'),('logo_sting/soft_bloom',17.15,-14,''),('pro_click/soft',18.9,-13,''),('tap/soft',18.91,-17,'')]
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
