/* Geometry: turns the anatomy data into walls you can fly through.
   Every wall lies on one smooth union of all connected tubes, so side openings are real holes. */
const V3 = THREE.Vector3, TAU = Math.PI * 2;
const clamp = (x, a, b) => Math.min(b, Math.max(a, x)), lerp = (a, b, t) => a + (b - a) * t;
const smooth = (a, b, x) => { x = clamp((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); };
const bell = (x, w) => Math.exp(-(x * x) / (w * w));
let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;

/* value noise */
const NT = new Float32Array(4096).map(() => rnd());
const nh = (x, y, z) => NT[((x * 73 + y * 157 + z * 1013) & 4095)];
function noise(x, y, z) {
  const X = Math.floor(x), Y = Math.floor(y), Z = Math.floor(z);
  let u = x - X, v = y - Y, w = z - Z; u *= u * (3 - 2 * u); v *= v * (3 - 2 * v); w *= w * (3 - 2 * w);
  return lerp(lerp(lerp(nh(X, Y, Z), nh(X + 1, Y, Z), u), lerp(nh(X, Y + 1, Z), nh(X + 1, Y + 1, Z), u), v),
    lerp(lerp(nh(X, Y, Z + 1), nh(X + 1, Y, Z + 1), u), lerp(nh(X, Y + 1, Z + 1), nh(X + 1, Y + 1, Z + 1), u), v), w);
}
const ell = (d, c, a, b) => 1 / Math.hypot(d / a, c / b);
const ridge = n => Math.pow(1 - Math.abs(2 * n - 1), 3);
const ring = (w, f, p) => Math.pow(.5 + .5 * Math.cos(TAU * w * f), p);

/* Cross-section of each tissue. c = toward the tube's "up", d = sideways, w = distance along in radii. */
const SHAPE = {
  lip: (c, d) => ell(d, c, 1.15, .9),
  mouth: (c, d, w) => ell(d, c, 1.18, .9) * (1 - .03 * smooth(.6, .9, c) * ring(w + noise(d * 3, 1, w * 2) * .3, 4, 1)),
  fauces: (c, d) => ell(d, c, 1.05, .9) * (1 - .16 * bell(Math.abs(d) - .8, .16)),
  throat: (c, d, w) => ell(d, c, 1.12, .88) * (.97 + .08 * noise(c * 3, d * 3, w * 3)),
  esoph: (c, d, w) => { const t = Math.atan2(d, c); return .94 + .1 * Math.cos(5 * t + 2.4 * noise(c, d, w * .3)) + .03 * Math.cos(9 * t + w * .3); },
  stomach: (c, d, w) => 1.06 - .24 * ridge(noise(c * 2.6 + 9, d * 2.6 + 5, w * .8)) - .08 * ridge(noise(c * 5 + 3, d * 5 + 7, w * 2)),
  plic: (c, d, w) => { const n = noise(c * 1.2 + 4, d * 1.2 + 4, w * .5); return 1.06 - (.12 + .24 * noise(c * 1.7 + 8, d * 1.7 + 2, w * 1.4)) * ring(w + n * .7, 1.7, 4); },
  ileum: (c, d, w) => 1.03 - .13 * noise(c * 1.6 + 8, d * 1.6 + 2, w * 1.1) * ring(w + noise(c + 4, d + 4, w * .4) * .7, 1.3, 4),
  colon: (c, d, w) => { const t = Math.atan2(d, c), k = Math.cos(3 * t); return 1.07 - .07 * k - (.12 + .2 * (.5 - .5 * k)) * ring(w + .16 * Math.sin(1.5 * t) + .3 * noise(1, 1, w * .5), .72, 7); },
  rectum: (c, d, w) => 1.04 - .3 * ring(w, .55, 6) * smooth(-.2, 1, Math.sin(Math.floor(w * .55 + .5) * 2.6) > 0 ? d : -d),
  larynx: (c, d) => ell(d, c, .85, 1.05),
  glottis: (c, d) => 1 / (Math.abs(d) / lerp(.5, .16, (c + 1) / 2) + Math.abs(c) / 1.05),
  trachea: (c, d, w) => (1.03 - .085 * ring(w, 1.7, 2) * smooth(-.55, -.2, c)) * (1 - .24 * smooth(-.45, -1, c)),
  bronch: (c, d, w) => (1.03 - .09 * ring(w + .3 * noise(c * 2, d * 2, w), 1.35, 2)) * (1 - .1 * smooth(-.45, -1, c)),
  alv: (c, d, w) => { let m = 0; const t = Math.atan2(d, c) / TAU * 7, q = w * 1.15;
    for (let i = -1; i < 2; i++) for (let j = -1; j < 2; j++) { const a = Math.floor(t) + i, b = Math.floor(q) + j, A = ((a % 7) + 7) % 7;
      m = Math.max(m, 1 - ((t - a - .2 - .6 * nh(A, b, 3)) ** 2 + (q - b - .2 - .6 * nh(A, b, 9)) ** 2) * 1.5); }
    return .72 + .5 * Math.sqrt(Math.max(0, m)); },
  naso: (c, d, w) => ell(d, c, 1.1, .92) * (.97 + .08 * noise(c * 3, d * 3, w * 3)),
  nose: (c, d, w) => { const lat = smooth(.05, .3, d); let m = ell(d, c, .46, 1.14);
    for (const [k, a] of [[-.72, .34], [-.1, .4], [.5, .3]]) m *= 1 - a * lat * bell(c - k - .05 * noise(1, k * 9 + 9, w), .17);
    return m; },
  nostril: (c, d) => ell(d, c, .8, 1.15),
  bile: (c, d, w) => 1.03 - .16 * ring(w + Math.atan2(d, c) / TAU, .8, 4),
  liver: (c, d, w) => .98 + .1 * noise(c * 3, d * 3, w * 2),
  heart: (c, d, w) => 1.05 - .22 * ridge(noise(c * 2 + 5, d * 2 + 5, w * .7)),
  bone: (c, d, w) => .95 + .14 * noise(c * 3, d * 3, w * 2),
  brain: (c, d, w) => 1.08 - .24 * ridge(noise(c * 2.4 + 5, d * 2.4 + 5, w * 1.6)),
  skin: (c, d) => ell(d, c, 1.06, .97)
};
for (const k in TISSUE) { const t = TISSUE[k]; t.rgb = new THREE.Color(t.c); t.f = SHAPE[k] || ((c, d, w) => .98 + .05 * noise(c * 2, d * 2, w)); t.eff ||= 1; }

/* ---------- centrelines ---------- */
const byId = {}; TUBES.forEach(t => byId[t.id] = t);
const nearest = (t, p) => { let b = 0, m = 1e9; for (let i = 0; i < t.n; i++) { const e = t.P[i].distanceToSquared(p); if (e < m) { m = e; b = i; } } return b; };

function sampleTube(t) {
  const pts = t.pts.map(p => new V3(p[0], p[1], p[2]));
  if (t.at) { const p = byId[t.parent]; t.sa = nearest(p, new V3(...t.at)); pts[0].copy(p.P[t.sa]); }
  if (t.endOn) { const o = byId[t.endOn[0]]; o.sb = nearest(o, new V3(...t.endOn[1])); pts[pts.length - 1].copy(o.P[o.sb]); }
  const curve = new THREE.CatmullRomCurve3(pts, false, 'centripetal'), N = pts.length - 1;
  Object.assign(t, {P: [], T: [], U: [], B: [], r: [], S: [], w: [], k0: [], k1: [], f: [], eff: [], mir: t.mir || 1});
  let s = 0, w = 0, up = new V3(...t.up), last = null;
  t.st = [];
  for (let i = 0; i < N; i++) {
    const a = t.pts[i], b = t.pts[i + 1];
    let x = 0; const segL = Math.max(pts[i].distanceTo(pts[i + 1]), .001);
    if (a[5]) t.st.push({i: t.P.length, name: a[5][0], text: a[5][1], cm: a[5][2]});
    while (x < 1) {
      const e = x * x * (3 - 2 * x), r = lerp(a[3], b[3], e), p = curve.getPoint((i + x) / N);
      const T = curve.getTangent((i + x) / N);
      up = up.clone().addScaledVector(T, -up.dot(T)).normalize();
      if (last) { const ds = p.distanceTo(last); s += ds; w += ds / r; }
      last = p;
      t.P.push(p); t.T.push(T); t.U.push(up); t.B.push(new V3().crossVectors(T, up).multiplyScalar(t.mir));
      t.r.push(r); t.S.push(s); t.w.push(w); t.k0.push(a[4]); t.k1.push(b[4]); t.f.push(smooth(.25, .75, x));
      t.eff.push(lerp(TISSUE[a[4]].eff, TISSUE[b[4]].eff, e));
      x += clamp(r * .055 / segL, .002, .2);
    }
  }
  const z = t.pts[N]; if (z[5]) t.st.push({i: t.P.length - 1, name: z[5][0], text: z[5][1], cm: z[5][2]});
  t.n = t.P.length; t.len = s; t.cw = new Float32Array(t.n);
  const cap = (from, dir) => { const R = t.r[from]; for (let i = from; i >= 0 && i < t.n; i += dir) { const q = Math.abs(t.S[i] - t.S[from]) / R; if (q > 1) break; const x = 1 - q; t.r[i] *= Math.sqrt(Math.max(1e-6, 1 - x * x)); t.cw[i] = smooth(.15, .6, x); } };
  if (t.cap) cap(t.n - 1, -1);
  if (t.capStart) cap(0, 1);
}

const wallR = (t, i, c, d) => { const a = TISSUE[t.k0[i]], b = TISSUE[t.k1[i]], f = t.f[i], w = t.w[i];
  return t.r[i] * (a === b || f <= 0 ? a.f(c, d, w) : f >= 1 ? b.f(c, d, w) : lerp(a.f(c, d, w), b.f(c, d, w), f)); };
const Q = new V3();
function sdf(t, p, lo, hi) {               // signed distance to tube t, searching samples lo..hi
  let b = lo, m = 1e9;
  for (let i = lo; i <= hi; i += 4) { const e = t.P[i].distanceToSquared(p); if (e < m) { m = e; b = i; } }
  for (let i = Math.max(lo, b - 4), z = Math.min(hi, b + 4); i <= z; i++) { const e = t.P[i].distanceToSquared(p); if (e < m) { m = e; b = i; } }
  Q.subVectors(p, t.P[b]); const y = Q.dot(t.U[b]), x = Q.dot(t.B[b]), h = Math.hypot(x, y) || 1e-6;
  const ends = b === 0 || b === t.n - 1;
  return (ends ? Q.length() : h) - wallR(t, b, y / h, x / h);
}
const smin = (a, b, k) => { const h = Math.max(k - Math.abs(a - b), 0) / k; return Math.min(a, b) - h * h * k / 4; };

const SEG = 88, capR = (t, i) => [t.r[i], t.cw[i] <= 0 ? 0 : i < t.n / 2 ? t.r0 ||= Math.max(...t.r.slice(0, 80)) : t.r1 ||= Math.max(...t.r.slice(-80))];
function meshTube(t) {
  const n = t.n, M = SEG + 1, V = n * M, pos = new Float32Array(V * 3), nor = new Float32Array(V * 3), uv = new Float32Array(V * 2),
    col = new Float32Array(V * 3), aP = new Float32Array(V * 4), aQ = new Float32Array(V * 3), aC = new Float32Array(V * 3), R = new Float32Array(V);
  const p = new V3(), dir = new V3(), cs = [], C = new THREE.Color(), C2 = new THREE.Color();
  for (let j = 0; j < M; j++) cs.push([Math.cos(j / SEG * TAU), Math.sin(j / SEG * TAU)]);
  const own = new Float32Array(V).fill(1), nears = [];
  for (let i = 0; i < n; i++) {
    const near = nears[i] = [];
    for (const l of t.links) {
      const o = l.o, rr = t.r[i] * 1.5; let lo = 1e9, hi = -1, k = Math.min(t.r[l.a], o.r[l.b]);
      if (Math.abs(t.S[i] - t.S[l.a]) > 9 + 4 * Math.max(t.r[l.a], o.r[l.b])) continue;
      for (let q = 0; q < o.n; q += 3) { if (Math.abs(o.S[q] - o.S[l.b]) > 14 + 3 * t.r[l.a]) continue;
        if (o.P[q].distanceTo(t.P[i]) < rr + o.r[q] * 1.5 + k * .5) { lo = Math.min(lo, q); hi = Math.max(hi, q); } }
      if (hi >= 0) near.push({o, lo: Math.max(0, lo - 4), hi: Math.min(o.n - 1, hi + 4), k: Math.max(.03, k * .45)});
    }
    const ta = TISSUE[t.k0[i]], tb = TISSUE[t.k1[i]], f = t.f[i], v = t.w[i] / TAU;
    for (let j = 0; j < M; j++) {
      const id = i * M + j, [c, s] = cs[j]; let h = wallR(t, i, c, s), g = 1, w = 1;
      C.copy(ta.rgb).lerp(tb.rgb, f);
      if (near.length) {
        dir.copy(t.U[i]).multiplyScalar(c).addScaledVector(t.B[i], s);
        const r0 = h; let best = 1e9, bo = null, e = 0;
        for (let z = 0; z < 90; z++) {
          p.copy(t.P[i]).addScaledVector(dir, h); const a = h - r0; e = a; best = 1e9;
          for (const q of near) { const b = sdf(q.o, p, q.lo, q.hi); if (b < best) { best = b; bo = q; } e = smin(e, b, q.k); }
          if (e > -.012 * t.r[i] || h > 5 * t.r[i] + 3) break; h += Math.max(-e * .8, .012 * t.r[i]);
        }
        g = (best - (h - r0)) / bo.k; w = clamp(.5 + g * .8, 0, 1);
        if (w < 1) { const oi = nearest2(bo.o, p, bo.lo, bo.hi); C.lerp(C2.copy(TISSUE[bo.o.k0[oi]].rgb).lerp(TISSUE[bo.o.k1[oi]].rgb, bo.o.f[oi]), 1 - w); }
      }
      R[id] = h; own[id] = clamp(g, -3, 3);
      const a = t.P[i], u = t.U[i], b = t.B[i];
      pos[id * 3] = a.x + (u.x * c + b.x * s) * h; pos[id * 3 + 1] = a.y + (u.y * c + b.y * s) * h; pos[id * 3 + 2] = a.z + (u.z * c + b.z * s) * h;
      const pl = h / (TAU * Math.max(...capR(t, i))); aC[id * 3] = c * pl; aC[id * 3 + 1] = s * pl; aC[id * 3 + 2] = t.cw[i];
      uv[id * 2] = j / SEG; uv[id * 2 + 1] = v;
      col[id * 3] = C.r; col[id * 3 + 1] = C.g; col[id * 3 + 2] = C.b;
      aP[id * 4] = own[id]; aP[id * 4 + 1] = lerp(ta.wet, tb.wet, f); aP[id * 4 + 2] = lerp(ta.ves, tb.ves, f);
      aQ[id * 3] = t.r[i]; aQ[id * 3 + 1] = lerp(ta.wave, tb.wave, f) * smooth(.8, 3, near.length ? g : 9); aQ[id * 3 + 2] = lerp(ta.fine, tb.fine, f);
    }
  }
  // normals (pointing inward) and crease shading
  const at = (i, j) => clamp(i, 0, n - 1) * M + ((j % SEG) + SEG) % SEG, A = new V3(), Bv = new V3();
  for (let i = 0; i < n; i++) for (let j = 0; j < M; j++) {
    const id = i * M + j, a = at(i + 1, j) * 3, b = at(i - 1, j) * 3, c = at(i, j + 1) * 3, d = at(i, j - 1) * 3;
    A.set(pos[a] - pos[b], pos[a + 1] - pos[b + 1], pos[a + 2] - pos[b + 2]); Bv.set(pos[c] - pos[d], pos[c + 1] - pos[d + 1], pos[c + 2] - pos[d + 2]);
    A.cross(Bv).normalize().multiplyScalar(-t.mir);
    if (!A.lengthSq()) A.copy(t.T[i]).negate();
    nor[id * 3] = A.x; nor[id * 3 + 1] = A.y; nor[id * 3 + 2] = A.z;
    let m = 0; for (const q of [3, 7]) m += R[at(i + q, j)] + R[at(i - q, j)] + R[at(i, j + q)] + R[at(i, j - q)];
    aP[id * 4 + 3] = own[id] < 2 ? 1 : clamp(1 - 3.2 * (R[id] - m / 8) / t.r[i], .3, 1.25);
  }
  const hangs = (i, a, b) => { const N = nears[i].length ? nears[i] : nears[i + 1]; if (!N.length) return false; p.set(0, 0, 0); for (const v of [a, a + 1, b, b + 1]) { p.x += pos[v * 3] / 4; p.y += pos[v * 3 + 1] / 4; p.z += pos[v * 3 + 2] / 4; }
    let e = sdf(t, p, Math.max(0, i - 60), Math.min(n - 1, i + 60)), k = t.r[i]; for (const q of N) { e = smin(e, sdf(q.o, p, q.lo, q.hi), q.k); k = Math.min(k, q.k * 2); } return e < -.2 * k; };
  const idx = new Uint32Array((n - 1) * SEG * 6); let q = 0;
  for (let i = 0; i < n - 1; i++) for (let j = 0; j < SEG; j++) { const a = i * M + j, b = a + M;
    // where a side passage opens, the wall jumps to the far side: drop triangles that would hang across the hole
    const lo = Math.min(R[a], R[a + 1], R[b], R[b + 1]), hi = Math.max(R[a], R[a + 1], R[b], R[b + 1]), o = Math.min(own[a], own[a + 1], own[b], own[b + 1]);
    if (!(o < 0 && hi - lo > .25 * t.r[i] && hangs(i, a, b))) idx.set([a, b, a + 1, a + 1, b, b + 1], q); q += 6; }
  const g = new THREE.BufferGeometry();
  for (const [k, a, s] of [['position', pos, 3], ['normal', nor, 3], ['uv', uv, 2], ['color', col, 3], ['aP', aP, 4], ['aQ', aQ, 3], ['aC', aC, 3]]) g.setAttribute(k, new THREE.BufferAttribute(a, s));
  g.setIndex(new THREE.BufferAttribute(idx, 1));
  t.mesh = new THREE.Mesh(g, flesh); t.mesh.frustumCulled = false; t.mesh.visible = false; t.extras = [];
}
function nearest2(t, p, lo, hi) { let b = lo, m = 1e9; for (let i = lo; i <= hi; i += 2) { const e = t.P[i].distanceToSquared(p); if (e < m) { m = e; b = i; } } return b; }

/* ---------- surface material ---------- */
function tissueTexture() {
  const N = 1024, c = document.createElement('canvas'); c.width = c.height = N;
  const x = c.getContext('2d', {willReadFrequently: true}); x.fillStyle = '#000'; x.fillRect(0, 0, N, N); x.lineCap = 'round';
  const grow = (px, py, a, w, l) => {                       // branching vessels, wrapped at the edges
    while (l-- > 0 && w > .45) {
      const nx = px + Math.cos(a) * 9, ny = py + Math.sin(a) * 9;
      x.lineWidth = w; x.strokeStyle = `rgba(255,255,255,${clamp(.25 + w * .13, 0, .9)})`;
      for (const ox of [-N, 0, N]) for (const oy of [-N, 0, N]) { if (Math.min(px, nx) + ox > N + 9 || Math.max(px, nx) + ox < -9 || Math.min(py, ny) + oy > N + 9 || Math.max(py, ny) + oy < -9) continue; x.beginPath(); x.moveTo(px + ox, py + oy); x.lineTo(nx + ox, ny + oy); x.stroke(); }
      px = (nx + N) % N; py = (ny + N) % N; a += (rnd() - .5) * .62; w *= .987;
      if (rnd() < .09) grow(px, py, a + (rnd() < .5 ? -1 : 1) * (.5 + rnd() * .5), w * .68, l * .75);
    }
  };
  for (let i = 0; i < 13; i++) grow(rnd() * N, rnd() * N, rnd() * TAU, 3 + rnd() * 4, 60 + rnd() * 50);
  const ves = x.getImageData(0, 0, N, N).data, out = new Uint8Array(N * N * 4);
  const lat = (f, s) => { const g = new Float32Array(f * f).map(() => rnd()); return (u, v) => { u *= f; v *= f; const X = Math.floor(u), Y = Math.floor(v); let a = u - X, b = v - Y; a *= a * (3 - 2 * a); b *= b * (3 - 2 * b);
    const G = (i, j) => g[((j % f + f) % f) * f + (i % f + f) % f]; return lerp(lerp(G(X, Y), G(X + 1, Y), a), lerp(G(X, Y + 1), G(X + 1, Y + 1), a), b); }; };
  const oct = [5, 11, 23, 47, 97].map(lat), F = 40, cx = [...Array(F * F)].map(() => [rnd(), rnd()]), fineN = lat(200);
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
    const u = i / N, v = j / N, o = (j * N + i) * 4; let f = 0, a = .5; for (const q of oct) { f += q(u, v) * a; a *= .5; }
    const X = Math.floor(u * F), Y = Math.floor(v * F); let m = 9;
    for (let p = -1; p < 2; p++) for (let q = -1; q < 2; q++) { const e = cx[((Y + q + F) % F) * F + (X + p + F) % F]; m = Math.min(m, (u * F - X - p - e[0]) ** 2 + (v * F - Y - q - e[1]) ** 2); }
    out[o] = f * 262; out[o + 1] = ves[o]; out[o + 2] = 255 * clamp(1 - Math.sqrt(m) * 1.05, 0, 1); out[o + 3] = 255 * fineN(u, v);
  }
  const t = new THREE.DataTexture(out, N, N, THREE.RGBAFormat); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true; return t;
}
const U = {map: {value: null}, time: {value: 0}, uR: {value: 1}, still: {value: 0}, lamp: {value: 1}, res: {value: new THREE.Vector2(1, 1)}};
const flesh = new THREE.ShaderMaterial({uniforms: U, side: THREE.DoubleSide, vertexColors: true,
  vertexShader: `attribute vec4 aP; attribute vec3 aQ, aC; varying vec3 vK; uniform float time, still; varying vec3 vP, vN, vC; varying vec2 vU; varying vec4 vA; varying vec3 vQ;
  void main(){ vU=uv; vK=aC; vA=aP; vQ=aQ; vC=color; vec3 p=position;
    p+=normal*aQ.x*aQ.y*(1.-still)*sin(uv.y*7.-time*1.7);
    #ifdef USE_INSTANCING
      vec4 q=viewMatrix*instanceMatrix*vec4(p,1.); vN=mat3(viewMatrix)*mat3(instanceMatrix)*normal;
    #else
      vec4 q=modelViewMatrix*vec4(p,1.); vN=normalMatrix*normal;
    #endif
    vP=q.xyz; gl_Position=projectionMatrix*q; }`,
  fragmentShader: `uniform sampler2D map; uniform float time, uR, lamp; uniform vec2 res; varying vec3 vP, vN, vC; varying vec2 vU; varying vec4 vA; varying vec3 vQ;
  varying vec3 vK; vec4 t1, t2, t3;
  // one layer of surface detail: height slope in xy, colour maps added into t1..t3
  #define HGT(a,b,c) (a.r*.5 + b.r*.22*(.5+vQ.z) + (a.b*.10+b.b*.055)*vQ.z + c.g*.05*vA.z)
  #define LAYER(NAME,TX) vec2 NAME(vec2 p, float w){ vec2 dx=dFdx(p), dy=dFdy(p); if(abs(dx.x)>.5||abs(dy.x)>.5){dx.x=0.;dy.x=0.;} \
    vec2 u=p; vec4 a=TX(2.), b=TX(5.), c=TX(3.); float h=HGT(a,b,c); t1+=w*a; t2+=w*c; t3+=w*b; \
    u=p+dx; a=TX(2.); b=TX(5.); c=TX(3.); float hx=HGT(a,b,c); u=p+dy; a=TX(2.); b=TX(5.); c=TX(3.); return w*vec2(hx-h,HGT(a,b,c)-h); }
  #define T0(k) texture2D(map,u*k)
  #define T1(k) textureGrad(map,u*k,dx*k,dy*k)
  LAYER(wall,T0)
  LAYER(capEnd,T1)
  vec3 aces(vec3 x){ return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.); }
  void main(){
    if(vA.x<-.55) discard;
    vec3 V=normalize(-vP), N=normalize(vN); if(dot(N,V)<0.) N=-N;
    t1=t2=t3=vec4(0.); vec2 dh=vec2(0.), kd=vK.xy; float k=vK.z;
    dh+=wall(vU,1.-k); if(k>.001) dh+=capEnd(kd,k); dh*=vQ.x*.3;
    vec3 sx=dFdx(vP), sy=dFdy(vP), r1=cross(sy,N), r2=cross(N,sx); float det=dot(sx,r1);
    vec3 G=sign(det)*(dh.x*r1+dh.y*r2); vec3 B=normalize(abs(det)*N-G+1e-9*N);
    float ves=smoothstep(.12,.75,t2.g)+.55*smoothstep(.12,.8,t3.g);
    vec3 c=vC*mix(.68,1.22,smoothstep(.25,.75,t1.r))*mix(.86,1.1,t3.r);
    c=mix(c,c*vec3(1.08,.86,.82),smoothstep(.45,.75,t3.r)*.6);
    c=mix(c,c*vec3(.72,.2,.2),clamp(ves*vA.z,0.,.85));
    c=mix(c,c*vec3(1.12,1.04,.92),t1.b*vQ.z*.45);
    float d=length(vP)/uR, ao=vA.w, fall=mix(.42,1.,smoothstep(.1,1.7,d))/(1.+d*d*.15);
    float dif=0., spec=0.;
    for(int i=0;i<2;i++){ vec3 L=normalize(vec3(i==0?-.62:.68,i==0?.4:-.2,0.)*uR-vP), H=normalize(L+V);
      dif+=.5*(max(dot(B,L),0.)*.86+.14); float nh=max(dot(B,H),0.);
      spec+=pow(nh,170.)*1.5+pow(nh,24.)*.08; }
    spec*=.12+.88*smoothstep(.25,1.6,d);
    float rim=pow(1.-max(dot(B,V),0.),3.);
    vec3 sss=mix(vec3(1.),vec3(1.,.42,.32),clamp(1.-dif*1.15,0.,1.)*.75);
    vec3 col=c*sss*(dif*1.9*ao*fall+.02);
    col+=vec3(1.,.93,.88)*spec*vA.y*fall*(.1+1.05*smoothstep(.4,.72,t3.r))*mix(.5,1.1,t1.a)*min(ao,1.);
    col+=vec3(.9,.45,.36)*rim*.16*vA.y*fall*ao;
    if(vQ.z<0.){ float pu=pow(.5+.5*sin(vU.x*9.-time*2.6+vQ.y*0.+vA.z*20.),14.); col=vC*(.25+dif*.7)*fall*1.6+vec3(1.,.72,.42)*pu*1.5*fall; }
    col=mix(vec3(.030,.006,.006),col,exp(-d*d*.0042));
    vec2 q=gl_FragCoord.xy/res-.5; col=aces(col*1.15*lamp*(1.-1.15*smoothstep(.12,.62,dot(q,q)*1.25+.02))); gl_FragColor=vec4(pow(col,vec3(1./2.2)),1.); }`});
