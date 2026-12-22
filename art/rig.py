"""Blender helpers: a clean Cycles scene, stone and metal materials, lights, a camera."""
import bpy, numpy as np, math
from mathutils import Vector

def reset(w, h, samples=48, transparent=True, exposure=0.0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene; r = s.render
    r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = w, h; r.resolution_percentage = 100
    r.film_transparent = transparent; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'
    c = s.cycles; c.device = 'CPU'; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .03
    c.use_denoising = True
    try: c.denoiser = 'OPENIMAGEDENOISE'
    except Exception as e: print('denoiser', e)
    c.max_bounces = 5; c.diffuse_bounces = 3; c.glossy_bounces = 3
    s.view_settings.view_transform = 'AgX'
    try: s.view_settings.look = 'AgX - Medium High Contrast'
    except Exception: pass
    s.view_settings.exposure = exposure
    w_ = bpy.data.worlds.new('w'); s.world = w_; w_.use_nodes = True
    bg = w_.node_tree.nodes.get('Background') or w_.node_tree.nodes.new('ShaderNodeBackground')
    bg.inputs[0].default_value = (.004, .005, .007, 1); bg.inputs[1].default_value = 1
    r.use_persistent_data = True
    return s

def obj(name, v, f, mat=None, smooth=True, parent=None):
    me = bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co', np.asarray(v, np.float32).ravel())
    n = len(f); me.loops.add(n * 3); me.loops.foreach_set('vertex_index', np.asarray(f, np.int32).ravel())
    me.polygons.add(n); me.polygons.foreach_set('loop_start', np.arange(0, n * 3, 3, dtype=np.int32))
    me.update(calc_edges=True); me.validate()
    if smooth: me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool))
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if mat: me.materials.append(mat)
    if parent: o.parent = parent
    return o
def load(name, path, mat=None, parent=None):
    d = np.load(path); return obj(name, d['v'], d['f'], mat, True, parent)

def _n(nt, t, **k):
    n = nt.nodes.new(t)
    for a, b in k.items(): setattr(n, a, b)
    return n
def bsdf(m): return next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')

