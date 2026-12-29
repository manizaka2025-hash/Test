#!/usr/bin/env python3
"""
"MY WHOLE LIFE WAS TRYING TO MAKE FRIENDS": kinetic vertical edit of a talking-head clip.

The speaker is cut out of his background, rim-lit, and placed in a 3D scene: PNGs burst out
from behind him, captions hang in front, and the camera whips between them. Objects are real
photo cutouts (photos/, credits in photos/CREDITS.txt); everything is graded orange.

    python3 friends_kinetic.py --clip clip.mp4 --offset 451 --rvm rvm_resnet50_fp32.onnx --face face_landmark.tflite
    python3 friends_kinetic.py                      # no clip: grey stand-in, silent

--offset   where the supplied file starts in the original video, in seconds. If the file is
           already trimmed to the line, pass the second at which it was cut.
--rvm      RobustVideoMatting model:
           github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_resnet50_fp32.onnx
--face     MediaPipe face mesh: face_landmark.tflite from the mediapipe 0.10.21 wheel (needs ai-edge-litert).
           The camera is pinned to his nose; PNGs, captions and the big word are parented to it.
Speech is aligned with faster-whisper when it is installed; otherwise the YouTube caption
times below are used.
"""
import argparse
import math
import os
import re
import subprocess
from functools import lru_cache
from multiprocessing import Pool

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import dimensions_kinetic as K
from dimensions_kinetic import C, D, FPS, H, R, W

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "output", "friends_cache")

# ----------------------------------------------------------------------------
# WORDS: start time in the original video (s). "uh" is cut out.
# ----------------------------------------------------------------------------
SAID = [("my", 453.86), ("whole", 454.01), ("life", 454.33), ("was", 454.62), ("trying", 456.10),
        ("to", 456.30), ("make", 456.42), ("friends", 456.57), ("via", 456.86), ("magic", 457.25),
        ("and", 458.01), ("be", 458.25), ("memorable", 458.50), ("and", 459.50), ("at", 459.65),
        ("least", 459.77), ("not", 460.06), ("feel", 460.25), ("awkward", 460.45), ("in", 460.81),
        ("a", 460.94), ("room", 461.13)]
KEEP = [(453.72, 455.12), (456.00, 461.62)]     # source ranges that stay in the cut
TAIL = 0.65                                     # hold on the last picture


def out_time(src):
    t = 0
    for a, b in KEEP:
        if src <= b:
            return t + max(0, src - a)
        t += b - a
    return t


DUR = sum(b - a for a, b in KEEP) + TAIL
NF = round(DUR * FPS)


HEAD_Y, FOOT_Y = 590, 1945      # where the top of his head and the bottom of the clip sit
PIN = np.array([490., 850.])    # the pixel his nose is locked to
NULL = np.array([486., 900.])   # PNG and caption positions are written relative to this point = his nose


def load_track():
    """Nose x, y (scene px) and head tilt (degrees) for every frame, smoothed inside each source range."""
    f = os.path.join(CACHE, "nose.npy")
    if not os.path.exists(f):
        return np.tile([500., 900., 0], (NF, 1)), NF
    a = np.load(f)
    hx, hy, hh = np.load(os.path.join(CACHE, "meta.npz"))["head"]
    s = (FOOT_Y - HEAD_Y) / (hh - hy)
    a = np.column_stack([540 + (a[:, 0] - hx) * s, HEAD_Y + (a[:, 1] - hy) * s, a[:, 2]])
    cut = round((KEEP[0][1] - KEEP[0][0]) * FPS)
    jump = [i for i in range(1, len(a)) if i != cut and np.hypot(*(a[i, :2] - a[i - 1, :2])) > 24]
    if jump:                                                # the source cut to somebody else: hold the last good frame
        a[jump[0] - 2:] = a[jump[0] - 3]
    for lo, hi in ((0, cut), (cut, len(a))):
        g = cv2.copyMakeBorder(a[lo:hi], 6, 6, 0, 0, cv2.BORDER_REPLICATE)
        a[lo:hi] = cv2.GaussianBlur(g, (1, 13), sigmaX=.01, sigmaY=1.1)[6:-6]
    a[:, 2] -= np.median(a[:, 2])
    return a, cut


TRACK, JUMP = load_track()


def nose(t):
    f = t * FPS
    lo, hi = (0, JUMP - 1) if f < JUMP - .5 else (min(JUMP, len(TRACK) - 1), len(TRACK) - 1)    # never blend across the jump cut
    f = min(max(f, lo), hi)
    i = int(f)
    return TRACK[i] + (TRACK[min(i + 1, hi)] - TRACK[i]) * (f - i)


def link(O, t):
    """Parent a scene point to the nose: it takes on his position and head tilt."""
    n = nose(t)
    O = np.array(O, float)
    O[:2] = n[:2] + K.rot(0, 0, n[2])[:2, :2] @ (O[:2] - NULL)
    return O, n[2]


def times():
    f = os.path.join(CACHE, "words.txt")
    src = [float(x) for x in open(f)] if os.path.exists(f) else [t for _, t in SAID]
    return [out_time(s) for s in src]


T = times()
tLIFE, tFRIENDS, tMAGIC, tMEMO, tNOROOM, tAWK, tROOM = (T[i] for i in (1, 7, 9, 12, 13, 18, 21))

