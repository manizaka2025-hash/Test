// All GLSL for the scene. Everything outputs linear HDR; bloom and ACES tone mapping follow in post.

const noise = /* glsl */`
float hash(vec3 p){ p=fract(p*.3183099+vec3(.1,.2,.3)); p*=17.; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
float vnoise(vec3 x){
  vec3 i=floor(x), f=fract(x); f=f*f*(3.-2.*f);
  return mix(mix(mix(hash(i),hash(i+vec3(1,0,0)),f.x),mix(hash(i+vec3(0,1,0)),hash(i+vec3(1,1,0)),f.x),f.y),
             mix(mix(hash(i+vec3(0,0,1)),hash(i+vec3(1,0,1)),f.x),mix(hash(i+vec3(0,1,1)),hash(i+vec3(1,1,1)),f.x),f.y),f.z);
}
float fbm(vec3 p){ float s=0.,a=.5; for(int i=0;i<5;i++){ s+=a*vnoise(p); p=p*2.03+7.1; a*=.5; } return s; }
`;

// Where a body is, given its mean anomaly. Same maths as kepler() in app.js.
const kepler = /* glsl */`
uniform vec3 uP, uQ; uniform float uE;
vec3 orbit(float M){
  float E=M+uE*sin(M);
  for(int i=0;i<4;i++) E-=(E-uE*sin(E)-M)/(1.-uE*cos(E));
  return uP*(cos(E)-uE)+uQ*sin(E);
}`;

/* ---------- Helix trail: a camera-facing ribbon worked out entirely on the GPU ---------- */
export const trail = {
  vertex: kepler + /* glsl */`
uniform float uM, uN, uLen, uWidth, uPx; uniform vec3 uDrift;
attribute float aT, aSide;
varying float vT, vSide, vAge, vNear;
vec3 at(float s){ return orbit(uM-uN*s)-uDrift*s; }   // s = years ago
void main(){
  float t=aT*aT*.35+aT*.65, s=t*uLen, d=uLen*.0002;   // denser near the planet
  vec3 p=at(s), q=at(s+d);
  vec3 dir=normalize(q-p+1e-6), eye=cameraPosition-p;
  float dist=length(eye);
  vec3 side=cross(dir,eye/dist); side/=max(length(side),.05);
  float w=max(uWidth*(1.-.5*t), uPx*dist*1.6);
  vNear=mix(.16,1.,smoothstep(2.,34.,dist)); vT=t; vSide=aSide; vAge=s;
  gl_Position=projectionMatrix*viewMatrix*vec4(p+side*aSide*w,1.);
}`,
  fragment: /* glsl */`
uniform vec3 uColor; uniform float uGain, uFocus;
varying float vT, vSide, vAge, vNear;
void main(){
  float x=vSide*vSide;
  float core=exp(-x*16.), glow=pow(1.-x,3.)*.22;
  float fade=pow(1.-vT,1.6)*(.35+1.1*exp(-vT*7.));
  vec3 c=mix(uColor,vec3(1.),core*.12*exp(-vT*9.));
  gl_FragColor=vec4(c*(core+glow)*fade*uGain*uFocus*vNear,1.);
}`
};

