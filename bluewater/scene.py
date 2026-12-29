"""Choreography, boids, camera -> work/frames/####.bin"""
import numpy as np, numba as nb, os
W=os.environ.get('BW_WORK','work');os.makedirs(W+'/frames',exist_ok=True)
FPS=24;DUR=18;NF=FPS*DUR;SUB=2;SHUT=.45
N=5000;Cz=-13.
ss=lambda a,b,t:(lambda x:x*x*(3-2*x))(np.clip((t-a)/(b-a),0,1))
s5=lambda a,b,t:(lambda x:x*x*x*(x*(6*x-15)+10))(np.clip((t-a)/(b-a),0,1))
nrm=lambda v:v/np.linalg.norm(v,axis=-1,keepdims=True)
from scipy.interpolate import CubicSpline,PchipInterpolator
# --- hero sardine
HR=3.3;tt=np.linspace(-1,DUR+1,4001);om=.34*(1-.0*tt)
hang=lambda t:.34*t
def hero(t): a=hang(t);r=HR+.08*np.sin(t*1.3);return np.stack([r*np.cos(a),r*np.sin(a),Cz+.10*np.sin(t*.9)],-1)
# --- camera azimuth: rides with the hero then coasts to rest
w=.34*(1-ss(4.2,8.5,tt))+.022*ss(6,9,tt);cang=np.interp(0,tt,np.cumsum(w)*(tt[1]-tt[0]));cum=np.cumsum(w)*(tt[1]-tt[0])-cang
camA=lambda t:np.interp(t,tt,cum)
AF=camA(12.)
er=np.array([np.cos(AF),np.sin(AF),0]);et=np.array([-np.sin(AF),np.cos(AF),0]);ez=np.array([0,0,1.])
# --- whale
wk=[(4,-9,7,-44),(7,-7,5.5,-33),(9,-3.2,3.6,-24.5),(11,.6,1.4,-16.5),(13,2.1,-.8,-10.),(15,1.2,-2.6,-5.8),(17,-2.2,-5.6,-3.6),(19,-6.5,-10.5,-3.0),(22,-14,-18,-3.0)]
WS=CubicSpline([k[0] for k in wk],[k[1]*er+k[2]*et+k[3]*ez for k in wk])
_t=np.linspace(2,22,4000);_p=WS(_t);_s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(_p,axis=0),axis=1))]
WN=40;WL=13.6
def whale(t):
    s0=np.interp(t,_t,_s);x=np.linspace(-.6,WL+.2,WN)
    P=np.stack([np.interp(s0-x,_s,_p[:,k]) for k in range(3)],-1)
    if s0-x[-1]<0:P+=np.outer(np.minimum(s0-x,0),nrm(WS(2.1)-WS(2.)))
    F=-np.gradient(P,axis=0);F=nrm(F)
    d0=nrm(-.62*er-.78*et);roll=.25*np.sin((t-9)*.45)
    U=nrm(d0-F*(F@d0)[:,None]);R=np.cross(F,U);U=U*np.cos(roll)+R*np.sin(roll)
    u=x/WL;ph=2*np.pi*.36*t-u*3.6
    A=.10+1.05*np.clip(u-.25,0,1)**2*1.5
    P=P+U*(A*np.sin(ph))[:,None]
    F=nrm(-np.gradient(P,axis=0));U=nrm(U-F*np.sum(F*U,1)[:,None])
    fl=np.array([-.30+.22*np.sin(2*np.pi*.18*t+.5),.30+.12*np.sin(2*np.pi*.18*t-.6)])
    return P,U,fl
# --- tuna strikes
def tk(t0,pts):
    s=CubicSpline(np.array([0,1,2,3])*1.05+t0,[a*er+b*et+(Cz+c)*ez for a,b,c in pts]);return s
TU=[tk(4.4,[(-13,9,-5),(-4,3.,-1),(3.4,-1.2,.6),(7,-11,4)]),tk(4.9,[(-9,14,3),(-2,5,1.4),(1.8,-3.4,-.4),(2,-14,-4)]),tk(5.7,[(4,-16,-5),(2.6,-5,-1.2),(-1.2,2.8,.9),(-9,10,2)]),
    tk(6.5,[(-15,-7,2),(-5,-1.5,.4),(3.2,2.4,-.5),(3,13,-3)])]
