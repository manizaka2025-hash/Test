import numpy as np,soundfile as sf,librosa,subprocess,re
from scipy.signal import butter,sosfilt
D='/tmp/claude-0/s/336577718465/scratchpad/';A=D+'arc/';SR=48000;N=10*SR;t=np.arange(N)/SR;rng=np.random.default_rng(4)
def ld(p):
    x,s=sf.read(p);x=x if x.ndim==2 else np.stack([x,x],1);return x if s==SR else librosa.resample(x.T,orig_sr=s,target_sr=SR).T
bq=lambda x,a,b:sosfilt(butter(2,(a,b) if a else b,'band' if a else 'low',fs=SR,output='sos'),x,axis=0)
db=lambda d:10**(d/20)
def norm(x):return x/np.sqrt((x**2).mean())
def loop(x,n,xf=2400):   # crossfaded loop
    o=np.zeros((n,2));i=0;w=np.linspace(0,1,xf)[:,None]**.5
    while i<n:
        s=x.copy();s[:xf]*=w;s[-xf:]*=w[::-1];k=min(len(s),n-i);o[i:i+k]+=s[:k];i+=len(s)-xf
    return o
def rate(x,f):  # play x at speed curve f
    p=np.cumsum(f)%(len(x)-2);i=p.astype(int);u=(p-i)[:,None];return x[i]*(1-u)+x[i+1]*u
E_=[ld(A+'snd/eng_%d.wav'%i) for i in(1,2,3)];idle=E_[0][int(1.9*SR):int(3.3*SR)]
CUT={'A':(4,158/24),'B':(100/24,166/24)}
def engine(speed,rough=1):
    """a hard-revving engine: the idle recording played fast, plus its firing tones and intake roar"""
    b=loop(idle,3*SR);b=rate(np.concatenate([b,b]),2.6*speed);hz=62*speed;ph=np.cumsum(hz)/SR*2*np.pi;am=1+.25*np.sin(ph/2)
    ton=sum(a*np.sin(ph*h+q) for h,a,q in((1,1,.2),(1.5,.35,1),(2,.75,2),(3,.42,.4),(4,.30,1.7),(6,.16,.9),(8,.09,2.2)))*am;ton=np.tanh(ton*1.4);n=rng.standard_normal((N,2));n=bq(n,180,1900)*(.6+.4*np.sin(ph)[:,None])
    return norm(b)*.55+norm(ton)[:,None]*.55+norm(n)*.40*rough
