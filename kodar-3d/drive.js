// Kodar snow drive: real-time driving over a chunked snow basin.
import * as THREE from 'three';
import { buildCar } from './car.js';
import { buildBike } from './bike.js';
import { rng, cyl, box, strip, Part, H, V } from './kit.js';

const $ = i => document.getElementById(i), touch = matchMedia('(pointer: coarse)').matches, calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), ss = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); }, mix = (a, b, t) => a + (b - a) * t;
const VMAX = 600 / 3.6, TAU = Math.PI * 2;

/* ===== world height: one function for picture and physics ===== */
const hh = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); };
const ns = (x, y) => { const i = Math.floor(x), j = Math.floor(y); let f = x - i, g = y - j; f = f * f * (3 - 2 * f); g = g * g * (3 - 2 * g); return mix(mix(hh(i, j), hh(i + 1, j), f), mix(hh(i, j + 1), hh(i + 1, j + 1), f), g); };
const fbm = (x, y, o) => { let a = .5, s = 0; for (let i = 0; i < o; i++) { s += a * ns(x, y); x = x * 2.03 + 17.1; y = y * 2.03 + 3.7; a *= .5; } return s; };
const LAKE = [4500, 0, 1.3, 2600], lake = (x, z) => 1 - ss(LAKE[3], LAKE[3] + 400, Math.hypot((x - LAKE[0]) / LAKE[2], z - LAKE[1]));
const routeR = a => 5750 + 850 * Math.sin(3 * a), route = a => [Math.cos(a) * routeR(a), Math.sin(a) * routeR(a)];
function height(x, z) { // an open plain: long, low swells and faint ripples only
  const y = (fbm(x / 260 + 9, z / 260 + 4, 2) - .37) * 3 + (ns(x / 90 + 40, z / 90) - .5) * .28, l = lake(x, z); return l > 0 ? mix(y, -1, l) : y;
}
const CELL = 4, memo = new Map(), lat = (i, j) => { const k = i * 100003 + j; let h = memo.get(k); if (h === undefined) { if (memo.size > 60000) memo.clear(); memo.set(k, h = height(i * CELL, j * CELL)); } return h; };
function ground(x, z) { // same triangles as the mesh, so tyres sit exactly on the snow
  const i = Math.floor(x / CELL), j = Math.floor(z / CELL), u = x / CELL - i, v = z / CELL - j, b = lat(i + 1, j), c = lat(i, j + 1);
  if (u + v < 1) { const a = lat(i, j); return a + (b - a) * u + (c - a) * v; } const d = lat(i + 1, j + 1); return d + (c - d) * (1 - u) + (b - d) * (1 - v);
}

/* ===== renderer, light, two weathers ===== */
let renderer; try { renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' }); } catch { $('how').textContent = 'This browser has 3D graphics (WebGL) turned off, so the game can’t run.'; throw Error('no webgl'); }
document.body.prepend(renderer.domElement); const cv = renderer.domElement; cv.setAttribute('aria-label', 'Driving view'); renderer.toneMapping = THREE.AgXToneMapping; renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(62, 1, .09, 14000);
const SNOW = {
  light: { sun: V(.78, .19, -.5).normalize(), sunC: '#ffc08a', sunI: 4.6, top: '#24476f', mid: '#6d8fae', hor: '#e8bd98', fog: '#a3b0bf', den: .00016, env: 1.05, exp: 1.2, gnd: '#8fa3ba', lit: '#ffd9b4', sh: '#8ea6c4', st: 0 },
  storm: { sun: V(-.62, .3, .55).normalize(), sunC: '#f4f1ea', sunI: 2.4, top: '#6f8499', mid: '#a9bac9', hor: '#dfe7ee', fog: '#d3dde6', den: .0052, env: .85, exp: 1.25, gnd: '#c5ced6', lit: '#e3e9ef', sh: '#c4ced8', st: 1 }
};
const DESERT = {
  light: { sun: V(.76, .27, -.52).normalize(), sunC: '#ffc88c', sunI: 5, top: '#2b6097', mid: '#83abc6', hor: '#efd3a8', fog: '#d3b994', den: .00015, env: .95, exp: 1.08, gnd: '#b98d5c', lit: '#f0c793', sh: '#a97f54', st: 0 },
  storm: { sun: V(-.62, .34, .55).normalize(), sunC: '#ffe0b0', sunI: 2.1, top: '#8d6a44', mid: '#b98f5f', hor: '#d9b483', fog: '#c89f6d', den: .0056, env: .85, exp: 1.15, gnd: '#b98d5c', lit: '#dcb27c', sh: '#b48a59', st: 1 }
};
const PLACES = { snow: { M: SNOW, dust: [.86, .9, .95], flake: '#f2f5f8', fl: [.1, .7], ink: ['#5f7899', '#8d9cab'], storm: 'Whiteout', other: 'Desert', how: 'An open snow plain, a marked trail and a huge lake of clear ice.' }, desert: { M: DESERT, dust: [.62, .43, .25], flake: '#e2bd8a', fl: [.03, .5], ink: ['#7d5a3a', '#94704a'], storm: 'Sandstorm', other: 'Snow', how: 'An open sand plain, a marked trail and a huge dry lakebed, cracked and hard.' } };
let place = 'snow', MOOD = SNOW; const PU = { des: { value: 0 }, dustC: { value: new THREE.Vector3(.86, .9, .95) } };
const GL = `uniform float des;uniform vec3 dustC;
float h2(vec2 p){p=fract(p*vec2(.1031,.1130));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x*97.3);}
 float n2(vec2 p){vec2 i=floor(p),f=fract(p);i=mod(i,1024.);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}
 float f2(vec2 p){float a=.5,s=0.;for(int i=0;i<4;i++){s+=a*n2(p);p=p*2.03+7.7;a*=.5;}return s;}`;
const skyU = { top: { value: new THREE.Color() }, mid: { value: new THREE.Color() }, hor: { value: new THREE.Color() }, sun: { value: V(0, 1, 0) }, sunC: { value: new THREE.Color() }, st: { value: 0 }, gnd: { value: new THREE.Color() }, T: { value: 0 }, ...PU };
const skyM = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: skyU, vertexShader: 'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader: `varying vec3 d;uniform vec3 top,mid,hor,sun,sunC,gnd;uniform float st,T;${GL}
  void main(){vec3 v=normalize(d);float y=max(v.y,0.);vec3 c=mix(hor,mid,smoothstep(0.,.2,y));c=mix(c,top,smoothstep(.12,.7,y));float s=max(dot(v,sun),0.);
  if(st<.5){vec2 p=v.xz/(v.y+.1);p.x*=.45;float q=f2(p*1.3+T*.01+20.);float cl=smoothstep(.42,.72,q)*smoothstep(.0,.1,v.y);float lit=smoothstep(.2,1.,s*.7+.3-(q-.5)*1.2);vec3 cc=mix(vec3(.2,.27,.37),sunC*1.15,lit*lit);c=mix(c,cc,cl*.85);c+=sunC*(pow(s,6.)*.28+pow(s,70.)*.8+pow(s,900.)*3.*(1.-cl*.5)+smoothstep(.99988,.99993,s)*30.);}
  else c*=.96+.08*f2(v.xz*3./(v.y+.4)+T*.05+20.);
  if(v.y<0.)c=mix(hor,gnd,smoothstep(0.,-.08,v.y));gl_FragColor=vec4(c,1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  }` });
const sky = new THREE.Mesh(new THREE.SphereGeometry(12000, 40, 20), skyM); sky.frustumCulled = false; scene.add(sky);
const es = new THREE.Scene(); es.add(new THREE.Mesh(new THREE.SphereGeometry(50, 40, 20), skyM)); const pm = new THREE.PMREMGenerator(renderer), envs = {};
const sun = new THREE.DirectionalLight('#fff', 3); sun.castShadow = true; sun.shadow.mapSize.set(touch ? 1024 : 2048, touch ? 1024 : 2048); sun.shadow.bias = -.0006; sun.shadow.normalBias = .03; Object.assign(sun.shadow.camera, { left: -13, right: 13, top: 13, bottom: -13, near: 5, far: 150 }); scene.add(sun, sun.target);

/* ===== snow terrain ===== */
const tu = { eye: { value: new THREE.Vector2() }, ...PU };
function snowMat(far) {
  const m = new THREE.MeshStandardMaterial({ color: '#fff', roughness: .85 }); m.customProgramCacheKey = () => 'snow' + far;
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, tu); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 wp,wn;uniform vec2 eye;').replace('#include <begin_vertex>', `#include <begin_vertex>\nwp=(modelMatrix*vec4(position,1.)).xyz;wn=normal;${far ? 'transformed.y-=16.*(1.-smoothstep(390.,500.,length(wp.xz-eye)));' : ''}`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 wp,wn;${GL}
     float lk(vec2 p){return 1.-smoothstep(2600.,3000.,length(vec2((p.x-4500.)/1.3,p.y)));}
     float mh(vec2 p,float d){vec2 q=vec2(p.x*.55+p.y*.22,p.y*1.5-p.x*.3)+4000.;return f2(q*.8)*.17+n2(q*vec2(1.6,5.))*.035*(1.-smoothstep(30.,110.,d))+n2(p*13.+4000.)*.008*(1.-smoothstep(5.,25.,d));}`)
     .replace('#include <color_fragment>', `#include <color_fragment>
      float dist=length(vViewPosition);float ice=smoothstep(.93,.995,lk(wp.xz)+(f2(wp.xz*.06+900.)-.5)*.13);ice*=1.-.75*smoothstep(.5,.62,f2(wp.xz*vec2(.05,.16)+700.));
      float far=0.;float sl=1.-normalize(wn).y;float st1=f2(wp.xz*vec2(.012,.05)+wp.y*.03+300.),st2=f2(wp.xz*.09+wp.y*.1+300.);float rock=far*smoothstep(.07,.2,sl*1.1+(st1-.47)*.42+(st2-.47)*.2);
      vec3 sn=dustC*(.92+.13*n2(wp.xz*.3+500.));if(des>.5){float w=f2(wp.xz*.011+wp.x*.004+300.);sn=mix(sn*vec3(1.1,1.07,1.02),sn*vec3(.8,.72,.66),smoothstep(.36,.62,w))*(.86+.26*f2(wp.xz*.9+700.));}vec3 rk=mix(vec3(.055,.07,.09),vec3(.12,.125,.14),st2);
      float ck=0.;if(ice>.01){vec2 cp=wp.xz*.16+900.;float a=abs(f2(cp)-.47),b=abs(f2(cp*2.7+40.)-.47);ck=(1.-smoothstep(.0,.012,a))*.8+(1.-smoothstep(.0,.012,b))*.35;}
      vec3 ic=mix(vec3(.05,.13,.19),vec3(.13,.27,.34),f2(wp.xz*.03+800.))+ck*.4;
      if(des>.5){vec2 q=wp.xz*.42+600.,qi=floor(q);float d1=9.,d2=9.;for(int i=-1;i<2;i++)for(int k=-1;k<2;k++){vec2 o=qi+vec2(i,k);float t=length(o+vec2(h2(mod(o,1024.)),h2(mod(o+17.,1024.)))-q);if(t<d1){d2=d1;d1=t;}else d2=min(d2,t);}ck=(1.-smoothstep(.02,.09,d2-d1))*(1.-smoothstep(25.,90.,dist));ic=vec3(.74,.62,.47)*(.88+.22*f2(wp.xz*.05+800.))*(1.-.5*ck);}
      diffuseColor.rgb=mix(mix(sn,rk,clamp(rock,0.,1.)),ic,ice);`)
     .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
      if(dist<420.){float e=.03+dist*.0016;float a=mh(wp.xz,dist),b=mh(wp.xz+vec2(e,0.),dist),c=mh(wp.xz+vec2(0.,e),dist);vec3 g=vec3(-(b-a)/e,0.,-(c-a)/e)*(1.-smoothstep(60.,420.,dist)*.9)*(1.-ice*.93);normal=normalize(normal+(viewMatrix*vec4(g,0.)).xyz);}`)
     .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor=mix(.88,des>.5?.9:.1+.5*ck,ice);');
  }; return m;
}
const nearM = snowMat(false), CN = 32, CS = CN * CELL, RAD_C = 4, chunks = new Map(), spare = [], todo = []; let gridIdx;
{ const a = []; for (let j = 0; j < CN; j++) for (let i = 0; i < CN; i++) { const p = j * (CN + 1) + i; a.push(p, p + CN + 1, p + 1, p + 1, p + CN + 1, p + CN + 2); } gridIdx = new THREE.BufferAttribute(new Uint16Array(a), 1); }
function makeChunk(ci, cj) {
  let m = spare.pop(); const n = CN + 1; if (!m) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * n * 3), 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(n * n * 3), 3)); g.setIndex(gridIdx); m = new THREE.Mesh(g, nearM); m.receiveShadow = true; }
  const P = m.geometry.attributes.position, N = m.geometry.attributes.normal, bi = ci * CN, bj = cj * CN, hs = new Float32Array((n + 2) * (n + 2)); for (let j = -1; j <= n; j++) for (let i = -1; i <= n; i++) hs[(j + 1) * (n + 2) + i + 1] = lat(bi + i, bj + j);
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const k = (j + 1) * (n + 2) + i + 1, q = j * n + i, nx = hs[k - 1] - hs[k + 1], nz = hs[k - n - 2] - hs[k + n + 2], l = Math.hypot(nx, nz, 2 * CELL); P.setXYZ(q, i * CELL, hs[k], j * CELL); N.setXYZ(q, nx / l, 2 * CELL / l, nz / l); }
  P.needsUpdate = N.needsUpdate = true; m.position.set(bi * CELL, 0, bj * CELL); m.geometry.computeBoundingSphere(); scene.add(m); chunks.set(ci + ',' + cj, m);
}
let lastC = '';
function stream(x, z, all) {
  const ci = Math.floor(x / CS), cj = Math.floor(z / CS), key = ci + ',' + cj;
  if (key !== lastC) { lastC = key; for (const [k, m] of chunks) { const [a, b] = k.split(',').map(Number); if (Math.max(Math.abs(a - ci), Math.abs(b - cj)) > RAD_C) { scene.remove(m); chunks.delete(k); spare.push(m); } } todo.length = 0; for (let a = -RAD_C; a <= RAD_C; a++) for (let b = -RAD_C; b <= RAD_C; b++) if (!chunks.has((ci + a) + ',' + (cj + b))) todo.push([ci + a, cj + b, a * a + b * b]); todo.sort((p, q) => q[2] - p[2]); }
  for (let n = all ? 999 : 2; n-- && todo.length;) { const [a, b] = todo.pop(); makeChunk(a, b); }
}
// distant ground: one coarse grid that follows the car, rebuilt a few rows per frame
const FAR = 181, FR = 11000, fpos = new Float32Array(FAR * FAR * 3), farG = new THREE.BufferGeometry(), fax = Array.from({ length: FAR }, (_, i) => { const t = i / (FAR - 1) * 2 - 1; return Math.sign(t) * FR * Math.abs(t) ** 1.8; }); let fx0 = 1e9, fz0 = 1e9, frow = FAR;
farG.setAttribute('position', new THREE.BufferAttribute(new Float32Array(FAR * FAR * 3), 3)); { const ix = []; for (let j = 0; j < FAR - 1; j++) for (let i = 0; i < FAR - 1; i++) { const a = j * FAR + i; ix.push(a, a + FAR, a + 1, a + 1, a + FAR, a + FAR + 1); } farG.setIndex(ix); const m = new THREE.Mesh(farG, snowMat(true)); m.frustumCulled = false; scene.add(m); }
function farGround(x, z, all) {
  if (frow >= FAR) { if (!all && Math.hypot(x - fx0, z - fz0) < 250) return; fx0 = x; fz0 = z; frow = 0; }
  for (let n = all ? FAR : 14; n-- && frow < FAR; frow++) for (let i = 0; i < FAR; i++) { const X = fx0 + fax[i], Z = fz0 + fax[frow]; fpos.set([X, height(X, Z), Z], (frow * FAR + i) * 3); }
  if (frow >= FAR) { farG.attributes.position.array.set(fpos); farG.attributes.position.needsUpdate = true; farG.computeVertexNormals(); }
}