# ----------------------------------------------------------------------------
# CAPTIONS (rows as in dimensions_kinetic) and CAMERA, both hung on the spoken words
# ----------------------------------------------------------------------------
CUT = tNOROOM - 0.10
b1, b2, b3 = T[4] - 0.10, tMAGIC - 0.27, T[10] - 0.12      # phrase boundaries
K.CLUSTERS = [
    C(T[0], 0, b1, b2, 110, 1190, 230, -5, 11, R("my *whole*", 96, 165), R("*life* was", 96, 205, 20)),
    C(T[4], 0, b2, b2 + .55, 430, 1200, 240, 5, -11, R("trying to make", 78), R("*friends*", 96, 190)),
    C(T[8], 0, b3, b3 + .5, 200, 1200, 260, -5, 9, R("via", 110, None, 20), R("*magic*", 96, 225)),
    C(T[10], 0, CUT, CUT, 330, 1330, 240, 3, -6, R("and be", 130)),
    C(T[13], 0, tAWK + .1, tROOM + .2, 95, 420, 160, -5, 11, R("and at least", 92), R("not feel", 120, None, 10)),
    C(tAWK, 0, DUR, DUR + 1, 130, 690, 240, 3, -5, R("*awkward*", 92, 178)),
    C(T[19], 0, DUR, DUR + 1, 560, 850, 200, 3, -9, R("in a room", 96)),
]
K.YELLOW, K.WHITE = (255, 184, 26), (255, 243, 224)
K.SHOTS = [
    # x, y only matter in the empty room: while he is on screen every move turns round his nose
    (0.00, 0.46, 0, 0, 1.26, 17, -5, 6, "cut", (0, 0, .36, -38, 12, -70)),
    (T[2] - .05, 0.42, 0, 0, 1.04, -22, 6, -8),
    (T[3] + .14, 0.60, 0, 0, 1.17, 18, -4, 6),
    (b1, 0.42, 0, 0, 1.06, -21, 6, -9),
    (b2, 0.38, 0, 0, 1.24, 20, -6, 10),
    (tMAGIC + .32, 0.65, 0, 0, 1.05, -16, 5, -6),
    (b3, 0.36, 0, 0, 1.00, 13, 7, 7),
    (tMEMO - .04, 0.40, 0, 0, 1.10, -13, -9, -6),
    (tMEMO + .50, 0.62, 0, 0, 1.04, 14, 4, 5),
    (CUT, 0.55, 470, 860, 1.14, 12, -3, 4, "cut", (540, 1290, 3.0, -30, 10, 46)),
    (tAWK - 0.10, 0.42, 560, 930, 1.02, -13, 4, -5),
    (tROOM + .15, 0.80, 540, 950, 1.04, 7, 2, 2),
]
_pose = K.cam_pose


def cam_pose(t):
    pose, n = cam_move(t), nose(t)
    pose[:2] = n[:2] if t < CUT else pose[:2] + n[:2] - nose(CUT)[:2]     # his head keeps driving the camera in the room
    return pose


def cam_move(t):
    """The engine's camera, plus a steadier fall at the start and a pull-back and overshoot in every whip."""
    k = max([i for i, s in enumerate(K.SHOTS) if s[0] <= t + 1e-6], default=0)
    s = K.SHOTS[k]
    x = D.clamp((t - s[0]) / s[1])
    if k == 0:
        a, b = np.array(s[9], float), np.array(s[2:8], float)
        a[2], b[2] = math.log(a[2]), math.log(b[2])
        return a + (b - a) * (1 - (1 - x) ** 1.8)
    pose = _pose(t)
    if len(s) == 8:
        prev = np.array(K.SHOTS[k - 1][2:8], float)
        way = np.array(s[2:8], float) - prev
        pose[2] -= .13 * math.sin(math.pi * x) ** 2                       # breathe out through the move
        u = t - s[0] - s[1] * .75
        if u > 0:                                                        # settle past the mark and back
            pose[3:] += way[3:] * .16 * math.exp(-u * 6) * math.sin(u * 11)
    return pose


K.cam_pose = cam_pose
K.CUTS = [CUT]


class View(K.View):
    """Camera whose pivot lands on PIN instead of the middle of the frame."""

    def __init__(self, t):
        super().__init__(t)
        self.t, self.off = t, PIN - (W / 2, H / 2) if t < CUT else np.zeros(2)

    def plane(self, O, U, V):
        return np.array([[1, 0, self.off[0]], [0, 1, self.off[1]], [0, 0, 1]]) @ super().plane(O, U, V)

    def point(self, p):
        x, y, d = super().point(p)
        return x + self.off[0], y + self.off[1], d


def sprite_plane(v, it, c):
    (x, y, _), tilt = link((c["x"], c["y"], 0), v.t)
    if v.t >= CUT:
        x, y, tilt = c["x"] + nose(v.t)[0] - nose(CUT)[0], c["y"] + nose(v.t)[1] - nose(CUT)[1], 0
    return _plane(v, it, dict(c, x=x, y=y, roll=c["roll"] + tilt))


_plane, K.sprite_plane, K.View = K.sprite_plane, sprite_plane, View
K.WORDS = K.layout()
for _w, _t in zip([w for w in K.WORDS], [t for i, t in enumerate(T) if i != 12]):
    _w["t"] = _t                                 # real speech times instead of an even spread
for _c in K.CLUSTERS:
    _c["t1"] = max(w["t"] for w in K.WORDS if K.CLUSTERS[w["c"]] is _c)
K.fit()

PUNCH = [(T[1], .05), (tFRIENDS, .09), (tMAGIC, .15), (tMEMO, .12), (tAWK, .08)]   # beat zooms


class Shot(View):
    """Camera plus a zoom punch and a short shake on the stressed words."""

    def __init__(self, t):
        super().__init__(t)
        z = 0
        for at, amt in PUNCH:
            u = t - at
            if u > 0:
                z += amt * math.exp(-u * 7) * min(1, u / 0.03)
                s = math.exp(-u * 10) * amt * 120
                self.R = K.rot(0, 0, s * .16 * math.sin(u * 85)) @ self.R      # shake turns round the nose, never off it
        self.depth /= 1 + z


