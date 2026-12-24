// Ten exam-style films, in order of how often each topic appears in Cambridge O Level 4024 papers, 2018 to 2025.
// freq: [sittings out of 16, questions, approximate marks]. All questions here are original.
const DEG = Math.PI / 180, PI = Math.PI, FILMS = [], minus = s => String(s).replace('-', '\u2212');
const num = (x, d = 1) => minus(String(+x.toFixed(d)));
const gcd = (a, b) => b ? gcd(b, a % b) : a, frac = (a, b) => { const g = gcd(a, b) || 1; return a === 0 ? '0' : a === b ? '1' : `${a / g}/${b / g}`; };
const E3 = new THREE.Euler(), P3 = new THREE.Vector3(), S3 = new THREE.Vector3();
// Instance with a turn about the z axis
const put = (b, i, x, y, z, rz, sx, sy, sz) => M.compose(P3.set(x, y, z), Q.setFromEuler(E3.set(0, 0, rz)), S3.set(sx, sy, sz)).toArray(b.a, i * 16);
const box = () => new THREE.BoxGeometry(1, 1, 1), cols = (...h) => h.map(col);
const labs = (g, ...px) => px.map(p => { const l = label(p); g.add(l); return l; });
const rods = (g, n, c = PAL.cream) => { const b = new Beads(n, c, { geo: cyl() }); g.add(b.mesh); return b; };
const beads = (g, n, c, o) => { const b = new Beads(n, c || 0, { ...(c ? {} : { tint: true }), ...o }); g.add(b.mesh); return b; };
const window_ = (a, b, t, f = .7) => ss(a, a + f, t) * (1 - ss(b - f, b, t));
const lines = (g, x0, x1, y0, y1, u, op = .2) => {
  const p = []; for (let x = x0; x <= x1; x++) p.push(x * u, y0 * u, 0, x * u, y1 * u, 0); for (let y = y0; y <= y1; y++) p.push(x0 * u, y * u, 0, x1 * u, y * u, 0);
  const G = new THREE.BufferGeometry(); G.setAttribute('position', new THREE.Float32BufferAttribute(p, 3));
  const m = new THREE.LineSegments(G, new THREE.LineBasicMaterial({ color: 0xffc9b5, transparent: true, opacity: op, fog: false })); g.add(m); return m;
};
const plate = (pts, depth, c, alpha) => {
  const s = new THREE.Shape(pts.map(p => new THREE.Vector2(...p))), m = new THREE.Mesh(new THREE.ExtrudeGeometry(s, { depth, bevelSize: .03, bevelThickness: .03, bevelSegments: 3 }), skin(c, alpha ? { alpha } : {}));
  m.castShadow = m.receiveShadow = !alpha; return m;
};
const run = (t0, n, dt, notes, v = .3) => Array.from({ length: n }, (_, i) => [t0 + i * dt, notes[i % notes.length], v]);

/* 1. Factorising with area */
FILMS.push({
  id: 'factorise', name: 'Factorising', dur: 34, root: 110, freq: [16, 52, 172], ask: 'Factorise x\u00b2 + 7x + 12.',
  beats: [[0, 'Build the expression out of pieces: one x by x square, seven strips of length x, and twelve single beads.'],
    [6, 'Try to make a rectangle. Put five strips on one side and two on the other. The corner holds only ten beads, so two are left over.'],
    [14, 'Split the strips four and three instead. The corner now holds exactly twelve. Look for two numbers that add to 7 and multiply to 12.'],
    [22, 'The rectangle measures x + 4 by x + 3. Those two sides are the factors.'],
    [28, 'Answer: (x + 4)(x + 3). Change x and the pieces still fit, whatever its value.']],
  par: { label: 'Value of x', min: 2, max: 7, step: .1, fmt: v => num(v), at: t => Math.round(K(t, [[28.5, 4], [30, 5.5], [32, 3], [33.5, 4]]) * 10) / 10 },
  build(g) { this.b = beads(g, 8, 0, { geo: box() }); this.u = beads(g, 12, PAL.cream); this.C = cols(PAL.coral, PAL.teal, PAL.mustard); this.L = labs(g, 44, 44, 40, 40); this.g = g; },
  at(t, x) {
    const m1 = ss(6.2, 9, t), m2 = ss(14.3, 17.5, t), k = .62, a = lerp(5, 4, m2), b = lerp(2, 3, m2), W = lerp(x + 9.6, x + a, m1), H = lerp(x, x + b, m1), ox = -W / 2, oy = -H / 2;
    const A = (X, Y) => [(X + ox) * k, (Y + oy) * k];
    let [X, Y] = A(x / 2, x / 2); put(this.b, 0, X, Y, 0, 0, x * k * .97, x * k * .97, .5); this.b.tint(0, this.C[0]);
    for (let i = 0; i < 7; i++) {
      const pos = r => i < r ? [x + .5 + i, x / 2, 0] : [x / 2, x + .5 + i - r, 1], p0 = [x + 1.1 + i * 1.32, x / 2, 0], p1 = pos(5), p2 = pos(4), z = Math.sin(PI * m1) * .9 + (i === 4 ? Math.sin(PI * m2) * 1.6 : 0);
      const q = [0, 1, 2].map(j => lerp(lerp(p0[j], p1[j], m1), p2[j], m2)); [X, Y] = A(q[0], q[1]);
      put(this.b, i + 1, X, Y, z, q[2] * PI / 2, .94 * k, x * k * .97, .5); this.b.tint(i + 1, this.C[1]);
    }
    this.b.done(8);
    for (let i = 0; i < 12; i++) {
      const p0 = [x + 1.1 + (i % 6) * 1.5, -1 - Math.floor(i / 6) * 1.1], p1 = i < 10 ? [x + .5 + i % 5, x + .5 + Math.floor(i / 5)] : [x + 2 + (i - 10) * 1.1, x + 3], p2 = [x + .5 + i % 4, x + .5 + Math.floor(i / 4)];
      const n1 = ss(7.5 + i * .12, 9.3 + i * .12, t), n2 = ss(15.5 + i * .1, 17.5 + i * .1, t), px = lerp(lerp(p0[0], p1[0], n1), p2[0], n2), py = lerp(lerp(p0[1], p1[1], n1), p2[1], n2);
      [X, Y] = A(px, py); this.u.set(i, X, Y, Math.sin(PI * n1) + Math.sin(PI * n2) * .8, .44 * k * (i > 9 ? 1 + .18 * window_(10, 15, t) * Math.sin(t * 6) : 1));
    }
    this.u.done(12);
    const e = ss(21.5, 23, t); [X, Y] = A((x + 4) / 2, -1); this.L[0].say('x + 4', X, Y, .3, e); [X, Y] = A(-1.3, (x + 3) / 2); this.L[1].say('x + 3', X, Y, .3, e);
    [X, Y] = A(x / 2, x / 2); this.L[2].say('x\u00b2', X, Y, .4, 1 - ss(20, 21.5, t)); [X, Y] = A(x + 1.1, x / 2); this.L[3].say('x', X, Y, .4, 1 - ss(5.5, 6.2, t));
    const v = x * x + 7 * x + 12; return t < 14 ? (m1 > .9 ? '5 \u00d7 2 = 10, two beads short of a fit' : 'x\u00b2 + 7x + 12') : t < 28 ? '4 + 3 = 7 and 4 \u00d7 3 = 12' : `(x + 4)(x + 3) = ${num(x + 4)} \u00d7 ${num(x + 3)} = ${num(v, 2)}`;
  },
  cam: (t, x) => ({ th: K(t, [[0, -20], [9, 14], [20, 22], [34, -12]]), ph: K(t, [[0, 16], [20, 12], [34, 14]]), fov: 28, w: K(t, [[0, (x + 11) * .66], [9, (x + 9) * .66]]), h: (x + 6) * .66, at: [0, 0, 0] }),
  hits: () => [...run(7.5, 12, .13, [0, 4, 7, 12]), ...run(15.6, 12, .12, [12, 16, 19, 24]), [22, 0, .5], [22.1, 7, .5], [28, 12, .5]]
});

