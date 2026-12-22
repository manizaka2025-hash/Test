import * as THREE from 'three';
import { OrbitControls } from './lib/OrbitControls.js';
import { EffectComposer } from './lib/postprocessing/EffectComposer.js';
import { RenderPass } from './lib/postprocessing/RenderPass.js';
import { UnrealBloomPass } from './lib/postprocessing/UnrealBloomPass.js';
import { OutputPass } from './lib/postprocessing/OutputPass.js';
import { ShaderPass } from './lib/postprocessing/ShaderPass.js';
import * as GL from './shaders.js';
import { ground, approach } from './map.js';
import { blob, url, single } from './files.js';

const $ = id => document.getElementById(id);
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const rad = Math.PI / 180, TAU = Math.PI * 2;
const lerp = (a, b, t) => a + (b - a) * t, ease = t => t * t * t * (t * (6 * t - 15) + 10);

/* ---------- Data. Orbits: JPL J2000 mean elements. a in AU, T in years, angles in degrees ---------- */
const GALAXY_KMS = 230;
const BODIES = [
  // key, a, e, i, node, long. of perihelion, mean longitude, T, axial tilt, km/s, display radius, trail colour
  { k: 'Mercury', a: .387099, e: .205630, i: 7.00487, O: 48.33167, w: 77.45645, L: 252.25084, T: .240847, tilt: .03, v: 47.4, r: .24, spin: .05, c: '#c9b8a6', bump: 5.5 },
  { k: 'Venus', a: .723332, e: .006773, i: 3.39471, O: 76.68069, w: 131.53298, L: 181.97973, T: .615197, tilt: 177.4, v: 35.0, r: .44, spin: .06, c: '#ffc46b', bump: 0, gas: 1, atmo: [1, .86, .58, .55] },
  { k: 'Earth', a: 1.000000, e: .016710, i: .00005, O: -11.26064, w: 102.94719, L: 100.46435, T: 1.000017, tilt: 23.44, v: 29.8, r: .48, spin: .25, c: '#4f9dff', bump: 2.2, atmo: [.28, .55, 1, .85], map: 'earth.jpg' },
  { k: 'Mars', a: 1.523662, e: .093412, i: 1.85061, O: 49.57854, w: 336.04084, L: 355.45332, T: 1.880848, tilt: 25.19, v: 24.1, r: .32, spin: .24, c: '#ff6a3c', bump: 3.6, atmo: [.95, .62, .42, .3] },
  { k: 'Jupiter', a: 5.203363, e: .048393, i: 1.30530, O: 100.55615, w: 14.75385, L: 34.40438, T: 11.862615, tilt: 3.13, v: 13.1, r: 1.75, spin: .4, c: '#f0b98a', bump: .5, gas: 1, obl: .935, atmo: [.85, .72, .6, .22] },
  { k: 'Saturn', a: 9.537070, e: .054151, i: 2.48446, O: 113.71504, w: 92.43194, L: 49.94432, T: 29.447498, tilt: 26.73, v: 9.7, r: 1.45, spin: .38, c: '#f3dc9d', bump: .4, gas: 1, obl: .902, atmo: [.95, .84, .6, .2] },
  { k: 'Uranus', a: 19.191264, e: .047168, i: .76986, O: 74.22988, w: 170.96424, L: 313.23218, T: 84.016846, tilt: 97.77, v: 6.8, r: .95, spin: .3, c: '#8fe6ea', bump: 0, gas: 1, atmo: [.6, .92, 1, .4] },
  { k: 'Neptune', a: 30.068963, e: .008586, i: 1.76917, O: 131.72169, w: 44.97135, L: 304.88003, T: 164.79132, tilt: 28.32, v: 5.4, r: .92, spin: .3, c: '#4a74ff', bump: 0, gas: 1, atmo: [.35, .6, 1, .45] },
  { k: 'Pluto', a: 39.481687, e: .248808, i: 17.14175, O: 110.30347, w: 224.06676, L: 238.92881, T: 247.92065, tilt: 122.5, v: 4.7, r: .17, spin: .08, c: '#cfa58c', bump: 4, atmo: [.5, .6, .8, .1] }
];
const SUN_R = 2.7, spread = a => 9.4 * Math.pow(a, .55);      // distances are compressed to fit a frame

// Scene axes are galactic: +X to the galactic centre, +Y north, -Z the way the Sun travels (l = 90 degrees)
const gal = (l, b) => V3(Math.cos(b * rad) * Math.cos(l * rad), Math.sin(b * rad), -Math.cos(b * rad) * Math.sin(l * rad));
const TRAVEL = V3(0, 0, -1), POLE = gal(96.38, 29.81), EQUINOX = gal(96.34, -60.19);
const upright = new THREE.Quaternion().setFromUnitVectors(POLE, TRAVEL);   // the "viral" version: orbits square to travel
const frame = { X: V3(), Y: V3(), Z: V3() };
function setFrame(real) {
  const q = new THREE.Quaternion().slerp(upright, 1 - real);
  frame.X.copy(EQUINOX).applyQuaternion(q); frame.Z.copy(POLE).applyQuaternion(q); frame.Y.crossVectors(frame.Z, frame.X).normalize();
  frame.X.crossVectors(frame.Y, frame.Z);
}
const ecl = (x, y, z, out = V3()) => out.set(0, 0, 0).addScaledVector(frame.X, x).addScaledVector(frame.Y, y).addScaledVector(frame.Z, z);

