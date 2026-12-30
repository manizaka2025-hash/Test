import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { buildCar, NAME } from './car.js';
import { buildFarm } from './farm.js';

const $ = i => document.getElementById(i), stage = $('stage'), load = $('load'), say = t => { $('step').textContent = t; return new Promise(r => setTimeout(r, 30)); };
const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
const PAINT = [['Pine', '#5f6750', .4, .5], ['Bone', '#cfc8b4', .4, .2], ['Barn red', '#7e1f19', .34, .45], ['Graphite', '#3a3e42', .4, .7], ['Clay', '#a6673f', .44, .5], ['Lake', '#264b57', .36, .6]];
const TRIM = [['Saddle', '#6b3f26', '#1f1e1e'], ['Oat', '#b7a58a', '#2b2723'], ['Coal', '#262627', '#171718'], ['Oxblood', '#571a1a', '#1d1a1a']];
// name, camera, target, fov, interior look-around?, parts to open
const VIEWS = {
  front: ['Front', [5.7, 1.75, 4.7], [.1, .98, -.1], 36], side: ['Side', [.2, 1.45, 8.2], [0, 1.02, 0], 36], rear: ['Rear', [-6.3, 2.1, 4.7], [-.2, 1, 0], 36], high: ['Above', [4.6, 6.2, 6.0], [0, .8, -.6], 38],
  driver: ['Driver seat', [-.2, 1.62, -.39], [.6, 1.36, -.24], 72, 1], back: ['Back seat', [-1.0, 1.63, .1], [.4, 1.27, -.02], 76, 1], cabin: ['Through the door', [-.35, 1.62, 2.7], [.25, 1.12, -.1], 46, 0, ['door_front_right']],
  engine: ['Engine', [3.55, 2.25, 1.25], [1.6, .98, 0], 42, 0, ['bonnet']], trunk: ['Trunk', [-4.3, 1.75, 1.35], [-1.7, 1.0, 0], 42, 0, ['tailgate']], wheel: ['Wheel', [2.35, .78, 2.75], [1.48, .5, .9], 38]
};

