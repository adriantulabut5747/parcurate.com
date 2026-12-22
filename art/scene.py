"""Builds the front page scene. python3 scene.py plate|test|points <out> <W> <H> <samples>, or heads <folder> <W> <H> <samples>. -m <folder> says where the meshes are."""
import sys, json, time, random
import numpy as np
from rig import *
from mathutils import Matrix
import vault as B, raven as R
from sdf import ell, mesh, noise, V
M = sys.argv[sys.argv.index('-m') + 1] if '-m' in sys.argv else 'out/mesh/'
if '-m' in sys.argv: i = sys.argv.index('-m'); del sys.argv[i:i + 2]
FLOOR = B.TOP - 1.80; WALL = 5.2; ARCH_Z = -1.15
SPAN = 14.0; CZ = -1.20; SHIFT = 2.55                  # units across the wide plate, its middle height, and how far left of him it is centred

def link(me, name, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), parent=None):
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot; o.scale = scale
    if parent: o.parent = parent
    return o
def mats():
    return dict(wall=stone('wall', dark=(.030, .029, .030), light=(.15, .14, .13), rough=(.6, .92), scale=1.2, bump=.6, dust=.5),
        floor=stone('floor', dark=(.016, .016, .018), light=(.08, .075, .07), rough=(.10, .42), scale=.8, bump=.25, dust=.0),
        plinth=stone('plinth', dark=(.028, .027, .028), light=(.17, .16, .15), rough=(.45, .8), scale=1.4, bump=.4, dust=.35),
        iron=metal('iron', (.055, .050, .048), .42, 1, (.30, .24, .19)), eye=eye('eye', (.032, .032)),
        wax=plain('wax', (.42, .30, .20), .5, sss=.4), paper=plain('paper', (.30, .24, .17), .8), clay=stone('clay', (.05, .035, .028), (.20, .13, .09), (.5, .8), 3, .2, .3),
        flame=glow('flame', (1, .36, .07), 26), cloth=stone('cloth', (.055, .008, .007), (.27, .055, .038), (.6, .9), 2.2, .26, .06, 0, 40),
        feather=stone('feather', (.012, .013, .017), (.16, .16, .17), (.26, .5), 3, .25, .12, 0), horn=stone('horn', (.020, .018, .017), (.24, .20, .16), (.16, .34), 4, .12, 0, 0),
        plume=plume('plume'), skin=plain('skin', (.005, .005, .006), 1), satchel=stone('satchel', (.050, .022, .012), (.30, .15, .08), (.34, .62), 3, .4, .12), strap=stone('strap', (.045, .009, .008), (.22, .05, .035), (.35, .6), 4, .35, .05, 0), cover=stone('cover', (.055, .012, .010), (.26, .10, .06), (.42, .75), 2.4, .5, .25), page=plain('page', (.42, .34, .24), .8),
        brass=metal('brass', (.30, .17, .06), .34, 1, (.62, .42, .20)))
RAVEN = dict(static=[('rv-skin', 'skin'), ('rv-mantle', 'cloth'), ('rv-feet', 'horn'), ('rv-claws', 'horn'), ('rv-strap', 'satchel'), ('rv-satchel', 'satchel'), ('rv-buckles', 'brass'), ('rv-cover', 'cover'), ('rv-page', 'page'), ('rv-iron', 'iron')],
    skull=[('rv-head', 'feather'), ('rv-bup', 'horn'), ('rv-hood', 'cloth')], jaw=[('rv-blow', 'horn')], hinge=(0, -.30, -.05), rest=-14, tilt=7, eye=((.325, -.44, .212), (.092, .070, .088)))
