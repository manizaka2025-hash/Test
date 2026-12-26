// Ink drawing kit: splines, pressure-sensitive pen lines, tonal shading. Pure functions of their inputs (seeded).
export const TAU = Math.PI * 2;
export function rng(seed) { let s = (seed * 7919 + 13) >>> 0; return () => { s = (s + 0x6d2b79f5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const g = (v) => `rgb(${v},${v},${v})`;
export const grey = g;
// points [x,y] or [x,y,1] for a sharp corner -> dense polyline
export function spline(p, closed = false, step = 5) {
  const n = p.length, out = [], N = closed ? n : n - 1, at = (i) => p[(i + n) % n];
  const dir = (a, b) => { const x = b[0] - a[0], y = b[1] - a[1], l = Math.hypot(x, y) || 1; return [x / l, y / l]; };
  for (let i = 0; i < N; i++) {
    const a = at(i), b = at(i + 1), L = Math.hypot(b[0] - a[0], b[1] - a[1]); if (L < 0.01) continue;
    const ea = a[2] || (!closed && i === 0), eb = b[2] || (!closed && i === n - 2);
    const m1 = dir(ea ? a : at(i - 1), b), m2 = dir(a, eb ? b : at(i + 2)), k = Math.max(2, Math.ceil(L / step));
    for (let j = 0; j < k; j++) { const t = j / k, t2 = t * t, t3 = t2 * t, h1 = 2 * t3 - 3 * t2 + 1, h2 = t3 - 2 * t2 + t, h3 = -2 * t3 + 3 * t2, h4 = t3 - t2;
      out.push([h1 * a[0] + h2 * m1[0] * L + h3 * b[0] + h4 * m2[0] * L, h1 * a[1] + h2 * m1[1] * L + h3 * b[1] + h4 * m2[1] * L]); }
  }
  if (!closed) out.push(p[n - 1].slice(0, 2)); return out;
}
export const trace = (c, l, close = true) => { c.beginPath(); l.forEach((q, i) => (i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]))); if (close) c.closePath(); };
// centre line [x,y,halfWidth] -> closed outline (arms, legs, fingers)
export function limb(p) {
  const l = spline(p.map((q) => [q[0], q[1]]), false, 6), cum = [0]; for (let i = 1; i < l.length; i++) cum.push(cum[i - 1] + Math.hypot(l[i][0] - l[i - 1][0], l[i][1] - l[i - 1][1]));
  const key = [0]; for (let i = 1; i < p.length; i++) { let b = 0, bd = 1e9; l.forEach((q, j) => { const d = Math.hypot(q[0] - p[i][0], q[1] - p[i][1]); if (d < bd) { bd = d; b = j; } }); key.push(cum[b]); }
  const W = (s) => { let i = 0; while (i < key.length - 2 && s > key[i + 1]) i++; let t = Math.min(1, Math.max(0, (s - key[i]) / (key[i + 1] - key[i] || 1))); t = t * t * (3 - 2 * t); return p[i][2] + (p[i + 1][2] - p[i][2]) * t; };
  const A = [], B = [], nrm = (i) => { const a = l[Math.max(0, i - 1)], b = l[Math.min(l.length - 1, i + 1)], x = b[0] - a[0], y = b[1] - a[1], d = Math.hypot(x, y) || 1; return [-y / d, x / d]; };
  const clear = (x, y, w) => l.every((q) => Math.hypot(q[0] - x, q[1] - y) > w * 0.94); // drop points that fold back inside a bend
  l.forEach((q, i) => { const n = nrm(i), w = W(cum[i]), end = i < 2 || i > l.length - 3; for (const [L, s] of [[A, 1], [B, -1]]) { const x = q[0] + s * n[0] * w, y = q[1] + s * n[1] * w; if (end || clear(x, y, w)) L.push([x, y]); } });
  const cap = (c, n, w, s) => { const r = []; for (let k = 1; k < 7; k++) { const a = (k / 7) * Math.PI; r.push([c[0] + w * (n[0] * Math.cos(a) + s * n[1] * Math.sin(a)), c[1] + w * (n[1] * Math.cos(a) - s * n[0] * Math.sin(a))]); } return r; };
  const e = l.length - 1; return [...A, ...cap(l[e], nrm(e), W(cum[e]), 1), ...B.reverse(), ...cap(l[0], nrm(0).map((v) => -v), W(0), 1)];
}
export class Pen {
  constructor(ctx, seed = 1, weight = 1) { this.c = ctx; this.r = rng(seed); this.k = weight; this.ph = this.r() * 99; }
  noise(s) { return Math.sin(s * 0.011 + this.ph) * 0.5 + Math.sin(s * 0.027 + this.ph * 2.3) * 0.3 + Math.sin(s * 0.071 + this.ph * 1.7) * 0.2; }
  // pen stroke through points; swells in the middle, tapers at ends
  line(p, w = 5, { taper = [1, 1], col = "#060606", a = 1, raw = false, blur = 0, side = null } = {}) {
    const l = raw ? p : spline(p), c = this.c, n = l.length; if (n < 2) return; w *= this.k; this.ph += 1.37; const A = [], B = []; let s = 0;
    for (let i = 0; i < n; i++) { const a = l[Math.max(0, i - 1)], b = l[Math.min(n - 1, i + 1)], x = b[0] - a[0], y = b[1] - a[1], d = Math.hypot(x, y) || 1, t = i / (n - 1); s += d / 2;
      let q = 1; if (taper[0]) q *= Math.min(1, 0.08 + (t / 0.38 / taper[0]) ** 0.8); if (taper[1]) q *= Math.min(1, 0.08 + ((1 - t) / 0.45 / taper[1]) ** 0.8);
      const press = 1 + 0.32 * this.noise(s), lean = side ? 0.62 + 0.75 * Math.max(0, (y / d) * side[0] - (x / d) * side[1]) : 1, h = w * 0.5 * q * press * lean, j = this.noise(s * 0.6 + 40) * 0.8;
      A.push([l[i][0] - (y / d) * (h + j), l[i][1] + (x / d) * (h + j)]); B.push([l[i][0] + (y / d) * (h - j), l[i][1] - (x / d) * (h - j)]); }
    c.save(); c.globalAlpha *= a; c.fillStyle = col; if (blur) c.filter = `blur(${blur}px)`; trace(c, [...A, ...B.reverse()]); c.fill(); c.restore();
  }
  // closed drawn shape: flat tone, clipped shading, weighted outline
  shape(p, fill, { w = 7, shade = null, raw = false, side = [0.7, 0.7], out = true, open = false } = {}) {
    const l = raw ? p : spline(p, true), c = this.c;
    if (open) { // sleeve: paint on its own layer and feather it into the shoulder
      const o = document.createElement("canvas"); o.width = c.canvas.width; o.height = c.canvas.height; const x = o.getContext("2d"); x.setTransform(c.getTransform()); this.c = x; this.shape(l, fill, { shade, raw: true, out: false }); this.c = c;
      const a = l[0], b = l[l.length - 7], m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], R = Math.hypot(a[0] - b[0], a[1] - b[1]) / 2, q = x.createRadialGradient(m[0], m[1], 0, m[0], m[1], R * 1.45); q.addColorStop(0, "#000"); q.addColorStop(0.62, "#000"); q.addColorStop(1, "rgba(0,0,0,0)"); x.globalCompositeOperation = "destination-out"; x.fillStyle = q; x.fillRect(m[0] - R * 2, m[1] - R * 2, R * 4, R * 4);
      c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.drawImage(o, 0, 0); c.restore(); const n = l.length, k = Math.round(n * 0.05); this.line(l.slice(k, n - 6 - k).reverse(), w * 0.95, { taper: [0.25, 0.25], raw: true, side }); return l; }
    c.save(); trace(c, l); c.fillStyle = typeof fill === "number" ? g(fill) : fill; c.fill(); if (shade) { c.clip(); shade(this); } c.restore();
    if (out) { let ar = 0; for (let i = 0; i < l.length; i++) { const a = l[i], b = l[(i + 1) % l.length]; ar += a[0] * b[1] - b[0] * a[1]; } const o = ar > 0 ? l : [...l].reverse(); this.line([...o, o[0], o[1]], w, { taper: [0, 0], raw: true, side }); }
    return l;
  }
  // --- tone, used inside a shape's clip
  grad(x0, y0, x1, y1, st) { const c = this.c, q = c.createLinearGradient(x0, y0, x1, y1); st.forEach(([o, v, a]) => q.addColorStop(o, `rgba(${v},${v},${v},${a})`)); c.fillStyle = q; c.fillRect(-4000, -4000, 9000, 9000); }
  blob(x, y, rx, ry, v, a, rot = 0) { const c = this.c; c.save(); c.translate(x, y); c.rotate(rot); c.scale(rx, ry); const q = c.createRadialGradient(0, 0, 0, 0, 0, 1); q.addColorStop(0, `rgba(${v},${v},${v},${a})`); q.addColorStop(0.5, `rgba(${v},${v},${v},${a * 0.6})`); q.addColorStop(1, `rgba(${v},${v},${v},0)`); c.fillStyle = q; c.fillRect(-1, -1, 2, 2); c.restore(); }
  patch(p, v, a, blur = 3) { const c = this.c; c.save(); c.globalAlpha *= a; c.fillStyle = g(v); if (blur) c.filter = `blur(${blur}px)`; trace(c, spline(p, true)); c.fill(); c.restore(); }
  // cloth fold: airbrushed valley + lit ridge beside it + tapering pen line
  fold(p, w = 34, { d = 0.5, l = 0.22, pen = 5, off = 0.55, dir = 1 } = {}) {
    this.line(p, (w * 1.5) / this.k, { a: d, col: "#000", blur: w * 0.22, taper: [0.8, 0.5] });
    if (l) this.line(p.map((q) => [q[0] + w * off * 1.35 * dir, q[1]]), (w * 0.8) / this.k, { a: l, col: "#fff", blur: w * 0.16, taper: [1, 0.7] });
    if (pen) this.line(p, pen, { taper: [0.5, 1.2] });
  }
  hatch(x, y, w, h, ang, gap, a = 0.5, len = 60, lw = 2.2) { const c = this.c, r = this.r; c.save(); c.globalAlpha *= a; c.strokeStyle = "#050505"; c.lineCap = "round"; c.lineWidth = lw; const co = Math.cos(ang), si = Math.sin(ang); for (let i = -h; i < h * 2; i += gap) for (let j = 0; j < w; j += len * 1.15) { const X = x + j + r() * 9, Y = y + i + r() * 3, L = len * (0.6 + r() * 0.6); if (Y > y + h || Y < y) continue; c.beginPath(); c.moveTo(X, Y); c.quadraticCurveTo(X + (co * L) / 2 + 2, Y + (si * L) / 2 - 2, X + co * L, Y + si * L); c.stroke(); } c.restore(); }
}
export function canvas(w, h) { const c = document.createElement("canvas"); c.width = w; c.height = h; return c; }