/* ===== small stones and trail poles ===== */
const RC = 17, rockAt = (i, j) => { const h = hh(i * 1.37 + 3.1, j * 2.11 + 7.7); if (h > .4) return null; const x = (i + .15 + .7 * hh(i + .3, j * 1.7)) * RC, z = (j + .15 + .7 * hh(i * 1.9, j + .6)) * RC, r = Math.hypot(x, z); if (Math.abs(r - routeR(Math.atan2(z, x))) < 20 || lake(x, z) > .02 || ns(x / 90 + 50, z / 90 + 50) < .4) return null; const q = hh(i * 3.3 + 1, j * 5.1), s = .1 + .24 * q ** 3; return { x, z, s, a: q * 40, g: (h * 977 | 0) % 3 }; };
const rockM = new THREE.MeshStandardMaterial({ color: '#34373b', roughness: .95, flatShading: true });
rockM.onBeforeCompile = s => { Object.assign(s.uniforms, PU); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 wq,wr;').replace('#include <begin_vertex>', '#include <begin_vertex>\nwq=position*2.+instanceMatrix[3].xyz*.37;wr=normalize(mat3(instanceMatrix)*normal);'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 wq,wr;' + GL).replace('#include <color_fragment>', '#include <color_fragment>\nfloat sn=smoothstep(.42,.66,normalize(wr).y+(f2(wq.xz*2.+wq.y+3000.)-.47)*.9);diffuseColor.rgb=mix(diffuseColor.rgb*(.6+.9*f2(wq.xy*4.+wq.z*3.+3000.))*(des>.5?vec3(2.6,1.7,1.05):vec3(1.)),dustC,sn*(1.-.6*des));'); };
const RN = 700, rocks = [0, 1, 2].map(g => { const G = new THREE.IcosahedronGeometry(1, 2), p = G.attributes.position, v = V(0, 0, 0); for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).multiplyScalar(.74 + .5 * fbm(p.getX(i) * 1.3 + g * 9 + p.getZ(i), p.getY(i) * 1.4 + p.getZ(i) * .8 + 4, 3)); for (const [a, b, c, d] of [[.93, .28, .19, .68], [-.57, .48, .67, .64], [.1, .37, -.92, .66]]) { const q = v.x * a + v.y * b + v.z * c - d; if (q > 0) v.addScaledVector(V(a, b, c), -q); } p.setXYZ(i, v.x, v.y * .75, v.z); } G.computeVertexNormals(); const m = new THREE.InstancedMesh(G, rockM, RN); m.frustumCulled = false; m.castShadow = m.receiveShadow = true; scene.add(m); return m; });
const O = new THREE.Object3D(); let rx = 1e9, rz = 1e9;
function placeRocks(x, z) { if (Math.hypot(x - rx, z - rz) < 80) return; rx = x; rz = z; const n = [0, 0, 0], c = 27, i0 = Math.floor(x / RC), j0 = Math.floor(z / RC); for (let r = 0; r <= c; r++) for (let i = -r; i <= r; i++) for (let j = -r; j <= r; j += Math.abs(i) === r ? 1 : 2 * r || 1) { const k = rockAt(i0 + i, j0 + j); if (!k || n[k.g] >= RN) continue; O.position.set(k.x, ground(k.x, k.z) - k.s * .15, k.z); O.rotation.set(.2 * Math.sin(k.a), k.a, .2 * Math.cos(k.a)); O.scale.set(k.s * 1.3, k.s, k.s * 1.1); O.updateMatrix(); rocks[k.g].setMatrixAt(n[k.g]++, O.matrix); } rocks.forEach((m, g) => { m.count = n[g]; m.instanceMatrix.needsUpdate = true; }); }
{ const pg = cyl(.045, 2.6, 8), tip = cyl(.055, .4, 8), pts = []; pg.translate(0, 1.1, 0); tip.translate(0, 2.2, 0); let a = 0; while (a < TAU) { const [x, z] = route(a), [x2, z2] = route(a + .002), l = Math.hypot(x2 - x, z2 - z), nx = -(z2 - z) / l, nz = (x2 - x) / l; for (const s of [-14, 14]) pts.push([x + nx * s, z + nz * s]); a += 60 / routeR(a); }
  for (const [g, m] of [[pg, new THREE.MeshStandardMaterial({ color: '#c8461c', roughness: .6 })], [tip, new THREE.MeshStandardMaterial({ color: '#fff', emissive: '#ffb35c', emissiveIntensity: 2.2 })]]) { const I = new THREE.InstancedMesh(g, m, pts.length); pts.forEach(([x, z], i) => { O.position.set(x, ground(x, z), z); O.rotation.set(0, 0, .05 * Math.sin(i * 7)); O.scale.setScalar(1); O.updateMatrix(); I.setMatrixAt(i, O.matrix); }); I.frustumCulled = false; scene.add(I); } }