(async () => {
  try { await Promise.race([Promise.all(['800 60px Saira', '700 60px Saira', '600 34px Saira', '500 20px Saira'].map(f => document.fonts.load(f))), new Promise(r => setTimeout(r, 2500))]); } catch { }
  let renderer;
  try { renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance', preserveDrawingBuffer: false }); } catch { $('step').textContent = 'This browser has 3D graphics (WebGL) turned off, so the model can’t be drawn.'; return; }
  const small = Math.min(innerWidth, innerHeight) < 600; let ratio = Math.min(devicePixelRatio, small ? 1.6 : 2);
  renderer.setPixelRatio(ratio); renderer.toneMapping = THREE.AgXToneMapping; renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap; stage.append(renderer.domElement);
  const cv = renderer.domElement; cv.tabIndex = 0; cv.setAttribute('aria-label', 'Interactive 3D view of the vehicle. Drag to orbit, scroll to zoom, tap a door, the bonnet or the trunk to open it.');
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(36, 1, .04, 700), ctl = new OrbitControls(cam, cv); ctl.enableDamping = true; ctl.dampingFactor = .07; ctl.enablePan = false;
  await say('Assembling the vehicle'); const K = buildCar(); scene.add(K.car);
  await say('Building the farmhouse'); const farm = buildFarm(scene, renderer);
  const { M, T } = K, S = { mood: 'golden', view: 'front', lights: 0, engine: 0, steer: 0, orbit: 0, set: 'farm', roof: 1, drive: 0 };

  // vehicle lights
  const beams = [-.7, .7].map(z => { const l = new THREE.SpotLight('#e6eeff', 0, 40, .46, .6, 1.3); l.position.set(2.32, .98, z); l.target.position.set(12, .1, z * 1.6); K.car.add(l, l.target); return l; });
  const cab = new THREE.PointLight('#ffd2a0', 0, 2.6, 1.6); cab.position.set(-.1, 1.76, 0); const cab2 = new THREE.PointLight('#ffd2a0', 0, 2.6, 1.6); cab2.position.set(-1.55, 1.74, 0); const bay = new THREE.PointLight('#fff1dc', 0, 2.4, 1.6); bay.position.set(1.4, 1.75, 0); K.car.add(cab, cab2, bay);

  /* screens */
  let rpm = 0, spd = 0, t0 = 0;
  const F = (c, w, s) => c.font = `${w} ${s}px Saira,Arial,sans-serif`;
  function draw(t) {
    const on = S.engine, { cluster: a, centre: b, pass: p } = K.screens; let c = a.x, w = a.c.width, h = a.c.height;
    c.fillStyle = '#07090a'; c.fillRect(0, 0, w, h);
    const dial = (x, v, max, label, unit, red) => { c.lineWidth = 12; c.strokeStyle = '#23292a'; c.beginPath(); c.arc(x, 172, 122, 2.55, 6.87); c.stroke(); c.strokeStyle = v / max > red ? '#e0402f' : '#e9e2d0'; c.beginPath(); c.arc(x, 172, 122, 2.55, 2.55 + 4.32 * Math.min(1, v / max)); c.stroke(); c.fillStyle = '#8c9390'; for (let i = 0; i <= 8; i++) { const q = 2.55 + 4.32 * i / 8; c.fillRect(x + Math.cos(q) * 101 - 2, 172 + Math.sin(q) * 101 - 2, 5, 5); } c.textAlign = 'center'; c.fillStyle = '#fff'; F(c, 700, 76); c.fillText(label, x, 196); c.fillStyle = '#9aa19d'; F(c, 500, 26); c.fillText(unit, x, 234); };
    if (on) {
      dial(170, spd, 200, Math.round(spd), 'km/h', .8); dial(w - 170, rpm, 7000, (rpm / 1000).toFixed(1), 'rpm x1000', .85); c.textAlign = 'center'; c.fillStyle = '#d8553f'; F(c, 800, 32); c.fillText(NAME, w / 2, 58); c.fillStyle = '#fff'; F(c, 800, 92); c.fillText(S.drive ? 'D' : 'P', w / 2, 158); c.fillStyle = '#9aa19d'; F(c, 500, 27); c.fillText('4H  Range 540 km', w / 2, 204); c.fillText('21°C   Trip 128.4', w / 2, 242);
      const open = Object.values(T).filter(o => o.g && o.cur > .05).length; c.fillStyle = open ? '#ff7a3c' : '#6fbf73'; F(c, 600, 25); c.fillText(open ? open + ' open' : 'All closed', w / 2, 284);
    } else { c.textAlign = 'center'; c.fillStyle = '#5e6664'; F(c, 600, 42); c.fillText('Press start', w / 2, h / 2 + 14); } a.t.needsUpdate = true;
    c = b.x; w = b.c.width; h = b.c.height; c.fillStyle = '#0a0d0e'; c.fillRect(0, 0, w, h);
    if (on) {
      c.save(); c.beginPath(); c.rect(0, 58, 620, h - 128); c.clip(); c.fillStyle = '#28332b'; c.fillRect(0, 0, w, h); c.strokeStyle = '#3b493d'; c.lineWidth = 2; for (let i = 0; i < 9; i++) { c.beginPath(); for (let x = 0; x <= 620; x += 20) c.lineTo(x, 60 + i * 60 + Math.sin(x / 90 + i * .8) * 26); c.stroke(); } c.lineCap = 'round'; c.strokeStyle = '#8f9a8c'; c.lineWidth = 9; c.beginPath(); c.moveTo(0, 390); c.bezierCurveTo(200, 360, 260, 250, 640, 210); c.moveTo(300, 60); c.bezierCurveTo(280, 200, 360, 300, 330, 560); c.stroke(); c.strokeStyle = '#f06a4a'; c.lineWidth = 12; c.beginPath(); c.moveTo(318, 420); c.bezierCurveTo(345, 330, 325, 280, 400, 245); c.lineTo(630, 212); c.stroke(); c.fillStyle = '#fff'; c.beginPath(); c.moveTo(318, 392); c.lineTo(340, 440); c.lineTo(318, 428); c.lineTo(296, 440); c.fill(); c.restore();
      c.textAlign = 'left'; c.fillStyle = '#fff'; F(c, 600, 28); c.fillText('Farmhouse courtyard', 24, 40); c.textAlign = 'right'; c.fillText('18:42', w - 24, 40);
      c.fillStyle = '#151a1b'; c.fillRect(636, 74, 370, 198); c.fillRect(636, 288, 370, 190); c.textAlign = 'left'; c.fillStyle = '#9aa19d'; F(c, 500, 24); c.fillText('Pitch and roll', 658, 110); c.save(); c.translate(820, 190); c.strokeStyle = '#e9e2d0'; c.lineWidth = 4; c.beginPath(); c.arc(0, 0, 58, 0, 7); c.stroke(); c.rotate(Math.sin(t * .6) * .03); c.beginPath(); c.moveTo(-84, 0); c.lineTo(-20, 0); c.lineTo(-12, -16); c.lineTo(12, -16); c.lineTo(20, 0); c.lineTo(84, 0); c.stroke(); c.restore();
      c.fillStyle = '#9aa19d'; c.fillText('Tyre pressure', 658, 324); c.fillStyle = '#fff'; F(c, 700, 40); ['35', '35', '34', '35'].forEach((v, i) => c.fillText(v + ' psi', 672 + (i % 2) * 170, 384 + (i >> 1) * 62));
      ['Map', 'Camera', 'Climate', 'Lights', 'Terrain'].forEach((q, i) => { c.fillStyle = i ? '#1c2223' : '#b5342a'; c.fillRect(14 + i * 200, h - 60, 190, 50); c.fillStyle = '#fff'; F(c, 600, 25); c.textAlign = 'center'; c.fillText(q, 109 + i * 200, h - 26); });
    } else { c.textAlign = 'center'; c.fillStyle = '#d8d2c3'; F(c, 800, 88); c.fillText('K O D A R', w / 2, h / 2 + 10); } b.t.needsUpdate = true;
    c = p.x; w = p.c.width; h = p.c.height; c.fillStyle = '#0a0d0e'; c.fillRect(0, 0, w, h); if (on) { c.textAlign = 'left'; [['Altimeter', '412 m'], ['Heading', 'NW 318°'], ['Winch', 'Ready']].forEach(([k, v], i) => { c.fillStyle = '#9aa19d'; F(c, 500, 26); c.fillText(k, 34 + i * 250, 92); c.fillStyle = '#fff'; F(c, 700, 48); c.fillText(v, 34 + i * 250, 152); }); } p.t.needsUpdate = true;
  }

  /* camera moves */
  let fly = null, inside = false;
  const lim = () => { ctl.minDistance = inside ? .001 : .9; ctl.maxDistance = inside ? .05 : 17; ctl.maxPolarAngle = inside ? 2.5 : 1.545; ctl.minPolarAngle = inside ? .7 : .12; ctl.rotateSpeed = inside ? -.42 : .75; ctl.enableZoom = !inside; };
  function fovFor(f) { return cam.aspect < 1.25 ? Math.min(82, 2 * Math.atan(Math.tan(f * Math.PI / 360) * Math.min(2.3, 1.25 / cam.aspect)) * 180 / Math.PI) : f; }
  function go(id, snap) {
    const v = VIEWS[id]; S.view = id; (v[5] || []).forEach(k => T[k].to = 1); const p = new THREE.Vector3(...v[1]), g = new THREE.Vector3(...v[2]), look = g.clone(); inside = !!v[4]; if (inside) g.copy(p).add(look.clone().sub(p).setLength(.02));
    if (inside) { setOrbit(0); } fly = { t: snap || still ? 1 : 0, p0: cam.position.clone(), g0: ctl.target.clone(), f0: cam.fov, p, g, look, f: v[3], in: inside }; ctl.enabled = false; ui();
  }
  /* interface */
  const btn = (id, label, on) => `<button id="${id}" aria-pressed="${!!on}">${label}</button>`;
  $('views').innerHTML = Object.entries(VIEWS).map(([k, v]) => btn('v-' + k, v[0])).join('');
  const OPEN = [['door_front_left', 'Front left door'], ['door_front_right', 'Front right door'], ['door_rear_left', 'Rear left door'], ['door_rear_right', 'Rear right door'], ['bonnet', 'Bonnet'], ['tailgate', 'Trunk']];
  $('parts').innerHTML = OPEN.map(([k, l]) => btn('p-' + k, l)).join('') + btn('p-all', 'Open everything') + btn('p-roof', 'Roof off');
  $('systems').innerHTML = btn('s-engine', 'Start engine') + btn('s-lights', 'Headlights') + btn('s-drive', 'Spin wheels') + btn('s-orbit', 'Auto orbit');
  $('moods').innerHTML = [['afternoon', 'Afternoon'], ['golden', 'Golden hour'], ['night', 'Night']].map(([k, l]) => btn('m-' + k, l)).join('');
  $('sets').innerHTML = [['farm', 'Farmhouse'], ['green', 'Green screen'], ['grey', 'Grey studio']].map(([k, l]) => btn('b-' + k, l)).join('');
  $('paints').innerHTML = PAINT.map(([n, c], i) => `<button class="sw" id="c-${i}" aria-label="${n} paint" title="${n}" style="--c:${c}"></button>`).join('');
  $('trims').innerHTML = TRIM.map(([n, c], i) => `<button class="sw" id="t-${i}" aria-label="${n} leather" title="${n}" style="--c:${c}"></button>`).join('');
  let paint = 0, trim = 0; const press = (id, v) => $(id)?.setAttribute('aria-pressed', !!v);
  function ui() {
    for (const k in VIEWS) press('v-' + k, S.view === k); for (const [k] of OPEN) press('p-' + k, T[k].to); const all = OPEN.every(([k]) => T[k].to); press('p-all', all); $('p-all').textContent = all ? 'Close everything' : 'Open everything'; press('p-roof', !S.roof);
    for (const k of ['engine', 'lights', 'drive', 'orbit']) press('s-' + k, S[k]); $('s-engine').textContent = S.engine ? 'Stop engine' : 'Start engine'; for (const k of ['afternoon', 'golden', 'night']) press('m-' + k, S.mood === k); for (const k of ['farm', 'green', 'grey']) press('b-' + k, S.set === k);
    PAINT.forEach((_, i) => press('c-' + i, i === paint)); TRIM.forEach((_, i) => press('t-' + i, i === trim)); $('paintname').textContent = PAINT[paint][0]; $('trimname').textContent = TRIM[trim][0];
  }
  function setOrbit(v) { S.orbit = v; ctl.autoRotate = !!v; ctl.autoRotateSpeed = .9; }
  function lights() { const n = S.mood === 'night', v = S.lights; M.head.emissiveIntensity = v ? 7 : .2; M.drl.emissiveIntensity = v || S.engine ? 3 : 1; M.tail.emissiveIntensity = v ? 1.1 : .35; beams.forEach(b => b.intensity = v ? (n ? 160 : 45) : 0); M.ambient.emissiveIntensity = S.engine || n ? 2.4 : .7; }
  const studio = new THREE.Mesh(new THREE.CircleGeometry(60, 64), new THREE.ShadowMaterial({ opacity: .28 })); studio.rotation.x = -Math.PI / 2; studio.visible = false; studio.receiveShadow = true; scene.add(studio);
  function setBack() { const f = S.set === 'farm'; farm.F.visible = f; studio.visible = S.set === 'grey'; farm.ao.visible = S.set !== 'green'; scene.background = f ? null : new THREE.Color(S.set === 'green' ? '#00b140' : '#b9b7b1'); if (!f) scene.fog = null; else farm.mood(S.mood); }
  // chroma green is drawn outside tone mapping so it keys as one flat value
  function act(id) {
    const [k, ...r] = id.split('-'), v = r.join('-');
    if (k === 'v') return go(v); if (k === 'p') { if (v === 'all') { const to = OPEN.every(([q]) => T[q].to) ? 0 : 1; OPEN.forEach(([q]) => T[q].to = to); } else if (v === 'roof') { S.roof = !S.roof; T.roof.visible = S.roof; } else T[v].to = T[v].to ? 0 : 1; }
    if (k === 's') { if (v === 'orbit') { if (inside) go('front'); setOrbit(!S.orbit); } else S[v] = !S[v]; if (v === 'drive' && S.drive) S.engine = 1; if (v === 'engine' && !S.engine) S.drive = 0; lights(); }
    if (k === 'm') { S.mood = v; farm.mood(v); if (v === 'night') S.lights = 1; lights(); setBack(); } if (k === 'b') { S.set = v; farm.mood(S.mood); setBack(); if (inside && v !== 'farm') go('front'); }
    if (k === 'c') { paint = +v; const p = PAINT[paint]; M.paint.color.set(p[1]); M.paint.roughness = p[2]; M.paint.metalness = p[3]; } if (k === 't') { trim = +v; M.leather.color.set(TRIM[trim][1]); M.quilt.color.set(TRIM[trim][1]); M.leather2.color.set(TRIM[trim][2]); } ui();
  }
  $('panel').addEventListener('click', e => { const b = e.target.closest('button[id]'); if (b && /^[vpsmbct]-/.test(b.id)) act(b.id); });
  $('steer').addEventListener('input', e => { S.steer = +e.target.value; });
  const tabs = [...document.querySelectorAll('[role=tab]')], tab = id => tabs.forEach(b => { const on = b.id === id; b.setAttribute('aria-selected', on); $(b.getAttribute('aria-controls')).hidden = !on; }); tabs.forEach(b => b.addEventListener('click', () => tab(b.id)));
  const hide = v => { document.body.classList.toggle('clean', v); size(); }; $('hide').addEventListener('click', () => hide(true)); $('show').addEventListener('click', () => hide(false));
  addEventListener('keydown', e => { if (e.target.matches('input') || e.metaKey || e.ctrlKey) return; const n = '1234567890'.indexOf(e.key); if (n >= 0) act('v-' + Object.keys(VIEWS)[n]); else if (e.key === 'h') hide(!document.body.classList.contains('clean')); else if (e.key === 'o') act('p-all'); else if (e.key === 'l') act('s-lights'); else if (e.key === 'e') act('s-engine'); });
  // tap a part to open it
  const ray = new THREE.Raycaster(), m2 = new THREE.Vector2(); let dn = null, hot = 0;
  const pick = e => { const r = cv.getBoundingClientRect(); m2.set((e.clientX - r.left) / r.width * 2 - 1, -(e.clientY - r.top) / r.height * 2 + 1); ray.setFromCamera(m2, cam); const h = ray.intersectObject(K.car, true).find(h => { for (let o = h.object; o; o = o.parent) if (!o.visible) return false; return true; }); for (let o = h && h.object; o; o = o.parent) { if (o.userData.toggle) return o.userData.toggle; if (o.name === 'steering_wheel') return 'engine'; } };
  cv.addEventListener('pointerdown', e => { dn = [e.clientX, e.clientY]; if (S.orbit) { setOrbit(0); ui(); } });
  cv.addEventListener('pointerup', e => { if (!dn || Math.hypot(e.clientX - dn[0], e.clientY - dn[1]) > 6) return dn = null; dn = null; const k = pick(e); if (k) act(k === 'engine' ? 's-engine' : 'p-' + k); });
  cv.addEventListener('pointermove', e => { if (e.buttons || e.pointerType === 'touch' || performance.now() - hot < 90) return; hot = performance.now(); const k = pick(e), l = $('tip'); cv.style.cursor = k ? 'pointer' : 'grab'; l.hidden = !k; if (k) { l.textContent = k === 'engine' ? (S.engine ? 'Stop engine' : 'Start engine') : (T[k].to ? 'Close ' : 'Open ') + OPEN.find(o => o[0] === k)[1].toLowerCase(); l.style.transform = `translate(${Math.min(e.clientX + 14, innerWidth - 170)}px,${e.clientY + 14}px)`; } });
  cv.addEventListener('pointerleave', () => $('tip').hidden = true);
  cv.addEventListener('wheel', e => { if (inside && !fly) { e.preventDefault(); cam.fov = Math.max(30, Math.min(88, cam.fov + e.deltaY * .03)); cam.updateProjectionMatrix(); } }, { passive: false });

  function shift() { const w = stage.clientWidth, h = stage.clientHeight; if (innerWidth > 860 && !document.body.classList.contains('clean')) cam.setViewOffset(w, h, 158, 0, w, h); else cam.clearViewOffset(); }
  function size() { const w = stage.clientWidth, h = stage.clientHeight; if (!w || !h) return; renderer.setSize(w, h); cam.aspect = w / h; if (!fly) cam.fov = fovFor(VIEWS[S.view][3]); shift(); cam.updateProjectionMatrix(); } const ro = new ResizeObserver(size); ro.observe(stage);
  size(); farm.mood(S.mood); lights(); cam.position.set(...VIEWS.front[1]); T.door_front_right.to = 1; go('front', true);
  const ck = new THREE.Clock(); let st = 0, slow = 0, frames = 0; const look = new THREE.Vector3(), L0 = new THREE.Vector3();
  function step(dt) {
    t0 += dt; let mv = false; for (const k in T) { const o = T[k]; if (!o.g) continue; const d = o.to - o.cur; if (Math.abs(d) > .0005) { o.vel = (o.vel || 0) + (d * 26 - (o.vel || 0) * 9.5) * dt; o.cur = Math.max(0, Math.min(1.02, o.cur + o.vel * dt)); if (still) o.cur = o.to; mv = true; } else { o.cur = o.to; o.vel = 0; } } K.pose();
    st += (S.steer - st) * Math.min(1, dt * 7); K.steer.rotation.z = -st * 5.2; const spin = spd / 3.6 / .46 * dt; for (const w of K.wheels) { if (w.front) w.st.rotation.y = -st * .52; w.sp.rotation.z -= (w.st.position.z < 0 ? -1 : 1) * spin * .5; }
    rpm += ((S.engine ? 780 + (S.drive ? 1500 : 0) + Math.sin(t0 * 7) * 15 : 0) - rpm) * Math.min(1, dt * 3); spd += ((S.drive ? 42 : 0) - spd) * Math.min(1, dt * .9); K.car.position.y = S.engine && !still ? Math.sin(t0 * 62) * .0005 : 0;
    const n = S.mood === 'night' ? 1 : .45, any = Math.max(T.door_front_left.cur, T.door_front_right.cur, T.door_rear_left.cur, T.door_rear_right.cur, inside ? .55 : 0); M.glass.opacity = inside ? .1 : .3; cab.intensity = any * 3 * n; cab2.intensity = Math.max(T.tailgate.cur, any * .4) * 1.9 * n; bay.intensity = T.bonnet.cur * 2.2 * n;
    if (fly) { fly.t = Math.min(1, fly.t + dt / 1.5); const e = fly.t < .5 ? 4 * fly.t ** 3 : 1 - (2 - 2 * fly.t) ** 3 / 2; cam.position.lerpVectors(fly.p0, fly.p, e); L0.lerpVectors(fly.g0, fly.look, e); if (!fly.in) { const r = cam.position.length(), want = THREE.MathUtils.lerp(fly.p0.length(), fly.p.length(), e); if (fly.p0.length() > 3 && fly.p.length() > 3 && r > .1) { cam.position.multiplyScalar(want / r); cam.position.y = Math.max(.4, cam.position.y); } } cam.lookAt(L0); cam.fov = THREE.MathUtils.lerp(fly.f0, fovFor(fly.f), e); cam.updateProjectionMatrix(); if (fly.t === 1) { ctl.target.copy(fly.g); lim(); ctl.enabled = true; fly = null; ctl.update(); } } else ctl.update(dt);
    if (frames++ % 6 === 0) draw(t0); renderer.render(scene, cam); return mv;
  }
  draw(0); step(.016); load.classList.add('done'); setTimeout(() => load.remove(), 700); ui(); tab('tab-look');
  renderer.setAnimationLoop(() => { const raw = ck.getDelta(); if (raw > .045 && raw < .5 && frames > 30) { if (++slow > 40 && ratio > .9) { ratio = Math.max(.9, ratio * .8); renderer.setPixelRatio(ratio); size(); slow = 0; } } else slow = Math.max(0, slow - .5); step(Math.min(raw, .04)); });
  window.kodar = { K, scene, cam, ctl, act, go, step, renderer, S, T, THREE };
})().catch(e => { console.error(e); $('step').textContent = 'The model could not be built in this browser: ' + e.message; });
