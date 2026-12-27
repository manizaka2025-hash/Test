#!/usr/bin/env python3
"""Score + sound design for the BetterHelp sign-up film. Original music synthesised here; UI sounds from the earshot bank.
Writes output/music.wav, output/sfx.wav (stems) and output/mix.wav (48 kHz stereo)."""
import numpy as np, subprocess, os, tempfile, sys
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, fftconvolve
SR=48000; DUR=36.5; N=int(SR*DUR); OFF=.5; rng=np.random.default_rng(11)
hz=lambda m:440*2**((m-69)/12)
def filt(x,f,k='low',o=2): return sosfilt(butter(o,f,k,fs=SR,output='sos'),x,axis=0)
def add(b,x,t,g=1,pan=0):
    i=int(t*SR)
    if x.ndim==1: x=np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)*1.2
    if i<0: x=x[-i:]; i=0
    x=x[:max(0,N-i)]; b[i:i+len(x)]+=x*g
# ---- music: 120 bpm, one bar = 2 s, bar lines at .5, 2.5, 4.5 ... so scene landings sit on beats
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
CH=dict(F=(41,[53,57,60,64]),C=(48,[55,60,64,67]),Dm=(38,[53,57,60,65]),Bb=(46,[53,58,62,65]),Gm=(43,[55,58,62,65]))
seq=['F','Bb', 'F','C','Dm','Bb', 'F','C','Dm', 'Gm','C', 'F','C','Bb','C', 'F','Bb','F']  # bar i starts at .5+2i
dry=np.zeros((N,2)); wet=np.zeros((N,2)); drums=np.zeros((N,2)); low=np.zeros((N,2))
for i,c in enumerate(seq):
    t0=.5+2*i; r,n=CH[c]; bright=650 if i<2 else 1200 if i<11 else 2000
    if t0>=36: continue
    add(wet,pad(n,2,bright),t0,1.0)
    beat=2<=i<9 or 11<=i<15
    if beat:
        for b in [0,.75,1.25]: add(low,bass(r-12 if r>43 else r,.45),t0+b,.42)
    else: add(low,bass(r-12 if r>43 else r,1.9),t0,.26)
    arp=n+[n[0]+12,n[1]+12,n[2]+12]; pat=[0,3,2,4,1,5,3,6]
    for k in range(8):
        if (i<1 or i>=15) and k%2: continue
        g=.15 if i<2 else .21 if i<9 else .17 if i<11 else .26
        if i>=16: g*=.6
        add(wet if k%2 else dry,pluck(arp[pat[k]]+12),t0+k*.25,g,pan=.55*np.sin(k*2.1+i))
    if i>=11 and i<15:  # small answering melody once she is matched
        for b,m in zip([0,.5,1,1.5],[[81,84,81,77],[79,76,79,84],[82,81,77,74],[79,81,82,84]][i-11]): add(wet,pluck(m,1.8),t0+b,.17,.2)
    if beat:
        for b in [0,1]: add(drums,kick(),t0+b,.42)
        for b in [.5,1.5]: add(drums,noise(.11,2600,38),t0+b,.075,.12)
        for k in range(8): add(drums,noise(.05,8000,75),t0+k*.25,.038 if k%2 else .02,.35)
ti=np.arange(int(SR*2.6))/SR; ir=np.stack([rng.standard_normal(len(ti)) for _ in'LR'],1)*np.exp(-ti*2.6)[:,None]; ir=filt(filt(ir,4500),220,'high'); ir/=np.sqrt((ir**2).sum(0))
rev=lambda x:np.stack([fftconvolve(x[:,c],ir[:,c])[:N] for c in(0,1)],1)
# sidechain pump from the kick
duck=np.ones(N)
for i in list(range(2,9))+list(range(11,15)):
    for b in [0,1]:
        a=int((.5+2*i+b)*SR); t=np.arange(int(.35*SR))/SR; duck[a:a+len(t)]=np.minimum(duck[a:a+len(t)],1-.28*np.exp(-t*9))
music=(dry+wet*.9+rev(dry*.5+wet)*.55)*duck[:,None]+low*duck[:,None]*.8+drums+rev(drums)*.06
fade=np.ones(N); k=int(2.6*SR); fade[-k:]=np.linspace(1,0,k)**1.5; music*=fade[:,None]; music=filt(music,28,'high'); music/=np.abs(music).max()
# ---- sound design, times are film seconds; whooshes are placed so their peak lands mid-morph
M=[3.0,7.5,12.5,17.0,21.0,25.5,30.0]; CL=[6.75,11.6,16.05,24.7]
cues=[] # (sound, time of its loudest moment, gain dB, options)
cues+=[('pro_pop_in/round',.12,-12,''),('logo_sting/soft_bloom',.6,-15,''),('swish/soft',1.55,-20,'')]
W=['whoosh_big/swell','swipe/velvet','swipe/glide','whoosh_fast/sleeve','swipe/velvet','swipe/glide','whoosh_big/swell']
for i,m in enumerate(M):
    cues.append((W[i],m+OFF+.42,[-14,-14,-15,-14,-14,-15,-14][i],'--dur 1.3 --apex 0.65'))
    cues.append((['pro_pop_in/deep','pro_pop_in/round','pro_pop_in/airy','pro_pop_in/round','pro_pop_in/deep','pro_pop_in/round','pro_pop_in/deep'][i],m+OFF+.86,-15,''))
for c in CL: cues+=[('pro_click/soft',c+OFF,-10,''),('tap/soft',c+OFF+.01,-15,'')]
for j in range(3): cues.append(('ui_pop/soft',4.95+j*.1,-22,f'--seed {j+1}'))          # therapy cards
for j in range(5): cues.append(('ui_pop/step',9.2+j*.08,-24,f'--seed {j+1}'))           # answers
for j in range(6): cues.append(('ui_pop/soft',14.15+j*.08,-23,f'--seed {j+1}'))         # chips
for j in range(20): cues.append(('drip/tiny',18.55+j*.045,-25+(j*5%4),f'--seed {j%5+1}')) # therapists arrive
for j in range(4): cues.append(('ui_pop/step',23.05+j*.09,-23,f'--seed {j+1}'))         # channels
cues+=[('pro_riser/air_gate',21.35,-24,''),('notify/m2',22.65,-12,'--pitch A5'),('notify/m0',22.52,-12,'--pitch F5'),('notify/mid_tine',27.95,-17,''),('swish/soft',28.0,-22,''),('shimmer/m3',22.9,-25,''),('logo_sting/soft_bloom',31.6,-13,'')]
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