/* 2. Volume and surface area: cone on a hemisphere, with a true unrolling of the cone */
FILMS.push({
  id: 'solids', name: 'Volume and surface area', dur: 38, root: 87.31, freq: [16, 26, 147], ask: 'A solid is a cone on top of a hemisphere, both of radius 3 cm. The cone is 4 cm high. Find its volume and its total surface area.',
  beats: [[0, 'Exam solids are nearly always two simple shapes joined together. Pull them apart and do one at a time.'],
    [7, 'The cone fills one third of the cylinder around it: a third of \u03c0 \u00d7 3\u00b2 \u00d7 4, which is 12\u03c0. The hemisphere is two thirds of \u03c0 \u00d7 3\u00b3, which is 18\u03c0.'],
    [15, 'For surface area, unroll the cone. It opens into a sector whose radius is the slant height. By Pythagoras that is 5 cm.'],
    [22, 'Its area is \u03c0 \u00d7 3 \u00d7 5 = 15\u03c0, and the hemisphere\u2019s curved surface is 2 \u00d7 \u03c0 \u00d7 3\u00b2 = 18\u03c0.'],
    [28, 'The circle where they meet is hidden inside, so leave it out. Counting it is the classic lost mark.'],
    [33, 'Volume: 30\u03c0, or 94.2 cm\u00b3. Surface area: 33\u03c0, or 104 cm\u00b2, to three significant figures.']],
  par: { label: 'Cone height', min: 1, max: 8, step: .1, fmt: v => num(v) + ' cm', at: () => 4 },
  build(g) {
    this.hemi = new THREE.Mesh(new THREE.SphereGeometry(1, 72, 32, 0, 2 * PI, PI / 2, PI / 2), skin(PAL.teal)); this.hemi.material.side = 2;
    this.NS = 14; this.NA = 80; const idx = []; for (let i = 0; i < this.NS; i++) for (let j = 0; j < this.NA; j++) { const a = i * (this.NA + 1) + j, b = a + this.NA + 1; idx.push(a, b, a + 1, b, b + 1, a + 1); }
    const G = new THREE.BufferGeometry(); G.setAttribute('position', new THREE.BufferAttribute(new Float32Array((this.NS + 1) * (this.NA + 1) * 3), 3)); G.setAttribute('normal', new THREE.BufferAttribute(new Float32Array((this.NS + 1) * (this.NA + 1) * 3), 3)); G.setIndex(idx);
    this.cone = new THREE.Mesh(G, skin(PAL.coral)); this.cone.material.side = 2; this.cone.frustumCulled = false;
    this.cyl = new THREE.Mesh(new THREE.CylinderGeometry(1, 1, 1, 64, 1, true), skin(PAL.cream, { alpha: .3 })); this.disc = new THREE.Mesh(new THREE.CircleGeometry(1, 64), skin(PAL.mustard)); this.disc.material.side = 2;
    for (const m of [this.hemi, this.cone]) m.castShadow = m.receiveShadow = true; g.add(this.hemi, this.cone, this.cyl, this.disc); this.rod = rods(g, 1); this.L = labs(g, 40, 40, 36);
  },
  at(t, H) {
    const u = .6, r = 3 * u, h = H * u, l = Math.hypot(r, h), apart = ss(4, 7, t) * (1 - ss(29.5, 32.5, t)), un = ss(15.5, 19.5, t) * (1 - ss(26, 29, t)), a0 = Math.asin(r / l), al = lerp(a0, PI / 2, un), s = Math.sin(al), c = Math.cos(al), Th = 2 * PI * r / l;
    const P = this.cone.geometry.attributes.position, N = this.cone.geometry.attributes.normal; let n = 0;
    for (let i = 0; i <= this.NS; i++) for (let j = 0; j <= this.NA; j++) { const d = i / this.NS * l, f = (j / this.NA - .5) * Th / s; P.setXYZ(n, d * s * Math.sin(f), -d * c, d * s * Math.cos(f)); N.setXYZ(n++, c * Math.sin(f), s, c * Math.cos(f)); }
    P.needsUpdate = N.needsUpdate = true;
    const base = lerp(0, 1.15, apart), top = base + h; this.cone.position.set(0, lerp(top, 1.0 + l * .75, un), 0); this.cone.rotation.x = un * PI / 2;
    this.hemi.scale.setScalar(r); this.hemi.position.y = lerp(0, -.35, apart);
    const cy = window_(8, 14.5, t); this.cyl.visible = cy > .01; this.cyl.scale.set(r * 1.01, h, r * 1.01); this.cyl.position.y = base + h / 2; this.cyl.material.opacity = .3 * cy;
    const dk = window_(27.8, 33, t); this.disc.visible = dk > .01; this.disc.scale.setScalar(r * .99 * dk || .001); this.disc.rotation.x = -PI / 2; this.disc.position.y = lerp(0, .4, apart);
    const sl = window_(19.2, 26, t), ap = this.cone.position.y; this.rod.rod(0, [0, ap, .06], [l * Math.sin(-.9), ap - l * Math.cos(.9), .06], .035 * sl); this.rod.done(sl > .01 ? 1 : 0);
    const L = Math.hypot(3, H), v1 = 3 * H, a1 = 3 * L, S = `${num(a1, 1)}\u03c0`; const vol = window_(8.5, 15.2, t), ar = window_(21.5, 28, t);
    if (vol > .01) this.L[0].say(`${num(v1)}\u03c0`, 0, base + h * .36, r + .3, vol); else this.L[0].say(S, 0, ap - l * .6, .3, ar);
    this.L[1].say('18\u03c0', 0, -.35 - r * .45, r + .2, Math.max(vol, ar)); this.L[2].say(`${num(L, 2)} cm`, l * Math.sin(-.9) * .5 - .7, ap - l * Math.cos(.9) * .5 + .35, .3, sl);
    if (t < 7) return 'Two shapes, one solid'; if (t < 15) return `${num(v1)}\u03c0 + 18\u03c0 = ${num(v1 + 18)}\u03c0 cm\u00b3`; if (t < 22) return `Slant height \u221a(3\u00b2 + ${num(H)}\u00b2) = ${num(L, 2)} cm`; if (t < 33) return `${S} + 18\u03c0 = ${num(a1 + 18, 1)}\u03c0 cm\u00b2`;
    return `Volume ${+((v1 + 18) * PI).toPrecision(3)} cm\u00b3, surface ${+((a1 + 18) * PI).toPrecision(3)} cm\u00b2`;
  },
  cam: (t, H) => ({ th: K(t, [[0, -40], [7, 0], [15, 24], [19, 6], [27, 0], [38, 60]]), ph: K(t, [[0, 10], [15, 12], [19, 4], [28, 24], [38, 10]]), fov: 28, w: 7.4, h: K(t, [[0, 5.6], [6, 7.6], [15, 7.8], [18.5, 9], [26, 9], [29, 7.8], [33, 5.8]]) + Math.max(0, H - 4) * .8, at: [0, K(t, [[0, .35], [7, .7], [19, .8], [29, .7], [33, .35]]) + (H - 4) * .3, 0] }),
  hits: () => [[4.2, 0, .5], [8, 7, .5], [12, 12, .4], ...run(15.6, 16, .24, [0, 2, 4, 7, 9, 12]), [22, 12, .5], [28, 3, .5], [33, 0, .6], [33.1, 7, .5], [33.2, 12, .5]]
});