TL=[1.55,1.4,1.65,1.35]
# --- camera
def cam(t):
    a=camA(t)
    out=np.array([np.cos(a),np.sin(a),0]);tan=np.array([-np.sin(a),np.cos(a),0])
    k=s5(3.6,8.8,t)
    r=HR+(.17+.10*ss(0,4,t))+k*5.6+2.6*s5(11.5,17.5,t)
    lead=(.20-.10*ss(0,3.8,t))*(1-k)
    z=Cz+.045-.02*t*(1-k)-k*1.6-1.2*ss(12,18,t)
    p=out*r+tan*lead+ez*z
    p=p+.012*np.array([np.sin(t*1.7),np.sin(t*1.3+1),np.sin(t*1.1+2)])*(1+4*k)
    H=hero(t);h2=hero(t-.055);hf=nrm(hero(t+.01)-H)
    T0=H+hf*(.045-.07*ss(.3,3,t))
    cen=np.array([0,0,Cz-.3])
    PW,UW,_=whale(t);
    lead_w=PW[int(np.interp(t,[9,13,17],[7,8,14]))]*0+np.array([np.interp(np.interp(t,[9,13,17],[1.0,3.6,6.0]),np.linspace(-.6,WL+.2,WN),PW[:,k_]) for k_ in range(3)])
    d0=nrm(T0-p);d1=nrm(cen-p);d2=nrm(lead_w-p)
    d=nrm(d0*(1-s5(3.5,6.5,t))+d1*s5(3.5,6.5,t));m=s5(8.8,11.8,t)*.94;d=nrm(d*(1-m)+d2*m)
    fov=np.interp(t,[0,3.5,8.5,18],[46,46,58,68])
    dist=np.linalg.norm(T0-p)
    foc=np.exp(np.log(max(dist-.02,.1))*(1-s5(3.8,6.5,t))+np.log(6.)*s5(3.8,6.5,t))
    ap=.0032*(1-k)+.008*k
    return p,d,ez,fov,foc,ap

