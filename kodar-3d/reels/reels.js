// Two 10 s vertical reels. Every frame is a pure function of (reel, time), so rendering can be split between workers.
import * as THREE from 'three';
import { buildCar } from '../car.js';
import { rng, cyl, box, rbox, strip, Part, H, V } from '../kit.js';

const Q = new URLSearchParams(location.search), W = +(Q.get('w') || 1080), HH = Math.round(W * 16 / 9), REEL = Q.get('reel') || 'storm', STORM = REEL === 'storm';
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); renderer.setPixelRatio(1); renderer.setSize(W, HH, false); document.body.append(renderer.domElement);
renderer.toneMapping = THREE.AgXToneMapping; renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(30, 9 / 16, .08, 6000);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), ss = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); }, mix = (a, b, t) => a + (b - a) * t;

/* ---- mood ---- */
const L = STORM
  ? { sun: V(-.62, .3, .55), sunC: '#f4f1ea', sunI: 2.5, top: '#6f8499', mid: '#a9bac9', hor: '#dfe7ee', fog: '#d3dde6', den: .0085, env: .85, exp: 1.28 }
  : { sun: V(.78, .17, -.5), sunC: '#ffc08a', sunI: 4.6, top: '#24476f', mid: '#6d8fae', hor: '#e8bd98', fog: '#93a5b8', den: .00042, env: 1.05, exp: 1.2 };
L.sun.normalize(); renderer.toneMappingExposure = L.exp;

/* ---- noise shared by CPU terrain ---- */
const hh = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); };
const ns = (x, y) => { const i = Math.floor(x), j = Math.floor(y); let f = x - i, g = y - j; f = f * f * (3 - 2 * f); g = g * g * (3 - 2 * g); return mix(mix(hh(i, j), hh(i + 1, j), f), mix(hh(i, j + 1), hh(i + 1, j + 1), f), g); };
const fbm = (x, y, o) => { let a = .5, s = 0; for (let i = 0; i < o; i++) { s += a * ns(x, y); x = x * 2.03 + 17.1; y = y * 2.03 + 3.7; a *= .5; } return s; };
const ridge = (x, y, o) => { let a = .5, s = 0; for (let i = 0; i < o; i++) { const n = 1 - Math.abs(2 * ns(x, y) - 1); s += a * n * n; x = x * 2.07 + 9.2; y = y * 2.07 + 5.3; a *= .48; } return s; };
const AMP = STORM ? 1.5 : 1.1, path = x => AMP * 2.2 * Math.sin(x / 45) + AMP * .55 * Math.sin(x / 21 + 1), dpath = x => (path(x + .05) - path(x - .05)) / .1;
const KX = 150;
function ground(x, z) {
  const near = (fbm(x / 26, z / 26, 2) - .37) * 1.5 + (fbm(x / 6 + 40, z / 5, 2) - .37) * .16, r = Math.hypot(x - 60, z), hill = ss(70, 420, r) * (fbm(x / 170 + 5, z / 170, 4) - .28) * 46;
  const kick = 1.0 * Math.exp(-(((x - KX) / 6) ** 2)) * Math.exp(-((z - path(x)) ** 2) / 60);
  const m = STORM ? 0 : ss(420, 1500, r) * (.45 + .75 * fbm(x / 1500 + 2, z / 1500 + 8, 2)); return near + kick + hill * (STORM ? .4 : 1) + m * ridge(x / 720 + 3.3, z / 720 + 1.7, 5) * 560;
}
const axis = (a, b, d, far, g) => { const p = []; for (let x = a; x <= b; x += d) p.push(x); let s = d, x = p.at(-1); while (x < far) { s *= g; x += s; p.push(x); } s = d; x = a; const q = []; while (x > -far) { s *= g; x -= s; q.unshift(x); } return [...q, ...p]; };
function mesh(X, Z, sink) {
  const pos = new Float32Array(X.length * Z.length * 3), idx = []; let k = 0; for (const z of Z) for (const x of X) { pos[k++] = x; pos[k++] = ground(x, z) - (sink && Math.max(Math.abs(x - 110) - 150, Math.abs(z)) < 330 ? 40 : 0); pos[k++] = z; }
  for (let j = 0; j < Z.length - 1; j++) for (let i = 0; i < X.length - 1; i++) { const a = j * X.length + i, b = a + 1, c = a + X.length, d = c + 1; idx.push(a, c, b, b, c, d); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals(); return g;
}
const GL = `float h2(vec2 p){p=fract(p*vec2(.1031,.1130));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x*97.3);}
 float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}
 float f2(vec2 p){float a=.5,s=0.;for(int i=0;i<4;i++){s+=a*n2(p);p=p*2.03+7.7;a*=.5;}return s;}`;
const tu = { carX: { value: 0 }, amp: { value: AMP }, airA: { value: 1e5 }, airB: { value: 1e5 } };
const snow = new THREE.MeshStandardMaterial({ color: '#ffffff', roughness: .82 });
snow.onBeforeCompile = s => {
  Object.assign(s.uniforms, tu); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 wp;varying vec3 wn;').replace('#include <begin_vertex>', '#include <begin_vertex>\nwp=position;wn=normal;');
  s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 wp;varying vec3 wn;uniform float carX,amp,airA,airB;${GL}
   float pz(float x){return amp*(2.2*sin(x/45.)+.55*sin(x/21.+1.));}
   float rut(vec2 p){float sl=amp*(2.2/45.*cos(p.x/45.)+.55/21.*cos(p.x/21.+1.));float d=(p.y-pz(p.x))/sqrt(1.+sl*sl);float w=abs(abs(d)-.96);return (1.-smoothstep(.2,.27,w+.05*n2(p*9.)))*smoothstep(1.35,1.75,carX-p.x)*step(.5,1.-step(airA,p.x)*step(p.x,airB));}
   float berm(vec2 p){float d=p.y-pz(p.x);float w=abs(abs(d)-.96);return exp(-pow((w-.34)/.09,2.))*smoothstep(1.35,1.9,carX-p.x);}
   float mh(vec2 p,float dist){vec2 q=vec2(p.x*.55+p.y*.22,p.y*1.5-p.x*.3);float s=f2(q*.8)*.17+n2(q*vec2(1.6,5.))*.035+n2(p*13.)*.008*(1.-smoothstep(6.,30.,dist));float r=rut(p);
    s+=berm(p)*(.05+.05*n2(p*8.));return s-r*(.09+.028*step(.5,fract(p.x*7.+abs(fract((p.y-pz(p.x))*4.)-.5)*1.3)));}`)
   .replace('#include <color_fragment>', `#include <color_fragment>
    float dist=length(vViewPosition);float far=smoothstep(140.,520.,length(wp.xz-vec2(60.,0.)));float R=rut(wp.xz);
    float sl=1.-normalize(wn).y;float st=f2(wp.xz*vec2(.012,.05)+wp.y*.03);float st2=f2(wp.xz*.11+wp.y*.12);
    float rock=far*smoothstep(.07,.2,sl*1.15+(st-.47)*.42+(st2-.47)*.2);float patchy=(1.-far)*0.;
    vec3 sn=vec3(.86,.9,.95)*(.93+.12*n2(wp.xz*.35));vec3 rk=mix(vec3(.055,.07,.09),vec3(.12,.125,.14),st2);
    diffuseColor.rgb=mix(sn,rk,clamp(rock+patchy,0.,1.));diffuseColor.rgb*=1.-R*.2;`)
   .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
    {float e=.02+dist*.0012;float a=mh(wp.xz,dist),b=mh(wp.xz+vec2(e,0.),dist),c=mh(wp.xz+vec2(0.,e),dist);float kf=1.-smoothstep(60.,260.,dist)*.75;vec3 g=vec3(-(b-a)/e,0.,-(c-a)/e)*kf;normal=normalize(normal+(viewMatrix*vec4(g,0.)).xyz);}`)
   .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor=mix(.9,.45,step(.985,h2(floor(wp.xz*70.)))*(1.-smoothstep(4.,22.,length(vViewPosition))));');
};
{ const near = new THREE.Mesh(mesh(axis(-50, 270, .6, 560, 1.06), axis(-26, 26, .5, 400, 1.06), false), snow); near.receiveShadow = true; near.frustumCulled = false; scene.add(near);
  if (!STORM) { const n = 300, a = [...Array(n)].map((_, i) => (i / (n - 1) * 2 - 1) * 3400); const far = new THREE.Mesh(mesh(a, a, true), snow); far.frustumCulled = false; scene.add(far); } }

