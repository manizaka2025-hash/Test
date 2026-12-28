#!/usr/bin/env python3
"""
DIMENSIONS, KINETIC EDIT: the same animation, re-shot with a moving 3D camera and
captions that live in the scene.

  Captions  words are pinned in 3D next to the subject, stacked tight; small words white,
            keywords bigger and glowing yellow. Letters streak in one by one with motion
            blur; a phrase falls out of focus once the next one starts.
  Camera    whips in, lands soft, never stops drifting, then swings to the next phrase.
            Real perspective, parallax and shutter blur.

Edit CLUSTERS (words, times, positions) and SHOTS (camera) to re-cut it.

Requirements: numpy, Pillow, opencv-python-headless, ffmpeg.
    python3 dimensions_kinetic.py                   # full render
    python3 dimensions_kinetic.py --range 6,12      # only seconds 6-12
    python3 dimensions_kinetic.py --stills 1,9,23   # PNG stills
"""
import argparse
import math
import os
import subprocess
from functools import lru_cache
from multiprocessing import Pool

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import dimensions_60s as D

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS, DUR = 1080, 1920, 30, 61.5
SS, GS = 2, 0.25          # scene supersampling, glow-layer scale
MX = 320                  # extra scene width each side, so pans don't run off the drawing
DIST = 2000.0             # camera distance at zoom 1 (px); smaller = stronger perspective
SHUTTER = 0.65            # fraction of a frame the shutter is open
BG = np.array(D.BG, np.float32)
YELLOW, WHITE = (255, 226, 0), (255, 255, 255)

FONTS = {"sans": "InterDisplay-ExtraBold.otf", "serif": "PlayfairDisplay-Black.ttf",
         "ital": "PlayfairDisplay-BlackItalic.ttf"}


@lru_cache(None)
def font(kind, size):
    return ImageFont.truetype(os.path.join(HERE, "fonts", FONTS[kind]), int(size))


# ----------------------------------------------------------------------------
# CAPTIONS
# Each cluster: start, end of last word, when it defocuses, when it is gone,
# position of its top-left (scene px, z towards camera), tilt (roll, yaw) in degrees, and rows.
# Row syntax: "small words *KEYWORD*"; optional (size, keyword size, indent, font).
# ----------------------------------------------------------------------------
def C(t0, t1, blur, end, x, y, z, roll, yaw, *rows):
    return dict(t0=t0, t1=t1, blur=blur, end=end, x=x, y=y, z=z, roll=roll, yaw=yaw, rows=rows)


def R(text, size=92, key=None, indent=0, kind="sans"):
    return text, size, key or int(size * 1.22), indent, kind


