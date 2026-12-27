"""The site serves two coach photos on white. Drop that white backing (outside the photo only) so all five match."""
from PIL import Image, ImageDraw, ImageFilter, ImageChops
import numpy as np
for n in ('eugene','tim'):
    im=Image.open(f'assets/c_{n}.jpg').convert('RGB'); k=im.copy()
    for c in ((0,0),(im.width-1,0),(0,im.height-1),(im.width-1,im.height-1)): ImageDraw.floodfill(k,c,(255,0,255),thresh=26)
    m=np.array(k); a=Image.fromarray(np.where((m==[255,0,255]).all(2),0,255).astype('uint8')).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.2))
    im.putalpha(a); im.save(f'assets/c_{n}.png')
