#!/usr/bin/env python3
"""
Variation 2 of the "make friends" clip: a fast mixed-media collage that turns into a card trick.

    python3 friends_kinetic.py --clip ... --face ...      # once: fills output/friends_cache
    python3 friends_collage.py --out cut.mp4 [--stills 0,0.3,2.9]

Torn paper, halftone print, stickers, film strip and paper dolls, one look per word. On "magic" he becomes a
playing card; the camera pulls out and the card is one of thousands that make up his moving, talking face.
"""
import argparse
import math
import os
import subprocess
from functools import lru_cache
from multiprocessing import Process

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "output", "friends_cache")
W, H, FPS = 1080, 1920, 30
F4 = np.float32

# ---------------------------------------------------------------------------- timing
# cached footage: frames 0-41 from 453.72 s, 42-100 from 456.00 s, 101-134 from 458.2667 s
SEG = [(1, 36, 0), (45, 47, 36), (101, 34, 95)]                # first footage frame, frames, output frame
AUDIO = [(453.72 + 1 / 30, 36), (456.00 + 3 / 30, 47), (458.2667, 34)]
NF, DUR = 145, 145 / 30
MY, WHOLE, LIFE, WAS, TRYING, TO, MAKE, FRIENDS, VIA, MAGIC = .0, .25, .47, .77, 1.20, 1.36, 1.47, 1.60, 1.90, 2.14
PULL, FORMED, BE, MEMO, BOOM = 2.45, 3.02, 3.18, 3.36, 4.14

SPK = np.load(os.path.join(CACHE, "speaker.npy"), mmap_mode="r") if os.path.exists(os.path.join(CACHE, "speaker.npy")) else None
NOSE = np.load(os.path.join(CACHE, "nose.npy")) if SPK is not None else None


def foot(t):
    """Output time -> footage frame."""
    f = t * FPS
    if f < 36:
        return int(np.clip(1 + f, 1, 36))
    if f < 83:
        return int(45 + f - 36)
    if f < 95:
        return int(92 + (f - 83) * .7)
    return int(min(134, 101 + (f - 95)) if f < 125 else min(134, 131 + (f - 125) * .12))


# ---------------------------------------------------------------------------- helpers
OR, CR, INK = (1., .36, .08), (.97, .925, .83), (.065, .06, .085)
BL, YL, RD = (.11, .20, .92), (1., .77, .10), (.86, .10, .08)
FONT = {"anton": "anton.ttf", "marker": "permanent-marker.ttf", "abril": "abril-fatface.ttf",
        "inter": "InterDisplay-ExtraBold.otf", "play": "PlayfairDisplay-Black.ttf"}


@lru_cache(None)
def font(k, s):
    return ImageFont.truetype(os.path.join(HERE, "fonts", FONT[k]), s)


def clamp(x):
    return min(1., max(0., x))


def out(x, p=3):
    return 1 - (1 - clamp(x)) ** p


def back(x, s=1.9):
    x = clamp(x) - 1
    return 1 + (s + 1) * x ** 3 + s * x ** 2


