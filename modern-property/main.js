import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { GTAOPass } from 'three/addons/postprocessing/GTAOPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { each } from './kit.js';
import { makeMaterials, loadScans } from './materials.js';
import { buildHouse } from './house.js';
import { buildGarden, MOODS } from './garden.js';

const $ = i => document.getElementById(i), stage = $('stage'), load = $('load'), say = t => { $('step').textContent = t; return new Promise(r => setTimeout(r, 30)); };
const still = matchMedia('(prefers-reduced-motion: reduce)').matches, EYE = 1.62;
// name, camera, target, field of view, interior look-around?, parts to open, caption
const VIEWS = {
  front: ['Pool side', [14.4, 2.5, 16.2], [.4, 2.7, .2], 42, 0, [], 'Upper floor cantilevered over a glazed ground floor, beside a 9.2 m pool.'],
  facade: ['Facade', [-1.2, 1.9, 17.2], [-1.0, 3.0, 0], 54, 0, [], 'White render frame, limestone, board-marked concrete and turning timber louvres.'],
  entry: ['Entrance', [-6.0, 1.65, 13.4], [-6.3, 1.9, 2], 46, 0, [], 'Stepping-stone path through lavender to a 1.3 m wide pivot door.'],
  terrace: ['Terrace', [-4.1, 1.75, 10.9], [4.4, 1.45, 3.4], 52, 0, ['slider'], 'Outdoor dining and lounge, level with the living room floor.'],
  fire: ['Fire pit', [-15.4, 1.75, 13.6], [-6.5, 1.9, 3.2], 50, 0, [], 'Curved concrete bench around a steel fire bowl, with a log store behind.'],
  rear: ['Rear', [8.6, 2.3, -10.9], [-1.6, 3.2, -3], 60, 0, [], 'Kitchen strip window, garden window and high-level bedroom glazing.'],
  high: ['Aerial', [19, 19, 25], [0, .6, 2.6], 38, 0, [], 'Solar panels, stair skylight, roof terrace, pool and kitchen garden.'],
  detail: ['Pool edge', [-1.7, .92, 11.9], [6, 1.1, 5.6], 50, 0, [], 'Glass mosaic basin, limestone coping, tanning steps and stainless ladder.'],
  walkin: ['Front path', [-6.7, EYE, 14.6], [-6.6, 1.8, 3], 62, 1, ['gate'], 'Walk up to the front door.'],
  hall: ['Hall', [-5.3, F(0), 2.3], [-7.6, 1.75, -2.2], 74, 1, [], 'Limestone floor, open oak stair with lit treads and a glass guard.'],
  living: ['Living room', [3.1, F(0), 2.4], [6.9, 1.35, -1.9], 70, 1, [], 'Linear fire in a stone wall, corner sofa and a television that switches on.'],
  sofa: ['From the sofa', [4.45, 1.3, -1.5], [6.2, 1.35, 5], 72, 1, ['slider'], 'The terrace doors open 4.4 m wide.'],
  dining: ['Dining', [1.9, F(0), 2.6], [-1.6, 1.25, -.7], 68, 1, [], 'Walnut table for six under a linear pendant.'],
  kitchen: ['Kitchen', [2.2, F(0), -.4], [-1.9, 1.2, -3.2], 70, 1, [], 'Marble island with three brass pendants. The fridge opens.'],
  cloak: ['Cloakroom', [-4.65, F(0), -2.75], [-6.3, 1.25, -3.75], 84, 1, [], 'Marble shelf basin with brass fittings.'],
  landing: ['Studio landing', [-6.2, U(0), -.4], [-9.7, 4.6, 2.2], 74, 1, [], 'Edit desk, bookshelf and a skylight over the stair.'],
  bath: ['Bathroom', [-3.1, U(0), -1.5], [-2.9, 4.35, 2.6], 76, 1, ['bath'], 'Freestanding bath behind the louvres, walk-in shower, double vanity.'],
  bed: ['Bedroom', [4.1, U(0), 1.0], [1.4, 4.45, -3.6], 70, 1, [], 'Padded headboard, pendant reading lights and a sliding wardrobe.'],
  balcony: ['Balcony', [2.0, U(0), 4.05], [3.2, 3.2, 12], 72, 1, ['balcony'], 'Covered balcony over the terrace, looking down on the pool.'],
  deck: ['Roof terrace', [5.6, U(0), 3.7], [8.0, 4.4, -3.4], 72, 1, ['deckdoor'], 'Private sun deck above the living room.'],
  plan0: ['Ground floor', [0, 34, 3.2], [0, 0, .3], 36, 0, [], 'Living, dining and kitchen on the right, hall and cloakroom on the left.'],
  plan1: ['Upper floor', [-.8, 35, 2.6], [-.8, 3.6, .2], 36, 0, [], 'Studio landing, bathroom, bedroom and roof terrace.']
};
function F(d) { return .3 + EYE + d; } function U(d) { return 3.6 + EYE + d; }
const OUT = ['front', 'facade', 'entry', 'terrace', 'fire', 'rear', 'high', 'detail'], WALK = ['walkin', 'hall', 'living', 'kitchen', 'dining', 'landing', 'bed', 'bath'], PLANS = ['plan0', 'plan1'];
const ROOMS = [['living', 'Living, dining, kitchen', 95.6], ['sofa', 'Sofa view to pool', ''], ['kitchen', 'Kitchen', ''], ['dining', 'Dining', ''], ['hall', 'Hall and stair', 28.5], ['cloak', 'Cloakroom', 4.1], ['landing', 'Studio landing', 32.2], ['bed', 'Bedroom', 44.2], ['bath', 'Bathroom', 23.6], ['balcony', 'Balcony', 18.9], ['deck', 'Roof terrace', 34.7]];
const FACTS = [['Plot', '34 × 30 m'], ['Ground floor', '18.0 × 8.0 m'], ['Upper floor', '15.5 × 9.2 m'], ['Height', '7.0 m'], ['Ceilings', '2.9 m and 2.8 m'], ['Pool', '9.2 × 3.8 m, 1.5 m deep'], ['Glazing', 'Slim aluminium, double glazed'], ['Walls', 'Render, limestone, concrete'], ['Floors', 'Oak planks, limestone'], ['Solar', '10 roof panels'], ['Louvres', '24 turning timber fins']];
const STYLE = {
  r: ['render', [['Chalk', '#f4f1ea'], ['Sand', '#d9c7a8'], ['Clay', '#b9785a'], ['Sage', '#8f9a83'], ['Graphite', '#55585a']]],
  t: ['timber', [['Cedar', '#b98a5e'], ['Pale oak', '#dcc19a'], ['Walnut', '#7d5438'], ['Weathered', '#a7a198'], ['Charred', '#37332f']]],
  s: ['stone', [['Limestone', '#ffffff'], ['Honey', '#f0cf9c'], ['Slate', '#7d848a'], ['Basalt', '#55524f']]],
  f: ['fabric', [['Oat', '#cbbfa9'], ['Snow', '#efece4'], ['Moss', '#76805f'], ['Lake', '#4d6a74'], ['Coal', '#454443']]],
  a: ['accent', [['Rust', '#8d5337'], ['Ochre', '#b8863e'], ['Oxblood', '#6d2422'], ['Forest', '#3f5340'], ['Ink', '#2f3f4c']]],
  k: ['sage', [['Sage', '#6b7164'], ['Porcelain', '#dfdbd0'], ['Midnight', '#26323b'], ['Terracotta', '#96593f']]]
};

