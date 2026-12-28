"""Score + effects for the ten style mockups. SF2=<General MIDI soundfont> TMP=<scratch> python3 styles_audio.py [style...]
Effects: earshot renders (samples/styles) and the CC0 recordings in samples/. Every cue uses the beat numbers in styles.js / styles2.js."""
import os,sys,json,re,subprocess,math,numpy as np,mido
from concurrent.futures import ProcessPoolExecutor
from scipy.signal import butter,sosfiltfilt,fftconvolve
from scipy.ndimage import uniform_filter1d
SR=48000;B=60/112.5;END=22;N=int(END*B*SR);SF=os.environ.get('SF2','/etc/alternatives/default-GM.sf2');TMP=os.environ.get('TMP','/tmp')
filt=lambda x,f,k,o=2:sosfiltfilt(butter(o,f,k,fs=SR,output='sos'),x,axis=0)
def load(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2).astype(float)
_c={}
def smp(n):
    if n not in _c:
        p=f'samples/styles/{n}.flac';p=p if os.path.exists(p) else next(f'samples/{n}.{e}' for e in('flac','wav','mp3') if os.path.exists(f'samples/{n}.{e}'));x=load(p);_c[n]=x/np.abs(x).max()
    return _c[n]
jr=lambda s:(lambda x:x-math.floor(x))(math.sin(s*127.1+311.7)*43758.5453)          # same rnd() as core.js
class Mix:
    def __init__(s,seed): s.d=np.zeros((N+SR*6,2));s.w=np.zeros_like(s.d);s.r=np.random.default_rng(seed);s.n={}
    def fx(s,name,b,g=.5,pan=0,rate=1,cut=None,send=.12,mode='hit',hp=None,takes=1):  # mode hit: the attack lands on b; peak: loudest moment; start: from the top
        if takes>1: s.n[name]=s.n.get(name,-1)+1;name=f'{name}_{s.n[name]%takes}'
        elif os.path.exists(f'samples/styles/{name}_0.flac'): name+='_0'
        x=smp(name);e=np.abs(x).max(1);o=0
        if mode=='hit': o=max(0,int(np.argmax(e>.5))-int(.004*SR))
        x=x[o:]
        if hp: x=filt(x,hp,'high')
        if rate!=1: q=np.arange(int(len(x)/rate))*rate;x=np.stack([np.interp(q,np.arange(len(x)),x[:,c]) for c in(0,1)],1)
        if cut: x=x[:int(cut*SR)].copy();f=min(len(x),int(.03*SR));x[-f:]*=np.linspace(1,0,f)[:,None]
        i=int(b*B*SR)-(int(.004*SR/rate) if mode=='hit' else int(np.argmax(np.abs(x).max(1))) if mode=='peak' else 0)
        if i<0: x=x[-i:];i=0
        x=x[:len(s.d)-i]*g*np.array([min(1,1-pan),min(1,1+pan)]);s.d[i:i+len(x)]+=x;s.w[i:i+len(x)]+=x*send
def room(m,dec=.35,lo=250,hi=7000):
    r=np.random.default_rng(3);n=int(dec*5*SR);ir=filt(filt(r.standard_normal((n,2))*np.exp(-np.arange(n)/SR/dec)[:,None],lo,'high'),hi,'low');ir[:int(.012*SR)]=0;ir/=np.sqrt((ir**2).sum(0));return m.d[:N]+fftconvolve(m.w,ir,axes=0)[:N]
# ---------------------------------------------------------------- music
class Band:
    def __init__(s,seed): s.e={};s.i={};s.r=np.random.default_rng(seed)
    def ins(s,k,prog,db,pan=0,send=.12,hp=40,drum=0): s.i[k]=(prog,db,pan,send,hp,drum);s.e[k]=[]
    def n(s,k,b,m,v=90,d=.25):
        for q in(m if hasattr(m,'__len__') else[m]): s.e[k].append((max(0,b+s.r.normal(0,.004)),int(q),int(np.clip(v+s.r.normal(0,4),1,127)),d))
    def pat(s,k,b,p,m,v=92,d=.2,sw=0):                                              # 16ths: x accent, o soft, - rest
        for i,c in enumerate(p):
            if c!='-' and b+i/4<20: s.n(k,b+i/4+(sw if i%2 else 0),m,v if c=='x' else v*.62,d)
    def render(s,tag):
        def stem(k):
            pr,db,pan,send,hp,dr=s.i[k];mf=mido.MidiFile(ticks_per_beat=960);t=mido.MidiTrack();mf.tracks.append(t);ch=9 if dr else 0
            t.append(mido.MetaMessage('set_tempo',tempo=mido.bpm2tempo(112.5)));t.append(mido.Message('program_change',channel=ch,program=pr))
            q=sorted([(b,1,m,v) for b,m,v,d in s.e[k]]+[(b+d,0,m,0) for b,m,v,d in s.e[k]]);l=0
            for b,on,m,v in q: T=int(b*960);t.append(mido.Message('note_on',channel=ch,note=m,velocity=v,time=T-l));l=T
            p=f'{TMP}/{tag}_{k}';mf.save(p+'.mid');subprocess.run(['fluidsynth','-ni','-q','-R','0','-C','0','-g','0.6','-r',str(SR),'-F',p+'.wav',SF,p+'.mid'],check=True,capture_output=True)
            x=filt(load(p+'.wav')[:N+SR*2],hp,'high');w=int(.4*SR);e=np.sqrt(uniform_filter1d((x**2).mean(1),w).clip(0));return x*10**(db/20)/np.sqrt((e[e>e.max()*.15]**2).mean())
        m=Mix(1)
        for k in s.i:
            if s.e[k]: x=stem(k);_,_,pan,send,_,_=s.i[k];x=x*[min(1,1-pan),min(1,1+pan)];m.d[:len(x)]+=x;m.w[:len(x)]+=x*send
        return room(m)
