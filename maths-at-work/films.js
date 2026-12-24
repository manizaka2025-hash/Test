// Five films. Each: dur, beats (captions), par (the one thing a viewer can take over),
// build(group), at(t, value) -> readout, cam(t, value).
const DEG = Math.PI / 180, minus = s => String(s).replace('-', '\u2212');
const FILMS = [];

/* 1. Sine and cosine: the DNA helix and its shadows. True B-DNA proportions. */
FILMS.push({
  id: 'helix', name: 'Sine and cosine', dur: 38, root: 110,
  beats: [[0, 'A strand of DNA does two things at once. It goes around, and it moves along.'],
    [7.5, 'Keep one strand and look straight down the axis. The travel disappears and only the turning is left: a circle.'],
    [15, 'Step round to the side. The same strand now rises and falls. This is a sine wave.'],
    [22, 'Now from above. The same wave again, a quarter turn ahead. This is cosine.'],
    [29, 'Sine and cosine are two shadows of one turning strand. Change the twist and both shadows follow.']],
  par: { label: 'Twist per step', min: 5, max: 60, step: .1, fmt: v => v.toFixed(1) + '\u00b0', at: t => K(t, [[31, 34.3], [33, 20], [35.5, 34.3]]) },
  build(g) {
    this.N = 42; this.S = 7;
    this.s1 = new Beads(this.N * this.S + 1, PAL.coral); this.s2 = new Beads(this.N * this.S + 1, PAL.cream);
    this.r1 = new Beads(43, PAL.mustard, { geo: cyl() }); this.r2 = new Beads(43, PAL.teal, { geo: cyl() });
    this.tr = new Beads(900, 0, { tint: true, seg: 2 }); this.dot = new Beads(4, PAL.cream); this.ray = new Beads(3, PAL.cream, { geo: cyl() });
    this.tr.mesh.castShadow = this.ray.mesh.castShadow = false;
    for (const b of [this.s1, this.s2, this.r1, this.r2, this.tr, this.dot, this.ray]) g.add(b.mesh);
    const wall = (w, h, f) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: 0xffb7a0, transparent: true, opacity: .1, side: 2, depthWrite: false, fog: false })); f(m); g.add(m); return m; };
    this.walls = [wall(3, 3, m => { m.position.set(-8.6, 0, 0); m.rotation.y = Math.PI / 2; }), wall(15.4, 3, m => m.position.set(-.4, 0, -2.6)), wall(15.4, 3, m => { m.position.set(-.4, -2.4, 0); m.rotation.x = -Math.PI / 2; })];
    this.L = ['circle', 'sine', 'cosine'].map(() => label(40)); this.L.forEach(l => g.add(l));
    this.C = [PAL.cream, PAL.teal, PAL.mustard].map(col);
  },
  at(t, a) {
    const { N, S } = this, tot = N * S, X = u => (u - N / 2) * .34, two = Math.max(1 - ss(6.5, 9, t), ss(34.5, 36.5, t));
    for (let j = 0; j <= tot; j++) {
      const u = j / S, q = u * a * DEG, b = .15 + .035 * Math.sin(j * 2.1), w = .018 * Math.sin(t * 2 + j * 1.7);
      this.s1.set(j, X(u), (1 + w) * Math.sin(q), -(1 + w) * Math.cos(q), b);
      this.s2.set(j, X(u), -(1 + w) * Math.sin(q), (1 + w) * Math.cos(q), b * two);
    }
    this.s1.done(tot + 1); this.s2.done(two > .01 ? tot + 1 : 0);
    for (let i = 0; i <= N; i++) { const q = i * a * DEG, y = Math.sin(q), z = -Math.cos(q), x = X(i); this.r1.rod(i, [x, y, z], [x, 0, 0], .075 * two); this.r2.rod(i, [x, 0, 0], [x, -y, -z], .075 * two); }
    this.r1.done(two > .01 ? N + 1 : 0); this.r2.done(two > .01 ? N + 1 : 0);
    // Traces on the three walls: true projections of the strand
    const p = t < 15 ? ss(8.5, 14.5, t) : t < 22 ? ss(16, 21.5, t) : t < 29 ? ss(23, 28.5, t) : 1 - .999 * (.5 + .5 * Math.cos((t - 29) * .55));
    const show = [ss(8.5, 14.5, t), ss(16, 21.5, t), ss(23, 28.5, t)]; let n = 0;
    for (let k = 0; k < 3; k++) for (let j = 0; j <= tot * show[k] && show[k] > 0; j++) {
      const u = j / S, q = u * a * DEG, y = Math.sin(q), z = -Math.cos(q); // minus: right-handed, as real DNA is
      if (k === 0) this.tr.set(n, -8.55, y, z, .05); else if (k === 1) this.tr.set(n, X(u), y, -2.55, .055); else this.tr.set(n, X(u), -2.35, z, .055);
      this.tr.tint(n++, this.C[k]);
    }
    this.tr.done(n);
    const u = p * N, q = u * a * DEG, y = Math.sin(q), z = -Math.cos(q), x = X(u), on = ss(8, 9, t), pt = [x, y, z];
    this.dot.set(0, x, y, z, .27 * on); this.dot.set(1, -8.55, y, z, .12 * on * ss(8.5, 9, t)); this.dot.set(2, x, y, -2.55, .12 * ss(16, 16.5, t)); this.dot.set(3, x, -2.35, z, .12 * ss(23, 23.5, t)); this.dot.done(4);
    const R = .018 * ss(29, 30.5, t); this.ray.rod(0, pt, [-8.55, y, z], R); this.ray.rod(1, pt, [x, y, -2.55], R); this.ray.rod(2, pt, [x, -2.35, z], R); this.ray.done(R > .001 ? 3 : 0);
    [ss(8, 9, t), ss(15, 16.5, t), ss(22, 23.5, t)].forEach((o, i) => { this.walls[i].material.opacity = .11 * o; this.walls[i].visible = o > 0; });
    this.L[0].say('circle', -8.55, 1.9, 0, ss(10, 11, t) * (1 - ss(14.5, 15.5, t)) + ss(29.5, 31, t));
    this.L[1].say('sine', 5.6, 1.95, -2.55, ss(17, 18, t) * (1 - ss(21.5, 22.5, t)) + ss(29.5, 31, t));
    this.L[2].say('cosine', 5.4, -2.35, 2, ss(24, 25, t));
    if (t < 8) return 'About 10.5 steps make one full turn';
    return `Angle ${Math.round(q / DEG) % 360}\u00b0, sine ${minus(y.toFixed(2))}, cosine ${minus(Math.cos(q).toFixed(2))}`;
  },
  cam: t => ({
    th: K(t, [[0, 62], [7.5, 38], [10.5, 90], [14.8, 90], [18, 0], [22, 0], [25, 0], [28.5, 0], [31.5, 32], [38, 40]]),
    ph: K(t, [[0, 6], [7.5, 18], [10.5, 0], [14.8, 0], [18, 0], [22, 0], [25, 89.4], [28.5, 89.4], [31.5, 24], [38, 20]]),
    fov: K(t, [[0, 40], [7.5, 34], [10.5, 2.5], [28.5, 2.5], [31.5, 26]]),
    w: K(t, [[0, 5], [7.5, 12.5], [10.5, 5], [14.8, 5], [18, 16.6], [28.5, 16.6], [31.5, 18.6]]), h: K(t, [[0, 4], [7.5, 5], [10.5, 5], [14.8, 5], [18, 7.6], [31.5, 9.4]]),
    at: [K(t, [[0, 4], [7.5, 0], [31, -.4]]), K(t, [[28.5, 0], [31.5, -.5]]), 0]
  }),
  hits() { const o = []; for (let i = 0; i < 24; i++) { o.push([.4 + i * .3, [0, 7, 12, 16, 19][i % 5], .35]); } for (const s of [9, 16.5, 23.5]) for (let i = 0; i < 12; i++) o.push([s + i * .42, 12 + 7 * Math.sin(i * 1.1), .3]); return o; }
});

