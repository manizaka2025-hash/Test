// Farmhouse viewer. Light is baked (path-traced) into textures and vertex colours; shaders below only add reflections, water and foliage.
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
const $ = id => document.getElementById(id), V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const lite = matchMedia('(pointer:coarse)').matches, still = matchMedia('(prefers-reduced-motion:reduce)').matches;

// ---------- places: position and target in plan metres (x east, y north, z up) ----------
const PLACES = [
  { n: 'From the air', orbit: 1, p: [33, -58, 30], t: [0, -5, 1] },
  { n: 'Poolside', p: [3.6, -20.2, 1.65], t: [-1.6, -4, 3.2] },
  { n: 'Loggia', p: [-10.0, -.9, 1.6], t: [3.4, .1, 1.45] },
  { n: 'Entrance court', p: [-7.6, 38, 1.35], t: [1.6, 14, 3.4] },
  { n: 'Living room', p: [-3.1, 12.4, 1.6], t: [-8.2, 5.4, 1.2] },
  { n: 'Dining room', p: [3.2, 3.1, 1.6], t: [7.9, 7, 1.2] },
  { n: 'Kitchen', p: [19.7, 5.2, 1.6], t: [14.9, 10.6, 1.1] },
  { n: 'Master bedroom', p: [-13, -1.3, 1.6], t: [-16.9, 3.8, 1.0] },
  { n: 'Master bath', p: [-14, 6.2, 1.6], t: [-18.4, 10, 1.0] },
  { n: 'Upstairs bedroom', p: [-3.6, 3.2, 6.2], t: [-7.2, 8, 5.4], up: 1 },
  { n: 'Balcony', p: [-9, .4, 6.2], t: [4, -14, 2.5], up: 1 },
];
const PROBES = [[0, 6, 1.7], [-6.7, 7, 1.8], [7, 5.5, 1.7], [17, 7, 1.7], [15.5, -1, 1.7], [-16, 0, 1.7], [-16.5, 8, 1.7], [0, 5, 6.2]];
const w = a => V3(a[0], a[2], -a[1]);

const canvas = $('view'), R = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
R.toneMapping = THREE.AgXToneMapping; R.setPixelRatio(Math.min(devicePixelRatio, lite ? 1.5 : 1.75));
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(55, 1, .08, 4000);

// ---------- shared shader pieces ----------
const az = 228 * Math.PI / 180, el = 25 * Math.PI / 180, SUN = w([Math.sin(az) * Math.cos(el), Math.cos(az) * Math.cos(el), Math.sin(el)]);
const noiseTex = (() => { // tiling value noise in four octaves
  const n = 256, d = new Uint8Array(n * n * 4), S = t => t * t * (3 - 2 * t);
  const rnd = [16, 32, 64, 128].map(m => { const g = new Float32Array(m * m).map(() => Math.random()), q = (a, b) => g[b % m * m + a % m]; return (x, y) => { const X = x * m / n, Y = y * m / n, i = X | 0, j = Y | 0, s = S(X - i), t = S(Y - j); return (q(i, j) * (1 - s) + q(i + 1, j) * s) * (1 - t) + (q(i, j + 1) * (1 - s) + q(i + 1, j + 1) * s) * t; }; });
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const v = rnd.map(f => f(x, y)), o = (y * n + x) * 4; d[o] = v[0] * 255; d[o + 1] = (v[0] * .5 + v[1] * .3 + v[2] * .2) * 255; d[o + 2] = Math.random() * 255; d[o + 3] = v[3] * 255; }
  const t = new THREE.DataTexture(d, n, n); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true; return t;
})();
const U = { time: { value: 0 }, cut: { value: 1e4 }, inBoost: { value: 1 }, sun: { value: SUN }, noise: { value: noiseTex }, envOut: { value: null }, envIn: { value: null }, probe: { value: 0 }, wb: { value: V3(1, 1, 1) }, amb: { value: V3(.30, .36, .46) }, sunC: { value: V3(2.5, 2.05, 1.5) } };
const COMMON = /* glsl */`
  uniform float time, cut, inBoost, probe; uniform vec3 wb; uniform vec3 sun, amb, sunC; uniform sampler2D noise; uniform samplerCube envOut, envIn;
  vec3 lin(vec3 c){ return pow(c, vec3(2.2)); }
  vec3 dec(vec3 e){ vec3 t = min(e * e, vec3(.985)); return .25 * t / (1. - t); }
  vec3 skyCol(vec3 d){
    float h = max(d.y, 0.), s = max(dot(d, sun), 0.);
    vec3 c = mix(vec3(.62,.70,.80), vec3(.13,.27,.56), 1. - exp(-h * 3.2)) * .95;
    c += vec3(1.,.78,.5) * (.28 * pow(s, 6.) + .5 * pow(s, 60.)) ;
    vec2 p = d.xz / (h + .12); float n = texture(noise, p * .035).g * .6 + texture(noise, p * .11 + .3).g * .28 + texture(noise, p * .31).g * .12;
    c = mix(c, vec3(.95,.93,.92), smoothstep(.5, .74, n) * smoothstep(.02, .22, h) * .55); return c;
  }
  vec3 haze(vec3 c, float dist, vec3 dir){ return mix(c, vec3(.60,.68,.78), 1. - exp(-max(dist - 90., 0.) * .00085)); }
  float fres(float nv, float f0, float r){ return f0 + (max(1. - r, f0) - f0) * pow(1. - nv, 5.); }`;
