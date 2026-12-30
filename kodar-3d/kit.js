// Small modelling kit: material library, panel builder, and a Part that merges geometry per material.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

export const V = (x, y, z) => new THREE.Vector3(x, y, z);
export const box = (x, y, z) => new THREE.BoxGeometry(x, y, z);
export const rbox = (x, y, z, r = .015, s = 3) => new RoundedBoxGeometry(x, y, z, s, Math.min(r, x / 2.01, y / 2.01, z / 2.01));
export const cyl = (r, h, n = 24, r2 = r) => new THREE.CylinderGeometry(r2, r, h, n);
export const tor = (R, r, n = 32, a = Math.PI * 2) => new THREE.TorusGeometry(R, r, 10, n, a);
export const tube = (pts, r, n = 32, closed = false, k = 8) =>
  new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(p => V(...p)), closed, 'catmullrom', .3), n, r, k, closed);
export const plane = (w, h) => new THREE.PlaneGeometry(w, h);
export const H = Math.PI / 2;

export function rng(s) { return () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

export function canvasTex(w, h, draw, { srgb = true, rep } = {}) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c);
  if (srgb) t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 8;
  if (rep) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); }
  return t;
}

// Part: everything is authored in vehicle space. `flip` mirrors it to the other side (z -> -z).
export class Part {
  constructor(name, parent, pivot = [0, 0, 0], flip = false) {
    this.g = new THREE.Group(); this.g.name = name; this.flip = flip; this.o = pivot;
    this.g.position.set(pivot[0], pivot[1], flip ? -pivot[2] : pivot[2]);
    parent.add(this.g); this.m = new Map();
  }
  add(geo, mat, p = [0, 0, 0], r = [0, 0, 0], s = 1, keep = false) {
    const g = geo.index ? geo.toNonIndexed() : geo.clone();
    for (const k of Object.keys(g.attributes)) if (!['position', 'normal', 'uv'].includes(k)) g.deleteAttribute(k);
    if (!g.attributes.uv) g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(g.attributes.position.count * 2), 2));
    const q = new THREE.Quaternion().setFromEuler(new THREE.Euler(r[0], r[1], r[2], 'YXZ'));
    g.applyMatrix4(new THREE.Matrix4().compose(V(...p), q, typeof s === 'number' ? V(s, s, s) : V(...s)));
    if (this.flip && !keep) mirror(g);
    g.translate(-this.o[0], -this.o[1], this.flip ? this.o[2] : -this.o[2]);
    if (!this.m.has(mat)) this.m.set(mat, []);
    this.m.get(mat).push(g); return this;
  }
  both(geo, mat, p, r = [0, 0, 0], s = 1) { // add on both sides of the centreline
    this.add(geo, mat, p, r, s);
    const o = this.flip; this.flip = !o;
    if (this.o[2]) throw Error('both() needs a centred part');
    this.add(geo, mat, p, r, s); this.flip = o; return this;
  }
  build() {
    for (const [mat, list] of this.m) {
      const me = new THREE.Mesh(mergeGeometries(list), mat);
      me.name = this.g.name + '_' + mat.name; me.castShadow = !mat.transparent; me.receiveShadow = !mat.transparent;
      this.g.add(me);
    }
    this.m.clear(); return this;
  }
}
function mirror(g) {
  for (const k of ['position', 'normal']) { const a = g.attributes[k]; for (let i = 0; i < a.count; i++) a.setZ(i, -a.getZ(i)); }
  for (const k of ['position', 'normal', 'uv']) {
    const { array: a, itemSize: n } = g.attributes[k];
    for (let i = 0; i < a.length; i += 3 * n) for (let j = 0; j < n; j++) { const t = a[i + n + j]; a[i + n + j] = a[i + 2 * n + j]; a[i + 2 * n + j] = t; }
  }
}

