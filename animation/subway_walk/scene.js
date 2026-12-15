// Subway Walk — 20s 3D shot, visuals only.
// A man with a triangular face and a long neck walks confidently through a
// subway station. Low-profile camera throughout; a brand-new angle every 3s,
// each shot speed-ramped (fast -> slow-mo -> fast into the cut); the camera never rests.
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

const params = new URLSearchParams(location.search);
const W = +params.get('w') || 1920;
const H = +params.get('h') || 1080;
const LIVE = params.has('live');

// ------------------------------------------------------------------ helpers
const clamp01 = (x) => Math.min(1, Math.max(0, x));
const smooth = (a, b, x) => { const t = clamp01((x - a) / (b - a)); return t * t * (3 - 2 * t); };
const lerp = (a, b, t) => a + (b - a) * t;
const ease = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
const deg = Math.PI / 180;
// deterministic random
let seed = 1337;
const rand = () => { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; };

// ------------------------------------------------------------------ timeline / speed ramp
export const DURATION = 20;
const CUTS = [0, 3, 6, 9, 12, 15, 18, 20];
const LAST = CUTS.length - 2;
function shotIndex(tr) {
  for (let i = LAST; i >= 0; i--) if (tr >= CUTS[i]) return i;
  return 0;
}
// playback speed of the world (1 = real time) as a function of output time
function speedAt(tr) {
  const i = shotIndex(Math.min(tr, DURATION - 1e-6));
  const u = (tr - CUTS[i]) / (CUTS[i + 1] - CUTS[i]);
  const HI = 2.4, LO = 0.26;
  const rampIn = smooth(0.07, 0.33, u);
  const rampOut = i === LAST ? 0 : smooth(0.64, 0.95, u); // last shot ends in hero slow-mo
  return HI + (LO - HI) * rampIn * (1 - rampOut);
}
const TABLE_HZ = 2000;
const TN = DURATION * TABLE_HZ + 2;
const sceneTab = new Float64Array(TN);
for (let k = 1; k < TN; k++) {
  const a = (k - 1) / TABLE_HZ, b = Math.min(DURATION, k / TABLE_HZ);
  sceneTab[k] = sceneTab[k - 1] + 0.5 * (speedAt(a) + speedAt(b)) / TABLE_HZ;
}
function sceneTime(tr) {
  const f = Math.max(0, tr) * TABLE_HZ;
  const k = Math.min(TN - 2, Math.floor(f));
  return lerp(sceneTab[k], sceneTab[k + 1], f - k);
}

const WALK_SPEED = 1.45; // m/s, scene time
const manX = (st) => WALK_SPEED * st;

// ------------------------------------------------------------------ renderer
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1);
renderer.setSize(W, H);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 0.82;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
const FOG = 0x081013;
scene.background = new THREE.Color(FOG);
scene.fog = new THREE.FogExp2(FOG, 0.034);
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
scene.environmentIntensity = 0.22;

const camera = new THREE.PerspectiveCamera(40, W / H, 0.02, 220);

