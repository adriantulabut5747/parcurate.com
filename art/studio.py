"""The same models, photographed plainly: one object at a time on nothing, soft light, and the raven as a portrait.
python3 studio.py objects <meshes> <out> <size> <samples> [names]
python3 studio.py raven <meshes> <out.png> <W> <H> <samples> [bare]"""
import sys, os, math, time
import numpy as np
from rig import *

def soft(target=(0, 0, 0), k=1.0, r=4.0, rim=1.0):
    """A big window high on the left, a white wall on the right, a thin edge light behind."""
    x, y, z = target
    a = area((x - .85 * r, y - .95 * r, z + 1.05 * r), target, 62 * r * r * k, (1, .985, .96), .95 * r)
    b = area((x + 1.1 * r, y - .75 * r, z + .15 * r), target, 15 * r * r * k, (.93, .96, 1), 1.5 * r)
    c = area((x + .75 * r, y + 1.05 * r, z + .95 * r), target, 60 * r * r * k * rim, (1, 1, 1), .55 * r)
    d = area((x - .9 * r, y + 1.0 * r, z + .25 * r), target, 26 * r * r * k * rim, (.95, .97, 1), .5 * r)
    return a, b, c, d
def world(v):
    n = bpy.context.scene.world.node_tree.nodes['Background']; n.inputs[0].default_value = (v, v, v * 1.03, 1)

def clean(m):
    """The vault's weathered materials, swapped for tidy ones: no cracks, no dust, embers turned down to a lamp."""
    m['stone'] = plain('st', (.115, .118, .128), .42, coat=.25); m['bone'] = plain('bone', (.60, .565, .50), .38, coat=.3); m['red'] = plain('red', (.36, .022, .026), .30, coat=.5)
    m['cloth'] = plain('cloth', (.34, .030, .030), .7); m['horn'] = plain('horn', (.018, .018, .020), .24, coat=.4); m['cover'] = plain('cover', (.20, .020, .022), .5); m['wood'] = plain('wood', (.16, .065, .030), .34, coat=.4)
    m['iron'] = metal('iron', (.105, .105, .112), .34, 1, (.30, .30, .31), 5, .03); m['screen'] = plain('screen', (.012, .013, .016), .10, coat=.6)
    m['ember'] = glow('ember', (1, .42, .16), 1.6); m['hot'] = glow('hot', (.95, .10, .07), 1.1); m['type'] = glow('type', (1, .62, .42), 1.5); m['flame'] = glow('flame', (1, .55, .22), 4)
    return m
def pad_only(path, mat):
    """The controller without the little stand it hung on."""
    d = np.load(path); v, f = d['v'], d['f']; keep = v[f][:, :, 2].min(1) > PAD; return obj('iron', v, f[keep], mat)
PAD = .55
def objects(src, out, size, sm, names):
    import relics as K
    os.makedirs(out, exist_ok=True)
    for n in names or list(K.RELICS):
        t = time.time(); reset(size, size, sm, True, .12); world(.05); mt = clean(K.materials()); obs = []
        if n == 'all': mt['iron'] = metal('key', (.62, .44, .20), .26, 1, (.70, .52, .28), 5, .02)                       # a brass key reads better small than a black one
        spin = {'gaming': 0, 'manga': -8, 'parcode': -20, 'movies': 14, 'music': 0, 'webgaming': -14, 'torrenting': 12}.get(n, 0)
        for part, f, m in [r for r in K.RELICS[n] if n != 'all' or r[0] == 'key']:                # the key without its candles
            o = load(part, f'{src}/{n}-{part}.npz', mt[m]) if (n, part) != ('gaming', 'iron') else pad_only(f'{src}/{n}-{part}.npz', mt[m]); o.rotation_euler = (0, 0, math.radians(spin)); obs.append(o)
            if m == 'glass': o.visible_shadow = False
            if (n, part) in K.MARK:
                fn, ms = K.MARK[(n, part)]; me = o.data; c = np.empty(len(me.polygons) * 3, np.float32); me.polygons.foreach_get('center', c)
                for x in ms: me.materials.append(mt[x])
                me.polygons.foreach_set('material_index', fn(c.reshape(-1, 3)).astype(np.int32)); me.update()
        bpy.context.view_layer.update()
        el = math.radians(9); right = np.array([1, 0, 0]); up = np.array([0, math.sin(el), math.cos(el)]); P = []
        for o in obs:
            c = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', c); R = np.array(o.matrix_world.to_3x3()); P.append(c.reshape(-1, 3) @ R.T)
        P = np.concatenate(P); u, v = P @ right, P @ up; mid = P.min(0) * .5 + P.max(0) * .5; cu, cv = (u.min() + u.max()) / 2, (v.min() + v.max()) / 2; span = max(np.ptp(u), np.ptp(v)) / .86
        aim = mid + right * (cu - mid @ right) + up * (cv - mid @ up); D = 12.0
        camera(tuple(aim + D * np.array([0, -math.cos(el), math.sin(el)])), tuple(aim), 36 * D / span)
        soft(tuple(aim), 1.0, 2.2)
        render(f'{out}/{n}.png'); print(n, round(span, 2), round(time.time() - t, 1), flush=True)