BARS=[0,4,8,12,16];OUT=20                                                            # last chord on 20 rings under the handle
def hits(b,k,m,v=108,d=.5,at=(0,1,2,3)): [b.n(k,q,m,v,d) for q in at]
def m_board(b):                                                                     # airport bossa
    b.ins('kit',40,-23,drum=1);b.ins('bass',32,-20);b.ins('ep',4,-23,-.3,.2,120);b.ins('vib',11,-23,.35,.35,200);b.ins('fl',73,-28,.1,.3,250)
    C=[(38,[60,65,69,72]),(43,[59,65,69,74]),(36,[59,64,67,71]),(45,[61,64,67,70]),(38,[60,65,69,72])]
    for a,(r,c) in zip(BARS,C):
        b.pat('bass',a,'x-----o-x-----o-',r,98,.6);b.pat('bass',a,'------o-------x-',r+7,84,.3);b.pat('ep',a,'x--x--x---x--x--',c,74,.3);b.pat('kit',a,'x-o-x-o-x-o-x-o-',42,58);b.pat('kit',a,'x--x--x---x--x--',37,78);b.pat('kit',a,'x-----x-x-----x-',36,70)
    for q,m in((3.5,77),(3.75,76),(4,74),(5,72),(5.5,69),(7,71),(7.5,74),(8,79),(9,76),(11,74),(11.5,72),(12,71),(14,73),(14.5,76),(15,79),(16,81),(17,77)): b.n('vib',q,m,86,.7)
    b.n('ep',20,[57,60,64,67,71],84,1.8);b.n('bass',20,36,100,1.6);b.n('vib',20,[79,83],80,1.8)
def m_neon(b):                                                                      # night-drive synthwave
    b.ins('kit',24,-18,drum=1);b.ins('bass',38,-19);b.ins('pad',90,-25,0,.35,150);b.ins('arp',81,-28,.35,.3,250);b.ins('ld',80,-29,-.2,.4,300)
    C=[(33,[57,60,64]),(41-12,[57,60,65]),(36,[55,60,64]),(31,[55,59,62]),(33,[57,60,64])]
    for a,(r,c) in zip(BARS,C):
        b.pat('bass',a,'x-o-x-o-x-o-x-o-',r,104,.2);b.pat('bass',a,'-o-o-o-o-o-o-o-o',r+12,70,.15);b.n('pad',a,c+[c[0]+12],86,3.95);b.pat('kit',a,'x-------x-------' if a else 'x---x---x---x---',36,118);b.pat('kit',a,'----x-------x---',40,110);b.pat('kit',a,'o-x-o-x-o-x-o-x-',42,70)
        for i in range(16): b.n('arp',a+i/4,(c+[c[0]+12])[[0,1,2,3,2,1,2,3][i%8]]+12,74 if a else 50,.2)
    for q,m,d in((6,76,1.4),(7.5,74,.4),(8,72,1.4),(9.5,71,.5),(13.5,76,.5),(14,79,.9),(15,76,.9),(16,81,1.8)): b.n('ld',q,m,90,d)
    [b.n('kit',17+i/4,45-i*2 if i<4 else 40,90+6*i) for i in range(4)];b.n('pad',20,[57,60,64,69,76],96,2);b.n('bass',20,33,110,1.8);b.n('kit',20,[36,49],112)
def m_blue(b):                                                                      # clockwork marimba and pizzicato
    b.ins('mar',12,-20,-.2,.2,90);b.ins('piz',45,-22,.25,.25,90);b.ins('pno',0,-24,0,.25,60);b.ins('kit',40,-27,drum=1);b.ins('cel',42,-26,0,.25,60);b.ins('gl',9,-31,.4,.4,500)
    C=[(48,[60,64,67,71]),(52,[59,64,67,71]),(45,[60,64,69,72]),(41,[60,65,69,72]),(43,[59,62,67,74])]
    for a,(r,c) in zip(BARS,C):
        for i in range(16): b.n('mar',a+i/4,c[[0,2,1,3,2,1,3,2][i%8]],88 if i%4==0 else 62,.2)
        b.pat('piz',a,'x---o-x---x-o---',r,96,.25);b.n('pno',a,[r-12,r]+c[:2],70,3.8)
        if a: b.n('cel',a,r,80,3.9);b.pat('kit',a,'x-o-x-o-x-o-x-o-',44,60);b.pat('kit',a,'x-------x-------',36,88);b.pat('kit',a,'----x-------x-o-',37,82)
    hits(b,'gl',84,80,1);b.n('gl',12.5,88,84,1);b.n('gl',16,91,90,1.5);b.n('pno',20,[36,48,60,64,67,71,76],88,2);b.n('gl',20,96,80,2);b.n('mar',20,[72,76,79],90,1)
