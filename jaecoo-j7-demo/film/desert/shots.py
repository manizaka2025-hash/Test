# One 20 s take. Screen time s runs evenly; world time T(s) is ramped, so car, wheels, dust and motion blur all slow together.
import numpy as np,math
from mathutils import Vector
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
N_FR=480;FPS=24;V=300/3.6;SLOW=24/1000          # 1000 fps footage played at 24
RAMP=((7.15,7.85),(12.95,13.65));X0CAR=0.
_s=np.linspace(-1,21,22001);sm=lambda a,b,x:(lambda t:t*t*t*(t*(t*6-15)+10))(np.clip((x-a)/(b-a),0,1))
_r=np.exp(math.log(SLOW)*(sm(*RAMP[0],_s)-sm(*RAMP[1],_s)));_T=np.cumsum(_r)*(_s[1]-_s[0]);_T-=np.interp(0,_s,_T)
def T(s):return float(np.interp(s,_s,_T))
def rate(s):return float(np.interp(s,_s,_r))
XS=V*T(7.9);XE=V*T(12.9);XEND=V*T(20)
def path(x):x=np.asarray(x,float);return 9*np.sin(x*.0058+.4)+1.2*np.sin(x*.017+1)
def dpath(x):return (path(x+.05)-path(x-.05))/.1
# drone in the car's frame: angle from the nose (-90 right side, 0 front, 90 left, 180 rear), radius, height, lens, roll trim
K=np.array([
# s     ang    R    h    fov
[-1.,  -160,  34.,10.0,  84],
[0.,   -166,  27., 7.5,  84],
[1.5,  -196,  14., 2.7,  86],
[3.0,  -163,  8.8, 1.5,  88],
[4.4,  -191,  7.2, 1.9,  90],
[5.5,  -152,  6.4, 1.15, 90],
[6.5,   -95,  5.3, .85,  88],
[7.3,   -28,  6.0, .72,  80],
[7.8,     0,  6.0, .66,  72],
[8.9,    78,  8.3, .52,  66],
[9.7,   132,  8.0, 1.1,  66],
[10.5,  188,  7.2, 2.2,  68],
[11.3,  243,  8.0, 1.6,  66],
[12.1,  298,  7.3, .55,  68],
[12.95, 360,  5.8, .68,  76],
[13.6,  415,  6.0, 1.0,  84],
[14.5,  492,  6.8, 1.5,  90],
[15.5,  534,  8.2, 1.9,  92],
[16.8,  552, 10.0, 1.7,  90],
[18.1,  531, 13.0, 2.4,  86],
[19.2,  538, 21.0, 4.8,  82],
[20.,   541, 33.0, 8.5,  80],
[21.,   542, 47.0,13.0,  78]])
_g=np.linspace(-1,21,5281);_K=[gaussian_filter1d(PchipInterpolator(K[:,0],K[:,i])(_g),.17*240,mode='nearest') for i in range(1,5)]
# banking: the drone leans into its sideways acceleration, as a real quad does
_a=np.radians(_K[0]);_lat=_K[1]*np.sin(_a);_acc=gaussian_filter1d(np.gradient(np.gradient(_lat,_g),_g),20);_w=np.gradient(_a,_g);_roll=np.clip(_w*.085,-.24,.24)+np.clip(_acc*.006,-.20,.20);_roll=gaussian_filter1d(_roll,30)
def wob(t,s):return math.sin(t*1.9+s)*.5+math.sin(t*3.7+s*2.1)*.3+math.sin(t*7.1+s*3.7)*.13
def carpose(w):
    x=X0CAR+V*w;y=float(path(x));yaw=math.atan(float(dpath(x)))+.016*math.sin(w*1.3)
    z=-.058+.016*math.sin(w*13.1)+.010*math.sin(w*23.3+1);roll=.011*math.sin(w*8.2)+.007*math.sin(w*19.7+1);pit=.009*math.sin(w*11.7+.5)+.005*math.sin(w*21.9)
    return x,y,z,roll,pit,yaw
