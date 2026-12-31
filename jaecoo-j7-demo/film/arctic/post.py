# bv/bin/python post.py <reel> <exrdir> <pngdir> <worker> <workers> [frames]
import bpy,sys,os,math,time,numpy as np,OpenEXR,numba as nb
from PIL import Image
from scipy.ndimage import gaussian_filter,zoom,median_filter
from mathutils import Vector
from shots import *
REEL,I,O=sys.argv[1:4];WI,WN=int(sys.argv[4]),int(sys.argv[5]);FR=[int(x) for x in sys.argv[6].split(',')] if len(sys.argv)>6 else [f for f in range(N_FR) if f%WN==WI];os.makedirs(O,exist_ok=True);nb.set_num_threads(4 if WN==1 else 1)
W,H=1080,1920
def rs(a,h,w,m=Image.BICUBIC):return np.asarray(Image.fromarray(a.astype(np.float32),mode='F').resize((w,h),m))
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
# --- puff sprites: density plus a fake surface slope for lighting
G=np.random.default_rng(5);NS=24;SZ=96;SP=np.zeros((NS,SZ,SZ,3),np.float32);yy,xx=np.mgrid[0:SZ,0:SZ]/(SZ-1)*2-1
for i in range(NS):
    n=sum(gaussian_filter(G.standard_normal((SZ,SZ)),s,mode='wrap')*s*k for s,k in((12,1.1),(6,.9),(3,.5),(1.4,.2)));n=n/n.std();r=np.hypot(xx,yy)+n*.13
    d=ss(.92,.12,r)*(.72+.22*n).clip(.05,1.4);h=gaussian_filter(np.sqrt(np.clip(1-np.hypot(xx,yy)**2,0,1))+n*.16,1.3);gy,gx=np.gradient(h);k=SZ/2;SP[i,...,0]=d*ss(1.,.82,np.hypot(xx,yy));SP[i,...,1]=np.clip(gx*k*.7,-1,1);SP[i,...,2]=np.clip(gy*k*.7,-1,1)
@nb.njit(parallel=True,fastmath=True)
def splat(rgb,Z,P,SP,lit,sh,sdx,sdy):
    h,w=Z.shape;nb_=16
    for b in nb.prange(nb_):
        y0,y1=b*h//nb_,(b+1)*h//nb_
        for i in range(P.shape[0]):
            cx,cy,r,z,op,k,ca,sa,rw,sd=P[i];a=max(int(cy-r),y0);e=min(int(cy+r)+1,y1)
            if a>=e:continue
            for y in range(a,e):
                for x in range(max(int(cx-r),0),min(int(cx+r)+1,w)):
                    u=(x-cx)/r;v=(y-cy)/r;uu=u*ca-v*sa;vv=u*sa+v*ca
                    if uu*uu+vv*vv>1:continue
                    sx=(uu*.5+.5)*(95);sy=(vv*.5+.5)*95;ix=min(int(sx),94);iy=min(int(sy),94);fx=sx-ix;fy=sy-iy;kk=int(k);q0=0.;q1=0.;q2=0.
                    for jy in range(2):
                        for jx in range(2):
                            wt=(fx if jx else 1-fx)*(fy if jy else 1-fy);q0+=wt*SP[kk,iy+jy,ix+jx,0];q1+=wt*SP[kk,iy+jy,ix+jx,1];q2+=wt*SP[kk,iy+jy,ix+jx,2]
                    s=(Z[y,x]-z)/rw*.8+.5
                    if s<=0:continue
                    al=q0*op*min(s,1.)
                    if al>.97:al=.97
                    gx=q1*ca+q2*sa;gy=-q1*sa+q2*ca;L=min(max(.5+sd-.75*(gx*sdx+gy*sdy),0.),1.)
                    for c in range(3):rgb[y,x,c]=rgb[y,x,c]*(1-al)+al*(sh[c]+(lit[c]-sh[c])*L)
                    rgb[y,x,3]*=1-al