/* ---------- Planets ---------- */
export const planet = {
  vertex: /* glsl */`
uniform float uObl;
varying vec3 vW, vN, vAxis, vO; varying vec2 vUv;
void main(){
  vUv=uv; vO=normalize(position);
  vAxis=normalize(mat3(modelMatrix)*vec3(0.,1.,0.));
  vN=normalize(mat3(modelMatrix)*(normal/vec3(1.,uObl*uObl,1.)));
  vec4 w=modelMatrix*vec4(position,1.); vW=w.xyz;
  gl_Position=projectionMatrix*viewMatrix*w;
}`,
  fragment: noise + /* glsl */`
uniform sampler2D uMap; uniform vec2 uTexel; uniform float uBump, uGas, uTime, uR;
uniform vec4 uAtmo;   // rgb, strength
uniform vec3 uCenter;
#ifdef EARTH
uniform sampler2D uAux; uniform float uCloud;
#endif
#ifdef RINGS
uniform sampler2D uRing;
#endif
varying vec3 vW, vN, vAxis, vO; varying vec2 vUv;
float lum(vec3 c){ return dot(c,vec3(.3,.59,.11)); }
void main(){
  vec3 N=normalize(vN), V=normalize(cameraPosition-vW), L=normalize(-vW);
  vec3 T=normalize(cross(vAxis,N)+1e-5), B=cross(N,T);
  vec3 alb=texture2D(uMap,vUv).rgb;
  // Fine detail that fades in close up, where a 1K map alone would look soft
  float near=smoothstep(14.,3.,length(cameraPosition-uCenter)/uR);
  vec3 dp=uGas>.5?vO*vec3(9.,70.,9.):vO*48.;
  #ifndef EARTH
  if(near>.01){ float n=fbm(dp+(uGas>.5?fbm(vO*14.)*3.:0.))-.48; alb*=1.+n*near*(uGas>.5?.22:.75); }
  #endif
  float hx=lum(texture2D(uMap,vUv+vec2(uTexel.x,0.)).rgb)-lum(texture2D(uMap,vUv-vec2(uTexel.x,0.)).rgb);
  float hy=lum(texture2D(uMap,vUv+vec2(0.,uTexel.y)).rgb)-lum(texture2D(uMap,vUv-vec2(0.,uTexel.y)).rgb);
  vec3 n=normalize(N-uBump*(hx*T+hy*B));
  float g=dot(N,L), nl=dot(n,L);
  float day=smoothstep(-.06-.1*uAtmo.a,.16,g);
  float diff=max(nl,0.)*smoothstep(-.02,.06,g);
  if(uGas>.5) diff=pow(clamp((g+.06)/1.06,0.,1.),1.05);
  vec3 col;
  #ifdef EARTH
    vec3 aux=texture2D(uAux,vUv).rgb;
    vec2 cu=vUv+vec2(uCloud,0.);
    float cl=smoothstep(.12,.95,texture2D(uAux,cu).r);
    float sh=smoothstep(.12,.95,texture2D(uAux,cu+vec2(dot(L,T),dot(L,B))*.0022).r);
    float clear=mix(.22,1.,smoothstep(1.6,2.9,length(cameraPosition-uCenter)/uR)); cl*=clear; sh*=clear;   // clouds part on the way down
    float sea=smoothstep(.4,.9,aux.b);
    alb=mix(alb*1.25,alb*1.1+vec3(.002,.008,.02),sea);
    col=alb*diff*(1.-.55*sh*(1.-cl));
    vec3 H=normalize(L+V);
    float sp=pow(max(dot(N,H),0.),70.)*.34+pow(max(dot(N,H),0.),14.)*.05;
    col+=vec3(1.,.86,.66)*sp*sea*(1.-cl)*smoothstep(0.,.15,g);
    col=mix(col,vec3(.95,.97,1.)*pow(max(g+.04,0.),.9)*.95,cl*.93);
    col+=vec3(1.,.62,.28)*pow(aux.g,1.6)*1.5*(1.-day)*(1.-cl*.8);
  #else
    col=alb*diff;
  #endif
  #ifdef RINGS
    // Shadow of the rings across the cloud tops
    float dn=dot(L,vAxis), k=dot(uCenter-vW,vAxis)/(abs(dn)<1e-4?1e-4:dn);
    if(k>0.){ float r=length(vW+L*k-uCenter)/uR, u=(r-1.2410)/(2.2738-1.2410);
      if(u>0.&&u<1.) col*=1.-.82*texture2D(uRing,vec2(u,.5)).a; }
  #endif
  float mu=max(dot(N,V),0.);
  if(uGas>.5) col*=mix(.42,1.,pow(mu,.5));
  col=mix(col,uAtmo.rgb*day*max(g+.25,0.),uAtmo.a*pow(1.-mu,3.2));
  // low sun through air reddens the terminator
  col*=mix(vec3(1.),vec3(1.12,.86,.7),uAtmo.a*smoothstep(.28,0.,g)*day);
  col*=uGas>.5?1.65:1.95;
  col+=alb*.006;
  gl_FragColor=vec4(col,1.);
}`
};

/* ---------- Air glowing past the limb ---------- */
export const air = {
  vertex: /* glsl */`varying vec3 vW; void main(){ vec4 w=modelMatrix*vec4(position,1.); vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`,
  fragment: /* glsl */`
uniform vec4 uAtmo; uniform vec3 uCenter; uniform float uR; varying vec3 vW;
void main(){
  vec3 d=normalize(vW-cameraPosition), c=uCenter-cameraPosition;
  vec3 near=cameraPosition+d*dot(c,d)-uCenter; float b=length(near)/uR;
  float g=dot(near/(b*uR),normalize(-uCenter));
  float a=exp(-max(b-1.,0.)*38.)*smoothstep(1.12,1.04,b)*smoothstep(-.04,.5,g);
  gl_FragColor=vec4(uAtmo.rgb*a*uAtmo.a*1.5,1.);
}`
};

