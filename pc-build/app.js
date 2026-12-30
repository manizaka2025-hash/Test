/* Camera, gestures, x-ray focus and UI. Model lives in model.js, wording in data.js. */
{
const $ = i => document.getElementById(i), stage = $('stage'), body = document.body;
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const clamp = (v, a, b) => Math.min(b, Math.max(a, v)), mix = (a, b, t) => a + (b - a) * t;
const ease = t => t < .5 ? 4 * t * t * t : 1 - (-2 * t + 2) ** 3 / 2;

let gl;
try { gl = new T.WebGLRenderer({ canvas: stage, antialias: true, alpha: true }); }
catch (e) { $('load').textContent = 'This browser has 3D graphics turned off, so the model cannot be drawn. Try another browser or turn on hardware acceleration.'; throw e; }
gl.setPixelRatio(Math.min(devicePixelRatio, 2)); gl.outputEncoding = T.sRGBEncoding; gl.toneMapping = T.NoToneMapping; // toned in the finishing pass below
gl.shadowMap.enabled = true; gl.shadowMap.type = T.PCFSoftShadowMap; gl.shadowMap.autoUpdate = false;
const scene = new T.Scene(), cam = new T.PerspectiveCamera(30, 1, 5, 900); scene.add(root);

/* softbox studio for reflections */
{
  const s = new T.Scene(), panel = (w, h, x, y, z, v) => { const m = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({ color: new T.Color(v, v, v), side: T.DoubleSide })); m.position.set(x, y, z); m.lookAt(0, 0, 0); s.add(m); };
  s.add(new T.Mesh(new T.SphereGeometry(50, 16, 12), new T.MeshBasicMaterial({ color: 0x2c2d30, side: T.BackSide })));
  panel(30, 12, 0, 24, 10, 8); panel(5, 30, 26, 6, 14, 11); panel(5, 30, -26, 4, 12, 7); panel(3, 24, 9, 8, 30, 5); panel(16, 14, 8, 10, -28, 5); panel(50, 50, 0, -22, 0, .12);
  const g = new T.PMREMGenerator(gl); scene.environment = g.fromScene(s, .03).texture;
}
const key = new T.DirectionalLight(0xffffff, 1.7); key.position.set(34, 88, 74); key.castShadow = true; key.shadow.mapSize.set(2048, 2048);
Object.assign(key.shadow.camera, { left: -70, right: 70, top: 78, bottom: -62, near: 10, far: 260 }); key.shadow.bias = -.0006; key.shadow.normalBias = .08; key.target.position.set(0, 22, 0);
const fill = new T.DirectionalLight(0xffffff, .55); fill.position.set(-50, 30, 80);
const glow = [new T.PointLight(0xff3d8b, 0, 34, 2), new T.PointLight(0x35c8ff, 0, 34, 2)]; glow[0].position.set(11, 34, 3); glow[1].position.set(11, 17, 3);
scene.add(key, key.target, fill, new T.HemisphereLight(0xffffff, 0x777777, .5), ...glow);
const floor = new T.Mesh(new T.CircleGeometry(260, 48), new T.ShadowMaterial({ opacity: .26 })); floor.rotation.x = -PI / 2; floor.position.y = -1.62; floor.receiveShadow = true; scene.add(floor);

/* ---------- finishing pass: contact shading from depth, then film tone curve ----------
   The canvas stays transparent, so the backdrop (and chroma green) is an untouched flat colour. */
