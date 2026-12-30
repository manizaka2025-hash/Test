/* The PC, built from code. 1 unit = 1 cm. Seen from the glass side:
   +X = front of case, -X = rear (I/O), +Y = up, +Z = towards the glass door.
   Every part is modelled where it sits when assembled; exploding only moves its group. */
const T = THREE, PI = Math.PI;

/* board surface height, CPU centre, top PCIe slot, DIMM slot positions */
const ZB = -6.64, CPU = [-8.5, 34], SLOT = 23.65, RAMX = [-2.2, -1.3, -.4, .5];

/* ---------- textures ---------- */
function tex(w, h, draw, repeat) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  draw(c.getContext('2d'), w, h);
  const t = new T.CanvasTexture(c); t.encoding = T.sRGBEncoding; t.anisotropy = 8;
  if (repeat) t.wrapS = t.wrapT = T.RepeatWrapping;
  return t;
}
const F = (s, w = 700) => `${w} ${s}px "Saira Semi Condensed","Arial Narrow",Arial,sans-serif`;
function word(g, s, x, y, size, color, w, align = 'center') {
  g.font = F(size, w); g.fillStyle = color; g.textAlign = align; g.textBaseline = 'middle'; g.fillText(s, x, y);
}
const perf = tex(64, 110, (g, w, h) => {       // hex-packed round perforation, alpha = metal
  g.fillStyle = '#fff'; g.fillRect(0, 0, w, h); g.globalCompositeOperation = 'destination-out';
  for (const [x, y] of [[32, 55], [0, 0], [64, 0], [0, 110], [64, 110]]) { g.beginPath(); g.arc(x, y, 24, 0, 7); g.fill(); }
}, true);
const hue = tex(512, 8, (g, w, h) => {
  const l = g.createLinearGradient(0, 0, w, 0);
  for (let i = 0; i <= 12; i++) l.addColorStop(i / 12, `hsl(${i * 30 % 360} 100% 58%)`);
  g.fillStyle = l; g.fillRect(0, 0, w, h);
}, true);
/* deterministic random, so the board looks the same on every visit */
const rng = s => () => (s = s * 16807 % 2147483647) / 2147483647;
/* motherboard artwork, drawn in centimetres with the board's own coordinates */
const PX = 84, bx = x => (x + 19.2) * PX, by = y => (42.5 - y) * PX;
const LABELS = [['CPU_FAN1', -3.2, 41.35], ['CPU_PWR1', -15.4, 41.2], ['ATX_PWR1', 3.1, 29.5], ['SYS_FAN1', -13, 27.35], ['PCI_E1', -4.2, 22.75], ['PCI_E2', -11.6, 19.6], ['PCI_E3', -5.2, 17.0], ['PCI_E4', -11.6, 15.5], ['M2_1', -9.4, 25.1], ['JUSB3', 3.4, 23.2], ['SATA1', 3, 20.2], ['SATA2', 3, 14.1], ['JFP1', 3.6, 13.75], ['JAUD1', -17, 13.3], ['SYS_FAN2', -1.5, 13.3], ['JUSB1', -9, 13.3], ['JRGB1', -5.6, 13.3], ['JBAT1', -3.2, 21.6], ['DIMMA1', -2.2, 26.0], ['DIMMA2', -1.3, 25.7], ['DIMMB1', -.4, 26.0], ['DIMMB2', .5, 25.7]];
const pcbTex = tex(2048, 2560, (g, w, h) => {
  g.fillStyle = '#0f1213'; g.fillRect(0, 0, w, h); const r = rng(7);
  const bus = (x, y, n, gap, path, c) => { g.strokeStyle = c; g.lineWidth = 3; g.lineJoin = 'round'; for (let i = 0; i < n; i++) { g.beginPath(); let X = x + i * gap, Y = y + i * gap * .15; g.moveTo(X, Y); for (const [dx, dy] of path) { X += dx; Y += dy; g.lineTo(X, Y); } g.stroke(); g.fillStyle = '#4d4a33'; g.beginPath(); g.arc(X, Y, 4.5, 0, 7); g.fill(); g.fillStyle = '#070808'; g.beginPath(); g.arc(X, Y, 2, 0, 7); g.fill(); } };
  for (let i = 0; i < 95; i++) { const d = r() > .5 ? 1 : -1, a = 60 + r() * 260, b = 30 + r() * 120; bus(r() * w, r() * h, 3 + Math.floor(r() * 9), 9, r() > .5 ? [[0, a], [d * b, b], [0, a * .6]] : [[a * d, 0], [b * d, b], [a * .5 * d, 0]], r() > .5 ? '#191e20' : '#1d2325'); }
  for (let i = 0; i < 34; i++) { g.strokeStyle = '#1e2527'; g.lineWidth = 3; g.beginPath(); let x = bx(-6), y = by(38.6 - i * .27); g.moveTo(x, y); for (let k = 0; k < 7; k++) { x += 11; g.lineTo(x, y + (k % 2 ? 9 : -9)); } g.lineTo(bx(-2.5), y); g.stroke(); } // length-matched memory traces
  for (let i = 0; i < 1500; i++) { const x = r() * w, y = r() * h; g.fillStyle = '#3f3d2c'; g.beginPath(); g.arc(x, y, 3.4, 0, 7); g.fill(); g.fillStyle = '#060707'; g.beginPath(); g.arc(x, y, 1.5, 0, 7); g.fill(); }
  g.strokeStyle = '#6d7376'; g.lineWidth = 2; for (let i = 0; i < 70; i++) g.strokeRect(r() * w, r() * h, 14 + r() * 26, 10 + r() * 14);
  for (let i = 0; i < 260; i++) { g.font = '500 13px Arial'; g.fillStyle = '#9ea4a7'; g.fillText('RCUQLD'[Math.floor(r() * 6)] + Math.floor(r() * 900 + 10), r() * w, r() * h); }
  for (const x of [-18.4, -7.2, 4.4]) for (const y of [13, 26.5, 41.9]) { g.fillStyle = '#8a7a45'; g.beginPath(); g.arc(bx(x), by(y), 40, 0, 7); g.fill(); g.fillStyle = '#c9b368'; for (let a = 0; a < 8; a++) { g.beginPath(); g.arc(bx(x) + Math.cos(a * PI / 4) * 32, by(y) + Math.sin(a * PI / 4) * 32, 5, 0, 7); g.fill(); } }
  g.strokeStyle = '#d5d9db'; g.lineWidth = 3; for (const [x, y, a, b] of [[4.3, 32.5, 1.2, 5.7], [-15.4, 42, 2.3, 1.05], [-8.5, 34, 9.9, 9.2], [.4, 17.2, 5.5, 5.5], [-5, 21.6, 2.5, 2.5], [4.6, 23.2, 1, 2.3]]) g.strokeRect(bx(x - a / 2), by(y + b / 2), a * PX, b * PX);
  for (const [t, x, y] of LABELS) { g.fillStyle = '#0f1213'; g.font = '600 25px Arial'; const q = g.measureText(t).width; g.fillRect(bx(x) - q / 2 - 4, by(y) - 14, q + 8, 28); g.fillStyle = '#dfe3e5'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(t, bx(x), by(y)); }
  g.fillStyle = '#0f1213'; g.fillRect(bx(-13.6), by(18.75), 560, 120); word(g, 'B450', bx(-13.4), by(18.1), 104, '#e3e6e8', 700, 'left'); word(g, 'AM4 / DDR4', bx(-10.4), by(18), 34, '#b6bbbe', 500, 'left');
});
const backTex = tex(1024, 1280, (g, w, h) => { // solder side
  g.fillStyle = '#0f1213'; g.fillRect(0, 0, w, h); const r = rng(5), dot = (x, y, q = 3) => { g.fillStyle = '#b9bdc0'; g.beginPath(); g.arc(x, y, q, 0, 7); g.fill(); g.fillStyle = '#e9ecee'; g.beginPath(); g.arc(x - 1, y - 1, q * .4, 0, 7); g.fill(); };
  g.strokeStyle = '#1c2224'; g.lineWidth = 3; for (let i = 0; i < 260; i++) { let x = r() * w, y = r() * h; g.beginPath(); g.moveTo(x, y); g.lineTo(x += (r() - .5) * 260, y); g.lineTo(x, y + (r() - .5) * 300); g.stroke(); }
  const X = x => w - (x + 19.2) * 42, Y = y => (42.5 - y) * 42; for (const x of RAMX) for (let i = 0; i < 72; i++) for (const q of [-.17, .17]) dot(X(x + q), Y(27.4 + i * .183), 2.6);
  for (const y of [SLOT, SLOT - 6.09]) for (let i = 0; i < 41; i++) for (const q of [-.2, .2]) dot(X(-15.4 + i * .21), Y(y + q), 2.6); for (let i = 0; i < 12; i++) for (const q of [-.2, .2]) dot(X(4.3 + q), Y(30.1 + i * .43), 5);
  for (let i = 0; i < 260; i++) dot(r() * w, r() * h, 2 + r() * 2); g.fillStyle = '#23282a'; g.fillRect(X(-3.9), Y(38.7), 390, 395); g.fillStyle = '#33393c'; g.fillRect(X(-5.2), Y(37.3), 278, 278);
});
/* surface grain: fine powder coat, moulded plastic, brushed metal */
const grain = (n, stretch) => { const t = tex(256, 256, (g, w, h) => { const r = rng(n); g.fillStyle = '#808080'; g.fillRect(0, 0, w, h); for (let i = 0; i < (stretch ? 5000 : 15000); i++) { const v = r() > .5 ? 255 : 0; g.fillStyle = `rgba(${v},${v},${v},${.05 + r() * .2})`; const q = 1 + r() * 2.6; g.fillRect(r() * w, r() * h, stretch ? 30 + r() * 120 : q, stretch ? 1 : q); } }, true); t.encoding = T.LinearEncoding; return t; };
const coat = grain(3), brushed = grain(9, 1); coat.repeat.set(.42, .42); brushed.repeat.set(.3, .3);
const shieldTex = tex(384, 1312, (g, w, h) => {
  const l = g.createLinearGradient(0, 0, w, 0); l.addColorStop(0, '#8d9195'); l.addColorStop(.5, '#b4b8bb'); l.addColorStop(1, '#92969a'); g.fillStyle = l; g.fillRect(0, 0, w, h);
  g.strokeStyle = '#6f7377'; g.lineWidth = 3; g.strokeRect(10, 10, w - 20, h - 20); g.font = '600 24px Arial'; g.fillStyle = '#26282a'; g.textAlign = 'left'; g.textBaseline = 'middle';
  for (const [t, y] of [['PS/2', 41.0], ['USB', 38.6], ['HDMI', 36.1], ['DVI', 34.1], ['LAN', 31.4], ['USB 3', 30.2], ['AUDIO', 27.6]]) g.fillText(t, 262, (42.6 - y) * 80);
});
const specTex = tex(1024, 700, (g, w, h) => { // PSU ratings sticker
  g.fillStyle = '#e9e9e6'; g.fillRect(0, 0, w, h); g.fillStyle = '#111'; g.fillRect(0, 0, w, 120); word(g, 'CORSAIR  CX650', 40, 62, 66, '#fff', 700, 'left'); g.strokeStyle = '#222'; g.lineWidth = 4;
  const row = (y, c) => { g.strokeRect(40, y, w - 80, 78); c.forEach((t, i) => word(g, t, 120 + i * 158, y + 40, 36, '#111', 600)); }; row(160, ['DC', '+3.3V', '+5V', '+12V', '-12V', '+5VSB']); row(238, ['Load', '20A', '20A', '54A', '0.3A', '3A']);
  word(g, 'Total power 650 W', 40, 380, 50, '#111', 700, 'left'); word(g, 'AC input 100-240V  50-60Hz', 40, 450, 38, '#333', 500, 'left'); word(g, '80 PLUS BRONZE', 40, 530, 46, '#8a5a25', 700, 'left');
  for (let i = 0, x = 40; x < 640; i++) { const q = 3 + (i * 7 % 5) * 2; g.fillStyle = '#111'; g.fillRect(x, 580, q, 80); x += q + 4 + i % 3 * 2; }
});
const fingerTex = tex(1024, 64, (g, w, h) => { g.fillStyle = '#14381f'; g.fillRect(0, 0, w, h); g.fillStyle = '#e2b64a'; for (let i = 0; i < 82; i++) g.fillRect(i * 12.5 + 2, 4, 9, 60); });
const batTex = tex(256, 256, (g, w, h) => { g.fillStyle = '#c3c6c8'; g.fillRect(0, 0, w, h); g.strokeStyle = '#85898c'; g.lineWidth = 5; g.beginPath(); g.arc(128, 128, 104, 0, 7); g.stroke(); word(g, 'CR2032', 128, 118, 46, '#55585a', 700); word(g, '3V  +', 128, 164, 38, '#55585a', 700); });
const jackTex = tex(1024, 128, (g, w, h) => { g.fillStyle = '#17181a'; g.fillRect(0, 0, w, h); ['MIC', 'PHONES', 'USB', 'USB', 'USB 3', 'RESET', 'POWER'].forEach((t, i) => word(g, t, 80 + i * 146, 64, 32, '#c4c7c9', 500)); });
const cpuTex = tex(1024, 1024, (g, w, h) => {
  const l = g.createLinearGradient(0, 0, w, h); l.addColorStop(0, '#c9cbcc'); l.addColorStop(.45, '#aeb1b3'); l.addColorStop(1, '#c4c6c7'); g.fillStyle = l; g.fillRect(0, 0, w, h);
  const r = rng(4); for (let i = 0; i < 2500; i++) { g.fillStyle = `rgba(${r() > .5 ? '255,255,255' : '0,0,0'},.03)`; g.fillRect(0, r() * h, w, 1 + r() * 2); }
  const c = '#4b4d4f'; word(g, 'AMD', 512, 180, 92, c, 700); word(g, 'RYZEN', 512, 330, 190, c, 700); word(g, 'AMD Ryzen 5 3600', 512, 500, 66, c, 500); word(g, '100-000000031', 512, 580, 50, c, 500);
  word(g, 'DIFFUSED IN USA / TAIWAN', 512, 800, 40, c, 500); word(g, 'MADE IN CHINA', 512, 850, 40, c, 500); const q = 7; for (let i = 0; i < 14; i++) for (let j = 0; j < 14; j++) if (r() > .48 || !i || j === 13) { g.fillStyle = c; g.fillRect(462 + i * q, 640 + j * q, q, q); }
});
const psuTex = tex(1024, 560, (g, w, h) => {
  g.fillStyle = '#121314'; g.fillRect(0, 0, w, h);
  g.fillStyle = '#e8e9ea'; g.fillRect(0, 420, w, 10);
  g.fillStyle = '#1d1f21'; for (let i = 0; i < 26; i++) { g.beginPath(); g.moveTo(620 + i * 34, 0); g.lineTo(640 + i * 34, 0); g.lineTo(440 + i * 34, 410); g.lineTo(420 + i * 34, 410); g.fill(); }
  word(g, 'CORSAIR', 60, 95, 62, '#f2f2f2', 700, 'left'); word(g, 'CX650', 52, 260, 210, '#ffffff', 700, 'left');
  word(g, '650 W  ·  80 PLUS Bronze', 60, 485, 52, '#d9dadb', 500, 'left');
});
const gpuEdge = tex(1024, 128, (g, w, h) => {
  g.fillStyle = '#1b1c1e'; g.fillRect(0, 0, w, h); word(g, 'GEFORCE RTX 2060', 512, 68, 76, '#f0f1f1', 600);
});
const gpuBack = tex(1024, 512, (g, w, h) => {
  g.fillStyle = '#202225'; g.fillRect(0, 0, w, h); g.strokeStyle = '#35383c'; g.lineWidth = 10;
  for (let i = -6; i < 14; i++) { g.beginPath(); g.moveTo(i * 90, h); g.lineTo(i * 90 + 300, 0); g.stroke(); }
  g.fillStyle = '#202225'; g.fillRect(180, 170, 664, 170); word(g, 'RTX 2060', 512, 240, 120, '#dfe1e2', 700); word(g, '12 GB GDDR6', 512, 318, 38, '#a9adb0', 500);
});
const ramTex = tex(1024, 256, (g, w, h) => {
  g.fillStyle = '#26282b'; g.fillRect(0, 0, w, h); g.fillStyle = '#34373b';
  for (let i = 0; i < 9; i++) { g.beginPath(); g.moveTo(i * 130 - 60, h); g.lineTo(i * 130, 0); g.lineTo(i * 130 + 40, 0); g.lineTo(i * 130 - 20, h); g.fill(); }
  word(g, 'DDR4  8 GB', 512, 134, 100, '#eceded', 700);
});
const nameTex = tex(1024, 128, (g, w, h) => { g.clearRect(0, 0, w, h); word(g, 'THUNDER', 512, 68, 104, '#e4e5e6', 700); });
const hubTex = tex(256, 256, (g, w, h) => { g.fillStyle = '#17181a'; g.fillRect(0, 0, w, h); word(g, 'AMD', 128, 132, 78, '#e8e8e8', 700); });

