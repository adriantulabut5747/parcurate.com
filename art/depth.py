"""How far away each part of a head is, in every pose, on a coarse grid. The page bends its pictures with this, so a turn has no double edges."""
import base64, math, numpy as np
import body as B, raven as R, raccoon as C
CAM, SPAN, CZ, SHIFT, REACH, G = 17.5, 14.0, -1.20, 2.55, 2.4, 28
WHO = dict(cerberus=dict(tilt=dict(left=3, mid=8, right=3), piv=B.PIV, heads=B.HEADS, s=1.0, parts=lambda k: (f'skull-{k}', 'jaw', 'tup', 'tlow')),
    raven=dict(tilt=dict(mid=7), piv=R.PIV, heads=dict(mid=((0, 0, 0), -14, 0)), s=1.16, parts=lambda k: ('rv-head', 'rv-bup', 'rv-hood', 'rv-blow')),
    raccoon=dict(tilt={}, piv=C.PIV, heads=dict(mid=((0, 0, .02), -8, -4)), s=1.10, parts=lambda k: ('rc-face', 'rc-mask', 'rc-tup', 'rc-jaw', 'rc-tlow')))
def turn(y, p, r):
    y, p, r = map(math.radians, (y, p, r)); cz, sz, cx, sx, cy, sy = math.cos(y), math.sin(y), math.cos(p), math.sin(p), math.cos(r), math.sin(r)
    return np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
def pivot(who, kind):
    K = WHO[who]; return np.array([(a + b) * K['s'] for a, b in zip(K['heads'][kind][0], K['piv'])]) + (0, 0, B.TOP * (1 - K['s']))
def grids(who, kind, inf, meshes):
    """One byte per grid corner per frame: depth in front of or behind the neck, REACH units each way."""
    K, h, W, H = WHO[who], inf['heads'][kind], inf['W'], inf['H']; T, _, r0 = K['heads'][kind]; pv = pivot(who, kind)
    v = np.concatenate([np.load(f'{meshes}/{n}.npz')['v'][::2] for n in K['parts'](kind)]).astype(np.float64); v = (v - np.array(K['piv'])) * K['s']
    lo, hi = inf['yaw'][kind]; n = inf['nyaw']; out = []
    for y, p in [(lo + (hi - lo) * i / (n - 1), p) for p in inf['pitch'] for i in range(n)] + [(K['heads'][kind][1], 0)]:      # the last is the rest pose, for the open jaw
        q = v @ turn(y, p + K['tilt'].get(kind, 0), r0).T + pv; far = q[:, 1] + CAM
        x = W * (.5 + SHIFT / SPAN) + W * CAM / SPAN * q[:, 0] / far - h['x']; y = H / 2 - W * CAM / SPAN * (q[:, 2] - CZ) / far - h['y']
        gx, gy = np.rint(x / h['w'] * G).astype(int), np.rint(y / h['h'] * G).astype(int); ok = (gx >= 0) & (gx <= G) & (gy >= 0) & (gy <= G)
        d = np.full((G + 1, G + 1), np.inf); np.minimum.at(d, (gy[ok], gx[ok]), q[ok, 1] - pv[1])
        while np.isinf(d).any():                                       # nothing there: carry the nearest edge outwards
            a = np.pad(d, 1, constant_values=np.inf); near = np.stack([a[:-2, 1:-1], a[2:, 1:-1], a[1:-1, :-2], a[1:-1, 2:]]); m = np.isfinite(near); c = m.sum(0)
            fill = np.where(m, near, 0).sum(0) / np.maximum(c, 1); d = np.where(np.isinf(d) & (c > 0), fill, d)
        a = np.pad(d, 1, mode='edge'); d = d * .5 + (a[:-2, 1:-1] + a[2:, 1:-1] + a[1:-1, :-2] + a[1:-1, 2:]) * .125
        out.append(np.clip((d / REACH * .5 + .5) * 255, 0, 255).round().astype(np.uint8))
    return dict(at=[round(float(a), 4) for a in pv], grid=G, reach=REACH, deep=base64.b64encode(np.stack(out).tobytes()).decode())
if __name__ == '__main__':
    import json, sys, time
    t = time.time(); who, src, meshes = sys.argv[1:4]; inf = json.load(open(f'{src}/info.json')); g = grids(who, 'mid', inf, meshes); print(g['at'], len(g['deep']), time.time() - t)
    a = np.frombuffer(base64.b64decode(g['deep']), np.uint8).reshape(-1, G + 1, G + 1); print(a[19][::3, ::3])