const post = (() => { // bare floor is skipped: its shadow already grounds the case
  if (!gl.capabilities.isWebGL2) { gl.toneMapping = T.ACESFilmicToneMapping; return null; }
  const full = new T.WebGLRenderTarget(4, 4, { type: T.HalfFloatType, samples: 4 }); full.depthTexture = new T.DepthTexture(4, 4, T.UnsignedIntType);
  const half = new T.WebGLRenderTarget(4, 4, { minFilter: T.LinearFilter, depthBuffer: false });
  const vs = 'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}', quad = new T.Mesh(new T.PlaneGeometry(2, 2)), qs = new T.Scene(), qc = new T.Camera(); quad.frustumCulled = false; qs.add(quad);
  const U = { d: { value: full.depthTexture }, c: { value: full.texture }, a: { value: half.texture }, inv: { value: cam.projectionMatrixInverse }, prj: { value: cam.projectionMatrix }, px: { value: new T.Vector2() }, k: { value: 1 } };
  const ao = new T.ShaderMaterial({ uniforms: U, vertexShader: vs, depthTest: false, depthWrite: false, fragmentShader: `
    varying vec2 v; uniform sampler2D d,c; uniform mat4 inv,prj; uniform vec2 px;
    vec3 P(vec2 u){vec4 p=inv*vec4(vec3(u,texture2D(d,u).x)*2.-1.,1.);return p.xyz/p.w;}
    void main(){ if(texture2D(d,v).x>=1.){gl_FragColor=vec4(1.);return;}
      if(texture2D(c,v).a<.5){gl_FragColor=vec4(1.);return;} vec3 p=P(v),r=P(v+vec2(px.x,0.))-p,l=p-P(v-vec2(px.x,0.)),t=P(v+vec2(0.,px.y))-p,b=p-P(v-vec2(0.,px.y));
      vec3 n=normalize(cross(abs(r.z)<abs(l.z)?r:l,abs(t.z)<abs(b.z)?t:b));
      float a=6.2831*fract(52.9829*fract(dot(gl_FragCoord.xy,vec2(.06711,.00583)))),o=0.;
      for(int i=0;i<18;i++){ float f=(float(i)+.5)/18.,w=mix(.25,7.,f*f),q=a+float(i)*2.39996; vec2 s=vec2(cos(q),sin(q))*w*vec2(prj[0][0],prj[1][1])*.5/-p.z;
        vec3 e=P(v+s)-p; float z=dot(e,e); o+=max(0.,dot(e,n)-.05-.0012*-p.z)/(z+.05)*w*smoothstep(90.,20.,z); }
      gl_FragColor=vec4(vec3(clamp(1.-o/18.*2.1,0.,1.)),1.); }` });
  const out = new T.ShaderMaterial({ uniforms: U, vertexShader: vs, depthTest: false, depthWrite: false, blending: T.NoBlending, fragmentShader: `
    varying vec2 v; uniform sampler2D c,a,d; uniform vec2 px; uniform float k;
    vec3 fit(vec3 x){ x=mat3(.59719,.076,.0284,.35458,.90834,.13383,.04823,.01566,.83777)*(x*1.95); x=(x*(x+.0245786)-.000090537)/(x*(.983729*x+.432951)+.238081); return clamp(mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602)*x,0.,1.); }
    void main(){ vec4 t=texture2D(c,v); float s=0.; for(int i=-1;i<3;i++)for(int j=-1;j<3;j++) s+=texture2D(a,v+(vec2(float(i),float(j))-.5)*px*2.).x; s=mix(1.,s/16.,k);
      vec3 l=t.a>0.?t.rgb/t.a:vec3(0.); l=fit(l*mix(s,1.,smoothstep(1.,3.,max(l.r,max(l.g,l.b))))); l=mix(l*12.92,1.055*pow(max(l,vec3(1e-5)),vec3(1./2.4))-.055,step(.0031308,l));
      float g=1.-(1.-t.a)*mix(1.,s,.75); gl_FragColor=vec4(l*t.a,g); }` });
  return { on: true, U, size() { const s = gl.getDrawingBufferSize(new T.Vector2()); full.setSize(s.x, s.y); half.setSize(s.x >> 1, s.y >> 1); U.px.value.set(1 / s.x, 1 / s.y); },
    draw() { gl.setRenderTarget(full); gl.clear(); gl.render(scene, cam); if (U.k.value > .01) { quad.material = ao; gl.setRenderTarget(half); gl.render(qs, qc); } quad.material = out; gl.setRenderTarget(null); gl.render(qs, qc); } };
})();

