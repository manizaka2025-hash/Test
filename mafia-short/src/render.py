#!/usr/bin/env python3
"""render.py WORK_DIR --stills 1.2,5 | --seg K N   (WORK_DIR holds tex.pkl; timing.json sits next to this file)"""
import sys, json, pickle, subprocess, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from engine import *
import scenes as SC
WD = sys.argv[1]; SC.T.update(pickle.load(open(f"{WD}/tex.pkl", "rb"))); TM = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "timing.json")))
END = SC.END; new = lambda: np.zeros((H, W, 3), "f4")
def simple(f, t, img=None):
    s, c = f(t); return draw(new() if img is None else img, s, c, t)
def sc6(t):
    s, c, ov, fg, r = SC.s6(t); im = draw(new(), s, c, t); hud = Cam(); draw(im, ov, hud, t)
    m = screen_mask_circle(W/2, H/2, r, 26); rim = screen_mask_circle(W/2, H/2, r-22, 60); im *= m*(.45+.55*rim); im += np.array([16, 15, 18], "f4")*(1-m); return im, fg, m
def fr6(t): im, fg, _ = sc6(t); return draw(im, fg, Cam(dof=.3), t)
S1BACK = {}
def outside(t): return simple(SC.s1, t-END)
def room5(t):
    im = simple(SC.s1, -3+(t-21)*.02) if t < 27.6 else new(); im *= .82; return simple(SC.s5, t, im)
def comp(t):
    if t < 8.15: return simple(SC.s1, t)
    if t < 12.93: return simple(SC.s2, t)
    if t < 16.35: return simple(SC.s3, t)
    if t < 17.0:                                            # giant pawn wipes the lens
        x = lerp(1650, -1650, prog(t, 16.35, 17.0)); a, b = simple(SC.s3, t), simple(SC.s4, t); cx = int(clamp(W/2+x, 0, W)); a[:, cx:] = b[:, cx:]
        return draw(a, [Layer(SC.T["pawn_k"], x, 250, 0, 2350, blur=5, boil=False)], Cam(dof=0), t)
    if t < 21.36: return simple(SC.s4, t)
    if t < 21.7: return simple(SC.s4, t, room5(t))          # through the lit window
    if t < 27.0: return room5(t)
    if t < 27.55:                                           # through the scope lens
        a = room5(t); b, fg, m = sc6(t); r = SC.s6(t)[4]; k = screen_mask_circle(W/2, H/2, r, 4); ring = screen_mask_circle(W/2, H/2, r*1.09+6, 4)
        a *= 1-ring; a += np.array([22, 21, 24], "f4")*(ring-k); a = a*(1-k)+b*k; return draw(a, fg, Cam(dof=.3), t)
    if t < 31.35: im = fr6(t); 
    elif t < 31.8:                                          # whip down with the brass
        o = int(H*io(prog(t, 31.35, 31.8))); a, b = fr6(t), simple(SC.s7, t); im = np.concatenate([a[o:], b[:o]])
        v = abs(H*(io(prog(t+.012, 31.35, 31.8))-io(prog(t-.012, 31.35, 31.8)))); 
        if v > 4: im = cv2.blur(im, (1, int(v)|1))
    elif t < 34.95: im = simple(SC.s7, t)
    elif t < 35.5: return rip(simple(SC.s7, t), simple(SC.s8, t), t)
    elif t < 40.85:
        im = simple(SC.s8, t)
        if t > 40.45:                                       # the case file lands exactly where scene 9 picks it up
            u = out(prog(t, 40.45, 40.78)); draw(im, [Layer(SC.T["folder"], 132, lerp(-2300, -46, u), 0, 1591, r=6+10*(1-u), boil=False)], Cam(dof=0), t)
        return im
    elif t < 45.6: return simple(SC.s9a, t)
    elif t < 46.05:                                         # whip pan
        e = io(prog(t, 45.6, 46.05)); o = int(W*1.0*e); a, b = simple(SC.s9a, t), simple(SC.s9b, t, outside(t)); im = np.concatenate([a[:, o:], b[:, :o]], 1); v = W*abs(io(prog(t+.014, 45.6, 46.05))-io(prog(t-.014, 45.6, 46.05)))
        return cv2.blur(im, (int(v*1.3)|1, 1)) if v > 4 else im
    else: return simple(SC.s9b, t, outside(t))
    if t > 31.2: s = SC.S(760); SC.casings(s, t); draw(im, s, SC.s7(t)[1] if t > 31.8 else Cam(roll=-9*prog(t, 31.35, 31.8)), t)
    return im
