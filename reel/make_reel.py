"""Vertical reel: trim, reframe, transitions, kinetic captions.
usage: make_reel.py SOURCE.mp4 OUT.mp4 [--frames N,N,... --sheet out.jpg]"""
import sys, subprocess, math, argparse
from concurrent.futures import ThreadPoolExecutor
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
cv2.setNumThreads(1)
ap=argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('out')
ap.add_argument('--frames'); ap.add_argument('--sheet'); a=ap.parse_args()
W,H=1080,1920; FPS=30000/1001; SR=48000
FONT='/usr/share/fonts/truetype/liberation/LiberationSans-BoldItalic.ttf'

# source in/out (s), framing scale (1 = full height), transition INTO the shot
SHOTS=[(10.94,11.97,1.00,None),(11.99,13.60,1.24,'zoom'),(13.60,16.09,1.00,'whipL'),
 (16.35,18.22,1.22,'leak'),(18.92,20.24,1.00,'spin'),(20.24,22.28,1.26,'zoom'),
 (22.46,25.00,1.00,'whipR'),(25.06,26.12,1.22,'glitch'),(26.40,27.47,1.00,'whipU'),
 (27.50,29.39,1.24,'leak'),(29.79,31.06,1.00,'zoom'),(31.06,33.40,1.26,'spin')]
# (top, big, bottom) each a list of (word, source start time)
B=[([('If',10.95),("you're",11.04)],[('here',11.28),('right',11.48),('now,',11.72)],[]),
 ([('it',12.02),('means',12.10),('that',12.28),("you're",12.46)],[('curious',12.60)],[('or',12.94),('intrigued',13.18)]),
 ([('about',13.62),('either',13.96)],[('growing',14.38)],[('your',14.84),('existing',15.02)]),
 ([],[('coaching',15.28),('practice',15.58)],[]),
 ([('or',16.37)],[('starting',16.44),('one',16.78)],[]),
 ([('and',17.04),('that',17.26)],[('tells',17.44),('me',17.68)],[('something.',17.84)]),
 ([('You',18.92),('and',19.08),('I',19.16),('have',19.28)],[('something',19.40)],[('in',19.68),('common',19.86)]),
 ([('and',20.26),('that',20.36),('is',20.54),('that',20.76),('you',21.16),('like',21.40),('to',21.62)],[('help',21.76),('people,',21.90)],[]),
 ([('that',22.48),('you',22.62),('want',22.78),('to',22.87)],[('help',22.94),('people',23.18)],[]),
 ([('have',23.42)],[('better',23.62),('results,',23.94)],[]),
 ([],[('better',24.40),('performance,',24.52)],[]),
 ([('maybe',25.08),('in',25.28),('their',25.58)],[('business,',25.68)],[]),
 ([('maybe',26.42),('in',26.58),('their',26.76)],[('health',26.84),('and',27.02),('fitness,',27.16)],[]),
 ([('maybe',27.52),('in',27.66),('their',27.80)],[('relationship',27.88)],[]),
 ([('or',28.36),('in',28.54),('their',28.62)],[('parenting',28.70),('style.',28.96)],[]),
 ([],[('Ultimately,',29.81)],[]),
 ([('what',30.28),('you',30.36),('want',30.50),('to',30.59),('do',30.68),('is',30.88)],[('help',31.10),('people',31.28)],[]),
 ([('have',31.52),('a',31.78)],[('better',31.96),('quality',32.28)],[('of',32.80),('life.',32.96)])]

F=lambda t:int(round(t*FPS))
shots=[];o=0
for s,e,z,tr in SHOTS:
    n=F(e)-F(s); shots.append(dict(f0=F(s),n=n,o=o,z=z,tr=tr)); o+=n
TOTAL=o
def tl(t):
    """source time -> timeline frame (float)"""
    f=t*FPS
    for s in shots:
        if s['f0']-1<=f<s['f0']+s['n']: return s['o']+f-s['f0']
    raise ValueError(t)

