"""Lighting rigs, cameras and render settings."""
import bpy, math
from mathutils import Vector
import warnings; warnings.filterwarnings("ignore", category=DeprecationWarning)
rad = math.radians
# name: cam, target, lens, sun azimuth (deg, 0=N, 90=E, 180=S, 270=W), sun elevation, exposure(EV), interior-light gain, cloud, fstop, focus point
SHOTS = {
 '01_pool_hero':   dict(cam=(3.6, -31.0, 2.5), tgt=(-1.6, -4, 2.9), lens=25, az=228, el=25, ev=-.55, lit=.6, cl=1.0, f=8),
 '02_aerial':      dict(cam=(33, -72, 33), tgt=(-1, -6, 0), lens=31, az=238, el=32, ev=-.45, lit=.4, cl=.4, f=11),
 '03_entrance':    dict(cam=(-7.6, 45.0, 1.75), tgt=(1.6, 14, 3.7), lens=26, az=305, el=24, ev=-.2, lit=.8, cl=.9, f=8),
 '04_dusk_pool':   dict(cam=(-6.6, -26.6, 1.9), tgt=(1.0, -3, 2.6), lens=24, az=255, el=-3.2, ev=5.0, lit=1.0, cl=.6, f=5.6),
 '05_loggia':      dict(cam=(-10.3, -1.0, 1.5), tgt=(3.4, .1, 1.35), lens=24, az=225, el=26, ev=.35, lit=.8, cl=.6, f=4, foc=(-6.6, 0, .6), wb=5900),
 '06_living':      dict(cam=(-3.08, 12.6, 1.4), tgt=(-8.25, 5.4, 1.3), lens=23, az=205, el=24, ev=2.7, lit=.7, cl=.4, f=5.6, wb=5150),
 '07_kitchen':     dict(cam=(19.9, 5.0, 1.45), tgt=(14.9, 10.6, 1.2), lens=23, az=102, el=30, ev=3.1, lit=.9, cl=.4, f=5.6, wb=5000),
 '08_dining':      dict(cam=(3.0, 2.95, 1.4), tgt=(7.9, 7.0, 1.3), lens=23, az=215, el=22, ev=2.7, lit=.7, cl=.4, f=5.6, wb=5050),
 '09_master_bed':  dict(cam=(-13.0, -1.3, 1.35), tgt=(-16.9, 3.8, 1.1), lens=22, az=225, el=24, ev=2.2, lit=.8, cl=.4, f=5.6, wb=5200),
 '10_master_bath': dict(cam=(-14.0, 6.0, 1.4), tgt=(-18.4, 10.0, 1.05), lens=22, az=262, el=26, ev=2.6, lit=.8, cl=.4, f=5.6, wb=5000),
}
def world():
    sc = bpy.context.scene; w = bpy.data.worlds.get("Sky") or bpy.data.worlds.new("Sky"); sc.world = w; w.use_nodes = True; t = w.node_tree; t.nodes.clear()
    import mats; g = mats.G(t); out = g.n('ShaderNodeOutputWorld'); bg = g.n('ShaderNodeBackground'); sky = g.n('ShaderNodeTexSky'); sky.name = "SKY"; bg.name = "BG"
    sky.sky_type = 'MULTIPLE_SCATTERING'; sky.sun_disc = True; sky.sun_size = rad(.55); sky.sun_intensity = .85; sky.aerosol_density = 1.3; sky.air_density = 1.0
    d = g.n('ShaderNodeTexCoord').outputs['Generated']; x, y, z = g.sep(d); k = g.m('DIVIDE', 1, g.m('ADD', g.m('MAXIMUM', z, 0), .10)); p = g.n('ShaderNodeCombineXYZ', i0=g.m('MULTIPLY', x, k), i1=g.m('MULTIPLY', y, k), i2=.0).outputs[0]
    wv = g.vadd(p, g.scale(g.noise(p, .7, 3, col=True), .9)); n1 = g.noise(g.scale(wv, 1, .45, 1), .75, 10, .60); n2 = g.noise(p, .28, 3); f = g.m('MULTIPLY', g.mr(n1, .47, .80), g.mr(n2, .38, .62)); f = g.m('MULTIPLY', f, g.mr(z, .015, .12)); cl = g.n('ShaderNodeValue'); cl.name = "CLOUD"; f = g.m('MULTIPLY', f, cl.outputs[0], clamp=True)
    up = g.n('ShaderNodeTexSky'); up.name = "SKYC"; up.sky_type = 'MULTIPLE_SCATTERING'; up.sun_disc = False
    lum = g.n('ShaderNodeRGBToBW', i0=up.outputs[0]).outputs[0]; cc = g.n('ShaderNodeVectorMath', {'operation': 'SCALE'}, i0=(1.0, .955, .90)); g.set(cc, 'Scale', g.m('ADD', g.m('MULTIPLY', lum, 1.9), .0)); c = g.mix(f, sky.outputs[0], cc.outputs[0])
    g.L(c, bg.inputs[0]); g.L(bg.outputs[0], out.inputs[0])
