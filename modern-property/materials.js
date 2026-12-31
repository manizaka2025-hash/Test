// Procedural materials. Each one is a function of height and colour, turned into a colour map and a matching normal map.
import * as THREE from 'three';
import { rng, canvasTex, H } from './kit.js';

// tileable value noise: pu, pv = number of cells across the tile
function noise(seed) {
  const R = rng(seed), T = new Float32Array(65536); for (let i = 0; i < 65536; i++) T[i] = R();
  const n = (u, v, pu, pv) => { let x = u * pu, y = v * pv, i = Math.floor(x), j = Math.floor(y), f = x - i, g = y - j; f = f * f * (3 - 2 * f); g = g * g * (3 - 2 * g); const at = (a, b) => T[(((a % pu) + pu) % pu * 157 + ((b % pv) + pv) % pv * 7919) & 65535]; const a = at(i, j), b = at(i + 1, j), c = at(i, j + 1), d = at(i + 1, j + 1); return a + (b - a) * f + (c - a + (a - b - c + d) * f) * g; };
  const f = (u, v, pu, pv, o = 4) => { let s = 0, a = .5, t = 0; for (let k = 0; k < o; k++) { s += a * n(u, v, pu, pv); t += a; a *= .5; pu *= 2; pv *= 2; } return s / t; };
  return { n, f, T };
}
const clamp = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, mix = (a, b, t) => a + (b - a) * t, mix3 = (a, b, t) => [mix(a[0], b[0], t), mix(a[1], b[1], t), mix(a[2], b[2], t)], ss = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
// fn(u, v) -> [r, g, b, height in millimetres]; W x Ht = tile size in metres
function surface(px, py, W, Ht, fn, turn) {
  const h = new Float32Array(px * py), A = document.createElement('canvas'), B = document.createElement('canvas'); A.width = B.width = px; A.height = B.height = py;
  const a = A.getContext('2d'), b = B.getContext('2d'), I = a.createImageData(px, py), N = b.createImageData(px, py);
  for (let j = 0; j < py; j++) for (let i = 0; i < px; i++) { const o = fn((i + .5) / px, 1 - (j + .5) / py), k = j * px + i; I.data[k * 4] = o[0]; I.data[k * 4 + 1] = o[1]; I.data[k * 4 + 2] = o[2]; I.data[k * 4 + 3] = 255; h[k] = o[3]; }
  const sx = px / W / 2000, sy = py / Ht / 2000;
  for (let j = 0; j < py; j++) for (let i = 0; i < px; i++) { const k = j * px + i, dx = (h[j * px + (i + 1) % px] - h[j * px + (i + px - 1) % px]) * sx, dy = (h[(j + py - 1) % py * px + i] - h[(j + 1) % py * px + i]) * sy, l = 127 / Math.hypot(dx, dy, 1); N.data[k * 4] = 128 - dx * l; N.data[k * 4 + 1] = 128 - dy * l; N.data[k * 4 + 2] = 128 + l; N.data[k * 4 + 3] = 255; }
  a.putImageData(I, 0, 0); b.putImageData(N, 0, 0);
  const mk = (c, s) => { const t = new THREE.CanvasTexture(c); if (s) t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 12; if (turn) { t.rotation = H; t.repeat.set(1 / Ht, 1 / W); } else t.repeat.set(1 / W, 1 / Ht); return t; };
  return { map: mk(A, true), normalMap: mk(B) };
}
// rows of boards: returns row index, position in board, board id, distance to nearest edge (metres)
const boards = (u, v, rows, W, Ht, joints, T) => { const r = Math.floor(v * rows), off = T[r * 31 + 5], x = (u + off) * joints, c = Math.floor(x), fx = x - c, fy = v * rows - r, id = (r * 97 + (c % joints) * 13) & 65535; return { r, id, fx, fy, d: Math.min(Math.min(fy, 1 - fy) * Ht / rows, joints > 0 ? Math.min(fx, 1 - fx) * W / joints : 9) }; };

