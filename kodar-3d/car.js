// KODAR: an original armoured SUV. Metres, front = +x, up = +y, right-hand side = +z. Left-hand drive.
import * as THREE from 'three';
import { V, box, rbox, cyl, tor, tube, plane, H, rng, canvasTex, Part, panel, frame, lerpT, strip } from './kit.js';

export const NAME = 'KODAR';
const std = (name, color, roughness, metalness = 0, o = {}) => Object.assign(new THREE.MeshStandardMaterial({ color, roughness, metalness, ...o }), { name });
const noise = (rep, a = 40) => canvasTex(256, 256, (c, w, h) => { const r = rng(5), d = c.createImageData(w, h); for (let i = 0; i < d.data.length; i += 4) { const v = 128 + (r() - .5) * 2 * a; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 255; } c.putImageData(d, 0, 0); }, { srgb: false, rep });

export function materials() {
  const grain = noise([6, 6]), quilt = canvasTex(256, 256, (c, w) => {
    c.fillStyle = '#aaa'; c.fillRect(0, 0, w, w);
    for (let y = 0; y < 4; y++) for (let x = 0; x < 4; x++) for (const o of [0, 32]) {
      const X = x * 64 + 32 + o, Y = y * 64 + 32 + o;
      for (const dx of [0, -256]) for (const dy of [0, -256]) { const g = c.createRadialGradient(X + dx, Y + dy, 2, X + dx, Y + dy, 34); g.addColorStop(0, '#fff'); g.addColorStop(1, '#777'); c.fillStyle = g; c.beginPath(); c.moveTo(X + dx, Y + dy - 31); c.lineTo(X + dx + 31, Y + dy); c.lineTo(X + dx, Y + dy + 31); c.lineTo(X + dx - 31, Y + dy); c.fill(); }
    }
  }, { srgb: false, rep: [1.5, 1.5] });
  const mesh = canvasTex(128, 128, (c, w) => { c.fillStyle = '#060606'; c.fillRect(0, 0, w, w); c.strokeStyle = '#6b6c69'; c.lineWidth = 9; for (let i = -128; i < 256; i += 32) { c.beginPath(); c.moveTo(i, 0); c.lineTo(i + 128, 128); c.moveTo(i + 128, 0); c.lineTo(i, 128); c.stroke(); } }, { rep: [9, 9] });
  const carbon = canvasTex(64, 64, (c) => { for (let y = 0; y < 8; y++) for (let x = 0; x < 8; x++) { c.fillStyle = (x + y) % 4 < 2 ? '#2e3032' : '#17181a'; c.fillRect(x * 8, y * 8, 8, 8); } }, { rep: [14, 14] });
  return {
    paint: Object.assign(new THREE.MeshPhysicalMaterial({ color: '#5f6750', roughness: .42, metalness: .55, clearcoat: .7, clearcoatRoughness: .16 }), { name: 'paint' }),
    black: std('armour_black', '#232527', .62, .3, { bumpMap: grain, bumpScale: .35 }),
    gloss: std('gloss_black', '#08090a', .16, .3),
    steel: std('steel', '#8d9194', .34, .95), dark: std('dark_steel', '#33363a', .45, .85), chrome: std('mirror', '#e8ecef', .04, 1),
    alu: std('machined', '#c3c7ca', .26, .95), brass: std('bronze', '#8a6a42', .38, .85),
    rubber: std('rubber', '#141415', .88, 0, { bumpMap: grain, bumpScale: .5 }), under: std('underbody', '#0d0e0f', .9, .1),
    plastic: std('soft_plastic', '#2a2b2d', .78, 0, { bumpMap: grain, bumpScale: .3 }),
    leather: std('leather', '#6b3f26', .56, 0, { bumpMap: grain, bumpScale: .4 }), quilt: std('quilted_leather', '#6b3f26', .55, 0, { bumpMap: quilt, bumpScale: 3 }),
    leather2: std('dark_leather', '#1f1e1e', .6, 0, { bumpMap: grain, bumpScale: .4 }), stitch: std('stitching', '#d8a878', .8),
    carpet: std('carpet', '#35353a', 1, 0, { bumpMap: grain, bumpScale: 2 }), liner: std('headliner', '#4a4845', .96), belt: std('webbing', '#0c0c0d', .7),
    mesh: std('grille_mesh', '#ffffff', .55, .4, { map: mesh }), carbon: std('carbon', '#ffffff', .25, .2, { map: carbon }),
    glass: Object.assign(new THREE.MeshPhysicalMaterial({ color: '#1c2a29', roughness: .03, metalness: 0, transparent: true, opacity: .34, envMapIntensity: 1.4, depthWrite: false }), { name: 'armoured_glass' }),
    tint: Object.assign(new THREE.MeshPhysicalMaterial({ color: '#0a1011', roughness: .03, transparent: true, opacity: .68, envMapIntensity: 1.4, depthWrite: false }), { name: 'tinted_glass' }),
    lens: Object.assign(new THREE.MeshPhysicalMaterial({ color: '#dfe9ee', roughness: .02, transparent: true, opacity: .2, depthWrite: false }), { name: 'lamp_lens' }),
    head: std('headlight_led', '#eef4ff', .3, 0, { emissive: '#dfeaff', emissiveIntensity: .25 }), drl: std('running_light', '#ffffff', .3, 0, { emissive: '#f3f7ff', emissiveIntensity: 1.6 }),
    tail: std('tail_led', '#8f0b0b', .25, 0, { emissive: '#ff1710', emissiveIntensity: .5 }), amber: std('indicator', '#c65a05', .3, 0, { emissive: '#ff7a00', emissiveIntensity: .15 }),
    ambient: std('cabin_light', '#ffb27a', .4, 0, { emissive: '#ff8a3c', emissiveIntensity: 1.2 }), red: std('red_enamel', '#a3201a', .38, .3), green: std('case_green', '#424a34', .75), white: std('white_plastic', '#d9dad4', .55), copper: std('copper', '#a85d35', .35, .9),
    orange: std('hazard_orange', '#d2521a', .5)
  };
}

/* ---- body surfaces: u,v are fold lines, f maps (u,v,offset) to 3D ---- */
const zs = (x, y) => lerpT([.4, .62, 1, 1.285, 1.92], [.82, .9, .975, .935, .7], y) - Math.max(0, x - 1.7) * .22 - Math.max(0, -1.75 - x) * .12;
const SIDE = { u: [-1.75, 1.7], v: [.62, 1, 1.285], f: (x, y, d) => [x, y, zs(x, y) + d] };
const FRONT = { u: [-.55, .55], v: [.95], f: (u, y, d) => [2.3 - Math.max(0, Math.abs(u) - .55) * .35 - Math.max(0, y - .95) * .2 + d, y, -u] };
const BUMP = { u: [-.6, .6], v: [.68], f: (u, y, d) => [2.43 - Math.max(0, Math.abs(u) - .6) * .62 - Math.max(0, .68 - y) * .9 + d, y, -u] };
const wsX = y => .99 - (y - 1.285) * 1.165;
const WIND = { f: (u, y, d) => [wsX(y) + d, y + d * .85, -u] };
const REAR = { u: [-.6, .6], v: [1.285], f: (u, y, d) => [-2.24 + Math.max(0, Math.abs(u) - .6) * .15 + Math.max(0, y - 1.285) * .41 - d, y, u] };
const RBUMP = { u: [-.7, .7], v: [.62], f: (u, y, d) => [-2.42 + Math.max(0, Math.abs(u) - .7) * .6 + Math.max(0, .62 - y) * .7 - d, y, u] };
const hy = x => 1.285 - (x - .97) * .135;
const HOOD = { u: [-.5, -.4, .4, .5], v: [1.7], f: (z, x, d) => { const a = Math.abs(z); return [x, hy(x) + (a < .4 ? .06 : a < .5 ? .06 - (a - .4) * .3 : .03 * (.95 - a) / .45) + d, z]; } };
const ROOF = { u: [-.58, .58], v: [-1.75], f: (z, x, d) => [x, 1.92 + .035 * Math.min(1, Math.max(0, (.7 - Math.abs(z)) / .12)) + d, z] };
const sym = p => [...p, ...p.map(([u, v]) => [-u, v]).reverse()];

function textPlate(txt, w, h, bg, fg, font = '700 90px "Saira",Arial,sans-serif', sp = 12) {
  const m = new THREE.MeshStandardMaterial({ roughness: .45, metalness: .3, transparent: !bg, map: canvasTex(512, Math.round(512 * h / w), (c, W, Hh) => { if (bg) { c.fillStyle = bg; c.fillRect(0, 0, W, Hh); } c.fillStyle = fg; c.font = font; c.letterSpacing = sp + 'px'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(txt, W / 2 + sp / 2, Hh / 2 + 4); }) });
  m.name = 'plate_' + txt.replace(/\W+/g, '_'); return [plane(w, h), m];
}