// ------------------------------------------------------------------ procedural textures
function canvasTex(w, h, draw, repeat = [1, 1], srgb = true) {
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.repeat.set(repeat[0], repeat[1]);
  t.anisotropy = 8;
  if (srgb) t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

function wallTiles(ctx, w, h) {
  const cols = 6, rows = 12, tw = w / cols, th = h / rows, g = 5;
  ctx.fillStyle = '#5c6964'; ctx.fillRect(0, 0, w, h);
  for (let r = 0; r < rows; r++) {
    for (let c = -1; c <= cols; c++) {
      const x = c * tw + (r % 2 ? tw / 2 : 0), y = r * th;
      const v = 205 + rand() * 30;
      ctx.fillStyle = `rgb(${v - 8},${v + 2},${v - 2})`;
      ctx.fillRect(x + g / 2, y + g / 2, tw - g, th - g);
      const gr = ctx.createLinearGradient(0, y, 0, y + th);
      gr.addColorStop(0, 'rgba(255,255,255,0.18)'); gr.addColorStop(1, 'rgba(0,0,0,0.10)');
      ctx.fillStyle = gr; ctx.fillRect(x + g / 2, y + g / 2, tw - g, th - g);
    }
  }
  for (let i = 0; i < 900; i++) { // grime
    ctx.fillStyle = `rgba(40,45,40,${rand() * 0.06})`;
    ctx.fillRect(rand() * w, rand() * h, 2 + rand() * 6, 2 + rand() * 6);
  }
}

function floorTiles(ctx, w, h) {
  ctx.fillStyle = '#5f6664'; ctx.fillRect(0, 0, w, h);
  for (let i = 0; i < 26000; i++) { // terrazzo speckle
    const v = rand();
    ctx.fillStyle = v < 0.5 ? `rgba(30,34,34,${0.25 + rand() * 0.4})` : v < 0.85 ? `rgba(190,196,192,${0.2 + rand() * 0.4})` : `rgba(120,90,70,${0.3})`;
    const s = 1 + rand() * 3.5;
    ctx.fillRect(rand() * w, rand() * h, s, s);
  }
  ctx.strokeStyle = 'rgba(20,22,22,0.85)'; ctx.lineWidth = 4;
  for (let i = 0; i <= 2; i++) {
    ctx.beginPath(); ctx.moveTo(i * w / 2, 0); ctx.lineTo(i * w / 2, h); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(0, i * h / 2); ctx.lineTo(w, i * h / 2); ctx.stroke();
  }
}

function tactile(ctx, w, h) {
  ctx.fillStyle = '#d8a514'; ctx.fillRect(0, 0, w, h);
  for (let y = 8; y < h; y += 16) for (let x = 8; x < w; x += 16) {
    ctx.fillStyle = '#f0c232'; ctx.beginPath(); ctx.arc(x, y, 4.5, 0, 7); ctx.fill();
    ctx.fillStyle = 'rgba(0,0,0,0.25)'; ctx.beginPath(); ctx.arc(x + 1.5, y + 1.5, 4.5, 0, 7); ctx.fill();
  }
}

function posterTex(k) {
  const palettes = [
    ['#ff5a36', '#1d1a3a', '#ffd23f'], ['#18c3a6', '#0e1b2c', '#f2f2f2'],
    ['#7b5cff', '#ff7bd0', '#0c0c18'], ['#ffb000', '#132a13', '#ececec'],
    ['#ff3864', '#2de2e6', '#261447'],
  ];
  const p = palettes[k % palettes.length];
  return canvasTex(512, 300, (ctx, w, h) => {
    const g = ctx.createLinearGradient(0, 0, w, h);
    g.addColorStop(0, p[0]); g.addColorStop(1, p[1]);
    ctx.fillStyle = g; ctx.fillRect(0, 0, w, h);
    ctx.fillStyle = p[2];
    if (k % 2) { ctx.beginPath(); ctx.arc(w * 0.68, h * 0.45, h * 0.32, 0, 7); ctx.fill(); }
    else { ctx.beginPath(); ctx.moveTo(w * 0.5, h * 0.12); ctx.lineTo(w * 0.86, h * 0.84); ctx.lineTo(w * 0.14, h * 0.84); ctx.fill(); }
    ctx.fillStyle = 'rgba(255,255,255,0.9)';
    ctx.fillRect(30, 30, 170, 26); ctx.fillRect(30, 66, 110, 14);
    ctx.fillStyle = 'rgba(255,255,255,0.55)';
    for (let i = 0; i < 3; i++) ctx.fillRect(30, h - 70 + i * 16, 140 - i * 30, 8);
  });
}

function signTex(text, color) {
  return canvasTex(1024, 160, (ctx, w, h) => {
    ctx.fillStyle = '#0d0f10'; ctx.fillRect(0, 0, w, h);
    ctx.fillStyle = color; ctx.font = 'bold 92px Helvetica, Arial, sans-serif';
    ctx.textBaseline = 'middle'; ctx.fillText(text, 48, h / 2 + 4);
  });
}

function trainWindowTex() {
  return canvasTex(1024, 128, (ctx, w, h) => {
    ctx.fillStyle = '#0b0d0e'; ctx.fillRect(0, 0, w, h);
    const wins = [[40, 150], [210, 60], [300, 150], [470, 60], [560, 150], [730, 60], [820, 150]];
    wins.forEach(([x, ww], idx) => {
      const door = idx % 2 === 1;
      const g = ctx.createLinearGradient(0, 10, 0, h - 10);
      g.addColorStop(0, '#fff2c8'); g.addColorStop(1, '#ffc970');
      ctx.fillStyle = g;
      ctx.fillRect(x, door ? 8 : 16, ww, door ? h - 16 : h - 40);
      ctx.fillStyle = 'rgba(30,25,20,0.55)'; // silhouettes of passengers
      if (!door && idx % 3 === 0) { ctx.fillRect(x + 30, 50, 22, 60); ctx.beginPath(); ctx.arc(x + 41, 42, 11, 0, 7); ctx.fill(); }
    });
  });
}

// ------------------------------------------------------------------ materials
const mStd = (o) => new THREE.MeshStandardMaterial(o);
const X0 = -45, X1 = 115, LEN = X1 - X0, XC = (X0 + X1) / 2;
const PLAT_Z0 = -4, WALL_Z = 4, CEIL_Y = 4.6, TRACK_Y = -1.25, FAR_Z = -9.6;

const wallMat = mStd({ map: canvasTex(1024, 1024, wallTiles, [LEN / 1.8, 4.6 / 1.8]), roughness: 0.32 });
const farWallMat = mStd({ map: canvasTex(1024, 1024, wallTiles, [LEN / 1.8, 6 / 1.8]), roughness: 0.4, color: 0x8a948f });
const floorMat = mStd({ map: canvasTex(1024, 1024, floorTiles, [LEN / 1.2, 8 / 1.2]), roughness: 0.28, metalness: 0.05 });
const darkMat = mStd({ color: 0x15191a, roughness: 0.85 });
const steelMat = mStd({ color: 0x8b9396, roughness: 0.35, metalness: 0.85 });
const columnMat = mStd({ color: 0x1f4b47, roughness: 0.45, metalness: 0.3 });
const bandMat = mStd({ color: 0x0f7f78, roughness: 0.4 });
const tubeMat = new THREE.MeshBasicMaterial({ color: new THREE.Color(0xe8fbff).multiplyScalar(3.2) });

function box(w, h, d, mat, x, y, z, opts = {}) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat);
  m.position.set(x, y, z);
  m.receiveShadow = opts.receive !== false;
  m.castShadow = !!opts.cast;
  scene.add(m);
  return m;
}

