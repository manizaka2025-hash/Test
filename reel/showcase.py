"""One 'Before' card, three 'After' styles in turn: docu -> captions -> modern.
usage: showcase.py SOURCE.mp4 DOCU.mp4 CAPTIONS.mp4 MODERN.mp4 --scores 'a|b|c' [--frames 1,2 --stills DIR | --range 0:500 --out PART.mkv]"""
import argparse,os,re,subprocess
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
ap=argparse.ArgumentParser(); [ap.add_argument(x) for x in('src','docu','capt','modern')]
ap.add_argument('--scores',default='?|?|?'); ap.add_argument('--frames'); ap.add_argument('--stills'); ap.add_argument('--range'); ap.add_argument('--avatar'); ap.add_argument('--name',default=''); ap.add_argument('--out'); a=ap.parse_args()
HERE=os.path.dirname(os.path.abspath(__file__)); FONT=HERE+'/assets/fonts/Inter-ExtraBold.ttf'
# Measured on a tall phone: Reels fills the screen height and trims ~48 px off each side; tabs end at y~215,
# action buttons start at x~920 below y~1200. All content stays in x 65-920; the next card peeks at the trimmed edge.
W,H=1080,1920; BX,BY,BW,BH,BR=65,684,333,590,24          # before card: unchanged place and size
AW,AH,AR=554,985,34; AX,AY=BX+BW-round(BW*.10),486       # after card covers 10% of the before card
PX=W-48-round(AW*.11)                                        # next card: 10% of it shows at the right edge
FADE,SLIDE0,TR=16,6,28                                    # card fades 16 f; next one slides from f6 to f28
CLIPS=[dict(f=a.docu,name='Doc style',n=636,cut=629,dark=1),dict(f=a.capt,name='Captions',n=616,cut=616,dark=0),dict(f=a.modern,name='Modern',n=644,cut=644,dark=1)]
o=0
for c,s in zip(CLIPS,a.scores.split('|')): c['o']=o; c['score']=s; o+=c['cut']+TR
TOTAL=o-TR
F=lambda s:int(round(s*30000/1001))
m=re.search(r'^SHOTS=\[(.*?)\]\s*$',open(HERE+'/make_reel.py').read(),re.S|re.M).group(1)
SH=[(F(float(x)),F(float(y))) for x,y in re.findall(r'\(\s*(\d+\.\d+)\s*,\s*(\d+\.\d+)',m)]; RAWMAP=[f for s,e in SH for f in range(s,e)]
ease=lambda p:1-(1-min(max(p,0),1))**3
io=lambda p:(lambda q:q*q*(3-2*q))(min(max(p,0),1))
def rr(size,r,k=4):
    m=Image.new('L',(size[0]*k,size[1]*k)); ImageDraw.Draw(m).rounded_rectangle((0,0,size[0]*k-1,size[1]*k-1),r*k,fill=255); return m.resize(size,Image.LANCZOS)
class Clip:
    """frames of one video at card size, in order; random access only for stills"""
    def __init__(s,f,vf,w,h): s.f,s.vf,s.w,s.h=f,vf,w,h; s.p=None; s.i=-1; s.im=None; s.c={}
    def cmd(s,pre=''): return ['ffmpeg','-v','error','-i',s.f,'-vf',f'{pre}{s.vf}scale={s.w}:{s.h}:flags=lanczos:in_color_matrix=bt709','-fps_mode','passthrough','-f','rawvideo','-pix_fmt','rgb24','-']
    def get(s,n):
        if a.frames:
            if n not in s.c: s.c[n]=Image.frombytes('RGB',(s.w,s.h),subprocess.run(s.cmd(f"select='eq(n,{n})',"),stdout=-1,check=True).stdout[:s.w*s.h*3])
            return s.c[n]
        if n<s.i: s.p.kill(); s.p.wait(); s.p=None; s.i=-1
        if s.p is None: s.p=subprocess.Popen(s.cmd(),stdout=-1)
        while s.i<n:
            b=s.p.stdout.read(s.w*s.h*3)
            if len(b)<s.w*s.h*3: break
            s.i+=1; s.im=Image.frombytes('RGB',(s.w,s.h),b)
        return s.im
RAW,RAW0=[Clip(a.src,'crop=608:1078:656:0,',BW,BH) for _ in(0,1)]
for c in CLIPS: c['v']=Clip(c['f'],'fps=30000/1001,' if c is CLIPS[2] else '',AW,AH)
def shadow(w,h,r,alpha):
    p=80; s=Image.new('L',(w+2*p,h+2*p)); s.paste(rr((w,h),r),(p,p+16)); return p,s.filter(ImageFilter.GaussianBlur(24)).point(lambda v:int(v*alpha))
