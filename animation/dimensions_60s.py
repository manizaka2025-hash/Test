#!/usr/bin/env python3
"""
DIMENSIONS IN 60 SECONDS: vertical (9:16) explainer animation.

Renders the script in ../dimensions-60s-vertical.md as a 1080x1920, 30 fps MP4
with burned-in captions and a synthesized sound bed (rising "pings" per dimension,
sub hum, pad, whooshes, reversed pings on the rewind, final resolving chord).

Requirements: Python 3.9+, numpy, Pillow, ffmpeg on PATH.

Usage:
    python3 dimensions_60s.py                    # full render -> output/dimensions_60s_vertical.mp4
    python3 dimensions_60s.py --preview          # fast half-quality render
    python3 dimensions_60s.py --stills 9,23,30   # PNG stills at those seconds
    python3 dimensions_60s.py --no-captions      # clean version for your own subtitles
"""
import argparse
import math
import os
import subprocess
import wave
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

# ----------------------------------------------------------------------------
# Global settings
# ----------------------------------------------------------------------------
W, H, FPS, DUR = 1080, 1920, 30, 60.0
SS = 2            # supersampling factor (anti-aliasing); --preview sets 1
GS = 0.25         # glow layer resolution relative to final frame
CAPTIONS = True

BG = (11, 16, 32)
WHITE = (240, 244, 255)
GREY = (150, 160, 185)
CYAN = (0, 229, 255)
MAGENTA = (255, 46, 166)
AMBER = (255, 183, 3)
VIOLET = (168, 85, 247)
GREEN = (52, 211, 153)
AXIS_COL = [MAGENTA, CYAN, AMBER, VIOLET]   # x = width, y = length, z = height, w = 4th

FONT_DIR = "/usr/share/fonts/truetype/dejavu/"
FONT_FILES = {"bold": "DejaVuSans-Bold.ttf", "reg": "DejaVuSans.ttf",
              "mono": "DejaVuSansMono-Bold.ttf"}
_fonts = {}


def font(size, kind="bold"):
    key = (int(size), kind)
    if key not in _fonts:
        _fonts[key] = ImageFont.truetype(FONT_DIR + FONT_FILES[kind], max(1, int(size)))
    return _fonts[key]


# ----------------------------------------------------------------------------
# Easing helpers
# ----------------------------------------------------------------------------
def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def smooth(x):
    x = clamp(x)
    return x * x * x * (x * (6 * x - 15) + 10)


def prog(t, a, b):
    return smooth((t - a) / (b - a))


def ramp(t, a, b):
    return clamp((t - a) / (b - a))


def window(t, a, b, f=0.3):
    return min(ramp(t, a, a + f), 1 - ramp(t, b - f, b))


def mix(c1, c2, a):
    a = clamp(a)
    return tuple(int(round(c1[i] + (c2[i] - c1[i]) * a)) for i in range(3))


# ----------------------------------------------------------------------------
# Canvas: supersampled main layer + low-res glow layer
# ----------------------------------------------------------------------------
_VIG = None


def vignette():
    global _VIG
    if _VIG is None:
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        r2 = ((x - W / 2) / (W / 2)) ** 2 * 0.6 + ((y - H / 2) / (H / 2)) ** 2 * 0.5
        _VIG = (1 - 0.35 * np.clip(r2, 0, 1.4))[..., None]
    return _VIG


class Canvas:
    def __init__(self):
        self.img = Image.new("RGB", (W * SS, H * SS), BG)
        self.d = ImageDraw.Draw(self.img)
        self.gimg = Image.new("RGB", (int(W * GS), int(H * GS)), (0, 0, 0))
        self.g = ImageDraw.Draw(self.gimg)

    def line(self, pts, color, width, glow=0.0, alpha=1.0, cap=True):
        col = mix(BG, color, alpha)
        w = max(1, int(round(width * SS)))
        self.d.line([(x * SS, y * SS) for x, y in pts], fill=col, width=w, joint="curve")
        if cap and width >= 3:
            r = width * SS / 2
            for x, y in (pts[0], pts[-1]):
                self.d.ellipse((x * SS - r, y * SS - r, x * SS + r, y * SS + r), fill=col)
        if glow > 0:
            gc = tuple(int(c * glow * alpha) for c in color)
            self.g.line([(x * GS, y * GS) for x, y in pts], fill=gc,
                        width=max(1, int(width * 3 * GS)))

    def dot(self, c, r, color, glow=0.0, alpha=1.0):
        if r <= 0:
            return
        x, y = c
        col = mix(BG, color, alpha)
        self.d.ellipse((SS * (x - r), SS * (y - r), SS * (x + r), SS * (y + r)), fill=col)
        if glow > 0:
            gr = r * 3 * GS
            gc = tuple(int(v * glow * alpha) for v in color)
            self.g.ellipse((x * GS - gr, y * GS - gr, x * GS + gr, y * GS + gr), fill=gc)

    def poly(self, pts, fill):
        self.d.polygon([(x * SS, y * SS) for x, y in pts], fill=fill)

    def rect(self, box, fill):
        x0, y0, x1, y1 = box
        self.d.rectangle((x0 * SS, y0 * SS, x1 * SS, y1 * SS), fill=fill)

    def rrect(self, box, radius, fill=None, outline=None, width=0):
        x0, y0, x1, y1 = box
        self.d.rounded_rectangle((x0 * SS, y0 * SS, x1 * SS, y1 * SS), radius=radius * SS,
                                 fill=fill, outline=outline, width=int(width * SS))

    def text(self, xy, s, size, color, kind="bold", anchor="mm", alpha=1.0, glow=0.0):
        if alpha <= 0.01:
            return
        x, y = xy
        self.d.text((x * SS, y * SS), s, font=font(size * SS, kind),
                    fill=mix(BG, color, alpha), anchor=anchor)
        if glow > 0:
            gc = tuple(int(v * glow * alpha) for v in color)
            self.g.text((x * GS, y * GS), s, font=font(size * GS, kind), fill=gc, anchor=anchor)

    @staticmethod
    def textlen(s, size, kind="bold"):
        return font(size * SS, kind).getlength(s) / SS

    def finish(self, fade=1.0):
        small = self.img.resize((W, H), Image.LANCZOS) if SS != 1 else self.img
        a = np.asarray(small, dtype=np.float32)
        g = self.gimg.filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BILINEAR)
        a = a + np.asarray(g, dtype=np.float32) * 1.15
        a = a * vignette() * fade
        return np.clip(a, 0, 255).astype(np.uint8)