/* ---------- state ---------- */
const st = { sel: null, ghost: .12, wires: true, door: 0, power: !calm, turn: false };
let ex = 0, exGoal = 0, door = 0, posed = 1;
const home = new T.Vector3(0, 21, 0), view = { th: .62, ph: 1.24, zoom: 1 }, goal = { th: .62, ph: 1.24, zoom: 1 }, pan = new T.Vector3(), panGoal = new T.Vector3(), tgt = home.clone(), focus = home.clone();
let rad = 31, inset = { l: 0, r: 0, t: 0, b: 0 }, insNow = null;
const VIEWS = { 'Glass side': [.0, 1.5], 'Three-quarter': [.62, 1.24], Front: [PI / 2, 1.48], 'Cable side': [PI - .5, 1.35], Rear: [-PI / 2 + .25, 1.4] };

/* ---------- pose: door, staged explode, dragged parts ---------- */
function pose() {
  for (const p of order) {
    const t = ease(clamp((ex - p.when[0]) / (p.when[1] - p.when[0]), 0, 1));
    p.off.copy(p.move).multiplyScalar(t).add(p.drag); p.group.position.copy(p.cable ? _v.set(0, 0, 0) : p.off);
  }
  parts.door.hinge.rotation.y = -door * 2.0 * (1 - ease(clamp(ex / .4, 0, 1)));
  layCables(ease(clamp((ex - .2) / .7, 0, 1)));
  gl.shadowMap.needsUpdate = true;
}

/* ---------- x-ray ---------- */
function setGoals() {
  const lit = new Set([st.sel]); if (st.sel && st.wires) INFO[st.sel].l.forEach(l => l[3] && lit.add(l[3]));
  for (const p of order) p.goal = !st.sel || lit.has(p.id) ? 1 : st.ghost;
  posed = 1;
}
function applyAlpha(p) {
  const a = p.alpha, solid = a > .995;
  p.group.visible = a > .004;
  for (const n in p.mats) { const m = p.mats[n], o = m.userData.o, tr = !solid || M[n].transparent;
    if (m.transparent !== tr) { m.transparent = tr; m.needsUpdate = true; }
    m.opacity = o * a; if (m.userData.cut) m.alphaTest = m.userData.cut * a; m.depthWrite = !M[n].transparent; }
  p.pre.forEach(d => d.visible = !solid); p.meshes.forEach(m => m.castShadow = m.userData.cast && a > .5);
  gl.shadowMap.needsUpdate = true;
}
const dist = new Map();
function sortGhosts() { // far ghosts first; each part: depth twin, then skin
  for (const p of order) dist.set(p, _v.copy(p.center).add(p.cable ? tgt.clone().multiplyScalar(0) : p.off).distanceToSquared(cam.position) + (p.shell ? -1 : 0));
  [...order].sort((a, b) => dist.get(b) - dist.get(a)).forEach((p, i) => { p.pre.forEach(d => d.renderOrder = i * 3 + 1); p.meshes.forEach(m => m.renderOrder = i * 3 + 2); });
}

