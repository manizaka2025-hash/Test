"""Variation 3: bold stacked captions that slide in, some behind the speaker, plus one-word italics.
usage: make_pop.py SOURCE.mp4 AUDIO_FROM.mp4 MATTE_DIR OUT.mp4 [--frames a,b --sheet x.jpg]"""
import argparse,subprocess,math,os,sys,json
from concurrent.futures import ThreadPoolExecutor
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
from vintage import fbm
cv2.setNumThreads(1); W,H=1080,1920
ap=argparse.ArgumentParser(); [ap.add_argument(x) for x in('src','aud','matte','out')]; ap.add_argument('--frames'); ap.add_argument('--sheet'); a=ap.parse_args()
FPS=30000/1001; F=lambda t:int(round(t*FPS)); LS='/usr/share/fonts/truetype/liberation/LiberationSans-'
# in, out, zoom (1 = source height fills the frame), head x, transition into shot
SH=[(10.94,11.97,.80,968,None),(11.99,13.60,1.06,960,'zoom'),(13.60,16.09,.80,944,'whip'),(16.35,18.22,1.04,968,'flash'),(18.92,20.24,.80,956,'zoom'),(20.24,22.28,1.10,938,'flash'),
 (22.46,25.00,.80,952,'whip'),(25.06,26.12,1.06,954,'zoom'),(26.40,27.47,.98,942,'whip'),(27.50,29.39,1.08,932,'flash'),(29.79,31.06,.80,948,'zoom'),(31.06,33.40,.84,976,'whip')]
shots=[];o=0
for s,e,z,cx,tr in SH: shots.append(dict(f0=F(s),n=F(e)-F(s),o=o,z=z,cx=cx,tr=tr)); o+=F(e)-F(s)
TOTAL=o
def tl(t):
    for s in shots:
        if s['f0']-1<=t*FPS<s['f0']+s['n']: return s['o']+t*FPS-s['f0']
    raise ValueError(t)
# ------------------------------------------------------------ captions
NOISE=fbm(H,W*2,21,7,5); NOISE=np.clip((NOISE-.30)/.40,0,1)[...,None]
PAL=dict(y=(np.float32([0,140,250]),np.float32([20,236,255])),m=(np.float32([200,8,236]),np.float32([250,120,250])),w=(np.float32([255,255,255]),)*2)
def sprite(text,size,col,ital=False,shear=0,light=False):
    f=ImageFont.truetype(LS+({(0,0):'Bold',(1,0):'BoldItalic',(1,1):'Italic',(0,1):'Regular'}[(int(ital),int(light))])+'.ttf',size); tr=(-.075 if not light else -.02)*size
    if not light: 
        while f.getlength(text)+tr*len(text)>930: size-=4; f=f.font_variant(size=size); tr=-.075*size
    w=int(f.getlength(text)+tr*(len(text)-1)); pad=60; L=Image.new('L',(w+2*pad+int(size*.4),int(size*1.35)+2*pad)); d=ImageDraw.Draw(L); x=pad; y=pad+size
    for i,c in enumerate(text):
        d.text((x,y),c,font=f,fill=255,anchor='ls') if tr>=0 else L.paste(255,(0,0),_g(L.size,c,f,x,y))
        x+=(f.getlength(text[i:i+2])-f.getlength(text[i+1:i+2]) if i+1<len(text) else 0)+tr
    A=np.asarray(L,np.float32)/255
    if shear: A=cv2.warpAffine(A,np.float32([[1,-shear,shear*y],[0,1,0]]),(A.shape[1],A.shape[0]))
    n=NOISE[300:300+A.shape[0],200:200+A.shape[1]]; c0,c1=PAL[col]; C=c0*(1-n)+c1*n
    if col!='w':                                              # rounded bevel so it reads as a solid object
        b=cv2.GaussianBlur(A,(0,0),5); e=(np.roll(b,(3,3),(0,1))-np.roll(b,(-3,-3),(0,1)))[...,None]; C=np.clip(C+e*150,0,255)
    return dict(a=A,c=C.astype(np.float32),px=pad,base=y,w=w,size=size)
def _g(sz,c,f,x,y):
    m=Image.new('L',sz); ImageDraw.Draw(m).text((x,y),c,font=f,fill=255,anchor='ls'); return m