def smooth(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def noise(h, w, cell, seed):
    r = np.random.RandomState(seed)
    return cv2.resize(r.rand(h // cell + 3, w // cell + 3).astype(F4), (w, h), interpolation=cv2.INTER_CUBIC)


@lru_cache(None)
def paper(col, seed=0, w=1500, h=2400):
    """Opaque sheet with fibre, blotch and crease shading."""
    n = .5 * noise(h, w, 2, seed) + .3 * noise(h, w, 9, seed + 1) + .6 * noise(h, w, 160, seed + 2)
    g = cv2.Sobel(noise(h, w, 230, seed + 3) + .35 * noise(h, w, 70, seed + 4), cv2.CV_32F, 1, 1, ksize=5)
    s = .93 + .13 * (n - .7) + np.clip(g * 9, -.05, .05)
    return np.dstack([np.array(col, F4) * np.clip(s, 0, 1.15)[..., None], np.ones((h, w), F4)]).clip(0, 1).astype(F4)


def torn(h, w, seed, edges="tb", rough=16):
    """Alpha of a torn sheet plus the wider white core that shows along the tear."""
    y, x = np.mgrid[0:h, 0:w].astype(F4)
    r = np.random.RandomState(seed)

    def edge(n):
        k = np.interp(np.arange(n), np.linspace(0, n, max(4, n // 60)), r.rand(max(4, n // 60)))
        return (rough * (k * 1.6 + .55 * np.interp(np.arange(n), np.arange(0, n, 7), r.rand(len(range(0, n, 7)))))).astype(F4)
    d = np.full((h, w), 1e3, F4)
    if "t" in edges:
        d = np.minimum(d, y - edge(w)[None])
    if "b" in edges:
        d = np.minimum(d, h - 1 - y - edge(w)[None])
    if "l" in edges:
        d = np.minimum(d, x - edge(h)[:, None])
    if "r" in edges:
        d = np.minimum(d, w - 1 - x - edge(h)[:, None])
    return np.clip(d, 0, 1), np.clip((d - 9 - 7 * noise(h, w, 11, seed + 5)) / 1.5, 0, 1)


def tear(img, seed, edges="tblr", rough=16):
    a, core = torn(*img.shape[:2], seed, edges, rough)
    a = a * img[..., 3]
    rgb = img[..., :3] * core[..., None] + np.array((.95, .93, .88), F4) * (1 - core[..., None])
    return np.dstack([rgb * a[..., None], a]).astype(F4)


def shadow(sp, blur=14, dx=10, dy=16, op=.45):
    """Paper drop shadow, baked in (adds a margin)."""
    m = blur * 2 + max(dx, dy)
    sp = cv2.copyMakeBorder(sp, m, m, m, m, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))
    a = np.roll(sp[..., 3], (dy, dx), (0, 1))
    small = cv2.resize(a, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA)
    a = cv2.resize(cv2.GaussianBlur(small, (0, 0), blur / 4), (sp.shape[1], sp.shape[0])) * op
    o = sp.copy()
    o[..., 3] = sp[..., 3] + a * (1 - sp[..., 3])
    return o


def sticker(sp, px=9, col=(1, 1, 1)):
    sp = cv2.copyMakeBorder(sp, px + 2, px + 2, px + 2, px + 2, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))
    a = cv2.dilate((sp[..., 3] > .5).astype(F4), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * px + 1,) * 2))
    a = cv2.GaussianBlur(a, (0, 0), 1.1)
    return np.dstack([sp[..., :3] + np.array(col, F4) * (a * (1 - sp[..., 3]))[..., None], np.maximum(a, sp[..., 3])]).astype(F4)


def put(fr, tex, x, y, sx=1., rot=0., sy=None, op=1., anchor=None, shade=1.):
    """Composite a premultiplied sprite with its anchor (px, default centre) at x, y."""
    h, w = tex.shape[:2]
    sy = sx if sy is None else sy
    if op <= 0 or abs(sx) * w < 1 or abs(sy) * h < 1:
        return
    ax, ay = anchor if anchor is not None else (w / 2, h / 2)
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    M = np.array([[c * sx, -s * sy, x - (c * sx * ax - s * sy * ay)], [s * sx, c * sy, y - (s * sx * ax + c * sy * ay)]])
    q = M[:, :2] @ np.array([[0, w, w, 0], [0, 0, h, h]], float) + M[:, 2:]
    x0, y0 = np.floor(np.clip(q.min(1), 0, (W, H))).astype(int)
    x1, y1 = np.ceil(np.clip(q.max(1), 0, (W, H))).astype(int)
    if x1 - x0 < 1 or y1 - y0 < 1:
        return
    k = max(abs(sx), abs(sy))
    while k < .5 and min(tex.shape[:2]) > 8:                      # keep shrunken sprites clean
        n = cv2.resize(tex, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)
        M[:, 0] *= tex.shape[1] / n.shape[1]
        M[:, 1] *= tex.shape[0] / n.shape[0]
        tex, k = n, k * 2
    M[:, 2] -= (x0, y0)
    r = cv2.warpAffine(tex, M, (int(x1 - x0), int(y1 - y0)), flags=cv2.INTER_LINEAR)
    if op != 1:
        r *= op
    roi = fr[y0:y1, x0:x1]
    roi *= 1 - r[..., 3:]
    roi += r[..., :3] * shade


class Cam:
    """2.5D camera: a layer at depth z moves and scales by 1 / (1 + z)."""

    def __init__(self, fr, x=0., y=0., zoom=1., roll=0.):
        self.fr, self.x, self.y, self.zoom, self.roll = fr, x, y, zoom, roll

    def put(self, tex, x, y, s=1., rot=0., z=0., **k):
        p = 1 / (1 + z)
        q = self.zoom ** p
        c, n = math.cos(math.radians(self.roll)), math.sin(math.radians(self.roll))
        dx, dy = (x - 540 - self.x * p) * q, (y - 960 - self.y * p) * q
        if k.get("sy") is not None:
            k["sy"] *= q
        put(self.fr, tex, 540 + c * dx - n * dy, 960 + n * dx + c * dy, s * q, rot + self.roll, **k)


# ---------------------------------------------------------------------------- him, printed in different ways
def ramp(g, *stops):
    p = np.linspace(0, 1, len(stops))
    return np.dstack([np.interp(g, p, [s[c] for s in stops]) for c in range(3)]).astype(F4)


def halftone(g, cell=9, ang=28, soft=.13):
    h, w = g.shape
    y, x = np.mgrid[0:h, 0:w].astype(F4)
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    u, v = (x * c + y * s) / cell * math.pi, (y * c - x * s) / cell * math.pi
    scr = .5 + .25 * (np.cos(2 * u) + np.cos(2 * v))
    return np.clip((g - scr) / soft + .5, 0, 1)                    # 1 = bare paper


@lru_cache(3)
def grey(k):
    a = np.array(SPK[k], F4) / 255
    g = a[..., :3] @ np.array((.35, .5, .15), F4)
    g = g + .8 * (g - cv2.GaussianBlur(g, (0, 0), 3))
    return np.clip((g - .05) / .62, 0, 1) ** .85, a[..., 3], a[..., :3]


@lru_cache(5)
def him(k, style="colour", box=(0, 0, 1600, 1733), up=1., line=0, sh=False, cell=9):
    """Sprite and the position of his nose in it. box = crop in footage pixels, up = enlargement before printing."""
    g, a, rgb = grey(k)
    x0, y0, x1, y1 = box
    sz = (int((x1 - x0) * up), int((y1 - y0) * up))
    crop = lambda im: cv2.resize(im[y0:y1, x0:x1], sz, interpolation=cv2.INTER_CUBIC)
    g, a = np.clip(crop(g), 0, 1), np.clip(crop(a) * 1.25 - .15, 0, 1)
    if style == "colour":
        c = np.clip(crop(rgb), 0, 1)
        c = np.clip((c * (1.32, 1.17, 1.05)) ** .82, 0, 1)
        c = c * c * (3 - 2 * c) * .55 + c * .45
    elif style == "bw":
        c = ramp(np.clip((g - .5) * 1.25 + .52, 0, 1), INK, CR)
    elif style == "dots":
        c = ramp(halftone(g, cell), INK, CR)
    elif style == "orange":
        c = ramp(halftone(g, cell), INK, OR)
    elif style == "blue":
        c = ramp(halftone(g, cell, 14), BL, CR)
    elif style == "yellow":
        c = ramp(halftone(g, cell, 40), INK, YL)
    elif style == "duo":
        c = ramp(g, INK, (.55, .10, .06), OR, (1, .80, .45), CR)
    sp = np.dstack([c * a[..., None], a]).astype(F4)
    n = [(NOSE[k][0] - x0) * up, (NOSE[k][1] - y0) * up]
    if line:
        sp = sticker(sp, line)
        n = [n[0] + line + 2, n[1] + line + 2]
    if sh:
        w = sp.shape[1]
        sp = shadow(sp)
        m = (sp.shape[1] - w) // 2
        n = [n[0] + m, n[1] + m]
    return sp, n


BUST = (560, 120, 1590, 1130)


@lru_cache(None)
def photo(name, line=8):
    im = np.array(Image.open(os.path.join(HERE, "photos", name + ".webp")).convert("RGBA"), F4) / 255
    im[..., :3] = np.clip((im[..., :3] - .5) * 1.12 + .54, 0, 1) * im[..., 3:]
    return shadow(sticker(im, line), 10, 8, 14)


# ---------------------------------------------------------------------------- lettering
def glyphs(text, f, size, col, pad=.12):
    ft = font(f, size)
    x0, y0, x1, y1 = ft.getbbox(text)
    p = int(size * pad)
    m = Image.new("L", (x1 - x0 + 2 * p, y1 - y0 + 2 * p))
    ImageDraw.Draw(m).text((p - x0, p - y0), text, font=ft, fill=255)
    a = np.array(m, F4) / 255
    return np.dstack([np.array(col, F4) * a[..., None], a]).astype(F4)


@lru_cache(None)
def word(text, f, size, col, line=0, lcol=(1, 1, 1), sh=True):
    g = glyphs(text, f, size, col)
    if line:
        g = sticker(g, line, lcol)
    return shadow(g, 12, 9, 14, .5) if sh else g


SW = [(CR, INK, "abril"), (INK, CR, "anton"), (OR, INK, "play"), (YL, INK, "anton"), (BL, CR, "inter"), (CR, RD, "anton"), (RD, CR, "abril")]


@lru_cache(None)
def swatch(ch, i, size):
    """One ransom-note letter on its own torn scrap."""
    bg, fg, f = SW[i % len(SW)]
    g = glyphs(ch, f, size, fg, .16)
    h, w = g.shape[:2]
    p = paper(bg, 40 + i % 5)[100:100 + h, 60:60 + w]
    p = p * (1 - g[..., 3:]) + g
    p[..., 3] = 1
    return shadow(tear(p, 300 + i * 7 + ord(ch), "tblr", 7), 8, 6, 10, .5)


@lru_cache(None)
def marker(kind, w, h, col=INK, seed=1):
    """Hand-drawn marks: ring, cross, burst, crown."""
    S = 2
    m = Image.new("L", (w * S, h * S))
    d, r = ImageDraw.Draw(m), np.random.RandomState(seed)
    t = 13 * S
    if kind == "ring":
        a = np.linspace(-2.2, 4.9, 90)
        p = [((.5 + (.44 + .012 * x) * math.cos(x)) * w * S, (.5 + (.42 - .012 * x) * math.sin(x)) * h * S) for x in a]
        d.line(p, 255, t, "curve")
    elif kind == "burst":
        for a in np.linspace(0, 2 * math.pi, 22)[:-1]:
            q, e = .30 + .05 * r.rand(), .42 + .08 * r.rand()
            d.line([((.5 + q * math.cos(a)) * w * S, (.5 + q * math.sin(a)) * h * S), ((.5 + e * math.cos(a)) * w * S, (.5 + e * math.sin(a)) * h * S)], 255, t)
    elif kind == "crown":
        p = [(.06, .92), (.03, .25), (.27, .60), (.5, .06), (.73, .60), (.97, .25), (.94, .92), (.06, .92)]
        d.line([(x * w * S, y * h * S) for x, y in p], 255, t, "curve")
    a = np.array(m.resize((w, h), Image.LANCZOS), F4) / 255
    return np.dstack([np.array(col, F4) * a[..., None], a]).astype(F4)


@lru_cache(None)
def rays(c1, c2, n=18, w=2600):
    y, x = np.mgrid[0:w, 0:w].astype(F4) - w / 2
    a = np.arctan2(y, x) / (2 * math.pi) * n
    k = np.clip((np.abs((a % 1) - .5) - .25) * np.hypot(x, y) / 25 + .5, 0, 1)
    tx = cv2.resize(paper((1, 1, 1), 9), (w, w))[..., :3]
    return np.dstack([(np.array(c1, F4) * k[..., None] + np.array(c2, F4) * (1 - k[..., None])) * tx, np.ones((w, w), F4)]).astype(F4)


def step(t, fps=12):
    """Stop-motion clock."""
    return int(t * fps + 1e-6)


def jit(t, seed, amp, fps=12):
    return float(np.random.RandomState((seed + 99) * 977 + step(t, fps)).uniform(-amp, amp))


def letters(cam, text, i0, size, xs, y, t, t0, gap=.03, z=-.12, spread=None, fall=700):
    """Ransom letters slapped on one after another."""
    for i, ch in enumerate(text):
        u = t - t0 - i * gap
        if u < 0:
            continue
        k = out(u / .10, 3)
        r = np.random.RandomState(i0 + i)
        cam.put(swatch(ch, i0 + i, size), xs[i], y + r.uniform(-24, 24) * size / 250, 1 + 1.3 * (1 - k),
                r.uniform(-9, 9) + 30 * (1 - k) + jit(t, i + i0, 1.4), z, op=min(1, u / .034 + .35))


# ---------------------------------------------------------------------------- one look per word
HEAD = (560, 130, 1560, 1130)


@lru_cache(1)
def strips(k):
    """His face, enlarged and torn into bands that alternate between prints."""
    up, res, y = 1.72, [], 0
    looks = ["dots", "colour", "orange", "colour", "dots", "yellow", "colour"]
    hs = [205, 260, 215, 235, 260, 260, 285]
    for i, (st, h) in enumerate(zip(looks, hs)):
        sp, n = him(k, st, HEAD, up, cell=13)
        bg = paper([BL, CR, INK, YL, BL, INK, OR][i], 20 + i, 1900, 2000)[200:200 + sp.shape[0], 100:100 + sp.shape[1]]
        full = bg * (1 - sp[..., 3:]) + sp
        full[..., 3] = 1
        y1 = min(y + h + 34, full.shape[0])
        band = cv2.copyMakeBorder(full[y:y1], 0, 0, 90, 90, cv2.BORDER_REPLICATE)
        res.append((shadow(tear(band, 70 + i, "tb", 20), 12, 0, 16, .55), y + (y1 - y) / 2))
        y += h
    return res


def strip_scene(cam, t, slide):
    cam.put(paper(OR, 1), 540, 960, 1.05, z=.6)
    for i, (sp, cy) in enumerate(strips(foot(max(0, t)) if t < .3 else 1)):
        s = 1 if i % 2 else -1
        cam.put(sp, 470 + s * slide * (1 + .35 * ((i * 5) % 3)), 105 + cy, 1, jit(t, i, .5) + s * .6, 0)


def s_my(fr, t):
    u = t / .25
    cam = Cam(fr, 0, 0, 1.0 + .20 * out(u, 2), -3 + 3 * out(u, 2))
    strip_scene(cam, t, 170 * (1 - smooth((t - .02) / .11)) + 9)
    letters(cam, "MY", 1, 330, (390, 690), 1560, t + .09, 0, .03, -.15)


def s_whole(fr, t):
    u = t - WHOLE
    e = out(u / .2, 3)
    cam = Cam(fr, 60 * (1 - e), 0, 1.75 - .72 * e, 5 * (1 - e) - 2)
    cam.put(paper(CR, 3), 540, 960, 1.1, z=.8)
    for r in range(-3, 9):                                          # the word tiled behind him, rows sliding both ways
        cam.put(word("WHOLE WHOLE WHOLE", "anton", 290, INK if r != 2 else OR, sh=False), 540 + (1 if r % 2 else -1) * (60 + 900 * u), 60 + r * 285, 1, -6, .5)
    sp, n = him(foot(t), "colour", BUST, 1.45, 12, True)
    cam.put(sp, 560, 900, 1, jit(t, 3, 1), 0, anchor=n)
    cam.put(word("WHOLE", "anton", 430, YL, 12, INK), 540, 1580, .84 + .5 * (1 - out(u / .09)), -5, -.18)


def s_life(fr, t):
    u = t - LIFE
    e = out(u / .26, 3)
    cam = Cam(fr, 0, 0, .80 + .28 * e, -10 + 13 * e)
    cam.put(rays(OR, (1, .47, .12)), 540, 900, 1, 40 * u, z=.7)
    objs = [("bike", -330, 520, .72, -14), ("teddy", 350, -560, .74, 12), ("cake", -330, -600, .62, -10), ("bag", 395, 120, .55, 9),
            ("pad", -385, -60, .55, -18), ("trophy", 370, 560, .52, 14), ("balloons", 20, -790, .72, 4), ("puppy", -30, 800, .62, -6)]
    for i, (nm, x, y, s, r) in enumerate(objs):
        k = back((u + .035 - i * .010) / .17)
        cam.put(photo(nm), 540 + x * k * 1.05, 900 + y * k, s * max(.05, k), r + 70 * (1 - k) + jit(t, i, 2), .22 - .07 * (i % 4))
    sp, n = him(foot(t), "dots", BUST, 1., 11, True)
    cam.put(sp, 545, 850, .9, jit(t, 5, 1.2), 0, anchor=n)
    letters(cam, "LIFE", 3, 330, (215, 420, 610, 830), 1370, t + .03, LIFE, .025, -.25)


def s_was(fr, t):
    u = t - WAS
    cam = Cam(fr, 170 * u, 0, 1.0 + .30 * u, 2 - 5 * u)
    cam.put(paper((.90, .89, .86), 6), 540, 960, 1.1, z=.6)
    k = foot(t)
    for j, st in ((3, "blue"), (2, "orange"), (1, "yellow"), (0, "bw")):        # a photocopier trail of older selves
        q = max(1, k - j * 5)
        sp, n = him(q, st, BUST, 1.35, cell=11)
        cam.put(sp, 610 - j * 150 * out((u + .05) / .16), 850 - j * 26, 1, -j * 3, .06 * j, anchor=n, op=1)
    cam.put(word("was", "abril", 520, INK, 14, CR), 560, 1480, 1 + .6 * (1 - out(u / .09)), -7, -.2)
    if u > .12:
        cam.put(marker("ring", 1010, 500, RD), 580, 1500, 1, -5 + jit(t, 8, 2), -.2, op=1)


@lru_cache(1)
def film(k):
    """Three frames of a film strip, each one a take."""
    fw, fh, out_ = 900, 1180, []
    for w, st, bg, col in (("TRYING", "blue", YL, INK), ("TO", "dots", OR, CR), ("MAKE", "yellow", BL, CR)):
        p = paper(bg, 12)[:fh, :fw].copy()
        g = glyphs(w, "anton", {"TRYING": 390, "TO": 640, "MAKE": 480}[w], col, .02)
        s = min((fw - 40) / g.shape[1], 1)
        put_small(p, g, fw / 2, 330, s)
        sp, n = him(k, st, BUST, 1.12, 9)
        put_small(p, sp, 455, 640, 1, n)
        cell = np.zeros((fh + 60, 1100, 4), F4)
        cell[..., :3], cell[..., 3] = (.05, .045, .05), 1
        cell[30:30 + fh, 100:1000] = p
        for y in range(18, fh + 40, 88):
            cell[y:y + 50, 26:74] = cell[y:y + 50, 1026:1074] = (*CR, 1)
        out_.append(cell)
    return np.vstack(out_)


def put_small(dst, tex, x, y, s, anchor=None):
    h, w = tex.shape[:2]
    a = anchor or (w / 2, h / 2)
    r = cv2.warpAffine(tex, np.array([[s, 0, x - a[0] * s], [0, s, y - a[1] * s]]), (dst.shape[1], dst.shape[0]))
    dst *= 1 - r[..., 3:]
    dst += r


def s_film(fr, t):
    y = sum(1240 * out((t - a + .035) / .065, 3) for a in (TO, MAKE))
    u = t - TRYING
    cam = Cam(fr, 0, 0, 1.1 + .1 * u, -7 + 5 * u)
    cam.put(paper(INK, 14), 540, 960, 1.1, z=.5)
    f = film(foot(t))
    cam.put(f, 540, 960 - 620 + 1860 - y + 500 * (1 - out(u / .10)), 1., z=0)


@lru_cache(20)
def doll(k, st):
    return him(k, st, BUST, .62, 9, True, cell=6)


def crowd(cam, t, u, suck):
    """A paper chain of friends, unfolding; suck 0-1 pulls it down into the hat."""
    looks = ["orange", "blue", "yellow", "dots"]
    for row, (y, s, n) in enumerate(((560, .82, 4), (830, 1.02, 3), (1130, 1.28, 2))):
        o = out((u - (2 - row) * .025) / .20, 3)
        for j in sorted(range(-n, n + 1), key=lambda q: -abs(q)):
            c = o * .96
            x = 540 + j * 330 * s * c
            if j and o < .02:
                continue
            k = (t - VIA) / .22 - .05 * abs(j) - .10 * row
            q = smooth(k * 1.5) if suck else 0
            a = q * 3.5
            X, Y = x + (540 - x) * q + 170 * math.sin(a) * (1 - q), y + (1330 - y) * q ** 1.4
            sp, nn = doll(max(45, foot(t) - 3 * abs(j) - row), looks[(j + row * 2) % 4])
            cam.put(sp, X, Y, s * (1 - .96 * q) * (1 if j == 0 else max(.06, c)), (j * 2 + 300 * q) if suck else jit(t, j + 9 * row, 1), .30 - .15 * row,
                    sy=s * (1 - .96 * q), anchor=nn, shade=1 if j % 2 == 0 else .72 + .28 * o)


def s_friends(fr, t):
    u, v = t - FRIENDS, t - VIA
    cam = Cam(fr, 0, 0, 1.22 - .20 * out(u / .22) + .1 * u, 4 - 6 * out(u / .25))
    cam.put(rays((1, .62, .10), YL), 540, 760, 1, 30 * u, z=.7)
    if v < 0:
        crowd(cam, t, u + .03, False)
        cam.put(word("friends", "marker", 262, CR, 14, RD), 540, 1590, .98 + .7 * (1 - out(u / .09)), -6, -.25)
        return
    crowd(cam, t, 1, True)
    e = back((v + .03) / .13, 1.5)
    hat = photo("hat")
    cam.put(hat, 540, 1500 + 900 * (1 - e), 1.12, 180 + 6 * math.sin(v * 40) * (1 - clamp(v / .24)), -.1)
    cam.put(word("via", "abril", 430, INK, 14, CR), 540, 420, 1 + .7 * (1 - out(v / .08)), -5, -.2)


# ---------------------------------------------------------------------------- the card
CW, CH = 1000, 1400
SUIT = {"heart": RD, "spade": INK, "diamond": RD, "club": INK}


def suit(kind, s):
    S = 4
    m = Image.new("L", (s * S, s * S))
    d, n = ImageDraw.Draw(m), s * S
    if kind == "heart":
        d.ellipse((.04 * n, .06 * n, .53 * n, .55 * n), 255), d.ellipse((.47 * n, .06 * n, .96 * n, .55 * n), 255)
        d.polygon([(.075 * n, .42 * n), (.925 * n, .42 * n), (.5 * n, .97 * n)], 255)
    elif kind == "diamond":
        d.polygon([(.5 * n, .02 * n), (.88 * n, .5 * n), (.5 * n, .98 * n), (.12 * n, .5 * n)], 255)
    else:
        if kind == "spade":
            d.ellipse((.05 * n, .36 * n, .52 * n, .80 * n), 255), d.ellipse((.48 * n, .36 * n, .95 * n, .80 * n), 255)
            d.polygon([(.09 * n, .47 * n), (.91 * n, .47 * n), (.5 * n, .02 * n)], 255)
        else:
            for x, y in ((.5, .26), (.26, .58), (.74, .58)):
                d.ellipse(((x - .22) * n, (y - .22) * n, (x + .22) * n, (y + .22) * n), 255)
        d.polygon([(.5 * n, .5 * n), (.68 * n, .98 * n), (.32 * n, .98 * n)], 255)
    a = np.array(m.resize((s, s), Image.LANCZOS), F4) / 255
    return np.dstack([np.array(SUIT[kind], F4) * a[..., None], a]).astype(F4)


def round_mask(w, h, r):
    m = Image.new("L", (w * 2, h * 2))
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), r * 2, 255)
    return np.array(m.resize((w, h), Image.LANCZOS), F4) / 255