/* ---------- base materials (cloned per part so each part can fade on its own) ---------- */
const lin = c => new T.Color(c).convertSRGBToLinear(); // swatches below are written in sRGB
const GR = { bumpMap: coat, bumpScale: .012 }, BR = { bumpMap: brushed, bumpScale: .006 };
const S = (color, roughness, metalness, x) => new T.MeshStandardMaterial({ color: lin(color), roughness, metalness, ...x });
const two = { side: T.DoubleSide };
const perfMat = (rx, ry, c = 0x24262a) => { const t = perf.clone(); t.repeat.set(rx, ry); t.needsUpdate = true; return S(c, .5, .5, { map: t, transparent: true, ...two }); };
const M = {
  steel: S(0x1a1b1d, .5, .35, { ...two, ...GR }), steelIn: S(0x212325, .55, .35, { ...two, ...GR }), plastic: S(0x161719, .52, .02, GR), rubber: S(0x101112, .9, 0),
  dark: S(0x0d0e0f, .8, 0), grey: S(0x55595e, .5, .3), alu: S(0xc3c7cb, .3, .95, BR), fins: S(0xa9aeb3, .33, .95, two), zinc: S(0xa4a8ac, .34, .95),
  gold: S(0xd9a93a, .3, .95), copper: S(0xb8693d, .35, .9), white: S(0xe6e7e8, .5, 0), chip: S(0x141516, .35, .1), green: S(0x1d6b3f, .5, .1),
  blue: S(0x2456c4, .5, 0), mint: S(0x5fc7a5, .5, 0), pcb: S(0x15181a, .55, .1), sink: S(0x2b2e31, .36, .8, BR), slot: S(0x2c2f33, .5, .1),
  blade: S(0x3b3e42, .45, .05, two), frost: S(0x8f959d, .4, 0, { ...two, emissive: 0xffffff, emissiveIntensity: .12 }),
  sleeve: S(0x17181a, .55, 0), wireRed: S(0xb8322a, .6, 0),
  glass: S(0x1a1d22, .06, .1, { transparent: true, opacity: .2, ...two }),
  mesh: perfMat(46, 61), vent: perfMat(19, 11), topVent: perfMat(44, 13), filter: perfMat(110, 33, 0x4a4e54),
  led: new T.MeshBasicMaterial({ map: hue, toneMapped: false }),
  tShield: S(0xffffff, .38, .85, { map: shieldTex, ...two }), tSpec: S(0xffffff, .5, 0, { map: specTex }), tFing: S(0xffffff, .3, .7, { map: fingerTex, ...two }), tBat: S(0xffffff, .3, .8, { map: batTex }), tJack: S(0xffffff, .6, 0, { map: jackTex }), tSolder: S(0xffffff, .5, .2, { map: backTex }),
  ceram: S(0xa08660, .5, 0), cream: S(0xd9d2bd, .55, 0), tin: S(0xc9ccce, .28, .95), choke: S(0x3c3e41, .55, .5, GR), lime: S(0x7ec84a, .4, 0), pink: S(0xd9788f, .5, 0), red: S(0xa8231c, .5, 0), purple: S(0x5a3f9a, .5, 0), teal: S(0x2a8f7d, .5, 0),
  halo: new T.MeshBasicMaterial({ map: null, transparent: true, opacity: .0, blending: T.AdditiveBlending, ...two }),
  tPcb: S(0xffffff, .62, 0, { map: pcbTex }), tCpu: S(0xffffff, .34, .6, { map: cpuTex }), tPsu: S(0xffffff, .55, 0, { map: psuTex }),
  tEdge: S(0xffffff, .5, 0, { map: gpuEdge }), tBack: S(0xffffff, .5, .15, { map: gpuBack }), tRam: S(0xffffff, .4, .4, { map: ramTex }),
  tName: S(0xffffff, .5, 0, { map: nameTex, alphaTest: .4 }), tHub: S(0xffffff, .5, 0, { map: hubTex }),
};

