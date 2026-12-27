"""Cycles render. usage: render.py OUTDIR frames(a-b,step or list) [W H SPP THREADS]"""
import bpy, sys, os, numpy as np, math, time
from mathutils import Matrix, Quaternion, Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import timeline as T
from cut_orange import R as RAD
out = sys.argv[1]; fr = []
for p in sys.argv[2].split(','):
    a, *b = p.split('-'); c = b[0].split(':') if b else [a]; fr += list(range(int(a), int(c[0])+1, int(c[1]) if len(c) > 1 else 1))
RX, RY, SPP, TH = [int(x) for x in (sys.argv[3:7] + ['540', '960', '16', '4'][len(sys.argv)-3:])]
if out != 'bake': os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene

# ---------- tiny shader-node DSL ----------
class M:
    def __init__(s, name):
        s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.t.nodes.clear()
        s.o = s.t.nodes.new('ShaderNodeOutputMaterial')
    def n(s, k, props={}, out=0, **inp):
        x = s.t.nodes.new('ShaderNode'+k)
        for a, b in props.items(): setattr(x, a, b)
        for a, b in inp.items():
            key = int(a[1:]) if a[0] == 'i' and a[1:].isdigit() else a.replace('_', ' '); s.set(x.inputs[key], b)
        return x.outputs[out] if out is not None else x
    def set(s, i, v):
        if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, i)
        elif isinstance(v, tuple) and len(v) == 3 and i.type == 'RGBA': i.default_value = (*v, 1)
        else: i.default_value = v
    def f(s, op, a, b=0., c=0.): return s.n('Math', {'operation': op}, i0=a, i1=b, i2=c)
    def ss(s, x, lo, hi): return s.n('MapRange', {'interpolation_type': 'SMOOTHSTEP'}, Value=x, From_Min=lo, From_Max=hi)
    def mix(s, f, a, b):
        x = s.t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; s.set(x.inputs[0], f); s.set(x.inputs[6], a); s.set(x.inputs[7], b); return x.outputs[2]
    def attr(s, name, out='Vector'): return s.n('Attribute', {'attribute_name': name}, out=out)
    def bsdf(s, **k): s.t.links.new(s.n('BsdfPrincipled', **k), s.o.inputs[0]); return s.m

def orange_peel():
    m = M('peel'); p = m.attr('op'); wn = m.attr('wn')
    sx, sy, sz = [m.n('SeparateXYZ', out=i, Vector=p) for i in range(3)]
    pores = m.n('TexVoronoi', Vector=p, Scale=27.)
    big = m.n('TexNoise', Vector=p, Scale=2.2, Detail=3.)
    h = m.f('ADD', m.f('MULTIPLY', m.ss(pores, .05, .5), .55), m.f('MULTIPLY', big, 2.5))
    col = m.mix(m.ss(big, .3, .7), (.80, .17, .004), (.93, .27, .008))
    col = m.mix(m.f('MULTIPLY', m.ss(pores, .30, .0), .35), col, (.62, .11, .002))
    ax = m.f('SQRT', m.f('ADD', m.f('MULTIPLY', sy, sy), m.f('MULTIPLY', sz, sz)))
    on = m.ss(sx, 0., .1)
    col = m.mix(m.f('MULTIPLY', on, m.ss(ax, .34, .05)), col, (.50, .22, .01))
    col = m.mix(m.f('MULTIPLY', on, m.ss(ax, .085, .06)), col, (.11, .13, .025))
    nb = m.n('Bump', Strength=.6, Distance=.013, Height=h, Normal=wn)
    return m.bsdf(Base_Color=col, Roughness=.36, Normal=nb, Emission_Color=col, Emission_Strength=.04, Specular_IOR_Level=.6)