export function makeMaterials(small) {
  const Q = small ? 512 : 1024, N = noise(7), { f, n, T } = N, M = {};
  const mat = (name, color, roughness = .8, o = {}) => { const { uv, noShadow, ...p } = o; const m = new THREE[p.sheen ? 'MeshPhysicalMaterial' : 'MeshStandardMaterial']({ color, roughness, ...p }); m.name = name; if (uv) m.userData.uv = true; if (noShadow) m.userData.noShadow = true; return M[name] = m; };
  const wood = (u, v, id, rows, warp = 1) => { const s = T[id] * 7; const g = f(u + s, v + s * 3, 5, rows * 5, 4), ring = Math.sin((v * rows * 9 + f(u + s, v, 4, rows * 2, 3) * 9 * warp + s * 20)) * .5 + .5, fine = f(u + s, v, 24, 512, 2); return g * .45 + ring * .28 + fine * .35; };

  // outside
  const ren = surface(512, 512, 1.6, 1.6, (u, v) => { const a = f(u, v, 90, 90, 3), b = f(u, v, 3, 3, 4), l = 233 + a * 14 + b * 9; return [l, l, l * .99, a * 1.1]; });
  mat('render', '#f4f1ea', .92, ren);
  const con = surface(Q, Q, 2.4, 2.4, (u, v) => { const b = boards(u, v, 16, 2.4, 2.4, 2, T), g = f(u, v, 6, 190, 3), k = f(u, v, 5, 5, 5), hole = Math.hypot(((u * 2) % 1 - .5) * 1.2, ((v * 2) % 1 - .5) * 1.2), t = 150 + T[b.id] * 22 + k * 44 - g * 16; const pit = n(u, v, 220, 220) > .93 ? 1 : 0, ho = ss(.024, .018, hole), l = t * (1 - .55 * ss(.006, .001, b.d)) * (1 - .6 * ho) - pit * 16; return [l, l * .985, l * .955, T[b.id] * 2.4 + g * 1.5 - 3 * ss(.006, 0, b.d) - ho * 9 - pit]; });
  mat('concrete', '#ffffff', .86, con);
  const led = surface(Q, Q, 2, 2, (u, v) => { // dry-stacked limestone
    const rows = 22, y = v * rows + (n(u, v, 9, 9) - .5) * .12, r = ((Math.floor(y) % rows) + rows) % rows, fy = y - Math.floor(y), nJ = 3 + Math.floor(T[r + 400] * 4), x = (u + T[r + 90]) * nJ + (T[r + 700] - .5) * .2, c = ((Math.floor(x) % nJ) + nJ) % nJ, fx = x - Math.floor(x), id = r * 61 + c * 17, d = Math.min(Math.min(fy, 1 - fy) * 2 / rows, Math.min(fx, 1 - fx) * 2 / nJ), t = T[id + 2000], k = f(u, v, 26, 40, 5), e = ss(.001, .011, d); const c3 = mix3(mix3([196, 183, 160], [150, 139, 122], t), [214, 206, 190], T[id + 3000] * .6), l = (.62 + k * .7) * mix(.3, 1, e); return [c3[0] * l, c3[1] * l, c3[2] * l, e * (6 + T[id + 5000] * 14) + k * 5]; });
  mat('stone', '#ffffff', .95, led);
  const clad = surface(Q, Q, 1.92, 1.92, (u, v) => { const b = boards(u, v, 16, 1.92, 1.92, 1, T), g = wood(u, v, b.id, 16), e = ss(.001, .006, b.d), l = (150 + g * 96 + (T[b.id] - .5) * 34) * mix(.22, 1, e); return [l, l * .9, l * .78, e * 5 + g * .5]; }, true);
  mat('timber', '#b98a5e', .72, clad);
  const dk = surface(Q, Q, 2.24, 2.24, (u, v) => { const b = boards(u, v, 16, 2.24, 2.24, 1, T), g = wood(u, v, b.id, 16), e = ss(.002, .006, b.d), l = (148 + g * 84 + (T[b.id] - .5) * 30) * mix(.16, 1, e); return [l, l * .92, l * .82, e * 6 + g * .6]; });
  mat('deck', '#b08a66', .78, dk);
  const bond = new Float32Array(T).map((x, i) => i % 31 === 5 && i < 200 ? ((i - 5) / 31 % 2) * .25 : x);
  const pave = surface(Q, Q, 2.4, 2.4, (u, v) => { const b = boards(u, v, 4, 2.4, 2.4, 2, bond), k = f(u, v, 6, 9, 6), pit = ss(.72, .8, f(u, v, 60, 110, 2)), e = ss(.0015, .0035, b.d), l = (186 + k * 52 + (T[b.id + 77] - .5) * 18 - pit * 22) * mix(.55, 1, e); return [l, l * .965, l * .895, e * 2.4 - pit * .7]; });
  mat('paving', '#e9e2d6', .8, pave);
  const mos = surface(512, 512, .8, .8, (u, v) => { const x = u * 32, y = v * 32, i = Math.floor(x), j = Math.floor(y), d = Math.min(x - i, 1 - x + i, y - j, 1 - y + j), t = T[i * 32 + j + 900], e = ss(.03, .1, d), c = mix3([92, 160, 166], [168, 212, 206], t); return e < .5 ? [205, 214, 208, 0] : [c[0], c[1], c[2], .8 * e]; });
  mat('mosaic', '#ffffff', .3, mos);
  const gr = surface(Q, Q, 4, 4, (u, v) => { const a = f(u, v, 160, 160, 2), b = f(u, v, 7, 7, 5), c = mix3([62, 78, 30], [122, 140, 62], a * .75 + b * .35); return [c[0], c[1], c[2], a * 12]; });
  mat('lawn', '#ffffff', 1, gr);
  const gv = surface(512, 512, 1, 1, (u, v) => { let d1 = 9, id = 0; const P = 34, x = u * P, y = v * P, i = Math.floor(x), j = Math.floor(y); for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) { const ii = (i + a + P) % P, jj = (j + b + P) % P, q = ii * P + jj, dx = i + a + T[q] - x, dy = j + b + T[q + 9000] - y, d = Math.hypot(dx, dy * (1 + T[q + 50] * .6)); if (d < d1) { d1 = d; id = q; } } const e = ss(.75, .25, d1), t = T[id + 20000], l = (150 + t * 90) * mix(.35, 1, e); return [l, l * (.97 - t * .03), l * (.9 - t * .05), e * 9]; });
  mat('gravel', '#d9d2c4', .95, gv); mat('soil', '#4d3d2e', 1, gr);
  const met = surface(256, 256, .5, .5, (u, v) => { const a = f(u, v, 100, 100, 2), l = 240 + a * 15; return [l, l, l, a * .12]; });
  mat('black', '#1d1f1f', .42, { ...met, metalness: .55 }); mat('steel', '#c3c6c7', .24, { metalness: 1 }); mat('brass', '#b08d57', .28, { metalness: 1 }); mat('zinc', '#7b8082', .5, { metalness: .7 });
  mat('cap', '#33363a', .5, { metalness: .5 }); mat('roofing', '#cfcac0', .95, gv); mat('pv', '#101a2c', .12, { metalness: .4 });

  // inside
  const oak = surface(Q, Q, 2.4, 2.4, (u, v) => { const b = boards(u, v, 12, 2.4, 2.4, 1, T), g = wood(u, v, b.id, 12), e = ss(.0004, .002, b.d), kn = 0, l = (172 + g * 58 + (T[b.id] - .5) * 26) * mix(.45, 1, e) - kn; return [l, l * .875, l * .73, e * .8 + g * .14]; });
  mat('oak', '#dcd3c6', .46, oak);
  const ven = surface(512, 512, 1.2, 1.2, (u, v) => { const g = wood(u, v, 40, 5, 1.4), l = 158 + g * 74; return [l, l * .86, l * .7, g * .1]; }, true);
  mat('veneer', '#ad9072', .5, ven); mat('walnut', '#7a6150', .45, ven);
  const mar = surface(Q, Q, 3, 3, (u, v) => { const w = f(u, v, 4, 4, 5), a = Math.abs(f(u + w * .22, v + w * .3, 3, 3, 5) - .5), b = Math.abs(f(u + w * .4 + .3, v - w * .2, 6, 6, 4) - .5), t = clamp(ss(.035, 0, a) * .75 + ss(.012, 0, b) * .35), k = f(u, v, 5, 5, 5), c = mix3([238 - k * 16, 234 - k * 16, 227 - k * 17], [138, 124, 106], t); return [c[0], c[1], c[2], 0]; });
  mat('marble', '#ffffff', .2, { map: mar.map });
  const tile = surface(512, 512, 1.2, 1.2, (u, v) => { const x = u * 2, y = v * 2, d = Math.min(x % 1, 1 - x % 1, y % 1, 1 - y % 1) * .6, k = f(u, v, 5, 5, 6), e = ss(.001, .003, d), l = (182 + k * 38) * mix(.72, 1, e); return [l, l * .975, l * .94, e]; });
  mat('tile', '#d8d2c7', .48, tile);
  const pl = surface(256, 256, 1, 1, (u, v) => { const a = f(u, v, 80, 80, 2); return [250, 250, 250, a * .25]; });
  mat('plaster', '#efebe3', .94, pl); mat('ceiling', '#f6f3ec', .96, pl); mat('lacquer', '#dedacf', .38); mat('sage', '#6b7164', .45); mat('porcelain', '#f6f5f1', .12);
  const weave = (s, c) => surface(256, 256, s, s, (u, v) => { const x = u * 32, y = v * 32, o = (Math.floor(x) + Math.floor(y)) % 2, p = Math.sin((x % 1) * Math.PI) * Math.sin((y % 1) * Math.PI), k = f(u, v, 40, 40, 2), l = 176 + p * 48 + o * 12 + k * 28; return [l, l, l, p * c + o * .3]; });
  const nap = c => ({ sheen: .55, sheenRoughness: .5, sheenColor: new THREE.Color(c) }); mat('fabric', '#cbbfa9', .96, { ...weave(.12, .7), ...nap('#8a8072') }); mat('accent', '#8d5337', .96, { ...weave(.1, .6), ...nap('#7a5a48') }); mat('linen', '#efeae0', .95, weave(.08, .25)); mat('outdoor', '#d9d4c8', .95, weave(.12, .6));
  const wool = surface(512, 512, 1, 1, (u, v) => { const a = f(u, v, 90, 90, 3), b = Math.sin(v * 6.2832 * 10) * .5 + .5, l = 176 + a * 74 - b * 12; return [l, l * .985, l * .95, a * 6 + b * 2]; });
  mat('rug', '#ddd3c1', 1, wool); mat('leather', '#7a4a2e', .42, surface(256, 256, .3, .3, (u, v) => { const a = f(u, v, 50, 50, 3), l = 205 + a * 50; return [l, l, l, a * .35]; }));
  mat('sheer', '#f5f1e8', 1, { transparent: true, opacity: .62, side: THREE.DoubleSide, depthWrite: false }); mat('mirror', '#ffffff', .02, { metalness: 1 });
  mat('dark', '#151515', .3); mat('white', '#f4f2ec', .55); mat('clay', '#a5694c', .8); mat('ceramic', '#d8cfc0', .5); mat('green', '#4c5f3a', .7, { side: THREE.DoubleSide }); mat('paper', '#e7dfd0', .9); mat('ink', '#33444a', .8); mat('ochre', '#b8863e', .85); mat('towel', '#e9e4da', 1, wool); mat('fruit', '#c98a2c', .5); mat('bark', '#6d5d4d', 1, surface(256, 256, .6, .6, (u, v) => { const a = f(u, v, 40, 6, 4), l = 150 + a * 100; return [l, l * .96, l * .9, a * 14]; })); mat('birch', '#d8d3c8', .9);

  // chunky knit for throws: V-shaped stitches in columns
  const knit = surface(512, 512, .24, .24, (u, v) => { const x = u * 12, y = v * 16, c = x - Math.floor(x) - .5, k = y + Math.abs(c) * 1.5, q = k - Math.floor(k), ply = Math.sin((k * 3 + c * 5) * 6.2832) * .5 + .5, h = Math.sin(q * Math.PI) * Math.pow(Math.max(0, Math.cos((Math.abs(c) - .25) * 5.6)), .7), l = 118 + h * 112 + ply * 14 * h + f(u, v, 60, 60, 2) * 22; return [l, l, l, h * 3.4 + ply * .35]; });
  mat('knit', '#8d5337', 1, { ...knit, ...nap('#7a5a48') });
  mat('bedding', '#efeae0', .92, { ...surface(1024, 1024, 1.1, 1.1, (u, v) => { const wx = f(u, v, 4, 4, 3), wy = f(u + .37, v + .61, 4, 4, 3), a = 1 - Math.abs(f(u + wx * .22, v + wy * .22, 5, 3, 3) * 2 - 1), b = 1 - Math.abs(f(u + wy * .2 + .5, v + wx * .2, 9, 14, 2) * 2 - 1), t = (Math.sin(u * 6.2832 * 170) + Math.sin(v * 6.2832 * 170)) * .5, l = 236 + t * 7 + a * 8; return [l, l * .995, l * .98, Math.pow(a, 5) * 9 + Math.pow(b, 6) * 3.5 + t * .16]; }), ...nap('#8a8478') });
  mat('walnutH', '#7a6150', .45); mat('thread', '#d8b98d', .8); mat('glaze', '#cfc6b6', .32); mat('glazeDark', '#3a4142', .3); mat('crust', '#b57a3c', .8, surface(256, 256, .12, .12, (u, v) => { const a = f(u, v, 12, 12, 4), b = f(u, v, 40, 40, 2), l = 120 + a * 150; return [l, l * .93, l * .84, a * 3 + b * .8]; })); mat('glow', '#0c0f10', .2, { emissive: '#ffd9a8', emissiveIntensity: .9 }); mat('ovenglass', '#0b0c0d', .06, { metalness: .35 });
  // wear: roughness maps for things people touch. Smudges on glossy surfaces, brushing on metal, specks in stoneware
  const rough = (px, w, h, fn) => { const c = document.createElement('canvas'); c.width = c.height = px; const x = c.getContext('2d'), I = x.createImageData(px, px); for (let j = 0; j < px; j++) for (let i = 0; i < px; i++) { const k = (j * px + i) * 4, q = clamp(fn((i + .5) / px, 1 - (j + .5) / px)) * 255; I.data[k] = I.data[k + 1] = I.data[k + 2] = q; I.data[k + 3] = 255; } x.putImageData(I, 0, 0); const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; t.repeat.set(1 / w, 1 / h); return t; };
  const smudge = rough(512, .9, .9, (u, v) => { const a = f(u, v, 6, 6, 5), b = f(u + a * .2, v, 5, 60, 3), c = ss(.5, .72, f(u + .4, v + .1, 9, 9, 3)); return .34 + a * .3 + c * .34 + b * .14; }), brush = rough(512, .5, .5, (u, v) => .42 + f(u, v, 3, 256, 2) * .42 + f(u, v, 7, 7, 4) * .24);
  const wear = (names, map, k) => names.forEach(n => { M[n].roughnessMap = map; M[n].roughness = Math.min(1, M[n].roughness * k); });
  wear(['porcelain', 'marble', 'lacquer', 'dark', 'ovenglass', 'sage', 'glaze', 'glazeDark', 'mirror'], smudge, 1.75); wear(['steel', 'brass', 'black', 'zinc'], brush, 1.5);
  const hair = surface(512, 512, .25, .25, (u, v) => { const a = f(u, v, 2, 256, 2), l = 226 + a * 29; return [l, l, l, a * .035]; }); for (const n of ['steel', 'brass']) { M[n].map = hair.map; M[n].normalMap = hair.normalMap; }
  const fleck = surface(512, 512, .3, .3, (u, v) => { const a = f(u, v, 5, 5, 4), p = n(u, v, 90, 90) > .9 ? 1 : 0, l = 226 + a * 26 - p * 78; return [l, l * (1 - p * .06), l * (1 - p * .12), a * .3 - p * .12]; }); for (const n of ['ceramic', 'glaze', 'glazeDark', 'clay']) { M[n].map = fleck.map; M[n].normalMap = fleck.normalMap; }

  // light sources
  const glow = (name, c) => mat(name, '#fff4e2', .5, { emissive: c, emissiveIntensity: 0, noShadow: true });
  glow('bulb', '#ffdcb4'); glow('strip', '#ffd3a2'); glow('bulbOut', '#ffc27e'); glow('poolLamp', '#a9f3ff');
  // glazing: a full mirror of the garden, faded by viewing angle, so it reads as glass from every side
  const G = new THREE.MeshStandardMaterial({ color: '#e8f1ef', metalness: 1, roughness: .015, transparent: true, depthWrite: false, side: THREE.DoubleSide }); G.name = 'glass'; G.userData.noProbe = true;
  G.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <opaque_fragment>', `float fr = .075 + .9 * pow(1. - abs(dot(normalize(vViewPosition), normal)), 5.); diffuseColor.a = opacity * clamp(fr + .02, 0., 1.);\n#include <opaque_fragment>`); };
  M.glass = G; const GI = M.glassIn = G.clone(); GI.name = 'glass_inside'; GI.userData = {}; GI.opacity = .6; GI.onBeforeCompile = G.onBeforeCompile;
  // moving light on the pool floor and walls
  M.wet = { value: 0 }; M.caustic = { value: 1 };
  M.mosaic.onBeforeCompile = s => { s.uniforms.uT = M.wet; s.uniforms.uC = M.caustic; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 wp;').replace('#include <begin_vertex>', '#include <begin_vertex>\nwp=(modelMatrix*vec4(position,1.)).xyz;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 wp;uniform float uT,uC;
    float cau(vec2 p){float t=uT*.55;vec2 i=p;float c=1.;for(int n=0;n<4;n++){float q=t*(1.-3.5/float(n+1));i=p+vec2(cos(q-i.x)+sin(q+i.y),sin(q-i.y)+cos(q+i.x));c+=1./length(vec2(p.x/(sin(i.x+q)/.006),p.y/(cos(i.y+q)/.006)));}c/=4.;c=1.17-pow(c,1.4);return pow(abs(c),7.);}`)
      .replace('#include <map_fragment>', `#include <map_fragment>\nfloat dp=clamp(.22-wp.y,0.,2.);diffuseColor.rgb*=mix(vec3(1.),vec3(.5,.86,.9),dp*.6)*(1.+uC*1.1*min(cau(mod((wp.xz+wp.y*.4)*2.2,6.2832)-250.),2.));`); };
  return M;
}

