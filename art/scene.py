"""Builds the hero scene. python3 scene.py plate out.png W H samples  |  python3 scene.py heads outdir W H samples kind"""
import sys, json, time, random
from rig import *
import body as B, raven as R, raccoon as C
from sdf import ell, mesh, noise, V
M = sys.argv[sys.argv.index('-m') + 1] if '-m' in sys.argv else '/home/user/work/out/mesh/'
FLOOR = B.TOP - 1.80; WALL = 5.2; ARCH_Z = -1.15
SPAN = 14.0; CZ = -1.20; SHIFT = 2.55                  # units across the wide plate, its middle height, and how far left of him it is centred

def link(me, name, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), parent=None):
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot; o.scale = scale
    if parent: o.parent = parent
    return o
def mats():
    return dict(dog=stone('dog', dark=(.020, .021, .025), light=(.27, .255, .24), rough=(.38, .70), bump=.32, dust=.18),
        wall=stone('wall', dark=(.030, .029, .030), light=(.15, .14, .13), rough=(.6, .92), scale=1.2, bump=.6, dust=.5),
        floor=stone('floor', dark=(.016, .016, .018), light=(.08, .075, .07), rough=(.10, .42), scale=.8, bump=.25, dust=.0),
        plinth=stone('plinth', dark=(.028, .027, .028), light=(.17, .16, .15), rough=(.45, .8), scale=1.4, bump=.4, dust=.35),
        iron=metal('iron', (.055, .050, .048), .42, 1, (.30, .24, .19)), bone=plain('bone', (.60, .53, .42), .35, coat=.3), eye=eye('eye', (.018, .050), power=1.15), eye_r=eye('eye_r', (.032, .032)), eye_c=eye('eye_c', (.036, .040)),
        wax=plain('wax', (.42, .30, .20), .5, sss=.4), paper=plain('paper', (.30, .24, .17), .8), clay=stone('clay', (.05, .035, .028), (.20, .13, .09), (.5, .8), 3, .2, .3),
        flame=glow('flame', (1, .36, .07), 26), cloth=stone('cloth', (.055, .008, .007), (.27, .055, .038), (.6, .9), 2.2, .26, .06, 0, 40),
        feather=stone('feather', (.012, .013, .017), (.16, .16, .17), (.26, .5), 3, .25, .12, 0), horn=stone('horn', (.020, .018, .017), (.24, .20, .16), (.16, .34), 4, .12, 0, 0),
        strap=stone('strap', (.045, .009, .008), (.22, .05, .035), (.35, .6), 4, .35, .05, 0), cover=stone('cover', (.055, .012, .010), (.26, .10, .06), (.42, .75), 2.4, .5, .25), page=plain('page', (.42, .34, .24), .8),
        fur=stone('fur', (.045, .044, .046), (.24, .23, .215), (.42, .74), 3, .35, .15, tint=True),
        brass=metal('brass', (.30, .17, .06), .34, 1, (.62, .42, .20)), glass=plain('glass', (1, .72, .45), .08, trans=1), fire=glow('fire', (1, .34, .06), 34))