S = 1.16; LIFT = B.TOP * (1 - S)                       # how much bigger he stands than he was carved, and what keeps his books on the plinth
def head(mt):
    """The head on its pivot. Yaw and pitch are on top of how it rests."""
    import plume as P
    piv = empty([v * S for v in R.PIV[:2]] + [R.PIV[2] * S + LIFT]); piv.scale = (S,) * 3; piv.rotation_mode = 'YXZ'; off = tuple(-v for v in R.PIV); hg = RAVEN['hinge']; objs = []; eyes = []; extra = []
    for n, m in RAVEN['skull']: o = load(n, M + n + '.npz', mt[m]); o.parent = piv; o.location = off; objs.append(o)
    h = empty([v + w for v, w in zip(off, hg)], piv)
    for n, m in RAVEN['jaw']: o = load(n, M + n + '.npz', mt[m]); o.parent = h; o.location = tuple(-v for v in hg); objs.append(o)
    (ex, ey, ez), er = RAVEN['eye']
    for sx in (-1, 1):
        v, f = mesh(lambda p: ell(p, (0, 0, 0), er), (-.14,) * 3, (.14,) * 3, .012)
        o = obj('ey', v, f, mt['eye']); o.parent = piv; o.location = (off[0] + sx * ex, off[1] + ey, off[2] + ez); objs.append(o); eyes.append(o)
    for o in feathers(P.crown(), mt): o.parent = piv; o.matrix_basis = Matrix.Translation(off) @ o.matrix_basis; extra.append(o)
    def pose(yaw=0, pitch=0, jaw=0): piv.rotation_euler = (math.radians(pitch + RAVEN['tilt']), 0, math.radians(RAVEN['rest'] + yaw)); h.rotation_euler = (math.radians(jaw), 0, 0)
    pose(); return dict(piv=piv, objs=objs, extra=extra, eyes=eyes, pose=pose)
