// HyperFrames + Three.js: lit 3D sets, drawn cast on cards, then an ink pass (contours, pencil, paper) over everything.
import * as T from "./vendor/three.module.min.js";
import { rng } from "./draw.js";
export { T };
const W = 1920, H = 1080;
let gid = 1;
const gVS = `varying vec3 vN;varying float vZ;varying vec2 vU;flat varying float vI;void main(){vec4 p=vec4(position,1.);vec3 n=normal;vI=0.;
#ifdef USE_INSTANCING
p=instanceMatrix*p;n=mat3(instanceMatrix)*n;vI=float(gl_InstanceID);
#endif
vec4 m=modelViewMatrix*p;vZ=-m.z;vN=normalMatrix*n;vU=uv;gl_Position=projectionMatrix*m;}`;
const gFS = `varying vec3 vN;varying float vZ;varying vec2 vU;flat varying float vI;uniform float id;uniform sampler2D map;uniform float card;void main(){if(card>.5&&texture2D(map,vU).a<.5)discard;vec3 n=normalize(vN);if(!gl_FrontFacing)n=-n;gl_FragColor=vec4(n.xy,vZ,card>.5?-1.:id+vI);}`;
export function prep(scene) { // a line-pass twin for every mesh
  scene.traverse((o) => { if (!o.isMesh || o.userData.noG) return; const c = o.userData.card ? 1 : 0; o.userData.g = new T.ShaderMaterial({ vertexShader: gVS, fragmentShader: gFS, side: T.DoubleSide, uniforms: { id: { value: o.userData.id ?? gid++ * 3 }, map: { value: c ? o.material.map : null }, card: { value: c } } }); });
}
const quad = (fs, u) => { const s = new T.Scene(), m = new T.Mesh(new T.PlaneGeometry(2, 2), new T.ShaderMaterial({ vertexShader: "varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}", fragmentShader: fs, uniforms: u, depthTest: false, depthWrite: false })); m.frustumCulled = false; s.add(m); return { s, u }; };
export class Ink {
  constructor(canvas, ss = 2) {
    this.ss = ss; const r = (this.r = new T.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true })); r.setPixelRatio(1); r.setSize(W, H, false); r.shadowMap.enabled = true; r.shadowMap.type = T.PCFSoftShadowMap; r.outputColorSpace = T.LinearSRGBColorSpace; r.toneMapping = T.NoToneMapping; r.setClearColor(0, 0);
    const rt = (w, h, type, f, dep) => new T.WebGLRenderTarget(w, h, { type, minFilter: f, magFilter: f, depthBuffer: dep, generateMipmaps: false });
    this.b = rt(W * ss, H * ss, T.HalfFloatType, T.LinearFilter, true); this.g = rt(W * ss, H * ss, T.FloatType, T.NearestFilter, true); this.o = rt(W * ss, H * ss, T.UnsignedByteType, T.LinearFilter, false); this.b1 = rt(240, 135, T.HalfFloatType, T.LinearFilter, false); this.b2 = rt(240, 135, T.HalfFloatType, T.LinearFilter, false);
    const R = rng(5), d = new Uint8Array(256 * 256 * 4).map(() => R() * 255), n = new T.DataTexture(d, 256, 256); n.wrapS = n.wrapT = T.RepeatWrapping; n.minFilter = n.magFilter = T.LinearFilter; n.needsUpdate = true;
    this.cam2 = new T.Camera(); const v = (x) => ({ value: x });
    this.blur = quad(`varying vec2 v;uniform sampler2D t;uniform vec2 d;void main(){vec4 s=vec4(0.);float w=0.;for(int i=-9;i<=9;i++){float f=float(i),k=exp(-f*f/40.);s+=min(texture2D(t,v+d*f),vec4(1.5))*k;w+=k;}gl_FragColor=s/w;}`, { t: v(null), d: v(new T.Vector2()) });
    this.copy = quad(`varying vec2 v;uniform sampler2D t;void main(){gl_FragColor=vec4(texture2D(t,v).rgb,1.);}`, { t: v(this.o.texture) });
    this.post = quad(`varying vec2 v;uniform sampler2D B,G,L,N;uniform vec2 res;uniform float ss,boil,expo,con,glow,hatch,vig,ao;uniform vec4 fog,sun,sky;uniform vec3 sunk;uniform float moon;
vec4 n4(vec2 p){return texture2D(N,p/256.);}
float fb(vec2 p){return n4(p).r*.5+n4(p*2.1+7.).g*.3+n4(p*4.3+3.).b*.2;}
void main(){vec2 px=1./res;vec2 P=v*vec2(1920.,1080.);
 vec2 wob=(vec2(fb(P*.035+boil*17.),fb(P*.035+40.+boil*11.))-.5)*4.2*ss;float press=.45+1.25*fb(P*.014+90.);
 vec4 c=texture2D(G,v);vec2 q=v+wob*px;vec4 g0=texture2D(G,q);float near=g0.z>0.?clamp(pow(12./g0.z,.55),.38,1.5):.6;
 float ln=0.;bool cd=c.w<0.||g0.w<0.;
 for(int k=0;k<4;k++){vec2 d=k==0?vec2(1.,0.):k==1?vec2(0.,1.):k==2?vec2(.707,.707):vec2(.707,-.707);
  float R=ss*1.7*press*near;vec4 a=texture2D(G,q+d*px*R),b=texture2D(G,q-d*px*R);if(a.w<0.||b.w<0.){float zc=min(a.w<0.?a.z:1e6,b.w<0.?b.z:1e6);if(c.w>=0.&&g0.w>=0.&&g0.z>0.&&zc>g0.z+.4){ln=1.;continue;}cd=true;break;}
  bool s0=g0.z<=0.,s1=a.z<=0.,s2=b.z<=0.;if(s0!=s1||s0!=s2){ln=max(ln,1.);continue;}if(s0)continue;
  float iz=1./g0.z,cv=abs(1./a.z+1./b.z-2.*iz)/iz;ln=max(ln,smoothstep(.035,.07,cv));
  float r=ss*1.05*press*near;a=texture2D(G,q+d*px*r);b=texture2D(G,q-d*px*r);if(a.w<0.||b.w<0.)continue;
  if(abs(a.w-b.w)>.5)ln=max(ln,.92);
  vec3 na=vec3(a.xy,sqrt(max(0.,1.-dot(a.xy,a.xy)))),nb=vec3(b.xy,sqrt(max(0.,1.-dot(b.xy,b.xy))));ln=max(ln,smoothstep(.10,.42,1.-dot(na,nb))*.85*min(1.,near));}
 if(cd)ln=0.;
 vec4 bt=texture2D(B,v);vec3 L0=bt.rgb;float red=clamp((L0.r-max(L0.g,L0.b)*1.6)/max(L0.r,.02)*2.2-.35,0.,1.);
 float occ=0.;if(ao>0.&&c.z>0.&&c.w>=0.){float a0=n4(P*3.7).r*6.28;for(int i=0;i<14;i++){float f=(float(i)+.5)/14.,a=a0+float(i)*2.4;vec2 o=vec2(cos(a),sin(a)*1.78)*f*min(.09,.32/c.z);float z=texture2D(G,v+o).z;if(z>0.){float dz=c.z-z;occ+=clamp(dz*3.,0.,1.)*smoothstep(1.4,.3,dz);}}occ=clamp(occ/14.*2.*ao,0.,.75);}
 float l=dot(L0,vec3(.3,.4,.3))*expo*(1.-occ);float t=pow(max(l/(1.+.22*l),0.),1./2.2);t=clamp(.46+(t-.46)*con,0.,1.);
 float isSky=c.z<=0.?1.:0.;
 if(isSky>.5){vec2 A=(v-sun.xy)*vec2(1.778,1.);float r=length(A),an=atan(A.y,A.x);t=mix(sky.x,sky.y,smoothstep(1.,.0,v.y));t+=sun.w*exp(-r/.32)+sun.w*.5*exp(-r/.11);vec2 dr=A/max(r,1e-4);float ray=fb(dr*22.+50.)-.5+.6*(fb(dr*58.+90.)-.5);t+=sunk.x*ray*exp(-r/.75);t+=(fb(P*vec2(.02,.09))-.5)*sunk.y;
  float disc=smoothstep(.0016,0.,r-sun.z);if(moon>.5)disc*=smoothstep(0.,.0016,length(A-vec2(.017,.011))-sun.z*.93);t=mix(t,.985,disc);if(sky.z>0.){vec2 cell=floor(P/9.);vec4 h=n4(cell*1.37+.5);float s=step(1.-sky.z,fract(h.r*17.3+h.g*9.1));vec2 o=(fract(P/9.)-.5)*9.;t=max(t,s*smoothstep(1.5,.4,length(o))*(.35+.6*h.b));}}
 else{float f=(1.-exp(-max(c.z-fog.x,0.)/fog.y))*fog.w;t=mix(t,fog.z,f);ln*=1.-.88*f;red*=1.-.25*f;}
 // pencil lives in the darks; it follows the paper, not the camera
 float tooth=n4(P*1.13).r*.5+n4(P*2.3+31.).g*.5-.5;float wr=(fb(P*.012)-.5)*26.;float brk=fb(P*.21)-.5;
 float h1=clamp(sin((P.x*-.63+P.y*.777+wr)*6.283/6.4)+brk*2.4,0.,1.),h2=clamp(sin((P.x*.5+P.y*.866-wr)*6.283/7.1)+brk*2.4,0.,1.);
 float d1=smoothstep(.52,.22,t)*smoothstep(.03,.13,t),d2=smoothstep(.27,.10,t)*smoothstep(.03,.10,t);t*=1.-hatch*(1.-isSky)*(.24*h1*d1+.24*h2*d2);
 t+=tooth*.055*(.35+t);vec4 gl=texture2D(L,v);float gb=pow(max(dot(gl.rgb,vec3(.333))*expo,0.),.4545);t+=glow*max(gb-.42,0.);
 vec3 col=clamp(t,0.,1.)*vec3(1.,.988,.962);vec3 rc=vec3(.90,.045,.03)*clamp(.16+1.25*pow(L0.r*expo,.6),0.,1.0)*(1.+tooth*.35);rc+=vec3(.10)*smoothstep(.8,1.4,L0.r*expo);col=mix(col,rc,red);
 col=mix(col,vec3(.018,.016,.016),clamp(ln,0.,1.)*.96);
 vec2 e=(v-.5)*vec2(1.08,1.);col*=1.-vig*smoothstep(.36,.80,length(e));gl_FragColor=vec4(col,1.);}`,
      { B: v(this.b.texture), G: v(this.g.texture), L: v(this.b1.texture), N: v(n), res: v(new T.Vector2(W * ss, H * ss)), ss: v(ss), boil: v(0), expo: v(1), con: v(1.1), glow: v(0.2), hatch: v(1), vig: v(0.62), ao: v(1), fog: v(new T.Vector4(30, 80, 0.7, 0)), sun: v(new T.Vector4(0.5, 0.5, 0, 0)), sky: v(new T.Vector4(0.3, 0.3, 0, 0)), sunk: v(new T.Vector3()), moon: v(0) });
  }
  draw(S, t) {
    const r = this.r, u = this.post.u; S.update?.(t); S.camera.updateMatrixWorld(); S.scene.updateMatrixWorld();
    for (const [k, d] of Object.entries({ expo: 1, con: 1.1, glow: 0.2, hatch: 1, vig: 0.62, ao: 1, moon: 0 })) u[k].value = S.look[k] ?? d;
    u.fog.value.set(...(S.look.fog ?? [1e4, 1, 0, 0])); u.sky.value.set(...(S.look.sky ?? [0.3, 0.3, 0, 0])); const s = S.look.sun ?? [0, 0, 0, 0]; let xy = s; if (S.look.sunDir) { const p = new T.Vector3(...S.look.sunDir).multiplyScalar(900).add(S.camera.position).project(S.camera); xy = [p.x * 0.5 + 0.5, p.y * 0.5 + 0.5]; } u.sun.value.set(xy[0], xy[1], s[2], s[3]); u.sunk.value.set(...(S.look.sunk ?? [0, 0, 0])); u.boil.value = Math.floor(t * 6) % 7;
    r.setRenderTarget(this.b); r.clear(); r.render(S.scene, S.camera);
    const keep = []; S.scene.traverse((o) => { if (!o.isMesh) return; keep.push([o, o.material, o.visible]); if (o.userData.g) o.material = o.userData.g; else o.visible = false; }); const au = r.shadowMap.autoUpdate; r.shadowMap.autoUpdate = false; r.setRenderTarget(this.g); r.clear(); r.render(S.scene, S.camera); r.shadowMap.autoUpdate = au; for (const [o, m, vis] of keep) { o.material = m; o.visible = vis; }
    const b = this.blur.u; b.t.value = this.b.texture; b.d.value.set(1 / 240, 0); r.setRenderTarget(this.b2); r.render(this.blur.s, this.cam2); b.t.value = this.b2.texture; b.d.value.set(0, 1 / 135); r.setRenderTarget(this.b1); r.render(this.blur.s, this.cam2);
    r.setRenderTarget(this.o); r.render(this.post.s, this.cam2); r.setRenderTarget(null); r.render(this.copy.s, this.cam2); const gl = r.getContext(); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(4));
  }
}