def m_comic(b):                                                                     # big-band caper
    b.ins('kit',0,-19,drum=1);b.ins('bass',32,-19);b.ins('brs',61,-19,-.1,.2,120);b.ins('sax',67,-22,.3,.15,80);b.ins('gtr',27,-27,-.4,.2,200)
    sw=.07;W=[40,43,45,46,47,46,45,43]
    for a in BARS:
        t=5 if a==8 else 0
        for i in range(8): b.n('bass',a+i/2+(sw if i%2 else 0),W[i]+t,104,.4)
        b.pat('kit',a,'x-x-x-x-x-x-x-x-',51 if a else 42,78,.1,0);b.pat('kit',a,'x-----x-x-------',36,104);b.pat('kit',a,'----x-------x--o',38,108);b.pat('gtr',a,'--x---x---x---x-',[64+t,67+t,70+t],74,.12)
        if a: [b.n('sax',a+q,m+t,104,d) for q,m,d in((0,52,.2),(.5,55,.2),(.75,57,.4),(1.5,58,.2),(2,57,.2),(2.5,55,.4))]
    for q in(0,1,2,3): b.n('brs',q,[52+q,59+q,64+q,68+q,74+q],118,.25)
    for q,s_ in((6,0),(8,5),(10,5),(12.5,7),(13.5,0),(15,3),(16,7)): b.n('brs',q,[52+s_,59+s_,64+s_,68+s_,74+s_],120,.3 if q!=16 else 1.2)
    for i in range(6): b.n('kit',17+i/6,[38,38,45,45,43,41][i],96+4*i)
    b.n('brs',18,[59,64,68,74,76],122,.3);b.n('brs',20,[52,59,64,68,74,79],124,1.4);b.n('bass',20,40,116,1.4);b.n('kit',20,[36,49,38],120)
def m_arcade(b):                                                                    # chip pop
    b.ins('ld',80,-22,.12,.08,200);b.ins('ar',80,-27,-.3,.05,250);b.ins('bass',87,-21,0,.03,45);b.ins('kit',25,-20,drum=1)
    C=[(36,[60,64,67]),(43,[59,62,67]),(45,[60,64,69]),(41,[60,65,69]),(43,[59,62,67])]
    for a,(r,c) in zip(BARS,C):
        for i in range(16): b.n('ar',a+i/4,c[i%3]+12,78,.12)
        b.pat('bass',a,'x-x-x-x-x-x-x-x-',r,104,.18);b.pat('bass',a,'-o---o---o---o--',r+12,76,.12);b.pat('kit',a,'x---x---x---x---',36,110);b.pat('kit',a,'----x-------x-x-',38,100);b.pat('kit',a,'--x---x---x---x-',42,84)
    for q,m,d in((0,72,.4),(1,76,.4),(2,79,.4),(3,84,.7),(4,83,.2),(4.5,79,.2),(5,76,.4),(6,79,.2),(6.5,81,.2),(7,83,.4),(8,84,.4),(8.5,83,.2),(9,79,.6),(10,76,.2),(10.5,79,.2),(11,81,.2),(11.5,79,.2),(12,77,.2),(12.5,84,.8),(13.5,81,.2),(14,84,.2),(14.5,86,.2),(15,88,.4),(16,91,.9),(17,88,.2),(17.5,86,.2)): b.n('ld',q,m,96,d)
    [b.n('ld',18+i/4,m,100,.2) for i,m in enumerate((79,84,88,91,88,91,96,96))];b.n('ld',20,96,100,1);b.n('ar',20,[72,76,79],90,1);b.n('bass',20,36,110,1)
def m_chat(b):                                                                      # sunny lo-fi pluck pop
    b.ins('kal',108,-20,.2,.25,200);b.ins('ep',4,-23,-.25,.2,110);b.ins('bass',33,-20);b.ins('kit',8,-21,drum=1);b.ins('gl',11,-28,.3,.35,300)
    C=[(41,[57,60,64,67]),(40,[55,59,62,67]),(38,[53,57,60,64]),(43,[53,57,59,64]),(36,[55,59,64,67])]
    for a,(r,c) in zip(BARS,C):
        b.pat('ep',a,'x-----x---o-----',c,78,.9);b.pat('bass',a,'x--x----x-x---o-',r-12 if r>40 else r,100,.35);b.pat('kit',a,'x------x--x-----',36,108);b.pat('kit',a,'----x-------x---',39,92);b.pat('kit',a,'o-x-o-x-o-x-o-xo',42,62)
        for i,j in enumerate('0-2-31-2--3-1-2-'):
            if j!='-': b.n('kal',a+i/4,c[int(j)]+12,88,.3)
    for q,m in((6,79),(8,81),(10,83),(13.5,84),(16,88)): b.n('gl',q,m,80,1)
    b.n('ep',20,[48,55,59,64,67],86,2);b.n('kal',20,[72,79,83],94,1);b.n('bass',20,36,104,1.6)
def m_cinema(b):                                                                    # trailer
    b.ins('str',48,-20,0,.45,45);b.ins('lo',43,-22,0,.3,30);b.ins('cho',52,-26,0,.5,150);b.ins('timp',47,-20,0,.35,30);b.ins('tko',116,-19,0,.3,28);b.ins('ost',48,-24,.2,.3,110);b.ins('brs',60,-23,-.1,.4,80)
    C=[(38,[62,65,69]),(34,[62,65,70]),(41,[60,65,69]),(33,[61,64,69]),(38,[62,65,69])]
    for a,(r,c) in zip(BARS,C):
        b.n('str',a,c+[c[0]+12],70+a*2.4,3.9);b.n('lo',a,[r-12,r],88+a,3.9);b.n('cho',a,c,60+a*2.6,3.9)
        if a: [b.n('ost',a+i/2,(r+24,r+31,r+36,r+31)[i%4]-12*(r+24>64),74+a*2,.3) for i in range(8)]
        if a>4: b.n('brs',a,[r+12,r+19],78+a,3.6)
    for q in(0,1,2,3,6,8,10,12.5,13.5,16,18): b.n('tko',q,40,118,.6);b.n('timp',q,38,104,.8)
    for i in range(16): b.n('timp',16.5+i*.09,38 if i<10 else 45,40+4*i,.1)
    b.n('str',20,[50,57,62,66,69,74],108,2);b.n('brs',20,[50,57,62],104,2);b.n('tko',20,38,122);b.n('lo',20,[26,38],110,2)