def _c(c): return (*c, 1) if len(c) == 3 else tuple(c)
def stone(name, dark=(.018, .019, .022), light=(.11, .105, .10), rough=(.42, .75), scale=3.0, bump=.35, dust=.35, crack=1.0, weave=0, tint=False):
    """Basalt: fine grain, pits, hairline cracks, dirt in the hollows, edges worn pale, dust where it faces up. With weave it is cloth."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; L = nt.links.new; b = bsdf(m)
    def ramp(src, *stops):
        r = _n(nt, 'ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position, e[0].color = stops[0][0], _c(stops[0][1]); e[1].position, e[1].color = stops[-1][0], _c(stops[-1][1])
        for p, c in stops[1:-1]: k = e.new(p); k.color = _c(c)
        L(src, r.inputs[0]); return r.outputs[0]
    def noi(sc, det, ro, vec=None, dist=0):
        n = _n(nt, 'ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = det; n.inputs['Roughness'].default_value = ro; n.inputs['Distortion'].default_value = dist; L(vec or tc.outputs['Object'], n.inputs['Vector']); return n.outputs[0]
    def math_(op, x, y=None, k=None):
        n = _n(nt, 'ShaderNodeMath', operation=op); L(x, n.inputs[0]); 
        if y is not None: L(y, n.inputs[1])
        if k is not None: n.inputs[1].default_value = k
        return n.outputs[0]
    def mixc(f, x, y, mode='MIX'):
        n = _n(nt, 'ShaderNodeMix', data_type='RGBA', blend_type=mode); (L(f, n.inputs[0]) if not isinstance(f, (int, float)) else setattr(n.inputs[0], 'default_value', f))
        for s_, v in ((n.inputs[6], x), (n.inputs[7], y)): (L(v, s_) if hasattr(v, 'node') else setattr(s_, 'default_value', _c(v)))
        return n.outputs[2]
    tc = _n(nt, 'ShaderNodeTexCoord'); geo = _n(nt, 'ShaderNodeNewGeometry'); big = noi(scale, 10, .62, dist=.6); grain = noi(scale * 24, 12, .74)
    mid = [d * .5 + l * .5 for d, l in zip(dark, light)]
    col = ramp(big, (.30, dark), (.50, [d * .72 + l * .28 for d, l in zip(dark, light)]), (.74, mid)); sp = ramp(grain, (.38, (.45, .45, .45)), (.62, (1.35, 1.35, 1.35))); col = mixc(.75, col, sp, 'MULTIPLY')
    dirt = ramp(geo.outputs['Pointiness'], (.44, (.28, .26, .25)), (.495, (1, 1, 1))); col = mixc(.9, col, dirt, 'MULTIPLY')
    wear = math_('MULTIPLY', ramp(geo.outputs['Pointiness'], (.507, (0, 0, 0)), (.545, (1, 1, 1))), ramp(noi(scale * 5, 8, .7), (.36, (.15, .15, .15)), (.60, (1, 1, 1)))); col = mixc(wear, col, light)
    h = math_('MULTIPLY', grain, k=.55)
    if crack:
        w = _n(nt, 'ShaderNodeMix', data_type='VECTOR'); w.inputs[0].default_value = .16; L(tc.outputs['Object'], w.inputs[4]); nn = _n(nt, 'ShaderNodeTexNoise'); nn.inputs['Scale'].default_value = scale * 1.6; nn.inputs['Detail'].default_value = 8; L(tc.outputs['Object'], nn.inputs['Vector']); L(nn.outputs[1], w.inputs[5])
        ve = _n(nt, 'ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE'); ve.inputs['Scale'].default_value = scale * .8; L(w.outputs[1], ve.inputs['Vector']); cr = math_('MULTIPLY', ramp(ve.outputs[0], (.0, (1, 1, 1)), (.016, (0, 0, 0))), ramp(noi(scale * .7, 3, .5), (.50, (0, 0, 0)), (.60, (crack,) * 3)))
        vo = _n(nt, 'ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = scale * 9; L(w.outputs[1], vo.inputs['Vector']); pit = math_('MULTIPLY', ramp(vo.outputs[0], (.05, (1, 1, 1)), (.24, (0, 0, 0))), ramp(noi(scale * 2.2, 4, .6), (.48, (0, 0, 0)), (.60, (1, 1, 1))))
        col = mixc(math_('MULTIPLY', cr, k=.85), col, [d * .25 for d in dark]); col = mixc(math_('MULTIPLY', pit, k=.6), col, [d * .5 for d in dark])
        h = math_('SUBTRACT', math_('SUBTRACT', h, math_('MULTIPLY', cr, k=1.6)), math_('MULTIPLY', pit, k=1.1)); h = math_('ADD', h, math_('MULTIPLY', noi(scale * 5.5, 5, .55), k=.7))
    if tint:                                                                       # markings painted on the mesh, so their edges stay soft
        at = _n(nt, 'ShaderNodeAttribute', attribute_name='tint'); col = mixc(1.0, col, at.outputs[0], 'MULTIPLY'); col = mixc(at.outputs[3], col, mixc(1.0, mixc(1.0, col, (1.5, 1.42, 1.3), 'MULTIPLY'), (.17, .155, .135), 'ADD'))
    if weave:
        for ax in 'XZ':
            wv = _n(nt, 'ShaderNodeTexWave', bands_direction=ax); wv.inputs['Scale'].default_value = weave; wv.inputs['Distortion'].default_value = 1.4; wv.inputs['Detail Scale'].default_value = 3; L(tc.outputs['Object'], wv.inputs['Vector']); h = math_('ADD', h, math_('MULTIPLY', wv.outputs[1], k=.55))
    sep = _n(nt, 'ShaderNodeSeparateXYZ'); L(geo.outputs['Normal'], sep.inputs[0]); up = _n(nt, 'ShaderNodeMapRange'); up.inputs[1].default_value = .55; up.inputs[2].default_value = 1.0; up.inputs[4].default_value = dust; L(sep.outputs[2], up.inputs[0])
    col = mixc(math_('MULTIPLY', up.outputs[0], ramp(noi(scale * 3, 8, .7), (.35, (.2, .2, .2)), (.62, (1, 1, 1)))), col, (.17, .15, .13)); L(col, b.inputs['Base Color'])
    rr = _n(nt, 'ShaderNodeMapRange'); rr.inputs[1].default_value = .3; rr.inputs[2].default_value = .7; rr.inputs[3].default_value = rough[0]; rr.inputs[4].default_value = rough[1]; L(math_('ADD', math_('MULTIPLY', big, k=.5), math_('MULTIPLY', grain, k=.5)), rr.inputs[0]); L(rr.outputs[0], b.inputs['Roughness'])
    bu = _n(nt, 'ShaderNodeBump'); bu.inputs['Strength'].default_value = min(1, bump * 1.5); bu.inputs['Distance'].default_value = .035 / scale ** .5; L(h, bu.inputs['Height']); L(bu.outputs[0], b.inputs['Normal'])
    return m
def plume(name):
    """A feather: near black, paler along the shaft and the worn edge, with a cold sheen. Points carry how far they are from the shaft and from the root."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; L = nt.links.new; b = bsdf(m); at = _n(nt, 'ShaderNodeAttribute', attribute_name='vane'); sp = _n(nt, 'ShaderNodeSeparateXYZ'); L(at.outputs[1], sp.inputs[0])
    r = _n(nt, 'ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position = 0; e[0].color = (.13, .115, .10, 1); e[1].position = 1; e[1].color = (.070, .070, .078, 1)
    for p, c in ((.10, (.020, .020, .024)), (.62, (.014, .015, .019)), (.88, (.026, .027, .032))): k = e.new(p); k.color = (*c, 1)
    L(sp.outputs[0], r.inputs[0]); oi = _n(nt, 'ShaderNodeObjectInfo'); mr = _n(nt, 'ShaderNodeMapRange'); mr.inputs[3].default_value = .5; mr.inputs[4].default_value = 1.35; L(oi.outputs['Random'], mr.inputs[0])
    mx = _n(nt, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); mx.inputs[0].default_value = 1; L(r.outputs[0], mx.inputs[6]); L(mr.outputs[0], mx.inputs[7]); L(mx.outputs[2], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = .39; b.inputs['Specular IOR Level'].default_value = .75; b.inputs['Specular Tint'].default_value = (.84, .89, 1, 1)
    return m
def metal(name, col=(.12, .10, .09), rough=.38, metallic=1.0, wear=(.42, .33, .26), scale=5, bump=.12):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; L = nt.links.new; b = bsdf(m)
    tc = _n(nt, 'ShaderNodeTexCoord'); n1 = _n(nt, 'ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = scale; n1.inputs['Detail'].default_value = 8; L(tc.outputs['Object'], n1.inputs['Vector'])
    geo = _n(nt, 'ShaderNodeNewGeometry'); pr = _n(nt, 'ShaderNodeValToRGB'); pr.color_ramp.elements[0].position = .50; pr.color_ramp.elements[1].position = .58; L(geo.outputs['Pointiness'], pr.inputs[0])
    mix = _n(nt, 'ShaderNodeMix', data_type='RGBA'); mix.inputs[6].default_value = (*col, 1); mix.inputs[7].default_value = (*wear, 1); L(pr.outputs[0], mix.inputs[0]); L(mix.outputs[2], b.inputs['Base Color'])
    b.inputs['Metallic'].default_value = metallic
    rr = _n(nt, 'ShaderNodeMapRange'); rr.inputs[3].default_value = rough - .12; rr.inputs[4].default_value = rough + .2; L(n1.outputs[0], rr.inputs[0]); L(rr.outputs[0], b.inputs['Roughness'])
    bu = _n(nt, 'ShaderNodeBump'); bu.inputs['Strength'].default_value = bump; bu.inputs['Distance'].default_value = .02; L(n1.outputs[0], bu.inputs['Height']); L(bu.outputs[0], b.inputs['Normal'])
    return m
def plain(name, col, rough=.5, metallic=0, sss=0, trans=0, coat=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = bsdf(m)
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metallic
    b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Transmission Weight'].default_value = trans; b.inputs['Coat Weight'].default_value = coat
    return m
def glow(name, col, power):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = bsdf(m)
    b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = power
    return m

def eye(name, pupil=(.03, .03), core=(1.0, .36, .03), edge=(.30, .006, .0), power=1.0):
    """An ember behind glass: a dark pupil, hot around it, deep red toward the lids. Looks along -y."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; L = nt.links.new; b = bsdf(m)
    tc = _n(nt, 'ShaderNodeTexCoord'); mp = _n(nt, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / pupil[0], 0, 1 / pupil[1]); L(tc.outputs['Object'], mp.inputs[0])
    ln = _n(nt, 'ShaderNodeVectorMath', operation='LENGTH'); L(mp.outputs[0], ln.inputs[0]); dv = _n(nt, 'ShaderNodeMath', operation='DIVIDE'); dv.inputs[1].default_value = 4; L(ln.outputs['Value'], dv.inputs[0])
    r = _n(nt, 'ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position = .20; e[0].color = (.02, .0, .0, 1); e[1].position = .95; e[1].color = (*edge, 1)
    k = e.new(.29); k.color = (*core, 1); k = e.new(.50); k.color = (.85, .13, .008, 1); L(dv.outputs[0], r.inputs[0]); L(r.outputs[0], b.inputs['Emission Color'])
    b.inputs['Base Color'].default_value = (.02, 0, 0, 1); b.inputs['Roughness'].default_value = .08; b.inputs['Emission Strength'].default_value = power
    return m

def aim(o, to): o.rotation_euler = (Vector(to) - o.location).to_track_quat('-Z', 'Y').to_euler()
def area(loc, to, power, col=(1, 1, 1), size=1.5, sy=None):
    l = bpy.data.lights.new('a', 'AREA'); l.energy = power; l.color = col; l.size = size
    if sy: l.shape = 'RECTANGLE'; l.size_y = sy
    o = bpy.data.objects.new('a', l); bpy.context.scene.collection.objects.link(o); o.location = loc; aim(o, to); return o
def point(loc, power, col=(1, .25, .1), r=.1):
    l = bpy.data.lights.new('p', 'POINT'); l.energy = power; l.color = col; l.shadow_soft_size = r
    o = bpy.data.objects.new('p', l); bpy.context.scene.collection.objects.link(o); o.location = loc; return o
def camera(loc, to, lens=60):
    c = bpy.data.cameras.new('c'); c.lens = lens; o = bpy.data.objects.new('c', c); bpy.context.scene.collection.objects.link(o)
    o.location = loc; aim(o, to); bpy.context.scene.camera = o; return o
def empty(loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new('e', None); bpy.context.scene.collection.objects.link(o); o.location = loc
    if parent: o.parent = parent
    return o
def render(path):
    bpy.context.scene.render.filepath = path; bpy.ops.render.render(write_still=True)
EMBER = (1.0, .16, .045); MOON = (.72, .82, 1.0)