/* ---- wheel: axis z, outer face +z ---- */
function wheel(M) {
  const root = new THREE.Group(), P = new Part('wheel', root), n = 36;
  const prof = [[.262, -.13], [.29, -.158], [.36, -.17], [.405, -.163], [.432, -.14], [.438, -.06], [.438, .06], [.432, .14], [.405, .163], [.36, .17], [.29, .158], [.262, .13]].map(p => new THREE.Vector2(...p));
  P.add(new THREE.LatheGeometry(prof, 72), M.rubber, [0, 0, 0], [H, 0, 0]);
  for (let i = 0; i < n; i++) {
    const a = i / n * Math.PI * 2, at = (geo, r, da, z, tw = 0) => { const g = geo.clone(); g.rotateY(tw); g.translate(0, r, z); g.rotateZ(a + da); P.add(g, M.rubber); };
    at(box(.05, .03, .052), .447, 0, .034, .35); at(box(.05, .03, .052), .447, Math.PI / n, -.034, .35);
    at(box(.045, .03, .05), .445, Math.PI / n * .7, .095, -.3); at(box(.045, .03, .05), .445, Math.PI / n * 1.7, -.095, -.3);
    for (const s of [1, -1]) { const g = box(i % 2 ? .05 : .042, .032, .05); g.rotateX(s * .3); at(g, .437, s > 0 ? 0 : Math.PI / n, s * .145); const k = box(.034, i % 2 ? .055 : .035, .014); k.rotateX(-s * .16); at(k, .402, s > 0 ? 0 : Math.PI / n, s * .163); }
  }
  // sidewall lettering
  const side = new THREE.MeshStandardMaterial({ transparent: true, roughness: .8, color: '#c9c7bf', polygonOffset: true, polygonOffsetFactor: -2, map: canvasTex(1024, 1024, (c, w) => {
    c.translate(w / 2, w / 2); c.fillStyle = '#fff'; c.textAlign = 'center'; c.textBaseline = 'middle';
    const arc = (t, r, a0, f, sp) => { c.font = f; [...t].forEach((ch, i) => { c.save(); c.rotate(a0 + (i - (t.length - 1) / 2) * sp); c.translate(0, -r); c.fillText(ch, 0, 0); c.restore(); }); };
    arc('KODAR RIDGELINE', 398, 0, '800 62px Saira,Arial', .125); arc('37x12.50 R20 LT  RUN-FLAT', 398, Math.PI, '600 34px Saira,Arial', .06);
  }) }); side.name = 'tyre_lettering';
  P.add(new THREE.RingGeometry(.3, .4, 72), side, [0, 0, .1712]);
  // rim: barrel, beadlock ring, forged split spokes
  const barrel = [[.262, -.13], [.262, .13], [.245, .13], [.232, .1], [.225, -.1], [.245, -.13], [.262, -.13]].map(p => new THREE.Vector2(...p));
  P.add(new THREE.LatheGeometry(barrel, 64), M.dark, [0, 0, 0], [H, 0, 0]);
  P.add(new THREE.LatheGeometry([[.236, .125], [.244, .146], [.268, .15], [.284, .148], [.286, .13]].map(p => new THREE.Vector2(...p)), 72), M.brass, [0, 0, 0], [H, 0, 0]);
  for (let i = 0; i < 24; i++) { const a = i / 24 * 6.2832; P.add(cyl(.0065, .012, 6), M.alu, [Math.cos(a) * .264, Math.sin(a) * .264, .154], [H, 0, 0]); }
  const sp = new THREE.Shape([[-.03, .055], [.03, .055], [.021, .13], [.058, .242], [.034, .246], [.0, .16], [-.034, .246], [-.058, .242], [-.021, .13]].map(p => new THREE.Vector2(...p)));
  const sg = new THREE.ExtrudeGeometry(sp, { depth: .03, bevelSize: .005, bevelThickness: .006, bevelSegments: 2, steps: 1 });
  for (let i = 0; i < 8; i++) P.add(sg, M.gloss, [0, 0, .072], [0, 0, i * Math.PI / 4]);
  P.add(cyl(.078, .05, 32, .07), M.gloss, [0, 0, .09], [H, 0, 0]).add(cyl(.04, .03, 6), M.brass, [0, 0, .122], [H, 0, 0]);
  for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4 + .39; P.add(cyl(.009, .025, 6), M.steel, [Math.cos(a) * .056, Math.sin(a) * .056, .118], [H, 0, 0]); }
  P.add(cyl(.004, .035, 8), M.rubber, [.2, .1, .12], [1.2, 0, 0]);
  P.build();
  const D = new Part('brake_disc', root); // spins with the wheel
  D.add(new THREE.RingGeometry(.09, .2, 48), M.steel, [0, 0, .03]).add(new THREE.RingGeometry(.09, .2, 48), M.steel, [0, 0, .0], [0, Math.PI, 0]).add(cyl(.2, .028, 48), M.dark, [0, 0, .015], [H, 0, 0]);
  for (let i = 0; i < 40; i++) { const a = i / 40 * 6.283, r = .12 + (i % 4) * .02; D.add(cyl(.005, .002, 6), M.under, [Math.cos(a) * r, Math.sin(a) * r, .031], [H, 0, 0]); }
  D.build(); return root;
}

function seat(P, M, x, z, w = .56, rear = false) {
  const c = w * .56, b = w * .2;
  P.add(rbox(.5, .12, c, .045, 4), M.quilt, [x + .02, .925, z], [0, 0, .09]);
  P.add(rbox(.14, .1, c, .045, 4), M.leather, [x + .25, .94, z], [0, 0, -.12]);
  for (const s of [1, -1]) {
    P.add(rbox(.52, .15, b, .045, 4), M.leather2, [x + .01, .935, z + s * (c + b) * .48], [s * .16, 0, .09]);
    P.add(rbox(.15, .5, b, .045, 4), M.leather2, [x - .285, 1.24, z + s * (c + b) * .48], [0, -s * .35, .2]);
    P.add(tube([[x - .23, 1.0, z + s * c * .5], [x - .262, 1.2, z + s * c * .5], [x - .3, 1.44, z + s * c * .49]], .004, 12), M.stitch);
    P.add(tube([[x + .27, .985, z + s * c * .5], [x + .05, .985, z + s * c * .5], [x - .2, .965, z + s * c * .5]], .004, 12), M.stitch);
    P.add(cyl(.007, .12, 8), M.steel, [x - .39, 1.57, z + s * .06], [0, 0, .15]);
  }
  P.add(rbox(.12, .4, c, .045, 4), M.quilt, [x - .285, 1.2, z], [0, 0, .2]);
  P.add(rbox(.13, .2, w * .8, .05, 4), M.leather, [x - .34, 1.45, z], [0, 0, .2]);
  P.add(rbox(.1, .17, .27, .045, 4), M.leather2, [x - .4, 1.67, z], [0, 0, .12]).add(rbox(.02, .11, .19, .01), M.quilt, [x - .35, 1.672, z], [0, 0, .12]);
  P.add(rbox(.05, .62, w * .84, .03), M.plastic, [x - .375, 1.23, z], [0, 0, .2]);
  if (!rear) {
    P.add(rbox(.5, .1, w * .8, .02), M.plastic, [x, .82, z]);
    for (const s of [1, -1]) P.add(box(.62, .03, .04), M.dark, [x - .02, .67, z + s * .19]).add(box(.05, .12, .03), M.dark, [x + .18, .73, z + s * .19]).add(box(.05, .12, .03), M.dark, [x - .2, .73, z + s * .19]);
    P.add(rbox(.012, .22, w * .58, .006), M.leather2, [x - .435, 1.12, z], [0, 0, .2]).add(rbox(.02, .018, w * .6, .006), M.stitch, [x - .465, 1.235, z], [0, 0, .2]);
    for (const s of [1, -1]) P.add(tube([[x - .47, 1.4, z + s * .09], [x - .51, 1.39, z + s * .09], [x - .53, 1.36, z + s * .05], [x - .53, 1.36, z]], .009, 12), M.dark);
  }
}

