"""Intro (beats -10..0) + head foley, mixed under the finished track of each broadcast reel. usage: face_audio.py <concept>   needs output/face_keys.json, output/<concept>.wav"""
import sys,json,glob,wave,subprocess,re,numpy as np
from scipy.signal import butter,sosfiltfilt
K=sys.argv[1];CLEAN=K.endswith('_clean');K=K.replace('_clean','');PB=21 if CLEAN else 10;SR=44100;B=60/112.5;PRE=PB*B;keys=json.load(open('output/face_keys.json'))[K];rg=np.random.default_rng(5)
def rd(f):
    p=subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout;return np.frombuffer(p,np.float32).reshape(-1,2).astype(float)
def filt(x,f,k,o=2): return sosfiltfilt(butter(o,f,k,fs=SR,output='sos'),x,axis=0)
def trim(x): e=np.abs(x).max(1);x=x[max(0,int(np.argmax(e>e.max()*.02))-40):];return x/np.abs(x).max()
S={}
for f in sorted(glob.glob('samples/face/*.wav')): S.setdefault(re.sub(r'_\d$','',f.split('/')[-1][:-4]),[]).append(trim(rd(f)))
base=rd(f'output/{K}.wav');N=int(round(PRE*SR))+len(base);out=np.zeros((N+SR*3,2));cnt={};EV=[];TAG=None;MUL=1;import os
def add(k,t,g,pan=0,apex=False,rate=1,skip=0):
    c=cnt[k]=cnt.get(k,-1)+1;x=S[k][c%len(S[k])]
    if skip: x=x[skip:].copy();x[:200]*=np.linspace(0,1,200)[:,None];t+=skip/SR/rate                    # drop the handling noise before the hit
    if rate!=1: n=int(len(x)/rate);x=np.stack([np.interp(np.arange(n)*rate,np.arange(len(x)),x[:,j]) for j in(0,1)],1)
    if apex: e=np.convolve(np.abs(x).mean(1),np.ones(441)/441,'same');t-=np.argmax(e)/SR                 # put the loudest moment, not the start, on the cue
    i=int(t*SR)
    if i<0: x=x[-i:];i=0
    a=(pan+1)*np.pi/4;x=x[:max(0,len(out)-i)]*np.array([np.cos(a),np.sin(a)])*1.414*g;out[i:i+len(x)]+=x;EV.append((TAG or k,i,x,MUL))
# intro bed: the reel's own groove heard through a wall, opening up until the channel changes
src=rd('output/podcast_full.wav' if K.startswith('podcast') else 'output/broadcast_full.wav');s0=int((44 if CLEAN or K.startswith('podcast') else 46)*B*SR);lp=src[s0:s0+int((8 if CLEAN else 4)*B*SR)];n=int(PRE*SR);bed=np.concatenate([lp]*6)[:n];fade=int(.004*SR)
for q in range(1,6): c=q*len(lp);w=np.abs(np.linspace(-1,1,2*fade))[:,None];bed[c-fade:c+fade]*=w[:len(bed[c-fade:c+fade])]
t=np.arange(n)/SR;u=t/PRE;L=[filt(bed,f,'low') for f in(220,600,1800,6000)];pos=np.clip(u*1.05,0,1)**1.4*3;mix=sum(x*np.clip(1-np.abs(pos-j),0,1)[:,None] for j,x in enumerate(L))
g=np.interp(t,[0,.25,PRE-1.1*B,PRE-.55*B,PRE-.5*B,PRE],[0,.8 if CLEAN else 1.1,1.0,.9,.12,.05]);
BED=mix*g[:,None]
if CLEAN:
    for q in range(27): d=t-(38+23*q)/60;g=g*(1-.45*np.where(d<0,np.clip(1+d/.02,0,1),np.exp(-d/.09)))                  # the groove dips a touch under each click
out[:n]+=mix*g[:,None]
# frame numbers read off the clip (one source frame per 1/60 s here): the four visible pieces locking in
LOCK=[(559,568,.62,1.12),(582,591,.7,1.04),(605,614,.85,.96),(628,637,1,.86)]                      # lift-off, seated, weight, pitch
def hit(k,t,g,pan=0,rate=1):                                                                     # the attack itself lands on the frame, whatever the recording's lead-in
    x=S[k][(cnt.get(k,-1)+1)%len(S[k])];e=np.abs(x).max(1);o=int(np.argmax(e>.5*e.max()));add(k,t-o/SR/rate+.002,g,pan,rate=rate,skip=max(0,o-int(.008*SR)))
if CLEAN:                                                                                          # one marble click per piece that joins: every 23 frames, ending on the four visible lock-ins
    for q in range(27):
        f=39+23*q;x=(f-1)/60;end=q>=23;v=(.44+.10*q/26)*(1.12 if end else 1)*(1 if q%2 or end else .86);p=[-.35,-.3,.3,0][q-23] if end else .4*np.sin(q*1.9);r=LOCK[q-23][3] if end else [1.0,1.08,.94,1.12,.9][q%5]
        TAG='click%02d'%q;hit('latch',x,.62*v,p,r);hit('kn',x,.55*v,p,.95*r);hit('land',x,.5*v,p,r);TAG=None
        if end: add('airy',x-.075,.10*v,p,True,1.25)
    c=rd('output/clip2x.wav')[int(.016*SR):int((PRE-.55*B)*SR)];c[-2000:]*=np.linspace(1,0,2000)[:,None];out[:len(c)]+=c*1.1;snap=636/60   # the clip's own sound, nudged so its tick and the click are one hit
