import sys,re,subprocess,numpy as np,soundfile as sf,librosa
from types import SimpleNamespace as _S
z_=np.load('/tmp/claude-0/s/336577718465/scratchpad/des/curves.npz');Q=_S(_s=z_['s'],_r=z_['r'],_g=z_['g'],_K=z_['K'],wh=z_['wh'],SLOW=float(z_['SLOW']))
from scipy.signal import butter,sosfilt
D='/tmp/claude-0/s/336577718465/scratchpad/';A=D+'arc/';O=D+'des/';SR=48000;N=20*SR;t=np.arange(N)/SR;rng=np.random.default_rng(8);db=lambda d:10**(d/20)
def ld(p):
    x,s=sf.read(p);x=x if x.ndim==2 else np.stack([x,x],1);return x if s==SR else librosa.resample(x.T,orig_sr=s,target_sr=SR).T
bq=lambda x,a,b:sosfilt(butter(2,(a,b) if a else b,'band' if a else 'low',fs=SR,output='sos'),x,axis=0)
norm=lambda x:x/np.sqrt((x**2).mean());sm=lambda v,k:np.convolve(np.pad(v,int(k*SR)//2,'edge'),np.ones(int(k*SR)+1)/(int(k*SR)+1),'same')[int(k*SR)//2:][:N]
r=np.interp(t,Q._s,Q._r);fast=np.clip((np.log(r)-np.log(Q.SLOW))/-np.log(Q.SLOW),0,1);slow=1-fast         # 1 at speed, 0 when time stops
K=[np.interp(t,Q._g,k) for k in Q._K];ang=np.radians(K[0]);dist=K[1];near=np.clip(6.5/dist,.15,1.15);pan=np.sin(ang-np.pi)*.0
pit=r**.42                                                       # pitch falls with time, but stays audible
def vlp(x,lo,hi):return bq(x,0,lo)*slow[:,None]+bq(x,0,hi)*fast[:,None]
def loop(x,n,xf=2400):
    o=np.zeros((n,2));i=0;w=np.linspace(0,1,xf)[:,None]**.5
    while i<n:s=x.copy();s[:xf]*=w;s[-xf:]*=w[::-1];k=min(len(s),n-i);o[i:i+k]+=s[:k];i+=len(s)-xf
    return o
def rate(x,f):p=np.cumsum(f)%(len(x)-2);i=p.astype(int);u=(p-i)[:,None];return x[i]*(1-u)+x[i+1]*u
idle=ld(A+'snd/eng_1.wav')[int(1.9*SR):int(3.3*SR)]
# flat out: revs hang near the limiter, lift and bite again
rev=1.72+.10*np.sin(t*1.1)+.05*np.sin(t*2.7+1)
for a,d in((2.05,.18),(5.2,.15),(14.35,.2),(17.3,.18)):rev-=.34*np.exp(-np.clip(t-a,0,9)/.55)*(t>a)
rev=sm(rev,.03)*pit;ph=2*np.pi*np.cumsum(62*rev)/SR
b=rate(loop(idle,4*SR),2.6*rev);ton=sum(a*np.sin(ph*h+q) for h,a,q in((1,1,.2),(1.5,.35,1),(2,.8,2),(3,.5,.4),(4,.36,1.7),(6,.2,.9),(8,.12,2.2)))*(1+.25*np.sin(ph/2));ton=np.tanh(ton*1.5)
nz=bq(rng.standard_normal((N,2)),180,2200)*(.6+.4*np.sin(ph)[:,None]);eng=norm(b)*.55+norm(ton)[:,None]*.55+norm(nz)*.4
eng=vlp(eng,420,5600)*((.30*slow+fast)*near**.8)[:,None]
# the chase drone: four motors, whining harder when it turns or catches up
rel=np.stack([K[1]*np.cos(ang),K[1]*np.sin(ang),K[2]],1);acc=np.linalg.norm(np.gradient(np.gradient(rel,axis=0),axis=0),axis=1)*SR*SR;acc=sm(np.minimum(acc,60),.15)
q=0
for i in range(4):
    f=(205+i*5.3+acc*1.5+9*np.sin(t*(2.1+i*.7)+i))*r**.35;p_=2*np.pi*np.cumsum(f)/SR;v=sum(np.sin(p_*h+i*h)*w for h,w in((1,.5),(2,.55),(3,.7),(4,.35),(6,.3),(9,.16)));k=.3 if i%2 else -.3;q=q+np.stack([v*(1-k),v*(1+k)],1)
drone=vlp(norm(q)+norm(bq(rng.standard_normal((N,2)),900,5000))*.35,500,7000)*(.18*slow+fast)[:,None]
wn=rng.standard_normal((N,2));flut=(.7+.3*sm(np.abs(rng.standard_normal(N)),.02)/.8)[:,None];wind=norm(bq(wn,90,1500))*flut*fast[:,None]**1.3
spray=norm(bq(rng.standard_normal((N,2)),900,8000))*(.5+.5*sm(np.abs(rng.standard_normal(N)),.014)/.8)[:,None]*(fast*near)[:,None]
# slow motion: sub, the tyres turning over, single grains ticking past
wh=np.interp(t*48,np.arange(961),Q.wh);sub=np.sin(2*np.pi*38*t)*(.75+.25*np.sin(wh*5))+.5*np.sin(2*np.pi*57*t+1);thr=norm(bq(rng.standard_normal((N,2)),60,340))*(.5+.5*np.sin(wh*5)[:,None])**2
gr=np.zeros((N,2))
for x in np.sort(rng.uniform(7.7,13.1,260)):
    i=int(x*SR);n=int(rng.uniform(.004,.03)*SR);s=np.sin(2*np.pi*rng.uniform(1800,7000)*np.arange(n)/SR)*np.exp(-np.arange(n)/n*6)*rng.random()**2;s+=rng.standard_normal(n)*np.exp(-np.arange(n)/n*9)*.4*rng.random()**2;p=rng.uniform(0,1);m=min(n,N-i);gr[i:i+m]+=np.outer(s,[p**.5,(1-p)**.5])[:m]
sl=sm(slow,.1)[:,None];out=eng*db(-15)+drone*db(-25)+wind*db(-20)+spray*db(-21)+sl*(np.outer(sub,[1,1])*db(-23)+thr*db(-28)+gr*db(-16))
def add(p,at,d,pk,lp=None,sp=1,rev_=False):
    s=ld(p)
    if sp!=1:s=librosa.resample(s.T,orig_sr=SR,target_sr=int(SR/sp)).T
    if rev_:s=s[::-1]
    if lp:s=bq(s,0,lp)
    s=s/np.abs(s).max()*db(d);i=int((at-(pk/sp if pk is not None else np.abs(s).max(1).argmax()/SR))*SR)
    if i<0:s=s[-i:];i=0
    s=s[:N-i];out[i:i+len(s)]+=s
add(D+'sfx/gust.wav',7.35,-8,None,None,1.2);add(D+'sfx/hit.wav',7.62,-4,None,2500,.55);add(D+'sfx/deep.wav',7.7,-9,None,900,.7)
add(D+'sfx/gust.wav',13.25,-7,None,None,.75,True);add(D+'sfx/hit.wav',13.38,-4,None,None,.8);add(A+'snd/pass_1.wav',14.0,-5,None,None,1.9);add(D+'sfx/gust.wav',13.9,-8,None,None,1.25)
# music: its biggest entrance lands as time stops; it ducks under the roar either side
mp=D+'mus/Impact_Lento.mp3';y,_=librosa.load(mp,sr=22050);e=20*np.log10(librosa.feature.rms(y=y,hop_length=1102)[0]+1e-5);j=np.array([e[i:i+30].mean()-e[max(0,i-30):i].mean() for i in range(len(e))]);c=[]
for i in np.argsort(-j):
    if all(abs(i-k)>100 for k in c) and 200<i<len(e)-280:c.append(i)
    if len(c)>5:break
i=max(c,key=lambda i:e[i:i+100].mean()+.3*j[i]);st=i*.05-7.6;print('music from',round(st,2),'entrance',round(i*.05,2))
subprocess.run(['ffmpeg','-v','error','-y','-ss',str(st),'-t','21','-i',mp,'-ar','48000',O+'mu.wav'],check=True);m=ld(O+'mu.wav')[:N];out+=norm(m)*(db(-23)*fast+db(-22)*slow)[:,None]
out*=np.interp(t,[0,.06,18.9,19.97,20],[0,1,1,0,0])[:,None]
p=O+'mix.wav';sf.write(p,out,SR,subtype='FLOAT');g=0
for _ in range(4):
    subprocess.run(['ffmpeg','-v','error','-y','-i',p,'-af',f'volume={g}dB,aresample=192000,alimiter=limit=0.80:attack=4:release=60:level=0,aresample=48000','-c:a','pcm_s24le',O+'master.wav'],check=True);z=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',O+'master.wav','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr;I=float(re.findall(r'I:\s+(-?[\d.]+)',z)[-1]);g+=-14-I
print(I,re.findall(r'Peak:\s+(-?[\d.]+)',z)[-1]);x=ld(O+'master.wav');print('per s dB',[round(float(20*np.log10(np.sqrt((x[i*SR:(i+1)*SR]**2).mean())+1e-9)),1) for i in range(20)])
