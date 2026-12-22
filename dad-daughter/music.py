"""Original 10 s score + soft foley, synthesised from scratch. python music.py out.wav"""
import numpy as np,sys
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;N=SR*10;L=np.zeros((N+SR*4,2));r=np.random.default_rng(5)
f=lambda m:440*2**((m-69)/12)
def put(x,t,g=1,p=0.):
    i=int(t*SR);n=min(len(x),len(L)-i);a=(p+1)*np.pi/4;L[i:i+n,0]+=x[:n]*g*np.cos(a);L[i:i+n,1]+=x[:n]*g*np.sin(a)
def pluck(m,d=1.6,b=.5):                                   # Karplus-Strong ukulele
    n=int(SR/f(m));e=r.uniform(-1,1,n);e=np.convolve(np.r_[e,e],np.ones(5)/5,'same')[:n];o=np.empty(int(SR*d));o[:n]=e
    for i in range(n,len(o),n):
        k=min(n,len(o)-i);pv=o[i-n:i];o[i:i+k]=(.996*((1-b)*pv+b*np.r_[o[i-n-1] if i>n else 0,pv[:-1]]))[:k]
    return o*np.minimum(1,np.arange(len(o))/60)
def bell(m,d=1.4): t=np.arange(int(SR*d))/SR;return sum(a*np.sin(2*np.pi*f(m)*k*t)*np.exp(-t*q) for k,a,q in((1,1,3.2),(3.93,.28,8),(9.2,.10,18)))*np.minimum(1,t*900)
def bass(m,d=.5): t=np.arange(int(SR*d))/SR;return (np.sin(2*np.pi*f(m)*t)+.25*np.sin(4*np.pi*f(m)*t))*np.exp(-t*4.5)*np.minimum(1,t*200)
def pad(ms,d): 
    t=np.arange(int(SR*d))/SR;e=np.minimum(1,t/.5)*np.minimum(1,(d-t)/.6);return sum(np.sin(2*np.pi*f(m)*t*(1+x)+.004*np.sin(30*t)) for m in ms for x in(-.0015,.0015))*e/len(ms)/2
B=60/120                                                   # 120 bpm: 20 beats, bar = 2 s
ch=[(60,64,67,72),(65,69,72,77),(57,60,64,69),(55,59,62,67),(60,64,67,72)];rt=[36,41,33,43,36]
for b in range(5):
    for s,(o,up,g) in enumerate([(0,0,1),(1,0,.7),(1.5,1,.55),(2.5,1,.6),(3,0,.8),(3.5,1,.5)]):
        if b==4 and o>0: break
        c=ch[b][::-1] if up else ch[b]
        for i,m in enumerate(c): put(pluck(m,2.4 if b==4 else 1.1),(b*4+o)*B+i*(.022 if b==4 else .009),.16*g*r.uniform(.9,1.05),-.25)
    for o in((0,) if b==4 else(0,2)): put(bass(rt[b]+12*(o==2)*0,.9),(b*4+o)*B,.28)
    put(pad([m-0 for m in ch[b][:3]],2.4),b*2,.05)
for t,m in [(0,76),(.5,79),(.75,81),(1,79),(1.5,72),(2,81),(2.25,84),(2.5,81),(3,77),(3.5,79),(4,76),(4.25,79),(4.5,84),(5,86),(5.375,91),(5.75,88),(6,86),(6.5,83),(7,79),(7.5,81),(8,79),(8.25,84),(8.5,88),(9,84)]: put(bell(m),t,.085,.3)
def swish(t,d,g,lo,hi):
    n=int(SR*d);x=r.normal(size=n);x=sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),x);put(x*np.sin(np.pi*np.linspace(0,1,n))**2,t,g)
swish(1.3,1.0,.10,300,1800);swish(5.0,.45,.13,500,2800);swish(5.45,.45,.07,300,1600)
t_=np.arange(int(SR*.18))/SR;put(np.sin(2*np.pi*(95*t_-120*t_**2))*np.exp(-t_*28),5.82,.30);swish(8.35,.5,.05,250,1200)
n=int(SR*1.3);ir=r.normal(size=(n,2))*np.exp(-np.arange(n)/SR*5)[:,None];ir/=np.sqrt((ir**2).sum(0))
W=np.stack([fftconvolve(L[:,i],ir[:,i])[:len(L)] for i in(0,1)],1);X=(L+.20*W)[:N];X*=np.minimum(1,(N-np.arange(N))/(SR*.5))[:,None];X=np.tanh(X/np.abs(X).max()*1.1)*.72
wavfile.write(sys.argv[1],SR,(X*32767).astype('i2'));print('peak',np.abs(X).max(),'rms',X.std())
