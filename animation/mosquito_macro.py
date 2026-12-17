#!/usr/bin/env python3
"""
MOSQUITO BITE, MACRO: a 15-second vertical (9:16) CG-style macro sequence.

Shot list (full breakdown in ../mosquito-macro-shot.md):
  A  0.0-7.0 s   Low-angle macro on skin. A female Aedes mosquito flies in, lands,
                 taps the skin, and sinks her mouthparts in while the labium bows back.
                 Then a whip zoom into the bite.
  B  7.0-11.5 s  Cross-section through the skin. The flexible stylet bends and searches
                 the dermis, puffs saliva, taps a capillary, and blood runs up the channel.
                 Then a whip up and out.
  C  11.5-15.0 s Back to macro. The abdomen swells and glows red, she pulls out and
                 takes off, and a welt rises.

Everything is procedural (numpy + Pillow). The sound design is synthesised.

Requirements: Python 3.9+, numpy, Pillow, ffmpeg on PATH.

Usage:
    python3 mosquito_macro.py                       # full render -> output/mosquito_macro_vertical.mp4
    python3 mosquito_macro.py --stills 2,4.5,9,13   # PNG stills at those seconds
    python3 mosquito_macro.py --no-grain            # clean plate (no film grain) for your own grade
"""
import argparse
import math
import os
import subprocess
import wave
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw

W, H, FPS, DUR = 1080, 1920, 30, 15.0
T_A_END, T_B_END = 7.0, 11.5
GRAIN = True


# ============================================================================
# Small helpers
# ============================================================================
def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def smooth(x):
    x = clamp(x)
    return x * x * x * (x * (6 * x - 15) + 10)


def prog(t, a, b):
    return smooth((t - a) / (b - a))


def ramp(t, a, b):
    return clamp((t - a) / (b - a))


def lerp(a, b, u):
    return a + (b - a) * u