CLUSTERS = [
    C(0.06, 0.95, 1.75, 2.9, 90, 500, 160, -5, 10, R("You live in"), R("*three*", 92, 150), R("*dimensions*", 92, 112, 24)),
    C(1.70, 2.55, 3.0, 3.9, 560, 1010, 260, 5, -12, R("but there"), R("might be", 92, None, 30), R("*more*", 92, 190)),
    C(3.10, 3.80, 4.55, 5.9, 130, 600, 120, -4, 12, R("this is"), R("*a point*", 92, 150)),
    C(4.50, 5.10, 6.1, 6.9, 590, 985, 200, 4, -10, R("*zero*", 92, 180), R("dimensions", 84, None, 14)),

    C(6.15, 7.25, 7.6, 9.4, 80, 500, 170, -4, 12, R("stretch it"), R("*ten*", 92, 170), R("centimetres", 76, None, 10)),
    C(7.55, 8.45, 8.9, 10.6, 590, 960, 220, 5, -12, R("and you get"), R("*a line*", 92, 170, 20)),
    C(8.95, 10.0, 10.5, 12.6, 60, 900, 140, -3, 12, R("this is the"), R("*first*", 92, 165), R("dimension", 88, None, 8)),
    C(10.45, 10.75, 12.0, 12.6, 730, 1175, 60, -90, 0, R("*length*", 92, 185, 0, "serif")),

    C(12.15, 13.6, 14.6, 16.2, 85, 530, 190, -4, 10, R("add ten"), R("centimetres", 84, None, 20), R("of *width*", 92, 165)),
    C(14.75, 16.0, 16.5, 18.2, 500, 950, 230, 5, -12, R("and this is"), R("the *second*", 84, 124), R("dimension", 88, None, 60)),
    C(16.45, 17.0, 18.2, 19.0, 345, 760, 40, 0, 0, R("a flat", 90, None, 6, "ital"), R("*square*", 92, 118, 0, "serif")),

    C(18.15, 19.3, 20.2, 21.6, 95, 470, 200, -5, 12, R("pull it *out*", 92, 150), R("ten centimetres", 72, None, 12)),
    C(19.75, 20.2, 21.2, 22.4, 570, 960, 240, 5, -12, R("of"), R("*height*", 92, 165)),
    C(21.15, 21.8, 22.5, 24.2, 90, 430, 220, -4, 12, R("*third*", 92, 180), R("dimension", 92, None, 14)),
    C(22.45, 22.8, 24.9, 25.4, 690, 480, 120, 6, -14, R("a"), R("*cube*", 92, 190)),
    C(23.10, 24.0, 25.0, 25.9, 230, 1000, 280, -3, 6, R("the *world*", 92, 150), R("you live in", 92, None, 60)),

    C(25.15, 26.5, 27.1, 28.6, 80, 440, 230, -5, 12, R("push the cube"), R("in a *fourth*", 92, 165), R("direction", 92, None, 40)),
    C(27.05, 28.2, 29.1, 30.6, 470, 1160, 260, 4, -10, R("and you get a"), R("*tesseract*", 92, 138)),
    C(29.15, 30.6, 32.8, 33.0, 90, 430, 200, -4, 10, R("we can only"), R("see its", 92, None, 10), R("*3D shadow*", 92, 122, 10)),

    C(33.15, 34.0, 34.2, 36.0, 110, 560, 160, -3, 10, R("Extra", 110, None, 0, "ital"), R("*dimensions*", 92, 140, 10, "serif")),
    C(34.45, 35.5, 37.3, 37.5, 330, 1150, 200, 3, -8, R("could be", 84, None, 0, "ital"), R("*curled up*", 92, 142, 20, "serif")),
    C(35.95, 36.9, 37.4, 37.5, 120, 470, 200, -4, 10, R("*too small*", 92, 128), R("to notice", 92, None, 24)),
    C(37.65, 38.4, 39.2, 41.0, 100, 490, 240, -4, 12, R("string", 130), R("*theory*", 92, 175, 24)),
    C(39.05, 39.7, 40.8, 41.0, 380, 1010, 300, 5, -12, R("needs", 110), R("*ten*", 92, 330)),

    C(41.25, 42.2, 43.0, 44.6, 130, 560, 200, -5, 12, R("we've tested"), R("*gravity*", 92, 180)),
    C(42.75, 44.0, 44.6, 46.0, 280, 1250, 220, 4, -9, R("down to *fifty*", 88, 155), R("micrometres", 92, None, 60)),
    C(44.35, 45.3, 45.9, 47.2, 250, 770, 160, -4, 10, R("thinner than"), R("*a hair*", 92, 190, 20)),
    C(46.05, 47.3, 48.8, 49.0, 260, 1335, 240, 3, -8, R("no extra", 100), R("dimensions", 92, None, 14), R("*yet*", 92, 190, 60)),

    C(49.15, 50.0, 50.5, 52.0, 100, 470, 200, -5, 12, R("the newest"), R("*idea*", 92, 200)),
    C(50.35, 51.3, 52.1, 53.6, 420, 1000, 260, 4, -11, R("one *dark*", 92, 190), R("*dimension*", 92, 118, 30)),
    C(51.55, 52.2, 52.7, 53.8, 90, 560, 200, -4, 12, R("a *micrometre*", 84, 104), R("wide", 92, None, 20)),
    C(52.45, 54.1, 54.6, 55.9, 170, 1010, 260, 3, -6, R("that might hide", 84), R("*dark matter*", 92, 132), R("and *dark energy*", 70, 100, 20)),
    C(54.50, 55.7, 56.0, 56.2, 100, 430, 220, -4, 10, R("next-gen"), R("experiments", 92, None, 14), R("could *test it*", 92, 140)),

    C(56.00, 56.02, 56.26, 56.36, 330, 440, 260, -6, 0, R("*4D*", 92, 290)),
    C(56.30, 56.32, 56.86, 56.98, 350, 440, 260, 5, 0, R("*3D*", 92, 290)),
    C(56.92, 56.94, 57.48, 57.62, 340, 440, 260, -4, 0, R("*2D*", 92, 290)),
    C(57.56, 57.58, 58.20, 58.36, 370, 440, 260, 4, 0, R("*1D*", 92, 290)),
    C(58.40, 58.62, 59.3, 61.3, 110, 540, 160, -5, 11, R("three", 120), R("dimensions", 100, None, 10)),
    C(59.30, 60.0, 61.4, 61.6, 440, 1010, 260, 5, -11, R("or *many*", 96, 160), R("*more?*", 92, 220, 20)),
]