/* 3. Reverse percentage: a hundred beads are the old price */
FILMS.push({
  id: 'percentages', name: 'Percentages', dur: 34, root: 123.47, freq: [16, 29, 132], ask: 'In a sale, prices are reduced by 20%. A coat costs $96 in the sale. Work out its price before the sale.',
  beats: [[0, 'Let one hundred beads stand for the price before the sale. Each bead is one per cent of it.'],
    [6, 'The sale takes twenty beads away. The eighty that remain are worth $96.'],
    [13, 'So one bead is worth 96 \u00f7 80, which is $1.20.'],
    [19, 'Bring the twenty beads back. One hundred of them make 100 \u00d7 $1.20 = $120.'],
    [26, 'The common mistake is to add 20% to $96, which gives $115.20. The 20% was taken from the old price, not the sale price.']],
  par: { label: 'Reduction', min: 5, max: 60, step: 1, fmt: v => v + '%', at: () => 20 },
  build(g) { this.b = beads(g, 100); this.C = cols(PAL.coral, PAL.teal, PAL.mustard); this.L = labs(g, 44, 40, 44); this.tray = new THREE.Mesh(box(), skin(0xa04052, { rough: .85 })); this.tray.receiveShadow = true; g.add(this.tray); },
  at(t, r) {
    const keep = 100 - r, one = 96 / keep, d = .56, pick = window_(13.2, 19, t, 1.2); this.tray.scale.set(5.9, 5.9, .12); this.tray.position.z = -.34;
    for (let i = 0; i < 100; i++) {
      const gx = (i % 10 - 4.5) * d, gy = (Math.floor(i / 10) - 4.5) * d, out = i >= keep, j = i - keep, f = out ? j / r : 0, q = out ? ss(6.4 + f * 1.8, 8.4 + f * 1.8, t) * (1 - ss(19.6 + f * 3, 21.6 + f * 3, t)) : 0, one1 = i === 44 ? pick : 0;
      const ox = 4.1 + (j % 5) * d * .92, oy = 2.4 - Math.floor(j / 5) * d * .92, z = Math.sin(PI * q) * 1.8 + one1 * 2.2;
      this.b.set(i, lerp(gx, ox, q), lerp(gy, oy, q) + .03 * Math.sin(t * 2 + i), z, .255 * (1 + one1 * .7)); this.b.tint(i, this.C[i === 44 && pick > .3 ? 2 : out ? 1 : 0]);
    }
    this.b.done(100);
    const back = ss(23.5, 24.5, t); this.L[0].say(`${keep}% = $96`, 0, -3.45, .3, ss(8.8, 9.6, t) * (1 - ss(22.7, 23.4, t))); this.L[2].say(`100% = $${num(one * 100, 2)}`, 0, -3.45, .3, back);
    this.L[1].say(`1% = $${one.toFixed(2)}`, .2, 1.05, 2.4, ss(14, 14.8, t) * (1 - ss(18, 18.8, t)));
    return t < 6 ? '100 beads = 100%' : t < 13 ? `${keep}% of the old price is $96` : t < 24 ? `1% = $96 \u00f7 ${keep} = $${one.toFixed(2)}` : `Price before the sale: $${(one * 100).toFixed(2).replace('.00', '')}`;
  },
  cam: t => ({ th: K(t, [[0, -26], [8, 8], [14, 20], [20, 4], [34, -14]]), ph: K(t, [[0, 14], [14, 10], [34, 12]]), fov: 28, w: K(t, [[0, 6.6], [7, 10.6], [23, 10.4], [26, 7.4]]), h: 8, at: [K(t, [[0, 0], [7, 1.7], [23, 1.7], [26, 0]]), -.3, 0] }),
  hits: () => [...run(6.6, 20, .1, [12, 10, 7, 5, 3, 0], .25), [13.5, 12, .6], ...run(20.2, 20, .15, [0, 3, 5, 7, 10, 12], .28), [24, 0, .5], [24.1, 7, .5], [24.2, 12, .5]]
});

/* 4. Probability without replacement: every ordered pair laid out */
FILMS.push({
  id: 'probability', name: 'Probability', dur: 36, root: 98, freq: [16, 27, 110], ask: 'A bag holds 5 red and 3 blue beads. Two are taken at random without replacement. Find the probability that both are red.',
  beats: [[0, 'Here are the eight beads. Any one of them could be taken first.'],
    [5, 'Lay out every possible pair: the first bead chosen goes across, the second goes up. That makes a grid of sixty-four.'],
    [11.5, 'Without replacement you cannot take the same bead twice, so the diagonal drops out. Fifty-six equally likely pairs remain.'],
    [18, 'Lift the pairs that are red and red. There are five choices, then four: twenty pairs out of fifty-six.'],
    [25, 'This is the tree diagram rule. Multiply along the branch: 5/8 \u00d7 4/7 = 20/56 = 5/14. The second fraction has one bead fewer.'],
    [31, 'One of each colour is the other usual part. It can happen in two orders, so add them: 15/56 + 15/56 = 15/28.']],
  par: { label: 'Red beads out of 8', min: 2, max: 7, step: 1, fmt: v => `${v}`, at: () => 5 },
  build(g) { this.b = beads(g, 144); this.C = cols(PAL.coral, 0x3f86b8); this.L = labs(g, 34, 34); this.dim = col(0x7d3a4a); this.tmp = new THREE.Color(); },
  at(t, R) {
    const d = .8, p = i => (i - 3.5) * d, red = i => i < R ? 0 : 1, up = ss(5, 6.5, t), drop = ss(12, 14, t), rr = ss(18.5, 20.5, t) * (1 - ss(30.5, 31.8, t)), mix = ss(31.5, 33, t); let n = 0;
    for (let i = 0; i < 8; i++) {
      this.b.set(n, p(i) * lerp(1.15, 1, up), lerp(0, p(0) - 1.05, up) + .04 * Math.sin(t * 2 + i), 0, lerp(.4, .3, up)); this.b.tint(n++, this.C[red(i)]);
      this.b.set(n, p(0) - 1.05, p(i), 0, .3 * ss(5.5 + i * .1, 6.3 + i * .1, t)); this.b.tint(n++, this.C[red(i)]);
    }
    for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) {
      const born = ss(6.6 + (i + j) * .2, 7.4 + (i + j) * .2, t), same = i === j, a = red(i), b = red(j), hot = (a + b === 0 ? rr : 0) + (a !== b ? mix : 0), any = Math.max(rr, mix), s = .185 * born * (same ? 1 - drop : 1), z = hot * .7 - (same ? drop * 3 : 0), y = p(j) - (same ? drop * drop * 2 : 0);
      for (const [k, c] of [[-1, a], [1, b]]) { this.b.set(n, p(i) + k * .17, y, z, s * (1 + .15 * hot)); this.b.tint(n++, this.tmp.copy(this.C[c]).lerp(this.dim, any * (1 - hot) * .8)); }
    }
    this.b.done(n);
    this.L[0].say('first bead', 0, p(0) - 1.75, 0, up); this.L[1].say('second bead', p(0) - 1.1, p(7) + .75, 0, up);
    const both = R * (R - 1), one = 2 * R * (8 - R);
    return t < 5 ? `${R} red, ${8 - R} blue` : t < 11.5 ? '8 \u00d7 8 = 64 pairs' : t < 18 ? '64 \u2212 8 = 56 pairs' : t < 31 ? `Both red: ${both} of 56 = ${frac(both, 56)}` : `One of each: ${one} of 56 = ${frac(one, 56)}`;
  },
  cam: t => ({ th: K(t, [[0, -18], [7, 0], [13, 16], [20, 20], [26, 10], [36, -18]]), ph: K(t, [[0, 12], [13, 14], [20, 22], [36, 16]]), fov: 28, w: K(t, [[0, 8.4], [7, 9]]), h: K(t, [[0, 5], [6.5, 9.4]]), at: [K(t, [[0, 0], [7, -.4]]), K(t, [[0, 0], [7, -.25]]), .2] }),
  hits: () => [...run(.5, 8, .3, [0, 3, 7, 10]), ...run(6.7, 15, .2, [0, 2, 4, 7, 9, 12]), [12.2, -5, .6], ...run(18.6, 10, .15, [12, 16, 19]), [25, 7, .5], ...run(31.6, 10, .12, [7, 12, 14])]
});