def ease_out(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def V(x, y):
    return np.array([x, y], dtype=np.float64)


def unit(v):
    n = math.hypot(v[0], v[1])
    return v / (n if n > 1e-12 else 1.0)


def rot(v, a):
    c, s = math.cos(a), math.sin(a)
    return np.array([c * v[0] - s * v[1], s * v[0] + c * v[1]])


def qbez(p0, p1, p2, n=16):
    u = np.linspace(0, 1, n)[:, None]
    return (1 - u) ** 2 * p0 + 2 * (1 - u) * u * p1 + u ** 2 * p2


def qbez_pt(p0, p1, p2, u):
    return (1 - u) ** 2 * p0 + 2 * (1 - u) * u * p1 + u ** 2 * p2


def cbez(p0, p1, p2, p3, n=24):
    u = np.linspace(0, 1, n)[:, None]
    return (1 - u) ** 3 * p0 + 3 * (1 - u) ** 2 * u * p1 + 3 * (1 - u) * u ** 2 * p2 + u ** 3 * p3


def unit3(*v):
    v = np.array(v, np.float64)
    return v / np.linalg.norm(v)


# ----------------------------------------------------------------------------
# Procedural noise
# ----------------------------------------------------------------------------
def hash2(i, j, seed=0.0):
    x = np.sin(i * 127.1 + j * 311.7 + seed * 74.7) * 43758.5453
    return x - np.floor(x)


def vnoise(x, y, seed=0.0):
    xi, yi = np.floor(x), np.floor(y)
    xf, yf = x - xi, y - yi
    u = xf * xf * (3 - 2 * xf)
    v = yf * yf * (3 - 2 * yf)
    a, b = hash2(xi, yi, seed), hash2(xi + 1, yi, seed)
    c, d = hash2(xi, yi + 1, seed), hash2(xi + 1, yi + 1, seed)
    top = a + (b - a) * u
    return top + ((c + (d - c) * u) - top) * v


def fbm(x, y, octaves=4, seed=0.0):
    s, amp, tot = 0.0, 0.5, 0.0
    for k in range(octaves):
        s = s + amp * vnoise(x * 2 ** k, y * 2 ** k, seed + k * 1.7)
        tot += amp
        amp *= 0.5
    return s / tot


def voronoi(x, y, seed=0.0, jit=0.9):
    """Returns F1, F2 (distances to nearest / second-nearest feature) and the nearest point."""
    xi, yi = np.floor(x), np.floor(y)
    F1 = np.full(x.shape, 9.0)
    F2 = np.full(x.shape, 9.0)
    PX = np.zeros(x.shape)
    PY = np.zeros(x.shape)
    for dj in (-1, 0, 1):
        for di in (-1, 0, 1):
            cx, cy = xi + di, yi + dj
            px = cx + 0.5 + jit * (hash2(cx, cy, seed) - 0.5)
            py = cy + 0.5 + jit * (hash2(cx, cy, seed + 13.0) - 0.5)
            d = (px - x) ** 2 + (py - y) ** 2
            c = d < F1
            F2 = np.where(c, F1, np.minimum(F2, d))
            PX = np.where(c, px, PX)
            PY = np.where(c, py, PY)
            F1 = np.where(c, d, F1)
    return np.sqrt(F1), np.sqrt(F2), PX, PY


# ----------------------------------------------------------------------------
# Blur (numpy only: iterated box blur, with a downsample for big radii)
# ----------------------------------------------------------------------------
def _box(a, r, axis):
    if r <= 0:
        return a
    pw = [(0, 0)] * a.ndim
    pw[axis] = (r + 1, r)
    c = np.cumsum(np.pad(a, pw, mode="edge"), axis=axis, dtype=np.float32)
    n = a.shape[axis]
    hi = np.take(c, np.arange(2 * r + 1, 2 * r + 1 + n), axis=axis)
    lo = np.take(c, np.arange(0, n), axis=axis)
    return (hi - lo) / (2 * r + 1)


def resize_f(a, w, h):
    ch = [np.asarray(Image.fromarray(np.ascontiguousarray(a[..., k], dtype=np.float32), "F")
                     .resize((w, h), Image.BILINEAR)) for k in range(a.shape[2])]
    return np.stack(ch, -1)


def blur(a, sigma):
    if sigma < 0.35:
        return a
    squeeze = a.ndim == 2
    if squeeze:
        a = a[..., None]
    h, w = a.shape[:2]
    if sigma > 5.0:
        f = sigma / 2.5
        sw, sh = max(2, int(round(w / f))), max(2, int(round(h / f)))
        out = resize_f(blur(resize_f(a, sw, sh), 2.5), w, h)
    else:
        r = max(1, int(round((math.sqrt(4 * sigma * sigma + 1) - 1) / 2)))
        out = a.astype(np.float32)
        for _ in range(3):
            out = _box(_box(out, r, 0), r, 1)
    return out[..., 0] if squeeze else out


# ============================================================================
# 2.5D shaded drawing on a premultiplied RGBA float layer
# ============================================================================
LT = unit3(-0.55, -0.68, 0.50)            # key light: upper left, toward camera
HV = unit3(*(LT + np.array([0, 0, 1.0])))  # Blinn half vector
RM = unit(V(0.62, -0.55))                  # rim / back light: upper right, behind
SPEC_COL = np.array([1.0, 0.95, 0.88], np.float32)


class Layer:
    def __init__(self, h=H, w=W):
        self.h, self.w = h, w
        self.a = np.zeros((h, w, 4), np.float32)
        self.box = [w, h, 0, 0]

    def region(self, x0, y0, x1, y1):
        if not all(map(math.isfinite, (x0, y0, x1, y1))):
            return None
        x0 = max(0, int(math.floor(x0)))
        y0 = max(0, int(math.floor(y0)))
        x1 = min(self.w, int(math.ceil(x1)))
        y1 = min(self.h, int(math.ceil(y1)))
        if x1 <= x0 or y1 <= y0:
            return None
        b = self.box
        b[0], b[1], b[2], b[3] = min(b[0], x0), min(b[1], y0), max(b[2], x1), max(b[3], y1)
        return x0, y0, x1, y1

    @staticmethod
    def grid(x0, y0, x1, y1):
        return ((np.arange(x0, x1, dtype=np.float32) + 0.5)[None, :],
                (np.arange(y0, y1, dtype=np.float32) + 0.5)[:, None])

    def put(self, x0, y0, rgb, cov):
        h, w = cov.shape
        sub = self.a[y0:y0 + h, x0:x0 + w]
        c = cov[..., None].astype(np.float32)
        sub[..., :3] = np.asarray(rgb, np.float32) * c + sub[..., :3] * (1 - c)
        sub[..., 3:] = c + sub[..., 3:] * (1 - c)

    def blur(self, sigma):
        if sigma < 0.35 or self.box[2] <= self.box[0]:
            return
        p = int(3 * sigma) + 2
        x0, y0 = max(0, self.box[0] - p), max(0, self.box[1] - p)
        x1, y1 = min(self.w, self.box[2] + p), min(self.h, self.box[3] + p)
        self.a[y0:y1, x0:x1] = blur(self.a[y0:y1, x0:x1], sigma)
        self.box = [x0, y0, x1, y1]

    def over(self, img, ox=0, oy=0):
        """Composite this layer over an RGB float image (layer pixel (0,0) lands at img (ox,oy))."""
        x0, y0, x1, y1 = self.box
        if x1 <= x0:
            return
        X0, Y0 = max(0, x0 + ox), max(0, y0 + oy)
        X1, Y1 = min(img.shape[1], x1 + ox), min(img.shape[0], y1 + oy)
        if X1 <= X0 or Y1 <= Y0:
            return
        sub = self.a[Y0 - oy:Y1 - oy, X0 - ox:X1 - ox]
        img[Y0:Y1, X0:X1] = sub[..., :3] + img[Y0:Y1, X0:X1] * (1 - sub[..., 3:])


def shade(nx, ny, nz, base, m):
    diff = np.clip(nx * LT[0] + ny * LT[1] + nz * LT[2], 0, 1)
    hv = np.clip(nx * HV[0] + ny * HV[1] + nz * HV[2], 0, 1)
    spec = m.get("spec", 0.3) * hv ** m.get("shin", 20)
    rim = (1 - nz) ** m.get("rimp", 2.2) * np.clip(nx * RM[0] + ny * RM[1], 0, 1)
    base = np.asarray(base, np.float32)
    col = base * (m.get("amb", 0.30) + m.get("dif", 0.9) * diff)[..., None]
    return (col + spec[..., None] * SPEC_COL
            + rim[..., None] * np.asarray(m.get("rim", (0.9, 0.65, 0.4)), np.float32))


def ellipsoid(L, c, rx, ry, ang, m, base_fn=None, emis_fn=None, alpha=1.0):
    rx, ry = max(rx, 0.6), max(ry, 0.6)
    R = max(rx, ry) + 2
    reg = L.region(c[0] - R, c[1] - R, c[0] + R, c[1] + R)
    if reg is None:
        return
    x0, y0, x1, y1 = reg
    xs, ys = L.grid(*reg)
    ca, sa = math.cos(ang), math.sin(ang)
    dx, dy = xs - c[0], ys - c[1]
    lx = (dx * ca + dy * sa) / rx
    ly = (-dx * sa + dy * ca) / ry
    d = np.sqrt(lx * lx + ly * ly)
    pix = np.sqrt((lx * rx) ** 2 + (ly * ry) ** 2) / np.maximum(d, 1e-4)
    cov = np.clip((1 - d) * pix + 0.5, 0, 1) * alpha
    if cov.max() <= 0.002:
        return
    dc = np.minimum(d, 0.999)
    nz = np.sqrt(1 - dc * dc)
    nx = lx * ca - ly * sa
    ny = lx * sa + ly * ca
    base = m["base"] if base_fn is None else base_fn(lx, ly, nz)
    col = shade(nx, ny, nz, base, m)
    if emis_fn is not None:
        col = col + emis_fn(lx, ly, nz)
    L.put(x0, y0, col, cov)


def tube(L, p0, p1, r0, r1, m, base_fn=None, emis_fn=None, alpha=1.0, cap0=True):
    """Shaded capsule from p0 to p1 (radii r0 -> r1). base_fn(t, s, nz): t along, s across (-1..1)."""
    p0 = np.asarray(p0, np.float64)
    p1 = np.asarray(p1, np.float64)
    R = max(r0, r1) + 2
    reg = L.region(min(p0[0], p1[0]) - R, min(p0[1], p1[1]) - R,
                   max(p0[0], p1[0]) + R, max(p0[1], p1[1]) + R)
    if reg is None:
        return
    x0, y0, x1, y1 = reg
    xs, ys = L.grid(*reg)
    v = p1 - p0
    ln = math.hypot(v[0], v[1])
    if ln < 1e-3:
        v = np.array([1e-3, 0.0])
        ln = 1e-3
    u = v / ln
    dx, dy = xs - p0[0], ys - p0[1]
    along = dx * u[0] + dy * u[1]
    t = np.clip(along / ln, 0, 1)
    r = r0 + (r1 - r0) * t
    qx = dx - t * v[0]
    qy = dy - t * v[1]
    dist = np.sqrt(qx * qx + qy * qy)
    rr = np.maximum(r, 0.6)
    cov = np.clip(rr - dist + 0.5, 0, 1) * alpha * np.clip(r / 0.6, 0, 1)
    if not cap0:
        cov = cov * np.clip(along + 0.5, 0, 1)
    if cov.max() <= 0.002:
        return
    n2x, n2y = qx / rr, qy / rr
    nz = np.sqrt(1 - np.clip(n2x * n2x + n2y * n2y, 0, 0.999))
    s = (qx * -u[1] + qy * u[0]) / rr
    base = m["base"] if base_fn is None else base_fn(t, s, nz)
    col = shade(n2x, n2y, nz, base, m)
    if emis_fn is not None:
        col = col + emis_fn(t, s, nz)
    L.put(x0, y0, col, cov)


def tube_path(L, pts, radii, m, base_fn=None, emis_fn=None, alpha=1.0):
    """Chain of capsules. radii: scalar, (r_start, r_end) or one per point.
    base_fn / emis_fn receive the arc fraction 0..1 of the whole path."""
    pts = np.asarray(pts, np.float64)
    n = len(pts)
    if n < 2:
        return
    if np.ndim(radii) == 0:
        radii = np.full(n, float(radii))
    elif len(radii) == 2 and n != 2:
        radii = np.linspace(radii[0], radii[1], n)
    seg = np.hypot(*np.diff(pts, axis=0).T)
    cum = np.concatenate([[0], np.cumsum(seg)])
    tot = cum[-1] if cum[-1] > 0 else 1.0
    for i in range(n - 1):
        f0, f1 = cum[i] / tot, cum[i + 1] / tot
        bf = ef = None
        if base_fn is not None:
            bf = (lambda t, s, nz, f0=f0, f1=f1: base_fn(f0 + (f1 - f0) * t, s, nz))
        if emis_fn is not None:
            ef = (lambda t, s, nz, f0=f0, f1=f1: emis_fn(f0 + (f1 - f0) * t, s, nz))
        tube(L, pts[i], pts[i + 1], radii[i], radii[i + 1], m, bf, ef, alpha, cap0=(i == 0))


def lines(L, polylines, color, width, alpha, ss=3):
    """Batch of thin anti-aliased polylines in one colour."""
    if not polylines:
        return
    allp = np.concatenate([np.asarray(p, np.float64) for p in polylines])
    pad = width + 2
    reg = L.region(allp[:, 0].min() - pad, allp[:, 1].min() - pad,
                   allp[:, 0].max() + pad, allp[:, 1].max() + pad)
    if reg is None:
        return
    x0, y0, x1, y1 = reg
    img = Image.new("L", ((x1 - x0) * ss, (y1 - y0) * ss), 0)
    d = ImageDraw.Draw(img)
    wpx = max(1, int(round(width * ss)))
    for pl in polylines:
        d.line([((x - x0) * ss, (y - y0) * ss) for x, y in np.asarray(pl)], fill=255, width=wpx,
               joint="curve")
    cov = np.asarray(img.resize((x1 - x0, y1 - y0), Image.BOX), np.float32) / 255.0
    cov *= alpha * min(1.0, width / 0.8)
    L.put(x0, y0, np.asarray(color, np.float32), cov)


def soft_disc(img, c, rx, ry, color, alpha, mode="over", power=1.5):
    """Soft radial blob on an RGB float image (screen space)."""
    R = max(rx, ry)
    x0, y0 = max(0, int(c[0] - R)), max(0, int(c[1] - R))
    x1, y1 = min(img.shape[1], int(c[0] + R) + 1), min(img.shape[0], int(c[1] + R) + 1)
    if x1 <= x0 or y1 <= y0:
        return
    xs = np.arange(x0, x1, dtype=np.float32)[None, :] + 0.5
    ys = np.arange(y0, y1, dtype=np.float32)[:, None] + 0.5
    d2 = ((xs - c[0]) / rx) ** 2 + ((ys - c[1]) / ry) ** 2
    a = (np.clip(1 - d2, 0, 1) ** power * alpha)[..., None]
    sub = img[y0:y1, x0:x1]
    col = np.asarray(color, np.float32)
    if mode == "add":
        sub += col * a
    elif mode == "mul":
        sub *= 1 - a * (1 - col)
    else:
        sub[:] = sub * (1 - a) + col * a


# ============================================================================
# The mosquito (female Aedes, side view, facing left)
# Units: "mu" (mosquito units). Body length head-to-tail is about 1.1 mu (~3.5 mm).
# World frame: the bite point is (0, 0); skin surface is y = 0; y grows downward.
# ============================================================================
DARK = np.array([0.075, 0.062, 0.055], np.float32)
WHITE = np.array([0.86, 0.86, 0.84], np.float32)
RIMW = np.array([1.0, 0.72, 0.45], np.float32)
M_CUT = dict(base=DARK, amb=0.32, dif=0.95, spec=0.55, shin=28, rim=RIMW * 0.95, rimp=2.0)
M_LEG = dict(base=DARK, amb=0.32, dif=0.90, spec=0.50, shin=22, rim=RIMW * 0.85, rimp=1.8)
M_LEGF = dict(base=DARK * 0.7, amb=0.28, dif=0.7, spec=0.30, shin=22, rim=RIMW * 0.5, rimp=1.8)
M_EYE = dict(base=DARK, amb=0.25, dif=0.6, spec=1.1, shin=45, rim=np.array([0.45, 0.65, 0.85]) * 0.7,
             rimp=2.5)
M_ABD = dict(base=DARK, amb=0.32, dif=0.95, spec=0.85, shin=60, rim=RIMW, rimp=2.0)
M_PROB = dict(base=np.array([0.09, 0.075, 0.065]), amb=0.32, dif=0.9, spec=0.65, shin=30,
              rim=RIMW * 0.8, rimp=1.8)
M_FASC = dict(base=np.array([0.62, 0.42, 0.22]), amb=0.45, dif=0.8, spec=1.0, shin=40, rim=RIMW,
              rimp=1.5)
M_HALT = dict(base=np.array([0.70, 0.64, 0.52]), amb=0.4, dif=0.8, spec=0.5, shin=20, rim=RIMW * 0.7)

LP = 0.52            # proboscis (labium) length, mu
FEM, TIB = 0.36, 0.40
T_STANCE = V(0.62, -0.52)
T_FEED = V(0.60, -0.45)

# hip (body-local); ground foot + tarsal vector foot->ankle (world); flight ankle/foot (body-local);
# optional raised ankle/foot for the hind legs (Aedes lifts its hind legs while feeding).
LEGS = [
    dict(hip=(-0.07, 0.09), gfoot=(-0.08, -0.035), gtar=(0.18, -0.16), fank=(-0.22, 0.40),
         ffoot=(-0.12, 0.70), near=False, hind=False),
    dict(hip=(0.01, 0.11), gfoot=(0.30, -0.035), gtar=(0.07, -0.24), fank=(0.22, 0.42),
         ffoot=(0.46, 0.70), near=False, hind=False),
    dict(hip=(0.08, 0.10), gfoot=(1.30, -0.035), gtar=(-0.22, -0.19), fank=(0.62, 0.34),
         ffoot=(0.98, 0.52), lank=(0.58, -0.03), lfoot=(0.88, -0.20), near=False, hind=True),
    dict(hip=(-0.09, 0.10), gfoot=(-0.22, 0.0), gtar=(0.20, -0.16), fank=(-0.26, 0.42),
         ffoot=(-0.18, 0.72), near=True, hind=False),
    dict(hip=(-0.01, 0.12), gfoot=(1.18, 0.0), gtar=(-0.16, -0.20), fank=(0.26, 0.44),
         ffoot=(0.52, 0.72), near=True, hind=False),
    dict(hip=(0.06, 0.11), gfoot=(1.45, 0.0), gtar=(-0.25, -0.17), fank=(0.66, 0.36),
         ffoot=(1.04, 0.54), lank=(0.66, -0.05), lfoot=(0.98, -0.24), near=True, hind=True),
]


def sm_arr(x, a, b):
    u = np.clip((x - a) / (b - a), 0, 1)
    return u * u * u * (u * (6 * u - 15) + 10)


def pose(t):
    P = {"contact": V(0.0, 0.0), "t": t}
    if t < 2.25:
        u = 1 - (1 - smooth(t / 2.25)) ** 1.6
        T = qbez_pt(V(2.6, -2.6), V(0.9, -1.3), T_STANCE + V(0, -0.07), u)
        T = T + V(0.015 * math.sin(2 * math.pi * 1.3 * t),
                  0.022 * math.sin(2 * math.pi * 2.2 * t)) * (1 - u) ** 0.5
    else:
        k = t - 2.25
        T = T_STANCE + V(0, -0.07 * math.exp(-k * 8) * math.cos(k * 20))
        T = lerp(T, T_FEED, prog(t, 3.9, 5.4))
        T = lerp(T, T_STANCE + V(0.0, -0.05), prog(t, 13.55, 13.95))
        if t > 13.95:
            k2 = (t - 13.95) / 0.75
            T = T + V(-0.7, -2.2) * k2 ** 2 + V(0, -0.15) * k2
    P["T"] = T
    pitch = lerp(-0.10 + 0.04 * math.sin(2 * math.pi * 1.7 * t), 0.02, prog(t, 1.9, 2.6))
    pitch = lerp(pitch, 0.19, prog(t, 3.9, 5.4))
    pitch = lerp(pitch, 0.02, prog(t, 13.55, 13.95))
    pitch = lerp(pitch, -0.28, prog(t, 13.95, 14.4))
    P["pitch"] = pitch
    P["flap"] = max(1 - prog(t, 2.3, 2.75), prog(t, 13.82, 13.95))
    P["land"] = prog(t, 1.6, 2.3) * (1 - prog(t, 13.95, 14.35))
    P["hind_lift"] = prog(t, 2.9, 3.5)
    P["aim"] = prog(t, 2.55, 3.0) * (1 - prog(t, 13.95, 14.3))
    tap = 0.0
    if 3.0 < t < 3.9:
        tap = 0.04 * abs(math.sin(2 * math.pi * 1.4 * (t - 3.0))) * (1 - prog(t, 3.7, 3.9))
    P["tap"] = tap
    P["tw"] = 0.05 * math.sin(2 * math.pi * 0.9 * t) + 0.03 * math.sin(2 * math.pi * 2.3 * t + 1)
    fill = 0.3 * prog(t, 9.9, 11.5) + 0.7 * prog(t, 11.5, 13.5)
    P["fill"] = fill
    P["pump"] = 0.035 * math.sin(2 * math.pi * 2.5 * t) * min(1.0, fill * 4) if 9.9 < t < 13.6 else 0.0
    return P


def ik(h, a, l1, l2):
    d = a - h
    dist = math.hypot(d[0], d[1])
    dn = d / max(dist, 1e-9)
    dc = clamp(dist, abs(l1 - l2) + 1e-3, l1 + l2 - 1e-3)
    A = math.acos(clamp((l1 * l1 + dc * dc - l2 * l2) / (2 * l1 * dc), -1, 1))
    k1, k2 = h + l1 * rot(dn, A), h + l1 * rot(dn, -A)
    knee = k1 if k1[1] < k2[1] else k2
    ank = knee + l2 * unit(a - knee)
    return knee, ank


def leg_geom(P):
    T, th = P["T"], -P["pitch"]

    def BW(q):
        return T + rot(np.asarray(q, float), th)

    out = []
    t = P["t"]
    for i, d in enumerate(LEGS):
        hip = BW(d["hip"])
        sway = V(0.03 * math.sin(2 * math.pi * 1.1 * t + i), 0.02 * math.cos(2 * math.pi * 0.8 * t + i))
        g_foot = V(*d["gfoot"])
        g_ank = g_foot + V(*d["gtar"])
        if d["hind"] and P["hind_lift"] > 0:
            g_ank = lerp(g_ank, BW(d["lank"]), P["hind_lift"])
            g_foot = lerp(g_foot, BW(d["lfoot"]), P["hind_lift"])
        f_ank = BW(d["fank"]) + sway
        f_foot = BW(d["ffoot"]) + sway * 1.6
        ank_t = lerp(f_ank, g_ank, P["land"])
        foot = lerp(f_foot, g_foot, P["land"])
        knee, ank = ik(hip, ank_t, FEM, TIB)
        ctrl = V(lerp(ank[0], foot[0], 0.62), lerp(ank[1], foot[1], 0.30))
        out.append(dict(d=d, hip=hip, knee=knee, ank=ank, ctrl=ctrl, foot=foot))
    return out


def draw_leg(L, g, M2S, sc, far):
    d = g["d"]
    mat = M_LEGF if far else M_LEG
    dim = 0.6 if far else 1.0
    hipS, kneeS, ankS = M2S(g["hip"]), M2S(g["knee"]), M2S(g["ank"])
    fang = math.atan2(kneeS[1] - hipS[1], kneeS[0] - hipS[0])
    ellipsoid(L, hipS, 0.024 * sc, 0.017 * sc, fang, mat)

    def femur_fn(t, s, nz):
        w = sstep(0.86, 0.93, t)[..., None] + 0 * s[..., None]
        return (DARK * (1 - w) + WHITE * w) * dim

    tube(L, hipS, kneeS, 0.0115 * sc, 0.0095 * sc, mat, femur_fn)
    tube(L, kneeS, ankS, 0.0085 * sc, 0.0072 * sc, mat)
    tar = np.array([M2S(p) for p in qbez(g["ank"], g["ctrl"], g["foot"], 16)])
    bounds = (0.0, 0.40, 0.65, 0.80, 0.91)

    def tars_fn(f, s, nz):
        w = np.zeros_like(f)
        for b in bounds[:4]:
            w = np.maximum(w, sstep(b - 0.004, b + 0.004, f) * sstep(b + 0.07, b + 0.055, f))
        if d["hind"]:
            w = np.maximum(w, sstep(0.905, 0.92, f))
        w = w + 0 * s
        return (DARK * (1 - w[..., None]) + WHITE * w[..., None]) * dim

    tube_path(L, tar, (0.0065 * sc, 0.0032 * sc), mat, tars_fn)
    tip = tar[-1]
    tdir = unit(tar[-1] - tar[-3])
    claws = [np.array([tip, tip + rot(tdir, a) * 0.018 * sc]) for a in (0.9, 1.4)]
    lines(L, claws, DARK * 1.5 * dim, max(1.0, 0.004 * sc), 0.9)


def antenna(L, P, BW, M2S, sc, th, far):
    base = BW((-0.285, -0.035)) + (V(0.012, -0.012) if far else V(0, 0))
    a = math.atan2(-0.62, -0.78) + th + P["tw"] + (0.07 if far else 0.0)
    pts = [base]
    for _ in range(14):
        a -= 0.022
        pts.append(pts[-1] + (0.30 / 14) * V(math.cos(a), math.sin(a)))
    S = np.array([M2S(p) for p in pts])
    dim = 0.6 if far else 1.0
    m = dict(M_CUT, base=np.array([0.10, 0.085, 0.075]) * dim)
    ellipsoid(L, S[0], 0.022 * sc, 0.019 * sc, 0, dict(M_CUT, base=np.array([0.16, 0.13, 0.11]) * dim))
    tube_path(L, S, (0.0065 * sc, 0.0035 * sc), m)
    whorls = []
    for k in range(1, 14):
        dv = unit(S[k + 1] - S[k - 1]) if k < 14 else unit(S[k] - S[k - 1])
        ln = 0.022 * sc * (1 - k / 22)
        for sgn in (1, -1):
            for off in (0.75,):
                dd = rot(dv, sgn * off)
                whorls.append(np.array([S[k], S[k] + dd * ln]))
    lines(L, whorls, np.array([0.16, 0.13, 0.11]) * dim, max(0.7, 0.0018 * sc), 0.55 * dim)


def wing(L, bS, ang, Lw, sc, alpha=1.0, veins=1.0, dim=1.0):
    def yt(s):
        return -(0.005 + 0.030 * np.sin(np.pi * np.clip(s, 0, 1) ** 0.85) ** 0.8) * sc

    def yb(s):
        return (0.004 + 0.046 * np.sin(np.pi * np.clip(s, 0, 1) ** 0.72) ** 0.9) * sc

    c, sn = math.cos(ang), math.sin(ang)

    def tr(lx, ly):
        return np.stack([bS[0] + c * lx - sn * ly, bS[1] + sn * lx + c * ly], -1)

    s = np.linspace(0, 1, 40)
    poly = np.concatenate([tr(s * Lw, yt(s)), tr(s[::-1] * Lw, yb(s[::-1]))])
    reg = L.region(poly[:, 0].min() - 6, poly[:, 1].min() - 6, poly[:, 0].max() + 6, poly[:, 1].max() + 6)
    if reg is None:
        return
    x0, y0, x1, y1 = reg
    ww, hh = x1 - x0, y1 - y0
    ss = 3
    mi = Image.new("L", (ww * ss, hh * ss), 0)
    ImageDraw.Draw(mi).polygon([((px - x0) * ss, (py - y0) * ss) for px, py in poly], fill=255)
    mask = np.asarray(mi.resize((ww, hh), Image.BOX), np.float32) / 255.0
    xs, ys = L.grid(*reg)
    dx, dy = xs - bS[0], ys - bS[1]
    lx = (dx * c + dy * sn) / Lw
    ly = (-dx * sn + dy * c) / max(sc, 1)
    hue = 1.3 * lx + 9.0 * ly
    irid = 0.5 + 0.5 * np.cos(2 * np.pi * (hue[..., None] + np.array([0, 1 / 3, 2 / 3], np.float32)))
    col = (0.70 * np.array([0.93, 0.94, 0.97], np.float32) + 0.30 * irid) * dim
    L.put(x0, y0, col, mask * (0.13 + 0.08 * sstep(0.2, 1.0, lx)) * alpha)
    if veins <= 0.02:
        return
    vm = Image.new("L", (ww * ss, hh * ss), 0)
    dv = ImageDraw.Draw(vm)
    vw = max(1, int(round(max(0.8, 0.0045 * sc) * ss)))

    def vline(f, s0, s1, width=vw):
        sv = np.linspace(s0, s1, 18)
        p = tr(sv * Lw, yt(sv) + (yb(sv) - yt(sv)) * f)
        dv.line([((px - x0) * ss, (py - y0) * ss) for px, py in p], fill=255, width=width)

    vline(0.0, 0.0, 0.97, vw + ss)       # costa
    for f, s0, s1 in ((0.15, 0.0, 0.5), (0.30, 0.0, 0.95), (0.45, 0.35, 0.97), (0.55, 0.55, 0.97),
                      (0.68, 0.10, 0.96), (0.82, 0.10, 0.90), (0.95, 0.05, 0.55)):
        vline(f, s0, s1)
    for sx in (0.45, 0.56):
        p = tr(np.array([sx, sx + 0.02]) * Lw, np.array([yt(sx) * 0.3 + yb(sx) * 0.3, yb(sx) * 0.7]))
        dv.line([((px - x0) * ss, (py - y0) * ss) for px, py in p], fill=255, width=vw)
    fw = max(1, vw // 2)
    for sx in np.arange(0.18, 0.99, 0.011):
        a0 = tr(np.array([sx * Lw]), np.array([yb(sx)]))[0]
        a1 = tr(np.array([(sx + 0.012) * Lw]), np.array([yb(sx) + 0.022 * sc]))[0]
        dv.line([((a0[0] - x0) * ss, (a0[1] - y0) * ss), ((a1[0] - x0) * ss, (a1[1] - y0) * ss)],
                fill=170, width=fw)
    vmask = np.asarray(vm.resize((ww, hh), Image.BOX), np.float32) / 255.0
    L.put(x0, y0, np.array([0.22, 0.18, 0.15], np.float32) * dim, vmask * 0.65 * veins * alpha)


def thorax_base(lx, ly, nz):
    brk = 0.75 + 0.5 * np.sin(lx * 31 + 2.0) * np.sin(ly * 27 + 1.0)
    w = sstep(1.0, 0.6, np.hypot((lx + 0.05) / 0.30, (ly - 0.58) / 0.09)) * brk
    w = np.maximum(w, sstep(1.0, 0.6, np.hypot((lx - 0.36) / 0.17, (ly - 0.28) / 0.08)) * brk)
    lyre = sstep(0.05, 0.02, np.abs(ly + 0.62 - 0.55 * (lx + 0.3) ** 2)) * sstep(0.15, -0.05, lx) \
        * sstep(-0.85, -0.65, lx)
    w = np.clip(np.maximum(w, lyre), 0, 1) * 0.75
    grain = 0.9 + 0.2 * np.sin(lx * 60 + ly * 23) * np.sin(ly * 51 - lx * 17)
    return (DARK * grain[..., None]) * (1 - w[..., None]) + WHITE * w[..., None]


def head_base(lx, ly, nz):
    w = sstep(-0.45, -0.75, ly) * sstep(-0.6, -0.1, lx)
    return DARK * (1 - w[..., None]) + WHITE * 0.9 * w[..., None]


def eye_base(lx, ly, nz):
    k = 34.0
    f = (np.cos(k * lx) + np.cos(k * (0.5 * lx + 0.866 * ly)) + np.cos(k * (-0.5 * lx + 0.866 * ly)))
    facet = sstep(1.6, 2.8, f)
    lit = np.clip(-0.6 * lx - 0.7 * ly + 0.35, 0, 1)
    col = np.array([0.045, 0.04, 0.05], np.float32) + (facet * lit)[..., None] * np.array(
        [0.30, 0.34, 0.36], np.float32)
    sheen = (sstep(0.5, 0.95, np.hypot(lx, ly)) * np.clip(lx * 0.7 - ly * 0.3, 0, 1))[..., None]
    return col + sheen * np.array([0.05, 0.16, 0.18], np.float32)


def abdomen_fns(fill, n=8):
    def plate_of(f, s):
        seg = f * n
        lp = seg - np.floor(seg)
        top = 0.10 - 0.75 * fill
        bot = 0.30 + 0.45 * fill
        plate = np.maximum(sstep(top + 0.08, top - 0.08, s), sstep(bot - 0.08, bot + 0.08, s))
        inter = sstep(0.80 - 0.25 * fill, 0.92 - 0.2 * fill, lp)
        return plate * (1 - inter * fill), lp

    memb = lerp(np.array([0.22, 0.18, 0.16]), np.array([0.40, 0.025, 0.02]), min(1.0, fill * 1.6))
    memb = memb.astype(np.float32)

    def base(f, s, nz):
        plate, lp = plate_of(f, s)
        white = sstep(0.24, 0.12, lp) * sstep(-0.35, 0.05, s) * (f > 0.1)
        dark = DARK * (1 - white[..., None]) + WHITE * 0.9 * white[..., None]
        return dark * plate[..., None] + memb * (1 - plate[..., None])

    def emis(f, s, nz):
        plate, _ = plate_of(f, s)
        g = fill * (1 - plate) * (0.06 + 1.15 * (1 - nz) ** 2.2)
        return np.array([1.0, 0.22, 0.09], np.float32) * g[..., None]

    return base, emis


def mosquito(L, P, legs, M2S, sc):
    """Draw the mosquito on layer L. M2S maps world mu -> screen px; sc = screen px per mu."""
    T, th = P["T"], -P["pitch"]

    def BW(q):
        return T + rot(np.asarray(q, float), th)

    def BS(q):
        return M2S(BW(q))

    fill = P["fill"]
    for g in legs:
        if not g["d"]["near"]:
            draw_leg(L, g, M2S, sc, far=True)
    antenna(L, P, BW, M2S, sc, th, far=True)

    # --- abdomen: one smooth swept tube, segment pattern in the shader
    n = 24
    ab_len = 0.66 * (1 + 0.18 * fill)
    rmax = 0.064 + 0.090 * fill
    pts, rad = [], []
    for i in range(n):
        s = i / (n - 1)
        cx = 0.10 + s * ab_len
        cy = 0.035 + 0.05 * s ** 1.6 + 0.06 * fill * math.sin(math.pi * s)
        prof = math.sin(math.pi * (0.15 + 0.80 * s)) ** 0.6
        pts.append(BS((cx, cy)))
        rad.append((rmax * prof * (1 + P["pump"]) + 0.008) * sc)
    bfn, efn = abdomen_fns(fill)
    tube_path(L, pts, rad, M_ABD, bfn, efn if fill > 0.01 else None)

    # --- halteres
    h0, h1 = BS((0.13, -0.01)), BS((0.175, 0.05))
    tube(L, h0, h1, 0.006 * sc, 0.005 * sc, M_HALT)
    ellipsoid(L, h1, 0.016 * sc, 0.013 * sc, th, M_HALT)

    # --- thorax
    ellipsoid(L, BS((0.15, -0.105)), 0.046 * sc, 0.028 * sc, th + 0.4, M_CUT)
    ellipsoid(L, BS((0.0, 0.0)), 0.168 * sc, 0.137 * sc, th - 0.35, M_CUT, thorax_base)
    ellipsoid(L, BS((-0.165, 0.04)), 0.042 * sc, 0.040 * sc, th, dict(M_CUT, base=np.array([0.2, 0.15, 0.12])))

    # --- head & eye
    ellipsoid(L, BS((-0.245, 0.05)), 0.085 * sc, 0.080 * sc, th, M_CUT, head_base)
    ellipsoid(L, BS((-0.257, 0.042)), 0.072 * sc, 0.069 * sc, th, M_EYE, eye_base)

    # --- proboscis
    bw = BW((-0.315, 0.10))
    cw = P["contact"]
    rest = rot(unit(V(-0.42, 0.91)), th)
    da = unit(cw - bw)
    dirv = unit(lerp(rest, da, P["aim"]))
    dist = float(math.hypot(*(cw - bw)))
    plen = LP - P["tap"]
    if P["aim"] > 0.999 and dist < plen - 1e-4:
        h = math.sqrt(3 * dist * (plen - dist) / 8)
        nrm = V(-da[1], da[0])
        if nrm[0] < 0:
            nrm = -nrm
        ctrl = (bw + cw) / 2 + nrm * h * 2
        lab = qbez(bw, ctrl, cw, 22)
        tube(L, M2S(bw), M2S(cw), 0.0035 * sc, 0.0030 * sc, M_FASC)
    else:
        tip = bw + dirv * plen
        if tip[1] > 0:                   # never poke through the skin before the bite
            tip = bw + dirv * plen * (-bw[1]) / max(1e-6, tip[1] - bw[1])
        lab = np.linspace(0, 1, 12)[:, None] * (tip - bw) + bw
    labS = np.array([M2S(p) for p in lab])
    tube_path(L, labS, (0.0110 * sc, 0.0085 * sc), M_PROB)
    tdir = unit(labS[-1] - labS[-3])
    ellipsoid(L, labS[-1] - tdir * 0.006 * sc, 0.020 * sc, 0.012 * sc, math.atan2(tdir[1], tdir[0]),
              dict(M_PROB, base=np.array([0.16, 0.12, 0.10])))
    pb = BW((-0.305, 0.085))
    pd = rot(unit(V(-0.58, 0.81)), th)
    pS0, pS1 = M2S(pb), M2S(pb + pd * 0.115)

    def palp_fn(t, s, nz):
        w = sstep(0.70, 0.78, t)[..., None] + 0 * s[..., None]
        return DARK * (1 - w) + WHITE * w

    tube(L, pS0, pS1, 0.013 * sc, 0.011 * sc, M_CUT, palp_fn)

    antenna(L, P, BW, M2S, sc, th, far=False)
    for g in legs:
        if g["d"]["near"]:
            draw_leg(L, g, M2S, sc, far=False)

    # --- wings
    bS = BS((0.04, -0.085))
    Lw = 0.70 * sc
    flap = P["flap"]
    folded = th + 0.035
    if flap < 0.02:
        wing(L, bS + V(0, -0.010 * sc), folded - 0.05, Lw, sc, 0.8, 1.0, 0.75)
        wing(L, bS, folded, Lw, sc, 1.0, 1.0)
    else:
        nw = 9
        ph = P["t"] * 37.0
        for k in range(nw):
            a_st = th + lerp(-1.9, 0.5, ((k + ph) % nw) / (nw - 1))
            wing(L, bS, lerp(folded, a_st, flap), Lw, sc, lerp(1.0, 6.5 / nw, flap), 1 - 0.8 * flap)

    # --- bristles on the thorax
    br = []
    rb = np.random.default_rng(4)
    for a in np.sort(rb.uniform(-2.7, -1.1, 11)):
        q = rot(V(0.168 * math.cos(a), 0.137 * math.sin(a)), -0.35)
        nrm = unit(rot(V(math.cos(a) / 0.168, math.sin(a) / 0.137), -0.35))
        p0 = BS(q)
        p1 = BS(q + rot(nrm, rb.uniform(0.4, 0.9)) * rb.uniform(0.018, 0.034))
        br.append(np.array([p0, p1]))
    lines(L, br, np.array([0.12, 0.10, 0.09]), max(0.8, 0.0022 * sc), 0.6)


def ground_shadow(img, P, legs, M2S, sc):
    T = P["T"]
    h = -T[1]
    k = clamp(1 - (h - 0.45) / 1.2)
    if k > 0:
        c = M2S(V(T[0] + 0.30, 0.0))
        spread = 1 + max(0.0, h - 0.45)
        soft_disc(img, c, 0.62 * sc * spread, 0.045 * sc * spread, (0.25, 0.14, 0.10), 0.45 * k, "over", 2.0)
    for g in legs:
        if g["foot"][1] > -0.06 and P["land"] > 0.3:
            fS = M2S(g["foot"])
            soft_disc(img, fS + V(0.008 * sc, 0.003 * sc), 0.03 * sc, 0.009 * sc, (0.2, 0.1, 0.08),
                      0.5 * P["land"], "over", 1.5)


# ============================================================================
# Shot A / C plate: low-angle macro on skin
# ============================================================================
CX0, CY0 = 230.0, 1250.0     # bite point in A/C world px (world px = frame px at zoom 1)
S_A = 520.0                  # px per mu
PX_MM = S_A / 3.2            # px per mm at the focus plane
ZF = 40.0                    # focus distance, mm
F_PX = PX_MM * ZF
YH = 470.0                   # horizon line, world px
HC = (CY0 - YH) * ZF / F_PX  # lens height above the skin, mm
DOF_K = 0.029                # blur sigma per px of distance from the focus row
PS = 1.25                    # plate px per world px
PA_BOX = (-320.0, -420.0, 1400.0, 2360.0)

PLATE = {}


def plate_shape(box):
    x0, y0, x1, y1 = box
    return int((x1 - x0) * PS), int((y1 - y0) * PS)


def row_blur(img, ys, sig_fn):
    """Depth of field that depends only on the row (a ground plane seen from the side)."""
    sig = sig_fn(ys) * PS
    levels = [0, 1.2, 2.5, 4.5, 7.5, 12, 18, 27, 38]
    li = np.interp(sig, levels, np.arange(len(levels)))
    out = np.zeros_like(img)
    for k, s in enumerate(levels):
        wgt = np.clip(1 - np.abs(li - k), 0, 1)
        if wgt.max() <= 0:
            continue
        rows = np.nonzero(wgt > 0)[0]
        r0, r1 = rows.min(), rows.max() + 1
        pad = int(3 * s) + 4
        a0, a1 = max(0, r0 - pad), min(img.shape[0], r1 + pad)
        b = blur(img[a0:a1], s) if s > 0 else img[a0:a1]
        out[r0:r1] += b[r0 - a0:r1 - a0] * wgt[r0:r1, None, None]
    return out


def hair3d(u, z, length, el0, az, curl, n=12):
    s = np.linspace(0, 1, n)
    el = el0 - curl * s
    ds = length / (n - 1)
    dx = np.concatenate([[0], np.cumsum((np.cos(el) * np.cos(az))[:-1] * ds)])
    dz = np.concatenate([[0], np.cumsum((np.cos(el) * np.sin(az))[:-1] * ds)])
    dh = np.concatenate([[0], np.cumsum(np.sin(el)[:-1] * ds)])
    zz = np.maximum(z + dz, 2.0)
    X = CX0 + (u + dx) * F_PX / zz
    Y = YH + F_PX * (HC - dh) / zz
    return np.stack([X, Y], -1), zz


M_HAIR = dict(base=np.array([0.74, 0.56, 0.38]), amb=0.50, dif=0.7, spec=0.7, shin=30,
              rim=np.array([1.0, 0.82, 0.58]) * 1.6, rimp=1.4)


def stamp_hair(dst, box, pts, width_px, sigma, alpha=0.75):
    """Draw one hair (world px polyline) into dst premultiplied RGBA plate array, with DOF blur."""
    P_ = (np.asarray(pts) - np.array([box[0], box[1]])) * PS
    w = width_px * PS
    pad = int(3 * sigma * PS + w + 6)
    x0, y0 = int(P_[:, 0].min()) - pad, int(P_[:, 1].min()) - pad
    x1, y1 = int(P_[:, 0].max()) + pad, int(P_[:, 1].max()) + pad
    hh, ww = dst.shape[:2]
    if x1 < 0 or y1 < 0 or x0 >= ww or y0 >= hh:
        return
    lay = Layer(y1 - y0, x1 - x0)
    loc = P_ - np.array([x0, y0])
    radii = np.linspace(w * 0.55, w * 0.35, len(loc))
    tube_path(lay, loc, radii, M_HAIR, alpha=alpha)
    lay.box = [0, 0, lay.w, lay.h]
    lay.blur(sigma * PS)
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(ww, x1), min(hh, y1)
    src = lay.a[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]
    sub = dst[Y0:Y1, X0:X1]
    sub[:] = src + sub * (1 - src[..., 3:])


def build_plate_A():
    box = PA_BOX
    pw, ph = plate_shape(box)
    xs = box[0] + (np.arange(pw) + 0.5) / PS
    ys = box[1] + (np.arange(ph) + 0.5) / PS
    img = np.zeros((ph, pw, 3), np.float32)

    BG_TOP = np.array([0.030, 0.036, 0.050])
    BG_HOR = np.array([0.26, 0.15, 0.11])
    gb = np.clip((ys - (YH - 900)) / 900, 0, 1) ** 1.8
    bg_rows = BG_TOP[None, :] * (1 - gb[:, None]) + BG_HOR[None, :] * gb[:, None]
    img[:] = bg_rows[:, None, :]

    rows = np.nonzero(ys > YH + 0.5)[0]
    yg = ys[rows]
    z_all = F_PX * HC / (yg - YH)
    H_ = np.zeros((len(rows), pw))
    FUR = np.zeros_like(H_)
    PORE = np.zeros_like(H_)
    LOW = np.zeros_like(H_)
    DET = np.zeros_like(H_)
    for r0 in range(0, len(rows), 256):
        r1 = min(len(rows), r0 + 256)
        z = np.minimum(z_all[r0:r1], 4000)[:, None]
        u = (xs[None, :] - CX0) / F_PX * z
        v = np.broadcast_to(z, u.shape)
        det = np.clip((300 - z) / 200, 0, 1) * np.ones_like(u)
        det_f = np.clip((110 - z) / 60, 0, 1)
        wu = u + 0.10 * (fbm(u / 0.5, v / 0.5, 2, 71.0) - 0.5)
        wv = v + 0.10 * (fbm(u / 0.5, v / 0.5, 2, 72.0) - 0.5)
        F1, F2, _, _ = voronoi(wu / 0.30, wv / 0.30, 3.0)
        furrow = sstep(0.0, 0.24, F2 - F1)
        big = fbm(u / 1.1, v / 1.1, 3, 61.0)
        F1b, F2b, _, _ = voronoi(u / 0.14, v / 0.14, 9.0)
        fine = sstep(0.0, 0.2, F2b - F1b)
        P1, _, pxp, pyp = voronoi(u / 0.60, v / 0.60, 21.0)
        has = hash2(np.floor(pxp * 7.0), np.floor(pyp * 7.0), 4.0) < 0.5
        pore = np.exp(-(P1 * 0.60 / 0.032) ** 2) * has
        n1 = fbm(u / 0.05, v / 0.05, 3, 31.0)
        H_[r0:r1] = det * (0.38 * furrow + 0.28 * (1 - F1) + 0.9 * big) + det_f * (0.10 * fine + 0.06 * n1) \
            - 0.6 * pore * det
        FUR[r0:r1] = 1 - det * (1 - furrow)
        PORE[r0:r1] = pore * det
        LOW[r0:r1] = fbm(u / 2.5, v / 2.5, 4, 50.0)
        DET[r0:r1] = det
    gy, gx = np.gradient(H_)
    lum = np.clip(0.90 + 3.0 * gx + 1.1 * gy, 0.55, 1.45)
    skin = np.array([0.84, 0.58, 0.46])
    red = np.array([0.82, 0.46, 0.40])
    col = skin + (red - skin) * (LOW[..., None] * 0.7)
    col = col * (0.80 + 0.20 * FUR[..., None])
    col = col + (np.array([0.30, 0.17, 0.14]) - col) * (PORE[..., None] * 0.75)
    col = col * lum[..., None]
    spec = np.clip(lum - 1.12, 0, None) * 1.4 * DET
    col = col + spec[..., None] * np.array([1.0, 0.9, 0.8])
    hz = np.clip((z_all - 80) / 420, 0, 1)[:, None, None]
    col = col + (np.array([0.40, 0.25, 0.20]) - col) * hz
    sheen = np.exp(-((yg - YH - 50) / 90) ** 2)[:, None, None]
    col = col + np.array([1.0, 0.70, 0.50]) * 0.28 * sheen
    col = col * (1 - 0.28 * np.clip((yg - CY0) / 700, 0, 1))[:, None, None]
    col = col * (0.72 + 0.28 * sstep(YH + 80, CY0 - 60, yg))[:, None, None]
    wgt = sstep(YH + 1, YH + 60, yg)[:, None, None]
    img[rows] = (img[rows] * (1 - wgt) + col * wgt).astype(np.float32)
    del H_, FUR, PORE, LOW, DET, gx, gy, lum, col

    sig_fn = lambda y: np.where(y > YH, DOF_K * np.abs(y - CY0), DOF_K * (CY0 - YH) * 1.1)
    img = row_blur(img, ys, sig_fn)

    # bokeh in the background
    rng = np.random.default_rng(3)
    for _ in range(26):
        cx = rng.uniform(box[0], box[2])
        cy = rng.uniform(YH - 650, YH + 80)
        r = rng.uniform(22, 85) * PS
        warm = rng.random() < 0.7
        colb = np.array([1.0, 0.62, 0.34]) if warm else np.array([0.35, 0.62, 0.70])
        a = rng.uniform(0.05, 0.16)
        c = ((cx - box[0]) * PS, (cy - box[1]) * PS)
        x0, y0 = int(max(0, c[0] - r - 3)), int(max(0, c[1] - r - 3))
        x1, y1 = int(min(pw, c[0] + r + 3)), int(min(ph, c[1] + r + 3))
        if x1 <= x0 or y1 <= y0:
            continue
        X = np.arange(x0, x1)[None, :] + 0.5
        Y = np.arange(y0, y1)[:, None] + 0.5
        d = np.hypot(X - c[0], Y - c[1])
        m = sstep(r, r - 2.5 * PS, d) * (0.75 + 0.25 * sstep(r * 0.55, r, d))
        img[y0:y1, x0:x1] += (colb * a)[None, None, :] * m[..., None]

    # vellus hairs at many depths (behind the focus plane go in the plate, in front go in fg)
    prem = np.concatenate([img, np.ones(img.shape[:2] + (1,), np.float32)], -1)
    fg = np.zeros((ph, pw, 4), np.float32)
    hairs = []
    for _ in range(230):
        z = math.exp(rng.uniform(math.log(17), math.log(260)))
        xw = rng.uniform(box[0] - 100, box[2] + 100)
        u = (xw - CX0) / F_PX * z
        root_y = YH + F_PX * HC / z
        near_focus = 0.85 * ZF < z < 1.45 * ZF
        if near_focus and 60 < xw < 1080 and rng.random() < 0.85:
            continue
        if z < 0.85 * ZF and not (xw < 140 or xw > 980):
            continue
        hairs.append((z, u, root_y))
    hairs.sort(key=lambda h: -h[0])
    nfg = 0
    for z, u, root_y in hairs:
        length = rng.uniform(1.0, 2.4)
        el0 = rng.uniform(0.45, 0.95)
        az = rng.uniform(-0.5, 0.6)
        pts, zz = hair3d(u, z, length, el0, az, rng.uniform(0.2, 0.6))
        width = 0.05 * F_PX / z
        sigma = DOF_K * abs(root_y - CY0)
        if z < 0.85 * ZF:
            if nfg >= 6:
                continue
            nfg += 1
            stamp_hair(fg, box, pts, width, sigma, 0.7)
        else:
            stamp_hair(prem, box, pts, width, sigma, 0.75)
    img = prem[..., :3]
    a = fg[..., 3:]
    fg_rgb = np.where(a > 1e-4, fg[..., :3] / np.maximum(a, 1e-4), 0)
    fg8 = np.concatenate([np.clip(fg_rgb, 0, 1), np.clip(a, 0, 1)], -1)
    return (Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8), "RGB"),
            Image.fromarray((fg8 * 255 + 0.5).astype(np.uint8), "RGBA"))