# ----------------------------------------------------------------------------
# CAMERA. (start, move length, look-at x, y, zoom, yaw, pitch, roll)
# "cut" starts a new shot; its extra pose is where the whip comes from.
# ----------------------------------------------------------------------------
SHOTS = [
    (0.00, 0.70, 430, 820, 1.28, 9, -4, 3, "cut", (540, 900, 5.5, 0, 0, -16)),
    (1.45, 0.65, 690, 1010, 1.30, -11, 5, -3),
    (2.95, 0.65, 430, 810, 1.45, 10, -4, 3),
    (4.35, 0.65, 690, 1000, 1.40, -10, 4, -3),
    (5.90, 0.65, 430, 800, 1.18, 10, -3, 3),
    (7.35, 0.65, 680, 970, 1.18, -12, 4, -4),
    (8.75, 0.65, 400, 960, 1.22, 12, 3, 3),
    (10.30, 0.60, 610, 890, 1.42, -12, 0, -2),
    (11.95, 0.70, 460, 800, 1.06, 10, -5, 3),
    (14.50, 0.65, 640, 1050, 1.12, -11, 5, -3),
    (16.25, 0.60, 545, 890, 1.60, 5, 0, 2),
    (17.95, 0.70, 480, 790, 1.02, 11, -6, 4),
    (19.55, 0.65, 650, 1050, 1.12, -11, 6, -4),
    (20.95, 0.65, 460, 740, 1.10, 11, -5, 3),
    (22.25, 0.60, 650, 740, 1.12, -11, -5, -3),
    (22.95, 0.65, 540, 960, 1.06, 3, 8, 1),
    (24.90, 0.70, 470, 780, 1.06, 12, -6, 5),
    (26.85, 0.65, 640, 1060, 1.10, -11, 6, -4),
    (28.95, 0.75, 480, 780, 1.04, 10, -4, 2),
    (33.00, 0.65, 480, 840, 1.12, 10, -4, 3, "cut", (900, 960, 2.6, 0, 0, 12)),
    (34.25, 0.65, 620, 1060, 1.12, -10, 5, -3),
    (35.75, 0.65, 480, 830, 1.12, 9, -4, 3),
    (37.50, 0.65, 470, 860, 1.12, 12, -5, 4, "cut", (540, 980, 0.40, 0, 0, -18)),
    (38.85, 0.65, 620, 1090, 1.10, -12, 5, -4),
    (41.00, 0.65, 480, 840, 1.10, 11, -4, 3, "cut", (-500, 900, 1.3, 25, 0, 0)),
    (42.55, 0.65, 560, 1120, 1.12, -9, 5, -3),
    (44.15, 0.65, 520, 860, 1.12, 9, -4, 3),
    (45.85, 0.65, 560, 1140, 1.12, -9, 4, -3),
    (49.00, 0.65, 470, 800, 1.12, 11, -5, 4, "cut", (540, 1000, 3.6, 0, 0, 14)),
    (50.15, 0.65, 640, 1050, 1.15, -11, 5, -4),
    (51.40, 0.65, 460, 830, 1.12, 11, -4, 3),
    (52.30, 0.65, 560, 1060, 1.10, -7, 5, -2),
    (54.35, 0.65, 480, 790, 1.08, 10, -5, 3),
    (56.00, 0.45, 540, 800, 1.10, 6, 0, -4, "cut", (540, 900, 2.6, 0, 0, -14)),
    (56.26, 0.40, 540, 800, 1.16, -8, 0, 4),
    (56.88, 0.40, 540, 800, 1.22, 8, 0, -4),
    (57.52, 0.40, 540, 800, 1.28, -8, 0, 4),
    (58.30, 0.65, 440, 820, 1.25, 11, -4, 3),
    (59.10, 0.65, 670, 1010, 1.18, -10, 4, -3),
]
CUTS = [s[0] for s in SHOTS if len(s) > 8 and s[0] > 0]