/* ---- sky + environment ---- */
const skyM = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: { top: { value: new THREE.Color(L.top) }, mid: { value: new THREE.Color(L.mid) }, hor: { value: new THREE.Color(L.hor) }, sun: { value: L.sun }, sunC: { value: new THREE.Color(L.sunC) }, st: { value: STORM ? 1 : 0 }, gnd: { value: new THREE.Color(STORM ? '#c5ced6' : '#8fa3ba') }, T: { value: 0 } },
  vertexShader: 'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader: `varying vec3 d;uniform vec3 top,mid,hor,sun,sunC,gnd;uniform float st,T;${GL}
  void main(){vec3 v=normalize(d);float y=max(v.y,0.);vec3 c=mix(hor,mid,smoothstep(0.,.2,y));c=mix(c,top,smoothstep(.12,.7,y));float s=max(dot(v,sun),0.);
  if(st<.5){vec2 p=v.xz/(v.y+.1);p.x*=.45;float q=f2(p*1.3+T*.01+2.);float cl=smoothstep(.42,.72,q)*smoothstep(.0,.1,v.y);float lit=smoothstep(.2,1.,s*.7+.3-(q-.5)*1.2);vec3 cc=mix(vec3(.2,.27,.37),sunC*1.15,lit*lit);c=mix(c,cc,cl*.85);c+=sunC*(pow(s,6.)*.28+pow(s,70.)*.8+pow(s,900.)*3.*(1.-cl*.5)+smoothstep(.99988,.99993,s)*30.);}
  else c*=.96+.08*f2(v.xz*3./(v.y+.4)+T*.05);
  if(v.y<0.)c=mix(hor,gnd,smoothstep(0.,-.08,v.y));gl_FragColor=vec4(c,1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  }` });
const sky = new THREE.Mesh(new THREE.SphereGeometry(5000, 48, 24), skyM), es = new THREE.Scene(); es.add(new THREE.Mesh(new THREE.SphereGeometry(50, 48, 24), skyM)); scene.environment = new THREE.PMREMGenerator(renderer).fromScene(es, .02, .1, 200).texture; scene.environmentIntensity = L.env; scene.add(sky); scene.fog = new THREE.FogExp2(L.fog, L.den);
const sun = new THREE.DirectionalLight(L.sunC, L.sunI); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.bias = -.0005; sun.shadow.normalBias = .03; sun.shadow.radius = STORM ? 7 : 2; scene.add(sun, sun.target);

/* ---- rocks ---- */
{ const R = rng(21), O = new THREE.Object3D(), rm = new THREE.MeshStandardMaterial({ color: '#34373b', roughness: .95, flatShading: true });
  rm.onBeforeCompile = s => { s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 wq,wr;').replace('#include <begin_vertex>', '#include <begin_vertex>\nwq=(instanceMatrix*vec4(position,1.)).xyz;wr=normalize(mat3(instanceMatrix)*normal);'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 wq,wr;' + GL).replace('#include <color_fragment>', '#include <color_fragment>\nfloat sn=smoothstep(.42,.66,normalize(wr).y+(f2(wq.xz*3.+wq.y)-.47)*.9);diffuseColor.rgb=mix(diffuseColor.rgb*(.6+.9*f2(wq.xy*5.+wq.z*4.)),vec3(.86,.9,.95),sn);'); };
  for (let g = 0; g < 4; g++) { const G = new THREE.IcosahedronGeometry(1, 3), p = G.attributes.position, v = V(0, 0, 0); for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); const n = .72 + .55 * fbm(v.x * 1.3 + g * 9 + v.z, v.y * 1.4 + v.z * .8 + 4, 3); v.multiplyScalar(n); for (const [a, b, c, d] of [[1, .3, .2, .74], [-.6, .5, .7, .7], [.1, .4, -1, .72], [-.8, .2, -.5, .76]]) { const l = Math.hypot(a, b, c), q = (v.x * a + v.y * b + v.z * c) / l - d * .9; if (q > 0) v.addScaledVector(V(a / l, b / l, c / l), -q); } p.setXYZ(i, v.x, v.y * .72, v.z); } G.computeVertexNormals();
    const N = STORM ? 900 : 620, m = new THREE.InstancedMesh(G, rm, N); let n = 0; while (n < N) { const x = -60 + R() * 280, sp = STORM ? (R() < .6 ? 12 : 60) : R() < .6 ? 32 : 90, z = (R() * 2 - 1) * sp, d = Math.abs(z - path(x)); if (d < (STORM ? 2.9 : 3.4) || fbm(x / 9 + 3, z / 7, 2) < .4) continue; let s = .07 + .5 * Math.pow(R(), 5) + (R() < .025 ? .7 : 0); if (d < 6) s = Math.min(s, .4); O.position.set(x, ground(x, z) - s * .18, z); O.rotation.set(R() * .4, R() * 6.3, R() * .4); O.scale.set(s * (1 + R() * .6), s, s * (1 + R() * .4)); O.updateMatrix(); m.setMatrixAt(n++, O.matrix); } m.castShadow = m.receiveShadow = true; m.frustumCulled = false; scene.add(m); } }

/* ---- winter-spec vehicle ---- */
const K = buildCar(), car = K.car, M = K.M, LIFT = .14, RAD = .54; scene.add(car);
M.paint.color.set('#22272b'); M.paint.roughness = .36; M.paint.metalness = .6; M.glass.color.set('#0b1012'); for (const g of [M.glass, M.tint]) { g.transparent = false; g.opacity = 1; g.depthWrite = true; g.color.set('#090d10'); }
const amber = M.head.clone(); amber.name = 'amber_led'; amber.color.set('#ffc070'); amber.emissive.set('#ffab45'); amber.emissiveIntensity = 5; K.T.roof.traverse(o => { if (o.material === M.head) o.material = amber; });
M.head.emissiveIntensity = 6; M.drl.emissiveIntensity = 3; M.tail.emissiveIntensity = 1.6; M.ambient.emissiveIntensity = .6; K.steer.visible = true;
for (const flip of [false, true]) { // wide flares for flotation tyres
  const P = new Part('wide_flare_' + flip, car, [0, 0, 0], flip), A = [[.93, .52], [1.05, .9], [1.25, 1.06], [1.75, 1.06], [1.95, .9], [2.07, .52]], B = [[.9, .52], [.985, .97], [1.2, 1.16], [1.8, 1.16], [2.03, .97], [2.15, .52]];
  for (const s of [1, -1]) { const f = ([x, y], z) => [s * x, y, z], S = (p, zp, q, zq) => P.add(s > 0 ? strip(q.map(c => f(c, zq)), p.map(c => f(c, zp))) : strip(p.map(c => f(c, zp)), q.map(c => f(c, zq))), M.black);
    S(A, 1.245, B, 1.2); S(B, 1.2, B.map(([x, y]) => [x, y + .035]), .92); S(A, .9, A, 1.245); for (const [x, y] of [[1.0, .8], [1.12, 1.03], [1.35, 1.11], [1.65, 1.11], [1.88, 1.03], [2.0, .8]]) P.add(cyl(.012, .014, 6), M.steel, [s * x, y, 1.222], [H, 0, 0]); }
  P.add(box(.02, .34, .3), M.rubber, [-2.12, .5, 1.05], [0, 0, -.12]).build(); }
for (const w of K.wheels) { w.sp.scale.set(RAD / .462, RAD / .462, 1.38); w.z = Math.sign(w.st.position.z) * .955; w.st.position.z = w.z; w.st.position.y = RAD - LIFT; }
const dusted = new Set(); car.traverse(o => { if (o.isMesh && [M.paint, M.black, M.gloss, M.rubber, M.green, M.orange, M.steel, M.mesh, M.dark].includes(o.material)) dusted.add(o.material); });
for (const m of dusted) m.onBeforeCompile = s => { s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 lp,ln;').replace('#include <begin_vertex>', '#include <begin_vertex>\nlp=position;ln=normal;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 lp,ln;float dst;' + GL).replace('#include <color_fragment>', `#include <color_fragment>\n{vec2 lq=abs(normalize(ln).y)>.6?lp.xz:vec2(lp.x+lp.z*.9,lp.y+lp.z*.35);float n=f2(lq*4.5+3.),q=f2(lq*17.);float up=smoothstep(.5,.95,normalize(ln).y);dst=clamp(up*smoothstep(${STORM ? '.36,.6' : '.5,.72'},n*.75+q*.3)*.95+smoothstep(${STORM ? '.5,.68' : '.56,.72'},q*.6+n*.45)*.6*(1.-smoothstep(-.3,.75,lp.y)),0.,1.);${m === M.rubber ? 'dst=max(dst*0.,smoothstep(.47,.6,q)*.55);' : ''}diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.86,.9,.95),dst);}`).replace('#include <metalnessmap_fragment>', '#include <metalnessmap_fragment>\nmetalnessFactor*=1.-dst;roughnessFactor=mix(roughnessFactor,.92,dst);'); };
const beams = [-.7, .7].map(z => { const l = new THREE.SpotLight('#eaf1ff', STORM ? 90 : 50, 45, .4, .7, 1.3); l.position.set(2.35, .98, z); l.target.position.set(12, -.3, z * 1.5); car.add(l, l.target); return l; });
const soft = (() => { const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d'), g = x.createRadialGradient(64, 64, 0, 64, 64, 64); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(.18, 'rgba(255,255,255,.42)'); g.addColorStop(.5, 'rgba(255,255,255,.09)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c); })();
const glow = (c, x, y, z, s, dir) => { const m = new THREE.Sprite(new THREE.SpriteMaterial({ map: soft, color: c, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, fog: false })); m.position.set(x, y, z); m.scale.setScalar(s); m.userData = { dir, s }; car.add(m); return m; };
const glows = [glow('#dfe9ff', 2.38, .98, .7, 1.1, 1), glow('#dfe9ff', 2.38, .98, -.7, 1.1, 1), ...[-.42, -.14, .14, .42].map(z => glow('#ffb35c', .22, 2.02, z, .5, 1)), glow('#ff2a1c', -2.34, 1.08, .8, .7, -1), glow('#ff2a1c', -2.34, 1.08, -.8, .7, -1)];

