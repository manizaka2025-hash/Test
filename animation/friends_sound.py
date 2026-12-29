#!/usr/bin/env python3
"""
Soundtrack for friends_kinetic: recorded effects placed on the picture, a tuned drone, and his voice.

    python3 friends_sound.py video_with_voice.mp4 out.mp4

Needs scipy. Every source is a CC0 field or foley recording (sfx/CREDITS.txt). Tonal ones sit in A.
"""
import os
import subprocess
import sys

import numpy as np
from scipy.signal import butter, fftconvolve, sosfiltfilt

import friends_kinetic as F

SR = 48000
HERE = os.path.dirname(os.path.abspath(__file__))
N = round(F.DUR * SR)
LAND, WHIP, PUSH, HIT = .42, F.b1 + .13, F.b2 + .16, F.tMEMO       # the four camera moves
TMP = "/dev/shm" if os.path.isdir("/dev/shm") else HERE


def read(path):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(float)


def filt(x, lo=None, hi=None):
    if lo:
        x = sosfiltfilt(butter(2, lo, "high", fs=SR, output="sos"), x, axis=0)
    if hi:
        x = sosfiltfilt(butter(2, hi, "low", fs=SR, output="sos"), x, axis=0)
    return x


mix, wet = np.zeros((N, 2)), np.zeros((N, 2))
LOG = []


def put(name, src, a, b, peak_at, t, db, semi=0, rev=False, lo=None, hi=None, fi=.004, fo=.05, pan=(0, 0), send=0., shape=None):
    """Source seconds a-b; the moment peak_at lands on output time t; db = peak level."""
    x = read(os.path.join(HERE, "sfx", f"{src}.ogg"))[int(a * SR):int(b * SR)]
    if rev:
        x, peak_at = x[::-1], a + b - peak_at
    r = 2 ** (semi / 12)                                    # varispeed, like tape
    n = int(len(x) / r)
    x = np.column_stack([np.interp(np.arange(n) * r, np.arange(len(x)), x[:, c]) for c in (0, 1)])
    x = filt(x, lo, hi)
    x /= np.abs(x).max() + 1e-9
    e = np.minimum(1, np.minimum(np.arange(n) / (fi * SR + 1), np.arange(n)[::-1] / (fo * SR + 1)))
    if shape is not None:
        e = e * np.interp(np.linspace(0, 1, n), *shape)
    p = np.linspace(pan[0], pan[1], n)                      # equal power
    x = x * (e * 10 ** (db / 20))[:, None] * np.column_stack([np.cos((p + 1) * np.pi / 4), np.sin((p + 1) * np.pi / 4)]) * 2 ** .5
    i = int((t - (peak_at - a) / r) * SR)
    s0, s1 = max(0, -i), min(n, N - i)
    mix[i + s0:i + s1] += x[s0:s1]
    wet[i + s0:i + s1] += x[s0:s1] * send
    LOG.append((round(t, 2), name))


