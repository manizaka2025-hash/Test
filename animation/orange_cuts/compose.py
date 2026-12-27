"""Upscale renders to 1080x1920, add counters, mux audio.  compose.py FRAMES_DIR FONT AUDIO OUT [notext] [frame list for stills]"""
import sys, os, subprocess, numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import timeline as T
fd, font, wav, out = sys.argv[1:5]; TEXT = 'notext' not in sys.argv; W, H = 1080, 1920
WHITE, GOLD = (243, 238, 228), (240, 168, 62)
def ft(sz, wt=800, wd=112): f = ImageFont.truetype(font, sz); f.set_variation_by_axes([wt, wd] if f.get_variation_axes()[0]['name'] in (b'Weight', 'Weight') else [wd, wt]); return f
CACHE = {}
def F(sz):
    if sz not in CACHE: CACHE[sz] = ft(sz)
    return CACHE[sz]
g = np.ones((H, W, 1), 'f4'); y = np.arange(H)[:, None, None]
g *= 1-.42*np.clip(1-y/560, 0, 1)**1.3; g *= 1-.45*np.clip((y-1250)/670, 0, 1)**1.3
INFO = []
for st in T.STAGES:                                   # counter values and time since the last change
    T.load(st); last = -99; prev = 1
    for f in range(st['len']):
        if f < st['rew']: n, c = T.n_pieces(st, f+.5)
        else: u = T.sm((f-st['rew'])/(st['len']-3-st['rew'])); n = max(1, round(st['N']**(1-u))); c = round(len(st['cuts'])*(1-u))
        if n > prev: last = f
        prev = n; INFO.append((n, c, f-last, st['rel']+4 <= f < st['rew'], f-st['rel']-4))
def frame(i):
    im = Image.open(f"{fd}/{i:05d}.png").convert('RGB')
    if im.size != (W, H): im = im.resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.6, 55, 2))
    if TEXT:
        im = Image.fromarray((np.asarray(im)*g).astype('u1')); n, c, age, done, da = INFO[i]
        ly = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ly)
        k = 1+.07*np.exp(-age/2.5)+(.16*np.exp(-da/4.)*(da >= 0) if done else 0)
        def t(xy, s, sz, col): d.text(xy, s, font=F(min(sz, int(sz*985/max(985, d.textlength(s, font=F(sz)))))), fill=col+(255,), anchor='ms')
        t((W/2, 318), f"{n:,}", int(208*k), GOLD if done and da < 5 else WHITE); t((W/2, 412), "PIECE" if n == 1 else "PIECES", 76, GOLD)
        t((W/2, 474), f"{c} CUT" + 'S'*(c != 1), 48, WHITE)
        sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sh.putalpha(ly.getchannel('A').filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v*.6)))
        im = im.convert('RGBA'); im.alpha_composite(sh, (0, 5)); im.alpha_composite(ly); im = im.convert('RGB')
    return im
if __name__ == "__main__":
    st = [a for a in sys.argv[5:] if a != 'notext']
    if st:
        for i in map(int, st[0].split(',')): frame(i).save(f"{out}_{i:05d}.png")
        sys.exit()
    n = T.TOTAL; miss = [i for i in range(n) if not os.path.exists(f"{fd}/{i:05d}.png")]; assert not miss, f"missing {miss[:5]}"
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-i', wav, '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
        '-af', 'loudnorm=I=-14:TP=-2:LRA=11,aresample=192000,alimiter=limit=0.74:level=false:attack=2:release=40', '-ar', '48000', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-t', f'{n/30}', out], stdin=subprocess.PIPE)
    with ThreadPoolExecutor(3) as ex:
        for a in range(0, n, 24):
            for im in ex.map(frame, range(a, min(n, a+24))): p.stdin.write(im.tobytes())
    p.stdin.close(); sys.exit(p.wait())