def m_news(b):                                                                      # 1930s newsreel rag
    b.ins('pno',3,-19,0,.12,60);b.ins('tba',58,-21,.05,.1,40);b.ins('bjo',105,-26,-.35,.1,200);b.ins('cl',71,-24,.3,.2,200);b.ins('tpt',59,-24,-.2,.2,200);b.ins('kit',40,-24,drum=1)
    P=[(36,43,[64,67,72]),(45,40,[61,67,69]),(38,45,[60,66,69]),(43,38,[59,65,67]),(36,43,[64,67,72])]
    for a,(r,f,c) in zip(BARS,P):
        for i in range(4): b.n('tba',a+i,(r,f)[i%2],100,.4);b.n('pno',a+i,(r,f)[i%2],88,.3);b.n('pno',a+i+.5,c,82,.2);b.n('bjo',a+i+.5,[x+0 for x in c],84,.15)
        b.pat('kit',a,'x-x-xxx-x-x-xxx-',38,66);b.pat('kit',a,'x-------x-------',36,86)
        if a: b.pat('kit',a,'---x--x----x--x-',76,60)
    for q,m,d in((0,72,.2),(.25,76,.2),(.5,79,.4),(1,84,.4),(2,83,.2),(2.5,84,.4),(3,88,.8),(4,85,.2),(4.5,81,.2),(5,79,.4),(6,81,.2),(6.5,85,.4),(7,88,.4),(8,86,.2),(8.5,84,.2),(9,81,.6),(10,78,.2),(10.5,81,.4),(11,84,.4),(12,83,.2),(12.5,86,.8),(13.5,79,.3),(14,83,.3),(14.5,86,.3),(15,89,.6),(16,88,.4),(16.5,84,.4),(17,79,.4)): b.n('cl',q,m,96,d)
    hits(b,'tpt',[67,72,76],104,.2);[b.n('tpt',q,m,106,.3) for q,m in((6,[67,73,76]),(8,[66,69,74]),(12.5,[67,71,77]),(16,[67,72,76]))]
    b.n('pno',18,[60,64,67,72],104,.2);b.n('tpt',19.5,[67,71,77],104,.2);b.n('pno',20,[36,48,60,64,67,72,76],112,1);b.n('tpt',20,[72,76,79],110,1);b.n('tba',20,36,112,1);b.n('kit',20,[36,49],100)
def m_vinyl(b):                                                                     # dusty funk
    b.ins('kit',8,-18,drum=1);b.ins('bass',33,-18);b.ins('wah',28,-26,-.4,.1,250);b.ins('ep',4,-23,.25,.2,120);b.ins('str',48,-27,.1,.35,250);b.ins('brs',61,-24,-.15,.15,150)
    for a in BARS:
        t=5 if a in(8,) else 0
        for i,m,d in((0,40,.4),(3,40,.15),(4,52,.15),(6,47,.2),(7,50,.2),(8,40,.3),(10,43,.2),(11,44,.15),(12,45,.3),(14,47,.2),(15,38,.15)): b.n('bass',a+i/4,m+t-(12 if m+t>52 else 0),106 if i%8==0 else 90,d)
        b.pat('kit',a,'x--x--x---x-----',36,112);b.pat('kit',a,'----x--o-o--x---',38,108);b.pat('kit',a,'x-xxx-x-x-xxx-x-',42,72);b.pat('wah',a,'x-xo-xo-x-xo-xox',[64+t,67+t,71+t],82,.08);b.pat('ep',a,'x------x--x-----',[55+t,59+t,62+t,66+t],84,.5)
    for a,m in((6,[71,74]),(10,[72,76]),(14,[71,74])): b.n('str',a,m,84,1.8);b.n('str',a+2,[x+2 for x in m],88,1.6)
    for q in(0,1,2,3,8,12.5,16): b.n('brs',q,[59,62,66,71],114,.22)
    b.n('ep',20,[52,55,59,62,66],98,2);b.n('bass',20,40,114,1.6);b.n('brs',20,[59,62,66,71],112,.4);b.n('kit',20,[36,49],110)
def m_metro(b):                                                                     # commuter house
    b.ins('kit',24,-17,drum=1);b.ins('bass',38,-19);b.ins('pno',0,-21,0,.18,150);b.ins('org',17,-28,-.25,.2,200);b.ins('str',50,-28,.2,.35,250)
    C=[(33,[57,60,64,67]),(29,[57,60,64,65]),(38,[57,60,62,65]),(40,[55,59,62,64]),(33,[57,60,64,67])]
    for a,(r,c) in zip(BARS,C):
        b.pat('kit',a,'x---x---x---x---',36,120);b.pat('kit',a,'----x-------x---',39,100);b.pat('kit',a,'--x---x---x---x-',46,80);b.pat('kit',a,'oo-ooo-ooo-ooo-o',42,56);b.pat('bass',a,'--x-o-x---x-o-x-',r+(12 if r<33 else 0),108,.2);b.pat('pno',a,'x--x--x--x--x-x-',[x+12 for x in c],94,.18);b.pat('org',a,'--x---x---x---x-',c,80,.15)
        if a: b.n('str',a,[c[0]+12,c[2]+12],72,3.9)
    b.n('pno',20,[45,57,69,72,76,79],110,1.8);b.n('bass',20,33,112,1);b.n('kit',20,[36,49],112)