/* ===== vehicle in winter trim ===== */
try { await Promise.race([Promise.all(['800 60px Saira', '700 60px Saira', '600 34px Saira'].map(f => document.fonts.load(f))), new Promise(r => setTimeout(r, 2500))]); } catch { }
const K = buildCar(), car = K.car, M = K.M, LIFT = .14, RAD = .54, SINK = .07; scene.add(car);
M.paint.color.set('#22272b'); M.paint.roughness = .36; M.paint.metalness = .6; M.head.emissiveIntensity = 6; M.drl.emissiveIntensity = 3; M.ambient.emissiveIntensity = 1.6;
const amber = M.head.clone(); amber.name = 'amber_led'; amber.color.set('#ffc070'); amber.emissive.set('#ffab45'); K.T.roof.traverse(o => { if (o.material === M.head) o.material = amber; });
for (const flip of [false, true]) { const P = new Part('wide_flare_' + flip, car, [0, 0, 0], flip), A = [[.93, .52], [1.05, .9], [1.25, 1.06], [1.75, 1.06], [1.95, .9], [2.07, .52]], B = [[.9, .52], [.985, .97], [1.2, 1.16], [1.8, 1.16], [2.03, .97], [2.15, .52]];
  for (const s of [1, -1]) { const f = ([x, y], z) => [s * x, y, z], S = (p, zp, q, zq) => P.add(s > 0 ? strip(q.map(c => f(c, zq)), p.map(c => f(c, zp))) : strip(p.map(c => f(c, zp)), q.map(c => f(c, zq))), M.black); S(A, 1.245, B, 1.2); S(B, 1.2, B.map(([x, y]) => [x, y + .035]), .92); S(A, .9, A, 1.245); for (const [x, y] of [[1.0, .8], [1.12, 1.03], [1.35, 1.11], [1.65, 1.11], [1.88, 1.03], [2.0, .8]]) P.add(cyl(.012, .014, 6), M.steel, [s * x, y, 1.222], [H, 0, 0]); }
  P.add(box(.02, .34, .3), M.rubber, [-2.12, .5, 1.05], [0, 0, -.12]).build(); }
for (const w of K.wheels) { w.sp.scale.set(RAD / .462, RAD / .462, 1.38); w.z = Math.sign(w.st.position.z) * .955; w.st.position.z = w.z; }
for (const m of [M.paint, M.black, M.gloss, M.green, M.orange, M.dark]) m.onBeforeCompile = s => { Object.assign(s.uniforms, PU); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 lp,ln;').replace('#include <begin_vertex>', '#include <begin_vertex>\nlp=position;ln=normal;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 lp,ln;float dst;' + GL).replace('#include <color_fragment>', '#include <color_fragment>\n{vec2 lq=(abs(normalize(ln).y)>.6?lp.xz:vec2(lp.x+lp.z*.9,lp.y+lp.z*.35))+40.;float n=f2(lq*4.5),q=f2(lq*17.);float up=smoothstep(.5,.95,normalize(ln).y);dst=clamp(up*smoothstep(.48,.7,n*.75+q*.3)*.95+smoothstep(.55,.71,q*.6+n*.45)*.6*(1.-smoothstep(-.3,.75,lp.y)),0.,1.);dst*=1.-.25*des;diffuseColor.rgb=mix(diffuseColor.rgb,dustC,dst);}').replace('#include <metalnessmap_fragment>', '#include <metalnessmap_fragment>\nmetalnessFactor*=1.-dst;roughnessFactor=mix(roughnessFactor,.92,dst);'); };
const inner = ['interior', 'engine', 'steering_column', 'screen', 'bonnet_strut', 'tailgate_strut'], innards = car.children.filter(o => inner.includes(o.name));
function cockpit(v) { innards.forEach(o => o.visible = v && o.name !== 'engine'); for (const g of [M.glass, M.tint]) { g.transparent = v; g.opacity = v ? .1 : 1; g.depthWrite = !v; g.color.set('#090d10'); g.needsUpdate = true; } }
const beam = new THREE.SpotLight('#eaf1ff', 120, 70, .5, .7, 1.2); beam.position.set(2.35, .98, 0); beam.target.position.set(14, -.4, 0); car.add(beam, beam.target); const cabin = new THREE.PointLight('#ffd2a0', 0, 2.6, 1.6); cabin.position.set(-.1, 1.76, 0); car.add(cabin);
const Q = buildBike(M), bike = Q.bike; bike.visible = false; scene.add(bike);
let veh = 'suv', body = car; // body is whichever vehicle is being driven
const soft = (() => { const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d'), g = x.createRadialGradient(64, 64, 0, 64, 64, 64); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(.18, 'rgba(255,255,255,.42)'); g.addColorStop(.5, 'rgba(255,255,255,.09)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c); })();
const clus = K.screens.cluster, cen = K.screens.centre; { const c = cen.x, w = cen.c.width, h = cen.c.height; c.fillStyle = '#1d2a33'; c.fillRect(0, 0, w, h); }

/* ===== tyre tracks ===== */
const TN = 700, tp = new Float32Array(TN * 4 * 3), ta = new Float32Array(TN * 4), tv = new Float32Array(TN * 4 * 2), tg = new THREE.BufferGeometry(); tg.setAttribute('position', new THREE.BufferAttribute(tp, 3)); tg.setAttribute('al', new THREE.BufferAttribute(ta, 1)); tg.setAttribute('uv', new THREE.BufferAttribute(tv, 2)); { const ix = []; for (let i = 0; i < TN; i++) { const n = (i + 1) % TN; for (const o of [0, 2]) ix.push(i * 4 + o, i * 4 + o + 1, n * 4 + o, n * 4 + o, i * 4 + o + 1, n * 4 + o + 1); } tg.setIndex(ix); }
const rutU = THREE.UniformsUtils.merge([THREE.UniformsLib.fog, { ink: { value: new THREE.Color('#6d84a0') } }]), rut = new THREE.Mesh(tg, new THREE.ShaderMaterial({ fog: true, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -6, side: THREE.DoubleSide, uniforms: rutU, vertexShader: '#include <fog_pars_vertex>\nattribute float al;varying float a;varying vec2 v;void main(){a=al;v=uv;vec4 mvPosition=modelViewMatrix*vec4(position,1.);gl_Position=projectionMatrix*mvPosition;\n#include <fog_vertex>\n}', fragmentShader: '#include <fog_pars_fragment>\nuniform vec3 ink;varying float a;varying vec2 v;void main(){float e=smoothstep(0.,.14,v.x)*smoothstep(1.,.86,v.x);float t=step(.5,fract(v.y*5.+abs(fract(v.x*3.)-.5)*1.2));gl_FragColor=vec4(ink*(1.-.3*t),a*e*.62);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n#include <fog_fragment>\n}' })); rut.frustumCulled = false; scene.add(rut);
let ti = 0, tl = 0, tx = 0, tz = 0, tOn = false;
function track(on) { const d = Math.hypot(S.x - tx, S.z - tz); if (d < 1.1 && on === tOn) return; tl += d; tx = S.x; tz = S.z; tOn = on; const c = Math.cos(S.yaw), s = Math.sin(S.yaw); for (let k = 0; k < 4; k++) { const bk = veh === 'bike', r = (bk ? [-.075, .075, .9, .91] : [-1.18, -.73, .73, 1.18])[k], b = bk ? .74 : 1.5, x = S.x - b * c - r * s, z = S.z - b * s + r * c, q = ti * 4 + k; tp.set([x, ground(x, z) + .025, z], q * 3); ta[q] = on && !(bk && k > 1) ? 1 - .75 * lake(x, z) : 0; tv.set([k % 2, tl], q * 2); } const n = (ti + 1) % TN; for (let k = 0; k < 4; k++) { ta[n * 4 + k] = 0; for (let q = 0; q < 3; q++) tp[(n * 4 + k) * 3 + q] = tp[(ti * 4 + k) * 3 + q]; } ti = n; for (const k of ['position', 'al', 'uv']) tg.attributes[k].needsUpdate = true; }