def shot(f):
    s=f/FPS;w=T(s);r=rate(s);x,y,z,roll,pit,yaw=carpose(w);P=Vector((x,y,z));yw=math.atan(float(dpath(x)));F=Vector((math.cos(yw),math.sin(yw),0));L=Vector((-F.y,F.x,0));U=Vector((0,0,1))
    a,R,h,fv=[float(np.interp(s,_g,k)) for k in _K];a=math.radians(a);G=Vector((x,y,0))
    e=G+F*(R*math.cos(a))+L*(R*math.sin(a)*.94)+U*h
    q=.25+.75*r                                          # the airframe shakes at speed and goes still in slow motion
    e=e+Vector((wob(s*1.3,2),wob(s*1.3,5),wob(s*1.5,8)*.6))*(.12*q)
    far=min(max((R-6)/20,0),1);g=G+F*(.25*(1-far)+1.5*far)+U*(.80+.25*far)+F*(math.cos(a)*-.15)
    d=(g-e).length;jt=.0045*r;g=g+Vector((wob(s*2.1,1),wob(s*2.1,4),wob(s*2.1,7)))*(.018*q*d)+Vector((math.sin(s*61),math.sin(s*73+1),math.sin(s*67+2)))*jt*d*.35
    Q=(g-e).to_track_quat('-Z','Y');ro=float(np.interp(s,_g,_roll))+.018*q*wob(s*1.7,3)
    from mathutils import Quaternion
    Q=Q@Quaternion((0,0,1),-ro)
    return dict(car=(x,y,z,roll,pit,yaw),xc=x,wheel=x*1.03/.365,eye=e,rot=Q,fov=math.radians(fv),focus=max(d-1.3,1.),fstop=5.6 if r>.3 else 3.2,F=F,L=L,P=P,w=w,rate=r,s=s,ang=math.degrees(a),R=R)
SUN_AZ=math.radians(52);SUN_EL=math.radians(13)
SUN=(math.cos(SUN_AZ)*math.cos(SUN_EL),math.sin(SUN_AZ)*math.cos(SUN_EL),math.sin(SUN_EL))
# ---- thrown sand: every particle follows from its birth number alone, so any frame can be drawn at any world time
LIFE={'puff':2.1,'mist':3.4,'grain':.9,'chunk':.8};RATE={'puff':800,'mist':260,'grain':16000,'chunk':1500}
WH=((1.33,-.80),(1.33,.80),(-1.34,-.80),(-1.34,.80))
def shutter(r):return .10+.40*min(max((r-.024)/.5,0),1)   # 180 degrees at speed, 36 degrees when time stops: every grain sharp
def born(w,kind):
    return np.arange(int(math.floor((w-LIFE[kind])*RATE[kind])),int(math.floor(w*RATE[kind]))+1)
def where(ids,w,kind):
    """positions (4 wheels stacked), age fraction, and 7 random numbers for particle numbers `ids` at world time w"""
    life=LIFE[kind];out=[];tb=ids/RATE[kind]
    for k,(ax,ay) in enumerate(WH):
        H=((ids[:,None]*7+k).astype(np.uint64)*np.array([0x9E3779B97F4A7C15,0xC2B2AE3D27D4EB4F,0x165667B19E3779F9,0xD6E8FEB86659FD93,0xA0761D6478BD642F,0xE7037ED1A0B428DB,0x8EBC6AF09C88C6E3],np.uint64));H^=H>>np.uint64(29);H*=np.uint64(0xBF58476D1CE4E5B9);H^=H>>np.uint64(32)
        U=(H&np.uint64(0xFFFFFF)).astype(float)/0xFFFFFF;g=U*2-1;age=np.maximum(w-tb,0);ok=(w>=tb)&(age<life)
        xc=X0CAR+V*tb;yw=np.arctan(dpath(xc));c,s=np.cos(yw),np.sin(yw);px=xc+c*ax-s*ay;py=path(xc)+s*ax+c*ay;side=np.sign(ay);rear=ax<0
        if kind in('grain','chunk'):fw=V*(.05+.50*U[:,0]**1.2);la=side*(.6+9.5*U[:,1]**1.5)+g[:,2]*2.2;up=1.0+8.5*U[:,3]**1.7;dr=1.3 if kind=='grain' else .5;gr=9.8
        elif kind=='puff':fw=V*(.20+.34*U[:,0]);la=side*(.5+8.*U[:,1]**1.3)+g[:,2]*(4.2 if rear else 1.8);up=.8+(19. if rear else 9.)*U[:,3]**1.5;dr=3.2;gr=.8
        else:fw=V*(.18+.25*U[:,0]);la=side*(.4+4.5*U[:,1])+g[:,2]*2.;up=1.5+15.*U[:,3];dr=2.2;gr=.25
        e=(1-np.exp(-dr*age))/dr;f_=fw*e;l=la*e;z=.05+up*e-.5*gr*age**2/(1+dr*age*.6)
        sp=.10+.20*np.minimum(age*6,3);x=px+c*f_-s*l+g[:,4]*sp-.8*age;y=py+s*f_+c*l+g[:,5]*sp-1.6*age
        out.append(np.column_stack([x,y,z,np.where(ok,age/life,2.),U]))
    return np.concatenate(out)
def gust(tb):
    """the tyres bite unevenly: dust leaves in billows"""
    n=sum(a*np.sin(tb*f+p) for a,f,p in((.5,17,0),(.4,31.7,1.3),(.35,53.9,4.),(.25,97.,2.2)));return .62+.42*n