flesh.extensions = {derivatives: true};

/* give any plain geometry the attributes the tissue material needs */
function dress(g, hex, {wet = 1, ves = 0, fine = .1, size = 1, ao, mat, wave = 0} = {}) {
  const n = g.attributes.position.count, C = new THREE.Color(hex), col = new Float32Array(n * 3), p = new Float32Array(n * 4), q = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) { col.set([C.r, C.g, C.b], i * 3); p.set([1, wet, ves, ao ? ao(i) : 1], i * 4); q.set([size, wave, fine], i * 3); }
  g.setAttribute('color', new THREE.BufferAttribute(col, 3)); g.setAttribute('aP', new THREE.BufferAttribute(p, 4)); g.setAttribute('aQ', new THREE.BufferAttribute(q, 3));
  return new THREE.Mesh(g, flesh);
}
function bend(g, fn) { const a = g.attributes.position, v = new V3(); for (let i = 0; i < a.count; i++) { v.fromBufferAttribute(a, i); fn(v); a.setXYZ(i, v.x, v.y, v.z); } g.computeVertexNormals(); return g; }

/* ---------- loose parts: teeth, tongue, uvula, epiglottis, ear bones, neurons, cells ---------- */
function addParts(scene) {
  const put = (tube, p, m) => { const t = byId[tube]; m.visible = false; m.frustumCulled = true; scene.add(m); t.extras.push({m, i: nearest(t, p)}); };
  const pow = (v, e) => Math.sign(v) * Math.pow(Math.abs(v), e);
  const arch = a => new V3(2.5 * Math.sin(a), 0, 3.7 + 4.75 * Math.cos(a));
  const W = [.86, .68, .76, .72, .72, 1.02, 1];
  for (const top of [1, -1]) {
    for (const side of [1, -1]) {
      let a = 0, want = 0, run = 0;
      W.forEach((w0, k) => {
        const w = top > 0 ? w0 : w0 * (k < 2 ? .74 : 1.02); want += w / 2;
        while (run < want) { run += arch(a).distanceTo(arch(a + .004)); a += .004; }
        want += w / 2;
        const p = arch(a), q = arch(a + .01), molar = k > 4, pre = k > 2, D = molar ? .98 : pre ? .74 : .36, H = molar ? .62 : pre ? .7 : k === 2 ? .92 : .84;
        const g = bend(new THREE.SphereGeometry(1, 26, 20), v => {
          let x = pow(v.x, .5), y = pow(v.y, .55), z = pow(v.z, .5); const e = -top * y;   // e = 1 at the biting edge
          if (pre) { if (e > .3) y += top * .3 * (e - .3) * (molar ? 1 - Math.abs(Math.cos(x * 1.7) * Math.cos(z * 1.7)) * -.1 + bell(x, .3) + bell(z, .3) : bell(z, .4) * 1.5); }
          else { z *= 1 - .55 * smooth(-.2, 1, e); if (k === 2) x *= 1 - .5 * smooth(.2, 1, e); }
          x *= .84 + .16 * smooth(-1, .3, e);
          v.set(x * w * .485, y * H, z * D / 2);
        });
        const m = dress(g, '#e6d8b8', {wet: .95, fine: 0, size: .12, ao: i => { const y = -top * g.attributes.position.getY(i) / H; return .55 + .5 * smooth(-.9, .3, y); }});
        m.position.set(p.x * side, top * 1.52, p.z); m.rotation.y = Math.atan2(-(q.z - p.z), (q.x - p.x)) * side; m.rotation.x = 0; put('gi', p, m);
      });
    }
    const gp = []; for (let a = -1.62; a <= 1.63; a += .1) gp.push(arch(a).setY(top * (2.18 + .06 * Math.cos(a * 22))));
    put('gi', gp[16], dress(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(gp), 120, .56, 18), '#c9605c', {ves: .5, fine: .3, size: .5}));
  }
  const tg = bend(new THREE.SphereGeometry(1, 110, 80), v => {
    const z = v.z, x = v.x; let y = v.y; const top = smooth(-.1, .5, y);
    v.set(x * (1.95 - .5 * smooth(.2, 1, z)), y * 1.15 - .2 * bell(x, .16) * top * smooth(-.9, -.3, z) - .35 * smooth(.4, 1, z) - .5 * smooth(-.55, -1, z) + .07 * noise(x * 5 + 9, 3, z * 7 + 9) * top, z * 3.35);
  });
  const tm = dress(tg, '#c4605c', {wet: .75, ves: .12, fine: 2.4, size: 1.5}); tm.position.set(0, -1.72, 4.55); put('gi', new V3(0, 0, 4.5), tm);
  const ug = bend(new THREE.SphereGeometry(1, 30, 40), v => { const y = v.y; v.set(v.x * (.24 + .1 * smooth(.2, 1, y) + .07 * bell(y + .65, .3)), y * .72, v.z * .24 + .12 * smooth(0, -1, y)); });
  const um = dress(ug, '#cb5a55', {ves: .6, size: .5}); um.position.set(0, .82, 2.05); put('gi', new V3(0, 0, 2), um);
  for (const s of [1, -1]) { const m = dress(bend(new THREE.SphereGeometry(1, 40, 40), v => { const k = 1 - .16 * ridge(noise(v.x * 3 + 5, v.y * 3 + 5, v.z * 3 + 5)); v.set(v.x * .5 * k, v.y * .85 * k, v.z * .5 * k); }), '#bd4f4a', {ves: .8, fine: .8, size: .7}); m.position.set(s * 1.72, -.6, 1.35); put('gi', new V3(0, -1, 1.2), m); }
  const eg = new THREE.PlaneGeometry(2, 2, 40, 40);
  bend(eg, v => { const y = (v.y + 1) / 2, w = .82 * Math.sqrt(Math.max(.02, 1 - Math.pow(Math.abs(y * 1.35 - .62), 2.4) * 1.6)) * smooth(-.25, .25, y); const x = v.x * w; v.set(x, -6.75 + y * 1.75, 1.95 - .55 * y * y + .55 * x * x - .1 * y); });
  put('gi', new V3(0, -5.8, .4), dress(eg, '#dda08e', {ves: .75, size: .7}));
  // ear: drum and the three small bones
  const E = byId.ear, ei = E.n - 1, ec = new V3(-6.55, 6.38, -1), drum = dress(new THREE.CircleGeometry(.62, 48), '#cfa593', {wet: 1.1, ves: .45, size: .3, fine: 0});
  drum.position.copy(ec); drum.lookAt(E.P[Math.floor(E.n * .75)]); put('ear', E.P[ei], drum);
  const bone = (pts, r) => put('ear', E.P[ei], dress(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(p => new V3(...p))), 30, r, 12), '#e8dcc0', {wet: .5, size: .1, ves: .1}));
  bone([[-6.48, 6.25, -1], [-6.4, 6.5, -1.02], [-6.28, 6.72, -1.05]], .055); bone([[-6.28, 6.72, -1.05], [-6.12, 6.66, -1.2], [-6.05, 6.4, -1.3]], .06); bone([[-6.05, 6.4, -1.3], [-5.95, 6.36, -1.46], [-5.88, 6.34, -1.58]], .035);
  for (const p of [[-6.28, 6.74, -1.05], [-6.14, 6.68, -1.18]]) { const m = dress(new THREE.SphereGeometry(.1, 20, 20), '#e8dcc0', {wet: .5, size: .1}); m.position.set(...p); put('ear', E.P[ei], m); }
  // neurons
  for (const id of ['smell', 'blood']) {
    const t = byId[id], e = t.P[t.n - 1], c = t.P[nearest(t, new V3(...t.pts[t.pts.length - 2].slice(0, 3)))], ax = e.clone().sub(c).normalize();
    for (let k = 0; k < 26; k++) {
      const f = rnd(), o = c.clone().lerp(e, f * 1.1 - .1), q = new V3(rnd() - .5, rnd() - .5, rnd() - .5); q.addScaledVector(ax, -q.dot(ax)).normalize();
      const s = o.addScaledVector(q, .55 + rnd() * .75), hue = ['#d8b7a8', '#c9a0b4', '#e0c49a'][k % 3], G = [new THREE.SphereGeometry(.085, 16, 12)];
      for (let b = 0; b < 6; b++) { const pts = [new V3()], d = new V3(rnd() - .5, rnd() - .5, rnd() - .5).normalize(); let x = new V3(); for (let z = 0; z < 6; z++) { d.add(new V3(rnd() - .5, rnd() - .5, rnd() - .5).multiplyScalar(.7)).normalize(); x = x.clone().addScaledVector(d, .15 + (b ? 0 : .12)); pts.push(x); }
        const tg = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 26, .017, 6), P = tg.attributes.position, uvs = tg.attributes.uv;
        for (let i = 0; i < P.count; i++) { const a = Math.floor(i / 7) / 26, cc = new THREE.CatmullRomCurve3(pts); const m = 1.9 - 1.55 * a; const o2 = tg.userData.c ||= cc.getSpacedPoints(26); const w = o2[Math.floor(i / 7)]; P.setXYZ(i, w.x + (P.getX(i) - w.x) * m, w.y + (P.getY(i) - w.y) * m, w.z + (P.getZ(i) - w.z) * m); }
        G.push(tg); }
      for (const g of G) { const m = dress(g, hue, {wet: .4, ves: (k * .37) % 1, fine: -1, size: .02}); m.position.copy(s); put(id, s, m); }
    }
  }
  // red blood cells
  const rg = bend(new THREE.SphereGeometry(1, 24, 16), v => { const r = Math.hypot(v.x, v.z); v.y *= .16 + .24 * smooth(.1, .75, r); });
  const rb = dress(rg, '#c22a22', {wet: .8, fine: .1, size: .3}), im = new THREE.InstancedMesh(rg, flesh, 150);
  im.frustumCulled = false; im.visible = false; scene.add(im);
  im.userData.seeds = [...Array(150)].map(() => [rnd() * 26, Math.sqrt(rnd()) * .72 + .16, rnd() * TAU, rnd() * TAU, rnd() * 6, .7 + rnd() * .6]);
  // stiff hairs inside both nostrils
  for (const id of ['nose', 'noseL']) { const t = byId[id], a = nearest(t, new V3(t.pts[t.pts.length - 2][0], 3.75, 10.1));
    for (let k = 0; k < 95; k++) { const i = Math.min(t.n - 4, a + Math.floor(rnd() * (t.n - a) * .8)), th = rnd() * TAU, c = Math.cos(th), d = Math.sin(th), r = wallR(t, i, c, d), root = t.P[i].clone().addScaledVector(t.U[i], c * r).addScaledVector(t.B[i], d * r);
      const inn = t.P[i].clone().sub(root).normalize(), L = .22 + rnd() * .24, tip = root.clone().addScaledVector(inn, L * .75).addScaledVector(t.T[i], L * (.4 + rnd() * .6)), mid = root.clone().addScaledVector(inn, L * .6);
      const cv = new THREE.QuadraticBezierCurve3(root, mid, tip), g = new THREE.TubeGeometry(cv, 10, .011, 5), P = g.attributes.position; for (let q = 0; q < P.count; q++) { const f = Math.floor(q / 6) / 10, o = cv.getPointAt(f), m = 1 - .85 * f; P.setXYZ(q, o.x + (P.getX(q) - o.x) * m, o.y + (P.getY(q) - o.y) * m, o.z + (P.getZ(q) - o.z) * m); }
      put(id, root, dress(g, '#3a2016', {wet: .5, size: .01, fine: 0})); } }
  // daylight at the open ends
  const daylight = new THREE.ShaderMaterial({side: THREE.DoubleSide, vertexShader: 'varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec2 u;void main(){float r=length(u-.5)*2.;gl_FragColor=vec4(mix(vec3(1.,.985,.95),vec3(.93,.72,.56),smoothstep(.1,.75,r)),1.);}'});
  for (const t of TUBES) if (t.open) for (const [i, on] of [[t.n - 1, 1]]) {
    const m = new THREE.Mesh(new THREE.CircleGeometry(t.r[i] * 1.6, 40), daylight);
    m.position.copy(t.P[i]).addScaledVector(t.T[i], .02); m.lookAt(m.position.clone().add(t.T[i])); put(t.id, t.P[i], m);
  }
  return im;
}

