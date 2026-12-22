"""How far away each part of a head is, in every pose, on a coarse grid. The page bends its pictures with this, so a turn has no double edges."""
import base64, math, numpy as np
import vault as B, raven as R
CAM, SPAN, CZ, SHIFT, REACH, G = 17.5, 14.0, -1.20, 2.55, 2.4, 28
S, REST, TILT, PARTS = 1.16, -14, 7, ('rv-head', 'rv-bup', 'rv-hood', 'rv-blow')
AT = np.array(R.PIV) * S + (0, 0, B.TOP * (1 - S))
def turn(y, p):
    y, p = math.radians(y), math.radians(p); cz, sz, cx, sx = math.cos(y), math.sin(y), math.cos(p), math.sin(p); return np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
def grids(inf, meshes):
    """One byte per grid corner per frame: depth in front of or behind the neck, REACH units each way."""
    h, W, H = inf['head'], inf['W'], inf['H']; v = np.concatenate([np.load(f'{meshes}/{n}.npz')['v'][::2] for n in PARTS]).astype(np.float64); v = (v - np.array(R.PIV)) * S
    (lo, hi), n = inf['yaw'], inf['nyaw']; out = []
    for y, p in [(lo + (hi - lo) * i / (n - 1), p) for p in inf['pitch'] for i in range(n)] + [(REST, 0)]:                     # the last is the rest pose, for the open jaw
        q = v @ turn(y, p + TILT).T + AT; far = q[:, 1] + CAM
        x = W * (.5 + SHIFT / SPAN) + W * CAM / SPAN * q[:, 0] / far - h['x']; y = H / 2 - W * CAM / SPAN * (q[:, 2] - CZ) / far - h['y']
        gx, gy = np.rint(x / h['w'] * G).astype(int), np.rint(y / h['h'] * G).astype(int); ok = (gx >= 0) & (gx <= G) & (gy >= 0) & (gy <= G)
        d = np.full((G + 1, G + 1), np.inf); np.minimum.at(d, (gy[ok], gx[ok]), q[ok, 1] - AT[1])
        while np.isinf(d).any():                                       # nothing there: carry the nearest edge outwards
            a = np.pad(d, 1, constant_values=np.inf); near = np.stack([a[:-2, 1:-1], a[2:, 1:-1], a[1:-1, :-2], a[1:-1, 2:]]); m = np.isfinite(near); c = m.sum(0)
            fill = np.where(m, near, 0).sum(0) / np.maximum(c, 1); d = np.where(np.isinf(d) & (c > 0), fill, d)
        a = np.pad(d, 1, mode='edge'); d = d * .5 + (a[:-2, 1:-1] + a[2:, 1:-1] + a[1:-1, :-2] + a[1:-1, 2:]) * .125
        out.append(np.clip((d / REACH * .5 + .5) * 255, 0, 255).round().astype(np.uint8))
    return dict(at=[round(float(a), 4) for a in AT], grid=G, reach=REACH, deep=base64.b64encode(np.stack(out).tobytes()).decode())
