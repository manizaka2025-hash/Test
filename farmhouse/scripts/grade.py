"""Camera finish: halation/bloom, slight lateral CA, vignette, film grain.  grade.py in_dir out_dir"""
import sys, glob, os, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, zoom
src, dst = sys.argv[1:3]; rg = np.random.default_rng(1)
for f in sorted(glob.glob(src+"/[0-9]*.png")):
    a = np.asarray(Image.open(f).convert("RGB"), np.float32)/255; h, w, _ = a.shape; lin = a**2.2*1.16
    hi = np.clip(lin-.72, 0, None); lin = lin + .35*np.stack([gaussian_filter(hi[..., c], s) for c, s in enumerate((w/110, w/140, w/160))], -1) + .010*(np.stack([gaussian_filter(lin[..., c], w/28) for c in range(3)], -1)-lin)
    y, x = np.mgrid[0:h, 0:w]; r2 = ((x-w/2)**2+(y-h/2)**2)/((w/2)**2+(h/2)**2); lin *= (1-.20*r2**1.3)[..., None]
    for c, k in ((0, 1.0006), (2, .9994)):
        from scipy.ndimage import map_coordinates; lin[..., c] = map_coordinates(lin[..., c], [(y-h/2)/k+h/2, (x-w/2)/k+w/2], order=1, mode='nearest')
    o = np.clip(lin, 0, 1)**(1/2.2); L = o.mean(-1); g = gaussian_filter(rg.normal(0, 1, (h, w)), .55); g /= g.std(); gc = rg.normal(0, 1, (h, w, 3))
    o += (.006*g[..., None]+.002*gc)*(1-.6*L[..., None]); Image.fromarray((np.clip(o, 0, 1)*255+.5).astype(np.uint8)).save(os.path.join(dst, os.path.basename(f)[:-4]+".jpg"), quality=95, subsampling=0); print(f)