@lru_cache(None)
def card(k, letter="K", kind="heart", style="duo", bg=YL):
    """A court card with him as the king, both ways up."""
    c = paper(CR, 30)[:CH, :CW].copy()
    iw, ih = 700, 1130
    x0, y0 = (CW - iw) // 2, (CH - ih) // 2
    pane = paper(bg, 31)[:ih, :iw].copy()
    sp, n = him(k, style, BUST, 1.02, 8)
    put_small(pane, sp, 330, 330, 1, n)
    cr = sticker(marker("crown", 330, 190, YL if bg != YL else RD), 7, INK)
    put_small(pane, cr, 375, 92, .8)
    flip = pane[::-1, ::-1]
    yy, xx = np.mgrid[0:ih, 0:iw].astype(F4)
    m = np.clip(((yy - ih / 2) + (xx - iw / 2) * .34) / 2 + .5, 0, 1)[..., None]     # the diagonal split of a court card
    pane = pane * (1 - m) + flip * m
    line = np.clip(5 - np.abs((yy - ih / 2) + (xx - iw / 2) * .34), 0, 1)[..., None]
    pane = pane * (1 - line) + np.array((*INK, 1), F4) * line
    c[y0 - 6:y0 + ih + 6, x0 - 6:x0 + iw + 6] = (*INK, 1)
    c[y0:y0 + ih, x0:x0 + iw] = pane
    for a in (0, 1):
        g = glyphs(letter, "abril", 170, SUIT[kind], .02)
        put_small(c, g, 76, 128, min(1, 120 / g.shape[1]))
        put_small(c, suit(kind, 104), 76, 270, 1)
        c = c[::-1, ::-1].copy()
    a = round_mask(CW, CH, 52)[..., None]
    c[..., 3] = 1
    return (c * a).astype(F4)