/* 5. Mean from grouped data: the mean is the balance point */
const GRP = { f: [4, 9, 5, 2], e: [0, 10, 20, 30, 50], m: [5, 15, 25, 40] };
FILMS.push({
  id: 'averages', name: 'Mean of grouped data', dur: 36, root: 110, freq: [16, 27, 105], ask: 'Times for 20 students: 4 took 0 to 10 minutes, 9 took 10 to 20, 5 took 20 to 30 and 2 took 30 to 50. Calculate an estimate of the mean.',
  beats: [[0, 'Twenty beads for twenty students. You know which group each time falls in, but not the exact time.'],
    [6, 'So make a fair guess. Move every bead to the middle of its group: 5, 15, 25 and 40. That is why the answer is only an estimate.'],
    [13, 'Multiply each middle value by its frequency, then add: 20 + 135 + 125 + 80 = 360.'],
    [20, 'The mean is where this beam balances. Rest it at 25 and it tips to the left. Slide the support along until it sits level.'],
    [28, 'It balances at 360 \u00f7 20 = 18 minutes. Divide by the 20 students, not by the 4 groups.']],
  par: { label: 'Support at', min: 5, max: 45, step: .1, fmt: v => num(v) + ' min', at: t => K(t, [[23.5, 25], [27, 18]]) },
  build(g) { this.b = beads(g, 20); this.bar = beads(g, 1, PAL.cream, { geo: box() }); this.sep = rods(g, 5); this.piv = new THREE.Mesh(new THREE.ConeGeometry(.55, 1.2, 40), skin(PAL.mustard)); this.piv.castShadow = true; g.add(this.piv); this.C = cols(PAL.coral, PAL.teal, PAL.mustard, PAL.rose); this.L = labs(g, 32, 32, 32, 32); this.M = labs(g, 34, 34, 34, 34); },
  at(t, pv) {
    const k = .21, X = v => (v - 25) * k, on = ss(20, 21.5, t), w = 18 - pv, tilt = -Math.sign(w) * Math.min(.22, Math.abs(w) * .024) * on, c = Math.cos(tilt), s = Math.sin(tilt), px = X(pv), R = (x, y) => [px + (x - px) * c - y * s, (x - px) * s + y * c]; let n = 0;
    GRP.f.forEach((f, j) => { for (let i = 0; i < f; i++) {
      const v = GRP.e[j] + (GRP.e[j + 1] - GRP.e[j]) * (.12 + .76 * rnd(n * 3 + 5)), q = ss(6.4 + n * .14, 8 + n * .14, t), y0 = .4 + 2.6 * rnd(n * 5 + 2) + .12 * Math.sin(t * 1.3 + n), y1 = .36 + i * .47, [x, y] = R(lerp(X(v), X(GRP.m[j]), q), lerp(y0, y1, q));
      this.b.set(n, x, y, (1 - q) * .8 * (rnd(n) - .5), .235); this.b.tint(n++, this.C[j]);
    } });
    this.b.done(20); put(this.bar, 0, ...R(0, 0), 0, tilt, 50 * k + .5, .16, .9); this.bar.done(1);
    GRP.e.forEach((v, i) => { const a = R(X(v), .08), b = R(X(v), 3.6); this.sep.rod(i, [...a, -.42], [...b, -.42], .014 * (1 - ss(12, 13, t) * .6)); }); this.sep.done(5);
    this.piv.visible = on > .01; this.piv.scale.setScalar(on || .001); this.piv.position.set(px, -.72, 0);
    GRP.m.forEach((m, j) => { const [x, y] = R(X(m), -.42); this.L[j].say(ss(6, 7, t) > .5 ? `${m}` : `${GRP.e[j]}\u2013${GRP.e[j + 1]}`, x, y, .6, 1); const [a, b] = R(X(m), .5 + GRP.f[j] * .47 + .3); this.M[j].say(`${GRP.f[j]} \u00d7 ${m} = ${GRP.f[j] * m}`, a, b + (j % 2 ? 0 : .05), .2, ss(13.2 + j * .9, 14 + j * .9, t) * (1 - ss(19.6, 20.4, t))); });
    return t < 6 ? 'Exact times unknown' : t < 13 ? 'Middles: 5, 15, 25, 40' : t < 20 ? '20 + 135 + 125 + 80 = 360' : Math.abs(w) < .06 ? 'Balanced: 360 \u00f7 20 = 18 minutes' : `Support at ${num(pv)}: ${w < 0 ? 'left side is heavier' : 'right side is heavier'}`;
  },
  cam: t => ({ th: K(t, [[0, -24], [8, 0], [20, 14], [28, -6], [36, 16]]), ph: K(t, [[0, 16], [20, 8], [36, 12]]), fov: 28, w: 12.4, h: 7.2, at: [0, K(t, [[0, 1.5], [21, 1.35]]), 0] }),
  hits: () => [...run(7.6, 20, .14, [0, 4, 7, 11, 12]), ...run(13.4, 4, .9, [0, 7, 12, 16], .5), [21, -5, .6], [27, 12, .5], [28, 0, .6], [28.1, 7, .5]]
});