# ---------- decode the needed source range
g0=shots[0]['f0']; g1=shots[-1]['f0']+shots[-1]['n']
raw=subprocess.run(['ffmpeg','-v','error','-i',a.src,'-vf',f'trim=start_frame={g0}:end_frame={g1},setpts=PTS-STARTPTS','-fps_mode','passthrough','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE,check=True).stdout
SRC=np.frombuffer(raw,np.uint8).reshape(-1,1080,1920,3); assert len(SRC)==g1-g0,(len(SRC),g1-g0)

# ---------- horizontal framing: head position per shot, from skin tones
def headx(fr):
    c=cv2.cvtColor(fr[40:440:4,500:1400:4],cv2.COLOR_BGR2YCrCb)
    m=(c[...,1]>142)&(c[...,2]<122)&(c[...,0]>60)
    return 500+4*np.median(np.nonzero(m)[1]) if m.sum()>50 else np.nan
for s in shots:
    s['cx']=float(np.nanmedian([headx(SRC[s['f0']-g0+i]) for i in range(0,s['n'],4)]))

# ---------- camera
OUT_N,IN_N=4,8
def view(fr,cx,z,dx=0,dy=0,rot=0,sc=1,border=cv2.BORDER_REFLECT_101):
    """source frame -> 1080x1920; dx,dy in output px, rot deg, sc extra zoom about frame centre"""
    k=H/1080*z*sc; cy=540/z+(18 if z>1 else 0)      # keeps the headroom when punched in
    c,s=math.cos(math.radians(rot))*k,math.sin(math.radians(rot))*k
    M=np.float32([[c,-s,W/2+dx-c*cx+s*cy],[s,c,H/2+dy-s*cx-c*cy]])
    return cv2.warpAffine(fr,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=border)
def pose(kind,p,side):
    """p: 0 at rest .. 1 at the cut. side -1 outgoing, +1 incoming"""
    e=p**2.6
    if kind=='zoom': return dict(sc=1+(1.1 if side<0 else .75)*e)
    if kind=='whipL': return dict(dx=(-1 if side<0 else 1)*1250*e)
    if kind=='whipR': return dict(dx=(1 if side<0 else -1)*1250*e)
    if kind=='whipU': return dict(dy=(-1 if side<0 else 1)*1500*e)
    if kind=='spin': return dict(rot=(1 if side<0 else -1)*38*e,sc=1+.75*e)
    if kind=='leak': return dict(sc=1+.18*e)
    if kind=='glitch': return dict(sc=1+.10*e)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def transition(fr,s,z,kind,p0,p1,side,seed):
    n=1 if kind=='glitch' else 14
    acc=np.zeros((H,W,3),np.float32)
    bd=cv2.BORDER_REPLICATE if kind=='whipU' else cv2.BORDER_REFLECT_101   # no mirrored second head
    for q in np.linspace(p0,p1,n): acc+=view(fr,s['cx'],z,border=bd,**pose(kind,q,side))
    im=acc/n; p=(p0+p1)/2
    if kind.startswith('whip'):                                  # fill gaps between blur samples
        a0,a1=pose(kind,p0,side),pose(kind,p1,side); v='dy' if kind=='whipU' else 'dx'
        st=max(1,int(1.5*abs(a1[v]-a0[v])/n)); im=cv2.blur(im,(1,st) if v=='dy' else (st,1))
    ca=int(round({'glitch':34,'zoom':14,'spin':14,'leak':8}.get(kind,18)*p))   # colour split
    if ca:
        ax=0 if kind=='whipU' else 1
        ix=np.arange(im.shape[ax]); lo,hi=np.clip(ix-ca,0,ix[-1]),np.clip(ix+ca,0,ix[-1])
        im=np.dstack([np.take(im[...,0],lo,ax),im[...,1],np.take(im[...,2],hi,ax)])
    if kind=='glitch':
        r=np.random.default_rng(seed); y=0
        while y<H:
            h=int(r.integers(24,170))
            if r.random()<.6: im[y:y+h]=np.roll(im[y:y+h],int(r.normal(0,150)*p),1)
            y+=h
        for _ in range(int(7*p)):
            y=int(r.integers(0,H-40)); im[y:y+int(r.integers(4,22))]*=np.float32([1.2,1.9,2.1])
    if kind=='leak':          # warm light leak sweeping across
        pos=(1-p)*.55*W if side<0 else W-(1-p)*.75*W
        d=np.abs(xx+.35*(yy-H/2)-pos)/(W*.55)
        L=np.exp(-d*d*2.2)[...,None]*p**1.1
        im=255-(255-np.clip(im,0,255))*(1-L*np.float32([.30,.68,1.0]))
    # flash: exposure push + bloom, then a one-frame white hit right at the cut
    f={'zoom':1,'spin':.8,'leak':.6,'glitch':.45}.get(kind,.5)
    im=np.clip(im,0,255); sm=cv2.resize(im,(W//8,H//8),interpolation=cv2.INTER_AREA)
    bl=cv2.resize(cv2.GaussianBlur(np.clip(sm-70,0,None),(0,0),14),(W,H))
    im=np.clip(im*(1+1.5*f*p**2)+bl*(1.6*f*p**2),0,255)
    return 255-(255-im)*(1-.80*f*p**5*np.float32([.90,.97,1.0]))

def picture(t):
    i=next(i for i,s in enumerate(shots) if s['o']<=t<s['o']+s['n']); s=shots[i]; k=t-s['o']
    fr=SRC[s['f0']-g0+k]; z=s['z']*(1+.035*k/s['n'])
    if s['tr'] and k<IN_N: im=transition(fr,s,z,s['tr'],1-k/IN_N,1-(k+1)/IN_N,1,t)
    elif i+1<len(shots) and s['n']-k<=OUT_N:
        j=OUT_N-(s['n']-k); im=transition(fr,s,z,shots[i+1]['tr'],j/OUT_N,(j+1)/OUT_N,-1,t)
    else: im=view(fr,s['cx'],z).astype(np.float32)
    return im

# ---------- captions
SMALL,BIG,MAXW,YC=62,132,930,1335
def runs(words,size,track,space):
    f=ImageFont.truetype(FONT,size); x=0; out=[]
    for w,t in words:
        gx=[]; cur=x
        for n,c in enumerate(w):
            gx.append((c,cur)); nxt=f.getlength(w[n:n+2])-f.getlength(w[n+1:n+2]) if n+1<len(w) else f.getlength(c)
            cur+=nxt+track*size
        out.append((gx,t,x,cur)); x=cur+space*size
    return f,out,out[-1][3] if out else 0
def fit(words,size,track,space):
    while words and runs(words,size,track,space)[2]>MAXW: size-=2
    return size
blocks=[]
def grad(x0,x1):
    u=np.clip((np.arange(W)-x0)/max(1,x1-x0),0,1)
    return np.stack([np.interp(u,[0,.5,1],v) for v in ((62,140,72),(208,250,176),(234,255,218))],-1).astype(np.float32)
for top,big,bot in B:
    bs=fit(big,BIG,-.055,.23); rb=runs(big,bs,-.055,.23); rt=runs(top,SMALL,-.02,.42); ro=runs(bot,SMALL,-.02,.42)
    w=max(rb[2],rt[2],ro[2]); R=W/2+w/2; items=[]
    base=YC+bs*.36
    for (f,rs,tot),y,gold in ((rt,base-bs*.86,0),(rb,base,1),(ro,base+SMALL*1.06,0)):
        x0=R-tot
        for gx,t,_,_ in rs:
            m=Image.new('L',(W,H)); d=ImageDraw.Draw(m)
            for c,x in gx: d.text((x0+x,y),c,font=f,fill=255,anchor='ls')
            y0,y1=int(y-f.size*1.3),int(y+f.size*.9)           # strip holding this word
            A=np.asarray(m.crop((0,y0,W,y1)),np.float32)/255
            G=.75*cv2.GaussianBlur(A,(0,0),7)+.75*cv2.GaussianBlur(A,(0,0),20)
            col=grad(x0,R)[None] if gold else np.float32([[[255,255,255]]])
            gc=np.float32([40,190,235]) if gold else np.float32([255,250,245])
            items.append((tl(t),y0,A,np.clip(G*(.62 if gold else .42),0,1),col,gc))
    blocks.append(items)
starts=[it[0][0]-1 for it in blocks]
last=[max(i[0] for i in it) for it in blocks]
ends=[min(starts[i+1] if i+1<len(blocks) else TOTAL,last[i]+26) for i in range(len(blocks))]
def captions(im,t):
    for i,items in enumerate(blocks):
        if not(starts[i]<=t<ends[i]): continue
        for t0,y0,A,G,col,gc in items:
            p=(t-t0+2)/6
            if p<=0: continue
            p=min(p,1); e=1-(1-p)**2; dy=int(round((1-e)*18))
            a_,g_=A,G
            if p<1: a_=cv2.GaussianBlur(A,(0,0),.1+6*(1-e))
            y=y0+dy; r=im[y:y+A.shape[0]]
            r[:]=255-(255-r)*(1-(g_*e*e)[...,None]*(gc/255))     # glow: screen
            al=(a_*e)[...,None]; r[:]=r*(1-al)+col*al
    return im
def frame(t):
    return np.clip(captions(np.clip(picture(t),0,255),t),0,255).astype(np.uint8)

print('frames',TOTAL,'dur %.2f'%(TOTAL/FPS),'cuts',[s['o'] for s in shots],'cx',[round(s['cx']) for s in shots])
if a.frames:
    fs=range(0,TOTAL,int(a.frames[1:])) if a.frames[0]=='/' else [int(x) for x in a.frames.split(',')]
    with ThreadPoolExecutor(4) as ex: ims=list(ex.map(lambda t:cv2.resize(frame(t),(270,480),interpolation=cv2.INTER_AREA),fs))
    while len(ims)%8: ims.append(np.zeros_like(ims[0]))
    cv2.imwrite(a.sheet,np.vstack([np.hstack(ims[i:i+8]) for i in range(0,len(ims),8)])); sys.exit()

# ---------- audio: same cuts, 6 ms fades at joins, loudness for social
pcm=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',a.src,'-vn','-ac','2','-ar',str(SR),'-f','f32le','-'],stdout=subprocess.PIPE,check=True).stdout,np.float32).reshape(-1,2)
aud=np.zeros((round(TOTAL/FPS*SR),2),np.float32); nf=288
for s in shots:
    x0=round(s['f0']/FPS*SR); o0=round(s['o']/FPS*SR); n=round((s['o']+s['n'])/FPS*SR)-o0
    x=pcm[x0:x0+n].copy(); r=np.linspace(0,1,nf)[:,None]; x[:nf]*=r; x[-nf:]*=r[::-1]; aud[o0:o0+len(x)]+=x
wav=a.out+'.f32'; aud.tofile(wav)
inp=['-f','f32le','-ar',str(SR),'-ac','2','-i',wav]
import json,os
ln='loudnorm=I=-14:TP=-1.5:LRA=11'
j=subprocess.run(['ffmpeg','-hide_banner',*inp,'-af',ln+':print_format=json','-f','null','-'],capture_output=True,text=True).stderr
m=json.loads(j[j.rindex('{'):j.rindex('}')+1])
af=ln+f":measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}"
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30000/1001','-i','-',*inp,
 '-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-af',af,'-ar',str(SR),'-c:v','libx264','-preset','fast','-crf','16','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
 '-c:a','aac','-b:a','256k','-movflags','+faststart',a.out],stdin=subprocess.PIPE)
with ThreadPoolExecutor(4) as ex:
    for i in range(0,TOTAL,16):
        for im in ex.map(frame,range(i,min(TOTAL,i+16))): p.stdin.write(im.tobytes())
p.stdin.close(); assert p.wait()==0; os.remove(wav)