@lru_cache(None)
def card_back():
    c = paper(CR, 33)[:CH, :CW].copy()
    y, x = np.mgrid[0:CH, 0:CW].astype(F4)
    p = np.minimum(np.abs(((x + y) / 62) % 1 - .5), np.abs(((x - y) / 62) % 1 - .5))
    pat = ramp(np.clip((p - .13) * 12, 0, 1), CR, OR)
    c[60:-60, 60:-60, :3] = pat[60:-60, 60:-60]
    return (c * round_mask(CW, CH, 52)[..., None]).astype(F4)


def s_magic(fr, t):
    u = t - MAGIC
    cam = Cam(fr, 0, 0, 1.12 - .1 * out(u / .2), 0)
    cam.put(rays(INK, (.13, .09, .20), 22), 540, 1100, 1, -60 * u, z=.6)
    fw = fireworks()
    cam.put(fw, 540, 900, 1.5 + 1.8 * out(u / .3), 10, .4, op=1)
    fly = [("dove", -390, -480, .8, -20), ("rabbit", 380, -330, .75, 16), ("dove", 370, -800, .55, 30), ("teddy", -400, -20, .5, -25),
           ("balloons", -330, -860, .6, 8), ("puppy", 410, 180, .5, 12)]
    for i, (nm, x, y, s, r) in enumerate(fly):
        k = out((u + .03 - i * .012) / .24, 3)
        cam.put(photo(nm), 540 + x * k, 1330 + (y - 60) * k, s * (.1 + k), r * 3 * (1 - k) + r, .1 * (i % 3))
    letters(cam, "MAGIC", 11, 270, (150, 350, 540, 715, 900), 330, t + .04, MAGIC, .02, -.05)
    cam.put(photo("hat"), 540, 1500 + 700 * smooth((u - .12) / .16), 1.12, 180, -.1)
    # the card leaves the hat, spinning, and stops flat against the lens
    e = smooth(u / (PULL - MAGIC))
    ang = (1 - e) * 540
    c = math.cos(math.radians(ang))
    tex = card(STAR_K) if c > 0 else card_back()
    s = .16 + .84 * e ** 1.7
    put(fr, tex, 540, 1330 - 370 * out(e, 2), s * max(.03, abs(c)), 14 * (1 - e), sy=s, shade=.6 + .4 * abs(c))