HOLD = 0.48       # the last word starts at least this long before the camera leaves
for _c in CLUSTERS:
    _next = min([s[0] for s in SHOTS if s[0] > _c["t0"] + 0.1], default=DUR)
    _c["t1"] = max(_c["t0"], min(_c["t1"], _next - HOLD))
    if _next not in CUTS:
        _c["blur"] = max(_c["blur"], _next)


def swing(x):
    """Quick departure, long soft landing."""
    return D.smooth(D.clamp(x) ** 0.62)


def cam_pose(t):
    k = max(i for i, s in enumerate(SHOTS) if s[0] <= t + 1e-6) if t > 0 else 0
    s = SHOTS[k]
    tgt = np.array(s[2:8], float)
    tgt[2] = math.log(tgt[2])
    if len(s) > 8:
        src, x = np.array(s[9], float), D.clamp((t - s[0]) / s[1])
        src[2] = math.log(src[2])
        e = 1 - (1 - x) ** 4
    else:
        src = cam_pose_rest(k - 1, s[0])
        e = swing((t - s[0]) / s[1])
    pose = src + (tgt - src) * e + drift(k, t) * e
    # wind up into the next cut
    for c in CUTS:
        if 0 < c - t < 0.2:
            pose[2] += 0.9 * (1 - (c - t) / 0.2) ** 3
    # hand-held float
    pose += [5 * math.sin(t * 1.3), 6 * math.sin(t * 0.97 + 1), 0,
             0.7 * math.sin(t * 0.9), 0.6 * math.sin(t * 1.1 + 2), 0.35 * math.sin(t * 0.8 + 1)]
    return pose


def drift(k, t):
    dt = t - SHOTS[k][0]
    sgn = 1 if SHOTS[k][5] >= 0 else -1
    return np.array([sgn * 9 * dt, 0, 0.028 * dt, -sgn * 1.4 * dt, 0, -0.5 * sgn * dt])


def cam_pose_rest(k, t):
    tgt = np.array(SHOTS[k][2:8], float)
    tgt[2] = math.log(tgt[2])
    return tgt + drift(k, t)


def rot(yaw, pitch, roll):
    a, b, c = (math.radians(v) for v in (yaw, pitch, roll))
    Ry = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
    Rx = np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]])
    Rz = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    return Rz @ Rx @ Ry


class View:
    def __init__(self, t):
        x, y, lz, yaw, pitch, roll = cam_pose(t)
        self.T = np.array([x, y, 0.0])
        self.R = rot(yaw, pitch, roll)
        self.depth = DIST / math.exp(lz)

    def plane(self, O, U, V):
        """Homography: (u, v) on plane O + uU + vV  ->  screen."""
        def h(p, w):
            return np.array([DIST * p[0] + W / 2 * (w - p[2]), DIST * p[1] + H / 2 * (w - p[2]), w - p[2]])
        return np.stack([h(self.R @ np.asarray(U, float), 0), h(self.R @ np.asarray(V, float), 0),
                         h(self.R @ (np.asarray(O, float) - self.T), self.depth)], 1)

    def point(self, p):
        q = self.R @ (np.asarray(p, float) - self.T)
        d = self.depth - q[2]
        return (W / 2 + DIST * q[0] / d, H / 2 + DIST * q[1] / d, d)


# ----------------------------------------------------------------------------
# Caption layout and letter animation
# ----------------------------------------------------------------------------
Q = 1.5              # caption texture resolution
LET, STAG = 0.30, 0.028   # letter travel time, delay between letters
FROM = [(230, 0), (0, 260), (0, -260), (-230, 0)]


def layout():
    words, wid = [], 0
    for ci, c in enumerate(CLUSTERS):
        y, items = 0, []
        for text, size, ksize, indent, kind in c["rows"]:
            toks, key = [], False
            for part in text.split("*"):
                toks += [(w, key) for w in part.split()]
                key = not key
            big = max(ksize if k else size for _, k in toks)
            y += big * (0.80 if items else 0.75)      # tight leading: rows touch
            x = indent
            for w, k in toks:
                s = ksize if k else size
                f, tr = font(kind, s * Q), -0.045 * s if kind == "sans" else -0.025 * s
                xs, cx = [], x
                for i, ch in enumerate(w):
                    xs.append(cx)
                    adv = f.getlength(w[i:i + 2]) - f.getlength(w[i + 1:i + 2]) if i + 1 < len(w) else f.getlength(ch)
                    cx += adv / Q + tr
                items.append(dict(id=wid, c=ci, w=w, key=k, size=s, kind=kind, xs=xs, x=x, y=y, x1=cx, n=wid))
                wid += 1
                x = cx + 0.24 * s
        tot = sum(len(i["w"]) + 2 for i in items[:-1]) or 1
        acc = 0
        for it in items:
            it["t"] = c["t0"] + (c["t1"] - c["t0"]) * acc / tot
            acc += len(it["w"]) + 2
        words += items
    return words


