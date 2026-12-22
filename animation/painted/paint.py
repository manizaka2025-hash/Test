"""Oil-paint pass + captions + audio -> mp4.  python3 paint.py <framesdir> <out_prefix> [--stills]"""
import sys,json,glob,subprocess,wave
import numpy as np,cv2
from multiprocessing import Pool
D,OUT=sys.argv[1:3];M=json.load(open(D+'/meta.json'));fps=M['fps'];W,H=1080,1920
cv2.setNumThreads(1)
def noise(seed,sx,sy):
    n=np.random.default_rng(seed).normal(size=(H,W)).astype('f4');n=cv2.GaussianBlur(n,(0,0),sigmaX=sx,sigmaY=sy);return n/n.std()
gx,gy=np.meshgrid(np.arange(W,dtype='f4'),np.arange(H,dtype='f4'))
WARP=[(noise(10+i,14,5),noise(20+i,5,14)) for i in range(3)]      # 3-pose "boil"
BR=cv2.GaussianBlur(noise(3,1.1,9)*.6+noise(4,9,1.1)*.6,(0,0),.7)      # bristle relief
CAN=np.sin(gx*1.9)*np.sin(gy*1.9)                                        # canvas weave
VIG=1-.42*np.clip((((gx-540)/760)**2+((gy-900)/1180)**2),0,1)**1.4
def kuwahara(im,r):
    g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY);k=(r+1,r+1);best=np.full(g.shape,1e9,'f4');out=im.copy()
    for ax in(0,r):
        for ay in(0,r):
            m=cv2.blur(im,k,anchor=(ax,ay));gm=cv2.blur(g,k,anchor=(ax,ay));v=cv2.blur(g*g,k,anchor=(ax,ay))-gm*gm
            q=v<best;best[q]=v[q];out[q]=m[q]
    return out
def frame(i):
    im=cv2.imread(f'{D}/art_{i:04d}.png').astype('f4')/255
    dx,dy=WARP[(i//4)%3];im=cv2.remap(im,gx+dx*1.6,gy+dy*1.6,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    im=cv2.GaussianBlur(kuwahara(im,5),(0,0),.7);im=kuwahara(im,3)
    L=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)
    im*=(1+(BR*.035+CAN*.012)*(1.2-L))[...,None]
    im=im+.16*np.clip(cv2.GaussianBlur(np.clip(im-.68,0,1),(0,0),22)*2,0,1)   # halation
    im=np.clip(im,0,1);im=im*.72+.28*(im*im*(3-2*im))
    im*=np.array([.90,.985,1.04],'f4');im*=VIG[...,None]
    im+=np.random.default_rng(i).normal(0,.011,(H,W,1)).astype('f4')
    im=np.clip(im,0,1);cap=cv2.imread(f'{D}/cap_{i:04d}.png',-1).astype('f4')/255;a=cap[...,3:]
    return [(np.clip(x,0,1)*255+.5).astype('u1') for x in(im,im*(1-a)+cap[...,:3]*a)]
def audio(p):
    sr=48000;n=int(M['DUR']*sr);a=np.zeros(n+sr);R=np.random.default_rng(1)
    def add(t,x,g):
        s=int(t*sr);x=x[:max(0,len(a)-s)];a[s:s+len(x)]+=x*g
    tt=lambda d:np.arange(int(d*sr))/sr
    st=M['STEP'];k=0;t=0.
    walk=[36,40,43,45,46,45,43,40,41,45,48,50,43,47,36,36]   # walking bass, one note per step
    while t<M['DUR']-.05:
        u=tt(.45);f=440*2**((walk[k%16]-69)/12)
        add(t,(np.sin(2*np.pi*f*u)+.45*np.sin(4*np.pi*f*u)*np.exp(-u*9)+.2*np.sin(6*np.pi*f*u)*np.exp(-u*16))*np.exp(-u*5)*np.minimum(1,u*250),.2)
        u=tt(.14);add(t,(np.sin(2*np.pi*95*u*(1-u))*np.exp(-u*45)+.35*np.diff(R.normal(size=len(u)+1))*np.exp(-u*110)),.3) # heel
        for o,g in([(0,.05)] if k%2==0 else[(0,.07),(st*.66,.045)]):
            u=tt(.12);add(t+o,np.diff(R.normal(size=len(u)+1))*np.exp(-u*38),g)
        if k%4==3:
            for m in(60,64,67,70):
                u=tt(.22);f=440*2**((m-69)/12);add(t+st*.66,sum(np.sin(2*np.pi*f*h*u)/h for h in(1,2,3))*np.exp(-u*15),.03)
        t+=st;k+=1
    for q in M['CAPS']:
        u=tt(.06);add(q[0],np.sin(2*np.pi*(420+5200*u)*u)*np.exp(-u*60),.1)
    for q in(M['CUT1'],M['CUT2']):
        u=tt(.36);x=np.cumsum(R.normal(size=len(u)));x-=np.convolve(x,np.ones(240)/240,'same');add(max(0,q-.24),x/np.abs(x).max()*np.sin(np.pi*u/.36)**2,.28)
    u=tt(.5);add(M['CUT2']+1.45,(np.sin(2*np.pi*2093*u)+.5*np.sin(2*np.pi*3140*u))*np.exp(-u*9),.07) # wink ting
    a=np.tanh(a[:n]*1.5);a*=np.minimum(1,(n-np.arange(n))/(sr*.15));a*=.7/np.abs(a).max()
    with wave.open(p,'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes((a*32767).astype('<i2').tobytes())
if __name__=='__main__':
    N=len(glob.glob(D+'/art_*.png'))
    if '--stills' in sys.argv:
        with Pool(4) as p:cv2.imwrite(OUT+'.png',np.hstack([cv2.resize(x[1],(720,1280),interpolation=cv2.INTER_AREA) for x in p.map(frame,range(N))]));sys.exit()
    wav=D+'/mix.wav';audio(wav)
    enc=lambda o:subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {fps} -i - -i {wav} -vf scale=out_color_matrix=bt709 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -crf 19 -preset slow -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart {o}'.split(),stdin=subprocess.PIPE)
    E=[enc(OUT+'_clean.mp4'),enc(OUT+'_captioned.mp4')]
    with Pool(4) as p:
        for x in p.imap(frame,range(N)):
            for e,f in zip(E,x):e.stdin.write(f.tobytes())
    for e in E:
        e.stdin.close()
        if e.wait():sys.exit('ffmpeg failed')
