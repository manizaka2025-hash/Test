// Farmhouse courtyard: house, garage barn, paving, fences, trees, grass, sky and three lighting moods.
import * as THREE from 'three';
import { V, box, rbox, cyl, plane, tube, H, rng, canvasTex, Part } from './kit.js';

const R = rng(11), rr = (a, b) => a + (b - a) * R();
const mat = (name, color, roughness = .9, o = {}) => Object.assign(new THREE.MeshStandardMaterial({ color, roughness, ...o }), { name });

export const MOODS = {
  afternoon: { sun: [16, 15, 19], sunC: '#fff1d8', sunI: 3.6, top: '#2f6fb5', mid: '#8fbbdc', hor: '#e3e7de', env: 1.15, fog: '#cbd6d6', exp: 1.25, win: .05, lamp: 0, stars: 0 },
  golden: { sun: [17, 11, 25], sunC: '#ffc489', sunI: 4.4, top: '#3f5f91', mid: '#c79d8b', hor: '#ffd195', env: 1.25, fog: '#e0b793', exp: 1.22, win: 1.1, lamp: 6, stars: 0 },
  night: { sun: [-14, 20, 16], sunC: '#93aede', sunI: .55, top: '#060b18', mid: '#111d33', hor: '#2b3750', env: 1.6, fog: '#141d2e', exp: 1.9, win: 2.6, lamp: 22, stars: 1 }
};