WORDS = layout()
PAD = 130


@lru_cache(4000)
def glyph(ch, kind, size):
    f = font(kind, size * Q)
    p = 6
    w, h = int(f.getlength(ch)) + 4 * p + int(size * .3), int(size * Q * 1.5)
    im = Image.new("L", (w, h))
    ImageDraw.Draw(im).text((2 * p + int(size * .15), size * Q * 1.05), ch, font=f, fill=255, anchor="ls")
    return np.asarray(im, np.float32) / 255, 2 * p + int(size * .15), size * Q * 1.05


def word_mask(it, t):
    """Coverage of one word at time t, with each letter's travel smeared across the shutter."""
    bw = int((it["x1"] - it["x"] + 2 * PAD) * Q)
    bh = int((it["size"] * 1.4 + 2 * PAD) * Q)
    out = np.zeros((bh, bw), np.float32)
    dx, dy = FROM[it["n"] % 4]
    for i, ch in enumerate(it["w"]):
        t0 = it["t"] + i * STAG
        if t <= t0 - 0.02:
            continue
        g, ox, oy = glyph(ch, it["kind"], it["size"])
        done = t >= t0 + LET + 0.05
        n = 1 if done else 14
        lay = np.zeros_like(out)
        for s in range(n):
            tt = t + (0 if done else (s / n - 0.5) * 1.2 / FPS)
            x = D.clamp((tt - t0) / LET)
            e = 1 if done else 1 - (1 - x) ** 4
            px = (it["xs"][i] - it["x"] + PAD + dx * (1 - e)) * Q - ox
            py = (it["size"] + PAD + dy * (1 - e)) * Q - oy
            M = np.float32([[1, 0, px], [0, 1, py]])
            lay += cv2.warpAffine(g, M, (bw, bh)) * (min(1, x * 5) / n if not done else 1)
        np.maximum(out, lay, out=out)
    return out


def paint(it, m, blur):
    """Coverage -> premultiplied RGBA with glow (keywords) or soft shadow (small words)."""
    col = np.array(YELLOW if it["key"] else WHITE, np.float32) / 255
    if blur > 0.4:
        m = cv2.GaussianBlur(m, (0, 0), blur * Q)
    s = cv2.resize(m, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA)
    size = (m.shape[1], m.shape[0])
    sh = cv2.resize(cv2.GaussianBlur(s, (0, 0), 3.2), size) * (0.55 if it["key"] else 0.7)
    gl = cv2.resize(cv2.GaussianBlur(s, (0, 0), 8), size) * (0.62 if it["key"] else 0.16)
    # slight top-to-bottom shading keeps the letters from looking flat
    grad = np.linspace(1.04, 0.90, m.shape[0], dtype=np.float32)[:, None]
    a = m + sh * (1 - m)
    rgb = (m * grad)[..., None] * col + (gl * (1 - m * 0.9))[..., None] * col
    return np.dstack([np.clip(rgb, 0, 1), np.clip(a, 0, 1)])


@lru_cache(64)
def settled(wid, blur):
    it = WORDS[wid]
    return paint(it, word_mask(it, 1e9), blur)


def caption_sprites(t):
    out = []
    for it in WORDS:
        c = CLUSTERS[it["c"]]
        if t < it["t"] - 0.02 or t >= c["end"]:
            continue
        blur = round(9 * D.smooth((t - c["blur"]) / 0.45) * 4) / 4
        op = (1 - 0.35 * D.smooth((t - c["blur"]) / 0.45)) * (1 - D.ramp(t, c["end"] - 0.22, c["end"]))
        if t > it["t"] + len(it["w"]) * STAG + LET + 0.06:
            tex = settled(it["id"], blur)
        else:
            tex = paint(it, word_mask(it, t), blur)
        out.append((it, c, tex, op))
    return out