// ------------------------------------------------------------------ station
function buildStation() {
  // platform floor
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(LEN, WALL_Z - PLAT_Z0), floorMat);
  floor.rotation.x = -Math.PI / 2;
  floor.position.set(XC, 0, (WALL_Z + PLAT_Z0) / 2);
  floor.receiveShadow = true;
  scene.add(floor);
  // tactile strip + white edge
  const strip = new THREE.Mesh(new THREE.PlaneGeometry(LEN, 0.55), mStd({ map: canvasTex(64, 64, tactile, [LEN / 0.25, 0.55 / 0.25]), roughness: 0.6 }));
  strip.rotation.x = -Math.PI / 2; strip.position.set(XC, 0.003, PLAT_Z0 + 0.45); strip.receiveShadow = true; scene.add(strip);
  box(LEN, 0.06, 0.16, mStd({ color: 0xd9d9d2, roughness: 0.5 }), XC, -0.025, PLAT_Z0 + 0.08);
  // platform face down to track
  box(LEN, -TRACK_Y, 0.2, darkMat, XC, TRACK_Y / 2, PLAT_Z0 - 0.1);
  // trackbed
  const bed = new THREE.Mesh(new THREE.PlaneGeometry(LEN, PLAT_Z0 - FAR_Z), mStd({ color: 0x1d1c1a, roughness: 0.95 }));
  bed.rotation.x = -Math.PI / 2; bed.position.set(XC, TRACK_Y, (PLAT_Z0 + FAR_Z) / 2); bed.receiveShadow = true; scene.add(bed);
  for (const z of [-6.0 - 0.72, -6.0 + 0.72]) box(LEN, 0.15, 0.08, steelMat, XC, TRACK_Y + 0.2, z);
  const sleepers = new THREE.InstancedMesh(new THREE.BoxGeometry(0.24, 0.12, 2.5), mStd({ color: 0x2b2622, roughness: 0.9 }), Math.ceil(LEN / 0.7));
  const mm = new THREE.Matrix4();
  for (let i = 0; i < sleepers.count; i++) { mm.makeTranslation(X0 + i * 0.7, TRACK_Y + 0.07, -6.0); sleepers.setMatrixAt(i, mm); }
  sleepers.receiveShadow = true; scene.add(sleepers);
  // walls
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(LEN, CEIL_Y), wallMat);
  wall.position.set(XC, CEIL_Y / 2, WALL_Z); wall.rotation.y = Math.PI; wall.receiveShadow = true; scene.add(wall);
  const far = new THREE.Mesh(new THREE.PlaneGeometry(LEN, CEIL_Y - TRACK_Y), farWallMat);
  far.position.set(XC, (CEIL_Y + TRACK_Y) / 2, FAR_Z); far.receiveShadow = true; scene.add(far);
  box(LEN, 0.32, 0.04, bandMat, XC, 2.55, WALL_Z - 0.02);
  box(LEN, 0.32, 0.04, bandMat, XC, 2.3, FAR_Z + 0.02);
  box(LEN, 0.22, 0.06, darkMat, XC, 0.11, WALL_Z - 0.03); // skirting
  // ceiling + beams
  const ceil = new THREE.Mesh(new THREE.PlaneGeometry(LEN, WALL_Z - FAR_Z), mStd({ color: 0x23292a, roughness: 0.9 }));
  ceil.rotation.x = Math.PI / 2; ceil.position.set(XC, CEIL_Y, (WALL_Z + FAR_Z) / 2); scene.add(ceil);
  for (let x = X0; x < X1; x += 3.5) box(0.25, 0.35, WALL_Z - FAR_Z, darkMat, x, CEIL_Y - 0.17, (WALL_Z + FAR_Z) / 2);
  // fluorescent tube runs (instanced) — over platform and over tracks
  const runs = [[0.4, 3.95], [-1.6, 3.95], [-6.0, 4.2]];
  const nPer = Math.floor(LEN / 3.0);
  const tubes = new THREE.InstancedMesh(new THREE.BoxGeometry(2.3, 0.06, 0.12), tubeMat, nPer * runs.length);
  const housings = new THREE.InstancedMesh(new THREE.BoxGeometry(2.45, 0.1, 0.26), darkMat, nPer * runs.length);
  let k = 0;
  for (const [z, y] of runs) for (let i = 0; i < nPer; i++, k++) {
    mm.makeTranslation(X0 + 1.5 + i * 3.0, y, z); tubes.setMatrixAt(k, mm);
    mm.makeTranslation(X0 + 1.5 + i * 3.0, y + 0.07, z); housings.setMatrixAt(k, mm);
  }
  scene.add(tubes, housings);
  // columns, benches, posters, signs
  let pk = 0;
  for (let x = -40; x < 110; x += 7) {
    box(0.5, CEIL_Y, 0.5, columnMat, x, CEIL_Y / 2, 2.55, { cast: true });
    box(0.56, 0.12, 0.56, steelMat, x, 0.06, 2.55);
    box(0.56, 0.12, 0.56, steelMat, x, 2.9, 2.55);
    if (((x + 40) / 7) % 2 === 0) {
      box(1.8, 0.07, 0.45, mStd({ color: 0x9a6a3c, roughness: 0.5 }), x + 3.5, 0.46, 3.62, { cast: true });
      box(0.06, 0.44, 0.4, steelMat, x + 2.8, 0.22, 3.62); box(0.06, 0.44, 0.4, steelMat, x + 4.2, 0.22, 3.62);
    } else {
      const p = new THREE.Mesh(new THREE.PlaneGeometry(2.4, 1.4), mStd({ map: posterTex(pk++), roughness: 0.25, emissive: 0xffffff, emissiveIntensity: 0.0 }));
      p.material.emissiveMap = p.material.map; p.material.emissiveIntensity = 0.5;
      p.position.set(x + 3.5, 1.45, WALL_Z - 0.03); p.rotation.y = Math.PI; scene.add(p);
      box(2.55, 1.55, 0.03, steelMat, x + 3.5, 1.45, WALL_Z - 0.015);
    }
  }
  const signA = signTex('KESTREL ST  ·  PLATFORM 2  →', '#f4f4f4');
  const signB = signTex('EXIT  ↑', '#36e07a');
  for (let x = -25; x < 110; x += 21) {
    const s = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.38, 2.4), [darkMat, darkMat, darkMat, darkMat,
      new THREE.MeshBasicMaterial({ map: (x / 21) % 2 ? signB : signA, toneMapped: true }), darkMat]);
    s.material[4].color.setScalar(1.2);
    s.position.set(x, 3.35, -0.6); s.rotation.y = -Math.PI / 2; scene.add(s);
    box(0.03, 0.9, 0.03, steelMat, x, 4.1, -0.6 - 0.9); box(0.03, 0.9, 0.03, steelMat, x, 4.1, -0.6 + 0.9);
  }
  // lights
  scene.add(new THREE.HemisphereLight(0x7fbfbb, 0x1a1512, 0.32));
  for (let x = -21; x <= 63; x += 7) {
    const l = new THREE.PointLight(0xd8f2ff, 13, 14, 1.7);
    l.position.set(x + 1.5, 3.7, -0.2); scene.add(l);
  }
  for (let x = -21; x <= 63; x += 14) {
    const l = new THREE.PointLight(0x58d0c4, 7, 12, 1.7);
    l.position.set(x, 3.6, -6.5); scene.add(l);
  }
}