def orange_flesh():
    m = M('flesh'); p0 = m.attr('op'); wn = m.attr('wn')
    e = m.n('VectorMath', {'operation': 'DIVIDE'}, i0=p0, i1=tuple(RAD))
    wob = m.n('TexNoise', Vector=e, Scale=2.5, Detail=2.)
    x, y, z = [m.n('SeparateXYZ', out=i, Vector=e) for i in range(3)]
    r = m.n('VectorMath', {'operation': 'LENGTH'}, out='Value', i0=e)
    rho = m.f('SQRT', m.f('ADD', m.f('MULTIPLY', y, y), m.f('MULTIPLY', z, z)))
    th = m.f('ADD', m.f('ARCTAN2', z, y), m.f('MULTIPLY_ADD', wob, .24, .04))
    seg = m.f('MULTIPLY', th, 10/(2*math.pi)); fl = m.f('FLOOR', seg)
    dm = m.f('MULTIPLY', m.f('SUBTRACT', .5, m.f('ABSOLUTE', m.f('SUBTRACT', m.f('SUBTRACT', seg, fl), .5))), m.f('MULTIPLY', rho, 2*math.pi/10))
    rn = m.f('MULTIPLY_ADD', wob, .03, r)
    sd = m.f('SMOOTH_MIN', m.f('SUBTRACT', .905, rn), m.f('SUBTRACT', dm, .004), .11)
    sd = m.f('SMOOTH_MIN', sd, m.f('SUBTRACT', rho, .055), .05)
    pulp = m.ss(sd, -.006, .010)
    # juice sacs, stretched radially
    vc = m.n('CombineXYZ', X=m.f('MULTIPLY', th, 9.), Y=m.f('MULTIPLY', rho, 5.2), Z=m.f('MULTIPLY', x, 12.))
    vc = m.n('VectorMath', {'operation': 'ADD'}, i0=vc, i1=m.n('TexNoise', out=1, Vector=e, Scale=5.))
    vor = m.n('TexVoronoi', out=None, Vector=vc, Scale=1.); edge = m.n('TexVoronoi', {'feature': 'DISTANCE_TO_EDGE'}, Vector=vc, Scale=1.)
    rnd = m.n('SeparateXYZ', Vector=vor.outputs['Color'])
    juice = m.mix(rnd, (.86, .20, .004), (1., .37, .018))
    juice = m.mix(m.f('MULTIPLY', m.ss(edge, .10, .0), .55), juice, (1., .55, .10))
    pith = m.mix(m.ss(rn, .945, .972), (.93, .72, .40), (.90, .24, .006))
    col = m.mix(pulp, pith, juice)
    h = m.f('MULTIPLY', pulp, m.f('ADD', .4, m.ss(edge, 0., .3)))
    nb = m.n('Bump', Strength=.5, Distance=.018, Height=h, Normal=wn)
    rough = m.f('MULTIPLY_ADD', pulp, -.33, .58)
    return m.bsdf(Base_Color=col, Roughness=rough, Normal=nb, Emission_Color=col, Emission_Strength=.10)

def melon_rind():
    m = M('peel'); p = m.attr('op'); wn = m.attr('wn')
    e = m.n('VectorMath', {'operation': 'DIVIDE'}, i0=p, i1=tuple(RAD)); x, y, z = [m.n('SeparateXYZ', out=i, Vector=e) for i in range(3)]
    ax = m.f('SQRT', m.f('ADD', m.f('MULTIPLY', y, y), m.f('MULTIPLY', z, z)))
    jag = m.n('TexNoise', Vector=p, Scale=5.5, Detail=4., Roughness=.65); slow = m.n('TexNoise', Vector=p, Scale=1.3)
    th = m.f('ADD', m.f('ARCTAN2', z, y), m.f('ADD', m.f('MULTIPLY_ADD', jag, .42, -.21), m.f('MULTIPLY_ADD', slow, .30, -.15)))
    w = m.f('COSINE', m.f('MULTIPLY', th, 11.))
    vein = m.n('TexNoise', Vector=p, Scale=11., Detail=3., Distortion=1.5)
    light = m.mix(m.ss(vein, .42, .62), (.21, .40, .065), (.085, .235, .030)); dark = m.mix(m.ss(vein, .35, .7), (.008, .052, .010), (.018, .095, .016))
    col = m.mix(m.ss(w, -.12, .22), light, dark)
    on = m.ss(x, 0., .1); col = m.mix(m.f('MULTIPLY', on, m.ss(ax, .30, .05)), col, (.20, .27, .06)); col = m.mix(m.f('MULTIPLY', on, m.ss(ax, .075, .05)), col, (.10, .06, .02))
    nb = m.n('Bump', Strength=.25, Distance=.01, Height=slow, Normal=wn)
    return m.bsdf(Base_Color=col, Roughness=.27, Normal=nb, Emission_Color=col, Emission_Strength=.05, Specular_IOR_Level=.6)

