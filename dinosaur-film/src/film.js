// The day the dinosaurs died: first minute, 3D camera look.
// Every frame is a pure function of time: window.renderAt(seconds).
import * as T from '/node_modules/three/build/three.module.js';
import '/node_modules/opentype.js/dist/opentype.js';
const W = 1920, H = 1080, V = (x, y, z) => new T.Vector3(x, y, z);
const C = { blue: '#1746e8', deep: '#0b2a9c', ink: '#081f78', night: '#050a26', pink: '#ff8fa0', rose: '#e0587a', wine: '#a83a5c', yel: '#ffd21f', green: '#2fae7a', leaf: '#1f8a66', white: '#ffffff' };
const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), mix = (a, b, k) => a + (b - a) * k;
const io = (x) => { x = cl(x); return x * x * x * (x * (6 * x - 15) + 10); }, out = (x) => 1 - Math.pow(1 - cl(x), 3);
const ramp = (t, a, b) => io((t - a) / (b - a));
const rnd = (i) => { const s = Math.sin(i * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
const path = (t, K) => { // smooth camera keys: [time, [camera xyz], [target xyz]]
  let i = 0; while (i < K.length - 2 && t > K[i + 1][0]) i++;
  const a = K[i], b = K[i + 1], k = io((t - a[0]) / (b[0] - a[0]));
  return [1, 2].map((n) => V(...a[n].map((v, j) => mix(v, b[n][j], k))));
};
const gl = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
gl.setSize(W, H, false); gl.shadowMap.enabled = true; gl.shadowMap.type = T.PCFSoftShadowMap;
const cv = document.getElementById('c'), c = cv.getContext('2d'), cam = new T.PerspectiveCamera(42, W / H, 0.05, 4000);

// ---------- building blocks
const mat = (col, o = {}) => new T.MeshLambertMaterial({ color: col, side: T.DoubleSide, ...o });
const glow = (col, o = {}) => new T.MeshBasicMaterial({ color: col, fog: false, ...o });
const flat = (g) => { g = g.index ? g.toNonIndexed() : g; g.computeVertexNormals(); return g; };
const mesh = (g, m, x = 0, y = 0, z = 0) => { const o = new T.Mesh(flat(g), m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; return o; };
const loft = (P, m, seg = 9) => { // rings along a spine in the x-y plane: [x, y, half height, half width]
  const v = [], idx = [];
  P.forEach((p, i) => { const a = P[Math.max(0, i - 1)], b = P[Math.min(P.length - 1, i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, nx = -(b[1] - a[1]) / l, ny = (b[0] - a[0]) / l;
    for (let s = 0; s < seg; s++) { const g = (s + 0.5) / seg * 6.2832; v.push(p[0] + nx * Math.cos(g) * p[2], p[1] + ny * Math.cos(g) * p[2], (p[4] || 0) + Math.sin(g) * p[3]); } });
  for (let i = 0; i < P.length - 1; i++) for (let s = 0; s < seg; s++) { const a = i * seg + s, b = i * seg + (s + 1) % seg; idx.push(a, b, a + seg, b, b + seg, a + seg); }
  for (const i of [0, P.length - 1]) for (let s = 1; s < seg - 1; s++) idx.push(i * seg, i * seg + s, i * seg + s + 1);
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(v, 3)); g.setIndex(idx); return mesh(g, m);
};
const pivot = (x, y, z, ...kids) => { const g = new T.Group(); g.position.set(x, y, z); kids.forEach((k) => { k.position.x -= x; k.position.y -= y; k.position.z -= z; g.add(k); }); return g; };
const eye = (x, y, z, s, m) => [1, -1].map((d) => mesh(new T.IcosahedronGeometry(s, 0), m, x, y, z * d));

function rex(col, belly, ec = C.yel) {
  const g = new T.Group(), m = mat(col), b = mat(belly), u = { legs: [] };
  g.add(loft([[-6.4, 3.5, .05, .05], [-5, 3.35, .24, .2], [-3.4, 3.2, .48, .38], [-1.8, 3.2, .85, .66], [-.4, 3.2, 1.12, .88], [1, 3.35, 1.1, .86], [2, 3.75, .86, .68], [2.7, 4.35, .62, .5], [3.15, 4.85, .56, .46]], m));
  g.add(loft([[-1.6, 2.6, .3, .45], [-.3, 2.35, .4, .66], [1, 2.5, .42, .64], [1.9, 3.05, .4, .5], [2.6, 3.85, .3, .34]], b));
  const jaw = pivot(3.3, 4.75, 0, loft([[3.2, 4.66, .24, .4], [4, 4.48, .2, .36], [4.8, 4.4, .13, .25], [5.15, 4.45, .06, .12]], b));
  const teeth = [];
  for (let i = 0; i < 6; i++) for (const d of [1, -1]) teeth.push(mesh(new T.ConeGeometry(.05, .2, 4).rotateX(Math.PI), mat(C.white), 4 + i * .22, 4.76, d * (.35 - i * .035)));
  const head = pivot(3, 4.9, 0, loft([[2.8, 4.95, .5, .42], [3.3, 5.2, .56, .5], [3.9, 5.22, .5, .46], [4.6, 5.08, .37, .34], [5.2, 4.96, .25, .24], [5.45, 4.9, .1, .12]], m), jaw, ...teeth, ...eye(3.85, 5.42, .43, .11, glow(ec)), ...[1, -1].map((d) => mesh(new T.BoxGeometry(.5, .14, .16), m, 3.85, 5.62, d * .36)));
  g.add(head); u.head = head; u.jaw = jaw;
  for (const d of [1, -1]) {
    const foot = pivot(-.45, 1, 0, loft([[-.45, 1.05, .2, .17], [-.2, .55, .16, .15], [0, .2, .15, .2]], m), mesh(new T.BoxGeometry(.95, .2, .62), m, .3, .1, 0), ...[-1, 0, 1].map((k) => mesh(new T.ConeGeometry(.08, .28, 4).rotateZ(-1.57), mat(C.white), .88, .08, k * .22)));
    const shin = pivot(.55, 1.85, 0, loft([[.55, 1.9, .34, .28], [.1, 1.45, .26, .22], [-.45, 1, .18, .16]], m), foot);
    const leg = pivot(0, 3.1, 0, loft([[-.05, 3.4, .75, .4], [.2, 2.6, .62, .38], [.55, 1.85, .34, .28]], m), shin); leg.position.z = d * .72; g.add(leg); u.legs.push([leg, shin, foot, d]);
    g.add(loft([[2.1, 3.3, .13, .1, d * .62], [2.5, 2.95, .1, .09, d * .72], [2.85, 2.98, .06, .06, d * .7]], m, 6));
  }
  g.userData = { ...u, walk(p, a = 1) { u.legs.forEach(([l, s, f, d]) => { const q = p + (d > 0 ? 0 : Math.PI), w = Math.sin(q); l.rotation.z = w * .42 * a; s.rotation.z = -Math.max(0, Math.cos(q)) * .7 * a; f.rotation.z = (-w * .25 + Math.max(0, Math.cos(q)) * .5) * a; }); g.children[0].rotation.y = Math.sin(p) * .03 * a; }, up: .0 };
  return g;
}
function trike(col, frill, horn = '#fff0a0') {
  const g = new T.Group(), m = mat(col), f = mat(frill), h = mat(horn), legs = [];
  g.add(loft([[-4.3, 1.35, .04, .04], [-3.4, 1.7, .32, .26], [-2.2, 2.05, .85, .7], [-.8, 2.2, 1.18, 1.05], [.6, 2.1, 1.15, 1.05], [1.7, 1.95, .88, .8], [2.4, 1.9, .6, .55]], m));
  const fr = mesh(new T.CylinderGeometry(1.6, .8, .24, 11), f, 2.25, 2.75, 0); fr.rotation.z = 2.09; const knobs = [];
  for (let i = 0; i < 9; i++) { const a = -1.9 + i * .475, k = mesh(new T.ConeGeometry(.16, .34, 4), h, 0, 0, 0), r = 1.66; k.position.set(2.25 - Math.cos(a) * r * .5 , 2.75 + Math.cos(a) * r * .87, Math.sin(a) * r); k.rotation.x = a; knobs.push(k); }
  const horns = [1, -1].map((d) => { const k = mesh(new T.ConeGeometry(.17, 1.5, 6), h, 3.55, 2.75, d * .42); k.rotation.z = -.95; return k; }), nose = mesh(new T.ConeGeometry(.15, .5, 5), h, 4.05, 1.95, 0); nose.rotation.z = -.35;
  const head = pivot(2.3, 2, 0, loft([[2.2, 2, .66, .62], [3, 1.85, .62, .56], [3.7, 1.55, .44, .36], [4.25, 1.25, .26, .17], [4.45, 1.05, .1, .08]], m), fr, ...knobs, ...horns, nose, ...eye(3.25, 2.1, .53, .09, glow(C.white))); g.add(head);
  for (const [x, z, k] of [[1.2, .68, 0], [1.2, -.68, 1], [-1.4, .7, 1], [-1.4, -.7, 0]]) { const l = pivot(x, 1.7, 0, loft([[x, 1.9, .42, .36], [x + .05, 1, .3, .28], [x, .3, .27, .27], [x, 0, .34, .33]], m, 7)); l.position.z = z; g.add(l); legs.push([l, k]); }
  g.userData = { head, legs, walk(p, a = 1) { legs.forEach(([l, k]) => { l.rotation.z = Math.sin(p + k * Math.PI) * .32 * a; }); head.rotation.z = Math.sin(p * .5) * .05; } };
  return g;
}
function sauropod(col) {
  const g = new T.Group(), m = mat(col), legs = [];
  g.add(loft([[-13, 2.4, .04, .04], [-10, 3.2, .22, .2], [-7, 4, .5, .45], [-4, 4.7, 1.1, .95], [-1.2, 5.2, 1.85, 1.6], [1.6, 5.5, 1.8, 1.55], [3.6, 6.3, 1.15, .95], [5.4, 8, .72, .6], [7, 10.2, .5, .44], [8.3, 12, .42, .38], [9.2, 12.7, .42, .38], [10, 12.6, .34, .3], [10.6, 12.4, .12, .16]], m), ...eye(9.5, 12.95, .34, .1, glow(C.white)));
  for (const [x, z, k] of [[1.9, 1, 0], [1.9, -1, 1], [-1.7, 1.05, 1], [-1.7, -1.05, 0]]) { const l = pivot(x, 4.4, 0, loft([[x, 4.8, .85, .62], [x + .1, 2.6, .55, .48], [x, .7, .45, .45], [x, 0, .55, .55]], m, 7)); l.position.z = z; g.add(l); legs.push([l, k]); }
  g.userData = { walk(p, a = 1) { legs.forEach(([l, k]) => { l.rotation.z = Math.sin(p + k * Math.PI) * .2 * a; }); } }; return g;
}
function ptero(col) {
  const g = new T.Group(), m = mat(col), wings = []; g.add(loft([[-.9, 0, .04, .04], [-.3, 0, .22, .2], [.5, .08, .2, .18], [1, .25, .14, .12], [1.35, .32, .2, .15], [2.5, .2, .03, .03]], m, 6), mesh(new T.ConeGeometry(.12, .9, 4).rotateZ(1.9), m, .85, .5, 0));
  for (const d of [1, -1]) { const a = new T.BufferGeometry(); a.setAttribute('position', new T.Float32BufferAttribute([.5,0,0, -.4,0,0, .75,0,2*d, -.4,0,0, .1,0,1.8*d, .75,0,2*d, .1,0,1.8*d, -.6,0,4.6*d, .75,0,2*d], 3)); const w = new T.Group(); w.add(mesh(a, m)); g.add(w); wings.push([w, d]); }
  g.userData = { flap(p) { wings.forEach(([w, d]) => { w.rotation.x = -d * (.12 + Math.sin(p) * .38); }); } }; return g;
}
function mammal(col, dark) {
  const g = new T.Group(), m = mat(col), k = mat(dark); g.add(loft([[-.5, .3, .1, .08], [-.38, .36, .22, .18], [-.1, .4, .27, .22], [.18, .4, .22, .19], [.36, .43, .2, .17], [.52, .38, .12, .11], [.68, .33, .05, .05]], m), loft([[-.48, .3, .05, .05], [-.8, .18, .035, .035], [-1.15, .25, .025, .025], [-1.45, .4, .01, .01]], k, 6), mesh(new T.IcosahedronGeometry(.045, 1), k, .69, .33, 0), ...eye(.47, .5, .12, .035, glow(C.ink)), ...[1, -1].map((d) => mesh(new T.IcosahedronGeometry(.1, 1), k, .26, .66, d * .14)));
  for (const [x, z] of [[.22, .14], [.22, -.14], [-.28, .15], [-.28, -.15]]) g.add(loft([[x, .28, .09, .06, z], [x + .02, .1, .05, .045, z], [x + .1, .03, .04, .05, z]], k, 6)); return g;
}
function human(col, dark) {
  const g = new T.Group(), m = mat(col), k = mat(dark);
  for (const d of [1, -1]) g.add(loft([[0, .92, .11, .1, d * .1], [.02, .5, .075, .075, d * .11], [0, .08, .055, .06, d * .11]], k, 7), mesh(new T.BoxGeometry(.27, .08, .11), m, .06, .04, d * .11), loft([[0, 1.4, .06, .06, d * .24], [-.02, 1.12, .05, .05, d * .3], [.08, .86, .04, .04, d * .3]], m, 6));
  g.add(loft([[0, .88, .13, .18], [0, 1.1, .12, .17], [.01, 1.36, .14, .23], [0, 1.47, .07, .1], [0, 1.54, .055, .06]], m), mesh(new T.IcosahedronGeometry(.135, 2), m, .01, 1.67, 0));
  const band = mesh(new T.TorusGeometry(.155, .018, 5, 14, Math.PI), k, 0, 1.68, 0); band.rotation.y = Math.PI / 2; g.add(band, ...[1, -1].map((d) => mesh(new T.CylinderGeometry(.06, .06, .05, 9).rotateX(1.57), k, 0, 1.67, d * .15)));
  return g;
}
// ---------- the asteroid
function rock(r, det) {
  const g = new T.IcosahedronGeometry(1, det), p = g.attributes.position, pits = Array.from({ length: 16 }, (_, i) => { const y = 1 - 2 * rnd(i + 5), a = rnd(i + 60) * 6.28, q = Math.sqrt(1 - y * y); return [V(q * Math.cos(a), y, q * Math.sin(a)), .16 + .3 * rnd(i + 9)]; });
  for (let i = 0; i < p.count; i++) { const v = V().fromBufferAttribute(p, i).normalize(); let k = 1 + .13 * Math.sin(v.x * 2.3 + 1) * Math.cos(v.y * 2.1) + .08 * Math.sin(v.z * 3.4 + v.x * 2.6) + .035 * Math.sin(v.y * 6 + v.z * 5) + .03 * (rnd(Math.round(v.x * 40) * 7 + Math.round(v.y * 40) * 131 + Math.round(v.z * 40) * 977) - .5);
    pits.forEach(([c0, w]) => { const d = v.distanceTo(c0) / w; if (d < 1) k -= .34 * w * (1 - d * d); else if (d < 1.35) k += .07 * w * (1.35 - d) / .35; }); v.multiplyScalar(k * r); p.setXYZ(i, v.x, v.y, v.z); }
  return mesh(g, mat(C.yel));
}
// ---------- worlds
const world = (bg, fog) => { const s = new T.Scene(); s.background = new T.Color(bg); if (fog) s.fog = new T.Fog(...fog); return s; };
const sunlight = (s, pos, k, size, amb, sky = '#cfd9ff', gnd = '#5a3a90') => { const l = new T.DirectionalLight('#fff3dc', k); l.position.set(...pos); l.castShadow = true; l.shadow.mapSize.set(2048, 2048); Object.assign(l.shadow.camera, { left: -size, right: size, top: size, bottom: -size, near: .1, far: 500 }); l.shadow.bias = -.0006; l.shadow.normalBias = .03; s.add(l, l.target, new T.HemisphereLight(sky, gnd, amb)); return l; };
const stars = (n, a, b, seed) => { const v = []; for (let i = 0; i < n; i++) { const y = 1 - 2 * rnd(i + seed), g = rnd(i + seed + 4e3) * 6.2832, q = Math.sqrt(1 - y * y), r = mix(a, b, rnd(i + seed + 9e3)); v.push(q * Math.cos(g) * r, y * r, q * Math.sin(g) * r); } const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(v, 3)); return new T.Points(g, new T.PointsMaterial({ color: '#dfe6ff', size: 3.2, sizeAttenuation: false, transparent: true, fog: false })); };

// space
const space = world(C.night), sSun = sunlight(space, [-30, 18, 26], 3.4, 6, 1.5, '#8a9cff', '#7a3a80'), ast = rock(1, 9), sk1 = stars(1500, 700, 1500, 1), sk2 = stars(900, 20, 880, 50000);
ast.receiveShadow = false; const rim = new T.DirectionalLight('#ff8fa0', 1.5); rim.position.set(30, -8, -14); space.add(ast, sk1, sk2, rim);
// earth: land faces lifted over a plain ocean ball
const bits = Uint8Array.from(atob((await (await fetch('/assets/land.json')).json()).bits), (q) => q.charCodeAt(0));
const isLand = (la, lo) => { const x = Math.floor(((lo + 180) % 360 + 360) % 360), y = cl(Math.floor(90 - la), 0, 179), i = y * 360 + x; return bits[i >> 3] >> (i & 7) & 1; };
const seaLon = (la) => la < 40 ? mix(-95, -101, (la - 28) / 12) : la < 55 ? mix(-101, -109, (la - 40) / 15) : mix(-109, -127, (la - 55) / 15);
const earth = new T.Group(), eg = new T.IcosahedronGeometry(1, 58), ep = eg.attributes.position, landV = [], sea = [];
for (let i = 0; i < ep.count; i += 3) { const a = [0, 1, 2].map((k) => V().fromBufferAttribute(ep, i + k).normalize()), m = a[0].clone().add(a[1]).add(a[2]).normalize(), la = Math.asin(m.y) * 57.2958, lo = Math.atan2(m.x, m.z) * 57.2958; if (!isLand(la, lo)) continue;
  const w = 6.2 + 1.3 * Math.sin(la * .5); if (la > 27 && la < 71 && Math.abs(lo - seaLon(la)) < w / Math.cos(la * .01745) * .6) sea.push([landV.length / 3, Math.min(la - 27, 71 - la) / 22]);
  const h = 1.014 + .012 * rnd(i) * (Math.abs(Math.sin(la * .2) * Math.cos(lo * .15))); a.forEach((v) => { v.multiplyScalar(h); landV.push(v.x, v.y, v.z); }); }
const lg = new T.BufferGeometry(); lg.setAttribute('position', new T.Float32BufferAttribute(landV, 3)); lg.computeVertexNormals(); const land0 = Float32Array.from(landV);
const land = new T.Mesh(lg, mat(C.green)); land.castShadow = land.receiveShadow = true; const ocean = mesh(new T.IcosahedronGeometry(1, 24), mat('#2a5cff')); ocean.castShadow = false; earth.add(land, ocean); space.add(earth);
const halo = mesh(new T.SphereGeometry(1.035, 48, 32), new T.MeshBasicMaterial({ color: '#6f8dff', transparent: true, opacity: .16, side: T.BackSide })); halo.castShadow = halo.receiveShadow = false; earth.add(halo);
const flood = (k) => { const p = lg.attributes.position; sea.forEach(([v, d]) => { const s = 1 - .05 * io((k * 1.25 - d) / .25); for (let j = 0; j < 9; j++) p.array[v * 3 + j] = land0[v * 3 + j] * s; }); p.needsUpdate = true; };

// orbits
const sys = world(C.night); sys.add(stars(1500, 700, 1500, 7)); sys.add(mesh(new T.IcosahedronGeometry(2.6, 3), glow(C.yel)));
[3.2, 3.9, 4.8].forEach((r, i) => { const o = mesh(new T.RingGeometry(r - .02 - i * .01, r + .02, 90), glow(C.yel, { transparent: true, opacity: .5 - i * .14 })); o.rotation.x = -1.57; sys.add(o); });
sys.add(new T.PointLight('#fff0c0', 900, 0, 1.6), new T.HemisphereLight('#c9d2ff', '#a060a0', 1.7));
const orbs = [[7.5, .42, C.rose, 2.1], [11, .62, C.pink, 1.3], [16, .8, '#2a5cff', .8], [23, .6, C.wine, .45], [40, 2, '#ffb3bd', .2]].map(([r, s, col, w], i) => { const o = mesh(new T.RingGeometry(r - .035, r + .035, 160), glow('#6f8dff', { transparent: true, opacity: .75 })); o.rotation.x = -1.57; const p = mesh(new T.IcosahedronGeometry(s, 2), mat(col)); sys.add(o, p); return [p, r, w, i * 1.9 + 1]; });
const sysAst = rock(.55, 5); sys.add(sysAst); const ell = (a) => { const e = .52, r = 21 * (1 - e * e) / (1 + e * Math.cos(a)); return V(r * Math.cos(a), r * Math.sin(a) * .22, r * Math.sin(a)); };
const TN = 260, tg = new T.BufferGeometry(); tg.setAttribute('position', new T.BufferAttribute(new Float32Array(TN * 6 * 3), 3)); const trail = new T.Mesh(tg, glow(C.yel, { side: T.DoubleSide })); trail.frustumCulled = false; sys.add(trail);

// blue stage
const stage = world(C.blue, [C.blue, 30, 95]), stL = sunlight(stage, [-14, 24, 16], 3, 24, 2.1, '#dfe6ff', '#8a5ab0');
const floor = mesh(new T.PlaneGeometry(600, 600), new T.MeshLambertMaterial({ color: C.blue, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 2 }), 0, 0, 0); floor.rotation.x = -Math.PI / 2; floor.castShadow = false; stage.add(floor);
floor.material.onBeforeCompile = (sh) => { // antialiased grid painted into the floor
  sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 vG;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvG = (modelMatrix * vec4(position, 1.)).xz;');
  sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec2 vG;\nfloat gridLine(float s, float w) { vec2 q = vG / s, f = fwidth(q), d = abs(fract(q - .5) - .5), h = max(vec2(w / s), f * .6); vec2 a = (1. - smoothstep(h - f * .5, h + f * .5, d)) * min(vec2(1.), vec2(w / s) / (f * .3)); return max(a.x, a.y) * (1. - smoothstep(.25, .7, max(f.x, f.y))); }').replace('#include <opaque_fragment>', 'outgoingLight = mix(outgoingLight, vec3(.36, .52, 1.), clamp(gridLine(1., .012) * .5 + gridLine(5., .03) * .8, 0., .85));\n#include <opaque_fragment>'); };
const sRex = rex('#123aa8', '#ff8fa0'), sTri = trike('#e0587a', '#ffb3bd', '#ffffff'), sMam = mammal(C.pink, C.wine), sHum = human(C.yel, '#ffffff'); stage.add(sRex, sTri, sMam, sHum);
const font = opentype.parse(await (await fetch('/assets/archivo-900.ttf')).arrayBuffer()), title = new T.Group(), letters = []; stage.add(title);
const word = (s, size, y, z) => { let x = -font.getAdvanceWidth(s, size) / 2; [...s].forEach((ch, i) => { const adv = font.getAdvanceWidth(ch, size); if (ch !== ' ') { const sp = new T.ShapePath(); font.getPath(ch, 0, 0, size).commands.forEach((q) => { if (q.type === 'M') sp.moveTo(q.x, -q.y); else if (q.type === 'L') sp.lineTo(q.x, -q.y); else if (q.type === 'Q') sp.quadraticCurveTo(q.x1, -q.y1, q.x, -q.y); else if (q.type === 'C') sp.bezierCurveTo(q.x1, -q.y1, q.x2, -q.y2, q.x, -q.y); });
    const shapes = sp.toShapes(font.getPath('I', 0, 0, 1) && false), g = new T.ExtrudeGeometry(shapes, { depth: size * .28, bevelEnabled: false, curveSegments: 5 }), o = new T.Mesh(g, [mat(C.white, { emissive: '#ffffff', emissiveIntensity: .35 }), mat(C.rose)]); o.castShadow = o.receiveShadow = true; o.position.set(x, y, z); o.userData = { x, y, z, i }; title.add(o); letters.push(o); } x += adv; }); };
word('THE DAY THE', 2.1, 3.15, -1.2); word('DINOSAURS DIED', 3.1, 0, 0);

// late Cretaceous coast
const HZ = '#ffb199', coast = world(HZ, [HZ, 60, 260]), cL = sunlight(coast, [-30, 26, -34], 3.4, 46, 1.7, '#ffd9c8', '#3a4fb0');
const height = (x, z) => { const n = Math.sin(x * .06 + 1.3) * Math.cos(z * .05) * 3 + Math.sin(x * .13 + z * .09) * 1.2, shore = cl((26 - z + 5 * Math.sin(x * .07)) / 16), hills = cl((-z - 62) / 60) * (15 + 9 * Math.sin(x * .045 + 2) + 5 * Math.sin(x * .11)), side = cl((Math.abs(x) - 34) / 40) * 9; return -2.2 + shore * 3.4 + shore * (hills + side + n * cl((Math.abs(x) - 22) / 25 + (-z - 45) / 30)); };
{ const g = new T.PlaneGeometry(340, 300, 110, 96).rotateX(-1.5708), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i) + (rnd(i) - .5) * 1.6, z = p.getZ(i) - 60 + (rnd(i + 7e4) - .5) * 1.6; p.setXYZ(i, x, height(x, z), z); }
  const f = flat(g), q = f.attributes.position, col = []; for (let i = 0; i < q.count; i += 3) { const y = (q.getY(i) + q.getY(i + 1) + q.getY(i + 2)) / 3, a = new T.Color(y < .55 ? '#ffd9a0' : y < 5 ? '#39b87f' : y < 12 ? '#2a9a7c' : '#3a6fb0'); a.offsetHSL(0, 0, (rnd(i) - .5) * .05); for (let k = 0; k < 3; k++) col.push(a.r, a.g, a.b); }
  f.setAttribute('color', new T.Float32BufferAttribute(col, 3)); const o = new T.Mesh(f, new T.MeshLambertMaterial({ vertexColors: true })); o.receiveShadow = o.castShadow = true; coast.add(o); }
const wg = flat(new T.PlaneGeometry(400, 150, 90, 40).rotateX(-1.5708)), w0 = Float32Array.from(wg.attributes.position.array), water = new T.Mesh(wg, mat('#2a5cff')); water.position.set(0, 0, 75); water.receiveShadow = true; coast.add(water);
const waves = (t) => { const a = wg.attributes.position.array; for (let i = 0; i < a.length; i += 3) a[i + 1] = .22 * Math.sin(w0[i] * .35 + t * 1.3) + .18 * Math.sin(w0[i + 2] * .5 - t * 1.7 + w0[i] * .1); wg.attributes.position.needsUpdate = true; wg.computeVertexNormals(); };
const sunG = new T.Group(); [[19, C.yel, 1], [27, '#ffe08a', .55], [38, '#ffd0a0', .45], [53, '#ffc4a4', .5]].forEach(([r, col, o], i) => { const d = new T.Mesh(new T.CircleGeometry(r, 64), glow(col, { transparent: true, opacity: o })); d.position.z = -i * .8; sunG.add(d); }); coast.add(sunG);
const pine = (s, seed) => { const g = new T.Group(), m = mat(seed % 2 ? '#1d7f68' : '#17695f'), n = 5; g.add(mesh(new T.CylinderGeometry(.16, .3, 5, 6), mat('#7a3a5c'), 0, 2.5, 0)); for (let i = 0; i < n; i++) { const o = mesh(new T.ConeGeometry(2.1 - i * .34, 1.7, 7), m, 0, 3 + i * 1.15, 0); o.rotation.y = i + seed; g.add(o); } g.scale.setScalar(s); return g; };
const fern = (s) => { const g = new T.Group(), m = mat('#2aa374'); for (let i = 0; i < 8; i++) { const a = new T.BufferGeometry(), w = .16; a.setAttribute('position', new T.Float32BufferAttribute([0,0,-.05, .6,.75,-w, .6,.75,w, .6,.75,-w, 1.35,.7,0, .6,.75,w], 3)); const o = mesh(a, m); o.rotation.y = i * .785 + rnd(i + s * 99) * .4; g.add(o); } g.scale.setScalar(s); return g; };
for (let i = 0; i < 230; i++) { const x = (rnd(i + 11) - .5) * 200, z = 14 - rnd(i + 311) * 130; if (Math.abs(x) < 24 + 6 * rnd(i) && z > -58) continue; const y = height(x, z); if (y < .7) continue; const o = pine(.8 + .9 * rnd(i + 911), i); o.position.set(x, y - .2, z); coast.add(o); }
for (let i = 0; i < 130; i++) { const x = (rnd(i + 21) - .5) * 80, z = 16 - rnd(i + 421) * 60, y = height(x, z); if (y < .7) continue; const o = fern(.7 + 1.1 * rnd(i + 5)); o.position.set(x, y, z); coast.add(o); }
const herd = []; const add = (m, x, z, h, s, v, stride) => { m.scale.setScalar(s); coast.add(m); herd.push({ m, x, z, h, v, stride }); };
add(sauropod('#7a4fb0'), -13, -30, .25, 1.05, .9, 1.1); add(sauropod('#8a5cc0'), 12, -44, .1, .95, .9, 1.1); add(sauropod('#6a45a4'), 27, -38, .3, .8, .9, 1.1);
[['#3f8fd0', -8, 0, -.45], ['#f0708c', 1, -8, -.7], ['#3f8fd0', 9, -1, -.5], ['#e0587a', 16, -11, -.8], ['#4f9fdc', -17, -9, -.35], ['#f0708c', -5, -17, -.6], ['#4f9fdc', 7, -21, -.75]].forEach(([k, x, z, h], i) => add(trike(k, i % 2 ? '#ffe08a' : '#ffb3bd'), x, z, h, .8 + .3 * rnd(i + 3), 1, 1.9));
const cRex = rex('#24489c', '#ffd9a0'); coast.add(cRex); const fly = [0, 1, 2, 3].map((i) => { const p = ptero(i % 2 ? '#a83a5c' : '#7a3a6c'); p.scale.setScalar(1.1 + .3 * i % .7); coast.add(p); return p; });

// ---------- text layer
const txt = (s, x, y, size, col = '#fff', al = 'left', w = 900) => { c.font = `${w} ${size}px Archivo`; c.textAlign = al; c.fillStyle = col; c.shadowColor = 'rgba(8,20,90,.5)'; c.shadowBlur = 16; c.shadowOffsetY = 2; c.fillText(s, x, y); c.shadowColor = 'transparent'; c.shadowBlur = c.shadowOffsetY = 0; };
const scr = (v) => { const p = v.clone().project(cam); return [(p.x + 1) / 2 * W, (1 - p.y) / 2 * H, p.z]; };
const label = (v, s, small, o, dx = 0, dy = -90) => { if (o <= 0) return; const [x, y] = scr(v), k = out(o), X = x + dx * k, Y = y + dy * k; c.globalAlpha = cl(o * 1.5); c.strokeStyle = '#fff'; c.lineWidth = 4; c.beginPath(); c.moveTo(x, y); c.lineTo(X, Y); c.stroke(); c.fillStyle = '#fff'; c.beginPath(); c.arc(x, y, 8, 0, 7); c.fill(); const al = dx > 20 ? 'left' : dx < -20 ? 'right' : 'center', pad = dx > 20 ? 14 : dx < -20 ? -14 : 0; txt(s, X + pad, Y + (dx ? 16 : dy > 0 ? 60 : -16), 62, '#fff', al); if (small) txt(small, X + pad, Y + (dx ? 58 : -82), 34, '#fff', al, 700); c.globalAlpha = 1; };
const win = (t, a, b, f = .35) => Math.min(cl((t - a) / f), cl((b - t) / f));
const see = (a, b) => { cam.position.copy(a); cam.up.set(0, 1, 0); cam.lookAt(b); };
const show = (s) => { gl.render(s, cam); c.drawImage(gl.domElement, 0, 0); };
const shade = (col, o) => { if (o <= 0) return; c.globalAlpha = cl(o); c.fillStyle = col; c.fillRect(0, 0, W, H); c.globalAlpha = 1; };
const spin = (t) => ast.rotation.set(t * .16, t * .23, .3);
const lens = (f) => { cam.fov = f; cam.updateProjectionMatrix(); };

const SHOTS = [
  [0, (t) => { // a point of light among the stars becomes a rock
    earth.visible = false; ast.visible = true; ast.position.set(0, 0, 0); ast.scale.setScalar(1); spin(t); lens(42);
    const k = cl(t / 11), d = Math.exp(mix(Math.log(900), Math.log(4.1), Math.pow(io(k * .97 + .015), 1))), a = -.5 + .55 * k;
    see(V(Math.sin(a) * d, .1 * d, Math.cos(a) * d), V(.0, 0, 0)); cam.rotateZ(.12 * (1 - k)); sk1.material.opacity = sk2.material.opacity = ramp(t, .8, 3.6); ast.material.color.set(C.yel);
    show(space); const [x, y] = scr(V(0, 0, 0)), px = H / d / .77, s = ramp(t, 1.4, 3) * (1 - ramp(px, 14, 70)); // twinkle until the rock itself is big enough to see
    if (s > 0) { const r = (9 + 2.5 * Math.sin(t * 7) + px * .5) * s, g = c.createRadialGradient(x, y, 0, x, y, r * 9); g.addColorStop(0, 'rgba(255,240,170,.9)'); g.addColorStop(.18, 'rgba(255,210,31,.4)'); g.addColorStop(1, 'rgba(255,210,31,0)'); c.fillStyle = g; c.fillRect(x - r * 9, y - r * 9, r * 18, r * 18); c.fillStyle = '#fffbe0'; for (const [w, h] of [[r * 7, r * .22], [r * .22, r * 7]]) { c.beginPath(); c.ellipse(x, y, w, h, 0, 0, 7); c.fill(); } c.beginPath(); c.arc(x, y, r * .8, 0, 7); c.fill(); }
    shade('#000', 1 - ramp(t, .3, 2.6)); }],
  [11, (t) => { // no name
    earth.visible = false; spin(t); lens(42); const k = (t - 11) / 2.4, a = -1.35 + .35 * k; see(V(Math.sin(a) * 3.5, .7 - .3 * k, Math.cos(a) * 3.5), V(.35, .28, 0)); show(space);
    const v = V(.1, .8, .35); label(v, 'No name', '', win(t, 11.35, 13.3, .3), 170, -110); }],
  [13.4, (t) => { // millions of years of laps
    const u = t - 13.4, ang = (q) => 1.2 + q * .9 + q * q * .55, A = ell(ang(u)); sysAst.position.copy(A); sysAst.rotation.set(t, t * 1.3, 0); sysAst.scale.setScalar(1 + .6 * ramp(t, 14, 17));
    orbs.forEach(([p, r, w, o]) => { const g = o + u * w; p.position.set(Math.cos(g) * r, 0, Math.sin(g) * r); });
    const k = ramp(t, 13.5, 17), a = .35 + .13 * u, d = mix(5, 62, k), tgt = A.clone().multiplyScalar(1 - k).add(V(-6 * k, 0, 0)); lens(42); see(tgt.clone().add(V(Math.sin(a) * d * .8, d * mix(.25, .62, k), Math.cos(a) * d * .8)), tgt);
    const P = tg.attributes.position.array, side = V(); for (let i = 0; i < TN; i++) { const q0 = Math.max(-1.1, u - i * .017), q1 = Math.max(-1.1, u - (i + 1) * .017), p0 = ell(ang(q0)), p1 = ell(ang(q1)), n = p1.clone().sub(p0).cross(side.copy(cam.position).sub(p0)).normalize(), w0 = .17 * (1 - i / TN) * (1 + k), w1 = .17 * (1 - (i + 1) / TN) * (1 + k);
      [[p0, n, w0], [p0, n, -w0], [p1, n, w1], [p0, n, -w0], [p1, n, -w1], [p1, n, w1]].forEach(([p, m, w], j) => { P[(i * 6 + j) * 3] = p.x + m.x * w; P[(i * 6 + j) * 3 + 1] = p.y + m.y * w; P[(i * 6 + j) * 3 + 2] = p.z + m.z * w; }); } tg.attributes.position.needsUpdate = true;
    show(sys); label(A, 'Millions of years', 'adrift', win(t, 15.6, 18.2, .35), 120, -100); }],
  [18.3, (t) => { // calm
    earth.visible = false; spin(t * .6); lens(34); const k = (t - 18.3) / 4, a = -1.1 + .22 * k; see(V(Math.sin(a) * 5.6, .35, Math.cos(a) * 5.6), V(Math.cos(a) * .95, .05, -Math.sin(a) * .95)); show(space); }],
  [22.2, (t) => { // the Earth swings into view and the rock dives at it
    earth.visible = true; flood(1); earth.position.set(-20, -6, -96); earth.scale.setScalar(25); earth.rotation.set(.35, 1.75 + t * .02, 0); lens(42); spin(t * 1.4);
    const k = ramp(t, 22.2, 24.6), dive = Math.pow(cl((t - 24.3) / 2.6), 3); ast.position.set(mix(0, -17, dive), mix(0, -5, dive), mix(0, -68, dive));
    const a = mix(-1.95, .12, k), p = V(Math.sin(a) * 4.6, mix(.4, 1.1, k), Math.cos(a) * 4.6); p.z -= dive * 12; const sh = .05 * ramp(t, 25, 26.8); see(p, V(mix(-1.5, -5.2, k), mix(0, -1.2, k), mix(-1, -20, k))); cam.position.x += Math.sin(t * 61) * sh; cam.position.y += Math.sin(t * 73) * sh; show(space);
    ast.position.set(0, 0, 0); }],
  [26.9, (t) => stageShot(t)],
  [37.7, (t) => { // silence, title
    [sRex, sTri, sMam, sHum].forEach((o) => { o.visible = false; }); title.visible = true; stL.target.position.set(0, 0, 0); stL.position.set(-16, 22, 18); lens(38); const k = (t - 37.7) / 7, a = -.34 + .5 * io(k * .9 + .05);
    letters.forEach((o) => { const { x, y, z, i } = o.userData, q = cl((t - 44) / .55 - (x + 14) * .011); o.position.set(x, y, z); o.rotation.x = 0; if (q > 0) { o.position.y = y - 7 * q * q; } });
    see(V(Math.sin(a) * (29.5 - 2 * k), 5.6 - 1.4 * k, Math.cos(a) * (29.5 - 2 * k)), V(0, 2.3, 0)); show(stage); }],
  [44.6, (t) => { coastShot(t, false); }],
  [49.3, (t) => { // the globe: green poles, then the sea that splits a continent
    ast.visible = false; earth.visible = true; earth.position.set(0, 0, 0); earth.scale.setScalar(1); flood(ramp(t, 53.6, 56.2)); lens(34); const k = ramp(t, 51.7, 53.9), la = mix(-76, 41, k) * .01745, lo = mix(-20 + (t - 49.3) * 9, -99 + (t - 53) * 1.6, k) * .01745, d = mix(3.7, 2.45, ramp(t, 52.4, 56.6)) + .9 * Math.sin(k * Math.PI);
    earth.rotation.set(0, 0, 0); const dir = V(Math.cos(la) * Math.sin(lo), Math.sin(la), Math.cos(la) * Math.cos(lo)), e = V(Math.cos(lo), 0, -Math.sin(lo)), n = dir.clone().cross(e); see(dir.clone().multiplyScalar(d), V(0, 0, 0)); 
    const L = dir.clone().multiplyScalar(6).add(e.clone().multiplyScalar(-6)).add(n.multiplyScalar(5)); sSun.position.copy(L); show(space); sSun.position.set(-30, 18, 26); ast.visible = true;
    label(V(0, -1.03, 0), 'Little or no ice', 'at the poles', win(t, 50.1, 52.1, .3), 250, -150); const g = 47 * .01745, h = -104.5 * .01745; label(V(Math.cos(g) * Math.sin(h), Math.sin(g), Math.cos(g) * Math.cos(h)).multiplyScalar(1.01), 'Shallow sea', '', win(t, 54.9, 56.8, .3), 260, -120); }],
  [56.9, (t) => { coastShot(t, true); }],
];
function stageShot(t) { // rex and triceratops under the growing star, then mammal, then us
  title.visible = false; [sRex, sTri, sMam, sHum].forEach((o) => { o.visible = true; }); lens(42);
  const gone = ramp(t, 32.3, 33.9), up = ramp(t, 27.8, 29.6);
  sRex.position.set(0, -6.2 * gone, 0); sRex.rotation.y = -.35; sRex.userData.walk(t * 1.1, .28); sRex.userData.head.rotation.z = .1 + .42 * up; sRex.userData.jaw.rotation.z = -.12 - .3 * up; sTri.position.set(-6.2, -4.4 * gone, 3.4); sTri.rotation.y = -.2; sTri.userData.walk(0); sTri.userData.head.rotation.z = .3 * up;
  const hop = Math.abs(Math.sin(cl((t - 33.6) / .9) * Math.PI * 2)) * .12; sMam.position.set(14, hop, 0); sMam.rotation.y = -.55; sMam.scale.setScalar(.42); const rise = out((t - 34.7) / 1.1); sHum.position.set(17.4, -1.95 * (1 - rise), -.6); sHum.rotation.y = -1.15 + .15 * Math.sin(t);
  const [a, b] = t < 32.2 ? path(t, [[26.9, [7.6, .9, 10.5], [1.6, 3.4, 0]], [32.2, [2.2, 1.5, 13.6], [-.4, 4.3, 0]]]) : path(t, [[32.2, [2.2, 1.5, 13.6], [-.4, 4.3, 0]], [33.9, [14.35, .42, 1.55], [14.05, .2, 0]], [34.4, [14.45, .42, 1.55], [14.15, .2, 0]], [35.9, [18.6, 1.35, 4.1], [17.2, 1.05, -.6]], [37.7, [18.2, 1.5, 3.5], [17.2, 1.2, -.6]]]);
  see(a, b); const near = ramp(t, 32.6, 33.8); stL.target.position.copy(b).setY(0); stL.position.copy(stL.target.position).add(V(-9, 20, 12)); show(stage);
  const s = 1 - ramp(t, 31.9, 32.5); if (s > 0) { const x = 1690, y = 200, r = (7 + 3.2 * (t - 26.9)) * s * (1 + .08 * Math.sin(t * 9)); const g = c.createRadialGradient(x, y, 0, x, y, r * 8); g.addColorStop(0, 'rgba(255,240,170,.95)'); g.addColorStop(.2, 'rgba(255,210,31,.45)'); g.addColorStop(1, 'rgba(255,210,31,0)'); c.fillStyle = g; c.fillRect(x - r * 8, y - r * 8, r * 16, r * 16); c.fillStyle = '#fffbe0'; for (const [w, h] of [[r * 6, r * .24], [r * .24, r * 6]]) { c.beginPath(); c.ellipse(x, y, w, h, 0, 0, 7); c.fill(); } c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); }
}
function coastShot(t, close) {
  waves(t); lens(close ? 46 : 38); const u = t - 44.6;
  herd.forEach((q, i) => { const s = (t - 50) * q.v * .9, x = q.x + Math.cos(q.h) * s, z = q.z - Math.sin(q.h) * s; q.m.position.set(x, height(x, z) - .05, z); q.m.rotation.y = q.h; q.m.userData.walk(t * q.stride + i * 1.7); });
  fly.forEach((p, i) => { const s = t * 7 + i * 7 - (close ? 398 : 335); p.position.set(s, 19 + i * 2.4 + Math.sin(t + i), -26 - i * 7); p.rotation.z = .08 * Math.sin(t * .7 + i); p.userData.flap(t * 3.4 + i * 1.3); });
  cRex.visible = close; if (close) { const s = (t - 57) * 2.9, x = -12 + s, z = 8.2; cRex.position.set(x, height(x, z) - .05, z); cRex.rotation.y = -.12; cRex.userData.walk(t * 4.1, 1); const roar = win(t, 58.95, 61, .3); cRex.userData.head.rotation.z = .3 * roar + .04 * Math.sin(t * 4); cRex.userData.jaw.rotation.z = -.08 - .5 * roar; }
  let a, b; if (close) [a, b] = path(t, [[56.7, [-9, 1.9, 19], [-2, 3, -4]], [60.2, [2.6, 3, 19.5], [-2.2, 4.7, 2]]]); else [a, b] = path(t, [[44, [0, 1.6, 78], [0, 9, -40]], [49.8, [-3, 8.5, 30], [0, 7.5, -40]]]);
  see(a, b); sunG.position.set(close ? -30 : 6, close ? 34 : mix(2, 30, out(u / 5.2)), -172); sunG.lookAt(cam.position); cL.target.position.set(b.x, 0, -6); cL.position.copy(cL.target.position).add(V(close ? -34 : 10, 30, close ? 24 : -44)); show(coast);
  if (!close) { const o = win(t, 45.3, 49.1, .35), k = out((t - 45.3) / .5); c.save(); c.globalAlpha = o; txt('66 million', 110 - 60 * (1 - k), 890, 150); txt('years ago', 116 - 60 * (1 - k), 970, 74); c.restore(); }
}
await Promise.all([700, 900].map(async (w) => { const f = new FontFace('Archivo', `url(/assets/archivo-${w}.ttf)`, { weight: String(w) }); await f.load(); document.fonts.add(f); }));
const MARK = await (await fetch('/assets/voice/marks.json')).json(), VO = await (await fetch('/assets/voice/lines.json')).json();
const CTX = { T, V, C, W, H, c, cv, cam, gl, MARK, VO, cl, mix, io, out, ramp, rnd, path, mat, glow, flat, mesh, loft, pivot, eye, rex, trike, sauropod, ptero, mammal, human, rock, world, sunlight, stars, space, ast, sk1, sk2, sSun, earth, land, ocean, flood, stage, stL, floor, title, letters, sRex, sTri, sMam, sHum, coast, cL, height, waves, water, sunG, pine, fern, herd, cRex, fly, txt, scr, label, win, see, show, shade, lens, HZ }, more = (await import('./film2.js')).default(CTX), thumbs = (await import('./thumbs.js')).default(CTX, more.x);
SHOTS.push(...more.shots); window.INFO = { heart: more.heart, FLASH: more.FLASH, BOOM: more.BOOM, ENDS: more.ENDS, starts: more.starts };
window.renderAt = (t) => { more.reset(); let i = 0; while (i < SHOTS.length - 1 && t >= SHOTS[i + 1][0] - 1e-6) i++; c.globalAlpha = 1; SHOTS[i][1](t); };
window.renderThumb = (i) => { more.reset(); c.globalAlpha = 1; thumbs[i](); };
window.ready = true;