const FOOT = `\ngl_FragColor.rgb *= wb;\n#include <tonemapping_fragment>\n#ifdef TONE_MAPPING\n { vec3 g = clamp(gl_FragColor.rgb, 0., 1.); g = mix(vec3(dot(g, vec3(.2126,.7152,.0722))), g, 1.22); g = max(g, 0.); g = pow(g, vec3(1.12)) * 1.06; gl_FragColor.rgb = mix(g, smoothstep(0., 1., g), .22); }\n#endif\n#include <colorspace_fragment>\n`;
const VERT = /* glsl */`
  uniform vec3 lo, sp; varying vec3 P, N; attribute vec4 rm; varying vec4 vR;
  #ifdef ATLAS
    varying vec2 vU;
  #else
    attribute vec4 lit; attribute vec4 col; varying vec3 vL, vC;
  #endif
  void main(){ P = position * sp + lo; N = normal; vR = rm;
  #ifdef ATLAS
    vU = uv;
  #else
    vL = lit.rgb; vC = col.rgb;
  #endif
    gl_Position = projectionMatrix * viewMatrix * vec4(P, 1.); }`;
const FRAG = COMMON + /* glsl */`
  varying vec3 P, N; varying vec4 vR;
  #ifdef ATLAS
    varying vec2 vU; uniform sampler2D alb, light;
  #else
    varying vec3 vL, vC;
  #endif
  void main(){
    if (P.y > cut) discard;
    if (cut < 100. && !gl_FrontFacing) { gl_FragColor = vec4(vec3(.05,.055,.07), 1.); ${FOOT} return; }
    vec3 n = normalize(N), v = normalize(cameraPosition - P); if (vR.g > .5 && dot(n, v) < 0.) n = -n; float d = length(cameraPosition - P);
  #ifdef ATLAS
    vec3 a = lin(texture2D(alb, vU).rgb), L = dec(texture2D(light, vU).rgb);
  #else
    vec3 a = lin(vC), L = dec(vL);
  #endif
    float det = floor(vR.b * 255. / 60. + .5), r = vR.r, m = vR.g;
    vec3 q = abs(n); vec2 t = q.y > .7 ? P.xz : q.x > q.z ? P.zy : P.xy;
    float near = 1. / (1. + d * .12);
    if (det > .5 && det < 1.5) { vec4 g = texture2D(noise, t * 1.9), g2 = texture2D(noise, t * .13); a *= .62 + .55 * g.b * near + .3 * (1. - near) + .5 * g.a * near * .8 + .25 * (g2.g - .5); }
    else if (det > 1.5 && det < 2.5) { vec4 g = texture2D(noise, t * 1.1), g2 = texture2D(noise, t * .16); a *= 1. + (g.a - .5) * .12 * near + (g2.g - .5) * .14; }
    else if (det > 2.5) { vec4 g = texture2D(noise, t * 6.); a *= 1. + (g.a - .5) * .35 * near; }
  #ifdef INDOOR
    L *= inBoost;
  #endif
    vec3 c = a * L * (1. - m), R = reflect(-v, n); float nv = max(dot(n, v), 0.), lod = min(r * 10., 6.);
    vec3 e;
  #ifdef INDOOR
    e = textureLod(envIn, R, lod).rgb * inBoost;
  #else
    e = textureLod(envOut, R, lod).rgb * clamp(dot(L, vec3(.33)) * 1.7, 0., 1.);
  #endif
    e = min(e, vec3(1.6 + 2. * dot(L, vec3(.33))));
    float f = fres(nv, .04, r) * (1. - r * .55); c += e * mix(vec3(f), a * (1. + .25 * pow(1. - nv, 5.)), m);
    gl_FragColor = vec4(haze(c, d, -v), 1.); ${FOOT} }`;
