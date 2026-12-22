"""finish.py <frames dir> <out.mp4>: exposure, bloom, light vignette, grain, 1080x1920 H.264 at 24 fps."""
import glob, subprocess, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
W, H = 1080, 1920
y, x = np.mgrid[-1:1:H*1j, -1:1:W*1j]
VIG = (1 - .20 * np.clip((x*x*.8 + y*y) / 1.8, 0, 1) ** 1.3)[..., None].astype('f')

def frame(a):
    i, p = a
    im = np.asarray(Image.open(p).convert('RGB').resize((W, H), Image.LANCZOS), 'f') / 255
    im = np.clip(1 - (1 - im) ** 1.22, 0, 1)                       # lift exposure, whites stay white
    small = np.clip(im[::4, ::4] - .62, 0, 1) * 1.5
    g = np.stack([gaussian_filter(small[..., c], 9) for c in range(3)], -1)
    g = np.asarray(Image.fromarray((np.clip(g, 0, 1) * 255).astype('u1')).resize((W, H), Image.BICUBIC), 'f') / 255
    im = (1 - (1 - im) * (1 - .55 * g)) * VIG
    im = im + np.random.default_rng(i).normal(0, .006, (H, W, 1))
    return (np.clip(im, 0, 1) * 255 + .5).astype('u1').tobytes()

if __name__ == '__main__':
    d, out = sys.argv[1:3]
    fs = sorted(glob.glob(d + '/A_*.png')) + sorted(glob.glob(d + '/B_*.png'))
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '24', '-i', '-',
        '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17',
        '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    with Pool(3) as p:
        for b in p.imap(frame, enumerate(fs)): ff.stdin.write(b)
    ff.stdin.close(); sys.exit(ff.wait())