/* ---------- Saturn's rings (Cassini colour and opacity strip) ---------- */
export const rings = {
  vertex: /* glsl */`varying vec3 vW, vAxis; varying float vR;
void main(){ vR=length(position.xz); vAxis=normalize(mat3(modelMatrix)*vec3(0.,1.,0.)); vec4 w=modelMatrix*vec4(position,1.); vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`,
  fragment: noise + /* glsl */`
uniform sampler2D uRing; uniform vec3 uCenter; uniform float uR; varying vec3 vW, vAxis; varying float vR;
void main(){
  vec4 t=texture2D(uRing,vec2((vR-1.2410)/(2.2738-1.2410),.5));
  vec3 L=normalize(-vW), V=normalize(cameraPosition-vW);
  vec3 o=vW-uCenter; float b=dot(o,L), miss=length(o-L*b);
  float sh=b<0.?smoothstep(.965,1.01,miss/uR):1.;           // planet's shadow on the rings
  float lit=dot(L,vAxis)*dot(V,vAxis)>0.?1.:.34;             // seen from the unlit side
  float grain=.93+.14*vnoise(vec3(vR*420.,0.,0.));
  float fwd=1.+.8*pow(max(dot(-L,V),0.),8.);
  gl_FragColor=vec4(t.rgb*t.rgb*1.35*grain*lit*fwd*(.012+sh),t.a*.96);
}`
};

/* ---------- Sun ---------- */
export const sun = {
  vertex: /* glsl */`varying vec3 vN, vW, vO; varying vec2 vUv;
void main(){ vUv=uv; vO=position; vN=normalize(mat3(modelMatrix)*normal); vec4 w=modelMatrix*vec4(position,1.); vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`,
  fragment: noise + /* glsl */`
uniform sampler2D uMap; uniform float uTime, uGain; varying vec3 vN, vW, vO; varying vec2 vUv;
void main(){
  float mu=max(dot(normalize(vN),normalize(cameraPosition-vW)),0.);
  vec3 q=vec3(fbm(vO*5.+uTime*.05),fbm(vO*5.+9.-uTime*.04),fbm(vO*5.+21.));
  float big=dot(texture2D(uMap,vUv+(q.xy-.5)*.012).rgb,vec3(.3,.6,.1));
  float cell=fbm(vO*26.+q*3.+uTime*.12), fine=fbm(vO*80.-q*4.-uTime*.2);
  float l=clamp(big*.95+(cell-.48)*.75+(fine-.48)*.45,0.,1.3);
  vec3 c=mix(vec3(.62,.07,.004),vec3(1.,.36,.05),smoothstep(.05,.5,l));
  c=mix(c,vec3(1.,.78,.42),smoothstep(.45,1.05,l));
  float limb=1.-.62*(1.-pow(mu,.55));
  c*=limb*mix(vec3(1.,.62,.4),vec3(1.),pow(mu,.4));
  c+=vec3(1.,.3,.05)*pow(1.-mu,5.)*.8;
  gl_FragColor=vec4(c*2.5*uGain,1.);
}`
};
export const corona = {
  vertex: /* glsl */`uniform float uSize; varying vec2 vP;
void main(){ vP=position.xy*2.; vec4 m=modelViewMatrix*vec4(0.,0.,0.,1.); m.xy+=position.xy*uSize; gl_Position=projectionMatrix*m; }`,
  fragment: noise + /* glsl */`
uniform float uTime, uSun, uGain; varying vec2 vP;
void main(){
  float r=length(vP), d=r/uSun; if(r>1.) discard;
  vec2 a=vP/r;
  float ray=fbm(vec3(a*3.2,uTime*.03+d*.22)), wisp=fbm(vec3(a*11.,d*.7-uTime*.05));
  float k=exp(-(d-1.)*1.25)*(.35+1.1*ray*ray)+exp(-(d-1.)*.42)*.17*(ray*1.4)*(wisp+.3);
  k+=exp(-abs(d-1.)*16.)*.5*(.4+wisp);
  k*=smoothstep(1.,.35,r);
  gl_FragColor=vec4(mix(vec3(1.,.42,.13),vec3(1.,.80,.58),clamp(1.6-d*.45,0.,1.))*k*uGain*uGain,1.);
}`
};

