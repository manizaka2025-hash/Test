"""Original 3 s comedy cue + foley, synthesised. python sound.py out.wav"""
import numpy as np,sys
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;N=SR*3;L=np.zeros((N+SR*2,2));r=np.random.default_rng(4);f=lambda m:440*2**((m-69)/12)
def put(x,t,g=1,p=0.):
    i=int(t*SR);a=(p+1)*np.pi/4;L[i:i+len(x),0]+=x*g*np.cos(a);L[i:i+len(x),1]+=x*g*np.sin(a)
def T(d): return np.arange(int(SR*d))/SR
def bp(x,lo,hi): return sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),x)
def pizz(m,d=.5): t=T(d);return sum(np.sin(2*np.pi*f(m)*k*t)*np.exp(-t*(7+5*k))/k**1.3 for k in range(1,7))*np.minimum(1,t*700)
def bell(m,d=1.2): t=T(d);return (np.sin(2*np.pi*f(m)*t)*np.exp(-t*4)+.25*np.sin(2*np.pi*f(m)*3.93*t)*np.exp(-t*9))*np.minimum(1,t*900)
# tiptoe pizzicato, a held breath, bloom on the kiss (1.5 s), tiptoe again
for t,m in((0,48),(.25,55),(.5,52),(.75,55),(1.,50),(1.2,53)): put(pizz(m),t,.20,-.15)
for t,m in((0,72),(.5,76),(1.,77)): put(pizz(m,.35),t,.10,.25)
for i,m in enumerate((72,76,79,84,88)): put(bell(m),1.54+i*.055,.085,.2)
for m in(48,60,64,67): put(pizz(m,.9),1.54,.12)
for t,m in((2.42,48),(2.62,55),(2.86,56)): put(pizz(m,.3),t,.20,-.15)
# finger taps on a puffed cheek
def pop(g=1): t=T(.09);return np.sin(2*np.pi*(210*t-500*t**2))*np.exp(-t*55)+.25*bp(r.normal(size=len(t)),900,3000)*np.exp(-t*140)
for t in(.16,.42,2.62,2.86): put(pop(),t,.42,.2)
# cloth on the lean, kiss smack on release, tiny air puff
def sw(d,lo,hi): n=int(SR*d);return bp(r.normal(size=n),lo,hi)*np.sin(np.pi*np.linspace(0,1,n))**2
put(sw(.55,300,2200),1.0,.07,-.2);put(sw(.4,300,1800),1.9,.05,-.2);put(sw(.22,700,3500),1.52,.06,.1)
t=T(.10);sm=bp(r.normal(size=len(t)),1500,6500)*(np.exp(-((t-.022)/.007)**2)+.55*np.exp(-((t-.055)/.006)**2))+.5*np.sin(2*np.pi*(700*t+5200*t**2))*np.exp(-((t-.03)/.014)**2);put(sm,1.85,.42,0)
# key jingle
for t0 in(1.08,1.17,1.95,2.03):
    t=T(.35);put(sum(np.sin(2*np.pi*q*t+q)*np.exp(-t*r.uniform(16,30)) for q in r.uniform(4200,9500,5)),t0,.010,-.3)
ir=r.normal(size=(int(SR*.6),2))*np.exp(-np.arange(int(SR*.6))/SR*9)[:,None];ir/=np.sqrt((ir**2).sum(0));W=np.stack([fftconvolve(L[:,i],ir[:,i])[:N] for i in(0,1)],1)
X=L[:N]+.16*W;X*=np.minimum(1,(N-np.arange(N))/(SR*.06))[:,None];X=X/np.abs(X).max()*.7;wavfile.write(sys.argv[1],SR,(X*32767).astype('i2'));print('peak',np.abs(X).max(),'rms',X.std())