/* 6. Cumulative frequency: eighty plants stacked in order become the curve */
const CF = { x: p => 50 + 10 / Math.log(3) * Math.log(p / (1 - p)) };
FILMS.push({
  id: 'cumulative-frequency', name: 'Cumulative frequency', dur: 36, root: 87.31, freq: [16, 25, 96], ask: 'The heights of 80 plants are recorded. Use the cumulative frequency curve to estimate the median and the interquartile range.',
  beats: [[0, 'Eighty plants, one bead each, piled up by height in groups of 10 cm. This is a histogram.'],
    [6.5, 'Now put them in order and let each bead sit one step above the last. The piles turn into the cumulative frequency curve.'],
    [13.5, 'The median is the middle plant. Go to 40 on the frequency axis, across to the curve, then down. It reads 50 cm.'],
    [20.5, 'The lower quartile is a quarter of the way up, at 20 plants: 40 cm. The upper quartile is at 60 plants: 60 cm.'],
    [28.5, 'The interquartile range is 60 \u2212 40 = 20 cm. Subtract the heights, never the frequencies.']],
  par: { label: 'Share of plants', min: 5, max: 95, step: 1, fmt: v => `${Math.round(v)}%`, at: t => K(t, [[13.5, 5], [16, 50], [20.5, 50], [22.5, 25], [24.5, 25], [27, 75], [30, 75], [32, 50]]) },
  build(g) { this.b = beads(g, 84, PAL.coral); this.ax = rods(g, 2); this.ln = rods(g, 3, PAL.mustard); this.q = rods(g, 3, PAL.teal); this.L = labs(g, 34, 30, 30, 30, 30, 30, 30); this.g0 = lines(g, 0, 10, 0, 8, 1); this.g0.scale.set(1.1, .8, 1); this.g0.position.set(-5.5, -3.2, -.25); },
  at(t, P) {
    const X = v => (v - 50) * .11, Y = c => c * .08 - 3.2, cnt = {}; let bar;
    for (let i = 0; i < 80; i++) {
      const v = CF.x((i + .5) / 80), j = Math.floor(v / 10), c = cnt[j] = (cnt[j] || 0) + 1, q = ss(7 + i * .045, 8.8 + i * .045, t);
      this.b.set(i, lerp(X(j * 10 + 5) + ((c - 1) % 2 - .5) * .3, X(v), q), lerp(-3.05 + Math.floor((c - 1) / 2) * .25, Y(i + 1), q), Math.sin(PI * q) * 1.2, lerp(.125, .11, q));
    }
    this.b.done(80); this.ax.rod(0, [-5.5, -3.2, 0], [5.6, -3.2, 0], .03); this.ax.rod(1, [-5.5, -3.2, 0], [-5.5, 3.3, 0], .03 * ss(6.5, 7.5, t)); this.ax.done(2);
    const v = CF.x(P / 100), c = P * .8, on = ss(13.5, 14.5, t); this.ln.rod(0, [-5.5, Y(c), .16], [X(v), Y(c), .16], .035 * on); this.ln.rod(1, [X(v), Y(c), .16], [X(v), -3.2, .16], .035 * on); this.ln.done(on > .01 ? 2 : 0);
    const a = ss(23.5, 24.4, t), b = ss(27.2, 28, t), z = ss(28.6, 30, t); this.q.rod(0, [X(40), Y(20), .1], [X(40), -3.2, .1], .028 * a); this.q.rod(1, [X(60), Y(60), .1], [X(60), -3.2, .1], .028 * b); this.q.rod(2, [X(40), -2.75, .2], [lerp(X(40), X(60), z), -2.75, .2], .07 * Math.min(1, z * 5)); this.q.done(a > .01 ? 3 : 0);
    this.L[0].say(`${num(v, 0)} cm`, X(v), -3.95 - .35 * on, .2, on); [0, 20, 80, 100].forEach((h, i) => this.L[1 + i].say(`${h}`, X(h), -3.6, 0, .85));
    const f = ss(9, 10, t); this.L[5].say(`${Math.round(c)}`, -6, Y(c), .1, on); this.L[6].say('80', -5.95, Y(80), 0, f * .85 * (Math.abs(c - 80) < 9 ? .2 : 1));
    return t < 6.5 ? 'Piles for each 10 cm' : t < 13.5 ? 'Adding up as you go: 1, 2, 3 \u2026 80' : t > 28.5 && t < 32 ? 'Interquartile range: 60 \u2212 40 = 20 cm' : `${Math.round(P)}% of 80 is ${num(c, 0)} plants: under ${num(v, 0)} cm`;
  },
  cam: t => ({ th: K(t, [[0, -30], [7, 22], [13, 0], [28, 0], [36, 14]]), ph: K(t, [[0, 18], [7, 14], [13, 2], [28, 2], [36, 8]]), fov: 28, w: 13, h: 8.6, at: [-.1, -.35, 0] }),
  hits: () => [...Array.from({ length: 40 }, (_, i) => [7.8 + i * .09, i * .6, .18]), [16, 12, .6], [22.5, 7, .5], [27, 19, .5], [30, 0, .5], [30.1, 12, .5]]
});

/* 7. Transformations: name it fully */
const TA = [[2, 1], [5, 1], [5, 3]], CEN = [1, 0], U7 = .78, turn7 = (p, a) => { const x = p[0] - CEN[0], y = p[1] - CEN[1], c = Math.cos(a), s = Math.sin(a); return [CEN[0] + x * c - y * s, CEN[1] + x * s + y * c]; };
FILMS.push({
  id: 'transformations', name: 'Transformations', dur: 34, root: 123.47, freq: [16, 16, 84], ask: 'Triangle A is mapped onto triangle B. Describe fully the single transformation.',
  beats: [[0, 'Triangle A is coral and triangle B is teal. Which one move takes A onto B?'],
    [5.5, 'They are the same size, so it is not an enlargement. B has not been flipped over, so it is not a reflection. It faces a new way, so it is a rotation.'],
    [13, 'Find the centre: the one point that is equally far from each corner and its partner. Here it is (1, 0).'],
    [19.5, 'Now turn A about that point. Every corner swings along its own arc through a quarter turn, anticlockwise.'],
    [27, 'Write all three parts: rotation, 90\u00b0 anticlockwise, centre (1, 0). Each part earns its own mark.']],
  par: { label: 'Turn', min: 0, max: 360, step: 1, fmt: v => Math.round(v) + '\u00b0', at: t => K(t, [[20, 0], [25, 90]]) },
  build(g) {
    lines(g, -4, 6, -2, 6, U7).position.z = -.2; const sc = p => p.map(v => v * U7);
    this.A = plate(TA.map(sc), .22, PAL.coral); this.B = plate(TA.map(p => sc(turn7(p, PI / 2))), .22, PAL.teal); this.m = new THREE.Group(); this.mv = plate(TA.map(p => [(p[0] - CEN[0]) * U7, (p[1] - CEN[1]) * U7]), .26, PAL.mustard); this.m.add(this.mv); this.m.position.set(CEN[0] * U7, CEN[1] * U7, .3); g.add(this.A, this.B, this.m);
    this.ax = rods(g, 2); this.r = rods(g, 6); this.tr = beads(g, 200, PAL.cream, { seg: 2 }); this.c = beads(g, 1, PAL.cream); this.L = labs(g, 44, 44, 34);
  },
  at(t, a) {
    const k = U7, C = [CEN[0] * k, CEN[1] * k, .5]; this.ax.rod(0, [-4 * k, 0, -.2], [6 * k, 0, -.2], .025); this.ax.rod(1, [0, -2 * k, -.2], [0, 6 * k, -.2], .025); this.ax.done(2);
    const c = ss(13.4, 14.4, t); this.c.set(0, ...C, .16 * c * (1 + .12 * Math.sin(t * 4))); this.c.done(1);
    const go = ss(19.3, 20, t); this.m.visible = go > 0; this.m.rotation.z = a * DEG; let n = 0;
    for (let i = 0; i < 3; i++) { const A = TA[i], B = turn7(A, lerp(PI / 2, a * DEG, go)), f = ss(14 + i * 1.2, 15 + i * 1.2, t); this.r.rod(2 * i, C, [lerp(C[0], A[0] * k, f), lerp(C[1], A[1] * k, f), .5], .028 * f); this.r.rod(2 * i + 1, C, [lerp(C[0], B[0] * k, f), lerp(C[1], B[1] * k, f), .5], .028 * f);
      const N = Math.floor(a / 360 * 64); if (go > 0) for (let j = 0; j <= N; j++) { const p = turn7(A, j / 64 * 2 * PI); this.tr.set(n++, p[0] * k, p[1] * k, .55, .055); } }
    this.r.done(c > .01 ? 6 : 0); this.tr.done(n);
    this.L[0].say('A', 4.1 * k, 1.6 * k, .6, 1 - go); this.L[1].say('B', -.6 * k, 3.1 * k, .6, 1); this.L[2].say('(1, 0)', 1.2 * k, -.75 * k, .5, c);
    return t < 5.5 ? 'One move, three marks' : t < 13 ? 'Type: rotation' : t < 19.5 ? 'Centre: (1, 0)' : t < 27 ? `Turned ${Math.round(a)}\u00b0 anticlockwise` : Math.abs(a - 90) < 1 ? 'Rotation, 90\u00b0 anticlockwise, centre (1, 0)' : `A turn of ${Math.round(a)}\u00b0 misses B`;
  },
  cam: t => ({ th: K(t, [[0, -28], [6, -8], [13, 6], [20, 22], [34, -10]]), ph: K(t, [[0, 18], [13, 8], [20, 14], [34, 10]]), fov: 28, w: 8.6, h: 7.2, at: [.8, 1.5, 0] }),
  hits: () => [[5.5, 7, .5], [13.6, 12, .5], ...run(14, 6, .6, [0, 7, 12]), ...run(20.2, 18, .27, [0, 2, 4, 7, 9, 12, 14, 16, 19], .28), [27, 0, .5], [27.6, 7, .5], [28.2, 12, .5]]
});