// ------------------------------------------------------------------ train
function buildTrain() {
  const train = new THREE.Group();
  const body = mStd({ color: 0x7d8588, roughness: 0.38, metalness: 0.8 });
  const winMat = new THREE.MeshStandardMaterial({ color: 0x111111, roughness: 0.15, metalness: 0.2 });
  const wt = trainWindowTex(); wt.wrapS = THREE.ClampToEdgeWrapping;
  winMat.emissiveMap = wt; winMat.emissive = new THREE.Color(0xffffff); winMat.emissiveIntensity = 1.6; winMat.map = wt;
  const stripeMat = mStd({ color: 0xd2401f, roughness: 0.4, metalness: 0.4 });
  const CAR = 18.0, GAP = 0.7;
  for (let c = 0; c < 6; c++) {
    const g = new THREE.Group();
    g.position.x = c * (CAR + GAP) + CAR / 2;
    const b = new THREE.Mesh(new THREE.BoxGeometry(CAR, 3.0, 2.9), body); b.position.y = 1.85; b.castShadow = b.receiveShadow = true; g.add(b);
    const roof = new THREE.Mesh(new THREE.CylinderGeometry(1.45, 1.45, CAR, 24, 1, false, 0, Math.PI), body);
    roof.rotation.z = Math.PI / 2; roof.scale.set(0.22, 1, 1); roof.position.y = 3.35; g.add(roof);
    const w = new THREE.Mesh(new THREE.PlaneGeometry(CAR - 0.8, 1.35), winMat); w.position.set(0, 2.15, 1.455); g.add(w);
    const s = new THREE.Mesh(new THREE.BoxGeometry(CAR, 0.16, 0.02), stripeMat); s.position.set(0, 1.25, 1.46); g.add(s);
    const u = new THREE.Mesh(new THREE.BoxGeometry(CAR - 1, 0.5, 2.4), darkMat); u.position.y = 0.3; g.add(u);
    train.add(g);
  }
  // cab front at -x
  const lampMat = new THREE.MeshBasicMaterial({ color: new THREE.Color(0xffffff).multiplyScalar(8) });
  for (const z of [-0.9, 0.9]) {
    const l = new THREE.Mesh(new THREE.CircleGeometry(0.13, 20), lampMat);
    l.position.set(-0.01, 1.0, z); l.rotation.y = -Math.PI / 2; train.add(l);
  }
  const cabWin = new THREE.Mesh(new THREE.PlaneGeometry(2.3, 1.1), winMat); cabWin.position.set(-0.01, 2.4, 0); cabWin.rotation.y = -Math.PI / 2; train.add(cabWin);
  const head = new THREE.SpotLight(0xffffff, 60, 40, 0.5, 0.6, 1.5); head.position.set(-0.2, 1.1, 0); head.target.position.set(-10, 0.5, 0);
  train.add(head, head.target);
  const glow = new THREE.PointLight(0xffb85a, 9, 8, 1.7); glow.position.set(30, 2.3, 2.4); train.add(glow);
  const glow2 = new THREE.PointLight(0xffb85a, 9, 8, 1.7); glow2.position.set(70, 2.3, 2.4); train.add(glow2);
  train.position.set(0, TRACK_Y + 0.0, -6.0);
  scene.add(train);
  return train;
}

// ------------------------------------------------------------------ the man
function triPrism(pts, depth, mat, bevel = 0.01) {
  const s = new THREE.Shape();
  s.moveTo(pts[0][0], pts[0][1]);
  for (let i = 1; i < pts.length; i++) s.lineTo(pts[i][0], pts[i][1]);
  s.closePath();
  const g = new THREE.ExtrudeGeometry(s, { depth, bevelEnabled: bevel > 0, bevelThickness: bevel, bevelSize: bevel, bevelSegments: 4, curveSegments: 4 });
  g.translate(0, 0, -depth / 2);
  g.computeVertexNormals();
  const m = new THREE.Mesh(g, mat);
  m.castShadow = true;
  return m;
}