(async () => {
  try { await Promise.race([Promise.all(['700 60px Saira', '600 34px Saira'].map(f => document.fonts.load(f))), new Promise(r => setTimeout(r, 2500))]); } catch { }
  let renderer; try { renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' }); } catch { $('step').textContent = 'This browser has 3D graphics (WebGL) turned off, so the house can’t be drawn.'; return; }
  const lite = /[?&]lite/.test(location.search), small = lite || Math.min(innerWidth, innerHeight) < 600; let ratio = Math.min(devicePixelRatio, small ? 1.5 : 1.75);
  renderer.setPixelRatio(ratio); renderer.toneMapping = THREE.AgXToneMapping; renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap; renderer.shadowMap.autoUpdate = false; stage.append(renderer.domElement);
  const cv = renderer.domElement; cv.tabIndex = 0; cv.setAttribute('aria-label', 'Interactive 3D view of the house. Drag to look around, scroll to zoom, tap a door to open it, tap a floor to walk there.');
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(42, 1, .06, 900), ctl = new OrbitControls(cam, cv); ctl.enableDamping = true; ctl.dampingFactor = .07; ctl.enablePan = false;
  await say('Mixing materials'); const M = makeMaterials(small); await loadScans(M, (n, of) => $('step').textContent = `Loading surfaces, ${n} of ${of}`);
  await say('Building the house'); const H = buildHouse(M, scene);
  await say('Planting the garden'); const N = buildGarden(scene, renderer, M, H, small, lite); const T = H.T;
  const S = { mood: 'golden', view: 'front', set: 'land', lamps: 1, outdoor: 1, fire: 1, pool: 1, tv: 0, orbit: 0, tour: 0, water: 1, roof: 1, fine: 1, lift: 0, plan: '' };

  /* picture: contact shading, glow, tone mapping */
  const comp = new EffectComposer(renderer, new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, samples: 4 })), ao = new GTAOPass(scene, cam, 4, 4), bloom = new UnrealBloomPass(new THREE.Vector2(4, 4), .1, .55, 1.35);
  ao.updateGtaoMaterial({ radius: .55, distanceExponent: 1.4, thickness: 1.2, scale: 1.15, samples: small ? 8 : 12, distanceFallOff: 1 }); ao.updatePdMaterial({ lumaPhi: 10, depthPhi: 2, normalPhi: 3, radius: 6, rings: 2, samples: small ? 8 : 12 }); ao.blendIntensity = .95;
  const clear = new Set([...N.soft, H.mirror]); scene.traverse(o => { if (o.isMesh && (o.userData.noAO || o.material.transparent)) clear.add(o); }); // a set: hiding twice would restore as hidden
  { const vis = new Map(); ao.overrideVisibility = () => { clear.forEach(o => { vis.set(o, o.visible); o.visible = false; }); }; ao.restoreVisibility = () => clear.forEach(o => o.visible = vis.get(o)); }
  comp.addPass(new RenderPass(scene, cam)); comp.addPass(ao); comp.addPass(bloom); comp.addPass(new OutputPass());

  /* television */
  const { c: tc, t: tt, m: tm } = H.tv; function drawTV(t) { const c = tc.getContext('2d'), w = 1024, h = 576, g = c.createLinearGradient(0, 0, 0, 360); g.addColorStop(0, '#1f3f66'); g.addColorStop(.7, '#d98d62'); g.addColorStop(1, '#f6cf94'); c.fillStyle = g; c.fillRect(0, 0, w, h); c.fillStyle = '#fff0cf'; c.beginPath(); c.arc(640 - t * 3 % 200, 300, 44, 0, 7); c.fill(); [['#8a5f5c', 300, 60, .004], ['#5a4450', 350, 70, .007], ['#2c2a38', 420, 60, .011]].forEach(([k, y, a, f], i) => { c.fillStyle = k; c.beginPath(); c.moveTo(0, h); for (let x = 0; x <= w; x += 8) { const X = x + t * 14 * (i + 1); c.lineTo(x, y - Math.abs(Math.sin(X * f) + .5 * Math.sin(X * f * 2.3)) * a); } c.lineTo(w, h); c.fill(); }); c.fillStyle = '#ffffffdd'; c.font = '700 40px Saira,Arial'; c.fillText('Highland light', 48, h - 74); c.font = '500 24px Saira,Arial'; c.fillText('Nature film, 4K', 48, h - 40); tt.needsUpdate = true; } drawTV(0);

  /* camera */
  let fly = null, inside = false, vfov = 42, auto = [], walkTo = null, lensOwn = 0; const mm = f => 12 / Math.tan(f * Math.PI / 360), fromMM = m => 2 * Math.atan(12 / m) * 180 / Math.PI;
  const lim = () => { ctl.minDistance = inside ? .001 : 2; ctl.maxDistance = inside ? .05 : 46; ctl.maxPolarAngle = inside ? 2.6 : 1.555; ctl.minPolarAngle = inside ? .5 : .02; ctl.rotateSpeed = inside ? -.42 : .7; ctl.enableZoom = !inside; };
  const fovFor = f => cam.aspect < 1.25 ? Math.min(84, 2 * Math.atan(Math.tan(f * Math.PI / 360) * Math.min(2, 1.25 / cam.aspect)) * 180 / Math.PI) : f;
  const caption = v => { $('cap').children[0].textContent = v ? v[0] : ''; $('cap').children[1].textContent = v ? v[6] : ''; };
  function dress(id) { S.plan = id.startsWith('plan') ? id : ''; H.RF.visible = !S.plan && !!S.roof; H.U.visible = S.plan !== 'plan0'; if (VIEWS[id][4] || S.plan) setLift(0); shade(); }
  function go(id, snap) {
    const v = VIEWS[id], was = S.plan; S.view = id; dress(id); (v[5] || []).forEach(k => T[k].to = 1); const p = new THREE.Vector3(...v[1]), look = new THREE.Vector3(...v[2]), g = look.clone(), wasIn = inside; inside = !!v[4]; walkTo = null; if (inside) { g.copy(p).add(look.clone().sub(p).setLength(.02)); setOrbit(0); } lensOwn = 0; caption(v);
    const from = wasIn ? cam.position.clone().add(cam.getWorldDirection(new THREE.Vector3()).multiplyScalar(4)) : ctl.target.clone(), far = cam.position.distanceTo(p) > 5 && (inside || wasIn) || was !== S.plan;
    if (snap || still || far) { if (!snap && !still) blink(() => place(p, g, look, v[3])); else place(p, g, look, v[3]); } else { fly = { t: 0, p0: cam.position.clone(), g0: from, f0: cam.fov, p, g, look, f: v[3] }; ctl.enabled = false; } ui();
  }
  function place(p, g, look, f) { fly = null; cam.position.copy(p); cam.lookAt(look); ctl.target.copy(g); lim(); ctl.enabled = !S.tour; vfov = f; cam.fov = fovFor(f); cam.updateProjectionMatrix(); ctl.update(); lens(); }
  let bt = 0; function blink(fn) { $('fade').style.opacity = 1; clearTimeout(bt); bt = setTimeout(() => { fn(); $('fade').style.opacity = 0; }, 460); }
  function lens() { const m = Math.round(mm(cam.fov)); $('lens').value = m; $('lensv').textContent = m + ' mm'; }
  function setOrbit(v) { S.orbit = v; ctl.autoRotate = !!v; ctl.autoRotateSpeed = .55; }
  const TOUR = [['front', [2.4, .3, 1.6], [0, 0, 0]], ['entry', [0, 0, 2.6], [0, 0, 0]], ['hall', [.4, 0, .7], [0, 0, 0]], ['living', [-.7, 0, .4], [-.8, 0, 0]], ['kitchen', [.5, 0, .9], [0, 0, 0]], ['dining', [.2, .1, .5], [.8, 0, 0]], ['sofa', [0, 0, -.6], [0, 0, 0]], ['terrace', [-1.2, .1, 1], [0, 0, 0]], ['landing', [.5, 0, -.8], [0, 0, 0]], ['bed', [.3, 0, .9], [.5, 0, 0]], ['bath', [.3, 0, -.6], [0, 0, 0]], ['balcony', [-.9, 0, 0], [0, .4, 0]], ['detail', [-1.4, .15, .7], [0, 0, 0]], ['high', [6, 3, -5], [0, 0, 0]]];
  let ti = 0, tt0 = 0; const tp = new THREE.Vector3(), tl = new THREE.Vector3();
  function tour(v) { S.tour = v; setOrbit(0); if (v) { ti = -1; tt0 = 99; ctl.enabled = false; } else { ctl.enabled = true; const d = cam.getWorldDirection(new THREE.Vector3()); ctl.target.copy(cam.position).add(d.multiplyScalar(inside ? .02 : 12)); lim(); } ui(); }
  function tourStep(dt) { tt0 += dt; const len = 6.5; if (tt0 > len - .45 && $('fade').style.opacity !== '1') $('fade').style.opacity = 1; if (tt0 >= len) { ti = (ti + 1) % TOUR.length; tt0 = 0; const id = TOUR[ti][0], v = VIEWS[id]; S.view = id; inside = !!v[4]; dress(id); (v[5] || []).forEach(k => T[k].to = 1); caption(v); vfov = v[3]; cam.fov = fovFor(vfov); cam.updateProjectionMatrix(); $('fade').style.opacity = 0; ui(); }
    const [id, a, b] = TOUR[ti], v = VIEWS[id], k = 1 - tt0 / len; tp.set(...v[1]).addScaledVector(tl.set(...a), k); cam.position.copy(tp); cam.lookAt(tl.set(...b).multiplyScalar(k).add(tp.set(...v[2]))); }

  /* interface */
  const btn = (id, l) => `<button id="${id}" aria-pressed="false">${l}</button>`, vb = a => a.map(k => btn('v-' + k, VIEWS[k][0])).join('');
  $('views').innerHTML = vb(OUT); $('walks').innerHTML = vb(WALK); $('plans').innerHTML = vb(PLANS) + btn('p-roof', 'Roof off');
  const OPEN = Object.keys(T); $('parts').innerHTML = OPEN.map(k => btn('p-' + k, T[k].label)).join('') + btn('p-all', 'Open everything');
  $('rooms').innerHTML = ROOMS.map(([k, n, a]) => `<button id="v-${k}-r" aria-pressed="false">${n}<span>${a ? a.toFixed(1) + ' m²' : ''}</span></button>`).join(''); $('facts').innerHTML = FACTS.map(([a, b]) => `<dt>${a}</dt><dd>${b}</dd>`).join('');
  $('moods').innerHTML = Object.entries(MOODS).map(([k, m]) => btn('m-' + k, m.name)).join(''); $('sets').innerHTML = [['land', 'Landscape'], ['green', 'Green screen'], ['grey', 'Grey studio']].map(([k, l]) => btn('b-' + k, l)).join('');
  $('systems').innerHTML = [['lamps', 'Room lights'], ['outdoor', 'Garden lights'], ['pool', 'Pool lights'], ['fire', 'Fires'], ['tv', 'Television']].map(([k, l]) => btn('s-' + k, l)).join(''); $('cams').innerHTML = [['tour', 'Play tour'], ['orbit', 'Auto orbit'], ['fine', 'High detail']].map(([k, l]) => btn('s-' + k, l)).join('');
  const pickd = {}; for (const k in STYLE) { pickd[k] = 0; $('sw-' + k).innerHTML = STYLE[k][1].map(([n, c], i) => `<button class="sw" id="c-${k}-${i}" aria-label="${n}" title="${n}" style="--c:${c === '#ffffff' ? '#c9bea9' : c}"></button>`).join(''); }
  const press = (id, v) => $(id)?.setAttribute('aria-pressed', !!v);
  function ui() { for (const k in VIEWS) { press('v-' + k, S.view === k); press('v-' + k + '-r', S.view === k); } for (const k of OPEN) press('p-' + k, T[k].to); const all = OPEN.every(k => T[k].to); press('p-all', all); $('p-all').textContent = all ? 'Close everything' : 'Open everything'; press('p-roof', !S.roof); for (const k of ['lamps', 'outdoor', 'pool', 'fire', 'tv', 'tour', 'orbit', 'fine']) press('s-' + k, S[k]); $('s-tour').textContent = S.tour ? 'Stop tour' : 'Play tour'; for (const k in MOODS) press('m-' + k, S.mood === k); for (const k of ['land', 'green', 'grey']) press('b-' + k, S.set === k); for (const k in STYLE) { STYLE[k][1].forEach((_, i) => press(`c-${k}-${i}`, i === pickd[k])); $('n-' + k).textContent = STYLE[k][1][pickd[k]][0]; } }
  let lightDue = 0; const shade = () => { renderer.shadowMap.needsUpdate = true; };
  function lights() {
    const m = MOODS[S.mood], n = S.mood === 'day' ? .55 : S.mood === 'golden' ? .75 : 1, dark = m.sunI < 1; H.lights.forEach(l => { l.color.set(S.lamps ? '#ffdfbf' : '#eef3f8'); l.intensity = l.userData.i * (S.lamps ? n * (dark ? .8 : 1) : dark ? 0 : .42); }); // with the lamps off by day, a soft fill stands in for bounced daylight
    H.soff.forEach(l => l.intensity = S.outdoor && S.mood !== 'day' ? 7 : 0);
    each(M.bulb, q => q.emissiveIntensity = S.lamps ? 7 : 0); each(M.strip, q => q.emissiveIntensity = S.lamps ? 2.6 : 0); each(M.bulbOut, q => q.emissiveIntensity = S.outdoor ? 6 : 0); M.poolLamp.emissiveIntensity = S.pool ? dark ? 6 : 1.2 : 0;
    N.L.pool.forEach(l => l.intensity = S.pool ? (dark ? 17 : 3) : 0); N.L.path.forEach(l => l.intensity = S.outdoor && S.mood !== 'day' ? 5 : 0); N.fires.forEach(f => f.visible = !!S.fire); tm.color.set(S.tv ? '#ffffff' : '#050505').multiplyScalar(S.tv ? 1.1 : 1); bloom.strength = m.bloom; N.water.material.uniforms.k.value = dark ? (S.pool ? .5 : .08) : 1; lightDue = 2;
  }
  function setBack() { const l = S.set === 'land'; N.W.visible = l; scene.background = l ? null : new THREE.Color(S.set === 'green' ? '#00b140' : '#b9b7b1'); scene.fog = l ? new THREE.Fog(MOODS[S.mood].fog, 60, 420) : null; }
  function setLift(v) { S.lift = v; $('lift').value = v; H.U.position.y = v * 3.8; H.RF.position.y = v * 7; shade(); }
  function act(id) {
    const [k, a, b] = id.split('-'); if (S.tour && k !== 'm' && k !== 'c' && id !== 's-tour' && k !== 's' && k !== 'b') tour(0);
    if (k === 'v') return go(a); if (k === 'p') { if (a === 'all') { const to = OPEN.every(q => T[q].to) ? 0 : 1; OPEN.forEach(q => T[q].to = to); } else if (a === 'roof') { S.roof = !S.roof; H.RF.visible = S.roof && !S.plan; shade(); } else T[a].to = T[a].to ? 0 : 1; }
    if (k === 's') { if (a === 'tour') return tour(S.tour ? 0 : 1); if (a === 'orbit') { if (S.tour) tour(0); if (inside) go('front', true); setOrbit(S.orbit ? 0 : 1); } else { S[a] = S[a] ? 0 : 1; if (a !== 'fine') lights(); } }
    if (k === 'm') { S.mood = a; N.mood(a); S.lamps = a === 'day' ? 0 : 1; S.outdoor = a === 'day' ? 0 : 1; S.pool = a === 'day' ? 0 : 1; S.fire = a === 'day' ? 0 : 1; lights(); setBack(); shade(); } if (k === 'b') { S.set = a; if (inside && a !== 'land') go('front', true); setBack(); }
    if (k === 'c') { pickd[a] = +b; for (const n of a === 'a' ? ['accent', 'knit'] : [STYLE[a][0]]) each(M[n], q => { q.color.set(STYLE[a][1][b][1]); if (q.sheen) q.sheenColor.copy(q.color).multiplyScalar(.7); }); lightDue = 2; } ui();
  }
  $('panel').addEventListener('click', e => { const b = e.target.closest('button[id]'); if (b && /^[vpsmbc]-/.test(b.id)) act(b.id); });
  $('lift').addEventListener('input', e => { const v = +e.target.value; if (inside || S.plan || S.tour) { if (S.tour) tour(0); go('high', true); } const d = v - S.lift; if (!S.tour) { fly = null; ctl.enabled = true; cam.position.add(new THREE.Vector3(5, 7, 7).multiplyScalar(d)); ctl.target.y += 4.6 * d; } setLift(v); }); $('lens').addEventListener('input', e => { fly = null; lensOwn = 1; ctl.enabled = !S.tour; cam.fov = fromMM(+e.target.value); cam.updateProjectionMatrix(); lens(); });
  const tabs = [...document.querySelectorAll('[role=tab]')], tab = id => tabs.forEach(b => { const on = b.id === id; b.setAttribute('aria-selected', on); $(b.getAttribute('aria-controls')).hidden = !on; }); tabs.forEach(b => b.addEventListener('click', () => tab(b.id)));
  const hide = v => { document.body.classList.toggle('clean', v); size(); }; $('hide').addEventListener('click', () => hide(true)); $('show').addEventListener('click', () => hide(false));
  const keys = {}, MOVE = { w: [0, 1], arrowup: [0, 1], s: [0, -1], arrowdown: [0, -1], a: [-1, 0], arrowleft: [-1, 0], d: [1, 0], arrowright: [1, 0] };
  addEventListener('keydown', e => { const k = e.key.toLowerCase(); if (e.target.matches('input') || e.metaKey || e.ctrlKey || e.altKey) return; if (MOVE[k]) { if (inside && !S.tour) { keys[k] = 1; walkTo = null; if (k.startsWith('arrow')) e.preventDefault(); } return; } const n = '12345678'.indexOf(e.key); if (n >= 0) act('v-' + OUT[n]); else if (k === 'h') hide(!document.body.classList.contains('clean')); else if (k === 'o') act('p-all'); else if (k === 'l') act('s-lamps'); else if (k === 't') act('s-tour'); });
  addEventListener('keyup', e => delete keys[e.key.toLowerCase()]); addEventListener('blur', () => { for (const k in keys) delete keys[k]; });

  /* tap: open things, or walk to a spot on the floor */
  const ray = new THREE.Raycaster(), m2 = new THREE.Vector2(); let dn = null, hot = 0; const solidM = []; scene.traverse(o => { if (o.isMesh && !o.isInstancedMesh && !N.soft.includes(o)) solidM.push(o); });
  const shown = o => { for (; o; o = o.parent) if (!o.visible) return false; return true; };
  const pick = e => { const r = cv.getBoundingClientRect(); m2.set((e.clientX - r.left) / r.width * 2 - 1, -(e.clientY - r.top) / r.height * 2 + 1); ray.setFromCamera(m2, cam); let glass = null; for (const h of ray.intersectObjects(solidM, false)) { if (!shown(h.object)) continue; let key = null; for (let o = h.object; o; o = o.parent) if (o.userData.toggle) { key = o.userData.toggle; break; } if (key) return { key }; if (/^glass/.test(h.object.material.name)) continue; return { spot: h.face && h.face.normal.y > .7 ? h.point : null }; } return {}; };
  cv.addEventListener('pointerdown', e => { dn = [e.clientX, e.clientY]; if (S.orbit) { setOrbit(0); ui(); } if (S.tour) tour(0); });
  cv.addEventListener('pointerup', e => { if (!dn || Math.hypot(e.clientX - dn[0], e.clientY - dn[1]) > 6) return dn = null; dn = null; const k = pick(e); if (k.key) act((k.key === 'tv' ? 's-' : 'p-') + k.key); else if (inside && k.spot && Math.abs(k.spot.y - (cam.position.y - EYE)) < 3.6) walkTo = k.spot.clone(); });
  cv.addEventListener('pointermove', e => { if (e.buttons || e.pointerType === 'touch' || performance.now() - hot < 110 || fly || S.tour) return; hot = performance.now(); const { key: k, spot } = pick(e), l = $('tip'); cv.style.cursor = k || inside && spot ? 'pointer' : 'grab'; l.hidden = !k; if (k) { l.textContent = k === 'tv' ? 'Television ' + (S.tv ? 'off' : 'on') : T[k].open ? 'Turn the louvres' : (T[k].to ? k === 'curtains' ? 'Draw back ' : 'Close ' : k === 'curtains' ? 'Draw ' : 'Open ') + T[k].label.toLowerCase(); l.style.transform = `translate(${Math.min(e.clientX + 14, innerWidth - 190)}px,${e.clientY + 14}px)`; } });
  cv.addEventListener('pointerleave', () => $('tip').hidden = true); cv.addEventListener('wheel', e => { if (inside && !fly && !S.tour) { e.preventDefault(); cam.fov = Math.max(24, Math.min(90, cam.fov + e.deltaY * .03)); cam.updateProjectionMatrix(); lens(); } }, { passive: false });

  /* walking */
  const DOORS = { front: [-6.75, 3.4, 0], slider: [4.6, 3.4, 0], cloak: [-5.7, -2.4, 0], bath: [-3.2, -3.1, 1], balcony: [1.8, 3.25, 1], deckdoor: [4.93, .5, 1], gate: [-6.7, 17.7, 0] }, fw = new THREE.Vector3(), RAD = .2;
  const blocked = (x, z, y) => { const l = y > 2 ? 1 : 0; if (Math.abs(x) > 16.2 || z < -11.2 || z > 19.3 && 1) return true; for (const s of H.solid) if (s[0] === l && x > s[1] - RAD && x < s[2] + RAD && z > s[3] - RAD && z < s[4] + RAD) return true; return false; };
  function step1(dx, dz) { const p = cam.position, y = p.y - EYE; let ok = false; for (const [a, b] of [[dx, dz], [dx, 0], [0, dz]]) { if (!a && !b) continue; const x = p.x + a, z = p.z + b; const free = !blocked(x, z, y) || blocked(p.x, p.z, y); if (free && H.ground(x, z, y) > y - 1.2) { p.x = x; p.z = z; ctl.target.x += a; ctl.target.z += b; ok = true; break; } } return ok; }
  function walk(dt) {
    if (!inside || fly || S.tour) return; let mx = 0, mz = 0; cam.getWorldDirection(fw); fw.y = 0; fw.normalize(); for (const k in keys) { const [r, f] = MOVE[k]; mx += fw.x * f - fw.z * r; mz += fw.z * f + fw.x * r; } let l = Math.hypot(mx, mz), v = 2.6 * dt;
    if (!l && walkTo) { mx = walkTo.x - cam.position.x; mz = walkTo.z - cam.position.z; l = Math.hypot(mx, mz); if (l < .12) { walkTo = null; l = 0; } else v = Math.min(v, l); }
    if (l) { const n = Math.ceil(v / .05); let ok = true; for (let i = 0; i < n && ok; i++) ok = step1(mx / l * v / n, mz / l * v / n); if (!ok) walkTo = null; if (S.view) { S.view = ''; caption(null); ui(); } }
    const p = cam.position, g = H.ground(p.x, p.z, p.y - EYE), dy = (g + EYE - p.y) * Math.min(1, dt * 9); if (Math.abs(dy) > .0004 && S.view !== 'sofa') { p.y += dy; ctl.target.y += dy; }
    if (l) for (const k in DOORS) { const [x, z, f] = DOORS[k], d = Math.hypot(p.x - x, p.z - z), here = (p.y - EYE > 2 ? 1 : 0) === f; if (here && d < 2 && !T[k].to) { T[k].to = 1; auto.push(k); ui(); } else if (auto.includes(k) && (d > 3.4 || !here)) { T[k].to = 0; auto = auto.filter(q => q !== k); ui(); } }
  }

  const shift = () => { const w = stage.clientWidth, h = stage.clientHeight; if (innerWidth > 860 && !document.body.classList.contains('clean')) cam.setViewOffset(w, h, 158, 0, w, h); else cam.clearViewOffset(); };
  function size() { const w = stage.clientWidth, h = stage.clientHeight; if (!w || !h) return; renderer.setPixelRatio(ratio); renderer.setSize(w, h); comp.setPixelRatio(ratio); comp.setSize(w, h); cam.aspect = w / h; if (!fly && !lensOwn) cam.fov = fovFor(vfov); shift(); cam.updateProjectionMatrix(); } const ro = new ResizeObserver(size); ro.observe(stage);
  await say('Lighting the rooms'); for (const k in T) T[k].pose(T[k].cur); size(); N.mood(S.mood); lights(); setBack(); scene.updateMatrixWorld(true); shade();
  let ex = 1, t0 = 0, frames = 0, slow = 0; const L0 = new THREE.Vector3();
  function step(dt) {
    t0 += dt; if (!still) M.wet.value = t0; N.water.material.uniforms.uT.value = M.wet.value; for (const k in T) { const o = T[k], d = o.to - o.cur; if (Math.abs(d) > .0005) { o.vel = (o.vel || 0) + (d * 14 - (o.vel || 0) * 7) * dt; o.cur = still ? o.to : Math.max(0, Math.min(1.01, o.cur + o.vel * dt)); o.pose(o.cur); shade(); } else if (o.vel) { o.cur = o.to; o.vel = 0; o.pose(o.cur); if (k === 'curtains' || k === 'louvres') lightDue = 2; } }
    if (S.fire) { const f = 1 + Math.sin(t0 * 11) * .08 + Math.sin(t0 * 17.3) * .07, d = MOODS[S.mood].sunI < 1 ? 1 : .5; N.L.pit.intensity = 12 * f * d; N.L.hearth.intensity = 5 * f * d; } else N.L.pit.intensity = N.L.hearth.intensity = 0;
    if (S.tv && frames % 3 === 0) drawTV(t0); if (S.tour) tourStep(dt); walk(dt);
    if (fly) { fly.t = Math.min(1, fly.t + dt / 1.7); const e = fly.t < .5 ? 4 * fly.t ** 3 : 1 - (2 - 2 * fly.t) ** 3 / 2; cam.position.lerpVectors(fly.p0, fly.p, e); L0.lerpVectors(fly.g0, fly.look, e); if (!inside) { const a = Math.hypot(fly.p0.x, fly.p0.z), b = Math.hypot(fly.p.x, fly.p.z), r = Math.hypot(cam.position.x, cam.position.z), w = a + (b - a) * e; if (r > .1 && a > 6 && b > 6) { cam.position.x *= w / r; cam.position.z *= w / r; } cam.position.y = Math.max(.7, cam.position.y); } cam.lookAt(L0); cam.fov = fly.f0 + (fovFor(fly.f) - fly.f0) * e; cam.updateProjectionMatrix(); if (fly.t === 1) place(fly.p, fly.g, fly.look, fly.f); } else if (!S.tour) ctl.update(dt);
    const p = cam.position, isIn = p.x > -10.3 && p.x < 8.9 && p.z > -4.4 && p.z < 3.3 && (p.y < 3.4 || p.x < 4.9) && p.y < 6.6, m = MOODS[S.mood], want = m.exp * (isIn ? m.inn : S.plan ? 1.1 : 1); ex += (want - ex) * (frames < 2 ? 1 : Math.min(1, dt * 2.6)); renderer.toneMappingExposure = ex;
    N.water.skip = isIn && p.y > 3.4 && p.z < 1; H.mirror.near = isIn && p.y > 3.6 && p.x < -.9 && p.x > -5.3; H.mirror.visible = true; if (lightDue && !--lightDue) { renderer.shadowMap.needsUpdate = true; scene.updateMatrixWorld(true); N.probe(); shade(); }
    // the green screen is drawn without tone mapping passes, so it keys as one flat colour
    if (S.fine && S.set !== 'green') { ao.enabled = S.fine; comp.render(dt); } else renderer.render(scene, cam); frames++;
  }
  go('front', true); lightDue = 1; step(.016); step(.016); load.classList.add('done'); setTimeout(() => load.remove(), 700); ui(); tab('tab-look');
  const ck = new THREE.Clock(); window.solen = { S, T, H, N, M, scene, cam, ctl, act, go, step, renderer, comp, ao, THREE };
  if (!/[?&]manual/.test(location.search)) renderer.setAnimationLoop(() => { const raw = ck.getDelta(); if (raw > .042 && raw < .5 && frames > 40) { if (++slow > 45) { slow = 0; if (ratio > 1) { ratio = Math.max(1, ratio * .8); size(); } else if (S.fine) { S.fine = 0; ui(); } else if (ratio > .75) { ratio *= .85; size(); } } } else slow = Math.max(0, slow - .5); step(Math.min(raw, .05)); });
})().catch(e => { console.error(e); $('step').textContent = 'The house could not be built in this browser: ' + e.message; });
