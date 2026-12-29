"""Builds rigged, clothed, animated people from MakeHuman (CC0) data and CMU motion capture.
Usage: python build_people.py <Mia|Leo> <out_dir>      (needs: bpy numpy pillow opencv-python-headless scipy)
Source folders are set just below."""
import bpy, sys, os, json, gzip, re, math
import numpy as np, cv2
from scipy.spatial.transform import Rotation as Rot
from mathutils import Matrix, Vector
H = os.environ.get
MP = H("MPFB", "/home/user/makehumancommunity/mpfb2/src/mpfb/data")
MH = H("MHDATA", "/home/user/makehumancommunity/makehuman/makehuman/data")
AS = H("MHASSETS", "/home/user/dmaugis/makehuman-py3-assets/base")
TX = H("TEXTURES", "/tmp/claude-0/s/058858261077/scratchpad/mh/npm/ara3d-data-1.4.0/package/assets/textures")
CMU = H("CMU", "/home/user/una-dinosauria/cmu-mocap/data")
who, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)

PEOPLE = {
 "Mia": dict(sex="female", race={"asian": .55, "caucasian": .45}, skin="skin_young_asian_female.jpg", unit="asian",
   muscle=.5, weight=.42, height=.12, eye="eyes_darkbrown.png", brow="eyebrow001", lash="eyelashes02",
   hair=("ponytail01", "hair_ponytail01.png", (.62, .52, .47)), outfit="female_casualsuit01", shoes="shoes04",
   detail={"nose/nose-scale-horiz-decr": .2, "chin/chin-width-decr": .25, "cheek/l-cheek-bones-incr": .3, "cheek/r-cheek-bones-incr": .3, "head/head-oval": .35, "mouth/mouth-angles-up": .55, "eyes/l-eye-scale-incr": .15, "eyes/r-eye-scale-incr": .15},
   shirt=(150, 62, 46), walk="16_15", idle=("111_28", 235), talk="19_08", argue="19_10"),
 "Leo": dict(sex="male", race={"african": .7, "caucasian": .3}, skin="skin_young_african_male.jpg", unit="african",
   muscle=.62, weight=.5, height=.12, eye="eyes_brown.png", brow="eyebrow001", lash="eyelashes01",
   hair=None, outfit="male_casualsuit06", shoes="shoes01",
   detail={"chin/chin-width-incr": .25, "chin/chin-prominent-incr": .2, "head/head-rectangular": .3, "nose/nose-scale-horiz-decr": .2},
   shirt=(196, 190, 178), walk="35_01", idle=("111_28", 0), talk="18_08", argue="18_10")}
C = PEOPLE[who]

# ---------- MakeHuman file formats ----------
def read_obj(p):
    v, vt, f, g, cur = [], [], [], [], "body"
    for l in open(p, encoding="utf8", errors="ignore"):
        q = l.split()
        if not q: continue
        if q[0] == "v": v.append(list(map(float, q[1:4])))
        elif q[0] == "vt": vt.append(list(map(float, q[1:3])))
        elif q[0] == "g": cur = q[1] if len(q) > 1 else cur
        elif q[0] == "f": f.append([tuple(int(x)-1 for x in (c.split("/")+["1"])[:2]) for c in q[1:]]); g.append(cur)
    return np.array(v), np.array(vt), f, g
def target(p, V, k):
    n = 0
    with gzip.open(f"{MP}/targets/{p}.target.gz", "rt") as fh:
        for l in fh:
            q = l.split()
            if len(q) == 4 and q[0][0] != "#": V[int(q[0])] += k*np.array(list(map(float, q[1:]))); n += 1
    return n
def read_mhclo(p):
    d = {"scale": {}, "ref": [], "del": set()}; mode = None
    for l in open(p, encoding="utf8", errors="ignore"):
        q = l.split()
        if not q or q[0][0] == "#": continue
        if q[0] == "verts": mode = "v"; continue
        if q[0] == "delete_verts": mode = "d"; continue
        if re.match(r"[a-z]", q[0]):
            if q[0][1:] == "_scale": d["scale"][q[0][0]] = (int(q[1]), int(q[2]), float(q[3]))
            if q[0] == "obj_file": d["obj"] = q[1]
            continue
        if mode == "v":
            d["ref"].append(([int(q[0])]*3, [1, 0, 0], [0, 0, 0]) if len(q) == 1 else (list(map(int, q[:3])), list(map(float, q[3:6])), list(map(float, q[6:9]))))
        elif mode == "d":
            s = " ".join(q); 
            for a, b in re.findall(r"(\d+)(?:\s*-\s*(\d+))?", s): d["del"].update(range(int(a), int(b or a)+1))
    d["i"], d["w"], d["o"] = (np.array([r[j] for r in d["ref"]]) for j in range(3)); return d