/* ---------- State ---------- */
const DAY = 1 / 365.25;
const S = { drift: 12, rate: 36 * DAY, trail: 420, size: 1, glow: 1, expo: 1, tilt: 1, real: 0, playing: !matchMedia('(prefers-reduced-motion: reduce)').matches };
const now = { drift: 12, tilt: 1, real: 0, size: 1, trail: 420 };        // eased towards S
let clock = 0, years = 0, hold = 1, focus = 'Sun', shot = 'Helix', fly = null, clean = false;

/* ---------- Renderer ---------- */
const stage = $('stage'), canvas = $('view');
let renderer;
try { renderer = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance' }); }
catch (e) { $('load').querySelector('p').textContent = 'This page needs WebGL 2, and this browser has it turned off.'; throw e; }
renderer.toneMapping = THREE.ACESFilmicToneMapping;
const scene = new THREE.Scene(); scene.background = new THREE.Color(0);
const camera = new THREE.PerspectiveCamera(40, 1, .05, 6000);
const controls = new OrbitControls(camera, canvas);
Object.assign(controls, { enableDamping: true, dampingFactor: .06, maxDistance: 900, minDistance: 5, zoomSpeed: .8, rotateSpeed: .55, enablePan: false, autoRotateSpeed: .25 });
const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, samples: 4 }));
const bloom = new UnrealBloomPass(new THREE.Vector2(4, 4), .5, .75, 1);
const lens = new ShaderPass(GL.lens);
composer.addPass(new RenderPass(scene, camera)); composer.addPass(bloom); composer.addPass(new OutputPass()); composer.addPass(lens);

/* ---------- Loading, with real byte progress ---------- */
const FILES = { 'earth.jpg': 861375, 'earth-aux.jpg': 2534016, 'milkyway.webp': 1445544, 'jupiter.webp': 95812, 'mars.webp': 93484, 'mercury.webp': 43908, 'moon.webp': 62428, 'neptune.webp': 6192, 'pluto.webp': 84512, 'ring.webp': 2470, 'saturn.webp': 11034, 'sun.webp': 84862, 'uranus.webp': 4510, 'venus.webp': 25142 };
const total = Object.values(FILES).reduce((a, b) => a + b); let got = 0;
async function loadTex(name) {
  let data;
  if (single) data = await blob('tex/' + name);
  else {
    const res = await fetch('./tex/' + name); if (!res.ok) throw new Error(name + ' ' + res.status);
    const parts = [], rd = res.body.getReader();
    for (;;) { const { done, value } = await rd.read(); if (done) break; parts.push(value); got += value.length; $('bar').style.width = Math.min(100, got / total * 100) + '%'; }
    data = new Blob(parts, { type: name.endsWith('jpg') ? 'image/jpeg' : 'image/webp' });
  }
  const bmp = await createImageBitmap(data, { imageOrientation: 'flipY', premultiplyAlpha: 'none', colorSpaceConversion: 'none' });
  const t = new THREE.Texture(bmp); t.flipY = false; t.wrapS = THREE.RepeatWrapping; t.anisotropy = renderer.capabilities.getMaxAnisotropy();
  const raw = name === 'earth-aux.jpg' || name === 'ring.webp'; if (!raw) t.colorSpace = THREE.SRGBColorSpace;
  if (name === 'milkyway.webp' || name === 'ring.webp') { t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; if (name === 'ring.webp') t.wrapS = THREE.ClampToEdgeWrapping; }
  t.needsUpdate = true; return t;
}

/* ---------- Building ---------- */
const mat = (g, uniforms, o = {}) => new THREE.ShaderMaterial({ vertexShader: g.vertex, fragmentShader: g.fragment, uniforms, ...o });
const glow = { transparent: true, blending: THREE.AdditiveBlending, depthWrite: false };
const U = { time: { value: 0 }, px: { value: .001 }, pr: { value: 1 }, sun: { value: 1 }, drift: { value: V3() } };
const ball = new THREE.SphereGeometry(1, 128, 80);

const SEG = 4200, ribbon = new THREE.BufferGeometry();
{
  const t = new Float32Array(SEG * 2 + 2), s = new Float32Array(SEG * 2 + 2), ix = [];
  for (let i = 0; i <= SEG; i++) { t[2 * i] = t[2 * i + 1] = i / SEG; s[2 * i] = -1; s[2 * i + 1] = 1; if (i < SEG) ix.push(2 * i, 2 * i + 1, 2 * i + 2, 2 * i + 1, 2 * i + 3, 2 * i + 2); }
  ribbon.setAttribute('position', new THREE.BufferAttribute(new Float32Array(SEG * 6 + 6), 3));
  ribbon.setAttribute('aT', new THREE.BufferAttribute(t, 1)); ribbon.setAttribute('aSide', new THREE.BufferAttribute(s, 1)); ribbon.setIndex(ix);
}
function makeTrail(color, width, gain) {
  const u = { uP: { value: V3() }, uQ: { value: V3() }, uE: { value: 0 }, uM: { value: 0 }, uN: { value: 1 }, uLen: { value: 1 }, uWidth: { value: width }, uPx: U.px, uDrift: U.drift, uColor: { value: new THREE.Color(color) }, uGain: { value: gain }, uFocus: { value: 1 } };
  const m = new THREE.Mesh(ribbon, mat(GL.trail, u, { ...glow, side: THREE.DoubleSide })); m.frustumCulled = false; m.renderOrder = 3; scene.add(m); return u;
}