/* 2. Pythagoras: beads leave the two small squares and exactly fill the large one. */
const TRIPLES = [[3, 4, 5], [5, 12, 13], [8, 15, 17], [20, 21, 29]];
FILMS.push({
  id: 'pythagoras', name: 'Pythagoras', dur: 38, root: 123.47,
  beats: [[0, 'Take a triangle with a right angle, with sides three, four and five.'],
    [4.5, 'Build a square of beads on each short side. Nine on one, sixteen on the other.'],
    [11, 'Now move every bead to the square on the longest side. Twenty-five places, twenty-five beads.'],
    [20, 'Try a thinner triangle: five, twelve, thirteen. It fills again, with no gap and nothing left over.'],
    [28, 'This works for every right-angled triangle, whole-number sides or not. The two small squares together equal the large one.']],
  par: { label: 'Triangle', min: 0, max: 3, step: 1, fmt: v => TRIPLES[v].join(', '), at: t => t < 20 ? 0 : t < 28 ? 1 : 3 },
  build(g) {
    this.b = new Beads(841, 0, { tint: true }); g.add(this.b.mesh);
    this.tri = TRIPLES.map(([a, b, c]) => {
      const u = 4 / c, s = new THREE.Shape([new THREE.Vector2(.06, .06), new THREE.Vector2(b * u - .2, .06), new THREE.Vector2(.06, a * u - .2)]);
      const m = new THREE.Mesh(new THREE.ExtrudeGeometry(s, { depth: .3, bevelSize: .06, bevelThickness: .06, bevelSegments: 5 }), skin(PAL.mustard)); m.position.z = -.15; m.castShadow = m.receiveShadow = true; g.add(m); return m;
    });
    const tray = () => { const m = new THREE.Mesh(new THREE.BoxGeometry(1, 1, .08), skin(0xa04052, { rough: .85 })); m.receiveShadow = true; g.add(m); return m; };
    this.tray = [tray(), tray(), tray()]; this.L = [0, 1, 2].map(() => label(46)); this.L.forEach(l => g.add(l));
    this.C = [col(PAL.coral), col(PAL.teal)];
  },
  at(t, idx) {
    const [a, b, c] = TRIPLES[idx], u = 4 / c, r = u * .47, n = c * c;
    const env = Math.min(1 - ss(19.3, 19.95, t) + ss(20, 20.8, t), 1 - ss(27.3, 27.95, t) + ss(28, 28.8, t));
    const p = t < 20 ? clamp((t - 11.5) / 6.5) : t < 28 ? clamp((t - 21.8) / 4.2) : clamp((t - 30) / 4.5);
    const ex = [b / c, -a / c], ey = [a / c, b / c]; // axes of the tilted square
    this.tri.forEach((m, i) => { m.visible = i === idx; const s = env * ss(0, 1, t + .6) || .001; m.scale.setScalar(s); });
    let home = 0;
    for (let i = 0; i < n; i++) {
      const A = i < a * a, j = A ? i : i - a * a, w = A ? a : b, gx = j % w, gy = Math.floor(j / w);
      const x0 = A ? -(gx + .5) * u : (gx + .5) * u, y0 = A ? (gy + .5) * u : -(gy + .5) * u;
      const cx = (i % c + .5) * u, cy = (Math.floor(i / c) + .5) * u, x1 = cx * ex[0] + cy * ey[0], y1 = a * u + cx * ex[1] + cy * ey[1];
      const f = i / n, q0 = clamp(p * 3 - f * 2), q = q0 * q0 * (3 - 2 * q0), arc = Math.sin(Math.PI * q);
      if (q0 >= 1) home++;
      const wob = arc * .5, born = t < 11 ? ss(4.7 + f * 4.5, 5.2 + f * 4.5, t) : 1;
      this.b.set(i, lerp(x0, x1, q) + wob * Math.sin(t * 3 + i), lerp(y0, y1, q) + wob * Math.cos(t * 2.6 + i * 2), r + arc * (1.4 + 1.6 * rnd(i)), r * born * env * (1 + .1 * arc));
      this.b.tint(i, this.C[A ? 0 : 1]);
    }
    this.b.done(n);
    const k = env * ss(3, 4.5, t), T = (m, s, x, y, rot) => { m.visible = s * k > .01; m.scale.set(s * k || .001, s * k || .001, 1); m.position.set(x, y, -.05); m.rotation.z = rot; };
    T(this.tray[0], a * u, -a * u / 2, a * u / 2, 0); T(this.tray[1], b * u, b * u / 2, -b * u / 2, 0);
    const mx = (b + a) / 2 * u, my = (a + b) / 2 * u; T(this.tray[2], 4, mx, my, Math.atan2(ex[1], ex[0]));
    const o = env * ss(9.5, 10.5, t); this.L[0].say(`${a * a}`, -a * u - .6, a * u / 2, .3, o); this.L[1].say(`${b * b}`, b * u / 2, -b * u - .5, .3, o);
    this.L[2].say(`${n}`, mx + ey[0] * 2.5, my + ey[1] * 2.5, .3, env * ss(.96, 1, p));
    return p <= 0 ? `Sides ${a}, ${b}, ${c}` : p < 1 ? `${home} of ${n} beads in place` : `${a * a} + ${b * b} = ${n}`;
  },
  cam: t => ({ th: K(t, [[0, -38], [11, -14], [18, 26], [28, -12], [38, 20]]), ph: K(t, [[0, 22], [11, 14], [19, 10], [38, 16]]), fov: 28,
    w: K(t, [[0, 6], [4.5, 8], [11, 10]]), h: K(t, [[0, 6], [4.5, 10.2], [11, 11.4]]), at: [K(t, [[0, 1.4], [5, 1.4], [11, 1.5]]), K(t, [[0, 1], [5, .6], [11, 1.1]]), .2] }),
  hits() { const o = []; for (let i = 0; i < 25; i++) { o.push([5 + i * .18, i < 9 ? 12 : 7, .3]); o.push([13.6 + i * .18, [0, 4, 7, 12, 16][i % 5] + 12, .4]); } for (let i = 0; i < 30; i++) { o.push([23.2 + i * .09, 12 + [0, 7, 12][i % 3], .18]); o.push([31.6 + i * .096, 12 + [0, 4, 7, 12][i % 4], .16]); } return o; }
});