const PV = /* glsl */`
  uniform vec3 lo, sp; attribute vec4 col; attribute vec3 il; varying vec2 vU; varying vec3 vC, vS; varying vec3 P; uniform vec3 sun, amb, sunC; uniform float time; varying float keep;
  void main(){ vec4 p = instanceMatrix * vec4(position * sp + lo, 1.); vec3 n = normalize(mat3(instanceMatrix) * normal);
    float ph = instanceMatrix[3].x * 1.7 + instanceMatrix[3].z, jit = fract(sin(dot(instanceMatrix[3].xz, vec2(12.9, 78.2))) * 43758.5);
    #ifdef SWAY
      p.xz += sin(time * 1.3 + ph + p.y * 1.4) * .012 * max(position.y * sp.y + lo.y, 0.);
    #endif
    float ao = col.a, nl = dot(n, sun), wrap = clamp((nl + .35) / 1.35, 0., 1.);
    vS = il.x >= 0. ? il * (.65 + .5 * n.y) * ao * 1.15 : amb * (.62 + .38 * n.y) * ao + sunC * wrap * mix(.12, 1., smoothstep(.45, .95, ao));
    #ifdef TILE
      vS = amb * .9 + sunC * max(nl, 0.); jit = jit * 1.6 - .1;
    #endif
    vC = pow(col.rgb, vec3(2.2)) * (.82 + .36 * jit);
    #ifndef TILE
      vC = vC * 1.9 / (1. + vC * .9);
    #endif
    vU = vec2(uv.x, 1. - uv.y); P = p.xyz; gl_Position = projectionMatrix * viewMatrix * p; }`;
const PF = COMMON + /* glsl */`
  varying vec2 vU; varying vec3 vC, vS, P; uniform sampler2D leaf;
  void main(){ if (P.y > cut && abs(P.x) < 23.5 && P.z > -23. && P.z < 24.) discard; vec4 t = texture2D(leaf, vU); float a = t.a;
    #ifndef TILE
      vec2 px = fwidth(vU) * vec2(1024., 512.); a *= 1. + log2(max(max(px.x, px.y), 1.)) * .28; a = (a - .45) / max(fwidth(a), .0001) + .5; if (a < .05) discard;
    #else
      a = 1.; float k = texture2D(noise, P.xz * .8).g; t.rgb = vec3(.75 + .5 * k);
    #endif
    vec3 c = vC * lin(t.rgb) * vS; float d = length(P - cameraPosition); gl_FragColor = vec4(haze(c, d, vec3(0)), min(a, 1.)); ${FOOT} }`;
const SV = `uniform vec3 lo, sp; varying vec3 P, N; varying vec2 vU; void main(){ P = position * sp + lo; N = normal; vU = uv; gl_Position = projectionMatrix * viewMatrix * vec4(P, 1.); }`;
const LAWN = COMMON + /* glsl */`
  varying vec3 P, N; varying vec2 vU; uniform sampler2D light;
  void main(){ float d = length(cameraPosition - P), nr = 1. / (1. + d * .06); vec3 L = dec(texture2D(light, vU).rgb);
    float s = smoothstep(-.25, .25, sin(P.x * 2.1)), n = texture2D(noise, P.xz * .02).g, f = texture2D(noise, P.xz * 1.3).a, g = texture2D(noise, P.xz * vec2(3.1, 2.3)).b;
    vec3 a = mix(vec3(.075,.125,.022), vec3(.10,.155,.032), s * .55 + n * .6); a = mix(a, vec3(.17,.165,.06), smoothstep(.56, .8, n) * .35); a *= 1. + ((f - .5) * .8 + (g - .5) * 1.0) * nr;
    gl_FragColor = vec4(haze(a * L, d, vec3(0)), 1.); ${FOOT} }`;
const HILLS = COMMON + /* glsl */`
  varying vec3 P, N; void main(){ float d = length(cameraPosition - P), n = texture2D(noise, P.xz * .0021).g, m = texture2D(noise, P.xz * .017).g, k = texture2D(noise, P.xz * .4).g;
    vec3 a = mix(vec3(.15,.14,.06), vec3(.06,.09,.03), smoothstep(.4, .6, n)); a *= .7 + .6 * m; a *= .8 + .4 * k; vec3 L = amb + sunC * max(dot(normalize(N), sun), 0.); gl_FragColor = vec4(haze(a * L, d, vec3(0)), 1.); ${FOOT} }`;
