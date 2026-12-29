#!/usr/bin/env python3
"""
Soundtrack for friends_collage: paper, print and card recordings on every cut.

    python3 friends_collage_sound.py cut.mp4 out.mp4

Uses the mixer in friends_sound.py; all sources are CC0 (sfx/CREDITS.txt).
"""
import sys
from types import SimpleNamespace

import numpy as np

import friends_collage as V
import friends_sound as S

S.F = SimpleNamespace(DUR=V.DUR)
S.N = round(V.DUR * S.SR)
S.mix, S.wet = np.zeros((S.N, 2)), np.zeros((S.N, 2))
S.HIT = V.MEMO
put = S.put


def slap(t, db, semi=0, pan=0., rip=None):
    """A sheet of paper slapped down: thump, plus the first moment of a tear."""
    put("slap", 683031, .12, .68, .175, t, db, semi, hi=5000, fo=.2, pan=(pan, pan), send=.08)
    if rip is not None:
        put("tear", 342541, .06, .32, .09, t - .02, rip, semi / 2, lo=500, fi=.01, fo=.08, pan=(pan, -pan), send=.12)


def score():
    # my / whole / life / was
    put("long tear", 676626, .03, .62, .30, .09, -9, 3, lo=350, fi=.005, fo=.12, pan=(-.8, .8), send=.12)
    slap(.115, -6, -3)
    slap(V.WHOLE, -8, 0, .2, -13)
    slap(V.LIFE, -8, 2, -.2, -13)
    put("objects bursting out", 217503, .10, .62, .18, V.LIFE + .02, -13, 4, lo=600, fo=.2, pan=(-.5, .7), send=.2)
    slap(V.WAS, -7, -4, 0, -15)
    put("lasso", 719638, 1.20, 1.72, 1.58, V.WAS + .02, -16, 0, lo=150, fi=.05, pan=(.8, -.8), send=.2)
    # trying / to / make: a projector, one frame at a time
    put("Super 8 projector", 569532, 1.0, 1.55, 1.05, V.TRYING, -17, 0, lo=250, fi=.01, fo=.10, send=.08)
    for i, t in enumerate((V.TRYING, V.TO, V.MAKE)):
        slap(t, -11, 3 + 2 * i, (-.3, .3, 0)[i], -17)
    # friends: the paper chain snaps open
    slap(V.FRIENDS, -7, -2)
    put("paper chain", 256508, 3.10, 3.45, 3.18, V.FRIENDS + .02, -11, 3, lo=450, fo=.15, pan=(-.9, .9), send=.18)
    # via: everything is sucked into the hat
    put("breath in", 425463, 6.0, 7.43, 7.42, V.MAGIC - .01, -15, 14, lo=220, fi=.2, fo=.012, send=.2)
    slap(V.VIA + .10, -13, -7)
    # magic
    put("crack", 825864, 0, .5, .01, V.MAGIC, -8, 2, hi=3500, fo=.35, send=.25)
    put("dove wings", 689998, .95, 1.6, 1.04, V.MAGIC + .02, -13, 2, lo=200, fo=.3, pan=(-.3, -.9), send=.25)
    put("sparks", 750682, .02, 1.0, .32, V.MAGIC + .06, -17, 0, lo=900, fo=.5, send=.5)
    # the pull-out: one card, then thousands
    put("one card snaps flat", 256508, .28, .50, .31, V.PULL, -14, -2, lo=300, fo=.05)
    for i, (semi, p) in enumerate(((0, -.9), (5, .9), (9, -.4), (12, .5))):
        a = .10 + .13 * i
        put("thousands of cards", 217503, a, a + 1.5, a + .02, V.PULL + .03 + .05 * i, -14 + i, semi, lo=500, fi=.20, fo=.25, pan=(p, -p), send=.25,
            shape=((0, .35, .55, 1), (.25, 1, .9, .1)))
    put("cymbal pulled in", 425463, 5.3, 7.43, 7.42, V.FORMED - .02, -12, 9, lo=160, fi=.2, fo=.015, send=.25)
    put("floor drops", 882994, .06, 1.5, .115, V.FORMED, -5, -5, hi=900, fo=.8, send=.2)
    put("crowd gasps", 763875, .50, 2.3, .90, V.FORMED + .02, -13, 1, lo=250, fi=.15, fo=.6, send=.3)
    # memorable: nine cards dealt, one hit
    for i in range(9):
        put("card dealt", 256508, .50, .60, .52, V.MEMO + .026 * i + .04, -19 + (i == 8) * 5, i * .7, lo=700, fo=.03, pan=(-.7 + .17 * i,) * 2, send=.12)
    put("hit", 825864, 0, 2.2, .01, V.MEMO, -5, -2, hi=300, fo=1.0, send=.12)
    put("hit, crack", 825864, 0, .16, .01, V.MEMO, -12, 0, lo=400, fo=.12, send=.25)
    for semi, db, p in ((-9, -22, -.5), (-5, -23, .5), (-14, -22, 0)):
        put("wine glass", 256950, 1.0, 2.2, 1.2, V.MEMO + .42, db, semi, lo=200, fi=.3, fo=.5, pan=(p, p), send=.7)
    # the wall blows apart, and the tear leads back to the first frame
    put("breath before", 425463, 6.6, 7.43, 7.42, V.BOOM - .01, -13, 7, lo=200, fi=.2, fo=.012, send=.15)
    put("wall blows", 825864, 0, .9, .01, V.BOOM, -5, 1, hi=2200, fo=.5, send=.2)
    for a, p in ((3.10, -.9), (3.40, .9)):
        put("cards at the lens", 256508, a, a + .75, a + .08, V.BOOM + .06, -10, 1, lo=450, fo=.35, pan=(p, -p), send=.2)
    put("paper sliding back", 676626, .03, .80, .55, V.DUR - .14, -13, 0, lo=350, fi=.1, fo=.06, pan=(.8, -.8), send=.1)


def drone():
    t = np.arange(S.N) / S.SR
    x = S.read(S.os.path.join(S.HERE, "sfx", "645161.ogg"))
    a = x[int(3 * S.SR):int(3 * S.SR) + S.N]
    b = x[int(5 * S.SR):int(5 * S.SR) + S.N // 2 + 2]
    b = np.column_stack([np.interp(np.arange(S.N) / 2, np.arange(len(b)), b[:, c]) for c in (0, 1)])
    q = lambda y, db: y / (np.sqrt((y ** 2).mean()) + 1e-9) * 10 ** (db / 20)
    lift = np.interp(t, [0, V.PULL, V.FORMED - .1, V.FORMED, V.MEMO + .4, V.MEMO + .7, V.BOOM, V.DUR], [.0, .1, .9, .1, .1, 1, 1, .2])
    gap = np.interp(t, [0, V.FORMED - .10, V.FORMED - .04, V.FORMED, V.BOOM - .1, V.BOOM - .03, V.BOOM, V.DUR], [1, 1, .1, 1, 1, .1, 1, .8])
    return (q(S.filt(a, 60, 700), -26) + q(S.filt(b, 38, 400), -25) + q(S.filt(a, 200, 5000), -23) * lift[:, None]) * (gap * np.minimum(1, t / .05))[:, None]


S.score, S.drone = score, drone
if __name__ == "__main__":
    S.main(*sys.argv[1:3])