function createMan() {
  const mat = (c, r = 0.6, m = 0) => mStd({ color: c, roughness: r, metalness: m });
  const skin = mat(0xb5795a, 0.48), jacket = mat(0xb3441b, 0.7), shirt = mat(0x111214, 0.85);
  const pants = mat(0x1a2131, 0.82), shoeM = mat(0xf1f0ea, 0.42), sole = mat(0x161616, 0.7);
  const hair = mat(0x15100c, 0.55), lens = mat(0x020202, 0.04, 1.0), dark = mat(0x3d1d18, 0.6);
  const cast = (o) => { o.traverse((c) => { if (c.isMesh) { c.castShadow = true; c.receiveShadow = true; } }); return o; };
  const capsule = (r, jointLen, m, extra = 0) => {
    const len = Math.max(0.01, jointLen - 2 * r + extra);
    const me = new THREE.Mesh(new THREE.CapsuleGeometry(r, len, 6, 16), m);
    me.position.y = -jointLen / 2;
    return me;
  };
  const A = 0.49, B = 0.49, ANK = 0.095;

  const root = new THREE.Group();
  const pelvis = new THREE.Group(); root.add(pelvis);
  const hipMesh = new THREE.Mesh(new THREE.CapsuleGeometry(0.115, 0.1, 6, 16), pants);
  hipMesh.rotation.x = Math.PI / 2; hipMesh.scale.set(0.9, 1, 0.9); hipMesh.position.y = 0.0; pelvis.add(hipMesh);

  const legs = [];
  for (const side of [-1, 1]) { // -1 left (-z), +1 right (+z)
    const hip = new THREE.Group(); hip.position.set(0, -0.04, 0.1 * side); pelvis.add(hip);
    const thigh = new THREE.Group(); thigh.rotation.order = 'XZY'; hip.add(thigh);
    thigh.add(capsule(0.082, A, pants, 0.12));
    const knee = new THREE.Group(); knee.position.y = -A; thigh.add(knee);
    knee.add(capsule(0.066, B, pants, 0.05));
    const ankle = new THREE.Group(); ankle.position.y = -B; knee.add(ankle);
    const shoe = new THREE.Mesh(new THREE.CapsuleGeometry(0.058, 0.17, 6, 14), shoeM);
    shoe.rotation.z = Math.PI / 2; shoe.scale.set(0.85, 1, 1.0); shoe.position.set(0.07, -0.045, 0); ankle.add(shoe);
    const so = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.032, 0.115), sole); so.position.set(0.07, -0.08, 0); ankle.add(so);
    const lace = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.012, 0.05), sole); lace.position.set(0.1, 0.0, 0); lace.rotation.z = -0.35; ankle.add(lace);
    legs.push({ side, hip, thigh, knee, ankle, offset: side === -1 ? 0 : 0.5 });
  }

  const spine = new THREE.Group(); spine.position.y = 0.06; pelvis.add(spine);
  const torso = new THREE.Mesh(new THREE.CylinderGeometry(0.255, 0.18, 0.56, 24), jacket);
  torso.scale.set(0.6, 1, 1); torso.position.y = 0.3; spine.add(torso);
  const hem = new THREE.Mesh(new THREE.CylinderGeometry(0.19, 0.225, 0.22, 24), jacket);
  hem.scale.set(0.74, 1, 1); hem.position.y = 0.04; pelvis.add(hem);
  for (const side of [-1, 1]) {
    const cap = new THREE.Mesh(new THREE.SphereGeometry(0.085, 16, 12), jacket);
    cap.position.set(0, 0.53, 0.245 * side); spine.add(cap);
  }
  // shirt V (a triangle — the motif) + pocket square + button
  const vee = triPrism([[-0.085, 0.0], [0.085, 0.0], [0, -0.27]], 0.012, shirt, 0.004);
  vee.rotation.y = Math.PI / 2; vee.rotation.x = 0; vee.position.set(0.148, 0.58, 0); vee.rotation.z = -0.07; spine.add(vee);
  const pocket = triPrism([[-0.03, 0.0], [0.03, 0.0], [0, 0.035]], 0.008, mat(0xf3efe3, 0.6), 0.002);
  pocket.rotation.y = Math.PI / 2; pocket.position.set(0.14, 0.42, -0.11); spine.add(pocket);
  const btn = new THREE.Mesh(new THREE.SphereGeometry(0.014, 10, 8), mat(0x1a0d08, 0.3)); btn.position.set(0.123, 0.24, 0); spine.add(btn);

  const arms = [];
  for (const side of [-1, 1]) {
    const sh = new THREE.Group(); sh.position.set(0, 0.52, 0.255 * side); sh.rotation.order = 'XZY'; spine.add(sh);
    sh.add(capsule(0.066, 0.31, jacket, 0.08));
    const el = new THREE.Group(); el.position.y = -0.31; sh.add(el);
    el.add(capsule(0.056, 0.27, jacket, 0.04));
    const hand = new THREE.Mesh(new THREE.SphereGeometry(0.055, 14, 10), skin);
    hand.scale.set(0.8, 1.35, 0.7); hand.position.y = -0.32; el.add(hand);
    const cuff = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.03, 14), mat(0xf3efe3, 0.6)); cuff.position.y = -0.265; el.add(cuff);
    arms.push({ side, sh, el });
  }

  // long neck
  const neck = new THREE.Group(); neck.position.set(0.01, 0.56, 0); spine.add(neck);
  const neckMesh = new THREE.Mesh(new THREE.CylinderGeometry(0.043, 0.055, 0.42, 16), skin); neckMesh.position.y = 0.21; neck.add(neckMesh);
  const adam = new THREE.Mesh(new THREE.SphereGeometry(0.016, 8, 6), skin); adam.position.set(0.042, 0.2, 0); neck.add(adam);

  // triangular head: a faceted inverted pyramid — wide brow, pointed chin — reads as a triangle from every side
  const HH = 0.38, HW = 0.185, HD = 0.14; // height, half-width, half-depth
  const head = new THREE.Group(); head.position.set(0.0, 0.37, 0); neck.add(head);
  const skull = new THREE.ConeGeometry(HW * Math.SQRT2, HH, 4, 1);
  skull.rotateY(Math.PI / 4); skull.rotateX(Math.PI); skull.translate(0, HH / 2, 0); skull.scale(HD / HW, 1, 1);
  const faceSkin = mStd({ color: 0xb5795a, roughness: 0.5, flatShading: true });
  const face = new THREE.Mesh(skull, faceSkin); head.add(face);
  // hair slab with forward quiff
  const hairTop = new THREE.Mesh(new THREE.BoxGeometry(HD * 2 + 0.02, 0.07, HW * 2 + 0.02), hair); hairTop.position.set(-0.005, HH + 0.03, 0); head.add(hairTop);
  const quiff = triPrism([[0, 0], [0.12, 0.0], [-0.02, 0.09]], HW * 2 - 0.02, hair, 0.01);
  quiff.position.set(0.04, HH + 0.05, 0); head.add(quiff);
  // facial features live on the forward face plane (tilted, since the chin is the apex)
  const tilt = Math.atan2(HD, HH);
  const faceFrame = new THREE.Group(); faceFrame.rotation.z = -tilt; head.add(faceFrame);
  const slant = Math.hypot(HD, HH);
  const halfW = (yy) => HW * yy / slant;
  // sunglasses: two triangular lenses
  const gy = 0.285;
  const glasses = new THREE.Group(); glasses.position.set(0.012, gy, 0); faceFrame.add(glasses);
  for (const side of [-1, 1]) {
    const l = triPrism([[-0.056, 0.03], [0.056, 0.03], [0, -0.042]], 0.012, lens, 0.006);
    l.rotation.y = Math.PI / 2; l.position.set(0, 0, 0.064 * side); glasses.add(l);
    const arm = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.012, 0.008), lens);
    arm.position.set(-0.09, 0.022, (halfW(gy) + 0.012) * side); glasses.add(arm);
  }
  const bridge = new THREE.Mesh(new THREE.BoxGeometry(0.012, 0.012, 0.04), lens); bridge.position.set(0, 0.022, 0); glasses.add(bridge);
  // nose, mouth, ears
  const nose = triPrism([[0, 0.23], [0.05, 0.14], [0, 0.13]], 0.034, faceSkin, 0.005);
  nose.position.set(0.0, -0.01, 0); faceFrame.add(nose);
  const mouth = new THREE.Mesh(new THREE.BoxGeometry(0.012, 0.009, 0.055), dark);
  mouth.position.set(0.006, 0.085, 0.008); mouth.rotation.x = 0.2; faceFrame.add(mouth);
  for (const side of [-1, 1]) {
    const ear = new THREE.Mesh(new THREE.SphereGeometry(0.036, 12, 8), skin);
    ear.scale.set(0.6, 1, 0.45); ear.position.set(-0.01, 0.21, (HW * 0.21 / HH + 0.012) * side); head.add(ear);
  }
  // lens glint (animated in the final shot)
  const glintTex = canvasTex(128, 128, (ctx, w, h) => {
    const g = ctx.createRadialGradient(64, 64, 0, 64, 64, 64);
    g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(0.15, 'rgba(255,250,235,0.8)'); g.addColorStop(1, 'rgba(255,255,255,0)');
    ctx.fillStyle = g; ctx.fillRect(0, 0, w, h);
    ctx.fillStyle = 'rgba(255,255,255,0.9)'; ctx.fillRect(0, 62, w, 4); ctx.fillRect(62, 0, 4, h);
  });
  const glint = new THREE.Sprite(new THREE.SpriteMaterial({ map: glintTex, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, color: new THREE.Color(4, 4, 4) }));
  glint.position.set(0.02, 0.01, -0.075); glint.scale.setScalar(0); glasses.add(glint);

  cast(root);
  scene.add(root);

  // contact shadow blob
  const blobTex = canvasTex(128, 128, (ctx, w, h) => {
    const g = ctx.createRadialGradient(64, 64, 0, 64, 64, 64);
    g.addColorStop(0, 'rgba(0,0,0,0.6)'); g.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = g; ctx.fillRect(0, 0, w, h);
  });
  const blob = new THREE.Mesh(new THREE.PlaneGeometry(1.3, 0.8), new THREE.MeshBasicMaterial({ map: blobTex, transparent: true, depthWrite: false }));
  blob.rotation.x = -Math.PI / 2; blob.position.y = 0.004; scene.add(blob);

  // ---------------- procedural confident walk with foot IK
  const T = 1.0, DUTY = 0.58, S = WALK_SPEED * DUTY * T, TOE = 0.2;
  function footTarget(ph) {
    let x, y, pitch;
    if (ph < DUTY) {
      const s = ph / DUTY;
      x = S / 2 - s * S;
      pitch = 0.28 * (1 - smooth(0, 0.16, s)) - 0.6 * smooth(0.68, 1, s);
      y = ANK + (pitch < 0 ? TOE * Math.sin(-pitch) : 0);
      if (pitch < 0) x -= TOE * (1 - Math.cos(pitch));
    } else {
      const s = (ph - DUTY) / (1 - DUTY);
      x = -S / 2 + S * ease(s);
      pitch = lerp(-0.6, 0.28, smooth(0.0, 0.85, s)) + 0.25 * Math.sin(Math.PI * s) * (1 - s);
      y = ANK + TOE * Math.sin(Math.max(0, -pitch)) * (1 - s) + 0.1 * Math.sin(Math.PI * Math.pow(s, 0.8));
    }
    return { x, y, pitch };
  }

  function update(st, look = 0, glintAmt = 0) {
    const ph = (st / T) % 1;
    const tw = 2 * Math.PI;
    root.position.set(manX(st), 0, 0);
    blob.position.x = root.position.x + 0.05;

    const hipY = 1.012 + 0.03 * Math.cos(2 * tw * (ph - 0.29));
    const sway = -0.022 * Math.cos(tw * (ph - 0.29));
    pelvis.position.set(0, hipY + 0.04, sway);
    const pelvisYaw = -0.07 * Math.cos(tw * ph);
    pelvis.rotation.set(0.035 * Math.sin(tw * (ph - 0.3)), pelvisYaw, 0);

    for (const L of legs) {
      const lp = (ph + L.offset) % 1;
      const f = footTarget(lp);
      // foot target in pelvis-yaw-compensated space (yaw is small; ignore for x)
      const hx = 0, hy = hipY;
      const fz = 0.092 * L.side, hz = sway + 0.1 * L.side;
      let dx = f.x - hx, dy = f.y - hy;
      const dz = fz - hz;
      const d = Math.min(Math.hypot(dx, dy), 0.998 * (A + B));
      const phiT = Math.atan2(dx, -dy);
      const alpha = Math.acos(Math.min(1, (A * A + d * d - B * B) / (2 * A * d)));
      const kneeIn = Math.acos(Math.min(1, Math.max(-1, (A * A + B * B - d * d) / (2 * A * B))));
      L.thigh.rotation.z = phiT + alpha;
      L.thigh.rotation.x = -Math.atan2(dz, hy - f.y) * 1.0;
      L.thigh.rotation.y = -pelvisYaw * 0.8;
      L.knee.rotation.z = -(Math.PI - kneeIn);
      L.ankle.rotation.z = f.pitch - (L.thigh.rotation.z + L.knee.rotation.z);
    }

    const spineYaw = 0.17 * Math.cos(tw * ph);
    spine.rotation.set(0.03 * Math.cos(tw * (ph - 0.3)), spineYaw, 0.05); // chest out, shoulders roll
    for (const a of arms) {
      const swing = -0.42 * Math.cos(tw * (ph - 0.06)) * (a.side === -1 ? 1 : -1);
      a.sh.rotation.z = swing;
      a.sh.rotation.x = -0.12 * a.side;
      a.el.rotation.z = 0.22 + 0.32 * Math.max(0, swing) / 0.42;
    }
    neck.rotation.set(0, -spineYaw * 0.4, -0.06);
    const netYaw = pelvisYaw + spineYaw * 0.6;
    head.rotation.set(-0.025 * Math.sin(tw * ph), -netYaw * 0.7 + look, 0.1 + 0.015 * Math.cos(2 * tw * ph));
    glint.scale.setScalar(0.16 * glintAmt);
    glint.material.rotation = glintAmt * 1.2;
  }
  return { root, update, head };
}