/* ---------- UI ---------- */
$('list').innerHTML = LIST.map(([t, ids]) => `<h2>${t}</h2>` + ids.map(i => `<button data-p="${i}">${INFO[i].n}</button>`).join('')).join('');
$('views').innerHTML = Object.keys(VIEWS).map(v => `<button data-v="${v}">${v}</button>`).join('');
const say = t => { $('say').textContent = t; };
function select(id, quiet) {
  if (id === st.sel) { if (!quiet) return; }
  st.sel = id; setGoals(); body.classList.toggle('picked', !!id);
  document.querySelectorAll('[data-p]').forEach(b => b.setAttribute('aria-pressed', b.dataset.p === id));
  if (id) {
    const f = INFO[id]; $('pn').textContent = f.n; $('ps').textContent = f.s; $('pd').textContent = f.d;
    $('links').innerHTML = f.l.map((l, i) => `<li><button data-l="${i}"><b>${i + 1}</b><span>${l[0]}<small>${l[3] && l[3] !== id ? 'Follow the ' + INFO[l[3]].n.toLowerCase().replace('cpu', 'CPU').replace('i/o', 'I/O') : 'Show ' + INFO[l[1]].n}</small></span></button></li>`).join('');
    $('facts').innerHTML = f.f.map(([a, b]) => `<div><dt>${a}</dt><dd>${b}</dd></div>`).join('');
    $('pins').innerHTML = f.l.map((l, i) => `<button data-l="${i}" aria-label="${l[0]}"><b>${i + 1}</b><span>${l[0]}</span></button>`).join('');
    $('info').scrollTop = 0; const b = $('list').querySelector(`[data-p="${id}"]`);
    if (b) { const L = $('list'); L.scrollTo({ left: b.offsetLeft - L.clientWidth / 2 + b.offsetWidth / 2, top: b.offsetTop - L.clientHeight / 2, behavior: calm ? 'auto' : 'smooth' }); }
    say(f.n + ' selected');
  } else $('pins').innerHTML = '';
  goal.zoom = 1; panGoal.set(0, 0, 0); measure();
}
function follow(i) { const l = INFO[st.sel].l[i]; select(l[3] && l[3] !== st.sel ? l[3] : l[1]); }
function setEx(v) { exGoal = clamp(v, 0, 1); $('ex').value = Math.round(exGoal * 100); $('exb').textContent = exGoal > .5 ? 'Assemble' : 'Explode'; }
function snapEx(v) { setEx(v); if (v === 0) order.forEach(p => p.home = 1); }
function setDoor(v) { st.door = v; $('door').textContent = v ? 'Close door' : 'Open door'; $('door').setAttribute('aria-pressed', !!v); if (v && ex > .02) snapEx(0); posed = 1; }
function setPower(v) { st.power = v; $('power').setAttribute('aria-pressed', v); $('power').textContent = v ? 'Power off' : 'Power on'; }
function setTurn(v) { st.turn = v; $('turn').setAttribute('aria-pressed', v); }
function setGhost(v) { st.ghost = v; $('gv').textContent = Math.round(v * 100) + '%'; $('ghost').value = Math.round(v * 100); setGoals(); }
function setClean(v) { body.classList.toggle('clean', v); measure(); }
function setBack(v) { body.dataset.back = v; document.querySelectorAll('[data-b]').forEach(b => b.setAttribute('aria-pressed', b.dataset.b === v)); }
function goView(n) { const [a, b] = VIEWS[n]; goal.th = a + Math.round((view.th - a) / 2 / PI) * 2 * PI; goal.ph = b; goal.zoom = 1; panGoal.set(0, 0, 0); setTurn(false); }

