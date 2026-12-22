"""Small signed-distance toolkit: shapes are carved as maths, then turned into meshes for Blender."""
import numpy as np
from skimage.measure import marching_cubes

V = lambda *a: np.array(a, np.float32)
ln = lambda v: np.sqrt((v * v).sum(-1))

def ell(p, c, r):                      # ellipsoid
    q = p - V(*c); r = V(*r)
    k0 = ln(q / r); k1 = ln(q / (r * r))
    return k0 * (k0 - 1) / np.maximum(k1, 1e-6)
def sph(p, c, r): return ln(p - V(*c)) - r
def cap(p, a, b, ra, rb=None):         # capsule, tapered when rb is given
    a, b = V(*a), V(*b); rb = ra if rb is None else rb
    ab = b - a; t = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1)
    return ln(p - a - t[..., None] * ab) - (ra + (rb - ra) * t)
def capf(p, a, b, ra, rb, flat, axis): # tapered capsule squashed along one axis
    s = np.ones(3, np.float32); s[axis] = 1 / flat
    return cap(p * s, V(*a) * s, V(*b) * s, ra, rb) * min(1, flat)
def box(p, c, h, r=0.0):               # rounded box
    q = np.abs(p - V(*c)) - V(*h) + r
    return ln(np.maximum(q, 0)) + np.minimum(q.max(-1), 0) - r
def cyl(p, c, r, h, axis=2, e=0.0):    # capped cylinder
    q = p - V(*c); o = [i for i in range(3) if i != axis]
    d = np.stack([np.sqrt(q[..., o[0]]**2 + q[..., o[1]]**2) - r + e, np.abs(q[..., axis]) - h + e], -1)
    return np.minimum(d.max(-1), 0) + ln(np.maximum(d, 0)) - e
def tor(p, c, R, r, axis=2):
    q = p - V(*c); o = [i for i in range(3) if i != axis]
    return np.sqrt((np.sqrt(q[..., o[0]]**2 + q[..., o[1]]**2) - R)**2 + q[..., axis]**2) - r
def su(a, b, k):                       # smooth union
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * k * .25
def ss(a, b, k):                       # smooth subtract b from a
    h = np.maximum(k - np.abs(a + b), 0) / k
    return np.maximum(a, -b) + h * h * k * .25
def rot(p, axis, deg, c=(0, 0, 0)):
    t = np.radians(deg); s, co = np.sin(t), np.cos(t); q = p - V(*c); i, j = [k for k in range(3) if k != axis]
    out = q.copy(); out[..., i] = co * q[..., i] + s * q[..., j]; out[..., j] = -s * q[..., i] + co * q[..., j]
    return out + V(*c)
def mirror(p):
    q = p.copy(); q[..., 0] = np.abs(q[..., 0]); return q
def noise(p, f, seed=0):               # cheap value noise, for worn edges
    r = np.random.default_rng(seed); g = r.random((32, 32, 32), np.float32)
    q = p * f; i = np.floor(q).astype(np.int32); t = q - i; t = t * t * (3 - 2 * t); out = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                w = (t[..., 0] if a else 1 - t[..., 0]) * (t[..., 1] if b else 1 - t[..., 1]) * (t[..., 2] if c else 1 - t[..., 2])
                out = out + w * g[(i[..., 0] + a) % 32, (i[..., 1] + b) % 32, (i[..., 2] + c) % 32]
    return out - .5

def mesh(f, lo, hi, step):
    """Sample f on a grid and return (verts, faces). Runs slab by slab to keep memory low."""
    from concurrent.futures import ThreadPoolExecutor
    ax = [np.arange(lo[i], hi[i] + step, step, np.float32) for i in range(3)]
    def slab(xs):
        g = np.stack(np.meshgrid(xs, ax[1], ax[2], indexing='ij'), -1); return f(g).astype(np.float32)
    n = 24; parts = [ax[0][i:i + n] for i in range(0, len(ax[0]), n)]
    with ThreadPoolExecutor(4) as ex: vol = np.concatenate(list(ex.map(slab, parts)), 0)
    v, fa, _, _ = marching_cubes(vol, 0.0, spacing=(step,) * 3)
    return v + np.array(lo, np.float32), fa[:, ::-1].copy()

def save(name, f, lo, hi, step):
    v, fa = mesh(f, lo, hi, step); np.savez(name, v=v.astype(np.float32), f=fa.astype(np.int32)); print(name, len(v), len(fa), flush=True)