def m_offair(b):                                                                    # 70s station-ident funk: clavinet, organ, flute and brass
    b.ins('kit',8,-18,drum=1);b.ins('bass',33,-18);b.ins('clv',7,-24,-.35,.1,220);b.ins('org',16,-27,.3,.25,180);b.ins('fl',73,-24,.12,.35,300);b.ins('brs',61,-21,-.12,.18,140);b.ins('vib',11,-28,.4,.4,400)
    C=[(38,[60,65,69,72]),(43,[59,65,69,74]),(38,[60,65,69,72]),(46-12,[62,65,69,72]),(45-12,[61,67,70,76])]
    for a,(r,c) in zip(BARS,C):
        for i,k,d in((0,0,.4),(3,0,.15),(4,12,.15),(6,10,.2),(7,12,.2),(8,0,.3),(11,7,.15),(12,10,.3),(14,7,.2)): b.n('bass',a+i/4,r+k,108 if i%8==0 else 90,d)
        b.pat('kit',a,'x-----x--xx-----',36,114);b.pat('kit',a,'----x--o-o--x--o',38,108);b.pat('kit',a,'x-xxx-xxx-xxx-xo',42,74);b.pat('kit',a,'o-o-x-o-o-o-x-o-',54,54);b.pat('clv',a,'x-ox--xo-xo-x-xo',c[:3],86,.09);b.n('org',a,c,72,3.8)
    for q,s_ in((0,0),(1,3),(2,5),(3,7),(6,0),(8,2),(10,0),(12.5,7),(13.5,-2),(16,3),(18,2)): b.n('brs',q,[57+s_,60+s_,65+s_,69+s_],118,.22 if q not in(3,12.5,16) else .7)
    for q,m,d in((3.5,81,.2),(3.75,79,.2),(4,77,.4),(4.5,74,.2),(5,72,.4),(5.5,74,.4),(6.5,77,.2),(7,79,.4),(7.5,81,.4),(8.5,84,.4),(9,81,.4),(9.5,79,.4),(10.5,77,.4),(11,74,.4),(11.75,72,.2),(12,74,.4),(14,77,.4),(14.5,81,.4),(15,84,.4),(15.5,86,.4),(16,88,1.2),(17.5,84,.2),(18.5,81,.4),(19,79,.4),(19.5,76,.4)): b.n('fl',q,m,96,d)
    for i in range(4): b.n('kit',17+i/4,[48,47,45,43][i],96+5*i)
    b.n('org',20,[50,57,60,65,69,76],96,1.3);b.n('brs',20,[57,60,65,69,76],118,.6);b.n('bass',20,38,114,1.3);b.n('kit',20,[36,49],112);b.n('vib',20,[81,84,88],84,1.3)
# ---------------------------------------------------------------- effects
def name(m,f):                                                                      # one call per name word
    for i,q in enumerate((1,2,3)): f(i,q)
L1=(10,11,12.5);L2=(13.5,15,16)
def f_board(m):
    e=[-9,''];nb=[[[-9,''],[q,s]] for s,q in(("I'M",-9),('ABDUL',1),('REHMAN',2),('ZAKA',3))]
    rows=[(r,6,st) for r,st in enumerate(nb)]+[(r+9,10,st) for r,st in enumerate([[e,[6,'CONTENT'],[10,'CLEAN CUTS'],[13.5,'A STORY'],[18,'DM NOW']],[e,[6.4,'STRATEGIST'],[9.75,''],[11,'MAKE A'],[13.25,''],[14.5,'ARC'],[18,'']],[e,[7.8,'AND'],[9.8,''],[12,'VIDEO'],[13.3,''],[15,'MAKES'],[18,'GOT A']],[e,[8.1,'VIDEO'],[9.85,''],[12.5,'TIDY.'],[13.35,''],[15.5,'PEOPLE'],[18.2,'VIDEO']],[e,[8.4,'EDITOR'],[9.9,''],[16,'STAY.'],[18.4,'TO FIX?']]])]+[(40,17,[e,[19,'@abdulrehman.zaka']])]
    for r,n,st in rows:
        for a,z in zip(st,st[1:]):
            if z[0]<0: continue
            for i in range(n):
                s=z[0]+i*.035;ca=(a[1]+' '*20)[i];cz=(z[1]+' '*20)[i]
                if ca==cz and r<9: continue
                if ca==cz==' ' : continue
                k=3+int(jr(r*31+i+s*7)*6)
                for j in range(k): m.fx(f'es-key-{1+int(m.r.integers(18))}',s+(j+.95)*.085,(.30 if j==k-1 else .16)*(1.5 if r<9 else 1)*(.8+.4*m.r.random()),(i/(n-1)-.5)*1.1,1.35+.3*m.r.random(),.05,.2,hp=700)
    name(m,lambda i,q:m.fx('es-latch_1',q+.75,.42,0,1.1));m.fx('soft',5.75,.4,0,.8,mode='peak');m.fx('impact-heavy-firm',6.12,.38);m.fx('chime',0,.40,send=.4,mode='start');m.fx('chime',18,.42,send=.4,mode='start')
    for q in(8.9,13.1,16.6,19.9): m.fx('es-latch_2',q,.36)
def f_neon(m):
    t=np.arange(N)/SR;h=sum(np.sign(np.sin(2*np.pi*60*k*t))*a for k,a in((1,.5),(2,.4)));h=filt(h,[110,2600],'band')*.011*(1+.2*np.sin(2*np.pi*.7*t));m.d[:N]+=h[:,None]
    def on(q,g=1,p=0):
        m.fx('switch',q,.62*g,p,1.05);m.fx('glass',q+.02,.24*g,p,.8,send=.4)
        for d,a in((0,.24),(.14,.16),(.29,.2),(.43,.14)): m.fx('spark',q+d,a*g,p,.55+.25*m.r.random(),.05,hp=900)
    on(0);[on(q,1,p) for q,p in((1,-.2),(2,.2),(3,0))];m.fx('soft',3.2,.22);[on(q) for q in(6,8,10,12.5,13.5,16,18)];[on(q,.6) for q in(7.8,11,15,19)]
    for q in np.arange(10.5,13.5,.5): m.fx('es-latch_3',q,.17,0,1.5)
    for q in np.arange(18.5,21.5,.5): m.fx('es-latch_3',q,.14,0,1.3)
    m.fx('boomw',1,.30);m.fx('boomw',6,.30);m.fx('boomw',18,.36);m.fx('riser',13.5,.2,mode='peak');m.fx('riser',18,.26,mode='peak')