def calm(crown):
    """The same head feathers, with the ones that stand up on the brow laid short so the outline is quiet."""
    c = np.array([0, .02, .10]); out = []
    for k, m in crown:
        at, tip = m[:3, 3], m[:3, 3] - m[:3, 2]
        if at[1] < -.18 and at[2] > .05 and np.linalg.norm(tip - c) - np.linalg.norm(at - c) > .035: m = m.copy(); m[:3, :3] *= .62
        out.append((k, m))
    return out
def coat(P, rn):
    """Feathers all the way round the neck, breast and back, where the wings and the hood used to cover the skin."""
    out = []; V, UP = P.V, P.UP
    for r, z in enumerate(np.arange(-2.30, -.30, .074)):
        for i in range(38):
            az = np.radians(-180 + 360 * (i + .5 * (r % 2)) / 38) + rn.normal(0, .02); h = P.surface(az, z + rn.normal(0, .012))
            if h is None: continue
            p, nn = h; d = -UP + nn * (nn @ UP); m = np.linalg.norm(d); d = d / m if m > .2 else V(nn[0], nn[1], -1)
            top = np.clip((z + 1.35) / .5, 0, 1); d = d + nn * (.15 + .07 * rn.random()) + V(rn.normal(0, .05), rn.normal(0, .03), 0)
            out.append(('hack' if top > .6 else 'cov', P.frame(p - nn * .005, d, nn, rn.normal(0, .10), (.36 + .05 * top) * rn.uniform(.9, 1.1), 1.5 if top > .6 else 1.04)))
    return out
def raven(src, out, W, H, sm, bare=False, yaw=-24, light='low', exp=0.0, aim=(0, 0, .22), high=3.1, cam=(-3.2, -15.6, .55), nowing=1):
    sys.argv = ['scene.py', '-m', src + '/']; import scene as C
    C.M = src + '/'; reset(W, H, sm, True, exp); world(.02); mt = C.mats(); mt['horn'] = C.stone('horn', (.012, .012, .013), (.070, .066, .062), (.18, .36), 4, .12, 0, 0); mt['feather'] = C.stone('feather', (.012, .013, .016), (.075, .075, .080), (.3, .5), 3, .25, .05, 0); mt['eye'] = plain('eye', (.030, .013, .006), .05, coat=1); mt['cloth'] = stone('cloth', (.030, .004, .004), (.135, .020, .018), (.62, .92), 2.2, .22, .0, 0, 40)
    if bare: C.RAVEN['skull'] = [k for k in C.RAVEN['skull'] if k[0] != 'rv-hood']; C.RAVEN['static'] = [k for k in C.RAVEN['static'] if k[0] in ('rv-skin', 'rv-feet', 'rv-claws')]
    import plume as P; crown = P.crown; P.crown = lambda *a: calm(crown(*a)); import raven as R
    if nowing:                                              # wings away: only the breast, the back and the tail
        import sdf; os.path.exists(src + '/rv-bust.npz') or sdf.save(src + '/rv-bust.npz', lambda p: R.breast(p) + .008 * sdf.noise(p, 6, 11), (-1.6, -.9, -2.7), (1.6, 1.6, -.2), .03)
        C.RAVEN['static'] = [('rv-bust', 'skin')] + [k for k in C.RAVEN['static'] if k[0] != 'rv-skin']; P.lay = lambda seed=4: coat(P, np.random.default_rng(seed)) + P.tail(np.random.default_rng(seed))
    C.static(mt); h = C.head(mt); h['pose'](yaw, -1, 0); bpy.context.view_layer.update()
    d = Vector(cam) - Vector(aim); camera(cam, aim, 36 * d.length / (high * max(1, W / H)))
    x, y, z = aim; a = math.atan2(cam[0] - x, -(cam[1] - y)); ca, sa = math.cos(a), math.sin(a)
    def lamp(dx, dy, dz, w, c, size): area((x + dx * ca - dy * sa, y + dx * sa + dy * ca, z + dz), (x, y, z), w, c, size)      # placed as seen from the camera, so they follow it round
    if light == 'low':                                       # one window on the left, a thin line of light down the far side
        lamp(-5.2, -4.2, 3.6, 620, (1, .97, .93), 2.6); lamp(4.8, 4.4, 2.6, 420, (.90, .95, 1), 2.4); lamp(4, -7, 0, 60, (.9, .94, 1), 5)
    elif light == 'side':
        lamp(-6.0, -1.6, 2.6, 760, (1, .97, .93), 2.2); lamp(4.2, 4.4, 3.0, 380, (.92, .95, 1), 2.4); lamp(-1, -9, .5, 130, (.95, .97, 1), 5)
    else: soft((x, y, z), .55, 5.0, 1.2)
    render(out)
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'objects': objects(a[1], a[2], int(a[3]), int(a[4]), a[5:])
    else:
        k = dict(v.split('=') for v in a[6:] if '=' in v); raven(a[1], a[2], int(a[3]), int(a[4]), int(a[5]), 'bare' in a[6:], **{n: (v if n == 'light' else eval(v, {})) for n, v in k.items()})