def melon_flesh():
    m = M('flesh'); p = m.attr('op'); wn = m.attr('wn')
    e = m.n('VectorMath', {'operation': 'DIVIDE'}, i0=p, i1=tuple(RAD)); r0 = m.n('VectorMath', {'operation': 'LENGTH'}, out='Value', i0=e)
    big = m.n('TexNoise', Vector=p, Scale=2.6, Detail=2.); grain = m.n('TexNoise', Vector=p, Scale=24., Detail=3.); r = m.f('MULTIPLY_ADD', big, .05, m.f('SUBTRACT', r0, .025))
    red = m.mix(m.ss(big, .3, .7), (.80, .028, .022), (.93, .075, .045)); red = m.mix(m.f('MULTIPLY', m.ss(grain, .5, .75), .40), red, (1., .22, .15))
    # seeds: true 3D ovals, one per voronoi cell, only in a shell around the heart
    sp = m.n('VectorMath', {'operation': 'MULTIPLY_ADD'}, i0=p, i1=(4.4, 6.0, 6.0), i2=(.5, .5, .42)); v = m.n('TexVoronoi', out=None, Vector=sp, Scale=1., Randomness=.75)
    shell = m.f('MULTIPLY', m.ss(r0, .38, .46), m.ss(r0, .80, .74)); keep = m.f('GREATER_THAN', m.n('SeparateXYZ', Vector=v.outputs['Color']), .30)
    d = v.outputs['Distance']; k = m.f('MULTIPLY', shell, keep); seed = m.f('MULTIPLY', k, m.ss(d, .26, .23)); halo = m.f('MULTIPLY', k, m.ss(d, .38, .24))
    red = m.mix(m.f('MULTIPLY', halo, .45), red, (1., .30, .20)); red = m.mix(seed, red, (.018, .008, .005))
    col = m.mix(m.ss(r, .845, .905), red, (.90, .80, .55)); col = m.mix(m.ss(r, .90, .95), col, (.62, .76, .36)); col = m.mix(m.ss(r0, .968, .982), col, (.03, .13, .02))
    nb = m.n('Bump', Strength=.45, Distance=.012, Height=m.f('ADD', grain, m.f('MULTIPLY', seed, 1.2)), Normal=wn)
    return m.bsdf(Base_Color=col, Roughness=m.f('MULTIPLY_ADD', grain, .25, .34), Normal=nb, Emission_Color=col, Emission_Strength=.10, Specular_IOR_Level=.3)

GROOVE = []        # per-axis (offset, spacing, lo, hi) value nodes, set every frame in the 1M / 10M rounds
def groove(m, col, inner):
    p = m.attr('op'); tot = 0.
    for a in range(3):
        v = [m.n('Value') for _ in range(4)]; GROOVE.append((a, [x.node for x in v])); x = m.n('SeparateXYZ', out=a, Vector=p)
        ph = m.f('ABSOLUTE', m.f('SUBTRACT', m.n('Math', {'operation': 'FRACT'}, i0=m.f('DIVIDE', m.f('SUBTRACT', x, v[0]), v[1])), .5))
        tot = m.f('MAXIMUM', tot, m.f('MULTIPLY', m.ss(ph, .36, .44), m.f('MULTIPLY', m.f('GREATER_THAN', x, v[2]), m.f('LESS_THAN', x, v[3]))))
    return m.mix(m.f('MULTIPLY', tot, .42), col, inner)
def set_groove(st, t):
    val = [(0., 1., 9., -9.)]*3
    if st['N'] >= T.DUST and t < st['rel']:
        for a, key in enumerate(('px', 'py', 'pz')):
            k = int((st['ct'][st['cax'] == a] <= t).sum()); p = st[key]; s = float(st['s'])
            if k: val[a] = (float(st['lo'][a]), s, -9. if a < 2 else p[-k]-s/2, (p[k-1]+s/2) if a < 2 else 9.)
    for a, ns in GROOVE:
        for nd, x in zip(ns, val[a]): nd.outputs[0].default_value = x

def pine_depth(m, p):
    """0 at the core axis centre, 1 on the skin; also returns axial x, axis distance, angle"""
    x, y, z = [m.n('SeparateXYZ', out=i, Vector=m.n('VectorMath', {'operation': 'DIVIDE'}, i0=p, i1=tuple(RAD))) for i in range(3)]
    rho = m.f('SQRT', m.f('ADD', m.f('MULTIPLY', y, y), m.f('MULTIPLY', z, z)))
    return m.f('POWER', m.f('ADD', m.f('POWER', m.f('ABSOLUTE', x), 2.5), m.f('POWER', rho, 2.5)), .4), x, rho, m.f('ARCTAN2', z, y)

def pine_eyes(m, x, th):
    """staggered diamond lattice: returns (distance to eye centre 0..1, per-eye random)"""
    a = m.f('MULTIPLY', th, 13/(2*math.pi)); b = m.f('MULTIPLY', x, 5.2); u, v = m.f('ADD', a, b), m.f('SUBTRACT', a, b)          # 45-degree helices
    fu, fv = [m.f('ABSOLUTE', m.f('SUBTRACT', m.n('Math', {'operation': 'FRACT'}, i0=q), .5)) for q in (u, v)]
    d = m.f('MULTIPLY', m.f('SMOOTH_MAX', fu, fv, .12), 2.); rnd = m.n('TexWhiteNoise', {'noise_dimensions': '2D'}, Vector=m.n('CombineXYZ', X=m.f('FLOOR', u), Y=m.f('FLOOR', v), Z=0.)); return d, rnd

def pine_skin_col(m, p, x, th):
    d, rnd = pine_eyes(m, x, th); n = m.n('TexNoise', Vector=p, Scale=9., Detail=4.); g = m.ss(m.f('MULTIPLY_ADD', n, .9, m.f('MULTIPLY', x, .55)), .25, 1.05)
    dome = m.mix(g, (.70, .29, .035), (.30, .27, .035)); dome = m.mix(m.f('MULTIPLY', rnd, .35), dome, (.85, .42, .06))
    col = m.mix(m.ss(m.f('MULTIPLY_ADD', n, .25, d), .72, 1.06), dome, (.060, .040, .012)); col = m.mix(m.ss(d, .30, .10), col, (.17, .080, .022)); return col, d, n