def f_blue(m):
    def draw(q,d,g=.34,p=0,k=0): m.fx('pencil',q,g,p,1.0+.12*(k%3),d*B,.08,'start',takes=3);m.fx('pencil',q+.05,g*.6,p,1.5,d*B*.8,.05,'start',takes=3)
    name(m,lambda i,q:(draw(q,.95,.42,k=i),m.fx('ruler',q+.8,.20,0,1.3,.35),m.fx('es-latch_3',q+1.1,.2,0,1.4)))
    for k,(q,d) in enumerate(((0,.4),(6,1.2),(8,1.2),(10,.9),(11,.9),(12.5,.7),(13.5,.9),(15,.8),(16,.7),(18,.8),(19,.9))): draw(q,d,.38,0,k);m.fx('ruler',q+d,.16,.2,1.2,.3)
    for q in(6,10,13.5,18): m.fx('es-page_1',q-.12,.42,0,1,None,.15,'peak')
    for i in range(4): m.fx('es-latch_1',10+i*.5,.3,-.5+i*.3,1.2)
    for q in(13.95,14.55,14.95,15.6): m.fx('pop',q,.24,0,1.2)
    m.fx('es-stamp_1',20.2,.85);m.fx('impact-heavy-firm',20.2,.4)
def f_comic(m):
    name(m,lambda i,q:(m.fx('punch',q,.72,0,1-.06*i,takes=3),m.fx('impact-heavy-firm',q,.5),m.fx('paper',q,.3,takes=3)))
    m.fx('pop',0,.5);m.fx('boing',3.15,.3)
    for q in(6,8,10,13.5,18): m.fx('es-page_3',q-.15,.4,mode='peak');m.fx('punch',q,.6,takes=3)
    for q in(6.4,8.4,11,15): m.fx('punch',q,.5,takes=3)
    for q in(10.5,11.25,11.75): m.fx('slash',q,.42,-.3,1.15,.3)
    m.fx('slash',12.5,.75,cut=.4);m.fx('crack',12.52,.5);m.fx('soft',14.8,.3,0,.7,mode='peak');m.fx('impact-deep-hard',16,.75);m.fx('crack',16,.5);m.fx('impact-heavy-firm',18,.5);m.fx('pop',18.05,.5);m.fx('paper',19,.55,takes=3);m.fx('pop',19.05,.4)
def f_arcade(m):
    m.fx('select',0,.5);name(m,lambda i,q:(m.fx('jump',q,.34,.3*(i-1),1+.12*i),m.fx('coin',q+.35,.42,0,1+.06*i)))
    for q in(4,5): m.fx('jump',q,.14)
    m.fx('select',6,.5);m.fx('select',8,.5,0,1.12)
    for a in(6.3,8.3): [m.fx('blip',a+j/14,.2,0,1+.05*j,.06,takes=1) for j in range(1,10)]
    for i in range(6): m.fx('punch',10.25+i*.4,.42,-.6+i*.24,1.5,.12,takes=3);m.fx('blip',10.25+i*.4,.26,-.6+i*.24,.8+.1*i)
    m.fx('power',12.5,.45)
    for i in range(9): m.fx('coin',13.6+2.6*(i+.6)/9.2,.30,-.6+i*.15,1+.05*i,.25)
    m.fx('power',16,.5,0,1.12);m.fx('fanfare',18,.5,mode='start')
    for j in range(17): m.fx('blip',19+(j+1)/22,.17,0,1.3,.05)
def f_chat(m):
    M=[(1,'Abdul'),(2,'Rehman'),(3,'Zaka'),(6,'content strategist'),(8,'+ video editor'),(10,'Clean cuts make a video tidy.'),(13.5,'A story arc makes people stay.'),(18,'DM now'),(19,'@abdulrehman.zaka')];pv=0
    m.fx('sent',0,.4);m.fx('bubble',0,.45,takes=3)
    for q,s in M:
        for j in range(1,len(s)+1):
            b=q-1.2+1.05*j/len(s)
            if b>max(pv,.15): m.fx('lap',b,.16+.08*m.r.random(),.15,1.1+.25*m.r.random(),.09)
        pv=q;m.fx('sent',q-.02,.5,.2);m.fx('bubble',q+.03,.55,.2,1 if len(s)<9 else 1.12,takes=3)
    for q in(4.6,9.3,16.6): m.fx('pair',q,.42,-.3,send=.25,mode='start');m.fx('bubble',q,.3,-.3,.85,takes=3)
    for q in(3.9,16.1): m.fx('pluck',q,.5,-.1,1.2)
    m.fx('notif',19.1,.34,send=.3,mode='start')
def f_cinema(m):
    name(m,lambda i,q:(m.fx('impact-deep-hard',q,.62-.03*i),m.fx('boomw',q,.4),m.fx('soft',q+.12,.24,.2*(i-1),.6)))
    m.fx('cinematic-slam-big',0,.42);m.fx('glass',.0,.16,send=.6)
    for q in(6,8,13.5): m.fx('impact-deep-hard',q,.55);m.fx('whoosh-medium-soft',q,.34,0,.8,mode='peak')
    m.fx('whoosh-fast-medium',10,.32,mode='peak');m.fx('whoosh-fast-medium',12.6,.5,mode='peak');m.fx('slash',12.72,.6,0,.8,.4,.35);m.fx('impact-heavy-firm',12.72,.5)
    m.fx('riser-2s-strong',16,.34,mode='peak');m.fx('cinematic-slam-big',16,.62);m.fx('bass-sub-drop-medium',16,.4);m.fx('riser',18,.3,mode='peak');m.fx('cinematic-slam-big',18,.6);m.fx('soft',19.2,.3,0,.6)