const WATER = COMMON + /* glsl */`
  varying vec3 P, N; void main(){ if (P.y > cut) discard; vec3 v = normalize(cameraPosition - P); vec2 a = P.xz * .16 + time * vec2(.012, .008), b = P.xz * .21 - time * vec2(.009, .013); float e = .004;
    #define H(o) (texture2D(noise, a + o).g + texture2D(noise, b * 1.7 + o).g * .6)
    float h = H(vec2(0)); vec3 n = normalize(vec3((h - H(vec2(e, 0))) * 1.6, 1., (h - H(vec2(0, e))) * 1.6)); if (N.y < .5) discard;
    float f = fres(max(dot(n, v), 0.), .025, 0.); vec3 r = textureLod(envOut, reflect(-v, n), 1.).rgb; float s = pow(max(dot(reflect(-v, n), sun), 0.), 500.);
    vec3 tint = vec3(.05,.33,.42) * (amb.b + sunC.x * .25); float al = mix(.42, 1., f); gl_FragColor = vec4((tint * .42 * (1. - f) + r * f) / al + s * 12., al); ${FOOT} }`;
const GLASS = COMMON + /* glsl */`
  varying vec3 P, N; uniform float base; uniform vec3 tint; void main(){ if (P.y > cut) discard; vec3 v = normalize(cameraPosition - P), n = normalize(N); if (dot(n, v) < 0.) n = -n;
    float f = fres(dot(n, v), .05, 0.), k = step(.5, probe); vec3 r = mix(textureLod(envOut, reflect(-v, n), 1.).rgb, textureLod(envIn, reflect(-v, n), 1.).rgb, k); float al = clamp(f + base, 0., 1.); gl_FragColor = vec4((r * f + tint * base) / al, al); ${FOOT} }`;
const SKY = COMMON + `varying vec3 D; void main(){ vec3 d = normalize(D); vec3 c = skyCol(d); c += vec3(40.,34.,26.) * smoothstep(.99985, .99995, dot(d, sun)); c = mix(vec3(.30,.31,.24), c, smoothstep(-.06, .0, d.y)); gl_FragColor = vec4(c, 1.); ${FOOT} }`;

// ---------- load ----------
const NAMES = ['villa.json', 'villa.bin', 'leaf.webp', ...['floor', 'inside', 'outside', 'far'].flatMap(g => [g + '_a.webp', g + '_l.webp']), 'lawn_l.webp'];
const SIZE = 19054353; let got = 0;
const grab = async f => { const r = await fetch(f); if (!r.ok) throw Error(f + ' ' + r.status); const rd = r.body.getReader(), parts = []; for (;;) { const { done, value } = await rd.read(); if (done) break; parts.push(value); got += value.length; $('bar').style.width = Math.min(97, got / SIZE * 100) + '%'; $('loadtext').textContent = `Loading the house, ${(got / 1e6).toFixed(0)} of ${(SIZE / 1e6).toFixed(0)} MB`; } return new Blob(parts, { type: f.endsWith('webp') ? 'image/webp' : '' }); };
const tex = async (b, o = {}) => { const im = await createImageBitmap(b, { imageOrientation: 'flipY', premultiplyAlpha: 'none', colorSpaceConversion: 'none', ...(lite && o.big ? { resizeWidth: 2048, resizeHeight: 2048, resizeQuality: 'high' } : {}) }); const t = new THREE.Texture(im); t.flipY = false; t.anisotropy = lite ? 4 : 8; t.minFilter = THREE.LinearMipmapLinearFilter; t.needsUpdate = true; return t; };