// ------------------------------------------------------------------ dust in the air
function buildDust() {
  const n = 2600, pos = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) { pos[i * 3] = -12 + rand() * 60; pos[i * 3 + 1] = 0.05 + rand() * 4.2; pos[i * 3 + 2] = -4 + rand() * 7.8; }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const p = new THREE.Points(g, new THREE.PointsMaterial({ size: 0.014, color: 0xcfe9ff, transparent: true, opacity: 0.55, depthWrite: false, blending: THREE.AdditiveBlending }));
  scene.add(p);
  return p;
}

// ------------------------------------------------------------------ build
buildStation();
const train = buildTrain();
const man = createMan();
const dust = buildDust();
const key = new THREE.SpotLight(0xffe2c4, 48, 14, 0.62, 0.7, 1.4);
key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -0.0004; key.shadow.normalBias = 0.02;
key.shadow.camera.near = 0.5; key.shadow.camera.far = 14;
scene.add(key, key.target);
const rim = new THREE.PointLight(0x40e0d0, 9, 6, 1.5); scene.add(rim);

const composer = new EffectComposer(renderer);
composer.setPixelRatio(1);
composer.setSize(W, H);
composer.addPass(new RenderPass(scene, camera));
const bloom = new UnrealBloomPass(new THREE.Vector2(W, H), 0.32, 0.35, 1.0);
composer.addPass(bloom);
composer.addPass(new OutputPass());