# ----------------------------------------------------------------------------
# Simple 3D camera (world units = centimetres)
# ----------------------------------------------------------------------------
class Cam:
    def __init__(self, target=(0, 0, 0), yaw=0.0, pitch=0.0, scale=52.0,
                 cx=540.0, cy=900.0, D=60.0):
        self.t, self.scale, self.cx, self.cy, self.D = target, scale, cx, cy, D
        self.cyw, self.syw = math.cos(yaw), math.sin(yaw)
        self.cp, self.sp = math.cos(pitch), math.sin(pitch)

    def rot(self, v):
        x, y, z = v
        x, z = x * self.cyw + z * self.syw, -x * self.syw + z * self.cyw
        y, z = y * self.cp - z * self.sp, y * self.sp + z * self.cp
        return x, y, z

    def tr(self, p):
        return self.rot((p[0] - self.t[0], p[1] - self.t[1], p[2] - self.t[2]))

    def pr(self, p):
        x, y, z = self.tr(p)
        f = self.D / (self.D - z)
        return self.cx + x * self.scale * f, self.cy - y * self.scale * f


# ----------------------------------------------------------------------------
# Scenes 0:00-0:33 (and the rewind): point -> line -> square -> cube -> tesseract
# All driven by a "geometry time" tau so the rewind can play it backwards.
# ----------------------------------------------------------------------------
def geo_state(tau):
    return dict(
        L=10 * prog(tau, 6.3, 10.3),       # 1D: length grows 0 -> 10 cm
        Wd=10 * prog(tau, 12.3, 16.0),     # 2D: width
        Dd=10 * prog(tau, 18.5, 22.3),     # 3D: height (extrudes toward viewer)
        yaw=0.62 * prog(tau, 18.1, 21.0) + 0.05 * max(0.0, tau - 21),
        pitch=0.40 * prog(tau, 18.1, 21.0),
        m=prog(tau, 25.5, 28.2),           # 4D: w-extent of the tesseract
        a=0.85 * max(0.0, tau - 27.6) * prog(tau, 27.6, 28.8),  # 4D rotation angle
    )


def point_radius(t):
    if t < 3:
        if t < 0.35 or 0.47 < t < 0.56:   # blink on
            return 0
        return 3 + 6 * prog(t, 0.4, 2.6)
    r = 9 + 1.2 * math.sin(t * 7)
    if t > 59:
        r *= (1 + 0.7 * prog(t, 59.0, 59.15)) * (1 - prog(t, 59.15, 59.45))
    return r


def tick_ruler(cv, cam, base_fn, tick_fn, label_fn, count, color, alpha):
    """Draw cm ticks 0..count. base_fn(k) -> world pt on ruler; tick_fn(k, major) -> tick end."""
    if alpha <= 0.01:
        return
    col = mix(BG, color, 0.75)
    for k in range(0, int(math.floor(count + 1e-6)) + 1):
        major = k % 5 == 0
        cv.line([cam.pr(base_fn(k)), cam.pr(tick_fn(k, major))], col, 3 if major else 2,
                alpha=alpha, cap=False)
        if major:
            cv.text(cam.pr(label_fn(k)), str(k), 26, color, "mono", alpha=alpha * 0.9)