/* ===== powder and falling snow ===== */
const PN = touch ? 1100 : 2400, pp = new Float32Array(PN * 3), pa = new Float32Array(PN * 4), pv = new Float32Array(PN * 6), pg = new THREE.BufferGeometry(); pg.setAttribute('position', new THREE.BufferAttribute(pp, 3)); pg.setAttribute('a', new THREE.BufferAttribute(pa, 4)); pv.fill(9);
const pu = { map: { value: soft }, S: { value: 1 }, fogC: { value: new THREE.Color() }, den: { value: 0 }, lit: { value: new THREE.Color() }, sh: { value: new THREE.Color() }, sunV: { value: V(0, 0, 0) } };
const pts = new THREE.Points(pg, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: pu, vertexShader: 'attribute vec4 a;varying vec4 b;varying float d;varying vec3 vp;uniform float S;void main(){b=a;vec4 p=modelViewMatrix*vec4(position,1.);vp=normalize(p.xyz);d=-p.z;p.xyz*=max(.5,1.-a.x*.45/max(d,.1));gl_Position=projectionMatrix*p;gl_PointSize=min(S*a.x/max(.25,d),500.);}',
  fragmentShader: `uniform sampler2D map;uniform vec3 fogC,lit,sh,sunV;uniform float den;varying vec4 b;varying float d;varying vec3 vp;void main(){vec2 u=gl_PointCoord-.5;float al=b.z>.5?smoothstep(1.,.35,length(u)*2.):texture2D(map,gl_PointCoord).a*1.6;al*=b.y*smoothstep(.6,2.4,d);if(al<.004)discard;float back=pow(max(dot(vp,sunV),0.),3.);vec3 c=mix(sh,lit,clamp(b.w+back*.9-u.y*.5,0.,1.))*(1.+back*.9);c=mix(fogC,c,exp(-den*den*d*d));gl_FragColor=vec4(c,clamp(al,0.,1.));
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  }` })); pts.frustumCulled = false; pts.renderOrder = 5; scene.add(pts);
let pi = 0, acc = 0; const rnd = Math.random;
function puff(x, y, z, vx, vy, vz, size, al, life, fine) { const i = pi = (pi + 1) % PN; pp.set([x, y, z], i * 3); pa.set([size, al, fine ? 1 : 0, .35 + rnd() * .5], i * 4); pv.set([vx, vy, vz, life, al, 0], i * 6); }
function spray(dt, air, load) {
  acc += dt * (air ? 0 : (touch ? 260 : 620) * (veh === 'bike' ? .5 : 1) * clamp(Math.abs(S.v) / 22) * load); const c = Math.cos(S.yaw), s = Math.sin(S.yaw), iceK = 1 - .8 * lake(S.x, S.z);
  while (acc > 1) { acc--; const w = rnd() * 4 | 0, bk = veh === 'bike', f = bk ? -.95 - rnd() * .4 : (w < 2 ? 1.5 : -1.5) - .35 - rnd() * .4, sd = w % 2 ? 1 : -1, r = bk ? sd * rnd() * .09 : sd * (.75 + rnd() * .45), b = rnd() * dt, x = S.x + f * c - r * s - S.vx * b, z = S.z + f * s + r * c - S.vz * b, fine = rnd() < .5, o = sd * (bk ? .3 + 2.4 * rnd() ** 2 : 1.2 + 5 * rnd() ** 2) + S.lat * .5, k = .2 + .35 * rnd(), pw = clamp(Math.abs(S.v) / 16, .3, 1.3); puff(x, ground(x, z) + .12, z, S.vx * k - o * s * pw, (1.2 + 4.6 * rnd() ** 1.6) * pw, S.vz * k + o * c * pw, fine ? .03 + .05 * rnd() : .5 + .4 * rnd(), (fine ? .8 : .36) * iceK, fine ? .9 : 1.3, fine); }
  for (let i = 0; i < PN; i++) { const q = i * 6; if (pv[q + 5] >= pv[q + 3]) { pa[i * 4 + 1] = 0; continue; } const ag = pv[q + 5] += dt, u = clamp(ag / pv[q + 3]), fine = pa[i * 4 + 2] > .5, dr = Math.exp(-(fine ? 1.6 : 2.6) * dt); pv[q] *= dr; pv[q + 1] = pv[q + 1] * dr - (fine ? 5 : .9) * dt; pv[q + 2] *= dr; pp[i * 3] += pv[q] * dt; pp[i * 3 + 1] += pv[q + 1] * dt; pp[i * 3 + 2] += pv[q + 2] * dt; if (!fine) pa[i * 4] += dt * 2.6 * (1 - u * .6); pa[i * 4 + 1] = pv[q + 4] * (1 - u) ** 1.4; }
  pg.attributes.position.needsUpdate = pg.attributes.a.needsUpdate = true;
}
const FN = touch ? 900 : 2200, fp = new Float32Array(FN * 6), fe = new Float32Array(FN * 2), fg = new THREE.BufferGeometry(); for (let i = 0; i < FN; i++) { const p = [rnd() * 30, rnd() * 18, rnd() * 30]; fp.set([...p, ...p], i * 6); fe[i * 2 + 1] = 1; } fg.setAttribute('position', new THREE.BufferAttribute(fp, 3)); fg.setAttribute('e', new THREE.BufferAttribute(fe, 1));
const fu2 = { c: { value: V(0, 0, 0) }, off: { value: V(0, 0, 0) }, str: { value: V(0, 0, 0) }, al: { value: .5 }, col: { value: new THREE.Color('#f2f5f8') } }, flakes = new THREE.LineSegments(fg, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: fu2, vertexShader: 'attribute float e;uniform vec3 c,off,str;varying float a;void main(){vec3 B=vec3(30.,18.,30.);vec3 p=mod(position+off-c,B)-B*.5;a=smoothstep(14.,8.,length(p))*smoothstep(1.2,3.,length(p))*(1.-e*.7);gl_Position=projectionMatrix*viewMatrix*vec4(p+c+str*e,1.);}', fragmentShader: 'uniform float al;uniform vec3 col;varying float a;void main(){gl_FragColor=vec4(col,a*al);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}' })); flakes.frustumCulled = false; flakes.renderOrder = 6; scene.add(flakes);

/* ===== motion blur by reprojection, bloom, grade ===== */
const fsq = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)), qs = new THREE.Scene(); quad.frustumCulled = false; qs.add(quad);
const HT = { type: THREE.HalfFloatType }, rt = new THREE.WebGLRenderTarget(4, 4, { ...HT, samples: 4, depthTexture: new THREE.DepthTexture(4, 4, THREE.UnsignedIntType) }), rm = new THREE.WebGLRenderTarget(4, 4, HT), r1a = new THREE.WebGLRenderTarget(4, 4, HT), r1b = new THREE.WebGLRenderTarget(4, 4, HT);
const vs = 'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}', sm = (u, f) => new THREE.ShaderMaterial({ uniforms: u, vertexShader: vs, fragmentShader: f, depthTest: false, depthWrite: false });
const mu = { c: { value: rt.texture }, z: { value: rt.depthTexture }, iVP: { value: new THREE.Matrix4() }, pVP: { value: new THREE.Matrix4() }, iC: { value: new THREE.Matrix4() }, pC: { value: new THREE.Matrix4() }, cC: { value: new THREE.Vector3() }, spin: { value: 0 }, lowY: { value: -.06 }, amt: { value: 1 }, inC: { value: 0 }, bx: { value: V(2.7, 2.75, 1.36) }, upL: { value: V(0, 1, 0) }, wh: { value: new THREE.Vector4(1.5, .4, .6, 0) }, wz: { value: new THREE.Vector2(.68, 1.25) }, ey: { value: new THREE.Vector4(-.24, 1.6, -.38, 2.6) }, R: { value: new THREE.Vector2(4, 4) } };
const blurM = sm(mu, `varying vec2 v;uniform sampler2D c,z;uniform mat4 iVP,pVP,iC,pC;uniform vec3 cC;uniform float spin,lowY,amt,inC;uniform vec3 bx,upL;uniform vec4 wh,ey;uniform vec2 wz;uniform vec2 R;const int N=10;
 vec3 wpos(vec2 u,float d){vec4 p=iVP*vec4(vec3(u,d)*2.-1.,1.);return p.xyz/p.w;}
 bool isCar(vec3 l){return (inC>.5&&length(l-ey.xyz)<ey.w)||abs(l.x)<bx.x&&abs(l.z)<bx.z&&dot(l,upL)>lowY&&l.y<bx.y;}
 float ign(vec2 p){return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))));}
 bool carAt(vec2 u){return isCar((iC*vec4(wpos(u,texture2D(z,u).r),1.)).xyz);}
 bool nearCar(vec2 u){vec2 e=1.6/R;return carAt(u)||carAt(u+vec2(e.x,0.))||carAt(u-vec2(e.x,0.))||carAt(u+vec2(0.,e.y))||carAt(u-vec2(0.,e.y));}
 vec2 vel(vec4 wp){vec4 q=pVP*wp;if(q.w<.05)return vec2(0.);vec2 d=(v-(q.xy/q.w*.5+.5))*amt;float m=length(d);return d*min(1.,.13/max(m,1e-5));}
 void main(){float d=texture2D(z,v).r;vec3 w=wpos(v,d);vec3 l=(iC*vec4(w,1.)).xyz;bool me=isCar(l);float j=ign(gl_FragCoord.xy);vec4 o=texture2D(c,v);
  if(me){vec3 lp=l;for(int i=0;i<2;i++){vec2 h=vec2(i==0?wh.x:-wh.x,wh.y);vec2 e=l.xy-h;if(length(e)<wh.z&&abs(l.z)>=wz.x&&abs(l.z)<wz.y){float s=sin(spin),k=cos(spin);lp.xy=h+vec2(k*e.x-s*e.y,s*e.x+k*e.y);}}
   vec2 g=vel(pC*vec4(lp,1.));vec3 a=vec3(0.);for(int i=0;i<N;i++)a+=texture2D(c,v+g*((float(i)+j)/float(N))).rgb;gl_FragColor=vec4(a/float(N),1.);return;}
  vec4 k0=pVP*(pC*vec4(0.,1.,0.,1.)),k1=inverse(iVP)*vec4(cC,1.);bool still=k0.w>.3&&k1.w>.3&&length((k1.xy/k1.w-k0.xy/k0.w)*.5*R)<3.;
  if(still)for(int i=0;i<4;i++){vec2 u=v+(i==0?vec2(1.,0.):i==1?vec2(-1.,0.):i==2?vec2(0.,1.):vec2(0.,-1.))/R;if(isCar((iC*vec4(wpos(u,texture2D(z,u).r),1.)).xyz)){gl_FragColor=o;return;}}
  vec2 g=vel(vec4(w,1.));vec3 a=vec3(0.);float n=0.;for(int i=0;i<N;i++){vec2 u=v-g*((float(i)+j)/float(N)-.5);if(u.x<0.||u.y<0.||u.x>1.||u.y>1.)continue;if(still?carAt(u):nearCar(u))continue;a+=min(texture2D(c,u).rgb,vec3(12.));n+=1.;}
  if(n<1.){for(int i=1;i<=8;i++){for(int k=0;k<4;k++){vec2 u=v+(k==0?vec2(1.,0.):k==1?vec2(-1.,0.):k==2?vec2(0.,1.):vec2(0.,-1.))*float(i)*2./R;if(!nearCar(u)){a+=texture2D(c,u).rgb;n+=1.;}}if(n>0.)break;}}
  vec3 bg=n>0.?a/n:o.rgb;
  // smear of a fast-moving body over what is behind it
  vec4 cp=pVP*(pC*vec4(0.,1.,0.,1.));vec4 cn=inverse(iVP)*vec4(cC,1.);if(cp.w>.3&&cn.w>.3){vec2 gc=(cn.xy/cn.w*.5-cp.xy/cp.w*.5)*amt;gc*=min(1.,.13/max(length(gc),1e-5));if(length(gc*R)>2.){vec3 b=vec3(0.);float m=0.;for(int i=0;i<N;i++){vec2 u=v+gc*((float(i)+j)/float(N)-.0);float dd=texture2D(z,u).r;if(dd<d&&isCar((iC*vec4(wpos(u,dd),1.)).xyz)){b+=texture2D(c,u).rgb;m+=1.;}}if(m>0.)bg=mix(bg,b/m,m/float(N));}}
  gl_FragColor=vec4(bg,1.);}`);