def f_news(m):
    name(m,lambda i,q:(m.fx('es-stamp_3',q,.8,0,.85),m.fx('impact-heavy-firm',q,.45),m.fx('lever-1',q+.4,.2)))
    m.fx('es-stamp_1',0,.5);m.fx('shutter',3.3,.6)
    for q in(.4,6.3,6.6,8.1,8.4,12.7,16.2,19.1): m.fx('pencil',q,.30,0,1.25,.24,.06,'start',takes=3)
    m.fx('whoosh-medium-soft',6,.4,mode='peak')
    for q in(10,13.5,18): m.fx('es-page_3',q-.1,.6,mode='peak');m.fx('paper',q+.45,.45,takes=3)
    for q in(11,15,12.5,16,18,19): m.fx('es-stamp_3',q,.62 if q in(11,15,19) else .85,0,.9)
    for q in(10.75,11.25,11.75,12.25): m.fx('slash',q,.22,.2,1.1,.25)
    m.fx('shutter',16.1,.45);m.fx('es-bell_2',20,.3,send=.3)
def f_vinyl(m):
    x=smp('crackle_0')[:N];m.d[:len(x)]+=x*.30
    m.fx('needle',0,.7);name(m,lambda i,q:(m.fx('es-shut_2',q,.38),m.fx('soft',q,.26,0,1.1,mode='peak')))
    for q in(6,10,13.5,18): m.fx('scr',q+.05,.42,0,1.15,mode='peak');m.fx('es-shut_4',q+.4,.4)
    m.fx('es-shut_2',8,.42)
    for q in(10.5,11,11.5): m.fx('es-latch_1',q,.38,0,1.2);m.fx('slash',q,.18,0,1.2,.2)
    m.fx('es-shut_4',12.5,.6);m.fx('soft',15,.26,0,.7);m.fx('es-shut_4',16,.6);m.fx('needle',18.95,.8);m.fx('es-latch_2',18.95,.36);m.fx('es-bell_3',19.2,.16,send=.3)
def f_metro(m):
    m.fx('train',2,.20,cut=2.6,mode='start');m.fx('chime',0,.42,send=.3,mode='start')
    name(m,lambda i,q:(m.fx('whoosh-medium-soft',q-.05,.34,-.3+.3*i,1.1,mode='peak'),m.fx('doors',q+.02,.36,0,1.3,.3),m.fx('pluck',q,.4,0,1+.1*i)))
    for q in(6,8): m.fx('whoosh-medium-soft',q,.36,mode='peak');m.fx('pluck',q+.05,.45);m.fx('es-latch_2',q+.1,.4)
    m.fx('soft',10,.3,mode='peak')
    for i in range(5):                                                                # joints: when the train passes x=130+205i on an io() ease over 2.9 beats
        u=(130+205*i+60)/1200;p=(u/8)**.25 if u<.5 else 1-(2*(1-u))**.25/2;m.fx('es-latch_1',10+2.9*p,.5,-.6+.3*i,.95);m.fx('es-shut_2',10+2.9*p,.3,-.6+.3*i)
    m.fx('impact-heavy-firm',12.5,.45);m.fx('train',14.9,.32,mode='peak',cut=3.2)
    for q in(14.35,14.85,15.35): m.fx('pluck',q,.4,0,1+.12*(q-14))
    m.fx('impact-heavy-firm',16,.5);m.fx('subway',18.6,.22,cut=1.6,mode='peak');m.fx('es-shut_4',18,.55);m.fx('chime',19,.45,send=.3,mode='start');m.fx('doors',19.4,.5)
def f_offair(m):                                                                    # a set being tuned: knob clunk + static on every picture change, mains hum underneath
    r=m.r;t=np.arange(N)/SR
    def snow(q,d,g,pan=0,lead=.012):                                                  # static: band-limited noise, a hard edge and a crackling tail
        n=int((d+lead)*SR);x=filt(r.standard_normal((n,2)),[500,9000],'band');e=np.minimum(np.arange(n)/SR/max(lead,.002),1)*np.exp(-np.maximum(np.arange(n)/SR-lead,0)/(d/3.2));e*=.7+.3*np.sign(np.sin(2*np.pi*59.94*np.arange(n)/SR));i=int(q*B*SR)-int(lead*SR);x=x*e[:,None]*g*[min(1,1-pan),min(1,1+pan)]
        if i<0: x=x[-i:];i=0
        x=x[:len(m.d)-i];m.d[i:i+len(x)]+=x
    end=21.45;w=(t<end*B);h=sum(np.sin(2*np.pi*60*k*t+k)*a for k,a in((1,.5),(2,1),(4,.35),(6,.2)));m.d[:N]+=(h*.010*w)[:,None]+filt(r.standard_normal((N,2)),[1500,7500],'band')*.0055*w[:,None]
    m.fx('switch',0,.8);m.fx('power',0,.16,0,.6);snow(0,.55,.34,lead=.002)
    for i,q in enumerate((1,2,3,6,8,10,13.5,18)): m.fx('lever-1',q,.62,0,.9);m.fx('es-latch_2',q,.55,.15,.85);m.fx('soft',q,.26,(-1)**i*.3,.9,mode='peak');snow(q,.30,.24)
    for q in(6,8,10,13.5,18): m.fx('buzz',q-.18,.20,0,.7,.13,mode='start')               # picture tears just before it rolls
    m.fx('impact-heavy-firm',1,.36);m.fx('impact-heavy-firm',3,.36)
    for q in(6.4,8.4,11,15): m.fx('es-latch_1',q,.42,.2,.9);snow(q,.10,.12,.2)
    for j,q in enumerate((6.25,6.5,6.62,6.87)): m.fx(f'es-key-{3+j}',q,.34,-.2+.1*j)
    m.fx('es-bell_2',7,.16,.3,send=.3);m.fx('spark',7.35,.30,.4);m.fx('shutter',1.12,.5,-.1)
    for q in np.arange(8.25,10,.125): m.fx('es-latch_3',q,.17,.25,1.5,.05)              # projector claw
    for q in np.arange(10.25,12.5,.5): m.fx('slash',q,.36,.5-(q-10)*.4,1.15,.28);m.fx('es-latch_1',q+.12,.26,.5-(q-10)*.4,1.3)
    m.fx('lever-1',12.5,.7);m.fx('es-shut_4',12.5,.6);m.fx('impact-heavy-firm',12.5,.4);snow(12.5,.14,.12)
    for i,q in enumerate((13.95,14.78,15.55)): m.fx('pop',q,.42,-.5+.5*i,.85+.12*i,takes=3)
    m.fx('spark',15.6,.26,.5);m.fx('impact-deep-hard',16,.55);m.fx('es-latch_2',16,.5);snow(16,.24,.2)
    for q in(18.05,18.98,20.0): m.fx('es-bell_3',q,.20,.1,1,.42,.25)
    m.fx('es-stamp_1',19,.5);snow(19,.12,.14)
    m.fx('switch',end,.85);m.fx('bass-sub-drop-medium',end,.26,cut=.45);i=int(end*B*SR);n=N-i;z=np.arange(n)/SR;m.d[i:N]+=(np.sin(2*np.pi*(2600*z*np.exp(-z*6)))*np.exp(-z*16)*.10)[:,None];snow(end,.10,.2)