/* ---- motion: x(t) along the path, everything else derived ---- */
const g2 = x => { const z = path(x), a = Math.atan(dpath(x)); return { z, a }; };
function state(shot, t) {
  const v0 = shot.v, a = shot.brake || 0, ts = a ? Math.max(0, t - (shot.t0 || 0)) : 0, tm = a ? Math.min(ts, v0 / a) : 0, x = shot.x + v0 * (t - ts) + (a ? v0 * tm - a * tm * tm / 2 : v0 * ts), v = a ? v0 - a * tm : v0, { z, a: yaw } = g2(x);
  return { x, z, v, yaw, roll: 0, t };
}
function land(shot) { if (shot.lt) return shot.lt; const y0 = ground(shot.air, path(shot.air)); let t = .3; while (t < 2.5 && y0 + 4.6 * t - 4.905 * t * t > ground(shot.air + shot.v * t, path(shot.air + shot.v * t)) + .02) t += .01; return shot.lt = t; }
const up = V(0, 1, 0), e = new THREE.Euler(), wob = (t, s) => (ns(t * 5.5 + s, s) - .5) + .5 * (ns(t * 13 + s, s + 3) - .5);
function place(shot, t) {
  const s = state(shot, t), c = Math.cos(s.yaw), n = Math.sin(s.yaw), at = (f, r) => ground(s.x + f * c - r * n, s.z + f * n + r * c), hf = (at(1.5, .95) + at(1.5, -.95)) / 2, hr = (at(-1.5, .95) + at(-1.5, -.95)) / 2, hl = (at(1.5, -.95) + at(-1.5, -.95)) / 2, hR = (at(1.5, .95) + at(-1.5, .95)) / 2, k = clamp(s.v / 8);
  const curv = (dpath(s.x + 1) - dpath(s.x - 1)) / 2, slip = clamp(curv * s.v * s.v * .02 * k, -.2, .2), bob = wob(t * 1.5, 1) * .11 * k, sink = -.075;
  car.position.set(s.x, (hf + hr) / 2 + LIFT + sink + bob, s.z); e.set(Math.atan((hl - hR) / 1.9) + clamp(curv * s.v * s.v * .009, -.07, .07) + wob(t * 1.4, 5) * .04 * k, -s.yaw - slip, Math.atan((hf - hr) / 3) + wob(t * 1.5, 9) * .042 * k - (shot.brake && s.v > .5 && t > (shot.t0 || 0) ? .022 : 0), 'YZX'); car.rotation.copy(e);
  const j = shot.air; let air = 0; tu.airA.value = tu.airB.value = 1e5; if (j) { const y0 = ground(j, path(j)), tt = (s.x - j) / s.v, by = y0 + 4.6 * tt - 4.905 * tt * tt, gyc = (hf + hr) / 2; tu.airA.value = j - 1; tu.airB.value = j + land(shot) * s.v; if (tt > 0 && tt < land(shot)) { air = 1; car.position.y = Math.max(gyc, by) + LIFT + sink; car.rotation.set(.03 * tt, -s.yaw - .05, mix(.14, -.1, clamp(tt / 1.0)), 'YZX'); } else if (tt > 0) { const q = tt - land(shot); car.position.y -= .16 * Math.exp(-q * 9) * Math.sin(q * 16); } }
  if (shot.drift) car.rotation.y += shot.drift;
  const steer = Math.atan(3 * curv) * 1.2 - slip * .9 - (shot.drift || 0) * 1.3; for (const w of K.wheels) { w.st.position.y = RAD - LIFT - (air ? .09 : bob * .85); if (w.front) w.st.rotation.y = -steer; w.sp.rotation.z = (w.z < 0 ? 1 : -1) * (s.x / RAD) * 1.0; } K.steer.rotation.z = -steer * 6; K.pose(); car.updateMatrixWorld(true); tu.carX.value = s.x; return s;
}

