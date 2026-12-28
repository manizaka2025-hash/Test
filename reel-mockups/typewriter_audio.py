"""Typewriter reel score, v2: real recordings. samples/*.{mp3,wav,flac} are CC0; the band is the MuseScore General soundfont (MIT).
Keys fall on straight 16ths, so the band plays straight 16ths too. Needs: fluidsynth, ffmpeg, mido, numpy, scipy. SF2=<soundfont> STEMS=<scratch dir>"""
import os,subprocess,json,wave,re,numpy as np,mido
from concurrent.futures import ThreadPoolExecutor
from scipy.signal import butter,sosfiltfilt,fftconvolve
from scipy.ndimage import maximum_filter1d,uniform_filter1d
from type_plan import L,hits,CUTS,GAP,END
START=3                                                     # the reel opens on "I'M": nothing from the old 3-2-1 count-in may sound
SR=48000;B=60/112.5;N=int(END*B*SR);r=np.random.default_rng(5)
SF=os.environ['SF2'];TMP=os.environ['STEMS'];os.makedirs(TMP,exist_ok=True)
def filt(x,f,k,o=2): return sosfiltfilt(butter(o,f,k,fs=SR,output='sos'),x,axis=0)
def load(f,ch=2): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac',str(ch),'-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,ch).astype(float)
class Bus:
    def __init__(s): s.d=np.zeros((N+SR*3,2));s.w=np.zeros((N+SR*3,2))
    def add(s,x,b,g=1.,pan=0.,send=.1,at=0.):                # at = where the hit sits inside the clip (s): that moment lands on the beat
        if 0<b<START or (b==0 and len(x)<N): return
        i=int(b*B*SR)-int(at*SR);x=x if x.ndim==2 else np.stack([x,x],1)
        if i<0: x=x[-i:];i=0
        x=x[:len(s.d)-i]*g*np.array([min(1,1-pan),min(1,1+pan)]);s.d[i:i+len(x)]+=x;s.w[i:i+len(x)]+=x*send
def room(m,sec,dec,lo,hi,pre):
    n=int(sec*SR);ir=r.standard_normal((n,2))*np.exp(-np.arange(n)/SR/dec)[:,None];ir=filt(filt(ir,lo,'high'),hi,'low');ir[:int(pre*SR)]=0;ir/=np.sqrt((ir**2).sum(0));return m.d[:N]+fftconvolve(m.w,ir,axes=0)[:N]
def fade(x,i=.001,o=.02): n=len(x);e=np.minimum(1,np.minimum(np.arange(n)/(i*SR+1),(n-np.arange(n))/(o*SR+1)));return x*(e[:,None] if x.ndim==2 else e)
def pitch(x,k): n=int(len(x)/k);q=np.arange(n)*k;return np.stack([np.interp(q,np.arange(len(x)),x[:,c]) for c in(0,1)],1)
def nz(x,p=.9): return x*p/np.abs(x).max()
smp={f.rsplit('.',1)[0]:nz(load('samples/'+f)) for f in sorted(os.listdir('samples')) if f.rsplit('.',1)[1] in('mp3','wav','flac')}
def onset(x): return np.abs(np.diff(x.mean(1))).argmax()/SR
# ---------- MUSIC ----------
# (name, bank-10 drums?, program, target dB, pan, reverb send, high-pass)
INS=dict(kit=(1,32,-19,0,.10,30),bass=(0,32,-19.5,0,.03,38),ep=(0,4,-27,-.35,.16,180),gtr=(0,26,-31,.45,.12,220),vib=(0,11,-27,.25,.28,250),tpt=(0,59,-29,-.2,.30,300),brs=(0,61,-23,.1,.20,130),pno=(0,0,-27,-.1,.14,70),timp=(0,47,-25,0,.25,35))
ev={k:[] for k in INS}
def nt(k,b,m,v=90,d=.2,h=.004):
    if b<START: return
    ev[k].append((max(0,b+r.normal(0,h)/B),int(m),int(np.clip(v*(1+r.normal(0,.05)),1,127)),d))