let man, nav = [], ready = false; const probes = [], bakedMats = [];
async function boot() {
  const B = Object.fromEntries(await Promise.all(NAMES.map(async f => [f, await grab(f)])));
  $('loadtext').textContent = 'Opening the doors'; man = JSON.parse(await B['villa.json'].text()); const buf = await new Response(B['villa.bin'].stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
  const T = {}; for (const f of NAMES.slice(2)) T[f] = await tex(B[f], { big: f.endsWith('_a.webp') });
  const at = ([o, n], C) => new C(buf, o, n), geos = {};
  for (const m of man.meshes) {
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(at(m.pos, Uint16Array), 4, true)); g.setAttribute('normal', new THREE.BufferAttribute(at(m.nor, Int8Array), 4, true)); g.setIndex(new THREE.BufferAttribute(at(m.idx, m.i32 ? Uint32Array : Uint16Array), 1));
    for (const [k, [o, n, s, ty]] of Object.entries(m.attr)) g.setAttribute(k, new THREE.BufferAttribute(at([o, n], ty === 'uint16' ? Uint16Array : Uint8Array), s, true));
    const lo = V3(...m.lo), sp = V3(...m.sp); g.boundingBox = new THREE.Box3(lo.clone(), lo.clone().add(sp)); g.boundingSphere = g.boundingBox.getBoundingSphere(new THREE.Sphere()); geos[m.name] = { g, m, u: { ...U, lo: { value: lo }, sp: { value: sp } } };
    if (m.kind === 'plant') continue;
    const u = geos[m.name].u; let mat;
    if (!m.kind) { mat = new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader: FRAG, side: THREE.DoubleSide, defines: { ...(m.tex ? { ATLAS: 1 } : {}), ...(m.indoor ? { INDOOR: 1 } : {}) }, uniforms: m.tex ? { ...u, alb: { value: T[m.tex + '_a.webp'] }, light: { value: T[m.tex + '_l.webp'] } } : u }); }
    else if (m.kind === 'lawn') mat = new THREE.ShaderMaterial({ vertexShader: SV, fragmentShader: LAWN, uniforms: { ...u, light: { value: T['lawn_l.webp'] } } });
    else if (m.kind === 'hills') mat = new THREE.ShaderMaterial({ vertexShader: SV, fragmentShader: HILLS, uniforms: u, side: THREE.DoubleSide });
    else if (m.kind === 'GLASS_water') mat = new THREE.ShaderMaterial({ vertexShader: SV, fragmentShader: WATER, uniforms: u, transparent: true, depthWrite: false });
    else if (m.kind.startsWith('GLASS')) { const s = m.kind === 'GLASS_sheer'; mat = new THREE.ShaderMaterial({ vertexShader: SV, fragmentShader: GLASS, uniforms: { ...u, base: { value: s ? .45 : m.kind === 'GLASS_glass_solid' ? .10 : .03 }, tint: { value: s ? V3(.3, .29, .27) : V3(.10, .13, .13) } }, transparent: true, depthWrite: false, side: THREE.DoubleSide }); }
    else { const c = { GLOW_bulb: [3, 2.1, 1.2], GLOW_opal: [1.5, 1.25, .95], GLOW_flame: [3.2, 1.2, .25], GLOW_clock: [.05, .12, .18], GLOW_poollight: [1, 1.4, 1.5] }[m.kind] || [1, 1, 1]; mat = new THREE.ShaderMaterial({ vertexShader: SV, fragmentShader: COMMON + `varying vec3 P; uniform vec3 glow; void main(){ if (P.y > cut) discard; gl_FragColor = vec4(glow, 1.); ${FOOT} }`, uniforms: { ...u, glow: { value: V3(...c) } } }); }
    const o = new THREE.Mesh(g, mat); o.name = m.name; o.renderOrder = m.kind === 'GLASS_water' ? 1 : m.kind?.startsWith('GLASS') ? 2 : 0; scene.add(o);
  }
  const leaf = { value: T['leaf.webp'] };
  for (const i of man.inst) {
    const { g, u } = geos[i.mesh], tile = /tile|ridge/.test(i.mesh); if (lite && /_far/.test(i.mesh) && /olive/.test(i.mesh)) continue;
    const o = new THREE.InstancedMesh(g, new THREE.ShaderMaterial({ vertexShader: PV, fragmentShader: PF, uniforms: { ...u, leaf }, side: THREE.DoubleSide, alphaToCoverage: !tile, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.ZeroFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor, defines: tile ? { TILE: 1 } : still ? {} : { SWAY: 1 } }), i.n), m = at(i.m, Float32Array), a = o.instanceMatrix.array;
    for (let k = 0; k < i.n; k++) for (let r = 0; r < 4; r++) { for (let c = 0; c < 3; c++) a[k * 16 + r * 4 + c] = m[k * 12 + c * 4 + r]; a[k * 16 + r * 4 + 3] = r === 3 ? 1 : 0; }
    g.setAttribute('il', new THREE.InstancedBufferAttribute(at(i.l, Float32Array), 3)); o.frustumCulled = false; o.name = i.mesh; scene.add(o);
  }
  const sky = new THREE.Mesh(new THREE.SphereGeometry(3000, 32, 16), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, uniforms: U, vertexShader: 'varying vec3 D; void main(){ D = position; gl_Position = projectionMatrix * viewMatrix * vec4(position + cameraPosition, 1.); }', fragmentShader: SKY })); sky.frustumCulled = false; sky.renderOrder = -1; scene.add(sky);
  nav = man.nav.data.map(d => at(d, Uint8Array));
  // reflection probes, rendered once from the baked scene itself
  const cube = n => new THREE.WebGLCubeRenderTarget(n, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }), blank = new THREE.WebGLCubeRenderTarget(4, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }), shot = (p, n) => { const t = cube(n), c = new THREE.CubeCamera(.15, 3500, t); c.position.copy(w(p)); c.update(R, scene); return t.texture; };
  const tm = R.toneMapping; R.toneMapping = THREE.NoToneMapping; U.envOut.value = U.envIn.value = blank.texture; new THREE.CubeCamera(1, 10, blank).update(R, new THREE.Scene());
  const eo = shot([0, -14, 1.6], 256), pr = PROBES.map(p => shot(p, 128)); U.envOut.value = eo; U.envIn.value = pr[0]; probes.push(...pr); R.toneMapping = tm;
  ready = true; go(location.hash ? Math.max(0, PLACES.findIndex(p => slug(p.n) === location.hash.slice(1))) : 0, true); size(); $('bar').style.width = '100%'; $('load').classList.add('done');
}