FEATHERS = {}
def feathers(laid, mt):
    """One object for every feather, sharing a handful of blades."""
    import plume as P; rn = random.Random(2); out = []
    for k, (L, W, kind, n) in P.KINDS.items() if not FEATHERS else ():
        FEATHERS[k] = []
        for i in range(n):
            v, f, uv = P.blade(L, W, i * 7 + len(k), kind); o = obj('fe', v, f, mt['plume']); o.data.attributes.new('vane', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', np.pad(uv, ((0, 0), (0, 1))).ravel()); FEATHERS[k].append(o.data); bpy.data.objects.remove(o)
    for k, m in laid: o = bpy.data.objects.new('fe', rn.choice(FEATHERS[k])); bpy.context.scene.collection.objects.link(o); o.matrix_basis = Matrix(m.tolist()); out.append(o)
    return out
def static(mt):
    import plume as P
    for n, m in RAVEN['static']: o = load(n, M + n + '.npz', mt[m]); o.scale = (S,) * 3; o.location = (0, 0, LIFT)
    base = empty((0, 0, LIFT)); base.scale = (S,) * 3; bpy.context.view_layer.update()
    for o in feathers(P.lay(), mt): o.matrix_world = base.matrix_world @ o.matrix_basis

def build(W, H, samples):
    s = reset(W, H, samples, False, .1); mt = mats(); rn = random.Random(5); parts = []
    def L(n, m): 
        o = load(n, M + n + '.npz', mt[m]); me = o.data; bpy.data.objects.remove(o); return me
    static(mt)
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
    return s, mt, parts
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

YAW = (-48, 48); NYAW = 13; PITCH = (-15, 0, 17); JAW = (7, 15, 23)
def poses():
    """Absolute yaw by pitch, then the jaw opening at rest. Rest yaw is taken off because pose() adds it back."""
    return [(YAW[0] + (YAW[1] - YAW[0]) * i / (NYAW - 1) - RAVEN['rest'], p, 0) for p in PITCH for i in range(NYAW)] + [(0, 0, j) for j in JAW]
def project(o, pts, W, H):
    from bpy_extras.object_utils import world_to_camera_view as w2c
    s = bpy.context.scene; return [((v := w2c(s, s.camera, o.matrix_world @ Vector(p)))[0] * W, (1 - v[1]) * H) for p in pts]
def heads(out, W, H, only=None):
    """The head on its own, in every pose, lit by the whole scene but cut out where the body hides it."""
    import os
    s = bpy.context.scene; r = s.render; r.film_transparent = True; os.makedirs(out, exist_ok=True)
    for o in bpy.data.objects:
        if o.type == 'MESH': o.is_holdout = True
    for o in [o for o in PARTS if o.name.split('.')[0] in ('n', 'side', 'f', 'fl', 'urn', 'books', 'scrolls', 'candle')]:
        if abs(o.matrix_world.translation.x) > 7 or o.name[0] != 'f': o.hide_render = True
    for o in bpy.data.objects:                                                    # candles on the far wall add nothing to a face
        if o.type == 'LIGHT' and o.data.type == 'POINT' and o.location.y > 2: o.hide_render = True
    for o in PARTS: o.visible_camera = False                                      # the wall lights them but does not show
    h = head(MT); ps = poses(); lo, hi = np.full(2, 1e9), np.full(2, -1e9); rim = {}
    way = np.random.default_rng(1).normal(size=(700, 3)).astype(np.float32)              # the outermost points of each part, so nothing is cut off
    for o in h['objs']:
        c = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', c); c = c.reshape(-1, 3)
        rim[o.name] = [tuple(c[i]) for i in np.unique(np.concatenate([np.argmax(c @ way[j:j + 100].T, 0) for j in range(0, 700, 100)]))]
    for y, p, j in ps[::3] + ps[NYAW - 1::NYAW] + ps[-1:]:
        h['pose'](y, p, j); bpy.context.view_layer.update()
        for o in h['objs']: q = np.array(project(o, rim[o.name], W, H)); lo = np.minimum(lo, q.min(0)); hi = np.maximum(hi, q.max(0))
    x0, y0 = np.floor(lo - 7).astype(int); x1, y1 = np.ceil(hi + 7).astype(int); w = int(math.ceil((x1 - x0) / 8) * 8); hh = int(math.ceil((y1 - y0) / 8) * 8)
    r.use_border = r.use_crop_to_border = True; r.border_min_x = (x0 + .01) / W; r.border_max_x = (x0 + w + .01) / W; r.border_min_y = 1 - (y0 + hh - .01) / H; r.border_max_y = 1 - (y0 - .01) / H
    info = dict(x=int(x0), y=int(y0), w=w, h=hh, eyes=[], pivot=[round(v, 1) for v in project(h['piv'], [(0, 0, 0)], W, H)[0]])
    for i, (y, p, j) in enumerate(ps):
        h['pose'](y, p, j); bpy.context.view_layer.update(); row = []
        for ey in h['eyes']:
            n = (ey.matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized(); u, v = project(ey, [(0, -.07, 0)], W, H)[0]; row += [round(u - x0, 1), round(v - y0, 1), round(max(0, -n.y), 2)]
        info['eyes'].append(row)
        if only is None or i in only: render(f'{out}/mid-{i:02d}.png')
    json.dump(dict(W=W, H=H, yaw=YAW, nyaw=NYAW, pitch=PITCH, jaw=JAW, head=info), open(f'{out}/info.json', 'w'))

def points(out, W, H):
    """Where the flames are on the plate, so the page can make them flicker."""
    bpy.context.view_layer.update(); f = [[round(v, 1) for v in project(o, [(0, 0, .09)], W, H)[0]] for o in PARTS if o.name.split('.')[0] == 'fl']
    json.dump(dict(flames=[p for p in f if -20 < p[0] < W + 20 and -20 < p[1] < H + 20]), open(out, 'w'))

if __name__ == '__main__':
    mode, out, W, H, sm = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:6]); rest = sys.argv[6:]; t = time.time(); s, MT, PARTS = build(W, H, sm)
    if mode in ('test', 'plate'):
        h = head(MT)
        if mode == 'plate':                                                               # the head throws its shadow but is drawn later
            for o in h['objs'] + h['extra']: o.visible_camera = False
        if rest: r = s.render; r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = map(float, rest[0].split(','))
        render(out)
    elif mode == 'points': points(out, W, H)
    else: heads(out, W, H, [int(v) for v in rest[0].split(',')] if rest else None)
    print('t', time.time() - t)