addEventListener('click', e => {
  const b = e.target.closest('button'); if (!b) return; const d = b.dataset;
  if (d.p) select(d.p === st.sel ? null : d.p); else if (d.l) follow(+d.l); else if (d.v) { goView(d.v); $('more').open = false; } else if (d.b) setBack(d.b);
});
$('close').onclick = () => select(null); $('door').onclick = () => setDoor(st.door ? 0 : 1); $('exb').onclick = () => snapEx(exGoal > .5 ? 0 : 1);
$('ex').oninput = e => { setEx(e.target.value / 100); if (exGoal === 0) snapEx(0); }; $('power').onclick = () => setPower(!st.power); $('turn').onclick = () => setTurn(!st.turn);
$('ghost').oninput = e => setGhost(e.target.value / 100); $('wires').onchange = e => { st.wires = e.target.checked; setGoals(); };
$('hide').onclick = () => { $('more').open = false; setClean(true); say('Controls hidden. Tap empty space or press H to bring them back.'); };
$('put').onclick = () => { order.forEach(p => p.home = 1); posed = 1; };
addEventListener('keydown', e => {
  if (e.metaKey || e.ctrlKey || e.altKey) return; const k = e.key.toLowerCase(), inField = e.target.matches('input');
  if (k === 'escape') { if ($('more').open) $('more').open = false; else if (body.classList.contains('clean')) setClean(false); else select(null); }
  else if (k === 'e') snapEx(exGoal > .5 ? 0 : 1); else if (k === 'd') setDoor(st.door ? 0 : 1); else if (k === 'p') setPower(!st.power); else if (k === 'h') setClean(!body.classList.contains('clean')); else if (k === 't') setTurn(!st.turn);
  else if (!inField && k.startsWith('arrow') && !e.target.closest('#list')) { if (k === 'arrowleft') goal.th -= .2; if (k === 'arrowright') goal.th += .2; if (k === 'arrowup') goal.ph = clamp(goal.ph - .15, .12, 2.5); if (k === 'arrowdown') goal.ph = clamp(goal.ph + .15, .12, 2.5); e.preventDefault(); }
});

/* keep the model centred in whatever space the panels leave free */
function measure() {
  const W = innerWidth, H = innerHeight, clean = body.classList.contains('clean'), i = inset = { l: 0, r: 0, t: 0, b: 0 }; if (clean) return;
  const L = $('list').getBoundingClientRect(), I = $('info').getBoundingClientRect(), B = $('bar').getBoundingClientRect();
  if (W >= 900) { i.l = L.right; if (st.sel) i.r = W - I.left; i.t = 16; i.b = H - B.top; } else { i.t = $('head').getBoundingClientRect().bottom; i.b = H - (st.sel ? I.top : L.top); }
}
function resize() { gl.setSize(innerWidth, innerHeight, false); if (post) post.size(); cam.aspect = innerWidth / innerHeight; measure(); }
addEventListener('resize', resize); const boxes = new ResizeObserver(measure); ['info', 'bar', 'list'].forEach(i => boxes.observe($(i)));

/* ---------- picking ---------- */
const ray = new T.Raycaster(), ndc = new T.Vector2();
function pick(x, y) {
  ndc.set(x / innerWidth * 2 - 1, 1 - y / innerHeight * 2); ray.setFromCamera(ndc, cam);
  const hits = ray.intersectObject(root, true).filter(h => h.object.userData.part && h.object.userData.part.alpha > .004); if (!hits.length) return null;
  const part = h => h.object.userData.part, first = hits[0];
  if (st.sel && st.ghost < .6) { const inner = hits.find(h => !part(h).shell); if (inner) return inner; } // tap what you can see through the ghosted shell
  if (first.object.material.userData.name === 'glass') { const n = hits.find(h => part(h).id !== 'door'); if (n && part(n).id !== 'case') return n; }
  return first;
}