# ----------------------------------------------------------------------------
# PNGS: name, in, out, from (x, y, z), to (x, y, z), size, tilt, spin while flying
# ----------------------------------------------------------------------------
BACK = (540, 1000, -120)       # behind his chest: everything launches from here


def P(name, a, b, to, size, tilt=0, spin=60, src=BACK, travel=0.50):
    return dict(name=name, a=a, b=b, src=src, to=to, size=size, tilt=tilt, spin=spin, d=travel)


PNGS = [
    # my whole life: a childhood
    P("teddy", T[1] - .04, b1 + .10, (170, 720, -160), 400, -12, -70),
    P("bike", T[1] + .06, b1 + .14, (905, 640, -230), 460, 10, 70),
    P("cake", T[2] - .02, b1 + .12, (800, 270, -330), 440, -5, -50),
    P("bag", T[2] + .08, b1 + .16, (260, 290, -300), 410, 9, 60),
    P("pad", T[3], b1 + .10, (930, 990, -110), 330, 14, 90),
    # friends
    P("hearthands", tFRIENDS - .14, b2 + .06, (540, 215, -260), 1010, 0, 6, (540, -700, -260), .40),
    P("puppy", T[6] - .02, b2 + .08, (170, 850, -130), 470, -5, -40),
    P("balloons", tFRIENDS - .02, b2 + .10, (925, 760, -200), 440, 8, 60),
    # magic: one hat, and everything that comes out of it
    P("hat", T[8] - .02, b3 + .10, (870, 620, -200), 430, 13, -50),
    P("rabbit", tMAGIC + .02, b3 + .14, (610, 300, -340), 440, -5, 40),
    P("dove", tMAGIC + .08, b3 + .12, (200, 290, -400), 430, -8, -40),
    P("cardfan", tMAGIC - .04, b3 + .04, (130, 790, -110), 560, -6, -30, (-700, 900, -110), .40),
    P("king", tMAGIC + .06, b3 + .08, (905, 200, -390), 300, 20, 420),
    P("joker", tMAGIC + .12, b3 + .06, (985, 980, -90), 260, 18, -460),
    P("king", tMAGIC + .03, tMAGIC + .46, (1500, 1500, 1050), 280, 60, 700, (850, 1350, -60), .44),
    P("joker", tMAGIC + .10, tMAGIC + .54, (-560, 1250, 1050), 280, -50, -700, (180, 1250, -60), .44),
    # memorable
    P("camera", T[11] - .05, CUT, (165, 960, -100), 390, -12, -80),
    P("trophy", tMEMO + .05, CUT, (910, 930, -120), 430, 10, 80),
    # awkward: he's gone; one chair, and everybody looking at it
    P("chair", CUT - .2, DUR + 1, (540, 1270, 0), 560, 0, 0, (540, 1270, 0), .01),
    P("owl1", tAWK - .02, DUR + 1, (185, 1180, -200), 470, 0, 0, (185, 1850, -200), .32),
    P("owl2", tAWK + .08, DUR + 1, (895, 1180, -200), 470, 0, 0, (895, 1850, -200), .32),
    P("owl3", tROOM - .12, DUR + 1, (190, 1650, 180), 500, 4, 0, (-500, 1800, 180), .34),
    P("owl4", tROOM + .02, DUR + 1, (900, 1640, 180), 500, -3, 0, (1650, 1800, 180), .34),
]

# the hook: (name, moment it passes the lens, offset from the lens, size, tilt, spin)
FLY = []
for _n, _t, _x, _y, _s, _a, _w in [("king", .07, -420, -560, 420, 30, 120), ("balloons", .11, 520, -460, 600, 0, 30),
                                   ("teddy", .16, -480, 330, 560, -14, 40), ("camera", .20, 440, 480, 540, 15, -50),
                                   ("hat", .24, -400, -440, 540, -20, 50), ("joker", .28, 420, -240, 340, 30, -120),
                                   ("trophy", .32, -390, 400, 440, 12, 50), ("dove", .36, 400, -420, 460, 0, -30),
                                   ("king", .39, 360, 380, 300, -25, 120), ("cake", .42, -360, -420, 420, 8, 30)]:
    _v = View(_t)
    FLY.append((_n, _v.T + _v.R.T @ np.array([_x, _y, _v.depth]), _s, _a, _w))


def orange(rgb, mix=.86):
    """The grade: brightness mapped from burnt brown through orange to warm cream."""
    lum = rgb @ np.array([.34, .54, .12], np.float32)
    at = [0, .12, .3, .5, .72, .9, 1]
    ramp = ([.030, .18, .50, .86, 1.0, 1.0, 1.0], [.012, .060, .185, .400, .66, .86, .94], [.006, .012, .026, .070, .27, .60, .76])
    g = np.dstack([np.interp(lum, at, c) for c in ramp]).astype(np.float32)
    return g * mix + rgb * (1 - mix)


FADE = {"teddy": "bottom", "owl1": "bottom", "owl2": "bottom", "owl3": "bottom", "hearthands": "top", "cardfan": "left"}