const bu = { c: { value: null }, d: { value: new THREE.Vector2() }, th: { value: 0 } }, bloomM = sm(bu, 'varying vec2 v;uniform sampler2D c;uniform vec2 d;uniform float th;void main(){vec3 s=vec3(0.);float w=0.;for(int i=-12;i<=12;i++){float g=exp(-float(i*i)/60.);vec3 q=min(texture2D(c,v+d*float(i)).rgb,vec3(8.));if(th>0.)q=max(q-th,0.);s+=q*g;w+=g;}gl_FragColor=vec4(s/w,1.);}');
const fu = { c: { value: rm.texture }, b: { value: r1a.texture }, T: { value: 0 }, storm: { value: 0 }, fade: { value: 1 }, white: { value: 0 } };
const finM = sm(fu, `varying vec2 v;uniform sampler2D c,b;uniform float T,storm,fade,white;float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
 void main(){vec2 q=v-.5;vec2 ab=q*dot(q,q)*.006;vec3 k=vec3(texture2D(c,v+ab).r,texture2D(c,v).g,texture2D(c,v-ab).b)+texture2D(b,v).rgb*.32;gl_FragColor=vec4(k,1.);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
 vec3 g=gl_FragColor.rgb;g=mix(g,g*g*(3.-2.*g),.62);float l=dot(g,vec3(.3,.59,.11));g=mix(vec3(l),g,storm>.5?1.12:1.32);g+=mix(vec3(-.012,.0,.02),vec3(.02,.004,-.018),l)*(storm>.5?.45:1.);g*=1.-(storm>.5?.13:.3)*pow(length(q*vec2(1.,.8))*1.35,3.);g+=(h(gl_FragCoord.xy*.5+floor(T*30.)*1.7)-.5)*.014;g=mix(g,vec3(.93,.95,.97),white);gl_FragColor=vec4(g*fade,1.);}`); finM.toneMapped = true;
const pass = (m, t) => { quad.material = m; renderer.setRenderTarget(t); renderer.render(qs, fsq); };

let bu0 = 1.3, prevVP = null; const prevC = new THREE.Matrix4(), toCam = new THREE.Matrix4(), fromCam = new THREE.Matrix4();
function fxSize(w, h) { rt.setSize(w, h); rm.setSize(w, h); r1a.setSize(w >> 2, h >> 2); r1b.setSize(w >> 2, h >> 2); mu.R.value.set(w, h); prevVP = null; }
const VP = () => new THREE.Matrix4().multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse);
const tq = new THREE.Quaternion();
function draw(dt) {
  if (!fx) { renderer.setRenderTarget(null); renderer.render(scene, cam); prevVP = null; return; }
  const now = VP(), w = r1a.width, h = r1a.height; // everything relative to the camera, so far-out positions keep their precision on the GPU
  const p = cam.position; toCam.makeTranslation(-p.x, -p.y, -p.z); fromCam.makeTranslation(p.x, p.y, p.z);
  mu.pVP.value.multiplyMatrices(prevVP || now, fromCam); mu.pC.value.multiplyMatrices(toCam, prevVP ? prevC : body.matrixWorld); mu.iVP.value.multiplyMatrices(now, fromCam).invert(); mu.iC.value.multiplyMatrices(toCam, body.matrixWorld).invert(); mu.cC.value.set(0, 1, 0).applyMatrix4(body.matrixWorld).sub(p); if (veh === 'bike') { mu.upL.value.set(0, 1, 0).applyQuaternion(tq.copy(bike.quaternion).invert()); mu.ey.value.set(Q.eye.x, Q.eye.y, Q.eye.z, 1.5); } mu.inC.value = VIEWS[view] === 'driver' ? 1 : 0; mu.amt.value = calm ? 0 : Math.min(1, .012 / dt); mu.spin.value = clamp(S.v * dt / (veh === 'bike' ? .325 : RAD), -.75, .75); prevVP = now; prevC.copy(body.matrixWorld);
  renderer.setRenderTarget(rt); renderer.render(scene, cam); pass(blurM, rm); bu.c.value = rm.texture; bu.th.value = bu0; bu.d.value.set(1.6 / w, 0); pass(bloomM, r1b); bu.c.value = r1b.texture; bu.th.value = 0; bu.d.value.set(0, 1.6 / h); pass(bloomM, r1a); fu.T.value = T; pass(finM, null);
}