def pine_flesh_col(m, p, r, x, rho, th):
    big = m.n('TexNoise', Vector=p, Scale=3., Detail=2.)
    fib = m.n('TexNoise', Vector=m.n('CombineXYZ', X=m.f('MULTIPLY', m.f('COSINE', th), 9.), Y=m.f('MULTIPLY', m.f('SINE', th), 9.), Z=m.f('MULTIPLY_ADD', x, 20., m.f('MULTIPLY', rho, 2.2))), Scale=1.5, Detail=3.)
    col = m.mix(m.ss(fib, .32, .68), (.98, .55, .022), (.92, .38, .008)); col = m.mix(m.f('MULTIPLY', m.ss(fib, .60, .75), .45), col, (1., .72, .14)); col = m.mix(m.f('MULTIPLY', m.ss(big, .5, .75), .25), col, (1., .72, .16))
    core = m.ss(m.f('MULTIPLY_ADD', big, .06, rho), .25, .17); col = m.mix(m.f('MULTIPLY', core, .7), col, (.97, .70, .22))
    d, _ = pine_eyes(m, x, th); pocket = m.f('MULTIPLY', m.ss(d, .42, .20), m.ss(r, .84, .93)); col = m.mix(m.f('MULTIPLY', pocket, .85), col, (.20, .075, .015))
    col = m.mix(m.ss(m.f('MULTIPLY_ADD', fib, .03, r), .945, .985), col, (.33, .15, .03)); return col, fib

def leaf_col(m, p):
    x = m.n('SeparateXYZ', out=0, Vector=p); n = m.n('TexNoise', Vector=m.n('VectorMath', {'operation': 'MULTIPLY'}, i0=p, i1=(2., 26., 26.)), Scale=1., Detail=2.)
    c = m.mix(m.ss(n, .3, .7), (.035, .170, .035), (.120, .340, .075)); return m.mix(m.ss(x, 1.35, .98), c, (.26, .33, .10))

def pine_skin():
    m = M('peel'); p = m.attr('op'); wn = m.attr('wn'); r, x, rho, th = pine_depth(m, p); col, d, n = pine_skin_col(m, p, x, th)
    col = groove(m, col, (.95, .62, .12)); h = m.f('ADD', m.ss(d, 1.05, .35), m.f('ADD', m.f('MULTIPLY', m.ss(d, .24, .05), .55), m.f('MULTIPLY', n, .22)))
    return m.bsdf(Base_Color=col, Roughness=.46, Normal=m.n('Bump', Strength=.9, Distance=.055, Height=h, Normal=wn), Emission_Color=col, Emission_Strength=.05)
def pine_flesh():
    m = M('flesh'); p = m.attr('op'); wn = m.attr('wn'); col, fib = pine_flesh_col(m, p, *pine_depth(m, p))
    return m.bsdf(Base_Color=col, Roughness=.36, Normal=m.n('Bump', Strength=.45, Distance=.015, Height=fib, Normal=wn), Emission_Color=col, Emission_Strength=.09, Specular_IOR_Level=.35)
def pine_leaf():
    m = M('leaf'); p = m.attr('op'); col = groove(m, leaf_col(m, p), (.25, .45, .12)); return m.bsdf(Base_Color=col, Roughness=.42, Normal=m.n('NewGeometry', out='True Normal'), Emission_Color=col, Emission_Strength=.12)
def pine_dust():
    m = M('dust'); p = m.attr('op'); r, x, rho, th = pine_depth(m, p); fl, _ = pine_flesh_col(m, p, r, x, rho, th); sk, _, _ = pine_skin_col(m, p, x, th)
    col = m.mix(m.ss(r, .955, .985), fl, sk); col = m.mix(m.attr('leaf', 'Fac'), col, leaf_col(m, p)); return m.bsdf(Base_Color=col, Roughness=.5, Emission_Color=col, Emission_Strength=.10, Specular_IOR_Level=.3)

def juice():
    if T.PINE: return M('juice').bsdf(Base_Color=(1., .62, .05), Roughness=.08, Coat_Weight=.6, Emission_Color=(1., .6, .05), Emission_Strength=.08)
    if T.MELON: return M('juice').bsdf(Base_Color=(.90, .035, .025), Roughness=.08, Coat_Weight=.6, Emission_Color=(1., .05, .03), Emission_Strength=.08)
    return M('juice').bsdf(Base_Color=(1., .30, .01), Roughness=.08, Coat_Weight=.6, Emission_Color=(1., .25, 0.), Emission_Strength=.08)