def fit(d, V, S=None):
    S = V if S is None else S
    s = [abs(S[a][i]-S[b][i])/k if (t := d["scale"].get("xyz"[i])) and (a := t[0]) is not None and (b := t[1]) is not None and (k := t[2]) else 1 for i in range(3)]
    return (V[d["i"]]*d["w"][:, :, None]).sum(1)+d["o"]*np.array(s)

# ---------- body shape ----------
base, bvt, bf, bg = read_obj(f"{MP}/3dobjs/base.obj"); V = base.copy(); sx = C["sex"]
AGE = {"young": .88, "old": .12}
def split(x, lo, mid, hi): return {lo: max(0, 1-2*x), mid: 1-abs(2*x-1), hi: max(0, 2*x-1)}
MU, WE = split(C["muscle"], "minmuscle", "averagemuscle", "maxmuscle"), split(C["weight"], "minweight", "averageweight", "maxweight")
for a, ka in AGE.items():
    for r, kr in C["race"].items(): target(f"macrodetails/{r}-{sx}-{a}", V, ka*kr)
    for m, km in MU.items():
        for w, kw in WE.items():
            k = ka*km*kw
            if k < 1e-4: continue
            target(f"macrodetails/universal-{sx}-{a}-{m}-{w}", V, k)
            h = C["height"]; target(f"macrodetails/height/{sx}-{a}-{m}-{w}-{'max' if h > 0 else 'min'}height", V, k*abs(h))
            target(f"macrodetails/proportions/{sx}-{a}-{m}-{w}-idealproportions", V, k*.5)
for p, k in C["detail"].items(): target(p, V, k)

# ---------- expressions, blended from facial muscle units ----------
U = {
 "Smile": {"mouth-corner-puller": .8, "mouth-part-later": .12, "mouth-upward-retraction": .06, "eye-left-slit": .3, "eye-right-slit": .3,
           "eyebrows-left-extern-up": .12, "eyebrows-right-extern-up": .12, "nose-left-dilatation": .15, "nose-right-dilatation": .15},
 "Angry": {"eyebrows-left-down": 1, "eyebrows-right-down": 1, "mouth-compression": .5, "mouth-depression": .55, "nose-left-elevation": .55, "nose-right-elevation": .55,
           "nose-left-dilatation": .6, "nose-right-dilatation": .6, "eye-left-slit": .42, "eye-right-slit": .42, "nose-compression": .35, "neck-platysma": .35},
 "Blink": {"eye-left-closure": 1, "eye-right-closure": 1},
 "Talk": {"mouth-open": .26}}
E = {}
for n, us in U.items():
    X = V.copy()
    for u, k in us.items(): target(f"expression/units/{C['unit']}/{u}", X, k)
    E[n] = X

# ---------- skeleton from joint cubes ----------
rig = json.load(open(f"{MP}/rigs/standard/rig.cmu_mb.json")); cubes = {}
for f, g in zip(bf, bg):
    if g.startswith("joint-"): cubes.setdefault(g, set()).update(c[0] for c in f)
def joint(e): return V[sorted(cubes[e["cube_name"]])].mean(0) if e["strategy"] == "CUBE" else V[e["vertex_indices"]].mean(0)
names = []
def order(n):
    if n in names: return
    if rig[n]["parent"]: order(rig[n]["parent"])
    names.append(n)
for n in rig: order(n)
head, tail = {n: joint(rig[n]["head"]) for n in names}, {n: joint(rig[n]["tail"]) for n in names}
WG = np.zeros((len(V), len(names)))
for n, l in json.load(open(f"{MP}/rigs/standard/weights.cmu_mb.json"))["weights"].items():
    for i, w in l: WG[int(i), names.index(n)] = w

# ---------- parts ----------
def clo(p):
    d = read_mhclo(p); o = read_obj(os.path.join(os.path.dirname(p), d["obj"])); d["vt"], d["f"] = o[1], o[2]; assert len(o[0]) == len(d["i"]), p; return d