/* ---- particles ---- */
const PN = 14000, pp = new Float32Array(PN * 3), pa = new Float32Array(PN * 4), pg = new THREE.BufferGeometry(); pg.setAttribute('position', new THREE.BufferAttribute(pp, 3)); pg.setAttribute('a', new THREE.BufferAttribute(pa, 4)); pg.boundingSphere = new THREE.Sphere(V(0, 0, 0), 1e6);
const pu = { map: { value: soft }, S: { value: 1 }, fogC: { value: new THREE.Color(L.fog) }, den: { value: L.den }, lit: { value: new THREE.Color(STORM ? '#e3e9ef' : '#ffd9b4') }, sh: { value: new THREE.Color(STORM ? '#c4ced8' : '#8ea6c4') }, sunV: { value: V(0, 0, 0) }, ex: { value: 1 } };
const pts = new THREE.Points(pg, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: pu, vertexShader: 'attribute vec4 a;varying vec4 b;varying float d;varying vec3 vp;uniform float S;void main(){b=a;vec4 p=modelViewMatrix*vec4(position,1.);vp=normalize(p.xyz);d=-p.z;p.xyz*=max(.5,1.-a.x*.45/max(d,.1));gl_Position=projectionMatrix*p;gl_PointSize=min(S*a.x/max(.25,d),900.);}',
  fragmentShader: `uniform sampler2D map;uniform vec3 fogC,lit,sh,sunV;uniform float den,ex;varying vec4 b;varying float d;varying vec3 vp;void main(){vec2 u=gl_PointCoord-.5;float r=length(u)*2.;float al=b.z>.5?smoothstep(1.,.35,r):texture2D(map,gl_PointCoord).a*1.6;al*=b.y*smoothstep(.2,1.1,d);if(al<.003)discard;
  float back=pow(max(dot(vp,sunV),0.),3.);vec3 c=mix(sh,lit,clamp(b.w+back*.9-u.y*.5,0.,1.))*(1.+back*.9);float f=exp(-den*den*d*d);c=mix(fogC,c,f);gl_FragColor=vec4(c,clamp(al,0.,1.));
  }` })); pts.frustumCulled = false; pts.renderOrder = 5; scene.add(pts);