def wood():
    m = M('wood'); p = m.n('TexCoord', out='Object'); v = m.n('Mapping', Vector=p, Scale=(.22, 2.6, 2.6))
    y = m.n('SeparateXYZ', out=1, Vector=p); st = m.n('TexWhiteNoise', {'noise_dimensions': '1D'}, W=m.f('FLOOR', m.f('MULTIPLY_ADD', y, 1.25, .3)))
    v = m.n('VectorMath', {'operation': 'ADD'}, i0=v, i1=m.n('CombineXYZ', X=m.f('MULTIPLY', st, 40.), Y=0., Z=0.))
    a = m.n('TexNoise', Vector=v, Scale=2.2, Detail=5., Distortion=.8); g = m.n('TexNoise', Vector=m.n('Mapping', Vector=v, Scale=(2., 14., 14.)), Scale=3., Detail=3.)
    c = m.mix(m.ss(a, .3, .72), (.62, .36, .15), (.40, .195, .068)); c = m.mix(m.f('MULTIPLY', m.ss(g, .45, .75), .45), c, (.27, .12, .04))
    c = m.mix(m.f('MULTIPLY', st, .25), c, (.70, .43, .20))
    seam = m.ss(m.f('ABSOLUTE', m.f('SUBTRACT', m.n('Math', {'operation': 'FRACT'}, i0=m.f('MULTIPLY_ADD', y, 1.25, .3)), .5)), .492, .499)
    c = m.mix(m.f('MULTIPLY', seam, .6), c, (.12, .05, .02))
    return m, c, g

def tiles():
    m = M('tiles'); p = m.n('TexCoord', out='Object')
    b = m.n('TexBrick', out=None, Vector=p, Color1=(.018, .034, .030), Color2=(.030, .050, .044), Mortar=(.006, .008, .008), Scale=1., Mortar_Size=.03, Mortar_Smooth=.3, Brick_Width=2.3, Row_Height=1.05)
    ns = m.n('TexNoise', Vector=p, Scale=1.6)
    h = m.f('ADD', m.f('MULTIPLY', b.outputs[1], -1.), m.f('MULTIPLY', ns, .5))
    return m, b.outputs[0], m.f('MULTIPLY_ADD', h, .5, .5)

def counter():
    m = M('counter'); p = m.n('TexCoord', out='Object'); n = m.n('TexNoise', Vector=p, Scale=9., Detail=6.)
    return m, m.mix(m.ss(n, .35, .7), (.030, .025, .022), (.055, .046, .040)), n

def steel():
    m = M('steel'); p = m.n('TexCoord', out='Object'); n = m.n('TexNoise', Vector=m.n('Mapping', Vector=p, Scale=(1., 1., 60.)), Scale=3.)
    return m.bsdf(Base_Color=(.72, .74, .76), Metallic=1., Roughness=m.f('MULTIPLY_ADD', n, .12, .16))

# ---------- bake static shaders to textures (once), then use cheap image lookups ----------
BK = {'wood': (wood, 6.8, 4.4, (0, 0), 3400), 'tiles': (tiles, 24, 14, (0, 6), 3000), 'counter': (counter, 16, 16, (0, 0), 2400)}
def bake():
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 4; sc.cycles.use_denoising = False; sc.view_settings.view_transform = 'Raw'
    ca = bpy.data.objects.new('bc', bpy.data.cameras.new('bc')); sc.collection.objects.link(ca); sc.camera = ca; ca.data.type = 'ORTHO'; ca.data.sensor_fit = 'HORIZONTAL'
    for name, (fn, w, h, c, px) in BK.items():
        m, col, hh = fn(); me = bpy.data.meshes.new(name); me.from_pydata([(-50, -50, 0), (50, -50, 0), (50, 50, 0), (-50, 50, 0)], [], [(0, 1, 2, 3)]); me.materials.append(m.m)
        o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); ca.location = (*c, 5); ca.data.ortho_scale = w
        sc.render.resolution_x, sc.render.resolution_y = px, int(px*h/w); sc.render.image_settings.file_format = 'OPEN_EXR'
        for tag, sock in (('col', col), ('h', hh)):
            m.t.links.new(m.n('Emission', Color=sock), m.o.inputs[0]); sc.render.filepath = f"{T.W}/tex_{name}_{tag}.exr"; bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(o)
def baked(name, bump, dist, rough, k=0.):
    _, w, h, c, _ = BK[name]; m = M(name); p = m.n('TexCoord', out='Object')
    uv = m.n('Mapping', Vector=p, Scale=(1/w, 1/h, 1), Location=(.5-c[0]/w, .5-c[1]/h, 0)); o = []
    for t in ('col', 'h'):
        im = bpy.data.images.load(f"{T.W}/tex_{name}_{t}.exr"); im.colorspace_settings.name = 'Non-Color'; o.append(m.n('TexImage', {'image': im, 'extension': 'MIRROR'}, Vector=uv))
    return m.bsdf(Base_Color=o[0], Roughness=m.f('MULTIPLY_ADD', o[1], k, rough) if k else rough, Normal=m.n('Bump', Strength=bump, Distance=dist, Height=o[1]))
if out == 'bake': bake(); sys.exit()

