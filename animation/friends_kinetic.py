#!/usr/bin/env python3
"""
"MY WHOLE LIFE WAS TRYING TO MAKE FRIENDS": kinetic vertical edit of a talking-head clip.

The speaker is cut out of his background, rim-lit, and placed in a 3D scene: PNGs burst out
from behind him, captions hang in front, and the camera whips between them.

    python3 friends_kinetic.py --clip clip.mp4 --offset 451 --rvm rvm_resnet50_fp32.onnx
    python3 friends_kinetic.py                      # no clip: grey stand-in, silent

--offset   where the supplied file starts in the original video, in seconds. If the file is
           already trimmed to the line, pass the second at which it was cut.
--rvm      RobustVideoMatting model:
           github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_resnet50_fp32.onnx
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
from dimensions_kinetic import C, D, FPS, H, R, W, View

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
K.SHOTS = [
    (0.00, 0.50, 490, 950, 1.12, 10, -3, 3, "cut", (540, 800, 3.4, 0, 0, -20)),
    (b1, 0.45, 590, 960, 1.16, -13, 4, -4),
    (b2, 0.40, 530, 940, 1.20, 9, -4, 6),
    (b3, 0.45, 540, 930, 1.10, -7, 3, -3),
    (CUT, 0.55, 470, 860, 1.16, 11, -3, 3, "cut", (540, 1200, 3.0, 0, 10, 16)),
    (tAWK - 0.10, 0.45, 560, 900, 1.05, -8, 4, -2),
]
K.CUTS = [CUT]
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
                self.T = self.T + [s * math.sin(u * 95), s * math.cos(u * 80), 0]
        self.depth /= 1 + z


# ----------------------------------------------------------------------------
# PNGS: name, in, out, from (x, y, z), to (x, y, z), size, tilt, spin while flying
# ----------------------------------------------------------------------------
BACK = (540, 1000, -120)       # behind his chest: everything launches from here


def P(name, a, b, to, size, tilt=0, spin=60, src=BACK, travel=0.50):
    return dict(name=name, a=a, b=b, src=src, to=to, size=size, tilt=tilt, spin=spin, d=travel)


PNGS = [
    # my whole life: a childhood in polaroids
    P("photo:teddy", T[1] - .10, b1 + .10, (175, 690, -160), 330, -14, -70),
    P("photo:bike", T[1] + .02, b1 + .14, (890, 590, -230), 330, 12, 70),
    P("photo:cake", T[2] - .06, b1 + .12, (800, 250, -330), 320, -6, -50),
    P("photo:backpack", T[2] + .06, b1 + .16, (250, 270, -300), 320, 9, 60),
    P("photo:gamepad", T[3], b1 + .10, (930, 960, -130), 280, 16, 90),
    # friends
    P("shake", T[6] - .04, b2 + .08, (190, 600, -170), 340, -8, -40),
    P("hands", tFRIENDS - .06, b2 + .12, (540, 330, -330), 360, 0, 30),
    P("laugh", tFRIENDS - .02, b2 + .06, (910, 600, -200), 280, 12, 120),
    P("cool", tFRIENDS + .04, b2 + .12, (150, 940, -120), 240, -12, -120),
    P("party", tFRIENDS + .02, b2 + .10, (860, 290, -380), 300, 14, 60),
    P("heart", tFRIENDS + .09, b2 + .08, (290, 270, -350), 210, -10, -90),
    # magic: one hat, and everything that comes out of it
    P("hat", T[8] - .02, b3 + .10, (850, 560, -220), 380, 14, -50),
    P("wand", tMAGIC - .08, b3 + .06, (185, 520, -170), 400, -8, -200),
    P("rabbit", tMAGIC + .02, b3 + .14, (560, 330, -340), 330, -6, 40),
    P("dove", tMAGIC + .08, b3 + .12, (180, 300, -420), 300, -10, -40),
    P("card:A♠", tMAGIC - .02, b3 + .02, (960, 760, -90), 250, 20, 420),
    P("card:K♥", tMAGIC + .02, b3 + .05, (60, 830, -100), 250, -22, -420),
    P("card:Q♦", tMAGIC + .06, b3 + .08, (860, 200, -400), 230, 34, 500),
    P("joker", tMAGIC + .10, b3 + .10, (330, 640, -330), 220, -14, -460),
    P("card:J♣", tMAGIC + .03, tMAGIC + .46, (1500, 1500, 1050), 260, 60, 700, (850, 1350, -60), .44),
    P("card:7♥", tMAGIC + .10, tMAGIC + .54, (-560, 1250, 1050), 260, -50, -700, (180, 1250, -60), .44),
    # memorable
    P("camera", T[11] - .05, CUT, (180, 1010, -100), 290, -14, -80),
    P("trophy", tMEMO + .05, CUT, (900, 1000, -120), 300, 12, 80),
    P("star", tMEMO + .12, CUT, (900, 760, -330), 230, 10, 160),
    P("sparkles", tMEMO + .18, CUT, (170, 740, -330), 230, -8, -90),
    # awkward: he's gone; one chair, and everybody looking at it
    P("chair", CUT - .2, DUR + 1, (540, 1290, 0), 420, 0, 0, (540, 1290, 0), .01),
    P("eyes", tAWK - .02, DUR + 1, (215, 1090, -240), 230, -6, 0, (-500, 1090, -240), .32),
    P("neutral", tAWK + .06, DUR + 1, (865, 1100, -240), 230, 8, 0, (1600, 1100, -240), .32),
    P("monocle", tAWK + .14, DUR + 1, (215, 1470, 60), 250, 10, 0, (-500, 1500, 60), .32),
    P("grimace", tAWK + .20, DUR + 1, (865, 1480, 60), 260, -8, 0, (1650, 1500, 60), .32),
    P("cricket", tROOM + .05, DUR + 1, (560, 1530, 120), 150, 0, 0, (1500, 1420, 120), .40),
]


def poly_card(rank, suit):
    im = Image.new("RGBA", (360, 500))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, 356, 496), 34, fill=(250, 248, 242, 255), outline=(205, 200, 190, 255), width=4)
    col = (214, 32, 44, 255) if suit in "♥♦" else (24, 24, 30, 255)
    big = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 230)
    sm = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 66)
    rk = ImageFont.truetype(os.path.join(HERE, "fonts", "PlayfairDisplay-Black.ttf"), 78)
    d.text((180, 255), suit, font=big, fill=col, anchor="mm")
    corner = Image.new("RGBA", (90, 150))
    c = ImageDraw.Draw(corner)
    c.text((45, 40), rank, font=rk, fill=col, anchor="mm")
    c.text((45, 108), suit, font=sm, fill=col, anchor="mm")
    im.alpha_composite(corner, (12, 14))
    im.alpha_composite(corner.rotate(180), (258, 336))
    return im


@lru_cache(None)
def png(name):
    """Premultiplied float RGBA, with a soft shadow and padding; longest side is 1 unit."""
    kind, _, arg = name.partition(":")
    if kind == "card":
        im = poly_card(arg[0], arg[1])
    elif kind == "photo":
        im = Image.new("RGBA", (440, 520), (246, 243, 235, 255))
        g = np.linspace(0, 1, 380)[:, None, None]
        tone = {"teddy": ((255, 196, 120), (190, 96, 60)), "bike": ((140, 205, 235), (52, 110, 160)),
                "cake": ((255, 170, 190), (170, 70, 120)), "backpack": ((250, 215, 110), (200, 130, 40)),
                "gamepad": ((150, 225, 190), (40, 120, 110))}[arg]
        bg = (np.array(tone[0]) * (1 - g) + np.array(tone[1]) * g) * np.ones((380, 380, 1))
        im.paste(Image.fromarray(bg.astype(np.uint8)), (30, 30))
        e = Image.open(os.path.join(HERE, "png", arg + ".png")).convert("RGBA").resize((300, 300), Image.LANCZOS)
        im.alpha_composite(e, (70, 78))
    else:
        im = Image.open(os.path.join(HERE, "png", name + ".png")).convert("RGBA").resize((512, 512), Image.LANCZOS)
    a = np.asarray(im, np.float32) / 255
    a = np.dstack([a[..., :3] * a[..., 3:], a[..., 3]])
    m = 70
    a = cv2.copyMakeBorder(a, m, m, m, m, cv2.BORDER_CONSTANT)
    sh = cv2.GaussianBlur(np.roll(a[..., 3], (16, 8), (0, 1)), (0, 0), 18) * 0.55
    a[..., 3] = a[..., 3] + sh * (1 - a[..., 3])
    return a, max(im.size)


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
HEAD_Y, FOOT_Y = 590, 1945      # where the top of his head and the bottom of the clip sit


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
    """Grade, then light only his outline: warm from behind-right, faint cool from the left."""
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
        out += (np.clip(warm * .75, 0, 1) * gain)[..., None] * np.array([1.0, .80, .36], np.float32)
        out += (np.clip(cool * .30, 0, 1) * gain)[..., None] * np.array([.40, .62, 1.0], np.float32)
    out *= (.45 + .9 * lum)[..., None]                                  # hair and cloth texture stays visible
    rgb = np.clip((rgb - .5) * 1.06 + .485, 0, 1)
    lit = 1 - (1 - rgb) * (1 - np.clip(out, 0, .92))
    return np.dstack([lit * a[..., None], a]).astype(np.float32)


@lru_cache(1)
def plate():
    if HAVE:
        p = np.load(os.path.join(CACHE, "meta.npz"))["plate"] / 255
        p = p * .62
        return p.astype(np.float32)
    y, x = np.mgrid[0:400, 0:711].astype(np.float32)
    return np.dstack([.10 + .08 * np.exp(-((x - 200) / 160) ** 2), .08 + .04 * np.exp(-((x - 200) / 160) ** 2),
                      .11 + .06 * (y / 400)]).astype(np.float32)


@lru_cache(1)
def glow_tex():
    y, x = np.mgrid[-1:1:240j, -1:1:240j].astype(np.float32)
    f = np.clip(1 - np.hypot(x, y), 0, 1) ** 2
    return (f[..., None] * np.array([1.0, .72, .34], np.float32))


@lru_cache(1)
def rays_tex():
    y, x = np.mgrid[-1:1:900j, -1:1:900j].astype(np.float32)
    r, th = np.hypot(x, y), np.arctan2(y, x)
    f = (np.clip(np.sin(th * 11) * 3, 0, 1)) * np.clip(1 - r, 0, 1) ** 1.3
    return cv2.GaussianBlur(f, (0, 0), 2)[..., None] * np.array([1.0, .84, .30], np.float32)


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
        s = 3300 / tex.shape[0]
        layer(fr, v, np.dstack([tex, np.ones(tex.shape[:2], np.float32)]),
              np.array([540 - tex.shape[1] * s / 2, -750, -700]), X * s, Y * s)
        pulse = .9 + .1 * math.sin(t * 3)
        layer(fr, v, glow_tex(), np.array([540 - 1150, 800 - 1150, -420.]), X * 9.6, Y * 9.6, .36 * pulse, add=True)
        burst = max(math.exp(-(t - tMAGIC) * 3) if t > tMAGIC else 0, .8 * math.exp(-(t - tMEMO) * 1.5) if t > tMEMO else 0)
        if burst > .02:
            r = K.rot(0, 0, t * 40)
            s = 3.4
            layer(fr, v, rays_tex(), np.array([540, 820, -440.]) - (r[:, 0] + r[:, 1]) * 450 * s, r[:, 0] * s, r[:, 1] * s, .42 * burst, add=True)
        for p in PNGS:
            if p["to"][2] < 0 and p["b"] <= CUT + .001 and p["name"] != "chair":
                draw_png(fr, v, p, t)
        u = D.clamp((t - tMEMO + .04) / .30)
        if u > 0:                                       # the word slams up behind his head
            e = back_out(u)
            tw = big_word()
            layer(fr, v, tw, np.array([540 - 720 * .80, 175 + 620 * (1 - e) - 120 * (.18 + .82 * e) * .60, -95.]), X * .80, Y * (.18 + .82 * e) * .60, min(1, u * 4))
        tex, hx, hy, hh = him
        s = (FOOT_Y - HEAD_Y) / (hh - hy)
        layer(fr, v, tex, np.array([540 - hx * s, HEAD_Y - hy * s, 0.]), X * s, Y * s)
        for p in PNGS:
            if p["to"][2] >= 900:
                draw_png(fr, v, p, t)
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
    return wall, floor, beam[..., None] * np.array([1.0, .90, .66], np.float32)


def room(fr, v, t):
    """An empty room, one light."""
    wall, floor, beam = room_tex()
    X, Y, Z = np.eye(3)
    layer(fr, v, wall, np.array([540 - 1700, 1500 - 3000, -900.]), X * 6.8, Y * 6.0)
    layer(fr, v, floor, np.array([540 - 1700, 1500, -900.]), X * 6.8, Z * 3.6)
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
    n = int(np.clip(move / 6, 16 if flying else 1, 20))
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
    acc += K.dust_layer(t, va, vb)[..., None] * np.array([235, 200, 140], np.float32) * .55
    # soft highlight bloom, one camera flash on "memorable", vignette
    sm = cv2.resize(np.clip(acc, 0, 400), (W // 8, H // 8), interpolation=cv2.INTER_AREA)
    acc += cv2.resize(cv2.GaussianBlur(np.clip(sm - 170, 0, None), (0, 0), 7), (W, H)) * .45
    if 0 <= t - tMEMO < .2:
        acc += 110 * (1 - (t - tMEMO) / .2) ** 2
    ex = .35 + .65 * D.ramp(t, 0, .12)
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
    ap.add_argument("--cached", action="store_true", help="reuse the clip prepared by an earlier --clip run")
    ap.add_argument("--out", default=os.path.join(HERE, "output", "friends_kinetic.mp4"))
    ap.add_argument("--stills")
    a = ap.parse_args()
    if a.clip:
        prepare(a.clip, a.offset, a.rvm)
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