const r1 = (i, s) => hh(i * .7131 + s * 3.17, s * 1.931 + i * .0137);
function particles(shot, t, s) {
  let n = 0; const put = (x, y, z, size, al, kind, l) => { if (n >= PN || al <= 0) return; pp.set([x, y, z], n * 3); pa.set([size, al, kind, l], n * 4); n++; };
  const wind = STORM ? V(-5.5, .3, 3.2) : V(-1.2, .2, .8);
  // powder thrown by each wheel
  const rate = STORM ? 400 : 440, life = STORM ? 1.1 : 1.3;
  for (let w = 0; w < 4; w++) for (let i = Math.ceil((t - life) * rate); i <= t * rate; i++) {
    const te = i / rate, q = state(shot, te); let pw = shot.pow ?? 1; if (shot.air) { const f = (q.x - shot.air) / q.v, l = land(shot); if (f > 0 && f < l) continue; if (f >= l) pw *= 1 + 1.1 * Math.exp(-(f - l) * 7); } const ag = t - te, id = i * 4 + w + 5000, fx = w < 2 ? 1.5 : -1.5, side = w % 2 ? 1 : -1, c = Math.cos(q.yaw), m = Math.sin(q.yaw), f = fx - .35 - r1(id, 1) * .3, r = side * (.95 + (r1(id, 2) - .5) * .45);
    const fine = r1(id, 3) > .42, px = q.x + f * c - r * m, pz = q.z + f * m + r * c, out = side * (1.4 + 5 * r1(id, 4) ** 2) * (fine ? 1.15 : .8), fw = q.v * (.2 + .4 * r1(id, 5)), vy = (1.4 + 5.2 * r1(id, 6) ** 1.6) * (fine ? 1.1 : .75), dr = fine ? 1.6 : 2.6, kk = (1 - Math.exp(-dr * ag)) / dr;
    const x = px + (fw * c - out * m) * pw * kk + wind.x * ag * ag * .3, z = pz + (fw * m + out * c) * pw * kk + wind.z * ag * ag * .3; let y = ground(px, pz) + .12 + vy * pw * kk - (fine ? 2.2 : .35) * ag * ag; const gy = ground(x, z); if (fine && y < gy) continue; y = Math.max(y, gy + .05);
    const u = ag / life; if (fine) put(x, y, z, .025 + .045 * r1(id, 7), .85 * (1 - u) * pw, 1, .7); else put(x, y, z, .5 + 3.1 * Math.sqrt(u) * (.6 + .7 * r1(id, 8)), .42 * (1 - u) ** 1.5 * Math.min(1, ag * 14) * pw, 0, .35 + .5 * r1(id, 9));
  }
  // ground drift, wrapped around the camera
  const D = STORM ? 760 : 120; for (let i = 0; i < D; i++) { const R = STORM ? 46 : 60, wx = r1(i, 11) * R * 2 + wind.x * 2.1 * t, wz = r1(i, 12) * R * 2 + wind.z * 2.1 * t, x = cam.position.x + ((wx - cam.position.x) % (2 * R) + 2 * R) % (2 * R) - R, z = cam.position.z + ((wz - cam.position.z) % (2 * R) + 2 * R) % (2 * R) - R, ed = Math.min(1, (R - Math.max(Math.abs(x - cam.position.x), Math.abs(z - cam.position.z))) / 8), dd = Math.hypot(x - cam.position.x, z - cam.position.z); put(x, ground(x, z) + .15 + .5 * r1(i, 13), z, 2.2 + 3.4 * r1(i, 14), (STORM ? .17 : .07) * ed * ss(2.5, 9, dd) * (.4 + r1(i, 15)), 0, .55); }
  // falling flakes
  const Fn = STORM ? 2600 : 260; for (let i = 0; i < Fn; i++) { const R = 11, vv = [wind.x * (1 + r1(i, 21) * .7), -1.3 - r1(i, 22), wind.z * (1 + r1(i, 23) * .7)], o = [cam.position.x, cam.position.y, cam.position.z], q = [0, 1, 2].map(k => { const a = r1(i, 24 + k) * 2 * R + vv[k] * t + Math.sin(t * 2 + i + k) * .1; return o[k] + ((a - o[k]) % (2 * R) + 2 * R) % (2 * R) - R; }); if (q[1] > ground(q[0], q[2])) put(q[0], q[1], q[2], .014 + .024 * r1(i, 28), STORM ? .8 : .5, 1, .75); }
  pg.setDrawRange(0, n); pg.attributes.position.needsUpdate = pg.attributes.a.needsUpdate = true; pu.S.value = HH / (2 * Math.tan(cam.fov * Math.PI / 360)); pu.sunV.value.copy(L.sun).transformDirection(cam.matrixWorldInverse);
}