# ---------- set ----------
def obj(name, v, f, mat, smooth=False, bevel=0):
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.update(); me.materials.append(mat); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    if bevel: b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 3
    if smooth or bevel: me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); w = o.modifiers.new('w', 'WEIGHTED_NORMAL') if bevel else None
    return o
def box(name, h, c, mat, bevel=0):
    v = [(x*h[0], y*h[1], z*h[2]) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    o = obj(name, v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], mat, bevel=bevel); o.location = c; return o
box('board', (3.3, 2.1, .15), (0, 0, -.15), baked('wood', .15, .02, .33, .2), .05)
box('counter', (30, 10, .5), (0, 0, -.82), baked('counter', .05, .02, .42))
w = obj('wall', [(-20, -3, 0), (20, -3, 0), (20, 20, 0), (-20, 20, 0)], [(0, 1, 2, 3)], baked('tiles', .5, .12, .22)); w.rotation_euler = (math.pi/2, 0, 0); w.location = (0, 6.5, 0)

# chef's knife: edge at z=0 (local), blade along X, handle +X
kn = bpy.data.objects.new('knife', None); sc.collection.objects.link(kn)
xs = np.linspace(-2.3, 1.75, 40); v = []; f = []
for x in xs:
    u = (x+2.3)/4.05; top = .30+.62*min(1, (u/.55))**.6 if u > 0 else .3; bot = .30*(1-min(1, u/.38))**2.2   # belly curve towards the tip
    top = max(top, bot+.02)
    for t, z in [(0, bot), (.018, bot+(top-bot)*.35), (.026, top), (-.026, top), (-.018, bot+(top-bot)*.35)]: v.append((x, t, z))
for i in range(len(xs)-1):
    for j in range(5): a, b = i*5+j, i*5+(j+1) % 5; f.append((a, a+5, b+5, b))
f += [(0, 1, 2, 3, 4), tuple(len(v)-5+k for k in (4, 3, 2, 1, 0))]
bl = obj('blade', v, f, steel()); bl.parent = kn
hm = M('handle').bsdf(Base_Color=(.022, .014, .010), Roughness=.35, Coat_Weight=.3)
h = box('handle', (.95, .085, .17), (2.72, 0, .70), hm, .07); h.parent = kn
bo = box('bolster', (.07, .075, .19), (1.75, 0, .70), bl.data.materials[0], .03); bo.parent = kn
rv = []
for x in (2.1, 2.7, 3.3):
    r_ = box('rivet', (.035, .09, .035), (x, 0, .70), bl.data.materials[0], .03); r_.parent = kn

def light(loc, tgt, size, power, col):
    l = bpy.data.lights.new('l', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = size; l.energy = power; l.color = col
    o = bpy.data.objects.new('l', l); o.location = loc; o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o)
light((-4.2, -1.5, 6.5), (0, 0, .4), (2.6, 2.6), 760, (1, .93, .84))
light((4.5, 4.2, 4.5), (0, 0, .8), (1.2, 3.5), 330, (.80, .90, 1))
light((3.5, -8, 5), (0, 0, .5), (5, 3), 260, (1, .95, .9))
wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True; wd.node_tree.nodes['Background'].inputs[0].default_value = (.30, .33, .38, 1); wd.node_tree.nodes['Background'].inputs[1].default_value = .35
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.sensor_fit = 'HORIZONTAL'; cam.data.sensor_width = 24; cam.data.lens = 50

# ---------- per-stage piece mesh ----------
mats = [pine_skin(), pine_flesh(), juice(), pine_leaf()] if T.PINE else [melon_rind(), melon_flesh(), juice()] if T.MELON else [orange_peel(), orange_flesh(), juice()]
gold = (1+5**.5)/2
IV = np.array([(-1, gold, 0), (1, gold, 0), (-1, -gold, 0), (1, -gold, 0), (0, -1, gold), (0, 1, gold), (0, -1, -gold), (0, 1, -gold), (gold, 0, -1), (gold, 0, 1), (-gold, 0, -1), (-gold, 0, 1)])/np.hypot(1, gold)
IF = np.array([(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)])

def droplets(st):
    rng = np.random.default_rng(st['N']+1); D = []; per = max(3, int(280/len(st['vc'])))
    if len(st['vc']) <= 12: per = 34
    for tc, (a, d) in zip(st['vt'], st['vc']):
        for _ in range(per):
            an = rng.uniform(0, 2*np.pi) if a == 2 else rng.uniform(.05, np.pi-.05); rr = np.sqrt(max(.02, 1-(d/RAD[a])**2)) if not T.PINE else max(.15, 1-abs(d/RAD[a])**2.5)**.4 if d < RAD[a] else .25
            o = [k for k in range(3) if k != a]; p = np.zeros(3); p[a] = d; p[o[0]] = rr*np.cos(an); p[o[1]] = rr*np.sin(an)
            nrm = p.copy(); nrm[a] = 0; v = nrm*rng.uniform(.5, 2.6) + rng.normal(0, .5, 3); v[2] += rng.uniform(.3, 2.8); v[a] += rng.choice([-1, 1])*rng.uniform(.3, 1.8)
            D.append((tc, *(p*np.where(np.arange(3) == a, 1, RAD)+[T.X0, 0, T.RZ]), *v, rng.uniform(.007, .024)*(1 if rng.random() < .85 else 1.5)))
    D = np.array(D); g = 11.; b = D[:, 6]; disc = b*b+2*g*np.maximum(D[:, 3]-.004, 0); st['dr'] = D; st['tl'] = (b+np.sqrt(disc))/g