def draw_geometry(cv, tau, t, overlays=True):
    st = geo_state(tau)
    L, Wd, Dd, m, a = st["L"], st["Wd"], st["Dd"], st["m"], st["a"]
    target = (Wd / 2, L / 2, Dd / 2)
    cam = Cam(target, st["yaw"], st["pitch"], 52 * (1 - 0.27 * m))

    # --- 0D: the point ---------------------------------------------------
    if L < 0.02:
        r = point_radius(t)
        cv.dot(cam.pr((0, 0, 0)), r, WHITE, glow=1.0)
        return

    if m <= 0.001:
        draw_box(cv, cam, L, Wd, Dd, tau)
    else:
        draw_tesseract(cv, cam, m, a)

    if not overlays:
        return

    # --- 1D overlay: vertical ruler + counter -----------------------------
    o1 = window(tau, 6.3, 12.7)
    if o1 > 0:
        tick_ruler(cv, cam,
                   lambda k: (-0.7, k, 0),
                   lambda k, mj: (-1.5 if mj else -1.1, k, 0),
                   lambda k: (-2.4, k, 0),
                   L, CYAN, o1)
        tip = cam.pr((0.9, L, 0))
        cv.text(tip, f"{L:4.1f} cm", 40, CYAN, "mono", anchor="lm", alpha=o1, glow=0.4)

    # --- 2D overlay: horizontal ruler + counters --------------------------
    o2 = window(tau, 12.3, 18.6)
    if o2 > 0:
        tick_ruler(cv, cam,
                   lambda k: (k, -0.7, 0),
                   lambda k, mj: (k, -1.5 if mj else -1.1, 0),
                   lambda k: (k, -2.3, 0),
                   Wd, MAGENTA, o2)
        cv.text((540, 1345), f"10 × {Wd:4.1f} cm", 44, MAGENTA, "mono", alpha=o2, glow=0.4)
        cv.text((540, 1398), f"area {10 * Wd:5.0f} cm²", 32, GREY, "mono", alpha=o2)

    # --- 3D overlay: depth ruler + counters -------------------------------
    o3 = window(tau, 18.5, 25.2)
    if o3 > 0:
        tick_ruler(cv, cam,
                   lambda k: (-0.7, 0, k),
                   lambda k, mj: (-1.5 if mj else -1.1, 0, k),
                   lambda k: (-2.4, 0, k),
                   Dd, AMBER, o3)
        cv.text((540, 1345), f"10 × 10 × {Dd:4.1f} cm", 44, AMBER, "mono", alpha=o3, glow=0.4)
        vol = f"volume {100 * Dd:5,.0f} cm³"
        if tau > 22.5:
            vol += "  = 1 litre"
        cv.text((540, 1398), vol, 32, GREY, "mono", alpha=o3)

    # --- 4D overlay: corner count -----------------------------------------
    o4 = window(tau, 29.3, 33.2)
    if o4 > 0:
        toks = [("corners  ", GREY), ("1", WHITE), (" → ", GREY), ("2", CYAN), (" → ", GREY),
                ("4", MAGENTA), (" → ", GREY), ("8", AMBER), (" → ", GREY), ("16", VIOLET)]
        size = 40
        total = sum(cv.textlen(s, size, "mono") for s, _ in toks)
        x = 540 - total / 2
        for i, (s, c) in enumerate(toks):
            appear = ramp(tau, 29.3 + i * 0.12, 29.6 + i * 0.12)
            cv.text((x, 1390), s, size, c, "mono", anchor="lm", alpha=o4 * appear,
                    glow=0.5 if c == VIOLET else 0)
            x += cv.textlen(s, size, "mono")


def draw_box(cv, cam, L, Wd, Dd, tau):
    dims = (Wd, L, Dd)
    V = {}
    for i in (0, 1):
        for j in (0, 1):
            for k in (0, 1):
                V[(i, j, k)] = (i * Wd, j * L, k * Dd)
    P = {key: cam.pr(p) for key, p in V.items()}

    # Faces: (axis, side). Visible if facing the camera.
    face_tint_alpha = 0.17 * (1 - prog(tau, 24.0, 25.4))
    tint = {0: AMBER, 1: CYAN, 2: MAGENTA}
    visible_faces = []
    for axis in range(3):
        other = [ax for ax in range(3) if ax != axis]
        if dims[other[0]] < 0.02 or dims[other[1]] < 0.02:
            continue
        for side in (0, 1):
            n = [0, 0, 0]
            n[axis] = 1 if side else -1
            corners = []
            for u, v in ((0, 0), (1, 0), (1, 1), (0, 1)):
                idx = [0, 0, 0]
                idx[axis], idx[other[0]], idx[other[1]] = side, u, v
                corners.append(tuple(idx))
            c = [sum(V[q][d] for q in corners) / 4 for d in range(3)]
            cc = cam.tr(c)
            nc = cam.rot(n)
            to_cam = (-cc[0], -cc[1], cam.D - cc[2])
            if nc[0] * to_cam[0] + nc[1] * to_cam[1] + nc[2] * to_cam[2] > 1e-6:
                visible_faces.append(corners)
                if face_tint_alpha > 0:
                    cv.poly([P[q] for q in corners], mix(BG, tint[axis], face_tint_alpha))

    vis_vertices = set(q for f in visible_faces for q in f)
    solid = Wd > 0.05 and Dd > 0.05
    edges = []
    for key in V:
        for axis in range(3):
            if key[axis] == 0:
                other = list(key)
                other[axis] = 1
                other = tuple(other)
                if dims[axis] < 0.01:
                    continue
                hidden = solid and not any(key in f and other in f for f in visible_faces)
                edges.append((hidden, key, other, axis))
    for hidden, k1, k2, axis in sorted(edges, key=lambda e: not e[0]):
        if hidden:
            cv.line([P[k1], P[k2]], AXIS_COL[axis], 3, alpha=0.35)
        else:
            cv.line([P[k1], P[k2]], AXIS_COL[axis], 7, glow=0.9)

    seen = set()
    for key, p in P.items():
        rp = (round(p[0]), round(p[1]))
        if rp in seen:
            continue
        seen.add(rp)
        if solid and key not in vis_vertices:
            continue
        cv.dot(p, 6, WHITE, glow=0.6)
    # bright tip of the growing line
    if Wd < 0.02 and L < 9.99:
        cv.dot(P[(0, 1, 0)], 10, CYAN, glow=1.2)