/* ---- shots ---- u = 0..1 through the shot, s = vehicle state, w = car-space to world */
const loc = (x, y, z) => car.localToWorld(V(x, y, z)), gy = (x, z, h) => V(x, ground(x, z) + h, z);
const rel = (s, f, r, h) => { const c = Math.cos(s.yaw * .35), n = Math.sin(s.yaw * .35); return V(s.x + f * c - r * n, ground(s.x, s.z) + h, path(s.x) * .6 + f * n + r * c); };
const chase = (s, back, h, r) => V(s.x - back, ground(s.x - back, path(s.x - back)) + h, path(s.x - back * .8) + r);
export const SHOTS = {
  storm: [
    { d: 1.7, x: 2, v: 42, sh: 12, cam: (u, s) => { const x = 68, z = path(68) + 2.5; return [gy(x, z, .5), V(s.x + 1.2, ground(s.x, s.z) + 1.0, s.z), mix(15, 48, u ** 5)]; } },
    { d: 1.3, x: 60, v: 44, sh: 8, hand: 2, cam: (u, s) => [rel(s, mix(4.3, 3.2, u), 3.1, .5), loc(mix(1.0, .4, u), .72, .7), 60] },
    { d: 1.7, x: 20, v: 44, sh: 14, hand: 1.5, cam: (u, s) => { const k = ss(0, 1, u); return [chase(s, mix(13, 4.6, k), mix(6.5, 1.5, k), mix(-3, 3.6, k)), loc(mix(5, .1, k), .85, .2), mix(52, 70, k)]; } },
    { d: 1.4, x: 100, v: 43, sh: 14, cam: (u, s) => { const p = V(s.x - mix(4, 1, u), ground(s.x, s.z) + mix(17, 12, u), s.z + .6); return [p, V(s.x - mix(3.6, .8, u), 0, s.z), 46, V(1, 0, mix(-.35, .2, u))]; } },
    { d: 1.5, x: 40, v: 42, sh: 12, hand: 2, cam: (u, s) => [rel(s, mix(7.4, 4.7, u), mix(-1.5, 1.7, u), mix(.42, .8, u)), loc(.6, .85, 0), 58] },
    { d: 2.4, x: 70, v: 46, sh: 20, hand: 1, cam: (u, s) => { const k = ss(0, 1, u); return [V(s.x + mix(8, 15, k), ground(s.x + 10, 9) + mix(2.4, 9.5, k), path(s.x) + mix(6.5, 11, k)), V(s.x + mix(0, -4, k), ground(s.x, s.z) + mix(.9, -.2, k), s.z - mix(0, 1.5, k)), mix(44, 48, k)]; } }
  ],
  light: [
    { d: 1.7, x: 10, v: 44, sh: 22, cam: (u, s) => [V(56, ground(56, 40) + 1.5, 40), V(s.x + 1.5, ground(s.x, s.z) + 2.6, s.z), 19] },
    { d: 1.3, x: 70, v: 45, sh: 9, hand: 2.5, cam: (u, s) => [loc(-2.5, .62, mix(2.0, 1.75, u)), loc(6, .72, 1.25), 74] },
    { d: 2.0, x: 118, v: 40, air: 150, sh: 16, cam: (u, s) => { const x = 178, z = path(178) + 4.4; return [gy(x, z, .45), V(s.x + 1.0, Math.max(car.position.y + .75, 0), s.z), mix(26, 44, ss(.3, .85, u))]; } },
    { d: 1.4, x: 30, v: 42, sh: 12, hand: 1.5, drift: .2, cam: (u, s) => { const a = mix(1.05, .25, ss(0, 1, u)); return [rel(s, 6.4 * Math.cos(a), 6.4 * Math.sin(a), mix(.5, .95, u)), loc(mix(.4, 1.1, u), .85, 0), 56]; } },
    { d: 1.3, x: 80, v: 46, sh: 14, hand: 1.5, cam: (u, s) => { const k = ss(0, 1, u); return [chase(s, mix(5.2, 8.5, k), mix(1.0, 4.6, k), mix(3.4, .6, k)), loc(4, .9, 0), 62]; } },
    { d: 2.3, x: 60, v: 46, sh: 22, hand: 1, cam: (u, s) => { const k = ss(0, 1, u); return [V(s.x - mix(3.5, 15, k), ground(s.x - 8, 8) + mix(1.3, 7.5, k), path(s.x) + mix(5.2, 12.5, k)), V(s.x + mix(.3, 5, k), ground(s.x, s.z) + mix(1.1, 2.6, k), s.z - mix(0, 1, k)), mix(66, 52, k)]; } }
  ]
};
/* ---- HDR target, reprojection motion blur, bloom, grade ---- */
const fsq = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)), qs = new THREE.Scene(); quad.frustumCulled = false; qs.add(quad);
const HT = { type: THREE.HalfFloatType }, rt = new THREE.WebGLRenderTarget(W, HH, { ...HT, samples: 4, depthTexture: new THREE.DepthTexture(W, HH, THREE.UnsignedIntType) }), rm = new THREE.WebGLRenderTarget(W, HH, HT), r1a = new THREE.WebGLRenderTarget(W >> 2, HH >> 2, HT), r1b = new THREE.WebGLRenderTarget(W >> 2, HH >> 2, HT);
const vs = 'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}', sm = (u, f) => new THREE.ShaderMaterial({ uniforms: u, vertexShader: vs, fragmentShader: f, depthTest: false, depthWrite: false });
const mu = { c: { value: rt.texture }, z: { value: rt.depthTexture }, iVP: { value: new THREE.Matrix4() }, pVP: { value: new THREE.Matrix4() }, iC: { value: new THREE.Matrix4() }, pC: { value: new THREE.Matrix4() }, cC: { value: new THREE.Vector3() }, spin: { value: 0 }, lowY: { value: -.06 }, R: { value: new THREE.Vector2(W, HH) } };
const blurM = sm(mu, `varying vec2 v;uniform sampler2D c,z;uniform mat4 iVP,pVP,iC,pC;uniform vec3 cC;uniform float spin,lowY;uniform vec2 R;const int N=28;
 vec3 wpos(vec2 u,float d){vec4 p=iVP*vec4(vec3(u,d)*2.-1.,1.);return p.xyz/p.w;}
 bool isCar(vec3 l){return abs(l.x)<2.7&&abs(l.z)<1.36&&l.y>lowY&&l.y<2.75;}
 float ign(vec2 p){return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))));}
 bool carAt(vec2 u){return isCar((iC*vec4(wpos(u,texture2D(z,u).r),1.)).xyz);}
 bool nearCar(vec2 u){vec2 e=1.6/R;return carAt(u)||carAt(u+vec2(e.x,0.))||carAt(u-vec2(e.x,0.))||carAt(u+vec2(0.,e.y))||carAt(u-vec2(0.,e.y));}
 vec2 vel(vec4 wp){vec4 q=pVP*wp;if(q.w<.05)return vec2(0.);vec2 d=v-(q.xy/q.w*.5+.5);float m=length(d);return d*min(1.,.13/max(m,1e-5));}
 void main(){float d=texture2D(z,v).r;vec3 w=wpos(v,d);vec3 l=(iC*vec4(w,1.)).xyz;bool me=isCar(l);float j=ign(gl_FragCoord.xy);vec4 o=texture2D(c,v);
  if(me){vec3 lp=l;for(int i=0;i<2;i++){vec2 h=vec2(i==0?1.5:-1.5,.4);vec2 e=l.xy-h;if(length(e)<.6&&abs(l.z)>.68&&abs(l.z)<1.25){float s=sin(spin),k=cos(spin);lp.xy=h+vec2(k*e.x-s*e.y,s*e.x+k*e.y);}}
   vec2 g=vel(pC*vec4(lp,1.));vec3 a=vec3(0.);for(int i=0;i<N;i++)a+=texture2D(c,v+g*((float(i)+j)/float(N))).rgb;gl_FragColor=vec4(a/float(N),1.);return;}
  vec4 k0=pVP*(pC*vec4(0.,1.,0.,1.)),k1=inverse(iVP)*vec4(cC,1.);bool still=k0.w>.3&&k1.w>.3&&length((k1.xy/k1.w-k0.xy/k0.w)*.5*R)<3.;
  if(still)for(int i=0;i<4;i++){vec2 u=v+(i==0?vec2(1.,0.):i==1?vec2(-1.,0.):i==2?vec2(0.,1.):vec2(0.,-1.))/R;if(isCar((iC*vec4(wpos(u,texture2D(z,u).r),1.)).xyz)){gl_FragColor=o;return;}}
  vec2 g=vel(vec4(w,1.));vec3 a=vec3(0.);float n=0.;for(int i=0;i<N;i++){vec2 u=v-g*((float(i)+j)/float(N)-.5);if(u.x<0.||u.y<0.||u.x>1.||u.y>1.)continue;if(still?carAt(u):nearCar(u))continue;a+=min(texture2D(c,u).rgb,vec3(12.));n+=1.;}
  if(n<1.){for(int i=1;i<=8;i++){for(int k=0;k<4;k++){vec2 u=v+(k==0?vec2(1.,0.):k==1?vec2(-1.,0.):k==2?vec2(0.,1.):vec2(0.,-1.))*float(i)*2./R;if(!nearCar(u)){a+=texture2D(c,u).rgb;n+=1.;}}if(n>0.)break;}}
  vec3 bg=n>0.?a/n:o.rgb;
  // smear of a fast-moving body over what is behind it
  vec4 cp=pVP*(pC*vec4(0.,1.,0.,1.));vec4 cn=inverse(iVP)*vec4(cC,1.);if(cp.w>.3&&cn.w>.3){vec2 gc=cn.xy/cn.w*.5-cp.xy/cp.w*.5;gc*=min(1.,.13/max(length(gc),1e-5));if(length(gc*R)>2.){vec3 b=vec3(0.);float m=0.;for(int i=0;i<N;i++){vec2 u=v+gc*((float(i)+j)/float(N)-.0);float dd=texture2D(z,u).r;if(dd<d&&isCar((iC*vec4(wpos(u,dd),1.)).xyz)){b+=texture2D(c,u).rgb;m+=1.;}}if(m>0.)bg=mix(bg,b/m,m/float(N));}}
  gl_FragColor=vec4(bg,1.);}`);