def go(R):
    c1,c2=CUT[R];sh=np.searchsorted([c1,c2],t,side='right');sm=lambda v,k=.012:np.convolve(v,np.ones(int(k*SR))/int(k*SR),'same')
    saw=lambda t0,d,a,b:np.clip((t-t0)/d,0,1)**.75*(b-a)+a     # revs climb, drop at each gear change
    g=[(0,1.55,1.0,1.42),(1.55,2.4,1.08,1.50),(c1,1.5,1.12,1.52),(c1+1.5,1.4,1.16,1.52),(c2,1.7,1.14,1.55),(c2+1.7,2.,1.2,1.6)];sp=np.ones(N);
    for a,d,lo,hi in g:sp=np.where(t>=a,saw(a,d,lo,hi),sp)
    sp=sm(sp,.05);load=sm(np.where(np.min([np.abs(t-a-.03) for a,*_ in g],0)<.06,.45,1.),.05)
    if R=='A':lv=[-9,-5,-13];lp=[3200,6500,1700];sn=[-8,-4,-13]
    else:lv=[-11,-5,-14];lp=[2600,6000,1500];sn=[-10,-3,-13]
    eng=engine(sp)*load[:,None];hiss=rng.standard_normal((N,2));spray=norm(bq(hiss,700,7500))*(.55+.45*sm(np.abs(rng.standard_normal(N)),.018)/.8)[:,None];low=norm(bq(rng.standard_normal((N,2)),35,130))
    crunch=np.zeros((N,2));sn_=[ld(A+'snd/snow_%d.wav'%i) for i in range(1,7)]
    for x in np.arange(0,9.9,.052):
        s=sn_[rng.integers(6)];f=rng.uniform(1.2,1.9);s=librosa.resample(s.T,orig_sr=SR,target_sr=int(SR/f)).T;i=int((x+rng.uniform(0,.03))*SR);p=rng.uniform(-.5,.5);s=s[:N-i]*np.array([1-max(p,0),1+min(p,0)])*rng.uniform(.4,1);crunch[i:i+len(s)]+=s
    crunch=norm(crunch);out=np.zeros((N,2))
    for k in range(3):
        m=sm((sh==k).astype(float),.02)[:,None];out+=m*(bq(eng,0,lp[k])*db(lv[k]-12)+(spray*.75+bq(crunch,250,9000)*.6)*db(sn[k]-13)+low*db(lv[k]-13))
    if R=='B':    # it comes at the lens: grows and brightens until the cut
        ap=np.where(t<c1,db(-17+17*(np.clip(t/c1,0,1)**1.7)),1);out*=sm(ap,.01)[:,None]
    w=ld(A+'snd/wind.wav')[:N];w=np.pad(w,((0,N-len(w)),(0,0)));out+=norm(w)*db(-25)
    def add(p,at,d,pk,lp_=None,pan=0,sp_=1):
        nonlocal out
        s=ld(p)
        if sp_!=1:s=librosa.resample(s.T,orig_sr=SR,target_sr=int(SR/sp_)).T
        if lp_:s=bq(s,0,lp_)
        s=s/np.abs(s).max()*db(d)*np.array([min(1,1-pan),min(1,1+pan)]);i=int((at-pk/sp_)*SR)
        if i<0:s=s[-i:];i=0
        s=s[:N-i];out[i:i+len(s)]+=s
    add(D+'sfx/gust.wav',c1,-9,1.5);add(D+'sfx/gust.wav',c2,-10,1.5,None,.2,1.15);add(D+'sfx/hit.wav',c1,-7,.213);add(D+'sfx/hit.wav',c2,-10,.213)
    if R=='B':add(A+'snd/pass_2.wav',c1-.02,-6,2.08,None,0,1.7)
    else:add(A+'snd/pass_1.wav',c1+1.2,-10,2.91,None,.3,1.8)
    mu=A+'m%s.wav'%R;tr,st={'A':('Impact_Lento',MS['A']),'B':('Impact_Lento',MS['B'])}[R];subprocess.run(['ffmpeg','-v','error','-y','-ss',str(st),'-t','11','-i',D+'mus/%s.mp3'%tr,'-ar','48000',mu],check=True);m=ld(mu)[:N];out+=norm(m)*db(-20)
    out*=np.interp(t,[0,.05,9.35,9.98,10],[0,1,1,0,0])[:,None];return master(out,R)
def master(x,R):
    p=A+'mx%s.wav'%R;sf.write(p,x,SR,subtype='FLOAT');g=0;o=A+'ms%s.wav'%R
    for _ in range(4):
        subprocess.run(['ffmpeg','-v','error','-y','-i',p,'-af',f'volume={g}dB,aresample=192000,alimiter=limit=0.80:attack=4:release=60:level=0,aresample=48000','-c:a','pcm_s24le',o],check=True);r=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',o,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr;I=float(re.findall(r'I:\s+(-?[\d.]+)',r)[-1]);g+=-14-I
    return R,I,re.findall(r'Peak:\s+(-?[\d.]+)',r)[-1]
MS={'A':100,'B':100}
if __name__=='__main__':
    # find the strongest entrances in the track, to land them on the first cut
    y,_=librosa.load(D+'mus/Impact_Lento.mp3',sr=22050);r=librosa.feature.rms(y=y,hop_length=1102)[0];r=20*np.log10(r+1e-5);j=np.array([r[i:i+30].mean()-r[max(0,i-30):i].mean() for i in range(len(r))]);c=[]
    for i in np.argsort(-j):
        if all(abs(i-q)>100 for q in c) and 100<i<len(r)-150:c.append(i)
        if len(c)>5:break
    print([(round(i*.05,2),round(j[i],1),round(r[i:i+60].mean(),1)) for i in c]);c=sorted(c,key=lambda i:-r[i:i+60].mean())
    MS['A']=c[0]*.05-CUT['A'][0];MS['B']=c[1]*.05-CUT['B'][0];print(MS);print(go('A'));print(go('B'))