KEY=dict(D=0,G=5,A=-5)
RIFF={'D':[(0,38,112,.55),(3,38,78,.2),(6,41,98,.4),(8,43,104,.4),(10,44,88,.22),(11,45,104,.5),(14,48,96,.4)],
      'G':[(0,43,112,.55),(3,43,78,.2),(6,46,98,.4),(8,48,104,.4),(10,49,88,.22),(11,50,104,.5),(14,41,92,.4)],
      'A':[(0,45,112,.55),(3,45,78,.2),(6,43,98,.4),(8,41,104,.4),(10,40,92,.22),(11,40,102,.4),(14,37,98,.45)]}
VO=dict(D=(53,57,60,64),G=(53,58,62,69),A=(55,58,61,65))
HOOK=dict(D=[(2,69,84,.3),(4,74,100,.45),(6,77,96,.2),(7,76,88,.5),(10,74,94,.6)],G=[(2,70,84,.3),(4,74,100,.45),(6,79,96,.2),(7,77,88,.5),(10,74,94,.6)],A=[(2,69,84,.3),(4,73,100,.45),(6,79,98,.2),(7,77,90,.4),(10,76,94,.3),(12,73,90,.6)])
def bar(s,c,lv,n=16,fill=0,hook=1):
    q=lambda i:s+i/4
    for i,m,v,d in RIFF[c]:
        if i<n: nt('bass',q(i),m,v,d)
    for i in range(0,n):
        if lv>=1 and i%2==0: nt('kit',q(i),42 if lv<3 else 51,[86,58,74,58][i//2%4],.1)
        if lv>=2 and i%4==3 and r.random()<.6: nt('kit',q(i),42,40,.1)
    if lv>=1: [nt('kit',q(i),44,70,.1) for i in(4,12) if i<n]
    if lv>=2:
        [nt('kit',q(i),36,v,.1,.002) for i,v in((0,112),(7,82),(10,102)) if i<n]
        [nt('kit',q(i),38,v,.1,.002) for i,v in((4,108),(12,112),(9,32),(15,38)) if i<n]
    else: [nt('kit',q(i),37,76,.1) for i in(4,12) if i<n]
    if lv>=2: [[nt('ep',q(i)+.01*z,m,v,d) for z,m in enumerate(VO[c])] for i,v,d in((0,74,.9),(7,62,.2),(10,70,.7)) if i<n]
    if lv>=3: [[nt('gtr',q(i),m+12,v,.09) for m in VO[c][1:]] for i,v in((4,72),(6,48),(12,74),(15,50)) if i<n]
    if hook: [nt('vib',q(i),m,v,d+.3) for i,m,v,d in HOOK[c] if i<n]
    if lv>=4: [nt('tpt',q(i),m,v-8,d*.9) for i,m,v,d in HOOK[c] if i<n]
    if fill: [nt('kit',q(12+i),m,80+8*i,.1,.001) for i,m in enumerate((38,45,43,41))]
def stab(b,root,v=118,d=.18,low=1):
    [nt('brs',b,root+m,v,d,.001) for m in(0,3,7,10,14)];nt('pno',b,root-24,v,d+.1,.001);nt('pno',b,root-12,v,d+.1,.001)
    if low: nt('bass',b,38+(root-62)%12,v,d+.1,.001)
# count-in: brushed pickup under the three giant digits, then a bass walk-up into the name
for b in(0,1,2): nt('timp',b,38,100-8*b,.6,.001)
for i in range(4): nt('kit',2+i/4,42,50+8*i,.1)
for i,m in enumerate((33,36,37,37)): nt('bass',3+i/4,m,90+6*i,.2)
nt('kit',3.5,38,70,.1);nt('kit',3.75,38,92,.1)
bar(4,'D',1,hook=0);bar(8,'D',2,fill=1);bar(12,'G',3);bar(16,'A',3,fill=1);bar(20,'D',4);bar(24,'G',4,fill=1)
nt('kit',4,49,96,1);nt('kit',12,49,84,1);nt('kit',20,49,96,1)
stab(27.75,57,96,.12);stab(28,62,112,.5);nt('kit',28,36,118,.1,.001);nt('kit',28,49,104,1)               # stop-time: only the relay and the bell
# montage: a brass hit on every cut, climbing; toms and snare tighten from 8ths to 32nds
for b,m in zip(CUTS,(62,62,63,63,64,65,66,67,68,69,70)): stab(b,m-5,104+int((b-29)*5),.14 if b>=31 else .22);nt('kit',b,36,116,.1,.001)
b=29.
while b<GAP-.01: s_=.25 if b<31 else .125; nt('kit',b,38 if int(b*8)%4!=1 else 45,44+int(20*(b-29)),.06,.001);b+=s_
[nt('timp',29+i/8,38,40+2*i,.1,.001) for i in range(30)]
# the name: three tutti hits, then the full band to the end and a button
for b,m in((33,62),(33.5,62),(34,65)): stab(b,m,125,.2 if b<34 else .8);nt('kit',b,36,124,.1,.001);nt('kit',b,38,112,.1,.001);nt('timp',b,38,120,.5,.001)
nt('kit',33,49,118,2);nt('kit',34,57,112,2)
bar(35,'D',4,8);bar(37,'D',4);[nt('kit',41+i/4*1,m,96,.1) for i,m in((-1,38),(-.5,45))]
stab(41,62,122,.35);nt('kit',41,49,112,2);nt('kit',41,36,120,.1,.001);[nt('vib',41+.09*i,m,84,1.8) for i,m in enumerate((62,65,69,76,81))];nt('bass',41,38,110,1.6)
def stem(k):
    dr,pg,db,pan,send,hp=INS[k];mf=mido.MidiFile(ticks_per_beat=960);t=mido.MidiTrack();mf.tracks.append(t);ch=9 if dr else 0
    t.append(mido.MetaMessage('set_tempo',tempo=mido.bpm2tempo(112.5)));t.append(mido.Message('program_change',channel=ch,program=pg))
    q=sorted([(b,1,m,v) for b,m,v,d in ev[k]]+[(b+d,0,m,0) for b,m,v,d in ev[k]]);l=0
    for b,on,m,v in q: T=int(b*960);t.append(mido.Message('note_on',channel=ch,note=m,velocity=v,time=T-l));l=T
    p=f'{TMP}/{k}';mf.save(p+'.mid');subprocess.run(['fluidsynth','-ni','-q','-R','0','-C','0','-g','0.6','-r',str(SR),'-F',p+'.wav',SF,p+'.mid'],check=True,capture_output=True)
    x=load(p+'.wav')[:N+SR*2];x=filt(x,hp,'high');e=np.sqrt(np.maximum(0,uniform_filter1d((x**2).mean(1),int(.4*SR))));act=e[e>e.max()*.12]
    return k,x*10**(db/20)/np.sqrt((act**2).mean())
mu=Bus()
with ThreadPoolExecutor(4) as ex: st=dict(ex.map(stem,INS))
kt=st['kit'];st['kit']=.75*kt+.25*np.tanh(kt*7)/3.2                                       # a little parallel squash
st['bass']=st['bass'].mean(1,keepdims=True)*[1,1]+.12*filt(np.tanh(st['bass']*8)/4,[500,2500],'band')
for k,x in st.items(): mu.add(x,0,1,INS[k][3],INS[k][4])
# ---------- SFX ----------
fx=Bus()
def cut(n,a,b,o=.03): x=smp[n];return fade(x[max(0,int(a*SR)):int(b*SR)],.002,o)
TWS=[]                                                       # single strikes lifted from the five typewriter takes
for i in range(1,6):
    x=smp[f'typewriter-{i}'];h=np.abs(np.diff(x.mean(1),prepend=0));e=uniform_filter1d(h,int(.002*SR));p=int(e.argmax());c=[p];e2=e.copy();e2[max(0,p-int(.14*SR)):p+int(.14*SR)]=0
    if e2.max()>.45*e[p]: c.append(int(e2.argmax()))
    for q in c: a=max(0,q-int(.028*SR));y=fade(x[a:q+int(.11*SR)],.004,.03);t=(np.arange(len(y))-(q-a))/SR;y=y*np.where(t<0,.55,np.exp(-np.maximum(0,t-.006)/.022))[:,None];TWS.append((nz(y),(q-a)/SR))
KB=[nz(fade(smp[k][:int(.085*SR)],.001,.03)) for k in('060-typing','061-typing')];KB=[(y,onset(y)) for y in KB]
KEYS=[]
for n in sorted(k for k in smp if k.startswith('es-key-')):
    x=smp[n];q=int(np.abs(np.diff(x.mean(1),prepend=0)).argmax());a=max(0,q-int(.022*SR));y=fade(x[a:q+int(.13*SR)],.004,.05);t=(np.arange(len(y))-(q-a))/SR
    KEYS.append((nz(y*np.where(t<0,.7,np.exp(-np.maximum(0,t-.012)/.045))[:,None]),(q-a)/SR))
lv=[np.sqrt((y**2).mean()) for y,_ in KEYS];KEYS=[(y*np.median(lv)/l,a) for (y,a),l in zip(KEYS,lv)]
print(len(KEYS),'full-range keys +',len(TWS),'grit takes')
THD=nz(filt(fade(smp['impact-heavy-firm'][:int(.16*SR)],.001,.08),420,'low'));last=[-1]
def strike(b,g=1.,p=0.,body=1.,send=.13):
    z=r.integers(len(KEYS))
    while z in last[-3:]: z=r.integers(len(KEYS))            # none of the last three takes again
    last.append(z);k=1+r.uniform(-.04,.04);x,at=KEYS[z];v=g*r.uniform(.86,1.1);fx.add(pitch(x,k),b,.62*v,p,send,at/k)
    x,at=TWS[r.integers(len(TWS))];fx.add(x,b,.16*v,p*.5,.05,at)
    x,at=KB[r.integers(2)];k=.80+r.uniform(-.04,.04);fx.add(pitch(x,k),b,.26*v*body,p*.6,.05,at/k)
    fx.add(THD,b,.16*v*body,p*.3,.03,onset(THD))
def one(n,b,g=1.,p=0.,k=1.,send=.15,at=None,a=0,z=9): x=pitch(cut(n,a,z),k);fx.add(x,b,g,p,send,onset(x) if at is None else at)
def slam(b,g=1.): strike(b,1.35*g,0,2);one('es-stamp_3',b,.45*g,send=.12);one('es-boom_1',b,.55*g,send=.1);one('es-bd',b,.34*g,send=.2,z=1.6);one('impact-deep-hard',b,.25*g,send=.2)
def bell(b,g=.3,p=.35): one('es-bell_%d'%(2+(int(b*4)%2)),b,g,p,2349.3/2158,.22)
def carriage(b,g=1.):                                        # lever, zip along the rail, stop
    one('es-ratchet',b,.40*g,-.5,a=1.40,z=1.62);x=filt(cut('es-zip_%d'%(1+2*(int(b)%2)),0,.72,.02),350,'high');x=pitch(x,len(x)/(.30*B*SR));n=len(x);w=np.linspace(-.6,.6,n);x=x*np.stack([np.minimum(1,1-w),np.minimum(1,1+w)],1);fx.add(x,b+.05,.34*g,0,.10);one('es-latch_%d'%(1+int(b)%3),b+.38,.40*g,.35);one('lever-2',b+.38,.34*g,.4)
pan=lambda l,j:-.45+.9*(j+.5)/max(8,len(l['t']))
for b,i,j,c in hits:
    l=L[i]
    if l['k']=='slam': slam(b,1.1 if l['r'] else 1.);continue
    if l['p']>=1: slam(b,.92);continue
    small=l['p']<.4;strike(b,.60 if small else 1.+.12*(j==0),pan(l,j),.6 if small else 1.)
    if small: continue
seen=set()
for i,l in enumerate(L):
    if l['k']=='art': strike(l['b'],.50,-.4+.08*l['n'],.35,.08)
    if i and l['k'] in('type','art') and L[i-1]['k']!='slam' and l.get('n',0)==0:
        far=l['y']-L[i-1]['y']>4;carriage(l['b']-.42,.9 if l['p']>.4 or far else .65)
        if far: one('es-page_%d'%(1,3)[i%2],l['b']-.40,.30,.1,1.25,at=0)
# the symbols move: film gate on every frame, soft air on every turn of the cube
one('es-clap',10.62,.42,.1)
for b in np.arange(11,15,1.): one('es-shut_%d'%(2+2*(int(b)%2)),b,.17,.2)
for b in np.arange(21.75,26,1.): one('es-wsoft_%d'%(1,3,4)[int(b)%3],b+.25,.22,.3*(-1)**int(b),at=.24)
for b in(9.,14.5,20.,25.75): bell(b,.20)
one('es-sw',27.98,.5)
for q in range(4): bell(28.25+q*.125,.30-.03*q,.3*(-1)**q)
# montage: machine-gun typing swelling under one hardware sound per cut
q=29.
while q<GAP-.01: strike(q,.34+.40*(q-29)/3.75,-.5+r.random(),.5);q+=.125
x=smp['riser-2s-strong'];fx.add(fade(x),GAP,.42,0,.1,len(x)/SR)
for k,b in enumerate(CUTS):
    one('impact-heavy-firm',b,.40+.02*k,send=.1)
    if k in(1,5,7,9): one('whoosh-fast-medium',b,.30,.3*(-1)**k)
    if k in(3,10): one('es-page_3',b,.4,at=.245)
    if k in(5,9): one('es-shut_4',b,.4)
    if k in(4,2): one('es-ratchet',b,.42,-.3,a=1.42,z=1.75)
    if k in(0,8): one('lever-2',b,.6)
    if k==6: bell(b,.46,0)
one('cinematic-slam-big',33,.50,send=.2);one('bass-sub-drop-medium',34,.40,at=0,send=0)
bell(34.8,.14);bell(39.35,.30)
one('es-ratchet',41.70,.45,.2,a=1.40,z=1.75,at=0);one('es-rip_2',41.78,.50,send=.14,at=.10);one('es-latch_2',42.45,.35)
# ---------- mix ----------
M=room(mu,1.6,.32,250,6500,.014);X=room(fx,1.1,.20,300,8500,.008)
au=np.interp(np.arange(N)/SR/B,[0,28.4,29,32.7,33,41,43],[1,1,.8,.8,1,1.1,1.1]);X*=au[:,None]
e=uniform_filter1d(maximum_filter1d(np.abs(X).max(1),int(.03*SR)),int(.05*SR));M=M*(1-.28*np.minimum(1,e/.5))[:,None]
i,j=int((GAP-.03)*B*SR),int(33*B*SR);g=np.ones(N);g[i:j]=np.linspace(1,0,j-i)**10;g[j-int(.03*SR):j]=0
def limit(y,c):                                              # look-ahead limiter: no clipping, no fuzz
    p=maximum_filter1d(np.abs(y).max(1),int(.010*SR));return y*uniform_filter1d(np.minimum(1,c/np.maximum(p,1e-9)),int(.005*SR))[:,None]
fo=np.ones(N);k=int(.12*SR);fo[-k:]=np.linspace(1,0,k)
def save(p,y):
    q=round(START*B*SR);y=y[q:].copy();y[:16]*=np.linspace(0,1,16)[:,None]
    with wave.open(p,'wb') as w: w.setparams((2,2,SR,0,'NONE',''));w.writeframes((np.clip(y,-1,1)*32767).astype('<i2').tobytes())
def lufs(p): return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',subprocess.run(['ffmpeg','-i',p,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr)[-1])
MX,FX=float(os.environ.get('MUS',.9)),float(os.environ.get('FXG',1.5));Y=(M*MX+X*FX)*g[:,None]*fo[:,None];o='output/typewriter';k=1.
for _ in range(3): save(o+'.wav',limit(Y*k,.80));k*=10**((-14-lufs(o+'.wav'))/20)
Z=limit(Y*k,.80);save(o+'.wav',Z);save(o+'_sfx_only.wav',limit(X*FX*k*(g*fo)[:,None],.8));save(o+'_music_only.wav',limit(M*MX*k*(g*fo)[:,None],.8))
h=SR//120;json.dump([round(float(v),3) for v in np.abs(Z[round(START*B*SR):]).max(1)[:(N-round(START*B*SR))//h*h].reshape(-1,h).max(1)],open(o+'.env.json','w'))
rm=lambda z,b,l:20*np.log10(np.sqrt((z[int(b*B*SR):int((b+l)*B*SR)]**2).mean())+1e-9)
print('LUFS',lufs(o+'.wav'),'peak',np.abs(Z).max().round(2),'limiting >3dB on %.1f%% of samples'%(100*(np.abs(Z).max(1)<.7*np.abs(Y*k).max(1)).mean()));print('mix  dB',[round(rm(Z,b,4)) for b in range(START,40,4)]);print('sfx-music',[round(rm(X*FX,b,4)-rm(M*MX,b,4)) for b in range(START,40,4)])
for k_ in st: print(k_,round(rm(st[k_],20,8),1),end=' ')