def sprite_plane(view, it, c):
    r = rot(-c["yaw"], 0, c["roll"])
    U, V = r[:, 0], r[:, 1]
    z = c["z"] + (18 if it["key"] else 0)
    O = np.array([c["x"], c["y"], z]) + U * (it["x"] - PAD) + V * (it["y"] - it["size"] - PAD)
    return view.plane(O, U / Q, V / Q)


SAFE = (55, 1025, 215, 1570)     # left, right, top, bottom: clear of the Reels UI


def fit():
    """Shift any phrase that would leave the safe area while it is being read."""
    for ci, c in enumerate(CLUSTERS):
        ws = [w for w in WORDS if w["c"] == ci]
        for _ in range(4):
            lo, hi = np.full(2, 1e9), np.full(2, -1e9)
            t = ws[0]["t"] + 0.3
            while t <= max(c["blur"], c["t1"] + 0.5):
                if any(0 < k - t < 0.22 or ws[0]["t"] < k <= t for k in CUTS):
                    break
                shot = max(s[0] for s in SHOTS if s[0] <= t)
                v = View(t)
                for w in ws:
                    if t < w["t"] + 0.3 or t < shot + 0.45:
                        continue
                    a, b = PAD * Q, (PAD + w["x1"] - w["x"]) * Q
                    top, bot = (PAD + 0.22 * w["size"]) * Q, (PAD + 1.12 * w["size"]) * Q
                    q = sprite_plane(v, w, c) @ np.array([[a, b, b, a], [top, top, bot, bot], [1, 1, 1, 1]])
                    q = q[:2] / q[2]
                    lo, hi = np.minimum(lo, q.min(1)), np.maximum(hi, q.max(1))
                t += 0.1
            if lo[0] > 1e8:
                break
            for i, k in enumerate("xy"):
                over, under = max(0, hi[i] - SAFE[2 * i + 1]), max(0, SAFE[2 * i] - lo[i])
                c[k] += (under - over) * (0.5 if over and under else 1) / 1.25
            c["over"] = max(0, hi[0] - SAFE[1]) + max(0, SAFE[0] - lo[0])


fit()


# ----------------------------------------------------------------------------
# Scene layers
# ----------------------------------------------------------------------------
class WideCanvas(D.Canvas):
    """The original canvas with MX px of extra drawing room left and right."""

    def __init__(self):
        self.img = Image.new("RGB", ((W + 2 * MX) * SS, H * SS), D.BG)
        self.d = Shift(ImageDraw.Draw(self.img), MX * SS)
        self.gimg = Image.new("RGB", (int((W + 2 * MX) * GS), int(H * GS)))
        self.g = Shift(ImageDraw.Draw(self.gimg), MX * GS)

    def rect(self, box, fill):
        x0, y0, x1, y1 = box
        super().rect((-MX if x0 <= -10 else x0, y0, x1, y1), fill)


class Shift:
    """ImageDraw proxy that offsets every x."""

    def __init__(self, d, dx):
        self._d, self._dx = d, dx

    def __getattr__(self, name):
        f = getattr(self._d, name)

        def call(xy, *a, **k):
            if isinstance(xy, list):
                xy = [(x + self._dx, y) for x, y in xy]
            else:
                xy = tuple(v + self._dx if i % 2 == 0 else v for i, v in enumerate(xy))
            return f(xy, *a, **k)
        return call


def scene_layers(t):
    cv = WideCanvas()
    D.W = W + MX if 33 <= t < 49 else W      # run the cable and ruler past the frame edge
    try:
        if t < 33:
            D.draw_geometry(cv, t, t, True)
        elif t < 41:
            D.draw_curled(cv, t)
        elif t < 49:
            D.draw_zoom(cv, t)
        elif t < 56:
            D.draw_dark(cv, t)
        else:
            D.draw_geometry(cv, D.rewind_tau(t), min(t, 58.9) if t < 60.9 else t - 1.9, False)
    finally:
        D.W = W
    glow = cv2.GaussianBlur(np.asarray(cv.gimg), (0, 0), 5)
    return np.asarray(cv.img), glow


@lru_cache(1)
def grid_tex():
    g = np.zeros((1500, 1500), np.uint8)
    for k in range(0, 1500, 60):
        cv2.line(g, (k, 0), (k, 1499), 150 if k % 300 == 0 else 70, 1, cv2.LINE_AA)
        cv2.line(g, (0, k), (1499, k), 150 if k % 300 == 0 else 70, 1, cv2.LINE_AA)
    y, x = np.mgrid[-1:1:1500j, -1:1:1500j]
    g = cv2.GaussianBlur(g, (0, 0), 0.9)
    return (g * np.clip(1.15 - np.hypot(x, y), 0, 1)).astype(np.uint8)


