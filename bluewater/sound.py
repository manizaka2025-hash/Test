"""Soundtrack, synthesized sample by sample (no recordings). Cue times match scene.py."""
import numpy as np, sys, soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;D=18;n=SR*D;t=np.arange(n)/SR;R=np.random.default_rng(8)
ss=lambda a,b,x:(lambda q:q*q*(3-2*q))(np.clip((x-a)/(b-a),0,1))
bp=lambda x,a,b,o=2:sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x)
lp=lambda x,a,o=2:sosfilt(butter(o,a,'low',fs=SR,output='sos'),x)
nz=lambda:R.normal(0,1,n);unit=lambda x:x/np.sqrt(np.mean(x**2)+1e-12)
def slow(f,lo,hi):x=lp(nz(),f);x=x/x.std();return lo+(hi-lo)*(.5+.5*np.tanh(x))
def pan(x,p):p=np.broadcast_to(p,x.shape);a=(p+1)*np.pi/4;return np.stack([x*np.cos(a),x*np.sin(a)],1)
def rev(x,T,cut,pre=.02):
    m=int(SR*T);e=np.exp(-6.9*np.arange(m)/m);h=np.stack([lp(R.normal(0,1,m),cut)*e for _ in(0,1)],1);h/=np.sqrt((h**2).sum(0));p=int(pre*SR)
    if x.ndim==1:x=np.stack([x,x],1)
    y=np.stack([fftconvolve(x[:,k],h[:,k])[:n] for k in(0,1)],1);return np.concatenate([np.zeros((p,2)),y])[:n]
mix=np.zeros((n,2));wet=np.zeros((n,2))
# water bed, decorrelated per side
for k in(0,1):
    mix[:,k]+=unit(lp(bp(nz(),28,160),140))*.050*slow(.4,.6,1.2)+unit(bp(nz(),180,620))*.013*slow(.7,.3,1.3)+unit(bp(nz(),700,2400))*.0035*slow(1.5,.1,1.6)
# school: thousands of tiny flicks
g=.9*(1-.75*ss(3.6,8,t))+.55*np.exp(-((t-6.7)/.9)**2)+.45*np.exp(-((t-11.6)/1.0)**2)
for k in(0,1):
    im=(R.random(n)<900/SR)*R.exponential(1,n)*R.choice([-1,1],n);mix[:,k]+=unit(bp(im,1400,5200))*.011*g*slow(5,.4,1.5)
# predators
for tc,p0,p1,a in((5.95,-.9,.9,1),(6.6,.8,-.8,.8),(7.2,.9,-.7,.9),(8.1,-.8,.8,.75)):
    u=t-tc;e=np.exp(-(np.where(u<0,u/.34,u/.42))**2);y=np.zeros(n)
    for f,w in((90,1.),(240,.6),(620,.28),(1300,.09)):y+=unit(bp(nz(),f*.7,f*1.4))*w*np.exp(-(np.where(u<0,u/(.34*(200/f)**.25),u/(.42*(200/f)**.25)))**2)
    s=pan(y*.105*a,p0+(p1-p0)*ss(-.5,.5,u));mix+=s;wet+=s*.35
    th=np.sin(2*np.pi*np.cumsum(38+34*np.exp(-np.clip(u,0,9)*9))/SR)*np.exp(-np.clip(u,0,9)*6)*(u>0)*ss(0,.008,u);mix+=pan(th*.16*a,0)
# whale song: glottal-ish harmonics through moving throat resonances
def call(t0,pts,amp,p):
    T=pts[-1][0];x=np.clip((t-t0)/T,0,1);on=(t>=t0)&(t<=t0+T)
    f=np.interp(x*T,[q[0] for q in pts],[q[1] for q in pts]);f=lp(np.r_[np.full(4000,f[0]),f],9)[4000:]*(1+.006*np.sin(2*np.pi*5.1*t)+.004*lp(nz(),12)/.02*.0)
    ph=2*np.pi*np.cumsum(f)/SR;y=np.zeros(n);r1=np.interp(x,[0,.45,1],[260,560,330]);r2=r1*2.7
    for h in range(1,15):
        fh=f*h;y+=np.sin(ph*h+h*.7)*h**-1.15*(.12+np.exp(-((fh-r1)/170)**2)+.4*np.exp(-((fh-r2)/330)**2))
    rough=1+.22*np.sin(2*np.pi*23*t)*np.exp(-((x-.12)/.12)**2);e=ss(0,.14,x)*(1-ss(.62,1,x))
    y=y*e*rough*on+unit(bp(nz(),200,900))*.03*e*on
    s=pan(y*amp,p);return s
W=call(8.2,[(0,98),(.7,128),(1.9,116),(2.7,84)],.10,-.25)*.75+call(11.9,[(0,150),(.5,232),(1.3,310),(2.0,286),(3.1,176)],.15,.1)+call(15.0,[(0,240),(.6,420),(1.1,455),(2.2,300)],.075,.3)
mix+=W*.55;wet+=W*1.15
# mass of the animal going by
e=np.exp(-((t-12.9)/1.7)**2);mix+=pan(np.sin(2*np.pi*np.cumsum(41-5*ss(11,15,t))/SR)*e*.17+unit(bp(nz(),45,180))*e*.085,.1)
# pad: D  A  E  F#  slow bloom
pad=np.zeros((n,2));bl=.22+.35*ss(3,9,t)+.65*ss(9.5,13.5,t)
for f,a,p,st in((73.42,1,0,0),(110,.7,-.3,0),(146.83,.6,.3,0),(164.81,.38,-.6,3),(220,.34,.5,6),(293.66,.22,-.4,9),(369.99,.22,.6,10.5),(440,.13,-.7,11.5)):
    y=sum(np.sin(2*np.pi*f*h*(1+d)*t+R.uniform(0,6.28))*h**-1.9 for h in range(1,6) for d in(-.0022,0,.0019))
    pad+=pan(y*a*ss(st,st+2.8,t)*(1+.12*np.sin(2*np.pi*t*R.uniform(.09,.2)+R.uniform(0,6))),p)
pad=pad/np.abs(pad).max()*.13*bl[:,None];mix+=pad*.6;wet+=pad*.7
# bubbles
for tc in np.r_[R.uniform(.3,5,16),R.uniform(12.2,16.5,46)]:
    m=int(SR*R.uniform(.03,.09));i=int(tc*SR);u=np.arange(m)/SR;f0=R.uniform(380,1500);y=np.sin(2*np.pi*(f0*u+f0*2.2*u*u))*np.exp(-u*R.uniform(45,80))*ss(0,.002,u)*R.uniform(.004,.018);s=pan(y,R.uniform(-.8,.8));mix[i:i+m]+=s[:n-i];wet[i:i+m]+=s[:n-i]*.8
mix+=rev(wet,4.2,2600)*.62
mix*=(ss(0,.5,t)*(1-ss(16.7,17.95,t)))[:,None]
mix=sosfilt(butter(2,24,'high',fs=SR,output='sos'),mix,axis=0);mix/=np.abs(mix).max();mix=np.tanh(mix*1.5);mix=mix/np.abs(mix).max()*.80
sf.write(sys.argv[1],mix,SR,subtype='PCM_24')
