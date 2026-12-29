"""linear half-float frames -> marine snow, bloom, tone map, grain -> png or rgb24 pipe"""
import numpy as np, sys, os, cv2
W_=os.environ.get('BW_WORK','work');OW,OH=1080,1920
R=np.random.default_rng(4);NP=9000;BOX=9.;pp=R.random((NP,3))*BOX;ps=R.lognormal(0,.55,NP)*.0011;pw=R.uniform(-1,1,(NP,3))
def cam(f):
    b=np.fromfile(f'{W_}/frames/{f:04d}.bin',np.uint8,16+96);return np.frombuffer(b[16:].tobytes(),np.float32).reshape(2,12)
def snow(img,Z,f):
    H,W=Z.shape;c=cam(f);t=f/24
    q=pp+pw*.03*t+np.array([.05,.02,-.03])*t
    acc=np.zeros_like(img);S=14
    for k in range(S):
        a=k/(S-1);p=c[0,:3]*(1-a)+c[1,:3]*a;d=c[0,3:6]*(1-a)+c[1,3:6]*a;d=d/np.linalg.norm(d);r=np.cross(d,[0,0,1]);r/=np.linalg.norm(r);u=np.cross(r,d)
        v=(q-p+BOX/2)%BOX-BOX/2;z=v@d;ok=(z>.12)&(z<BOX/2);th=np.tan(c[0,9]*np.pi/360);fpx=H/2/th
        zz=np.where(ok,z,1);x=(v@r)/zz*fpx+W/2;y=H/2-(v@u)/zz*fpx;coc=c[0,11]*abs(zz-c[0,10])/(zz*c[0,10])*fpx*c[0,10]/max(c[0,10],.2)
        rad=np.sqrt((ps/zz*fpx)**2+coc**2+.55**2);ok&=(x>-30)&(x<W+30)&(y>-30)&(y<H+30)&(rad<46)
        fade=np.clip((z-.12)/.2,0,1)*np.clip((BOX/2-z)/1.2,0,1)
        E=np.minimum((ps/zz*fpx)**2/rad**2,1)*fade*1.0
        for i in np.nonzero(ok&(E>.004))[0]:
            R_=rad[i];x0,x1=max(int(x[i]-R_-1),0),min(int(x[i]+R_+2),W);y0,y1=max(int(y[i]-R_-1),0),min(int(y[i]+R_+2),H)
            if x1<=x0 or y1<=y0:continue
            yy,xx=np.ogrid[y0:y1,x0:x1];m=np.clip(R_+.5-np.sqrt((xx-x[i])**2+(yy-y[i])**2),0,1)*(Z[y0:y1,x0:x1]>z[i])
            acc[y0:y1,x0:x1]+=(m*E[i]*np.exp(-.06*z[i])/S)[...,None]*np.array([.30,.62,.72])
    return img+acc.astype(np.float32)
def tone(x):  # filmic shoulder with a soft toe
    a,b,c,d,e=2.51,.03,2.43,.59,.14;return np.clip(x*(a*x+b)/(x*(c*x+d)+e),0,1)
def grade(path,f,W,H,out=(OW,OH)):
    a=np.fromfile(path,np.float16).reshape(H,W,4).astype(np.float32);img,Z=a[...,:3].copy(),a[...,3];img=snow(img,Z,f)
    hi=np.maximum(img-.75,0);bl=sum(cv2.GaussianBlur(hi,(0,0),s*W/720)*w for s,w in((3,.10),(12,.09),(45,.08)));img=img+bl+cv2.GaussianBlur(img,(0,0),30*W/720)*.05
    img=cv2.resize(img,out,interpolation=cv2.INTER_CUBIC);img=np.maximum(img,0)
    s=cv2.GaussianBlur(img,(0,0),.9);img=np.clip(img+np.clip((img-s)*.7,-.12,.12),0,None)
    h,w=img.shape[:2];yy,xx=np.mgrid[0:h,0:w].astype(np.float32);r2=((xx/w-.5)**2*.8+(yy/h-.5)**2)*2;img*=(1-.34*r2)[...,None]
    img*=np.array([1.06,1.0,.98],np.float32)*1.45*(1-.42*np.clip((f/24-11.5)/3.5,0,1)**1.5)
    x=tone(img);l=x@np.array([.25,.65,.10],np.float32);x=l[...,None]+(x-l[...,None])*1.06
    x=np.clip(x,0,1)**(1/2.2);x=x+(x-.44)*.30*(1-abs(2*x-1))
    k=np.clip((l-.55)/.4,0,1);x=x+(l[...,None]**(1/2.2)-x)*(k*k*.55)[...,None]
    t=f/24;x=x*min(1,t/.35+.0)*min(1,max(0,(18-t)/.7))
    g=np.random.default_rng(f).normal(0,1,(h,w)).astype(np.float32);g=cv2.GaussianBlur(g,(0,0),.7)*1.6;x=x+(g*.0085)[...,None]*(1-.5*l[...,None])
    return (np.clip(x,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    d,W,H,o=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
    for f in map(int,sys.argv[5:]):cv2.imwrite(f'{o}/{f:04d}.png',grade(f'{d}/{f:04d}.f16',f,W,H)[...,::-1])