function makeBody(b, tex) {
  const pivot = new THREE.Group(), tilt = new THREE.Group(); pivot.add(tilt); scene.add(pivot);
  const map = tex[b.map || b.k.toLowerCase() + '.webp'], im = map.image, center = { value: pivot.position }, R = { value: b.r };
  const u = { uMap: { value: map }, uTexel: { value: new THREE.Vector2(1 / im.width, 1 / im.height) }, uBump: { value: b.bump }, uGas: { value: b.gas || 0 }, uTime: U.time, uR: R, uObl: { value: b.obl || 1 },
    uAtmo: { value: new THREE.Vector4(...(b.atmo || [0, 0, 0, 0])) }, uCenter: center, uAux: { value: tex['earth-aux.jpg'] }, uCloud: { value: 0 }, uRing: { value: tex['ring.webp'] } };
  const mesh = new THREE.Mesh(ball, mat(GL.planet, u, { defines: b.k === 'Earth' ? { EARTH: 1 } : b.k === 'Saturn' ? { RINGS: 1 } : {} }));
  tilt.add(mesh);
  Object.assign(b, { pivot, tiltG: tilt, mesh, u, R, pos: pivot.position, P: V3(), Q: V3() });
  if (b.atmo && b.atmo[3] > .25) { b.air = new THREE.Mesh(ball, mat(GL.air, { uAtmo: u.uAtmo, uCenter: center, uR: R }, { ...glow, side: THREE.BackSide })); b.air.renderOrder = 2; pivot.add(b.air); }
  if (b.k === 'Saturn') {
    const g = new THREE.RingGeometry(1.2410, 2.2738, 256, 1).rotateX(-Math.PI / 2);
    b.ring = new THREE.Mesh(g, mat(GL.rings, { uRing: u.uRing, uCenter: center, uR: R }, { transparent: true, side: THREE.DoubleSide, depthWrite: false })); b.ring.renderOrder = 1; tilt.add(b.ring);
  }
}

let sunMesh, corona, sunTrail, beltU, dustU, moon;
const sunBody = { k: 'Sun', pos: V3(0, 0, 0), R: { value: SUN_R }, c: '#ffc27a' };
function build(tex) {
  const sky = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 32), mat(GL.sky, { uMap: { value: tex['milkyway.webp'] } }, { side: THREE.BackSide, depthWrite: false, depthTest: false })); sky.frustumCulled = false; sky.renderOrder = -10; scene.add(sky);

  { // Sharp stars over the panorama: more of them near the galactic plane, real spectral tints
    const n = 7000, p = new Float32Array(n * 3), c = new Float32Array(n * 4), tint = [[.62, .74, 1], [.8, .87, 1], [1, .98, .94], [1, .86, .66], [1, .7, .46]];
    let seed = 11; const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647;
    for (let i = 0; i < n; i++) {
      const l = rnd() * TAU, y = rnd() < .55 ? (rnd() + rnd() + rnd() - 1.5) * .38 : rnd() * 2 - 1, r = Math.sqrt(Math.max(0, 1 - y * y));
      p.set([r * Math.cos(l), y, r * Math.sin(l)], 3 * i);
      const m = Math.pow(rnd(), 9), t = tint[Math.floor(rnd() * 5)], k = .1 + m * 2.6; c.set([t[0] * k, t[1] * k, t[2] * k, 1.7 + m * 3.2], 4 * i);
    }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('aC', new THREE.BufferAttribute(c, 4));
    const pts = new THREE.Points(g, mat(GL.stars, { uPr: U.pr }, { ...glow, depthTest: false })); pts.frustumCulled = false; pts.renderOrder = -9; scene.add(pts);
  }

  sunMesh = new THREE.Mesh(ball, mat(GL.sun, { uMap: { value: tex['sun.webp'] }, uTime: U.time })); sunMesh.scale.setScalar(SUN_R); sunMesh.material.uniforms.uGain = U.sun; scene.add(sunMesh);
  corona = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), mat(GL.corona, { uTime: U.time, uSize: { value: SUN_R * 16 }, uSun: { value: 1 / 8 }, uGain: U.sun }, glow)); corona.renderOrder = 2; corona.frustumCulled = false; scene.add(corona);
  sunTrail = makeTrail('#ffad5c', .34, .8); sunTrail.uE.value = 0;

  for (const b of BODIES) { makeBody(b, tex); b.trail = makeTrail(b.c, .05 + b.r * .07, 1.15); }

  moon = { k: 'Moon', r: .13, bump: 4, map: 'moon.webp', a: 1.25 }; makeBody(moon, tex);

  { // Asteroid belt, 2.1 to 3.3 AU with the Kirkwood gaps left open
    const n = 5200, o = new Float32Array(n * 4);
    for (let i = 0; i < n;) { const a = 2.1 + Math.random() * 1.2; if ([2.5, 2.82, 2.95].some(g => Math.abs(a - g) < .025)) continue; o.set([a, Math.random() * TAU, (Math.random() + Math.random() - 1) * .13, spread(a) * (1 + (Math.random() - .5) * .06)], 4 * i++); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3)); g.setAttribute('aO', new THREE.BufferAttribute(o, 4));
    beltU = { uU: { value: frame.X }, uV: { value: frame.Y }, uW: { value: frame.Z }, uM: { value: 0 }, uExp: { value: .6 }, uPx: U.px, uPr: U.pr };
    const m = new THREE.Points(g, mat(GL.belt, beltU, glow)); m.frustumCulled = false; scene.add(m);
  }
  { // Dust
    const n = 520, p = new Float32Array(n * 6), e = new Float32Array(n * 2), br = new Float32Array(n * 2);
    for (let i = 0; i < n; i++) { const q = [Math.random(), Math.random(), Math.random()], b = .15 + Math.random() ** 3; p.set([...q, ...q], 6 * i); e[2 * i + 1] = 1; br[2 * i] = br[2 * i + 1] = b; }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('aEnd', new THREE.BufferAttribute(e, 1)); g.setAttribute('aB', new THREE.BufferAttribute(br, 1));
    dustU = { uShift: { value: V3() }, uStreak: { value: V3() }, uBox: { value: 260 }, uGain: { value: .35 } };
    const m = new THREE.LineSegments(g, mat(GL.dust, dustU, glow)); m.frustumCulled = false; scene.add(m);
  }
  // Start every planet where it really is today
  const cy = (Date.now() / 86400000 + 2440587.5 - 2451545) / 365.25;
  for (const b of BODIES) b.M = (((b.L - b.w) * rad + TAU * cy / b.T) % TAU + TAU) % TAU;
  moon.M = 1;
}