@lru_cache(None)
def png(name):
    """Photo cutout, graded; premultiplied float RGBA with a soft shadow and padding."""
    im = Image.open(os.path.join(HERE, "photos", name + ".webp")).convert("RGBA")
    im.thumbnail((620, 620) if name != "hearthands" else (900, 900), Image.LANCZOS)
    a = np.asarray(im, np.float32) / 255
    h, w = a.shape[:2]
    al = a[..., 3].copy()
    if name in FADE:                        # the photo was cropped on this side: melt it away
        ramp = {"bottom": (1 - np.linspace(0, 1, h)[:, None]) / .16, "top": np.linspace(0, 1, h)[:, None] / .12,
                "left": np.linspace(0, 1, w)[None] / .12}[FADE[name]]
        al *= np.clip(ramp, 0, 1)
    rgb = a[..., :3] ** {"hat": .68, "bike": .55, "bag": .60, "chair": 1.5}.get(name, .88)      # lift the dark ones
    a = np.dstack([orange(rgb) * al[..., None], al]).astype(np.float32)
    m = 70
    a = cv2.copyMakeBorder(a, m, m, m, m, cv2.BORDER_CONSTANT)
    sh = cv2.GaussianBlur(np.roll(a[..., 3], (16, 8), (0, 1)), (0, 0), 18) * 0.6
    a[..., 3] = a[..., 3] + sh * (1 - a[..., 3])
    return a, max(im.size)


def draw_fly(fr, v, t):
    for name, pos, size, tilt, spin in FLY:
        tex, side = png(name)
        h, w = tex.shape[:2]
        r = v.R.T @ K.rot(0, 0, tilt + spin * t)            # faces the lens while it tumbles
        s = size / side
        U, V = r[:, 0] * s, r[:, 1] * s
        d = v.depth - (v.R @ (pos - v.T))[2]                 # distance in front of the lens
        layer(fr, v, tex, pos - U * w / 2 - V * h / 2, U, V, D.clamp((d - 200) / 200))


def back_out(x):
    x = D.clamp(x) - 1
    return 1 + 2.4 * x ** 3 + 1.4 * x * x


def draw_png(fr, v, p, t):
    u = (t - p["a"]) / p["d"]
    if u <= 0 or t >= p["b"] + 0.24:
        return
    e = back_out(u) if p["to"][2] < 900 else D.clamp(u) ** 1.5
    pos = np.array(p["src"], float) * (1 - e) + np.array(p["to"], float) * e
    k = 1 if p["d"] < .05 else D.clamp(0.15 + 1.0 * min(1, u * 1.6))
    ang = p["tilt"] + p["spin"] * (1 - e)
    if p["d"] > .05:                                  # float, then get flung outwards on the way out
        ph = p["to"][0] * .01
        pos[1] += 10 * math.sin(t * 2.6 + ph)
        ang += 3 * math.sin(t * 2.1 + ph)
        o = D.clamp((t - p["b"]) / 0.24)
        away = pos[:2] - np.array([540, 900])
        pos[:2] += away * o * o * 2.2
        pos[2] += 500 * o * o
        ang += 60 * o * o * np.sign(p["spin"] or 1)
    if t < CUT:
        pos, tilt = link(pos, t)
        ang += tilt
    tex, side = png(p["name"])
    h, w = tex.shape[:2]
    s = p["size"] * k / side
    r = K.rot(18 * (1 - min(1, e)) * np.sign(p["spin"] or 1), 0, ang)
    U, V = r[:, 0] * s, r[:, 1] * s
    layer(fr, v, tex, pos - U * w / 2 - V * h / 2, U, V, min(1, max(0, u) * 6))


def layer(fr, v, tex, O, U, V, op=1.0, add=False):
    """Composite a premultiplied RGBA (0-1), or an additive RGB, plane into the frame."""
    h, w = tex.shape[:2]
    M = v.plane(O, U, V)
    q = M @ np.array([[0, w, w, 0], [0, 0, h, h], [1, 1, 1, 1]], float)
    if q[2].min() < 160:
        return
    q = q[:2] / q[2]
    x0, y0 = np.floor(np.clip(q.min(1), 0, (W, H))).astype(int)
    x1, y1 = np.ceil(np.clip(q.max(1), 0, (W, H))).astype(int)
    if x1 - x0 < 2 or y1 - y0 < 2:
        return
    S = np.array([[1, 0, -x0], [0, 1, -y0], [0, 0, 1.0]])
    sp = cv2.warpPerspective(tex, S @ M, (int(x1 - x0), int(y1 - y0)), flags=cv2.INTER_LINEAR)
    roi = fr[y0:y1, x0:x1]
    if add:
        roi += sp * op * 255
    else:
        sp = sp * op
        roi *= 1 - sp[..., 3:]
        roi += sp[..., :3] * 255


