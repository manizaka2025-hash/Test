import sys,os,io,base64,json,numpy as np
from PIL import Image,ImageFilter,ImageDraw
from scipy.ndimage import binary_dilation,gaussian_filter
L=dict(mic='1f399',mic2='1f3a4',phones='1f3a7',scis='2702',eye='1f441',ear='1f442',mouth='1f444',brain='1f9e0',clap='1f3ac',film='1f39e',cam='1f3a5',vcam='1f4f9',tv='1f4fa',tel='260e',hour='231b',magnet='1f9f2',pop='1f37f',rocket='1f680',bomb='1f4a3',fire='1f525',point='1f449',bulb='1f4a1',letter='1f48c',door='1f6aa',broom='1f9f9',book='1f4d6',vhs='1f4fc',dog='1f436',gem='1f48e',target='1f3af',coaster='1f3a2',balloon='1f388',pin='1f4cc',eyes='1f440',moai='1f5ff',puzzle='1f9e9',slider='1f39a',mask='1f3ad',bag='1f4b0',chair='1fa91',ladder='1fa9c',phone='1f4f1',flower='1f33b',wave='1f30a',disc='1f4bf',radio='1f4fb')
A='package/assets/';fs=os.listdir(A);o={};n=[]
def sharpdots(g,cell,ang):
    h,w=g.shape;y,x=np.mgrid[:h,:w];c,s=np.cos(ang),np.sin(ang);u=(x*c+y*s)*np.pi/cell;v=(-x*s+y*c)*np.pi/cell
    t=.5+.25*(np.cos(u*2)+np.cos(v*2));return np.clip((g-t*.92-.02)*4+.5,0,1)
for k,c in L.items():
    f=[x for x in (c+'.webp',c+'-fe0f.webp') if x in fs]
    if not f: n.append(k);continue
    im=Image.open(A+f[0]).convert('RGBA');bb=im.getchannel('A').getbbox();im=im.crop(bb);z=560/max(im.size);im=im.resize((int(im.width*z),int(im.height*z)),Image.LANCZOS);p=34
    q=Image.new('RGBA',(im.width+2*p,im.height+2*p));q.paste(im,(p,p));a=np.asarray(q)/255.;al=a[...,3];g=(a[...,:3]@[.3,.59,.11]);m=al>.5
    lo,hi=np.percentile(g[m],[3,97]);g=np.clip((g-lo)/(hi-lo+.01),0,1);b=gaussian_filter(g,9);g=np.clip(g+(g-b)*1.2,0,1)**.9*.9+.06
    d=sharpdots(g,8,.78);o[k]=[];
    e=lambda r:np.clip(gaussian_filter(binary_dilation(m,iterations=r).astype(float),1.6)*2.2-.6,0,1)
    out=e(15)                                    # die-cut paper edge
    ink=np.array([.11,.09,.10]);pap=np.array([.97,.95,.90]);t=(d*al+(1-al))[...,None];rgb=ink*(1-t)+pap*t
    bw=Image.fromarray((np.dstack([rgb,out])*255).astype('uint8'))
    pure=np.dstack([np.zeros_like(rgb)+ink,(1-d)*al]);dots=Image.fromarray((pure*255).astype('uint8'))
    sh=Image.fromarray((np.dstack([np.ones_like(rgb),al])*255).astype('uint8'))
    r=[]
    for im2 in(bw,dots,sh): s=io.BytesIO();im2.save(s,'WEBP',quality=82,method=4);r.append('data:image/webp;base64,'+base64.b64encode(s.getvalue()).decode())
    o[k]=[bw.width,bw.height,*r]
    globals().setdefault('IM',{})[k]=bw
open(sys.argv[1],'w').write('const CUTS='+json.dumps(o)+';\n')
S=Image.new('RGB',(12*160,4*160),(200,120,60));d=ImageDraw.Draw(S)
for i,(k,im) in enumerate(IM.items()): t=im.copy();t.thumbnail((150,150));S.paste(t,(i%12*160,i//12*160),t);d.text((i%12*160,i//12*160),k)
S.save('sheet.png');print('missing',n,os.path.getsize(sys.argv[1])//1024,'KB')