def draw_tesseract(cv, cam, m, a):
    ca, sa = math.cos(a), math.sin(a)
    cb, sb = math.cos(a * 0.6), math.sin(a * 0.6)
    P = {}
    for idx in range(16):
        b = [(idx >> k) & 1 for k in range(4)]
        x, y, z = (b[0] * 10 - 5, b[1] * 10 - 5, b[2] * 10 - 5)
        w = (b[3] * 2 - 1) * 5 * m
        x, w = x * ca - w * sa, x * sa + w * ca      # rotate in the x-w plane
        z, w = z * cb - w * sb, z * sb + w * cb      # and slower in z-w
        f = 20.0 / (20.0 - w)                        # 4D -> 3D perspective "shadow"
        P[idx] = cam.pr((x * f + 5, y * f + 5, z * f + 5))
    order = [3, 0, 1, 2]  # draw the violet w-edges underneath
    for k in order:
        for idx in range(16):
            if not (idx >> k) & 1:
                j = idx | (1 << k)
                if k == 3:
                    cv.line([P[idx], P[j]], VIOLET, 6, glow=1.3 * m, alpha=0.4 + 0.6 * m)
                else:
                    cv.line([P[idx], P[j]], AXIS_COL[k], 6, glow=0.8)
    for p in P.values():
        cv.dot(p, 5, WHITE, glow=0.6)


# ----------------------------------------------------------------------------
# Scene 0:33-0:41: curled-up dimensions
# ----------------------------------------------------------------------------
STEEL = (150, 170, 210)


def draw_curled(cv, t):
    u = t - 33
    if u < 4.5:
        cy = 960
        Z = math.exp(math.log(16) * prog(u, 0.3, 3.2))
        r = 4 * Z
        n = max(2, int(2 * r / 3))
        for k in range(n):
            y0 = cy - r + 2 * r * k / n
            y1 = cy - r + 2 * r * (k + 1) / n + 0.6
            s = ((k + 0.5) / n) * 2 - 1
            shade = 0.25 + 0.75 * math.sqrt(max(0, 1 - s * s)) * (0.8 + 0.2 * (-s))
            cv.rect((-10, y0, W + 10, y1), mix(BG, STEEL, shade * 0.75))
        if r > 14:
            ring_col = mix(BG, STEEL, 0.18)
            for k in range(10):
                xk = (k * 150 - u * 40) % (W + 150) - 75
                cv.d.arc((SS * (xk - 0.22 * r), SS * (cy - r), SS * (xk + 0.22 * r), SS * (cy + r)),
                         start=-90, end=90, fill=ring_col, width=2 * SS)
        # the ant walks AROUND the cable: the hidden, curled direction
        aa = prog(u, 2.4, 3.0)
        if aa > 0:
            def ant(uu):
                th = (uu - 2.4) * 3.2
                x = 540 + 160 * math.sin((uu - 2.4) * 0.6)
                return x, cy - r * math.cos(th), math.sin(th)
            for i in range(28, 0, -1):
                uu = u - i * 0.035
                if uu < 2.4:
                    continue
                x, y, dz = ant(uu)
                fr = (1 - i / 28) * (1.0 if dz > 0 else 0.25)
                cv.dot((x, y), 0.07 * r, VIOLET, glow=0.4, alpha=aa * fr * 0.8)
            x, y, dz = ant(u)
            front = dz > 0
            cv.dot((x, y), 0.13 * r, WHITE if front else STEEL, glow=1.0 if front else 0,
                   alpha=aa * (1 if front else 0.35))
            cv.text((540, cy + r + 70), "← length →", 34, GREY, "reg", alpha=aa * 0.9)
            cv.text((540 + 0.0, cy - r - 60), "↻ around: a hidden dimension", 34, VIOLET,
                    "reg", alpha=aa, glow=0.4)
    else:
        # every point of space blooms into a tiny curled-up shape
        cols = [180, 360, 540, 720, 900]
        rows = [620 + 120 * i for i in range(7)]
        i = 0
        for y0 in rows:
            for x0 in cols:
                d = math.hypot(x0 - 540, y0 - 980) / 1400
                b = prog(u, 4.7 + d, 5.9 + d)
                cv.dot((x0, y0), 3, WHITE, alpha=0.8)
                if b > 0.01:
                    R = 26 * b / 3
                    ry = u * 1.3 + i * 0.4
                    cr, sr = math.cos(ry), math.sin(ry)
                    pts = []
                    for s_i in range(61):
                        s = s_i / 60 * 2 * math.pi
                        x = math.sin(s) + 2 * math.sin(2 * s)
                        y = math.cos(s) - 2 * math.cos(2 * s)
                        z = -math.sin(3 * s) * 1.5
                        x, z = x * cr + z * sr, -x * sr + z * cr
                        y, z = y * 0.88 - z * 0.47, y * 0.47 + z * 0.88
                        pts.append((x0 + x * R, y0 - y * R, z))
                    for s_i in range(60):
                        p1, p2 = pts[s_i], pts[s_i + 1]
                        br = 0.35 + 0.65 * clamp((p1[2] + 3.5) / 7)
                        cv.line([(p1[0], p1[1]), (p2[0], p2[1])], VIOLET, 3, glow=0.35 * b,
                                alpha=br, cap=False)
                i += 1