/* 8. Venn diagrams: beads counted twice belong in the overlap */
const VEN = (() => {
  const r = 2.55, d = 1.45, s = .62, P = []; for (let j = -5; j <= 5; j++) for (let i = -9; i <= 9; i++) P.push([(i + (j & 1) / 2) * s, j * s * .87]);
  const inn = (p, c) => Math.hypot(p[0] - c, p[1]) < r - .3, out = (p, c) => Math.hypot(p[0] - c, p[1]) > r + .28, by = c => (a, b) => Math.hypot(a[0] - c, a[1]) - Math.hypot(b[0] - c, b[1]);
  return { r, d, a: P.filter(p => inn(p, -d) && out(p, d)).sort(by(-2.6)), b: P.filter(p => inn(p, d) && out(p, -d)).sort(by(2.6)), ab: [[0, 0], [0, .56], [0, -.56], [.5, .28], [-.5, .28], [.5, -.28], [-.5, -.28], [0, 1.12], [0, -1.12], [.5, .84], [-.5, .84], [.5, -.84], [-.5, -.84], [0, 1.68], [0, -1.68]], disc: Array.from({ length: 30 }, (_, i) => { const q = .47 * Math.sqrt(i + .4), a = i * 2.39996; return [q * Math.cos(a), q * Math.sin(a)]; }) };
})();
FILMS.push({
  id: 'sets', name: 'Sets and Venn diagrams', dur: 34, root: 98, freq: [16, 16, 58], ask: 'Of 30 students, 18 study art, 15 study biology and 4 study neither. Find how many study both.',
  beats: [[0, 'Eighteen coral beads for art and fifteen teal beads for biology. That makes 33.'],
    [6, 'But only 30 students exist, and 4 of them study neither. So just 26 students belong inside the circles.'],
    [12.5, '33 beads for 26 students means seven students have been counted twice. Slide the circles together and those seven pairs meet.'],
    [20, 'Seven go in the overlap. Always fill the middle first, then subtract: 18 \u2212 7 = 11 for art only and 15 \u2212 7 = 8 for biology only.'],
    [27, 'Check: 11 + 7 + 8 + 4 = 30. In set notation, n(A \u2229 B) = 7.']],
  par: { label: 'Study neither', min: 0, max: 12, step: 1, fmt: v => `${v}`, at: () => 4 },
  build(g) {
    this.b = beads(g, 46); this.C = cols(PAL.coral, PAL.teal, PAL.cream); this.R = [PAL.coral, PAL.teal].map(c => { const m = new THREE.Mesh(new THREE.TorusGeometry(VEN.r, .06, 16, 100), skin(c)); m.castShadow = true; g.add(m); return m; });
    this.f = rods(g, 4); this.L = labs(g, 44, 44, 44, 40, 38, 38);
  },
  at(t, no) {
    const both = no + 3, q = ss(13, 17, t), D = lerp(3.05, VEN.d, q), A = 18 - both, B = 15 - both; this.R[0].position.set(-D, 0, 0); this.R[1].position.set(D, 0, 0); let n = 0;
    const w = i => .03 * Math.sin(t * 2 + i), go = (i, s, e, z, c) => { const k = ss(13.2 + i * .06, 16.6 + i * .06, t), h = ss(.3 + i * .08, 1.1 + i * .08, t), ov = Math.abs(z) > 0 ? ss(16.5, 17.5, t) : 0; this.b.set(n, lerp(s[0], e[0], k) + w(i), lerp(s[1], e[1], k) + w(i + 9), Math.sin(PI * k) * .8 + z * k, .235 * h * (1 + .12 * ov)); this.b.tint(n++, this.C[c]); };
    for (let i = 0; i < 18; i++) go(i, [VEN.disc[i][0] - 3.05, VEN.disc[i][1]], i < both ? VEN.ab[i] : VEN.a[i - both], i < both ? .17 : 0, 0);
    for (let i = 0; i < 15; i++) go(i, [VEN.disc[i][0] + 3.05, VEN.disc[i][1]], i < both ? VEN.ab[i] : VEN.b[i - both], i < both ? -.17 : 0, 1);
    const f = ss(6.4, 7.6, t); for (let i = 0; i < no; i++) { this.b.set(n, -5.5 + (i % 6) * .6 + w(i), -3.85 - Math.floor(i / 6) * .55, 0, .22 * ss(7 + i * .2, 7.8 + i * .2, t)); this.b.tint(n++, this.C[2]); }
    this.b.done(n); const x = 6.1, y0 = -4.9, y1 = 3.6; [[[-x, y0], [x, y0]], [[x, y0], [x, y1]], [[x, y1], [-x, y1]], [[-x, y1], [-x, y0]]].forEach(([a, b], i) => this.f.rod(i, [...a, -.2], [...b, -.2], .03 * f)); this.f.done(f > .01 ? 4 : 0);
    const e = ss(20, 21, t), tx = VEN.r + .42; this.L[0].say(`${A}`, -2.75, -2.75, .5, e); this.L[1].say(`${both}`, 0, -2.75, .5, ss(17.5, 18.5, t)); this.L[2].say(`${B}`, 2.75, -2.7, .5, e); this.L[3].say(`neither: ${no}`, 4.8, -2.45, .3, 0);
    this.L[4].say('art, 18', -D - .6, tx, 0, 1); this.L[5].say('biology, 15', D + .6, tx, 0, 1);
    return t < 6 ? '18 + 15 = 33 beads' : t < 12.5 ? `30 \u2212 ${no} = ${30 - no} students` : t < 20 ? `33 \u2212 ${30 - no} = ${both} counted twice` : t < 27 ? `Art only ${A}, both ${both}, biology only ${B}` : `${A} + ${both} + ${B} + ${no} = 30`;
  },
  cam: t => ({ th: K(t, [[0, -22], [7, 0], [14, 20], [20, 6], [34, -14]]), ph: K(t, [[0, 18], [14, 12], [34, 10]]), fov: 28, w: K(t, [[0, 12], [6, 13]]), h: K(t, [[0, 7], [6, 9.6]]), at: [0, K(t, [[0, 0], [6, -.6]]), 0] }),
  hits: () => [...run(.5, 18, .1, [0, 4, 7, 12], .22), ...run(7, 4, .3, [-5, 0]), ...run(15.6, 7, .22, [12, 14, 16, 19, 21, 24, 28], .4), [20, 7, .5], [27, 0, .5], [27.1, 12, .5]]
});