/* ---------- gestures: 1 finger orbit, 2 zoom + pan, 3 explode, hold + drag moves a part ---------- */
const pts = new Map(); let mode = null, last = null, start = null, hold = 0, grab = null, moved = 0;
const mid = () => { let x = 0, y = 0; pts.forEach(p => { x += p.x; y += p.y; }); x /= pts.size; y /= pts.size; let d = 0; pts.forEach(p => d += Math.hypot(p.x - x, p.y - y)); return { x, y, d: Math.max(12, d / pts.size) }; };
const plane = new T.Plane(), hitP = new T.Vector3(), dir = new T.Vector3();
function planeAt(x, y, out) { ndc.set(x / innerWidth * 2 - 1, 1 - y / innerHeight * 2); ray.setFromCamera(ndc, cam); return ray.ray.intersectPlane(plane, out); }
function drop() { clearTimeout(hold); grab = null; stage.classList.remove('grab'); }
stage.addEventListener('pointerdown', e => {
  $('more').open = false; try { stage.setPointerCapture(e.pointerId); } catch (_) {}
  pts.set(e.pointerId, { x: e.clientX, y: e.clientY }); const n = pts.size; drop();
  if (n === 1) {
    mode = e.button === 2 || e.shiftKey ? 'pan' : 'orbit'; moved = 0; start = { x: e.clientX, y: e.clientY, t: e.timeStamp };
    if (mode === 'orbit') hold = setTimeout(() => {
      const h = pick(start.x, start.y); if (!h || pts.size !== 1 || moved > 8) return; const p = h.object.userData.part; if (p.cable || p.id === 'case') return;
      cam.getWorldDirection(dir); plane.setFromNormalAndCoplanarPoint(dir, h.point); grab = { p, from: h.point.clone(), drag: p.drag.clone() }; p.home = 0; mode = 'part'; stage.classList.add('grab'); navigator.vibrate && navigator.vibrate(12); say('Holding ' + INFO[p.id].n);
    }, 320);
  } else { mode = n === 2 ? 'zoom' : 'explode'; moved = 99; if (n >= 3) body.classList.add('three'); }
  last = mid();
});
stage.addEventListener('pointermove', e => {
  if (!pts.has(e.pointerId)) return; pts.set(e.pointerId, { x: e.clientX, y: e.clientY }); const m = mid(), dx = m.x - last.x, dy = m.y - last.y;
  if (start && pts.size === 1) moved = Math.max(moved, Math.hypot(e.clientX - start.x, e.clientY - start.y)); if (moved > 8 && mode !== 'part') clearTimeout(hold);
  if (mode === 'orbit' && moved > 5) { goal.th -= dx * .0075; goal.ph = clamp(goal.ph - dy * .0065, .12, 2.5); if (st.turn) setTurn(false); }
  if (mode === 'part' && grab && planeAt(m.x, m.y, hitP)) { grab.p.drag.copy(grab.drag).add(hitP).sub(grab.from); posed = 1; body.classList.add('moved'); }
  if (mode === 'zoom') { goal.zoom = clamp(goal.zoom * m.d / last.d, .35, 6); shift(dx, dy); }
  if (mode === 'pan') shift(dx, dy);
  if (mode === 'explode') { setEx(exGoal + Math.log(m.d / last.d) * .95); goal.th -= dx * .004; }
  last = m;
});
function shift(dx, dy) { const s = 2 * cam.position.distanceTo(tgt) * Math.tan(cam.fov * PI / 360) / innerHeight, e = cam.matrixWorld.elements; panGoal.x -= (e[0] * dx - e[4] * dy) * s; panGoal.y -= (e[1] * dx - e[5] * dy) * s; panGoal.z -= (e[2] * dx - e[6] * dy) * s; panGoal.clampLength(0, 90); }
function up(e) {
  if (!pts.delete(e.pointerId)) return;
  if ((mode === 'orbit' || mode === 'part') && moved < 8 && e.type === 'pointerup' && e.timeStamp - start.t < 450) { const h = pick(e.clientX, e.clientY); if (body.classList.contains('clean') && !h) setClean(false); else select(h ? h.object.userData.part.id : null); }
  if (mode === 'explode' && (exGoal < .06 || exGoal > .94)) exGoal < .5 ? snapEx(0) : setEx(1);
  drop(); if (pts.size) { last = mid(); if (mode !== 'zoom' || pts.size !== 2) mode = 'rest'; } else { mode = null; body.classList.remove('three'); }
}
stage.addEventListener('pointerup', up); stage.addEventListener('pointercancel', up);
stage.addEventListener('contextmenu', e => e.preventDefault());
stage.addEventListener('wheel', e => { e.preventDefault(); const d = (Math.abs(e.deltaY) > Math.abs(e.deltaX) ? e.deltaY : e.deltaX) * (e.deltaMode ? 18 : 1); if (e.shiftKey) setEx(exGoal + clamp(d, -80, 80) * -.0012); else goal.zoom = clamp(goal.zoom * Math.exp(-d * (e.ctrlKey ? .01 : .0014)), .35, 6); }, { passive: false });
for (const t of ['gesturestart', 'gesturechange', 'touchmove']) document.addEventListener(t, e => { if (t !== 'touchmove' || e.target === stage) e.preventDefault(); }, { passive: false });