# ----------------------------------------------------------------------------
# Scene 0:41-0:49: zooming the ruler down to 50 micrometres
# ----------------------------------------------------------------------------
def fmt_um(v):
    if v == 0:
        return "0"
    if v >= 10000:
        return f"{v / 10000:g} cm"
    if v >= 1000:
        return f"{v / 1000:g} mm"
    return f"{v:g} µm"


def draw_zoom(cv, t):
    u = t - 41
    s = math.exp(math.log(0.005) + (math.log(10) - math.log(0.005)) * prog(u, 0.6, 5.0))  # px/µm
    x0, ry = 110, 1000

    # human hair (70 µm), sits behind the ruler
    hw = 70 * s
    if hw >= 0.6:
        hair_dark, hair_light = (58, 40, 32), (120, 88, 66)
        n = max(1, min(24, int(hw / 6)))
        for k in range(n):
            xa = x0 + hw * k / n
            xb = x0 + hw * (k + 1) / n + 0.6
            sh = math.sin(math.pi * (k + 0.5) / n)
            cv.rect((xa, 560, xb, 1420), mix(hair_dark, hair_light, sh * 0.8))
        ha = ramp(hw, 150, 300)
        cv.text((x0 + hw / 2, 610), "human hair ≈ 70 µm", 34, (230, 205, 185), "bold",
                alpha=ha)

    # ruler
    cands = []
    for k in range(-1, 7):
        for mlt in (1, 2, 5):
            cands.append(mlt * 10 ** k)
    major = min(c for c in cands if c * s >= 130)
    lead = int(str(int(major) if major >= 1 else major)[0])
    nminor = 4 if lead == 2 else 5
    minor = major / nminor
    cv.line([(x0, ry), (W + 20, ry)], WHITE, 3, cap=False)
    k = 0
    while True:
        v = k * minor
        x = x0 + v * s
        if x > W + 20:
            break
        is_major = k % nminor == 0
        cv.line([(x, ry), (x, ry - (36 if is_major else 16))], WHITE, 3 if is_major else 2,
                cap=False, alpha=1 if is_major else 0.7)
        if is_major:
            cv.text((x, ry + 34), fmt_um(round(v, 6)), 28, WHITE, "mono", alpha=0.95)
        k += 1

    # fixed 500 px span with a live read-out: 10 cm -> 50 µm
    sy = 1135
    cv.line([(x0, sy), (x0 + 500, sy)], CYAN, 3, glow=0.4)
    for xe in (x0, x0 + 500):
        cv.line([(xe, sy - 16), (xe, sy + 16)], CYAN, 3, cap=False)
    span = 500 / s
    nice = float(f"{span:.2g}") if span < 100 else round(span, -int(math.log10(span)) + 1)
    cv.text((x0 + 250, sy + 62), fmt_um(nice), 64, CYAN, "mono", glow=0.6)

    # "gravity tested" bracket over 0-50 µm
    ba = prog(u, 4.6, 5.3)
    if ba > 0:
        by = 860
        cv.line([(x0, by + 20), (x0, by), (x0 + 50 * s, by), (x0 + 50 * s, by + 20)], GREEN, 5,
                glow=0.8, alpha=ba)
        cv.text((x0 + 25 * s, by - 40), "gravity tested ✓  normal", 36, GREEN, "bold",
                alpha=ba, glow=0.5)


# ----------------------------------------------------------------------------
# Scene 0:49-0:56: the Dark Dimension
# ----------------------------------------------------------------------------
_RNG = np.random.RandomState(7)
DM_PARTS = _RNG.uniform([-10, 0.5, -10, 0], [10, 6, 10, 6.28], size=(40, 4))
MEMBRANE = (110, 90, 230)