@lru_cache(None)
def fireworks():
    im = np.array(Image.open(os.path.join(HERE, "photos", "fireworks.jpg")).convert("RGB"), F4) / 255
    g = np.clip(im.max(2) * 1.25 - .12, 0, 1)
    return np.dstack([ramp(g, INK, OR, YL, CR) * g[..., None], g * 0]).astype(F4)          # alpha 0 = adds light


# ---------------------------------------------------------------------------- thousands of cards = his face
STAR_K = 82
GC, GR = 92, 124                        # grid: columns, rows
RATIO = CH / CW
S1 = 24.5                               # card width on screen once the face reads
STAR = (45, 52)                         # the card we start on
CENTRE = (46.0, 62.0)
CELLN = 8                               # target pixels per card


@lru_cache(None)
def atlas():
    """Eight designs side by side, as a mip chain."""
    ks = [(STAR_K, "K", "heart", "duo", YL), (8, "J", "spade", "bw", OR), (24, "Q", "diamond", "dots", CR), (60, "K", "club", "orange", CR),
          (70, "A", "heart", "bw", YL), (90, "J", "diamond", "duo", CR), (110, "Q", "spade", "dots", OR), (118, "K", "spade", "bw", CR)]
    full = [card(*k)[..., :3] for k in ks]
    lv = []
    for w in (1000, 500, 250, 125, 62, 32, 20):
        h = round(w * RATIO)
        lv.append((w, h, np.hstack([cv2.resize(f, (w, h), interpolation=cv2.INTER_AREA) for f in full])))
    return lv