/* 3. Golden angle: one seed at a time, one fixed turn. */
const GOLD = 180 * (3 - Math.sqrt(5));
FILMS.push({
  id: 'golden-angle', name: 'The golden angle', dur: 40, root: 98,
  beats: [[0, 'A flower head adds seeds one at a time at the centre. Each new seed appears a fixed turn from the last.'],
    [8, 'With a quarter turn, the seeds pile up in four arms and most of the space is wasted.'],
    [13, 'Any simple fraction of a turn does the same. A third gives three arms. Three eighths gives eight.'],
    [21, 'Edge towards 137.5 degrees. The arms bend, break up, and the gaps close.'],
    [28.5, 'This is the golden angle, the turn that simple fractions fit worst. Look for the spirals: 34 one way.'],
    [34, 'And 55 the other. Both are Fibonacci numbers, and real sunflowers often show the same pair.']],
  par: { label: 'Turn per seed', min: 80, max: 180, step: .1, fmt: v => v.toFixed(1) + '\u00b0', at(t) { return t < 14 ? 90 : t < 18 ? 120 : t < 21.5 ? 135 : lerp(135, GOLD, ss(21.5, 28, t)); } },
  build(g) {
    this.N = 500; this.b = new Beads(501, 0, { tint: true }); g.add(this.b.mesh);
    const c = new THREE.Mesh(new THREE.SphereGeometry(8.4, 64, 24, 0, 6.2832, 0, .62), skin(0x6b2034, { rough: .9 })); c.position.y = -8.62; c.receiveShadow = true; g.add(c); this.cup = c;
    this.C = [PAL.mustard, PAL.cream, PAL.coral, PAL.teal].map(col); this.tmp = new THREE.Color();
  },
  at(t, al, own) {
    const N = this.N, G = (N + 1) * (.012 * ss(0, 1.5, t) + .988 * Math.pow(clamp((t - 1) / 10.5), 2.2));
    let A = al, B = al, mix = 0;
    if (!own && t < 21.5) { if (t < 16.4) { A = 90; B = 120; mix = ss(13.2, 15.4, t); } else { A = 120; B = 135; mix = ss(17.2, 19.4, t); } }
    const s34 = ss(29.5, 31, t) * (1 - ss(33.5, 34.8, t)), s55 = ss(34.5, 36, t);
    this.cup.scale.setScalar(1); let n = 0;
    for (let i = 1; i <= N; i++) {
      const age = G - i; if (age <= 0) break;
      const r = .205 * Math.sqrt(age), q1 = A * (i - N) * DEG, q2 = B * (i - N) * DEG;
      let d = (q2 - q1) % (2 * Math.PI); if (d > Math.PI) d -= 2 * Math.PI; if (d < -Math.PI) d += 2 * Math.PI;
      const q = q1 + d * mix, x = r * Math.cos(q), z = r * Math.sin(q), y = Math.sqrt(8.4 * 8.4 - r * r) - 8.62 + .22, s = .175 * clamp(age / 2.5) * (1 + .05 * Math.sin(t * 2 + i));
      this.b.set(n, x, y + .1 * Math.sin(Math.PI * mix), z, s, s * 1.35, s);
      const c = this.tmp.copy(this.C[0]).lerp(this.C[1], .55 * clamp(1 - age / 160));
      if (s34) c.lerp(((i % 34) * 13 % 34) % 2 ? this.C[2] : this.C[1], s34);   // neighbours in spiral order
      if (s55) c.lerp(((i % 55) * 34 % 55) % 2 ? this.C[3] : this.C[1], s55);
      this.b.tint(n++, c);
    }
    this.b.done(n);
    return `${al.toFixed(1)}\u00b0 between seeds, ${n} seeds`;
  },
  cam: t => ({ th: K(t, [[0, -30], [12, 10], [28, 30], [40, 80]]), ph: K(t, [[0, 28], [8, 58], [21, 66], [27, 40], [31, 72], [40, 78]]), fov: K(t, [[0, 40], [10, 30]]),
    w: K(t, [[0, 2.2], [11, 11], [23, 10], [27, 8.5], [31, 10.5]]), h: K(t, [[0, 2.2], [9, 10.8], [23, 10.6], [27, 7.6], [31, 10.6]]), at: [0, K(t, [[0, .05], [9, -1], [31, -.7]]), 0] }),
  hits() { const o = []; for (let i = 1; i < 60; i++) o.push([1 + 10.5 * Math.pow(i / 60, .55), [0, 3, 7, 10, 12][i % 5] + 12, .3]); for (let i = 0; i < 40; i++) o.push([29.5 + i * .22, [12, 19, 24, 15, 22][i % 5], .2]); return o; }
});