def draw_dark(cv, t):
    u = t - 49
    cam = Cam((0, 1.6, 0), 0.3 + 0.12 * u, 0.42, 40, 540, 1000, 40)
    ga = ramp(u, 0.0, 0.6)

    # membrane grid = our 3D universe (drawn as a sheet)
    E = 14
    for c in range(-E, E + 1, 2):
        for direction in (0, 1):
            for sgi in range(-E, E, 1):
                p1 = (c, 0, sgi) if direction == 0 else (sgi, 0, c)
                p2 = (c, 0, sgi + 1) if direction == 0 else (sgi + 1, 0, c)
                dist = math.hypot(p1[0], p1[2]) / E
                al = ga * 0.55 * clamp(1.15 - dist)
                if al > 0.02:
                    cv.line([cam.pr(p1), cam.pr(p2)], MEMBRANE, 2, alpha=al, cap=False)

    # gravity ripples
    for k in range(4):
        rr = (u * 2.5 + k * 3.5) % 14
        al = ga * 0.6 * (1 - rr / 14)
        pts = [cam.pr((rr * math.cos(q / 48 * 2 * math.pi), 0, rr * math.sin(q / 48 * 2 * math.pi)))
               for q in range(49)]
        cv.line(pts, MEMBRANE, 3, glow=0.3, alpha=al, cap=False)

    cv.text(cam.pr((4, 0, 11)), "our 3D universe", 30, GREY, "reg", alpha=ga * 0.8)

    # the curled extra dimension, attached to every point (we show one)
    g = prog(u, 0.8, 2.2)
    if g > 0:
        R = 2.6 * g
        phi = u * 0.9
        dx, dz = math.cos(phi), math.sin(phi)
        loop = []
        for q in range(81):
            s = q / 80 * 2 * math.pi
            p = (R * math.sin(s) * dx, R - R * math.cos(s), R * math.sin(s) * dz)
            loop.append(p)
        for q in range(80):
            zc = cam.tr(loop[q])[2]
            br = 0.45 + 0.55 * clamp((zc + R) / (2 * R + 1e-6))
            cv.line([cam.pr(loop[q]), cam.pr(loop[q + 1])], VIOLET, 7, glow=1.3, alpha=br,
                    cap=False)
        for k in range(7):
            s = u * 1.6 + k * 2 * math.pi / 7
            p = (R * math.sin(s) * dx, R - R * math.cos(s), R * math.sin(s) * dz)
            cv.dot(cam.pr(p), 6, WHITE, glow=1.0, alpha=g)
        # leader label
        la = prog(u, 2.0, 2.6)
        if la > 0:
            top = cam.pr((0, 2 * R, 0))
            end = (top[0] + 170, top[1] - 90)
            cv.line([top, end, (end[0] + 60, end[1])], WHITE, 2, alpha=la * 0.8, cap=False)
            cv.text((end[0] + 70, end[1]), "~1 µm", 42, VIOLET, "mono", anchor="lm", alpha=la,
                    glow=0.6)

    # dark matter "particles" hinted in the extra dimension
    dma = prog(u, 3.3, 4.3)
    if dma > 0:
        for px, py, pz, ph in DM_PARTS:
            yy = py + 0.4 * math.sin(u * 1.1 + ph)
            cv.dot(cam.pr((px, yy, pz)), 3.5, VIOLET, glow=0.9,
                   alpha=dma * (0.35 + 0.3 * math.sin(u * 2 + ph)))

    # honesty tag
    ta = window(t, 50.0, 56.0)
    if ta > 0:
        txt = "theory · not yet confirmed"
        tw = cv.textlen(txt, 30, "reg")
        cv.rrect((540 - tw / 2 - 24, 1400, 540 + tw / 2 + 24, 1452), 26, outline=mix(BG, GREY, ta),
                 width=2)
        cv.text((540, 1426), txt, 30, GREY, "reg", alpha=ta)


# ----------------------------------------------------------------------------
# Titles and captions
# ----------------------------------------------------------------------------
LABELS = [  # start, end, text, colour, size, y, font
    (0.3, 2.95, "HOW MANY", WHITE, 86, 320, "bold"),
    (0.45, 2.95, "DIMENSIONS?", WHITE, 86, 420, "bold"),
    (3.0, 6.15, "0D", WHITE, 140, 350, "bold"),
    (3.3, 6.15, "a point", GREY, 46, 465, "reg"),
    (6.15, 12.25, "1D = LENGTH", CYAN, 92, 350, "bold"),
    (12.25, 18.25, "2D = + WIDTH", MAGENTA, 92, 350, "bold"),
    (18.25, 25.0, "3D = + HEIGHT", AMBER, 90, 350, "bold"),
    (25.0, 33.0, "4D ?", VIOLET, 130, 350, "bold"),
    (27.0, 33.0, "the shadow of a 4D cube", GREY, 44, 470, "reg"),
    (33.0, 41.0, "HIDDEN DIMENSIONS", VIOLET, 74, 350, "bold"),
    (33.6, 37.5, "curled up, too small to see", GREY, 44, 450, "reg"),
    (37.6, 41.0, "String theory: 10D", WHITE, 54, 455, "bold"),
    (41.0, 49.0, "TESTING GRAVITY", WHITE, 80, 330, "bold"),
    (45.6, 49.0, "no extra dimensions… yet", GREEN, 44, 430, "reg"),
    (49.0, 56.0, "THE DARK", VIOLET, 88, 300, "bold"),
    (49.15, 56.0, "DIMENSION", VIOLET, 88, 400, "bold"),
    (49.6, 56.0, "one extra dimension · ~1 µm", GREY, 42, 495, "reg"),
    (58.4, 60.0, "THREE DIMENSIONS…", WHITE, 74, 330, "bold"),
    (58.8, 60.0, "…or many more?", VIOLET, 64, 430, "bold"),
]