parts = {"Eyes": clo(f"{MH}/eyes/high-poly/high-poly.mhclo"), "Eyebrows": clo(f"{AS}/eyebrows/{C['brow']}/{C['brow']}.mhclo"),
  "Eyelashes": clo(f"{AS}/eyelashes/{C['lash']}/{C['lash']}.mhclo"), "Teeth": clo(f"{AS}/teeth/teeth_base/teeth_base.mhclo"),
  "Tongue": clo(f"{AS}/tongue/tongue01/tongue01.mhclo"), 
  "Outfit": clo(f"{AS}/clothes/{C['outfit']}/{C['outfit']}.mhclo"), "Shoes": clo(f"{AS}/clothes/{C['shoes']}/{C['shoes']}.mhclo")}
if C["hair"]: hair, htex, hcol = C["hair"]; parts["Hair"] = clo(f"{AS}/hair/{hair}/{hair}.mhclo")     # else: close-cropped hair painted on the skin
hide = parts["Outfit"]["del"] | parts["Shoes"]["del"]
geo = {"Skin": (V, bvt, [f for f, g in zip(bf, bg) if g == "body" and any(c[0] not in hide for c in f) and max(V[c[0]][1] for c in f) > V[:, 1].min()+7], {k: X for k, X in E.items()}, WG)}
for n, d in parts.items():
    ex = {} if n in ("Outfit", "Shoes") else {k: fit(d, X, V) for k, X in E.items()}
    w = (WG[d["i"]]*np.clip(d["w"], 0, None)[:, :, None]).sum(1)
    if n in ("Eyes", "Eyebrows", "Eyelashes", "Teeth", "Tongue"): w[:] = 0; w[:, names.index("Head")] = 1
    geo[n] = (fit(d, V), d["vt"], d["f"], ex, w)
floor = geo["Shoes"][0][:, 1].min()
if who == "Mia":                                                 # slim jeans: drop the socks that would poke through
    g_ = geo["Shoes"]; geo["Shoes"] = (g_[0], g_[1], [f for f in g_[2] if np.mean([g_[0][c[0]][1] for c in f])-floor < 1.15], *g_[3:])
conv = lambda P: np.stack([P[..., 0], -P[..., 2], P[..., 1]-floor], -1)*.1     # decimetres, Y up -> metres, Z up
print("HEIGHT", who, round((V[[i for f, g in zip(bf, bg) if g == 'body' for i, _ in f]][:, 1].max()-floor)*.1, 3))

# ---------- textures ----------
def load(n, size=None):
    im = cv2.imread(f"{TX}/{n}", cv2.IMREAD_UNCHANGED); return cv2.resize(im, (size, size), interpolation=cv2.INTER_AREA) if size else im
def put(n, im, q=90):
    p = f"{OUT}/{who}_{n}"; cv2.imwrite(p, im, [cv2.IMWRITE_JPEG_QUALITY, q] if p.endswith("jpg") else []); return p
def uvmask(vt, faces, s, grow):
    m = np.zeros((s, s), np.uint8)
    for f in faces: cv2.fillConvexPoly(m, np.array([[vt[c[1]][0]*s, (1-vt[c[1]][1])*s] for c in f]).round().astype(np.int32), 255)
    return cv2.dilate(m, np.ones((grow, grow), np.uint8))
skin = load(C["skin"]); m = uvmask(bvt, geo["Skin"][2], skin.shape[0], 13); mean = skin[m > 0].mean(0)
skin[m == 0] = mean                                              # only the visible skin (face, neck, arms, hands) is kept
g = cv2.cvtColor(skin, cv2.COLOR_BGR2GRAY).astype(np.float32)/255; hp = cv2.GaussianBlur(g, (0, 0), 1)-cv2.GaussianBlur(g, (0, 0), 9)
def normal(h, k): 
    dx, dy = cv2.Sobel(h, cv2.CV_32F, 1, 0), cv2.Sobel(h, cv2.CV_32F, 0, 1); N = np.dstack([-dx*k, dy*k, np.ones_like(h)]); N /= np.linalg.norm(N, axis=2, keepdims=True)
    return ((N[..., ::-1]*.5+.5)*255).round().astype(np.uint8)