// train timing: positioned so it rolls past behind him across the middle shots
const TRAIN_V = 8.0;
const stMid5 = sceneTime(13.5);
const TRAIN_F0 = manX(stMid5) - 26 + TRAIN_V * stMid5;

// ------------------------------------------------------------------ the 7 shots
const V = (x, y, z) => new THREE.Vector3(x, y, z);
function shotCamera(i, p, u, st, s0, s1) {
  const mx = manX(st);
  const M = V(mx, 0, 0);
  let pos, tgt, fov, roll = 0, euler = null;
  switch (i) {
    case 0: { // ground-level front dolly-back, pushing in on the stride
      const e = ease(p);
      pos = M.clone().add(V(3.4 - 1.7 * e, 0.14 + 0.16 * p, 0.6 - 1.1 * p));
      tgt = M.clone().add(V(0, 1.2 + 0.45 * p, 0));
      fov = lerp(44, 36, p); roll = lerp(5, -3, e) * deg; break;
    }
    case 1: { // platform-edge side profile at shoe height; he overtakes the lens
      pos = V(mx + 1.7 - 3.0 * ease(p), 0.1 + 0.05 * Math.sin(p * 3), -3.2);
      tgt = M.clone().add(V(0.45 - 0.9 * p, 1.08, 0));
      fov = 40; roll = lerp(-4, 2, p) * deg; break;
    }
    case 2: { // chasing heels from behind, craning up to reveal the corridor + incoming train
      const e = ease(p);
      pos = M.clone().add(V(-1.25 - 0.5 * (1 - p), 0.07 + 0.85 * e, -0.2 + 0.5 * Math.sin(Math.PI * p)));
      tgt = M.clone().add(V(2.2, 0.55 + 1.0 * e, 0));
      fov = lerp(52, 40, e); roll = lerp(7, -5, e) * deg; break;
    }
    case 3: { // low 180° orbit, front-right to back-left
      const a = lerp(0.45, 0.45 + Math.PI, ease(p));
      const R = 2.15 - 0.45 * Math.sin(Math.PI * p);
      pos = M.clone().add(V(R * Math.cos(a), 0.22 + 0.12 * Math.sin(Math.PI * p), R * Math.sin(a)));
      tgt = M.clone().add(V(0.15, 1.25, 0));
      fov = 46; roll = 3 * Math.sin(p * Math.PI * 2) * deg; break;
    }
    case 4: { // wide floor-level 3/4 front from the wall side, train streaking behind him
      pos = V(mx + 3.6 - 2.5 * ease(p), 0.12 + 0.1 * p, 2.05 - 0.25 * p);
      tgt = M.clone().add(V(-0.1, 1.05, -0.9));
      fov = 64; roll = lerp(-6, 4, p) * deg; break;
    }
    case 5: { // worm's-eye: lens on the floor between his feet, he strides right over it
      const pass = s0 + 0.52 * (s1 - s0);
      const camX = manX(pass) + 0.3 - 0.6 * p;
      pos = V(camX, 0.05, 0.0);
      const pitch = Math.min(2.15, Math.atan2(1.25 - 0.05, camX - mx));
      euler = { x: pitch, y: Math.PI / 2, z: lerp(-0.1, 0.5, p) };
      fov = 76; break;
    }
    default: { // hero: low 3/4 front arc + push-in to his face, he turns to the lens
      const e = ease(p);
      const a = lerp(-0.95, -0.3, e);
      const R = lerp(3.3, 1.9, e);
      pos = M.clone().add(V(R * Math.cos(a) + 0.2, 0.45 + 0.6 * e, R * Math.sin(a)));
      tgt = M.clone().add(V(0.05, 1.5 + 0.62 * e, 0));
      fov = lerp(42, 27, e); roll = lerp(-7, 3, e) * deg; break;
    }
  }
  return { pos, tgt, fov, roll, euler };
}