/* ---------- part + geometry kit ---------- */
const parts = {}, order = [], spinners = [], leds = [], root = new T.Group();
function makePart(id, move, when, opt = {}) {
  const p = { id, group: new T.Group(), move: new T.Vector3(...move), when, mats: {}, meshes: [], pre: [], drag: new T.Vector3(), off: new T.Vector3(), alpha: 1, goal: 1, ...opt };
  root.add(p.group); parts[id] = p; order.push(p); return p;
}
function partMat(p, name) {
  if (!p.mats[name]) { const m = p.mats[name] = M[name].clone(); m.userData.o = m.opacity; m.userData.cut = m.alphaTest; m.userData.name = name; if (name === 'led') leds.push(m); }
  return p.mats[name];
}
/* a depth-only twin is drawn first when a part is ghosted, so you see one clean skin and no inner clutter */
function addMesh(p, geo, name, parent = p.group, noCast) {
  const m = new T.Mesh(geo, partMat(p, name)); m.userData.part = p; m.castShadow = m.userData.cast = !noCast && !M[name].transparent && name !== 'led'; m.receiveShadow = true;
  const base = M[name], d = new T.Mesh(geo, new T.MeshBasicMaterial({ colorWrite: false, transparent: true, map: base.alphaTest ? base.map : null, alphaTest: base.alphaTest, side: base.side }));
  d.visible = false; d.raycast = () => {}; if (!base.transparent) p.pre.push(d);
  parent.add(m, d); p.meshes.push(m); return m;
}
const _m = new T.Matrix4(), _e = new T.Euler(), _q = new T.Quaternion(), _v = new T.Vector3(), one = new T.Vector3(1, 1, 1);
const at = (x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0) => new T.Matrix4().compose(new T.Vector3(x, y, z), new T.Quaternion().setFromEuler(new T.Euler(rx, ry, rz)), one);
/* box with a small bevel, so every edge catches light the way a real one does */
function bevelBox(w, h, d) {
  const q = Math.min(w, h, d); if (q < .16) return new T.BoxGeometry(w, h, d);
  const c = Math.min(.07, q * .16), P = [], N = [], H = [w / 2, h / 2, d / 2], v = (s, a) => s.map((t, i) => t * (H[i] - (i === a ? 0 : c)));
  const tri = (a, b, e, n) => { const u = [0, 1, 2].map(i => b[i] - a[i]), t = [0, 1, 2].map(i => e[i] - a[i]), x = [u[1] * t[2] - u[2] * t[1], u[2] * t[0] - u[0] * t[2], u[0] * t[1] - u[1] * t[0]]; if (x[0] * n[0] + x[1] * n[1] + x[2] * n[2] < 0) [b, e] = [e, b]; P.push(...a, ...b, ...e); for (let i = 0; i < 3; i++) N.push(...n); };
  for (let a = 0; a < 3; a++) for (const s of [-1, 1]) { const b = (a + 1) % 3, e = (a + 2) % 3, m = (x, y) => { const k = []; k[a] = s; k[b] = x; k[e] = y; return v(k, a); }, n = [0, 0, 0]; n[a] = s; tri(m(-1, -1), m(1, -1), m(1, 1), n); tri(m(-1, -1), m(1, 1), m(-1, 1), n); }
  const R = Math.SQRT1_2; for (let a = 0; a < 3; a++) { const b = (a + 1) % 3, e = (a + 2) % 3; for (const s of [-1, 1]) for (const t of [-1, 1]) { const m = (x, f) => { const k = []; k[e] = x; k[a] = s; k[b] = t; return v(k, f); }, n = [0, 0, 0]; n[a] = s * R; n[b] = t * R; tri(m(-1, a), m(1, a), m(1, b), n); tri(m(-1, a), m(1, b), m(-1, b), n); } }
  for (const x of [-1, 1]) for (const y of [-1, 1]) for (const z of [-1, 1]) tri(v([x, y, z], 0), v([x, y, z], 1), v([x, y, z], 2), [x * .577, y * .577, z * .577]);
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new T.Float32BufferAttribute(N, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(new Float32Array(P.length / 3 * 2), 2)); return g;
}
/* untextured materials get centimetre-true UVs, so grain is the same size on every surface */
function cmUV(g) { const p = g.attributes.position, n = g.attributes.normal, u = g.attributes.uv; for (let i = 0; i < p.count; i++) { const a = Math.abs(n.getX(i)), b = Math.abs(n.getY(i)), c = Math.abs(n.getZ(i)); if (a > b && a > c) u.setXY(i, p.getY(i), p.getZ(i)); else if (b > c) u.setXY(i, p.getX(i), p.getZ(i)); else u.setXY(i, p.getX(i), p.getY(i)); } }
function kit(p, parent = p.group, noCast) {
  const by = {}; let base = new T.Matrix4();
  const k = {
    in(m) { base = m || new T.Matrix4(); return k; },
    add(geo, mat, x, y, z, rx, ry, rz) {
      let g = geo.index ? geo.toNonIndexed() : geo.clone(); g.applyMatrix4(_m.multiplyMatrices(base, at(x, y, z, rx, ry, rz)));
      for (const a of Object.keys(g.attributes)) if (!/^(position|normal|uv)$/.test(a)) g.deleteAttribute(a);
      g.clearGroups(); if (!M[mat] || !(M[mat].map || M[mat].transparent)) cmUV(g); (by[mat] = by[mat] || []).push(g); return k;
    },
    /* build a sub-assembly in its own frame */
    on(m, fn) { const old = base; base = old.clone().multiply(m); fn(); base = old; return k; },
    box: (w, h, d, mat, x, y, z, rx, ry, rz) => k.add(bevelBox(w, h, d), mat, x, y, z, rx, ry, rz),
    rbox: (w, h, d, r, mat, x, y, z, rx, ry, rz) => k.add(new T.RoundedBoxGeometry(w, h, d, 2, r), mat, x, y, z, rx, ry, rz),
    /* cylinder along Z unless rotated */
    cyl: (r, h, mat, x, y, z, n = 20, r2 = r, rx = 0, ry = 0) => { const g = new T.CylinderGeometry(r2, r, h, n); g.rotateX(PI / 2); return k.add(g, mat, x, y, z, rx, ry); },
    face: (w, h, mat, x, y, z, rx, ry, rz) => k.add(new T.PlaneGeometry(w, h), mat, x, y, z, rx, ry, rz),
    plate: (shape, t, mat, m, b = 0) => { const g = new T.ExtrudeGeometry(shape, b ? { depth: t - 2 * b, bevelEnabled: true, bevelThickness: b, bevelSize: b, bevelOffset: -b, bevelSegments: 2, curveSegments: 28 } : { depth: t, bevelEnabled: false, curveSegments: 28 }); if (b) g.translate(0, 0, b); g.applyMatrix4(m); return k.add(g, mat); },
    bake() { for (const n in by) addMesh(p, T.BufferGeometryUtils.mergeBufferGeometries(by[n]), n, parent, noCast); },
  };
  return k;
}
const rect = (x0, y0, x1, y1, C = T.Shape) => { const s = new C(); s.moveTo(x0, y0); s.lineTo(x1, y0); s.lineTo(x1, y1); s.lineTo(x0, y1); s.closePath(); return s; };
const hole = (...a) => rect(...a, T.Path);
const disc = (x, y, r) => { const s = new T.Path(); s.absarc(x, y, r, 0, PI * 2, true); return s; };
const basis = (a, b, c, o) => new T.Matrix4().makeBasis(new T.Vector3(...a), new T.Vector3(...b), new T.Vector3(...c)).setPosition(...o);

/* ---------- small hardware, each drawn facing local +Z ---------- */
const HW = {
  screw(k, r = .34, m = 'zinc') { k.cyl(r, .14, m, 0, 0, .07, 20, r * .82); k.box(r * 1.15, r * .26, .03, 'dark', 0, 0, .145).box(r * .26, r * 1.15, .03, 'dark', 0, 0, .145); },
  frame(k, w, h, d, t, m) { for (const s of [-1, 1]) k.box(w, t, d, m, 0, s * (h - t) / 2, d / 2).box(t, h, d, m, s * (w - t) / 2, 0, d / 2); },
  usbA(k, c = 'dark') { HW.frame(k, 1.4, .64, .5, .05, 'tin'); k.box(1.3, .54, .02, 'dark', 0, 0, .02); k.box(1.1, .16, .42, c, 0, .09, .22); for (let i = 0; i < 4; i++) k.box(.12, .03, .34, 'gold', -.38 + i * .25, 0, .22); },
  usbC(k) { const s = new T.Shape(); s.absarc(.28, 0, .17, -PI / 2, PI / 2); s.absarc(-.28, 0, .17, PI / 2, PI * 1.5); k.plate(s, .05, 'tin', at()); k.box(.5, .1, .06, 'dark', 0, 0, .04); },
  rj45(k) { HW.frame(k, 1.6, 1.35, .5, .1, 'tin'); k.box(1.4, 1.15, .02, 'dark', 0, 0, .02); for (let i = 0; i < 8; i++) k.box(.05, .3, .1, 'gold', -.36 + i * .1, .35, .1); k.box(.3, .16, .06, 'lime', -.55, -.5, .47).box(.3, .16, .06, 'ceram', .55, -.5, .47); },
  hdmi(k) { const f = q => { const s = new (q ? T.Path : T.Shape)(), a = .72 - q, b = .27 - q; s.moveTo(-a, b); s.lineTo(a, b); s.lineTo(a, -b * .25); s.lineTo(a - .16, -b); s.lineTo(-a + .16, -b); s.lineTo(-a, -b * .25); s.closePath(); return s; }, s = f(0); s.holes.push(f(.05)); k.plate(s, .45, 'tin', at()); k.box(1.3, .4, .02, 'dark', 0, 0, .02).box(1, .1, .36, 'dark', 0, 0, .2); },
  dp(k) { const f = q => { const s = new (q ? T.Path : T.Shape)(), a = .8 - q, b = .25 - q; s.moveTo(-a, b); s.lineTo(a, b); s.lineTo(a, -b); s.lineTo(-a + .18, -b); s.lineTo(-a, -b * .2); s.closePath(); return s; }, s = f(0); s.holes.push(f(.05)); k.plate(s, .45, 'tin', at()); k.box(1.45, .36, .02, 'dark', 0, 0, .02).box(1.1, .09, .36, 'dark', 0, .02, .2); },
  dvi(k) { HW.frame(k, 2.6, .95, .4, .07, 'tin'); k.box(2.46, .82, .16, 'cream', 0, 0, .1); for (let i = 0; i < 8; i++) for (let j = 0; j < 3; j++) k.box(.1, .1, .03, 'dark', -.9 + i * .19, -.22 + j * .22, .19); k.box(.05, .5, .03, 'dark', .9, 0, .19); for (const s of [-1, 1]) k.cyl(.2, .4, 'tin', s * 1.62, 0, .2, 6).cyl(.1, .02, 'dark', s * 1.62, 0, .41, 12); },
  jack(k, c) { k.cyl(.36, .3, c, 0, 0, .15, 24, .33); k.cyl(.19, .02, 'dark', 0, 0, .31, 20); k.add(new T.TorusGeometry(.2, .035, 8, 24), 'gold', 0, 0, .31); },
  ps2(k) { k.cyl(.62, .4, 'tin', 0, 0, .2, 32); k.cyl(.52, .02, 'dark', 0, 0, .41, 32); k.box(.5, .52, .03, 'purple', -.25, 0, .42); k.box(.14, .3, .04, 'dark', .12, 0, .43); for (let i = 0; i < 6; i++) { const a = i / 6 * 2 * PI + .5; k.cyl(.05, .03, 'gold', Math.cos(a) * .32, Math.sin(a) * .32, .44, 8); } },
  ic(k, w, h, d = .14, pins = 8, four) { k.box(w, h, d, 'chip', 0, 0, d / 2 + .02); k.cyl(.05, .01, 'grey', -w / 2 + .13, h / 2 - .13, d + .025, 10); for (let i = 0; i < pins; i++) for (const s of [-1, 1]) { const t = (i + .5) / pins - .5; k.box(w / pins * .45, .12, .04, 'tin', t * w * .92, s * (h / 2 + .04), .03); if (four) k.box(.12, h / pins * .45, .04, 'tin', s * (w / 2 + .04), t * h * .92, .03); } },
  can(k, r = .3, h = .75) { k.box(r * 2.1, r * 2.1, .1, 'dark', 0, 0, .05); k.cyl(r, h, 'tin', 0, 0, h / 2 + .05, 22, r * .96); k.add(new T.CircleGeometry(r * .82, 16, 0, PI), 'dark', 0, 0, h + .056); },
  choke(k, w = .8) { k.box(w, w, .55, 'choke', 0, 0, .3); k.box(w * .5, w * .16, .02, 'dark', 0, 0, .585); for (const s of [-1, 1]) k.box(.1, w * .55, .14, 'tin', s * w * .5, 0, .07); },
  smd(k, l = .2) { k.box(l * .6, l * .5, l * .4, 'ceram', 0, 0, l * .2); for (const s of [-1, 1]) k.box(l * .18, l * .5, l * .36, 'zinc', s * l * .42, 0, l * .2); },
  header(k, n, rows = 1, c = 'dark', shroud) { k.box(n * .254, rows * .254, .25, c, 0, 0, .125); for (let i = 0; i < n; i++) for (let j = 0; j < rows; j++) k.box(.064, .064, .85, 'gold', (i - (n - 1) / 2) * .254, (j - (rows - 1) / 2) * .254, .45); if (shroud) k.box(n * .254, .05, .75, c, 0, rows * .127 + .03, .37); },
  /* Molex-style power socket or plug: a grid of square cells */
  cells(k, nx, ny, d, m, plug) { const c = .42; k.box(nx * c + .1, ny * c + .1, d, m, 0, 0, d / 2); for (let i = 0; i < nx; i++) for (let j = 0; j < ny; j++) { const x = (i - (nx - 1) / 2) * c, y = (j - (ny - 1) / 2) * c; k.box(c * .72, c * .72, .03, 'dark', x, y, d + .002); if (!plug) k.box(.12, .12, .02, 'gold', x, y, d + .015); else k.box(.02, .02, d * .9, 'dark', x + c / 2, ny * c / 2 + .055, d / 2); } },
};
/* ---------- fans ---------- */
function bladeGeo(r0, r1, sweep, chord, tilt) {
  const pos = [], uv = [], idx = [], nr = 10, nc = 6;
  for (let i = 0; i <= nr; i++) for (let j = 0; j <= nc; j++) {
    const f = i / nr, r = r0 + (r1 - r0) * f, c = j / nc - .5, a = sweep * f * f + c * chord * (1 - .12 * f);
    pos.push(Math.cos(a) * r, Math.sin(a) * r, -c * tilt * (1 - .35 * f) + .12 * Math.cos(c * PI)); uv.push(f, j / nc);
  }
  for (let i = 0; i < nr; i++) for (let j = 0; j < nc; j++) { const a = i * (nc + 1) + j, b = a + nc + 1; idx.push(a, b, a + 1, b, b + 1, a + 1); }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeVertexNormals(); return g;
}
function rotor(p, m, r, hub, n, mat, hubMat, depth = 1.6) {
  const holder = new T.Group(); holder.applyMatrix4(m); const spin = new T.Group(); holder.add(spin); p.group.add(holder);
  const k = kit(p, spin, true), b = bladeGeo(hub * .92, r, .55, 2 * PI / n * .82, depth);
  for (let i = 0; i < n; i++) k.add(b, mat, 0, 0, 0, 0, 0, i / n * 2 * PI);
  k.cyl(hub, depth, 'plastic', 0, 0, 0, 48, hub * .97); k.add(new T.TorusGeometry(hub * .9, .05, 8, 48), 'plastic', 0, 0, depth / 2); if (hubMat) k.add(new T.CircleGeometry(hub * .8, 32), hubMat, 0, 0, depth / 2 + .02);
  k.bake(); spinners.push(spin); return holder;
}
/* 120 mm case fan, airflow axis = local Z */
function caseFan(p, m, rgb) {
  const k = kit(p).in(m), s = new T.Shape(), a = 6, c = .7;
  s.moveTo(-a + c, -a); s.lineTo(a - c, -a); s.quadraticCurveTo(a, -a, a, -a + c); s.lineTo(a, a - c); s.quadraticCurveTo(a, a, a - c, a); s.lineTo(-a + c, a); s.quadraticCurveTo(-a, a, -a, a - c); s.lineTo(-a, -a + c); s.quadraticCurveTo(-a, -a, -a + c, -a);
  s.holes.push(disc(0, 0, 5.72)); for (const x of [-5.25, 5.25]) for (const y of [-5.25, 5.25]) s.holes.push(disc(x, y, .23));
  for (const z of [-1.25, .85]) k.plate(s, .4, 'plastic', at(0, 0, z), .05);
  const ring = new T.CylinderGeometry(5.86, 5.86, 2, 48, 1, true); ring.rotateX(PI / 2); k.add(ring, 'steel', 0, 0, 0);
  for (const x of [-5.25, 5.25]) for (const y of [-5.25, 5.25]) { k.cyl(.42, 1.8, 'plastic', x, y, 0, 12); k.on(at(x, y, 1.25), () => HW.screw(k, .36, 'sink')).on(at(x, y, -1.25, PI), () => HW.screw(k, .36, 'sink')); k.box(1, 1, .5, 'rubber', x, y, .3); }
  for (let i = 0; i < 4; i++) { const g = new T.BoxGeometry(4.2, .35, .3); g.translate(3.9, 0, 0); k.add(g, 'plastic', 0, 0, -1.05, 0, 0, i * PI / 2 + .4); }
  k.cyl(2, .3, 'plastic', 0, 0, -1.05, 40).cyl(1.5, .02, 'sink', 0, 0, -1.215, 40); k.box(.35, 3.6, .12, 'rubber', -.3, -3.9, -1.2, 0, 0, .4); k.bake();
  rotor(p, m, 5.45, 2.05, 9, rgb ? 'frost' : 'blade');
  if (rgb) for (const z of [1.18, -1.18]) { const h = new T.Group(); h.applyMatrix4(m); const q = new T.Group(); h.add(q); p.group.add(h); const r2 = kit(p, q); r2.add(new T.TorusGeometry(5.55, .13, 8, 64).applyMatrix4(at(0, 0, z)), 'led').bake(); ledUV(q); q.userData.led = 1; spinners.push(q); }
}
/* run the rainbow round the ring */
function ledUV(g) { g.traverse(o => { if (!o.isMesh || !o.geometry.attributes.uv) return; const a = o.geometry.attributes, u = a.uv; for (let i = 0; i < u.count; i += 3) { let t = [0, 1, 2].map(j => Math.atan2(a.position.getY(i + j), a.position.getX(i + j)) / 2 / PI + .5); if (Math.max(...t) - Math.min(...t) > .5) t = t.map(v => v < .5 ? v + 1 : v); t.forEach((v, j) => u.setXY(i + j, v, .5)); } u.needsUpdate = true; }); }