/* ---------- Motion ---------- */
const period = b => Math.pow(b.T, lerp(.6, 1, now.real));     // cinematic mode squeezes the outer planets' long years
function kepler(b, M, out) {
  let E = M + b.e * Math.sin(M); for (let i = 0; i < 6; i++) E -= (E - b.e * Math.sin(E) - M) / (1 - b.e * Math.cos(E));
  return out.set(0, 0, 0).addScaledVector(b.P, Math.cos(E) - b.e).addScaledVector(b.Q, Math.sin(E));
}
const upY = V3(0, 1, 0), tmp = V3(), tmp2 = V3();
function orbitBasis(b) {
  const O = b.O * rad, w = (b.w - b.O) * rad, i = b.i * rad, A = spread(b.a), [cO, sO, cw, sw, ci, si] = [Math.cos(O), Math.sin(O), Math.cos(w), Math.sin(w), Math.cos(i), Math.sin(i)];
  ecl(cO * cw - sO * sw * ci, sO * cw + cO * sw * ci, sw * si, b.P).multiplyScalar(A);
  ecl(-cO * sw - sO * cw * ci, -sO * sw + cO * cw * ci, cw * si, b.Q).multiplyScalar(A * Math.sqrt(1 - b.e * b.e));
  b.tiltG.quaternion.setFromUnitVectors(upY, ecl(Math.sin(b.tilt * rad) * .35, Math.sin(b.tilt * rad) * .937, Math.cos(b.tilt * rad), tmp).normalize());
}
function trailYears(b, T) {
  const turns = lerp(.96, 46, THREE.MathUtils.smoothstep(now.drift, .3, 5));   // at rest the trail is one plain orbit
  return Math.min(now.trail / Math.max(now.drift, .01), turns * T, 4000);
}
function step(dt) {
  const k = 1 - Math.exp(-dt * 3.2);
  for (const p in now) now[p] = Math.abs(S[p] - now[p]) < 1e-4 ? S[p] : lerp(now[p], S[p], k);
  setFrame(now.tilt);
  const go = S.playing ? hold : 0, dy = S.rate * dt * go; years += dy; clock += dt * go;      // time eases to a stop just above Earth
  U.time.value = clock; U.drift.value.copy(TRAVEL).multiplyScalar(now.drift);
  for (const b of BODIES) {
    orbitBasis(b); const T = period(b), n = TAU / T; b.M = (b.M + n * dy) % TAU; kepler(b, b.M, b.pos);
    b.R.value = b.r * now.size; b.mesh.scale.set(b.R.value, b.R.value * (b.obl || 1), b.R.value); if (b.air) b.air.scale.setScalar(b.R.value * 1.13); if (b.ring) b.ring.scale.setScalar(b.R.value);
    b.mesh.rotation.y = clock * b.spin;
    const t = b.trail; t.uP.value = b.P; t.uQ.value = b.Q; t.uE.value = b.e; t.uM.value = b.M; t.uN.value = n; t.uLen.value = trailYears(b, T); t.uWidth.value = (.05 + b.r * .07) * (.6 + .4 * now.size);
    t.uFocus.value = lerp(t.uFocus.value, focus === 'Sun' || focus === b.k || (focus === 'Moon' && b.k === 'Earth') ? 1 : .45, k);
  }
  const E = BODIES[2]; E.u.uCloud.value = clock * .0016;
  moon.M = (moon.M + dy * TAU / .2) % TAU; moon.R.value = moon.r * now.size;
  moon.pos.copy(E.pos).add(ecl(Math.cos(moon.M), Math.sin(moon.M), Math.sin(moon.M) * .09, tmp).multiplyScalar(moon.a * (.4 + .6 * now.size)));
  moon.mesh.scale.setScalar(moon.R.value); moon.tiltG.quaternion.setFromUnitVectors(upY, frame.Z); moon.mesh.rotation.y = moon.M;
  sunTrail.uLen.value = now.trail / Math.max(now.drift, .01); sunTrail.uGain.value = .8 * Math.min(1, now.drift / 3);
  sunMesh.quaternion.setFromUnitVectors(upY, frame.Z); sunMesh.rotateY(clock * .02);
  beltU.uM.value += dy; beltU.uExp.value = lerp(.6, 1, now.real);
  dustU.uShift.value.addScaledVector(TRAVEL, -now.drift * dy); for (const a of ['z']) dustU.uShift.value[a] %= 260;
  dustU.uStreak.value.copy(TRAVEL).multiplyScalar(-Math.max(.25, S.playing ? now.drift * S.rate * .5 : .25)); dustU.uGain.value = .3 * Math.min(1, now.drift / 6);
}

