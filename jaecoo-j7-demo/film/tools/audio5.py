import numpy as np,soundfile as sf,librosa,subprocess,re,sys
from scipy.signal import butter,sosfilt
D='/tmp/claude-0/s/336577718465/scratchpad/';SR=48000
V={ # track, start (track seconds), length, ambience, level, cues (sound, film time, dB, peak offset, lowpass, pan)
1:('Inspired',54.5,44,'sea',-29,[('dooropen_2',25.8,-19,0,1800,0),('drill',29.7,-31,0,1100,0),('gust',15.0,-18,1.5,None,0),('gust',34.2,-14,1.5,None,0),('doorshut_3',33.2,-15,.03,4000,0),('gust',39.4,-15,1.5,None,0)]),
2:('Super_Power_Cool_Dude',0,44,'city',-31,[('gust',3.0,-14,1.5,None,0),('gust',7.6,-14,1.5,None,.2),('dooropen_1',12.3,-17,0,2500,0),('dooropen_2',12.9,-19,0,2500,.1),('gust',17.3,-13,1.5,None,0),('gust',21.4,-14,1.5,None,0),('dooropen_1',24.0,-20,0,2000,0),('doorshut_1',24.8,-14,.03,None,.3),('doorshut_2',25.2,-15,.06,None,.3),('doorshut_3',31.0,-13,.03,None,0),('deep',32.6,-12,1.6,None,0),('hit',31.3,-11,.213,None,0),('gust',38.6,-15,1.5,None,0),('doorshut_1',40.2,-14,.03,None,0),('hit',40.3,-13,.213,None,0)]),
3:('Impact_Lento',99.5,44,'wind',-32,[('drill',3.8,-32,0,1100,0),('dooropen_1',18.3,-18,0,2500,0),('dooropen_2',18.7,-19,0,2500,.2),('dooropen_1',19.1,-20,0,2500,-.1),('dooropen_2',19.5,-20,0,2500,.1),('doorshut_1',29.4,-15,.03,None,0),('doorshut_2',29.7,-15,.06,None,.2),('doorshut_3',30.0,-15,.03,None,-.1),('deep',31.8,-12,1.6,None,0),('hit',30.5,-12,.213,None,0),('gust',39.8,-15,1.5,None,0),('doorshut_1',41.8,-15,.03,None,0),('hit',41.9,-14,.213,None,0)]),
4:('Living_Voyage',116.593-37.9,45,'forest',-29,[('gust',5.5,-19,1.5,None,-.2),('gust',13.6,-18,1.5,None,.2),('dooropen_2',25.4,-18,0,1800,0),('drill',31.2,-31,0,1100,0),('gust',32.6,-15,1.5,None,0),('hit',37.9,-12,.213,None,0),('gust',38.3,-14,1.5,None,0),('doorshut_3',39.4,-15,.03,4000,0)]),
5:('Beauty_Flow',0,45,'wind',-35,[('deep',23.6,-12,1.6,None,0),('hit',21.9,-12,.213,None,0),('gust',35.8,-15,1.5,None,0),('doorshut_1',38.4,-14,.03,None,0),('hit',38.5,-13,.213,None,0)])}
def load(p):
    x,sr=sf.read(p);x=x if x.ndim==2 else np.stack([x,x],1)
    return x if sr==SR else librosa.resample(x.T,orig_sr=sr,target_sr=SR).T
def go(v):
    tr,st,T,amb,al,cues=V[v];N=int(T*SR);w=D+f'five/m{v}.wav';subprocess.run(['ffmpeg','-v','error','-y','-ss',str(st),'-t',str(T+1),'-i',D+f'mus/{tr}.mp3','-ar',str(SR),w],check=True)
    m=load(w)[:N];m=m/np.sqrt((m**2).mean())*10**(-20/20);t=np.arange(N)/SR
    a=load(D+f'sfx/{amb}.wav')[:N];a=np.pad(a,((0,N-len(a)),(0,0)));a=a/np.sqrt((a**2).mean())*10**(al/20);fx=np.zeros((N,2))
    for n,at,db,pk,lp,pan in cues:
        s=load(D+f'sfx/{n}.wav')
        if n=='drill':s=librosa.resample(s.T,orig_sr=SR,target_sr=int(SR*1.5)).T[:int(3*SR)];k=int(.35*SR);s=s.copy();s[:k]*=np.linspace(0,1,k)[:,None];s[-k:]*=np.linspace(1,0,k)[:,None]
        if lp:s=sosfilt(butter(2,lp,'low',fs=SR,output='sos'),s,axis=0)
        s=s/abs(s).max()*10**(db/20)*np.array([min(1,1-pan),min(1,1+pan)]);i=int((at-pk)*SR);s=s[:N-i];fx[i:i+len(s)]+=s
    f=lambda p:np.interp(t,[x[0] for x in p],[x[1] for x in p])[:,None]
    mix=(m*f([(0,0),(.4,1),(T-3.6,1),(T-.5,0),(T,0)])+(fx+a)*f([(0,0),(1,1),(T-2,1),(T-.05,0),(T,0)]))
    p=D+f'five/mix{v}.wav';sf.write(p,mix,SR,subtype='FLOAT');g=0;o=D+f'five/master{v}.wav'
    for _ in range(3):
        subprocess.run(['ffmpeg','-v','error','-y','-i',p,'-af',f'volume={g}dB,aresample=192000,alimiter=limit=0.80:attack=5:release=80:level=0,aresample=48000','-c:a','pcm_s24le',o],check=True)
        r=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',o,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr;I=float(re.findall(r'I:\s+(-?[\d.]+)',r)[-1]);g+=-14-I
    return f"v{v} I {I} peak {re.findall(r'Peak:\s+(-?[\d.]+)',r)[-1]} LRA {re.findall(r'LRA:\s+([\d.]+)',r)[-1]}"
if __name__=='__main__':
    for v in V:print(go(v),flush=True)