@lru_cache(1)
def light_tex():
    """A soft pool of light far behind the subject."""
    y, x = np.mgrid[-1:1:300j, -1:1:300j]
    f = np.clip(1 - np.hypot(x, y), 0, 1)[..., None] ** 2
    return (f * np.array([7, 9, 26])).astype(np.uint8)


_r = np.random.RandomState(11)
DUST = np.column_stack([_r.uniform(-700, 1800, 150), _r.uniform(-500, 2400, 150),
                        _r.uniform(-1100, 1000, 150), _r.uniform(0, 6.28, 150)])


def dust_layer(t, v0, v1):
    """Specks at many depths: they sell the parallax. Out-of-focus ones become bokeh."""
    out = np.zeros((H // 2, W // 2), np.float32)
    for x, y, z, ph in DUST:
        p = (x + 14 * math.sin(t * .5 + ph), y - 12 * t % 60, z)
        a, b = v0.point(p), v1.point(p)
        if min(a[2], b[2]) < 250:
            continue
        r = min(24, 1.1 + abs(z - 120) / 85 * DIST / b[2] * 0.62)
        val = 0.85 / (1 + 0.16 * r * r) + 0.03
        L = math.hypot(a[0] - b[0], a[1] - b[1]) / 2
        val *= 2 * r / (2 * r + L)
        lay_p = [int(np.clip(q / 2, -3000, 3000) * 8) for q in (a[0], a[1], b[0], b[1])]
        x0, x1 = sorted((lay_p[0] // 8, lay_p[2] // 8))
        y0, y1 = sorted((lay_p[1] // 8, lay_p[3] // 8))
        m = int(r) + 3
        x0, x1, y0, y1 = max(0, x0 - m), min(W // 2, x1 + m), max(0, y0 - m), min(H // 2, y1 + m)
        if x0 >= x1 or y0 >= y1:
            continue
        roi = np.zeros((y1 - y0, x1 - x0), np.float32)
        cv2.line(roi, (lay_p[0] - x0 * 8, lay_p[1] - y0 * 8), (lay_p[2] - x0 * 8, lay_p[3] - y0 * 8),
                 float(val), max(1, int(2 * r)), cv2.LINE_AA, 3)
        out[y0:y1, x0:x1] += roi
    return cv2.resize(cv2.GaussianBlur(out, (0, 0), 1.0), (W, H))


@lru_cache(1)
def vignette():
    y, x = np.mgrid[-1:1:H * 1j, -1:1:W * 1j].astype(np.float32)
    return (1 - 0.55 * np.clip(0.55 * x * x + 0.6 * y * y, 0, 1))[..., None]


# ----------------------------------------------------------------------------
# Frame
# ----------------------------------------------------------------------------
def blocks(img, t):
    """Yellow block wipe across the cut at 41 s."""
    p = (t - (41.0 - 0.10)) / 0.24
    if 0 <= p < 1:
        rs = np.random.RandomState(5).permutation(15)
        cover = math.sin(math.pi * min(1, p + 0.12)) * 19
        s = 360
        for k in range(15):
            y, x = divmod(k, 3)
            if rs[k] < cover:
                img[int(y * 384):int(y * 384 + 384), x * s:x * s + s] = YELLOW
    return img


def render_frame(i):
    t = i / FPS
    # never let the shutter straddle a cut
    shot0 = max([c for c in [0.0] + CUTS if c <= t + 1e-6])
    ta, tb = max(shot0, t - SHUTTER / FPS / 2), t + SHUTTER / FPS / 2
    for c in CUTS:
        if t < c - 1e-6 <= tb:
            tb = c - 1e-4
    va, vb = View(ta), View(tb)
    move = 0
    for p in ((100, 200, 0), (980, 200, 0), (100, 1700, 0), (980, 1700, 0), (540, 960, 200)):
        a, b = va.point(p), vb.point(p)
        move = max(move, math.hypot(a[0] - b[0], a[1] - b[1]))
    n = int(np.clip(move / 5, 1, 22))

    img, glow = scene_layers(t)
    sprites = caption_sprites(t)
    acc = np.zeros((H, W, 3), np.float32)
    for s in range(n):
        v = View(ta + (tb - ta) * (s + 0.5) / n)

        def warp(src, M, border=(0, 0, 0)):
            return cv2.warpPerspective(src, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=border)
        grid = warp(grid_tex(), v.plane((-2460, -2040, -900), (4, 0, 0), (0, 4, 0)))
        fr = BG + grid.astype(np.float32)[..., None] * np.array([.26, .34, .60], np.float32)
        fr += warp(light_tex(), v.plane((-1260, -840, -600), (12, 0, 0), (0, 12, 0))).astype(np.float32)
        sc = warp(img, v.plane((-MX, 0, 0), (1 / SS, 0, 0), (0, 1 / SS, 0)), D.BG).astype(np.float32)
        gw = warp(glow, v.plane((-MX, 0, 0), (1 / GS, 0, 0), (0, 1 / GS, 0))).astype(np.float32)
        fr += np.maximum(sc - BG, 0) + gw * 1.15
        for it, c, tex, op in sprites:
            M = sprite_plane(v, it, c)
            # only touch the part of the frame the word covers
            h, w = tex.shape[:2]
            q = M @ np.array([[0, w, w, 0], [0, 0, h, h], [1, 1, 1, 1]], float)
            if q[2].min() < 200:
                continue
            q = q[:2] / q[2]
            x0, y0 = np.floor(np.clip(q.min(1), 0, (W, H))).astype(int)
            x1, y1 = np.ceil(np.clip(q.max(1), 0, (W, H))).astype(int)
            if x1 - x0 < 2 or y1 - y0 < 2:
                continue
            S = np.array([[1, 0, -x0], [0, 1, -y0], [0, 0, 1.0]])
            sp = cv2.warpPerspective(tex, S @ M, (int(x1 - x0), int(y1 - y0)), flags=cv2.INTER_LINEAR) * op
            roi = fr[y0:y1, x0:x1]
            roi *= 1 - sp[..., 3:]
            roi += sp[..., :3] * 255
        acc += fr
    acc /= n
    acc += dust_layer(t, va, vb)[..., None] * np.array([150, 170, 235], np.float32)

    ex = (0.4 + 0.6 * D.ramp(t, 0, 0.12)) * (1 - D.ramp(t, 61.0, 61.4))
    for c in CUTS:
        if t >= c - 1e-6:
            ex = min(ex, 0.35 + 0.65 * D.ramp(t, c - 0.03, c + 0.2)) if c != 41.0 else ex
    out = np.clip(acc * vignette() * ex, 0, 255)
    return blocks(out, t).astype(np.uint8)


def render_bytes(i):
    return render_frame(i).tobytes()


def init():
    cv2.setNumThreads(1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--out", default=os.path.join(HERE, "output", "dimensions_kinetic_vertical.mp4"))
    ap.add_argument("--range", help="start,end in seconds (silent)")
    ap.add_argument("--stills")
    ap.add_argument("--workers", type=int, default=os.cpu_count() or 2)
    a = ap.parse_args()
    outdir = os.path.dirname(os.path.abspath(a.out))
    os.makedirs(outdir, exist_ok=True)
    if a.stills:
        with Pool(a.workers, init) as pool:
            ts = [float(s) for s in a.stills.split(",")]
            for s, fr in zip(ts, pool.map(render_frame, [round(s * FPS) for s in ts])):
                Image.fromarray(fr).save(os.path.join(outdir, f"still_{s:06.2f}.png"))
        return
    f0, f1 = 0, round(DUR * FPS)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    wav = a.out + ".wav"
    if a.range:
        f0, f1 = (round(float(x) * FPS) for x in a.range.split(","))
    else:
        D.make_audio(wav)
        cmd += ["-i", wav, "-af", "apad", "-t", str(DUR), "-c:a", "aac", "-b:a", "192k"]
    cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
            "-movflags", "+faststart", a.out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(a.workers, init) as pool:
        for k, buf in enumerate(pool.imap(render_bytes, range(f0, f1), chunksize=4)):
            p.stdin.write(buf)
            if k % 150 == 0:
                print(f"{k}/{f1 - f0}", flush=True)
    p.stdin.close()
    if p.wait():
        raise SystemExit("ffmpeg failed")
    if os.path.exists(wav):
        os.remove(wav)
    print("done:", a.out)


if __name__ == "__main__":
    main()