# ============================================================================
# Shot B plate: skin cross-section
# ============================================================================
PB_BOX = (-260.0, -320.0, 1340.0, 2240.0)
SB = 1400.0
RC_OUT, RC_IN = 38.0, 30.0
RD_OUT, RD_IN = 78.0, 66.0
FOLL0, FOLL1 = V(40.0, 1120.0), V(190.0, 520.0)


def ys_B(x):
    return 520 + 7 * np.sin(x / 41.0) + 4 * np.sin(x / 17.0 + 1.3)


def J_B(x):
    return 845 + 36 * np.sin(x / 64.0 + 0.7) + 9 * np.sin(x / 23.0)


def Yc_B(x):
    return 1265 + 26 * np.sin(x / 190.0 + 0.4)


def Yd_B(x):
    return 1760 + 40 * np.sin(x / 260.0 + 2.0)


YS0 = float(ys_B(540.0))


def build_plate_B():
    box = PB_BOX
    pw, ph = plate_shape(box)
    xs = box[0] + (np.arange(pw) + 0.5) / PS
    ys = box[1] + (np.arange(ph) + 0.5) / PS
    img = np.zeros((ph, pw, 3), np.float32)
    C = lambda *c: np.array(c, np.float64)
    for r0 in range(0, ph, 240):
        r1 = min(ph, r0 + 240)
        X = np.broadcast_to(xs[None, :], (r1 - r0, pw))
        Y = np.broadcast_to(ys[r0:r1, None], (r1 - r0, pw))
        ysf = ys_B(X)
        jj = J_B(X)
        # air
        g = np.clip((Y - (ysf - 700)) / 700, 0, 1) ** 1.6
        air = C(0.03, 0.035, 0.05) * (1 - g[..., None]) + C(0.22, 0.12, 0.09) * g[..., None]
        # stratum corneum
        dsc = Y - ysf
        F1, F2, PX, PY = voronoi(X / 58.0, dsc / 8.5, 5.0, 0.7)
        flake = sstep(0.0, 0.18, F2 - F1)
        var = hash2(np.floor(PX * 3), np.floor(PY * 3), 1.0)
        sc_col = (C(0.80, 0.64, 0.54) * (1 - flake[..., None]) + C(0.95, 0.86, 0.76) * flake[..., None]) \
            * (0.92 + 0.08 * var[..., None])
        # epidermis: cells flatten toward the surface
        Dt = np.maximum(jj - ysf - 40, 50)
        dd = np.clip(Y - ysf - 40, 0, None)
        dfrac = np.clip(dd / Dt, 0, 1)
        cy = 2.4 * np.minimum(dd, Dt) - 0.7 * np.minimum(dd, Dt) ** 2 / Dt + np.maximum(dd - Dt, 0)
        E1, E2, EX, EY = voronoi(X / 36.0, cy / 36.0, 7.0, 0.8)
        memb = sstep(0.0, 0.10, E2 - E1)
        nuc = sstep(0.30, 0.22, E1)
        nucleolus = sstep(0.09, 0.05, E1)
        cv = hash2(np.floor(EX * 13), np.floor(EY * 13), 2.0)
        cyto = C(0.95, 0.72, 0.66) * (0.93 + 0.07 * cv[..., None])
        ep = C(0.72, 0.44, 0.45) * (1 - memb[..., None]) + cyto * memb[..., None]
        ep = ep * (1 - nuc[..., None]) + C(0.55, 0.32, 0.48) * nuc[..., None]
        ep = ep * (1 - 0.5 * nucleolus[..., None])
        gran = sstep(0.05, 0.12, dfrac) * sstep(0.32, 0.22, dfrac) * (vnoise(X / 3, Y / 3, 9) > 0.72)
        ep = ep * (1 - 0.45 * gran[..., None]) + C(0.45, 0.25, 0.40) * 0.45 * gran[..., None]
        basal = sstep(0.80, 0.95, dfrac)
        mel = basal * (vnoise(X / 4, Y / 4, 3) > 0.6)
        ep = ep * (1 - 0.18 * basal[..., None]) * (1 - 0.35 * mel[..., None]) + C(0.40, 0.25, 0.18) * 0.35 * mel[..., None]
        # dermis: wavy collagen
        n1 = fbm(X / 150, Y / 60, 3, 11)
        n2 = fbm(X / 50, Y / 25, 3, 12)
        fib = 0.5 + 0.5 * np.sin((Y + 70 * n1) / 7.5 + 4 * n2)
        fib2 = 0.5 + 0.5 * np.sin((Y * 0.6 + X * 0.25 + 90 * n2) / 11)
        pap = sstep(jj + 150, jj + 20, Y)
        fiber = fib ** 3 * (1 - 0.6 * pap)
        mixf = np.clip(0.55 * fiber + 0.25 * fib2 ** 4, 0, 1)[..., None]
        der = C(0.90, 0.62, 0.58) * (1 - mixf) + C(0.98, 0.80, 0.74) * mixf
        der = der * (0.92 + 0.08 * n2[..., None])
        deep = np.clip((Y - 1000) / 1200, 0, 1)[..., None]
        der = der * (1 - 0.25 * deep) + C(0.62, 0.26, 0.26) * 0.25 * deep
        # hair follicle (left)
        fv = FOLL1 - FOLL0
        fl = np.hypot(*fv)
        fu = fv / fl
        qx, qy = X - FOLL0[0], Y - FOLL0[1]
        tt = np.clip((qx * fu[0] + qy * fu[1]) / fl, -0.08, 1.0)
        dist = np.hypot(qx - tt * fv[0], qy - tt * fv[1])
        sheath = sstep(36, 33, dist) * (Y > ysf + 2)
        rings = 0.5 + 0.5 * np.sin(dist / 3.0)
        sheath_col = C(0.93, 0.76, 0.70) * (0.92 + 0.08 * rings[..., None])
        bulb = sstep(1.0, 0.9, np.hypot((X - FOLL0[0]) / 46, (Y - FOLL0[1]) / 56))
        sheath = np.maximum(sheath, bulb)
        sheath_col = sheath_col * (1 - bulb[..., None] * 0.3) + C(0.55, 0.35, 0.30) * 0.3 * bulb[..., None]
        sg = sstep(1.0, 0.85, np.hypot((X - 128) / 50, (Y - 880) / 40))
        sgF1, sgF2, _, _ = voronoi(X / 22, Y / 22, 33.0)
        sg_col = C(0.98, 0.90, 0.68) * (0.85 + 0.15 * sstep(0.0, 0.15, sgF2 - sgF1)[..., None])
        # assemble tissue
        w_sc = sstep(ysf - 1, ysf + 1, Y)
        w_ep = sstep(ysf + 39, ysf + 42, Y)
        w_de = sstep(jj - 1.5, jj + 1.5, Y)
        tis = sc_col * (1 - w_ep[..., None]) + ep * w_ep[..., None]
        tis = tis * (1 - w_de[..., None]) + der * w_de[..., None]
        sgm = (sg * w_de)[..., None]
        tis = tis * (1 - sgm) + sg_col * sgm
        shm = (sheath * (1 - sg))[..., None]
        tis = tis * (1 - shm) + sheath_col * shm
        # capillary
        dyc = Y - Yc_B(X)
        ad = np.abs(dyc)
        wl = sstep(RC_IN + 1, RC_IN - 1, ad)
        ww_ = sstep(RC_OUT + 1, RC_OUT - 1, ad) - wl
        lsh = np.sqrt(np.clip(1 - (dyc / RC_IN) ** 2, 0, 1))
        plasma = C(0.97, 0.60, 0.50) * (0.62 + 0.38 * lsh[..., None])
        en = sstep(1.0, 0.6, np.hypot(((X % 120) - 60) / 26, (ad - (RC_IN + RC_OUT) / 2) / 4))
        wall = C(0.86, 0.52, 0.52) * (1 - en[..., None]) + C(0.55, 0.30, 0.45) * en[..., None]
        tis = tis * (1 - (wl + ww_)[..., None]) + plasma * wl[..., None] + wall * ww_[..., None]
        # deep venule
        dyd = Y - Yd_B(X)
        add = np.abs(dyd)
        wl2 = sstep(RD_IN + 1, RD_IN - 1, add)
        ww2 = sstep(RD_OUT + 1, RD_OUT - 1, add) - wl2
        d1, d2, _, _ = voronoi(X / 17, Y / 17, 44.0)
        cells = sstep(0.42, 0.30, d1) * (1 - 0.35 * sstep(0.18, 0.05, d1))
        lumd = C(0.42, 0.05, 0.05) * (1 - cells[..., None]) + C(0.72, 0.10, 0.09) * cells[..., None]
        lumd = lumd * (0.6 + 0.4 * np.sqrt(np.clip(1 - (dyd / RD_IN) ** 2, 0, 1)))[..., None]
        tis = tis * (1 - (wl2 + ww2)[..., None]) + lumd * wl2[..., None] + C(0.80, 0.45, 0.45) * ww2[..., None]
        # light from above, edge highlight on the surface
        tis = tis * (1.06 - 0.22 * np.clip((Y - ysf) / 1500, 0, 1))[..., None]
        tis = tis + C(1.0, 0.9, 0.8) * 0.35 * np.exp(-((Y - ysf - 2) / 2.5) ** 2)[..., None]
        wt = sstep(ysf - 1, ysf + 1, Y)[..., None]
        out = air * (1 - wt) + tis * wt
        # hair shaft (through skin and above it)
        hv = V(320.0, -200.0) - FOLL0
        hl = np.hypot(*hv)
        hu = hv / hl
        tt2 = np.clip((qx * hu[0] + qy * hu[1]) / hl, 0, 1)
        dist2 = np.hypot(qx - tt2 * hv[0], qy - tt2 * hv[1])
        shaft = sstep(14, 12, dist2) * (tt2 > 0.01)
        cut = 0.5 + 0.5 * np.sin((qx * hu[0] + qy * hu[1]) / 5.0 + dist2 * 0.3)
        sh = np.clip(1 - (dist2 / 13) ** 2, 0, 1)
        shaft_col = C(0.36, 0.23, 0.15) * (0.55 + 0.45 * np.sqrt(sh)[..., None]) * (0.9 + 0.1 * cut[..., None])
        shaft_col = shaft_col + C(1.0, 0.8, 0.6) * (0.35 * sstep(0.7, 1.0, (qx * -hu[1] + qy * hu[0]) / -13))[..., None]
        out = out * (1 - shaft[..., None]) + shaft_col * shaft[..., None]
        img[r0:r1] = out.astype(np.float32)

    # papillary capillary loops
    lay = Layer(ph, pw)
    xx = np.arange(-200, 1300, 1.0)
    jv = J_B(xx)
    mins = [i for i in range(1, len(xx) - 1) if jv[i] < jv[i - 1] and jv[i] <= jv[i + 1]]
    mloop = dict(base=np.array([0.85, 0.26, 0.24]), amb=0.45, dif=0.7, spec=0.5, shin=20, rim=RIMW * 0.3)
    for i in mins:
        x, j = xx[i], jv[i]
        if abs(x - 540) < 60:
            continue
        pts = [V(x - 8, j + 140), V(x - 8, j + 40)]
        arc = [V(x + 8 * math.cos(a), j + 40 - 8 * math.sin(a)) for a in np.linspace(math.pi, 0, 8)]
        path = np.array(pts + arc + [V(x + 8, j + 140)])
        tube_path(lay, (path - np.array([box[0], box[1]])) * PS, 4.5 * PS, mloop)
    rng = np.random.default_rng(21)
    mfb = dict(base=np.array([0.55, 0.32, 0.45]), amb=0.5, dif=0.6, spec=0.3, shin=15, rim=(0, 0, 0))
    for _ in range(140):
        x = rng.uniform(box[0], box[2])
        y = rng.uniform(950, 2200)
        if abs(y - Yc_B(x)) < 60 or abs(y - Yd_B(x)) < 100:
            continue
        ellipsoid(lay, ((x - box[0]) * PS, (y - box[1]) * PS), rng.uniform(9, 15) * PS, rng.uniform(2.5, 4) * PS,
                  rng.uniform(-0.3, 0.3), mfb)
    lay.box = [0, 0, pw, ph]
    lay.over(img)

    sig_fn = lambda y: np.where(y < ys_B(540) - 30, 7.0, np.clip((y - 1550) / 60, 0, 5.0))
    img = row_blur(img, ys, sig_fn)
    for _ in range(14):
        cx = rng.uniform(box[0], box[2])
        cy = rng.uniform(box[1], 380)
        r = rng.uniform(25, 75) * PS
        c = ((cx - box[0]) * PS, (cy - box[1]) * PS)
        soft_disc(img, c, r, r, (1.0, 0.62, 0.34), rng.uniform(0.04, 0.10), "add", 0.4)
    return Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8), "RGB")