/* ---------- chassis ---------- */
{
  const p = makePart('case', [0, 0, 0], [0, 1], { shell: 1 }), k = kit(p);
  const tray = rect(-19.8, .4, 13.5, 44.4);
  tray.holes.push(hole(-13.5, 29.5, -3.5, 39), hole(6.3, 28.5, 8.6, 37), hole(6.3, 15.5, 8.6, 24.5), hole(-17, 42.8, -12.5, 44), hole(-3, 10.9, 4.5, 11.8), hole(-18.5, 24.5, -17, 26.2));
  k.plate(tray, .1, 'steelIn', at(0, 0, -7.6));
  for (const [x, y, h] of [[7.45, 32.75, 8.5], [7.45, 20, 9]]) { for (const s of [-1, 1]) k.box(.24, h + .4, .5, 'rubber', x + s * 1.18, y, -7.5).box(2.6, .24, .5, 'rubber', x, y + s * (h / 2 + .1), -7.5); for (let i = 0; i < 9; i++) for (const s of [-1, 1]) k.box(.95, h / 9 - .06, .06, 'rubber', x + s * .6, y - h / 2 + (i + .5) * h / 9, -7.5, 0, s * .12); }
  for (const x of [-18.4, -7.2, 4.4]) for (const y of [13, 26.5, 41.9]) k.cyl(.32, .62, 'gold', x, y, -7.17, 6);
  for (const x of [9.5, 11.9]) for (const y of [14, 24, 34]) k.box(.9, .22, .22, 'steelIn', x, y, -7.35).cyl(.18, .04, 'dark', x, y + 1.4, -7.49, 12);
  k.box(24, .5, .12, 'steelIn', -7, 11.35, -7.46).box(.5, 30, .12, 'steelIn', 10.8, 27, -7.47); // pressed ribs
  for (const y of [18, 27, 37]) for (const x of [-2, 9.8]) k.box(.9, .22, .28, 'steelIn', x, y, -7.75); // cable tie loops
  /* rear wall: shape axes are (z, y) */
  const r = rect(-10.1, .1, 10.1, 44.9), RB = basis([0, 0, 1], [0, 1, 0], [-1, 0, 0], [-19.85, 0, 0]);
  r.holes.push(hole(-6.6, 26.6, -2.2, 42.4), disc(4, 36, 5.6), hole(-7.1, .9, 7.7, 9.3));
  for (let i = 0; i < 7; i++) r.holes.push(hole(-6, 12.9 + i * 2.03, 4.6, 14.3 + i * 2.03));
  k.plate(r, .12, 'steel', RB);
  for (const i of [0, 1, 2, 3, 6]) { k.box(.1, 1.75, 11.6, 'steelIn', -19.74, 13.6 + i * 2.03, -.6); k.box(1, 1.75, .12, 'steelIn', -19.3, 13.6 + i * 2.03, 5.3); for (let j = 0; j < 9; j++) for (const q of [-.28, .28]) k.box(.14, .3, .75, 'dark', -19.77, 13.6 + i * 2.03 + q, -4.7 + j * 1.02); }
  for (let i = 0; i < 7; i++) k.on(at(-19.25, 13.6 + i * 2.03, 5.36), () => HW.screw(k, .3));
  k.face(11.2, 11.2, 'vent', -19.9, 36, 4, 0, PI / 2);
  k.box(1, 14.9, .2, 'steelIn', -19.3, 19.7, 5.2); k.face(4.8, 16.4, 'tShield', -19.76, 34.4, -4.4, 0, -PI / 2); // slot rail, I/O shield
  /* top, bottom, front frame */
  const top = rect(-19.9, -10.1, 17.9, 10.1), TB = basis([1, 0, 0], [0, 0, 1], [0, -1, 0], [0, 45, 0]);
  top.holes.push(hole(-15, -6, 11.5, 7.5)); k.plate(top, .12, 'steel', TB); k.face(26.5, 13.5, 'topVent', -1.75, 44.95, .75, -PI / 2);
  const bot = rect(-19.9, -10.1, 17.9, 10.1); bot.holes.push(hole(-17.8, -5.5, -8.2, 6.2)); k.plate(bot, .12, 'steel', basis([1, 0, 0], [0, 0, 1], [0, -1, 0], [0, .15, 0]));
  k.face(9.6, 11.7, 'vent', -13, .1, .35, -PI / 2);
  const f = rect(-10.1, .1, 10.1, 44.9); f.holes.push(hole(-5, 3.9, 6, 39.6)); k.plate(f, .12, 'steel', basis([0, 0, 1], [0, 1, 0], [-1, 0, 0], [17.95, 0, 0]));
  for (const y of [.45, 44.55]) for (const z of [-10, 10]) k.box(37.6, .7, .25, 'steel', -1, y, z);
  for (const x of [-19.7, 17.6]) for (const z of [-9.9, 9.9]) k.box(.5, 44.4, .4, 'steel', x, 22.5, z);
  for (const x of [-15.5, 13.5]) for (const z of [-7.2, 7.2]) { k.cyl(1.7, 1.5, 'plastic', x, -.7, z, 28, 1.45, PI / 2); k.cyl(1.4, .2, 'rubber', x, -1.5, z, 28, 1.4, PI / 2); }
  /* top front I/O */
  k.on(basis([0, 0, -1], [-1, 0, 0], [0, 1, 0], [15.5, 45, 0]), () => { // local: x across the case, z up
    k.rbox(11.4, 1.9, .5, .18, 'plastic', 0, 0, .1); k.face(10.8, 1.35 * .5, 'tJack', 0, -.56, .355);
    const put = (x, fn) => k.on(at(x, .22, .32), fn); put(-4.6, () => HW.jack(k, 'plastic')); put(-3.1, () => HW.jack(k, 'plastic')); for (const x of [-1.5, .05]) put(x, () => HW.usbA(k, 'dark')); put(1.6, () => HW.usbA(k, 'blue'));
    put(3.1, () => k.cyl(.26, .16, 'zinc', 0, 0, .08, 28, .22)); put(4.6, () => { k.cyl(.58, .2, 'zinc', 0, 0, .1, 40, .54); k.add(new T.TorusGeometry(.64, .05, 8, 40), 'white', 0, 0, .04); k.add(new T.TorusGeometry(.2, .03, 6, 24, 5), 'dark', 0, 0, .2, 0, 0, 2.2).box(.05, .24, .03, 'dark', 0, .17, .2); });
  }); k.box(1.4, .6, 11, 'pcb', 15.5, 44.5, 0);
  /* rivets, rear thumbscrew holes, PSU screws */
  for (const y of [3, 11.4, 25, 43.6]) for (const z of [-9.2, 9.2]) k.cyl(.2, .1, 'steel', -20, y, z, 14, .12, 0, -PI / 2);
  for (const [y, z] of [[9, -6.6], [9, 7], [1.3, -6.6], [2.6, 7.3]]) k.on(at(-19.97, y, z, 0, -PI / 2), () => HW.screw(k, .34, 'sink'));
  for (const y of [30.8, 41.2]) for (const z of [-1.3, 9.2]) k.on(at(-19.97, y, z, 0, -PI / 2), () => HW.screw(k, .34, 'sink'));
  k.bake();
}
/* ---------- panels ---------- */
{
  const p = makePart('door', [-24, 0, 48], [0, .36], { shell: 1 }); p.hinge = new T.Group(); p.hinge.position.set(-19.9, 0, 10.35); p.group.add(p.hinge);
  const k = kit(p, p.hinge), s = rect(0, .3, 37.8, 44.8); s.holes.push(hole(1.3, 1.5, 36.5, 43.6));
  k.plate(s, .42, 'chip', at(0, 0, 0), .06); k.box(35.2, 42.1, .36, 'glass', 18.9, 22.55, .2);
  k.rbox(.7, 9, .9, .25, 'zinc', 36.9, 22.5, .75); for (const y of [5, 40]) k.cyl(.4, 3, 'zinc', 0, y, .1, 16, .4, PI / 2); k.bake();
}
{
  const p = makePart('side', [0, 0, -26], [0, .36], { shell: 1 }), k = kit(p);
  k.rbox(37.8, 44.5, .3, .12, 'steel', -1, 22.55, -10.4); k.rbox(30, 37, .5, .2, 'steel', -1, 22.5, -10.55); k.box(37, .3, .5, 'steel', -1, 44.3, -10.1).box(37, .3, .5, 'steel', -1, .8, -10.1);
  for (const y of [8, 37]) k.on(at(-20.05, y, -10.1, 0, -PI / 2), () => { k.cyl(.5, .9, 'sink', 0, 0, .45, 24); for (let i = 0; i < 20; i++) k.box(.05, .06, .8, 'dark', Math.cos(i * PI / 10) * .5, Math.sin(i * PI / 10) * .5, .45, 0, 0, i * PI / 10); k.on(at(0, 0, .86), () => HW.screw(k, .36, 'sink')); }); k.bake();
}
{
  const p = makePart('front', [36, 0, 0], [.04, .46], { shell: 1 }), k = kit(p), B = basis([0, 0, 1], [0, 1, 0], [-1, 0, 0], [20.4, 0, 0]);
  const s = new T.Shape(); [[-8.6, 0], [8.6, 0], [10.3, 1.7], [10.3, 43.3], [8.6, 45], [-8.6, 45], [-10.3, 43.3], [-10.3, 1.7]].forEach((q, i) => i ? s.lineTo(...q) : s.moveTo(...q)); s.closePath();
  const w = new T.Path(); [[-7, 6.6], [-4.6, 4.2], [4.6, 4.2], [7, 6.6], [8.4, 12], [7, 22.5], [8.4, 33], [7, 40], [4.6, 42.4], [-4.6, 42.4], [-7, 40], [-8.4, 33], [-7, 22.5], [-8.4, 12]].forEach((q, i) => i ? w.lineTo(...q) : w.moveTo(...q)); w.closePath();
  s.holes.push(w); k.plate(s, 2.3, 'plastic', B, .22); k.on(at(-.55, 0, 0), () => { const s2 = s.clone(); k.plate(s2, .25, 'rubber', B.clone().premultiply(at(-1.75))); }); k.face(16.8, 38.2, 'mesh', 19.75, 23.3, 0, 0, PI / 2);
  for (const z of [-1, 1]) { k.box(.4, 10.8, .5, 'sink', 20.45, 17.2, z * 8.3, z * .132); k.box(.4, 10.8, .5, 'sink', 20.45, 27.8, z * 8.3, -z * .132); }
  k.face(7, .9, 'tName', 20.43, 2.4, 0, 0, PI / 2); k.bake();
}
{ const p = makePart('top', [0, 17, 0], [.02, .4], { shell: 1 }); kit(p).face(27.4, 14.3, 'filter', -1.75, 45.2, .75, -PI / 2).box(28, .16, .5, 'rubber', -1.75, 45.15, 8).box(28, .16, .5, 'rubber', -1.75, 45.15, -6.5).box(.5, .16, 14.5, 'rubber', -15.5, 45.15, .75).box(.5, .16, 14.5, 'rubber', 12, 45.15, .75).bake(); }
{
  const p = makePart('shroud', [4, -25, 12], [.14, .52], { shell: 1 }), k = kit(p), s = rect(-19.6, -7.4, 13, 9.6);
  s.holes.push(hole(6.6, -6.8, 11.5, -4.2)); for (let i = 0; i < 9; i++) s.holes.push(hole(-15 + i * 1.6, -2, -14.2 + i * 1.6, 6));
  k.plate(s, .1, 'steel', basis([1, 0, 0], [0, 0, 1], [0, -1, 0], [0, 10.55, 0])); k.box(32.6, 10.2, .1, 'steel', -3.3, 5.35, 9.6); k.box(.1, 10.2, 17, 'steel', 13, 5.35, 1.1); for (const x of [-17, -8, 1, 11]) k.on(at(x, 9.5, 9.65), () => HW.screw(k, .28, 'sink')); k.box(26, .1, .1, 'dark', -3.3, 1.6, 9.65); k.bake();
}
/* ---------- fans ---------- */
[33.9, 21.7, 9.5].forEach((y, i) => caseFan(makePart('fan' + (i + 1), [19, 3 - i * 3, 0], [.22, .66]), at(16.55, y, .5, 0, PI / 2), true));
caseFan(makePart('rearfan', [-20, 7, 0], [.22, .66]), at(-18.45, 36, 4, 0, PI / 2), false);

