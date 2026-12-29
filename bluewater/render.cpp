// CPU ray tracer for "Blue Water": skinning, waves+caustics, single-scatter water, procedural materials.
#include <embree4/rtcore.h>
#include <OpenImageDenoise/oidn.hpp>
#include <immintrin.h>
#include <atomic>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <functional>
#include <string>
#include <thread>
#include <vector>
using std::min;using std::max;using std::vector;
struct V3{float x,y,z;V3(float a=0):x(a),y(a),z(a){}V3(float a,float b,float c):x(a),y(b),z(c){}};
#define OP(o) inline V3 operator o(V3 a,V3 b){return{a.x o b.x,a.y o b.y,a.z o b.z};}
OP(+)OP(-)OP(*)OP(/)
inline V3&operator+=(V3&a,V3 b){a=a+b;return a;}inline V3&operator*=(V3&a,V3 b){a=a*b;return a;}
inline float dot(V3 a,V3 b){return a.x*b.x+a.y*b.y+a.z*b.z;}
inline V3 cross(V3 a,V3 b){return{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
inline float len(V3 a){return sqrtf(dot(a,a));}inline V3 nrm(V3 a){return a*(1/max(len(a),1e-12f));}
inline float cl(float x,float a=0,float b=1){return min(max(x,a),b);}
inline float ss(float a,float b,float x){x=cl((x-a)/(b-a));return x*x*(3-2*x);}
template<class T>inline T mix(T a,T b,float t){return a*(1-t)+b*t;}
inline V3 ex(V3 a){return{expf(a.x),expf(a.y),expf(a.z)};}
const float PI=3.14159265f;
struct Rng{uint32_t s;float operator()(){s=s*747796405u+2891336453u;uint32_t w=((s>>((s>>28)+4))^s)*277803737u;return((w>>22)^w)*2.3283064e-10f*.9999999f;}};
inline uint32_t hsh(uint32_t a){a^=a>>16;a*=0x7feb352d;a^=a>>15;a*=0x846ca68b;a^=a>>16;return a;}
inline float h3(int x,int y,int z){return hsh(x*73856093u^y*19349663u^z*83492791u)*2.3283064e-10f;}
float vn(V3 p){int x=floorf(p.x),y=floorf(p.y),z=floorf(p.z);float a=p.x-x,b=p.y-y,c=p.z-z;a=a*a*(3-2*a);b=b*b*(3-2*b);c=c*c*(3-2*c);
 auto L=[&](int k){return mix(mix(h3(x,y,z+k),h3(x+1,y,z+k),a),mix(h3(x,y+1,z+k),h3(x+1,y+1,z+k),a),b);};return mix(L(0),L(1),c);}
float fbm(V3 p,int o){float s=0,a=.5;for(int i=0;i<o;i++){s+=a*vn(p);p=p*2.03f+V3(17.1f,3.7f,9.2f);a*=.5f;}return s;}

int NT=4;float PIX=.0009f; // pixel footprint per metre, set from the output height
void par(int n,int g,const std::function<void(int,int)>&f){std::atomic<int>i{0};vector<std::thread>t;for(int k=0;k<NT;k++)t.emplace_back([&,k]{for(;;){int a=i.fetch_add(g);if(a>=n)break;for(int j=a;j<min(n,a+g);j++)f(j,k);}});for(auto&x:t)x.join();}
struct Mesh{int nv,nt;vector<float>V;vector<uint32_t>F;};
Mesh load(std::string p){Mesh m;FILE*f=fopen(p.c_str(),"rb");if(!f){perror(p.c_str());exit(1);}int h[2];if(fread(h,4,2,f)!=2)exit(1);m.nv=h[0];m.nt=h[1];m.V.resize(m.nv*6);m.F.resize(m.nt*3);if(!fread(m.V.data(),4,m.V.size(),f)||!fread(m.F.data(),4,m.F.size(),f))exit(1);fclose(f);return m;}
struct Cam{V3 p,d,u;float fov,foc,ap;};struct Fish{V3 p,d,u;float ph,amp,turn,L,typ,sd;};struct Node{V3 p,u;};

// ---------------------------------------------------------------- water
const V3 SUNW=nrm(V3(-.19f,.52f,.97f));               // toward the sun, already refracted into the water
const V3 SIG(.140f,.060f,.047f),KD(.11f,.045f,.032f);const float ZR=-13;
const int TN=1024;const float TILE=11;
struct Water{vector<float>hx,hy,c,c2;
 void build(float t){int n=TN;hx.assign(n*n,0);hy=hx;c=hx;c2=hx;struct W{int a,b;float A,w,p;};vector<W>w;Rng r{77};
  for(int i=0;i<46;i++){float k=2+11*powf(r(),1.5f),th=.9f+(r()-.5f)*3.0f;int a=lrintf(k*cosf(th)),b=lrintf(k*sinf(th));if(!a&&!b)continue;float K=2*PI*sqrtf(a*a+b*b)/TILE;w.push_back({a,b,.105f/K/sqrtf(46*.5f)*2.0f,sqrtf(9.81f*K),r()*6.283f});}
  par(n,8,[&](int y,int){for(auto&q:w){float s=2*PI/TILE,f0=2*PI*q.b*y/n+q.p-q.w*t;float cs=cosf(f0),sn=sinf(f0),dc=cosf(2*PI*q.a/n),ds=sinf(2*PI*q.a/n);float gx=q.A*q.a*s,gy=q.A*q.b*s;
   for(int x=0;x<n;x++){hx[y*n+x]+=gx*cs;hy[y*n+x]+=gy*cs;float c_=cs*dc-sn*ds;sn=sn*dc+cs*ds;cs=c_;}}});
  // refract a photon sheet through the slopes and splat it at a focal plane
  auto splat=[&](vector<float>&o,float foc){vector<vector<float>>acc(NT,vector<float>(n*n,0));const int S=2;
   par(n*S,16,[&](int j,int k){auto&A=acc[k];for(int i=0;i<n*S;i++){float u=(float)i/S,v=(float)j/S;int x0=u,y0=v,x1=(x0+1)%n,y1=(y0+1)%n;float a=u-x0,b=v-y0;
     auto B=[&](vector<float>&h){return mix(mix(h[y0*n+x0],h[y0*n+x1],a),mix(h[y1*n+x0],h[y1*n+x1],a),b);};
     float X=u-foc*.25f*B(hx)*n/TILE+4*n,Y=v-foc*.25f*B(hy)*n/TILE+4*n;int xi=X,yi=Y;a=X-xi;b=Y-yi;
     #define Q(dx,dy,w) A[((yi+dy)%n)*n+(xi+dx)%n]+=w
     Q(0,0,(1-a)*(1-b));Q(1,0,a*(1-b));Q(0,1,(1-a)*b);Q(1,1,a*b);}});
   par(n,16,[&](int y,int){for(int i=y*n;i<y*n+n;i++){float s=0;for(auto&A:acc)s+=A[i];o[i]=s/(S*S);}});
   for(int p=0;p<3;p++){vector<float>q=o;par(n,16,[&](int y,int){for(int x=0;x<n;x++){float s=0;for(int d=-1;d<=1;d++)for(int e=-1;e<=1;e++)s+=q[((y+d+n)%n)*n+(x+e+n)%n];o[y*n+x]=s/9;}});}};
  splat(c,9);splat(c2,17);}
 float S(const vector<float>&h,float x,float y)const{const int n=TN;x=x/TILE*n;y=y/TILE*n;float fx=floorf(x),fy=floorf(y);float a=x-fx,b=y-fy;int X=((int)fx)&(n-1),Y=((int)fy)&(n-1),x1=(X+1)&(n-1),y1=(Y+1)&(n-1);return mix(mix(h[Y*n+X],h[Y*n+x1],a),mix(h[y1*n+X],h[y1*n+x1],a),b);}
 float caust(V3 p)const{float k=-p.z/SUNW.z;float x=p.x+SUNW.x*k,y=p.y+SUNW.y*k;float a=S(c,x,y);float b=S(c2,.31f*x-.21f*y,.21f*x+.31f*y);float c=.16f+.95f*powf(a,2.f)*(.4f+.6f*b);return c/(1+.24f*c);}
 float shaft(V3 p)const{float k=-p.z/SUNW.z;float x=p.x+SUNW.x*k,y=p.y+SUNW.y*k;float b=S(c2,.52f*x-.2f*y,.2f*x+.52f*y),a=S(c2,.17f*y+.1f*x,.17f*x-.1f*y);return cl(powf(a*b,1.7f),0,6);}
 V3 normal(float x,float y)const{float a=S(hx,x,y)+.55f*S(hx,.27f*x+.1f*y,.27f*y-.1f*x),b=S(hy,x,y)+.55f*S(hy,.27f*x+.1f*y,.27f*y-.1f*x);a+=.17f*S(hx,3.3f*y,-3.3f*x);b+=.17f*S(hy,3.3f*y,-3.3f*x);return nrm(V3(-a,-b,1));}
}water;
inline V3 dep(float z){return ex(KD*(min(z,0.f)-ZR));}
V3 Lenv(V3 d,float z){static const V3 h(.0035f,.058f,.128f),u(2.3f,1.80f,1.42f),dn(2.0f,1.75f,1.55f);V3 k=d.z>0?u*(d.z*(.35f+.65f*d.z)*1.25f):dn*d.z;return h*ex(k)*dep(z);}
inline float hg(float c,float g){return (1-g*g)/(4*PI*powf(1+g*g-2*g*c,1.5f));}
V3 sunE(float z){return V3(2.5f,3.5f,3.3f)*dep(z);}
V3 sky(V3 d){static const V3 S=[]{V3 s=SUNW;float k=1.333f;float x=s.x*k,y=s.y*k;return nrm(V3(x,y,sqrtf(max(.01f,1-x*x-y*y))));}();float c=max(0.f,dot(d,S));
 V3 L=mix(V3(1.75f,1.95f,2.05f),V3(.62f,1.05f,1.5f),powf(max(d.z,0.f),.6f));L*=.45f+1.15f*fbm(V3(d.x/(d.z+.25f)*2.2f,d.y/(d.z+.25f)*2.2f,3),4);return L+V3(1.f,.93f,.8f)*(2.0f*powf(c,6)+7*powf(c,60)+60*powf(c,900));}
V3 surface(V3 p,V3 d){V3 n=water.normal(p.x,p.y);float ci=max(dot(d,n),1e-3f);float e=1.333f,k=1-e*e*(1-ci*ci);V3 r=nrm(d-n*(2*ci));if(r.z>-.02f)r.z=-.02f;V3 R=Lenv(nrm(r),-1)*1.15f+V3(.004f,.02f,.026f);
 if(k<=0)return R;float ct=sqrtf(k);float rs=(e*ci-ct)/(e*ci+ct),rp=(ci-e*ct)/(ci+e*ct);float F=.5f*(rs*rs+rp*rp);return mix(sky(nrm(d*e+n*(ct-e*ci))),R,F);}
V3 envS(V3 d,float z){V3 L=Lenv(d,z);if(d.z>.5f)L+=V3(.6f,1.1f,1.2f)*dep(z)*ss(.60f,.74f,d.z);return L;}

// ---------------------------------------------------------------- scene
RTCDevice dev;Mesh M[4],WM;
struct Geo{vector<V3>a,b,n;vector<uint32_t>F;vector<const float*>at;vector<int>inst;};
Geo G,GW;vector<Fish>F0,F1;RTCScene scn,wscn;bool hasW;
void normalsPar(Geo&g,const vector<int>&vo,const vector<int>&to){g.n.resize(g.a.size());par(vo.size()-1,32,[&](int k,int){for(int i=vo[k];i<vo[k+1];i++)g.n[i]=V3(0);for(int i=to[k]*3;i<to[k+1]*3;i+=3){uint32_t*f=&g.F[i];V3 n=cross(g.a[f[1]]-g.a[f[0]],g.a[f[2]]-g.a[f[0]]);for(int j=0;j<3;j++)g.n[f[j]]+=n;}for(int i=vo[k];i<vo[k+1];i++)g.n[i]=nrm(g.n[i]);});}
void normals(Geo&g){g.n.assign(g.a.size(),V3(0));for(size_t i=0;i<g.F.size();i+=3){uint32_t*f=&g.F[i];V3 n=cross(g.a[f[1]]-g.a[f[0]],g.a[f[2]]-g.a[f[0]]);for(int k=0;k<3;k++)g.n[f[k]]+=n;}for(auto&n:g.n)n=nrm(n);}
inline V3 skin(const Fish&f,const float*v){float L=f.L,x=v[0],q=x-.36f;V3 s=nrm(cross(f.d,f.u)),u=cross(s,f.d);
 float A=f.amp*(.22f-.55f*x+2.6f*x*x),w=6.2f;float ph=f.ph-w*x;float lat=A*sinf(ph)+f.turn*q*q;
 float sl=f.amp*(-.55f+5.2f*x)*sinf(ph)-A*w*cosf(ph)+2*f.turn*q;float c=1/sqrtf(1+sl*sl);
 float lag=v[3]==1?.0f:0.f;(void)lag;return f.p+(f.d*(-q-(-sl*c)*v[1]*-1)+s*(lat+v[1]*c)+u*v[2])*L;}
V3 wskin(const vector<Node>&N,const float*fl,const float*v){V3 r(v[0],v[1],v[2]);if(v[4]!=0){float sg=v[4]>0?1:-1;V3 o(3.75f,1.12f*sg,-.62f);float a=fl[sg>0?0:1]*fabsf(v[4])*(.7f+.6f*v[5]);V3 q=r-o;float c=cosf(a),s=sinf(a)*sg;r=o+V3(q.x,q.y*c-q.z*s,q.y*s+q.z*c);}
 int n=N.size();float dx=(13.6f+.8f)/(n-1),t=cl((r.x+.6f)/dx,0,n-1.001f);int i=t;t-=i;auto P=[&](int k){return N[min(max(k,0),n-1)].p;};
 V3 p0=P(i-1),p1=P(i),p2=P(i+1),p3=P(i+2);V3 p=(p1*2+(p2-p0)*t+(p0*2-p1*5+p2*4-p3)*(t*t)+(p1*3-p0-p2*3+p3)*(t*t*t))*.5f;V3 T=nrm(mix(p2-p0,p3-p1,t));V3 u=nrm(mix(N[i].u,N[min(i+1,n-1)].u,t));u=nrm(u-T*dot(u,T));V3 s=cross(T*-1.f,u);return p+s*r.y+u*r.z;}
RTCGeometry attach(RTCScene s,Geo&g,int id){RTCGeometry q=rtcNewGeometry(dev,RTC_GEOMETRY_TYPE_TRIANGLE);rtcSetGeometryTimeStepCount(q,2);g.a.push_back(V3());g.b.push_back(V3());
 rtcSetSharedGeometryBuffer(q,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT3,g.a.data(),0,12,g.a.size()-1);rtcSetSharedGeometryBuffer(q,RTC_BUFFER_TYPE_VERTEX,1,RTC_FORMAT_FLOAT3,g.b.data(),0,12,g.a.size()-1);
 rtcSetSharedGeometryBuffer(q,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT3,g.F.data(),0,12,g.F.size()/3);rtcSetGeometryBuildQuality(q,RTC_BUILD_QUALITY_MEDIUM);rtcCommitGeometry(q);rtcAttachGeometryByID(s,q,id);rtcReleaseGeometry(q);return q;}

struct Hit{float t;int g,prim;float u,v;};
Hit isect(RTCScene s,V3 o,V3 d,float tn,float tf,float tm){RTCRayHit r;r.ray={o.x,o.y,o.z,tn,d.x,d.y,d.z,tm,tf,~0u,0,0};r.hit.geomID=RTC_INVALID_GEOMETRY_ID;r.hit.instID[0]=RTC_INVALID_GEOMETRY_ID;rtcIntersect1(s,&r);if(r.hit.geomID==RTC_INVALID_GEOMETRY_ID)return{tf,-1,0,0,0};return{r.ray.tfar,(int)r.hit.geomID,(int)r.hit.primID,r.hit.u,r.hit.v};}
bool occ(RTCScene s,V3 o,V3 d,float tf,float tm){RTCRay r={o.x,o.y,o.z,2e-4f,d.x,d.y,d.z,tm,tf,~0u,0,0};rtcOccluded1(s,&r);return r.tfar<0;}
V3 cosdir(V3 n,float a,float b){float r=sqrtf(a),p=2*PI*b;V3 t=nrm(fabsf(n.z)<.9f?cross(n,V3(0,0,1)):cross(n,V3(1,0,0))),s=cross(n,t);return nrm(t*(r*cosf(p))+s*(r*sinf(p))+n*sqrtf(1-a));}

// ---------------------------------------------------------------- materials (all in rest space)
struct Mat{V3 alb;float mir=0,rough=.3f,spec=.04f,trans=0,alpha=1;V3 tint=V3(1);};
// one overlapping fish scale lattice: returns dome height, id
float scales(float x,float z,float s,int&id){ // front scale overlaps the one behind it: scalloped rear edges
 float gx=x/s*1.55f;int c=floorf(gx);id=0;for(int i=c-2;i<=c+1;i++){float oz=(i&1)*.5f,gz=z/s-oz;int j=floorf(gz+.5f);float dx=(gx-i-.5f)/1.55f,dz=gz-j;float rr=sqrtf(dx*dx*1.1f+dz*dz);if(rr<.62f){id=i*131+j*7919;return rr/.62f;}}return 1;}
float fishBump(V3 r,int typ,float v,float lod){float h=0;if(typ==0){if(r.x>.235f&&r.x<.84f&&lod>0){int id;float q=scales(r.x,r.z,.0165f,id);h+=((.35f*q-q*q*q*q*q*q)*.0011f+.00005f*sinf(q*42)*ss(1.f,.8f,q))*lod;}
  else if(r.x>.10f&&r.x<.235f){float a=atan2f(r.z+.03f+(r.x-.1f)*.1f,r.x-.03f);h+=.00016f*sinf(a*120+3*vn(r*40))*ss(.12f,.16f,r.x)*ss(.02f,-.02f,r.z)*lod;}
  h+=(.0011f*vn(r*60)+(r.x<.24f?.00055f*fbm(r*170,2):.0001f*vn(r*300)))*(r.x<.235f?1.f:.3f)*lod;}
 else h+=.0007f*vn(r*90)*lod;return h;}
float wmouth(float x){float k=cl((x-1.9f)/1.25f);return .16f+.10f*sinf(cl(x/3.1f)*PI)-.62f*k*k;}
float pleat(V3 r){float zm=wmouth(r.x);float m=ss(.35f,.9f,r.x)*ss(7.2f,5.6f,r.x)*ss(zm-.18f,zm-.34f,r.z)*ss(3.9f,3.3f,r.x-(r.z<-.75f?9.f:0.f));if(m<=0)return 0;float a=atan2f(-(r.z-.55f),fabsf(r.y)*1.05f)/(PI*.5f);a+=.004f*sinf(r.x*3+a*30);float n=17;float f=fabsf(a*n-floorf(a*n)-.5f)*2;return m*ss(.62f,1.f,f);}
float whaleBump(V3 r,bool flip){float h=.006f*fbm(r*9,3)+.0022f*vn(r*48);if(!flip)h-=.045f*pleat(r);float s=vn(V3(r.x*1.3f,r.y*5+r.z*5,r.z*2));h+=.002f*s;h+=.0042f*fbm(r*31,3)+.0011f*vn(r*120);float c=fabsf(vn(V3(r.x*7,r.y*16+r.z*13,r.z*7-r.x*3))-.5f);h-=.0008f*ss(.07f,.0f,c);return h;}
Mat fishMat(const Fish&f,V3 r,int part,float u,float v,float lod,float&tilt1,float&tilt2,Rng&g){Mat m;tilt1=tilt2=0;bool tuna=f.typ>.5f;float sd=f.sd;
 if(part==2){float q=sinf(u*PI/2);float n=vn(V3(cosf(v)*6,sinf(v)*6,q*3+sd*9));m.alb=mix(V3(.17f,.16f,.11f),V3(.32f,.32f,.27f),n);if(!tuna)m.alb=mix(m.alb,V3(.55f,.42f,.18f),ss(.7f,.5f,q)*.6f);m.alb=mix(V3(.004f),m.alb,ss(.60f,.65f,q));m.alb=m.alb*mix(1.f,.25f,ss(.84f,.98f,q));m.mir=.30f*ss(.60f,.67f,q)*.6f;m.rough=.30f;m.spec=.35f;return m;}
 if(part==1){float ray=.5f+.5f*cosf(u*PI*2*(tuna?9:13));if(tuna){bool yel=r.x>.52f&&r.x<.90f;m.alb=yel?V3(.62f,.42f,.03f):V3(.035f,.05f,.07f);m.trans=.2f;m.alpha=.97f;}
  else{m.alb=mix(V3(.09f,.11f,.11f),V3(.15f,.18f,.17f),ray);if(r.x>.84f)m.alb=mix(m.alb,V3(.09f,.12f,.12f),.55f+.45f*ss(.7f,1.f,v));m.alpha=mix(.90f,mix(.30f,.62f,ray),ss(0.f,.35f,v));if(r.x>.84f)m.alpha=mix(m.alpha,.96f,.75f);m.trans=.45f;}m.spec=.004f;m.rough=.5f;return m;}
 float nz=vn(V3(r.x*25,r.z*25,sd*31));
 if(tuna){float b=ss(.12f,.42f,v+.10f*(nz-.5f));V3 flank=mix(V3(.62f,.66f,.66f),V3(.46f,.55f,.60f),ss(-.5f,.2f,v));m.alb=mix(flank*.75f,V3(.010f,.028f,.055f),b);m.mir=mix(.42f,.10f,b);m.rough=.20f;m.tint=mix(V3(.92f,.96f,1.f),V3(.35f,.55f,.8f),b);float ye=expf(-powf((v-.20f)/.07f,2))*ss(.15f,.35f,r.x);m.alb=mix(m.alb,V3(.42f,.36f,.10f),ye*.35f);m.spec=.05f;tilt2=(nz-.5f)*.06f;
  float bar=.5f+.5f*sinf(r.x*95+sinf(v*3));m.alb=m.alb*(1-.10f*bar*(1-b)*ss(.3f,.4f,r.x));return m;}
 // sardine
 float b=ss(.36f,.56f,v+.12f*(nz-.5f));bool head=r.x<.232f-.035f*(v+.15f)*(v+.15f);
 V3 back=mix(V3(.018f,.075f,.095f),V3(.03f,.12f,.12f),nz),fl=mix(V3(.70f,.73f,.70f),V3(.80f,.82f,.80f),nz);
 m.alb=mix(fl*.55f,back,b);m.mir=mix(.62f,.16f,b);m.rough=.22f;m.tint=mix(V3(.95f,.97f,.96f),V3(.35f,.75f,.80f),b);
 float gold=expf(-powf((v-.40f)/.10f,2));m.alb=mix(m.alb,V3(.34f,.33f,.16f),gold*.45f);m.tint=mix(m.tint,V3(1.f,.88f,.55f),gold*.5f);
 int id=0;if(!head){float h=scales(r.x,r.z,.0165f,id);float e=ss(1.f,.86f,h);float k=lod;m.alb=m.alb*mix(1.f,.70f+.30f*e,k);float a=hsh(id*31+(int)(sd*9999))*2.3283064e-10f,c=hsh(id*57+(int)(sd*9999)+5)*2.3283064e-10f;tilt1=(a-.5f)*.10f*lod;tilt2=(c-.5f)*.12f*lod;m.mir*=mix(1.f,.88f+.2f*a,lod);m.rough=mix(.30f,.16f+.12f*c,lod);
  float s0=.265f,sp=.058f;float kx=roundf((r.x-s0)/sp);if(kx>=0&&kx<9){float jx=h3(kx,sd*999,1)-.5f,jr=h3(kx,sd*999,2);float d=len(V3((r.x-s0-kx*sp-jx*.012f)/1.1f,0,(v-.20f)*.075f));float q=ss(.0115f*(.55f+.6f*jr),.004f,d+.004f*(nz-.5f));m.alb=m.alb*(1-.88f*q);m.mir*=1-.8f*q;}}
 else{m.mir*=.80f;m.rough=.20f+.15f*nz;m.tint=mix(m.tint,V3(1.f,.90f,.68f),.35f);m.alb=m.alb*(.45f+.55f*nz+.65f*fbm(r*95+V3(sd*7),3));m.mir*=.70f+.55f*vn(r*130);{float vz=fabsf(vn(V3(r.x*45,sd*9,r.z*70))-.5f);m.alb=m.alb*(1-.35f*ss(.05f,.0f,vz));}float sn=ss(.05f,.0f,r.x);m.alb=mix(m.alb,V3(.10f,.13f,.12f),sn*.7f);m.mir*=1-.6f*sn;
  float zm=-.30f-.35f*r.x/.062f;if(r.x<.066f)m.alb=m.alb*(1-.60f*expf(-powf((v-zm)/.055f,2))*ss(.062f,.040f,r.x));
  float dg=(.225f-.035f*(v+.15f)*(v+.15f))-r.x;m.alb=m.alb*(1-.50f*expf(-powf(dg/.0035f,2)));m.mir*=1-.55f*expf(-powf(dg/.004f,2));
  float de=len(V3(r.x-.082f,0,r.z-.010f))/.0195f;m.alb=m.alb*(1-.6f*expf(-powf((de-1.05f)/.10f,2)));}
 return m;}
Mat whaleMat(V3 r,int part,float fw,float span){Mat m;m.spec=.022f;m.rough=.46f;if(part==2){m.alb=V3(.012f,.009f,.007f);m.spec=.30f;m.rough=.06f;return m;}
 float n=fbm(r*1.1f,4),n2=fbm(r*6+V3(9),4),n3=vn(r*30);V3 dark=mix(V3(.045f,.052f,.057f),V3(.17f,.18f,.185f),n2);V3 white=mix(V3(.38f,.40f,.39f),V3(.66f,.67f,.64f),n2);float w=0;bool fl=fabsf(fw)>.35f;
 if(fl)w=ss(.42f,.60f,n+.12f*n2-.12f+.18f*span+(r.z<-1.05f-span*.75f?.45f:0.f));else{w=ss(-.80f,-1.25f,r.z+(n-.5f)*1.9f)*ss(9.5f,6.5f,r.x);if(r.x>11.3f)w=max(w,ss(.10f,.0f,r.z)*ss(.45f,.55f,n));}
 m.alb=mix(dark,white,w);{float g1=fbm(r*24+V3(3),4),g2=vn(r*95);m.alb=m.alb*(.42f+.95f*g1+.30f*g2);float sp=ss(.80f,.90f,vn(r*42+V3(7)));m.alb=mix(m.alb,V3(.30f,.32f,.32f),sp*.5f);for(int k=0;k<4;k++){float a=k*.8f+.3f;V3 q(r.x*cosf(a)+r.z*sinf(a),r.y*.4f,r.z*cosf(a)-r.x*sinf(a));float s=fabsf(vn(V3(q.x*1.1f+k*17,q.y*3,q.z*11))-.5f);m.alb=mix(m.alb,V3(.34f,.36f,.36f),ss(.012f,.002f,s)*ss(.55f,.70f,vn(r*2.3f+V3(k*23.f)))*.38f);}}
 // scars, scratches
 for(int k=0;k<3;k++){V3 q=k==0?V3(r.x*.8f+r.z*2.2f,r.y*.6f,r.z*.5f-r.x*.3f):k==1?V3(r.x*.5f-r.z*2.8f,r.y,r.x*.3f):V3(r.x*3.2f+r.z,r.z*.5f,r.y);float s=fabsf(vn(q*2.6f+V3(k*31.f))-.5f);float gate=ss(.52f,.68f,vn(r*1.7f+V3(k*13.f)));m.alb=mix(m.alb,V3(.30f,.32f,.32f),gate*ss(.010f,.002f,s)*.65f);}
 // cookie-cutter / barnacle rosettes
 {V3 c=r*2.6f;int X=floorf(c.x),Y=floorf(c.y),Z=floorf(c.z);if(h3(X+5,Y,Z)>.62f){V3 o(X+.3f+.4f*h3(X,Y,Z),Y+.3f+.4f*h3(X,Z,Y),Z+.3f+.4f*h3(Z,Y,X));float d=len(c-o),q=.07f+.08f*h3(Y,X,Z);m.alb=mix(m.alb,V3(.36f,.37f,.35f),.7f*ss(.03f,.0f,fabsf(d-q)));}}
 bool chin=!fl&&r.x<1.5f&&r.z<.2f;float bz=ss(.60f,.72f,vn(r*2.3f+V3(4)))*(chin?1.f:(fl&&span>.1f?.6f:.12f));m.alb=mix(m.alb,V3(.52f,.50f,.42f)*(.5f+.7f*n3),bz*ss(.45f,.62f,vn(r*22)));
 if(!fl){float p=pleat(r);m.alb=m.alb*(1-.72f*p);float d=(r.z-(r.x<4?.05f:0))-wmouth(r.x);if(r.x<3.15f)m.alb=m.alb*(1-.80f*expf(-powf(d/.030f,2)));}
 float de=len(V3(r.x-3.02f,0,(r.z+.20f)*1.2f));if(fabsf(r.y)>1)m.alb=m.alb*(1-.55f*expf(-powf((de-.085f)/.022f,2)));
 return m;}

struct Out{V3 c,a,n;float z;};
V3 shade(const Hit&h,V3 o,V3 d,float tm,Rng&g,float dist,V3&alb,V3&Nout,bool&pass){Geo&q=h.g?GW:G;uint32_t*f=&q.F[h.prim*3];float w=1-h.u-h.v;V3 P[3],p=o+d*h.t;for(int k=0;k<3;k++)P[k]=mix(q.a[f[k]],q.b[f[k]],tm);
 V3 N=nrm(q.n[f[0]]*w+q.n[f[1]]*h.u+q.n[f[2]]*h.v);const float*A[3]={q.at[f[0]],q.at[f[1]],q.at[f[2]]};float at[6];for(int k=0;k<6;k++)at[k]=A[0][k]*w+A[1][k]*h.u+A[2][k]*h.v;V3 r(at[0],at[1],at[2]);int part=lrintf(A[0][3]);
 V3 e1=P[1]-P[0],e2=P[2]-P[0],gn=nrm(cross(e1,e2));if(part==1&&h.g==0)N=nrm(N+gn*1e-3f);
 float scale=1;Mat m;float t1=0,t2=0;int inst=h.g?0:q.inst[f[0]];float lod;float pix=dist*PIX;
 auto R=[&](int k){return V3(A[k][0],A[k][1],A[k][2]);};V3 r1=R(1)-R(0),r2=R(2)-R(0),rn=cross(r1,r2);float rl=len(rn);
 if(h.g==0){const Fish&F=F0[inst];scale=F.L;lod=ss(.012f,.004f,pix/scale);m=fishMat(F,r,part,at[4],at[5],lod,t1,t2,g);if(m.alpha<1&&g()>m.alpha){pass=true;return V3(0);}}
 else{lod=1;m=whaleMat(r,part,at[4],at[5]);}
 if(part==1&&dot(N,d)>0)N=N*-1.f;
 V3 NG=N;
 if(part==0&&rl>1e-14f&&lod>0.01f){rn=rn*(1/rl);bool fl=h.g&&fabsf(at[4])>.35f;auto B=[&](V3 x){return h.g?whaleBump(x,fl):fishBump(x,F0[inst].typ,at[5],lod);};float e=h.g?.006f:.0007f;e=max(e,pix/scale*.5f);
  float b0=B(r);V3 gr((B(r+V3(e,0,0))-b0)/e,(B(r+V3(0,e,0))-b0)/e,(B(r+V3(0,0,e))-b0)/e);gr=gr-rn*dot(gr,rn);if(!h.g){gr.x+=t1;gr.z+=t2;}
  // rest gradient -> world through the triangle's own edge frame
  float a11=dot(r1,r1),a12=dot(r1,r2),a22=dot(r2,r2),b1=dot(gr,r1),b2=dot(gr,r2),D=a11*a22-a12*a12;if(D>1e-20f){float ca=(b1*a22-b2*a12)/D,cb=(b2*a11-b1*a12)/D;V3 gw=(e1*ca+e2*cb)*(1/scale);float gl=len(gw);if(gl>1.2f)gw=gw*(1.2f/gl);N=nrm(N-gw);}}
 if(dot(N,d)>-.02f)N=nrm(N-d*(dot(N,d)+.02f));
 if(h.g==0)m.alb=m.alb*.55f;alb=m.alb+m.tint*m.mir*.6f;Nout=N;V3 off=p+NG*(h.g?.004f:.0006f);
 V3 E=sunE(p.z)*water.caust(p);float nl=dot(N,SUNW);V3 L(0);float vis=0;if(nl>0||m.trans>0)vis=occ(scn,off,SUNW,40,tm)?0:1;
 if(vis){L+=m.alb*E*(max(nl,0.f)*(1-m.mir)/PI);if(m.trans>0)L+=m.alb*E*(max(-nl,0.f)*m.trans/PI);
  if(nl>0){V3 H=nrm(SUNW-d);float nh=max(dot(N,H),0.f),a=m.rough*m.rough+.004f,a2=a*a,dd=nh*nh*(a2-1)+1;float D=a2/(PI*dd*dd);float fr=m.spec+(part==1?0.f:.08f*powf(1-max(dot(H,SUNW),0.f),5));L+=E*(m.tint*m.mir*.30f+V3(fr))*(min(D,30.f)*nl/(4*max(.12f,nl*.5f+.5f*max(-dot(N,d),.05f))));}}
 {V3 H=N;float nd=max(dot(N,d*-1.f),0.f);V3 E2=V3(1.f,.93f,.82f)*((part==1?.05f:.10f)/(dist*dist+.035f))*ex(SIG*(-2*dist));float a=m.rough*m.rough+(m.rough<.1f||part==2?.01f:.26f),a2=a*a,dd=nd*nd*(a2-1)+1;L+=E2*(m.alb*(nd*(1-m.mir)/PI)+(m.tint*m.mir+V3(m.spec))*(min(a2/(PI*dd*dd),9.f)*.25f*nd));(void)H;}
 V3 b=cosdir(N,g(),g());V3 amb;Hit ah=isect(scn,off,b,0,h.g?14.f:2.5f,tm);V3 en=envS(b,p.z);if(ah.g>=0)amb=en*(ah.g?.12f:.45f);else{amb=en;}
 L+=m.alb*amb*(1-m.mir*.8f);if(m.trans>0)L+=m.alb*Lenv(b*-1.f,p.z)*m.trans*.6f;
 {V3 rf=nrm(d-N*(2*dot(d,N)));V3 rj=nrm(rf+cosdir(rf,g(),g())*(m.rough*m.rough*1.6f));float fr=m.spec+(1-m.spec)*powf(1-cl(-dot(N,d)),5)*(part==1?.03f:.22f);V3 k=m.tint*m.mir+V3(fr);V3 e=envS(rj,p.z);if(m.mir>.2f||m.spec>.2f){Hit rh=isect(scn,off,rj,0,3,tm);if(rh.g>=0)e=e*.45f;}L+=k*e;}
 return L;}

Out trace(V3 o,V3 d,float tm,Rng&g){Out r{V3(0),V3(0),V3(0),80};V3 S(0);float tn=.02f,tS=75;bool sf=false;if(d.z>1e-4f){float t=-o.z/d.z;if(t<tS){tS=t;sf=true;}}
 Hit h;V3 c(0),al(0),n(0);float T0=tS;for(int k=0;k<6;k++){h=isect(scn,o,d,tn,tS,tm);if(h.g<0)break;bool ps=false;c=shade(h,o,d,tm,g,h.t,al,n,ps);if(!ps)break;tn=h.t+1e-4f;h.g=-1;}
 if(h.g>=0){T0=h.t;r.a=al;r.n=n;}else if(sf){c=surface(o+d*tS,d);r.a=V3(cl(c.x*.3f),cl(c.y*.3f),cl(c.z*.3f));r.n=V3(0,0,-1);}else{c=Lenv(d,o.z+d.z*30);r.a=V3(.0f,.1f,.2f);r.n=V3(0);}
 // single scattering along the ray, exponential step spacing
 const int NS=9;float tmax=min(T0,60.f);float s=.05f,ph=.22f*hg(dot(d,SUNW),.76f)+.017f,um=1-expf(-s*tmax),j=g();int wk=hasW?(int)(g()*3):9;V3 in(0);
 for(int i=0;i<NS;i++){float u=(i+j)/NS*um,t=-logf(1-u)/s,dt=um/NS/(s*(1-u));V3 p=o+d*t;V3 Tr=ex(SIG*-t);float v=1;if(i%3==wk)v=occ(wscn,p,SUNW,40,tm)?0:1;
  if(hasW&&i%3!=wk)v=-1; float sh=water.shaft(p);sh=mix(.55f,sh/(1+.22f*sh),ss(.5f,6.f,t));V3 amb=Lenv(d,p.z);if(v>=0||!hasW){V3 q=sunE(p.z)*V3(.35f,.95f,1.1f)*(ph*sh*v);in+=Tr*SIG*q*(dt*(hasW?3.f:1.f));}in+=Tr*SIG*amb*dt;}
 V3 T=ex(SIG*-min(T0,75.f));c=c*T+in;float mx=max(c.x,max(c.y,c.z));if(mx>14)c=c*(14/mx);r.c=c;r.z=T0;return r;}

int main(int ac,char**av){if(ac<9){puts("render work W H spp first last step outdir");return 1;}std::string wd=av[1],od=av[8];int W=atoi(av[2]),H=atoi(av[3]),spp=atoi(av[4]);PIX=.0009f*1280/H;NT=getenv("NT")?atoi(getenv("NT")):std::thread::hardware_concurrency();
 M[0]=load(wd+"/sardine0.mesh");M[1]=load(wd+"/sardine1.mesh");M[2]=load(wd+"/sardine2.mesh");M[3]=load(wd+"/tuna.mesh");WM=load(wd+"/whale.mesh");dev=rtcNewDevice(("threads="+std::to_string(NT)).c_str());
 auto od_=oidn::newDevice(oidn::DeviceType::CPU);od_.set("numThreads",NT);od_.set("setAffinity",false);od_.commit();vector<V3>C(W*H),A(W*H),N(W*H),D(W*H);vector<float>Z(W*H);
 for(int fr=atoi(av[5]);fr<=atoi(av[6]);fr+=atoi(av[7])){char nm[600];snprintf(nm,600,"%s/%04d.f16",od.c_str(),fr);if(FILE*q=fopen(nm,"rb")){fclose(q);continue;}
  auto t0=std::chrono::steady_clock::now();char fn[600];snprintf(fn,600,"%s/frames/%04d.bin",wd.c_str(),fr);FILE*f=fopen(fn,"rb");if(!f){perror(fn);return 1;}int hd[4];Cam cm[2];float T;size_t ok=fread(hd,4,4,f);ok+=fread(cm,48,2,f)+fread(&T,4,1,f);F0.resize(hd[1]);F1.resize(hd[1]);static_assert(sizeof(Fish)==60&&sizeof(Cam)==48);ok+=fread(F0.data(),60,hd[1],f)+fread(F1.data(),60,hd[1],f);hasW=hd[2]>0;vector<Node>wn[2];float fl[2][2];for(int k=0;k<2&&hasW;k++){wn[k].resize(hd[2]);ok+=fread(wn[k].data(),24,hd[2],f)+fread(fl[k],4,2,f);}fclose(f);
  water.build(T+20);
  // LOD + skinning
  int n=hd[1];vector<int>vo(n+1,0),to(n+1,0),ty(n);V3 cf=nrm(cm[0].d);for(int i=0;i<n;i++){float d=len(F0[i].p-cm[0].p);bool beh=dot(F0[i].p-cm[0].p,cf)<-.3f;ty[i]=F0[i].typ>.5f?3:beh?2:d<1.f?0:d<5?1:2;vo[i+1]=vo[i]+M[ty[i]].nv;to[i+1]=to[i]+M[ty[i]].nt;}
  G.a.resize(vo[n]);G.b.resize(vo[n]);G.at.resize(vo[n]);G.inst.resize(vo[n]);G.F.resize(to[n]*3);par(n,32,[&](int i,int){Mesh&m=M[ty[i]];for(int k=0;k<m.nv;k++){const float*v=&m.V[k*6];G.a[vo[i]+k]=skin(F0[i],v);G.b[vo[i]+k]=skin(F1[i],v);G.at[vo[i]+k]=v;G.inst[vo[i]+k]=i;}for(int k=0;k<m.nt*3;k++)G.F[to[i]*3+k]=m.F[k]+vo[i];});auto tb=std::chrono::steady_clock::now();normalsPar(G,vo,to);
  scn=rtcNewScene(dev);wscn=rtcNewScene(dev);attach(scn,G,0);if(hasW){GW.a.resize(WM.nv);GW.b.resize(WM.nv);GW.at.resize(WM.nv);GW.F=WM.F;par(WM.nv,2048,[&](int k,int){const float*v=&WM.V[k*6];GW.a[k]=wskin(wn[0],fl[0],v);GW.b[k]=wskin(wn[1],fl[1],v);GW.at[k]=v;});normals(GW);attach(scn,GW,1);GW.a.resize(WM.nv);GW.b.resize(WM.nv);attach(wscn,GW,0);}rtcCommitScene(scn);rtcCommitScene(wscn);
  auto t1=std::chrono::steady_clock::now();
  par((H+15)/16*((W+15)/16),1,[&](int ti,int){int nx=(W+15)/16,X0=ti%nx*16,Y0=ti/nx*16;for(int y=Y0;y<min(H,Y0+16);y++)for(int x=X0;x<min(W,X0+16);x++){uint32_t sd=hsh(y*W+x+hsh(fr*7919+13));Rng g{sd};float o[5];for(float&v:o)v=g();V3 c(0),a(0),nn(0);float zz=0;
   for(int s=0;s<spp;s++){auto q=[&](int k,float al){float v=o[k]+(s+1)*al;return v-floorf(v);};float tm=(s+q(4,.7548776662f))/spp;tm=min(tm,.9999f);V3 p=mix(cm[0].p,cm[1].p,tm),d=nrm(mix(cm[0].d,cm[1].d,tm)),R=nrm(cross(d,cm[0].u)),U=cross(R,d);float th=tanf(cm[0].fov*PI/360),fo=mix(cm[0].foc,cm[1].foc,tm);
    float px=(2*(x+q(0,.8191725134f)*1.3f-.15f)/W-1)*th*W/H,py=(1-2*(y+q(1,.6710436067f)*1.3f-.15f)/H)*th;float lr=sqrtf(q(2,.5497004779f))*cm[0].ap,la=2*PI*q(3,.8566748839f);V3 l=R*(lr*cosf(la))+U*(lr*sinf(la));V3 dir=nrm((d+R*px+U*py)*fo-l);
    Out r=trace(p+l,dir,tm,g);c+=r.c;a+=r.a;nn+=r.n;zz+=1/r.z;}
   int i=y*W+x;C[i]=c*(1.f/spp);A[i]=a*(1.f/spp);N[i]=nn*(1.f/spp);Z[i]=spp/zz;}});
  auto t2=std::chrono::steady_clock::now();
  for(auto*B:{&A,&N}){auto p=od_.newFilter("RT");p.setImage(B==&A?"albedo":"normal",B->data(),oidn::Format::Float3,W,H);p.setImage("output",B->data(),oidn::Format::Float3,W,H);p.set("quality",oidn::Quality::Fast);p.commit();p.execute();}auto flt=od_.newFilter("RT");flt.set("cleanAux",true);flt.set("quality",oidn::Quality::Balanced);flt.setImage("color",C.data(),oidn::Format::Float3,W,H);flt.setImage("albedo",A.data(),oidn::Format::Float3,W,H);flt.setImage("normal",N.data(),oidn::Format::Float3,W,H);flt.setImage("output",D.data(),oidn::Format::Float3,W,H);flt.set("hdr",true);flt.commit();flt.execute();const char*em;if(od_.getError(em)!=oidn::Error::None)puts(em);
  vector<uint16_t>o(W*H*4);for(int i=0;i<W*H;i++){V3 c=D[i];float v[4]={c.x,c.y,c.z,Z[i]};for(int k=0;k<4;k++)o[i*4+k]=_cvtss_sh(v[k],0);}std::string tmp=std::string(nm)+".tmp";f=fopen(tmp.c_str(),"wb");fwrite(o.data(),2,o.size(),f);fclose(f);rename(tmp.c_str(),nm);
  rtcReleaseScene(scn);rtcReleaseScene(wscn);auto t3=std::chrono::steady_clock::now();auto S=[](auto a,auto b){return std::chrono::duration<float>(b-a).count();};printf("%d build %.2f trace %.2f post %.2f\n",fr,S(t0,t1),S(t1,t2),S(t2,t3));fflush(stdout);}
}