# ============================================================================
# Cameras
# ============================================================================
def handheld(t):
    return (2.5 * math.sin(2 * math.pi * 0.31 * t) + 1.5 * math.sin(2 * math.pi * 0.77 * t + 1),
            2.0 * math.sin(2 * math.pi * 0.43 * t + 2) + 1.2 * math.sin(2 * math.pi * 0.91 * t))


def cam_A(t):
    cx, cy, z = 560.0, 1000.0, 1.0
    p1 = prog(t, 2.4, 5.6)
    cx, cy, z = lerp(cx, 420.0, p1), lerp(cy, 1050.0, p1), lerp(z, 1.30, p1)
    p2 = prog(t, 5.4, 6.6)
    cx, cy, z = lerp(cx, 300.0, p2), lerp(cy, 1170.0, p2), lerp(z, 1.75, p2)
    zb = 0.0
    if t > 6.55:
        u = ramp(t, 6.55, 7.0)
        z *= math.exp(1.7 * u * u)
        cx, cy = lerp(cx, CX0, smooth(u)), lerp(cy, CY0 + 10, smooth(u))
        zb = 0.30 * u * u
    if t > 2.25:
        cy += 5 * math.exp(-(t - 2.25) * 7) * math.sin((t - 2.25) * 28)
    hx, hy = handheld(t)
    return cx + hx, cy + hy, z, zb