def drop_pose(st, t):
    D = st['dr']; a = np.maximum(t-D[:, 0], 0)/T.FPS; s = np.minimum(a, st['tl']); p = D[:, 1:4]+D[:, 4:7]*s[:, None]; p[:, 2] -= 5.5*s*s
    land = a >= st['tl']; off = (np.abs(p[:, 0]) > 3.25) | (np.abs(p[:, 1]) > 2.05)
    r = D[:, 7]*(t > D[:, 0])*(1-T.sm((t-st['rew'])/8))*np.where(land & off, 0, 1)
    sq = np.stack([r*np.where(land, 1.5, 1), r*np.where(land, 1.5, 1), r*np.where(land, .35, 1)], 1); return p, sq

cur = [None, None]
def build(st):
    T.load(st); droplets(st); T.poses(st, 0)
    if cur[0]: me = cur[0].data; bpy.data.objects.remove(cur[0]); bpy.data.meshes.remove(me)
    V, n = st['v'].astype(float), st['n']; nd = len(st['dr']); nv = len(V)
    start = np.concatenate([[0], np.cumsum(n)[:-1]])
    if T.PINE:
        rh = np.maximum(np.hypot(V[:, 1]/RAD[1], V[:, 2]/RAD[2]), 1e-6); st['rn'] = np.stack([np.sign(V[:, 0])*abs(V[:, 0]/RAD[0])**1.5/RAD[0], rh**.5*V[:, 1]/RAD[1]**2, rh**.5*V[:, 2]/RAD[2]**2], 1)
    else: st['rn'] = V/RAD**2
    st['rn'] /= np.linalg.norm(st['rn'], axis=1, keepdims=True)
    c = np.zeros((len(n), 3))              # flat normals for the cut faces: axis planes -> from polygon orientation
    pv = np.repeat(np.arange(len(n)), n); nxt = np.arange(nv)+1; nxt[start+n-1] = start; ctr = np.add.reduceat(V, start)/n[:, None]
    np.add.at(c, pv, np.cross(V-ctr[pv], V[nxt]-ctr[pv])); c /= np.maximum(np.linalg.norm(c, axis=1, keepdims=True), 1e-20)
    cap = st['mat'][pv] != 0; st['rn'][cap] = c[pv][cap]
    dv = np.arange(nd*12).reshape(nd, 12)+nv; df = dv[:, IF].reshape(-1, 3)
    loops = np.concatenate([np.arange(nv), df.ravel()]); ls = np.concatenate([start, nv+3*np.arange(len(df))])
    me = bpy.data.meshes.new('orange'); me.vertices.add(nv+nd*12); me.loops.add(len(loops)); me.polygons.add(len(ls))
    me.loops.foreach_set('vertex_index', loops.astype('i4')); me.polygons.foreach_set('loop_start', ls.astype('i4'))
    me.polygons.foreach_set('material_index', np.concatenate([st['mat'], np.full(len(df), 2)]).astype('i4'))
    for m in mats: me.materials.append(m)
    me.polygons.foreach_set('use_smooth', np.concatenate([np.zeros(len(n), bool), np.ones(len(df), bool)]))
    for a in ('op', 'wn', 'velocity'): me.attributes.new(a, 'FLOAT_VECTOR', 'POINT')
    me.attributes['op'].data.foreach_set('vector', np.concatenate([V, np.zeros((nd*12, 3))]).astype('f4').ravel())
    o = bpy.data.objects.new('orange', me); sc.collection.objects.link(o); cur[0], cur[1] = o, st
    if pc[0]: d = pc[0].data; bpy.data.objects.remove(pc[0]); bpy.data.pointclouds.remove(d); pc[0] = None
    if st['N'] >= T.DUST: z = np.load(f"{T.W}/d{st['N']}.npz"); st['dop'], st['dleaf'] = z['op'], z['leaf'].astype('f4')
