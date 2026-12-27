export {quadV,copyF,accF,slabV,solidV} from '../../betterhelp-glass/src/shaders.js'
const common=`precision highp float;
float rbox(vec2 p,vec2 s,float r){vec2 q=abs(p)-s*.5+r;return length(max(q,0.))+min(max(q.x,q.y),0.)-r;}
float sat(float x){return clamp(x,0.,1.);}
float h1(vec2 q){return fract(sin(dot(q,vec2(127.1,311.7)))*43758.5453);}
float n1(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y);}`
// night backdrop: light beams falling from above, a coloured pool of light, faint drafting grid
export const bgF=common+`varying vec2 vU;uniform vec3 uK,uL;uniform float uT,uBeam,uGrid;uniform vec4 uPool;uniform vec2 uPan;
void main(){vec2 p=(vU-.5)*vec2(1.7778,1.)*2.;vec3 c=vec3(.012,.010,.009)+vec3(.006,.003,.0)*vU.y;c+=vec3(.060,.012,.007)*exp(-dot((p-vec2(-.9,-1.05))*vec2(.8,1.3),(p-vec2(-.9,-1.05))*vec2(.8,1.3))*1.1)+vec3(.050,.026,.010)*exp(-dot((p-vec2(1.5,-.9))*vec2(.9,1.3),(p-vec2(1.5,-.9))*vec2(.9,1.3))*1.6);
 vec2 s=p-vec2(uPan.x*.3,1.75);float a=atan(s.x,-s.y),d=length(s);
 float b=pow(n1(vec2(a*5.+uT*.10,uT*.07)),2.)*1.2+pow(n1(vec2(a*13.-uT*.13,3.+uT*.1)),3.)*.9;
 b*=exp(-d*.85)*smoothstep(1.15,.1,abs(a));c+=mix(uK,uL,exp(-d*1.1)*.55)*b*uBeam*1.35;
 c+=uK*exp(-dot((p-uPool.xy)*vec2(.8,1.25),(p-uPool.xy)*vec2(.8,1.25))*uPool.z)*uPool.w;
 vec2 g=abs(fract((p+uPan)*2.2)-.5);float l=smoothstep(.494,.4995,max(g.x,g.y));c+=uK*l*uGrid*.10*exp(-dot(p,p)*.35);
 c*=1.-.35*dot(vU-.5,vU-.5)*2.; c+=(h1(vU*917.+fract(uT))-.5)*.010; gl_FragColor=vec4(max(c,0.),1.);}`
// neon ring / disc on a plane
export const ringV=`varying vec2 vP;uniform float uX;void main(){vP=position.xy*uX;gl_Position=projectionMatrix*viewMatrix*modelMatrix*vec4(vP,0.,1.);}`
export const ringF=common+`varying vec2 vP;uniform float uR,uWd,uG,uO,uA0,uKp,uArc,uFa;uniform vec3 uC,uFt,uFb;
void main(){float r=length(vP),d=r-uR,an=atan(vP.x,vP.y);float lit=mix(.22,1.,pow(.5+.5*cos(an-uA0),uKp));
 float turn=fract(an/6.2831853);float m=uArc>=1.?1.:smoothstep(uArc,uArc-.012,turn)*step(.0001,uArc);
 float core=exp(-pow(d/uWd,2.)),halo=exp(-abs(d)/uG*(d<0.?1.5:1.))*.42+exp(-abs(d)/(uG*4.))*.12;
 vec3 hue=mix(uC,mix(vec3(.80,.13,.07),vec3(1.,.80,.52),sat(vP.x/uR*.5+.5)),.55*sat(-vP.y/uR*.6+.35));vec3 c=(mix(hue,vec3(1.),.66)*core*1.15+hue*halo)*lit*m;
 float in_=smoothstep(.012,-.012,d)*uFa;vec3 f=mix(uFb,uFt,sat(vP.y/uR*.5+.5+.12*vP.x/uR));
 gl_FragColor=vec4(c+f*in_,in_*.96)*uO;}`
export const dustV=`attribute vec4 aS;uniform float uT,uPx,uSp;varying float vA;void main(){vec3 p=position;p.y=mod(p.y+uT*aS.x*uSp+14.,28.)-14.;p.x+=sin(uT*aS.y+aS.z*6.)*.5;vec4 v=viewMatrix*vec4(p,1.);gl_Position=projectionMatrix*v;gl_PointSize=uPx*aS.w/-v.z;vA=(.35+.65*sin(uT*aS.y*2.+aS.z*9.)*.5+.3)*smoothstep(1.,5.,-v.z);}`
export const dustF=`precision highp float;varying float vA;uniform vec3 uC;uniform float uO;void main(){float d=length(gl_PointCoord-.5)*2.;gl_FragColor=vec4(uC*exp(-d*d*4.)*vA*uO,0.);}`
// text: focuses in from blur while a light front passes left to right
export const txtF=`precision highp float;varying vec2 vU;uniform sampler2D uM;uniform float uP,uO,uW;void main(){float f=clamp((uP*(1.+uW)-vU.x*uW),0.,1.);f=1.-pow(1.-f,3.);
 vec4 c=vec4(0.);float l=(1.-f)*5.;vec2 px=vec2(exp2(l))/vec2(textureSize(uM,0))*.6;for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)c+=textureLod(uM,vU+vec2(i,j)*px*step(.01,l),l);c/=9.;
 float e=exp(-pow((clamp(uP*(1.+uW)-vU.x*uW,0.,1.)-.55)*4.,2.))*step(.1,uW);gl_FragColor=(c*f+vec4(c.rgb*e*.9,0.))*uO;}`