else:
    n1=round(7.4*B*60);uu=np.linspace(0,1,2000);sf=638*(.6*uu+.4*(1-(1-uu)**2));tick=[np.interp((1.33+.7665*q)*30,sf,uu)*n1/60 for q in range(26)]
    for q,x in enumerate(tick):
        v=.10+.16*q/25;add('kn',x,v*(1.15 if q%2 else .8),.5*np.sin(q*1.9),rate=.8+.02*q)
        if q%3==2: add('bag',x,.18+.10*q/25,-.4*np.sin(q),rate=1.15)
        if q%4==1: add('airy',x+.12,.09,.6*np.cos(q),True)
    snap=np.interp(637,sf,uu)*n1/60;add('soft',snap-.02,.34,0,True);add('latch',snap,.42);add('land',snap,.6);add('heavy',snap,.26)          # the face block seats
if not CLEAN: add('cork',8.06*B,.5,-.35);add('cork',8.16*B,.5,.35,rate=1.12);add('pop',9.0*B,.32)                                                 # eyes pop on; grin
ns=filt(rg.standard_normal((int(.62*B*SR),2)),[700,7500],'band');ns*=np.repeat(.6+.4*rg.random(len(ns)//400+1),400)[:len(ns),None]*np.linspace(.15,1,len(ns))[:,None];i=int((PB-.6)*B*SR);out[i:i+len(ns)]+=ns*.13
sw=S['swell'][0];p=int(np.argmax(np.convolve(np.abs(sw).mean(1),np.ones(4410)/4410,'same')));sw=sw[max(0,p-int(1.5*SR)):p+300]*np.linspace(0,1,p+300-max(0,p-int(1.5*SR)))[:,None]**2;e=int(PRE*SR);out[e-len(sw):e]+=sw*.22
EV.append(('riser',e-len(sw),sw*.22,1));EV.append(('static',i,ns*.13,1))
add('low',PRE,.34,0,True);add('land',PRE,.5)
MUL=.8                                                                  # head foley: whoosh on the way, land on arrival, a pop or a chime for the gag
fx=np.zeros_like(out);out,intro=fx,out
if CLEAN:
    for b,g_,p in((.3,.22,0),(1.2,.16,.4),(2.2,.16,-.3),(3.3,.22,.2)): add('airy',PRE+b*B,g_,p,True)
    add('land',PRE+3.7*B,.22,.1);keys=[]
for j,(b,x,y,ex,op,li) in enumerate(keys):
    if j==0: add('airy',PRE+.22*B,.2,0,True);add('land',PRE+.45*B,.3);continue
    gap=(keys[j+1][0] if j+1<len(keys) else b+2)-b;d=min(.6,gap*.6);dist=np.hypot(x-keys[j-1][1],y-keys[j-1][2]);T0=PRE+b*B;pan=np.clip((x-540)/600,-.6,.6)
    if op.get('snap'): add('pop',T0,.10,pan,rate=.9+.04*(j%8));continue
    if dist>60:
        spin=li%4==2;add('stick' if spin else 'airy' if j%2 else 'soft',T0+d*B*.5,.24 if spin else .15,pan,True);add('land',T0+d*B*.96,.24,pan)
    else: add('thump',T0,.14,pan)
    f=op.get('fx')
    if f in('!','?','bulb'): add('pop',T0+.06,.24,pan,rate=1.25 if f=='bulb' else .85 if f=='?' else 1.05)
    if f=='$': [add('coin',T0+q*.5*B,.13,pan) for q in(0,1,2,3)]
    if op.get('pt') in('spiral','star'): add('cork',T0+d*B,.16,pan,rate=1.2)
    if ex=='wink': add('pop',T0+.1,.3,pan,rate=1.35)
fx,out=out,intro;end=int((PRE+({'broadcast':17}.get(K,60 if K.endswith('full') else 76)-(0 if K=='broadcast' else .8))*B)*SR);fx[end:]*=np.linspace(1,0,len(fx)-end)[:,None]**8
def lufs(x):
    p=subprocess.run(['ffmpeg','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','ebur128','-f','null','-'],input=x.astype(np.float32).tobytes(),capture_output=True).stderr.decode();return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',p)[-1])
bg=10**((-15-lufs(base))/20);G1=10**((-16.5-lufs(out[:n]))/20);out[:n]*=G1;out+=fx*.8;i=int(round(PRE*SR));out[i:i+len(base)]+=base*bg;out=out[:N];out=filt(out,28,'high')
GM=1
for _ in range(3): m=10**((-13.9-lufs(out))/20);GM*=m;out=np.tanh(out*m/.92)*.92 if np.abs(out*m).max()>.9 else out*m
w=wave.open(f'output/face_{K}{"_clean" if CLEAN else ""}.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(out,-1,1)*32767).astype('<i2').tobytes())
print(K,'intro',round(lufs(out[:n]),1),'body',round(lufs(out[n:]),1),'all',round(lufs(out),1),'peak',np.abs(out).max().round(2),'snap',round(snap,2),round(N/SR,2),'nan',np.isnan(out).any())
if os.environ.get('LAYERS'):
    import pickle;pickle.dump(dict(EV=EV,BED=BED*G1*GM,CLIP=c*1.1*G1*GM,BASE=base*bg*GM,G1=G1,GM=GM,n=n,i=int(round(PRE*SR))),open(os.environ['LAYERS'],'wb'))