pc = [None]
def dust(st, t):
    """swap the solid fruit for the point cloud of real pieces while it is falling apart"""
    f = T.dust_frame(st, t); me = cur[0].data
    if pc[0]: d = pc[0].data; bpy.data.objects.remove(pc[0]); bpy.data.pointclouds.remove(d); pc[0] = None
    if f is None: return
    raw = open(f"{T.W}/dust{st['N']}/{f:03d}.bin", 'rb').read(); n = int(np.frombuffer(raw, 'i4', 1)[0]); p = np.frombuffer(raw, 'u2', 3*n, 4).reshape(-1, 3)/6553.-5; i = np.frombuffer(raw, 'u4', n, 4+6*n)
    d = bpy.data.pointclouds.new('dust'); d.resize(n)
    d.attributes.get('position') or d.attributes.new('position', 'FLOAT_VECTOR', 'POINT'); d.attributes['position'].data.foreach_set('vector', p.astype('f4').ravel())
    ra = d.attributes.get('radius') or d.attributes.new('radius', 'FLOAT', 'POINT'); ra.data.foreach_set('value', np.full(n, float(st['s'])*.62, 'f4'))
    d.attributes.new('op', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', st['dop'][i].ravel()); d.attributes.new('leaf', 'FLOAT', 'POINT').data.foreach_set('value', st['dleaf'][i])
    d.materials.append(DUSTM[0]); pc[0] = bpy.data.objects.new('dust', d); sc.collection.objects.link(pc[0])
    v = np.empty(len(me.vertices)*3, 'f4'); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); v[:len(st['v'])] = (0, 0, -50); me.vertices.foreach_set('co', v.ravel())      # hide the solid, keep the droplets
    me.attributes['velocity'].data.foreach_set('vector', np.zeros(len(v)*3, 'f4')); me.update()
DUSTM = [pine_dust()] if T.PINE else []
def world_v(st, t):
    P, Q = T.poses(st, t); pv = st['pid_v']; q = Q[pv]; dp, ds = drop_pose(st, t)
    return np.concatenate([P[pv]+T.qrot(q, st['v'].astype(float)), (dp[:, None]+ds[:, None]*IV[None]).reshape(-1, 3)]), q
def update(t):
    st = cur[1]; me = cur[0].data; h = .25; v, q = world_v(st, t); a, _ = world_v(st, max(0, t-h)); b, _ = world_v(st, t+h)
    me.vertices.foreach_set('co', v.astype('f4').ravel())
    nd = len(st['dr'])*12; wn = np.concatenate([T.qrot(q, st['rn']), np.tile(IV, (nd//12, 1))])
    me.attributes['wn'].data.foreach_set('vector', wn.astype('f4').ravel())
    me.attributes['velocity'].data.foreach_set('vector', ((b-a)/(2*h)*T.FPS).astype('f4').ravel()); me.update()

# ---------- cycles ----------
sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'; cy.samples = SPP; cy.use_adaptive_sampling = False
cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.denoising_prefilter = 'FAST'; cy.denoising_quality = 'BALANCED'
cy.max_bounces = 2; cy.diffuse_bounces = 1; cy.glossy_bounces = 2; cy.transmission_bounces = 0; cy.sample_clamp_indirect = 3
cy.caustics_reflective = cy.caustics_refractive = False; cy.use_light_tree = False
sc.render.use_persistent_data = True; sc.render.threads_mode = 'FIXED'; sc.render.threads = TH; sc.render.fps = T.FPS
sc.render.resolution_x, sc.render.resolution_y = RX, RY; sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .5
sc.view_settings.view_transform = 'Khronos PBR Neutral'; sc.view_settings.exposure = float(os.environ.get('EXPO', '0'))
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.compression = 10
exec(os.environ.get('HOOK', ''))
kn.rotation_mode = 'QUATERNION'
def place(F, st, t):
    update(t); set_groove(st, t); dust(st, t); kn.animation_data_clear()
    for s in (-.25, 0, .25):
        p, q = T.knife(st, t+s); kn.location = p; kn.rotation_quaternion = q
        kn.keyframe_insert('location', frame=F+s); kn.keyframe_insert('rotation_quaternion', frame=F+s)
    for c in kn.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
        for k in c.keyframe_points: k.interpolation = 'LINEAR'
    yaw, el, w, lz = T.camera(st, t); D = w*cam.data.lens/24; y, e = math.radians(yaw), math.radians(el)
    tgt = Vector((st.get('camx', 0.), 0, lz)); cam.location = tgt+Vector((math.sin(y)*math.cos(e), -math.cos(y)*math.cos(e), math.sin(e)))*D
    cam.rotation_euler = (tgt-cam.location).to_track_quat('-Z', 'Y').to_euler()
for F in fr:
    dst = f"{out}/{F:05d}.png"
    if os.path.exists(dst): continue
    t0 = time.time(); st = [s for s in T.STAGES if s['start'] <= F][-1]
    if cur[1] is not st: build(st)
    sc.frame_set(F); place(F, st, F-st['start']); cy.seed = F; t1 = time.time()
    sc.render.filepath = dst+'.tmp.png'; bpy.ops.render.render(write_still=True); os.rename(dst+'.tmp.png', dst)
    print(f"FRAME {F} prep {t1-t0:.1f}s render {time.time()-t1:.1f}s", flush=True)