MB,MA=rr((BW,BH),BR),rr((AW,AH),AR); SB,SA=shadow(BW,BH,BR,.5),shadow(AW,AH,AR,.62)
def text(txt,cap,tr=-.035,k=4):
    f=ImageFont.truetype(FONT,400); f=ImageFont.truetype(FONT,int(cap*k*400/-f.getbbox('B',anchor='ls')[1])); t=tr*f.size
    w=sum(f.getlength(c)+t for c in txt)-t; m=Image.new('L',(int(w+8*k),int(cap*1.6*k))); d=ImageDraw.Draw(m); x=4*k
    for c in txt: d.text((x,cap*1.2*k),c,font=f,fill=255,anchor='ls'); x+=f.getlength(c)+t
    return m.resize((m.width//k,m.height//k),Image.LANCZOS)
L1,L2=text('Before',62),text('After',80)
HD=None
if a.avatar:                                              # creator header: round photo + name, centred at the top
    D=88; g=Image.open(a.avatar).convert('RGB'); q=min(g.size); g=g.crop(((g.width-q)//2,(g.height-q)//2,(g.width+q)//2,(g.height+q)//2)).resize((D,D),Image.LANCZOS); HD=(g,rr((D,D),D//2),text(a.name,31,-.02))
def header(im,ink,y=252):
    g,mk,n=HD; x=(W-D-18-n.width)//2; put(im,g,x,y,mk); put(im,ink,x+D+18,int(y+D/2+31/2-31*1.2),n)
def pill(c):
    """style name + score, straddling the bottom edge of the card"""
    n,s=text(c['name'],24,-.015),text(c['score'],28,-.01); w=34+n.width+30+s.width+34; h=84
    p=Image.new('RGBA',(w,h)); p.paste((255,196,32,255),(0,0),rr((w,h),h//2)); x=34+n.width+15
    p.paste((20,20,24,255),(34,h//2+24//2-int(24*1.2)),n); ImageDraw.Draw(p).rectangle((x-1,26,x+1,h-27),fill=(20,20,24,110)); p.paste((20,20,24,255),(x+15,h//2+28//2-int(28*1.2)),s); return p
for c in CLIPS: c['pill']=pill(c)
def put(im,src,x,y,mask,al=1): im.paste(src,(int(round(x)),y),mask if al>=1 else mask.point(lambda v:int(v*al)))
def card(im,c,n,x,al=1,score=1,dim=0):
    p,s=SA; put(im,(0,0,0),x-p,AY-p,s,al); f=c['v'].get(n)
    if dim: f=Image.blend(f,Image.new('RGB',f.size,(13,14,18)),dim)
    put(im,(70,71,77),x-2,AY-2,ME,al); put(im,f,x,AY,MA,al)
    if score>0: q=c['pill']; put(im,q.convert('RGB'),x+(AW-q.width)/2,AY+AH-46+int((1-score)*22),q.getchannel('A'),al*score)
ME=rr((AW+4,AH+4),AR+2)
def frame(t):
    i=max(j for j,c in enumerate(CLIPS) if c['o']<=t); c=CLIPS[i]; k=t-c['o']; nx=CLIPS[i+1] if i<2 else None; q=k-c['cut']      # q>=0: changing over
    d=c['dark'] if q<0 or not nx else c['dark']+(nx['dark']-c['dark'])*io(q/TR)
    mix=lambda l,dk:tuple(int(l+(v-l)*d) for v in dk); im=Image.new('RGB',(W,H),mix(238,(13,14,18))); ink=(int(255*io((d-.42)/.16)),)*3                 # labels flip quickly so they stay readable
    p,s=SB; put(im,(0,0,0),BX-p,BY-p,s); put(im,mix(238,(52,53,58)),BX-2,BY-2,rr((BW+4,BH+4),BR+2)); rf=RAW.get(RAWMAP[min(k if q<0 else c['cut']-1,615)])
    if q>=0: rf=Image.blend(rf,RAW0.get(RAWMAP[0]),io((q-8)/14))      # dissolve back to the first frame
    put(im,rf,BX,BY,MB)
    put(im,ink,(BX+AX)/2-L1.width/2-4,BY-34-74,L1); put(im,ink,AX+AW/2-L2.width/2,AY-34-96,L2)
    if HD: header(im,ink)
    if q<0:
        if nx: card(im,nx,0,PX,score=0,dim=.35*io(k/12) if i else .35)
        card(im,c,min(k,c['n']-1),AX,score=ease((k-4)/12))
    else:
        if q<FADE: card(im,c,c['cut']-1,AX,1-io(q/FADE))
        if i==0: card(im,CLIPS[2],0,W+30+(PX-W-30)*io((q-SLIDE0)/(TR-SLIDE0)),score=0)
        card(im,nx,0,PX+(AX-PX)*io((q-SLIDE0)/(TR-SLIDE0)),score=0,dim=.35*(1-io(q/14)))
    return im
if a.frames:
    os.makedirs(a.stills,exist_ok=True)
    for t in map(int,a.frames.split(',')): frame(t).save(f'{a.stills}/{t:05d}.png')
if a.range:
    s0,s1=map(int,a.range.split(':')); s1=min(s1,TOTAL)
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30000/1001','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','ultrafast','-crf','10',a.out],stdin=-1)
    for t in range(s0,s1): p.stdin.write(frame(t).tobytes())
    p.stdin.close(); assert p.wait()==0
print('total',TOTAL,'%.1fs'%(TOTAL*1001/30000),[c['o'] for c in CLIPS])