/* ---------- motherboard: full-size B450 layout ---------- */
{
  const p = makePart('board', [0, 0, 16], [.5, 1]), k = kit(p), z = ZB, B = (w, h, d, m, x, y, e = 0) => k.box(w, h, d, m, x, y, z + d / 2 + e), up = (x, y, fn, a = 0) => k.on(at(x, y, z, 0, 0, a), fn), r = rng(11);
  k.box(24.4, 30.5, .16, 'pcb', -7, 27.25, z - .09); k.face(24.4, 30.5, 'tPcb', -7, 27.25, z); k.face(24.4, 30.5, 'tSolder', -7, 27.25, z - .18, 0, PI);
  /* rear ports: local x runs along the case width, z points out of the back */
  const port = (y, zz, fn, a = 0) => k.on(basis([0, 0, 1], [0, 1, 0], [-1, 0, 0], [-19.7, y, zz]).multiply(at(0, 0, 0, 0, 0, a)), fn), up2 = PI / 2;
  const block = (y, h, d = 2.6, l = 2.6) => k.box(l + .5, h, d, 'tin', -18.1, y, z + d / 2 + .05);
  block(41, 1.5, 1.6); port(41, z + .9, () => HW.ps2(k)); block(38.6, 1.6, 1.7); port(38.6, z + .5, () => HW.usbA(k), up2); port(38.6, z + 1.3, () => HW.usbA(k), up2);
  block(36.2, 1.8, .9); port(36.2, z + .5, () => HW.hdmi(k), up2); k.box(2.8, 3.4, 1.1, 'cream', -18.2, 34, z + .6); port(34, z + .65, () => HW.dvi(k), up2).box(.3, 3.3, 1.2, 'tin', -19, 34, z + .65);
  block(31, 1.7, 3); port(31, z + 2.25, () => HW.rj45(k)); port(31, z + .45, () => HW.usbA(k, 'blue'), up2); port(31, z + 1.18, () => HW.usbA(k, 'blue'), up2);
  k.box(3, 2.9, 1.15, 'dark', -18.2, 28, z + .6); ['teal', 'lime', 'pink'].forEach((c, i) => port(29 - i, z + .62, () => HW.jack(k, c)));
  /* VRM: finned heatsinks, chokes, solid capacitors, MOSFETs, controller */
  const sink = (x, y, w, h, along) => { B(w, h, .8, 'sink', x, y, .08); const n = Math.round((along ? h : w) / .42); for (let i = 0; i < n; i++) { const t = ((i + .5) / n - .5) * (along ? h : w); along ? B(w - .1, .2, 1.3, 'sink', x, y + t, .85) : B(.2, h - .1, 1.3, 'sink', x + t, y, .85); } for (const q of [-1, 1]) k.on(at(x + (along ? 0 : q * (w / 2 - .4)), y + (along ? q * (h / 2 - .4) : 0), z + 2.12), () => HW.screw(k, .22)); };
  sink(-15.35, 34.4, 1.9, 9, 1); sink(-7.6, 41.2, 7.4, 1.5);
  for (let i = 0; i < 7; i++) up(-13.85, 30.9 + i * 1.12, () => HW.choke(k, .82)); for (let i = 0; i < 6; i++) up(-10.6 + i * 1.12, 39.9, () => HW.choke(k, .74));
  for (let i = 0; i < 9; i++) up(-12.6 + i * .86, 28.3, () => HW.can(k)); for (let i = 0; i < 5; i++) up(-12.2, 41.6 - i * .02 - i * .72, () => HW.can(k, .27, .6), i);
  for (const q of [[2.6, 39.9], [2.6, 39.1], [2.6, 38.3], [2.55, 27.3], [-16.1, 25.3], [-15.3, 25.3], [1.7, 25.4], [2.5, 25.4], [-3.3, 24.7], [-18.4, 24.6]]) up(...q, () => HW.can(k, .28, .65));
  for (const y of [18.3, 17.5, 16.7, 15.9]) up(-18.4, y, () => { k.cyl(.24, .7, 'gold', 0, 0, .35, 18); k.add(new T.CircleGeometry(.19, 14), 'ceram', 0, 0, .71); }); // audio capacitors
  up(-13.6, 40.7, () => HW.ic(k, .7, .7, .1, 8, 1)); for (let i = 0; i < 6; i++) up(-16.75, 30.6 + i * 1.3, () => HW.ic(k, .5, .55, .1, 4));
  /* AM4 socket: contact field, sliding cover, lever, cooler bracket */
  B(5.5, 5.1, .22, 'cream', ...CPU); B(5.2, 4.7, .28, 'white', ...CPU, .2); B(4.2, 4.2, .02, 'dark', ...CPU, .47); for (let i = 0; i < 20; i++) B(.035, 4, .012, 'cream', CPU[0] - 1.9 + i * .2, CPU[1], .485), B(4, .035, .012, 'cream', CPU[0], CPU[1] - 1.9 + i * .2, .485);
  k.cyl(.075, 5.2, 'tin', CPU[0] + 2.95, CPU[1], z + .42, 10, .075, PI / 2).cyl(.075, 1.4, 'tin', CPU[0] + 2.4, CPU[1] - 2.6, z + .42, 10, .075, 0, PI / 2).box(.35, .6, .14, 'tin', CPU[0] + 3.1, CPU[1] + 2.5, z + .5);
  for (const s of [-1, 1]) { B(10.2, .95, .22, 'plastic', CPU[0], CPU[1] + s * 3.9); B(6.4, .5, .5, 'plastic', CPU[0], CPU[1] + s * 3.8); for (const t of [-1, 1]) { B(1.3, 1.3, .5, 'plastic', CPU[0] + t * 4.4, CPU[1] + s * 3.9); k.cyl(.24, .62, 'tin', CPU[0] + t * 4.4, CPU[1] + s * 3.9, z + .33, 18); } }
  /* DIMM slots with contacts and latches */
  RAMX.forEach((x, i) => { const c = i % 2 ? 'grey' : 'slot'; for (const s of [-1, 1]) B(.2, 13.9, .8, c, x + s * .24, 34); B(.6, 13.9, .28, c, x, 34); for (let j = 0; j < 68; j++) if (Math.abs(j - 38) > 1) for (const s of [-1, 1]) k.box(.05, .1, .45, 'gold', x + s * .115, 27.5 + j * .192, z + .5); B(.62, .34, .8, c, x, 34.75); for (const s of [-1, 1]) { B(.66, .9, .95, c, x, 34 + s * 7.25); k.box(.5, .55, 1.25, 'white', x, 34 + s * 7.45, z + 1.1, s * -.2); k.box(.5, .2, .5, 'white', x, 34 + s * 7.75, z + 1.6); } });
  /* PCIe slots: steel-reinforced x16 on top, contacts, retention latch */
  const slot = (y, l, m, latch) => { for (const s of [-1, 1]) B(l, .2, 1.05, m, -15.6 + l / 2, y + s * .27); B(l, .74, .4, 'dark', -15.6 + l / 2, y); for (const e of [0, l]) B(.2, .74, 1.05, m, -15.6 + e, y); B(.18, .5, 1, m, -14.2, y); for (let i = 0; i < l / .1 - 4; i++) for (const s of [-1, 1]) k.box(.04, .03, .4, 'gold', -15.35 + i * .1, y + s * .155, z + .75); if (latch) { B(1.5, .55, .5, 'dark', -15.6 + l + .8, y); k.box(.9, .5, 1.05, 'dark', -15.6 + l + 1, y, z + .7, 0, .25); } };
  slot(SLOT, 8.9, 'tin', 1); slot(SLOT - 4.06, 2.5, 'slot'); slot(SLOT - 6.09, 8.9, 'slot', 1); slot(SLOT - 8.12, 2.5, 'slot');
  for (let i = 0; i < 4; i++) for (const s of [-1, 1]) B(.3, .12, .12, 'tin', -14.6 + i * 2.2, SLOT + s * .43);
  /* M.2 */
  B(.55, 2.2, .42, 'dark', -14.6, 26.2); for (let i = 0; i < 30; i++) B(.12, .035, .03, 'gold', -14.28, 25.25 + i * .064, .1); for (const x of [-10.2, -8.2, -6.2]) k.cyl(.28, .06, 'gold', x, 26.2, z + .03, 24); k.on(at(-6.2, 26.2, z + .05), () => { k.cyl(.22, .25, 'gold', 0, 0, .12, 6); k.on(at(0, 0, .24), () => HW.screw(k, .2)); });
  /* chipset heatsink, battery, SATA, power sockets, headers */
  k.box(5, 5, .35, 'sink', .4, 17.2, z + .3); for (let i = 0; i < 11; i++) k.box(4.9, .2, .75, 'sink', .4, 14.95 + i * .45, z + .8); for (const s of [-1, 1]) k.cyl(.25, .8, 'white', .4 + s * 2.75, 17.2 + s * 2.75, z + .4, 14).box(.7, .7, .12, 'sink', .4 + s * 2.6, 17.2 + s * 2.6, z + .25);
  k.cyl(1.15, .3, 'dark', -5, 21.6, z + .15, 40).cyl(1, .32, 'tin', -5, 21.6, z + .4, 48).add(new T.CircleGeometry(.96, 40), 'tBat', -5, 21.6, z + .565).box(.5, .3, .5, 'tin', -5, 22.7, z + .35);
  for (const y of [15.1, 17.1, 19.1]) k.on(basis([0, 1, 0], [0, 0, 1], [1, 0, 0], [3.7, y, z + .65]), () => { k.box(1.75, 1.2, 1.3, 'dark', 0, 0, .65); for (const h of [-.3, .3]) { k.box(1.3, .34, .03, 'rubber', 0, h, 1.31); k.box(1.05, .08, .04, 'gold', 0, h - .04, 1.32).box(.08, .2, .04, 'gold', .5, h - .06, 1.32); } });
  up(4.3, 32.5, () => { HW.cells(k, 2, 12, 1.15, 'chip'); k.box(.1, .9, .8, 'chip', .55, 0, .75); }); up(-15.4, 42, () => { HW.cells(k, 4, 2, 1.15, 'chip'); k.box(.8, .1, .8, 'chip', 0, .5, .75); });
  up(4.6, 23.2, () => { HW.frame(k, .85, 2.5, .95, .08, 'blue'); k.box(.7, 2.35, .15, 'blue', 0, 0, .08); for (let i = 0; i < 10; i++) for (const s of [-.13, .13]) k.box(.05, .05, .7, 'gold', s, -.95 + i * .2, .4); });
  up(-3.2, 42, () => HW.header(k, 4, 1, 'white', 1)); up(-13, 26.8, () => HW.header(k, 4, 1, 'dark', 1)); up(-1.5, 12.7, () => HW.header(k, 4, 1, 'dark', 1)); up(-5.6, 12.7, () => HW.header(k, 4)); up(3.6, 12.85, () => HW.header(k, 5, 2)); up(-17, 12.7, () => HW.header(k, 5, 2)); for (const x of [-9, -11.2]) up(x, 12.7, () => HW.header(k, 5, 2)); up(-3.2, 22.1, () => HW.header(k, 2)); up(-13.5, 12.7, () => HW.header(k, 9));
  /* controllers: audio, LAN, Super I/O, BIOS, clock crystal, USB */
  up(-17, 20.4, () => HW.ic(k, .9, .9, .12, 12, 1)); up(-17.4, 22.9, () => HW.ic(k, .8, .8, .12, 12, 1)); up(-17.3, 14.8, () => HW.ic(k, .9, .9, .12, 12, 1)); up(-10.3, 14.4, () => HW.ic(k, 1.5, 1.5, .14, 24, 1)); up(-6.3, 14.9, () => HW.ic(k, .55, .55, .18, 4)); up(-2.6, 18.6, () => HW.ic(k, .5, .4, .1, 4)); up(-3.7, 14.8, () => HW.ic(k, .8, .8, .12, 10, 1)); up(1.8, 21.6, () => HW.ic(k, .6, .5, .1, 4));
  for (const [x, y] of [[-3.3, 16.6], [-16.2, 23.9], [2.2, 22.9]]) k.rbox(1, .42, .32, .14, 'tin', x, y, z + .18);
  k.box(.06, 15, .012, 'gold', -15.9, 20, z + .006); // audio isolation line
  for (const x of [-18.4, -7.2, 4.4]) for (const y of [13, 26.5, 41.9]) k.on(at(x, y, z), () => HW.screw(k, .34));
  /* small passives, kept clear of the big parts */
  const busy = [[-15.8, SLOT - .6, -4.8, SLOT + .6], [-15.8, 16.9, -4.8, 18.2], [-15.8, 19, -12.8, 20.2], [-15.8, 15, -12.8, 16.1], [-2.3, 14.4, 3.2, 20], [3.2, 13.8, 5.2, 24.6], [-14.9, 25, -14, 27.4], [-6.4, 20.3, -3.7, 22.9], [-19.2, 26.4, -16.3, 42.5], [-19, 12, 5, 13.5]];
  for (let i = 0; i < 640; i++) { const x = -18.8 + r() * 23.6, y = r() > .22 ? 13.5 + r() * 13.6 : 27.5 + r() * 14; if (y > 27 && (x < -3.4 && x > -16.4 && !(y < 29.6 && y > 28.8) || x > -2.8 && x < 1) || x > 3.3 && y > 29 && y < 36 || busy.some(b => x > b[0] && x < b[2] && y > b[1] && y < b[3])) continue; up(x, y, () => HW.smd(k, .13 + r() * .13), r() > .5 ? 0 : PI / 2); }
  k.bake();
}
/* ---------- CPU, cooler ---------- */
{
  const p = makePart('cpu', [0, 0, 27], [.5, .96]), k = kit(p), [x, y] = CPU;
  k.box(4, 4, .12, 'green', x, y, ZB + .68); k.rbox(3.7, 3.7, .3, .1, 'alu', x, y, ZB + .87); k.face(3.5, 3.5, 'tCpu', x, y, ZB + 1.03);
  const pin = new T.PlaneGeometry(.045, .28).rotateX(PI / 2), pin2 = pin.clone().rotateZ(PI / 2);
  for (let i = 0; i < 39; i++) for (let j = 0; j < 39; j++) { const u = i - 19, v = j - 19; if (Math.abs(u) < 7 && Math.abs(v) < 7 || Math.abs(u) > 17 && Math.abs(v) > 17) continue; k.add(pin, 'goldPin', x + u * .1, y + v * .1, ZB + .5); k.add(pin2, 'goldPin', x + u * .1, y + v * .1, ZB + .5); }
  M.goldPin = S(0xd9a93a, .3, .95, two); k.bake();
}
{
  const p = makePart('cooler', [0, 3, 40], [.4, .86]), k = kit(p), [x, y] = CPU, z = ZB + 1.05;
  k.cyl(1.9, 2.6, 'alu', x, y, z + 1.3, 48); k.cyl(1.6, .06, 'grey', x, y, z - .02, 40);
  const fin = new T.BoxGeometry(3, .07, 2.5).translate(3.25, 0, 0); for (let i = 0; i < 64; i++) k.add(fin, 'fins', x, y, z + 1.45, 0, 0, i / 64 * 2 * PI);
  for (let i = 0; i < 64; i++) k.add(new T.BoxGeometry(1.5, .055, 2.5).translate(4, 0, 0), 'fins', x, y, z + 1.45, 0, 0, (i + .5) / 64 * 2 * PI); // forked outer fins
  const s = new T.Shape(); s.absarc(0, 0, 5.2, 0, PI * 2); s.holes.push(disc(0, 0, 4.65)); k.plate(s, 1.7, 'plastic', at(x, y, z + 2.7), .08); k.cyl(1.55, .02, 'grey', x, y, z - .012, 40);
  const lip = new T.TorusGeometry(4.92, .28, 10, 64); k.add(lip, 'plastic', x, y, z + 4.4);
  for (let i = 0; i < 4; i++) { const a = i * PI / 2 + PI / 4, g = new T.BoxGeometry(3.4, .3, .3).translate(3, 0, 0); k.add(g, 'plastic', x, y, z + 2.85, 0, 0, a); }
  for (const u of [-4.4, 4.4]) for (const v of [-3.9, 3.9]) { k.cyl(.17, 2.2, 'tin', x + u, y + v, z + .9, 14); k.on(at(x + u, y + v, z + 1.95), () => HW.screw(k, .42)); class Coil extends T.Curve { getPoint(t, o = new T.Vector3()) { const a = t * 12 * PI; return o.set(Math.cos(a) * .31, Math.sin(a) * .31, t * 1.15); } } k.add(new T.TubeGeometry(new Coil(), 72, .045, 5), 'tin', x + u, y + v, z + .75); k.box(1.4, .9, .16, 'zinc', x + u * .86, y + v * .9, z + .5); }
  k.bake(); rotor(p, at(x, y, z + 3.7), 4.5, 1.7, 7, 'blade', 'tHub', 1.3);
}
/* ---------- memory in A2 + B2 ---------- */
[1, 3].forEach((s, i) => {
  const p = makePart(i ? 'ram2' : 'ram1', [i * 3.5, 0, 27 + i * 3], [.34 + i * .04, .76 + i * .04]), k = kit(p), x = RAMX[s], z = ZB;
  k.box(.13, 13.3, 3.1, 'pcb', x, 34, z + 2.05); for (const q of [-1, 1]) k.add(new T.PlaneGeometry(12.8, .42).applyMatrix4(basis([0, q, 0], [0, 0, -1], [-q, 0, 0], [x + q * .07, 34, z + .72])), 'tFing'); k.box(.16, .16, .45, 'dark', x, 34.75, z + .7);
  k.rbox(.62, 13.4, 3, .12, 'grey', x, 34, z + 2.55); for (const q of [-1, 1]) k.add(new T.PlaneGeometry(13.2, 2.4).applyMatrix4(basis([0, q, 0], [0, 0, 1], [q, 0, 0], [x + q * .315, 34, z + 2.5])), 'tRam');
  for (let j = 0; j < 9; j++) k.box(.7, .95, .55, 'sink', x, 28.4 + j * 1.4, z + 4.1); for (const q of [-1, 1]) { k.box(.72, 12.9, .12, 'sink', x, 34, z + 1.18); for (const y of [28, 40]) k.on(at(x + q * .3, y, z + 3.4, 0, q * PI / 2), () => k.cyl(.14, .06, 'tin', 0, 0, .03, 14)); } k.bake();
});
/* ---------- graphics card: length on X, fans face down ---------- */
{
  const p = makePart('gpu', [0, -5, 33], [.26, .72]), k = kit(p), y = SLOT, L = 23.6, x0 = -19.3, xm = x0 + L / 2;
  k.box(L - 1, .16, 10.9, 'pcb', xm + .3, y, -.45); for (const q of [-1, 1]) k.add(new T.PlaneGeometry(8.5, .85).applyMatrix4(basis([1, 0, 0], [0, 0, -q * q], [0, q, 0], [-11.2, y + q * .09, ZB + .68])), 'tFing'); k.box(8.5, .15, .85, 'pcb', -11.2, y, ZB + .68).box(.2, .22, .9, 'dark', -14.2, y, ZB + .66).box(.5, .16, 1.3, 'pcb', -6.2, y, ZB + .9);
  /* backplate: pressed ribs, vent slots, screws */
  const bp = new T.Shape(); [[x0 + .8, -5.9], [3.6, -5.9], [4.2, -5.2], [4.2, 4.6], [3.6, 5.3], [x0 + .8, 5.3]].forEach((q, i) => i ? bp.lineTo(...q) : bp.moveTo(...q)); bp.closePath();
  for (let i = 0; i < 7; i++) bp.holes.push(hole(.4 + i * .45, -3.4, .62 + i * .45, 2.8)); k.plate(bp, .16, 'plastic', basis([1, 0, 0], [0, 0, 1], [0, -1, 0], [0, y + .42, 0]), .03); k.add(new T.PlaneGeometry(17.6, 8.8).rotateX(-PI / 2), 'tBack', -9.5, y + .43, -.35);
  for (const [x, z] of [[-18, -5.2], [-18, 4.6], [-7, 4.75], [3.3, -5], [3.4, 4.5], [-9.6, -1.6], [-9.6, 1.6], [-6.4, -1.6], [-6.4, 1.6]]) k.on(at(x, y + .42, z, -PI / 2), () => HW.screw(k, .22, 'sink'));
  /* fin stack, heatpipes, base plate, memory + VRM glimpsed from the side */
  const fin = new T.BoxGeometry(.045, 1.75, 10); for (let i = 0; i < 118; i++) k.add(fin, 'fins', x0 + 1.4 + i * .185, y - 1.45, -.4); for (let i = 0; i < 30; i++) k.box(.7, .03, .05, 'fins', x0 + 1.6 + i * .74, y - .62, 4.62);
  class Pipe extends T.Curve { constructor(z, w) { super(); this.z = z; this.w = w; } getPoint(t, o = new T.Vector3()) { const a = (t - .5) * 2, e = Math.max(0, Math.abs(a) - .82) / .18; return o.set(xm + a * 10.6 * (1 - e * .02), y - .85 - 1 * Math.sin(Math.min(1, e) * PI / 2), this.z + this.w * a); } }
  for (const z of [-3.6, -1.2, 1.2, 3.6]) k.add(new T.TubeGeometry(new Pipe(z, .3), 40, .3, 12), 'copper'); k.box(5, .35, 5, 'copper', -8, y - .4, 0); for (const x of [-12, -4]) for (const z of [-2.8, 0, 2.8]) k.box(1.2, .14, 1.4, 'chip', x, y - .16, z);
  for (let i = 0; i < 7; i++) k.on(at(-1 + i * .82, y - .08, 4, PI / 2), () => HW.choke(k, .7));
  /* shroud with two shrouded fan openings and angular accents */
  const s = new T.Shape(); [[x0 + .8, -5.6], [3, -5.6], [4.3, -4.2], [4.3, 4], [3, 5.4], [-5.6, 5.4], [-6.3, 4.9], [-8.9, 4.9], [-9.6, 5.4], [x0 + .8, 5.4]].forEach((q, i) => i ? s.lineTo(...q) : s.moveTo(...q)); s.closePath();
  const fx = [-13.1, -2.1], down = basis([1, 0, 0], [0, 0, 1], [0, -1, 0], [0, y - 2.6, 0]); for (const x of fx) s.holes.push(disc(x, -.1, 4.75)); k.plate(s, 1, 'plastic', down, .14);
  k.rbox(L - 2, 2.3, .4, .12, 'plastic', xm + .1, y - 1.7, 5.2); k.box(L - 3.5, 1.2, .3, 'plastic', xm - .3, y - 2.1, -5.45); k.add(new T.PlaneGeometry(13, 1.63), 'tEdge', -11, y - 1.7, 5.42);
  for (const x of fx) { k.add(new T.TorusGeometry(4.82, .14, 10, 72).rotateX(PI / 2), 'sink', x, y - 3.6, -.1); const lip = new T.CylinderGeometry(4.75, 4.75, 1.1, 64, 1, true); k.add(lip, 'plastic', x, y - 3, -.1); for (let i = 0; i < 3; i++) k.add(new T.BoxGeometry(4.6, .18, .35).translate(2.5, 0, 0), 'plastic', x, y - 2.45, -.1, 0, i * 2 * PI / 3); }
  for (const q of [-1, 1]) { k.box(3.2, .14, .5, 'sink', -7.6, y - 3.64, q * 3.9, 0, q * .75).box(3, .14, .22, 'grey', -7.6, y - 3.66, q * 3, 0, q * .75); } for (const [x, z] of [[-18, -5], [-18, 4.7], [3, -4.6], [3, 4.6], [-7.6, 0]]) k.on(at(x, y - 3.6, z, PI / 2), () => HW.screw(k, .2, 'sink'));
  /* steel bracket with DVI, HDMI, DisplayPort and an exhaust grille */
  k.box(.12, 4.1, 11.6, 'tin', x0 - .38, y - .95, -.6).box(.95, 4.1, .12, 'tin', x0 - .5, y - .95, 5.2); for (const q of [0, -2.03]) k.on(at(x0 - .5, y + q, 5.26), () => HW.screw(k, .3));
  const out = (z, fn) => k.on(basis([0, 0, 1], [0, 1, 0], [-1, 0, 0], [x0 - .44, y - .1, z]), fn); out(-3.6, () => HW.dvi(k)); out(-.6, () => HW.hdmi(k)); out(1.9, () => HW.dp(k)); for (let i = 0; i < 13; i++) for (const q of [0, 1]) k.box(.04, .42, .48, 'dark', x0 - .45, y - 1.7 - q * .62, -5 + i * .7 + q * .35);
  /* 8-pin socket on the top edge */
  k.on(at(1.6, y - .75, 4.55), () => { k.box(2.4, 1.25, .6, 'dark', 0, 0, .25); HW.cells(k, 4, 2, 1, 'chip'); k.box(.7, .1, .7, 'chip', 0, -.5, .6); });
  k.bake(); for (const x of fx) rotor(p, at(x, y - 2.9, -.1, PI / 2), 4.6, 1.5, 11, 'blade', null, 1.15);
}
/* ---------- PSU + drive cage ---------- */
{
  const p = makePart('psu', [-12, -7, 30], [.34, .84]), k = kit(p), x = -13.35, y = 5.1, z = .3;
  const s = rect(-6.25, -7.5, 6.25, 7.5); s.holes.push(disc(0, 0, 5.75)); k.box(12.5, 8.4, .1, 'steel', x, y, z + 7.45).box(12.5, 8.4, .1, 'steel', x, y, z - 7.45).box(12.5, .1, 15, 'steel', x, y + 4.25, z).box(.1, 8.4, 15, 'steel', x + 6.2, y, z);
  k.plate(s, .1, 'steel', basis([1, 0, 0], [0, 0, 1], [0, -1, 0], [x, y - 4.2, z])); k.face(14.8, 8.3, 'vent', x - 6.22, y, z, 0, -PI / 2);
  for (const r of [1.1, 1.8, 2.5, 3.2, 3.9, 4.6, 5.3, 6]) k.add(new T.TorusGeometry(r, .065, 8, 64).rotateX(PI / 2), 'sink', x, y - 4.38, z); k.cyl(1, .1, 'sink', x, y - 4.4, z, 32, 1, PI / 2); for (const a of [-5.4, 5.4]) for (const b of [-5.4, 5.4]) k.on(at(x + a, y - 4.3, z + b, PI / 2), () => HW.screw(k, .3, 'sink')); for (const a of [0, PI / 2]) k.box(12, .13, .13, 'sink', x, y - 4.3, z, 0, a + PI / 4);
  k.on(basis([0, 0, 1], [0, 1, 0], [-1, 0, 0], [x - 6.25, y + 1.6, z - 4.7]), () => { // C14 inlet and rocker switch
    HW.frame(k, 3.1, 2.9, .3, .3, 'plastic'); k.box(2.6, 2.4, .05, 'dark', 0, 0, .04); for (const [a, b] of [[-.55, -.25], [.55, -.25], [0, .35]]) k.box(.16, .5, .28, 'tin', a, b, .16); for (const q of [-1, 1]) k.on(at(q * 2.05, 0, 0), () => HW.screw(k, .26, 'sink'));
    k.on(at(3.4, 0, 0), () => { HW.frame(k, 1.5, 2.2, .26, .16, 'plastic'); k.box(1.1, .95, .26, 'dark', 0, .45, .16, .2).box(1.1, .95, .26, 'dark', 0, -.45, .12, .2); k.box(.05, .32, .02, 'white', 0, .5, .3, .2); k.add(new T.TorusGeometry(.14, .025, 6, 20), 'white', 0, -.5, .265, .2); }); });
  k.add(new T.PlaneGeometry(9.8, 6.7), 'tSpec', x, y, z - 7.52, 0, PI); for (const a of [-5.7, 5.7]) for (const q of [-1, 1]) for (const b of [-3.6, 3.6]) k.on(at(x + a, y + b, z + q * 7.5, 0, q > 0 ? 0 : PI), () => HW.screw(k, .2, 'sink')); k.box(12.55, .03, 14.6, 'dark', x, y - 3.9, z);
  k.add(new T.PlaneGeometry(12.2, 6.67), 'tPsu', x, y, z + 7.52); k.rbox(.5, 3.4, 5, .2, 'rubber', x + 6.35, y, z - 3.6); for (let i = 0; i < 9; i++) for (let j = 0; j < 5; j++) k.box(.04, .3, .5, 'dark', x + 6.26, y - 1.6 + j * .8, z + 1 + i * .72); k.box(10, 6, 12, 'dark', x - .5, y + .8, z);
  k.bake(); rotor(p, at(x, y - 3.4, z, PI / 2), 5.5, 1.8, 7, 'blade', null, 1.4);
}
{
  const p = makePart('cage', [10, -8, 24], [.34, .84]), k = kit(p);
  for (const z of [-5.4, 5.4]) k.box(11, 8, .1, 'steelIn', 6.4, 4.6, z); for (const y of [.6, 8.6]) k.box(11, .1, 10.8, 'steelIn', 6.4, y, 0);
  for (const y of [2.6, 6.3]) { k.box(11.4, .35, 10.2, 'plastic', 6.4, y - 1.1, 0); k.box(.5, 2.6, 10.2, 'plastic', 12, y, 0); k.box(.2, 1, 4, 'sink', 12.3, y, 0); for (let i = 0; i < 6; i++) k.box(.06, .18, 1.3, 'rubber', 12.27, y + .95, -4 + i * 1.6); for (const q of [-1, 1]) for (const x of [3, 8]) k.cyl(.2, .5, 'tin', x, y - .7, q * 4.9, 12); }
  for (const z of [-5.47, 5.47]) for (const y of [2.6, 6.3]) for (const x of [2.6, 5.4, 8.2]) k.box(1.7, .4, .03, 'dark', x, y, z);
  k.bake();
}

