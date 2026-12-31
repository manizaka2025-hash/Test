import numpy as np,math
from mathutils import Vector,Matrix
N_FR=240
REEL_FG=True
XR=(-75,135)
PAINT={'A':((.006,.0065,.007),.35),'B':((.006,.0065,.007),.35)}
def path(x):return 2.6*np.sin(np.asarray(x)*.030)+.5*np.sin(np.asarray(x)*.071+1)
def dpath(x):return (path(x+.05)-path(x-.05))/.1
MTN={'ring':(450,1900),'h':250,'off':88,'rk':.81}
LIGHT={'A':dict(hor=(.80,.84,.88),mid=(.86,.90,.95),top=(.78,.85,.95),cl=.10,sky=1.0,sun=.55,ang=.9,sc=(1,.98,.95),dir=(-.35,.55,.8)),
'B':dict(hor=(.42,.47,.52),mid=(.30,.36,.44),top=(.34,.44,.60),cl=.35,sky=.80,sun=3.0,ang=.03,sc=(1,.90,.76),dir=(.42,.80,.36))}
CUTS={'A':[0,96,158,240],'B':[0,100,166,240]}
def cutof(r,f):return sum(f>=c-.5 for c in CUTS[r])-1
def ground(x,y):return 0.
def rocks(put,rng,path):
    for i in range(340):       # the broken line of boulders beside the track
        x=rng.uniform(-73,133);v=5.6+1.6*math.sin(x*.09)+rng.normal()*.75;s=.10+.85*rng.random()**3.2;
        if abs(v)-s*.6>3.4:put(x,float(path(x))+v,s)
    for x,v,s in((-14,5.9,1.5),(3,6.6,1.15),(17,5.6,1.0),(27,6.9,1.3),(41,6.2,1.7),(12,-6.2,1.3),(20.5,-7.4,1.6),(34,-5.6,1.0),(-26,7.5,1.8),(55,7.,1.4),(70,6.4,1.2),(84,5.8,1.6),(97,-6.4,1.4),(108,6.8,1.3),(64,-7.2,1.1),(-44,6.4,1.4)):put(x,float(path(x))+v,s)
    if REEL_FG:
        for i in range(150):x=rng.uniform(-73,133);put(x,float(path(x))-rng.uniform(2.5,3.6),.07+.26*rng.random()**2)
    for i in range(640):
        x=rng.uniform(-73,133);v=rng.choice([-1,1])*(4.2+rng.random()**1.3*50);put(x,float(path(x))+v,.06+.55*rng.random()**5)
def wob(t,s):return math.sin(t*1.9+s)*.5+math.sin(t*3.7+s*2.1)*.3+math.sin(t*7.1+s*3.7)*.13
def lerp(a,b,u):return a+(b-a)*u
def shot(R,t,k=None):
    f=t*24;k=cutof(R,round(f)) if k is None else k;u0=CUTS[R][k]/24;d=(CUTS[R][k+1]-CUTS[R][k])/24;tt=t-u0;u=tt/d;tt=tt
    v={'A':(34.,33.,36.),'B':(35.,34.,37.)}[R][k];x0={'A':(-45,-30,-40),'B':(-62,-20,-30)}[R][k]
    x=x0+v*tt;y=float(path(x));yaw=math.atan(float(dpath(x)))+.02*math.sin(t*1.3)
    if (R,k)==('A',0):yaw+=.10*math.sin(tt*1.9+.5)
    z=-.062+.030*math.sin(t*11.1)+.020*math.sin(t*19.3+1)+.022*math.sin(t*6.3+2);roll=.020*math.sin(t*8.2)+.014*math.sin(t*15.7+1);pit=.016*math.sin(t*9.7+.5)+.009*math.sin(t*17.9)
    P=Vector((x,y,z));F=Vector((math.cos(yaw),math.sin(yaw),0));Rr=Vector((F.y,-F.x,0));U=Vector((0,0,1))
    at=lambda a,r,h:P+F*a+Rr*r+U*(h-z)
    if R=='A':
        if k==0:e=at(lerp(25,17,u),lerp(6.5,9.5,u),lerp(10.5,7.2,u));g=at(lerp(-.6,.4,u),lerp(-.5,.2,u),.75);fv=lerp(20,22,u);fs=4
        elif k==1:e=at(lerp(5.4,1.6,u),lerp(4.2,5.6,u),lerp(.40,.58,u));g=at(lerp(1.5,.95,u),0,.85);fv=lerp(56,50,u);fs=2.8
        else:e=at(lerp(-9,-15,u),lerp(5.5,3.5,u),lerp(9,16,u));g=at(lerp(.6,3.,u),-.8,0);fv=lerp(40,46,u);fs=8
    else:
        if k==0:
            e=Vector((122,float(path(122))-1.2,1.75));g=P+U*lerp(1.35,1.0,u);fv=lerp(5.2,6.4,u*u);fs=4
        elif k==1:e=at(lerp(-9.5,-4.0,u),lerp(5.6,7.8,u),lerp(.6,1.0,u));g=at(lerp(-.2,.7,u),-.2,1.25);fv=lerp(44,46,u);fs=2.8
        else:e=Vector((26+tt*12,float(path(26))-40,lerp(2.0,3.6,u)));g=P+Vector((.9,0,3.0));fv=22;fs=5.6
    a=.0026*(1 if fv>12 else .35);g=g+Vector((wob(t,1),wob(t,4),wob(t,7)))*a*1.9*(g-e).length;dirv=g-e;q=dirv.to_track_quat('-Z','Y').to_euler()
    # soft ground keeps the wheels turning a little faster than the car travels
    return dict(car=(x,y,z,roll,pit,yaw),xc=x,wheel=(x*1.06/.365,x*1.06/.365),eye=e,rot=q,fov=math.radians(fv),focus=(P+U*.7-e).length-1.2,fstop=fs/1.,cut=k,t=tt,v=v,F=F,Rr=Rr,P=P)
