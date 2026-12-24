// Shared stage: materials, instanced beads, labels, camera rig.
// Every film is a pure function of time, so any frame can be drawn in any order.
const PAL = { cream: 0xf6e3c5, coral: 0xf0553a, teal: 0x2fa3a0, mustard: 0xe5a52c, rose: 0xb8405a, fog: 0x4a1423 };
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, k) => a + (b - a) * k;
const ss = (a, b, t) => { const k = clamp((t - a) / (b - a)); return k * k * (3 - 2 * k); };
// Keyframes with eased segments: K(t, [[time, value], ...])
const K = (t, keys) => {
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) if (t < keys[i][0]) return lerp(keys[i - 1][1], keys[i][1], ss(keys[i - 1][0], keys[i][0], t));
  return keys[keys.length - 1][1];
};
// Repeatable random number in 0..1 for an index
const rnd = n => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };

const Stage = {
  init(canvas) {
    const r = this.r = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
    r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap;
    r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 1.12;
    this.canvas = canvas;
    const s = this.scene = new THREE.Scene();
    s.fog = new THREE.Fog(PAL.fog, 10, 40);
    s.background = this.backdrop();
    this.cam = new THREE.PerspectiveCamera(30, 1.6, .1, 900);
    s.add(new THREE.HemisphereLight(0xffd9c4, 0x5a1730, 1.25));
    const key = this.key = new THREE.DirectionalLight(0xfff0dc, 3);
    key.position.set(6, 13, 9); key.castShadow = true; key.shadow.mapSize.set(2048, 2048);
    Object.assign(key.shadow.camera, { left: -10, right: 10, top: 10, bottom: -10, near: 1, far: 40 });
    key.shadow.bias = -.0006; key.shadow.normalBias = .03; key.shadow.radius = 5; s.add(key);
    const rim = new THREE.DirectionalLight(0x7fd8d0, 1.1); rim.position.set(-8, 3, -9); s.add(rim);
    // Crowd: soft lumps drifting in the distance, as in a packed cell
    this.crowd = new Beads(150, 0x8f2f48, { geo: lump(), rough: .9 }); this.crowd.mesh.castShadow = this.crowd.mesh.receiveShadow = false; s.add(this.crowd.mesh);
    this.motes = new Beads(260, PAL.cream, { seg: 1 }); this.motes.mesh.castShadow = false; s.add(this.motes.mesh);
    this.view = { th: 0, ph: 0, z: 1 };
    this.labels = [];
  },
  backdrop() {
    const c = document.createElement('canvas'); c.width = 512; c.height = 320; const g = c.getContext('2d');
    const q = g.createRadialGradient(290, 110, 10, 256, 160, 330);
    q.addColorStop(0, '#8a2f3c'); q.addColorStop(.45, '#561827'); q.addColorStop(1, '#260a13');
    g.fillStyle = q; g.fillRect(0, 0, 512, 320);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
  },
  size(w, h, dpr) { this.w = w; this.h = h; this.r.setPixelRatio(dpr); this.r.setSize(w, h, false); this.cam.aspect = w / h; },
  // c: th, ph in degrees; w, h = world size that must stay in frame; fov = lens
  shoot(c, t) {
    const v = this.view, cam = this.cam, fov = c.fov || 30, D = Math.PI / 180;
    // Films with a written question keep clear space for it: at the left on wide screens, on top of tall ones
    const wide = cam.aspect > 1.15, px = this.pad && wide ? .32 : 0, py = this.pad && !wide ? .34 : 0, ft = this.pad && this.foot || 0;
    if (this.pad) cam.setViewOffset(this.w, this.h, -this.w * px / 2, this.h * (ft - py) / 2, this.w, this.h); else cam.clearViewOffset();
    const viewH = Math.max(c.h / (1 - py - ft), c.w / cam.aspect / (1 - px)) * v.z, d = viewH / 2 / Math.tan(fov * D / 2);
    const th = (c.th + v.th) * D, ph = clamp(c.ph + v.ph, -89.5, 89.5) * D, [x, y, z] = c.at;
    cam.fov = fov; cam.near = Math.max(.1, d - 60); cam.far = d + 80; cam.updateProjectionMatrix();
    cam.position.set(x + d * Math.sin(th) * Math.cos(ph), y + d * Math.sin(ph), z + d * Math.cos(th) * Math.cos(ph));
    cam.lookAt(x, y, z);
    this.scene.fog.near = d + 1; this.scene.fog.far = d + 26;
    this.viewH = viewH;
    // Crowd sits in a shell; anything near the line of sight is shrunk away
    const p = cam.position, dir = new THREE.Vector3(x, y, z).sub(p).normalize(), q = new THREE.Vector3();
    const place = (b, n, r0, r1, size, clear) => {
      for (let i = 0; i < n; i++) {
        const a = rnd(i + r0) * 6.283 + t * .008 * (rnd(i) - .5), u = rnd(i * 3.3 + r0) * 2 - 1, R = r0 + (r1 - r0) * rnd(i * 7.7), k = Math.sqrt(1 - u * u);
        q.set(R * k * Math.cos(a) + .4 * Math.sin(t * .3 + i), R * u + .4 * Math.sin(t * .23 + i * 2), R * k * Math.sin(a));
        const X = q.x, Y = q.y, Z = q.z; q.sub(p); const along = q.dot(dir), off = q.addScaledVector(dir, -along).length();
        const s = along > d + 5 ? 1 : clamp((off - clear) / 3);
        b.set(i, X, Y, Z, s * size * (.5 + rnd(i * 5.1)));
      }
      b.done(n);
    };
    place(this.crowd, 150, 15, 30, 1.15, viewH * .9); place(this.motes, 260, 4, 20, .032, 0);
    for (const l of this.labels) if (l.visible) { const H = l.px / this.h * viewH; l.scale.set(H * l.ar, H, 1); }
  },
  draw() { this.r.render(this.scene, this.cam); }
};