/* 9. Cosine rule: Pythagoras with a correction. 8, 5, 60 degrees gives exactly 7 */
FILMS.push({
  id: 'trigonometry', name: 'Trigonometry', dur: 38, root: 110, freq: [15, 18, 107], ask: 'In triangle ABC, AB = 8 cm, BC = 5 cm and angle ABC = 60\u00b0. Calculate AC.',
  beats: [[0, 'Two sides and the angle between them. There is no right angle, so use the cosine rule.'],
    [6, 'Start as if it were Pythagoras. A square on each known side: 64 beads and 25 beads, 89 in all.'],
    [13, 'The angle is less than 90\u00b0, so 89 is too many. Take away 2 \u00d7 8 \u00d7 5 \u00d7 cos 60\u00b0, which is 40 beads.'],
    [20, 'The 49 that are left fill the square on AC exactly.'],
    [26, 'So AC\u00b2 = 49 and AC = 7 cm. Remember the square root at the end.'],
    [31, 'Open the angle to 90\u00b0 and nothing is taken away. That is Pythagoras. Past 90\u00b0 the cosine is negative, so beads are added.']],
  par: { label: 'Angle ABC', min: 25, max: 140, step: 1, fmt: v => Math.round(v) + '\u00b0', at: t => K(t, [[31, 60], [33.5, 90], [35, 90], [37, 120]]) },
  build(g) { this.b = beads(g, 260); this.t = beads(g, 3, 0, { geo: box() }); this.e = rods(g, 3); this.v = beads(g, 3, PAL.cream); this.C = cols(PAL.coral, PAL.teal, 0x7c2338); this.L = labs(g, 36, 36, 36, 34, 34, 34); this.tri = new THREE.Mesh(new THREE.BufferGeometry(), skin(PAL.mustard)); this.tri.geometry.setAttribute('position', new THREE.BufferAttribute(new Float32Array(9), 3)); this.tri.geometry.setAttribute('normal', new THREE.BufferAttribute(new Float32Array([0, 0, 1, 0, 0, 1, 0, 0, 1]), 3)); this.tri.material.side = 2; this.tri.frustumCulled = false; g.add(this.tri); },
  at(t, ang) {
    const u = .4, a = ang * DEG, B = [0, 0], A = [8, 0], C = [5 * Math.cos(a), 5 * Math.sin(a)], c2 = 89 - 80 * Math.cos(a), c = Math.sqrt(c2), P = this.tri.geometry.attributes.position; [B, A, C].forEach((p, i) => { P.setXYZ(i, p[0] * u, p[1] * u, 0); this.v.set(i, p[0] * u, p[1] * u, .1, .14); }); P.needsUpdate = true; this.v.done(3);
    [[B, A], [B, C], [A, C]].forEach(([p, q], i) => this.e.rod(i, [p[0] * u, p[1] * u, .05], [q[0] * u, q[1] * u, .05], .06)); this.e.done(3);
    // Each square: corner, direction along the side, direction outwards
    const s1 = [[0, 0], [1, 0], [0, -1]], s2 = [[0, 0], [Math.cos(a), Math.sin(a)], [-Math.sin(a), Math.cos(a)]], d = [(C[0] - 8) / c, C[1] / c], s3 = [[8, 0], d, [d[1], -d[0]]], at = (s, i, j) => [(s[0][0] + s[1][0] * i + s[2][0] * j) * u, (s[0][1] + s[1][1] * i + s[2][1] * j) * u];
    [[s1, 8], [s2, 5], [s3, c]].forEach(([s, n], i) => { const k = ss(5.6 + i * .5, 6.8 + i * .5, t), p = at(s, n / 2, n / 2 * k); put(this.t, i, p[0], p[1], -.24, Math.atan2(s[1][1], s[1][0]), n * u, n * u * k || .001, .08); this.t.tint(i, this.C[2]); }); this.t.done(3);
    const cut = Math.round(80 * Math.cos(a)), h1 = Math.max(0, Math.min(64, Math.ceil(cut / 2))), h2 = Math.max(0, Math.min(25, cut - h1)), x1 = Math.max(0, cut - h1 - h2), left = []; let n = 0;
    for (let i = 0; i < 89; i++) {
      const one = i < 64, k = one ? i : i - 64, w = one ? 8 : 5, p = at(one ? s1 : s2, k % w + .5, Math.floor(k / w) + .5), born = ss(6.8 + i * .045, 7.4 + i * .045, t), m = w * w, lose = k >= m - (one ? h1 + x1 : h2);
      if (!lose) { left.push([p, born, one ? 0 : 1]); continue; }
      const g = ss(13.8 + (k % 11) * .22, 16 + (k % 11) * .22, t); this.b.set(n, p[0] + (rnd(i) - .5) * 3 * g, p[1] - g * g * 1.5, g * (2 + 2 * rnd(i * 3)), .185 * born * (1 - g)); this.b.tint(n++, this.C[one ? 0 : 1]);
    }
    const G = Math.ceil(c - 1e-6), cells = []; for (let j = 0; j < G; j++) for (let i = 0; i < G; i++) cells.push([i, j, Math.min(1, c - i) * Math.min(1, c - j)]);
    cells.sort((p, q) => q[2] - p[2]); cells.forEach(([i, j, cov], k) => {
      const src = left[k], f = k / cells.length, q = ss(20.2 + f * 2.6, 22 + f * 2.6, t), wi = Math.min(1, c - i), wj = Math.min(1, c - j), e = at(s3, i + wi / 2, j + wj / 2), s = src ? src[0] : e, r = .185 * Math.min(wi, wj); if (r < .012 && !src) return;
      this.b.set(n, lerp(s[0], e[0], q), lerp(s[1], e[1], q), Math.sin(PI * q) * 1.6, src ? lerp(.185 * src[1], r, q) : r * q); this.b.tint(n++, this.C[src ? src[2] : 0]);
    });
    for (let k = cells.length; k < left.length; k++) { const q = ss(20.2, 22, t); this.b.set(n, left[k][0][0], left[k][0][1], 0, .185 * left[k][1] * (1 - q)); this.b.tint(n++, this.C[left[k][2]]); }
    this.b.done(n);
    const o = 1 - ss(5.5, 6.4, t), s = ss(26, 27, t), mid = (p, q, dx, dy) => [(p[0] + q[0]) / 2 * u + dx, (p[1] + q[1]) / 2 * u + dy, .4];
    this.L[0].say('8 cm', ...mid(A, B, 0, -.4), o); this.L[1].say('5 cm', ...mid(B, C, -.6, .15), o); this.L[2].say(t < 20 ? '?' : `${num(c, 2)} cm`, ...mid(A, C, t < 20 ? .4 : -.55, t < 20 ? .2 : -.35), Math.max(o, s)); this.L[3].say('A', 8 * u + .3, -.15, .3, o); this.L[4].say('B', -.3, -.25, .3, o); this.L[5].say('C', C[0] * u, C[1] * u + .35, .3, o);
    const k = 80 * Math.cos(a), kk = `89 ${k < -.05 ? '+' : '\u2212'} ${num(Math.abs(k))} = ${num(c2)}`; return t < 6 ? 'AC\u00b2 = AB\u00b2 + BC\u00b2 \u2212 2 \u00d7 AB \u00d7 BC \u00d7 cos B' : t < 13 ? '64 + 25 = 89' : t < 26 ? kk : `AC = \u221a${num(c2)} = ${num(c, 2)} cm`;
  },
  cam: t => ({ th: K(t, [[0, -24], [7, 0], [14, 22], [21, 8], [38, -12]]), ph: K(t, [[0, 18], [14, 14], [38, 8]]), fov: 28, w: K(t, [[0, 5.2], [7, 8.6], [38, 8.8]]), h: K(t, [[0, 4], [7, 9], [31, 9], [35, 10.8]]), at: [K(t, [[0, 1.6], [7, 1.7], [31, 1.7], [36, 1.6]]), K(t, [[0, .8], [7, .5], [31, .5], [36, 1.1]]), 0] }),
  hits: () => [...run(7, 30, .13, [0, 3, 7, 10, 12], .2), ...run(14, 14, .22, [12, 8, 5, 3, 0], .25), ...run(21, 24, .13, [0, 4, 7, 12, 16], .22), [26, 0, .6], [26.1, 7, .5], [26.2, 12, .5], [33.5, 5, .4]]
});