def score():
    # 1  my whole life was: everything rushes past, then he lands
    put("bowed cymbal, rushing up", 317060, 1.5, 2.95, 2.93, LAND, -13, 21, lo=250, fi=.02, fo=.03, send=.3)
    put("lasso thrown", 719638, 1.20, 1.72, 1.58, LAND - .05, -13, -3, lo=90, fi=.05, pan=(-.7, .5), send=.2)
    put("cards past the lens", 256508, 3.10, 3.80, 3.18, .05, -13, 2, lo=500, fo=.2, pan=(-.9, .8), send=.15)
    put("landing", 882994, .06, 1.2, .115, LAND, -7, 0, hi=1400, fo=.6, send=.25)
    # 2  trying to make friends: a bullroarer swings round the room; dog tags; a balloon
    put("bullroarer swing", 242926, *GUST, WHIP, -8, 9, lo=110, fi=.14, fo=.22, pan=(.85, -.85), send=.3)
    put("lasso spin", 719638, .20, .80, .35, WHIP - .02, -18, 5, lo=300, fi=.05, fo=.2, pan=(.8, -.6), send=.2)
    put("dog tags", 189688, .25, .85, .33, F.T[6] + .10, -21, 0, lo=1500, fo=.3, pan=(-.6, -.6), send=.25)
    put("balloon squeak", 332684, .24, .46, .35, F.tFRIENDS + .14, -26, 3, lo=400, fo=.05, pan=(.6, .6), send=.3)
    # 3  via magic: dove wings, a deck riffled, glass, sparks
    put("dove wings", 689998, .95, 2.3, 1.04, F.tMAGIC + .06, -9, 0, lo=180, fo=.5, pan=(-.2, -.8), send=.35)
    put("deck riffle", 217503, .10, 1.15, .18, PUSH + .05, -17, 0, lo=700, fo=.3, pan=(-.7, -.2), send=.2)
    put("sparks", 750682, .02, 1.4, .32, F.tMAGIC + .10, -20, 0, lo=900, fo=.5, send=.6)
    for semi, db, p in ((0, -24, .5), (-5, -21, -.4)):                      # F#6, C#6
        put("wine glass", 256950, 1.0, 2.3, 1.2, F.tMAGIC + .42, db, semi, lo=300, fi=.35, fo=.9, pan=(p, p), send=.9)
    # 4  be memorable: the air is pulled in, then the hit, the flash and the print sliding out
    put("waterphone, pulled in", 378249, 2.7, 3.56, 3.54, HIT - .03, -18, 0, lo=120, fi=.4, fo=.02, send=.3, shape=((0, 1), (.15, 1)))
    put("hit, reversed", 825864, 0, .9, 0.01, HIT - .02, -16, 0, rev=True, lo=60, fi=.5, fo=.015, shape=((0, .7, 1), (0, .3, 1)))
    put("hit", 825864, 0, 3.2, .01, HIT, -4, -2, hi=240, fo=1.4, send=.12)
    put("hit, crack", 825864, 0, .16, .01, HIT, -12, 0, lo=400, fo=.12, send=.25)
    put("hit, sub", 882994, .06, 1.7, .115, HIT, -7, -3, hi=300, fo=.8)
    put("Polaroid shutter and print motor", 755841, .72, 2.6, .85, HIT + .02, -13, 0, lo=500, fo=.35, pan=(-.35, -.35), send=.18)
    put("fireworks", 140717, .1, 1.0, .43, HIT + .84, -19, -2, lo=600, fo=.3, pan=(.5, .2), send=.9)
    for semi, db, p in ((-9, -20, -.5), (-5, -21, .5), (-14, -20, 0), (-21, -22, 0)):     # A5 C#6 E5 A4
        put("wine glass", 256950, 1.0, 3.2, 1.2, HIT + .85, db, semi, lo=200, fi=.5, fo=1.0, pan=(p, p), send=.8)


