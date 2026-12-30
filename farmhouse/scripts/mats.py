"""Procedural PBR materials. No image files needed; tuned in real-world units."""
import bpy, math
from core import MATS

class G:
    def __init__(s, t): s.t = t; s.L = t.links.new
    def n(s, typ, props=None, **inp):
        nd = s.t.nodes.new(typ)
        for k, v in (props or {}).items(): setattr(nd, k, v)
        for k, v in inp.items(): s.set(nd, k.replace('_', ' ') if not k.startswith('i') or not k[1:].isdigit() else int(k[1:]), v)
        return nd
    def set(s, nd, k, v):
        so = nd.inputs[k]
        if isinstance(v, bpy.types.NodeSocket): s.L(v, so)
        else:
            if hasattr(so.default_value, '__len__') and not isinstance(v, str) and len(so.default_value) == 4 and len(v) == 3: v = (*v, 1)
            so.default_value = v
    def pos(s): return s.n('ShaderNodeNewGeometry').outputs['Position']
    def oc(s): return s.n('ShaderNodeTexCoord').outputs['Object']
    def scale(s, v, x, y=None, z=None):
        y = x if y is None else y; z = x if z is None else z
        return s.n('ShaderNodeVectorMath', {'operation': 'MULTIPLY'}, i0=v, i1=(x, y, z)).outputs[0]
    def vadd(s, a, b): return s.n('ShaderNodeVectorMath', {'operation': 'ADD'}, i0=a, i1=b).outputs[0]
    def noise(s, v, sc=1, det=4, ro=.5, dist=0, col=False):
        nd = s.n('ShaderNodeTexNoise', Vector=v, Scale=sc, Detail=det, Roughness=ro, Distortion=dist); return nd.outputs[1 if col else 0]
    def vor(s, v, sc=1, feat='F1', rnd=1, out='Distance'):
        return s.n('ShaderNodeTexVoronoi', {'feature': feat}, Vector=v, Scale=sc, Randomness=rnd).outputs[out]
    def m(s, op, a, b=0, c=None, clamp=False):
        nd = s.n('ShaderNodeMath', {'operation': op, 'use_clamp': clamp}, i0=a, i1=b)
        if c is not None: s.set(nd, 2, c)
        return nd.outputs[0]
    def mr(s, v, a, b, c=0, d=1, smooth=True):
        nd = s.n('ShaderNodeMapRange', {'interpolation_type': 'SMOOTHSTEP' if smooth else 'LINEAR'})
        for k, x in zip(range(5), (v, a, b, c, d)): s.set(nd, k, x)
        return nd.outputs[0]
    def mix(s, f, a, b, mode='MIX'):
        nd = s.n('ShaderNodeMix', {'data_type': 'RGBA', 'blend_type': mode}); s.set(nd, 0, f); s.set(nd, 6, a); s.set(nd, 7, b); return nd.outputs[2]
    def ramp(s, f, stops):
        nd = s.n('ShaderNodeValToRGB', Fac=f) if False else s.n('ShaderNodeValToRGB'); s.set(nd, 0, f); e = nd.color_ramp.elements
        while len(e) < len(stops): e.new(.5)
        for x, (p, c) in zip(e, stops): x.position = p; x.color = (*c, 1) if len(c) == 3 else c
        return nd.outputs[0]
    def bump(s, h, st=.3, d=.002, nrm=None):
        nd = s.n('ShaderNodeBump'); nd.inputs['Strength'].default_value = st; nd.inputs['Distance'].default_value = d; s.L(h, nd.inputs['Height'])
        if nrm: s.L(nrm, nd.inputs['Normal'])
        return nd.outputs[0]
    def sep(s, v): return s.n('ShaderNodeSeparateXYZ', i0=v).outputs
    def attr(s, a): return s.n('ShaderNodeAttribute', {'attribute_name': a}).outputs['Fac']
    def rnd(s): return s.n('ShaderNodeObjectInfo').outputs['Random']
    def hsv(s, c, h=.5, sa=1, v=1):
        return s.n('ShaderNodeHueSaturation', Color=c, Hue=h, Saturation=sa, Value=v).outputs[0]