EV=[]; BL=[]
def hero(end,items,mode='slide'):
    """items: (text, source time, size, colour, x-centre, baseline y, italic, behind)"""
    r=[]
    for tx,t,size,col,x,y,it,bh in items:
        sp=sprite(tx,size,col,it,.10 if it else 0); r.append(dict(sp=sp,t=max(tl(t)-5,max(q['o'] for q in shots if q['o']<=tl(t)+.5)),x=x-sp['w']/2,y=y,bh=bh)); EV.append((max(0,tl(t)-5)/FPS,'slide'))
    BL.append((min(i['t'] for i in r),end,r,mode))
WD=[]
def words(ws,end):
    for i,(tx,t) in enumerate(ws): WD.append((tl(t)-1,tl(ws[i+1][1])-1 if i+1<len(ws) else end,sprite(tx,104,'w',True,0,True)))
c=[s['o'] for s in shots]+[TOTAL]; B,N=True,False; X=W/2
hero(c[1],[("If you're",10.95,118,'w',X-190,300,N,B),('here',11.28,330,'y',X,505,True,B),('right now,',11.48,150,'w',X+30,1290,N,N)])
words([('it',12.02),('means',12.10),('that',12.28),("you're",12.46)],tl(12.60)-5)
hero(c[2],[('curious',12.60,250,'m',X,1290,N,N),('or',12.94,110,'w',X-270,1380,N,N),('intrigued',13.18,210,'y',X+40,1500,True,N)])
words([('about',13.62),('either',13.96)],tl(14.38)-5)
hero(c[3],[('growing',14.38,290,'y',X,500,True,B),('your existing',14.84,112,'w',X-60,1215,N,N),('coaching',15.28,232,'m',X,1375,N,N),('practice',15.58,150,'w',X+110,1480,N,N)])
hero(tl(17.04)-2,[('or',16.37,120,'w',X-300,1190,N,N),('starting',16.44,255,'y',X-10,1365,True,N),('one',16.78,170,'w',X+250,1480,N,N)])
words([('and',17.04),('that',17.26)],tl(17.44)-5)
hero(c[4],[('tells me',17.44,170,'w',X-60,1270,N,N),('something.',17.84,220,'m',X,1425,N,N)])
words([('You',18.92),('and',19.08),('I',19.16),('have',19.28)],tl(19.40)-5)
hero(c[5],[('something',19.40,170,'w',X-60,265,N,B),('in common',19.68,250,'y',X,455,True,B)])
words([('and',20.26),('that',20.36),('is',20.54),('that',20.76),('you',21.16),('like',21.40),('to',21.62)],tl(21.76)-5)
hero(c[6],[('help',21.76,260,'m',X-150,1290,N,N),('people,',21.90,210,'w',X+70,1440,N,N)])
words([('that',22.48),('you',22.62),('want',22.78),('to',22.87),('help',22.94),('people',23.18),('have',23.42)],tl(23.62)-5)
hero(tl(24.40)-2,[('better',23.62,170,'w',X-180,310,N,B),('results,',23.94,320,'y',X,525,True,B)])
hero(c[7],[('better',24.40,170,'w',X-190,1235,N,N),('performance,',24.52,215,'m',X,1390,N,N)])
words([('maybe',25.08),('in',25.28),('their',25.58)],tl(25.68)-5)
hero(c[8],[('business,',25.68,270,'y',X,1330,True,N)])
words([('maybe',26.42),('in',26.58),('their',26.76)],tl(26.84)-5)
hero(c[9],[('health and',26.84,160,'w',X-90,1250,N,N),('fitness,',27.16,270,'m',X,1425,N,N)])
words([('maybe',27.52),('in',27.66),('their',27.80)],tl(27.88)-5)
hero(tl(28.36)-2,[('relationship',27.88,230,'y',X,1330,True,N)])
words([('or',28.36),('in',28.54),('their',28.62)],tl(28.70)-5)
hero(c[10],[('parenting',28.70,160,'w',X-110,1250,N,N),('style.',28.96,300,'m',X+40,1435,N,N)])
hero(c[11],[('Ultimately,',29.81,275,'y',X,500,True,B)])
words([('what',30.28),('you',30.36),('want',30.50),('to',30.59),('do',30.68),('is',30.88)],c[11])
words([('help',31.10),('people',31.28),('have',31.52),('a',31.78)],tl(31.96)-5)
hero(TOTAL+99,[('better',31.96,330,'y',X,520,True,B),('quality',32.28,270,'m',X,1310,N,N),('of life.',32.80,170,'w',X+90,1445,N,N)])
def stamp(im,sp,x,y,blur=0,al=1,sh=.5):
    A,C=sp['a'],sp['c']; x0=int(round(x))-sp['px']; y0=int(round(y))-sp['base']
    if blur>1:
        p=int(blur)+4; A=cv2.copyMakeBorder(A,0,0,p,p,cv2.BORDER_CONSTANT); C=cv2.copyMakeBorder(C,0,0,p,p,cv2.BORDER_REPLICATE); x0-=p; A=cv2.blur(cv2.blur(A,(int(blur)|1,1)),(max(1,int(blur/4))|1,1)); C=cv2.blur(C,(int(blur)|1,1))
    h,w=A.shape; X0,Y0,X1,Y1=max(x0,0),max(y0,0),min(x0+w,W),min(y0+h,H)
    if X1<=X0 or Y1<=Y0: return
    S=np.zeros((Y1-Y0,X1-X0),np.float32)
    if sh:
        s=cv2.GaussianBlur(A,(0,0),13); s=np.roll(s,(12,8),(0,1)); im[Y0:Y1,X0:X1]*=1-sh*al*s[Y0-y0:Y1-y0,X0-x0:X1-x0,None]
    q=(A*al)[Y0-y0:Y1-y0,X0-x0:X1-x0,None]; r=im[Y0:Y1,X0:X1]; r[:]=r*(1-q)+C[Y0-y0:Y1-y0,X0-x0:X1-x0]*q