CAPTION_LINES = [
    (0.2, 3.0, "You live in three dimensions. But there might be more."),
    (3.0, 6.0, "This is a point. Zero dimensions."),
    (6.0, 8.8, "Stretch it ten centimetres, and you get a line."),
    (8.8, 12.0, "This is the first dimension: length."),
    (12.0, 14.8, "Add ten centimetres of width…"),
    (14.8, 18.0, "…and this is the second dimension: a flat square."),
    (18.0, 21.0, "Pull it out with ten centimetres of height."),
    (21.0, 25.0, "Third dimension: a cube, the world you live in."),
    (25.0, 29.0, "Push the cube in a fourth direction, and you get a tesseract."),
    (29.0, 33.0, "We can only see its 3D shadow."),
    (33.0, 37.5, "Extra dimensions could be curled up too small to notice."),
    (37.5, 41.0, "String theory needs ten."),
    (41.0, 45.5, "We've tested gravity down to fifty micrometres, thinner than a hair."),
    (45.5, 49.0, "No extra dimensions yet."),
    (49.0, 52.3, "The newest idea: one \"dark dimension\", a micrometre wide…"),
    (52.3, 54.5, "…that might hide dark matter and dark energy."),
    (54.5, 56.0, "Next-generation experiments could test it."),
    (57.0, 60.0, "Three dimensions… or many more?"),
]


def wrap(text, size, maxw, kind="bold"):
    words, lines, cur = text.split(), [], ""
    for wd in words:
        trial = (cur + " " + wd).strip()
        if Canvas.textlen(trial, size, kind) <= maxw:
            cur = trial
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def draw_labels(cv, t):
    for a, b, txt, col, size, y, kind in LABELS:
        if a <= t <= b:
            al = window(t, a, b, 0.25)
            dy = 22 * (1 - smooth(ramp(t, a, a + 0.3)))
            cv.text((540, y + dy), txt, size, col, kind, alpha=al,
                    glow=0.5 if col not in (WHITE, GREY) else 0.15)
    # rewind label
    if 56.0 <= t < 58.4:
        st = geo_state(rewind_tau(t))
        idx = (4 if st["m"] > 0.02 else 3 if st["Dd"] > 0.02 else 2 if st["Wd"] > 0.02
               else 1 if st["L"] > 0.02 else 0)
        col = [WHITE, CYAN, MAGENTA, AMBER, VIOLET][idx]
        cv.text((540, 350), f"{idx}D", 140, col, "bold", glow=0.6)
        cv.text((860, 230), "◀◀", 48, GREY, "bold", alpha=0.6 + 0.4 * math.sin(t * 20))
    # call to action
    ca = ramp(t, 58.9, 59.3)
    if ca > 0:
        txt = "FOLLOW FOR PART 2"
        tw = cv.textlen(txt, 46)
        cv.rrect((540 - tw / 2 - 40, 1290, 540 + tw / 2 + 40, 1380), 45,
                 fill=mix(BG, VIOLET, 0.25 * ca), outline=mix(BG, VIOLET, ca), width=3)
        cv.text((540, 1335), txt, 46, WHITE, alpha=ca, glow=0.3)


def draw_captions(cv, t):
    if not CAPTIONS:
        return
    for a, b, txt in CAPTION_LINES:
        if a <= t < b:
            al = window(t, a, b, 0.12)
            size, lh, pad = 44, 58, 22
            lines = wrap(txt, size, 880)
            box_h = len(lines) * lh + 2 * pad
            bottom = 1625
            top = bottom - box_h
            maxw = max(Canvas.textlen(s, size) for s in lines)
            cv.rrect((540 - maxw / 2 - 30, top, 540 + maxw / 2 + 30, bottom), 22,
                     fill=mix(BG, (3, 5, 12), al))
            for i, s in enumerate(lines):
                cv.text((540, top + pad + lh * (i + 0.5)), s, size, WHITE, alpha=al)


def draw_grid(cv, t):
    a = window(t, 6.0, 25.5, 0.6) * 0.06
    if a <= 0.005:
        return
    col = mix(BG, (90, 110, 170), a * 6)
    for x in range(0, W + 1, 60):
        cv.rect((x, 0, x + 0.5, H), col)
    for y in range(0, H + 1, 60):
        cv.rect((0, y, W, y + 0.5), col)


# ----------------------------------------------------------------------------
# Timeline
# ----------------------------------------------------------------------------
REWIND_KEYS = [(56.0, 28.6), (56.6, 22.4), (57.2, 16.1), (57.8, 10.4), (58.4, 5.0)]


def rewind_tau(t):
    if t >= REWIND_KEYS[-1][0]:
        return REWIND_KEYS[-1][1]
    for (t0, a0), (t1, a1) in zip(REWIND_KEYS, REWIND_KEYS[1:]):
        if t0 <= t < t1:
            return a0 + (a1 - a0) * (t - t0) / (t1 - t0)
    return REWIND_KEYS[0][1]


CUTS = [33.0, 37.5, 41.0, 49.0, 56.0]


def fade_factor(t):
    f = min(1.0, ramp(t, 0.0, 0.25), 1 - ramp(t, 59.6, 60.0))
    for c in CUTS:
        f = min(f, 0.15 + 0.85 * ramp(abs(t - c), 0.0, 0.22))
    return f


def render_frame(i):
    t = i / FPS
    cv = Canvas()
    draw_grid(cv, t)
    if t < 33:
        draw_geometry(cv, t, t, True)
    elif t < 41:
        draw_curled(cv, t)
    elif t < 49:
        draw_zoom(cv, t)
    elif t < 56:
        draw_dark(cv, t)
    else:
        draw_geometry(cv, rewind_tau(t), t, False)
    draw_labels(cv, t)
    draw_captions(cv, t)
    return cv.finish(fade_factor(t))