def drone():
    """A drone, dark under the story, opening up on MEMORABLE; an octave below it; a bowed aquaphone for unease."""
    t = np.arange(N) / SR
    x = read(os.path.join(HERE, "sfx", "645161.ogg"))
    a = x[int(3 * SR):int(3 * SR) + N]
    b = x[int(5 * SR):int(5 * SR) + N // 2 + 2]
    b = np.column_stack([np.interp(np.arange(N) / 2, np.arange(len(b)), b[:, c]) for c in (0, 1)])
    bloom = np.interp(t, [0, HIT + .50, HIT + .95, F.DUR], [0, .10, 1, 1])
    q = lambda y, db: y / (np.sqrt((y ** 2).mean()) + 1e-9) * 10 ** (db / 20)
    out = q(filt(a, 60, 700), -27) + q(filt(b, 38, 400), -27)
    out += q(filt(a, 200, 5000), -25) * bloom[:, None]
    c = read(os.path.join(HERE, "sfx", "322975.ogg"))
    r = 2 ** (-.5 / 12)
    c = np.column_stack([np.interp(np.arange(N) * r, np.arange(len(c)), c[:, k]) for k in (0, 1)])
    out += q(filt(c, 120, 1500), -31) * np.interp(t, [0, 1.2, 2.2, HIT - .1, HIT, F.DUR], [.3, .4, .7, 1.3, .0, .0])[:, None]
    suck = np.interp(t, [0, HIT - .30, HIT - .05, HIT, F.DUR], [1, 1, .25, 1, 1])                # a breath before the hit
    return out * (suck * np.minimum(1, t / .08))[:, None]


def envelope(x, att, rel):
    e, h, y = np.abs(x).max(1), 240, 0.
    e = np.array([e[i:i + h].max() for i in range(0, len(e), h)])
    out = []
    for v in e:
        k = np.exp(-h / SR / (att if v > y else rel))
        y = k * y + (1 - k) * v
        out.append(y)
    return np.interp(np.arange(len(x)), np.arange(len(e)) * h, out)


def reverb(x, secs=2.0):
    rs = np.random.RandomState(4)
    n = int(secs * SR)
    ir = rs.randn(n, 2) * np.exp(-6.9 * np.arange(n) / n)[:, None]
    ir[:int(.018 * SR)] = 0
    ir = filt(ir, 220, 5200)
    ir /= np.sqrt((ir ** 2).sum(0))
    return np.column_stack([fftconvolve(x[:, c], ir[:, c])[:N] for c in (0, 1)])


x = read(os.path.join(HERE, "sfx", "242926.ogg"))[:, 0]
_h = SR // 20
_e = np.sqrt((x[:len(x) // _h * _h].reshape(-1, _h) ** 2).mean(1))
_k = 20 + int(np.argmax(_e[20:-20]))                                        # loudest pass of the bullroarer
GUST = (_k / 20 - .45, _k / 20 + .55, _k / 20 + .025)


def main(video, out):
    voice = read(video)
    voice = np.vstack([voice, np.zeros((max(0, N - len(voice)), 2))])[:N]
    score()
    env = np.clip(envelope(voice, .008, .20) / .16, 0, 1)
    look = int(.06 * SR)                                                    # dip just ahead of each word
    env = np.append(env[look:], np.full(look, env[-1]))
    fx = mix * (1 - .34 * env)[:, None]                                     # effects lean back 3.6 dB under speech
    bed = drone() * (1 - .60 * env)[:, None]
    last = voice * np.interp(np.arange(N) / SR, [0, HIT - .02, HIT], [0, 0, 1])[:, None]
    total = voice + fx + bed + reverb(wet) * (.8 - .5 * env)[:, None] + reverb(last * .10, 2.6)   # MEMORABLE rings out
    total *= np.interp(np.arange(N) / SR, [0, F.DUR - .30, F.DUR], [1, 1, 0])[:, None]
    stems = {"voice": voice, "fx": fx, "bed": bed}
    d = os.path.dirname(os.path.abspath(out))
    for k, v in {**stems, "mix": total}.items():
        w = os.path.join(d, f"stem_{k}.wav")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
                        "-c:a", "pcm_f32le", w], input=v.astype(np.float32).tobytes(), check=True)
    m = subprocess.run(["ffmpeg", "-hide_banner", "-i", os.path.join(d, "stem_mix.wav"), "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    lufs = float(m.split("I:")[-1].split("LUFS")[0])
    af = f"volume={-14 - lufs + .3:.2f}dB,aresample=192000,alimiter=limit=0.80:attack=3:release=60:level=0,aresample=48000"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-i", os.path.join(d, "stem_mix.wav"), "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-af", af, "-c:a", "aac", "-b:a", "256k", "-t", f"{F.DUR}", "-movflags", "+faststart", out], check=True)
    for c in sorted(LOG):
        print(*c)


if __name__ == "__main__":
    main(*sys.argv[1:3])