_n = cv2.resize(np.random.RandomState(3).rand(90, 1).astype("f4"), (1, H+400), interpolation=cv2.INTER_CUBIC)[:, 0]-.5
_n += .07*(cv2.resize(np.random.RandomState(4).rand(500, 1).astype("f4"), (1, H+400), interpolation=cv2.INTER_LINEAR)[:, 0]-.5)
def rip(a, b, t):
    """tear the finished frame in two; the next scene is underneath"""
    k = prog(t, 34.95, 35.5); y = np.arange(H); edge = W/2+110*np.sin(y/H*3)-60+_n[:H]*150; front = H*1.25*out(prog(t, 34.95, 35.2)); x = np.arange(W)[None]; e = inn(prog(t, 35.05, 35.5))
    for side in (-1, 1):
        d = (edge[:, None]-x)*(-side); m = np.clip(d+.5, 0, 1); white = np.clip(26+_n[::-1][:H, None]*30-d, 0, 1) if side == 1 else np.clip(9-d, 0, 1)
        white = white*(y[:, None] < front); im = a*(1-white[..., None])+np.array([246, 242, 232])*white[..., None]
        M = cv2.getRotationMatrix2D((W/2, H*1.3), side*(16*e+.8*prog(t, 34.95, 35.1)), 1+.06*e); M[0, 2] += side*(760*e+5*prog(t, 34.95, 35.1))
        q = cv2.warpAffine(np.dstack([im*m[..., None], m*255]).astype("f4"), M, (W, H)); al = q[..., 3:]/255
        sh = cv2.GaussianBlur(cv2.resize(al, (W//4, H//4)), (0, 0), 8); sh = cv2.resize(sh, (W, H))[..., None]*.45; b = b*(1-sh*(1-al)); b = b*(1-al)+q[..., :3]
    return b.astype("f4")
# sub-frame motion blur only where something moves fast
FAST = [(7.55, 8.65), (8.75, 9.25), (12.5, 13.4), (14.93, 15.1), (16.35, 17.3), (17.94, 18.1), (18.85, 19.1), (20.4, 20.52), (21.0, 21.75), (22.1, 22.35), (24.05, 24.45), (25., 25.25), (26.05, 26.35), (26.98, 27.75), (28.95, 29.35), (31.2, 32.1), (33.1, 33.35), (35.3, 35.65), (38.94, 39.8), (40, 40.12), (40.45, 41.4), (41.35, 41.6), (42.94, 43.06), (44.99, 45.1), (49.3, 50.0), (.22, .5), (5.55, 6.3)]
def scene(t):
    n = 5 if any(a <= t < b for a, b in FAST) else 1
    if n == 1: return comp(t)
    acc = new()
    for i in range(n): acc += comp(min(t+(i/n)*.55/FPS, END-1e-3))
    return acc/n

# ---------------------------------------------------------------- finishing
yy, xx = np.mgrid[-1:1:H*1j, -1:1:W*1j].astype("f4"); VIG = (1-.42*np.clip(xx**2*.55+yy**2*.75, 0, 1.4)**1.5)[..., None]
_g = np.random.RandomState(1).normal(0, 1, (H+128, W+128)).astype("f4"); _g = cv2.GaussianBlur(_g, (0, 0), .8)*1.7
def finish(im, t):
    q = np.random.RandomState(int(t*FPS)+9)
    k = sum(a*math.exp(-(t-h)*14) for h, a in SC.HITS if 0 <= t-h < .3)*.45
    if k > 1: o = int(k); im = np.dstack([np.roll(im[..., 0], o, 1), im[..., 1], np.roll(im[..., 2], -o, 1)])
    u = t-SC.SHOTS[0]                       # ONE soft flash only: a flash per shot (5/s) would be a photosensitivity hazard
    if 0 <= u < .5: im = im+np.array([255, 236, 205], "f4")*.4*math.exp(-u*9)
    x = np.clip(im/255, 0, 1); x = x+.16*(x*x*(3-2*x)-x)*2; lum = x.mean(2, keepdims=True); x = x*(1+np.array([.035, .005, -.045], "f4")*lum+np.array([-.02, 0, .03], "f4")*(1-lum))
    a, b = q.randint(0, 128, 2); x = x*VIG*(1+.012*math.sin(t*23)*math.sin(t*7)); x += _g[a:a+H, b:b+W, None]*.026
    return (np.clip(x, 0, 1)*255).astype("u1")
FONT = ImageFont.truetype(f"{WD}/anton.ttf", 92)
def build_caps():
    C = []
    for L in TM["lines"]:
        w = L["text"].split(); n = [len(x)+2+(4 if x[-1] in ".,?" else 0) for x in w]; tot = sum(n)-(4 if w[-1][-1] in ".,?" else 0); t = L["start"]; ws = []
        for x, k in zip(w, n): d = (L["end"]-L["start"])*k/tot; ws.append((x, t, min(t+d, L["end"]))); t += d
        g = []
        for x in ws:
            if g and (FONT.getlength(" ".join(y[0] for y in g+[x]).upper()) > 800 or len(g) >= 4 or g[-1][0][-1] in ".,?"): C.append(g); g = []
            g.append(x)
        C.append(g)
    return C
CAPS = build_caps()
def captions(fr, t):
    for i, g in enumerate(CAPS):
        e = min(g[-1][2]+.25, CAPS[i+1][0][1] if i+1 < len(CAPS) else 99)
        if not g[0][1] <= t < e: continue
        P = Image.new("RGBA", (W, 260)); d = ImageDraw.Draw(P); sp = 24; ws = [FONT.getlength(x[0].upper()) for x in g]; x = (W-sum(ws)-sp*(len(g)-1))/2
        for (word, a, b), w in zip(g, ws):
            if a <= t and (t < b or word == g[-1][0]): d.rounded_rectangle((x-13, 66, x+w+13, 192), 8, fill=(200, 20, 28, 255))
            d.text((x, 130), word.upper(), font=FONT, anchor="lm", fill=(255, 250, 240, 255), stroke_width=5, stroke_fill=(12, 11, 13, 255)); x += w+sp
        P = np.asarray(P).astype("f4"); s = lerp(.86, 1, out(prog(t, g[0][1], g[0][1]+.12))); M = cv2.getRotationMatrix2D((W/2, 130), 0, s)
        P[..., :3] *= P[..., 3:]/255; P = cv2.warpAffine(P, M, (W, 260)); al = P[..., 3]; sh = cv2.GaussianBlur(np.roll(al, 8, 0), (0, 0), 9)[..., None]/255*.75
        R = fr[1350:1610].astype("f4")*(1-sh); fr[1350:1610] = np.clip(R*(1-al[..., None]/255)+P[..., :3], 0, 255); break
    return fr
def frame(t, cap=True): f = finish(scene(t), t); return captions(f, t) if cap else f
if __name__ == "__main__":
    a = sys.argv[2:]
    if a[0] == "--stills":
        for t in a[1].split(","): cv2.imwrite(f"{WD}/stills/{float(t):05.2f}.jpg", frame(float(t))[..., ::-1])
    else:
        k, n = int(a[1]), int(a[2]); N = int(round(END*FPS)); r = range(N*k//n, N*(k+1)//n)
        ps = [subprocess.Popen(f"ffmpeg -y -v error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset ultrafast -crf 12 -threads 1 -pix_fmt yuv420p {WD}/seg/{v}{k:02d}.mp4".split(), stdin=subprocess.PIPE) for v in ("cap", "clean")]
        for i in r:
            f = frame(i/FPS, False); ps[1].stdin.write(f.tobytes()); ps[0].stdin.write(captions(f, i/FPS).tobytes())
        for p in ps: p.stdin.close(); p.wait()
        print("segment", k, "done", flush=True)
