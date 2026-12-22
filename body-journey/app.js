/* The ride: camera, signs, forks, body map, controls, sound. */
{
const $ = id => document.getElementById(id), esc = s => s.replace(/[&<>"]/g, c => `&#${c.charCodeAt(0)};`);
const calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
const S = {u: 0, play: false, dir: 1, speed: 1, yaw: 0, pitch: 0, drag: null, panel: false, hover: null, tilt: .5, spin: .5};
let R, ren, scene, cam, cells, T = 0, last = 0, sound = null, stNow = null, forkKey = '', jump = 0;
const routes = {}, routeOf = id => routes[id] ||= makeRoute(DEST.find(d => d.id === id));

/* ---------- body map ---------- */
const vivid = c => new THREE.Color(c).convertLinearToSRGB();   // the canvas shows raw values, so undo the linear step
const mapS = new THREE.Scene(), mapC = new THREE.PerspectiveCamera(24, 1, 10, 900), glass = (c, a, p = 2.4) => new THREE.ShaderMaterial({transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: {c: {value: vivid(c)}, a: {value: a}, p: {value: p}},
  vertexShader: 'varying vec3 n,v;void main(){vec4 q=modelViewMatrix*vec4(position,1.);n=normalMatrix*normal;v=-q.xyz;gl_Position=projectionMatrix*q;}',
  fragmentShader: 'uniform vec3 c;uniform float a,p;varying vec3 n,v;void main(){float f=pow(1.-abs(dot(normalize(n),normalize(v))),p);gl_FragColor=vec4(c*(f+.05)*a,1.);}'});
let dot, line, ends = [];
function buildMap() {
  const loft = (rows, mat, bump) => { const g = new THREE.CylinderGeometry(1, 1, 1, 72, 110, true), a = g.attributes.position, y0 = rows[0][0], y1 = rows[rows.length - 1][0];
    for (let i = 0; i < a.count; i++) { const y = lerp(y0, y1, .5 - a.getY(i)); let k = 0; while (k < rows.length - 2 && rows[k + 1][0] > y) k++; const A = rows[k], B = rows[k + 1], f = smooth(0, 1, (A[0] - y) / (A[0] - B[0])), t = Math.atan2(a.getX(i), a.getZ(i)), c = Math.cos(t), s = Math.sin(t);
      const w = lerp(A[1], B[1], f), fr = lerp(A[2], B[2], f), bk = lerp(A[3], B[3], f), e = Math.pow(Math.abs(c) ** 2.3 + Math.abs(s) ** 2.3, -1 / 2.3), x = s * e * w; let z = c * e * (c > 0 ? fr : bk);
      if (bump && c > 0) z += 2.6 * bell(y - 3.4, 1.6) * bell(x, 1.5) + 1.1 * bell(y - 5.6, 2.4) * bell(x, 1) + .8 * bell(y, .9) * bell(x, 2.6) - .9 * bell(y - 7, 1.3) * bell(Math.abs(x) - 3, 1.4); a.setXYZ(i, x, y, z); }
    g.computeVertexNormals(); const m = new THREE.Mesh(g, mat); mapS.add(m); return m; };
  loft([[17.6, .3, .3, .3], [17, 3.4, 3.8, 4.4], [15, 6, 6.6, 8], [11, 7.5, 9, 9.6], [6, 7.6, 9.6, 9.8], [1, 6.8, 9.4, 8.8], [-3, 5.4, 9, 7.4], [-5.6, 4.8, 7.4, 7], [-7, 5.4, 4.6, 7], [-13, 6, 3.6, 7.2], [-16.5, 11, 4.4, 8], [-19.5, 18.5, 6, 9], [-24, 21.5, 8.4, 10.5], [-31, 20.4, 10.6, 11], [-40, 17.4, 11, 10], [-52, 15.2, 10.6, 9], [-62, 16.2, 10.4, 9.4], [-73, 18, 9.4, 11.5], [-82, 17.6, 8.4, 11.5], [-89, 16.6, 8, 10]], glass('#e8a58f', .62), true);
  const blob = (x, y, z, a, b, c, col, k = 0) => { const m = new THREE.Mesh(bend(new THREE.SphereGeometry(1, 48, 40), v => { const q = 1 - .1 * k * ridge(noise(v.x * 4 + 9, v.y * 4 + 9, v.z * 4 + 9)); v.set(v.x * q * a, v.y * q * b, v.z * q * c); }), glass(col, .5, 2)); m.position.set(x, y, z); mapS.add(m); };
  blob(0, 11, -.5, 6.2, 5.2, 8, '#e3a3a8', 2.4); blob(-8.5, -29, -1, 6.2, 11, 7.6, '#c98a80'); blob(8.8, -29.5, -1, 5.6, 10.6, 7.4, '#c98a80'); blob(2.4, -29.5, 3, 5.2, 5.8, 4.2, '#d23c34'); blob(-6.5, -40.5, 1.5, 9, 4.6, 6.8, '#9c4432');
  const COL = {gut: '#e08a56', air: '#d9a79c', blood: '#d8332c', nerve: '#c9a4d8', gland: '#cfae4a'};
  for (const t of TUBES) { const pts = [], rr = []; let k = -9; for (let i = 0; i < t.n; i++) if (i === t.n - 1 || t.S[i] - k > Math.max(.25, t.r[i] * .3)) { pts.push(i); k = t.S[i]; }
    const M = 13, pos = [], ix = []; pts.forEach((i, q) => { for (let j = 0; j < M; j++) { const a = j / 12 * TAU, c = Math.cos(a), d = Math.sin(a), h = Math.max(.1, Math.min(t.k0[i] === 'skin' ? .6 : 9, t.r[i] * t.eff[i])); pos.push(t.P[i].x + (t.U[i].x * c + t.B[i].x * d) * h, t.P[i].y + (t.U[i].y * c + t.B[i].y * d) * h, t.P[i].z + (t.U[i].z * c + t.B[i].z * d) * h); if (q && j < 12) { const z = q * M + j; ix.push(z, z - M, z + 1, z + 1, z - M, z - M + 1); } } });
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(ix); g.computeVertexNormals(); mapS.add(new THREE.Mesh(g, glass(COL[t.sys], .8, 1.3))); }
  line = new THREE.Mesh(new THREE.BufferGeometry(), new THREE.MeshBasicMaterial({color: vivid('#7fd6cb'), depthTest: false, transparent: true})); line.renderOrder = 5; mapS.add(line);
  dot = new THREE.Mesh(new THREE.SphereGeometry(1.15, 20, 16), new THREE.MeshBasicMaterial({color: '#ffffff', depthTest: false, transparent: true})); dot.renderOrder = 7; mapS.add(dot);
}
function drawLine(r) { line.geometry.dispose(); const p = []; let k = -9; for (let i = 0; i < r.n; i++) if (!p.length || r.P[i].distanceTo(p[p.length - 1]) > .7) p.push(r.P[i]); line.geometry = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(p), Math.min(900, p.length * 2), .2, 6); line.userData = r; }

/* ---------- travelling ---------- */
const at = u => { u = clamp(u, 0, R.len); let a = 0, b = R.n - 1; while (b - a > 1) { const m = (a + b) >> 1; R.u[m] <= u ? a = m : b = m; } return [a, b, clamp((u - R.u[a]) / (R.u[b] - R.u[a] || 1), 0, 1)]; };
const pAt = (u, out) => { const [a, b, f] = at(u); return out.copy(R.P[a]).lerp(R.P[b], f); };
function show(t, i, budget, seen) {
  if (seen.has(t)) return; seen.add(t);
  let a = i, b = i; while (a > 0 && t.S[i] - t.S[a] < budget) a--; while (b < t.n - 1 && t.S[b] - t.S[i] < budget) b++;
  t.mesh.visible = true; t.mesh.geometry.setDrawRange(a * SEG * 6, (b - a) * SEG * 6);
  for (const e of t.extras) if (e.i >= a && e.i <= b) e.m.visible = true;
  for (const l of t.links) { const d = Math.abs(t.S[l.a] - t.S[i]); if (d < budget) show(l.o, l.b, budget - d, seen); }
}
function setDest(id, keep = true) {
  const n = routeOf(id), o = R; if (o === n && keep) return; let u = 0, cut = false;
  if (o && keep) { let i = 0; while (i < Math.min(o.n, n.n) && o.P[i].distanceToSquared(n.P[i]) < 1e-10) i++; const v = o.u[Math.max(0, i - 1)]; u = Math.min(S.u, v); cut = S.u > v + .3; if (cut) u = Math.max(0, v - 1.6); }
  const go = () => { R = n; S.u = u; jump = 0; stNow = null; forkKey = ''; ticks(); drawLine(n); ui(); };
  if (cut) fade(go); else go();
  try { if (location.hash.slice(1) !== id) history.replaceState(null, '', '#' + id); } catch {}
}
function fade(fn) { $('cut').style.opacity = 1; setTimeout(() => { fn(); $('cut').style.opacity = 0; }, 320); }
function ticks() { $('ticks').innerHTML = R.st.map(s => `<i style="left:calc(11px + (100% - 22px)*${s.u / R.len})"></i>`).join('') + R.forks.map(f => `<i class="f" style="left:calc(11px + (100% - 22px)*${f.u / R.len})"></i>`).join(''); }
const dist = cm => cm < 100 ? `${Math.round(cm)} cm` : `${(cm / 100).toFixed(1)} m`;
const ICON = {play: '<svg viewBox="0 0 24 24"><path d="M6 4v16l14-8z"/></svg>', pause: '<svg viewBox="0 0 24 24"><path d="M6 4h4v16H6zM14 4h4v16h-4z"/></svg>', again: '<svg viewBox="0 0 24 24"><path d="M12 5V1L6 6l6 5V7a5 5 0 1 1-5 5H5a7 7 0 1 0 7-7z"/></svg>'};
let playShown = '';
function ui() {
  const st = R.st; let k = 0; while (k < st.length - 1 && st[k + 1].u <= S.u + .15) k++;
  const c = st[k], n = st[k + 1], end = S.u >= R.len - .05;
  if (stNow !== c || ui.end !== end || ui.r !== R) { stNow = c; ui.end = end; ui.r = R;
    $('go').textContent = end ? 'You have arrived' : `Heading to: ${R.dest.name}`; $('name').textContent = c.name; $('txt').textContent = c.text; $('next').textContent = n ? `Next: ${n.name}` : end ? 'Pick another destination to keep going.' : 'Last stop on this route'; }
  const cm = n ? lerp(c.cm, n.cm, clamp((S.u - c.u) / (n.u - c.u || 1), 0, 1)) : c.cm; $('cm').textContent = `${dist(cm)} from the lips`;
  const v = S.u / R.len * 1000; if (document.activeElement !== $('pos') || !S.scrub) $('pos').value = v; $('pos').style.setProperty('--p', v / 10 + '%'); $('pos').setAttribute('aria-valuetext', `${c.name}, ${dist(cm)}`);
  const ic = end && S.dir > 0 ? 'again' : S.play ? 'pause' : 'play'; if (ic !== playShown) { playShown = ic; $('play').innerHTML = ICON[ic]; $('play').setAttribute('aria-label', {again: 'Start again from the lips', pause: 'Stop autoplay', play: 'Autoplay'}[ic]); }
  const near = R.forks.filter(f => f.u > S.u - .4 && f.u < S.u + 4.5), key = end ? 'end' + R.dest.id : near.map(f => f.c.id + f.taken).join();
  if (key !== forkKey) { forkKey = key;
    $('fork').innerHTML = end ? '<b>Travel next to</b>' + sug().map(d => `<button data-d="${d.id}">${esc(d.name)}</button>`).join('')
      : near.length ? '<b>Fork ahead</b>' + (near.some(f => f.taken) ? '' : `<button class="on" data-d="${R.dest.id}">Stay on: ${esc(R.dest.name)}</button>`) + near.map(f => `<button class="${f.taken ? 'on' : ''}" data-d="${f.taken ? R.dest.id : f.c.dest}">${esc(f.taken ? 'Turning: ' + f.c.sign : f.c.sign)}</button>`).join('') + (near.some(f => f.taken && f.c.parent !== 'gi') || !near.some(f => f.taken) ? '' : '<button data-d="gut">Stomach</button>') : ''; }
}
const sug = () => { const i = DEST.findIndex(d => d.id === R.dest.id); return [4, 8, 12].map(k => DEST[(i + k) % DEST.length]); };

/* signs hanging at the openings */
const tags = {}, tv = new V3();
function signs(W, H) {
  for (const k in tags) tags[k].on = false;
  const [a] = at(S.u), t = R.tube[a];
  if (S.dir > 0) for (const l of t.links) { const c = l.o; if (c.parent !== t.id || c.stub || c.joinEnd || !c.sign) continue;
    const f = R.forks.find(f => f.c === c); if (!f || f.u < S.u - .2 || f.u > S.u + 4.2) continue;
    c.gate ??= (() => { let i = 0; while (i < c.n - 1 && sdf(t, c.P[i], Math.max(0, c.sa - 200), Math.min(t.n - 1, c.sa + 200)) < -.05 * t.r[c.sa]) i++; return i; })();
    tv.copy(c.P[c.gate]).project(cam); if (tv.z > 1 || Math.abs(tv.x) > .96 || Math.abs(tv.y) > .9) continue;
    const g = tags[c.id] ||= (() => { const b = document.createElement('button'); b.textContent = c.sign; b.onclick = () => setDest(c.dest); $('tags').append(b); return {b}; })();
    g.on = true; g.x = (tv.x * .5 + .5) * W; g.y = (.5 - tv.y * .5) * H; }
  const used = []; for (const k in tags) { const g = tags[k]; if (g.on) { let y = g.y; for (const q of used) if (Math.abs(q[1] - y) < 48 && Math.abs(q[0] - g.x) < 170) y = q[1] + 50; used.push([g.x, y]); const hw = g.b.offsetWidth / 2 + 6; g.b.style.transform = `translate(${clamp(g.x, hw, W - hw)}px,${clamp(y, 60, H - 210)}px) translate(-50%,-50%)`; }
    g.b.style.opacity = g.on ? 1 : 0; g.b.style.visibility = g.on ? 'visible' : 'hidden'; }
}

/* ---------- frame ---------- */
const back = new THREE.Color(), eye = new V3(), look = new V3(), up = new V3(), side = new V3(), fw = new V3(), M4 = new THREE.Matrix4(), qt = new THREE.Quaternion(), v1 = new V3(), v2 = new V3(), v3 = new V3();
let W = 0, H = 0, px = 1, slow = 0;
function size() { W = innerWidth; H = innerHeight; ren.setPixelRatio(px); ren.setSize(W, H, false); ren.getDrawingBufferSize(U.res.value); }
function frame(ms) {
  requestAnimationFrame(frame); const raw = (ms - last) / 1000 || .016; last = ms; tick(Math.min(.05, raw));
  if (!document.hidden && raw < .5) { slow = slow * .95 + raw * .05; if (slow > .034 && px > .7 && ms > 4000 && ms - (frame.t || 0) > 2500) { px = Math.max(.7, px * .8); frame.t = ms; size(); } }
}
function tick(dt) {
  if (W !== innerWidth || H !== innerHeight) size();
  T += dt; U.time.value = T;
  if (S.play && !S.panel) { const near = R.forks.some(f => Math.abs(f.u - S.u - 1) < 1.8); S.u += dt * S.dir * S.speed * 1.75 * (near ? .5 : 1) * smooth(0, 1, Math.min(1, .25 + (S.dir > 0 ? R.len - S.u : S.u))); if (S.u >= R.len || S.u <= 0) { S.u = clamp(S.u, 0, R.len); S.play = false; } }
  if (jump) { const d = jump * dt * 6; S.u = clamp(S.u + d, 0, R.len); jump *= Math.exp(-dt * 6); if (Math.abs(jump) < .02) jump = 0; }
  if (!S.drag && (S.play || Math.abs(jump) > .15)) { S.yaw *= Math.exp(-dt * 1.1); S.pitch *= Math.exp(-dt * 1.1); }
  const [a, b, f] = at(S.u), rad = lerp(R.R[a], R.R[b], f), t = R.tube[a];
  ren.setScissorTest(false); ren.setViewport(0, 0, W, H);
  // inside view
  eye.copy(R.P[a]).lerp(R.P[b], f); pAt(S.u + 1.1, look); fw.copy(R.T[a]).lerp(R.T[b], f).normalize(); v1.subVectors(look, eye); if (v1.length() > rad * .2) fw.lerp(v1.normalize(), .7).normalize();
  if (S.dir < 0) fw.negate();
  up.copy(R.U[a]).lerp(R.U[b], f); side.crossVectors(fw, up).normalize(); up.crossVectors(side, fw);
  if (!calm) eye.addScaledVector(side, Math.sin(T * .7) * .035 * rad).addScaledVector(up, Math.sin(T * 1.1) * .03 * rad);
  M4.makeBasis(side, up, v2.copy(fw).negate()); cam.quaternion.setFromRotationMatrix(M4); cam.position.copy(eye);
  qt.setFromEuler(new THREE.Euler(S.pitch, S.yaw, 0, 'YXZ')); cam.quaternion.multiply(qt);
  cam.aspect = W / H; cam.fov = W < H ? 96 : 80; cam.near = rad * .04; cam.far = rad * 90; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
  U.uR.value = lerp(R.L[a], R.L[b], f);
  for (const q of TUBES) { q.mesh.visible = false; for (const e of q.extras) e.m.visible = false; }
  show(t, R.i[a], rad * 26 + 1, new Set());
  cells.visible = t.id === 'blood' && t.k1[R.i[a]] !== 'brain' && R.i[a] > 30;
  if (cells.visible) { cells.userData.seeds.forEach((s, i) => { const q = ((s[0] + T * 1.5 * s[5] - S.u) % 26 + 26) % 26 - 4, [x, y, g] = at(S.u + q), ok = R.tube[x] === t && t.k1[R.i[x]] !== 'brain' && S.u + q < R.len && S.u + q > 0;
      const rr = lerp(R.r[x], R.r[y], g), sz = ok ? Math.min(rr * .16, rad * .2) : 0; v1.copy(R.P[x]).lerp(R.P[y], g); v2.crossVectors(R.T[x], R.U[x]);
      v1.addScaledVector(R.U[x], Math.cos(s[2]) * rr * s[1]).addScaledVector(v2, Math.sin(s[2]) * rr * s[1]); if (v1.distanceTo(eye) < rad * .4) v1.addScaledVector(up, -rad * .5);
      M4.makeRotationFromEuler(new THREE.Euler(s[3] + T * .5, s[4] + T * .3, 0)).scale(v3.setScalar(sz || 1e-5)).setPosition(v1); cells.setMatrixAt(i, M4); }); cells.instanceMatrix.needsUpdate = true; }
  if (S.panel) { ren.setClearColor(vivid('#1b0507')); ren.clear(); } else { back.copy(TISSUE[t.k0[R.i[a]]].rgb).multiplyScalar(.5).convertLinearToSRGB().multiplyScalar(.62); ren.setClearColor(back); ren.clear(); ren.render(scene, cam); signs(W, H); }
  // body map, small in the corner or large beside the list
  if (!document.body.classList.contains('clean')) {
    const wide = W > 640; let x, y, w, h;
    if (S.panel) { if (wide) { x = Math.min(560, W * .62); y = 0; w = W - x; h = H; } else { x = 0; w = W; h = H * .42; y = 0; } } else { const q = $('map').getBoundingClientRect(); x = q.left; y = H - q.bottom; w = q.width; h = q.height; }
    const want = S.panel && S.hover ? routeOf(S.hover) : R; if (line.userData !== want) drawLine(want);
    dot.position.copy(eye); dot.scale.setScalar((S.panel ? 1 : 2.1) * (1 + .22 * Math.sin(T * 5)));
    const D = Math.max(268, 268 * .5 / (w / h)); if (!S.drag && S.panel && !calm) S.spin += dt * .22;
    const ang = S.panel ? S.spin : .62; mapC.position.set(Math.sin(ang) * D * Math.cos(S.tilt * .4), -36 + Math.sin(S.panel ? S.tilt * .4 : .05) * D, Math.cos(ang) * D * Math.cos(S.tilt * .4)); mapC.lookAt(0, -36, 0); mapC.aspect = w / h; mapC.updateProjectionMatrix();
    ren.setScissorTest(true); ren.setScissor(x, y, w, h); ren.setViewport(x, y, w, h); if (!S.panel) { ren.setClearColor(vivid('#1d0608')); ren.clear(); } else ren.clearDepth(); ren.render(mapS, mapC); ren.setScissorTest(false);
  }
  ui(); if (sound) sound(t.id, rad);
}

/* ---------- sound: synthesised, no files ---------- */
function startSound() {
  const A = new (window.AudioContext || window.webkitAudioContext)(), out = A.createGain(); out.gain.value = .7; out.connect(A.destination);
  const buf = A.createBuffer(1, A.sampleRate * 4, A.sampleRate), d = buf.getChannelData(0); let b = 0; for (let i = 0; i < d.length; i++) { b = (b + .02 * (Math.random() * 2 - 1)) / 1.02; d[i] = b * 3.5; }
  const src = A.createBufferSource(); src.buffer = buf; src.loop = true; const lp = A.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 200; const ng = A.createGain(); ng.gain.value = .3; src.connect(lp).connect(ng).connect(out); src.start();
  let beat = 0, gur = 0; const thump = (t, f, g) => { const o = A.createOscillator(), e = A.createGain(); o.frequency.setValueAtTime(f, t); o.frequency.exponentialRampToValueAtTime(f * .5, t + .16); e.gain.setValueAtTime(0, t); e.gain.linearRampToValueAtTime(g, t + .015); e.gain.exponentialRampToValueAtTime(.001, t + .24); o.connect(e).connect(out); o.start(t); o.stop(t + .3); };
  const f = (id) => { const t = A.currentTime, air = 'air lungL lungR nose noseL sinus ear smell tear'.includes(id), blood = id === 'blood', gut = !air && !blood;
    const br = .5 + .5 * Math.sin(t * 1.5); ng.gain.setTargetAtTime(air ? .12 + br * .5 : .28, t, .1); lp.frequency.setTargetAtTime(air ? 350 + br * 900 : blood ? 260 : 170, t, .1);
    if (t > beat) { beat = t + .86; const g = blood ? .9 : .3; thump(t + .02, 78, g); thump(t + .3, 96, g * .7); }
    if (gut && t > gur) { gur = t + 1.5 + Math.random() * 4; for (let i = 0; i < 4; i++) thump(t + i * .11 + Math.random() * .05, 130 + Math.random() * 170, .1); } };
  f.ctx = A; return f;
}

/* ---------- controls ---------- */
const stop = k => { const i = R.st.findIndex(s => s === stNow || s.u === stNow.u), n = k > 0 ? R.st.find(s => s.u > S.u + .3) : [...R.st].reverse().find(s => s.u < S.u - 1.2); const u = n ? n.u : k > 0 ? R.len : 0; fade(() => { S.u = u; jump = 0; }); };
const toggle = () => { if (S.u >= R.len - .05 && S.dir > 0) fade(() => { S.u = 0; jump = 0; }); else S.play = !S.play; };
// zooming is travelling: d > 0 goes deeper, d < 0 backs out
const zoom = d => { if (S.panel) return; S.play = false; jump = clamp((jump * d < 0 ? 0 : jump) + d * S.speed, -9, 9); if (!S.zoomed) { S.zoomed = true; $('hint').classList.add('off'); } };
const hold = (id, d) => { let t = 0; const b = $(id), end = () => { clearInterval(t); t = 0; }; b.addEventListener('pointerdown', () => { end(); zoom(d); t = setInterval(() => zoom(d * .45), 90); }); for (const e of ['pointerup', 'pointerleave', 'pointercancel', 'blur']) b.addEventListener(e, end); b.addEventListener('click', e => { if (!e.detail) zoom(d * 2); }); };
const panel = on => { S.panel = on; S.hover = null; $('panel').classList.toggle('show', on); document.body.classList.toggle('asking', on); if (on) { list(); $('x').focus(); } else $('gl').focus({preventScroll: true}); };
const clean = on => { document.body.classList.toggle('clean', on); };
function list() { let g = ''; $('list').innerHTML = '<h2>Where to?</h2><p>Every route starts at the lips. Pick one and the glass body shows the way.</p>' + DEST.map(d => (d.g !== g ? `<h3>${g = d.g}</h3>` : '') + `<button class="d ${d.id === R.dest.id ? 'on' : ''}" data-d="${d.id}"><b>${esc(d.name)}</b><span>${esc(d.where)}</span></button>`).join('') + '<h3>What is real here</h3><p>The order, bends, linings and distances follow human anatomy. The small intestine is shortened and narrow ducts are widened so you fit through. No open tube runs from the mouth to the brain: both brain routes cross a barrier, one as a nerve signal and one as oxygen in the blood. Paired passages such as ears, tear ducts and sinuses are shown on the right side only.</p>'; }
function bind() {
  document.addEventListener('click', e => { const b = e.target.closest('[data-d]'); if (!b) return; const p = S.panel; if (p) panel(false); setDest(b.dataset.d); });
  $('list').addEventListener('pointerover', e => { S.hover = e.target.closest('[data-d]')?.dataset.d || S.hover; }); $('list').addEventListener('focusin', e => { S.hover = e.target.dataset.d || S.hover; });
  $('play').onclick = toggle; hold('zin', .7); hold('zout', -.7); $('prev').onclick = () => stop(-1); $('nxt').onclick = () => stop(1);
  $('speed').onclick = () => { const v = [.5, 1, 2, 4]; S.speed = v[(v.indexOf(S.speed) + 1) % 4]; $('speed').textContent = (S.speed === .5 ? '½' : S.speed) + '×'; };
  $('pick').onclick = $('map').onclick = () => panel(true); $('x').onclick = () => panel(false); $('hide').onclick = () => clean(true); $('back').onclick = () => clean(false);
  $('snd').onclick = async () => { try { if (sound) { const c = sound.ctx; sound = null; await c.close(); } else sound = startSound(); } catch { sound = null; } $('snd').setAttribute('aria-pressed', !!sound); };
  $('pos').addEventListener('input', e => { S.scrub = true; S.u = e.target.value / 1000 * R.len; jump = 0; ui(); }); $('pos').addEventListener('change', () => { S.scrub = false; });
  const g = $('gl'), pts = new Map(); let gap = 0; const spread = () => { const [a, b] = [...pts.values()]; return Math.hypot(a[0] - b[0], a[1] - b[1]) || 1; };
  g.addEventListener('pointerdown', e => { pts.set(e.pointerId, [e.clientX, e.clientY]); if (pts.size === 1) { S.moved = false; S.from = [e.clientX, e.clientY]; } if (pts.size === 2) gap = spread(); S.drag = [e.clientX, e.clientY]; g.setPointerCapture(e.pointerId); }); g.addEventListener('click', () => { if (document.body.classList.contains('clean') && !S.moved) clean(false); }); const up = e => { pts.delete(e.pointerId); S.drag = pts.size ? [...pts.values()][0].slice() : null; }; g.addEventListener('pointerup', up); g.addEventListener('pointercancel', up);
  g.addEventListener('pointermove', e => { if (!S.drag) return; pts.set(e.pointerId, [e.clientX, e.clientY]); if (pts.size > 1 || Math.hypot(e.clientX - S.from[0], e.clientY - S.from[1]) > 6) S.moved = true; if (pts.size > 1) { const d = spread(); zoom(Math.log(d / gap) * 5); gap = d; return; } if (S.panel) { S.spin -= (e.clientX - S.drag[0]) * .008; S.tilt = clamp(S.tilt + (e.clientY - S.drag[1]) * .008, -2, 2); S.drag = [e.clientX, e.clientY]; return; } S.yaw = clamp(S.yaw + (e.clientX - S.drag[0]) * .0045, -2.9, 2.9); S.pitch = clamp(S.pitch + (e.clientY - S.drag[1]) * .0045, -1.4, 1.4); S.drag = [e.clientX, e.clientY]; });
  // wheel up or trackpad pinch (which arrives as ctrl + wheel) zooms in
  addEventListener('wheel', e => { if (e.target.closest?.('#panel')) { if (e.ctrlKey) e.preventDefault(); return; } e.preventDefault(); zoom(-clamp(e.deltaY * (e.deltaMode ? 33 : 1), -160, 160) * (e.ctrlKey ? .04 : .008)); }, {passive: false});
  let gs = 1; addEventListener('gesturestart', e => { e.preventDefault(); gs = e.scale; }); addEventListener('gesturechange', e => { e.preventDefault(); if (!pts.size) zoom(Math.log(e.scale / gs) * 5); gs = e.scale; });
  addEventListener('keydown', e => { if (e.metaKey || e.ctrlKey || e.altKey) return; const k = e.key; if (k === 'Escape') { panel(false); clean(false); return; } if (S.panel || e.target.id === 'pos') return; const btn = e.target.tagName === 'BUTTON';
    if (k === ' ' && !btn) { e.preventDefault(); toggle(); } else if (k === 'ArrowUp' || k === 'w' || k === '+' || k === '=') zoom(.8); else if (k === 'ArrowDown' || k === 's' || k === '-') zoom(-.8); else if (k === 'ArrowRight') stop(1); else if (k === 'ArrowLeft') stop(-1); else if (k === 'm') panel(true); else if (k === 'h') clean(!document.body.classList.contains('clean')); });
  addEventListener('hashchange', () => { const h = location.hash.slice(1); if (DEST.some(d => d.id === h)) setDest(h); });
}

/* ---------- start ---------- */
async function start(saved = {}) {
  const pause = () => new Promise(r => setTimeout(r));
  try { ren = new THREE.WebGLRenderer({canvas: $('gl'), antialias: true, powerPreference: 'high-performance'}); } catch { $('msg').textContent = 'This tour needs WebGL, which this browser has switched off. Try another browser or turn on hardware acceleration.'; $('bar').remove(); return; }
  ren.autoClear = false; ren.outputColorSpace = THREE.LinearSRGBColorSpace; px = Math.min(devicePixelRatio || 1, 2);
  scene = new THREE.Scene(); cam = new THREE.PerspectiveCamera(80, 1, .01, 100);
  await pause(); U.map.value = tissueTexture(); U.still.value = calm ? 1 : 0;
  for (const t of TUBES) sampleTube(t.at ? t : t);
  for (const t of TUBES) t.links = [];
  for (const t of TUBES) if (t.parent) { const p = byId[t.parent], a = t.joinEnd ? p.n - 1 : t.sa, b = t.joinEnd ? t.sb : 0; p.links.push({o: t, a, b}); t.links.push({o: p, a: b, b: a}); }
  const tot = TUBES.reduce((a, t) => a + t.n, 0); let done = 0;
  for (const t of TUBES) { meshTube(t); scene.add(t.mesh); done += t.n; $('bar').value = done / tot; await pause(); }
  cells = addParts(scene); buildMap(); bind(); $('speed').textContent = '1×';
  const h = location.hash.slice(1), id = DEST.some(d => d.id === h) ? h : saved.d || 'gut'; setDest(id, false); if (saved.u) S.u = clamp(saved.u, 0, R.len);
  window.claude?.hot?.snapshot?.(() => ({d: R.dest.id, u: S.u}));
  window.tour = {S, get R() { return R; }, setDest, tick, routeOf, panel};
  $('wait').style.opacity = 0; setTimeout(() => $('wait').remove(), 500); requestAnimationFrame(frame);
}
const hot = window.claude?.hot; hot?.ready ? hot.ready(start) : start(hot?.data ?? {});
}