export const txtV=`varying vec2 vU;uniform vec4 uRc;void main(){vU=uv;gl_Position=vec4(uRc.xy+position.xy*uRc.zw,0.,1.);}`
// dark glass slab with a neon edge
export const slabF=common+`varying vec3 vL,vN,vW,vWN;varying vec4 vC;uniform vec3 uCam;uniform float uT;
uniform vec4 uS;uniform float uBev,uO,uGlow,uFrost,uCA,uCB,uEdge;uniform vec3 uTop,uBot,uGlowC;uniform vec2 uTint;uniform sampler2D uG,uTA,uTB;uniform vec4 uRA,uRB;uniform vec2 uSh;uniform float uEa;
vec4 content(sampler2D s,vec4 r){vec2 u=(vL.xy-r.zw)/r.xy+.5;if(u.x<0.||u.x>1.||u.y<0.||u.y>1.)return vec4(0.);return texture2D(s,u,-.6);}
vec3 blur(vec2 u,float l){vec3 c=vec3(0);float a=h1(gl_FragCoord.xy*.013)*6.283,r=exp2(l)*.0011;for(int i=0;i<6;i++){float k=a+float(i)*1.0472;c+=textureLod(uG,u+vec2(cos(k)*.5625,sin(k))*r*(mod(float(i),2.)>.5?1.:.55),l).rgb;}return c/6.;}
void main(){vec3 N=normalize(vWN),V=normalize(uCam-vW);if(!gl_FrontFacing)discard;
 float front=smoothstep(.95,.995,normalize(vN).z),ed=rbox(vL.xy,uS.xy,uS.z);vec2 scr=vC.xy/vC.w*.5+.5;vec3 n=mat3(viewMatrix)*N;
 vec3 bg=blur(scr-n.xy*vec2(.04,.07),uFrost);float v=sat(vL.y/uS.y+.5+vL.x/uS.x*.15);vec3 tint=mix(uBot,uTop,smoothstep(0.,1.,v));
 vec3 c=mix(bg*1.25,tint,mix(uTint.y,uTint.x,v));
 vec4 t=content(uTA,uRA)*uCA,t2=content(uTB,uRB)*uCB;t=t*(1.-t2.a)+t2;c=mix(c,c*(1.-t.a)+t.rgb,front);
 float an=atan(vL.x/uS.x,vL.y/uS.y),lit=mix(.16,1.,pow(.5+.5*cos(an-uEa),1.6));
 vec3 gc=mix(uGlowC,mix(vec3(.80,.13,.07),vec3(1.,.80,.52),sat(vL.x/uS.x+.5)),.6*sat(.35-vL.y/uS.y));float e1=exp(-pow((ed+.03)/.035,2.)),e2=exp(-abs(ed)*3.2);
 c+=(mix(gc,vec3(1.),.6)*e1*1.05+gc*e2*.32)*lit*uEdge;
 float F=pow(1.-sat(dot(N,V)),4.);c+=gc*(1.-front)*(.10+F*.7+.55*pow(sat(n.y),3.))*uEdge;
 float s=(vL.x*.8+vL.y*.6)/length(uS.xy);c+=mix(uGlowC,vec3(1.),.5)*uSh.y*exp(-pow((s-uSh.x)*7.,2.))*(.22+1.2*e1);
 c+=uGlowC*uGlow*(.25+.75*exp(ed*2.2));gl_FragColor=vec4(c,1.)*uO;}`
// self-lit crystal logo
export const solidF=common+`varying vec3 vW,vWN,vL;uniform vec3 uCam,uTop,uBot,uRim;uniform float uO,uT,uHot;
void main(){vec3 N=normalize(vWN),V=normalize(uCam-vW);float f=1.-sat(dot(N,V));vec3 c=mix(uBot,uTop,sat(vL.y*1.1+.5+vL.x*.25+.2*sin(vL.x*5.+vL.y*7.+uT*1.3)));
 c*=.55+.6*sat(dot(N,normalize(vec3(-.3,.7,.65))));c+=uRim*pow(f,1.6)*1.1;c+=vec3(1.)*uHot;gl_FragColor=vec4(c,1.)*uO;}`
export const brightF=`precision highp float;varying vec2 vU;uniform sampler2D uM;void main(){vec3 c=vec3(0);vec2 p=vec2(1./1920.,1./1080.)*1.5;c=(texture2D(uM,vU+p).rgb+texture2D(uM,vU-p).rgb+texture2D(uM,vU+vec2(p.x,-p.y)).rgb+texture2D(uM,vU+vec2(-p.x,p.y)).rgb)*.25;c=min(c,vec3(1.4));float l=dot(c,vec3(.30,.59,.11));gl_FragColor=vec4(c*smoothstep(.60,1.15,l),1.);}`
export const blurF=`precision highp float;varying vec2 vU;uniform sampler2D uM;uniform vec2 uD;void main(){vec3 c=vec3(0);float w=0.;for(int i=-10;i<=10;i++){float k=exp(-float(i*i)/38.);c+=texture2D(uM,vU+uD*float(i)).rgb*k;w+=k;}gl_FragColor=vec4(c/w,1.);}`
export const outF=`precision highp float;varying vec2 vU;uniform sampler2D uM,uB1,uB2;uniform float uFl,uBl;uniform vec3 uFc;void main(){vec3 c=texture2D(uM,vU).rgb+(texture2D(uB1,vU).rgb*.38+texture2D(uB2,vU).rgb*.50)*uBl;c+=uFc*uFl;float m=max(c.r,max(c.g,c.b));float k=m<=.94?m:.94+.06*(1.-exp(-(m-.94)/.06));c*=k/max(m,1e-4);c=mix(c,vec3(1.),smoothstep(1.15,2.6,m)*.75);gl_FragColor=vec4(c+(fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453)-.5)/255.,1.);}`
