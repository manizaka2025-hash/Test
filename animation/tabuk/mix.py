"""Mix: per-line automation keeps every bed >= TARGET dB under the voice; exports matching stems (their sum = the mix before limiting)."""
import sys,numpy as np,soundfile as sf
from timeline import *
OUT=sys.argv[1]; SR=48000; T=int(TOTAL*SR); vo,fx,mu=[np.load(f"{OUT}/raw_{k}.npy")[:T].astype(np.float32) for k in("vo","fx","mu")]
soft=lambda x,c:np.tanh(x/c)*c
rms=lambda x:np.sqrt((x**2).mean()+1e-12)
for n,x in(("vo",vo),("fx",fx),("mu",mu)): i=int(np.abs(x).max(1).argmax()); print(n,"peak %.1f at %.2fs  rms %.4f"%(np.abs(x).max(),i/SR,rms(x)))
mu*=.046/rms(mu); act=np.percentile(np.abs(fx[::7]),99.9); fx=soft(fx*(.30/act),.45); vo=soft(vo,.7)
TARGET=10.; HOP=480; g=np.ones(T//HOP+2)
for id in T0:
    a,b=int(T0[id]*SR),int(T1[id]*SR); need=20*np.log10(rms(vo[a:b])/rms(fx[a:b]+mu[a:b])); q=10**(min(-1.5,need-TARGET)/20); i,j=a//HOP,b//HOP+1; g[i:j]=np.minimum(g[i:j],max(q,.12))
# hold through short gaps, then smooth: 0.35 s look-ahead, 0.7 s release
h=g.copy()
for k in range(1,40): h[:-k]=np.minimum(h[:-k],g[k:]+max(0,k-14)*.04)
e=h.copy()
for i in range(1,len(e)): e[i]=min(e[i],e[i-1]+.012) if h[i]>e[i-1] else h[i]
k=np.hanning(31); k/=k.sum(); e=np.convolve(np.pad(e,15,mode="edge"),k,"valid"); d=np.interp(np.arange(T)/HOP,np.arange(len(e)),e).astype(np.float32)[:,None]
fo=np.ones(T,np.float32); n=int(2.2*SR); fo[-n:]=np.cos(np.linspace(0,np.pi/2,n)); fi=int(.4*SR); fo[:fi]=np.linspace(0,1,fi); fo=fo[:,None]
st=dict(dialogue=vo*fo,sfx=fx*d*fo,score=mu*d*fo); mix=sum(st.values()); G=1.45
print("mix peak %.2f"%(np.abs(mix).max()*G))
for k_,x in st.items(): sf.write(f"{OUT}/{k_}.wav",np.clip(x*G,-1,1),SR,subtype="PCM_16")
sf.write(f"{OUT}/mix_raw.wav",mix*G,SR,subtype="FLOAT")
