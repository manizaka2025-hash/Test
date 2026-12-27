"""Extends the 'Individual' artwork to the left (mirrored background and table) so it fills the 1540x900 session window."""
from PIL import Image, ImageOps
for n in ('individual','individual_mv'):
    im=Image.open(f'assets/{n}.png').convert('RGBA'); w,h=im.size; W=round(1540/900*h); pad=W-w
    s=im.crop((0,0,200,h)); out=Image.new('RGBA',(W,h)); x=pad; flip=True
    while x>0:
        t=ImageOps.mirror(s) if flip else s; x-=200; out.paste(t,(x,0)); flip=not flip
    out.paste(im,(pad,0)); out.save(f'assets/{n}_wide.png')