S={'v_offair':(m_offair,f_offair,0),'s1_board':(m_board,f_board,0),'s2_neon':(m_neon,f_neon,0),'s3_blueprint':(m_blue,f_blue,0),'s4_comic':(m_comic,f_comic,0),'s5_arcade':(m_arcade,f_arcade,0),'s6_chat':(m_chat,f_chat,0),'s7_cinema':(m_cinema,f_cinema,0),'s8_newspaper':(m_news,f_news,0),'s9_vinyl':(m_vinyl,f_vinyl,0),'s10_metro':(m_metro,f_metro,0)}
def lufs(p): return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',subprocess.run(['ffmpeg','-hide_banner','-i',p,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr)[-1])
def wav(p,y): subprocess.run(['ffmpeg','-v','error','-y','-f','f64le','-ar',str(SR),'-ac','2','-i','-','-c:a','pcm_f32le',p],input=y.astype('<f8').tobytes(),check=True)
def go(k):
    mf,ff,_=S[k];bd=Band(7);mf(bd);M=bd.render(k);m=Mix(5);ff(m);X=room(m,.3)
    if k=='s9_vinyl': M=filt(M,9500,'low');M=np.tanh(M*2.2)/2.0
    if k.startswith('v_'):                                                           # through a small television speaker, off a tired tape: wow, flutter, soft clipping; the picture tears pull the pitch down
        t=np.arange(N)/SR;w=.0011*np.sin(2*np.pi*.8*t)+.00016*np.sin(2*np.pi*7.3*t)
        for q in(0,6,8,10,13.5,18): u=np.maximum(t/B-q,0)*B;w=w+.010*(t/B>=q)*u/.05*np.exp(1-u/.05)*.6
        off=np.clip((t/B-21.45)*B,0,None);w=w+off**2*1.6;p=np.clip((t-w)*SR,0,N-1);M=np.stack([np.interp(p,np.arange(N),M[:N,c]) for c in(0,1)],1);M=np.tanh(filt(filt(M,85,'high'),7800,'low')*2.4)/2.2;M=.6*M+.4*M.mean(1,keepdims=True);M*=np.where(off>0,np.exp(-off/.05),1)[:,None]
    M*=.115/np.sqrt((M**2).mean());h=int(.004*SR);e=np.abs(X[:N]).max(1);e=np.maximum.reduceat(e,np.arange(0,N,h));g=[];v=0                            # music dips under each effect
    for q in e: v=max(q,v*math.exp(-.004/.13));g.append(1-.5*min(1,v/.55))
    g=np.interp(np.arange(N),np.arange(len(g))*h,g);Y=M*g[:,None]+X*.95;Y[-int(.35*SR):]*=np.linspace(1,0,int(.35*SR))[:,None]**1.5
    t=f'{TMP}/{k}_raw.wav';o=f'output/{k}.wav';G=1.
    for _ in range(3):
        wav(t,np.tanh(Y*G*.9)/.9);subprocess.run(['ffmpeg','-v','error','-y','-i',t,'-af','aresample=192000,alimiter=limit=0.76:attack=2:release=70:level=false,aresample=48000','-c:a','pcm_s24le',o],check=True);l=lufs(o);G*=10**((-14-l)/20)
    y=np.abs(load(o)[:N]).max(1);q=SR//120;json.dump([round(float(v),3) for v in y[:len(y)//q*q].reshape(-1,q).max(1)],open(f'output/{k}.env.json','w'))
    r=lambda z:20*np.log10(np.sqrt((z**2).mean())+1e-9);return f'{k}: {lufs(o):.1f} LUFS peak {20*np.log10(y.max()):.1f} dB  sfx-music {r(X[:N])-r(M*g[:,None]):+.1f} dB  crest {20*np.log10(y.max())-r(y):.1f}'
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex: [print(s,flush=True) for s in ex.map(go,sys.argv[1:] or S)]