/* ---------- Camera ---------- */
const bodyOf = k => k === 'Sun' ? sunBody : k === 'Moon' ? moon : BODIES.find(b => b.k === k);
const SHOTS = {                                   // offsets from the Sun
  Helix: { o: [-56, 27, -50], t: [4, -2, 15] }, Front: { o: [-16, 12, -150], t: [0, 0, 0] },
  Chase: { o: [22, 26, 150], t: [0, 0, -10] }, Side: { o: [-215, 14, 62], t: [0, 0, 62] }, Top: { o: [-6, 190, 40], t: [0, 0, 40] }
};
const fit = () => Math.max(1, 1.25 / camera.aspect) ** .8;
const tgt = V3(), lastPos = V3(), tgtOff = V3();      // tgt = body + tgtOff
function flyTo(off, toOff, secs = 2.6) {
  fly = { t: 0, secs, from: camera.position.clone().sub(controls.target), fromT: controls.target.clone().sub(bodyOf(focus).pos), to: off.clone(), toT: toOff.clone() };
}
function goShot(name) {
  shot = name; focus = 'Sun'; lastPos.copy(sunBody.pos); const s = SHOTS[name]; controls.minDistance = SUN_R * 1.7;
  flyTo(V3(...s.o).sub(V3(...s.t)).multiplyScalar(fit()), V3(...s.t)); sync();
}
function goBody(name) {
  const b = bodyOf(name); focus = name; shot = ''; lastPos.copy(b.pos); controls.minDistance = b.R.value * (name === 'Earth' ? 1.4 : 1.5);
  const R = b.R.value, s = tmp.copy(b.pos).negate().normalize(), side = tmp2.crossVectors(s, frame.Z).normalize();
  const off = name === 'Sun' ? V3(-6, 2.5, -9) : s.clone().multiplyScalar(.5).addScaledVector(side, .8).addScaledVector(frame.Z, name === 'Saturn' ? .42 : .22).normalize().multiplyScalar(R * (name === 'Saturn' ? 8.5 : 5.4) * fit());
  flyTo(off, V3(0, 0, 0), 3); sync();
}
controls.addEventListener('start', () => { fly = null; if (shot) { shot = ''; sync(); } });
const up = V3(0, 1, 0), spinQ = new THREE.Quaternion();
let lastDir = null;
function moveCamera(dt) {
  const b = bodyOf(focus);
  // Level the horizon to the orbits up close, to the galaxy in the wide shots
  const low = focus === 'Earth' && hold < .5;                             // near Earth, north is up, as on a map
  up.lerp(low ? tmp.copy(upY).applyQuaternion(b.tiltG.quaternion) : focus === 'Sun' ? upY : frame.Z, 1 - Math.exp(-dt * 2.2)).normalize(); camera.up.copy(up);
  controls._quat.setFromUnitVectors(up, upY); controls._quatInverse.copy(controls._quat).invert();
  // Swing round with the planet, so the lit side stays in view as it orbits
  const host = focus === 'Moon' ? BODIES[2] : b, dir = focus === 'Sun' ? null : host.pos.clone().normalize();
  if (dir && lastDir && lastDir.k === focus) {
    spinQ.setFromUnitVectors(lastDir.d, dir); camera.position.sub(controls.target).applyQuaternion(spinQ).add(controls.target);
    if (fly) { fly.to.applyQuaternion(spinQ); fly.from.applyQuaternion(spinQ); }
  }
  lastDir = dir && { k: focus, d: dir }; tmp.copy(b.pos).sub(lastPos); camera.position.add(tmp); controls.target.add(tmp); lastPos.copy(b.pos);
  if (fly) {
    fly.t = Math.min(1, fly.t + dt / fly.secs); const k = ease(fly.t), L = Math.exp(lerp(Math.log(fly.from.length()), Math.log(fly.to.length()), k));
    controls.target.copy(b.pos).add(tgt.lerpVectors(fly.fromT, fly.toT, Math.min(1, k * 1.15)));
    tmp.copy(fly.from).normalize().lerp(tmp2.copy(fly.to).normalize(), k); if (tmp.lengthSq() < .02) tmp.y += .3;
    camera.position.copy(controls.target).addScaledVector(tmp.normalize(), L); if (fly.t === 1) fly = null;
  }
  controls.autoRotate = !fly && S.playing && hold > .9 && $('orbit').checked; controls.update(dt);
}