@nb.njit(parallel=True,fastmath=True,cache=True)
def step(P,V,seed,dt,t,obs,obr,obv,no,camp,hp,flee,ring):
    n=len(P);h=.42;g0=np.array([-12.,-12.,-25.]);G=60
    key=np.empty(n,np.int64)
    for i in range(n):
        a=min(max(int((P[i,0]-g0[0])/h),0),G-1);b=min(max(int((P[i,1]-g0[1])/h),0),G-1);c=min(max(int((P[i,2]-g0[2])/h),0),G-1)
        key[i]=(a*G+b)*G+c
    od=np.argsort(key);st=np.zeros(G*G*G+1,np.int64)
    for i in range(n):st[key[i]+1]+=1
    for i in range(G*G*G):st[i+1]+=st[i]
    A=np.zeros((n,3))
    for i in nb.prange(n):
        x,y,z=P[i];vx,vy,vz=V[i];v=np.sqrt(vx*vx+vy*vy+vz*vz)+1e-9
        a=int((x-g0[0])/h);b=int((y-g0[1])/h);c=int((z-g0[2])/h)
        sx=sy=sz=mx=my=mz=cx=cy=cz=0.;m=0
        for ia in range(max(a-1,0),min(a+2,G)):
          for ib in range(max(b-1,0),min(b+2,G)):
            for ic in range(max(c-1,0),min(c+2,G)):
              q=(ia*G+ib)*G+ic
              for o in range(st[q],st[q+1]):
                j=od[o]
                if j==i:continue
                dx=x-P[j,0];dy=y-P[j,1];dz=z-P[j,2];d2=dx*dx+dy*dy+dz*dz
                if d2>h*h:continue
                al=(dx*vx+dy*vy+dz*vz)/v;e=np.sqrt(d2-.6*al*al+1e-8)
                if e<.17:
                    f=(.17-e)/.17/e;sx+=dx*f;sy+=dy*f;sz+=dz*f
                mx+=V[j,0];my+=V[j,1];mz+=V[j,2];cx-=dx;cy-=dy;cz-=dz;m+=1
        ax=sx*4.;ay=sy*4.;az=sz*4.
        if m>0:
            ax+=2.2*(mx/m-vx)+1.0*cx/m;ay+=2.2*(my/m-vy)+1.0*cy/m;az+=2.2*(mz/m-vz)+1.0*cz/m
        r=np.sqrt(x*x+y*y)+1e-6;s1=seed[i,0];s2=seed[i,1]
        R=ring*(.72+.5*s1);zt=-13.+1.7*(s2*2-1)*(1-.3*s1)
        # milling flow with radial + vertical spring
        sp=1.12
        ax+=1.1*(-y/r*sp-vx)-x/r*(r-R)*1.1;ay+=1.1*(x/r*sp-vy)-y/r*(r-R)*1.1;az+=-vz*.9+(zt-z)*.9
        ph=seed[i,2]*6.28
        ax+=.35*np.sin(t*1.1+ph+y*2);ay+=.35*np.sin(t*.9+ph*2+z*2);az+=.3*np.sin(t*1.3+ph*3+x*2)
        fear=0.
        for k in range(no):
            dx=x-obs[k,0];dy=y-obs[k,1];dz=z-obs[k,2];d=np.sqrt(dx*dx+dy*dy+dz*dz)+1e-6;q=obr[k]
            if d<q:
                f=(1-d/q);fear=max(fear,f);f=f*flee
                ax+=dx/d*f+obv[k,0]*f*.05;ay+=dy/d*f+obv[k,1]*f*.05;az+=dz/d*f+obv[k,2]*f*.05
        for (px,py,pz,q,s) in ((camp[0],camp[1],camp[2],.36+.22*min(max(t-3.6,0.),4.),30.),(hp[0],hp[1],hp[2],.17,22.)):
            dx=x-px;dy=y-py;dz=z-pz;d=np.sqrt(dx*dx+dy*dy+dz*dz)+1e-6
            if d<q:
                f=(1-d/q)*s;ax+=dx/d*f;ay+=dy/d*f;az+=dz/d*f
        mxa=9.+70.*fear;am=np.sqrt(ax*ax+ay*ay+az*az)
        if am>mxa:ax*=mxa/am;ay*=mxa/am;az*=mxa/am
        A[i,0]=ax;A[i,1]=ay;A[i,2]=az
        vm=1.6+4.6*fear
        nx=vx+ax*dt;ny=vy+ay*dt;nz=vz+az*dt;q=np.sqrt(nx*nx+ny*ny+nz*nz)+1e-9
        cl=max(.7,min(q,max(vm,q*.94)))/q
        A[i,0]=nx*cl;A[i,1]=ny*cl;A[i,2]=nz*cl
    return A