def setup():
    sc = bpy.context.scene; world(); c = bpy.data.collections.new("Cameras"); sc.collection.children.link(c)
    for n, s in SHOTS.items():
        cd = bpy.data.cameras.new(n); o = bpy.data.objects.new(n, cd); c.objects.link(o); o.location = s['cam']; d = Vector(s['tgt'])-Vector(s['cam'])
        lvl = Vector((d.x, d.y, 0)) if n != '02_aerial' else d; o.rotation_euler = lvl.to_track_quat('-Z', 'Y').to_euler()       # architectural: verticals stay vertical, use lens shift
        cd.lens = s['lens']; cd.sensor_width = 36; cd.clip_end = 20000; cd.clip_start = .05
        if n != '02_aerial': cd.shift_y = d.z/Vector((d.x, d.y)).length*s['lens']/36
        cd.dof.use_dof = True; cd.dof.aperture_fstop = s['f']; cd.dof.focus_distance = (Vector(s.get('foc', s['tgt']))-Vector(s['cam'])).length; cd.dof.aperture_blades = 9
    for l in bpy.data.lights: l["base"] = l.energy
    r = sc.render; r.engine = 'CYCLES'; cy = sc.cycles; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .03; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.max_bounces = 10; cy.diffuse_bounces = 5; cy.glossy_bounces = 5; cy.transmission_bounces = 8; cy.transparent_max_bounces = 24; cy.sample_clamp_indirect = 6; cy.caustics_reflective = False; cy.caustics_refractive = False; cy.blur_glossy = .3
    r.use_persistent_data = True; sc.view_settings.view_transform = 'AgX'
    try: sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception as e: print(e)
    apply('01_pool_hero')
def apply(n):
    sc = bpy.context.scene; s = SHOTS[n]; sc.camera = bpy.data.objects[n]; t = sc.world.node_tree.nodes; a = rad(s['az'])
    for k in ("SKY", "SKYC"): t[k].sun_elevation = rad(s['el']); t[k].sun_rotation = -a if False else math.atan2(-math.sin(a), math.cos(a))
    t["CLOUD"].outputs[0].default_value = s['cl']; t["BG"].inputs[1].default_value = .1; sc.view_settings.exposure = s['ev']; v = sc.view_settings; v.use_white_balance = 'wb' in s; v.white_balance_temperature = s.get('wb', 6500); g = s['lit']
    for l in bpy.data.lights:
        if "base" in l: l.energy = l["base"]*g*(.35 if n != '04_dusk_pool' else .16)
    for nm, b in (('bulb', 14), ('opal', 3.2), ('flame', 14)): bpy.data.materials[nm].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = b*g*(.8 if n != '04_dusk_pool' else .5)