def cam_C(t):
    cx, cy = 640.0, 1010.0
    z = lerp(1.28, 1.36, prog(t, 11.9, 13.6))
    zb = 0.0
    if t < 11.95:
        u = ramp(t, 11.5, 11.95)
        e = ease_out(u)
        z *= math.exp(1.2 * (1 - e))
        cx, cy = lerp(780.0, cx, e), lerp(1050.0, cy, e)
        zb = 0.25 * (1 - u) ** 2
    p = prog(t, 13.9, 14.7)
    cx, cy, z = lerp(cx, CX0 + 60, p), lerp(cy, CY0 - 80, p), lerp(z, 1.9, p)
    hx, hy = handheld(t)
    return cx + hx, cy + hy, z, zb


def cam_B(t):
    u = ramp(t, 7.0, 7.55)
    z = lerp(0.78, 1.0, ease_out(u))
    zb = 0.22 * (1 - u) ** 2
    cx, cy = 540.0, 980.0
    p = prog(t, 7.6, 9.8)
    cx, cy, z = lerp(cx, 520.0, p), lerp(cy, 1040.0, p), z * lerp(1, 1.08, p)
    q = prog(t, 9.9, 11.0)
    cy, z = lerp(cy, 820.0, q), z * lerp(1, 0.95, q)
    if t > 11.05:
        v = ramp(t, 11.05, 11.5)
        z *= math.exp(1.8 * v * v)
        cx, cy = lerp(cx, 540.0, smooth(v)), lerp(cy, 470.0, smooth(v))
        zb = 0.30 * v * v
    hx, hy = handheld(t)
    return cx + hx * 0.6, cy + hy * 0.6, z, zb