MASCOT = {
    'cerberus': dict(tilt={'left': 3, 'mid': 8, 'right': 3}, static=[('body', 'dog'), ('claws', 'bone')], heads=B.HEADS, piv=B.PIV, hinge=(0, -.05, -.02),
        skull=lambda k: [(f'skull-{k}', 'dog'), ('tup', 'bone')], jaw=[('jaw', 'dog'), ('tlow', 'bone')], eye=((.258, -.540, .322), (.112, .082, .074), -27, 16)),
    'raven': dict(eyem='eye_r', tilt={'mid': 7}, static=[('rv-body', 'feather'), ('rv-mantle', 'cloth'), ('rv-feet', 'horn'), ('rv-claws', 'horn'), ('rv-cover', 'cover'), ('rv-page', 'page'), ('rv-iron', 'iron')],
        heads={'mid': ((0, 0, 0), -14, 0)}, piv=R.PIV, hinge=(0, -.30, -.05),
        skull=lambda k: [('rv-head', 'feather'), ('rv-bup', 'horn'), ('rv-hood', 'cloth')], jaw=[('rv-blow', 'horn')], eye=((.325, -.44, .212), (.092, .070, .088), 0, 0)),
    'raccoon': dict(eyem='eye_c', static=[('rc-body', 'fur'), ('rc-arms', 'fur'), ('rc-claws', 'horn'), ('rc-tail', 'fur'), ('rc-scarf', 'cloth'), ('rc-keys', 'brass'), ('rc-liron', 'iron'), ('rc-lglass', 'glass'), ('rc-lfire', 'fire'), ('rc-lwick', 'wax')],
        heads={'mid': ((0, 0, .02), -8, -4)}, piv=C.PIV, hinge=(0, -.10, -.08),
        skull=lambda k: [('rc-face', 'fur'), ('rc-mask', 'iron'), ('rc-tup', 'bone')], jaw=[('rc-jaw', 'fur'), ('rc-tlow', 'bone')], eye=((.34, -.500, .245), (.115, .085, .085), -14, 0)),
}
SCALE = {'cerberus': 1.0, 'raven': 1.16, 'raccoon': 1.10}
def nose(o, mt):
    me = o.data; n = len(me.polygons); c = np.empty(n * 3, np.float32); me.polygons.foreach_get('center', c); c = c.reshape(-1, 3); me.materials.append(mt['horn'])
    me.polygons.foreach_set('material_index', ((c[:, 1] < -1.375 - .10 * np.abs(c[:, 0])) & (c[:, 2] > .035)).astype(np.int32)); me.update()
