import numpy as np, subprocess, sys
SR=48000; N=SR*10; t=np.arange(N)/SR; R=np.random.default_rng(4)
def load(f):
    d=subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout
    return np.frombuffer(d,'<f4').reshape(-1,2).astype(float)
def eq(x,pts):
    f=np.fft.rfftfreq(len(x),1/SR); g=10**(np.interp(np.log2(f+1),[np.log2(p[0]+1) for p in pts],[p[1] for p in pts])/20)
    return np.fft.irfft(np.fft.rfft(x)*g,len(x))
def smooth(x,s): k=np.hanning(int(s*SR)|1); return np.convolve(np.pad(x,len(k)//2,mode='edge'),k/k.sum(),'valid')
# (start, end, rpm0, rpm1, near gain dB, brightness 0..1, closest-pass time or None, pass distance)
SH={'storm':[(0,1.7,4300,5600,-3,.6,1.57,2.6,42),(1.7,3.0,5000,6300,1,1,None,0,0),(3.0,4.7,4300,6200,-2,.7,None,0,0),(4.7,6.1,5200,6000,-7,.35,None,0,0),(6.1,7.6,4700,6400,1,.95,None,0,0),(7.6,10,4500,6500,-3,.6,None,0,0)],
    'light':[(0,1.7,4400,5700,-8,.35,None,0,0),(1.7,3.0,4900,6300,1,1,None,0,0),(3.0,5.0,4500,5900,-3,.65,4.5,4.4,40),(5.0,6.4,5400,5900,0,.85,None,0,0),(6.4,7.7,4700,6400,0,.8,None,0,0),(7.7,10,4600,6500,-3,.55,None,0,0)]}
def engine(reel):
    rpm=np.zeros(N); g=np.zeros(N); br=np.zeros(N); dop=np.ones(N)
    for a,b,r0,r1,db,bb,tp,d,v in SH[reel]:
        i=slice(int(a*SR),int(b*SR)); u=np.linspace(0,1,i.stop-i.start); rpm[i]=r0+(r1-r0)*u**.8; q=10**(db/20)*np.ones(len(u))
        if tp:
            x=(t[i]-tp)*v; D=np.hypot(x,d); dop[i]=1/(1+(v*x/D)/343); q*=np.clip(6/D,.07,1.5)
        g[i]=q; br[i]=bb
    if reel=='light': # wheels off the ground: revs flare, then drop on landing
        air=(t>3.8)&(t<LAND); rpm[air]*=1+.16*np.clip((t[air]-3.8)/.25,0,1)
    rpm=smooth(rpm,.03)*dop; g=smooth(g,.02); br=smooth(br,.02); rpm*=1+.006*smooth(R.normal(size=N),.03)*8
    ph=np.cumsum(rpm/60)/SR # crank revolutions
    x=np.zeros(N); amp={.5:.35,1:.5,1.5:.55,2:.75,2.5:.4,3:.45,4:1.3,5:.3,6:.55,8:.8,10:.25,12:.5,16:.32,20:.2,24:.13,32:.07}
    for o,a in amp.items(): x+=a*np.sin(2*np.pi*o*ph+R.uniform(0,6.28)+.25*np.sin(2*np.pi*.5*ph))
    fire=np.abs(np.sin(np.pi*4*ph))**.5; pul=np.exp(-((4*ph)%1)*5)*(1+.25*np.sin(np.pi*ph)+.18*np.sin(2*np.pi*1.5*ph))
    nz=eq(R.normal(size=N),[(60,-30),(200,-6),(900,0),(3000,-5),(9000,-20)])
    y=np.tanh((x*.75+pul*2.2-.8+nz*pul*.9)*1.5)
    low=eq(y,[(25,-30),(55,2),(120,5),(260,2),(480,3),(900,-6),(2000,-15),(6000,-34)]); hi=eq(y,[(100,-24),(500,-2),(1100,3),(2600,0),(5000,-8),(12000,-26)])
    whine=np.sin(2*np.pi*11.3*ph)+.4*np.sin(2*np.pi*22.6*ph) # belt-driven charger
    return g*(low+br*hi*.8+whine*.035*br)
def snow(reel):
    n1=eq(R.normal(size=N),[(80,-14),(250,0),(900,-3),(3000,-4),(8000,-7),(16000,-20)]); g=np.zeros(N)
    for a,b,_,_,db,bb,tp,d,v in SH[reel]:
        i=slice(int(a*SR),int(b*SR)); q=10**(db/20)*(.5+.6*bb)*np.ones(i.stop-i.start)
        if tp: q*=np.clip(5/np.hypot((t[i]-tp)*v,d),.05,1.4)
        g[i]=q
    if reel=='light': g[(t>3.8)&(t<LAND)]*=.05
    cr=1+.7*smooth(R.normal(size=N),.012)*20*.3
    return smooth(g,.015)*n1*np.clip(cr,.2,2)
def put(m,s,at,db,peak=0,pan=0):
    i=int((at-peak)*SR); a=max(0,-i); s=s[a:]; i=max(i,0); n=min(len(s),N-i)
    if n>0: m[i:i+n]+=s[:n]*10**(db/20)*np.array([1-max(0,pan),1+min(0,pan)])
def rms(x): return x/np.sqrt((x**2).mean()+1e-12)
LAND=float(sys.argv[1])
for reel in SH:
    m=np.zeros((N,2)); e=rms(engine(reel)); s=rms(snow(reel)); w=int(.011*SR)
    room=np.zeros(N)
    for d,g in ((.031,.3),(.047,.22),(.083,.15)): k=int(d*SR); room[k:]+=e[:-k]*g
    m[:,0]+=.125*(e+.5*np.roll(room,w))+.05*s; m[:,1]+=.125*(e+.5*room)+.05*np.roll(s,w)
    bed=load('gale.wav' if reel=='storm' else 'wind.wav')[:N]; m+=bed*(1.1 if reel=='storm' else .7)
    cuts=[a[0] for a in SH[reel]][1:]
    for k,c in enumerate(cuts): put(m,load(f'gust_{k%3+1}.wav'),c,-13 if k%2 else -11,[.54,.50,.64][k%3])
    if reel=='storm':
        put(m,load('pass_1.wav'),1.57,-3,.66); put(m,load('boom.wav'),1.7,-8,.36); put(m,load('boom.wav'),7.6,-10,.36); put(m,load('rise.wav'),7.6,-17,2.46)
    else:
        put(m,load('pass_2.wav'),4.5,-3,.73); put(m,load('rise.wav'),3.8,-16,2.46); put(m,load('land.wav'),LAND,0,.02); put(m,load('boom.wav'),LAND,-7,.36); put(m,load('boom.wav'),7.7,-10,.36)
    f=np.clip(t/.12,0,1)*np.clip((10-t)/.55,0,1)**1.3; m*=f[:,None]; m=np.tanh(m*1.25)/1.25
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000','-t','10',f'{reel}.wav'],input=m.astype('<f4').tobytes(),check=True)
