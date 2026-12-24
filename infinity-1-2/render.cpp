// Molecular sphere renderer: ray-cast atoms, soft shadow map, 2-scale AO, wrap/SSS shading, rim, fog, DOF, bloom.
#include <cmath>
#include <vector>
#include <algorithm>
#include <cstdint>
#include <cstring>
using namespace std;
struct V{float x,y,z;};
static inline V operator+(V a,V b){return{a.x+b.x,a.y+b.y,a.z+b.z};}
static inline V operator-(V a,V b){return{a.x-b.x,a.y-b.y,a.z-b.z};}
static inline V operator*(V a,float s){return{a.x*s,a.y*s,a.z*s};}
static inline V operator*(V a,V b){return{a.x*b.x,a.y*b.y,a.z*b.z};}
static inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline V norm(V a){return a*(1.f/sqrtf(dot(a,a)+1e-20f));}
static inline V mix(V a,V b,float t){return a*(1-t)+b*t;}
static inline float cl(float x){return x<0?0:x>1?1:x;}
static inline float ss(float a,float b,float x){x=cl((x-a)/(b-a));return x*x*(3-2*x);}
static inline float ign(int x,int y){float f=.06711056f*x+.00583715f*y;f=52.9829189f*(f-floorf(f));return f-floorf(f);}
// s: n x 8 floats: x y z r  cr cg cb emission. Camera at (0,0,D) looking to -z. p: see below
extern "C" void render(const float*s,int n,int W,int H,int SS,const float*p,uint8_t*out){
  float D=p[0],foc=p[1],focus=p[2],aper=p[3],expo=p[4],fogd=p[5]; V bgA{p[6],p[7],p[8]},bgB{p[9],p[10],p[11]}; int seed=(int)p[12];
  int w=W*SS,h=H*SS; float f=foc*h; float cx=w*.5f,cy=h*.5f; const float INF=1e9f;
  vector<float> Z(w*h,INF); vector<int> I(w*h,-1);
  for(int i=0;i<n;i++){const float*q=s+8*i; float r=q[3]; if(r<=1e-5f)continue; float X=q[0],Y=q[1],z=D-q[2];
    if(z-r<.6f)continue; float pr=f*r/sqrtf(z*z-r*r); if(pr<.25f)continue;
    float off=1+ (X*X+Y*Y)/(z*z)*.6f; float ux=cx+f*X/z,uy=cy-f*Y/z; float b=pr*off*1.04f+1.5f;
    int x0=max(0,(int)(ux-b)),x1=min(w-1,(int)(ux+b)),y0=max(0,(int)(uy-b)),y1=min(h-1,(int)(uy+b)); if(x0>x1||y0>y1)continue;
    float C=X*X+Y*Y+z*z-r*r;
    for(int y=y0;y<=y1;y++){float dy=-(y+.5f-cy)/f; float*zr=&Z[y*w];
      for(int x=x0;x<=x1;x++){float dx=(x+.5f-cx)/f; float A=dx*dx+dy*dy+1,B=dx*X+dy*Y+z,d=B*B-A*C; if(d<0)continue;
        float t=(B-sqrtf(d))/A; if(t<zr[x]){zr[x]=t;I[y*w+x]=i;}}}}
  // shadow map
  const int M=1400; const float R=7.f; V L=norm({-.55f,.62f,.56f}),U=norm({.75f,.66f,0}); U=norm(U-L*dot(U,L)); V T{U.y*L.z-U.z*L.y,U.z*L.x-U.x*L.z,U.x*L.y-U.y*L.x};
  vector<float> SM(M*M,-INF); float k=M/(2*R);
  for(int i=0;i<n;i++){const float*q=s+8*i;float r=q[3];if(r<=1e-5f)continue;V c{q[0],q[1],q[2]};float a=(dot(c,T)+R)*k,b=(dot(c,U)+R)*k,e=dot(c,L),rr=r*k;
    if(D-q[2]-r<.6f)continue;
    int x0=max(0,(int)(a-rr)),x1=min(M-1,(int)(a+rr)),y0=max(0,(int)(b-rr)),y1=min(M-1,(int)(b+rr));
    for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){float u=(x+.5f-a)/k,v=(y+.5f-b)/k,g=r*r-u*u-v*v;if(g<0)continue;float d=e+sqrtf(g);float&m=SM[y*M+x];if(d>m)m=d;}}
  // AO at output resolution
  auto P=[&](int x,int y,float z){return V{(x+.5f-cx)/f*z,-(y+.5f-cy)/f*z,D-z};};
  auto Nn=[&](int id,V q){const float*c=s+8*id;return norm(q-V{c[0],c[1],c[2]});};
  vector<float> AO(W*H,1.f),A2(W*H,1.f);
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){int X=x*SS,Y=y*SS,j=Y*w+X;if(I[j]<0)continue;float z=Z[j];V q=P(X,Y,z),nn=Nn(I[j],q);float ph=ign(x,y)*6.2831853f,occ=0;
    const int K=16;for(int a=0;a<K;a++){float u=(a+.5f)/K,rad=.05f+.95f*u*u; float px=min(rad*f/z*1.0f,.22f*w),an=ph+a*2.399963f;int sx=X+(int)(cosf(an)*px),sy=Y+(int)(sinf(an)*px);
      if(sx<0||sy<0||sx>=w||sy>=h)continue;float zz=Z[sy*w+sx];if(zz>=INF)continue;V v=P(sx,sy,zz)-q;float d2=dot(v,v),d=sqrtf(d2)+1e-6f;float c=dot(v,nn)/d-.08f;if(c>0)occ+=c/(1+d2*2.2f);}
    AO[y*W+x]=cl(1-occ/K*2.6f);}
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){int j=y*SS*w+x*SS;if(I[j]<0)continue;float z=Z[j],sm=0,ws=0;for(int b=-2;b<=2;b++)for(int a=-2;a<=2;a++){int xx=x+a,yy=y+b;if(xx<0||yy<0||xx>=W||yy>=H)continue;int jj=yy*SS*w+xx*SS;float g=fabsf(Z[jj]-z)<.12f?1:0.f;sm+=g*AO[yy*W+xx];ws+=g;}A2[y*W+x]=sm/ws;}
  // shade + resolve
  vector<V> C(W*H);vector<float> DZ(W*H);
  V key{2.5f,2.35f,2.1f},sky{.42f,.62f,.86f},gnd{.24f,.12f,.30f},rimc{.45f,.85f,1.15f};
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){V acc{0,0,0};float zmin=INF;
    float nx=(x+.5f)/W*2-1,ny=(y+.5f)/H*2-1;float g=expf(-(nx*nx*.8f+(ny+.15f)*(ny+.15f)*1.1f)*1.3f);V bg=mix(bgB,bgA,g);
    float z0=Z[y*SS*w+x*SS];int S1=(z0>D+3.2f||z0<D-4.5f)?1:SS;  // defocused areas need one sample
    for(int b=0;b<S1;b++)for(int a=0;a<S1;a++){int X=x*SS+a,Y=y*SS+b,j=Y*w+X;int id=I[j];if(id<0){acc=acc+bg;continue;}
      float z=Z[j];zmin=min(zmin,z);V q=P(X,Y,z),nn=Nn(id,q),v=norm(V{0,0,D}-q);const float*c=s+8*id;V al{c[4],c[5],c[6]};float ao=A2[y*W+x];
      float sh=0;V qq=q+nn*.03f;float sa=(dot(qq,T)+R)*k,sb=(dot(qq,U)+R)*k,sd=dot(qq,L);float ph=ign(X+seed*5,Y+seed*3)*6.28f;const int K=6;
      for(int e=0;e<K;e++){float rr=11.f*sqrtf((e+.5f)/K),an=ph+e*2.4f;int xx=(int)(sa+cosf(an)*rr),yy=(int)(sb+sinf(an)*rr);if(xx<0||yy<0||xx>=M||yy>=M){sh+=1;continue;}float d=SM[yy*M+xx]-sd;sh+=1-ss(.03f,.12f,d);}sh/=K;
      float nl=dot(nn,L),wr=cl((nl+.35f)/1.35f);wr*=wr;float se=.12f+.88f*sh;V sss=mix(V{1,1,1},norm(al+V{.05f,.05f,.05f})*1.5f,(1-cl(nl))*.7f);
      float hm=nn.y*.5f+.5f;V amb=mix(gnd,sky,hm)*(ao*ao*.95f+.05f);V col=al*(key*sss*(wr*se*(.35f+.65f*ao))+amb);
      V hv=norm(L+v);float sp=powf(cl(dot(nn,hv)),46)*.55f*sh+powf(cl(dot(nn,hv)),9)*.07f*sh;float fr=powf(1-cl(dot(nn,v)),3.2f);
      col=col+V{1,.97f,.92f}*(sp*ao)+rimc*(fr*.55f*ao*(.35f+.65f*cl(nn.y*.4f+.7f+nn.x*.3f)))*(al*.5f+V{.5f,.5f,.5f});
      col=col+al*c[7]*(.6f+.4f*cl(dot(nn,v)));
      float fg=1-expf(-max(0.f,z-D+.8f)*fogd);col=mix(col,bg,fg);acc=acc+col;}
    C[y*W+x]=acc*(1.f/(S1*S1));DZ[y*W+x]=zmin;}
  // DOF
  vector<float> co(W*H);float fs=H*.5f;
  for(int i=0;i<W*H;i++){float z=min(DZ[i],D+14.f);co[i]=min(18.f,max(0.f,aper*fabsf(z-focus)/z*fs-.9f));}
  const int B=16;int bw=(W+B-1)/B,bh=(H+B-1)/B;vector<float> tm(bw*bh,0),t2(bw*bh,0);
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){float&t=tm[y/B*bw+x/B];t=max(t,co[y*W+x]);}
  for(int y=0;y<bh;y++)for(int x=0;x<bw;x++)for(int b=-1;b<=1;b++)for(int a=-1;a<=1;a++){int X=x+a,Y=y+b;if(X>=0&&Y>=0&&X<bw&&Y<bh)t2[y*bw+x]=max(t2[y*bw+x],tm[Y*bw+X]);}
  vector<V> O(W*H);const int K=40;float ox[K],oy[K],ol[K];for(int e=0;e<K;e++){ol[e]=sqrtf((e+.5f)/K);ox[e]=cosf(e*2.399963f)*ol[e];oy[e]=sinf(e*2.399963f)*ol[e];}
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){int i=y*W+x;float mr=t2[y/B*bw+x/B];if(mr<.7f){O[i]=C[i];continue;}
    V a=C[i];float ws=1,fw=0;float zc=DZ[i],cc=co[i];float j=ign(x,y)*6.28f,cj=cosf(j),sj=sinf(j);
    for(int e=0;e<K;e++){float dx=(ox[e]*cj-oy[e]*sj)*mr,dy=(ox[e]*sj+oy[e]*cj)*mr,d=ol[e]*mr;int X=x+(int)lrintf(dx),Y=y+(int)lrintf(dy);if(X<0||Y<0||X>=W||Y>=H)continue;int q=Y*W+X;
      float r=co[q];if(DZ[q]>zc+.05f)r=min(r,cc*1.3f);float wt=cl(r-d+1)*(1.f/(r*r+1.5f))*min(mr*mr,30.f);a=a+C[q]*wt;ws+=wt;if(DZ[q]<zc-1&&co[q]>2)fw+=wt;}
    O[i]=mix(C[i],a*(1/ws),max(ss(.4f,1.7f,cc),cl(fw/ws*1.5f)));}
  // despeckle the bokeh, proportional to local blur
  {vector<V> t=O;for(int y=2;y<H-2;y++)for(int x=2;x<W-2;x++){int i=y*W+x;float am=ss(.8f,2.2f,co[i]);if(am<=0)continue;
    V a{0,0,0};float ws=0;for(int b=-2;b<=2;b++)for(int q=-2;q<=2;q++){int j=i+b*W+q;float g=(b||q?ss(.5f,2.f,co[j]):1.2f)/(1+.25f*(b*b+q*q));a=a+t[j]*g;ws+=g;}
    O[i]=mix(t[i],a*(1/ws),am);}}
  // bloom (1/4 res, 2 radii)
  int qw=W/4,qh=H/4;vector<V> b1(qw*qh);for(int y=0;y<qh;y++)for(int x=0;x<qw;x++){V a{0,0,0};for(int j=0;j<4;j++)for(int i=0;i<4;i++){V c=O[(y*4+j)*W+x*4+i];float l=max(c.x,max(c.y,c.z));a=a+c*(ss(.85f,2.2f,l)/16);}b1[y*qw+x]=a;}
  auto blur=[&](vector<V>&b,int r){vector<V> t(b.size());for(int it=0;it<2;it++){for(int y=0;y<qh;y++){V a{0,0,0};for(int x=-r;x<qw+r;x++){if(x+r<qw&&x+r>=0)a=a+b[y*qw+x+r];if(x-r-1>=0&&x-r-1<qw)a=a-b[y*qw+x-r-1];if(x>=0&&x<qw)t[y*qw+x]=a*(1.f/(2*r+1));}}
     for(int x=0;x<qw;x++){V a{0,0,0};for(int y=-r;y<qh+r;y++){if(y+r<qh&&y+r>=0)a=a+t[(y+r)*qw+x];if(y-r-1>=0&&y-r-1<qh)a=a-t[(y-r-1)*qw+x];if(y>=0&&y<qh)b[y*qw+x]=a*(1.f/(2*r+1));}}}};
  blur(b1,3);vector<V> b2=b1;blur(b2,14);
  auto tone=[](float x){x=max(0.f,x);x=(x*(2.51f*x+.03f))/(x*(2.43f*x+.59f)+.14f);return powf(cl(x),1/2.2f);};
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){float fx=max(0.f,min(qw-1.01f,(x+.5f)/4-.5f)),fy=max(0.f,min(qh-1.01f,(y+.5f)/4-.5f));int ix=fx,iy=fy;fx-=ix;fy-=iy;
    auto bl=[&](vector<V>&b){return mix(mix(b[iy*qw+ix],b[iy*qw+ix+1],fx),mix(b[(iy+1)*qw+ix],b[(iy+1)*qw+ix+1],fx),fy);};
    V c=O[y*W+x]+bl(b1)*.35f+bl(b2)*.5f;float nx=(x+.5f)/W*2-1,ny=(y+.5f)/H*2-1;float vg=1-.38f*ss(.5f,1.9f,nx*nx+ny*ny);c=c*(expo*vg);
    float gr=(ign(x+seed*17%977,y+seed*31%953)-.5f)*2.2f;uint8_t*o=out+3*(y*W+x);o[0]=cl((tone(c.x)*255+gr)/255)*255;o[1]=cl((tone(c.y)*255+gr)/255)*255;o[2]=cl((tone(c.z)*255+gr)/255)*255;}
}