R_ = np.random.RandomState(5)
VAR = R_.randint(0, 8, (GR, GC)).astype(F4)
VAR[STAR[1], STAR[0]] = 0
WOB = R_.rand(GR, GC).astype(F4)
_gy, _gx = np.mgrid[0:GR, 0:GC].astype(F4)
DSTAR = np.hypot(_gx - STAR[0], (_gy - STAR[1]) * RATIO)
FACE_S = 1.50                           # his size on the wall (screen px per footage px)


@lru_cache(3)
def wall(k):
    """The picture the cards make: per card, and a finer version that keeps eyes and mouth legible."""
    q = CELLN / S1                      # target px per screen px
    w, h = GC * CELLN, round(GR * CELLN * RATIO)
    g, a, rgb = grey(k)
    nx, ny = NOSE[k][:2]
    s = FACE_S * q
    M = np.array([[s, 0, w / 2 - s * nx - 78 * q], [0, s, h / 2 - s * ny - 150 * q]])
    small = lambda im: cv2.warpAffine(cv2.GaussianBlur(im, (0, 0), .8), M, (w, h), flags=cv2.INTER_AREA)
    g, a = small(g), np.clip(small(a), 0, 1)[..., None]
    g = np.clip((g - .47) * 1.45 + .52, 0, 1)
    y, x = np.mgrid[0:h, 0:w].astype(F4)
    d = np.hypot(x - w / 2, y - h * .42) / h
    bg = ramp(np.clip(1.05 - d * 2.2, 0, 1), (.03, .035, .09), (.05, .07, .25), (.09, .15, .62))
    him_ = ramp(g, (.05, .02, .03), (.42, .07, .03), (.95, .32, .05), (1.25, .75, .28), (1.4, 1.28, 1.02))
    im = (bg * (1 - a) + him_ * a).astype(F4)
    return cv2.resize(im, (GC, GR), interpolation=cv2.INTER_AREA), im


def wall_h(cx, cy, S, yaw=0., pitch=0., roll=0., px=540., py=960., dist=1700.):
    """Card coordinates (column, row) -> screen."""
    a, b, c = (math.radians(v) for v in (yaw, pitch, roll))
    Ry = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
    Rx = np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]])
    Rz = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    R = Rz @ Rx @ Ry
    M = np.column_stack([R[:, 0] * S, R[:, 1] * S * RATIO, [0, 0, dist]])
    return np.array([[dist, 0, px], [0, dist, py], [0, 0, 1.]]) @ M @ np.array([[1, 0, -cx], [0, 1, -cy], [0, 0, 1.]])


YX = np.mgrid[0:H, 0:W].astype(F4)