/* ---------- routes ---------- */
function makeRoute(dest) {
  const chain = []; for (let t = byId[dest.tube]; t; t = byId[t.parent]) chain.unshift(t);
  const legs = chain.map((t, k) => { const from = k ? (t.joinEnd ? t.sb : 0) : 0, nx = chain[k + 1]; let to = nx ? (nx.joinEnd ? t.n - 1 : nx.sa) : t.n - 1; return {t, from, to, dir: to < from ? -1 : 1}; });
  const walk = (t, i, dir, d) => { const s = t.S[i]; while (i + dir >= 0 && i + dir < t.n && Math.abs(t.S[i] - s) < d) i += dir; return i; };
  legs.forEach((l, k) => {
    l.a = l.from; l.b = l.to;
    if (k) { const p = legs[k - 1], R = Math.max(p.t.r[p.to] * p.t.eff[p.to], l.t.r[l.from] * .9); l.a = walk(l.t, l.from, l.dir, Math.min(.75 * R, l.t.len * .4)); p.b = walk(p.t, p.to, -p.dir, Math.min(.7 * R, Math.abs(p.t.S[p.to] - p.t.S[p.from]) * .45)); }
    else l.a = walk(l.t, 0, 1, .1);
  });
  const L = legs[legs.length - 1], e = L.t.n - 1; if (!L.t.open) { const R = Math.max(...L.t.r.slice(-60)); L.b = walk(L.t, e, -1, (L.t.stop || 1.25) * R); } else L.b = walk(L.t, e, -1, 1.5 * L.t.r[e]);
  const R = {P: [], r: [], u: [], tube: [], i: [], dest, st: [], forks: []};
  const push = (p, r, t, i) => { const n = R.P.length; R.u.push(n ? R.u[n - 1] + p.distanceTo(R.P[n - 1]) / r : 0); R.P.push(p); R.r.push(r); R.tube.push(t); R.i.push(i); };
  legs.forEach((l, k) => {
    if (l.dir * (l.b - l.a) < 1) l.b = l.a;
    if (k) { // rounded corner between passages
      const p = legs[k - 1], A = p.t.P[p.b], B = l.t.P[l.a], h = A.distanceTo(B) * .42, a = A.clone().addScaledVector(p.t.T[p.b], h * p.dir), b = B.clone().addScaledVector(l.t.T[l.a], -h * l.dir);
      const c = new THREE.CubicBezierCurve3(A, a, b, B), ra = p.t.r[p.b] * p.t.eff[p.b], rb = l.t.r[l.a] * l.t.eff[l.a];
      for (let q = 1; q < 40; q++) { const x = q / 40; push(c.getPoint(x), Math.exp(lerp(Math.log(ra), Math.log(rb), smooth(.25, 1, x))), x < .6 ? p.t : l.t, x < .6 ? p.b : l.a); }
    }
    for (let i = l.a; ; i += l.dir) { push(l.t.P[i], l.t.r[i] * l.t.eff[i], l.t, i); if (i === l.b) break; }
  });
  R.n = R.P.length; R.len = R.u[R.n - 1];
  // the light follows a smoothed radius and brightens for the chamber ahead
  const sm = A => { for (let k = 0; k < 2; k++) { let v = A[0]; for (let i = 0; i < R.n; i++) { v += (A[i] - v) * .06; A[i] = v; } v = A[R.n - 1]; for (let i = R.n - 1; i >= 0; i--) { v += (A[i] - v) * .06; A[i] = v; } } return A; };
  R.L = sm(R.r.map((r, i) => { let m = r; for (let q = i; q < R.n && R.u[q] < R.u[i] + 3.5; q += 3) m = Math.max(m, .8 * R.r[q]); return m; }));
  R.R = R.r.slice(); for (let k = 0; k < 2; k++) { let v = R.R[0]; for (let i = 0; i < R.n; i++) { v += (R.R[i] - v) * .06; R.R[i] = v; } v = R.R[R.n - 1]; for (let i = R.n - 1; i >= 0; i--) { v += (R.R[i] - v) * .06; R.R[i] = v; } }
  R.T = R.P.map((p, i) => R.P[Math.min(R.n - 1, i + 6)].clone().sub(R.P[Math.max(0, i - 6)]).normalize());
  let up = new V3(0, 1, 0); const Y = new V3(0, 1, 0), pv = new V3();
  R.U = R.T.map((T, i) => { const ds = i ? R.u[i] - R.u[i - 1] : 0; up = up.clone().addScaledVector(T, -up.dot(T)).normalize(); pv.copy(Y).addScaledVector(T, -Y.dot(T)); const m = pv.length();
    if (m > .35) { pv.normalize(); if (up.dot(pv) < -.95) pv.addScaledVector(new V3().crossVectors(T, up), .6).normalize(); up.addScaledVector(pv, Math.min(.5, ds * 1.1 * (m - .35))).normalize(); } return up; });
  // stations and forks along the way
  legs.forEach((l, k) => {
    const uOf = i => { let b = -1, m = 1e9; for (let q = 0; q < R.n; q++) if (R.tube[q] === l.t) { const e = Math.abs(R.i[q] - i); if (e < m) { m = e; b = q; } } return R.u[b]; };
    for (const s of l.t.st) if (l.dir > 0 ? s.i >= l.from - 2 && s.i <= l.to : s.i <= l.from && s.i >= l.to) R.st.push({...s, u: uOf(s.i)});
    if (k && !l.t.st.some(s => l.dir * (s.i - l.from) >= -2 && s.i <= l.from + 40)) { const s = [...l.t.st].reverse().find(s => s.i <= l.from); if (s && l.t.joinEnd) R.st.push({...s, u: uOf(l.a)}); }
    for (const c of TUBES) if (c.parent === l.t.id && !c.stub && (l.dir > 0 ? (c.joinEnd ? c === legs[k + 1]?.t : c.sa >= l.from - 5 && c.sa <= l.to) : c.sa <= l.from && c.sa >= l.to)) if (!c.joinEnd) R.forks.push({c, u: uOf(c.sa), taken: c === legs[k + 1]?.t});
  });
  R.st.sort((a, b) => a.u - b.u || a.cm - b.cm); if (R.st[0]) R.st[0].u = 0;
  R.forks.sort((a, b) => a.u - b.u);
  return R;
}