/* ---------- cables: control points ride on the parts they touch, so they stretch as the build opens ----------
   point = [part, x, y, z, pullX, pullY, pullZ] — pull is how far the plug backs out of its socket at full explode */
const cables = [];
function makeCable(id, runs) {
  const p = makePart(id, [0, 0, 0], [0, 1], { cable: 1 }); p.runs = runs.map(r => {
    const N = r.n || 56, R = 5, geo = new T.BufferGeometry(), idx = [];
    const st = r.strands; geo.setAttribute('position', new T.BufferAttribute(new Float32Array(st.length * (N + 1) * R * 3), 3)); geo.setAttribute('normal', new T.BufferAttribute(new Float32Array(st.length * (N + 1) * R * 3), 3)); geo.setAttribute('uv', new T.BufferAttribute(new Float32Array(st.length * (N + 1) * R * 2), 2));
    st.forEach((_, s) => { const o = s * (N + 1) * R; for (let i = 0; i < N; i++) for (let j = 0; j < R; j++) { const a = o + i * R + j, b = o + i * R + (j + 1) % R; idx.push(a, b, a + R, b, b + R, a + R); } });
    geo.setIndex(idx); const m = addMesh(p, geo, r.mat || 'sleeve'); m.frustumCulled = false; p.pre.forEach(d => d.frustumCulled = false);
    const g = new T.Group(); p.group.add(g); if (r.plug) { const k = kit(p, g); if (r.cells) k.on(at(0, 0, .8, 0, PI), () => HW.cells(k, ...r.cells, 1.6, 'plugM', 1)); else k.box(...r.plug, 'plugM', 0, 0, 0); if (r.clip) { const [w, h, d, x, y, z] = r.clip; k.box(w, h, d, 'plugM', x, y, z); k.box(w * .9, h * .9, .12, 'plugM', x * 1.25, y * 1.25, z - d * .5); } k.bake(); }
    return { ...r, N, R, geo, g, vec: r.pts.map(() => new T.Vector3()) };
  }); cables.push(p);
}
M.plugM = S(0x1c1d20, .42, .02);
const ribbon = (cols, rows, d) => { const a = []; for (let i = 0; i < cols; i++) for (let j = 0; j < rows; j++) a.push([(i - (cols - 1) / 2) * d, (j - (rows - 1) / 2) * d]); return a; };
const P0 = (y, z) => ['psu', -7.1, y, z];
makeCable('c24', [{ rad: .19, side: [0, 1, 0], strands: ribbon(12, 2, .42), plug: 1, cells: [2, 12], clip: [.3, 1.2, 1.2, .62, 0, 0],
  pts: [['board', 4.3, 32.5, ZB + 1.6, 0, 0, 5], ['board', 4.4, 32.5, ZB + 3.4, 0, 0, 5], ['board', 6, 32.5, -2.9, 1, 0, 3], ['case', 7.5, 32.4, -5.2], ['case', 7.6, 31, -8.9], ['case', 6.5, 18, -9], ['case', 0, 7, -8.6], P0(5.2, -3.4)] }]);