def sample_plate(img, box, cam, mode="RGB"):
    cx, cy, z = cam[:3]
    a = PS / z
    c = (cx - W / 2 / z - box[0]) * PS
    f = (cy - H / 2 / z - box[1]) * PS
    out = img.transform((W, H), Image.AFFINE, (a, 0, c, 0, a, f), resample=Image.BILINEAR)
    return np.asarray(out, np.float32) / 255.0


def world_to_screen(p, cam):
    cx, cy, z = cam[:3]
    return np.array([(p[0] - cx) * z + W / 2, (p[1] - cy) * z + H / 2])


# ============================================================================
# Post: bloom, grade, vignette, zoom blur, grain
# ============================================================================
_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
_r = np.sqrt(((_xx - W / 2) / (W * 0.62)) ** 2 + ((_yy - H / 2) / (H * 0.62)) ** 2)
VIG = (1 - 0.42 * np.clip(_r, 0, 1.3) ** 2.4)[..., None].astype(np.float32)
del _yy, _xx, _r


def bloom(img, thr=0.80, amt=0.55):
    small = img[:H // 4 * 4, :W // 4 * 4].reshape(H // 4, 4, W // 4, 4, 3).mean((1, 3))
    b = np.clip(small - thr, 0, None)
    b = blur(b, 4) + 0.6 * blur(b, 12)
    return img + resize_f(b, W, H) * amt


def grade(img):
    x = np.clip(img, 0, None)
    x = x / (1 + 0.22 * x) * 1.22
    lum = x @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    x = x + (1 - np.clip(lum, 0, 1))[..., None] ** 3 * np.array([-0.012, 0.004, 0.020], np.float32)
    x = x + np.clip(lum - 0.5, 0, 1)[..., None] * np.array([0.02, 0.006, -0.02], np.float32)
    x = np.clip(x, 0, 1)
    x = x + (x * x * (3 - 2 * x) - x) * 0.25
    return x * VIG


def zoom_blur(img, k, center, n=8):
    if k < 0.004:
        return img
    pil = Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8))
    acc = img.copy()
    cx, cy = center
    for i in range(1, n):
        s = 1 + k * i / (n - 1)
        im = pil.transform((W, H), Image.AFFINE, (1 / s, 0, cx - cx / s, 0, 1 / s, cy - cy / s),
                           resample=Image.BILINEAR)
        acc += np.asarray(im, np.float32) / 255.0
    return acc / n


def finish(img, t, i, zb=0.0, zc=(W / 2, H / 2)):
    img = bloom(img)
    img = grade(img)
    img = zoom_blur(img, zb, zc)
    if GRAIN:
        g = np.random.default_rng(1000 + i).standard_normal((H, W, 1)).astype(np.float32)
        img = img + g * 0.012
    fade = prog(t, 0.0, 0.3) * (1 - prog(t, 14.6, 15.0))
    img = img * fade
    return (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)