/* ===== driving ===== */
const A0 = -.85, S = { x: 0, z: 0, y: 0, vy: 0, yaw: 0, yr: 0, v: 0, lat: 0, vx: 0, vz: 0, st: 0, pit: 0, rol: 0, air: 0, airT: 0, bob: 0, bv: 0, pp: 0, rr: 0, sp: 0, gear: 1, rpm: 900, shift: 0, best: 0, shake: 0 };
const IN = { l: 0, r: 0, g: 0, b: 0, h: 0, ax: 0 }; let mood = 'light', view = 0, on = false, stuck = 0;
const VIEWS = ['chase', 'low', 'bonnet', 'driver'];
function reset(near) { const a = near ? Math.atan2(S.z, S.x) : A0, [x, z] = route(a), [x2, z2] = route(a + .002); Object.assign(S, { x, z, yaw: Math.atan2(z2 - z, x2 - x), v: 0, lat: 0, yr: 0, vy: 0, air: 0, pit: 0, rol: 0, bob: 0, bv: 0, vx: 0, vz: 0, gear: 1 }); S.y = ground(x, z); tOn = false; ci = true; }
let ci = true, msgT = 0; const say = (t, d = 1.6) => { $('msg').textContent = t; $('msg').style.opacity = 1; msgT = d; };
const GEARS = { suv: [0, 50, 105, 170, 240, 320, 410, 505, 601], bike: [0, 95, 185, 285, 390, 495, 601] };
function physics(dt) {
  const c = Math.cos(S.yaw), s = Math.sin(S.yaw), at = (f, r) => ground(S.x + f * c - r * s, S.z + f * s + r * c), a = at(1.5, .95), b = at(1.5, -.95), d = at(-1.5, .95), e = at(-1.5, -.95), gy = (a + b + d + e) / 4, gp = (a + b - d - e) / 6, gr = (b + e - a - d) / 3.8, ice = place === 'snow' && lake(S.x, S.z) > .95 ? 1 : 0, onG = !S.air, sp = Math.abs(S.v);
  const tgt = clamp(IN.r - IN.l + IN.ax, -1, 1), rate = Math.abs(tgt) > Math.abs(S.st) ? 3.6 : 6.5; S.st += clamp(tgt - S.st, -rate * dt, rate * dt);
  if (onG) {
    let acc = 0; const drive = IN.g * (sp < VMAX ? Math.max(2.6, (veh === 'bike' ? 17 : 14) * (1 - (sp / (VMAX * 1.12)) ** 2)) : 0) * (S.shift > 0 ? .25 : 1) * (ice ? .85 : 1);
    if (S.v >= -.5) acc += drive; else acc += IN.g * 14; if (IN.b) acc -= S.v > .6 ? IN.b * (ice ? 7 : 14) : S.v > -14 ? IN.b * 6 : 0;
    acc -= Math.sign(S.v) * (IN.g || (IN.b && S.v < 0) ? 0 : .9 + sp * .035) + (IN.h ? Math.sign(S.v) * 4.5 : 0); if (S.lat) acc -= Math.sign(S.v) * Math.min(5, Math.abs(S.lat) * .35);
    acc -= 9.81 * gp / Math.hypot(1, gp) * (Math.abs(gp) > .32 ? 1.9 : 1); const was = S.v; S.v += acc * dt; if (!IN.g && !IN.b && was * S.v < 0 && Math.abs(gp) < .1) S.v = 0; S.v = clamp(S.v, -14, VMAX);
    const maxL = (ice ? 11 : 18) * (IN.h ? 1.35 : 1), lim = Math.min(sp / 3.1 * Math.tan(.55), maxL / Math.max(sp, 3)) * (IN.h ? 1.35 : 1); S.yr += (S.st * lim * Math.sign(S.v || 1) - S.yr) * Math.min(1, dt * (IN.h ? 5 : 7));
    S.lat -= S.yr * S.v * dt * (IN.h ? .95 : ice ? .62 : .42); S.lat *= Math.exp(-dt * (IN.h ? 1.1 : ice ? 1.5 : 3.8)); S.lat -= 9.81 * gr * -1 * dt * .5; S.lat = clamp(S.lat, -26, 26);
  }
  S.yaw += S.yr * dt; S.vx = Math.cos(S.yaw) * S.v - Math.sin(S.yaw) * S.lat; S.vz = Math.sin(S.yaw) * S.v + Math.cos(S.yaw) * S.lat; { const m = Math.hypot(S.vx, S.vz); if (m > VMAX) { S.v *= VMAX / m; S.lat *= VMAX / m; S.vx *= VMAX / m; S.vz *= VMAX / m; } }
  S.x += S.vx * dt; S.z += S.vz * dt; const gn = (() => { const c = Math.cos(S.yaw), s = Math.sin(S.yaw), q = (f, r) => ground(S.x + f * c - r * s, S.z + f * s + r * c); return (q(1.5, .95) + q(1.5, -.95) + q(-1.5, .95) + q(-1.5, -.95)) / 4; })();
  if (S.air) { S.vy -= 12 * dt; S.y += S.vy * dt; S.airT += dt; S.pit += (-.1 - S.pit) * dt * .7; S.yr *= Math.exp(-dt * .6); if (S.y <= gn) { const hit = clamp((gn - gy) / dt - S.vy, 0, 30); S.air = 0; S.y = gn; S.vy = (gn - gy) / dt; S.bv -= Math.min(2.6, hit * .22); S.shake = Math.min(1, hit * .07); if (S.airT > .55) { say(S.airT.toFixed(1) + ' s in the air'); thud(clamp(hit / 12)); burst(); } S.airT = 0; } }
  else { const up = (gn - gy) / dt, fall = S.y + (S.vy - 12 * dt) * dt; if (fall > gn + .012 && sp > 9) { S.air = 1; S.airT = 0; S.vy -= 12 * dt; S.y = fall; } else { S.bv -= clamp((up - S.vy) * .06, -.25, .25); S.vy = S.vy * .4 + up * .6; S.y = gn; } S.pit += (Math.atan(gp) - S.pit) * Math.min(1, dt * 16); S.rol += (Math.atan(gr) - S.rol) * Math.min(1, dt * 16); }
  S.bv += (-S.bob * 120 - S.bv * 9) * dt; S.bob = clamp(S.bob + S.bv * dt, -.13, .1);
  // stones only tick the suspension
  { const i0 = Math.floor(S.x / RC), j0 = Math.floor(S.z / RC); if (sp > 4 && !S.air && S.shake < .1) for (let i = -1; i < 2; i++) for (let j = -1; j < 2; j++) { const k = rockAt(i0 + i, j0 + j); if (k && Math.hypot(S.x - k.x, S.z - k.z) < 1.3) { S.bv += .25; S.shake = .15; thud(.12); } } }
  if (Math.hypot(S.x, S.z) > 20000) { reset(); say('Back to the trail'); }
  // gearbox
  const GEAR = GEARS[veh], TOP = GEAR.length - 1; S.gear = Math.min(S.gear, TOP); const k = Math.abs(S.v) * 3.6; S.shift = Math.max(0, S.shift - dt); if (S.v > -.5) { if (k > GEAR[S.gear] - 1 && S.gear < TOP) { S.gear++; S.shift = .16; } else if (S.gear > 1 && k < GEAR[S.gear - 1] - 9) S.gear--; } const lo = GEAR[S.gear - 1], q = clamp((k - lo * .55) / (GEAR[S.gear] - lo * .55)), want = 950 + (S.v < -.5 ? k * 75 : q * 5700) + (S.air ? 700 * IN.g : 0) + (k < 5 ? IN.g * 1500 : 0); S.rpm += (want - S.rpm) * Math.min(1, dt * 11); S.best = Math.max(S.best, k);
}
function burst() { const n = touch ? 40 : 110, c = Math.cos(S.yaw), s = Math.sin(S.yaw); for (let i = 0; i < n; i++) { const f = rnd() * 4 - 2, r = (rnd() - .5) * 2.4, a = rnd() * TAU, q = 2 + rnd() * 6, x = S.x + f * c - r * s, z = S.z + f * s + r * c; puff(x, ground(x, z) + .2, z, S.vx * .5 + Math.cos(a) * q, 1.5 + rnd() * 4, S.vz * .5 + Math.sin(a) * q, rnd() < .4 ? .06 : .9, .5, 1.2, rnd() < .4); } }
const eu = new THREE.Euler();
function poseBike(dt) {
  const v = Math.abs(S.v), ac = clamp(S.v - (S.pv ?? S.v), -1, 1) / Math.max(dt, .004); S.pv = S.v; S.sp += S.v * dt / .325; const stop = 1 - ss(.6, 3.2, v), E = (t, q) => 1 - Math.exp(-dt * q) * 1;
  const want = clamp(Math.atan(S.yr * S.v / 9.81) * (IN.h ? .8 : 1), -.92, .92) - .05 * stop; S.lean = (S.lean ?? 0) + (want - (S.lean ?? 0)) * E(0, 6.5); S.tuck = (S.tuck ?? 0) + (clamp((v - 14) / 45) * (IN.b ? .25 : 1) - (S.tuck ?? 0)) * E(0, 4);
  const lift = S.air ? .06 : ac > 5 && v > 2 ? .3 * ss(5, 14, ac) * (1 - ss(28, 62, v)) * (1 - Math.min(1, Math.abs(S.lean) * 2.5)) : ac < -9 && v > 5 ? -.045 : 0; S.wh = (S.wh ?? 0) + (lift - (S.wh ?? 0)) * E(0, lift > (S.wh ?? 0) ? 2.6 : 4.5); const p = S.wh, sl = clamp(S.lat / Math.max(10, v), -.5, .5);
  bike.position.set(S.x, S.y - .02 + S.bob * .45 + .74 * Math.sin(Math.abs(p)), S.z); eu.set(S.lean, -S.yaw, S.pit + p, 'YZX'); bike.rotation.copy(eu);
  Q.pose({ tuck: S.tuck, lean: S.lean, stop, steer: S.st * mix(.42, .035, clamp(v / 30)) + sl * .7, spin: S.sp }); bike.updateMatrixWorld(true); Q.rear.emissiveIntensity = IN.b || IN.h ? 5 : .9; Q.head.visible = !(view === 3 && on);
}
function pose(dt) {
  if (veh === 'bike') return poseBike(dt);
  const ac = clamp(S.v - (S.pv ?? S.v), -1, 1) / Math.max(dt, .004); S.pv = S.v; S.pp += (clamp(ac * .0035, -.05, .045) - S.pp) * Math.min(1, dt * 6); S.rr += (clamp(-S.yr * S.v * .0042, -.085, .085) - S.rr) * Math.min(1, dt * 6);
  car.position.set(S.x, S.y + LIFT - SINK + S.bob, S.z); eu.set(S.rol + S.rr, -S.yaw, S.pit + S.pp, 'YZX'); car.rotation.copy(eu); S.sp += S.v * dt / RAD; const sa = S.st * mix(.55, .1, clamp(Math.abs(S.v) / 60)) - clamp(S.lat / Math.max(8, Math.abs(S.v)), -.5, .5) * -.7;
  for (const w of K.wheels) { w.st.position.y = RAD - LIFT - (S.air ? .09 : clamp(S.bob, -.12, .1)); if (w.front) w.st.rotation.y = -sa; w.sp.rotation.z = (w.z < 0 ? 1 : -1) * S.sp; } K.steer.rotation.z = -S.st * 1.9; car.updateMatrixWorld(true);
  M.tail.emissiveIntensity = IN.b || IN.h ? 3.2 : .9;
}
const cp = V(0, 0, 0), ct = V(0, 0, 0), tmpv = V(0, 0, 0), cv2 = V(0, 0, 0); let lookX = 0, lookY = 0, cyaw = 0, T = 0;
function camera(dt) {
  const k = clamp(Math.abs(S.v) / VMAX), port = cam.aspect < 1 ? 1.35 : 1, vyaw = Math.abs(S.v) > 6 && S.v > 0 ? Math.atan2(S.vz, S.vx) : S.yaw; let dy = vyaw - cyaw; dy -= TAU * Math.round(dy / TAU); cyaw += dy * (ci ? 1 : Math.min(1, dt * 5.5)); let fov;
  const w = VIEWS[view]; if (w === 'chase' || w === 'low') { const low = w === 'low', a = cyaw + lookX, bk = veh === 'bike', back = (bk ? low ? 3.3 : 4.5 : low ? 5.4 : 7.2) * port * (1 - .12 * k), h = (bk ? low ? .62 : 1.75 : low ? .95 : 2.55) * (low ? 1 : port ** .5) + lookY * 4; tmpv.set(S.x - Math.cos(a) * back, S.y + h, S.z - Math.sin(a) * back); cp.x = tmpv.x; cp.z = tmpv.z; cp.y = ci ? tmpv.y : cp.y + (tmpv.y - cp.y) * Math.min(1, dt * 9); cp.y = Math.max(cp.y, ground(cp.x, cp.z) + .45); ct.set(S.x + Math.cos(a) * 3, S.y + (bk ? low ? .9 : .95 : low ? 1.15 : 1.25), S.z + Math.sin(a) * 3); fov = mix(low ? 60 : 56, low ? 98 : 94, k ** 1.2); cam.up.set(0, 1, 0); }
  else if (veh === 'bike') { const rid = w === 'driver', a = lookX; if (rid) cp.copy(Q.eye); else cp.set(1.12, .98, 0); ct.set(cp.x + Math.cos(a) * 5, cp.y - (rid ? .95 : .3) + lookY * -4, cp.z + Math.sin(a) * 5); bike.localToWorld(cp); bike.localToWorld(ct); fov = rid ? mix(74, 92, k) : mix(68, 100, k); cam.up.set(0, 1, 0).applyQuaternion(bike.quaternion).lerp(tmpv.set(0, 1, 0), .4).normalize(); }
  else { const drv = w === 'driver'; car.localToWorld(cp.set(drv ? -.24 : .75, drv ? 1.6 : 1.72, drv ? -.38 : 0)); const a = lookX; car.localToWorld(ct.set((drv ? -.24 : .75) + Math.cos(a) * 5, (drv ? 1.6 : 1.72) - (drv ? .62 : .5) + lookY * -4, (drv ? -.38 : 0) + Math.sin(a) * 5)); fov = drv ? mix(68, 84, k) : mix(66, 98, k); cam.up.set(0, 1, 0).applyQuaternion(car.quaternion); }
  ci = false; S.shake *= Math.exp(-dt * 5); cam.position.copy(cp); cam.fov = Math.min(100, cam.aspect < 1 ? fov * 1.12 : fov); cam.lookAt(ct); const q = calm ? 0 : (k ** 2 * .0045 * (S.air ? .2 : 1) + S.shake * .03); cam.rotateX((ns(T * 14, 3) - .5) * q); cam.rotateY((ns(T * 12, 9) - .5) * q); cam.rotateZ((ns(T * 9, 19) - .5) * q); cam.updateProjectionMatrix(); cam.updateMatrixWorld(true); cam.matrixWorldInverse.copy(cam.matrixWorld).invert();
}
function dash() { const c = clus.x, w = clus.c.width, h = clus.c.height, F = (a, b) => c.font = `${a} ${b}px Saira,Arial`; c.fillStyle = '#07090a'; c.fillRect(0, 0, w, h); c.textAlign = 'center'; const dial = (x, v, l, u) => { c.lineWidth = 13; c.strokeStyle = '#23292a'; c.beginPath(); c.arc(x, 172, 122, 2.55, 6.87); c.stroke(); c.strokeStyle = v > .93 ? '#e0402f' : '#e9e2d0'; c.beginPath(); c.arc(x, 172, 122, 2.55, 2.55 + 4.32 * clamp(v)); c.stroke(); c.fillStyle = '#fff'; F(700, 78); c.fillText(l, x, 196); c.fillStyle = '#9aa19d'; F(500, 26); c.fillText(u, x, 236); }; const k = Math.abs(S.v) * 3.6; dial(170, k / 600, Math.round(k), 'km/h'); dial(w - 170, S.rpm / 7000, (S.rpm / 1000).toFixed(1), 'rpm x1000'); c.fillStyle = '#fff'; F(800, 120); c.fillText(gearName(), w / 2, 190); clus.t.needsUpdate = true;
  const d = cen.x, W = cen.c.width, Hh = cen.c.height, m = p => [W / 2 + p[0] * .032, Hh / 2 + p[1] * .032]; d.fillStyle = '#1d2a33'; d.fillRect(0, 0, W, Hh); d.fillStyle = place === 'desert' ? '#8a7656' : '#355c70'; d.beginPath(); d.ellipse(...m([LAKE[0], LAKE[1]]), LAKE[3] * LAKE[2] * .032, LAKE[3] * .032, 0, 0, 7); d.fill(); d.strokeStyle = '#e9e2d0'; d.lineWidth = 6; d.beginPath(); for (let a = 0; a < 6.3; a += .05) d.lineTo(...m(route(a))); d.stroke(); const [x, y] = m([S.x, S.z]); d.save(); d.translate(x, y); d.rotate(S.yaw); d.fillStyle = '#fff'; d.beginPath(); d.moveTo(24, 0); d.lineTo(-14, 14); d.lineTo(-14, -14); d.fill(); d.restore(); cen.t.needsUpdate = true; }
