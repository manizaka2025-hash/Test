export const N_OCC=9
const common=`precision highp float;
float rbox(vec2 p,vec2 s,float r){vec2 q=abs(p)-s*.5+r;return length(max(q,0.))+min(max(q.x,q.y),0.)-r;}
float sat(float x){return clamp(x,0.,1.);}`
// silky folded backdrop. uA/uB/uC/uD are the palette, uT the film clock
export const bgF=common+`varying vec2 vU;uniform vec3 uA,uB,uC,uD;uniform float uT,uFold,uAsp;uniform vec2 uPan;
float n1(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
 #define H(q) fract(sin(dot(q,vec2(127.1,311.7)))*43758.5453)
 return mix(mix(H(i),H(i+vec2(1,0)),f.x),mix(H(i+vec2(0,1)),H(i+vec2(1,1)),f.x),f.y);}
void main(){vec2 p=(vU-.5)*vec2(uAsp,1.)*2.+uPan;
 float w=n1(p*vec2(.7,1.1)+uT*.10)*1.6+n1(p*1.7-uT*.07)*.5;
 float a=p.y*2.2+p.x*.9+w*2.4+uT*.16;
 float f=sin(a)*.5+.5, g=sin(a*1.7+w*2.+1.3)*.5+.5;
 float fold=pow(f,2.2)*.75+pow(g,5.)*.35;
 vec3 c=mix(uB,uA,smoothstep(-1.,1.,(vU.y-.5)*2.+(w-1.)*.55));
 c=mix(c,uC,sat(fold*uFold)); c=mix(c,uD,sat(pow(1.-f,3.)*uFold*.7));
 c+=(H(vU*917.+fract(uT))-.5)*.012;
 gl_FragColor=vec4(c,1.);}`
export const quadV=`varying vec2 vU;void main(){vU=uv;gl_Position=vec4(position.xy,0.,1.);}`
export const copyF=`precision highp float;varying vec2 vU;uniform sampler2D uM;void main(){gl_FragColor=vec4(texture2D(uM,vU).rgb,1.);}`
export const accF=`precision highp float;varying vec2 vU;uniform sampler2D uM;uniform float uK;void main(){gl_FragColor=vec4(texture2D(uM,vU).rgb*uK,1.);}`
// overlay text: rises out of a soft mask
export const txtF=`precision highp float;varying vec2 vU;uniform sampler2D uM;uniform float uP,uO,uL;void main(){float l=uL*step(vU.y,.5);float p=clamp(uP*1.5-l*.5,0.,1.);p=1.-pow(1.-p,4.);
 float top=l>.5?.5:1.;vec2 u=vU;u.y+=(1.-p)*(uL>.5?.5:1.);vec4 c=texture2D(uM,u);c*=step(u.y,top);gl_FragColor=c*uO*p;}`
export const txtV=`varying vec2 vU;uniform vec4 uR;void main(){vU=uv;gl_Position=vec4(uR.xy+position.xy*uR.zw,0.,1.);}`

// ---- rounded glass slab. The whole shape is computed from uniforms, so any slab can morph into any other
export const slabV=`attribute vec2 aSign;attribute vec2 aDir;attribute vec2 aBev; // aBev=(sin,cos) around the edge profile
uniform vec4 uS; // w,h,r,depth
uniform float uBev;varying vec3 vL,vN,vW,vWN;varying vec4 vC;
void main(){float r=min(uS.z,min(uS.x,uS.y)*.5),b=min(uBev,uS.w*.5);b=min(b,r);
 float flat_=1.-step(.5,length(aDir));
 vec2 q=aSign*(uS.xy*.5-r)+aDir*(r-b+b*aBev.x);q*=1.-flat_;
 vec3 p=vec3(q,sign(aBev.y+1e-6)*(uS.w*.5-b)+b*aBev.y);
 vL=p;vN=flat_>.5?vec3(0,0,sign(aBev.y)):vec3(aDir*aBev.x,aBev.y);
 vec4 w=modelMatrix*vec4(p,1.);vW=w.xyz;vWN=mat3(modelMatrix)*vN;vC=projectionMatrix*viewMatrix*w;gl_Position=vC;}`
const light=`uniform vec3 uCam,uLight;uniform float uT;
uniform mat4 uOI[${N_OCC}];uniform vec4 uOS[${N_OCC}];uniform float uOA[${N_OCC}];
vec3 env(vec3 d){ // procedural studio: broad top softbox, thin side strip, green bounce from below
 float top=smoothstep(.15,.95,d.y)*.8, box=smoothstep(.52,.78,dot(d,normalize(vec3(-.55,.62,.56))));
 float strip=smoothstep(.93,.985,dot(d,normalize(vec3(.88,.22,.42))));
 return vec3(.62,.74,.66)*.55+vec3(1.)*(top*.45+box*1.1+strip*1.2)-vec3(.10,.02,.08)*smoothstep(0.,-1.,d.y)*2.;}
float shadow(vec3 w,float self){float s=1.;vec3 L=normalize(uLight);
 for(int i=0;i<${N_OCC};i++){if(uOA[i]<=.001||float(i)==self)continue;
  vec3 o=(uOI[i]*vec4(w,1.)).xyz,d=mat3(uOI[i])*L; float k=-o.z/d.z; if(k<=.12)continue;
  float soft=.10+k*.34; float e=rbox(o.xy+d.xy*k,uOS[i].xy,uOS[i].z);
  s*=1.-uOA[i]*.42*(1.-smoothstep(-soft,soft,e))*smoothstep(.1,.5,k);}
 return s;}`
