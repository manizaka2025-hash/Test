"""SFX kit for the v2 reels: 76 beats (40.5 s), separate MUSIC and SFX buses, music ducks under the effects.
All synthesised. Every effect is placed from the same beat list the picture uses."""
import json, wave, numpy as np
import audio as a
END=getattr(a,'KIT_END',76); GAP=getattr(a,'KIT_GAP',(51.75,52)); a.N=int(END*a.B*a.SR); from audio import *
r=np.random.default_rng(21); N=a.N
TXT=['CLEAN','CUTS','MAKE A','VIDEO','TIDY.','A','STORY','ARC','MAKES','PEOPLE','STAY.',"I'M A",'CONTENT|STRATEGIST','AND','VIDEO|EDITOR','WHO SHAPES|FOOTAGE','AROUND|NARRATIVE|ARCS','AND VIEWER|PSYCHOLOGY:','HOW TO','WHEN|TO BUILD','TENSION','','AND WHERE|TO PAY|IT OFF.',"WOULD|YOU LIKE A|FEW IDEAS","ON HOW I'D|APPROACH|ONE OF YOUR|VIDEOS?",'DM NOW']
LEN=[1,1,1,1,4,1,2,2,1,1,5,1,3,1,3,4,4,4,4,3,1,4,6,4,6,8]; ST=np.r_[0,np.cumsum(LEN)][:-1]
C=dict(cut=1,tidy=4,arc=11,stay=15,open=40,build=44,tens=47,mont=48,pay=52,q1=58,q2=62,dm=68)
mu,fx=a.Mix(),a.Mix()
T=lambda d:np.arange(int(d*SR))/SR
def bp(x,lo,hi): return filt(x,[lo,hi],'band')
def fade(x,i=.003,o=.01): n=len(x);e=np.minimum(1,np.minimum(np.arange(n)/(i*SR+1),(n-np.arange(n))/(o*SR+1))); return x*e
def wide(x,b,g=1,send=.2,d=.011):                                   # decorrelated stereo: opposite sides a few ms apart
    fx.add(x,b,g*.75,-.85,send); fx.add(np.r_[np.zeros(int(d*SR)),x],b,g*.75,.85,send)
def sweep(f0,f1,d,shape=1.): t=T(d);p=(t/d)**shape; return np.sin(2*np.pi*np.cumsum(f0*(f1/f0)**p)/SR)
def nsweep(d,f0,f1,q=.5):                                            # noise with a moving filter, block by block, cross-faded
    n=int(d*SR);w=1024;h=w//2;x=r.standard_normal(n+w);y=np.zeros(n+w);win=np.hanning(w);fr=np.fft.rfftfreq(w,1/SR)
    for i in range(0,n,h):
        f=f0*(f1/f0)**(i/n);S=np.fft.rfft(x[i:i+w]*win)*np.exp(-(np.log2((fr+1)/f)/q)**2);y[i:i+w]+=np.fft.irfft(S,w)
    y=y[:n];return y/(np.abs(y).max()+1e-9)
def impact(size=1.):                                                 # transient + body + sub + air tail
    d=.5+1.6*size;t=T(d);sub_=np.sin(2*np.pi*np.cumsum(38+95*np.exp(-t/.045))/SR)*np.exp(-t/(.16+.45*size))
    body=bp(r.standard_normal(len(t)),110,700)*np.exp(-t/.07)*.9; clk=filt(r.standard_normal(len(t)),2500,'high')*np.exp(-t/.006)*.8
    return fade(np.tanh(1.6*(sub_+body*.7))*.8+clk*.5)
def channel(b,g=1,note=0):                                           # knob clunk > static > the tuner locks with a soft tone
    t=T(.09);fx.add(np.sin(2*np.pi*(170*np.exp(-t/.03)+70)*t)*np.exp(-t/.022)+bp(r.standard_normal(len(t)),900,3800)*np.exp(-t/.005)*.8,b,.6*g,0,.06)
    wide(fade(nsweep(.13,7500,2200,.8)*np.exp(-T(.13)/.045)),b+.015,.30*g,.12)
    t=T(.35);f=hz(71+note);fx.add((np.sin(2*np.pi*f*t)+.4*np.sin(2*np.pi*2.01*f*t))*np.exp(-t/.07)*np.minimum(1,t/.004),b+.07,.10*g,.25,.6)