// ---------- moving about ----------
const orbit = new OrbitControls(cam, canvas); orbit.enableDamping = !still; orbit.dampingFactor = .06; orbit.maxPolarAngle = 1.5; orbit.minDistance = 8; orbit.maxDistance = 190; orbit.autoRotateSpeed = .35;
const slug = s => s.toLowerCase().replace(/ /g, '-'), me = { x: 0, y: 0, lvl: 0, eye: 1.6, yaw: 0, pitch: 0, goal: null, h: 0 }; let walk = false, exp = .7, here = 0;
const cell = (x, y, l) => { const n = man.nav, i = Math.floor((x - n.x0) / n.c), j = Math.floor((y - n.y0) / n.c); if (i < 0 || j < 0 || i >= n.n || j >= n.n) return l || Math.abs(x) > 55 || y < -96 || y > 74 ? null : -.36; const v = nav[l][j * n.n + i]; return v === 255 ? null : v / 200 - .6; };
const free = (x, y, l) => { const h = cell(x, y, l); if (h === null) return null; for (const [a, b] of [[.17, 0], [-.17, 0], [0, .17], [0, -.17]]) if (cell(x + a, y + b, l) === null) return null; return h; };
function step(dx, dy) { for (const [a, b] of [[dx, dy], [dx, 0], [0, dy]]) { if (!a && !b) continue; const h = free(me.x + a, me.y + b, me.lvl); if (h !== null && Math.abs(h - me.h) < .24) { me.x += a; me.y += b; me.h = h; return true; } } return false; }
function inside() { const { x, y: z } = cam.position, y = -cam.position.z; return z < 8 && z > -.5 && ((Math.abs(x) < 21 && y > -4 && y < 12 && !(Math.abs(x) < 11 && y < 1.9)) || (Math.abs(x) < 11 && y > 1.9 && y < 14)); }
function place(i, snap) {
  const p = PLACES[i]; here = i; walk = !p.orbit; document.body.classList.toggle('walk', walk); orbit.enabled = !walk; $('cut').hidden = walk; if (walk) setCut(0);
  $('where').textContent = p.n; [...$('rooms').children].forEach((b, k) => b.setAttribute('aria-current', k === i)); $('rooms').children[i].scrollIntoView({ inline: 'center', block: 'nearest', behavior: still ? 'auto' : 'smooth' });
  if (p.orbit) { cam.position.copy(w(p.p)); orbit.target.copy(w(p.t)); if (cam.aspect < 1) cam.position.sub(orbit.target).multiplyScalar(1.45).add(orbit.target); orbit.autoRotate = !still; orbit.update(); }
  else { me.x = p.p[0]; me.y = p.p[1]; me.lvl = p.up || 0; const f = freeNear(); me.h = f; const dx = p.t[0] - me.x, dy = p.t[1] - me.y; me.yaw = Math.atan2(dx, dy); me.pitch = Math.atan2(p.t[2] - p.p[2], Math.hypot(dx, dy)); me.goal = null; }
  cam.fov = walk ? (cam.aspect < 1 ? 78 : 66) : 45; cam.updateProjectionMatrix();
  $('hint').textContent = walk ? (lite ? 'Drag to look. Tap the floor or use the stick to walk.' : 'Drag to look. Click the floor, or use W A S D or the arrow keys, to walk.') : (lite ? 'Drag to turn, pinch to zoom. Pick a room below to go inside.' : 'Drag to turn, scroll to zoom. Pick a room below to go inside.'); $('hint').hidden = false; clearTimeout(place.t); place.t = setTimeout(() => $('hint').hidden = true, 7000);
  if (snap) exp = 0;
}
function freeNear() { for (let r = 0; r < 3; r += .15) for (let a = 0; a < 6.3; a += .5) { const x = me.x + r * Math.cos(a), y = me.y + r * Math.sin(a), h = free(x, y, me.lvl); if (h !== null) { me.x = x; me.y = y; return h; } } return 0; }
function go(i, snap) { if (snap) return place(i, true); $('fade').style.opacity = 1; setTimeout(() => { place(i, true); $('fade').style.opacity = 0; }, still ? 0 : 230); history.replaceState(null, '', '#' + slug(PLACES[i].n)); }
PLACES.forEach((p, i) => { const b = document.createElement('button'); b.id = 'go-' + slug(p.n); b.textContent = p.n; b.onclick = () => ready && go(i); $('rooms').append(b); });
addEventListener('hashchange', () => { const i = PLACES.findIndex(p => slug(p.n) === location.hash.slice(1)); if (ready && i >= 0 && i !== here) go(i); });
const CUTS = [['Whole house', 1e4], ['Ground floor', 2.7], ['Upstairs', 7.0]];
CUTS.forEach(([n], i) => { const b = document.createElement('button'); b.id = 'cut-' + i; b.textContent = n; b.onclick = () => { setCut(i); if (i && ready) { orbit.autoRotate = false; cam.position.copy(w([6, -30, 40])); orbit.target.copy(w([0, 3, 0])); if (cam.aspect < 1) cam.position.sub(orbit.target).multiplyScalar(1.4).add(orbit.target); } }; $('cut').append(b); });
function setCut(i) { U.cut.value = CUTS[i][1]; U.inBoost.value = i ? 4.2 : 1; [...$('cut').children].forEach((b, k) => b.setAttribute('aria-pressed', k === i)); } setCut(0);
const keys = {}; addEventListener('keydown', e => { if (e.target.tagName === 'BUTTON' && /Arrow|Enter| /.test(e.key) && !walk) return; keys[e.code] = 1; if (walk && /^Arrow/.test(e.code)) e.preventDefault(); }); addEventListener('keyup', e => keys[e.code] = 0); addEventListener('blur', () => { for (const k in keys) keys[k] = 0; });
let drag = null; canvas.addEventListener('pointerdown', e => { orbit.autoRotate = false; canvas.focus({ preventScroll: true }); canvas.classList.add('drag'); if (walk && !drag) { drag = { id: e.pointerId, x: e.clientX, y: e.clientY, sx: e.clientX, sy: e.clientY, t: performance.now() }; canvas.setPointerCapture(e.pointerId); } });
canvas.addEventListener('pointermove', e => { if (!drag || e.pointerId !== drag.id) return; const k = cam.fov / canvas.clientHeight * Math.PI / 180 * 1.25; me.yaw -= (e.clientX - drag.x) * k; me.pitch = Math.max(-1.3, Math.min(1.3, me.pitch + (e.clientY - drag.y) * k)); drag.x = e.clientX; drag.y = e.clientY; });
const up = e => { canvas.classList.remove('drag'); if (!drag || e.pointerId !== drag.id) return; if (e.type === 'pointerup' && Math.hypot(e.clientX - drag.sx, e.clientY - drag.sy) < 7 && performance.now() - drag.t < 400) { const r = new THREE.Raycaster(); r.setFromCamera(new THREE.Vector2(e.clientX / canvas.clientWidth * 2 - 1, 1 - e.clientY / canvas.clientHeight * 2), cam); const d = r.ray.direction, base = man.nav.z[me.lvl] + me.h; if (d.y < -.02) { const t = Math.min(14, (cam.position.y - base) / -d.y); me.goal = [cam.position.x + d.x * t, -(cam.position.z + d.z * t)]; } } drag = null; }; canvas.addEventListener('pointerup', up); canvas.addEventListener('pointercancel', up);
canvas.addEventListener('wheel', e => { if (walk) { cam.fov = Math.max(28, Math.min(80, cam.fov + e.deltaY * .02)); cam.updateProjectionMatrix(); } }, { passive: true });
const st = { x: 0, y: 0 }; { const s = $('stick'), k = s.firstElementChild, mv = e => { const b = s.getBoundingClientRect(); let x = (e.clientX - b.left - 56) / 40, y = (e.clientY - b.top - 56) / 40; const l = Math.max(1, Math.hypot(x, y)); st.x = x / l; st.y = -y / l; k.style.transform = `translate(${st.x * 34}px,${-st.y * 34}px)`; }, end = () => { st.x = st.y = 0; k.style.transform = ''; }; s.addEventListener('pointerdown', e => { s.setPointerCapture(e.pointerId); me.goal = null; mv(e); }); s.addEventListener('pointermove', e => s.hasPointerCapture(e.pointerId) && mv(e)); s.addEventListener('pointerup', end); s.addEventListener('pointercancel', end); }