// Scanned surfaces from Poly Haven (CC0), evened out so the Style colours still tint them. If one fails to load, its procedural version stays.
const SCANS = [ // file, metres per tile, materials, relief, turned to run vertically?, has a roughness scan?
  ['stone', 2, ['stone'], 1.3], ['timber', 1.1, ['timber'], 1], ['deck', 1.8, ['deck'], .9], ['oak', 1.2, ['oak'], .7], ['concrete', 2, ['concrete'], 1], ['bark', 1, ['bark'], 1.4],
  ['linen', .3, ['linen', 'outdoor'], 1.5], ['upholstery', .42, ['fabric'], 2], ['wool', .34, ['accent', 'ink'], 2.2], ['terry', .3, ['towel'], 2.2], ['carpet', .7, ['rug'], 1.1], ['plaster', 2, ['plaster'], .8],
  ['leather', .42, ['leather'], 1.1, false, true], ['walnut', 1.1, ['walnut'], 1, true, true], ['walnut', 1.1, ['walnutH'], 1, false, true], ['veneer', 1.8, ['veneer'], 1, false, true]
];
const WOODS = { oak: '#cfba94', walnut: '#7d5a3e', walnutH: '#7d5a3e', veneer: '#c2a27a' };
export async function loadScans(M, tick) {
  const L = new THREE.TextureLoader(); let n = 0;
  await Promise.all(SCANS.map(async ([f, m, names, relief, turn, rgh]) => {
    try {
      const [map, nor, ro] = await Promise.all([L.loadAsync(`tex/${f}.jpg`), L.loadAsync(`tex/${f}_n.jpg`), rgh && L.loadAsync(`tex/${f}_r.jpg`)]); map.colorSpace = THREE.SRGBColorSpace;
      for (const t of [map, nor, ro]) { if (!t) continue; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 12; t.repeat.setScalar(1 / m); if (turn) t.rotation = H; }
      for (const k of names) { if (WOODS[k]) M[k].color.set(WOODS[k]); M[k].map = map; M[k].normalMap = nor; M[k].normalScale.setScalar(relief); if (ro) { M[k].roughnessMap = ro; M[k].roughness = Math.min(1, M[k].roughness * 1.25); } }
    } catch (e) { console.warn('Texture not loaded: ' + f); } tick(++n, SCANS.length);
  }));
}
export { noise };