def render_bytes(i):
    return render_frame(i).tobytes()


# ----------------------------------------------------------------------------
# Sound design (synthesised, 48 kHz stereo)
# ----------------------------------------------------------------------------
SR = 48000
NOTE = {"C5": 523.25, "E5": 659.25, "G5": 783.99, "Bb5": 932.33, "C6": 1046.5}


def ping(freq, dur=1.6, decay=0.55):
    n = int(SR * dur)
    tt = np.arange(n) / SR
    env = np.minimum(1, tt / 0.004) * np.exp(-tt / decay)
    sig = (np.sin(2 * np.pi * freq * tt) + 0.35 * np.sin(2 * np.pi * 2 * freq * tt)
           + 0.12 * np.sin(2 * np.pi * 3.01 * freq * tt))
    return sig * env


def make_audio(path):
    n = int(SR * DUR)
    L = np.zeros(n)
    tt = np.arange(n) / SR

    def add(sig, at, gain, pan=0.0):
        s = int(at * SR)
        e = min(n, s + len(sig))
        L[s:e] += sig[: e - s] * gain

    # sub hum in the cold open
    hum_env = np.clip(tt / 0.5, 0, 1) * np.clip((3.2 - tt) / 0.6, 0, 1)
    L += hum_env * (np.sin(2 * np.pi * 55 * tt) + 0.3 * np.sin(2 * np.pi * 110 * tt)) * 0.28

    # soft pad drone (C2 + G2) under the explainer
    pad_env = np.clip((tt - 3) / 2, 0, 1) * np.clip((56 - tt) / 1.0, 0, 1)
    trem = 0.8 + 0.2 * np.sin(2 * np.pi * 0.25 * tt)
    L += pad_env * trem * (np.sin(2 * np.pi * 65.41 * tt) + 0.7 * np.sin(2 * np.pi * 98.0 * tt)
                           + 0.25 * np.sin(2 * np.pi * 130.8 * tt)) * 0.05

    # rising pings, one per dimension
    for at, nt in [(6.0, "C5"), (12.0, "E5"), (18.0, "G5"), (25.0, "Bb5")]:
        add(ping(NOTE[nt]), at, 0.32)

    # whooshes into each new scene
    rng = np.random.RandomState(3)
    for c in CUTS:
        dur = 0.9
        m_ = int(SR * dur)
        noise = rng.randn(m_)
        env = np.sin(np.linspace(0, np.pi, m_)) ** 2
        # crude low-pass with a sweeping cutoff
        out = np.zeros(m_)
        acc = 0.0
        for k in range(0, m_):
            alpha = 0.02 + 0.25 * env[k]
            acc += alpha * (noise[k] - acc)
            out[k] = acc
        add(out * env, c - dur / 2, 0.35)

    # rewind: reversed pings
    for at, nt in [(56.0, "Bb5"), (56.6, "G5"), (57.2, "E5"), (57.8, "C5")]:
        p = ping(NOTE[nt], dur=0.6, decay=0.25)[::-1]
        add(p, at - 0.45, 0.28)

    # final resolving chord
    chord = sum(ping(NOTE[k], dur=2.0, decay=1.2) for k in ("C5", "E5", "G5", "C6"))
    add(chord, 58.4, 0.14)

    L *= np.clip((DUR - tt) / 0.4, 0, 1)
    L = np.tanh(L * 1.2) * 0.85
    data = (L * 32767).astype(np.int16)
    stereo = np.repeat(data[:, None], 2, axis=1)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(stereo.tobytes())


# ----------------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------------
def main():
    global SS, CAPTIONS
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                  "output", "dimensions_60s_vertical.mp4"))
    ap.add_argument("--preview", action="store_true", help="no supersampling (faster)")
    ap.add_argument("--stills", help="comma-separated seconds to export as PNG, e.g. 9,23,30")
    ap.add_argument("--no-captions", action="store_true")
    ap.add_argument("--workers", type=int, default=os.cpu_count() or 2)
    args = ap.parse_args()
    if args.preview:
        SS = 1
    CAPTIONS = not args.no_captions
    os.makedirs(os.path.dirname(args.out), exist_ok=True)

    if args.stills:
        outdir = os.path.join(os.path.dirname(args.out), "stills")
        os.makedirs(outdir, exist_ok=True)
        for s in args.stills.split(","):
            sec = float(s)
            fr = render_frame(int(round(sec * FPS)))
            p = os.path.join(outdir, f"still_{sec:05.1f}s.png")
            Image.fromarray(fr).save(p)
            print("wrote", p)
        return

    wav = os.path.splitext(args.out)[0] + ".wav"
    print("synthesising audio…")
    make_audio(wav)

    nframes = int(DUR * FPS)
    cmd = ["ffmpeg", "-y", "-loglevel", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", wav,
           "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", args.out]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(args.workers) as pool:
        for k, buf in enumerate(pool.imap(render_bytes, range(nframes), chunksize=4)):
            proc.stdin.write(buf)
            if k % 150 == 0:
                print(f"frame {k}/{nframes}  ({k / FPS:4.1f}s)", flush=True)
    proc.stdin.close()
    proc.wait()
    print("done:", args.out)


if __name__ == "__main__":
    main()