def new(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; MATS[name] = m
    g = G(m.node_tree); return m, g, m.node_tree.nodes['Principled BSDF'], m.node_tree.nodes['Material Output']

def simple(name, col, rough=.5, metal=0, vary=.0, bump=0, bscale=200, rvar=.08, **kw):
    m, g, p, o = new(name); v = g.oc()
    c = col
    if vary: c = g.mix(g.noise(v, 3, 5), tuple(x*(1-vary) for x in col), tuple(min(1, x*(1+vary)) for x in col))
    g.set(p, 'Base Color', c); p.inputs['Metallic'].default_value = metal
    g.set(p, 'Roughness', g.mr(g.noise(v, 9, 6, .65), .3, .7, max(.02, rough-rvar), min(1, rough+rvar)))   # smudges
    if bump: g.set(p, 'Normal', g.bump(g.noise(v, bscale, 3), bump, .001))
    for k, x in kw.items(): g.set(p, k.replace('_', ' '), x)
    return m

def grime(g, c, amt=.55, dist=.35):
    """Dirt in crevices through AO, broken up by noise."""
    ao = g.n('ShaderNodeAmbientOcclusion', {'samples': 4}, Distance=dist).outputs['AO']
    f = g.m('MULTIPLY', g.mr(ao, .85, .25), g.mr(g.noise(g.pos(), 6, 5, .65), .25, .7, .2, 1))
    return g.mix(g.m('MULTIPLY', f, amt), c, (.10, .075, .05))

def plaster(name, col, outside=True):
    m, g, p, o = new(name); v = g.pos()
    c = g.mix(g.noise(v, .9, 6, .6, .6), tuple(x*.90 for x in col), tuple(min(1, x*1.05) for x in col))
    c = g.mix(g.mr(g.noise(v, 5, 7, .7), .5, .75, 0, .22), c, tuple(x*.82 for x in col))
    if outside:
        z = g.sep(v)[2]
        st = g.noise(g.scale(v, 7, 7, .35), 1, 5, .6)                       # rain streaks
        c = g.mix(g.m('MULTIPLY', g.mr(st, .56, .78), .30), c, (.36, .30, .23))
        sp = g.m('MULTIPLY', g.mr(z, .75, -.3), g.mr(g.noise(v, 3, 6, .7), .3, .65))   # splash-back dirt
        c = g.mix(g.m('MULTIPLY', sp, .6), c, (.30, .23, .16)); c = grime(g, c, .45, .5)
    g.set(p, 'Base Color', c); p.inputs['Roughness'].default_value = .88 if outside else .72; p.inputs['Specular IOR Level'].default_value = .3
    h = g.m('ADD', g.m('MULTIPLY', g.noise(g.vadd(v, g.scale(g.noise(v, 2, 2, col=True), .5)), 3.2, 3, .55), 1.0), g.m('MULTIPLY', g.noise(v, 38, 4, .6), .18 if outside else .06))
    n = g.bump(h, .55 if outside else .35, .02 if outside else .008)
    g.set(p, 'Normal', g.bump(g.noise(v, 260, 3, .6), .35 if outside else .08, .0015, n)); return m

def stone(name, a, b, rough=.7, attr=True, pores=True, bev=.35, dirt=.4, gloss=None):
    """Travertine / limestone with strata, pores, per-slab tint."""
    m, g, p, o = new(name); v = g.pos()
    if attr:
        r = g.attr('rnd'); v = g.vadd(v, g.n('ShaderNodeCombineXYZ', i0=g.m('MULTIPLY', r, 37), i1=g.m('MULTIPLY', r, 91), i2=g.m('MULTIPLY', r, 13)).outputs[0])
    band = g.noise(g.scale(v, 1.5, 9, 9), 1, 7, .62, .9)
    c = g.mix(g.mr(band, .3, .7), a, b); c = g.mix(g.mr(g.noise(v, 2.2, 6, .6), .45, .8, 0, .35), c, tuple(x*.72 for x in a))
    if attr: c = g.hsv(c, v=g.mr(r, 0, 1, .91, 1.07, False), sa=g.mr(r, 1, 0, .85, 1.12, False))
    h = g.noise(v, 90, 4, .6)
    if pores:
        pr = g.m('MULTIPLY', g.mr(g.noise(g.scale(v, 12, 60, 60), 1, 4, .7), .60, .70), 1)
        c = g.mix(g.m('MULTIPLY', pr, .55), c, tuple(x*.45 for x in a)); h = g.m('SUBTRACT', g.m('MULTIPLY', h, .3), pr)
    if dirt: c = grime(g, c, dirt, .12)
    g.set(p, 'Base Color', c); g.set(p, 'Roughness', g.mr(g.noise(v, 6, 5, .6), .3, .7, rough-.14, min(1, rough+.1)))
    g.set(p, 'Normal', g.bump(h, bev, .0025)); return m

def marble(name, base, vein, rough=.12, sc=1.0):
    m, g, p, o = new(name); v = g.scale(g.pos(), sc)
    w = g.vadd(v, g.scale(g.noise(v, 1.1, 6, .6, col=True), .9))
    def ridge(s, w0, seedv):
        return g.mr(g.m('ABSOLUTE', g.m('SUBTRACT', g.noise(g.vadd(w, seedv), s, 3, .45), .5)), 0, w0, 1, 0)
    a = g.m('MULTIPLY', ridge(.9, .035, (3, 1, 7)), g.mr(g.noise(v, 1.3, 3), .35, .65)); b = g.m('MULTIPLY', ridge(2.6, .02, (9, 4, 2)), .45)
    c = g.mix(g.mr(g.noise(w, .8, 4), .35, .75, 0, .35), base, tuple(x*.86 for x in base))
    c = g.mix(g.m('MAXIMUM', a, b), c, vein); g.set(p, 'Base Color', c)
    g.set(p, 'Roughness', g.mr(g.noise(v, 7, 6, .7), .3, .7, rough*.7, rough*1.7)); p.inputs['Coat Weight'].default_value = .2; return m

def wood(name, a, b, rough=.45, axis=0, attr=False, sc=1.0, bump=.25, coat=0):
    m, g, p, o = new(name); v = g.oc()
    r = g.attr('rnd') if attr else g.rnd()
    v = g.vadd(v, g.n('ShaderNodeCombineXYZ', i0=g.m('MULTIPLY', r, 31), i1=g.m('MULTIPLY', r, 17), i2=g.m('MULTIPLY', r, 57)).outputs[0])
    s = [14*sc]*3; s[axis] = 1.1*sc; q = g.scale(v, *s)
    rings = g.noise(q, .55, 3, .5, 1.2); rg = g.m('PINGPONG', g.m('MULTIPLY', rings, 9), .5)
    s2 = [240*sc]*3; s2[axis] = 5*sc; fib = g.noise(g.scale(v, *s2), 1, 4, .65)
    f = g.m('ADD', g.m('MULTIPLY', rg, 1.0), g.m('MULTIPLY', g.m('SUBTRACT', fib, .5), 1.0)); c = g.mix(g.mr(f, 0, .75), b, a)
    c = g.hsv(c, v=g.mr(r, 0, 1, .74, 1.14, False)); c = g.mix(g.mr(g.noise(v, 1.7, 4), .5, .8, 0, .3), c, b)
    g.set(p, 'Base Color', c); g.set(p, 'Roughness', g.mr(fib, .3, .7, rough+.1, rough-.08)); g.set(p, 'Normal', g.bump(f, bump, .0012))
    if coat: p.inputs['Coat Weight'].default_value = coat; p.inputs['Coat Roughness'].default_value = .18
    return m

def fabric(name, col, sc=900, weave=.5, sheen=.35, vary=.12, boucle=False, col2=None):
    m, g, p, o = new(name); v = g.oc(); x, y, z = g.sep(v)
    c2 = col2 or tuple(q*(1-vary*2) for q in col)
    if boucle:
        w = g.vadd(v, g.scale(g.noise(v, 60, 2, col=True), .012)); d = g.vor(w, 120); h = g.m('SUBTRACT', 1, d)
        c = g.mix(g.mr(d, .1, .75), col, c2); n = g.bump(h, .9, .006)
    else:
        wv = g.m('MULTIPLY', g.m('SINE', g.m('MULTIPLY', g.m('ADD', x, z), sc)), g.m('SINE', g.m('MULTIPLY', g.m('ADD', y, z), sc)))
        th = g.m('ADD', g.noise(g.scale(v, 300, 12, 40), 1, 2), g.noise(g.scale(v, 12, 300, 40), 1, 2))     # slubs
        c = g.mix(g.m('ADD', g.m('MULTIPLY', wv, .22), g.mr(th, .7, 1.3, .1, .8)), c2, col); n = g.bump(g.m('ADD', wv, g.m('MULTIPLY', th, 1.2)), weave, .0008)
    c = g.mix(g.mr(g.noise(v, 2.5, 4), .3, .8, 0, .25), c, c2)
    g.set(p, 'Base Color', c); p.inputs['Roughness'].default_value = .9; p.inputs['Sheen Weight'].default_value = sheen; p.inputs['Sheen Roughness'].default_value = .4
    p.inputs['Specular IOR Level'].default_value = .2; g.set(p, 'Normal', n); return m

def leaf(name, a, b, rough=.42, trans=.45, tint=None, dry=.06):
    m, g, p, o = new(name); r = g.attr('rnd'); oi = g.rnd()
    c = g.mix(r, a, b); c = g.hsv(c, h=g.mr(oi, 0, 1, .485, .515, False), v=g.mr(oi, 0, 1, .8, 1.18, False))
    if dry: c = g.mix(g.mr(r, 1-dry, 1-dry+.01), c, (.32, .22, .07))
    back = g.n('ShaderNodeNewGeometry').outputs['Backfacing']; c = g.mix(g.m('MULTIPLY', back, .35), c, tuple(min(1, x*1.5+.03) for x in b))
    g.set(p, 'Base Color', c); p.inputs['Roughness'].default_value = rough; p.inputs['Specular IOR Level'].default_value = .4
    t = g.n('ShaderNodeBsdfTranslucent', Color=g.mix(.5, c, tint or tuple(min(1, x*2.2) for x in b), 'MIX'))
    mx = g.n('ShaderNodeMixShader', i0=trans, i1=p.outputs[0], i2=t.outputs[0]); g.L(mx.outputs[0], o.inputs[0]); return m

def emit(name, col, st):
    m, g, p, o = new(name); p.inputs['Base Color'].default_value = (*col, 1); p.inputs['Emission Color'].default_value = (*col, 1); p.inputs['Emission Strength'].default_value = st; return m

def make_all():
    plaster('plaster', (.74, .645, .51)); plaster('plaster_in', (.80, .765, .70), False); plaster('plaster_warm', (.62, .50, .38), False)
    plaster('ceiling', (.86, .84, .80), False)
    stone('travertine', (.455, .375, .285), (.55, .47, .37), .68); stone('limestone', (.52, .44, .335), (.65, .57, .455), .8, attr=False, dirt=.55)
    stone('stone_in', (.70, .63, .53), (.80, .74, .65), .5, attr=False, pores=False, dirt=.0); stone('floor_stone', (.60, .535, .45), (.68, .62, .535), .36, dirt=0, bev=.12)
    stone('cobble', (.32, .29, .25), (.46, .42, .36), .75, pores=False, dirt=.6)
    marble('calacatta', (.86, .85, .83), (.34, .30, .26)); marble('nero', (.018, .018, .02), (.62, .58, .5), .10); marble('emperador', (.13, .075, .045), (.55, .42, .30), .14)
    marble('viola', (.80, .75, .70), (.20, .05, .06), .13)
    wood('oak', (.50, .335, .19), (.31, .185, .09)); wood('oak_y', (.50, .335, .19), (.31, .185, .09), axis=1); wood('oak_z', (.50, .335, .19), (.31, .185, .09), axis=2)
    wood('oak_floor', (.47, .325, .195), (.31, .195, .105), .36, attr=True, coat=.15); wood('beam', (.24, .145, .075), (.12, .065, .032), .7, bump=.6); wood('beam_y', (.24, .145, .075), (.12, .065, .032), .7, axis=1, bump=.6)
    wood('walnut', (.20, .11, .06), (.09, .045, .024), .38); wood('walnut_z', (.20, .11, .06), (.09, .045, .024), .38, axis=2); wood('teak', (.42, .27, .15), (.27, .16, .08), .6, bump=.4); wood('teak_y', (.42, .27, .15), (.27, .16, .08), .6, axis=1, bump=.4)
    wood('door', (.19, .10, .05), (.09, .042, .02), .5, axis=2, bump=.6); wood('shutter', (.22, .27, .24), (.15, .19, .17), .6, axis=2, bump=.3)
    simple('white_lacq', (.80, .79, .76), .3, vary=.02); simple('cab', (.33, .355, .31), .42, vary=.04, bump=.02); simple('black', (.015, .015, .016), .4, rvar=.1)
    simple('bronze', (.075, .055, .042), .42, .85, vary=.2, bump=.05, bscale=80); simple('iron', (.018, .017, .017), .55, .7, vary=.2, bump=.12, bscale=120)
    simple('steel', (.56, .56, .555), .30, 1, rvar=.0); simple('chrome', (.80, .80, .81), .08, 1, rvar=.015); simple('brass', (.72, .50, .22), .26, 1, vary=.08, rvar=.1); simple('copper', (.62, .36, .23), .28, 1, vary=.1)
    simple('ceramic', (.86, .85, .83), .08, rvar=.04, Coat_Weight=.5); simple('basin', (.84, .82, .78), .45, vary=.02, bump=.05); simple('red', (.45, .015, .01), .3); simple('egg', (.012, .075, .035), .25, vary=.15, bump=.25, bscale=140, Coat_Weight=.7)
    simple('screen', (.006, .006, .008), .07, rvar=.03); simple('terracotta', (.50, .235, .125), .85, vary=.22, bump=.3, bscale=60); simple('paper', (.78, .73, .64), .9, vary=.05)
    simple('leather', (.30, .135, .055), .42, vary=.2, bump=.35, bscale=320); simple('leather_blk', (.02, .018, .017), .36, vary=.2, bump=.3, bscale=320); simple('rope', (.52, .44, .33), .9, vary=.15, bump=.8, bscale=260)
    simple('soil', (.075, .048, .03), .95, vary=.4, bump=1, bscale=40); simple('orange', (.85, .27, .02), .4, vary=.12, bump=.5, bscale=260, Subsurface_Weight=.15); simple('lemon', (.85, .62, .05), .4, vary=.1, bump=.4, bscale=260, Subsurface_Weight=.15)
    simple('candle', (.85, .80, .68), .5, Subsurface_Weight=.5, Subsurface_Radius=(.03, .02, .01));
    for nm, a, b, zs in (('bark', (.075, .058, .042), (.21, .175, .135), 3), ('bark_palm', (.10, .07, .045), (.26, .195, .13), 9)):
        m, g, p, o = new(nm); v = g.oc(); q = g.vadd(g.scale(v, 16, 16, zs), g.scale(g.noise(v, 6, 3, col=True), 1.4)); r1 = g.noise(q, 1, 7, .68); c = g.mix(g.mr(r1, .36, .64), a, b); c = g.mix(g.mr(g.noise(v, 3, 5, .7), .55, .75, 0, .45), c, (.20, .21, .15)); g.set(p, 'Base Color', c); p.inputs['Roughness'].default_value = .95; g.set(p, 'Normal', g.bump(r1, 1, .03))
    simple('l_core', (.006, .012, .004), 1, Specular_IOR_Level=0)
    fabric('linen', (.70, .64, .54)); fabric('linen_white', (.80, .78, .74), sheen=.2, vary=.05); fabric('linen_sand', (.52, .42, .30)); fabric('linen_olive', (.17, .19, .10)); fabric('linen_rust', (.38, .125, .055)); fabric('linen_grey', (.24, .23, .22)); fabric('linen_blue', (.07, .13, .20))
    fabric('boucle', (.78, .73, .65), boucle=True, vary=.16); fabric('outdoor', (.74, .70, .62), 1300, .35); fabric('throw', (.60, .50, .38), 350, 1.0, .5); fabric('towel', (.80, .78, .74), boucle=True, vary=.05)
    # rug: hand-knotted, faded pattern
    m, g, p, o = new('rug'); v = g.oc(); w = g.vadd(v, g.scale(g.noise(v, 14, 3, col=True), .02))
    d = g.vor(g.scale(w, 1, 1, 0), 3.2, 'DISTANCE_TO_EDGE', .25); q = g.vor(g.scale(w, 1, 1, 0), 9, 'F1', .15)
    c = g.mix(g.mr(d, .03, .07), (.33, .21, .14), (.58, .49, .38)); c = g.mix(g.mr(q, .28, .22, 0, .5), c, (.30, .16, .10)); c = g.mix(g.mr(g.noise(v, 2.2, 7, .7), .35, .65, 0, .75), c, (.64, .575, .47))
    f = g.noise(g.scale(v, 1, 1, 0), 420, 2); g.set(p, 'Base Color', g.mix(g.mr(f, .3, .7, .25, 0), c, (.15, .10, .07))); p.inputs['Roughness'].default_value = 1; p.inputs['Sheen Weight'].default_value = .4
    g.set(p, 'Normal', g.bump(f, 1, .004))
    # roof tile: per-instance colour, lichen
    m, g, p, o = new('tile'); v = g.pos(); r = g.rnd()
    c = g.ramp(r, [(0, (.30, .115, .055)), (.25, (.46, .19, .09)), (.55, (.55, .26, .135)), (.8, (.62, .36, .21)), (1, (.40, .22, .15))])
    c = g.mix(g.mr(g.noise(v, 5, 6, .7), .45, .75, 0, .5), c, (.27, .17, .11)); c = g.mix(g.mr(g.noise(v, 11, 6, .75), .62, .72, 0, .6), c, (.40, .38, .28)); c = grime(g, c, .7, .08)
    g.set(p, 'Base Color', c); p.inputs['Roughness'].default_value = .88; g.set(p, 'Normal', g.bump(g.noise(v, 70, 5, .65), .5, .003))
    # foliage
    leaf('l_olive', (.065, .085, .042), (.17, .195, .12), .45, .22, dry=.01); leaf('l_citrus', (.018, .062, .012), (.05, .135, .022), .3, .35, dry=.01); leaf('l_tree', (.03, .072, .014), (.085, .15, .03), .4, .42)
    leaf('l_cypress', (.012, .032, .012), (.035, .07, .022), .6, .2, dry=.02); leaf('l_box', (.022, .06, .012), (.065, .135, .025), .35, .35, dry=.01); leaf('l_palm', (.035, .075, .02), (.095, .15, .045), .4, .3, dry=.04)
    leaf('l_boug', (.36, .02, .13), (.62, .07, .27), .6, .5, (.95, .08, .4), 0); leaf('l_lav', (.13, .085, .30), (.24, .155, .46), .8, .3, dry=0); leaf('l_lavg', (.10, .13, .075), (.19, .22, .13), .7, .3, dry=.05); leaf('l_agave', (.10, .16, .13), (.17, .24, .19), .45, .1, dry=0); leaf('l_fig', (.012, .05, .01), (.035, .11, .02), .25, .3, dry=0)
    leaf('l_white', (.80, .78, .72), (.9, .88, .84), .6, .4, (.95, .93, .85), 0)
    # grass: world-space patchiness and mowing
    m = leaf('grass', (.052, .088, .018), (.135, .178, .045), .45, .45, dry=.05); g = G(m.node_tree); p = m.node_tree.nodes['Principled BSDF']; s = p.inputs['Base Color'].links[0].from_socket
    v = g.pos(); f = g.noise(v, .22, 6, .65); c = g.mix(g.mr(f, .42, .72, 0, .5), s, (.21, .195, .075)); stripe = g.m('SINE', g.m('MULTIPLY', g.sep(v)[0], 2.6)); c = g.hsv(c, v=g.mr(stripe, -.3, .3, .93, 1.07)); g.set(p, 'Base Color', c)
    # ground
    m, g, p, o = new('ground'); v = g.pos(); c = g.mix(g.noise(v, .5, 7, .65), (.05, .065, .02), (.12, .105, .05)); g.set(p, 'Base Color', c); p.inputs['Roughness'].default_value = 1
    m, g, p, o = new('hills'); v = g.pos(); c = g.mix(g.mr(g.noise(v, .012, 8, .65), .4, .62), (.13, .125, .055), (.045, .07, .025)); c = g.mix(g.mr(g.noise(v, .3, 6, .7), .5, .75, 0, .5), c, (.05, .06, .02)); g.set(p, 'Base Color', c); p.inputs['Roughness'].default_value = 1
    m, g, p, o = new('gravel'); r = g.rnd(); c = g.ramp(r, [(0, (.30, .25, .19)), (.4, (.44, .375, .295)), (.75, (.50, .44, .36)), (1, (.38, .35, .31))]); g.set(p, 'Base Color', c); p.inputs['Roughness'].default_value = .85; g.set(p, 'Normal', g.bump(g.noise(g.oc(), 120, 3), .4, .002))
    m, g, p, o = new('gravel_base'); v = g.pos(); d = g.vor(v, 55); c = g.mix(g.mr(d, 0, .7), (.56, .48, .38), (.16, .13, .10)); c = g.mix(g.noise(v, 90, 2), c, (.38, .32, .25)); g.set(p, 'Base Color', c); p.inputs['Roughness'].default_value = .95; g.set(p, 'Normal', g.bump(g.m('SUBTRACT', 1, d), 1, .012))
    # pool mosaic with animated-looking caustic web baked into albedo gain
    m, g, p, o = new('mosaic'); v = g.pos(); x, y, z = g.sep(v)
    cell = g.n('ShaderNodeVectorMath', {'operation': 'SNAP'}, i0=v, i1=(.025, .025, .025)).outputs[0]; rn = g.n('ShaderNodeTexWhiteNoise', {'noise_dimensions': '3D'}, Vector=cell).outputs[0]
    c = g.ramp(rn, [(0, (.05, .27, .33)), (.5, (.10, .40, .45)), (.85, (.20, .52, .54)), (1, (.42, .66, .64))])
    w = g.vadd(v, g.scale(g.noise(v, 1.6, 3, col=True), .55)); k = g.m('MINIMUM', g.vor(w, 2.1, 'DISTANCE_TO_EDGE'), g.vor(g.vadd(w, (3, 7, 0)), 1.5, 'DISTANCE_TO_EDGE'))
    ca = g.m('ADD', .72, g.m('MULTIPLY', g.m('POWER', g.mr(k, .20, 0, 0, 1), 3), 1.5)); c = g.mix(1.0, c, g.n('ShaderNodeCombineColor', i0=ca, i1=ca, i2=ca).outputs[0], 'MULTIPLY'); g.set(p, 'Base Color', c); p.inputs['Roughness'].default_value = .2
    # water
    m, g, p, o = new('water'); v = g.pos(); h = g.m('ADD', g.m('MULTIPLY', g.noise(g.scale(v, 1, 1.5, 1), 1.7, 3, .5, .4), 1), g.m('MULTIPLY', g.noise(v, 6.5, 2, .5, .5), .16)); nb = g.bump(h, .32, .07)
    gl = g.n('ShaderNodeBsdfGlass', Color=(.93, .99, 1), Roughness=0., IOR=1.333, Normal=nb); tr = g.n('ShaderNodeBsdfTransparent', Color=(.86, .96, .97)); lp = g.n('ShaderNodeLightPath')
    mx = g.n('ShaderNodeMixShader', i0=g.m('MAXIMUM', lp.outputs['Is Shadow Ray'], lp.outputs['Is Diffuse Ray']), i1=gl.outputs[0], i2=tr.outputs[0]); g.L(mx.outputs[0], o.inputs[0])
    g.L(g.n('ShaderNodeVolumeAbsorption', Color=(.45, .86, .92), Density=.22).outputs[0], o.inputs['Volume'])
    # window glass: single sheet, slightly wavy, transparent to light
    for nm, tint in (('glass', (.94, .97, .95)), ('glass_clear', (.98, .99, .985))):
        m, g, p, o = new(nm); fr = g.n('ShaderNodeFresnel', IOR=1.5, Normal=g.bump(g.noise(g.pos(), 1.1, 2), .03, .02)); gl = g.n('ShaderNodeBsdfGlossy', Color=(1, 1, 1), Roughness=0.0, Normal=g.bump(g.noise(g.pos(), 1.1, 2), .03, .02)); tr = g.n('ShaderNodeBsdfTransparent', Color=tint)
        lp = g.n('ShaderNodeLightPath'); f = g.m('MULTIPLY', g.m('MULTIPLY', fr.outputs[0], 1.6, clamp=True), g.m('SUBTRACT', 1, g.m('MAXIMUM', lp.outputs['Is Shadow Ray'], lp.outputs['Is Diffuse Ray'])))
        mx = g.n('ShaderNodeMixShader', i0=f, i1=tr.outputs[0], i2=gl.outputs[0]); g.L(mx.outputs[0], o.inputs[0])
    m, g, p, o = new('glass_solid'); p.inputs['Transmission Weight'].default_value = 1; p.inputs['Roughness'].default_value = .0; p.inputs['Base Color'].default_value = (.93, .97, .95, 1); p.inputs['IOR'].default_value = 1.5
    lp = g.n('ShaderNodeLightPath'); tr = g.n('ShaderNodeBsdfTransparent', Color=(.9, .94, .92)); mx = g.n('ShaderNodeMixShader', i0=lp.outputs['Is Shadow Ray'], i1=p.outputs[0], i2=tr.outputs[0]); g.L(mx.outputs[0], o.inputs[0])
    simple('mirror', (.93, .94, .93), .01, 1, rvar=.008)
    # sheer curtain
    m, g, p, o = new('sheer'); v = g.oc(); d = g.n('ShaderNodeBsdfDiffuse', Color=(.82, .80, .75)); t = g.n('ShaderNodeBsdfTranslucent', Color=(.88, .86, .80)); tr = g.n('ShaderNodeBsdfTransparent')
    a = g.n('ShaderNodeMixShader', i0=.55, i1=d.outputs[0], i2=t.outputs[0]); b = g.n('ShaderNodeMixShader', i0=.28, i1=a.outputs[0], i2=tr.outputs[0]); g.L(b.outputs[0], o.inputs[0])
    # paintings
    for i, (a, b, c3) in enumerate((((.72, .66, .56), (.36, .15, .07), (.05, .06, .07)), ((.70, .68, .62), (.12, .20, .24), (.55, .36, .16)), ((.74, .70, .62), (.22, .24, .14), (.45, .30, .17)))):
        m, g, p, o = new(f'art{i}'); v = g.vadd(g.oc(), (i*5.1, i*3.3, i)); w = g.vadd(v, g.scale(g.noise(v, 1.4, 4, col=True), .9)); n1 = g.noise(w, 1.2, 2, .4)
        c = g.mix(g.mr(n1, .52, .54), a, b); c = g.mix(g.mr(g.noise(g.vadd(w, (4, 4, 4)), .9, 2, .4), .60, .615), c, c3); st = g.noise(g.scale(v, 6, 90, 60), 1, 5, .7); c = g.mix(g.mr(st, .4, .8, 0, .3), c, a); g.set(p, 'Base Color', c); p.inputs['Roughness'].default_value = .65; g.set(p, 'Normal', g.bump(st, .5, .002))
    emit('bulb', (1, .70, .42), 14); emit('opal', (1, .80, .60), 3.2); emit('opal_dim', (1, .80, .60), 1.2); emit('led', (1, .72, .45), 9); emit('flame', (1, .33, .06), 14); emit('poollight', (.65, .92, 1), 18); emit('clock', (.3, .7, 1), .06)
