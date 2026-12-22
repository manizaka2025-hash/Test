"""Oil-paint filter + captions + grain + synthesized audio -> MP4.  python3 render.py <framesdir> [out.mp4 | frame numbers]"""
import sys,os,subprocess,wave,numpy as np,cv2
from multiprocessing import Pool
D=sys.argv[1];FPS=30;N=90
def kuwahara(img,r):
    # each pixel takes the mean of its calmest neighbouring quadrant -> flat dabs with crisp edges
    g=cv2.cvtColor(img,cv2.COLOR_BGR2GRAY);k=(r+1,r+1);best=None
    for ax in(0,r):
        for ay in(0,r):
            m=cv2.boxFilter(img,-1,k,anchor=(ax,ay));a=cv2.boxFilter(g,-1,k,anchor=(ax,ay));v=cv2.boxFilter(g*g,-1,k,anchor=(ax,ay))-a*a
            if best is None:best,out=v,m
            else:
                w=v<best;out=np.where(w[...,None],m,out);best=np.where(w,v,best)
    return out
def strokes(seed,h=1920,w=1080):
    # directional bristle noise, redrawn every 3 frames so the paint "boils"
    r=np.random.default_rng(seed);o=0
    for ang,s in((35,1.),(-50,.7)):
        n=r.standard_normal((h//2,w//2)).astype(np.float32);L=23;k=np.zeros((L,L),np.float32)
        d=np.array([np.cos(np.radians(ang)),np.sin(np.radians(ang))])*L/2;c=L/2
        cv2.line(k,tuple(int(v) for v in(c-d)),tuple(int(v) for v in(c+d)),1.,2);n=cv2.filter2D(n,-1,k/k.sum());o=o+s*n/n.std()
    return cv2.resize(o,(w,h),interpolation=cv2.INTER_CUBIC)
def frame(i):
    cv2.setNumThreads(1)
    a=cv2.imread(f'{D}/scene_{i:03}.png').astype(np.float32)/255
    n=strokes(i//3);gx=cv2.Sobel(cv2.GaussianBlur(n,(0,0),4),cv2.CV_32F,1,0);gy=cv2.Sobel(cv2.GaussianBlur(n,(0,0),4),cv2.CV_32F,0,1)
    yy,xx=np.mgrid[0:1920,0:1080].astype(np.float32);a=cv2.remap(a,xx+gx*6,yy+gy*6,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    a=a*(1+.055*n[...,None])+.006*n[...,None]
    p=kuwahara(kuwahara(a,7),3)
    f=np.zeros((1920,1080),np.float32)                                          # finer brush on the faces
    cv2.ellipse(f,(672,570),(150,240),0,0,360,1.,-1);cv2.ellipse(f,(218,840),(150,170),0,0,360,1.,-1)
    f=cv2.GaussianBlur(f,(0,0),22)[...,None];p=p*(1-f)+kuwahara(a,3)*f
    g=cv2.cvtColor(p,cv2.COLOR_BGR2GRAY)+.02*n; p=p+(.35*(g-cv2.GaussianBlur(g,(0,0),2.2)))[...,None]   # paint ridges
    b=cv2.GaussianBlur(np.maximum(p-.72,0),(0,0),28);p=p+b*.8                    # lamp bloom
    p=np.clip(p,0,1);p=p*np.array([.93,1.,1.05],np.float32);p=p+.10*(p-.5)
    p+=np.random.default_rng(900+i).standard_normal((1920,1080,1)).astype(np.float32)*.012
    c=cv2.imread(f'{D}/captions_{i:03}.png',-1).astype(np.float32)/255;al=c[...,3:]
    cv2.imwrite(f'{D}/final_{i:03}.png',(np.clip(p*(1-al)+c[...,:3]*al,0,1)*255).astype(np.uint8))
def audio(path):
    sr=48000;x=np.zeros(sr*3);r=np.random.default_rng(1)
    def add(t,s,g):
        i=int(t*sr);s=s[:max(0,len(x)-i)];x[i:i+len(s)]+=s*g
    T=lambda d:np.arange(int(d*sr))/sr
    def whoosh(d):
        n=r.standard_normal(int(d*sr));n=np.convolve(n,np.ones(14)/14,'same');return n*np.sin(np.pi*np.linspace(0,1,len(n)))**2
    def pluck(f,d=.42):
        t=T(d);return sum(np.sin(2*np.pi*f*k*t)/k**1.6 for k in(1,2,3,4))*np.exp(-t*7)*np.minimum(1,t*200)
    for i,m in enumerate([38,42,45,47,48,50]):add(i*.5,pluck(440*2**((m-69)/12)),.30)       # walking bass
    for b in range(6):
        for o in((0,) if b%2==0 else(0,.33)):t=T(.12);h=np.diff(r.standard_normal(len(t)+1));add(b*.5+o,h*np.exp(-t*45),.045)
        t=T(.09);add(b*.5+.25*0,np.sin(2*np.pi*95*t)*np.exp(-t*50),.16)                       # footsteps
    for c in(.10,.62,1.12,1.72):t=T(.07);add(c,np.sin(2*np.pi*(700*t+2600*t*t))*np.exp(-t*50),.20)  # caption pops
    add(0,whoosh(.4),.5);add(1.42,whoosh(.58),.6)
    t=T(.25);add(2.0,np.sin(2*np.pi*(150*t-180*t*t))*np.exp(-t*16),.5)                        # hat lands
    for k,f in enumerate((587.3,740,880,1174.7)):t=T(.9);add(2.0+k*.025,np.sin(2*np.pi*f*t)*np.exp(-t*4.5)*np.minimum(1,t*300),.09)
    x[-2400:]*=np.linspace(1,0,2400);x=np.tanh(x*1.1);x*=.8/abs(x).max()
    w=wave.open(path,'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes((x*32767).astype('<i2').tobytes());w.close()
if __name__=='__main__':
    a=sys.argv[2:];movie=a and a[0].endswith('.mp4')
    with Pool(4) as p:p.map(frame,range(N) if movie else map(int,a))
    if movie:
        audio(f'{D}/audio.wav')
        subprocess.check_call(['ffmpeg','-y','-loglevel','error','-framerate',str(FPS),'-i',f'{D}/final_%03d.png','-i',f'{D}/audio.wav','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-crf','22','-preset','slow','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-ac','2','-movflags','+faststart','-t','3',a[0]])
