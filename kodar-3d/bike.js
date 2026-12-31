// Kodar Saker: an original hyperbike with an articulated rider. x forward, y up, tyres touch y = 0.
import * as THREE from 'three';
import { Part, V, box, rbox, cyl, tor, tube, canvasTex, H } from './kit.js';

const sp = (v, e) => Math.sign(v) * Math.abs(v) ** e, mix = (a, b, t) => a + (b - a) * t;
// smooth body from cross-sections [x, bottom, top, half width, roundness]
function loft(S, { rings = 44, seg = 40, art = false } = {}) {
  const c = new THREE.CatmullRomCurve3(S.map(s => V(s[0], s[1], s[2])), false, 'centripetal'), w = new THREE.CatmullRomCurve3(S.map(s => V(s[0], s[3], s[4] ?? 1)), false, 'centripetal'), p = [], ix = [];
  for (let i = 0; i <= rings; i++) { const t = i / rings, a = c.getPoint(t), b = w.getPoint(t); for (let j = 0; j <= seg; j++) { const q = j / seg * Math.PI * 2; p.push(a.x, (a.y + a.z) / 2 + (a.z - a.y) / 2 * sp(Math.sin(q), b.z), Math.max(.002, b.y) * sp(Math.cos(q), b.z)); if (i < rings && j < seg) { const k = i * (seg + 1) + j; ix.push(k, k + 1, k + seg + 1, k + 1, k + seg + 2, k + seg + 1); } } }
  let g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setIndex(ix); g.computeVertexNormals();
  const N = g.attributes.normal; for (let i = 0; i <= rings; i++) { const a = i * (seg + 1), b = a + seg, n = V(N.getX(a) + N.getX(b), N.getY(a) + N.getY(b), N.getZ(a) + N.getZ(b)).normalize(); N.setXYZ(a, n.x, n.y, n.z); N.setXYZ(b, n.x, n.y, n.z); }
  { const P = g.attributes.position; let o = 0; for (let i = 0; i < P.count; i++) o += N.getZ(i) * P.getZ(i); if (o < 0) { const I = g.index.array; for (let i = 0; i < I.length; i += 3) { const t = I[i]; I[i] = I[i + 1]; I[i + 1] = t; } for (let i = 0; i < N.array.length; i++) N.array[i] *= -1; } }
  g = g.toNonIndexed(); const P = g.attributes.position, uv = new Float32Array(P.count * 2);
  for (let i = 0; i < P.count; i += 3) { const right = P.getZ(i) + P.getZ(i + 1) + P.getZ(i + 2) > 0; for (let k = i; k < i + 3; k++) { const u = (P.getX(k) + 1.15) / 2.3, v = (P.getY(k) - .1) / 1.1; uv[k * 2] = right ? u : 1 - u; uv[k * 2 + 1] = (right ? .5 : 0) + v * .5; } }
  g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); return g;
}
const capsule = (L, r1, r2, sz = 1) => { const g = new THREE.CapsuleGeometry(1, 1, 8, 18), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const y = p.getY(i), top = y > 0, r = top ? r2 : r1; p.setXYZ(i, p.getX(i) * r, top ? L / 2 + (y - .5) * r : -L / 2 + (y + .5) * r, p.getZ(i) * r * sz); } g.computeVertexNormals(); return g; };

