"""Head cut-outs + speed-ramped intro frames for face.js. usage: make_face.py <dir with src/NNN.jpg and mNNN.npy mattes>  (mattes: isnet-general-use)"""
import sys,site;sys.path.append(site.getusersitepackages())
import cv2,numpy as np,base64,json
A=sys.argv[1];X,Y,WW,HH=70,240,600,820
EY={690:(219,411,366,417,284)}
b64=lambda e,im,*p:base64.b64encode(cv2.imencode(e,im,list(p))[1]).decode()
P=[]
for n,e in EY.items():
    c=cv2.imread(f'{A}/src/{n:03d}.jpg')[Y:Y+HH,X:X+WW].astype(np.float32);m=np.load(f'{A}/m{n}.npy')
    k=cv2.erode((m>.95).astype(np.uint8),np.ones((5,5))).astype(np.float32);w=cv2.GaussianBlur(k,(0,0),5)+1e-4;inner=cv2.GaussianBlur(c*k[...,None],(0,0),5)/w[...,None]          # edge pixels take the colour just inside them: no peach fringe
    c=np.where(k[...,None]>0,c,np.where(w[...,None]>.02,inner,c));P.append(dict(e=e,s=b64('.webp',np.dstack([c,m*255]).clip(0,255).astype(np.uint8),cv2.IMWRITE_WEBP_QUALITY,92)))
B=60/112.5;F=60;out=[];SL=float(sys.argv[2]) if len(sys.argv)>2 else 1;n1=round(7.4*SL*B*F);n2=round(8.0*SL*B*F)                 # beats 0-7.4 pieces roll in, -8 the head turns to camera
def src(i):
    if i<=n1: u=i/n1;return 638*(.6*u+.4*(1-(1-u)**2))
    return 638+22*min(1,(i-n1)/(n2-n1))
REP=1
if SL==0:                                                              # 0 = the clip untouched, 1:1 (30 fps shown twice at 60)
    REP=2;n2=0;out=[b64('.jpg',cv2.imread(f'{A}/src/{f:03d}.jpg'),cv2.IMWRITE_JPEG_QUALITY,90) for f in range(1,673)]
for i in range(n2):
    a,b=src(i),src(i+.6);fs=range(int(a),max(int(a)+1,int(np.ceil(b))));im=np.mean([cv2.imread(f'{A}/src/{min(726,max(1,f+1)):03d}.jpg').astype(np.float32) for f in fs],0)   # real shutter blur: average what passes
    out.append(b64('.jpg',im.astype(np.uint8),cv2.IMWRITE_JPEG_QUALITY,88))
last=b64('.jpg',cv2.imread(f'{A}/src/690.jpg'),cv2.IMWRITE_JPEG_QUALITY,93)
open('face_data_slow.js' if SL!=1 else 'face_data.js','w').write('window.FACE='+json.dumps(dict(rep=REP,poses=P,intro=out,last=last)));print(len(out),'intro frames')