function update(tr) {
  tr = Math.min(DURATION, Math.max(0, tr));
  const i = shotIndex(Math.min(tr, DURATION - 1e-6));
  const t0 = CUTS[i], t1 = CUTS[i + 1];
  const u = (tr - t0) / (t1 - t0);
  const s0 = sceneTime(t0), s1 = sceneTime(t1), st = sceneTime(tr);
  const ps = (st - s0) / (s1 - s0);
  const p = 0.6 * ps + 0.4 * u; // camera keeps drifting even in deep slow-mo

  const look = i === LAST ? 0.38 * smooth(0.2, 0.75, u) : 0;
  const glintAmt = i === LAST ? Math.sin(Math.PI * clamp01((u - 0.55) / 0.35)) : 0;
  man.update(st, look, glintAmt);
  train.position.x = TRAIN_F0 - TRAIN_V * st;
  dust.position.set(0.06 * st, 0.02 * Math.sin(st * 0.7), 0.03 * st);
  const mx = manX(st);
  key.position.set(mx + 1.6, 4.0, 1.0); key.target.position.set(mx, 0.9, 0);
  rim.position.set(mx - 1.2, 2.2, -1.6);

  const c = shotCamera(i, p, u, st, s0, s1);
  const n = (a, f, ph) => a * Math.sin(tr * f + ph);
  c.pos.x += n(0.012, 5.3, 0) + n(0.006, 11.7, 1);
  c.pos.y += n(0.006, 6.1, 2) + n(0.003, 13.1, 3);
  c.pos.z += n(0.012, 4.7, 4) + n(0.005, 9.3, 5);
  camera.position.copy(c.pos);
  if (c.euler) {
    camera.rotation.order = 'YXZ';
    camera.rotation.set(c.euler.x, c.euler.y, c.euler.z);
  } else {
    camera.rotation.order = 'XYZ';
    camera.up.set(0, 1, 0);
    camera.lookAt(c.tgt);
    camera.rotateZ(c.roll);
  }
  camera.rotateZ(n(0.005, 3.3, 5) + n(0.003, 7.9, 6));
  camera.rotateX(n(0.004, 4.1, 7) + n(0.002, 10.3, 8));
  // punch-in zoom kick right after every cut
  camera.fov = c.fov * (1 + (i === 0 ? 0 : 0.12) * (1 - smooth(0, 0.12, u)));
  camera.updateProjectionMatrix();
  return { shot: i + 1, u, st, speed: speedAt(tr) };
}

// ------------------------------------------------------------------ frame output (sub-frame motion blur)
const acc = document.createElement('canvas');
acc.width = W; acc.height = H;
const actx = acc.getContext('2d');

window.renderFrame = (frame, fps = 30, sub = 4, shutter = 0.5, mime = 'image/png') => {
  const dt = 1 / fps;
  actx.globalCompositeOperation = 'source-over';
  for (let j = 0; j < sub; j++) {
    update(frame * dt + (j / sub) * shutter * dt);
    composer.render();
    actx.globalAlpha = 1 / (j + 1);
    actx.drawImage(renderer.domElement, 0, 0);
  }
  actx.globalAlpha = 1;
  return acc.toDataURL(mime, 0.95);
};
window.timelineInfo = () => ({
  cuts: CUTS,
  sceneEnd: sceneTime(DURATION),
  speeds: Array.from({ length: 41 }, (_, k) => +speedAt(k * 0.5).toFixed(2)),
});
window.sceneReady = true;

if (LIVE) {
  const start = performance.now();
  const loop = () => {
    const tr = ((performance.now() - start) / 1000) % DURATION;
    update(tr);
    composer.render();
    requestAnimationFrame(loop);
  };
  loop();
}