@nb.njit(fastmath=True)
def streaks(acc,Z,A,B,z,r,op):
    h,w=Z.shape
    for i in range(A.shape[0]):
        ax,ay=A[i];dx,dy=B[i,0]-ax,B[i,1]-ay;l=math.sqrt(dx*dx+dy*dy);R=r[i];x0,x1=int(min(ax,B[i,0])-R-1),int(max(ax,B[i,0])+R+2);y0,y1=int(min(ay,B[i,1])-R-1),int(max(ay,B[i,1])+R+2)
        if x1<0 or y1<0 or x0>=w or y0>=h or (x1-x0)*(y1-y0)>160000:continue
        o=op[i]*min(1.,2*R/(l+2*R)*1.7)
        for y in range(max(y0,0),min(y1,h)):
            for x in range(max(x0,0),min(x1,w)):
                if Z[y,x]<z[i]:continue
                t=((x-ax)*dx+(y-ay)*dy)/(l*l+1e-6);t=min(max(t,0.),1.);d=math.sqrt((x-ax-dx*t)**2+(y-ay-dy*t)**2)
                if d<R:q=1-(d/R)**2;acc[y,x]=1-(1-acc[y,x])*(1-o*q)
class Cam:
    def __init__(s,t,k=None):
        a=shot(REEL,t,k);s.a=a;M=a['rot'].to_matrix();s.R=np.array(M).T;s.e=np.array(a['eye']);s.f=H/2/math.tan(a['fov']/2)
    def __call__(s,P):
        q=(P-s.e)@s.R.T;z=-q[:,2];zz=np.maximum(z,.05);return W/2+q[:,0]/zz*s.f,H/2-q[:,1]/zz*s.f,z
BASE=1 if REEL=='A' else 2
def emit(f,kind):
    """every particle born before this frame, from its birth time alone, so frames can render in any order"""
    t=f/24;k=cutof(REEL,f);u0=CUTS[REEL][k]/24;life,rate={'puff':(1.9,330),'mist':(3.0,90),'grain':(.8,3000)}[kind];out=[]
    # the plume already exists when a shot starts: run birth times before the cut using the same shot's motion
    i0,i1=int((t-life)*rate),int(t*rate);ids=np.arange(i0,i1+1);tb=ids/rate;age=t-tb;ok=(age>0)&(age<life);ids,tb,age=ids[ok],tb[ok],age[ok]
    v=dict(A=(34.,33.,36.),B=(35.,34.,37.))[REEL][k];x0=dict(A=(-45,-30,-40),B=(-62,-20,-30))[REEL][k]
    P=[]
    for w,(ax,ay) in enumerate(((1.33,-.80),(1.33,.80),(-1.34,-.80),(-1.34,.80))):
        U=np.stack([np.modf(np.abs(np.sin((ids+1)*a+w*b))*43758.5)[0] for a,b in((12.9898,3.1),(78.233,1.7),(37.719,5.3),(93.989,2.9),(17.13,7.7),(51.7,4.3),(29.3,9.1))],1);g=U*2-1
        xc=x0+v*(tb-u0);yaw=np.arctan(dpath(xc));c,s=np.cos(yaw),np.sin(yaw);px=xc+c*ax-s*ay;py=path(xc)+s*ax+c*ay;side=np.sign(ay)
        rear=ax<0
        if kind=='grain':
            fw=v*(.12+.55*U[:,0]);la=side*(1+7.5*U[:,1]**1.3)+g[:,2]*1.6;up=1.2+6.2*U[:,3]**1.5;dr=1.5;gr=9.8
        elif kind=='puff':
            fw=v*(.30+.32*U[:,0]);la=side*(.8+6.4*U[:,1])+g[:,2]*1.2;up=.6+(7.6 if rear else 5.0)*U[:,3]**1.4;dr=3.0;gr=1.0
        else:
            fw=v*(.25+.25*U[:,0]);la=side*(.4+3*U[:,1])+g[:,2]*1.5;up=1.+4.6*U[:,3];dr=2.2;gr=.35
        e=(1-np.exp(-dr*age))/dr;f_=fw*e;l=la*e;z=.04+up*e-.5*gr*age**2/(1+dr*age*.6)
        wind=np.array([-1.0,2.2 if REEL=='A' else -2.6])*np.minimum(age,3)[:,None]*.55
        x=px+c*f_-s*l+wind[:,0]+g[:,4]*.16*(1+age*3);y=py+s*f_+c*l+wind[:,1]+g[:,5]*.16*(1+age*3);P.append(np.column_stack([x,y,z,age/life,U]))
    return np.concatenate(P)
def flakes(cam,n,box):
    r=np.random.default_rng(9).random((n,6));return r