# ============================================================================
# Frames
# ============================================================================
def frame_macro(t, i, shot):
    cam = cam_A(t) if shot == "A" else cam_C(t)
    cx, cy, z, zb = cam
    plate, fg = PLATE["A"]
    img = sample_plate(plate, PA_BOX, cam)
    img = np.ascontiguousarray(img)
    sc = S_A * z

    def M2S(p):
        return np.array([(CX0 + S_A * p[0] - cx) * z + W / 2, (CY0 + S_A * p[1] - cy) * z + H / 2])

    P = pose(t)
    legs = leg_geom(P)
    ground_shadow(img, P, legs, M2S, sc)
    bite = M2S(V(0, 0))
    if 3.9 < t < 14.2:
        k = prog(t, 3.9, 4.4) * (1 - prog(t, 13.6, 14.2))
        soft_disc(img, bite + V(0, 0.004 * sc), 0.05 * sc, 0.012 * sc, (0.35, 0.16, 0.13), 0.55 * k, "over", 1.2)
    if t > 14.0:
        g = prog(t, 14.0, 14.9)
        soft_disc(img, bite, 0.42 * sc * g, 0.075 * sc * g, (1.0, 0.55, 0.52), 0.75 * g, "mul", 1.3)
        soft_disc(img, bite + V(0, -0.010 * sc), 0.20 * sc * g, 0.030 * sc * g, (0.95, 0.35, 0.30), 0.35 * g, "over", 1.6)
        soft_disc(img, bite + V(-0.03 * sc, -0.022 * sc), 0.12 * sc * g, 0.012 * sc * g, (1.0, 0.85, 0.80), 0.22 * g, "add", 2)
        soft_disc(img, bite, 0.012 * sc, 0.005 * sc, (0.45, 0.06, 0.05), 0.8 * g, "over", 0.8)
    if P["T"][1] > -4.0:
        L = Layer()
        mosquito(L, P, legs, M2S, sc)
        L.blur(7.0 * (1 - prog(t, 0.3, 2.1)) * z if shot == "A" else 0.0)
        L.over(img)
    fga = sample_plate(fg, PA_BOX, cam)
    a = fga[..., 3:]
    img = img * (1 - a) + fga[..., :3] * a
    return finish(img, t, i, zb, bite if shot == "A" else world_to_screen(
        V(CX0 + S_A * 1.05, CY0 + S_A * -0.38), cam))


# ---- shot B ----------------------------------------------------------------
def _b_entry():
    P = pose(7.0)
    T, th = P["T"], -P["pitch"]
    bw = T + rot(V(-0.315, 0.10), th)
    C = V(540.0, YS0)
    d0 = unit(-bw)
    ins = max(0.0, LP - math.hypot(*bw))
    return C, d0, C + d0 * (ins * SB + 20)


B_C, B_D0, B_TIP0 = _b_entry()
B_KEYS = [
    (7.0, B_TIP0, math.degrees(math.atan2(B_D0[1], B_D0[0]))),
    (7.55, B_TIP0 + B_D0 * 15, math.degrees(math.atan2(B_D0[1], B_D0[0]))),
    (8.55, V(400.0, 1000.0), 96.0),
    (8.95, V(320.0, 1090.0), 128.0),
    (9.20, V(380.0, 1000.0), 108.0),
    (9.55, V(570.0, 1105.0), 58.0),
    (9.80, V(640.0, float(Yc_B(640.0)) - 10.0), 78.0),
]


def stylet_tip(t):
    if t <= B_KEYS[0][0]:
        return B_KEYS[0][1], B_KEYS[0][2]
    for (t0, p0, a0), (t1, p1, a1) in zip(B_KEYS, B_KEYS[1:]):
        if t <= t1:
            u = smooth((t - t0) / (t1 - t0))
            return lerp(p0, p1, u), lerp(a0, a1, u)
    return B_KEYS[-1][1], B_KEYS[-1][2]


def stylet_curve(t, n=44):
    tip, ang = stylet_tip(t)
    tdir = V(math.cos(math.radians(ang)), math.sin(math.radians(ang)))
    dl = math.hypot(*(tip - B_C))
    return cbez(B_C, B_C + B_D0 * dl * 0.35, tip - tdir * dl * 0.30, tip, n)


def arc_param(pts):
    seg = np.hypot(*np.diff(pts, axis=0).T)
    return np.concatenate([[0], np.cumsum(seg)])


def point_at(pts, cum, s):
    s = clamp(s, 0, cum[-1])
    k = int(np.searchsorted(cum, s, side="right") - 1)
    k = min(max(k, 0), len(pts) - 2)
    u = (s - cum[k]) / max(1e-9, cum[k + 1] - cum[k])
    return pts[k] + (pts[k + 1] - pts[k]) * u, unit(pts[k + 1] - pts[k])


_rng = np.random.default_rng(77)
RBC = [dict(x0=_rng.uniform(0, 1800), lane=_rng.uniform(-0.62, 0.62), r=_rng.uniform(10, 13),
            asp=_rng.uniform(0.35, 1.0), tilt=_rng.uniform(-0.6, 0.6), ph=_rng.uniform(0, 6.28))
       for _ in range(64)]
SUCK = [dict(r=9.82 + j * 0.042 + _rng.uniform(0, 0.02), lane=_rng.uniform(-0.5, 0.5)) for j in range(40)]
SALIVA = [8.62, 8.98, 9.28, 9.62]
M_RBC = dict(base=np.array([0.80, 0.07, 0.06]), amb=0.45, dif=0.75, spec=0.55, shin=25,
             rim=np.array([1.0, 0.4, 0.3]) * 0.5)
M_STY = dict(base=np.array([0.62, 0.42, 0.22]), amb=0.42, dif=0.85, spec=0.9, shin=40,
             rim=np.array([1.0, 0.8, 0.5]) * 0.7, rimp=1.6)
M_CHAN = dict(base=np.array([0.20, 0.10, 0.07]), amb=0.6, dif=0.4, spec=0.2, shin=10, rim=(0, 0, 0))
M_BLOOD = dict(base=np.array([0.78, 0.05, 0.04]), amb=0.55, dif=0.6, spec=0.7, shin=30,
               rim=np.array([1.0, 0.3, 0.2]) * 0.4)


def rbc_base(lx, ly, nz):
    d = np.hypot(lx, ly)
    return M_RBC["base"] * (0.72 + 0.28 * sstep(0.15, 0.7, d))[..., None]


def flow_dist(t):
    w = 2 * math.pi * 1.2
    return 150 * t - 55 / w * math.cos(w * t)


def frame_B(t, i):
    cam = cam_B(t)
    cx, cy, z, zb = cam
    img = np.ascontiguousarray(sample_plate(PLATE["B"], PB_BOX, cam))

    def W2S(p):
        return np.array([(p[0] - cx) * z + W / 2, (p[1] - cy) * z + H / 2])

    pts = stylet_curve(t)
    ptsS = np.array([W2S(p) for p in pts])
    cum = arc_param(ptsS)
    tip = ptsS[-1]
    R = 9.0 * z

    # wound tract and saliva clouds
    Lw_ = Layer()
    tube_path(Lw_, ptsS, R * 2.4, dict(base=np.array([0.50, 0.22, 0.22]), amb=1, dif=0, spec=0, rim=(0, 0, 0)),
              alpha=0.30)
    Lw_.blur(6 * z)
    Lw_.over(img)
    for ts in SALIVA:
        age = t - ts
        if 0 < age < 2.4:
            p = W2S(stylet_tip(ts)[0])
            r = (18 + 120 * (1 - math.exp(-age * 2.2))) * z
            a = 0.42 * float(sstep(0, 0.08, age)) * math.exp(-age * 0.9)
            soft_disc(img, p, r, r, (0.45, 0.95, 0.80), a, "over", 1.5)
            soft_disc(img, p, r * 0.5, r * 0.5, (0.75, 1.0, 0.92), a * 0.6, "add", 2.0)

    # red cells in the capillary
    L = Layer()
    fd = flow_dist(t)
    for c in RBC:
        x = (c["x0"] + fd) % 1800 - 260
        y = float(Yc_B(x)) + c["lane"] * (RC_IN - c["r"])
        s = W2S(V(x, y))
        ang = c["tilt"] + 0.4 * math.sin(t * 2 + c["ph"])
        ellipsoid(L, s, c["r"] * z, c["r"] * c["asp"] * z, ang + math.pi / 2, M_RBC, rbc_base)
    tip_w, _ = stylet_tip(t)
    if t > 9.8:
        for c in SUCK:
            age = t - c["r"]
            if age < 0:
                continue
            if age < 0.30:
                u = smooth(age / 0.30)
                x = lerp(tip_w[0] - 170, tip_w[0], u)
                y = lerp(float(Yc_B(x)) + c["lane"] * 18, tip_w[1], u)
                ellipsoid(L, W2S(V(x, y)), 11 * z, 8 * z, 0.3, M_RBC, rbc_base)
    L.over(img)

    # pierce flash
    if 9.78 < t < 10.3:
        a = t - 9.78
        r = (10 + 90 * a / 0.5) * z
        soft_disc(img, tip, r, r, (1.0, 0.75, 0.7), 0.35 * (1 - a / 0.52), "add", 3.0)

    # stylet bundle with its food channel
    L2 = Layer()
    tube_path(L2, ptsS, (R * 1.1, R * 0.8), M_STY)
    tube_path(L2, ptsS, (R * 0.42, R * 0.32), M_CHAN)
    fill = prog(t, 9.85, 10.9)
    if fill > 0:
        s0 = cum[-1] * (1 - fill)
        k0 = int(np.searchsorted(cum, s0))
        sub = np.vstack([point_at(ptsS, cum, s0)[0], ptsS[k0:]])
        if len(sub) >= 2:
            tube_path(L2, sub, R * 0.40, M_BLOOD)
        for c in SUCK:
            age = t - c["r"] - 0.30
            if age < 0:
                continue
            s = cum[-1] - 420 * z * age
            if s < s0 or s < 0:
                continue
            p, d = point_at(ptsS, cum, s)
            ellipsoid(L2, p, R * 0.75, R * 0.34, math.atan2(d[1], d[0]),
                      dict(M_RBC, base=np.array([0.50, 0.02, 0.02])))
    # serrated tip
    tdir = unit(ptsS[-1] - ptsS[-3])
    nrm = V(-tdir[1], tdir[0])
    teeth = []
    for k in range(4):
        b = tip - tdir * (6 + 7 * k) * z
        for sg in (1, -1):
            teeth.append(np.array([b + nrm * sg * R * 0.9, b + nrm * sg * R * 1.45 - tdir * 4 * z]))
    lines(L2, teeth, np.array([0.30, 0.18, 0.10]), max(1.0, 2.0 * z), 0.9)
    L2.over(img)

    # the mosquito herself, above the surface (head, bowed labium, front legs)
    P = pose(t)
    legs = leg_geom(P)

    def M2S(p):
        return W2S(V(540.0 + SB * p[0], YS0 + SB * p[1]))

    L3 = Layer()
    mosquito(L3, P, legs, M2S, SB * z)
    L3.over(img)
    zc = (W / 2, H / 2) if t < 9 else W2S(V(540.0, 470.0))
    return finish(img, t, i, zb, zc)


def render_frame(i):
    t = i / FPS
    if t < T_A_END:
        return frame_macro(t, i, "A")
    if t < T_B_END:
        return frame_B(t, i)
    return frame_macro(t, i, "C")


def render_bytes(i):
    return render_frame(i).tobytes()


# ============================================================================
# Sound design (synthesised)
# ============================================================================
SR = 44100


def spec_filter(x, gain_fn, N=2048, hop=512):
    """Time-varying filter: gain_fn(t_seconds[:,None], f_hz[None,:]) -> gain."""
    pad = np.concatenate([np.zeros(N), x, np.zeros(N)])
    nfr = (len(pad) - N) // hop + 1
    idx = np.arange(N)[None, :] + hop * np.arange(nfr)[:, None]
    win = np.hanning(N)
    F = np.fft.rfft(pad[idx] * win, axis=1)
    times = (hop * np.arange(nfr) - N / 2) / SR
    freqs = np.fft.rfftfreq(N, 1 / SR)
    y = np.fft.irfft(F * gain_fn(times[:, None], freqs[None, :]), n=N, axis=1) * win
    out = np.zeros(len(pad))
    for k in range(nfr):
        out[k * hop:k * hop + N] += y[k]
    return out[N:N + len(x)] / 1.5