/* 4. Integration: slice a ball into discs and let the slices get thin. */
FILMS.push({
  id: 'integration', name: 'Integration', dur: 38, root: 87.31,
  beats: [[0, 'How much space does a ball fill? It has no straight edge to measure.'],
    [6, 'So cut it into slices, and treat each slice as a flat disc.'],
    [10.5, 'A disc is easy. Its volume is the area of its face, times its thickness.'],
    [16, 'Close them up and add the discs together. The steps poke out of the ball in places and fall short in others.'],
    [22.5, 'Use thinner slices. The steps shrink, and the total closes in on the true volume.'],
    [31, 'The value it settles on is the integral. For a ball it is four thirds of pi times the radius cubed.']],
  par: { label: 'Slices', min: 2, max: 60, step: 1, fmt: v => `${v}`, at: t => Math.round(6 * Math.pow(10, ss(22.5, 30, t))) },
  build(g) {
    const pts = [[0, -.5], [.95, -.5], [.985, -.47], [1, -.4], [1, .4], [.985, .47], [.95, .5], [0, .5]].map(p => new THREE.Vector2(...p));
    const geo = new THREE.LatheGeometry(pts, 80); geo.rotateZ(-Math.PI / 2);
    this.d = new Beads(60, 0, { tint: true, geo }); this.d.mesh.material.side = 2; g.add(this.d.mesh);
    const ball = new THREE.SphereGeometry(1, 96, 64);
    this.solid = new THREE.Mesh(ball, skin(PAL.coral)); this.solid.castShadow = true; this.ghost = new THREE.Mesh(ball, skin(PAL.cream, { alpha: .16 })); g.add(this.solid, this.ghost);
    this.bar = new Beads(2, PAL.cream, { geo: cyl() }); g.add(this.bar.mesh);
    this.L = [label(42), label(36), label(36)]; this.L.forEach(l => g.add(l)); this.C = [PAL.coral, PAL.mustard, PAL.teal].map(col); this.tmp = new THREE.Color();
  },
  at(t, n) {
    const R = 2.5, cut = ss(5.8, 7.2, t), e = ss(7.4, 9.6, t) * (1 - ss(16.5, 18.8, t)), lift = ss(11, 12.6, t) * (1 - ss(15, 16.6, t)), h = 2 * R / n, pick = Math.floor(n * .34);
    this.solid.visible = cut < .5; this.solid.scale.setScalar(R * (1 + .012 * Math.sin(t * 2))); this.ghost.visible = cut >= .5; this.ghost.scale.setScalar(R); this.ghost.material.opacity = .16 * (1 - e);
    let sum = 0, P;
    for (let i = 0; i < n; i++) {
      const x = -R + (i + .5) * h, r = Math.sqrt(R * R - x * x); sum += r * r * h;
      const X = x * (1 + 1.05 * e), up = i === pick ? lift : 0, breathe = .05 * e * Math.sin(t * 1.6 + i);
      this.d.set(i, X, breathe + up * 2.2, up * 2.6, h * .96, r, r);
      const f = n > 1 ? i / (n - 1) : 0; this.d.tint(i, this.tmp.copy(this.C[0]).lerp(this.C[1], clamp(f * 2)).lerp(this.C[2], clamp(f * 2 - 1)));
      if (i === pick) P = [X, breathe + up * 2.2, up * 2.6, r];
    }
    this.d.done(cut >= .5 ? n : 0);
    const s = .035 * lift, side = P[0] + h * .52; this.bar.rod(0, [side, P[1], P[2]], [side, P[1] + P[3], P[2]], s); this.bar.rod(1, [P[0] - h / 2, P[1] + P[3] + .22, P[2]], [P[0] + h / 2, P[1] + P[3] + .22, P[2]], s); this.bar.done(lift > .01 ? 2 : 0);
    const o = ss(12.2, 13, t) * (1 - ss(15, 15.6, t));
    this.L[0].say('\u03c0 \u00d7 radius\u00b2 \u00d7 thickness', 0, -3.6, 0, o); this.L[1].say('radius', side + .15, P[1] + P[3] * .5, P[2] + .6, o); this.L[2].say('thickness', P[0], P[1] + P[3] + .62, P[2], o);
    return cut < .5 ? 'Volume unknown' : lift > 0 ? `One slice of ${n}` : `${n} slices add up to ${(sum / (4 / 3 * R ** 3) * 100).toFixed(2)}% of the true volume`;
  },
  cam: t => ({ th: K(t, [[0, -20], [6, 12], [10, 38], [16, 42], [22, 24], [38, 52]]), ph: K(t, [[0, 10], [10, 18], [22, 14], [38, 22]]), fov: 28,
    w: K(t, [[0, 6], [6, 7.5], [9.5, 13], [16.5, 13], [19.5, 7.2], [38, 6.6]]), h: K(t, [[0, 6.4], [6, 7], [10, 9.6], [12, 11.4], [16, 11.4], [19.5, 7], [38, 6.6]]), at: [0, K(t, [[9, 0], [12, .8], [16, .8], [19, 0]]), 0] }),
  hits() { const o = []; for (let i = 0; i < 6; i++) { o.push([7.4 + i * .3, 24 - i * 3, .5]); o.push([17 + i * .28, 12 + i * 2, .5]); } for (let i = 0; i < 54; i++) o.push([22.8 + 6.8 * Math.pow(i / 54, .8), 12 + i * .45, .2]); o.push([31, 0, .7], [31.1, 7, .6], [31.2, 16, .5]); return o; }
});