const gearName = () => S.v < -.5 ? 'R' : Math.abs(S.v) < .5 && !IN.g ? 'N' : 'D' + S.gear;

/* ===== sound: one synthesised V8 cycle, pitch-shifted by revs ===== */
let AC, snd = true, aE, aB, bE, bB, hE, hB, aW, aS, gE, gB, gW, gS, fW, master;
function audio() {
  if (AC) return; try { if (navigator.audioSession) navigator.audioSession.type = 'playback'; } catch { } try { AC = new (window.AudioContext || window.webkitAudioContext)(); } catch { return; } const sr = AC.sampleRate, L = Math.round(sr * 60 / 3000 * 16), R = rng(4), loop = f => { const b = AC.createBuffer(1, f.length, sr); b.getChannelData(0).set(f); const n = AC.createBufferSource(); n.buffer = b; n.loop = true; n.start(); return n; };
  const eng = (bright, four) => { const f = new Float32Array(L), am = four ? { .5: .12, 1: .3, 1.5: .1, 2: 1.3, 3: .28, 4: .95, 5: .15, 6: .6, 8: .5, 10: .3, 12: .22 } : { .5: .35, 1: .5, 1.5: .55, 2: .75, 2.5: .4, 3: .45, 4: 1.3, 5: .3, 6: .55, 8: .8, 10: .25, 12: .5, 16: .32, 20: .2, 24: .13 }, ph = Object.keys(am).map(() => R() * TAU); let pk = 0, lp = 0; for (let i = 0; i < L; i++) { const p = i / L * 16; let x = 0, k = 0; for (const o in am) x += am[o] * (bright && o < 3 ? .3 : 1) * Math.sin(TAU * o * p + ph[k++]); const pul = Math.exp(-(((four ? 2 : 4) * p) % 1) * 5) * (1 + .25 * Math.sin(Math.PI * p)); x = Math.tanh((x * .75 + pul * 2.2 - .8 + (R() - .5) * pul * (bright ? 2.2 : .8)) * 1.5); lp += (x - lp) * (bright ? .6 : .09); f[i] = bright ? x - lp * .5 : lp; pk = Math.max(pk, Math.abs(f[i])); } for (let i = 0; i < L; i++) f[i] *= .9 / pk; return f; };
  const nz = () => { const f = new Float32Array(sr * 3); for (let i = 0; i < f.length; i++) f[i] = R() * 2 - 1; const m = sr / 10 | 0; for (let i = 0; i < m; i++) { const q = i / m; f[i] = f[i] * Math.sqrt(q) + f[f.length - m + i] * Math.sqrt(1 - q); } return f.slice(0, f.length - m); };
  master = AC.createGain(); const cmp = AC.createDynamicsCompressor(); master.connect(cmp); cmp.connect(AC.destination); const G = () => { const g = AC.createGain(); g.gain.value = 0; g.connect(master); return g; }; gE = G(); gB = G(); gW = G(); gS = G();
  aE = loop(eng(false)); aE.connect(gE); aB = loop(eng(true)); const fb = AC.createBiquadFilter(); fb.type = 'bandpass'; fb.frequency.value = 1300; fb.Q.value = .5; aB.connect(fb); fb.connect(gB); hE = G(); hB = G(); bE = loop(eng(false, true)); bE.connect(hE); bB = loop(eng(true, true)); const f2 = AC.createBiquadFilter(); f2.type = 'bandpass'; f2.frequency.value = 2100; f2.Q.value = .5; bB.connect(f2); f2.connect(hB); aW = loop(nz()); fW = AC.createBiquadFilter(); fW.type = 'bandpass'; fW.Q.value = .6; aW.connect(fW); fW.connect(gW); aS = loop(nz()); const fs = AC.createBiquadFilter(); fs.type = 'highpass'; fs.frequency.value = 1700; aS.connect(fs); fs.connect(gS); master.gain.value = snd ? .75 : 0;
}
function mixAudio() { if (!AC || AC.state !== 'running') return; const t = AC.currentTime, k = clamp(Math.abs(S.v) / VMAX), set = (p, v) => p.setTargetAtTime(v, t, .04), q = S.rpm / 3000 * (1 + .012 * Math.sin(T * 31)), cab = VIEWS[view] === 'driver' && veh === 'suv' ? .55 : 1, bk = veh === 'bike'; set(bE.playbackRate, q * 1.65); set(bB.playbackRate, q * 1.65); set(hE.gain, bk ? (.3 + .25 * IN.g) * (S.shift ? .5 : 1) : 0); set(hB.gain, bk ? (.05 + .32 * IN.g * (S.rpm / 6500)) * (S.shift ? .2 : 1) : 0); set(aE.playbackRate, q); set(aB.playbackRate, q); set(gE.gain, (bk ? 0 : 1) * (.3 + .28 * IN.g) * (S.shift ? .55 : 1)); set(gB.gain, (bk ? 0 : 1) * (.03 + .24 * IN.g * (S.rpm / 6500)) * (S.shift ? .25 : 1) * cab); set(gW.gain, (.05 + (mood === 'storm' ? .1 : 0) + .4 * k ** 1.6) * cab); set(fW.frequency, 260 + 900 * k); set(gS.gain, S.air ? 0 : (.12 * k ** .7 + .2 * clamp(Math.abs(S.lat) / 14)) * (1 - .6 * lake(S.x, S.z)) * cab); }
function thud(a) { if (!AC || AC.state !== 'running' || a < .05) return; const t = AC.currentTime, o = AC.createOscillator(), g = AC.createGain(); o.frequency.setValueAtTime(105, t); o.frequency.exponentialRampToValueAtTime(34, t + .22); g.gain.setValueAtTime(.95 * a, t); g.gain.exponentialRampToValueAtTime(.001, t + .4); o.connect(g); g.connect(master); o.start(t); o.stop(t + .42); }