function size() { const W = canvas.clientWidth, H = canvas.clientHeight; R.setSize(W, H, false); const a = W / H, flip = a < 1 !== cam.aspect < 1; cam.aspect = a; if (flip && ready) cam.fov = walk ? (a < 1 ? 78 : 66) : 45; cam.updateProjectionMatrix(); } addEventListener('resize', size); size();
let last = 0, eyeH = 0, slow = 0;
function frame(t) {
  requestAnimationFrame(frame); const dt = Math.min(.05, (t - last) / 1000 || .016); last = t; if (!ready) return; tick(dt);
  slow = slow * .97 + (dt > .032 ? .03 : 0); if (slow > .8 && R.getPixelRatio() > .8) { R.setPixelRatio(R.getPixelRatio() * .8); size(); slow = 0; }   // drop resolution on slow GPUs
}
function tick(dt) {
  if (!still) U.time.value += dt;
  if (walk) {
    let f = (keys.KeyW || keys.ArrowUp ? 1 : 0) - (keys.KeyS || keys.ArrowDown ? 1 : 0) + st.y, s = (keys.KeyD ? 1 : 0) - (keys.KeyA ? 1 : 0) + st.x; me.yaw += ((keys.ArrowRight ? 1 : 0) - (keys.ArrowLeft ? 1 : 0)) * dt * 1.6; const v = (keys.ShiftLeft ? 5.5 : 2.3) * dt;
    if (f || s) { me.goal = null; const l = Math.max(1, Math.hypot(f, s)); f /= l; s /= l; const a = Math.sin(me.yaw), b = Math.cos(me.yaw); step((a * f + b * s) * v, (b * f - a * s) * v); }
    else if (me.goal) { const dx = me.goal[0] - me.x, dy = me.goal[1] - me.y, l = Math.hypot(dx, dy), q = Math.min(l, 3.4 * dt); if (l < .06 || !step(dx / l * q, dy / l * q)) me.goal = null; }
    const h = man.nav.z[me.lvl] + me.h; eyeH = exp === 0 ? h : eyeH + (h - eyeH) * Math.min(1, dt * 9); cam.position.set(me.x, eyeH + me.eye, -me.y); const c = Math.cos(me.pitch); cam.lookAt(me.x + Math.sin(me.yaw) * c, eyeH + me.eye + Math.sin(me.pitch), -(me.y + Math.cos(me.yaw) * c));
  } else orbit.update(dt);
  const ins = inside(), want = (ins ? 5.6 : 1.0) / (U.inBoost.value > 1 ? 1.05 : 1), por = walk && !ins && Math.abs(me.x) < 11 && me.y > -2 && me.y < 2 && !me.lvl ? 1.7 : 1; exp = exp === 0 ? want * por : exp + (want * por - exp) * Math.min(1, dt * 2.2); R.toneMappingExposure = exp; U.probe.value = ins ? 1 : 0; { const k = Math.min(1, Math.max(0, (exp - 1.7) / 3)); U.wb.value.set(1 - .07 * k, 1, 1 + .20 * k); }
  if (ins || U.inBoost.value > 1) { let b = 0, bd = 1e9; const c = ins ? cam.position : w([0, 6, 1.7]); PROBES.forEach((p, i) => { const d = w(p).distanceToSquared(c); if (d < bd) { bd = d; b = i; } }); U.envIn.value = probes[b]; }
  R.render(scene, cam);
}
window.__v = { go, place, tick, me, cam, orbit, R, U, setCut, scene, get ready() { return ready; } };
boot().then(() => requestAnimationFrame(frame)).catch(e => { console.error(e); $('loadtext').textContent = 'The model could not load. Check your connection, then reload the page.'; });