const bu = { c: { value: null }, d: { value: new THREE.Vector2() }, th: { value: 0 } }, bloomM = sm(bu, 'varying vec2 v;uniform sampler2D c;uniform vec2 d;uniform float th;void main(){vec3 s=vec3(0.);float w=0.;for(int i=-12;i<=12;i++){float g=exp(-float(i*i)/60.);vec3 q=min(texture2D(c,v+d*float(i)).rgb,vec3(8.));if(th>0.)q=max(q-th,0.);s+=q*g;w+=g;}gl_FragColor=vec4(s/w,1.);}');
const fu = { c: { value: rm.texture }, b: { value: r1a.texture }, T: { value: 0 }, storm: { value: STORM ? 1 : 0 }, fade: { value: 1 }, white: { value: 0 } };
const finM = sm(fu, `varying vec2 v;uniform sampler2D c,b;uniform float T,storm,fade,white;float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
 void main(){vec2 q=v-.5;vec2 ab=q*dot(q,q)*.006;vec3 k=vec3(texture2D(c,v+ab).r,texture2D(c,v).g,texture2D(c,v-ab).b)+texture2D(b,v).rgb*.32;gl_FragColor=vec4(k,1.);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
 vec3 g=gl_FragColor.rgb;g=mix(g,g*g*(3.-2.*g),.62);float l=dot(g,vec3(.3,.59,.11));g=mix(vec3(l),g,storm>.5?1.12:1.32);g+=mix(vec3(-.012,.0,.02),vec3(.02,.004,-.018),l)*(storm>.5?.45:1.);g*=1.-(storm>.5?.13:.3)*pow(length(q*vec2(1.,.8))*1.35,3.);g+=(h(gl_FragCoord.xy*.5+floor(T*30.)*1.7)-.5)*.022;g=mix(g,vec3(.93,.95,.97),white);gl_FragColor=vec4(g*fade,1.);}`); finM.toneMapped = true;