/* ===== weather, input, interface ===== */
function setVeh(v) {
  veh = v === 'bike' ? 'bike' : 'suv'; const bk = veh === 'bike'; body = bk ? bike : car; car.visible = !bk; bike.visible = bk; S.pv = S.v; S.pp = S.rr = S.lean = S.wh = S.tuck = 0; tOn = false; prevVP = null;
  body.add(beam, beam.target); beam.position.set(bk ? 1.08 : 2.35, bk ? .88 : .98, 0); beam.target.position.set(14, bk ? .1 : -.4, 0); beam.intensity = bk ? 34 : 120; beam.penumbra = bk ? 1 : .7;
  mu.bx.value.set(...(bk ? [1.2, 1.72, .62] : [2.7, 2.75, 1.36])); mu.lowY.value = bk ? .03 : -.06; mu.upL.value.set(0, 1, 0); mu.wh.value.set(...(bk ? [.74, .322, .33, 0] : [1.5, .4, .6, 0])); mu.wz.value.set(...(bk ? [0, .12] : [.68, 1.25])); mu.ey.value.set(-.24, 1.6, -.38, 2.6);
  $('veh').textContent = bk ? 'SUV' : 'Bike'; for (const b of document.querySelectorAll('[data-v]')) b.setAttribute('aria-pressed', b.dataset.v === veh); setView(view);
}
function setPlace(p) { place = PLACES[p] ? p : 'snow'; const L = PLACES[place]; MOOD = L.M; PU.des.value = place === 'desert' ? 1 : 0; PU.dustC.value.fromArray(L.dust); $('place').textContent = L.other; $('how').textContent = L.how + ' The limiter cuts in at 600 km/h.' + (touch ? ' Slide the left pad to steer, hold Gas to go.' : ''); for (const b of document.querySelectorAll('[data-p]')) b.setAttribute('aria-pressed', b.dataset.p === place); for (let i = 0; i < PN; i++) pv[i * 6 + 5] = 9; weather(mood); }
function weather(id) { mood = id; const m = MOOD[id], PL = PLACES[place]; for (const k of ['top', 'mid', 'hor', 'gnd', 'sunC']) skyU[k].value.set(m[k]); skyU.sun.value.copy(m.sun); skyU.st.value = m.st; sun.color.set(m.sunC); sun.intensity = m.sunI; scene.fog = new THREE.FogExp2(m.fog, m.den); scene.environment = envs[place + id] ??= pm.fromScene(es, .02, .1, 200).texture; scene.environmentIntensity = m.env; renderer.toneMappingExposure = m.exp; pu.fogC.value.set(m.fog); pu.den.value = m.den; pu.lit.value.set(m.lit); pu.sh.value.set(m.sh); fu2.al.value = PL.fl[m.st]; fu2.col.value.set(PL.flake); rutU.ink.value.set(PL.ink[m.st]); if (typeof fu !== 'undefined') { fu.storm.value = m.st; bu0 = m.st ? 1.15 : 1.3; } $('sky').textContent = m.st ? 'Clear sky' : PL.storm; }
function setView(v) { view = v % VIEWS.length; $('cam').textContent = 'Camera: ' + (veh === 'bike' ? ['chase', 'low', 'nose', 'rider'] : VIEWS)[view]; cockpit(VIEWS[view] === 'driver' && veh === 'suv'); document.body.classList.toggle('cab', VIEWS[view] === 'driver'); ci = true; }
const KEY = { KeyW: 'g', ArrowUp: 'g', KeyS: 'b', ArrowDown: 'b', KeyA: 'l', ArrowLeft: 'l', KeyD: 'r', ArrowRight: 'r', Space: 'h' };
addEventListener('keydown', e => { if (e.metaKey || e.ctrlKey || e.altKey) return; if (!on) { if (e.code === 'Enter' && !$('go').disabled) begin(); return; } const k = KEY[e.code]; if (k) { IN[k] = 1; e.preventDefault(); } else if (!e.repeat) { if (e.code === 'KeyC') setView(view + 1); if (e.code === 'KeyR') reset(true); if (e.code === 'KeyV') setVeh(veh === 'bike' ? 'suv' : 'bike'); if (e.code === 'KeyP') setPlace(place === 'snow' ? 'desert' : 'snow'); if (e.code === 'KeyM') weather(mood === 'light' ? 'storm' : 'light'); } });
addEventListener('keyup', e => { const k = KEY[e.code]; if (k) IN[k] = 0; }); const drop = () => { for (const k in IN) IN[k] = 0; }; addEventListener('blur', drop);
const hold = (id, k) => { const b = $(id); b.addEventListener('pointerdown', e => { b.setPointerCapture(e.pointerId); IN[k] = 1; e.preventDefault(); }); for (const n of ['pointerup', 'pointercancel', 'lostpointercapture']) b.addEventListener(n, () => IN[k] = 0); b.addEventListener('contextmenu', e => e.preventDefault()); }; hold('gas', 'g'); hold('brake', 'b'); hold('hand', 'h');
{ const w = $('wheel'), knob = w.firstElementChild; let id = null; const mv = e => { const r = w.getBoundingClientRect(), q = clamp((e.clientX - r.left - r.width / 2) / (r.width / 2 - 32), -1, 1); IN.ax = Math.sign(q) * Math.abs(q) ** 1.4; knob.style.transform = `translateX(${q * (r.width / 2 - 38)}px)`; }; w.addEventListener('pointerdown', e => { id = e.pointerId; w.setPointerCapture(id); mv(e); }); w.addEventListener('pointermove', e => e.pointerId === id && mv(e)); for (const n of ['pointerup', 'pointercancel']) w.addEventListener(n, () => { id = null; IN.ax = 0; knob.style.transform = ''; }); }
let drag = null; cv.addEventListener('pointerdown', e => { drag = [e.pointerId, e.clientX, e.clientY]; cv.setPointerCapture(e.pointerId); }); cv.addEventListener('pointermove', e => { if (!drag || drag[0] !== e.pointerId) return; lookX = clamp(lookX + (e.clientX - drag[1]) * .006, -3.1, 3.1); lookY = clamp(lookY + (e.clientY - drag[2]) * .003, -.25, .8); drag[1] = e.clientX; drag[2] = e.clientY; }); for (const n of ['pointerup', 'pointercancel']) cv.addEventListener(n, () => drag = null);
$('cam').onclick = () => setView(view + 1); $('sky').onclick = () => weather(mood === 'light' ? 'storm' : 'light'); $('place').onclick = () => setPlace(place === 'snow' ? 'desert' : 'snow'); for (const b of document.querySelectorAll('[data-p]')) b.onclick = () => setPlace(b.dataset.p); $('veh').onclick = () => setVeh(veh === 'bike' ? 'suv' : 'bike'); for (const b of document.querySelectorAll('[data-v]')) b.onclick = () => setVeh(b.dataset.v); $('reset').onclick = () => reset(true); $('snd').onclick = () => { snd = !snd; $('snd').textContent = snd ? 'Sound on' : 'Sound off'; $('snd').setAttribute('aria-pressed', snd); if (master) master.gain.value = snd ? .75 : 0; }; for (const b of document.querySelectorAll('#top button')) b.addEventListener('click', () => b.blur());
// iOS pauses audio after calls, Siri or app switches: any touch brings it back
for (const n of ['pointerup', 'touchend']) addEventListener(n, () => { if (AC && on && AC.state !== 'running') AC.resume().catch(() => { }); }, true);
document.addEventListener('visibilitychange', () => { drop(); if (AC) document.hidden ? AC.suspend() : AC.resume(); });
let padOn = false; function gamepad() { let p; try { p = [...navigator.getGamepads()].find(q => q && q.connected); } catch { return; } if (!p) return; const x = Math.abs(p.axes[0]) > .12 ? p.axes[0] : 0, g = p.buttons[7]?.value || 0, b = p.buttons[6]?.value || 0, h = p.buttons[0]?.pressed ? 1 : 0; if (x || g || b || h) padOn = true; if (padOn) { IN.ax = x; IN.g = g; IN.b = b; IN.h = h; if (!(x || g || b || h)) padOn = false; } }
function begin() { on = true; $('start').hidden = true; $('top').hidden = $('hud').hidden = false; if (touch) document.body.classList.add('touch'); audio(); AC?.resume(); setView(view); }
$('go').onclick = begin; if (touch) document.body.classList.add('tk');

/* ===== frame loop with automatic quality ===== */
let ratio = Math.min(devicePixelRatio || 1, touch ? 2 : 1.75), fx = !touch, W = 1, HH = 1;
function size() { W = innerWidth; HH = innerHeight; renderer.setPixelRatio(ratio); renderer.setSize(W, HH, false); cam.aspect = W / HH; cam.updateProjectionMatrix(); fxSize(Math.max(2, Math.round(W * ratio)), Math.max(2, Math.round(HH * ratio))); }
const vel = V(0, 0, 0), wind = V(0, 0, 0); let left = 0, frames = 0, topSaid = false;
function step(dt) {
  T += dt; if (on) { gamepad(); left += dt; for (let n = 0; left > 1 / 120 && n < 8; n++) { physics(1 / 120); left -= 1 / 120; } if (left > .1) left = 0; } if (!drag) { const q = Math.exp(-dt * (Math.abs(S.v) > 3 ? 2.2 : 0)); lookX *= q; lookY *= q; }
  pose(dt); if (!on) lookX = .55 + .25 * Math.sin(T * .2) + 2.1; camera(dt); stream(S.x, S.z); farGround(S.x, S.z); placeRocks(S.x, S.z); if (on) track(!S.air); spray(dt, S.air || !on, 1 + clamp(Math.abs(S.lat) / 9) * .9);
  tu.eye.value.set(S.x, S.z); sky.position.copy(cam.position); skyU.T.value = T; sun.target.position.copy(body.position); sun.position.copy(body.position).addScaledVector(MOOD[mood].sun, 70); pu.S.value = HH * ratio / (2 * Math.tan(cam.fov * Math.PI / 360)); pu.sunV.value.copy(MOOD[mood].sun).transformDirection(cam.matrixWorldInverse);
  wind.set(mood === 'storm' ? -7 : -1, -1.7, mood === 'storm' ? 4 : 1); fu2.off.value.addScaledVector(wind, dt); fu2.off.value.set(fu2.off.value.x % 30, fu2.off.value.y % 18, fu2.off.value.z % 30); fu2.c.value.copy(cam.position); fu2.str.value.copy(wind).sub(vel.set(S.vx, 0, S.vz)).multiplyScalar(.016); { const l = fu2.str.value.length(); if (l < .05) fu2.str.value.multiplyScalar(.05 / l); }
  cabin.intensity = VIEWS[view] === 'driver' && veh === 'suv' ? 1.6 : 0; if (VIEWS[view] === 'driver' && frames % 4 === 0) veh === 'bike' ? Q.screen(Math.round(Math.abs(S.v) * 3.6), gearName().replace('D', ''), S.rpm / 6800, Math.round(S.best)) : dash();
  if (frames++ % 3 === 0 && on) { const k = Math.round(Math.abs(S.v) * 3.6); $('kmh').textContent = k; $('gear').textContent = gearName(); $('rev').firstElementChild.style.width = clamp(S.rpm / 6800) * 100 + '%'; $('best').textContent = 'Best ' + Math.round(S.best) + ' km/h'; if (k >= 600 && !topSaid) { topSaid = true; say('600 km/h, limiter reached', 2.4); } if (k < 560) topSaid = false; mixAudio(); }
  if (msgT > 0 && (msgT -= dt) <= 0) $('msg').style.opacity = 0; draw(dt);
}
reset(); stream(S.x, S.z, true); farGround(S.x, S.z, true); setPlace('snow'); setView(0); setVeh('suv'); size(); addEventListener('resize', size); pose(.016); camera(.016); placeRocks(S.x, S.z);
window.claude?.hot?.snapshot(() => ({ s: { ...S }, view, mood, place, veh })); const boot = d => { if (d?.s && Number.isFinite(d.s.x)) { Object.assign(S, d.s, { v: 0, lat: 0, yr: 0, vx: 0, vz: 0, air: 0 }); lastC = ''; stream(S.x, S.z, true); frow = FAR; farGround(S.x, S.z, true); if (MOOD[d.mood]) mood = d.mood; setPlace(d.place); setView(d.view | 0); setVeh(d.veh); } }; window.claude?.hot?.ready ? window.claude.hot.ready(boot) : boot(window.claude?.hot?.data);
// Lower quality only while it actually helps: a phone in Low Power Mode is capped at 30 fps whatever we draw
let last = 0, sum = 0, cnt = 0, wait = 60, tried = null, bad = 0, locked = false;
const STEPS = () => ratio > 1.05 ? 'ratio' : fx ? 'fx' : ratio > .8 ? 'ratio' : sun.castShadow ? 'shadow' : null;
function tune(avg) {
  if (tried) { const t = tried; tried = null; if (avg > t.avg * .93 && ++bad >= 2) { ratio = t.first.ratio; fx = t.first.fx; sun.castShadow = t.first.sh; locked = true; size(); return; } if (avg <= t.avg * .93) bad = 0; if (avg < 1 / 45) return; tried = { avg, first: bad ? t.first : { ratio, fx, sh: sun.castShadow } }; }
  else if (avg < 1 / 45) return; else tried = { avg, first: { ratio, fx, sh: sun.castShadow } };
  const k = STEPS(); if (!k) { tried = null; locked = true; return; } if (k === 'ratio') { ratio = Math.max(ratio > 1.05 ? 1 : .8, ratio * .8); size(); } else if (k === 'fx') fx = false; else sun.castShadow = false; wait = 30;
}
function loop(t) { const raw = (t - last) / 1000; last = t; if (raw > 0 && raw < .4 && !locked && on) { if (wait > 0) wait--; else { sum += raw; if (++cnt >= 50) { tune(sum / cnt); sum = cnt = 0; } } } step(clamp(raw, .001, .06)); }
step(.016); $('go').disabled = false; $('go').textContent = 'Drive'; $('go').focus(); renderer.setAnimationLoop(loop);
window.game = { rockAt, S, IN, step, renderer, setView, weather, setPlace, setVeh, Q, tune, reset, begin, route, lake, ground, cam, physics, get q() { return { ratio, fx, locked, sh: sun.castShadow }; }, set fx(v) { fx = v; } };