def main():
    r=np.random.default_rng(11);seed=r.random((N,3))
    a=r.uniform(0,2*np.pi,N);R=3.4*(.72+.5*seed[:,0]);z=Cz+1.7*(seed[:,1]*2-1)
    P=np.stack([R*np.cos(a),R*np.sin(a),z],1);V=np.stack([-np.sin(a),np.cos(a),a*0],1)*1.1
    dt=1/FPS/SUB;ph=r.uniform(0,6.28,N);D=nrm(V);turn=np.zeros(N);size=r.normal(.205,.014,N)
    kt=np.random.default_rng(5)
    tph=np.zeros(4)
    def obst(t):
        O=[];Rr=[];Vv=[]
        for s in TU:
            if s.x[0]-.6<t<s.x[-1]+.6:O.append(s(t));Rr.append(1.5);Vv.append(s(t,1))
        if t>4:
            wp,_,_=whale(t);v=(whale(t+.02)[0]-wp)/.02
            for i in range(0,WN,2):
                u=i/(WN-1);O.append(wp[i]);Rr.append(1.1+1.75*np.sin(np.pi*min(1,u*1.05+.12))**.8);Vv.append(v[i])
        k=float(s5(9.5,12.,t))   # open a sight line between lens and whale
        if k>0:
            c=cam(t)[0];wp=whale(t)[0]
            for tg in(wp[4],wp[9],wp[15]):
                for q in np.linspace(.06,.8,7):O.append(c+(tg-c)*q);Rr.append(.05+k*(.8+1.0*q));Vv.append(np.zeros(3))
        return np.array(O).reshape(-1,3),np.array(Rr),np.array(Vv).reshape(-1,3)
    def sim(t,t_o):
        nonlocal P,V,D,turn,ph
        O,Rr,Vv=obst(t_o);c=cam(t_o)[0]
        V=step(P,V,seed,dt,t_o,O,Rr,Vv,len(O),c,hero(t_o),75.,3.4)
        P=P+V*dt;sp=np.linalg.norm(V,axis=1)
        d=nrm(D*(1-.35)+nrm(V)*.35);s=np.cross(D,ez);turn=turn*.8+.2*np.clip(np.sum((d-D)*nrm(s),1)/dt,-6,6);D=d
        ph=ph+dt*2*np.pi*(1.3+2.3*sp)
    for i in range(150):sim(0,0)
    C=[]
    for f in range(NF):
        t=f/FPS
        for k in range(SUB):sim(t+k*dt,t+k*dt)
        rec=[]
        sd=SHUT/FPS
        def fishrec(p,d,up,ph,amp,turn,L,typ,sd):return [*p,*d,*up,ph,amp,turn,L,typ,sd]
        T=[]
        for q in(0,1):
            tq=t+q*sd;pp=P+V*(q*sd)
            sp=np.linalg.norm(V,axis=1)
            up=nrm(ez+.25*np.cross(D,ez)*turn[:,None]*.3)
            M=np.c_[pp,D,up,ph+q*sd*2*np.pi*(1.3+2.3*sp),.028+.012*np.clip(sp,0,4),turn*.10,size,np.zeros(N),seed[:,2]]
            h=hero(tq);hd=nrm(hero(tq+.01)-hero(tq-.01));X=[fishrec(h,hd,ez,2*np.pi*2.1*tq,.026,.10,.215,0,.37)]
            for i,s in enumerate(TU):
                if s.x[0]-.3<t<s.x[-1]+.8:
                    d=nrm(s(tq,1));ac=s(tq,2);sd_=nrm(np.cross(d,ez));lat=ac@sd_;u=nrm(ez-.05*lat*-sd_)
                    X.append(fishrec(s(tq),d,u,2*np.pi*4.2*tq+i,.035,np.clip(lat*.02,-.35,.35),TL[i],1,.1+.2*i))
            T.append(np.concatenate([M,np.array(X)]).astype(np.float32))
        wa=[whale(t+q*sd) for q in(0,1)] if t>5 else None
        c0,c1=cam(t),cam(t+sd)
        with open(f'{W}/frames/{f:04d}.bin','wb') as o:
            np.array([f,len(T[0]),WN if wa else 0,0],np.int32).tofile(o)
            for c in(c0,c1):np.array([*c[0],*c[1],*c[2],c[3],c[4],c[5]],np.float32).tofile(o)
            np.array([t],np.float32).tofile(o);T[0].tofile(o);T[1].tofile(o)
            if wa:
                for p,u,fl in wa:np.c_[p,u].astype(np.float32).tofile(o);fl.astype(np.float32).tofile(o)
        C.append(c0[0])
    C=np.array(C);print('cam speed max m/s',np.linalg.norm(np.diff(C,axis=0),axis=1).max()*FPS)
    dm=[np.linalg.norm(whale(f/FPS)[0]-C[f],axis=1).min() for f in range(130,NF)];print('whale min dist',min(dm),'at',(130+int(np.argmin(dm)))/FPS)
    print('school radius',np.percentile(np.linalg.norm(P[:,:2],axis=1),[5,50,95]),np.percentile(P[:,2],[5,50,95]))
if __name__=='__main__':main()