/* 10. Perpendicular bisector */
FILMS.push({
  id: 'straight-lines', name: 'Straight-line graphs', dur: 36, root: 98, freq: [15, 20, 83], ask: 'P is the point (\u22123, 1) and Q is the point (5, 5). Find the equation of the perpendicular bisector of PQ.',
  beats: [[0, 'The perpendicular bisector cuts PQ in half at a right angle. So you need its middle point and its gradient.'],
    [6, 'Middle point: average the coordinates. (\u22123 + 5) \u00f7 2 = 1 and (1 + 5) \u00f7 2 = 3, so M is (1, 3).'],
    [12, 'Gradient of PQ: up 4 for 8 across, which is one half.'],
    [17.5, 'Turn the line through 90\u00b0 about M. Across and up swap places, and one changes sign. The gradient becomes \u22122.'],
    [24, 'Put M into y = \u22122x + c. 3 = \u22122 + c, so c = 5, and the line is y = \u22122x + 5.'],
    [29, 'Every point on this line is the same distance from P as it is from Q. Slide the bead and watch the two threads.']],
  par: { label: 'Bead at x', min: -.5, max: 3.2, step: .05, fmt: v => num(v, 2), at: t => K(t, [[29, 1], [31, 0], [34, 2.6], [36, 1]]) },
  build(g) { const u = this.u = .72; lines(g, -4, 7, -2, 8, u).position.z = -.15; this.ax = rods(g, 2); this.l = rods(g, 2, PAL.coral); this.n = rods(g, 1, PAL.mustard); this.s = rods(g, 2, PAL.cream); this.w = rods(g, 2, PAL.cream); this.b = beads(g, 4); this.C = cols(PAL.coral, PAL.cream, PAL.teal); this.L = labs(g, 34, 34, 34, 34, 34, 36); },
  at(t, bx) {
    const u = this.u, p = (x, y, z = 0) => [x * u, y * u, z], P = p(-3, 1, .1), Qq = p(5, 5, .1), m = ss(6.5, 8, t), st = window_(12, 17.8, t), q = ss(18, 21.5, t), a = Math.atan2(4, 8) + q * PI / 2, L = lerp(Math.hypot(4, 2), 5.6, ss(21, 23, t));
    this.ax.rod(0, p(-4, 0, -.15), p(7, 0, -.15), .025); this.ax.rod(1, p(0, -2, -.15), p(0, 8, -.15), .025); this.ax.done(2); this.l.rod(0, P, Qq, .06); this.l.done(1);
    const c = Math.cos(a), s = Math.sin(a); this.n.rod(0, p(1 - c * L, 3 - s * L, .2), p(1 + c * L, 3 + s * L, .2), .065 * ss(17.6, 18.2, t)); this.n.done(t > 17.6 ? 1 : 0);
    // Gradient step on PQ, then the same step turned with the line
    const sq = window_(21.6, 29, t); if (st > .01) { this.s.rod(0, p(-3, 1, .1), p(lerp(-3, 5, ss(12.3, 13.8, t)), 1, .1), .035 * st); this.s.rod(1, p(5, 1, .1), p(5, lerp(1, 5, ss(13.8, 14.8, t)), .1), .035 * st); } else { this.s.rod(0, p(1, 3, .1), p(1, 5, .1), .035 * sq); this.s.rod(1, p(1, 5, .1), p(0, 5, .1), .035 * sq); } this.s.done(st > .01 || sq > .01 ? 2 : 0);
    const e = ss(29, 30, t), by = 5 - 2 * bx, bp = p(bx, by, .3); this.b.set(0, ...P, .2); this.b.set(1, ...Qq, .2); this.b.set(2, ...p(1, 3, .2), .19 * m); this.b.set(3, ...bp, .24 * e); [0, 0, 1, 2].forEach((c, i) => this.b.tint(i, this.C[c])); this.b.done(4); this.w.rod(0, bp, P, .03 * e); this.w.rod(1, bp, Qq, .03 * e); this.w.done(e > .01 ? 2 : 0);
    this.L[0].say('P (\u22123, 1)', -3.1 * u, 1.75 * u, .3, 1); this.L[1].say('Q (5, 5)', 5.2 * u, 5.7 * u, .3, 1); this.L[2].say('M (1, 3)', 2.3 * u, 2.6 * u, .4, m * (1 - st) * (1 - e)); this.L[3].say('8', 1 * u, .45 * u, .3, st * ss(13.2, 14, t)); this.L[4].say('4', 5.5 * u, 3 * u, .3, st * ss(14.4, 15, t)); this.L[5].say('y = \u22122x + 5', 2.7 * u, 7.2 * u, .3, ss(25.5, 26.5, t));
    const d = Math.hypot(bx + 3, by - 1); return t < 6 ? 'Middle point, then gradient' : t < 12 ? 'M = (1, 3)' : t < 17.5 ? 'Gradient of PQ = 4 \u00f7 8 = \u00bd' : t < 24 ? '\u00bd \u00d7 (\u22122) = \u22121, so they are perpendicular' : t < 29 ? 'y = \u22122x + 5' : `Distance to P ${d.toFixed(2)}, to Q ${Math.hypot(bx - 5, by - 5).toFixed(2)}`;
  },
  cam: t => ({ th: K(t, [[0, -26], [7, -4], [18, 16], [24, 4], [36, -16]]), ph: K(t, [[0, 18], [18, 12], [36, 10]]), fov: 28, w: 8.9, h: 7.9, at: [1.1, 2.15, 0] }),
  hits: () => [[6.6, 7, .5], [8, 12, .4], [13.8, 0, .4], [14.8, 7, .4], ...run(18, 12, .28, [0, 2, 4, 7, 9, 12], .28), [24.5, 5, .5], [25.6, 12, .5], ...run(29.2, 16, .4, [0, 7, 12, 16], .2)]
});