/* ---------- frame ---------- */
const box = new T.Box3(), bb = new T.Box3(), pin = new T.Vector3(); let prev = performance.now(), spin = 0, hueT = 0, sorted = 0;
function wantedView() {
  if (st.sel) { const p = parts[st.sel]; focus.copy(p.center).add(p.cable ? _v.set(0, 0, 0) : p.off); if (p.cable) { p.runs[0].geo.computeBoundingBox(); p.runs[0].geo.boundingBox.getCenter(focus); } const leads = p.cable || INFO[st.sel].l.some(l => l[3]); return clamp(p.radius * 1.9, leads ? 29 : 20, 33) * (1 + ex * .45); }
  const o = door * (1 - ex); focus.set(mix(0, 1, ex) - o * 9, mix(21, 14, ex), mix(0, 12, ex)); return mix(31 + o * 6, 57, ease(ex));
}
/* keep it smooth: step resolution, then contact shading, down on slower phones */
let aoOn = 1, slowT = 0, seen = 0, ratio = Math.min(devicePixelRatio, 2);
function tune(dt) { if (++seen < 40 || calm) return; slowT = slowT * .97 + dt * .03; if (seen % 45 || slowT < .03) return; if (ratio > 1.1) { ratio = Math.max(1, ratio - .35); gl.setPixelRatio(ratio); resize(); } else aoOn = 0; slowT = .016; }
function frame(now) {
  requestAnimationFrame(frame); const dt = Math.min(.05, (now - prev) / 1000); prev = now; if (document.hidden) return;
  const k = calm ? 1 : 1 - Math.exp(-dt * 7), slow = calm ? 1 : 1 - Math.exp(-dt * 4.2);
  /* pose */
  if (Math.abs(exGoal - ex) > .0004) { ex = calm ? exGoal : ex + clamp((exGoal - ex) * (1 - Math.exp(-dt * 5)), -dt * .75, dt * .75); posed = 1; } else if (ex !== exGoal) { ex = exGoal; posed = 1; }
  if (Math.abs(st.door - door) > .0005) { door += (st.door - door) * slow; posed = 1; }
  for (const p of order) if (p.home) { p.drag.multiplyScalar(1 - k); posed = 1; if (p.drag.lengthSq() < 1e-4) { p.drag.set(0, 0, 0); p.home = 0; if (!order.some(q => q.home || q.drag.lengthSq())) body.classList.remove('moved'); } }
  if (posed) { pose(); posed = 0; }
  const e = ease(ex); root.position.y = 27 * e + (calm ? 0 : Math.sin(now / 1100) * .5 * e); // lift off the floor and hover
  for (const p of order) if (p.alpha !== p.goal) { p.alpha = Math.abs(p.alpha - p.goal) < .004 ? p.goal : mix(p.alpha, p.goal, k); applyAlpha(p); }
  /* power */
  spin += ((st.power ? 1 : 0) - spin) * (calm ? 1 : 1 - Math.exp(-dt * 1.6)); hueT += dt;
  for (const s of spinners) if (!calm) s.rotation.z += s.userData.led ? dt * .9 * spin : -dt * 11 * spin;
  leds.forEach(m => m.color.setScalar(mix(.22, 1, spin))); parts.fan1.mats.frost && ['fan1', 'fan2', 'fan3'].forEach((f, i) => { const m = parts[f].mats.frost; m.emissive.setHSL((hueT * .06 + i * .13) % 1, .9, .55); m.emissiveIntensity = .5 * spin; });
  glow.forEach((g, i) => { g.color.setHSL((hueT * .06 + i * .22 + .85) % 1, .85, .6); g.intensity = 1.5 * spin * (1 - e); });
  /* camera */
  if (st.turn) goal.th += dt * .35;
  view.th = mix(view.th, goal.th, k * .95); view.ph = mix(view.ph, goal.ph, k * .95); view.zoom = mix(view.zoom, goal.zoom, k);
  const want = wantedView(); focus.y += root.position.y; rad = mix(rad, want, slow); tgt.lerp(focus, slow); pan.lerp(panGoal, k);
  const W = innerWidth, H = innerHeight; insNow = insNow || { ...inset }; for (const q in inset) insNow[q] = mix(insNow[q], inset[q], slow);
  const fw = Math.max(160, W - insNow.l - insNow.r), fh = Math.max(140, H - insNow.t - insNow.b), half = Math.tan(cam.fov * PI / 360), d = rad / half / (Math.min(fw * mix(1.12, .84, ex), fh) / H) / view.zoom;
  const sp = Math.sin(view.ph); cam.position.set(sp * Math.sin(view.th), Math.cos(view.ph), sp * Math.cos(view.th)).multiplyScalar(d).add(tgt).add(pan); cam.lookAt(_v.copy(tgt).add(pan));
  cam.near = Math.max(4, d - 125); cam.far = d + 400; cam.setViewOffset(W, H, (insNow.r - insNow.l) / 2, (insNow.b - insNow.t) / 2, W, H);
  floor.visible = cam.position.y > floor.position.y;
  if (now - sorted > 120) { cam.updateMatrixWorld(); sortGhosts(); sorted = now; }
  if (post) { post.U.k.value = mix(post.U.k.value, st.sel && st.ghost > .01 ? 0 : aoOn, k); post.draw(); } else gl.render(scene, cam);
  tune(dt);
  /* numbered pins on the connection points */
  if (st.sel) { const el = $('pins').children, used = []; INFO[st.sel].l.forEach((l, i) => { const [id, x, y, z] = l[2]; pin.set(x, y, z).add(parts[id].off); pin.y += root.position.y; pin.project(cam); const X = (pin.x + 1) / 2 * W; let Y = (1 - pin.y) / 2 * H; while (used.some(u => Math.abs(u[1] - Y) < 27 && Math.abs(u[0] - X) < (W < 900 ? 26 : 240))) Y += 28; used.push([X, Y]); if (!el[i]) return;
    const inside = X > insNow.l + 8 && X < W - insNow.r - 8 && Y > insNow.t && Y < H - insNow.b - 8; el[i].style.visibility = inside ? '' : 'hidden'; el[i].classList.toggle('left', X > W - insNow.r - 210); el[i].style.transform = `translate(${X.toFixed(1)}px,${Y.toFixed(1)}px)`; }); }
}

/* ---------- start, and keep the view if the page reloads ---------- */
function boot(s) {
  const d = s || {}; setBack(d.back || (getComputedStyle(body).getPropertyValue('--night').trim() ? 'slate' : 'yellow'));
  setPower(d.power ?? st.power); setGhost(d.ghost ?? .12); setDoor(d.door || 0); setEx(d.ex || 0); ex = exGoal; if (d.sel && INFO[d.sel]) select(d.sel);
  resize(); pose(); order.forEach(applyAlpha); $('load').remove(); requestAnimationFrame(frame);
}
const hot = self.claude && self.claude.hot; hot?.snapshot?.(() => ({ ex: exGoal, sel: st.sel, ghost: st.ghost, door: st.door, power: st.power, back: body.dataset.back }));
/* fonts first, so labels printed on parts use the right face */
self.PC = { zoom(z, x, y, w) { goal.zoom = z; panGoal.set(x, y, w); }, st, cam, gl, select, setEx, snapEx, setDoor, setGhost, goView, view, get ex() { return ex; } };
hot?.ready ? hot.ready(boot) : boot(hot?.data);
}