makeCable('ceps', [{ rad: .18, side: [1, 0, 0], strands: ribbon(4, 2, .4), plug: 1, cells: [4, 2], clip: [1, .3, 1.2, 0, .6, 0],
  pts: [['board', -15.4, 42, ZB + 1.6, 0, 0, 5], ['board', -15.4, 42.1, ZB + 3, 0, 0, 5], ['board', -15.1, 43.3, -4.2, 0, 1, 1], ['case', -14.8, 43.5, -7.4], ['case', -14.4, 41.5, -8.9], ['case', -14, 24, -9], ['case', -9, 9, -8.8], P0(6.4, -4.2)] }]);
makeCable('cpcie', [{ rad: .18, side: [1, 0, 0], strands: ribbon(4, 2, .4), plug: 1, cells: [4, 2], clip: [1, .3, 1.2, 0, .6, 0],
  pts: [['gpu', 1.6, SLOT - .75, 6.1, 0, 0, 5], ['gpu', 1.6, SLOT - .9, 7.7, 0, 0, 5], ['gpu', 4.4, SLOT - 1.9, 7.6, 2, 0, 2], ['case', 7.6, 19.6, 1], ['case', 7.5, 19, -6.5], ['case', 6.6, 16.5, -8.9], ['case', 1, 6.4, -8.6], P0(4, -2.4)] }]);