def heroes(im,t,behind):
    for st,en,items,_ in BL:
        if not(st<=t<en): continue
        for i in items:
            if i['bh']!=behind or t<i['t']: continue
            pos=lambda q:(-1150*(1-min(1,max(0,q)/9))**3.4)+.55*(q-9)            # slide from left, settle, drift
            u=t-i['t']+1; x=pos(u); v=abs(pos(u)-pos(u-1)); k=en-t
            if k<=4 and en not in c and en<TOTAL: g=(5-k)/4; x+=1250*g**2.4; v=1250*(g**2.4-max(0,g-.25)**2.4)   # whip out right
            stamp(im,i['sp'],i['x']+x,i['y'],blur=v*.75 if v>3 else 0)
def single(im,t):
    for s,e,sp in WD:
        if s<=t<e: stamp(im,sp,X-sp['w']/2,1235,sh=.35)
# ------------------------------------------------------------ picture
g0=shots[0]['f0']; g1=shots[-1]['f0']+shots[-1]['n']
raw=subprocess.run(['ffmpeg','-v','error','-i',a.src,'-vf',f'trim=start_frame={g0}:end_frame={g1},setpts=PTS-STARTPTS','-fps_mode','passthrough','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=-1,check=True).stdout
SRC=np.frombuffer(raw,np.uint8).reshape(-1,1080,1920,3); PADT=330
def tall(fr,seed):
    """extend the plain backdrop upward so there is headroom for type"""
    top=cv2.GaussianBlur(fr[:10].mean(0,keepdims=True).astype(np.float32),(0,0),40,sigmaY=1)
    ext=np.repeat(top,PADT,0)*np.linspace(.80,1,PADT,dtype=np.float32)[:,None,None]
    ext+=np.random.default_rng(seed).normal(0,1.6,(PADT,1920,1)).astype(np.float32)
    f=fr.astype(np.float32); w=np.linspace(0,1,14,dtype=np.float32)[:,None,None]; f[:14]=top*(1-w)+f[:14]*w
    return np.clip(np.vstack([ext,f]),0,255).astype(np.uint8)
def rest(t):
    s=next(s for s in shots if s['o']<=t<s['o']+s['n']); u=t-s['o']; f=s['f0']+u; z=s['z']*(1+.10*math.exp(-u/7)+.02*u/s['n'])   # quick settle, slow push
    k=H/1080*z; dy=H-1080*k if z<1 else H/2-k*(540/z+(22 if z>1 else 0)); dy=min(dy,PADT*k)
    M=np.float32([[k,0,W/2-k*s['cx']],[0,k,dy-PADT*k]])
    im=cv2.warpAffine(tall(SRC[f-g0],f),M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    g=im.mean(-1,keepdims=True); im=np.clip(g+(im-g)*1.16,0,255); im=255*np.clip(im/255,0,1)**.93                                # clean, slightly richer colour
    if any(st<=t<en and any(i['bh'] and t>=i['t'] for i in it) for st,en,it,_ in BL):
        m=cv2.imread(f"{a.matte}/{f}.png",cv2.IMREAD_UNCHANGED); m=m[...,3] if m.ndim==3 and m.shape[2]==4 else (m if m.ndim==2 else m[...,0])
        full=np.zeros((1080+PADT,1920),np.uint8); full[PADT:,s['cx']-430:s['cx']+430]=m
        A=cv2.warpAffine(full,M,(W,H),flags=cv2.INTER_LINEAR).astype(np.float32)[...,None]/255; A=np.clip((A-.12)/.80,0,1)
        fg=im.copy(); heroes(im,t,True); im=im*(1-A)+fg*A
    return im
def tf(im,dx=0,dy=0,sc=1,rot=0):
    c_,s_=math.cos(math.radians(rot))*sc,math.sin(math.radians(rot))*sc
    return cv2.warpAffine(im,np.float32([[c_,-s_,W/2+dx-c_*W/2+s_*H/2],[s_,c_,H/2+dy-s_*W/2-c_*H/2]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def pose(k,p,side):
    e=p**2.4
    if k=='whip': return dict(dx=-side*-1*900*e*(1 if side>0 else -1)*1.0,dy=side*420*e,rot=-side*16*e,sc=1+.25*e)
    if k=='zoom': return dict(sc=1+(1.5 if side<0 else .7)*e)
    return dict(sc=1+.30*e)
def trans(im,k,p0,p1,side):
    small=cv2.resize(im,(W//2,H//2),interpolation=cv2.INTER_AREA); acc=0; n=40 if k=='whip' else 18
    for q in np.linspace(p0,p1,n):
        d=pose(k,q,side); c_,s_=math.cos(math.radians(d.get('rot',0)))*d['sc'],math.sin(math.radians(d.get('rot',0)))*d['sc']; w,h=W/2,H/2
        acc=acc+cv2.warpAffine(small,np.float32([[c_,-s_,w/2+d.get('dx',0)/2-c_*w/2+s_*h/2],[s_,c_,h/2+d.get('dy',0)/2-s_*w/2-c_*h/2]]),(W//2,H//2),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    p=(p0+p1)/2; acc=cv2.GaussianBlur(np.float32(acc/n),(0,0),1+5*p) if k=='whip' else np.float32(acc/n); r=cv2.resize(acc,(W,H),interpolation=cv2.INTER_LINEAR); f={'flash':1.0,'zoom':.45,'whip':.12}[k]
    if p<.22 and side>0: b=p/.22; r=r*b+im*(1-b)
    bl=cv2.resize(cv2.GaussianBlur(np.clip(cv2.resize(r,(W//8,H//8))-60,0,None),(0,0),12),(W,H))
    r=np.clip(r*(1+2.2*f*p**1.5)+bl*1.6*f*p**1.5,0,255); return 255-(255-r)*(1-.75*f*p**4)
def frame(t):
    i=next(i for i,s in enumerate(shots) if s['o']<=t<s['o']+s['n']); s=shots[i]; u=t-s['o']; left=s['n']-u; im=rest(t); heroes(im,t,False)
    if s['tr'] and u<7: im=trans(im,s['tr'],1-u/7,1-(u+1)/7,1)
    elif i+1<len(shots) and left<=4: im=trans(im,shots[i+1]['tr'],(4-left)/4,(5-left)/4,-1)
    single(im,t)
    return np.clip(im,0,255).astype(np.uint8)
EV+=[(s['o']/FPS,'cut') for s in shots[1:]]; json.dump(EV,open(a.out+'.events.json','w'))
print('frames',TOTAL,'cuts',c)
if a.frames:
    fs=range(0,TOTAL,int(a.frames[1:])) if a.frames[0]=='/' else [int(x) for x in a.frames.split(',')]
    with ThreadPoolExecutor(4) as ex: I=list(ex.map(lambda t:cv2.resize(frame(t),(270,480),interpolation=cv2.INTER_AREA),fs))
    while len(I)%8: I.append(I[0]*0)
    cv2.imwrite(a.sheet,np.vstack([np.hstack(I[i:i+8]) for i in range(0,len(I),8)])); sys.exit()
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30000/1001','-i','-','-i',a.aud,'-map','0:v','-map','1:a','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
 '-c:v','libx264','-preset','fast','-crf','17','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','copy','-movflags','+faststart',a.out],stdin=subprocess.PIPE)
with ThreadPoolExecutor(4) as ex:
    for i in range(0,TOTAL,16):
        for im in ex.map(frame,range(i,min(TOTAL,i+16))): p.stdin.write(im.tobytes())
p.stdin.close(); assert p.wait()==0