export function buildBike(M) {
  const bike = new THREE.Group(); bike.name = 'kodar_saker';
  const art = canvasTex(2048, 1024, (c, w, h) => {
    for (const s of [0, 1]) { // top half: right side, bottom half: left side
      c.save(); c.beginPath(); c.rect(0, s * h / 2, w, h / 2); c.clip(); c.translate(0, s * h / 2); const X = x => (s ? 1 - (x + 1.15) / 2.3 : (x + 1.15) / 2.3) * w, Y = y => (1 - (y - .1) / 1.1) * h / 2;
      const g = c.createLinearGradient(0, 0, 0, h / 2); g.addColorStop(0, '#24282d'); g.addColorStop(1, '#101316'); c.fillStyle = g; c.fillRect(0, 0, w, h / 2);
      const poly = (col, pts) => { c.fillStyle = col; c.beginPath(); c.moveTo(X(pts[0][0]), Y(pts[0][1])); for (let i = 1; i < pts.length; i += 3) c.bezierCurveTo(X(pts[i][0]), Y(pts[i][1]), X(pts[i + 1][0]), Y(pts[i + 1][1]), X(pts[i + 2][0]), Y(pts[i + 2][1])); c.fill(); };
      poly('#b4531f', [[1.15, .86], [.8, .98], [.45, .86], [.3, .62], [.18, .42], [-.1, .34], [-.4, .36], [-.1, .24], [.25, .2], [.42, .5], [.55, .72], [.85, .8], [1.15, .82]]);
      poly('#d8c9ac', [[1.15, .895], [.8, 1.01], [.42, .89], [.27, .64], [.42, .87], [.8, .985], [1.15, .875]]);
      poly('#b4531f', [[-.35, .84], [-.6, .9], [-.85, .98], [-1.12, .985], [-.9, .92], [-.6, .82], [-.35, .8]]);
      c.fillStyle = '#efe7d6'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.font = '700 66px Saira,Arial'; c.save(); c.translate(X(.17), Y(.615)); c.rotate(s ? .1 : -.1); c.fillText('SAKER', 0, 0); c.restore(); c.font = '600 26px Saira,Arial'; c.fillText('KODAR', X(-.62), Y(.855)); c.restore();
    }
  });
  const mat = (name, o) => { const m = new THREE.MeshStandardMaterial(o); m.name = name; return m; };
  const paint = new THREE.MeshPhysicalMaterial({ map: art, metalness: .45, roughness: .32, clearcoat: 1, clearcoatRoughness: .07 }); paint.name = 'saker_paint';
  const black = mat('saker_black', { color: '#121416', roughness: .55, metalness: .25 }), metal = mat('saker_metal', { color: '#8e9498', roughness: .3, metalness: 1 }), pipe = mat('saker_pipe', { color: '#6f6a66', roughness: .26, metalness: 1 }), rub = mat('saker_rubber', { color: '#0e0f10', roughness: .88 }), gold = mat('saker_fork', { color: '#a8783a', roughness: .3, metalness: 1 }), seat = mat('saker_seat', { color: '#17181a', roughness: .8 }), lite = mat('saker_head', { color: '#fff', emissive: '#eaf2ff', emissiveIntensity: 6 }), rear = mat('saker_tail', { color: '#5a0d0a', emissive: '#ff2416', emissiveIntensity: .9 }), turn = mat('saker_turn', { color: '#b5641c', emissive: '#ff8a1c', emissiveIntensity: .5 });
  const glass = new THREE.MeshPhysicalMaterial({ color: '#20272c', transparent: true, opacity: .34, roughness: .05, metalness: 0, side: THREE.DoubleSide, depthWrite: false }); glass.name = 'saker_screen';

  /* bodywork */
  const B = new Part('fairing', bike);
  B.add(loft([[1.05, .85, .9, .02], [1.0, .785, .965, .12], [.86, .725, 1.06, .2, .95], [.64, .675, 1.11, .245, .9], [.42, .5, 1.07, .255, .85], [.16, .4, .98, .235, .85], [-.05, .45, .9, .19, .9], [-.22, .58, .84, .1]]), paint);
  B.add(loft([[.42, .34, .46, .05], [.35, .22, .55, .17, .9], [.12, .145, .55, .225, .85], [-.16, .145, .48, .205, .85], [-.32, .19, .4, .12], [-.38, .26, .33, .02]]), paint);
  B.add(loft([[.36, .88, 1.02, .07], [.25, .8, 1.115, .18, .9], [.06, .78, 1.13, .205, .85], [-.12, .76, 1.05, .165, .9], [-.25, .76, .91, .1], [-.31, .78, .85, .03]]), paint);
  B.add(loft([[-.28, .7, .8, .06], [-.48, .73, .87, .14], [-.68, .775, 1.0, .155, .9], [-.85, .84, 1.035, .125, .9], [-1.0, .915, 1.0, .07], [-1.09, .95, .98, .015]]), paint);
  B.add(loft([[-.18, .8, .88, .08], [-.33, .78, .885, .145, .8], [-.52, .8, .9, .14, .8], [-.64, .83, .93, .09]]), seat);
  B.both(rbox(.2, .03, .012, .006), black, [.33, .83, .247], [0, 0, -.35]); B.both(rbox(.17, .026, .012, .006), black, [.3, .775, .25], [0, 0, -.35]); B.both(rbox(.14, .022, .012, .006), black, [.27, .725, .249], [0, 0, -.35]);
  B.both(loft([[.99, .85, .87, .006], [.95, .835, .895, .02], [.84, .85, .93, .02], [.8, .88, .92, .006]]), black, [0, 0, .135], [0, .5, 0]);
  B.add(rbox(.05, .05, .1, .02), lite, [1.0, .9, 0], [0, 0, .5]); B.add(rbox(.05, .035, .12, .015), lite, [1.02, .835, 0]); B.both(rbox(.09, .012, .012, .005), lite, [.93, .945, .115], [0, .62, .38]);
  B.add(rbox(.03, .03, .13, .01), rear, [-1.05, .975, 0]); B.both(rbox(.12, .014, .012, .005), rear, [-.97, .985, .072], [0, -.42, .1]);
  B.both(tube([[.7, 1.05, .2], [.68, 1.12, .28], [.66, 1.13, .34]], .009), black, [0, 0, 0]); B.both(rbox(.05, .075, .14, .025), black, [.65, 1.145, .39], [0, .15, 0]); B.both(rbox(.004, .058, .12, .002), metal, [.623, 1.145, .39], [0, .15, 0]); B.both(rbox(.05, .02, .02, .008), turn, [.69, 1.145, .4]);
  B.add(rbox(.22, .012, .13, .005), black, [-1.08, .76, 0], [0, 0, 1.0]); const plateT = canvasTex(256, 160, (c, w, h) => { c.fillStyle = '#e9e4d6'; c.fillRect(0, 0, w, h); c.fillStyle = '#17191b'; c.font = '700 74px Saira,Arial'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('KDR', w / 2, 50); c.fillText('07', w / 2, 114); });
  B.add(new THREE.PlaneGeometry(.15, .095), mat('saker_plate', { map: plateT, roughness: .6 }), [-1.1, .765, 0], [-.55, -H, 0]);
  B.both(tube([[-.98, .93, .03], [-1.05, .86, .035], [-1.075, .8, .035]], .009, 10), black, [0, 0, 0]);
  B.build();
  const scr = new THREE.Mesh(loft([[.93, 1.0, 1.05, .05], [.78, 1.0, 1.175, .15, .95], [.6, 1.02, 1.28, .172, .95], [.45, 1.06, 1.315, .16, .95]]), glass); scr.name = 'screen'; scr.renderOrder = 4; bike.add(scr);

  /* frame, engine, exhaust, swingarm */
  const E = new Part('chassis', bike);
  E.add(rbox(.5, .34, .34, .04), black, [.06, .5, 0]); E.both(cyl(.085, .05, 28), metal, [-.05, .42, .19], [H, 0, 0]); E.both(cyl(.06, .06, 28), black, [.12, .37, .2], [H, 0, 0]);
  E.both(tube([[.46, .86, .1], [.2, .8, .17], [-.1, .66, .175], [-.28, .45, .14]], .032), metal, [0, 0, 0], [0, 0, 0]);
  E.both(tube([[-.24, .43, .15], [-.45, .4, .155], [-.74, .325, .15]], .034, 24), metal, [0, 0, 0]); E.add(rbox(.12, .07, .3, .02), metal, [-.32, .43, 0]); E.both(cyl(.03, .04, 16), black, [-.74, .325, .18], [H, 0, 0]);
  E.add(tube([[-.3, .5, 0], [-.38, .74, 0]], .035, 8), gold); E.add(tor(.095, .008, 30), metal, [-.74, .325, -.12]); E.add(rbox(.5, .012, .014, .004), metal, [-.5, .41, -.12], [0, 0, .02]); E.add(rbox(.5, .012, .014, .004), metal, [-.5, .25, -.12], [0, 0, .16]);
  for (const z of [-.05, .05]) E.add(tube([[.33, .5, z * 2], [.42, .34, z * 2], [.3, .19, z], [-.1, .165, z], [-.35, .22, z * 2]], .022), pipe);
  E.both(loft([[-.34, .2, .26, .03], [-.42, .19, .3, .05], [-.7, .25, .4, .062], [-1.0, .36, .5, .056], [-1.09, .41, .5, .04]]), pipe, [0, 0, .215]); E.both(cyl(.034, .02, 24), black, [-1.095, .456, .215], [0, 0, H]); E.both(rbox(.24, .05, .012, .006), black, [-.7, .34, .28], [0, 0, -.35]);
  E.both(cyl(.011, .1, 10), metal, [-.42, .4, .2], [H, 0, 0]); E.both(rbox(.12, .12, .012, .006), black, [-.36, .45, .16], [0, 0, .5]);
  E.add(loft([[-.5, .6, .66, .05], [-.6, .665, .7, .09], [-.78, .685, .71, .095], [-.95, .64, .665, .085], [-1.02, .59, .61, .06]]), black); E.both(tube([[-.5, .43, .14], [-.6, .56, .13], [-.66, .68, .075]], .009, 10), black, [0, 0, 0]); E.build();

  /* wheels */
  function wheel(R, r, front) {
    const g = new THREE.Group(), P = new Part(front ? 'front_wheel' : 'rear_wheel', g); P.add(new THREE.TorusGeometry(R, r, 20, 56), rub); for (let i = 0; i < 28; i++) { const a = i / 28 * Math.PI * 2; for (const s of [-1, 1]) P.add(box(.05, .007, .012), black, [Math.cos(a + s * .05) * (R + r * .8), Math.sin(a + s * .05) * (R + r * .8), s * r * .6], [s * .6, 0, a + H + s * .5]); }
    P.add(new THREE.TorusGeometry(R - r * .72, .022, 10, 48), gold); P.add(cyl(.036, .15, 20), metal, [0, 0, 0], [H, 0, 0]); for (let i = 0; i < 5; i++) { const a = i / 5 * Math.PI * 2, L = R - r * .72; for (const s of [-.17, .17]) { const x1 = Math.cos(a) * .03, y1 = Math.sin(a) * .03, x2 = Math.cos(a + s) * L, y2 = Math.sin(a + s) * L; P.add(rbox(Math.hypot(x2 - x1, y2 - y1), .018, .026, .006), gold, [(x1 + x2) / 2, (y1 + y2) / 2, 0], [0, 0, Math.atan2(y2 - y1, x2 - x1)]); } }
    for (const z of front ? [-.075, .075] : [.085]) { P.add(new THREE.RingGeometry(front ? .095 : .07, front ? .15 : .11, 40), metal, [0, 0, z + .003]); P.add(new THREE.RingGeometry(front ? .095 : .07, front ? .15 : .11, 40), metal, [0, 0, z - .003], [0, Math.PI, 0]); P.add(cyl(front ? .096 : .072, .012, 28), black, [0, 0, z], [H, 0, 0]); } P.build(); return g;
  }
  const rw = wheel(.228, .098, false); rw.position.set(-.74, .325, 0); bike.add(rw);
  const rake = new THREE.Group(), fork = new THREE.Group(); rake.position.set(.74, .32, 0); rake.rotation.z = .365; rake.add(fork); bike.add(rake); const fw = wheel(.24, .08, true); fork.add(fw);
  const F = new Part('fork', fork); F.both(cyl(.021, .4, 18), metal, [0, .2, .1]); F.both(cyl(.029, .4, 20), gold, [0, .5, .1]); F.add(rbox(.07, .035, .27, .012), black, [0, .42, 0]); F.add(rbox(.08, .028, .27, .012), metal, [0, .66, 0]); F.both(rbox(.06, .1, .04, .015), black, [-.12, .05, .085]);
  F.both(cyl(.013, .22, 14), black, [-.02, .63, .22], [H, 0, 0]); F.both(cyl(.019, .13, 18), rub, [-.035, .635, .3], [H, .14, 0]); F.both(rbox(.012, .012, .17, .004), metal, [.05, .635, .28], [0, -.12, 0]);
  F.add(loft([[.2, .27, .3, .03], [.12, .315, .345, .075], [-.02, .335, .37, .09], [-.17, .275, .3, .085], [-.27, .16, .185, .06]].map(s => s)), paint); F.build();

  /* dash */
  const dc = canvasTex(512, 256, () => { }), dash = new THREE.Mesh(new THREE.PlaneGeometry(.2, .1), new THREE.MeshBasicMaterial({ map: dc })); dash.rotation.set(0, -H, 0); const dg = new THREE.Group(); dg.position.set(.555, 1.165, 0); dg.rotation.z = -.7; dg.add(dash); bike.add(dg); const db = new THREE.Mesh(rbox(.03, .125, .225, .012), black); db.position.x = .018; dg.add(db);

  /* rider: true-length limbs placed by two-bone IK every frame */
  const suit = mat('suit', { color: '#1b1d20', roughness: .62 }), suit2 = mat('suit_accent', { color: '#a34a1c', roughness: .58 }), pale = mat('suit_pale', { color: '#cfc4ae', roughness: .6 }), boot = mat('boots', { color: '#0f1011', roughness: .5 }), visor = mat('visor', { color: '#0a0d10', roughness: .06, metalness: .7 });
  const rider = new THREE.Group(); rider.name = 'rider'; bike.add(rider); const mk = (g, m, par = rider) => { const o = new THREE.Mesh(g, m); o.castShadow = o.receiveShadow = true; par.add(o); return o; };
  const LA = [.32, .32], LL = [.45, .45], limb = {}; for (const s of [-1, 1]) limb[s] = { ua: mk(capsule(LA[0], .062, .05), suit), fa: mk(capsule(LA[1], .05, .038), suit2), th: mk(capsule(LL[0], .092, .066), suit), sh: mk(capsule(LL[1], .064, .046), suit), kn: mk(new THREE.SphereGeometry(.07, 16, 12), suit2), el: mk(new THREE.SphereGeometry(.052, 14, 10), pale), hand: mk(rbox(.095, .06, .095, .025), boot), foot: mk(rbox(.27, .085, .095, .035), boot), sho: mk(new THREE.SphereGeometry(.082, 18, 14), suit2) };
  const hips = mk(capsule(.13, .125, .125, 1.0), suit); hips.rotation.x = H; const torso = mk(capsule(.4, .135, .155, 1.22), suit), stripe = mk(capsule(.34, .1, .125, .62), pale), hump = mk(capsule(.2, .05, .062, 1.1), suit2);
  const neck = mk(capsule(.12, .066, .06), suit); const head = new THREE.Group(); rider.add(head); { const P = new Part('helmet', head), sh = new THREE.SphereGeometry(.142, 36, 26); P.add(sh, black, [0, .01, 0], [0, 0, 0], [1.1, 1.02, .93]); P.add(new THREE.SphereGeometry(.145, 36, 14, 0, 6.3, 0, .72), suit2, [-.004, .012, 0], [0, 0, .2], [1.1, 1.03, .93]); P.add(new THREE.SphereGeometry(.147, 30, 12, Math.PI - 1.15, 2.3, 1.12, .62), visor, [.006, .012, 0], [0, 0, 0], [1.1, 1.02, .93]); P.add(rbox(.1, .075, .17, .035), black, [.105, -.085, 0]); P.add(rbox(.1, .035, .1, .015), black, [-.15, .035, 0], [0, 0, -.2]); P.build(); }
  const Y = V(0, 1, 0), d = V(0, 0, 0), e = V(0, 0, 0), pl = V(0, 0, 0), span = (o, a, b) => { o.position.copy(a).add(b).multiplyScalar(.5); o.quaternion.setFromUnitVectors(Y, d.copy(b).sub(a).normalize()); };
  function ik(a, b, L, pole, out) { d.copy(b).sub(a); const D = Math.min(d.length(), L[0] + L[1] - .003); d.normalize(); const x = (L[0] ** 2 - L[1] ** 2 + D * D) / (2 * D), h = Math.sqrt(Math.max(0, L[0] ** 2 - x * x)); pl.copy(pole).addScaledVector(d, -pole.dot(d)).normalize(); out.copy(a).addScaledVector(d, x).addScaledVector(pl, h); return e.copy(a).addScaledVector(d, D); }
  const hip = V(0, 0, 0), sh = V(0, 0, 0), A = V(0, 0, 0), C = V(0, 0, 0), J = V(0, 0, 0), tip = V(0, 0, 0), pole = V(0, 0, 0), eye = V(0, 0, 0);
  // tuck 0..1, lean in radians (+ right), stop 0..1 (left foot down), steer and spin in radians
  function pose({ tuck, lean, stop, steer, spin }) {
    fork.rotation.y = -steer; fw.rotation.z = -spin; rw.rotation.z = -spin; fork.updateMatrix(); rake.updateMatrix(); const off = lean * .13;
    hip.set(-.4, .985 - .02 * stop, off); sh.set(mix(-.015, .06, tuck), mix(1.39, 1.255, tuck), off * 1.5); hips.position.copy(hip); span(torso, hip, sh); span(stripe, A.copy(hip).add(C.set(-.02, .045, 0)), J.copy(sh).add(C.set(-.03, .048, 0))); A.copy(sh).lerp(hip, .1).add(C.set(-.06, .125, 0)); J.copy(sh).lerp(hip, .55).add(C.set(-.05, .1, 0)); span(hump, J, A);
    head.position.set(sh.x + mix(.115, .16, tuck), sh.y + mix(.2, .15, tuck), sh.z * 1.15); head.rotation.set(-lean * .55, -lean * .35, mix(-.05, .12, tuck)); span(neck, A.set(sh.x + .02, sh.y + .04, sh.z), J.copy(head.position).add(C.set(-.03, -.05, 0))); eye.copy(head.position); eye.x += .06; eye.y += .045;
    for (const s of [-1, 1]) { const q = limb[s]; A.set(sh.x + .01, sh.y - .01, sh.z + s * .185); q.sho.position.copy(A); C.set(-.05, .655, s * .3).applyMatrix4(fork.matrix).applyMatrix4(rake.matrix); tip.copy(ik(A, C, LA, pole.set(-.3, -.35, s * 1), J)); span(q.ua, A, J); span(q.fa, J, tip); q.el.position.copy(J); q.hand.position.copy(C).add(A.set(-.005, .012, 0)); q.hand.rotation.set(0, -steer, -.25);
      const dn = s < 0 ? stop : 0, out = Math.max(0, s * lean); A.set(hip.x, hip.y - .02, hip.z + s * .095); C.set(mix(-.44, -.2, dn), mix(.47, .13, dn), s * mix(.2, .36, dn)); tip.copy(ik(A, C, LL, pole.set(1, .45, s * (.12 + out * 1.3 + dn * .3)), J)); span(q.th, A, J); span(q.sh, J, tip); q.kn.position.copy(J); q.foot.position.set(tip.x + .07, tip.y - .055, tip.z); q.foot.rotation.set(0, 0, mix(-.22, 0, dn)); }
  }
  function screen(kmh, gear, rpm, top) { const c = dc.image.getContext('2d'); c.fillStyle = '#080a0b'; c.fillRect(0, 0, 512, 256); c.fillStyle = '#23292a'; c.fillRect(20, 18, 472, 30); c.fillStyle = rpm > .93 ? '#e0402f' : '#e9e2d0'; c.fillRect(20, 18, 472 * Math.min(1, rpm), 30); c.fillStyle = '#fff'; c.textAlign = 'right'; c.font = '800 150px Saira,Arial'; c.fillText(kmh, 330, 196); c.textAlign = 'left'; c.font = '600 34px Saira,Arial'; c.fillText('km/h', 344, 196); c.font = '800 86px Saira,Arial'; c.fillText(gear, 344, 142); c.fillStyle = '#9aa19d'; c.font = '600 28px Saira,Arial'; c.fillText('Best ' + top, 24, 236); dc.needsUpdate = true; }
  pose({ tuck: 0, lean: 0, stop: 1, steer: 0, spin: 0 }); screen(0, 'N', 0, 0);
  return { bike, pose, screen, rear, eye, head, rider };
}
