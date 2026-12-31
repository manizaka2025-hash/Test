"""Step 5: denoise light, encode textures, draw leaf cards.  python 5_textures.py work_dir out_dir   (PYTHONPATH must hold pyoidn)"""
import sys, os, numpy as np, math
from PIL import Image, ImageDraw, ImageFilter
d, out = sys.argv[1:3]; only = sys.argv[3:]
def save(a, p, q): Image.fromarray(a[::-1]).save(p, quality=q, method=5); print(p, os.path.getsize(p)//1024, 'KB', flush=True)
for g in ('floor', 'inside', 'outside', 'far', 'lawn'):
    if only and g not in only: continue
    f = f'{d}/{g}_albedo.npy'
    if os.path.exists(f) and g != 'lawn': a = np.load(f).astype('f'); save((np.clip(a, 0, 1)**(1/2.2)*255+.5).astype(np.uint8), f'{out}/{g}_a.webp', 91)
    f = f'{d}/{g}_light.npy'
    if os.path.exists(f):
        import pyoidn; a = np.ascontiguousarray(np.clip(np.nan_to_num(np.load(f).astype('f')), 0, 30)); b = pyoidn.denoise(a, hdr=True, filter_type='RTLightmap')
        e = np.sqrt(b/(b+.25))*255; save(np.clip(e+np.random.default_rng(0).uniform(0, 1, e.shape), 0, 255).astype(np.uint8), f'{out}/{g}_l.webp', 92)
if not only or 'leaf' in only:
    R = np.random.default_rng(5); SS = 4; T = 256; W = Image.new('RGBA', (T*4, T*2), (0, 0, 0, 0))
    def leafpoly(cx, cy, L, w, a, tip=.55): 
        t = np.linspace(0, 1, 9); prof = np.sin(np.pi*t**tip*.999)**.9*w/2; x = np.r_[t, t[::-1]]*L; y = np.r_[prof, -prof[::-1]]; c, s = math.cos(a), math.sin(a); return [(cx+c*u-s*v, cy+s*u+c*v) for u, v in zip(x, y)]
    def tile(i, fn, bg):
        im = Image.new('RGBA', (T*SS,)*2, (*bg, 0)); fn(ImageDraw.Draw(im), T*SS); im = im.resize((T, T), Image.LANCZOS); a = np.asarray(im).astype(float); W.paste(Image.fromarray(np.dstack([np.clip(a[..., :3], 0, 255), a[..., 3]]).astype(np.uint8)), (i % 4*T, i//4*T))
    def twigs(n, L, w, k, lo, hi, tint=(1, 1, 1)):
        def f(D, S):
            c = S/2
            for t in range(n):
                a = R.uniform(0, 2*math.pi); r = R.uniform(.05, .28)*S; x, y = c+r*math.cos(a)*.6, c+r*math.sin(a)*.6; b = a+R.uniform(-.7, .7)
                for j in range(k):
                    u = j/k*.24*S; px, py = x+u*math.cos(b), y+u*math.sin(b); s = R.uniform(lo, hi); col = tuple(int(255*min(1, s*q)) for q in tint)
                    P = leafpoly(px, py, L*S*R.uniform(.75, 1.15), w*S*R.uniform(.8, 1.15), b+(1 if j % 2 else -1)*R.uniform(.4, 1.1)); D.polygon(P, fill=(*col, 255)); D.line([P[0], P[8]], fill=(*[min(255, int(v*1.15)) for v in col], 255), width=3)
        return f
    tile(0, lambda D, S: D.rectangle((0, 0, S, S), fill=(255, 255, 255, 255)), (255,)*3)
    tile(1, twigs(17, .15, .062, 7, .5, 1), (190,)*3); tile(2, twigs(22, .15, .026, 9, .5, 1), (190,)*3); tile(7, twigs(30, .10, .055, 7, .5, 1), (190,)*3)
    tile(4, twigs(24, .11, .085, 6, .62, 1), (210,)*3)
    def cyp(D, S):
        for t in range(26):
            x, y = R.uniform(.2, .8)*S, R.uniform(.35, .95)*S; a = -math.pi/2+R.uniform(-.35, .35); s = R.uniform(.5, 1)
            for j in range(16): u = j/16*.33*S; D.polygon(leafpoly(x+u*math.cos(a), y+u*math.sin(a), .06*S, .017*S, a+(1 if j % 2 else -1)*.5), fill=(int(255*s),)*3+(255,))
    tile(3, cyp, (180,)*3)
    def lav(D, S):
        for t in range(34):
            x = R.uniform(.12, .88)*S; h = R.uniform(.5, .97)*S; x0 = S/2+(x-S/2)*.45; D.line([(x0, S), (x, S-h)], fill=(118, 136, 88, 255), width=7)
            for j in range(13): u = j/13*.24*S; c = R.uniform(.75, 1.1); D.ellipse((x-13+R.uniform(-5, 5), S-h+u-11, x+13+R.uniform(-5, 5), S-h+u+11), fill=(int(150*c), int(122*c), int(196*c), 255))
        for t in range(60): D.polygon(leafpoly(S/2+R.uniform(-.2, .2)*S, S, R.uniform(.2, .42)*S, .02*S, -math.pi/2+R.uniform(-.6, .6)), fill=(110+int(R.uniform(0, 40)), 132, 88, 255))
    tile(5, lav, (135, 120, 160))
    def rose(D, S):
        for t in range(9):
            x, y = R.uniform(.2, .8, 2)*S; r = R.uniform(.09, .14)*S
            for k in range(3):
                for j in range(6): a = j*math.pi/3+k*.5+t; q = r*(1-k*.28); s = 215+k*18; D.ellipse((x+math.cos(a)*q*.55-q*.5, y+math.sin(a)*q*.55-q*.5, x+math.cos(a)*q*.55+q*.5, y+math.sin(a)*q*.55+q*.5), fill=(s, s, s-8, 255), outline=(195, 193, 185, 255), width=3)
    tile(6, rose, (235, 235, 228)); W.save(out+'/leaf.webp', lossless=True, exact=True); print('leaf', os.path.getsize(out+'/leaf.webp')//1024)