export function buildFarm(scene, renderer) {
  const F = new THREE.Group(); F.name = 'farmhouse'; scene.add(F);
  /* sky */
  const skyU = { top: { value: new THREE.Color() }, mid: { value: new THREE.Color() }, hor: { value: new THREE.Color() }, sun: { value: V(0, 1, 0) }, sunC: { value: new THREE.Color() }, stars: { value: 0 }, ground: { value: new THREE.Color('#6d705a') }, disc: { value: 1 } };
  const skyM = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: skyU, vertexShader: 'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: `varying vec3 d;uniform vec3 top,mid,hor,sun,sunC,ground;uniform float stars,disc;
    float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
    float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
    float fbm(vec2 p){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*n(p);p=p*2.03+7.1;a*=.5;}return s;}
    void main(){vec3 v=normalize(d);float y=max(v.y,0.);vec3 c=mix(hor,mid,smoothstep(0.,.28,y));c=mix(c,top,smoothstep(.2,.85,y));
    float s=max(dot(v,normalize(sun)),0.);c+=sunC*(pow(s,8.)*.16+pow(s,60.)*.25)*(1.-stars*.7);
    if(v.y>.01){vec2 p=v.xz/(v.y+.16);float cl=smoothstep(.5,.78,fbm(p*1.15+3.));float li=fbm(p*1.15+3.+normalize(sun).xz*.12);vec3 cc=mix(mix(hor,vec3(1.),.45),mix(mid,hor,.3)*.85,smoothstep(.45,.85,li));cc=mix(cc,mid*1.3,stars);c=mix(c,cc,cl*.72*smoothstep(.02,.2,v.y));
    c+=stars*step(.9975,h(floor(v.xz/(v.y+.3)*170.)))*.7*(1.-cl);}
    c+=disc*sunC*smoothstep(.9993,.9997,s)*(stars>.5?1.2:9.);
    if(v.y<0.)c=mix(hor*.8,ground*dot(hor,vec3(.4)),smoothstep(0.,-.1,v.y));gl_FragColor=vec4(c,1.);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
    }` });
  const sky = new THREE.Mesh(new THREE.SphereGeometry(320, 48, 24), skyM); sky.name = 'sky'; F.add(sky);
  const envScene = new THREE.Scene(), envSky = new THREE.Mesh(new THREE.SphereGeometry(50, 48, 24), skyM); envScene.add(envSky);
  { const w = new THREE.Mesh(box(34, 9, 1), new THREE.MeshBasicMaterial({ color: '#8d8a80' })); w.position.set(-4, 3, -24); envScene.add(w); const t = new THREE.Mesh(new THREE.CylinderGeometry(42, 42, 7, 40, 1, true), new THREE.MeshBasicMaterial({ color: '#20291a', side: THREE.BackSide })); t.position.y = 1; envScene.add(t); envScene.userData.k = [w.material, t.material]; }
  const pm = new THREE.PMREMGenerator(renderer);

  /* textures */
  const speck = (base, cols, n, size) => canvasTex(512, 512, (c, w) => { c.fillStyle = base; c.fillRect(0, 0, w, w); for (let i = 0; i < n; i++) { c.fillStyle = cols[i % cols.length]; c.globalAlpha = rr(.25, .9); const s = rr(size[0], size[1]); c.beginPath(); c.ellipse(rr(0, w), rr(0, w), s, s * rr(.5, 1), rr(0, 3), 0, 7); c.fill(); } }, { rep: [1, 1] });
  const grassT = speck('#5d6b35', ['#4c5a2a', '#6f7d3e', '#7e8648', '#3f4d24', '#8d8b52'], 9000, [1, 3.4]); grassT.repeat.set(60, 60);
  const gravT = speck('#a89c86', ['#8d8270', '#bdb29c', '#cfc6b2', '#776d5d', '#a1917a'], 12000, [1, 4]); gravT.repeat.set(1 / 2.2, 1 / 2.2);
  const pave = b => canvasTex(1024, 1024, (c, w) => { const q = rng(3); c.fillStyle = b ? '#333' : '#756d60'; c.fillRect(0, 0, w, w); const s = 128; for (let y = 0; y < 8; y++) for (let x = 0; x < 4; x++) { const l = 186 + q() * 42, X = x * 2 * s + (y % 2 ? s : 0); for (const o of [0, -w]) { c.fillStyle = b ? `rgb(${l},${l},${l})` : `rgb(${l},${l * .955},${l * .875})`; c.beginPath(); c.roundRect(X + o + 4, y * s + 4, 2 * s - 8, s - 8, 9); c.fill(); } } for (let i = 0; i < 26000; i++) { c.fillStyle = q() > .5 ? 'rgba(255,255,255,.07)' : 'rgba(40,30,20,.1)'; c.fillRect(q() * w, q() * w, 3, 3); } }, { srgb: !b, rep: [1 / 4.8, 1 / 4.8] });
  const siding = canvasTex(256, 256, (c, w) => { c.fillStyle = '#ecebe4'; c.fillRect(0, 0, w, w); for (let i = 0; i < 4; i++) { const g = c.createLinearGradient(i * 64, 0, i * 64 + 14, 0); g.addColorStop(0, '#b9b7ae'); g.addColorStop(.15, '#fffef8'); g.addColorStop(.8, '#f7f5ee'); g.addColorStop(1, '#a9a79e'); c.fillStyle = g; c.fillRect(i * 64, 0, 14, w); } }, { rep: [1 / 1.6, 1 / 1.6] });
  const seam = canvasTex(256, 64, (c, w, h) => { c.fillStyle = '#8b9092'; c.fillRect(0, 0, w, h); c.fillStyle = '#c4c9ca'; c.fillRect(0, 0, 10, h); c.fillStyle = '#4e5355'; c.fillRect(10, 0, 12, h); }, { rep: [1 / .5, 1] });
  const wood = canvasTex(256, 256, (c, w) => { const q = rng(8); c.fillStyle = '#84654a'; c.fillRect(0, 0, w, w); for (let i = 0; i < 700; i++) { c.fillStyle = q() > .5 ? 'rgba(40,22,10,.13)' : 'rgba(230,190,150,.1)'; c.fillRect(0, q() * w, w, 1 + q() * 2); } }, { rep: [1, 1] });
  const stone = canvasTex(512, 256, (c, w, h) => { const q = rng(4); c.fillStyle = '#5b554d'; c.fillRect(0, 0, w, h); for (let y = 0; y < 5; y++) { let x = -20; while (x < w) { const k = 50 + q() * 60, l = 125 + q() * 65; c.fillStyle = `rgb(${l},${l * .95},${l * .87})`; c.beginPath(); c.roundRect(x + 3, y * 51 + 3, k - 6, 45, 10); c.fill(); x += k; } } }, { rep: [1 / 2, 1 / 1] });

  const M = {
    wall: mat('siding', '#ffffff', .78, { map: siding }), roof: mat('metal_roof', '#5d6468', .45, { map: seam, metalness: .45 }), trim: mat('trim', '#1e2221', .5), white: mat('white_trim', '#f3f1ea', .7),
    wood: mat('timber', '#ffffff', .85, { map: wood }), stone: mat('stone', '#ffffff', .95, { map: stone }), glass: mat('window', '#26323a', .08, { emissive: '#ffb765', emissiveIntensity: 0, metalness: .2 }),
    red: mat('barn_red', '#74352c', .85, { map: siding }), lamp: mat('lamp', '#fff0d0', .4, { emissive: '#ffc37a', emissiveIntensity: 0 }), hay: mat('hay', '#c9a458', 1), dirt: mat('soil', '#4b3b2b', 1), pot: mat('terracotta', '#a4583b', .85), door: mat('front_door', '#27433d', .5), steel: mat('galvanised', '#a2a8a9', .4, { metalness: .8 })
  };
  /* ground */
  const flat = (shape, m, y) => { const g = new THREE.ShapeGeometry(shape, 24); g.rotateX(-H); const me = new THREE.Mesh(g, m); me.position.y = y; me.receiveShadow = true; F.add(me); return me; };
  const gr = new THREE.Mesh(new THREE.CircleGeometry(300, 64), mat('grass', '#ffffff', 1, { map: grassT })); gr.geometry.rotateX(-H); gr.position.y = -.035; gr.receiveShadow = true; F.add(gr);
  const drive = new THREE.Shape(); drive.moveTo(-13, 11.3); drive.lineTo(16, 11.3); drive.bezierCurveTo(17.5, 11, 18, 5, 20, 2); drive.bezierCurveTo(28, -6, 45, -6, 90, -2); drive.lineTo(90, -8); drive.bezierCurveTo(45, -13, 26, -14, 15, -10); drive.bezierCurveTo(8, -8.6, -4, -9, -13, -9); drive.closePath();
  flat(drive, mat('gravel', '#ffffff', 1, { map: gravT, bumpMap: gravT, bumpScale: 1.4 }), -.012);
  const pad = new THREE.Shape(); pad.moveTo(-6.2, -4.8); pad.lineTo(6.2, -4.8); pad.lineTo(6.2, 4.8); pad.lineTo(-6.2, 4.8); pad.closePath();
  flat(pad, mat('pavers', '#ffffff', .85, { map: pave(false), bumpMap: pave(true), bumpScale: 1.6 }), .002);
  const Y = new Part('yard', F);
  for (const s of [1, -1]) { for (let i = 0; i < 26; i++) Y.add(rbox(.46, .1, .2, .03), M.stone, [-6.0 + i * .48, .0, s * 4.9]); for (let i = 0; i < 20; i++) Y.add(rbox(.2, .1, .46, .03), M.stone, [s * 6.3, .0, -4.56 + i * .48]); }
  // painted bay lines and wheel stops
  for (const z of [-2.6, 2.6]) Y.add(box(6.4, .004, .09), M.white, [0, .006, z]); for (const z of [-.87, .87]) Y.add(rbox(.16, .12, .8, .03), M.wood, [-3.0, .06, z]);
  // contact shadow under the vehicle
  const ao = new THREE.Mesh(plane(6.2, 3.3), new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, fog: false, color: '#000', opacity: .8, alphaMap: canvasTex(256, 128, (c, w, h) => { c.fillStyle = '#000'; c.fillRect(0, 0, w, h); c.filter = 'blur(12px)'; c.fillStyle = '#fff'; c.fillRect(38, 26, w - 76, h - 52); }, { srgb: false }) })); ao.rotation.x = -H; ao.position.y = .012; ao.renderOrder = 1; scene.add(ao);

  /* house */
  const K = new Part('house', F), Z = -15.5; // front wall plane at z = Z
  const gable = (w, h, rise, depth, m) => { const s = new THREE.Shape([[-w / 2, 0], [w / 2, 0], [w / 2, h], [0, h + rise], [-w / 2, h]].map(p => new THREE.Vector2(...p))); return [new THREE.ExtrudeGeometry(s, { depth, bevelEnabled: false }), m]; };
  const slab = (w, len, rise, m, p, along) => { const a = Math.atan2(rise, w), L = Math.hypot(w, rise) + .5; for (const s of [1, -1]) { const g = box(L, .12, len), c = [s * (w / 2 + .18 * Math.cos(a)), rise / 2 - .18 * Math.sin(a) + .07, 0]; const uv = g.attributes.uv; for (let i = 0; i < uv.count; i++) { const u = uv.getX(i); uv.setXY(i, uv.getY(i) * len, u); } g.rotateZ(-s * a); g.translate(...c); if (along) g.rotateY(H); K.add(g, m, p); } K.add(cyl(.09, len, 10), M.trim, [p[0], p[1] + rise + .12, p[2]], along ? [0, 0, H] : [H, 0, 0]); };
  const win = (x, y, z, w = 1.15, h = 1.75, ry = 0) => { const c = Math.cos(ry), s = Math.sin(ry), q = (g, m, dx, dy, dz) => K.add(g, m, [x + dx * c + dz * s, y + dy, z - dx * s + dz * c], [0, ry, 0]); q(box(w, h, .04), M.glass, 0, 0, .03); q(box(w + .3, .16, .16), M.white, 0, h / 2 + .09, .05); q(box(w + .3, .09, .2), M.white, 0, -h / 2 - .05, .06); for (const k of [1, -1]) { q(box(.1, h + .1, .12), M.trim, k * w / 2, 0, .05); q(box(.42, h + .06, .06), M.door, k * (w / 2 + .3), 0, .04); } q(box(.045, h, .08), M.trim, 0, 0, .05); for (const k of [-1, 1]) q(box(w, .045, .08), M.trim, 0, k * h / 6, .05); };
  K.add(...(() => { const g = gable(9, 6.2, 3.4, 18, M.wall); g[0].rotateY(H); return g; })(), [-13, 0, Z - 4.5]); slab(4.5, 19, 3.4, M.roof, [-4, 6.2, Z - 4.5], true);
  K.add(...gable(6, 6.4, 3.1, 7, M.wall), [-8.4, 0, Z - 5.2]); slab(3, 7.9, 3.1, M.roof, [-8.4, 6.4, Z - 1.4]); // projecting gable
  K.add(...gable(4, 1.9, 1.9, 4, M.wall), [1.6, 5.6, Z - 4]); slab(2, 4.8, 1.9, M.roof, [1.6, 7.5, Z - 1.9]); // dormer
  K.add(box(18.2, .7, 9.2), M.stone, [-4, .3, Z - 4.5]).add(box(6.2, .7, 7.2), M.stone, [-8.4, .3, Z - 1.7]);
  for (const [x, y, z, w, h] of [[-9.5, 4.9, Z + 1.8], [-7.3, 4.9, Z + 1.8], [-8.4, 7.4, Z + 1.8, .9, 1.1], [-3.4, 4.9, Z], [-.9, 4.9, Z], [1.6, 7.2, Z, 1.1, 1.3], [1.6, 4.7, Z], [3.8, 4.7, Z], [-3.3, 2.3, Z, 1.3, 2.0], [2.1, 2.3, Z, 1.3, 2.0], [4.0, 2.3, Z, .9, 2.0]]) win(x, y, z, w, h);
  for (const x of [-9.8, -8.4, -7.0]) win(x, 2.35, Z + 1.8, .8, 2.1); for (const z of [-3, -6]) for (const y of [2.3, 4.9]) { win(5, y, Z + z, 1.1, 1.8, H); win(-13, y, Z + z, 1.1, 1.8, -H); }
  // porch
  const px = -.3, pw = 11; K.add(box(pw, .5, 2.9), M.wood, [px, .28, Z + 1.45]).add(box(pw + .2, .08, 3.0), M.wood, [px, .56, Z + 1.5]); { const g = box(pw + .7, .1, 3.4), uv = g.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setX(i, uv.getX(i) * 11.7); K.add(g, M.roof, [px, 3.72, Z + 1.55], [.2, 0, 0]); } K.add(box(pw, .26, .18), M.white, [px, 3.3, Z + 2.85]);
  for (let i = 0; i < 6; i++) { const x = px - pw / 2 + .15 + i * (pw - .3) / 5; K.add(box(.2, 2.7, .2), M.white, [x, 1.93, Z + 2.8]).add(box(.32, .3, .32), M.white, [x, .75, Z + 2.8]).add(box(.3, .12, .3), M.white, [x, 3.14, Z + 2.8]); if (i < 5 && i !== 2) { K.add(box(1.95, .07, .09), M.white, [x + 1.07, 1.5, Z + 2.8]).add(box(1.95, .06, .07), M.white, [x + 1.07, .78, Z + 2.8]); for (let j = 0; j < 13; j++) K.add(box(.04, .7, .04), M.white, [x + .22 + j * .142, 1.13, Z + 2.8]); } }
  for (let i = 0; i < 3; i++) K.add(box(2.3, .19, .4), M.stone, [px, .47 - i * .19, Z + 3.15 + i * .38]);
  K.add(box(1.1, 2.3, .09), M.door, [px, 1.75, Z + .03]).add(box(.7, .85, .1), M.glass, [px, 2.2, Z + .045]).add(box(1.4, .16, .14), M.white, [px, 2.98, Z + .05]).add(cyl(.03, .08, 12), M.steel, [px + .42, 1.65, Z + .11], [H, 0, 0]); for (const s of [1, -1]) K.add(box(.12, 2.4, .13), M.white, [px + s * .62, 1.78, Z + .05]).add(rbox(.18, .3, .18, .03), M.lamp, [px + s * .95, 2.35, Z + .16]).add(box(.22, .04, .22), M.trim, [px + s * .95, 2.52, Z + .16]);
  for (const x of [2.4, 3.5]) { K.add(box(.6, .05, .55), M.wood, [x, 1.0, Z + 1.3], [.1, 0, 0]).add(box(.6, .75, .05), M.wood, [x, 1.36, Z + 1.0], [-.22, 0, 0]); for (const s of [1, -1]) K.add(box(.05, .05, .75), M.wood, [x + s * .3, .64, Z + 1.3]).add(box(.05, .6, .05), M.wood, [x + s * .3, .92, Z + 1.55]).add(box(.07, .04, .6), M.wood, [x + s * .3, 1.24, Z + 1.32]); }
  for (const x of [-2.0, 1.4]) K.add(cyl(.17, .34, 20, .23), M.pot, [x, .77, Z + 2.3]);
  K.add(box(1.1, 6, .95), M.stone, [-1.6, 9, Z - 5.6]).add(box(1.3, .18, 1.15), M.trim, [-1.6, 12.05, Z - 5.6]).add(cyl(.045, 3, 10), M.white, [4.95, 4.6, Z + .06]);
  K.build();
  // barn garage on the left
  const G = new Part('barn', F); { const [g] = gable(9, 3.9, 3.6, 12); G.add(g, M.red, [-21, 0, -14], [0, H * .72, 0]); const c = Math.cos(H * .72), s = Math.sin(H * .72), at = (x, y, z) => [-21 + x * c + z * s, y, -14 - x * s + z * c], ry = [0, H * .72, 0];
    const a = Math.atan2(3.6, 4.5); for (const k of [1, -1]) { const b = box(6.4, .14, 13), uv = b.attributes.uv; for (let i = 0; i < uv.count; i++) { const u = uv.getX(i); uv.setXY(i, uv.getY(i) * 13, u); } b.rotateZ(-k * a); b.translate(k * 2.4, 5.65, 6); G.add(b, M.roof, [-21, 0, -14], ry); }
    for (const x of [-1.6, 1.6]) { G.add(box(3.1, 3.3, .12), M.red, at(x, 1.65, 12.08), ry); for (const y of [.1, 1.65, 3.25]) G.add(box(3.1, .16, .16), M.white, at(x, y, 12.12), ry); for (const k of [-1.5, 1.5]) G.add(box(.16, 3.3, .16), M.white, at(x + k, 1.65, 12.12), ry); for (const y of [.88, 2.45]) G.add(box(3.3, .13, .15), M.white, at(x, y, 12.12), [0, ry[1], y > 1 ? .47 : -.47]); }
    G.add(box(6.8, .14, .2), M.steel, at(0, 3.5, 12.15), ry).add(box(1.4, 1.4, .12), M.white, at(0, 5.3, 12.04), ry).add(box(1.1, 1.1, .16), M.glass, at(0, 5.3, 12.05), ry).build(); }
  // fences, lanterns, hay, planters, beds
  const fence = (a, b) => { const L = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.round(L / 2.4), ry = -Math.atan2(b[1] - a[1], b[0] - a[0]); for (let i = 0; i <= n; i++) { const t = i / n; Y.add(box(.13, 1.35, .13), M.white, [a[0] + (b[0] - a[0]) * t, .67, a[1] + (b[1] - a[1]) * t]).add(box(.17, .05, .17), M.white, [a[0] + (b[0] - a[0]) * t, 1.37, a[1] + (b[1] - a[1]) * t]); } for (const y of [.4, .78, 1.15]) Y.add(box(L, .13, .045), M.white, [(a[0] + b[0]) / 2, y, (a[1] + b[1]) / 2], [0, ry, 0]); };
  fence([-26, 14], [22, 14]); fence([-26, 14], [-26, -4]); fence([8, -19], [30, -17]); fence([30, -17], [60, -16]); fence([22, 14], [24, 6]); fence([24, 6], [60, 2]);
  const lamps = [[-7.4, -5.6], [7.4, -5.6], [-7.4, 5.9], [7.4, 5.9]];
  for (const [x, z] of lamps) Y.add(rbox(.34, .5, .34, .03), M.stone, [x, .25, z]).add(cyl(.04, 2.1, 12), M.trim, [x, 1.5, z]).add(rbox(.2, .3, .2, .02), M.lamp, [x, 2.7, z]).add(new THREE.ConeGeometry(.22, .16, 4), M.trim, [x, 2.93, z], [0, Math.PI / 4, 0]).add(box(.24, .04, .24), M.trim, [x, 2.54, z]);
  for (const [x, z, y, r] of [[-12, -5.3, .6, .3], [-12.4, -3.9, .6, 1.3], [-12.1, -4.7, 1.72, .7]]) { Y.add(cyl(.6, 1.15, 40), M.hay, [x, y, z], [H, 0, r]); for (const k of [-.3, .3]) Y.add(new THREE.TorusGeometry(.605, .012, 6, 40), M.wood, [x + Math.sin(r) * k * 0, y, z], [0, r * 0, 0]); }
  for (const x of [-4.4, 4.4]) Y.add(rbox(1.5, .55, .55, .04), M.wood, [x, .27, -6.2]).add(box(1.4, .04, .45), M.dirt, [x, .55, -6.2]);
  Y.add(box(4.8, .12, 1.0), M.dirt, [2.6, .04, Z + 3.6]).add(box(3.8, .12, 1.0), M.dirt, [-3.9, .04, Z + 3.6]).build();

  /* foliage: instanced alpha cards */
  const leafT = canvasTex(256, 256, (c, w) => { const q = rng(6); for (let i = 0; i < 95; i++) { const a = q() * 6.28, r = Math.sqrt(q()) * 104, l = 100 + q() * 110; c.save(); c.translate(w / 2 + Math.cos(a) * r, w / 2 + Math.sin(a) * r); c.rotate(q() * 6.28); c.fillStyle = `rgb(${l * .82},${l},${l * .5})`; c.beginPath(); c.moveTo(0, -17); c.quadraticCurveTo(11, 0, 0, 17); c.quadraticCurveTo(-11, 0, 0, -17); c.fill(); c.restore(); } });
  const leafM = mat('leaves', '#ffffff', .9, { map: leafT, alphaTest: .45, side: THREE.DoubleSide }), O = new THREE.Object3D(), C = new THREE.Color(), cards = [];
  const blob = (x, y, z, rx, ry, n, s, col) => { for (let i = 0; i < n; i++) { const v = V(rr(-1, 1), rr(-1, 1), rr(-1, 1)).normalize().multiplyScalar(rr(.6, 1)); cards.push([x + v.x * rx, y + v.y * ry, z + v.z * rx, s * rr(.7, 1.25), v, col, .62 + .5 * (v.y * .5 + .5)]); } };
  const T = new Part('trees', F), bark = mat('bark', '#5a4837', 1);
  const tree = (x, z, h, col) => { T.add(cyl(h * .032, h * .5, 10, h * .02), bark, [x, h * .25, z]); for (let i = 0; i < 5; i++) { const a = i * 1.26 + x, r = h * rr(.1, .2), y = h * rr(.52, .82); T.add(tube([[x, h * .4, z], [x + Math.cos(a) * r * .6, y * .85, z + Math.sin(a) * r * .6], [x + Math.cos(a) * r, y, z + Math.sin(a) * r]], h * .011, 8, false, 6), bark); blob(x + Math.cos(a) * r, y, z + Math.sin(a) * r, h * .19, h * .16, 95, h * .13, col); } blob(x, h * .84, z, h * .2, h * .17, 110, h * .13, col); };
  for (const [x, z, h, c] of [[9.5, -20, 11, '#8fa35a'], [15, -25, 13, '#7d9550'], [-15.5, -25, 14, '#7f9150'], [21, -21, 10, '#a39c4f'], [-17, 17, 10, '#8a9c55'], [-32, -8, 13, '#849a52'], [-24, 21, 12, '#8da057'], [6, -31, 14, '#718848'], [-6, -33, 15, '#728a4c'], [36, -27, 12, '#93a055'], [-6, 24, 11, '#8c9e58'], [-34, 9, 12, '#7f944d']]) tree(x, z, h, c);
  for (let i = 0; i < 15; i++) { blob(-5.6 + i * .28 * 2 - (i > 6 ? -1.6 : 0), .35, Z + 3.6, .42, .34, 14, .42, '#6f8d47'); } for (const x of [-4.4, 4.4]) for (let i = 0; i < 4; i++) blob(x - .5 + i * .33, .72, -6.2, .22, .2, 12, .26, '#8fa860'); for (const x of [-2, 1.4]) blob(x, 1.1, Z + 2.3, .24, .28, 14, .28, '#7c9c55');
  for (let i = 0; i < 70; i++) { const a = i / 70 * 6.28, r = rr(75, 120); blob(Math.cos(a) * r, rr(3, 6), Math.sin(a) * r, rr(6, 10), rr(4, 7), 26, 6, '#6d8050'); }
  const lg = plane(1, 1), li = new THREE.InstancedMesh(lg, leafM, cards.length); li.name = 'foliage'; li.castShadow = li.receiveShadow = true;
  cards.forEach(([x, y, z, s, v, col, sh], i) => { O.position.set(x, y, z); O.lookAt(x + v.x + rr(-.6, .6), y + v.y + .5, z + v.z + rr(-.6, .6)); O.rotateZ(rr(0, 6)); O.scale.setScalar(s); O.updateMatrix(); li.setMatrixAt(i, O.matrix); li.setColorAt(i, C.set(col).multiplyScalar(sh * 1.25)); }); F.add(li); T.build();
  // flowers and grass blades
  const fl = [], flc = ['#f4f0e4', '#d9443a', '#e8b63a', '#c7a0d4']; for (const x of [-4.4, 4.4]) for (let i = 0; i < 34; i++) fl.push([x + rr(-.65, .65), rr(.72, .95), -6.2 + rr(-.24, .24)]); for (let i = 0; i < 90; i++) fl.push([i % 2 ? rr(.4, 4.9) : rr(-5.7, -2.1), rr(.35, .8), Z + 3.6 + rr(-.45, .5)]);
  const fm = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(.045, 1), mat('flowers', '#fff', .8), fl.length); fl.forEach((p, i) => { O.position.set(...p); O.rotation.set(0, 0, 0); O.scale.setScalar(rr(.7, 1.3)); O.updateMatrix(); fm.setMatrixAt(i, O.matrix); fm.setColorAt(i, C.set(flc[i % 4])); }); F.add(fm);
  const tuft = (() => { const p = []; for (let i = 0; i < 7; i++) { const a = i * .9, x = Math.cos(a) * .06, z = Math.sin(a) * .06, w = .009, hh = .16 + (i % 3) * .06; p.push(x - w, 0, z, x + w, 0, z + w, x + Math.cos(a) * .07, hh, z + Math.sin(a) * .07); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(p.map((_, i) => i % 3 === 1 ? 1 : 0), 3)); return g; })();
  const N = 15000, gi = new THREE.InstancedMesh(tuft, mat('grass_blades', '#ffffff', 1, { side: THREE.DoubleSide }), N); let k = 0;
  while (k < N) { const x = rr(-34, 34), z = rr(-26, 30); if (x > -13.4 && x < 21 && z < 9.6 && z > -11.8) continue; if (x > 19 && z > -3 && z < 14.2) continue; if (x > -14 && x < 6 && z < -12) continue; O.position.set(x, -.035, z); O.rotation.set(0, rr(0, 6), 0); O.scale.setScalar(rr(.7, 1.7)); O.updateMatrix(); gi.setMatrixAt(k, O.matrix); gi.setColorAt(k++, C.setHSL(rr(.17, .25), rr(.28, .42), rr(.24, .38))); } gi.receiveShadow = true; F.add(gi);
  // distant hills
  for (const [r, h, c, sd] of [[170, 15, '#6f8068', 1], [235, 28, '#8b9a92', 4]]) { const p = []; for (let i = 0; i <= 120; i++) { const a = i / 120 * 6.2832; p.push([Math.cos(a) * r, h * (.55 + .3 * Math.sin(a * 3 + sd) + .2 * Math.sin(a * 7 + sd * 2)), Math.sin(a) * r]); } const v = []; for (let i = 0; i < 120; i++) { const a = p[i], b = p[i + 1]; v.push(...a, a[0], -2, a[2], b[0], -2, b[2], ...a, b[0], -2, b[2], ...b); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(v, 3)); g.computeVertexNormals(); const m = new THREE.Mesh(g, new THREE.MeshLambertMaterial({ color: c, side: THREE.DoubleSide })); F.add(m); }

  /* lights */
  const sun = new THREE.DirectionalLight('#fff', 3); sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); Object.assign(sun.shadow.camera, { left: -17, right: 17, top: 15, bottom: -15, near: 1, far: 90 }); sun.shadow.bias = -.0004; sun.shadow.normalBias = .02; scene.add(sun, sun.target);
  const pts = lamps.map(([x, z]) => { const l = new THREE.PointLight('#ffb468', 0, 13, 1.8); l.position.set(x * .97, 2.65, z * .97); scene.add(l); return l; }), pl = new THREE.PointLight('#ffb468', 0, 12, 1.8); pl.position.set(px, 2.6, Z + 1.6); scene.add(pl);
  const cache = {};
  function mood(id) {
    const m = MOODS[id], D = V(...m.sun); skyU.top.value.set(m.top); skyU.mid.value.set(m.mid); skyU.hor.value.set(m.hor); skyU.sun.value.copy(D).normalize(); skyU.sunC.value.set(m.sunC); skyU.stars.value = m.stars;
    sun.position.copy(D).normalize().multiplyScalar(42); sun.color.set(m.sunC); sun.intensity = m.sunI; scene.environmentIntensity = m.env; scene.fog = new THREE.Fog(m.fog, 55, 330);
    M.glass.emissiveIntensity = m.win; M.lamp.emissiveIntensity = m.lamp ? 3 : 0; pts.forEach(l => l.intensity = m.lamp); pl.intensity = m.lamp * .8; renderer.toneMappingExposure = m.exp;
    const f = id === 'night' ? .06 : id === 'golden' ? .8 : 1; envScene.userData.k[0].color.set('#8d8a80').multiplyScalar(f); envScene.userData.k[1].color.set('#20291a').multiplyScalar(f);
    if (!cache[id]) { skyU.disc.value = 0; const tm = renderer.toneMapping; cache[id] = pm.fromScene(envScene, .01, .1, 200).texture; renderer.toneMapping = tm; skyU.disc.value = 1; } scene.environment = cache[id];
  }
  return { F, mood, ao, sun };
}