export function buildCar() {
  const M = materials(), car = new THREE.Group(); car.name = NAME;
  const T = {}; // openable parts
  const fix = new Part('body_shell', car);

  /* ===== exterior shell, both sides ===== */
  const A = [[.95, .55], [1.07, .9], [1.26, 1.04], [1.74, 1.04], [1.93, .9], [2.05, .55]], B = [[.915, .55], [1.0, .97], [1.21, 1.14], [1.79, 1.14], [2.02, .97], [2.14, .55]];
  for (const flip of [false, true]) {
    const P = new Part(flip ? 'side_left' : 'side_right', car, [0, 0, 0], flip), pn = (p, m, o) => P.add(panel(p, SIDE, o), m);
    const arch = A.slice(1, -1), fr = [[.915, .62], [.955, .62], ...arch, [2.04, .62], [2.185, .62], [2.185, hy(2.185) - .012], [1.7, hy(1.7) - .012], [.915, 1.278]];
    pn(fr, M.paint);
    pn([[-2.185, .62], [-2.04, .62], ...arch.map(([x, y]) => [-x, y]).reverse(), [-.955, .62], [-.915, .62], [-.915, 1.285], [-2.185, 1.285]], M.paint);
    frame(P, [[-2.17, 1.285], [-.915, 1.285], [-.915, 1.88], [-1.94, 1.88]], [[-1.82, 1.36], [-1.02, 1.36], [-1.02, 1.8], [-1.64, 1.8]], SIDE, M.paint);
    pn([[-1.84, 1.35], [-1.01, 1.35], [-1.01, 1.81], [-1.645, 1.81]], M.tint, { t: .02, d: -.012, b: 0 });
    pn([[-1.95, 1.885], [.2, 1.885], [.2, 1.922], [-1.975, 1.922]], M.paint, { t: .06, b: .003 });
    pn([[.895, 1.285], [.985, 1.285], [.25, 1.92], [.2, 1.92], [.2, 1.885], [.262, 1.885]], M.paint, { t: .05, b: .003 });
    // flares and liners, front and rear
    for (const s of [1, -1]) {
      const f = ([x, y], z) => [s * x, y, z], a = s > 0 ? [A, B] : [B, A]; // keep winding outward
      const S = (p, zp, q, zq) => s > 0 ? P.add(strip(q.map(k => f(k, zq)), p.map(k => f(k, zp))), M.black) : P.add(strip(p.map(k => f(k, zp)), q.map(k => f(k, zq))), M.black);
      S(A, 1.05, B, 1.035); S(B, 1.035, B.map(([x, y]) => [1.5 + (x - 1.5) * 1.02, y + .02]), .84); S(A, .6, A, 1.05); void a;
      for (const [x, y] of [[1.02, .8], [1.13, 1.02], [1.36, 1.09], [1.64, 1.09], [1.87, 1.02], [1.985, .8]]) P.add(cyl(.011, .012, 6), M.steel, [s * x, y, 1.043], [H, 0, 0]);
      const lin = [...A].map(k => f(k, .6)); const c = [s * 1.5, .7, .6]; const tri = []; for (let i = 0; i < lin.length - 1; i++) tri.push(...lin[i], ...lin[i + 1], ...c, ...lin[i + 1], ...lin[i], ...c);
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(tri, 3)); g.computeVertexNormals(); P.add(g, M.under);
    }
    // rocker, side step, jambs
    P.add(rbox(1.82, .13, .16, .02), M.black, [0, .555, .87]).add(rbox(1.7, .035, .17, .012), M.black, [0, .43, 1.0]);
    for (let i = 0; i < 13; i++) P.add(box(.07, .008, .11), M.alu, [-.72 + i * .12, .451, 1.005]);
    for (const x of [-.6, 0, .6]) P.add(box(.06, .05, .2), M.dark, [x, .46, .9], [.3, 0, 0]);
    P.add(box(.09, .68, .13), M.black, [.945, .94, .8]).add(panel([[-.125, .6], [-.01, .6], [-.01, 1.9], [-.125, 1.9]], SIDE, { d: -.07, t: .07 }), M.black).add(panel([[-.99, .62], [-.88, .62], [-.88, 1.9], [-.99, 1.9]], SIDE, { d: -.07, t: .05 }), M.black);
    P.add(panel([[-.9, 1.84], [.26, 1.84], [.2, 1.92], [-.9, 1.92]], SIDE, { d: -.07, t: .04 }), M.liner);
    P.add(box(1.8, .02, .12), M.alu, [0, .632, .835]);
    for (const x of [-.08, -.06]) P.add(rbox(.03, .06, .02, .005), M.steel, [x, 1.02, .905]);
    // cooling gills and side marker behind the front wheel
    for (let i = 0; i < 4; i++) P.add(panel([[.935 + i * .004, 1.16 + i * .026], [1.13 + i * .02, 1.16 + i * .024], [1.12 + i * .02, 1.172 + i * .024], [.935 + i * .004, 1.172 + i * .026]], SIDE, { d: .004, t: .01, b: 0 }), M.gloss);
    pn([[2.06, 1.0], [2.16, 1.0], [2.15, 1.03], [2.06, 1.03]], M.amber, { d: .006, t: .01, b: .002 });
    // fuel door on the quarter panel, quarter-panel recovery point
    pn([[-1.05, 1.13], [-.94, 1.13], [-.94, 1.25], [-1.05, 1.25]], M.black, { d: .008, t: .012 }); P.add(cyl(.013, .01, 12), M.steel, [-.96, 1.19, .965], [H, 0, 0]);
    // rear corner and lamp
    const rp = (p, m, o) => P.add(panel(p, REAR, o), m);
    rp([[.71, .62], [.848, .62], [.922, 1], [.882, 1.285], [.71, 1.285]], M.paint); rp([[.71, 1.285], [.882, 1.285], [.672, 1.92], [.6, 1.92], [.6, 1.87]], M.paint);
    rp([[.735, .93], [.895, .93], [.9, 1], [.868, 1.25], [.735, 1.25]], M.gloss, { d: .012, t: .02 });
    rp([[.75, 1.2], [.865, 1.2], [.86, 1.235], [.75, 1.235]], M.tail, { d: .02, t: .012, b: .002 }); rp([[.75, .945], [.782, .945], [.782, 1.19], [.75, 1.19]], M.tail, { d: .02, t: .012, b: .002 }); rp([[.79, .945], [.88, .945], [.885, .98], [.79, .98]], M.tail, { d: .02, t: .012, b: .002 });
    for (let i = 0; i < 4; i++) rp([[.8, 1.005 + i * .045], [.872, 1.005 + i * .045], [.868, 1.033 + i * .045], [.8, 1.033 + i * .045]], i > 1 ? M.amber : M.tail, { d: .018, t: .01, b: .002 });
    // interior side trim in the cargo bay + rear wheel box
    P.add(rbox(1.13, .4, .28, .03), M.carpet, [-1.52, .9, .775]).add(panel([[-2.16, 1.08], [-1.0, 1.08], [-1.0, 1.35], [-2.1, 1.35]], SIDE, { d: -.06, t: .03 }), M.plastic);
    for (const x of [-1.5, -2.02]) P.add(tor(.022, .005, 16), M.steel, [x, .98, .63]);
    P.build();
  }

  /* ===== nose ===== */
  const F = (p, m, o) => fix.add(panel(p, FRONT, o), m), s2 = (p, m, o) => { F(p, m, o); F(p.map(([u, v]) => [-u, v]), m, o); };
  F(sym([[.855, 1.062], [.855, 1.1], [.5, 1.115], [.4, 1.142]]), M.paint, { t: .05 });
  F(sym([[.86, .8], [.866, .885], [.47, .885], [.42, .8]]).slice(0), M.paint, { t: .05 });
  F([[-.88, .79], [.88, .79], [.86, 1.07], [-.86, 1.07]], M.under, { d: -.1, t: .02 });
  F([[-.44, .83], [.44, .83], [.48, 1.065], [-.48, 1.065]], M.mesh, { d: -.055, t: .01, b: 0 });
  for (const y of [.9, .955, 1.01]) F([[-.47, y], [.47, y], [.475, y + .024], [-.475, y + .024]], M.gloss, { d: -.005, t: .05, b: .004 });
  for (let i = -4; i <= 4; i++) F([[i * .1 - .008, .87], [i * .1 + .008, .87], [i * .1 + .008, 1.06], [i * .1 - .008, 1.06]], M.dark, { d: -.02, t: .03, b: .002 });
  s2([[.47, .885], [.5, .885], [.52, 1.062], [.485, 1.062]], M.paint, { t: .06 });
  s2([[.52, .892], [.855, .892], [.85, 1.056], [.535, 1.056]], M.gloss, { d: -.05, t: .02 });
  for (let i = 0; i < 4; i++) { const u = .555 + i * .062; s2([[u, .955], [u + .046, .955], [u + .046, 1.0], [u, 1.0]], M.chrome, { d: -.03, t: .02, b: .008 }); s2([[u + .009, .964], [u + .037, .964], [u + .037, .991], [u + .009, .991]], M.head, { d: -.018, t: .012, b: .004 }); }
  s2([[.535, 1.024], [.838, 1.024], [.836, 1.042], [.54, 1.042]], M.drl, { d: -.022, t: .02, b: .002 }); s2([[.815, .91], [.838, .91], [.838, 1.02], [.815, 1.02]], M.drl, { d: -.022, t: .02, b: .002 }); s2([[.535, .905], [.8, .905], [.8, .925], [.535, .925]], M.amber, { d: -.028, t: .02, b: .002 });
  s2([[.518, .89], [.858, .89], [.852, 1.058], [.532, 1.058]], M.lens, { d: -.006, t: .004, b: 0 });
  { const [g, m] = textPlate(NAME, .3, .05, '', '#e8e3d6', '800 66px Saira,Arial', 26); fix.add(g, m, [2.278, 1.103, 0], [-.18, H, 0]); }
  // steel bumper, winch, bull bar, recovery points
  fix.add(panel(sym([[.98, .6], [1.0, .7], [.96, .8], [.5, .8], [.44, .755]]), BUMP, { t: .22, b: .012 }), M.black);
  fix.add(panel(sym([[.55, .5], [.72, .6]]), BUMP, { t: .16, b: .008 }), M.dark);
  for (let i = -3; i <= 3; i++) fix.add(box(.012, .07, .022), M.under, [2.33, .55, i * .11], [0, 0, -.6]);
  fix.add(rbox(.03, .09, .34, .01), M.steel, [2.435, .705, 0]).add(cyl(.018, .24, 16), M.dark, [2.455, .725, 0], [H, 0, 0]).add(cyl(.018, .24, 16), M.dark, [2.455, .685, 0], [H, 0, 0]).add(tor(.026, .009, 20), M.red, [2.49, .69, 0], [0, H, 0]);
  fix.both(rbox(.05, .075, .05, .01), M.steel, [2.44, .69, .4]).both(tor(.032, .011, 20, 4.4), M.red, [2.485, .675, .4], [0, 0, -2.2]);
  for (const z of [.68, .8]) { const x = BUMP.f(-z, .7, 0)[0]; fix.both(cyl(.042, .03, 28), M.dark, [x, .71, z], [0, .55, H]).both(cyl(.034, .034, 28), M.head, [x + .002, .71, z], [0, .55, H]).both(tor(.038, .004, 28), M.steel, [x + .016, .71, z + .007], [0, H + .55, 0]); }
  fix.add(tube([[2.4, .77, -.42], [2.5, .85, -.41], [2.52, 1.0, -.37], [2.52, 1.045, -.3], [2.52, 1.05, 0], [2.52, 1.045, .3], [2.52, 1.0, .37], [2.5, .85, .41], [2.4, .77, .42]], .021, 60, false, 12), M.black).add(tube([[2.51, .88, -.405], [2.52, .885, 0], [2.51, .88, .405]], .015, 20), M.black);
  fix.add(rbox(.045, .05, .56, .01), M.black, [2.545, .945, 0]); for (let i = 0; i < 12; i++) fix.add(rbox(.01, .03, .036, .004), M.head, [2.569, .945, -.242 + i * .044]);
  { const [g, m] = textPlate('KDR 06', .32, .085, '#e6e2d5', '#1b1c1a', '800 92px Saira,Arial', 14); fix.add(g, m, [2.548, .815, 0], [0, H, 0]).add(box(.008, .095, .33), M.black, [2.542, .815, 0]); }

  /* ===== screen, roof, rear frame ===== */
  frame(fix, [[-.93, 1.285], [.93, 1.285], [.7, 1.92], [-.7, 1.92]], [[-.865, 1.32], [.865, 1.32], [.665, 1.865], [-.665, 1.865]], WIND, M.gloss, { t: .035 });
  fix.add(panel([[-.87, 1.315], [.87, 1.315], [.668, 1.87], [-.668, 1.87]], WIND, { d: -.012, t: .025, b: 0 }), M.glass);
  fix.add(rbox(.13, .05, 1.76, .01), M.black, [.985, 1.255, 0]); for (let i = -14; i <= 14; i++) fix.add(box(.07, .004, .035), M.under, [1.0, 1.2815, i * .055]);
  for (const z of [-.62, .12]) fix.add(cyl(.018, .04, 14), M.dark, [.99, 1.3, z]).add(tube([[.985, 1.325, z], [.85, 1.43, z + .12], [.75, 1.515, z + .22]], .007, 12), M.black).add(tube([[.945, 1.345, z + .02], [.79, 1.476, z + .2], [.63, 1.61, z + .4]], .009, 12, false, 5), M.rubber);
  const roof = new Part('roof', car); T.roof = roof.g;
  roof.add(panel(sym([[.7, .245], [.7, -1.75], [.672, -1.985]]), ROOF, { t: .035 }), M.paint).add(panel(sym([[.64, .2], [.64, -1.9]]), ROOF, { d: -.045, t: .02 }), M.liner);
  for (const z of [-.3, 0, .3]) roof.add(rbox(1.7, .012, .1, .005), M.paint, [-.85, 1.959, z]);
  roof.both(tube([[.1, 1.955, .6], [.04, 2.02, .6], [-.1, 2.045, .6], [-1.7, 2.045, .6], [-1.84, 2.02, .6], [-1.9, 1.955, .6]], .016, 40), M.black);
  for (let i = 0; i < 9; i++) roof.add(rbox(.05, .02, 1.2, .006), M.black, [-.12 - i * .2, 2.045, 0]); for (const x of [-.5, -.9, -1.3]) roof.both(cyl(.012, .09, 8), M.black, [x, 2.0, .6]);
  roof.add(rbox(.07, .07, 1.16, .015), M.black, [.1, 2.02, 0]); for (let i = 0; i < 22; i++) roof.add(rbox(.012, .042, .042, .005), M.head, [.136, 2.02, -.5355 + i * .051]);
  // roof load: cases, jerry can, shovel
  roof.add(rbox(.62, .2, .5, .03), M.green, [-.62, 2.16, -.28]).add(rbox(.64, .03, .52, .01), M.black, [-.62, 2.2, -.28]); for (const x of [-.8, -.44]) roof.add(box(.04, .06, .012), M.steel, [x, 2.2, -.545]).add(rbox(.035, .215, .515, .01), M.belt, [x, 2.162, -.28]);
  roof.add(rbox(.45, .15, .32, .03), M.orange, [-.6, 2.135, .22]).add(rbox(.1, .03, .1, .01), M.black, [-.6, 2.22, .22]);
  roof.add(cyl(.014, 1.0, 12), M.brass, [-.75, 2.08, .5], [0, 0, H]).add(rbox(.24, .012, .18, .05), M.steel, [-1.3, 2.075, .5]).add(cyl(.004, .55, 6), M.black, [-1.85, 2.2, -.45], [0, 0, .25]);
  // inside the roof: visors, console with toggle bank, grab handles, lamps
  for (const s of [1, -1]) roof.add(rbox(.17, .018, .38, .008), M.liner, [.09, 1.845, s * .32], [0, 0, -.12]).add(rbox(.003, .001, .16, .0004), M.chrome, [.08, 1.834, s * .32]);
  roof.add(rbox(.34, .05, .24, .015), M.plastic, [-.12, 1.862, 0]); for (let i = 0; i < 5; i++) roof.add(rbox(.045, .012, .03, .004), M.gloss, [-.06, 1.834, -.084 + i * .042]).add(cyl(.005, .03, 8), i === 2 ? M.red : M.alu, [-.05, 1.82, -.084 + i * .042], [0, 0, .4]); for (const z of [-.07, .07]) roof.add(rbox(.07, .008, .07, .003), M.ambient, [-.2, 1.835, z]);
  roof.add(rbox(.12, .012, .2, .005), M.ambient, [-1.0, 1.865, 0]).add(rbox(.12, .012, .2, .005), M.ambient, [-1.7, 1.865, 0]);
  for (const x of [.0, -.55]) roof.both(tube([[x + .09, 1.845, .63], [x + .07, 1.8, .63], [x - .07, 1.8, .63], [x - .09, 1.845, .63]], .01, 16), M.plastic);
  roof.build();
  fix.add(tube([[.31, 1.83, 0], [.29, 1.79, 0]], .007, 6), M.black).add(rbox(.03, .075, .26, .014), M.gloss, [.275, 1.755, 0], [0, -.12, -.1]).add(plane(.235, .058), M.chrome, [.2585, 1.754, .002], [.1, -H - .12, 0]);
  const R = (p, m, o) => fix.add(panel(p, REAR, o), m);
  R(sym([[.6, 1.875], [.69, 1.922]]), M.paint, { t: .06 }); R(sym([[.7, .62], [.7, .69]]), M.black, { t: .06 });
  for (const s of [1, -1]) R([[s * .67, .72], [s * .71, .72], [s * .71, 1.285], [s * .6, 1.87], [s * .56, 1.87], [s * .67, 1.285]], M.black, { d: -.05, t: .05, b: 0 });
  fix.add(panel(sym([[.97, .48], [.99, .62], [.96, .71]]), RBUMP, { t: .2, b: .012 }), M.black).add(rbox(.14, .012, 1.3, .005), M.alu, [-2.32, .716, 0]);
  for (let i = 0; i < 16; i++) fix.add(box(.1, .008, .03), M.dark, [-2.32, .723, -.6 + i * .08]);
  fix.add(box(.12, .07, .07), M.dark, [-2.44, .5, 0]).add(cyl(.026, .05, 20), M.steel, [-2.5, .56, 0]).both(tor(.034, .011, 20, 4.4), M.red, [-2.46, .58, .55], [0, 0, .9]);
  for (const z of [.72, .82]) fix.both(rbox(.02, .04, .07, .005), M.tail, [RBUMP.f(z, .62, 0)[0] - .001, .64, z], [0, -.5, 0]);
  { const [g, m] = textPlate('KDR 06', .32, .085, '#e6e2d5', '#1b1c1a', '800 92px Saira,Arial', 14); fix.add(g, m, [-2.424, .645, 0], [0, -H, 0]); }

  /* ===== floor, chassis, driveline ===== */
  fix.add(box(1.98, .03, 1.62), M.under, [-.02, .61, 0]).add(box(1.95, .02, 1.6), M.carpet, [-.0, .633, 0]).add(box(1.22, .03, 1.26), M.carpet, [-1.62, .735, 0]).add(box(.02, .62, 1.6), M.under, [.965, .94, 0]).add(box(.03, .14, 1.26), M.carpet, [-1.01, .68, 0]);
  fix.add(rbox(1.2, .18, .3, .05), M.carpet, [.32, .7, 0]);
  fix.both(box(4.3, .11, .08), M.under, [0, .52, .48]); for (const x of [2.1, .9, -.2, -.95, -2.1]) fix.add(box(.08, .09, .96), M.under, [x, .52, 0]);
  for (const x of [1.5, -1.5]) {
    fix.add(cyl(.045, 1.36, 20), M.dark, [x, .46, 0], [H, 0, 0]).add(new THREE.SphereGeometry(.13, 24, 16), M.dark, [x, .46, x > 0 ? .16 : 0], [0, 0, 0], [1, 1, .8]);
    fix.both(cyl(.03, .5, 16), M.brass, [x + .12, .7, .57], [-.18, 0, 0]).both(cyl(.017, .3, 12), M.chrome, [x + .12, .47, .61], [-.18, 0, 0]).both(tube([...Array(65)].map((_, i) => { const a = i / 64 * 6 * 6.283; return [x - .1 + Math.cos(a) * .055, .52 + i / 64 * .3, .54 + Math.sin(a) * .055]; }), .009, 260, false, 6), M.red);
    fix.both(tube([[x, .44, .5], [x - .4 * Math.sign(x), .48, .46], [x - .75 * Math.sign(x), .52, .44]], .024, 12), M.dark);
    fix.both(rbox(.1, .16, .08, .02), M.brass, [x - .19, .5, .85]); // calipers
  }
  fix.add(cyl(.032, 2.4, 16), M.steel, [-.2, .5, .03], [0, 0, H - .02]).add(rbox(.6, .2, .3, .06), M.dark, [.55, .5, 0]).add(rbox(.62, .18, .42, .04), M.under, [-.6, .5, -.3]);
  fix.add(tube([[1.2, .55, .3], [.8, .47, .32], [-.6, .46, .3], [-1.1, .5, .3], [-1.4, .62, .34], [-1.8, .5, .36]], .032, 60), M.steel).add(rbox(.4, .13, .24, .06), M.steel, [-1.98, .52, .36]).both(cyl(.042, .16, 24), M.dark, [-2.3, .46, .5], [0, 0, H + .1]).both(new THREE.RingGeometry(.03, .043, 24), M.chrome, [-2.381, .452, .5], [0, -H, 0]);

  /* ===== engine bay: supercharged V8 ===== */
  const E = new Part('engine', car);
  E.both(box(1.16, .5, .02), M.under, [1.56, .87, .665]).add(box(1.16, .02, 1.3), M.under, [1.56, .57, 0]).add(box(.03, .4, 1.3), M.under, [2.14, .82, 0]);
  E.both(panel([[1.0, 1.1], [2.1, 1.1], [2.1, 1.12], [1.0, 1.23]], { f: (x, y, d) => [x, y - .02, .8 + d] }, { t: .14, b: .003 }), M.black);
  E.add(rbox(.62, .28, .42, .03), M.dark, [1.5, .78, 0]);
  E.both(rbox(.6, .1, .19, .025), M.steel, [1.5, .955, .2], [.6, 0, 0]).both(rbox(.58, .065, .15, .028), M.red, [1.5, 1.01, .245], [.6, 0, 0]);
  for (let i = 0; i < 4; i++) { const x = 1.29 + i * .14; E.both(rbox(.05, .04, .075, .012), M.gloss, [x, 1.052, .27], [.6, 0, 0]).both(tube([[x, 1.05, .3], [x - .02, 1.06, .36], [x - .05, 1.0, .4], [1.15, .98, .42]], .006, 16), M.orange).both(tube([[x, .9, .3], [x, .87, .38], [x - .03, .78, .4], [1.24, .7, .38]], .021, 16), M.copper).both(box(.09, .006, .006), M.alu, [x, 1.045, .215], [.6, 0, 0]); }
  // charger with ribbed case and intercooler lid
  E.add(rbox(.5, .13, .22, .03), M.alu, [1.5, 1.05, 0]); for (let i = 0; i < 11; i++) E.add(rbox(.014, .02, .2, .004), M.steel, [1.29 + i * .042, 1.122, 0]);
  { const [g, m] = textPlate('KODAR 6.2 SC', .3, .05, '#8b1c17', '#f0ece0', '800 60px Saira,Arial', 6); E.add(rbox(.35, .012, .075, .004), M.red, [1.5, 1.135, 0]).add(g, m, [1.5, 1.1425, 0], [-H, H, 0]); }
  E.add(cyl(.05, .1, 24), M.alu, [1.79, 1.06, 0], [0, 0, H]);
  const pul = (x, y, z, r) => E.add(cyl(r, .035, 28), M.dark, [x, y, z], [0, 0, H]).add(tor(r, .004, 28), M.steel, [x + .016, y, z], [0, H, 0]).add(cyl(r * .35, .045, 6), M.steel, [x, y, z], [0, 0, H]);
  pul(1.86, 1.06, 0, .05); pul(1.86, .72, 0, .085); pul(1.86, .92, .2, .042); pul(1.86, .92, -.2, .042); pul(1.86, .88, 0, .04);
  E.add(tube([[1.86, 1.112, 0], [1.86, 1.08, .07], [1.86, .965, .22], [1.86, .9, .245], [1.86, .72, .09], [1.86, .632, 0], [1.86, .72, -.09], [1.86, .9, -.245], [1.86, .965, -.22], [1.86, 1.08, -.07]], .008, 80, true, 6), M.rubber);
  E.add(cyl(.075, .13, 24), M.steel, [1.78, .9, .22], [0, 0, H]); for (let i = 0; i < 12; i++) { const a = i * .5236; E.add(box(.09, .008, .02), M.dark, [1.78, .9 + Math.sin(a) * .073, .22 + Math.cos(a) * .073], [-a, 0, 0]); }
  // radiator and twin fans
  E.add(rbox(.05, .4, 1.0, .01), M.dark, [2.08, .87, 0]).add(box(.01, .36, .94), M.mesh, [2.052, .87, 0]);
  for (const s of [1, -1]) { E.add(tor(.165, .014, 36), M.black, [2.02, .87, s * .24], [0, H, 0]).add(cyl(.045, .05, 20), M.black, [2.015, .87, s * .24], [0, 0, H]); for (let i = 0; i < 7; i++) { const a = i * .8976, g = box(.012, .13, .05); g.rotateY(.5); g.translate(0, .1, 0); g.rotateX(a); E.add(g, M.black, [2.02, .87, s * .24]); } }
  E.add(tube([[2.03, 1.03, .4], [1.95, 1.08, .36], [1.88, 1.06, .18], [1.8, 1.0, .12]], .024, 24), M.rubber).add(tube([[2.03, .7, -.4], [1.95, .68, -.3], [1.82, .7, -.16]], .024, 20), M.rubber).add(tor(.026, .005, 16), M.steel, [2.0, 1.055, .385], [0, 1.2, .5]);
  // airbox, intake, battery, reservoirs, fuses, brace
  E.add(rbox(.34, .2, .24, .03), M.black, [1.84, 1.0, -.51]).add(rbox(.3, .03, .2, .01), M.carbon, [1.84, 1.105, -.51]).add(tube([[1.68, 1.02, -.5], [1.52, 1.07, -.46], [1.26, 1.1, -.3], [1.2, 1.09, -.1], [1.27, 1.06, 0]], .042, 36, false, 14), M.black); for (let i = 0; i < 5; i++) E.add(tor(.044, .005, 18), M.rubber, [1.62 - i * .024, 1.043 + i * .006, -.49 + i * .006], [0, H, 0]);
  E.add(rbox(.27, .2, .18, .015), M.plastic, [1.86, 1.0, .53]).add(rbox(.275, .03, .185, .01), M.dark, [1.86, 1.1, .53]).add(cyl(.014, .03, 12), M.red, [1.95, 1.125, .5]).add(cyl(.014, .03, 12), M.steel, [1.77, 1.125, .5]).add(tube([[1.95, 1.135, .5], [1.9, 1.15, .42], [1.6, 1.0, .4], [1.3, .9, .5]], .01, 24), M.red).add(rbox(.3, .012, .025, .004), M.steel, [1.86, 1.118, .56]);
  E.add(rbox(.17, .16, .13, .035), M.white, [1.2, 1.06, .55]).add(cyl(.032, .03, 20), M.black, [1.2, 1.155, .55]).add(rbox(.12, .1, .12, .03), M.white, [1.12, 1.08, -.4]).add(cyl(.028, .025, 20), M.gloss, [1.12, 1.14, -.4]).add(cyl(.085, .1, 28), M.black, [1.03, 1.03, -.4], [0, 0, H]);
  E.add(rbox(.22, .1, .15, .015), M.black, [1.52, 1.07, .54]).add(rbox(.2, .015, .13, .005), M.gloss, [1.52, 1.125, .54]).add(cyl(.024, .025, 20), M.gloss, [1.72, 1.055, .24], [.6, 0, 0]).add(tor(.014, .004, 14), M.orange, [1.33, 1.13, -.14], [0, .5, 0]).add(cyl(.004, .2, 6), M.steel, [1.33, 1.03, -.14]);
  E.both(cyl(.06, .03, 24), M.steel, [1.5, 1.1, .6]).both(cyl(.02, .03, 6), M.brass, [1.5, 1.125, .6]); E.add(tube([[1.42, 1.14, -.6], [1.16, 1.165, -.4], [1.13, 1.17, 0], [1.16, 1.165, .4], [1.42, 1.14, .6]], .015, 30), M.brass);
  E.build();

  /* ===== opening panels ===== */
  const part = (id, label, pivot, axis, ang, flip = false) => { const p = new Part(id, car, pivot, flip); p.g.userData.toggle = id; T[id] = { g: p.g, axis, ang, label, cur: 0, to: 0 }; return p; };
  const hood = part('bonnet', 'Bonnet', [.985, 1.27, 0], 'z', .98);
  hood.add(panel(sym([[.925, .99], [.94, 1.7], [.845, 2.19], [.55, 2.285]]), HOOD, { t: .022, b: .008 }), M.paint).add(panel(sym([[.8, 1.06], [.8, 1.7], [.72, 2.1]]), HOOD, { d: -.026, t: .012 }), M.under);
  for (const s of [1, -1]) { hood.add(panel([[s * .17, 1.12], [s * .35, 1.16], [s * .35, 1.5], [s * .2, 1.42]], HOOD, { d: .006, t: .01 }), M.black); for (let i = 0; i < 5; i++) hood.add(rbox(.02, .014, .14, .004), M.gloss, [1.19 + i * .055, HOOD.f(0, 1.19 + i * .055, 0)[1] + .01, s * .27], [0, s * .14, .5]); hood.add(cyl(.014, .012, 14), M.steel, [2.12, hy(2.12) + .035, s * .6]).add(box(.9, .012, .05), M.black, [1.6, hy(1.6) + .012, s * .3], [0, 0, -.134]); }
  for (const x of [1.3, 1.65, 1.95]) hood.add(box(.05, .014, 1.2), M.black, [x, hy(x) - .008, 0], [0, 0, -.134]);
  hood.add(rbox(.04, .04, .06, .008), M.steel, [2.2, 1.08, 0]).build();
  const strut = [];
  for (const flip of [false, true]) { // gas struts are re-aimed every frame
    const s = flip ? -1 : 1;
    for (const [id, a, b, r] of [['bonnet', [1.12, 1.1, s * .7], [1.62, hy(1.62) - .035, s * .7], .011], ['tailgate', [-1.93, 1.62, s * .62], [-2.13, 1.3, s * .62], .011]]) {
      const g = new THREE.Group(); g.name = id + '_strut'; const c = new THREE.Mesh(cyl(r, 1, 12), M.black), k = new THREE.Mesh(cyl(r * .55, 1, 10), M.chrome); g.add(c, k); car.add(g); strut.push({ id, a: V(...a), b: V(...b), g, c, k });
    }
  }
  for (const flip of [false, true]) {
    const L = flip ? 'left' : 'right', sd = (P, p, m, o) => P.add(panel(p, SIDE, o), m);
    const door = (P, x0, x1, top, glassIn, rear) => { // x0 rear edge, x1 front edge
      const w = x1 - x0, c = (x0 + x1) / 2;
      sd(P, [[x0, .6], [x1, .6], [x1, 1.283], [x0, 1.283]], M.paint, { t: .05 });
      frame(P, top, glassIn, SIDE, M.gloss, { t: .05 }); const cx = glassIn.reduce((s, p) => s + p[0], 0) / 4, cy = 1.58;
      sd(P, glassIn.map(([x, y]) => [cx + (x - cx) * 1.03, cy + (y - cy) * 1.03]), rear ? M.tint : M.glass, { d: -.014, t: .03, b: 0 });
      sd(P, [[x0 + .05, .66], [x1 - .05, .66], [x1 - .05, .75], [x0 + .05, .75]], M.black, { d: .014, t: .02 }); // armour strake
      for (let i = 0; i < 5; i++) P.add(cyl(.009, .008, 6), M.steel, [x0 + .1 + i * (w - .2) / 4, .705, zs(0, .705) + .016], [H, 0, 0]);
      sd(P, [[x0 + .09, .82], [x1 - .13, .82], [x1 - .05, .97], [x0 + .09, .97]], M.paint, { d: .008, t: .012 }); // raised plate
      const hx = x0 + .13; sd(P, [[hx - .08, 1.12], [hx + .1, 1.12], [hx + .1, 1.2], [hx - .08, 1.2]], M.under, { d: .003, t: .006 }); P.add(rbox(.17, .024, .02, .008), M.gloss, [hx + .01, 1.165, zs(0, 1.165) + .024]).both; P.add(cyl(.01, .01, 14), M.steel, [hx - .055, 1.14, zs(0, 1.14) + .006], [H, 0, 0]);
      // door card
      const z = .885;
      sd(P, [[x0 + .015, .63], [x1 - .015, .63], [x1 - .015, 1.28], [x0 + .015, 1.28]], M.plastic, { d: -.05, t: .03 });
      sd(P, [[x0 + .06, 1.1], [x1 - .08, 1.1], [x1 - .08, 1.23], [x0 + .06, 1.23]], M.quilt, { d: -.078, t: .014, b: 0 });
      P.add(rbox(w - .22, .06, .09, .022), M.leather, [c - .02, 1.03, z - .035]).add(tube([[c - .12, 1.075, z - .03], [c - .1, 1.13, z - .055], [c + .1, 1.13, z - .055], [c + .12, 1.075, z - .03]], .012, 20), M.alu).add(rbox(.09, .02, .035, .006), M.alu, [x1 - .2, 1.165, z - .01]).add(rbox(.12, .035, .02, .01), M.gloss, [x1 - .19, 1.165, z + .003]);
      P.add(rbox(w - .16, .006, .006, .002), M.ambient, [c, 1.088, z + .002]);
      for (let i = 0; i < (rear ? 1 : 4); i++) P.add(rbox(.026, .012, .02, .004), M.gloss, [c + .16 + (i % 2) * .034, 1.064, z - .05 + (i >> 1) * .026]);
      const sx = x1 - .22; P.add(cyl(.085, .014, 32), M.dark, [sx, .82, z - .032], [H, 0, 0]).add(cyl(.075, .016, 32), M.mesh, [sx, .82, z - .034], [H, 0, 0]).add(tor(.085, .005, 32), M.brass, [sx, .82, z - .04]);
      P.add(rbox(w * .48, .15, .05, .02), M.plastic, [c - .14, .76, z - .045]).add(rbox(w * .42, .012, .055, .004), M.leather, [c - .14, .836, z - .046]);
      for (const y of [.75, 1.1]) P.add(cyl(.013, .08, 12), M.steel, [x1 + .005, y, .875]).add(rbox(.05, .05, .012, .004), M.dark, [x1 - .025, y, .862]);
      P.add(rbox(.02, .08, .03, .005), M.steel, [x0 + .006, 1.02, .905]);
      P.add(tube([[x0 + .02, .64, .845], [x1 - .02, .64, .845]], .007, 4), M.rubber);
    };
    const f = part('door_front_' + L, 'Front ' + L + ' door', [.9, .9, .9], 'y', flip ? -1.12 : 1.12, flip);
    door(f, -.063, .905, [[-.063, 1.285], [.885, 1.285], [.256, 1.88], [-.063, 1.88]], [[-.018, 1.325], [.785, 1.325], [.238, 1.84], [-.018, 1.84]], false);
    f.add(rbox(.07, .03, .16, .01), M.black, [.77, 1.335, .97]).add(rbox(.1, .17, .22, .035, 4), M.paint, [.775, 1.42, 1.11], [0, .12, 0]).add(rbox(.02, .16, .205, .008), M.gloss, [.727, 1.42, 1.105], [0, .12, 0]).add(plane(.185, .14), M.chrome, [.7155, 1.42, 1.104], [0, -H + .12, 0]).add(rbox(.02, .012, .15, .004), M.amber, [.826, 1.4, 1.1], [0, .12, 0]);
    f.build();
    const r = part('door_rear_' + L, 'Rear ' + L + ' door', [-.08, .9, .9], 'y', flip ? -1.12 : 1.12, flip);
    door(r, -.905, -.075, [[-.905, 1.285], [-.075, 1.285], [-.075, 1.88], [-.905, 1.88]], [[-.86, 1.325], [-.12, 1.325], [-.12, 1.84], [-.86, 1.84]], true); r.build();
  }
  const gate = part('tailgate', 'Tailgate', [-2.0, 1.875, 0], 'z', -1.42);
  const G = (p, m, o) => gate.add(panel(p, REAR, o), m), up = [[-.7, 1.285], [.7, 1.285], [.592, 1.868], [-.592, 1.868]], gin = [[-.6, 1.36], [.6, 1.36], [.51, 1.81], [-.51, 1.81]];
  G(sym([[.7, .7], [.7, 1.285]]), M.paint, { t: .05 }); frame(gate, up, gin, REAR, M.paint, { t: .05 }); G(gin.map(([x, y]) => [x * 1.02, 1.585 + (y - 1.585) * 1.03]), M.tint, { d: -.012, t: .025, b: 0 });
  G(sym([[.6, .8], [.66, 1.0], [.6, 1.2]]), M.paint, { d: .012, t: .015 }); G(sym([[.69, 1.235], [.69, 1.262]]), M.tail, { d: .012, t: .015, b: .002 }); G(sym([[.23, .86], [.23, .98]]), M.black, { d: .018, t: .01 });
  { const [g, m] = textPlate(NAME, .44, .075, '', '#e8e3d6', '800 84px Saira,Arial', 30); gate.add(rbox(.008, .09, .5, .003), M.gloss, [-2.256, 1.115, 0]).add(g, m, [-2.2615, 1.115, 0], [0, -H, 0]); }
  gate.add(rbox(.03, .035, .2, .01), M.gloss, [-2.265, .96, 0]).add(tube([[-2.22, 1.36, 0], [-2.2, 1.44, .12], [-2.18, 1.5, .24]], .007, 10), M.black).add(rbox(.12, .03, 1.1, .01), M.black, [-2.05, 1.875, 0], [0, 0, .1]).add(rbox(.012, .018, .4, .004), M.tail, [-2.115, 1.872, 0]);
  G(sym([[.66, .73], [.66, 1.27]]), M.plastic, { d: -.05, t: .025 }); gate.add(rbox(.02, .2, .7, .01), M.carpet, [-2.155, .98, 0]).add(tube([[-2.16, 1.18, -.1], [-2.13, 1.18, -.08], [-2.13, 1.18, .08], [-2.16, 1.18, .1]], .01, 14), M.alu).add(rbox(.03, .05, .08, .008), M.steel, [-2.18, .73, 0]).build();

  /* ===== cabin ===== */
  const I = new Part('interior', car);
  for (const s of [1, -1]) seat(I, M, .02, s * .39);
  for (const z of [-.42, 0, .42]) seat(I, M, -.83, z, z ? .46 : .36, true);
  I.add(rbox(.5, .22, 1.24, .03), M.leather2, [-.83, .76, 0]);
  for (const s of [1, -1]) { // belts
    I.add(tube([[-.1, 1.72, s * .72], [-.15, 1.64, s * .7], [-.17, 1.2, s * .8], [-.17, .7, s * .82]], .012, 24, false, 4), M.belt).add(rbox(.03, .06, .04, .008), M.plastic, [-.1, 1.72, s * .735]).add(rbox(.03, .09, .02, .006), M.red, [-.12, .99, s * .13]).add(tube([[-1.2, 1.6, s * .68], [-1.14, 1.35, s * .62], [-1.1, 1.0, s * .66]], .012, 16, false, 4), M.belt);
    for (const x of [-.55, .5]) I.add(rbox(.42, .012, .42, .005), M.rubber, [x, .65, s * .42]).add(rbox(.36, .006, .36, .003), M.dark, [x, .656, s * .42]);
  }
  // dashboard: soft pad, leather band, carbon insert, lower cabin
  const D2 = (p, mat, z0, z1, o = {}) => I.add(panel(p, { f: (x, y, d) => [x, y, z1 + d] }, { t: z1 - z0, b: .008, ...o }), mat);
  D2([[.95, 1.24], [.95, .98], [.72, .98], [.6, 1.1], [.565, 1.175], [.6, 1.225], [.75, 1.255]], M.leather2, -.84, .84);
  D2([[.61, 1.09], [.57, 1.165], [.582, 1.185], [.64, 1.1]], M.leather, -.835, .845, { b: .003 });
  D2([[.735, .97], [.625, 1.055], [.64, 1.08], [.75, .99]], M.carbon, -.83, .83, { b: .003 });
  D2([[.95, .99], [.95, .8], [.86, .8], [.74, .97]], M.plastic, -.82, .82);
  I.add(rbox(.006, .006, 1.62, .002), M.ambient, [.598, 1.082, 0]).add(tube([[.574, 1.19, -.82], [.574, 1.19, .82]], .003, 4), M.stitch).add(tube([[.62, 1.234, -.82], [.62, 1.234, .82]], .003, 4), M.stitch);
  const face = [-.35, -H, 0];
  for (const z of [-.75, -.13, .2, .74]) { // air vents
    const w = Math.abs(z) > .5 ? .13 : .15; I.add(rbox(w, .07, .03, .01), M.gloss, [.592, 1.135, z], face).add(rbox(w - .02, .052, .032, .005), M.under, [.588, 1.136, z], face); for (let i = -1; i < 2; i++) I.add(box(w - .022, .004, .02), M.alu, [.578 + i * .004, 1.138 + i * .015, z], [-.1, -H, 0]); I.add(rbox(.01, .03, .012, .003), M.brass, [.572, 1.138, z], face);
  }
  // instrument binnacle and centre screen
  D2([[.75, 1.24], [.62, 1.24], [.6, 1.3], [.62, 1.385], [.7, 1.375], [.78, 1.3]], M.leather2, -.6, -.16);
  I.add(rbox(.39, .13, .012, .01), M.gloss, [.596, 1.305, -.38], [-.1, -H, 0]).add(rbox(.44, .25, .022, .012), M.gloss, [.562, 1.22, .1], [-.16, -H - .06, 0]).add(rbox(.34, .12, .012, .008), M.gloss, [.584, 1.215, .5], [-.3, -H, 0]);
  // glovebox line, passenger grab bar
  I.add(tube([[.6, 1.03, .34], [.56, 1.045, .37], [.56, 1.045, .7], [.6, 1.03, .73]], .013, 24), M.alu).add(rbox(.04, .02, .07, .005), M.alu, [.725, .955, .5]);
  // centre console
  D2([[.8, 1.0], [.66, 1.0], [.44, .93], [-.32, .93], [-.36, .7], [.8, .7]], M.plastic, -.13, .13); D2([[.62, .995], [.44, .938], [-.05, .938], [-.05, .943], [.44, .943], [.62, 1.0]], M.carbon, -.115, .115, { b: 0 });
  I.add(rbox(.3, .05, .24, .025), M.leather, [-.2, .955, 0]).add(tube([[-.34, .982, .06], [-.06, .982, .06]], .003, 6), M.stitch).add(tube([[-.34, .982, -.06], [-.06, .982, -.06]], .003, 6), M.stitch);
  for (const z of [-.055, .055]) I.add(tor(.038, .006, 28), M.alu, [.05, .945, z], [H, 0, 0]).add(cyl(.036, .003, 28), M.under, [.05, .945, z]);
  I.add(rbox(.12, .02, .09, .01), M.gloss, [.22, .948, -.03]).add(cyl(.012, .09, 14), M.steel, [.22, .99, -.03], [0, 0, .15]).add(rbox(.075, .05, .05, .02, 4), M.leather2, [.21, 1.05, -.03], [0, 0, .15]).add(rbox(.03, .006, .03, .002), M.brass, [.205, 1.077, -.03], [0, 0, .15]);
  I.add(cyl(.032, .025, 28), M.alu, [.36, .952, .02]).add(cyl(.026, .028, 28), M.gloss, [.36, .954, .02]).add(cyl(.024, .012, 28), M.red, [.36, .949, -.07]).add(tor(.026, .003, 24), M.alu, [.36, .955, -.07], [H, 0, 0]);
  for (let i = 0; i < 6; i++) I.add(rbox(.03, .014, .028, .004), M.gloss, [.51 + (i % 2) * .04, .969 + (i % 2) * .012, -.07 + (i >> 1) * .07], [0, 0, .3]);
  for (let i = 0; i < 6; i++) I.add(cyl(.016, .022, 20), M.alu, [.655, 1.03, -.115 + i * .046 + .1], [0, 0, H - .6]);
  I.add(rbox(.03, .1, .2, .01), M.plastic, [-.37, .83, 0]).add(rbox(.01, .05, .13, .004), M.gloss, [-.387, .85, 0]).add(cyl(.01, .008, 12), M.brass, [-.387, .79, .04], [0, 0, H]);
  // pedals
  for (const [z, w, h] of [[-.27, .05, .14], [-.38, .09, .07], [-.56, .08, .16]]) { I.add(rbox(.015, h, w, .005), M.alu, [.8, .78, z], [0, 0, -.45]).add(box(.012, .16, .014), M.dark, [.845, .87, z], [0, 0, -.2]); for (let i = -1; i < 2; i++) I.add(box(.008, .008, w * .8), M.rubber, [.792 + i * .008, .784 + i * h * .28, z], [0, 0, -.45]); }
  I.add(cyl(.03, .3, 20), M.plastic, [.56, 1.13, -.38], [0, 0, H - .36]).add(rbox(.1, .08, .09, .02), M.plastic, [.5, 1.15, -.38], [0, 0, -.36]).both; I.add(cyl(.006, .14, 8), M.gloss, [.47, 1.16, -.28], [H + .15, 0, 0]).add(cyl(.006, .14, 8), M.gloss, [.47, 1.16, -.48], [H - .15, 0, 0]);
  // cargo: cases, extinguisher, first aid, net rail
  I.add(rbox(.42, .22, .5, .02), M.black, [-1.68, .87, -.32]).add(rbox(.43, .02, .51, .008), M.dark, [-1.68, .93, -.32]); for (const z of [-.45, -.19]) I.add(rbox(.02, .05, .05, .006), M.steel, [-1.895, .92, z]); I.add(tube([[-1.9, .87, -.4], [-1.925, .86, -.38], [-1.925, .86, -.26], [-1.9, .87, -.24]], .009, 12), M.steel);
  I.add(rbox(.3, .2, .34, .03), M.green, [-1.66, .855, .2]).add(box(.004, .1, .03), M.white, [-1.812, .855, .2]).add(box(.004, .03, .1), M.white, [-1.812, .855, .2]).add(rbox(.03, .03, .12, .01), M.black, [-1.66, .965, .2]);
  I.add(cyl(.055, .3, 24), M.red, [-1.98, .815, .3], [H, 0, 0]).add(cyl(.02, .06, 12), M.black, [-1.98, .815, .48], [H, 0, 0]).add(tube([[-1.98, .85, .5], [-1.95, .88, .4], [-1.95, .87, .22]], .009, 12), M.rubber);
  for (let i = 0; i < 6; i++) I.add(box(1.05, .006, .02), M.alu, [-1.66, .753, -.55 + i * .22]);
  I.add(rbox(.03, .5, 1.24, .02), M.plastic, [-1.25, 1.1, 0], [0, 0, .2]).build();

  // steering wheel: own hexagonal flat-bottom design
  const so = new THREE.Group(); so.name = 'steering_column'; so.position.set(.42, 1.155, -.38); so.rotation.set(-.36, -H, 0, 'YXZ'); car.add(so);
  const W = new Part('steering_wheel', so), rim = [...Array(12)].map((_, i) => { const a = i / 12 * 6.283 + .262, r = .182; return [Math.cos(a) * r, Math.max(-.142, Math.sin(a) * r * .94), 0]; });
  W.add(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(rim.map(p => V(...p)), true), 90, .0165, 14, true), M.leather2);
  for (const s of [1, -1]) { W.add(tube([[s * .178, .06, .004], [s * .186, 0, .004], [s * .17, -.07, .004]], .019, 14, false, 12), M.leather).add(rbox(.1, .034, .02, .008), M.dark, [s * .12, .008, -.004], [0, 0, s * .05]).add(rbox(.075, .05, .016, .012), M.gloss, [s * .098, .012, .012]); for (let i = 0; i < 4; i++) W.add(rbox(.02, .013, .008, .003), M.alu, [s * (.085 + (i % 2) * .026), .022 - (i >> 1) * .02, .021]); W.add(rbox(.05, .1, .006, .01), M.brass, [s * .12, .04, -.035], [0, 0, -s * .2]); }
  for (const s of [1, -1]) W.add(rbox(.016, .1, .014, .005), M.dark, [s * .035, -.095, -.002], [0, 0, s * .16]);
  W.add(rbox(.024, .012, .036, .004), M.red, [0, .172, 0]);
  const hub = new THREE.Shape([[-.062, .03], [-.04, .055], [.04, .055], [.062, .03], [.05, -.045], [.03, -.06], [-.03, -.06], [-.05, -.045]].map(p => new THREE.Vector2(...p)));
  W.add(new THREE.ExtrudeGeometry(hub, { depth: .026, bevelSize: .008, bevelThickness: .01, bevelSegments: 4 }), M.leather2, [0, 0, -.006]);
  { const [g, m] = textPlate(NAME, .07, .014, '', '#d9d3c4', '800 74px Saira,Arial', 16); W.add(g, m, [0, .0, .0315]); } W.add(cyl(.045, .07, 24), M.plastic, [0, 0, -.045], [H, 0, 0]).build();

  // live screens
  const scr = (w, h, pw, ph, p, r) => { const c = document.createElement('canvas'); c.width = pw; c.height = ph; const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; const m = new THREE.MeshBasicMaterial({ map: t, toneMapped: false }); m.name = 'screen'; const me = new THREE.Mesh(plane(w, h), m); me.name = 'screen'; me.position.set(...p); me.rotation.set(r[0], r[1], 0, 'YXZ'); car.add(me); return { x: c.getContext('2d'), c, t }; };
  const screens = { cluster: scr(.37, .112, 1024, 310, [.5885, 1.3055, -.38], [-.1, -H]), centre: scr(.42, .23, 1024, 560, [.5498, 1.222, .1007], [-.16, -H - .06]), pass: scr(.32, .1, 768, 240, [.577, 1.2175, .5], [-.3, -H]) };
  fix.build();

  /* ===== wheels ===== */
  const w0 = wheel(M), wheels = [];
  for (const [x, z] of [[1.5, .87], [1.5, -.87], [-1.5, .87], [-1.5, -.87]]) {
    const st = new THREE.Group(), sp = w0.clone(); st.name = `wheel_${x > 0 ? 'front' : 'rear'}_${z > 0 ? 'right' : 'left'}`; st.position.set(x, .46, z); if (z < 0) sp.rotation.y = Math.PI; st.add(sp); car.add(st); wheels.push({ st, sp, front: x > 0 });
  }
  { const s = w0.clone(); s.name = 'spare_wheel'; s.scale.setScalar(.92); s.rotation.x = -H; s.position.set(-1.43, 2.2, -.04); T.roof.add(s); }

  const up1 = V(0, 1, 0), tmp = V(0, 0, 0), dir = V(0, 0, 0);
  function pose() {
    for (const k in T) { const t = T[k]; if (t.g) t.g.rotation[t.axis] = t.cur * t.ang; }
    for (const s of strut) {
      const h = T[s.id]; tmp.copy(s.b).sub(h.g.position).applyAxisAngle(V(0, 0, 1), h.g.rotation.z).add(h.g.position); dir.copy(tmp).sub(s.a); const L = dir.length(); dir.normalize();
      s.g.position.copy(s.a); s.g.quaternion.setFromUnitVectors(up1, dir); const body = s.id === 'bonnet' ? .34 : .26; s.c.scale.y = Math.min(body, L); s.c.position.y = Math.min(body, L) / 2; s.k.scale.y = L; s.k.position.y = L / 2;
    }
  }
  pose();
  return { car, M, T, screens, wheels, steer: W.g, pose };
}