def key(b,g=.1,p=0):                                                 # one teletype strike
    t=T(.035);f=2300+r.random()*900;fx.add((bp(r.standard_normal(len(t)),1500,6500)*np.exp(-t/.003)+.5*np.sin(2*np.pi*f*t)*np.exp(-t/.006)+.5*np.sin(2*np.pi*240*t)*np.exp(-t/.007)),b,g*(.8+.4*r.random()),p,.08)
def glass(m,d=1.2): t=T(d*2);f=hz(m);return fade((np.sin(2*np.pi*f*t)+.45*np.sin(2*np.pi*2.756*f*t)*np.exp(-t/.12)+.2*np.sin(2*np.pi*5.404*f*t)*np.exp(-t/.05))*np.exp(-t/(d*.4)),.002,.05)
VOW={'uh':(640,1190,2390),'m':(260,1050,2200),'ah':(760,1250,2500),'eh':(560,1750,2500),'oh':(480,850,2400)}
def voice(v,f0,d,fall=.12,end=None):                                 # small formant voice; harmonics shaped by vowel resonances
    t=T(d);f=f0*(1-fall*t/d)*(1+.012*np.sin(2*np.pi*5.5*t));ph=2*np.pi*np.cumsum(f)/SR;mixv=np.clip((t/d-.5)/.15,0,1) if end else np.zeros(len(t));y=np.zeros(len(t))
    for h in range(1,int(4200/f0)):
        w=lambda F:sum(gn/(1+((h*f0-F0)/bw)**2) for F0,gn,bw in zip(F,(1,.55,.22),(85,110,170)))
        y+=np.sin(h*ph)*((1-mixv)*w(VOW[v])+mixv*(w(VOW[end])*.7 if end else 0))/h**.35
    return fade(y/np.abs(y).max(),.02,.05)
def bus(m,dec):
    n=int(2.4*SR);ir=np.stack([bp(r.standard_normal(n),250,7500) for _ in'LR'],1)*np.exp(-T(2.4)/dec)[:,None];ir[:int(.012*SR)]=0;ir/=np.sqrt((ir**2).sum(0));return m.dry+fftconvolve(m.wet,ir,axes=0)[:N]
def master(name,auto):
    M,X=bus(mu,.4),bus(fx,.6)
    au=np.interp(np.arange(N)/SR/B,*auto)
    X*=au[:,None]
    e=np.abs(X).max(1);k=int(.006*SR);e=np.maximum.reduceat(e,np.arange(0,N,k));g=np.zeros(len(e));v=0.
    for i,q in enumerate(e): v=max(q,v*np.exp(-k/SR/.14));g[i]=1-.62*min(1,v/.6)
    g=np.interp(np.arange(N),np.arange(len(g))*k,g);M*=.62*g[:,None]
    Y=M+X*1.0;i,j=int(GAP[0]*B*SR),int(GAP[1]*B*SR);Y[i:j]*=np.linspace(1,0,j-i)[:,None]**8
    Y=np.tanh(Y*1.75);Y=Y-np.stack([filt(Y[:,c],24,'low') for c in(0,1)],1);Y*=.84/np.abs(Y).max();Y[-int(.05*SR):]*=np.linspace(1,0,int(.05*SR))[:,None]
    def save(p,y):
        with wave.open(p,'wb') as w: w.setparams((2,2,SR,0,'NONE',''));w.writeframes((np.clip(y,-1,1)*32767).astype('<i2').tobytes())
    save('output/'+name+'.wav',Y);save('output/'+name+'_sfx_only.wav',X*.84/np.abs(X).max())
    mono=np.abs(Y).max(1);h=SR//120;json.dump([round(float(v),3) for v in mono[:N//h*h].reshape(-1,h).max(1)],open('output/'+name+'.env.json','w'))
    rm=lambda z,b,l:float(np.sqrt((z[int(b*B*SR):int((b+l)*B*SR)]**2).mean()))
    print('dur',N/SR,'| rms/4b mix',[round(rm(Y,b,4),2) for b in range(0,END-3,4)]);print('sfx-music dB',[round(20*np.log10(rm(X,b,4)/rm(M,b,4))) for b in range(0,END-3,4)]);print('L/R corr',round(float(np.corrcoef(Y.T)[0,1]),2),'crest dB',round(float(20*np.log10(np.abs(Y).max()/np.sqrt((Y**2).mean()))),1))
