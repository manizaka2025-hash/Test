// Modelling kit, carried over from the Kodar project: geometry helpers and a Part that merges geometry per material.
// New here: every surface gets texture coordinates in metres, so materials stay true to scale.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

export const H = Math.PI / 2;
export const V = (x, y, z) => new THREE.Vector3(x, y, z);
export const box = (x, y, z) => new THREE.BoxGeometry(x, y, z);
export const rbox = (x, y, z, r = .015, s = 2) => new RoundedBoxGeometry(x, y, z, s, Math.min(r, x / 2.01, y / 2.01, z / 2.01));
export const cyl = (r, h, n = 24, top = r) => new THREE.CylinderGeometry(top, r, h, n);
export const ball = (r, n = 20) => new THREE.SphereGeometry(r, n, Math.ceil(n * .7));
export const tor = (R, r, n = 32, a = Math.PI * 2) => new THREE.TorusGeometry(R, r, 8, n, a);
export const plane = (w, h) => new THREE.PlaneGeometry(w, h);
export const lathe = (pts, n = 28) => new THREE.LatheGeometry(pts.map(p => new THREE.Vector2(...p)), n);
export const tube = (pts, r, n = 24, k = 8) => new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(p => V(...p)), false, 'catmullrom', .3), n, r, k);
export function rng(s) { return () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

export function canvasTex(w, h, draw) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}

// Interior parts use copies of the shared materials, so each floor can be lit by its own light probe.
export const probes = { g: [], u: [] }, copies = new Map();
function probed(mat, k) {
  if (!k || mat.userData.noProbe) return mat;
  const id = mat.uuid + k; if (copies.has(id)) return copies.get(id);
  const c = mat.clone(); c.name = mat.name; c.onBeforeCompile = mat.onBeforeCompile; c.customProgramCacheKey = mat.customProgramCacheKey; c.userData.base = mat; copies.set(id, c); probes[k].push(c); return c;
}
export const each = (mat, fn) => { fn(mat); for (const c of copies.values()) if (c.userData.base === mat) fn(c); };

export class Part {
  constructor(name, parent, pivot = [0, 0, 0], probe = null) {
    this.g = new THREE.Group(); this.g.name = name; this.o = pivot; this.probe = probe;
    this.g.position.set(...pivot); parent.add(this.g); this.m = new Map();
  }
  add(geo, mat, p = [0, 0, 0], r = [0, 0, 0], s = 1) {
    const g = geo.index ? geo.toNonIndexed() : geo.clone();
    for (const k of Object.keys(g.attributes)) if (!['position', 'normal', 'uv'].includes(k)) g.deleteAttribute(k);
    const q = new THREE.Quaternion().setFromEuler(new THREE.Euler(r[0], r[1], r[2], 'YXZ'));
    g.applyMatrix4(new THREE.Matrix4().compose(V(...p), q, typeof s === 'number' ? V(s, s, s) : V(...s)));
    if (!mat.userData.uv) metres(g);
    g.translate(-this.o[0], -this.o[1], -this.o[2]);
    if (!this.m.has(mat)) this.m.set(mat, []); this.m.get(mat).push(g); return this;
  }
  // box standing on y, centred on x and z
  b(mat, x, y, z, w, h, d, rad = 0, ry = 0) { return this.add(rad ? rbox(w, h, d, rad) : box(w, h, d), mat, [x, y + h / 2, z], [0, ry, 0]); }
  // box from edge to edge
  e(mat, x0, x1, y0, y1, z0, z1) { return this.add(box(x1 - x0, y1 - y0, z1 - z0), mat, [(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2]); }
  // wall from edge to edge with rectangular openings [a0,a1,y0,y1] measured along its long axis
  wall(mat, x0, x1, y0, y1, z0, z1, holes = []) {
    const alongX = x1 - x0 > z1 - z0, a0 = alongX ? x0 : z0, a1 = alongX ? x1 : z1, cut = (lo, hi, v) => [...new Set([lo, hi, ...v.filter(q => q > lo && q < hi)])].sort((p, q) => p - q);
    const A = cut(a0, a1, holes.flatMap(h => [h[0], h[1]]));
    for (let i = 0; i < A.length - 1; i++) {
      const m = (A[i] + A[i + 1]) / 2, hs = holes.filter(h => m > h[0] && m < h[1]), Y = cut(y0, y1, hs.flatMap(h => [h[2], h[3]]));
      for (let j = 0; j < Y.length - 1; j++) { const n = (Y[j] + Y[j + 1]) / 2; if (hs.some(h => n > h[2] && n < h[3])) continue; alongX ? this.e(mat, A[i], A[i + 1], Y[j], Y[j + 1], z0, z1) : this.e(mat, x0, x1, Y[j], Y[j + 1], A[i], A[i + 1]); }
    } return this;
  }
  build() {
    for (const [mat, list] of this.m) {
      const me = new THREE.Mesh(mergeGeometries(list), probed(mat, this.probe)); me.name = this.g.name + '_' + mat.name;
      const see = mat.transparent || mat.userData.noShadow; me.castShadow = !see; me.receiveShadow = !mat.transparent; if (mat.transparent) me.userData.noAO = true; this.g.add(me);
    } this.m.clear(); return this;
  }
}
function metres(g) {
  const p = g.attributes.position, n = g.attributes.normal, uv = new Float32Array(p.count * 2);
  for (let i = 0; i < p.count; i += 3) {
    let nx = 0, ny = 0, nz = 0; for (let k = 0; k < 3; k++) { nx += Math.abs(n.getX(i + k)); ny += Math.abs(n.getY(i + k)); nz += Math.abs(n.getZ(i + k)); }
    for (let k = 0; k < 3; k++) { const x = p.getX(i + k), y = p.getY(i + k), z = p.getZ(i + k), j = (i + k) * 2; if (ny >= nx && ny >= nz) { uv[j] = x; uv[j + 1] = -z; } else if (nx > nz) { uv[j] = z; uv[j + 1] = y; } else { uv[j] = x; uv[j + 1] = y; } }
  } g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
}