export const slabF=common+light+`varying vec3 vL,vN,vW,vWN;varying vec4 vC;
uniform vec4 uS;uniform float uBev,uSelf,uO,uGlow,uFrost,uCA,uCB;
uniform vec3 uTop,uBot,uGlowC;uniform vec2 uTint;      // tint amount at top and bottom
uniform sampler2D uG,uTA,uTB;uniform vec4 uRA,uRB;     // content rect: w,h,offx,offy
uniform vec2 uSh;                                      // sheen position, strength
vec4 content(sampler2D s,vec4 r){vec2 u=(vL.xy-r.zw)/r.xy+.5;if(u.x<0.||u.x>1.||u.y<0.||u.y>1.)return vec4(0.);return texture2D(s,u,-.6);}
vec3 blur(vec2 u,float l){vec3 c=vec3(0);float a=fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453)*6.283;float r=exp2(l)*.0011;
 for(int i=0;i<6;i++){float k=a+float(i)*1.0472;c+=texture2DLodEXT(uG,u+vec2(cos(k),sin(k)*.5625)*r*(mod(float(i),2.)>.5?1.:.55),l).rgb;}return c/6.;}
void main(){vec3 N=normalize(vWN),V=normalize(uCam-vW);if(!gl_FrontFacing)discard;
 float front=smoothstep(.95,.995,normalize(vN).z),ed=rbox(vL.xy,uS.xy,uS.z); // <0 inside
 vec2 scr=vC.xy/vC.w*.5+.5; vec3 vNv=mat3(viewMatrix)*N;
 vec2 off=-vNv.xy*vec2(.09,.05); vec3 bg=blur(scr+off,uFrost);
 float v=sat(vL.y/uS.y+.5+vL.x/uS.x*.18); vec3 tint=mix(uBot,uTop,smoothstep(0.,1.,v));
 vec3 c=mix(bg*1.06+.03,tint,mix(uTint.y,uTint.x,smoothstep(.05,.75,v)));
 float dif=dot(N,normalize(vec3(-.35,.62,.7)));
 c*=.79+.22*smoothstep(-.4,1.,dif);
 float sh=shadow(vW,uSelf); c*=mix(vec3(.30,.44,.38),vec3(1.),sh);
 vec4 t=content(uTA,uRA)*uCA; vec4 t2=content(uTB,uRB)*uCB; t=t*(1.-t2.a)+t2; c=mix(c,c*(1.-t.a)+t.rgb*mix(.72,1.,sh),front);
 float F=.035+.75*pow(1.-sat(dot(N,V)),4.); vec3 R=reflect(-V,N);
 c+=env(R)*F*mix(.75,.5,front);
 // lit bevel: bright where it faces the key light, coloured where light pools at the far edge
 float bev=1.-front; c+=bev*(vec3(1.)*pow(sat(dot(normalize(R),normalize(vec3(-.5,.75,.6)))),6.)*.9);
 float rim=exp(-abs(ed+uBev*1.1)*9./max(.35,uBev*3.))*front; c+=rim*mix(vec3(.10),uGlowC*.30,sat(.5-vL.y/uS.y))*.55;
 // travelling sheen
 float s=(vL.x*.8+vL.y*.6)/length(uS.xy); c+=vec3(.95,1.,.9)*uSh.y*exp(-pow((s-uSh.x)*7.,2.))*(.35+.9*bev);
 c+=uGlowC*uGlow*exp(ed*1.6)*.55;
 gl_FragColor=vec4(min(c,1.),1.)*uO;}`
export const solidV=`varying vec3 vW,vWN,vL;void main(){vL=position;vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;vWN=mat3(modelMatrix)*normal;gl_Position=projectionMatrix*viewMatrix*w;}`
export const solidF=common+light+`varying vec3 vW,vWN,vL;uniform vec3 uTop,uBot;uniform float uSelf,uO;
void main(){vec3 N=normalize(vWN),V=normalize(uCam-vW);vec3 c=mix(uBot,uTop,sat(vL.y*.5+.5+vL.x*.18));
 c*=.62+.5*sat(dot(N,normalize(vec3(-.35,.62,.7)))*.6+.4); c*=mix(.6,1.,shadow(vW,uSelf));
 float F=.05+.8*pow(1.-sat(dot(N,V)),4.);c+=env(reflect(-V,N))*F*.8;
 c+=pow(sat(dot(reflect(-V,N),normalize(vec3(-.5,.75,.6)))),14.)*.35; gl_FragColor=vec4(min(c,1.),1.)*uO;}`
// clear glass bead: inverted refraction of whatever is behind it
export const beadF=common+light+`varying vec3 vW,vWN,vL;uniform sampler2D uG;uniform vec2 uC2,uR2;uniform float uO;uniform vec3 uTint;
void main(){vec3 N=normalize(vWN),V=normalize(uCam-vW);vec3 n=normalize(mat3(viewMatrix)*N);float z=sat(dot(N,V)),e=1.-z;
 vec2 k=n.xy*(1.-1.9*pow(z,.55)); vec2 u=uC2+k*uR2*1.15; vec3 c;
 c.r=texture2DLodEXT(uG,uC2+k*uR2*1.20,1.2).r;c.g=texture2DLodEXT(uG,u,1.2).g;c.b=texture2DLodEXT(uG,uC2+k*uR2*1.10,1.2).b;
 c=mix(c,c*uTint*1.12,.55); c*=1.-.42*smoothstep(.55,.95,e)*(1.-sat(n.y*.6+.5));
 vec3 R=reflect(-V,N); c+=env(R)*(.05+.95*pow(e,3.2))*.75;
 c+=smoothstep(.955,.985,dot(R,normalize(vec3(-.5,.72,.6))))*.95;               // key window
 c+=uTint*pow(sat(dot(n,normalize(vec3(.45,-.75,.25)))),5.)*.55;                 // caustic pooled low right
 gl_FragColor=vec4(min(c,1.),1.)*uO;}`
export {light}