const thin = (x = .1) => [[-x, 0], [x, 0], [0, x * 1.6]], run = (pts, o) => ({ rad: .09, side: [1, 0, 0], strands: thin(), plug: [1.05, .5, .9], pts, ...o });
makeCable('cfans', [
  run([['board', -1.5, 12.7, ZB + .9, 0, 0, 4], ['board', -1.5, 12.4, ZB + 2, 0, 0, 4], ['case', .6, 11.4, -6.2], ['case', 1.5, 12, -8.6], ['case', 10, 20, -8.8], ['fan2', 15.2, 24, -5.6]]),
  run([['fan2', 15.2, 24.2, -5.7], ['case', 12.6, 28, -8.4], ['fan1', 15.2, 36, -5.6]], { plug: 0 }), run([['fan2', 15.2, 23.8, -5.7], ['case', 12.6, 17, -8.4], ['fan3', 15.2, 11.8, -5.6]], { plug: 0 })]);
makeCable('crear', [run([['board', -13, 26.8, ZB + .9, 0, 0, 4], ['board', -13.2, 26.9, ZB + 2.3, 0, 0, 4], ['board', -15.6, 27.8, -1.6], ['rearfan', -17.4, 30, .2]])]);
makeCable('ccool', [run([['board', -3.2, 42, ZB + .9, 0, 0, 4], ['board', -3.3, 41.8, ZB + 2.2, 0, 0, 4], ['cooler', -4.2, 39.4, -2.6], ['cooler', -5.6, 37.7, -2.7]])]);
makeCable('cio', [
  run([['board', 4.6, 23.2, ZB + 1.3, 0, 0, 4], ['board', 4.8, 23.2, ZB + 2.8, 0, 0, 4], ['case', 7.4, 23, -5.4], ['case', 8, 24, -8.6], ['case', 12, 38, -8.6], ['case', 15.4, 43.7, 1]], { rad: .3, strands: [[0, 0]], plug: [.9, 2, .9] }),
  run([['board', 3.6, 12.85, ZB + .9, 0, 0, 4], ['board', 3.6, 12.6, ZB + 1.9, 0, 0, 4], ['case', 4, 11.35, -6.6], ['case', 5, 12, -8.8], ['case', 11, 34, -9], ['case', 15.4, 43.7, 3]], { plug: [1.35, .6, .9] }),
  run([['board', -17, 12.7, ZB + .9, 0, 0, 4], ['board', -16.8, 12.3, ZB + 1.9, 0, 0, 4], ['case', -2.4, 11.4, -6.4], ['case', -1, 11.5, -8.7], ['case', 9.5, 32, -9.2], ['case', 15.4, 43.7, -4]], { rad: .15, strands: [[0, 0]], plug: [1.3, .6, .9] })]);

const _t = new T.Vector3(), _n = new T.Vector3(), _b = new T.Vector3(), _u = new T.Vector3();
function layCables(e) {
  for (const p of cables) for (const r of p.runs) {
    r.pts.forEach(([id, x, y, z, a = 0, b = 0, c = 0], i) => r.vec[i].set(x + a * e, y + b * e, z + c * e).add(parts[id].off));
    r.g.position.copy(r.vec[0]); const pts = new T.CatmullRomCurve3(r.vec, false, 'centripetal').getPoints(r.N);
    const P = r.geo.attributes.position.array, Q = r.geo.attributes.normal.array, row = (r.N + 1) * r.R; _n.set(...r.side);
    for (let i = 0; i <= r.N; i++) {
      _t.subVectors(pts[Math.min(i + 1, r.N)], pts[Math.max(i - 1, 0)]).normalize(); _n.addScaledVector(_t, -_n.dot(_t)).normalize(); _b.crossVectors(_t, _n);
      const f = i / r.N, tight = 1 - .3 * Math.sin(Math.min(1, f * 5) * PI / 2);
      for (let s = 0; s < r.strands.length; s++) { const [u, v] = r.strands[s];
        for (let j = 0; j < r.R; j++) { const a = j / r.R * 2 * PI, c = Math.cos(a), d = Math.sin(a), k = (s * row + i * r.R + j) * 3;
          _u.copy(_n).multiplyScalar(c).addScaledVector(_b, d); Q[k] = _u.x; Q[k + 1] = _u.y; Q[k + 2] = _u.z;
          const m = u * tight, w = v * tight; P[k] = pts[i].x + _n.x * m + _b.x * w + _u.x * r.rad; P[k + 1] = pts[i].y + _n.y * m + _b.y * w + _u.y * r.rad; P[k + 2] = pts[i].z + _n.z * m + _b.z * w + _u.z * r.rad; } }
    }
    r.geo.attributes.position.needsUpdate = r.geo.attributes.normal.needsUpdate = true; r.geo.computeBoundingSphere(); r.geo.boundingBox = null;
  }
}
layCables(0);
root.updateMatrixWorld(true);
for (const p of order) { const b = new T.Box3().setFromObject(p.group); p.center = b.getCenter(new T.Vector3()); p.radius = b.getSize(new T.Vector3()).length() / 2; }