def markings(o, mesh_name):
    """The raccoon's pale and dark fur, painted on the points of the mesh. The edges fray into strands instead of stepping."""
    me = o.data; n = len(me.vertices); c = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', c); c = c.reshape(-1, 3); x, y, z = np.abs(c[:, 0]), c[:, 1], c[:, 2]
    fray = .055 * noise(c * V(1, 1, .5), 17, 3) + .035 * noise(c * V(1, 1, .4), 34, 4)
    def up(v, at, w=.045): t = np.clip((v + fray - at) / w + .5, 0, 1); return t * t * (3 - 2 * t)      # 0 below a line, 1 above it
    P = np.zeros(n); D = np.zeros(n)
    if mesh_name == 'rc-face':
        brow = up(z, .44 + .20 * x) * (1 - up(z, .63 + .30 * x)) * up(x, .09) * (1 - up(y, .16))
        snout = (1 - up(y, -.42)) * (1 - up(z, .10)) * up(x, .035 + .05 * (z > 0))
        cheek = up(x, .47 + .55 * np.maximum(0, -z - .20)) * (1 - up(z, .06 - .22 * (x - .5))) * (1 - up(y, .22))
        rim = up(z, .92) * up(np.abs(x - .66), .17, .06)
        P = np.maximum.reduce([brow, snout, cheek, rim]) * .95
        band = up(z, .04 - .10 * np.maximum(0, x - .5)) * (1 - up(z, .43 + .20 * x)) * up(x, .09) * (1 - up(y, .10))
        tear = up(x, .24) * (1 - up(x, .56)) * (1 - up(z, .08)) * up(z, -.34) * (1 - up(y, -.02)) * up(y, -.66)            # runs down from the eyes
        D = np.maximum.reduce([band, tear, (1 - up(y, -1.13, .03)) * up(z, -.03, .03), (1 - up(x, .055)) * up(z, .30) * (1 - up(z, .74)) * (1 - up(y, .1)) * .85, up(z, .78) * (1 - up(y, .13)) * (1 - rim) * .8])
    elif mesh_name == 'rc-jaw': P = (1 - up(y, -.42, .10) * up(x, .05) * .75) * .92
    elif mesh_name == 'rc-tail':
        u = C.tail(c)[1]; t = np.abs(u / .60 % 1 - .5) * 1.6; D = up(t, .40, .07); P = 1 - D; D = np.maximum(D, up(u, 3.3))
    elif mesh_name == 'rc-body':
        P = (1 - up(y, -.15)) * (1 - up(x, .60 - .10 * np.abs(z + 2.4), .10)) * up(z, -3.3) * (1 - up(z, -1.1)) * .9; D = (1 - up(z, -3.12)) * (1 - up(y, -.72)) * up(x, .6)
    elif mesh_name == 'rc-arms': D = 1 - up(y, -.90, .10)
    col = np.ones((n, 4), np.float32); col[:, :3] = 1 - D[:, None] * V(.76, .755, .745); col[:, 3] = P * (1 - D)      # colour darkens, the fourth channel turns the stone pale
    me.attributes.new('tint', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', col.ravel()); me.update()
def head(who, kind, mt, yaw=0, pitch=0, roll=0, jaw=0):
    """One head on its pivot. Yaw and pitch are on top of how the head rests."""
    K = MASCOT[who]; T, y0, r0 = K['heads'][kind]; S = SCALE[who]; piv = empty([(a + b) * S + (0, 0, B.TOP * (1 - S))[i] for i, (a, b) in enumerate(zip(T, K['piv']))]); piv.scale = (S,) * 3
    piv.rotation_mode = 'YXZ'; off = tuple(-a for a in K['piv']); hg = K['hinge']; objs = []
    for n, m in K['skull'](kind): 
        o = load(n, M + n + '.npz', mt[m]); o.parent = piv; o.location = off; objs.append(o)
        if n == 'rc-face': markings(o, n)
        if n[:5] == 'skull': nose(o, mt)
    h = empty([a + b for a, b in zip(off, hg)], piv)
    for n, m in K['jaw']: o = load(n, M + n + '.npz', mt[m]); o.parent = h; o.location = tuple(-a for a in hg); objs.append(o); markings(o, n) if n == 'rc-jaw' else None
    (ex, ey, ez), er, slant, turn = K['eye']; eyes = []
    for sx in (-1, 1):
        v, f = mesh(lambda p: ell(p, (0, 0, 0), er), (-.14,) * 3, (.14,) * 3, .012)
        o = obj('ey', v, f, mt[K.get('eyem', 'eye')]); o.parent = piv; o.location = (off[0] + sx * ex, off[1] + ey, off[2] + ez); o.rotation_euler = (0, sx * math.radians(slant), sx * math.radians(turn)); objs.append(o); eyes.append(o)
    def pose(yaw=0, pitch=0, roll=0, jaw=0):
        piv.rotation_euler = (math.radians(pitch + K.get('tilt', {}).get(kind, 0)), math.radians(r0 + roll), math.radians(y0 + yaw)); h.rotation_euler = (math.radians(jaw), 0, 0)
    pose(yaw, pitch, roll, jaw)
    return dict(piv=piv, objs=objs, eyes=eyes, pose=pose)
def static(who, mt):
    out = []; S = SCALE[who]
    for n, m in MASCOT[who]['static']:
        o = load(n, M + n + '.npz', mt[m]); out.append(o)
        if who == 'raccoon': markings(o, n) if n in ('rc-body', 'rc-arms', 'rc-tail') else None
        o.scale = (S,) * 3; o.location = (0, 0, B.TOP * (1 - S))
        if n == 'rc-lglass': o.visible_shadow = False
    if who == 'raccoon': point((0, -1.50 * S, B.TOP * (1 - S) - 2.32 * S), 95, (1, .36, .12), .10)
    if who == 'cerberus':
        for part, m in (('collar', 'strap'), ('studs', 'iron')):
            col = load(part, M + part + '.npz', mt[m]); me = col.data; bpy.data.objects.remove(col); out += [link(me, part, T) for T, y, r in B.HEADS.values()]
    return out

def build(W, H, samples, transparent=False, who='cerberus'):
    s = reset(W, H, samples, transparent, .1); mt = mats(); rn = random.Random(5); parts = []
    def L(n, m): 
        o = load(n, M + n + '.npz', mt[m]); me = o.data; bpy.data.objects.remove(o); return me
    dog = static(who, mt)
    parts.append(link(L('plinth', 'plinth'), 'plinth'))
    vo = [L(f'vous{i}', 'wall') for i in range(3)]; ni = [L(f'niche{i}', 'wall') for i in range(3)]; fl = [L(f'flag{i}', 'floor') for i in range(3)]; ash = [L(f'ash{i}', 'wall') for i in range(3)]
    n = 13
    for i in range(n):                                                             # the arch
        a = (i - (n - 1) / 2) * math.radians(14.7); parts.append(link(vo[(i * 2) % 3], 'v', (0, WALL - .35, ARCH_Z), (0, a, 0)))
    for sx in (-1, 1):
        z = ARCH_Z - .75; i = 0
        while z > FLOOR - .6:
            parts.append(link(ash[(i + (sx > 0)) % 3], 'jamb', (sx * 4.12, WALL - .35, z), (0, math.pi * (i % 2), 0), (.86, 1, 1.02))); z -= .98; i += 1
    cw, ch = 2.02, 2.32; stuff = {k: L(k, m) for k, m in (('urn', 'clay'), ('books', 'paper'), ('scrolls', 'paper'), ('candle', 'wax'), ('flame', 'flame'))}
    lit = 0
    for r in range(-1, 5):                                                         # the wall of niches
        for c in range(-9, 6):
            x = c * cw + 1.0; z = FLOOR + 1.2 + r * ch
            if abs(x) < 5.0 + .4 and z < ARCH_Z + .6 and abs(x) < 4.7: continue
            if (abs(x)**2 + max(0, z - ARCH_Z)**2)**.5 < 5.15: continue
            parts.append(link(ni[rn.randrange(3)], 'n', (x, WALL + rn.uniform(-.05, .06), z), (0, 0, 0), (rn.choice((-1, 1)), 1, 1)))
            k = rn.choice(['urn', 'books', 'scrolls', 'candle', 'candle', 'books', 'urn', 'none'])
            if k != 'none':
                sc = rn.uniform(.85, 1.05); parts.append(link(stuff[k], k, (x + rn.uniform(-.08, .08), WALL + .42, z - .80), (0, 0, rn.uniform(-.35, .35)), (sc,) * 3))
                if k == 'candle':
                    o = parts[-1]; hot = rn.random() < .75
                    if hot:
                        for f in B.FLAMES: parts.append(link(stuff['flame'], 'fl', f, parent=o))
                        point((x, WALL + .12, z - .10), 13 * rn.uniform(.6, 1.2), (1, .36, .12), .07); lit += 1
    parts.append(link(obj_box((0, WALL + 5.5, 0), (30, .1, 14), smoke()), 'back'))
    for bx in (((9.4, WALL + 1.0, 0), (5.0, .1, 14)), ((-9.4, WALL + 1.0, 0), (5.0, .1, 14)), ((0, WALL + 1.0, ARCH_Z + 9.2), (14, .1, 5.0))): parts.append(link(obj_box(*bx, mt['wall']), 'side'))
    for i in range(-8, 5):
        for j in range(-5, 5): parts.append(link(fl[rn.randrange(3)], 'f', (i * 2.98 + (j % 2) * 1.4, j * 2.98, FLOOR + rn.uniform(-.015, .015)), (0, 0, rn.randrange(4) * math.pi / 2)))
    # light: a low fire in the gate behind him, embers from the right, a cold shaft from high left
    area((0, WALL + 3.6, -2.2), (0, 0, -.6), 1500, (1, .17, .05), 4.5, 5)
    area((5.2, -4.6, -3.2), (.3, 0, -1.2), 330, (1, .25, .08), 2.2)
    area((-5.6, -6.0, 6.4), (0, 0, -.6), 1500, MOON, 1.8)
    area((-10, -5.5, 5.5), (-7.5, WALL, -1.6), 420, MOON, 2.5)
    area((0, -10, 1.0), (0, 0, -.6), 70, (1, .9, .82), 4)
    for sx in (-1, 1): area((sx * 3.3, 3.4, 2.6), (sx * .3, .3, -.1), 300, (1, .22, .06), .8)          # edges the head and shoulders with fire
    c = camera((0, -17.5, CZ), (0, 0, CZ), 36 * 17.5 / SPAN); c.data.shift_x = -SHIFT / SPAN
    return s, mt, dog, parts
def smoke():
    m = bpy.data.materials.new('smoke'); m.use_nodes = True; nt = m.node_tree; L = nt.links.new; b = bsdf(m); b.inputs['Base Color'].default_value = (.01, .008, .008, 1); b.inputs['Roughness'].default_value = 1
    tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'], sp.inputs[0])
    no = nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = .42; no.inputs['Detail'].default_value = 7; no.inputs['Distortion'].default_value = 1.4; L(tc.outputs['Object'], no.inputs['Vector'])
    h = nt.nodes.new('ShaderNodeMapRange'); h.inputs[1].default_value = -6.5; h.inputs[2].default_value = 3.4; h.inputs[3].default_value = 1; h.inputs[4].default_value = 0; L(sp.outputs[2], h.inputs[0])
    n2 = nt.nodes.new('ShaderNodeMapRange'); n2.inputs[1].default_value = .36; n2.inputs[2].default_value = .72; L(no.outputs[0], n2.inputs[0])
    mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; L(h.outputs[0], mu.inputs[0]); L(n2.outputs[0], mu.inputs[1]); r = nt.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
    e[0].position = .0; e[0].color = (.002, .001, .001, 1); e[1].position = .85; e[1].color = (1, .22, .06, 1); k = e.new(.35); k.color = (.10, .012, .006, 1); L(mu.outputs[0], r.inputs[0]); L(r.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .55
    return m
def obj_box(c, h, m):
    v = [(c[0] + a * h[0], c[1] + b * h[1], c[2] + d * h[2]) for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)]
    f = [(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)]
    o = obj('bx', v, f, m, False); me = o.data; bpy.data.objects.remove(o); return me

YAW = {'left': (-68, 28), 'mid': (-48, 48), 'right': (-28, 68)}; NYAW = 13; PITCH = (-15, 0, 17); JAW = (7, 15, 23)
def poses(who, kind):
    """Absolute yaw by pitch, then the jaw opening at rest. Rest yaw is taken off because pose() adds it back."""
    y0 = MASCOT[who]['heads'][kind][1]; lo, hi = YAW[kind]
    return [(lo + (hi - lo) * i / (NYAW - 1) - y0, p, 0) for p in PITCH for i in range(NYAW)] + [(0, 0, j) for j in JAW]
def project(o, pts, W, H):
    from bpy_extras.object_utils import world_to_camera_view as w2c
    s = bpy.context.scene; return [((v := w2c(s, s.camera, o.matrix_world @ Vector(p)))[0] * W, (1 - v[1]) * H) for p in pts]
def heads(who, out, W, H, only=None):
    """Every head on its own, in every pose, lit by the whole scene but cut out where the body hides it."""
    import os, numpy as np
    s = bpy.context.scene; r = s.render; r.film_transparent = True; info = {}; os.makedirs(out, exist_ok=True)
    for o in bpy.data.objects:
        if o.type == 'MESH': o.is_holdout = True
    for o in [o for o in PARTS if o.name.split('.')[0] in ('n', 'side', 'f', 'fl', 'urn', 'books', 'scrolls', 'candle')]:
        if abs(o.matrix_world.translation.x) > 7 or o.name[0] != 'f': o.hide_render = True
    for o in bpy.data.objects:                                                    # candles on the far wall add nothing to a face
        if o.type == 'LIGHT' and o.data.type == 'POINT' and o.location.y > 2: o.hide_render = True
    for o in PARTS: o.visible_camera = False                                      # the wall lights them but does not show
    for k in MASCOT[who]['heads']:
        h = head(who, k, MT); ps = poses(who, k); lo, hi = np.full(2, 1e9), np.full(2, -1e9); rim = {}
        way = np.random.default_rng(1).normal(size=(700, 3)).astype(np.float32)          # the outermost points of each part, so no ear or tuft is cut off
        for o in h['objs']:
            c = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', c); c = c.reshape(-1, 3)
            rim[o.name] = [tuple(c[i]) for i in np.unique(np.concatenate([np.argmax(c @ way[j:j + 100].T, 0) for j in range(0, 700, 100)]))]
        for y, p, j in ps[::3] + ps[NYAW - 1::NYAW] + ps[-1:]:
            h['pose'](y, p, 0, j); bpy.context.view_layer.update()
            for o in h['objs']:
                q = np.array(project(o, rim[o.name], W, H))
                lo = np.minimum(lo, q.min(0)); hi = np.maximum(hi, q.max(0))
        x0, y0 = np.floor(lo - 7).astype(int); x1, y1 = np.ceil(hi + 7).astype(int); w = int(math.ceil((x1 - x0) / 8) * 8); hh = int(math.ceil((y1 - y0) / 8) * 8)
        r.use_border = r.use_crop_to_border = True; r.border_min_x = (x0 + .01) / W; r.border_max_x = (x0 + w + .01) / W; r.border_min_y = 1 - (y0 + hh - .01) / H; r.border_max_y = 1 - (y0 - .01) / H
        S = SCALE[who]; T, _, _ = MASCOT[who]['heads'][k]; pv = Vector([(a + b) * S for a, b in zip(T, MASCOT[who]['piv'])]) + Vector((0, 0, B.TOP * (1 - S)))
        fr = []; info[k] = dict(x=int(x0), y=int(y0), w=w, h=hh, eyes=fr)
        e = empty(pv); bpy.context.view_layer.update(); info[k]['pivot'] = [round(v, 1) for v in project(e, [(0, 0, 0)], W, H)[0]]
        for i, (y, p, j) in enumerate(ps):
            h['pose'](y, p, 0, j); bpy.context.view_layer.update(); row = []
            for ey in h['eyes']:
                n = (ey.matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized(); u, v = project(ey, [(0, -.07, 0)], W, H)[0]; row += [round(u - x0, 1), round(v - y0, 1), round(max(0, -n.y), 2)]
            fr.append(row)
            if only is None or i in only:
                t = time.time(); render(f'{out}/{k}-{i:02d}.png'); print(k, i, round(time.time() - t, 1), flush=True)
        for o in h['objs']: o.hide_render = True
        json.dump(dict(W=W, H=H, yaw=YAW, nyaw=NYAW, pitch=PITCH, jaw=JAW, heads=info), open(f'{out}/info.json', 'w'))

def points(who, out, W, H):
    """Where the flames are on the plate, so the page can make them flicker."""
    bpy.context.view_layer.update(); f = [[round(v, 1) for v in project(o, [(0, 0, .09)], W, H)[0]] for o in PARTS if o.name.split('.')[0] == 'fl']
    S = SCALE[who]; e = empty((0, -1.50 * S, B.TOP * (1 - S) - 2.40 * S)); bpy.context.view_layer.update()
    lamp = [round(v, 1) for v in project(e, [(0, 0, 0)], W, H)[0]] if who == 'raccoon' else None
    json.dump(dict(flames=[p for p in f if -20 < p[0] < W + 20 and -20 < p[1] < H + 20], lamp=lamp), open(out, 'w'))

if __name__ == '__main__':
    mode, out, W, H, sm = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]); t = time.time()
    who = sys.argv[6]; s, MT, dog, PARTS = build(W, H, sm, False, who)
    if mode in ('test', 'plate'):
        hs = [head(who, k, MT) for k in MASCOT[who]['heads']]
        if mode == 'plate':                                                           # the heads throw their shadow but are drawn later
            for h in hs:
                for o in h['objs']: o.visible_camera = False
        if len(sys.argv) > 7:
            r = s.render; r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = map(float, sys.argv[7].split(','))
        render(out)
    elif mode == 'points': points(who, out, W, H)
    else: heads(who, out, W, H, None if len(sys.argv) < 8 else [int(v) for v in sys.argv[7].split(',')])
    print('t', time.time() - t)