def tone(x):return np.clip(x*(2.51*x+.03)/(x*(2.43*x+.59)+.14),0,1)
def grade(c):
    if REEL=='A':
        c=tone(c*np.array([.90,.935,.97])*.74);c=c**(1/2.2);c=c-.42*c*(1-c)**1.6*(1-ss(.62,.85,c));c=.008+.975*c;l=c.mean(-1,keepdims=True);c=l+(c-l)*.85;return c+np.array([-.006,.0,.010])*(1-l)
    c=tone(c*np.array([.95,1.0,.96])*.60);c=c**(1/2.2);l=c.mean(-1,keepdims=True);c=l+(c-l)*1.05;c=c+np.array([-.012,.006,.022])*(1-l)*ss(0,.4,l)+np.array([.010,.006,-.022])*ss(.5,.9,l);return c*(1-.12*(1-c))
yy_,xx_=np.mgrid[0:H,0:W];VG=1-.16*ss(.55,1.25,np.hypot((xx_-W/2)/W*1.1,(yy_-H/2)/H*1.3)*1.35)[...,None]
SUN=np.array(LIGHT[REEL]['dir'],float);SUN/=np.linalg.norm(SUN)
for f in FR:
    p=I+'/%04d.exr'%f;o=O+'/%04d.png'%f
    if os.path.exists(o) and len(sys.argv)<=6:continue
    while not os.path.exists(p):time.sleep(3)
    t0=time.time();ch={k:v.pixels for q in OpenEXR.File(p,separate_channels=True).parts for k,v in q.channels.items()};c=np.stack([ch['ViewLayer.Combined.'+x] for x in'RGB'],-1).astype(np.float32);z=ch['ViewLayer.Depth.Z'].astype(np.float32)
    if z.ndim==3:z=z[...,0]
    if c.shape[0]!=H:c=np.stack([rs(np.minimum(np.nan_to_num(c[...,i]),40),H,W) for i in range(3)],-1).clip(0);z=rs(np.minimum(z,1e6),H,W,Image.NEAREST)
    c=np.nan_to_num(c).copy();cam=Cam(f/24);k=cam.a['cut']
    # air
    if REEL=='A':fg=1-np.exp(-np.maximum(z-16,0)/230);fc=np.array([.83,.865,.905])
    else:fg=(1-np.exp(-np.minimum(z,4000)/3600))*.85;fc=np.array([.20,.275,.36])
    fg=np.where(z>1e5,.35 if REEL=='A' else .25,fg)[...,None];c=c*(1-fg)+fc*fg
    # snow plume at half size, lit from the sun side
    hw,hh=W//2,H//2;z=np.minimum(z,6000.);hz=median_filter(z[::2,::2],7);zs=median_filter(z,5);lay=np.zeros((hh,hw,4),np.float32);lay[...,3]=1 # spray colour, and how much of the scene still shows through it
    Q=np.concatenate([np.column_stack([emit(f,'puff'),np.zeros(1)[:1].repeat(len(emit(f,'puff')))]),np.column_stack([emit(f,'mist'),np.ones(1).repeat(len(emit(f,'mist')))])]);X,Y,Zp=cam(Q[:,:3]);a=Q[:,3];U=Q[:,4:11];m=Q[:,11]
    rw=np.where(m>0,.45+3.0*a**.7,.14+2.1*a**.75)*(.65+.7*U[:,5]);op=np.where(m>0,.20*ss(0,.12,a)*(1-a)**1.3,.80*ss(0,.02,a)*(1-a)**1.6)*(.45+.75*U[:,6]);rp=rw*cam.f/np.maximum(Zp,.3)/2
    op=op*ss(.8,3.2,Zp)*np.clip(260/np.maximum(rp,1),0,1)**.5
    ok=(Zp>.8)&(op>.006)&(rp>.6)&(X/2+rp>0)&(X/2-rp<hw)&(Y/2+rp>0)&(Y/2-rp<hh);rp=np.minimum(rp,420);an=U[:,4]*6.28+a*(U[:,2]-.5)*3
    PP=np.column_stack([X/2,Y/2,rp,Zp,op,(U[:,1]*997)%NS,np.cos(an),np.sin(an),rw,(U[:,0]-.5)*.35+.10*(Q[:,2]-.6).clip(-.6,1)])[ok];PP=PP[np.argsort(-PP[:,3])].astype(np.float32)
    sv=cam.R@SUN;n_=math.hypot(sv[0],sv[1])+1e-3;lit,sh=(np.array([.99,1.02,1.06]),np.array([.40,.455,.53])) if REEL=='A' else (np.array([1.52,1.47,1.38]),np.array([.38,.475,.60]))
    splat(lay,hz.astype(np.float32),PP,SP,lit.astype(np.float32),sh.astype(np.float32),float(sv[0]/n_)*.8,float(-sv[1]/n_)*.8)
    d=np.stack([rs(lay[...,i],H,W,Image.BILINEAR) for i in range(4)],-1);T=d[...,3:].clip(0,1);c=np.minimum(c,1+40*T**1.5)*T+d[...,:3] # glints scatter away in thick spray
    # thrown clumps and blowing flakes, drawn as streaks through half a frame
    acc=np.zeros((H,W),np.float32);hs=.25/24
    g=emit(f,'grain');c2=Cam((f+.45)/24,k)
    g2=g.copy();U=g[:,4:11]
    # advance half a frame along each clump's own path
    ga=emit(f+.45,'grain') if c2 is not cam else g;n=min(len(g),len(ga))
    x1,y1,z1=cam(g[:,:3]);vel=np.array([cam.a['F'][0],cam.a['F'][1],0])*0
    age=g[:,3]*.75;sp=np.stack([cam.a['F'][0]*8*np.exp(-1.5*age),cam.a['F'][1]*8*np.exp(-1.5*age),2.5-9.8*age],1);x2,y2,z2=c2(g[:,:3]+sp*.45/24)
    r=(.004+.022*U[:,5]**4)*cam.f/np.maximum(z1,.3);op=.9*(1-g[:,3])**.8*np.clip(r/1.1,.1,1)*np.clip(60/np.hypot(x2-x1,y2-y1).clip(1),0,1)**1.5;r=np.clip(r,1.1,16);ok=(z1>.7)&(z2>.7)&(g[:,2]>0);streaks(acc,zs.astype(np.float32),np.column_stack([x1,y1])[ok],np.column_stack([x2,y2])[ok],z1[ok],r[ok],op[ok])
    N_=2600 if REEL=='A' else 140;rr=np.random.default_rng(9).random((N_,4));B=np.array([26.,26.,14.]);t=f/24;wd=np.array([-6.,7.,-1.3])
    def fl(t,cm):
        q=rr[:,:3]*B+wd*t+np.stack([np.sin(t*3+rr[:,3]*50)*.2,np.cos(t*2.3+rr[:,1]*50)*.2,0*rr[:,0]],1);fw=-np.array(cam.a['rot'].to_matrix())[:,2]*10;ce=cam.e+fw;return (q-ce)%B-B/2+ce
    q=fl(t,cam);q2=q+wd*.45/24;x1,y1,z1=cam(q);x2,y2,z2=c2(q2);r=(.004+.007*rr[:,3])*cam.f/np.maximum(z1,.5);op=np.clip(r/1.2,.08,1)*.55*ss(.8,3.,z1)*np.clip(90/np.hypot(x2-x1,y2-y1).clip(1),0,1);r=np.clip(r,1.,11);ok=(z1>.8)&(z2>.8);streaks(acc,zs.astype(np.float32),np.column_stack([x1,y1])[ok],np.column_stack([x2,y2])[ok],z1[ok],r[ok],op[ok])
    a=gaussian_filter(acc,.7)[...,None];c=c*(1-a)+a*(np.array([.80,.84,.90]) if REEL=='A' else np.array([1.25,1.25,1.22]))
    # lens: glow, falloff, grain
    hi=np.clip(c-1.7,0,14);s4=hi[::4,::4]
    if hi.max()>.05:
        gl=sum(np.stack([gaussian_filter(s4[...,i],s)*w for i in range(3)],-1) for s,w in((3,.50),(12,.42),(40,.40)));c=c+np.stack([rs(gl[...,i],H,W,Image.BILINEAR) for i in range(3)],-1)
    c=gaussian_filter(np.minimum(c,12),(.55,.55,0))
    c=grade(np.maximum(c,0))*VG;gn=np.random.default_rng(f*7+BASE).standard_normal((H,W)).astype(np.float32);gn=gaussian_filter(gn,.75);gn/=gn.std();c=c+gn[...,None]*.0125*(1.1-.6*c.mean(-1,keepdims=True))
    Image.fromarray((np.clip(c,0,1)*255+.5).astype(np.uint8)).save(o,compress_level=1);print('POST',f,len(PP),round(time.time()-t0,1),flush=True)
