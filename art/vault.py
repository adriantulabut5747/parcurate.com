"""The vault: the plinth, the stone gate, the wall of niches and what stands in them."""
import sys
from sdf import *

TOP = -3.62                                             # top of the plinth

def block(p, c, h, r=.06, seed=1, wear=.05):
    return box(p, c, h, r) + wear * noise(p, 1.7, seed) * .9 + wear * .5 * noise(p, 5, seed + 1) + .006 * noise(p, 17, seed + 2)
def plinth(p):
    d = block(p, (0, 1.2, TOP - .20), (2.75, 3.4, .20), .05, 4, .035)
    d = su(d, block(p, (0, 1.3, TOP - .52), (2.55, 3.3, .14), .04, 5, .03), .03)
    d = np.minimum(d, block(p, (0, 1.4, TOP - 1.2), (2.38, 3.2, .60), .05, 6, .035))
    f = box(p, (0, -1.80, TOP - 1.15), (2.0, .07, .33), .02)                        # sunk panel on the front
    return ss(d, f, .04)
def voussoir(p, seed):                 # one arch stone, set out on its own radius
    a = np.arctan2(p[..., 0], p[..., 2]) ; r = np.sqrt(p[..., 0]**2 + p[..., 2]**2); w = np.radians(7.35)
    q = np.stack([np.clip(a, -.5, .5) * 4.1, p[..., 1], r - 4.1], -1)
    d = box(q, (0, 0, 0), (w * 4.1 - .02, .75, .62), .07)
    d = ss(d, box(q, (0, -.80, -.38), (1, .16, .07), .03), .05); d = ss(d, box(q, (0, -.80, .40), (1, .12, .05), .03), .05)
    return d + .05 * noise(p, 1.5, seed) + .022 * noise(p, 5, seed + 1) + .006 * noise(p, 16, seed + 2)
def nichebox(p, seed):                 # 2.0 wide, 2.3 high, arched hole in front (-y)
    d = box(p, (0, .55, 0), (.985, .55, 1.135), .05)
    hole = np.minimum(box(p, (0, .35, -.22), (.66, .62, .60), .02), cyl(p, (0, .35, .36), .66, .62, 1))
    lip = np.minimum(box(p, (0, -.02, -.22), (.78, .09, .74), .02), cyl(p, (0, -.02, .36), .78, .09, 1))
    d = ss(ss(d, lip, .02), hole, .03)
    d = np.minimum(d, block(p, (0, .05, -.90), (.84, .17, .07), .03, seed + 9, .03))      # sill
    return d + .045 * noise(p, 1.6, seed) + .020 * noise(p, 5, seed + 1) + .005 * noise(p, 17, seed + 2)
def urn(p):
    r = np.sqrt(p[..., 0]**2 + p[..., 1]**2); z = p[..., 2]; q = np.stack([r, z * 0, z], -1)
    d = ell(q, (0, 0, .42), (.30, 9, .30)); d = su(d, cyl(p, (0, 0, .74), .15, .07), .10); d = su(d, cyl(p, (0, 0, .82), .20, .03, e=.02), .03)
    d = su(d, cyl(p, (0, 0, .05), .20, .05, e=.02), .08); d = su(d, ell(q, (0, 0, .88), (.16, 9, .09)), .02); d = np.minimum(d, sph(p, (0, 0, 1.0), .045))
    return d + .008 * np.sin(z * 60) * np.clip(1 - np.abs(z - .45) * 8, 0, 1)
def books(p):
    d = 9; rn = np.random.default_rng(3); z = 0
    for i in range(5):
        h = rn.uniform(.055, .10); q = rot(p, 2, rn.uniform(-16, 16)); w, l = rn.uniform(.34, .46), rn.uniform(.26, .34)
        cov = np.minimum(box(q, (0, 0, z + .012), (w, l, .014), .008), box(q, (0, 0, z + 2 * h - .012), (w, l, .014), .008))
        cov = np.minimum(cov, box(q, (0, -l + .015, z + h), (w, .02, h), .012))
        pg = box(q, (0, .02, z + h), (w - .03, l - .03, h - .015), .004) + .004 * np.sin(z + p[..., 2] * 260)
        d = np.minimum(d, np.minimum(cov, pg)); z += 2 * h + .004
    return d
def scrolls(p):
    d = 9
    for i, (x, z) in enumerate([(-.34, .13), (-.08, .13), (.19, .13), (.43, .12), (-.20, .35), (.06, .36), (.31, .34), (-.05, .57)]):
        c = cyl(p, (x, .02 * (i % 3), z), .125, .34 - .03 * (i % 2), 1, .02); r = np.sqrt((p[..., 0] - x)**2 + (p[..., 2] - z)**2)
        d = np.minimum(d, c + .012 * (np.sin(r * 150) > .3) * (np.abs(p[..., 1]) > .26))
    return d
def candle(p):
    d = 9
    for i, (x, y, h, r) in enumerate([(-.18, 0, .42, .085), (.08, -.10, .27, .10), (.27, .06, .55, .075)]):
        c = cyl(p, (x, y, h / 2), r, h / 2, 2, .03); a = np.arctan2(p[..., 1] - y, p[..., 0] - x)
        d = np.minimum(d, su(c - .018 * np.clip(np.sin(a * 5 + i) + p[..., 2] * 2 - .6, 0, 1), cyl(p, (x, y, .02), r * 1.7, .02, 2, .02), .06))
    return d
FLAMES = [(-.18, 0, .42), (.08, -.10, .27), (.27, .06, .55)]
def flame(p):
    r = np.sqrt(p[..., 0]**2 + p[..., 1]**2); z = p[..., 2]; w = .034 * np.sin(np.clip(z / .17, 0, 1)**.6 * np.pi) + .001
    return np.maximum(r - w, np.abs(z - .085) - .085)
def flag(p, seed):
    return block(p, (0, 0, -.15), (1.47, 1.47, .15), .035, seed, .03)

if __name__ == '__main__':
    out = sys.argv[1]; s = float(sys.argv[2])
    from concurrent.futures import ThreadPoolExecutor
    save(f'{out}/plinth.npz', plinth, (-2.9, -2.4, -5.5), (2.9, 4.8, -3.5), s * 2)
    for i in range(3):
        save(f'{out}/vous{i}.npz', lambda p: voussoir(p, 20 + i * 5), (-.8, -.9, 3.3), (.8, .9, 4.9), s * 1.6)
        save(f'{out}/niche{i}.npz', lambda p: nichebox(p, 40 + i * 5), (-1.1, -.3, -1.25), (1.1, 1.2, 1.25), s * 1.5)
        save(f'{out}/flag{i}.npz', lambda p: flag(p, 60 + i * 5), (-1.6, -1.6, -.4), (1.6, 1.6, .1), s * 2)
        save(f'{out}/ash{i}.npz', lambda p: block(p, (0, 0, 0), (.75, .75, .46), .07, 80 + i * 5, .06), (-.95, -.95, -.65), (.95, .95, .65), s * 1.8)
    for n, f, hi in (('urn', urn, 1.1), ('books', books, 1.1), ('scrolls', scrolls, .8), ('candle', candle, .65)): save(f'{out}/{n}.npz', f, (-.62, -.45, -.02), (.62, .45, hi), s * .8)
    save(f'{out}/flame.npz', flame, (-.05, -.05, -.01), (.05, .05, .18), .006)