/* ---------- Down to Earth ---------- */
const turn = new THREE.Quaternion();
function overEarth() {
  const E = BODIES[2], near = focus === 'Earth', d = near ? camera.position.distanceTo(E.pos) / E.R.value : 99;
  hold = near && !fly ? THREE.MathUtils.smoothstep(d, 2.3, 3.6) : 1;
  turn.copy(E.tiltG.quaternion).multiply(E.mesh.quaternion);
  const p = camera.position.clone().sub(E.pos).normalize().applyQuaternion(turn.clone().invert());
  const lat = Math.asin(THREE.MathUtils.clamp(p.y, -1, 1)) / rad, lng = Math.atan2(-p.z, p.x) / rad;
  approach(near && !clean, { lat, lng, dist: d, h: H, fov: camera.fov }, (la, ln, dist) => {
    fly = null; const c = Math.cos(la * rad);              // come back up over wherever the map was left
    camera.position.set(c * Math.cos(ln * rad), Math.sin(la * rad), -c * Math.sin(ln * rad)).applyQuaternion(turn).multiplyScalar(dist * E.R.value).add(E.pos); controls.target.copy(E.pos);
  });
}

/* ---------- Labels ---------- */
const names = ['Sun', ...BODIES.map(b => b.k)], labels = {};
for (const n of names) { const b = document.createElement('button'); b.textContent = n; b.tabIndex = -1; b.onclick = () => goBody(n); $('labels').append(b); labels[n] = b; }
function drawLabels(w, h) {
  const placed = [], camD = n => camera.position.distanceTo(bodyOf(n).pos);
  for (const n of [...names].sort((a, b) => camD(a) - camD(b))) {
    const b = bodyOf(n), el = labels[n], p = tmp.copy(b.pos).project(camera), d = camD(n), r = b.R.value / (d * U.px.value);
    const x = (p.x + 1) / 2 * w, y = (1 - p.y) / 2 * h + Math.min(r, h) + 4;
    let ok = $('names').checked && !clean && p.z < 1 && n !== focus && x > 30 && x < w - 30 && y > 0 && y < h - footH && !(x < 440 && y < 125) && !placed.some(q => Math.abs(q[0] - x) < 58 && Math.abs(q[1] - y) < 22);
    if (ok) for (const m of ['Sun', focus]) if (m !== n && ok) {           // hidden behind something?
      const c = bodyOf(m), v = tmp2.copy(b.pos).sub(camera.position).normalize(), along = tmp.copy(c.pos).sub(camera.position).dot(v);
      if (along > 0 && along < d && tmp.copy(camera.position).addScaledVector(v, along).distanceTo(c.pos) < c.R.value * 1.15) ok = false;
    }
    el.style.visibility = ok ? 'visible' : 'hidden'; if (ok) { placed.push([x, y]); el.style.transform = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px) translateX(-50%)`; }
  }
}

/* ---------- Interface ---------- */
const fmt = (n, d = 0) => n.toLocaleString('en-US', { maximumFractionDigits: d, minimumFractionDigits: d });
for (const n of ['Sun', 'Mercury', 'Venus', 'Earth', 'Moon', 'Mars', 'Jupiter', 'Saturn', 'Uranus', 'Neptune', 'Pluto']) {
  const b = document.createElement('button'), i = document.createElement('i'); b.dataset.k = n;
  i.style.backgroundImage = `url(${url('tex/' + (n === 'Earth' ? 'earth.jpg' : n.toLowerCase() + '.webp'))})`; b.append(i, n); $('bodies').append(b);
}
for (const n in SHOTS) { const b = document.createElement('button'); b.textContent = n; b.dataset.k = n; b.onclick = () => goShot(n); $('shots').append(b); }
/* Planet carousel: swipe, drag, wheel, arrows or tap. Whatever settles in the middle is where the camera goes */
const reel = { at: '', touched: false, timer: 0, el: $('bodies'), items: [...$('bodies').children] };
reel.centre = () => { const x = reel.el.scrollLeft + reel.el.clientWidth / 2; return reel.items.reduce((a, b) => Math.abs(b.offsetLeft + b.offsetWidth / 2 - x) < Math.abs(a.offsetLeft + a.offsetWidth / 2 - x) ? b : a); };
reel.mark = b => {
  for (const c of reel.items) { c.classList.toggle('mid', c === b); c.setAttribute('aria-pressed', c === b); }
  $('prev').disabled = b === reel.items[0]; $('next').disabled = b === reel.items.at(-1);
};
reel.show = (name, smooth = true) => {
  const b = reel.items.find(c => c.dataset.k === name); reel.at = name; reel.touched = false; reel.mark(b);
  reel.el.scrollTo({ left: b.offsetLeft + b.offsetWidth / 2 - reel.el.clientWidth / 2, behavior: smooth && !matchMedia('(prefers-reduced-motion: reduce)').matches ? 'smooth' : 'instant' });
};
reel.settle = () => { if (!reel.touched || drag) return; const n = reel.centre().dataset.k; reel.touched = false; if (n !== focus) goBody(n); else reel.show(n); };
reel.step = d => { const b = reel.items[reel.items.findIndex(c => c.dataset.k === reel.at) + d]; if (b) goBody(b.dataset.k); };
let drag = null, dragged = false, wheeled = 0;
reel.el.addEventListener('scroll', () => { if (reel.touched) reel.mark(reel.centre()); clearTimeout(reel.timer); reel.timer = setTimeout(reel.settle, 160); });
reel.el.addEventListener('touchstart', () => reel.touched = true, { passive: true });
reel.el.addEventListener('wheel', e => {
  if (Math.abs(e.deltaX) > Math.abs(e.deltaY)) { reel.touched = true; return; }        // trackpads scroll it directly
  e.preventDefault(); if (e.timeStamp - wheeled > 260 && e.deltaY) { wheeled = e.timeStamp; reel.step(Math.sign(e.deltaY)); }
}, { passive: false });
reel.el.addEventListener('pointerdown', e => { dragged = false; if (e.pointerType === 'mouse' && e.button === 0) drag = { x: e.clientX, left: reel.el.scrollLeft }; });
addEventListener('pointermove', e => {
  if (!drag) return; const dx = e.clientX - drag.x; if (!dragged && Math.abs(dx) < 5) return;
  dragged = reel.touched = true; reel.el.classList.add('drag'); reel.el.scrollLeft = drag.left - dx;
});
for (const t of ['pointerup', 'pointercancel']) addEventListener(t, () => {
  if (!drag) return; drag = null; if (!dragged) return;
  const n = reel.centre().dataset.k; reel.el.classList.remove('drag'); reel.touched = false; if (n !== focus) goBody(n); else reel.show(n);
});
reel.el.addEventListener('click', e => { const b = e.target.closest('button'); if (b && !(dragged && e.detail)) goBody(b.dataset.k); });
$('prev').onclick = () => reel.step(-1); $('next').onclick = () => reel.step(1);
const reelSize = new ResizeObserver(() => reel.show(reel.at || focus, false)); reelSize.observe(reel.el);

function sync() {
  if (reel.at !== focus) reel.show(focus);
  for (const b of $('shots').children) b.setAttribute('aria-pressed', b.dataset.k === shot);
  const b = bodyOf(focus);
  if (focus === 'Sun') $('fact').textContent = `The Sun carries everything along at about ${GALAXY_KMS} km/s, so each orbit is drawn out into a helix.`;
  else if (focus === 'Moon') $('fact').textContent = 'Moon: circles Earth at about 1 km/s while both ride the same helix.';
  else $('fact').textContent = `${b.k}: orbits at ${b.v} km/s, one lap in ${b.T < 1.5 ? fmt(b.T * 365.25) + ' days' : fmt(b.T, 1) + ' years'}. In that lap it travels ${fmt(GALAXY_KMS / b.v, 1)} times farther forward than around.`;
  $('play').textContent = S.playing ? 'Pause' : 'Play';
  $('driftV').textContent = S.drift < .3 ? 'off: plain orbits' : fmt(S.drift);
  const stretch = 48.5 * spread(1) / Math.max(S.drift, .01);
  $('note').textContent = (S.drift < .3 ? 'With no forward motion the helix closes into ordinary orbits. ' : `Earth's real helix is about ${fmt(stretch)} times more stretched than this. `) + 'Sizes and distances are compressed to fit one frame.';
  $('rateV').textContent = fmt(S.rate / DAY);
  $('trailV').textContent = fmt(S.trail); $('sizeV').textContent = fmt(S.size, 1) + '×'; $('glowV').textContent = fmt(S.glow * 100) + '%'; $('expoV').textContent = (S.expo >= 1 ? '+' : '') + fmt(Math.log2(S.expo), 1) + ' EV';
  $('tiltN').textContent = S.tilt ? 'Orbits lean as they really do: about 60° to the direction of travel.' : 'Orbits square to travel, as in the viral videos. Striking, but not how it is.';
}
const slide = (id, get) => $(id).addEventListener('input', e => { get(+e.target.value); sync(); });
slide('drift', v => S.drift = v); slide('rate', v => S.rate = v * DAY); slide('trail', v => S.trail = v); slide('size', v => S.size = v); slide('glow', v => S.glow = v); slide('expo', v => S.expo = 2 ** v);
$('tilt').onchange = e => { S.tilt = +e.target.checked; sync(); }; $('real').onchange = e => { S.real = +e.target.checked; sync(); };
$('play').onclick = () => { S.playing = !S.playing; sync(); };
$('adjust').onclick = () => { const o = document.body.classList.toggle('open'); $('adjust').setAttribute('aria-expanded', o); $('adjust').textContent = o ? 'Close' : 'Adjust'; resize(); };
$('aspect').onchange = resize;
$('reset').onclick = () => {
  Object.assign(S, { drift: 12, rate: 36 * DAY, trail: 420, size: 1, glow: 1, expo: 1, tilt: 1, real: 0 });
  Object.assign($('drift'), { value: 12 }); $('rate').value = 36; $('trail').value = 420; $('size').value = 1; $('glow').value = 1; $('expo').value = 0; $('tilt').checked = true; $('real').checked = false; goShot('Helix');
};
function setClean(v) { clean = v; document.body.classList.toggle('clean', v); if (v) { $('hint').classList.add('on'); setTimeout(() => $('hint').classList.remove('on'), 2200); } resize(); }
$('hide').onclick = () => setClean(true);
let down = null;
canvas.addEventListener('pointerdown', e => down = [e.clientX, e.clientY]);
canvas.addEventListener('pointerup', e => {                               // a tap picks the nearest body; a drag does not
  if (!down || Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 6) return;
  if (clean) return setClean(false);
  const r = canvas.getBoundingClientRect(); let best = null, bd = 26;
  for (const n of [...names, 'Moon']) { const b = bodyOf(n), p = tmp.copy(b.pos).project(camera); if (p.z > 1) continue; const d = Math.hypot((p.x + 1) / 2 * r.width - (e.clientX - r.left), (1 - p.y) / 2 * r.height - (e.clientY - r.top)) - b.R.value / (camera.position.distanceTo(b.pos) * U.px.value); if (d < bd) { bd = d; best = n; } }
  if (best) goBody(best);
});
addEventListener('keydown', e => {
  if (ground.open && e.key === 'Escape' && !e.defaultPrevented) return ground.close();
  if (e.ctrlKey || e.metaKey || e.altKey || ground.open || /SELECT/.test(e.target.tagName) || e.target.type === 'text' || e.target.type === 'range') return;
  if (e.key === ' ') { if (e.target.tagName === 'BUTTON' || e.target.type === 'checkbox') return; e.preventDefault(); $('play').click(); }
  else if (e.key.toLowerCase() === 'h') setClean(!clean); else if (e.key === 'Escape' && clean) setClean(false);
  else if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') { e.preventDefault(); reel.step(e.key === 'ArrowLeft' ? -1 : 1); }
  else if (/^\d$/.test(e.key)) goBody(names[+e.key]);
});

/* ---------- Size and quality ---------- */
let footH = 170;
let quality = Math.min(devicePixelRatio || 1, 2), W = 1, H = 1;
function resize() {
  footH = clean ? 0 : document.querySelector('footer').offsetHeight - 24;
  const bw = stage.clientWidth, bh = stage.clientHeight, a = +$('aspect').value; W = bw; H = bh;
  if (a) { if (bw / bh > a) W = bh * a; else H = bw / a; }
  W = Math.max(2, Math.round(W)); H = Math.max(2, Math.round(H));
  $('frame').style.width = W + 'px'; $('frame').style.height = H + 'px';
  renderer.setPixelRatio(quality); renderer.setSize(W, H); composer.setPixelRatio(quality); composer.setSize(W, H);
  camera.aspect = W / H; camera.fov = camera.aspect < 1 ? 50 : 40;
  if (document.body.classList.contains('open') && !clean) { const phone = bw <= 700; camera.setViewOffset(W, H, phone ? 0 : 150, phone ? H * .2 : 0, W, H); } else camera.clearViewOffset();   // keep the subject clear of the panel
  camera.updateProjectionMatrix();
  U.px.value = 2 * Math.tan(camera.fov * rad / 2) / H; U.pr.value = quality; ground.resize();
}
const sizer = new ResizeObserver(resize); sizer.observe(stage);

let last = 0, slow = 0, seen = 0;
function render(ms) {
  requestAnimationFrame(render);
  const raw = (ms - last) / 1000; last = ms; const dt = Math.min(raw, .05);
  if (raw < .5 && ++seen > 40) { slow = lerp(slow, raw, .04); if (slow > 1 / 34 && quality > .8) { quality = Math.max(.75, quality * .82); slow = 0; seen = 0; resize(); } }   // drop resolution, never frames
  draw(dt);
}
function draw(dt) {
  if (ground.open) return;                                   // the map covers the view, so rest the GPU
  step(dt); moveCamera(dt); camera.updateMatrixWorld(); overEarth();
  const near = THREE.MathUtils.clamp(camera.position.distanceTo(controls.target) * .02, .01, .5); if (Math.abs(near - camera.near) > near * .1) { camera.near = near; camera.updateProjectionMatrix(); }
  U.sun.value = lerp(1, .42, THREE.MathUtils.smoothstep(SUN_R / camera.position.length(), .04, .3));   // the iris closes as the Sun fills the frame
  bloom.strength = .34 * S.glow; renderer.toneMappingExposure = S.expo; lens.uniforms.uTime.value = clock;
  composer.render(dt); drawLabels(W, H);
}

try {
  const list = Object.keys(FILES), tex = Object.fromEntries(await Promise.all(list.map(async n => [n, await loadTex(n)])));
  build(tex); resize(); step(0);
  const s = SHOTS.Helix; controls.target.set(...s.t); camera.position.set(...s.t).add(V3(...s.o).sub(V3(...s.t)).multiplyScalar(fit() * 1.7)).add(V3(0, 30, 0)); goShot('Helix'); if (!S.playing) fly.secs = .01;
  draw(0); document.body.classList.add('ready'); requestAnimationFrame(t => { last = t; render(t); });
  window.helix = { ground, S, now, goBody, goShot, draw, camera, controls, bodyOf };   // for scripting shots from the console
} catch (e) { console.error(e); $('load').querySelector('p').textContent = 'The planet maps did not load. Reload to try again.'; }