// Panel builder: takes a 2D outline, folds it over a surface function, adds a bevelled edge and thickness.
const area = p => p.reduce((s, a, i) => { const b = p[(i + 1) % p.length]; return s + a[0] * b[1] - b[0] * a[1]; }, 0) / 2;
function clip(poly, ax, v, keepLow) {
  const out = [], ok = p => keepLow ? p[ax] <= v + 1e-7 : p[ax] >= v - 1e-7;
  poly.forEach((a, i) => {
    const b = poly[(i + 1) % poly.length], A = ok(a), B = ok(b);
    if (A) out.push(a);
    if (A !== B) { const t = (v - a[ax]) / (b[ax] - a[ax]); out.push([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]); }
  });
  return out.filter((p, i) => { const q = out[(i + 1) % out.length]; return Math.hypot(p[0] - q[0], p[1] - q[1]) > 1e-6; });
}
function inset(p, d) {
  const n = p.length;
  return p.map((b, i) => {
    const a = p[(i + n - 1) % n], c = p[(i + 1) % n];
    const n1 = nrm(a, b), n2 = nrm(b, c), k = Math.max(.35, 1 + n1[0] * n2[0] + n1[1] * n2[1]);
    return [b[0] + (n1[0] + n2[0]) * d / k, b[1] + (n1[1] + n2[1]) * d / k];
  });
}
const nrm = (a, b) => { const x = b[0] - a[0], y = b[1] - a[1], l = Math.hypot(x, y) || 1; return [-y / l, x / l]; };
export function panel(poly, surf, { t = .04, d = 0, b = .006 } = {}) {
  let p = area(poly) < 0 ? [...poly].reverse() : poly;
  const ub = surf.u || [], vb = surf.v || [], pos = [], uv = [];
  const sub = [];
  p.forEach((a, i) => {
    const c = p[(i + 1) % p.length], ts = [];
    ub.forEach(v => ts.push((v - a[0]) / (c[0] - a[0]))); vb.forEach(v => ts.push((v - a[1]) / (c[1] - a[1])));
    sub.push(a);
    ts.filter(k => k > .001 && k < .999).sort((x, y) => x - y).forEach(k => sub.push([a[0] + (c[0] - a[0]) * k, a[1] + (c[1] - a[1]) * k]));
  });
  const ins = b ? inset(sub, b) : sub;
  const put = (q, dd) => { pos.push(...surf.f(q[0], q[1], dd)); uv.push(q[0], q[1]); };
  const face = (pl, dd, rev) => {
    const U = [-9, ...ub, 9], W = [-9, ...vb, 9];
    for (let i = 0; i < U.length - 1; i++) for (let j = 0; j < W.length - 1; j++) {
      let c = clip(clip(pl, 0, U[i], false), 0, U[i + 1], true); c = clip(clip(c, 1, W[j], false), 1, W[j + 1], true);
      if (c.length < 3 || Math.abs(area(c)) < 1e-7) continue;
      const vs = c.map(q => new THREE.Vector2(...q));
      for (const f of THREE.ShapeUtils.triangulateShape(vs, [])) for (const k of rev ? [f[0], f[2], f[1]] : f) put(c[k], dd);
    }
  };
  face(ins, d, false); face(sub, d - t, true);
  const wall = (A, da, B, db) => A.forEach((_, i) => { const j = (i + 1) % A.length; put(B[i], db); put(B[j], db); put(A[j], da); put(B[i], db); put(A[j], da); put(A[i], da); });
  if (b) wall(ins, d, sub, d - b);
  wall(sub, d - b, sub, d - t);
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.computeVertexNormals(); return g;
}
export function frame(P, outer, inner, surf, mat, o = {}) {
  outer.forEach((a, i) => { const j = (i + 1) % outer.length; P.add(panel([a, outer[j], inner[j], inner[i]], surf, { b: 0, ...o }), mat); });
}
export const lerpT = (X, Y, x) => { let i = 0; while (i < X.length - 2 && x > X[i + 1]) i++; return Y[i] + (Y[i + 1] - Y[i]) * (x - X[i]) / (X[i + 1] - X[i]); };
// quad strip between two 3D polylines
export function strip(A, B) {
  const p = []; for (let i = 0; i < A.length - 1; i++) p.push(...A[i], ...B[i], ...B[i + 1], ...A[i], ...B[i + 1], ...A[i + 1]);
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.computeVertexNormals(); return g;
}