const pass = (m, t) => { quad.material = m; renderer.setRenderTarget(t); renderer.render(qs, fsq); };

function setup(shot, i, lt) {
  const u = clamp(lt / shot.d), s = place(shot, lt), [p, q, f, u2] = shot.cam(u, s); cam.position.copy(p); cam.fov = f; cam.up.copy(u2 || up); cam.lookAt(q); const h = (shot.hand || .7) * .0035;
  cam.rotateX((ns(lt * 7, 3 + i) - .5 + .5 * (ns(lt * 17, 4 + i) - .5)) * h * 2); cam.rotateY((ns(lt * 6, 9 + i) - .5) * h * 2); cam.rotateZ((ns(lt * 4, 19 + i) - .5) * h * 2.5); cam.updateProjectionMatrix(); cam.updateMatrixWorld(true); cam.matrixWorldInverse.copy(cam.matrixWorld).invert(); return s;
}
const VP = () => new THREE.Matrix4().multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse);
export function frame(t) {
  let i = 0, a = 0; const S = SHOTS[REEL]; while (i < S.length - 1 && t >= a + S[i].d - 1e-6) a += S[i++].d; const shot = S[i], lt = t - a, SH = .72 / 30;
  setup(shot, i, lt - SH); mu.pVP.value.copy(VP()); mu.pC.value.copy(car.matrixWorld); const s = setup(shot, i, lt); mu.iVP.value.copy(VP()).invert(); mu.iC.value.copy(car.matrixWorld).invert(); mu.spin.value = Math.min(.75, s.v * SH / RAD); mu.cC.value.copy(car.localToWorld(V(0, 1, 0))); 
  const fw = V(1, 0, 0).transformDirection(car.matrixWorld); for (const g of glows) { const d = V(0, 0, 0).setFromMatrixPosition(g.matrixWorld), to = cam.position.clone().sub(d).normalize(), k = Math.max(0, to.dot(fw) * g.userData.dir); g.scale.setScalar(g.userData.s * (.5 + .8 * k)); g.material.opacity = k ** 1.5 * (STORM ? .7 : .4); }
  sun.target.position.copy(car.position); sun.position.copy(car.position).addScaledVector(L.sun, 90); const c = sun.shadow.camera, r = shot.sh; Object.assign(c, { left: -r, right: r, top: r, bottom: -r, near: 5, far: 190 }); c.updateProjectionMatrix();
  sky.position.copy(cam.position); skyM.uniforms.T.value = t; particles(shot, lt, s);
  renderer.setRenderTarget(rt); renderer.render(scene, cam); pass(blurM, rm);
  bu.c.value = rm.texture; bu.th.value = STORM ? 1.15 : 1.3; bu.d.value.set(1.6 / (W >> 2), 0); pass(bloomM, r1b); bu.c.value = r1b.texture; bu.th.value = 0; bu.d.value.set(0, 1.6 / (HH >> 2)); pass(bloomM, r1a);
  fu.T.value = t; fu.fade.value = ss(-.02, .12, t); fu.white.value = STORM ? ss(9.45, 9.97, t) : 0; if (!STORM) fu.fade.value *= 1 - ss(9.6, 9.98, t); pass(finM, null);
}
window.reel = { frame, SHOTS, renderer };
if (Q.has('play')) { const t0 = performance.now(); (function go() { frame((performance.now() - t0) / 1000 % 10); requestAnimationFrame(go); })(); }