def draw_wall(M, S, k, form, ang):
    """form: 0 plain cards, 1 tinted into the picture. ang: how far each card has turned (radians)."""
    I = np.linalg.inv(M)
    I = I / I[2, 2]
    y, x = YX
    d = I[2, 0] * x + I[2, 1] * y + 1
    u = ((I[0, 0] * x + I[0, 1] * y + I[0, 2]) / d).astype(F4)
    v = ((I[1, 0] * x + I[1, 1] * y + I[1, 2]) / d).astype(F4)
    c, r = np.floor(u), np.floor(v)
    fu, fv = u - c, v - r
    ins = (c >= 0) & (c < GC) & (r >= 0) & (r < GR)
    ci, ri = np.clip(c, 0, GC - 1).astype(np.int32), np.clip(r, 0, GR - 1).astype(np.int32)
    co = np.abs(np.cos(ang))[ri, ci].astype(F4)
    m = .012 + .02 * min(1, 60 / S)                                 # gap between cards
    fu = (.5 + (fu - .5) / np.maximum(co, .04) / (1 - 2 * m)).astype(F4)
    fv = (.5 + (fv - .5) / (1 - 2 * m * .7)).astype(F4)
    on = ins & (np.abs(fu - .5) < .5) & (np.abs(fv - .5) < .5)
    w, h, at = next((l for l in reversed(atlas()) if l[0] >= S * .95), atlas()[0])
    mx = VAR[ri, ci] * w + np.clip(fu * w - .5, 0, w - 1)
    tile = cv2.remap(at, mx.astype(F4), np.clip(fv * h - .5, 0, h - 1).astype(F4), cv2.INTER_LINEAR)
    cell, fine = wall(k)
    f = form[ri, ci][..., None].astype(F4)
    det = cv2.remap(fine, u * CELLN - .5, v * CELLN * RATIO - .5, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    tint = (.5 * cell[ri, ci] + .5 * det) * (.92 + .16 * WOB[ri, ci][..., None])
    lit = tile * (1 - f) + (tile * .95 + .16) * tint * f
    lit *= (.55 + .45 * co + .5 * np.clip(.5 - np.abs(co - .55), 0, .5))[..., None]
    return np.where(on[..., None], lit, np.array((.02, .018, .03), F4))


def wall_cam(t):
    x = clamp((t - PULL) / (FORMED - PULL))
    e = .25 * x + .75 * smooth(x) if x < 1 else 1.
    e = 1 - (1 - e) ** 1.25
    S = math.exp(math.log(CW) + (math.log(S1) - math.log(CW)) * e)
    k = (1 / S - 1 / CW) / (1 / S1 - 1 / CW)
    a = max(0, t - FORMED)
    S *= 1 + .075 * a
    if t > MEMO:                                                    # punch on the word
        S *= 1 + .07 * math.exp(-(t - MEMO) * 9) * min(1, (t - MEMO) / .03)
    b = math.sin(math.pi * x)
    cx = STAR[0] + .5 + (CENTRE[0] - STAR[0] - .5) * k
    cy = STAR[1] + .5 + (CENTRE[1] - STAR[1] - .5) * k
    sway = min(1, a / .3)
    return wall_h(cx, cy, S, -26 * b * x + 5 * math.sin(a * 2.2) * sway, 20 * b * x, 24 * b * x), S


def wall_state(t):
    # they turn over one after another from the first card outward, and the picture appears
    p = np.clip((t - 2.70 - DSTAR * .0052 - WOB * .05) / .16, 0, 1)
    ang = p * math.pi
    form = (p > .5).astype(F4)
    if t > MEMO:                                                    # a ring runs through the wall on MEMORABLE
        d = (t - MEMO) * 150 - np.hypot(_gx - 46, (_gy - 72) * RATIO)
        ang = ang + math.pi * np.clip(d / 9, 0, 1)
    return form, ang


MX = [118 + i * 105.5 for i in range(9)]


def title(fr, t, blow=0.):
    cam = Cam(fr, 10 * math.sin(t * 2), 0, 1 + .05 * (t - BE), 0)
    u = t - BE
    if u >= 0 and not blow:
        cam.put(word("be", "marker", 250, CR, 14, INK), 540, 1330, 1 + .6 * (1 - out(u / .09)), -6, -.05)
    for i, ch in enumerate("MEMORABLE"):
        u = t - MEMO - i * .026
        if u < 0:
            continue
        k = out(u / .11, 3)
        r = np.random.RandomState(i + 3)
        x, y = MX[i], 1545 + (-1) ** i * 16
        if blow:
            q = 1 + 5 * blow ** 2
            x, y = 540 + (x - 540) * q, 1200 + (y - 1200) * q
            cam.put(letter_card(ch, i), x, y, .62 * q, r.uniform(-300, 300) * blow, 0)
        else:
            cam.put(letter_card(ch, i), x, y, .62 * (1 + 2.2 * (1 - k)), r.uniform(-5, 5) + 40 * (1 - k) + jit(t, i, 1), 0, op=min(1, u / .03 + .4))


@lru_cache(None)
def letter_card(ch, i):
    w, h = 176, 290
    bg, fg = [(CR, INK), (YL, INK), (CR, RD), (OR, CR)][i % 4]
    c = paper(bg, 50 + i)[:h, :w].copy()
    g = glyphs(ch, "anton", 236, fg, .02)
    put_small(c, g, w / 2, h / 2, min(1, 150 / g.shape[1]))
    s = suit(["heart", "spade", "diamond", "club"][i % 4], 26)
    put_small(c, s, 23, 26, 1)
    c[..., 3] = 1
    return shadow(c * round_mask(w, h, 18)[..., None], 9, 6, 12, .6)


def s_wall(fr, t):
    M, S = wall_cam(t)
    form, ang = wall_state(t)
    fr[:] = draw_wall(M, S, foot(t), form, ang)
    if t >= BE - .02:
        title(fr, t)


# ---------------------------------------------------------------------------- and the wall blows apart
def s_boom(fr, t):
    u = t - BOOM
    # underneath: the opening again, so the end runs straight into the first frame
    cam = Cam(fr, 0, 0, 1.0, -3)
    s = out((u - .22) / (DUR - BOOM - .22), 2)
    strip_scene(cam, 0, 179 + 2100 * (1 - s))
    M, S = wall_cam(BOOM)
    M = np.array(M)
    cell, fine = wall(foot(BOOM))
    fine = cv2.resize(fine, (GC * CELLN, GR * 11), interpolation=cv2.INTER_AREA)
    r = np.random.RandomState(8)
    n = GR * GC
    sp, rx, rz, dl = r.rand(n), r.uniform(-9, 9, n), r.uniform(-5, 5, n), r.rand(n)
    p = M @ np.vstack([_gx.ravel() + .5, _gy.ravel() + .5, np.ones(n)])
    x, y = p[0] / p[2] - 540, p[1] / p[2] - 960
    ok = np.flatnonzero((np.abs(x) < 640) & (np.abs(y) < 1060))
    rad = np.hypot(x, y - 240) / 1000
    v = np.clip(u - rad * .10, 0, None)                             # shock front spreads from the title
    z = 1700 - (1900 + 5600 * sp ** 1.6) * v * (1 + 1.2 * v)
    dr = 1 + (.3 + 1.0 * dl) * v
    w, h, at = atlas()[4]
    tiles = [at[:, i * w:(i + 1) * w].copy() for i in range(8)]
    bw, bh, bat = atlas()[2]                                        # sharper art for the ones near the lens
    bigs = [bat[:, i * bw:(i + 1) * bw].copy() for i in range(8)]
    var = VAR.ravel().astype(int)
    col = cell.reshape(-1, 3)
    for i in ok[np.argsort(-z[ok])]:
        if z[i] < 130:
            continue
        q = 1700 / z[i]
        X, Y = 540 + x[i] * dr[i] * q, 960 + (y[i] * dr[i] + 900 * v[i] ** 2) * q
        sc = S / w * q
        if abs(X - 540) > 540 + w * sc or abs(Y - 960) > 960 + h * sc or q > 14:
            continue
        co = math.cos(rx[i] * v[i] * 1.7)
        f = min(1, v[i] * 3.2)                                      # from a pixel of his face back to a plain card
        tl, k = tiles[var[i]], 1.
        if v[i] < .10:
            gy, gx = divmod(i, GC)
            pic = cv2.resize(fine[gy * 11:gy * 11 + 11, gx * CELLN:gx * CELLN + CELLN], (w, h), interpolation=cv2.INTER_LINEAR)
            tl = (tl * .95 + .16) * (.5 * pic + .5 * col[i]) * (1 - f) + tl * f
            tint = 1.
        else:
            tint = (1 - f) * col[i] * 1.05 + f * (.6 + .4 * abs(co))
            if sc > 1.2:
                tl, k = bigs[var[i]], w / bw
        block(fr, tl, X, Y, sc * k * max(.06, abs(co)), sc * k, rz[i] * v[i], tint)
    title(fr, t, clamp(u / .5) + 1e-3 if u > .10 else 0) if u < .5 else None


def block(fr, tile, x, y, sx, sy, a, tint):
    """Small, fast card blit."""
    h, w = tile.shape[:2]
    c, s = math.cos(a), math.sin(a)
    ex, ey = (abs(c) * sx * w + abs(s) * sy * h) / 2 + 1, (abs(s) * sx * w + abs(c) * sy * h) / 2 + 1
    x0, y0, x1, y1 = max(0, int(x - ex)), max(0, int(y - ey)), min(W, int(x + ex) + 1), min(H, int(y + ey) + 1)
    if x1 <= x0 or y1 <= y0:
        return
    M = np.array([[c * sx, -s * sy, x - x0 - (c * sx * w - s * sy * h) / 2], [s * sx, c * sy, y - y0 - (s * sx * w + c * sy * h) / 2]])
    big = max(sx, sy) > 1.4
    r = cv2.warpAffine(tile, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR)
    m = cv2.warpAffine(ONES[(h, w)], M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR)[..., None]
    roi = fr[y0:y1, x0:x1]
    roi *= 1 - m
    roi += r * np.asarray(tint, F4)


ONES = {(round(w * RATIO), w): np.ones((round(w * RATIO), w), F4) for w in (62, 250)}

# ---------------------------------------------------------------------------- the cut
SCENES = [(MY, s_my, 5), (WHOLE, s_whole, 7), (LIFE, s_life, 7), (WAS, s_was, 6), (TRYING, s_film, 9), (FRIENDS, s_friends, 6), (MAGIC, s_magic, 8),
          (PULL, s_wall, 22), (BOOM, s_boom, 7)]


@lru_cache(None)
def vignette():
    y, x = np.mgrid[0:H, 0:W].astype(F4)
    return (1 - .30 * np.clip(np.hypot((x - 540) / 760, (y - 960) / 1250) - .45, 0, 1) ** 1.5)[..., None]


def render(i):
    t = i / FPS
    j = max(k for k, s in enumerate(SCENES) if round(s[0] * FPS) <= i)
    fn, n = SCENES[j][1:]
    if fn is s_wall and FORMED + .06 < t:
        n = 4 if MEMO - .02 < t < MEMO + .4 else 2
    lo = SCENES[j][0]
    acc = np.zeros((H, W, 3), F4)
    for s in range(n):
        ts = t + (.55 / FPS) * ((s + .5) / n)
        fr = np.zeros((H, W, 3), F4)
        fn(fr, max(ts, lo))
        acc += np.clip(fr, 0, 1.6)
    acc /= n
    u = t - MEMO
    if 0 <= u < .16:
        acc += np.array((.42, .26, .10), F4) * (1 - u / .16) ** 2
    if 0 <= t - MAGIC < .07:
        acc += .45 * (1 - (t - MAGIC) / .07)
    sm = cv2.resize(np.clip(acc - .82, 0, None), (W // 8, H // 8), interpolation=cv2.INTER_AREA)
    acc += cv2.resize(cv2.GaussianBlur(sm, (0, 0), 5), (W, H)) * .5
    g = np.random.RandomState(i).normal(0, .016, (H // 2, W // 2, 1)).astype(F4)      # print grain
    acc += cv2.resize(g, (W, H))[..., None]
    return (np.clip(acc * vignette(), 0, 1) * 255 + .5).astype(np.uint8)


def work(frames, folder):
    """Render frames to PNG, skipping the ones already there, so an interrupted run can be picked up again."""
    for i in frames:
        f = os.path.join(folder, f"c_{i:03d}.png")
        if not os.path.exists(f):
            cv2.imwrite(f + ".tmp.png", render(i)[..., ::-1], [cv2.IMWRITE_PNG_COMPRESSION, 1])
            os.replace(f + ".tmp.png", f)


def warm():
    """Build shared sprites before forking."""
    atlas(), card_back(), fireworks(), vignette()
    for n in ("bike", "teddy", "cake", "bag", "pad", "trophy", "balloons", "puppy", "hat", "dove", "rabbit"):
        photo(n)
    rays(OR, (1, .47, .12)), rays((1, .62, .10), YL), rays(INK, (.13, .09, .20), 22)
    for c, s in ((OR, 1), (CR, 3), ((.90, .89, .86), 6), (INK, 14)):
        paper(c, s)
    cv2.setNumThreads(1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(HERE, "output", "friends_collage.mp4"))
    ap.add_argument("--stills", help="only these times, as PNGs in --dir")
    ap.add_argument("--dir", help="folder for the frames (default: next to --out); delete it to render afresh")
    a = ap.parse_args()
    folder = a.dir or os.path.splitext(a.out)[0] + "_frames"
    os.makedirs(folder, exist_ok=True)
    fs = [round(float(x) * FPS) for x in a.stills.split(",")] if a.stills else list(range(NF))
    warm()
    n = min(4, os.cpu_count())
    ps = [Process(target=work, args=(fs[k::n], folder)) for k in range(n)]
    for p in ps:
        p.start()
    for p in ps:
        p.join()
    if any(p.exitcode for p in ps):
        raise SystemExit("a worker stopped early; run again to finish the missing frames")
    if not a.stills:
        off = 451.0
        fc = "".join(f"[1:a]atrim={x - off}:{x - off + n / FPS},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={n / FPS - .03}:d=0.03,"
                     f"adelay={round(o / FPS * 1000)}:all=1[a{k}];" for k, ((x, n), (_, _, o)) in enumerate(zip(AUDIO, SEG)))
        fc += "[a0][a1][a2]amix=inputs=3:normalize=0,volume=4dB,alimiter=limit=0.84:level=0,apad[a]"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-r", str(FPS), "-i", os.path.join(folder, "c_%03d.png"),
                              "-i", os.path.join(CACHE, "voice.wav"), "-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-t", str(DUR), "-c:a", "aac",
                              "-b:a", "256k", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", a.out], check=True)


if __name__ == "__main__":
    main()