tex = {"Skin": (put("skin.jpg", skin, 92), put("skin_n.jpg", normal(hp, 2.2)))}
o = load(f"outfit_{C['outfit']}.jpg", 2048); shirt = uvmask(parts["Outfit"]["vt"], parts["Outfit"]["f"], 2048, 1)
hsv = cv2.cvtColor(o, cv2.COLOR_BGR2HSV); y = np.arange(2048)[:, None]*np.ones((1, 2048))
LOGOS = []
def logo(x0, y0, x1, y1):                                        # remove the printed logo, keep the cloth shading
    global o; LOGOS.append((x0, y0, x1, y1)); k = np.zeros((2048, 2048), np.uint8); k[y0:y1, x0:x1] = 255; o = cv2.inpaint(o, k, 5, cv2.INPAINT_TELEA)
if who == "Mia":
    top = (y < 860) | ((np.arange(2048)[None, :] > 1480) & (y > 1100) & (y < 1800)); logo(1420, 290, 1800, 680)
else: top = y < 880; logo(400, 200, 720, 380); logo(880, 200, 1360, 460)
bg = (hsv[..., 2] > 190) & (hsv[..., 1] < 26) & (y > (0 if who == "Mia" else 900)); bg = cv2.dilate(bg.astype(np.uint8), np.ones((9, 9)))   # bleed cloth past its seams
_, lab = cv2.distanceTransformWithLabels(bg, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); src = np.zeros((lab.max()+1, 3), np.uint8); src[lab[bg == 0]] = o[bg == 0]; o = np.where(bg[..., None] > 0, src[lab], o)
L = cv2.cvtColor(o, cv2.COLOR_BGR2GRAY).astype(np.float32); fine = L-cv2.GaussianBlur(L, (0, 0), 25); fine = np.clip(fine, -28, 28)
col = np.array(C["shirt"][::-1], np.float32)[None, None]*(1+fine[..., None]/190); o = np.where(top[..., None], np.clip(col, 0, 255), o).astype(np.uint8)
on = load(f"outfit_{C['outfit']}_normal.jpg", 1024)
for x0, y0, x1, y1 in LOGOS:                                     # and flatten its embossing
    a = np.zeros((1024, 1024), np.float32); a[y0//2:y1//2, x0//2:x1//2] = 1; a = cv2.GaussianBlur(a, (0, 0), 8)[..., None]; soft = cv2.GaussianBlur(on, (0, 0), 22); on = (on*(1-a)+soft*a).astype(np.uint8)
tex["Outfit"] = (put("outfit.jpg", o), put("outfit_n.jpg", on))
s = load(f"outfit_{C['shoes']}.jpg", 1024); tex["Shoes"] = (put("shoes.jpg", np.clip(s*1.0, 0, 255).astype(np.uint8)), None)
if C["hair"]:
    h = load(htex, 1024); h[..., :3] = np.clip(h[..., :3]*np.array(hcol[::-1]), 0, 255); tex["Hair"] = (put("hair.png", h), None)
tex["Eyes"] = (put("eyes.png", load(C["eye"], 512)), None); tex["Eyebrows"] = (put("brows.png", load(f"eyebrows_{C['brow']}.png", 512)), None)
tex["Eyelashes"] = (put("lashes.png", load(f"eyelashes_{C['lash']}.png", 512)), None)
tex["Teeth"] = (put("teeth.png", (load("teeth_teeth_base.png", 512)[..., :3]*np.array([.72, .8, .84])).astype(np.uint8)), None); tex["Tongue"] = (put("tongue.jpg", load("tongue_tongue01.jpg", 256)), None)

# ---------- Blender objects ----------
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.fps = 30
RO = {"Skin": .52, "Outfit": .88, "Shoes": .5, "Hair": .48, "Eyes": .08, "Eyebrows": .8, "Eyelashes": .8, "Teeth": .25, "Tongue": .4}
def material(n):
    m = bpy.data.materials.new(f"{who} {n}")
    if not m.node_tree: m.use_nodes = True
    t = m.node_tree; p = next(x for x in t.nodes if x.type == 'BSDF_PRINCIPLED'); p.inputs["Roughness"].default_value = RO[n]
    i = t.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(tex[n][0]); t.links.new(i.outputs[0], p.inputs["Base Color"])
    if n in ("Hair", "Eyebrows", "Eyelashes", "Eyes"): t.links.new(i.outputs[1], p.inputs["Alpha"])
    if n == "Skin": p.inputs["Subsurface Weight"].default_value = .12; p.inputs["Subsurface Scale"].default_value = .01
    if tex[n][1]:
        j = t.nodes.new("ShaderNodeTexImage"); j.image = bpy.data.images.load(tex[n][1]); j.image.colorspace_settings.name = "Non-Color"
        k = t.nodes.new("ShaderNodeNormalMap"); k.inputs[0].default_value = .6; t.links.new(j.outputs[0], k.inputs[1]); t.links.new(k.outputs[0], p.inputs["Normal"])
    return m
arm = bpy.data.armatures.new(f"{who} Rig"); AO = bpy.data.objects.new(f"{who}", arm); S.collection.objects.link(AO); bpy.context.view_layer.objects.active = AO
bpy.ops.object.mode_set(mode='EDIT')
for n in names:
    b = arm.edit_bones.new(n); b.head, b.tail, b.roll = conv(head[n]), conv(tail[n]), rig[n]["roll"]
    if rig[n]["parent"]: b.parent = arm.edit_bones[rig[n]["parent"]]
bpy.ops.object.mode_set(mode='OBJECT')
for n, (P, vt, F, ex, w) in geo.items():
    used = sorted({c[0] for f in F for c in f}); ix = {u: i for i, u in enumerate(used)}
    me = bpy.data.meshes.new(f"{who} {n}"); me.from_pydata(conv(P[used]).tolist(), [], [[ix[c[0]] for c in f] for f in F])
    uv = me.uv_layers.new(name="UVMap"); uv.data.foreach_set("uv", [x for f in F for c in f for x in vt[c[1]]])
    me.materials.append(material(n)); me.shade_smooth(); ob = bpy.data.objects.new(f"{who} {n}", me); S.collection.objects.link(ob); ob.parent = AO
    ww = w[used]; ww = ww/np.maximum(ww.sum(1, keepdims=True), 1e-9)
    for j in range(len(names)):
        nz = np.nonzero(ww[:, j] > .004)[0]
        if len(nz):
            vg = ob.vertex_groups.new(name=names[j])
            for i in nz: vg.add([int(i)], float(ww[i, j]), 'REPLACE')
    if ex:
        ob.shape_key_add(name="Basis")
        for k, X in ex.items():
            kb = ob.shape_key_add(name=k); kb.value = 0; kb.data.foreach_set("co", conv(X[used]).ravel())
    ob.modifiers.new("Armature", 'ARMATURE').object = AO
    print("PART", n, len(used), len(F), "unweighted", int((w[used].sum(1) < 1e-6).sum()))

# ---------- motion capture ----------
def bvh(f):
    J, st, off, ch = [], [], {}, {}; par = {}; L = open(f"{CMU}/{int(f.split('_')[0]):03d}/{f}.bvh").read().split("\n"); i = 0; cur = None
    while not L[i].startswith("MOTION"):
        q = L[i].split(); i += 1
        if not q: continue
        if q[0] in ("ROOT", "JOINT"): cur = q[1]; par[cur] = st[-1] if st else None; J.append(cur)
        elif q[0] == "End": cur = "END"; 
        elif q[0] == "{": st.append(cur)
        elif q[0] == "}": st.pop()
        elif q[0] == "OFFSET" and cur != "END": off[cur] = np.array(list(map(float, q[1:4])))
        elif q[0] == "OFFSET": off["END "+st[-2]] = np.array(list(map(float, q[1:4])))
    D = np.array([list(map(float, l.split())) for l in L[i+3:] if l.strip()]); D = np.concatenate([D[:1], D[1::4]])   # 120 -> 30 fps, keep the T-pose frame
    q, c = {}, 3
    for j in J: r = Rot.from_euler("ZYX", D[:, c:c+3], degrees=True); c += 3; q[j] = r if par[j] is None else q[par[j]]*r
    return J, par, off, q, D[:, :3]
Q = Rot.from_matrix([[1, 0, 0], [0, 0, -1], [0, 1, 0]])          # Y up -> Z up
rest = {n: Rot.from_matrix(np.array(arm.bones[n].matrix_local.to_3x3())) for n in names}
def align(a, b): a, b = a/np.linalg.norm(a), b/np.linalg.norm(b); x = np.cross(a, b); s = np.linalg.norm(x); return Rot.identity() if s < 1e-6 else Rot.from_rotvec(x/s*math.atan2(s, a@b))
LIMB = {f"{s}{p}": f"{s}{c}" for s in ("Left", "Right") for p, c in (("Arm", "ForeArm"), ("ForeArm", "Hand"), ("UpLeg", "Leg"), ("Leg", "Foot"))}
def retarget(f):
    J, par, off, q, pos = bvh(f); N = len(pos); W = {}
    fix = {n: Rot.identity() for n in names}
    for n, c in LIMB.items():
        want = Q.apply(q[n][0].apply(off[c])); have = conv(tail[n])-conv(head[n]); fix[n] = align(have, want)
    for s in ("Left", "Right"):
        for n in (s+"Hand", s[0]+"Thumb", s+"FingerBase", s+"HandFinger1"): fix[n] = fix[s+"ForeArm"]
    for n in names:
        d = q[n]*q[n][0].inv() if n in q else q[rig[n]["parent"]]*q[rig[n]["parent"]][0].inv()
        W[n] = (Q*d*Q.inv())*fix[n]*rest[n]
    for s in ("Left", "Right"):                                  # fingers and thumb: relaxed curl, following the hand
        h = W[s+"Hand"]*rest[s+"Hand"].inv()
        for n, a in ((s+"FingerBase", 14), (s+"HandFinger1", 26), (s[0]+"Thumb", 6)): W[n] = h*Rot.from_rotvec(np.radians(a)*np.array([0, 1, 0])*(1 if s == "Left" else -1))*rest[n]
    leg = lambda a: sum(np.linalg.norm(a[s]) for s in ("LeftLeg", "LeftFoot")); src = leg(off); mine = np.linalg.norm(conv(head["LeftLeg"])-conv(head["LeftUpLeg"]))+np.linalg.norm(conv(head["LeftFoot"])-conv(head["LeftLeg"]))
    return W, Q.apply(pos)*mine/src
def pack(W, a, b): return np.stack([W[n][a:b].as_quat() for n in names], 1)      # frames x bones x 4
def slerp(A, B, t):
    d = (A*B).sum(-1, keepdims=True); B = np.where(d < 0, -B, B); X = A*(1-t)+B*t; return X/np.linalg.norm(X, axis=-1, keepdims=True)
def face(X, P, yaw):                                             # turn the clip so that it faces -Y (towards the viewer)
    r = Rot.from_euler("z", -yaw); s = X.shape; return (r*Rot.from_quat(X.reshape(-1, 4))).as_quat().reshape(s), r.apply(P)
def loop(X, P, a, b, k):                                         # frames a..b, last k frames cross-faded into the lead-in before a
    A, p = X[a:b].copy(), P[a:b].copy(); drift = P[b]-P[a]
    for i in range(k):
        t = (i+1)/(k+1); t = t*t*(3-2*t); j = b-k+i-(b-a); A[-k+i] = slerp(A[-k+i], X[j], t); p[-k+i] = p[-k+i]*(1-t)+(P[j]+drift)*t
    return A, p, drift
def yaw_of(d): return math.atan2(d[0], -d[1])
def heading(X, a, b): v = Rot.from_quat(X[a:b, names.index("Hips")])*rest["Hips"].inv(); d = v.apply([0, -1, 0]).mean(0); return yaw_of(d)
def walk(f):
    W, P = retarget(f); X = pack(W, 1, len(P)); P = P[1:]; n = len(P); v = np.linalg.norm(np.diff(P[:, :2], axis=0), axis=1)*30
    best = min(((np.abs((X[a]*X[a+L]).sum(-1)).clip(0, 1), a, L) for a in range(6, n-26) for L in range(26, min(44, n-a-1))), key=lambda t: np.arccos(t[0]).sum())
    _, a, L = best; X, P = face(X, P, yaw_of(P[a+L]-P[a])); A, p, d = loop(X, P, a, a+L, min(5, a))
    t = np.arange(L)/L; p[:, 1] -= p[0, 1]+d[1]*t; p[:, 0] -= p[:, 0].mean()+0*t; p[:, 0] -= d[0]*(t-.5); p[:, 1] -= p[:, 1].mean()
    print("WALK", f, "frames", L, "stride m", round(-d[1], 3), "speed", round(-d[1]/L*30, 2), "seam deg", round(float(np.degrees(2*np.arccos(best[0])).max()), 1)); return A, p, -d[1]
def still(f, sec):
    f, lo = f if isinstance(f, tuple) else (f, 0)
    W, P = retarget(f); X = pack(W, 1, len(P)); P = P[1:]; n = len(P); L = min(int(sec*30), n-40); k = 18; cand = range(max(k, lo), max(k+1, n-L-1), 5)
    a = min(cand, key=lambda a: np.arccos(np.abs((X[a]*X[a+L]).sum(-1)).clip(0, 1)).sum()+3*np.linalg.norm(P[a, :2]-P[a+L, :2])+14*np.ptp(P[a:a+L, :2], axis=0).sum()); X, P = face(X, P, heading(X, a, a+L)); A, p, d = loop(X, P, a, a+L, k)
    p[:, :2] -= p[:, :2].mean(0); print("STILL", f, "of", n, "start", a, "len", L, "travel", np.ptp(p[:, :2], axis=0).round(2)); return A, p
hipz = conv(head["Hips"])[2]
def feet(A, p):                                                  # drop the clip so that the lowest foot rests on the ground
    chain = ["Hips", "LHipJoint", "LeftUpLeg", "LeftLeg", "LeftFoot", "LeftToeBase"]; low = np.full(len(A), 9.)
    for s in ("L", "R"):
        c = [x.replace("LHip", s+"Hip").replace("Left", "Left" if s == "L" else "Right") for x in chain]; q = lambda n: Rot.from_quat(A[:, names.index(n)])*rest[n].inv(); at = np.zeros((len(A), 3))
        for u, v in zip(c, c[1:]): at = at+q(u).apply(conv(head[v])-conv(head[u]))
        heel = at-q(c[4]).apply([0, 0, conv(head[c[4]])[2]])+q(c[4]).apply([0, .045, 0]) if 0 else at+q(c[4]).apply([0, .045, -conv(head[c[4]])[2]])
        toe = at+q(c[5]).apply([0, -.05, -conv(head[c[5]])[2]]); low = np.minimum(low, np.minimum(heel[:, 2], toe[:, 2]))
    return low
def action(name, A, p, planted):
    low = feet(A, p); z = -low if planted else p[:, 2]-(p[:, 2]+low).min()
    if not planted: k = 7; zz = -low; pad = np.concatenate([zz[-k:], zz, zz[:k]]); z = np.array([pad[i:i+2*k+1].mean() for i in range(len(zz))])*.35+zz*.65
    AO.animation_data_create(); act = bpy.data.actions.new(f"{who}_{name}"); AO.animation_data.action = act
    n = len(A); inv = {b: rest[b].inv() for b in names}; prev = {}
    for i in range(n+1):
        k = i % n; w = {b: Rot.from_quat(A[k, j]) for j, b in enumerate(names)}
        for b in names:
            pb = AO.pose.bones[b]; pb.rotation_mode = 'QUATERNION'; pa = rig[b]["parent"]
            r = inv[b]*w[b] if not pa else (rest[pa].inv()*rest[b]).inv()*(w[pa].inv()*w[b])
            q = r.as_quat()[[3, 0, 1, 2]]
            if b in prev and prev[b]@q < 0: q = -q
            prev[b] = q; pb.rotation_quaternion = q; pb.keyframe_insert("rotation_quaternion", frame=i)
        hb = AO.pose.bones["Hips"]; hb.location = rest["Hips"].inv().apply([p[k, 0], p[k, 1], z[k]-hipz]); hb.keyframe_insert("location", frame=i)
    tr = AO.animation_data.nla_tracks.new(); tr.name = name; st = tr.strips.new(name, 0, act); tr.mute = True; AO.animation_data.action = None
A, p, stride = walk(C["walk"]); action("Walk", A, p, False)
for n, f, sec in (("Idle", C["idle"], 6), ("Talk", C["talk"], 8), ("Argue", C["argue"], 5)): action(n, *still(f, sec), True)
for b in AO.pose.bones: b.rotation_quaternion = (1, 0, 0, 0); b.location = (0, 0, 0)
AO["stride"] = float(stride)
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=f"{OUT}/{who}.blend", compress=True)
bpy.ops.export_scene.gltf(filepath=f"{OUT}/{who}.glb", export_animation_mode='NLA_TRACKS', export_extras=True, export_morph_normal=True, export_image_format='AUTO', export_force_sampling=True, export_yup=True)
print("DONE", who, os.path.getsize(f"{OUT}/{who}.glb")//1024, "KB")