/* 5. Fourier series: a chain of turning wheels builds a square wave. */
FILMS.push({
  id: 'fourier', name: 'Fourier series', dur: 40, root: 110, tone: true,
  beats: [[0, 'One wheel turning at a steady speed draws one smooth wave.'],
    [7, 'Mount a smaller wheel on its rim, a third of the size and three times as fast. Then a fifth, five times as fast.'],
    [14.5, 'Each wheel makes its own simple wave. Add their heights together and you get the wave in front.'],
    [23, 'Keep adding wheels. The curves flatten, the sides steepen, and a square wave appears.'],
    [31.5, 'At each corner a small overshoot stays, about 9% of the jump, however many wheels you add. It only gets narrower.']],
  par: { label: 'Wheels', min: 1, max: 15, step: 1, fmt: v => `${Math.round(v)}`, at: t => K(t, [[7.5, 1], [9, 2], [10.8, 2], [12, 3], [23.5, 3], [30, 13]]) },
  phase: t => { const d = clamp(t - 29.5, 0, 3); return 1.5 * (Math.min(t, 29.5) + d - d * d / 6); },
  S: 1.55, X0: -1.6, KAP: Math.PI / 2, W: 8, NW: 640,
  build(g) {
    this.w = new Beads(641, PAL.coral, { seg: 2 }); this.ln = new Beads(15 * 131, 0, { tint: true, seg: 2 });
    this.ring = new Beads(15, 0, { tint: true, geo: new THREE.TorusGeometry(1, .035, 12, 90) }); this.arm = new Beads(17, PAL.cream, { geo: cyl() }); this.hub = new Beads(16, PAL.cream); this.sq = new Beads(2, PAL.cream, { geo: cyl() });
    for (const b of [this.w, this.ln, this.ring, this.arm, this.hub, this.sq]) g.add(b.mesh);
    this.C = Array.from({ length: 15 }, (_, k) => col(PAL.teal).lerp(col(PAL.mustard), clamp(k / 5))); this.L = label(40); g.add(this.L);
  },
  at(t, nf) {
    const { S, X0, KAP, W, NW } = this, ph = this.phase(t), n = Math.ceil(nf - 1e-6), amp = k => 4 / Math.PI / (2 * k + 1) * S * clamp(nf - k), cx = -5.1;
    let x = cx, y = 0; const z = k => .13 * k;
    for (let k = 0; k < n; k++) {
      const a = amp(k), q = (2 * k + 1) * ph, nx = x + a * Math.cos(q), ny = y + a * Math.sin(q);
      this.ring.set(k, x, y, z(k), a, a, Math.max(.35, Math.min(1, a))); this.ring.tint(k, this.C[k]);
      this.arm.rod(k, [x, y, z(k)], [nx, ny, z(k)], .05 * clamp(a * 2.2, .3, 1)); this.hub.set(k, x, y, z(k), .14 * clamp(a * 1.8, .35, 1)); x = nx; y = ny;
    }
    this.hub.set(n, x, y, z(n - 1), .16); this.hub.done(n + 1); this.ring.done(n);
    this.arm.rod(n, [x, y, z(n - 1)], [X0, y, 0], .02); this.arm.done(n + 1);
    const f = X => { let s = 0; for (let k = 0; k < n; k++) s += amp(k) * Math.sin((2 * k + 1) * (ph - KAP * X)); return s; };
    // Beads are spaced along the curve's length, so steep sides stay unbroken
    const F = 900, len = [0], Y = [f(0)]; for (let i = 1; i <= F; i++) { Y.push(f(i / F * W)); len.push(len[i - 1] + Math.hypot(W / F, Y[i] - Y[i - 1])); }
    for (let i = 0, j = 0; i <= NW; i++) { const L = i / NW * len[F]; while (j < F - 1 && len[j + 1] < L) j++; const u = clamp((L - len[j]) / (len[j + 1] - len[j])); this.w.set(i, X0 + (j + u) / F * W, lerp(Y[j], Y[j + 1], u), 0, lerp(.085, .034, ss(32, 34.5, t)) * (1 + .12 * Math.sin(i * 2.3))); }
    this.w.done(NW + 1);
    const sep = ss(14.5, 17.5, t) * (1 - ss(27.5, 30, t)); let m = 0;
    if (sep > .01) for (let k = 0; k < n; k++) for (let i = 0; i <= 130; i++) { const X = i / 130 * W; this.ln.set(m, X0 + X, amp(k) * Math.sin((2 * k + 1) * (ph - KAP * X)), -(k + 1) * 1.15 * sep, .05 * sep * clamp(nf - k)); this.ln.tint(m++, this.C[k]); }
    this.ln.done(m);
    const g = .016 * ss(30.5, 32, t); this.sq.rod(0, [X0, S, 0], [X0 + W, S, 0], g); this.sq.rod(1, [X0, -S, 0], [X0 + W, -S, 0], g); this.sq.done(g > .001 ? 2 : 0);
    this.L.say('overshoot', this.corner(t, n), S * 1.34, .1, ss(33, 34, t));
    const sp = Array.from({ length: Math.min(n, 3) }, (_, k) => `${2 * k + 1}\u00d7`);
    return n === 1 ? '1 wheel' : `${n} wheels, turning at ${n > 3 ? sp.join(', ') + ' up to ' + (2 * n - 1) + '\u00d7' : sp.join(n > 2 ? ', ' : ' and ')}`;
  },
  // First peak just after the falling-to-rising corner nearest the middle of the wave
  corner(t, n) { const ph = this.phase(t), m = 13; return this.X0 + (ph - m * Math.PI + Math.PI / (2 * n)) / this.KAP; },
  cam(t, nf) {
    const z = ss(31.5, 34.5, t), c = this.corner(40, Math.ceil(nf - 1e-6));
    return { th: K(t, [[0, -14], [7, 6], [14.5, 4], [18, 34], [23, 40], [30, 8], [40, 12]]), ph: K(t, [[0, 8], [14.5, 10], [18, 26], [23, 24], [30, 8], [40, 10]]), fov: 20,
      w: K(t, [[0, 15.4], [14.5, 16.4], [18, 17.5], [23, 17.5], [30, 16.4], [31.5, 16.4], [35, 4]]), h: K(t, [[0, 7], [18, 9.6], [30, 7], [31.5, 7], [35, 2.4]]),
      at: [lerp(-.6, c, z), lerp(0, 1.5, z), -1.2 * ss(14.5, 18, t) * (1 - ss(27, 30, t))] };
  },
  hits() { return [[7.6, 12, .5], [11, 19, .5], [15, 0, .5], [23.5, 7, .5], [31.5, 12, .5]]; }
});
