import numpy as np,soundfile as sf,librosa
from scipy.signal import butter,sosfilt
D='/tmp/claude-0/s/336577718465/scratchpad/';SR=48000;DUR=85.0;N=int(DUR*SR)
m,_=sf.read(D+'mus/lv48.wav');mono=m.mean(1)
# find the drop near 116 s, and bar-aligned jumps by matching attacks and harmony
y=librosa.resample(mono,orig_sr=SR,target_sr=22050);env=librosa.onset.onset_strength(y=y,sr=22050,hop_length=128);fr=22050/128
rms=librosa.feature.rms(y=y,frame_length=1024,hop_length=128)[0]
a,b=int(112*fr),int(120*fr);drop=(a+np.argmax(env[a:b]*(rms[a+8:b+8])))/fr
ch=librosa.feature.chroma_cqt(y=y,sr=22050,hop_length=512);cf=22050/512
def jump(lo,hi,at,w=6):   # offset d so track(t+d) continues track(t) around film time `at`
    best=[]
    for d in np.arange(lo,hi,1/fr):
        i,j,n=int((at-w/2)*fr),int((at-w/2+d)*fr),int(w*fr);e1,e2=env[i:i+n],env[j:j+n]
        c1,c2=ch[:,int((at-w/2)*cf):int((at+w/2)*cf)].mean(1),ch[:,int((at+d)*cf):int((at+d+w/2)*cf)].mean(1)
        best.append((np.corrcoef(e1,e2)[0,1]+.5*np.corrcoef(c1,c2)[0,1],np.corrcoef(e1,e2)[0,1],d))
    return sorted(best)[::-1][0]
s1,c1,d1=jump(drop-67.2,drop-64.8,56.4)
s2,c2,d2=jump(200.2-81.6-0,200.2-78.6,79.0) if False else (0,0,0)
print('drop in track',round(drop,3),'jump',round(d1,3),'attack match',round(c1,2),'drop lands in film at',round(drop-d1,3))
# ending: choose a jump from the second passage into the track's own ending
def jump2(at,lo,hi,w=6):
    best=[]
    for e in np.arange(lo,hi,1/fr):
        i,j,n=int((at+d1-w/2)*fr),int((e-w/2)*fr),int(w*fr)
        k=np.corrcoef(env[i:i+n],env[j:j+n])[0,1];h=np.corrcoef(ch[:,int((at+d1-w/2)*cf):int((at+d1)*cf)].mean(1),ch[:,int(e*cf):int((e+3)*cf)].mean(1))[0,1];best.append((k+.5*h,k,e))
    return sorted(best)[::-1][0]
s3,c3,e3,AT=max(jump2(a,196.5,198.8)+(a,) for a in np.arange(78.6,79.9,.12));print('ending splice film',AT,'-> track',round(e3,3),'match',round(c3,2))
out=np.zeros((N,2))
def seg(t0,t1,off,x0,x1):
    i,j=int((t0-x0/2)*SR) if t0>0 else 0,min(N,int((t1+x1/2)*SR));s=m[i+int(off*SR):j+int(off*SR)].copy();j=i+len(s);g=np.ones(len(s))
    if t0>0:n=int(x0*SR);g[:n]=np.sin(np.linspace(0,np.pi/2,n))
    if t1<DUR:n=int(x1*SR);g[-n:]=np.cos(np.linspace(0,np.pi/2,n))
    out[i:j]+=s*g[:,None]
seg(0,56.4,0,0,.5);seg(56.4,AT,d1,.5,.12);seg(AT,DUR,e3-AT,.12,0)
def bq(x,f,t):return sosfilt(butter(2,f,t,fs=SR,output='sos'),x,axis=0)
env2=lambda pts:np.interp(np.arange(N)/SR,[p[0] for p in pts],[p[1] for p in pts])
fx=np.zeros((N,2))
def put(name,t,db,peak=None,lp=None,pan=0,rate=None,cut=None):
    s,sr=sf.read(D+f'sfx/{name}.wav');s=s if s.ndim==2 else np.stack([s,s],1)
    if sr!=SR:s=librosa.resample(s.T,orig_sr=sr,target_sr=SR).T
    if rate:s=librosa.resample(s.T,orig_sr=SR,target_sr=int(SR*rate)).T
    if cut:s=s[:int(cut*SR)];n=int(.35*SR);s[:n]*=np.linspace(0,1,n)[:,None];s[-n:]*=np.linspace(1,0,n)[:,None]
    if lp:s=bq(s,lp,'low')
    s=s/abs(s).max()*10**(db/20);s=s*np.array([min(1,1-pan),min(1,1+pan)]);i=int((t-(peak or 0))*SR);j=min(N,i+len(s));fx[i:j]+=s[:j-i]
w,_=sf.read(D+'sfx/wind.wav');w=w if w.ndim==2 else np.stack([w,w],1);w=w[:N];w=w/np.sqrt((w**2).mean())
inn=env2([(0,0),(37.4,0),(39,1),(55.4,1),(57,0),(85,0)])[:,None]
wind=(w*(1-inn)+bq(w,350,'low')*inn*.6)*10**(-33/20)*env2([(0,0),(1.2,1.5),(5,1),(81,1),(85,0)])[:,None]
# picture-timed effects (hinge starts, latches, fly-throughs, explode)
put('dooropen_1',14.3,-17,lp=2500);put('dooropen_2',16.3,-19,lp=2500,pan=.2)
put('doorshut_1',26.7,-14,.03,pan=.4);put('doorshut_2',27.7,-15,.06,pan=.3)
put('dooropen_2',23.7,-18,lp=1800);put('doorshut_3',33.7,-13,.03,lp=4000)
put('drill',31.7,-31,lp=1100,rate=1.5,cut=3.2)
put('gust',37.9,-13,1.5);put('gust',56.7,-14,1.5);put('dooropen_1',56.0,-20,lp=2000);put('doorshut_1',65.3,-12,.03)
put('deep',drop-d1+.9,-11,1.6);put('hit',drop-d1,-10,.213)
put('gust',76.6,-15,1.5);put('doorshut_3',78.3,-13,.03);put('hit',78.4,-13,.213)
mus=out*10**(-7/20)
fade=env2([(0,0),(.25,1),(83.2,1),(84.95,0),(85,0)])[:,None]
mix=(mus+fx+wind)*fade
sf.write(D+'mix.wav',mix,SR,subtype='FLOAT');sf.write(D+'fx.wav',(fx+wind)*fade,SR);sf.write(D+'mus_edit.wav',mus*fade,SR)
