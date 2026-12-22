"""Small 2.5D compositor: textured planes in world space, one perspective camera, depth of field, motion blur."""
import math, cv2, numpy as np
cv2.setNumThreads(1)
W, H, FPS, F = 1080, 1920, 30, 1500.0
RED = (200, 20, 28); CREAM = (239, 230, 210); INK = (17, 17, 17)
clamp = lambda x, a=0., b=1.: max(a, min(b, x))
def prog(t, a, b): return clamp((t-a)/(b-a)) if b > a else float(t >= a)
def io(x): return x*x*x*(x*(6*x-15)+10)
def out(x): return 1-(1-x)**4
def inn(x): return x**3
def back(x): c = 1.9; return 1+(c+1)*(x-1)**3+c*(x-1)**2
def lerp(a, b, k): return a+(b-a)*k
def keys(t, *kv, e=io):
    """keys(t, (t0, v0), (t1, v1), ...) with eased segments"""
    if t <= kv[0][0]: return kv[0][1]
    for (a, x), (b, y) in zip(kv, kv[1:]):
        if t < b: return lerp(x, y, e(prog(t, a, b)))
    return kv[-1][1]

class Tex:
    """premultiplied RGBA uint8 with mip chain; (w, h) = logical size, pad = shadow margin"""
    def __init__(s, rgba, pad=0):
        s.pad = pad; s.w, s.h = rgba.shape[1]-2*pad, rgba.shape[0]-2*pad
        s.mips = [rgba]
        while min(rgba.shape[:2]) > 24 and len(s.mips) < 7:
            rgba = cv2.resize(rgba, (max(1, rgba.shape[1]//2), max(1, rgba.shape[0]//2)), interpolation=cv2.INTER_AREA); s.mips.append(rgba)

class Cam:
    def __init__(s, x=0, y=0, z=0, roll=0, yaw=0, pitch=0, focus=None, dof=1., f=F):
        s.x, s.y, s.z, s.f, s.dof = x, y, z, f, dof; s.focus = focus if focus is not None else 0
        a, b, c = [math.radians(v) for v in (yaw, pitch, roll)]
        Y = np.array([[math.cos(a), 0, -math.sin(a)], [0, 1, 0], [math.sin(a), 0, math.cos(a)]])
        X = np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]])
        Z = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
        s.R = Z @ X @ Y
    def view(s, P): return (P-np.array([s.x, s.y, s.z-F])) @ s.R.T
    def project(s, P):
        q = s.view(np.atleast_2d(np.asarray(P, float))); d = np.maximum(q[:, 2], 1)
        return np.stack([q[:, 0]/d*s.f+W/2, q[:, 1]/d*s.f+H/2, q[:, 2]], 1)

class Layer:
    __slots__ = "tex x y z s r op blur yaw tint add id fixed sx".split()
    def __init__(l, tex, x, y, z=0, w=None, r=0, op=1., blur=0, yaw=0, tint=None, add=False, id=0, s=1., boil=True, sx=1.):
        """x, y, w are given in screen px as seen from the home camera, z moves the plane deeper (+) or nearer (-)"""
        k = (F+z)/F; l.tex, l.x, l.y, l.z = tex, x*k, y*k, z
        l.s = (w/tex.w if w else 1.)*k*s; l.r, l.op, l.blur, l.yaw, l.tint, l.add, l.id, l.fixed, l.sx = r, op, blur, yaw, tint, add, id, not boil, sx
    def corners(l, t, pad=True):
        p = l.tex.pad if pad else 0; a, b = (l.tex.w/2+p)*l.s*l.sx, (l.tex.h/2+p)*l.s
        r, dx, dy = l.r, 0, 0
        if not l.fixed:                                   # stop-motion "boil", 8 fps
            q = np.random.RandomState((int(t*8)*7919+l.id*131+int(l.tex.w)) % 2**31).uniform(-1, 1, 3); r += q[0]*.22; dx, dy = q[1]*1.4, q[2]*1.4
        c, s = math.cos(math.radians(r)), math.sin(math.radians(r)); cy, sy = math.cos(math.radians(l.yaw)), math.sin(math.radians(l.yaw))
        return np.array([[(u*c-v*s)*cy+l.x+dx, u*s+v*c+l.y+dy, l.z+(u*c-v*s)*sy] for u, v in ((-a, -b), (a, -b), (a, b), (-a, b))])

def draw(img, layers, cam, t, alpha=None):
    """img float32 HxWx3 (0..255); alpha optional coverage buffer"""
    for l in sorted(layers, key=lambda l: -l.z):
        if l.op <= .004: continue
        P = cam.project(l.corners(t)); d = P[:, 2]
        if d.min() < 60: continue
        x0, y0, x1, y1 = P[:, 0].min(), P[:, 1].min(), P[:, 0].max(), P[:, 1].max()
        dm = d.mean(); fd = cam.focus-cam.z+F
        sig = min(42., abs(1/dm-1/max(fd, 80))*17000*cam.dof)+l.blur
        m = 3*sig+2; X0, Y0, X1, Y1 = int(max(0, x0-m)), int(max(0, y0-m)), int(min(W, x1+m)), int(min(H, y1+m))
        if X1-X0 < 2 or Y1-Y0 < 2: continue
        q = 1 if sig < 2.5 else 2 if sig < 6 else 4 if sig < 14 else 8
        ow, oh = (X1-X0+q-1)//q, (Y1-Y0+q-1)//q
        side = max(np.linalg.norm(P[1, :2]-P[0, :2]), np.linalg.norm(P[2, :2]-P[1, :2]))/q
        full = max(l.tex.mips[0].shape[:2]); lv = int(clamp(math.floor(math.log2(max(full/max(side, 1), 1))+.35), 0, len(l.tex.mips)-1))
        T = l.tex.mips[lv]; h, w = T.shape[:2]
        M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), np.float32((P[:, :2]-[X0, Y0])/q))
        o = cv2.warpPerspective(T, M, (ow, oh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        if sig > .6: o = cv2.GaussianBlur(o, (0, 0), sig/q)
        if q > 1: o = cv2.resize(o, (ow*q, oh*q), interpolation=cv2.INTER_LINEAR)[:Y1-Y0, :X1-X0]
        o = o.astype("f4")
        if l.op < 1: o *= l.op
        A = o[..., 3:]*(1/255.); C = o[..., :3]
        if l.tint is not None: C = A*np.array(l.tint, "f4")
        R = img[Y0:Y1, X0:X1]
        if l.add: R += C
        else: R *= 1-A; R += C
        if alpha is not None: 
            a = alpha[Y0:Y1, X0:X1]; a *= 1-A[..., 0]; a += A[..., 0]
    return img

def screen_mask_circle(cx, cy, r, soft=2.):
    y, x = np.ogrid[:H, :W]; return np.clip((r-np.sqrt((x-cx)**2+(y-cy)**2))/soft+.5, 0, 1).astype("f4")[..., None]