def make_audio(path):
    n = int(DUR * SR)
    tt = np.arange(n) / SR
    Lc = np.zeros(n)
    Rc = np.zeros(n)
    rng = np.random.default_rng(5)

    def place(sig, t0, gain=1.0, pan=0.0):
        i0 = int(round(t0 * SR))
        if i0 >= n:
            return
        if i0 < 0:
            sig, i0 = sig[-i0:], 0
        m = min(len(sig), n - i0)
        pan = np.clip(np.broadcast_to(pan, (len(sig),))[:m], -1, 1)
        a = (pan + 1) * math.pi / 4
        Lc[i0:i0 + m] += sig[:m] * gain * np.cos(a) * math.sqrt(2)
        Rc[i0:i0 + m] += sig[:m] * gain * np.sin(a) * math.sqrt(2)

    def secs(d):
        return np.arange(int(d * SR)) / SR

    def mix(*sigs):
        out = np.zeros(max(len(x) for x in sigs))
        for x in sigs:
            out[:len(x)] += x
        return out

    def noise(d):
        return rng.standard_normal(int(d * SR))

    def lp(x, fc):
        return spec_filter(x, lambda t, f: 1 / (1 + (f / fc) ** 4))

    def bp_sweep(x, f0, f1, q=0.5):
        d = len(x) / SR
        return spec_filter(x, lambda t, f: np.exp(
            -0.5 * (np.log((f + 1) / (f0 * (f1 / f0) ** np.clip(t / d, 0, 1)))) ** 2 / q ** 2))

    def tick(f=3200.0, dec=0.002, dur=0.03):
        x = secs(dur)
        return (np.sin(2 * np.pi * f * x) * 0.6 + rng.standard_normal(len(x)) * 0.4) * np.exp(-x / dec)

    def thump(f0, f1, dec, dur):
        x = secs(dur)
        f = f1 + (f0 - f1) * np.exp(-x / 0.03)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x / dec) * (1 - np.exp(-x / 0.002))

    def bubble(f0, f1, dur):
        x = secs(dur)
        f = f0 * (f1 / f0) ** (x / dur)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * x / dur) ** 2

    def grain(f, dur, bend=0.0):
        x = secs(dur)
        ff = f * (1 + bend * x / dur)
        return np.sin(2 * np.pi * np.cumsum(ff) / SR) * np.hanning(len(x))

    def whine(dur, f_fn, amp_fn, seed):
        x = secs(dur)
        r = np.random.default_rng(seed)
        knots = np.arange(0, dur + 0.1, 0.05)
        jit = np.interp(x, knots, r.uniform(-1, 1, len(knots)))
        f = f_fn(x) * (1 + 0.010 * np.sin(2 * np.pi * 6.3 * x) + 0.006 * np.sin(2 * np.pi * 11.7 * x + 1)
                       + 0.012 * jit)
        ph = 2 * np.pi * np.cumsum(f) / SR
        harm = [1.0, 0.62, 0.45, 0.30, 0.22, 0.14, 0.09, 0.05]
        sig = sum(a * np.sin((k + 1) * ph + k * 0.7) for k, a in enumerate(harm))
        return sig * amp_fn(x) / 3.0

    # room tone (macro shots) and body interior (cross-section)
    inB = sm_arr(tt, 6.99, 7.01) * (1 - sm_arr(tt, 11.49, 11.51))
    room = lp(noise(DUR), 400) * 0.09 * (1 - inB)
    place(room, 0.0)
    body = lp(noise(DUR), 200) * (0.30 + 0.10 * np.sin(2 * np.pi * 0.35 * tt)) * inB
    place(body, 0.0)

    # flight whine in, wings stop on landing
    wa = whine(2.6, lambda x: 560 * (1.035 - 0.035 * sm_arr(x, 0, 2.2)) * (1 - 0.45 * sm_arr(x, 2.22, 2.5)),
               lambda x: (0.12 + 0.88 * sm_arr(x, 0, 2.1) ** 1.5) * (1 - sm_arr(x, 2.22, 2.48)) ** 2, 1)
    place(wa, 0.0, 0.55, 0.75 - 0.95 * sm_arr(secs(2.6), 0, 2.2))
    for tk in (2.27, 2.30, 2.34, 2.41):
        place(tick(rng.uniform(2800, 4200), 0.0015), tk, 0.12)
    for tk in (3.0, 3.36, 3.71):
        place(tick(1200, 0.003), tk, 0.10)
    # the bite: crunch, then a slow creaking push
    crunch = spec_filter(noise(0.08), lambda t, f: np.exp(-0.5 * (np.log((f + 1) / 2000) / 0.6) ** 2))
    place(mix(crunch * np.exp(-secs(0.08) / 0.015), thump(150, 60, 0.07, 0.25) * 0.5), 3.9, 0.6)
    x = secs(4.0)
    drone = (np.sin(2 * np.pi * 55 * x) + 0.5 * np.sin(2 * np.pi * 82.5 * x + 1)) * sm_arr(x, 0, 1.2) \
        * (1 - sm_arr(x, 3.6, 4.0)) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.6 * x))
    place(drone, 2.6, 0.10)
    for tk in np.sort(rng.uniform(3.95, 5.4, 22)):
        place(grain(rng.uniform(200, 380), 0.03, -0.2), tk, 0.13)
    # riser + whoosh in + impact
    x = secs(1.1)
    place(np.sin(2 * np.pi * np.cumsum(45 + 40 * x / 1.1) / SR) * sm_arr(x, 0, 1.1) * 0.5, 5.4, 0.35)
    place(bp_sweep(noise(1.1), 250, 1800, 0.6) * sm_arr(x, 0, 1.1) ** 2, 5.4, 0.15)
    wsh = bp_sweep(noise(0.55), 400, 6000, 0.55) * sm_arr(secs(0.55), 0, 0.55) ** 2
    wsh[-int(0.01 * SR):] *= np.linspace(1, 0, int(0.01 * SR))
    place(wsh, 6.45, 0.55)
    x = secs(1.0)
    place(thump(60, 38, 0.35, 1.0) * 0.9 + lp(noise(1.0), 180) * np.exp(-x / 0.08) * 0.6, 7.0, 0.6)

    # inside: heartbeat, drilling, saliva, the pop and the suction
    for k in range(6):
        tb = 7.05 + k * 0.83
        if tb > 11.4:
            break
        place(thump(70, 45, 0.10, 0.4), tb, 0.6)
        place(thump(85, 55, 0.07, 0.3), tb + 0.27, 0.4)
    for tk in np.sort(rng.uniform(7.5, 9.8, 75)):
        place(tick(rng.uniform(1800, 3800), 0.0012), tk, rng.uniform(0.03, 0.08), rng.uniform(-0.3, 0.3))
    for tk in np.sort(rng.uniform(7.5, 9.8, 22)):
        place(grain(rng.uniform(140, 260), 0.025), tk, 0.06)
    for ts in SALIVA:
        for _ in range(3):
            place(bubble(rng.uniform(450, 650), rng.uniform(1100, 1500), 0.035), ts + rng.uniform(0, 0.08), 0.12,
                  rng.uniform(-0.4, 0.4))
    x = secs(0.3)
    place(thump(420, 90, 0.08, 0.3) * 0.8 + lp(noise(0.3), 1500) * np.exp(-x / 0.03) * 0.5, 9.8, 0.5)
    sd = 13.5 - 9.85
    x = secs(sd)
    cen = 240 * (620 / 240) ** np.clip(x / 1.2, 0, 1)
    slurp = spec_filter(noise(sd), lambda t, f: np.exp(
        -0.5 * (np.log((f + 1) / (240 * (620 / 240) ** np.clip(t / 1.2, 0, 1))) / 0.25) ** 2))
    gurg = np.abs(0.55 + 0.45 * np.sin(2 * np.pi * 5.5 * x + 2.5 * np.sin(2 * np.pi * 1.3 * x)))
    lvl = sm_arr(x, 0, 0.1) * (0.9 - 0.4 * sm_arr(x, 1.55, 1.7)) * (1 - sm_arr(x, sd - 0.4, sd))
    place(slurp * gurg * lvl, 9.85, 0.9)
    del cen
    for tk in np.arange(9.9, 11.3, 0.11):
        place(bubble(rng.uniform(300, 500), rng.uniform(700, 1000), 0.03), tk + rng.uniform(0, 0.05), 0.07)
    wsh2 = bp_sweep(noise(0.45), 500, 5000, 0.55) * sm_arr(secs(0.45), 0, 0.45) ** 2
    place(wsh2, 11.05, 0.45)
    place(thump(70, 45, 0.2, 0.6), 11.5, 0.35)

    # outside again: stretching, withdraw, take off
    for tk in np.sort(rng.uniform(11.7, 13.5, 16)):
        place(grain(rng.uniform(160, 300), 0.05, -0.25), tk, 0.12)
    place(mix(tick(1400, 0.004) * 0.25, thump(300, 120, 0.04, 0.12) * 0.2), 13.62, 1.0)
    x = secs(1.1)
    wb = whine(1.1, lambda x: 590 * (1 + 0.06 * sm_arr(x, 0, 0.3)) * (1 - 0.05 * sm_arr(x, 0.4, 1.1)),
               lambda x: sm_arr(x, 0, 0.06) * (1 - 0.85 * sm_arr(x, 0.35, 1.1)), 2)
    place(wb, 13.9, 0.6, -0.05 - 0.8 * sm_arr(x, 0, 1.1))

    fade = sm_arr(tt, 0, 0.2) * (1 - sm_arr(tt, 14.6, 15.0))
    Lc *= fade
    Rc *= fade
    peak = max(np.abs(Lc).max(), np.abs(Rc).max(), 1e-6)
    st = np.stack([Lc, Rc], 1) / peak * 0.9
    data = (np.tanh(st * 1.1) / np.tanh(1.1) * 0.95 * 32767).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(data.tobytes())


# ============================================================================
# Main
# ============================================================================
def build_plates(cache_dir):
    os.makedirs(cache_dir, exist_ok=True)
    pa, pf, pb = (os.path.join(cache_dir, n) for n in ("plate_a.png", "plate_a_fg.png", "plate_b.png"))
    if not os.path.exists(pa) or not os.path.exists(pf):
        print("building skin plate (shots A/C)…", flush=True)
        a, f = build_plate_A()
        a.save(pa)
        f.save(pf)
    if not os.path.exists(pb):
        print("building cross-section plate (shot B)…", flush=True)
        build_plate_B().save(pb)
    PLATE["A"] = (Image.open(pa).convert("RGB"), Image.open(pf).convert("RGBA"))
    PLATE["B"] = Image.open(pb).convert("RGB")
    for im in (PLATE["A"][0], PLATE["A"][1], PLATE["B"]):
        im.load()


def main():
    global GRAIN
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--out", default=os.path.join(here, "output", "mosquito_macro_vertical.mp4"))
    ap.add_argument("--stills", help="comma-separated seconds to export as PNG, e.g. 2,4.5,9,13")
    ap.add_argument("--no-grain", action="store_true")
    ap.add_argument("--rebuild", action="store_true", help="rebuild the cached background plates")
    ap.add_argument("--workers", type=int, default=os.cpu_count() or 2)
    args = ap.parse_args()
    GRAIN = not args.no_grain
    outdir = os.path.dirname(args.out)
    os.makedirs(outdir, exist_ok=True)
    cache = os.path.join(outdir, ".cache")
    if args.rebuild:
        for f in ("plate_a.png", "plate_a_fg.png", "plate_b.png"):
            p = os.path.join(cache, f)
            if os.path.exists(p):
                os.remove(p)
    build_plates(cache)

    if args.stills:
        sd = os.path.join(outdir, "stills")
        os.makedirs(sd, exist_ok=True)
        for s in args.stills.split(","):
            sec = float(s)
            fr = render_frame(int(round(sec * FPS)))
            p = os.path.join(sd, f"mosquito_{sec:05.2f}s.png")
            Image.fromarray(fr).save(p)
            print("wrote", p)
        return

    wav = os.path.splitext(args.out)[0] + ".wav"
    print("synthesising audio…", flush=True)
    make_audio(wav)
    nframes = int(DUR * FPS)
    cmd = ["ffmpeg", "-y", "-loglevel", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", wav,
           "-c:v", "libx264", "-preset", "slow", "-crf", "21", "-maxrate", "16M", "-bufsize", "32M",
           "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", args.out]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(args.workers) as pool:
        for k, buf in enumerate(pool.imap(render_bytes, range(nframes), chunksize=2)):
            proc.stdin.write(buf)
            if k % 30 == 0:
                print(f"frame {k}/{nframes}  ({k / FPS:4.1f}s)", flush=True)
    proc.stdin.close()
    proc.wait()
    print("done:", args.out)


if __name__ == "__main__":
    main()
