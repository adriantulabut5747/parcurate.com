"""Everything of the hero scene but the heads: the body, collars, the plinth, the gate and the wall of niches."""
import sys
from sdf import *
from dog import locks

PIV = (0, .50, -.45); TILT = -25.7                      # where a head turns, inside its collar
HEADS = {'left': ((-1.50, .30, -.30), -26, -5), 'mid': ((0, -.25, .34), -8, 0), 'right': ((1.50, .30, -.30), 26, 5)}
TOP = -3.62                                             # top of the plinth

def body(p):
    m = mirror(p); x, y, z = p[..., 0], p[..., 1], p[..., 2]
    d = ell(p, (0, 1.05, -1.95), (1.62, 1.05, 1.40))
    d = su(d, ell(m, (1.30, 1.0, -2.25), (.74, .95, 1.05)), .35)
    d = su(d, ell(p, (0, 3.2, -2.2), (1.5, 2.5, 1.3)), .4)
    d = su(d, ell(m, (1.55, 4.3, -2.75), (.82, 1.3, 1.0)), .3)
    d = su(d, cap(p, (0, .31, .06), (0, .95, -1.35), .54, .85), .35)
    d = su(d, cap(m, (1.50, .84, -.62), (1.0, 1.15, -1.75), .54, .80), .35)
    q = p - V(0, .45, .55)
    k = np.clip((-.55 - z) / .3, 0, 1) * np.clip((z + 3.35) / .5, 0, 1) * np.clip((1.5 - y) / .5, 0, 1)
    d = d - locks(q * V(.62, 1, .66), .20, .50, 5.0) * k
    leg = cap(m, (1.28, .7, -2.85), (1.10, -1.05, -3.24), .47, .33)
    leg = su(leg, cap(m, (1.42, .3, -2.75), (1.22, -.9, -3.05), .12, .07), .12)   # the long muscle
    paw = ell(m, (1.10, -1.45, -3.30), (.47, .52, .30))
    for i in range(4):
        tx = 1.10 + (i - 1.5) * .225; ty = -1.80 + abs(i - 1.5) * .09
        paw = su(paw, cap(m, (tx, ty + .3, -3.22), (tx, ty, -3.42), .15, .135), .035)
        paw = ss(paw, sph(m, (tx, ty - .16, -3.45), .055), .03)
    d = su(d, su(leg, paw, .12), .16)
    a = m[..., 0] * 9 + y * 3                                                      # chisel strokes on the legs
    d = d + .014 * np.clip(np.cos(a * 2.4 + np.sin(z * 8)), 0, 1)**2 * np.clip((y + 1.2) / .4, 0, 1) * np.clip((-2.5 - z) / .3, 0, 1)
    return np.maximum(d, TOP - z) + .014 * noise(p, 2.6, 8) + .003 * noise(p, 11, 9)
def claws(p):
    m = mirror(p); d = 9
    for i in range(4):
        tx = 1.10 + (i - 1.5) * .225; ty = -1.80 + abs(i - 1.5) * .09
        d = np.minimum(d, cap(m, (tx, ty - .10, -3.43), (tx, ty - .30, -3.585), .050, .012))
    return d
def collar(p, part='band'):
    q = rot(p, 0, TILT, PIV) - V(*PIV); r = np.sqrt(q[..., 0]**2 + q[..., 1]**2); h = q[..., 2]
    b = np.maximum(np.abs(r - .70) - .055, np.abs(h) - .15); d = b
    for s in (-1, 1): d = su(d, np.sqrt((r - .745)**2 + (h - s * .13)**2) - .034, .02)
    a = np.arctan2(q[..., 0], -q[..., 1]); n = 14; c = (np.floor(a / (2 * np.pi) * n) + .5) * 2 * np.pi / n
    u = r * np.sin(a - c); w = r * np.cos(a - c)
    if part == 'studs':
        d = (np.abs(u) + np.abs(h) + np.maximum(w - .74, -.1) * .62 - .095) * .6
        for s in (-1, 1): d = np.minimum(d, np.sqrt((r - .755)**2 + (h - s * .135)**2) - .030)
        return np.maximum(d, -(r - .60))
    d = np.maximum(d, -(r - .60))
    return d + .006 * noise(p, 7, 3)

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
    save(f'{out}/body.npz', body, (-2.6, -2.5, -3.7), (2.6, 5.9, .75), s * 1.5)
    save(f'{out}/claws.npz', claws, (-1.7, -2.3, -3.7), (1.7, -1.6, -3.3), s * .6)
    save(f'{out}/collar.npz', collar, (-1.0, -.6, -1.0), (1.0, 1.6, .15), s * .8)
    save(f'{out}/studs.npz', lambda p: collar(p, 'studs'), (-1.0, -.6, -1.0), (1.0, 1.6, .15), s * .55)
    save(f'{out}/plinth.npz', plinth, (-2.9, -2.4, -5.5), (2.9, 4.8, -3.5), s * 2)
    for i in range(3):
        save(f'{out}/vous{i}.npz', lambda p: voussoir(p, 20 + i * 5), (-.8, -.9, 3.3), (.8, .9, 4.9), s * 1.6)
        save(f'{out}/niche{i}.npz', lambda p: nichebox(p, 40 + i * 5), (-1.1, -.3, -1.25), (1.1, 1.2, 1.25), s * 1.5)
        save(f'{out}/flag{i}.npz', lambda p: flag(p, 60 + i * 5), (-1.6, -1.6, -.4), (1.6, 1.6, .1), s * 2)
        save(f'{out}/ash{i}.npz', lambda p: block(p, (0, 0, 0), (.75, .75, .46), .07, 80 + i * 5, .06), (-.95, -.95, -.65), (.95, .95, .65), s * 1.8)
    for n, f, hi in (('urn', urn, 1.1), ('books', books, 1.1), ('scrolls', scrolls, .8), ('candle', candle, .65)): save(f'{out}/{n}.npz', f, (-.62, -.45, -.02), (.62, .45, hi), s * .8)
    save(f'{out}/flame.npz', flame, (-.05, -.05, -.01), (.05, .05, .18), .006)