// Matte, slightly translucent-looking skin: edges glow as if light passed through
function skin(color, o = {}) {
  const m = new THREE.MeshStandardMaterial({ color, roughness: o.rough ?? .5, metalness: 0, transparent: !!o.alpha, opacity: o.alpha ?? 1 });
  if (o.alpha) m.depthWrite = false;
  m.onBeforeCompile = s => {
    s.fragmentShader = s.fragmentShader.replace('#include <emissivemap_fragment>', `
      float edge = pow(1. - saturate(dot(normalize(vViewPosition), normal)), 2.4);
      totalEmissiveRadiance += (diffuseColor.rgb * .6 + vec3(.16, .05, .05)) * edge;
      ${o.alpha ? 'diffuseColor.a = opacity * (.25 + 3. * edge);' : ''}`);
  };
  return m;
}
function lump() {
  const g = new THREE.SphereGeometry(1, 22, 15), p = g.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), y = p.getY(i), z = p.getZ(i), k = 1 + .22 * Math.sin(3.1 * x + 1) * Math.sin(2.7 * y) + .16 * Math.sin(4.3 * z + 2 * x);
    p.setXYZ(i, x * k, y * k, z * k);
  }
  g.computeVertexNormals(); return g;
}

class Beads {
  constructor(max, color, o = {}) {
    const g = o.geo || new THREE.IcosahedronGeometry(1, o.seg ?? 3);
    if (!o.geo) g.setAttribute('normal', g.attributes.position.clone());
    this.mesh = new THREE.InstancedMesh(g, skin(o.tint ? 0xffffff : color, o), max);
    this.mesh.frustumCulled = false; this.mesh.castShadow = this.mesh.receiveShadow = !o.alpha;
    this.a = this.mesh.instanceMatrix.array; this.max = max;
    if (o.tint) { this.mesh.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(max * 3).fill(1), 3); this.c = this.mesh.instanceColor.array; }
    this.mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
  }
  set(i, x, y, z, sx, sy = sx, sz = sx) {
    const a = this.a, o = i * 16;
    a[o] = sx; a[o + 5] = sy; a[o + 10] = sz; a[o + 15] = 1;
    a[o + 1] = a[o + 2] = a[o + 3] = a[o + 4] = a[o + 6] = a[o + 7] = a[o + 8] = a[o + 9] = a[o + 11] = 0;
    a[o + 12] = x; a[o + 13] = y; a[o + 14] = z;
  }
  // Rod from p to q; geometry must be a unit cylinder along y
  rod(i, p, q, r) {
    const d = new THREE.Vector3(q[0] - p[0], q[1] - p[1], q[2] - p[2]), L = d.length() || 1e-4;
    M.compose(new THREE.Vector3((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, (p[2] + q[2]) / 2), Q.setFromUnitVectors(UP, d.divideScalar(L)), new THREE.Vector3(r, L, r)).toArray(this.a, i * 16);
  }
  tint(i, c) { this.c[i * 3] = c.r; this.c[i * 3 + 1] = c.g; this.c[i * 3 + 2] = c.b; }
  done(n) { this.mesh.count = n; this.mesh.instanceMatrix.needsUpdate = true; if (this.c) this.mesh.instanceColor.needsUpdate = true; }
}
const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), UP = new THREE.Vector3(0, 1, 0);
const cyl = () => new THREE.CylinderGeometry(1, 1, 1, 14);
const col = h => new THREE.Color(h);

// Text that always faces the camera at a fixed on-screen size
function label(px = 40, color = '#fbeedd') {
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ transparent: true, depthTest: false, fog: false, toneMapped: false }));
  s.renderOrder = 9; s.base = px; s.px = px; s.ar = 1; const cache = {};
  s.say = (txt, x, y, z, op = 1) => {
    s.visible = op > .01; if (!s.visible) return;
    s.position.set(x, y, z); s.material.opacity = op;
    s.px = s.base * clamp(Stage.h / 520, .72, 2.4);
    if (s.txt !== txt) {
      s.txt = txt;
      if (!cache[txt]) {
        const c = document.createElement('canvas'), g = c.getContext('2d'), f = '600 72px "Familjen Grotesk",sans-serif';
        g.font = f; c.width = Math.ceil(g.measureText(txt).width) + 40; c.height = 100;
        g.font = f; g.textBaseline = 'middle'; g.fillStyle = color; g.shadowColor = '#260a13'; g.shadowBlur = 12; g.fillText(txt, 20, 52);
        const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; cache[txt] = { t, ar: c.width / 100 };
      }
      s.material.map = cache[txt].t; s.ar = cache[txt].ar; s.material.needsUpdate = true;
    }
  };
  Stage.labels.push(s); return s;
}