/* ---------- Milky Way (ESO panorama, galactic coordinates) ---------- */
export const sky = {
  vertex: /* glsl */`varying vec3 vD; void main(){ vD=position; vec4 p=projectionMatrix*mat4(mat3(viewMatrix))*vec4(position,1.); gl_Position=p.xyww; }`,
  fragment: noise + /* glsl */`uniform sampler2D uMap; varying vec3 vD;
void main(){
  vec3 d=normalize(vD);
  vec2 uv=vec2(.5-atan(-d.z,d.x)/6.2831853,.5+asin(clamp(d.y,-1.,1.))/3.14159265);
  vec3 c=texture2D(uMap,uv).rgb;
  c=max(c-.0012,0.)*1.05;
  gl_FragColor=vec4(c,1.);
}`
};
export const stars = {
  vertex: /* glsl */`attribute vec4 aC; uniform float uPr; varying vec3 vC;
void main(){ vC=aC.rgb; vec4 p=projectionMatrix*mat4(mat3(viewMatrix))*vec4(position,1.); gl_Position=p.xyww; gl_PointSize=aC.a*uPr; }`,
  fragment: /* glsl */`varying vec3 vC; void main(){ float d=length(gl_PointCoord-.5)*2.; float a=exp(-d*d*5.)-.0067; if(a<0.) discard; gl_FragColor=vec4(vC*a,1.); }`
};

/* ---------- Dust streaming past, so the forward motion reads ---------- */
export const dust = {
  vertex: /* glsl */`uniform vec3 uShift, uStreak; uniform float uBox; attribute float aEnd, aB; varying float vA;
void main(){
  vec3 o=cameraPosition, p=position*uBox+uShift-o; p=mod(p+uBox*.5,uBox)-uBox*.5;
  float r=length(p); vA=aB*smoothstep(uBox*.5,uBox*.2,r)*smoothstep(2.,14.,r)*(1.-aEnd);
  gl_Position=projectionMatrix*viewMatrix*vec4(p+o+uStreak*aEnd,1.);
}`,
  fragment: /* glsl */`uniform float uGain; varying float vA; void main(){ gl_FragColor=vec4(vec3(.62,.74,1.)*vA*uGain,1.); }`
};

/* ---------- Asteroid belt ---------- */
export const belt = {
  vertex: /* glsl */`uniform vec3 uU, uV, uW; uniform float uM, uPx, uPr; uniform float uExp; attribute vec4 aO; varying float vA;
void main(){
  float a=aO.x, w=6.2831853*pow(a,-1.5*uExp);          // Kepler's third law, per rock
  float t=aO.y+w*uM, r=aO.w;
  vec3 p=(uU*cos(t)+uV*sin(t))*r+uW*aO.z*r;
  vec4 m=viewMatrix*vec4(p,1.); gl_Position=projectionMatrix*m;
  float s=.05/(uPx*-m.z); gl_PointSize=clamp(s,1.,2.)*uPr; vA=clamp(s,.12,1.)*mix(.25,1.,smoothstep(4.,30.,-m.z));
}`,
  fragment: /* glsl */`varying float vA; void main(){ float d=length(gl_PointCoord-.5)*2.; if(d>1.) discard; gl_FragColor=vec4(vec3(.42,.36,.29)*vA*(1.-d*.6),1.); }`
};

/* ---------- Lens: vignette, a trace of fringing, fine grain, dither ---------- */
export const lens = {
  uniforms: { tDiffuse: { value: null }, uTime: { value: 0 } },
  vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
  fragmentShader: /* glsl */`uniform sampler2D tDiffuse; uniform float uTime; varying vec2 vUv;
void main(){
  vec2 c=vUv-.5; float r=dot(c,c);
  vec3 col=vec3(texture2D(tDiffuse,vUv+c*r*.004).r,texture2D(tDiffuse,vUv).g,texture2D(tDiffuse,vUv-c*r*.004).b);
  col*=1.-r*.62;
  float n=fract(sin(dot(gl_FragCoord.xy+fract(uTime)*91.7,vec2(12.9898,78.233)))*43758.5453);
  col+=(n-.5)*(.012+.018*sqrt(max(col.g,0.))*(1.-col.g));
  gl_FragColor=vec4(col,1.);
}`
};