# ----------------------------------------------------------------------------
# SPEAKER: matte, rim light, background plate
# ----------------------------------------------------------------------------
def prepare(clip, offset, rvm):
    """Align the words, cut the clip, matte every frame, and cache the result."""
    import onnxruntime as ort
    os.makedirs(CACHE, exist_ok=True)
    wav = os.path.join(CACHE, "voice.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", clip, "-vn", "-ac", "1", "-ar", "48000", wav], check=True)
    with open(os.path.join(CACHE, "offset.txt"), "w") as f:
        f.write(str(offset))
    align(wav, offset)
    info = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height",
                           "-of", "csv=p=0", clip], capture_output=True, text=True, check=True).stdout
    sw, sh = (int(x) for x in re.findall(r"\d+", info)[:2])
    h = min(sh, 1600) // 2 * 2
    w = int(sw * h / sh) // 2 * 2
    frames = []
    for a, b in KEEP:
        cmd = ["ffmpeg", "-loglevel", "error", "-ss", f"{a - offset}", "-i", clip, "-t", f"{b - a}",
               "-vf", f"fps={FPS},scale={w}:{h}:flags=lanczos", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
        raw = subprocess.run(cmd, capture_output=True, check=True).stdout
        frames.append(np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3))
    frames = np.concatenate(frames)
    net = ort.InferenceSession(rvm, providers=["CPUExecutionProvider"])
    state = [np.zeros((1, 1, 1, 1), np.float32)] * 4
    ratio = np.array([min(1, 512 / max(h, w))], np.float32)

    def step(f, st):
        o = net.run(None, dict(src=(f.transpose(2, 0, 1)[None] / 255).astype(np.float32), r1i=st[0], r2i=st[1],
                               r3i=st[2], r4i=st[3], downsample_ratio=ratio))
        return o[0][0].transpose(1, 2, 0), o[1][0, 0], o[2:]
    for _ in range(6):                                  # let the recurrent matte settle first
        _, _, state = step(frames[0], state)
    alphas, fgs = np.empty(frames.shape[:3], np.uint8), np.empty_like(frames)
    for i, f in enumerate(frames):
        fg, al, state = step(f, state)
        alphas[i], fgs[i] = (al * 255).astype(np.uint8), (np.clip(fg, 0, 1) * 255).astype(np.uint8)
    # crop round him
    cols = np.where((alphas > 128).mean(1).max(0) > 0.04)[0]
    x0, x1 = max(0, cols[0] - 60), min(w, cols[-1] + 60)
    med = np.median(alphas[::4], 0) > 128
    top = int(np.where(med.sum(1) > 0.03 * w)[0][0])
    cx = float(np.median(np.where(med[top + int(.06 * h)])[0]))
    np.save(os.path.join(CACHE, "speaker.npy"), np.concatenate([fgs[:, :, x0:x1], alphas[:, :, x0:x1, None]], 3))
    # plate: his room with him blurred away, for the parallax behind
    f, m = frames[len(frames) // 2].astype(np.float32), 1 - alphas[len(frames) // 2].astype(np.float32) / 255
    m = cv2.erode(m, np.ones((25, 25)))
    f, m = cv2.resize(f, (w // 4, h // 4)), cv2.resize(m, (w // 4, h // 4))
    sig = h / 4 / 60
    num, den = cv2.GaussianBlur(f * m[..., None], (0, 0), sig), cv2.GaussianBlur(m, (0, 0), sig)
    wide = cv2.GaussianBlur(f * m[..., None], (0, 0), sig * 22) / (cv2.GaussianBlur(m, (0, 0), sig * 22)[..., None] + 1e-3)
    k = np.clip(den * 4, 0, 1)[..., None]
    np.savez(os.path.join(CACHE, "meta.npz"), plate=num / (den[..., None] + 1e-3) * k + wide * (1 - k),
             head=np.array([cx - x0, top, h]))


def track(model):
    """Nose tip and head tilt in every cached frame, from the 468-point face mesh."""
    from ai_edge_litert.interpreter import Interpreter
    a = np.load(os.path.join(CACHE, "speaker.npy"), mmap_mode="r")
    cx, cy, _ = np.load(os.path.join(CACHE, "meta.npz"))["head"]
    size, tilt, out = a.shape[1] * .39, 0, []
    cy += size * .37
    net = Interpreter(model, num_threads=os.cpu_count())
    net.allocate_tensors()
    inp = net.get_input_details()[0]
    mesh = [o for o in net.get_output_details() if o["shape"][-1] == 1404][0]["index"]
    n = inp["shape"][1]
    for i in range(len(a)):
        for _ in range(8 if i == 0 else 2):                 # re-crop round the last result until it settles
            M = cv2.getRotationMatrix2D((cx, cy), tilt, n / size)
            M[:, 2] += [n / 2 - cx, n / 2 - cy]
            crop = cv2.warpAffine(np.asarray(a[i, ..., :3]), M, (n, n), flags=cv2.INTER_AREA)
            net.set_tensor(inp["index"], crop[None].astype(np.float32) / 255)
            net.invoke()
            inv = cv2.invertAffineTransform(M)
            p = net.get_tensor(mesh).reshape(-1, 3)[:, :2] @ inv[:, :2].T + inv[:, 2]
            e = p[[263, 362]].mean(0) - p[[33, 133]].mean(0)        # eye line
            tilt = math.degrees(math.atan2(e[1], e[0]))
            (cx, cy), size = (p.min(0) + p.max(0)) / 2, 1.5 * np.ptp(p, 0).max()
        out.append([*p[[1, 4, 5, 45, 275]].mean(0), tilt])
    np.save(os.path.join(CACHE, "nose.npy"), np.array(out))


def onset(pcm, a, b):
    """The recogniser starts a word inside the pause before it; move to where the voice begins."""
    if b - a < 0.35:                    # normal length: nothing to trim
        return a
    hop, seg = 160, pcm[int(a * 16000):int(b * 16000)]
    quiet = [np.sqrt((seg[i:i + 320] ** 2).mean()) < 0.006 for i in range(0, len(seg) - 320, hop)]
    run = last = 0
    for i, q in enumerate(quiet):
        run = run + 1 if q else 0
        if run >= 6:                    # 60 ms of silence is a pause; a hard consonant is shorter
            last = i + 1
    return a + last * hop / 16000


def align(wav, offset):
    """Real word onsets from the audio, matched to the known transcript."""
    os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        return
    try:
        model = WhisperModel("small.en", device="cpu", compute_type="int8")
    except Exception as e:
        print("speech model unavailable, using caption times:", e)
        return
    pcm = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", wav, "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    pcm = np.frombuffer(pcm, np.float32)
    segs, _ = model.transcribe(pcm, word_timestamps=True)
    heard = [(re.sub(r"\W", "", w.word.lower()), onset(pcm, w.start, w.end) + offset) for s in segs for w in s.words]
    got, j = [], 0
    for word, guess in SAID:
        m = [i for i in range(j, len(heard)) if heard[i][0] == word and abs(heard[i][1] - guess) < 0.7]
        if m:
            i = min(m, key=lambda q: abs(heard[q][1] - guess))
            j = i + 1
            got.append(heard[i][1])
        else:
            got.append(guess)
    print("aligned:", " ".join(f"{w}@{t:.2f}" for (w, _), t in zip(SAID, got)))
    with open(os.path.join(CACHE, "words.txt"), "w") as f:
        f.write("\n".join(f"{t:.3f}" for t in got))


@lru_cache(1)
def standin():
    """Grey bust used until the real clip is supplied."""
    im = Image.new("L", (1500, 1600))
    d = ImageDraw.Draw(im)
    d.ellipse((590, 150, 910, 590), fill=255)
    d.rounded_rectangle((675, 500, 825, 780), 50, fill=255)
    d.rounded_rectangle((330, 690, 1170, 2000), 230, fill=255)
    a = cv2.GaussianBlur(np.asarray(im, np.float32) / 255, (0, 0), 4)
    a = np.clip((a - .3) * 2.4, 0, 1)
    y, x = np.mgrid[0:1600, 0:1500].astype(np.float32)
    lum = 70 + 34 * np.exp(-((x - 640) ** 2 + (y - 420) ** 2) / 130000) - 24 * (y / 1600)
    rgb = np.dstack([lum * 1.02, lum * .98, lum * 1.08])
    return np.dstack([rgb, a * 255]).astype(np.uint8)


HAVE = False
_sp = _meta = None


def speaker(i):
    """(RGBA uint8, head x, head y, height) for output frame i."""
    global _sp, _meta
    if not HAVE:
        return standin(), 750, 150, 1600
    if _sp is None:
        _sp = np.load(os.path.join(CACHE, "speaker.npy"), mmap_mode="r")
        _meta = np.load(os.path.join(CACHE, "meta.npz"))["head"]
    return np.asarray(_sp[min(i, len(_sp) - 1)]), *_meta


def rim_lit(rgba):
    """Grade, then light only his outline: strong from behind-right, faint from the left."""
    h = rgba.shape[0]
    a = rgba[..., 3].astype(np.float32) / 255
    rgb = rgba[..., :3].astype(np.float32) / 255
    pad = 60
    ab = cv2.copyMakeBorder(a, 0, pad, 0, 0, cv2.BORDER_REPLICATE)      # no rim along the bottom edge
    out = np.zeros_like(rgb)
    lum = rgb.mean(2)
    for sig, gain in ((h * .0045, 1.0), (h * .016, .42)):               # tight edge + soft wrap
        b = cv2.GaussianBlur(ab, (0, 0), sig)
        gx, gy = cv2.Sobel(b, cv2.CV_32F, 1, 0) * sig, cv2.Sobel(b, cv2.CV_32F, 0, 1) * sig
        gx, gy = -gx[:h], -gy[:h]                                       # outward normal, scaled by edge strength
        warm = np.clip(gx * .72 - gy * .70, 0, None)
        cool = np.clip(-gx * .92 - gy * .40, 0, None)
        out += (np.clip(warm * .75, 0, 1) * gain)[..., None] * np.array([1.0, .60, .20], np.float32)
        out += (np.clip(cool * .30, 0, 1) * gain)[..., None] * np.array([1.0, .42, .10], np.float32)
    out *= (.45 + .9 * lum)[..., None]                                  # hair and cloth texture stays visible
    rgb = np.clip((rgb - .5) * 1.06 + .47, 0, 1)
    rgb = np.clip((rgb - .30) * 1.22 + .31, 0, 1)
    rgb = orange(rgb, .66)
    a = a * np.clip((1 - np.linspace(0, 1, h, dtype=np.float32)) / .10, 0, 1)[:, None]   # legs melt into the dark
    lit = 1 - (1 - rgb) * (1 - np.clip(out, 0, .92))
    return np.dstack([lit * a[..., None], a]).astype(np.float32)


@lru_cache(1)
def plate():
    if HAVE:
        p = np.load(os.path.join(CACHE, "meta.npz"))["plate"] / 255
        p = orange(p.astype(np.float32), .95) * .55
        h, w = p.shape[:2]                                  # grow it, so a wide camera never sees the edge
        p = cv2.copyMakeBorder(p, h // 2, h // 2, w // 3, w // 3, cv2.BORDER_REFLECT)
        return p
    y, x = np.mgrid[0:400, 0:711].astype(np.float32)
    return np.dstack([.10 + .08 * np.exp(-((x - 200) / 160) ** 2), .08 + .04 * np.exp(-((x - 200) / 160) ** 2),
                      .11 + .06 * (y / 400)]).astype(np.float32)


@lru_cache(1)
def glow_tex():
    y, x = np.mgrid[-1:1:240j, -1:1:240j].astype(np.float32)
    f = np.clip(1 - np.hypot(x, y), 0, 1) ** 2
    return (f[..., None] * np.array([1.0, .50, .12], np.float32))


@lru_cache(1)
def rays_tex():
    """Real fireworks, on black, tinted."""
    im = np.asarray(Image.open(os.path.join(HERE, "photos", "fireworks.jpg")).convert("L"), np.float32) / 255
    h, w = im.shape
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.hypot(x - .54 * w, y - .47 * h) / (.5 * w)
    f = np.clip((im - cv2.GaussianBlur(im, (0, 0), 14) * .8 - .08) * 1.7, 0, 1) * np.clip((1 - d) * 2, 0, 1)
    f = cv2.warpAffine(f, np.float32([[1, 0, 450 - .54 * w], [0, 1, 450 - .47 * h]]), (900, 900))
    return f[..., None] * np.array([1.0, .56, .16], np.float32)


@lru_cache(1)
def big_word():
    """MEMORABLE, tall condensed letters that stand behind him."""
    f = K.font("sans", 300)
    w = int(f.getlength("MEMORABLE")) + 80
    im = Image.new("L", (w, 420))
    ImageDraw.Draw(im).text((40, 330), "MEMORABLE", font=f, fill=255, anchor="ls")
    m = np.asarray(im, np.float32) / 255
    m = cv2.copyMakeBorder(cv2.resize(m, (1200, 1150)), 120, 120, 120, 120, cv2.BORDER_CONSTANT)
    gl = cv2.GaussianBlur(m, (0, 0), 26) * .5
    col = np.array(K.YELLOW, np.float32) / 255
    return np.dstack([np.clip((m + gl * (1 - m))[..., None] * col, 0, 1), m])


# ----------------------------------------------------------------------------
# FRAME
# ----------------------------------------------------------------------------
def draw_scene(fr, v, t, i, him, sprites):
    X, Y = np.array([1., 0, 0]), np.array([0, 1., 0])
    if t < CUT:
        tex = plate()
        s = 3300 / (tex.shape[0] / 2 if HAVE else tex.shape[0])
        layer(fr, v, np.dstack([tex, np.ones(tex.shape[:2], np.float32)]),
              np.array([540 - tex.shape[1] * s / 2, 900 - tex.shape[0] * s / 2, -700]), X * s, Y * s)
        pulse = .9 + .1 * math.sin(t * 3)
        layer(fr, v, glow_tex(), link((510, 800, -420.), t)[0] - (X + Y) * 1150, X * 9.6, Y * 9.6, .36 * pulse, add=True)
        burst = max(math.exp(-(t - tMAGIC) * 3) if t > tMAGIC else 0, .8 * math.exp(-(t - tMEMO) * 1.5) if t > tMEMO else 0)
        if burst > .02:
            c, tilt = link((510, 800, -440.), t)
            r = K.rot(0, 0, t * 14 + tilt)
            s = 2.0 + 1.5 * (1 - burst)
            layer(fr, v, rays_tex(), c - (r[:, 0] + r[:, 1]) * 450 * s, r[:, 0] * s, r[:, 1] * s, 1.25 * burst ** .6, add=True)
        for p in PNGS:
            if p["to"][2] < 0 and p["b"] <= CUT + .001 and p["name"] != "chair":
                draw_png(fr, v, p, t)
        u = D.clamp((t - tMEMO + .04) / .30)
        if u > 0:                                       # the word slams up behind his head
            e = back_out(u)
            tw = big_word()
            O, tilt = link((520 - 720 * .80, 175 + 620 * (1 - e) - 120 * (.18 + .82 * e) * .60, -95.), t)
            r = K.rot(0, 0, tilt)
            layer(fr, v, tw, O, r[:, 0] * .80, r[:, 1] * (.18 + .82 * e) * .60, min(1, u * 4))
        tex, hx, hy, hh = him
        s = (FOOT_Y - HEAD_Y) / (hh - hy)
        slip = nose(t) - nose(i / FPS)                      # the picture holds still inside one shutter; follow the track
        layer(fr, v, tex, np.array([540 - hx * s + slip[0], HEAD_Y - hy * s + slip[1], 0.]), X * s, Y * s)
        for p in PNGS:
            if p["to"][2] >= 900:
                draw_png(fr, v, p, t)
        if t < .6:
            draw_fly(fr, v, t)
    else:
        room(fr, v, t)
        for p in PNGS:
            if p["b"] > DUR:
                draw_png(fr, v, p, t)
    for it, c, tex, op in sprites:
        M = K.sprite_plane(v, it, c)
        layer_m(fr, tex, M, op)


def layer_m(fr, tex, M, op):
    h, w = tex.shape[:2]
    q = M @ np.array([[0, w, w, 0], [0, 0, h, h], [1, 1, 1, 1]], float)
    if q[2].min() < 160:
        return
    q = q[:2] / q[2]
    x0, y0 = np.floor(np.clip(q.min(1), 0, (W, H))).astype(int)
    x1, y1 = np.ceil(np.clip(q.max(1), 0, (W, H))).astype(int)
    if x1 - x0 < 2 or y1 - y0 < 2:
        return
    S = np.array([[1, 0, -x0], [0, 1, -y0], [0, 0, 1.0]])
    sp = cv2.warpPerspective(tex, S @ M, (int(x1 - x0), int(y1 - y0))) * op
    roi = fr[y0:y1, x0:x1]
    roi *= 1 - sp[..., 3:]
    roi += sp[..., :3] * 255


@lru_cache(1)
def room_tex():
    wall = np.zeros((500, 500, 4), np.float32)
    y, x = np.mgrid[0:1:500j, -1:1:500j].astype(np.float32)
    lit = np.exp(-(x * 1.7) ** 2 - ((y - .75) * 1.7) ** 2)
    wall[..., :3] = (.07 + .26 * lit)[..., None] * np.array([.55, .62, 1.0], np.float32)
    wall[..., 3] = 1
    floor = np.zeros((500, 500, 4), np.float32)
    boards = .82 + .18 * (np.sin(x * 60) > -.92)
    spot = np.exp(-((x * 2.9) ** 2 + ((y - .5) * 5.0) ** 2) ** 1.5)
    floor[..., :3] = ((.07 + .10 * np.exp(-(x * 1.5) ** 2)) * boards)[..., None] * np.array([.62, .60, .95], np.float32)
    floor[..., :3] += (spot * boards * .62)[..., None] * np.array([1.0, .88, .60], np.float32)
    floor[..., 3] = 1
    beam = np.clip(1 - np.abs(x) / (.16 + .62 * y), 0, 1) ** 1.2 * (.25 + .75 * (1 - y)) * np.clip((1 - y) * 6, 0, 1)
    wall[..., :3], floor[..., :3] = orange(wall[..., :3], .95) * .8, orange(np.clip(floor[..., :3], 0, 1), .95)
    floor = cv2.copyMakeBorder(floor, 0, 301, 0, 0, cv2.BORDER_REPLICATE)
    return wall, floor, beam[..., None] * np.array([1.0, .58, .20], np.float32)


def room(fr, v, t):
    """An empty room, one light."""
    wall, floor, beam = room_tex()
    X, Y, Z = np.eye(3)
    layer(fr, v, wall, np.array([540 - 1700, 1500 - 3000, -900.]), X * 6.8, Y * 6.0)
    for k in range(0, len(floor) - 1, 100):                 # in strips, so the part behind the lens can be skipped
        layer(fr, v, floor[k:k + 101], np.array([540 - 1700, 1500, -900 + k * 3.6]), X * 6.8, Z * 3.6)
    flick = 1 if t > CUT + .30 else (1.0 if int((t - CUT) * 15) in (1, 3, 4) else .25)
    layer(fr, v, beam, np.array([540 - 700, -350, -40.]), X * 2.8, Y * 3.72, .26 * flick, add=True)


def render_frame(i):
    t = i / FPS
    shut = .7 / FPS
    ta, tb = max(0, t - shut / 2), t + shut / 2
    if t < CUT <= tb:
        tb = CUT - 1e-4
    if ta < CUT <= t:
        ta = CUT
    va, vb = Shot(ta), Shot(tb)
    move = 0
    for p in ((100, 200, 0), (980, 200, 0), (100, 1700, 0), (980, 1700, 0), (540, 960, 220)):
        a, b = va.point(p), vb.point(p)
        move = max(move, math.hypot(a[0] - b[0], a[1] - b[1]))
    flying = any(0 < t - p["a"] < p["d"] or 0 <= t - p["b"] < .24 for p in PNGS)
    n = int(np.clip(move / (3 if t < .46 else 5), 80 if t < .46 else 16 if flying else 1, 110 if t < .46 else 30))
    him = None
    if t < CUT:
        rgba, hx, hy, hh = speaker(i)
        him = rim_lit(rgba), hx, hy, hh
    sprites = K.caption_sprites(t)
    acc = np.zeros((H, W, 3), np.float32)
    for s in range(n):
        ts = ta + (tb - ta) * (s + .5) / n
        fr = np.zeros((H, W, 3), np.float32)
        draw_scene(fr, Shot(ts), ts, i, him, sprites)
        acc += fr
    acc /= n
    acc += K.dust_layer(t, va, vb)[..., None] * np.array([255, 150, 60], np.float32) * .55
    # soft highlight bloom, one camera flash on "memorable", vignette
    sm = cv2.resize(np.clip(acc, 0, 400), (W // 8, H // 8), interpolation=cv2.INTER_AREA)
    acc += cv2.resize(cv2.GaussianBlur(np.clip(sm - 170, 0, None), (0, 0), 7), (W, H)) * .45
    if 0 <= t - tMEMO < .2:
        acc += np.array([110, 62, 22], np.float32) * (1 - (t - tMEMO) / .2) ** 2
    ex = 1
    if t >= DUR - .12:
        ex *= 1 - D.ramp(t, DUR - .12, DUR)
    return np.clip(acc * K.vignette() * ex, 0, 255).astype(np.uint8)


def render_bytes(i):
    return render_frame(i).tobytes()


def init(have):
    global HAVE
    HAVE = have
    cv2.setNumThreads(1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--clip")
    ap.add_argument("--offset", type=float, default=451.0)
    ap.add_argument("--rvm", default="rvm_resnet50_fp32.onnx")
    ap.add_argument("--face", help="face_landmark.tflite; with --cached, re-tracks the cached clip")
    ap.add_argument("--cached", action="store_true", help="reuse the clip prepared by an earlier --clip run")
    ap.add_argument("--out", default=os.path.join(HERE, "output", "friends_kinetic.mp4"))
    ap.add_argument("--stills")
    a = ap.parse_args()
    if a.clip or a.face:
        if a.clip:
            prepare(a.clip, a.offset, a.rvm)
        if a.face:
            track(a.face)
        # word times feed the module-level timeline, so start again with them in place
        import sys
        args = [sys.executable, os.path.abspath(__file__), "--cached", "--out", a.out]
        os.execv(sys.executable, args + (["--stills", a.stills] if a.stills else []))
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with Pool(os.cpu_count(), init, (a.cached,)) as pool:
        if a.stills:
            ts = [float(x) for x in a.stills.split(",")]
            for s, fr in zip(ts, pool.imap(render_frame, [round(x * FPS) for x in ts])):
                Image.fromarray(fr).save(os.path.join(os.path.dirname(os.path.abspath(a.out)), f"f_{s:05.2f}.png"))
            return
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
               "-r", str(FPS), "-i", "-"]
        if a.cached:
            off = float(open(os.path.join(CACHE, "offset.txt")).read()) if os.path.exists(os.path.join(CACHE, "offset.txt")) else a.offset
            cuts = "".join(f"[1:a]atrim={x - off}:{y - off},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,"
                           f"afade=t=out:st={y - x - .02}:d=0.02[a{k}];" for k, (x, y) in enumerate(KEEP))
            cuts += "".join(f"[a{k}]" for k in range(len(KEEP))) + f"concat=n={len(KEEP)}:v=0:a=1,volume=4dB,alimiter=limit=0.84:level=0,apad[a]"
            cmd += ["-i", os.path.join(CACHE, "voice.wav"), "-filter_complex", cuts, "-map", "0:v", "-map", "[a]",
                    "-t", f"{NF / FPS}", "-c:a", "aac", "-b:a", "192k"]
        cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", a.out]
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        for buf in pool.imap(render_bytes, range(NF), chunksize=2):
            p.stdin.write(buf)
        p.stdin.close()
        if p.wait():
            raise SystemExit("ffmpeg failed")
    print("done:", a.out)


if __name__ == "__main__":
    main()
