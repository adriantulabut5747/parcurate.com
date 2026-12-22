"""The hooded raven: head, hood, cape, feet, satchel and the books it stands on. Its feathers are laid by plume.py."""
import sys
from sdf import *
PIV = (0, .22, -.62); TOP = -3.62; BOOK = TOP + .90      # books stand on the plinth, claws on the books

def feathers(u, v, rows, cols, seed=0):
    """Overlapping carved feathers on a (u around, v down) sheet: 0 at the root, 1 at the raised tip."""
    best = 0
    for k in (0, 1):
        r = v * rows + k * .5; i = np.floor(r); f = r - i
        c = u * cols + (i % 2) * .5 + k * .25; j = np.round(c); a = np.abs(c - j) * 2
        edge = 1 - (np.clip(f, 0, 1)**2.2) * .75                                # rounded, slightly pointed tip
        inside = np.clip((edge - a) * 6, 0, 1); quill = np.exp(-(a * 9)**2) * .22
        barbs = .10 * np.cos((f * 9 + a * 5) * np.pi)
        best = np.maximum(best, inside * (f * .9 + quill + barbs * f))
    return best

def beak_up(p):
    m = mirror(p); x, y, z = m[..., 0], p[..., 1], p[..., 2]; t = np.clip((-y - .42) / 1.22, 0, 1)
    top = .30 - .06 * t - .42 * t**3.2; bot = -.03 - .015 * t - .20 * t**5     # the ridge bows, then hooks
    w = .245 * (1 - t)**.62 + .012; zc, h = (top + bot) / 2, (top - bot) / 2 + .004
    d = (np.sqrt((x / w)**2 + (np.abs(z - zc) / h)**2.4) - 1) * np.minimum(w, h) * .75
    d = np.maximum(d, np.maximum(-y - 1.655, y + .15))
    d = ss(d, cap(m, (.17, -.62, .15), (.13, -.80, .125), .028, .016), .03)        # nostril slit
    return ss(d, cap(m, (.25, -.50, .00), (.05, -1.45, -.05), .010, .006), .02)
def beak_low(p):
    m = mirror(p); x, y, z = m[..., 0], p[..., 1], p[..., 2]; t = np.clip((-y - .40) / 1.10, 0, 1)
    top = -.045 - .012 * t; bot = -.24 + .165 * t**1.4; w = .205 * (1 - t)**.6 + .010; zc, h = (top + bot) / 2, (top - bot) / 2 + .003
    d = (np.sqrt((x / w)**2 + (np.abs(z - zc) / h)**2.4) - 1) * np.minimum(w, h) * .75
    return np.maximum(d, np.maximum(-y - 1.50, y + .15))
def head(p):
    m = mirror(p); y, z = p[..., 1], p[..., 2]
    d = ell(m, (0, .02, .12), (.56, .66, .54)); d = su(d, ell(m, (0, -.40, .10), (.34, .30, .29)), .18)
    d = su(d, capf(m, (.12, -.69, .272), (.52, -.32, .425), .092, .062, .95, 2), .05)  # brow
    d = ss(d, ell(m, (.335, -.47, .215), (.115, .11, .092)), .04)
    d = su(d, tor(rot(m - V(.350, -.46, .215), 2, -52), (0, 0, 0), .106, .019, 1), .02)      # ring around the eye
    q = m - V(.327, -.45, .212); slope = q[..., 2] - .42 * q[..., 0]; ball = ell(q, (0, 0, 0), (.122, .104, .118))
    d = su(d, np.maximum(ball, .020 - slope), .012); d = su(d, np.maximum(ball, slope + .070), .012)            # heavy upper lid, thin lower one
    throat = cap(p, (0, -.05, -.15), (0, .05, -.95), .42, .55); a = np.arctan2(p[..., 0], -(y - .1)) / np.pi
    d = su(d, throat - .10 * feathers(a, -z + .05, 2.6, 7), .10)
    a = np.arctan2(m[..., 0], z - .1); d = d - .018 * np.clip(np.cos(a * 17 + np.sin(y * 9)), 0, 1)**2 * np.clip((y + .5) * 3, 0, 1)
    cr = feathers(np.arctan2(p[..., 0], z + .25) / np.pi, (y + .42) * 1.0, 6.5, 13) * np.clip((y + .46) * 7, 0, 1) * np.clip((z - .16) * 8, 0, 1)      # small feathers over the crown
    return d - .032 * cr + .006 * noise(p, 5, 2) + .002 * noise(p, 14, 3)
def hood(p):
    m = mirror(p); x, y, z = p[..., 0], p[..., 1], p[..., 2]
    a = np.arctan2(p[..., 0], z - .1); fold = .028 * np.cos(a * 9 + y * 2.5) + .014 * np.cos(a * 21 + y * 5)
    out = ell(p, (0, .16, .14), (.90, .92, .94)); out = su(out, cap(p, (0, .38, .62), (.03, .92, 1.22), .46, .07), .40)
    out = su(out, cap(p, (0, .16, -.1), (0, .22, -1.05), .82, .92), .30) - fold * np.clip((y + .75) / .5, 0, 1)
    inn = ell(p, (0, .04, .12), (.72, .84, .75)); inn = su(inn, cap(p, (0, .04, -.1), (0, .08, -1.4), .64, .74), .2)
    d = ss(out, inn, .05)
    face = ell(m, (0, -1.0, .04), (.70, .92, .88)); face = su(face, cap(m, (0, -.95, -.2), (0, -1.0, -1.3), .50, .30), .3)
    d = ss(d, face, .05)
    rim = np.sqrt(np.maximum(face + .01, 0)**2 + (out + .03)**2 * .6 + np.minimum(face + .01, 0)**2) - .062; d = su(d, rim, .04)
    d = np.maximum(d, -(z + .84) + .05 * np.cos(np.arctan2(x, -y) * 7))
    return d + .012 * noise(p, 3, 5) + .003 * noise(p, 15, 6)

def breast(p):
    """The skin under the feathers. plume.py lays the feathers on it one by one."""
    m = mirror(p); d = ell(p, (0, .30, -1.34), (.86, .84, .92)); d = su(d, cap(p, (0, .10, -.75), (0, .22, -1.2), .56, .74), .2)
    d = su(d, ell(m, (.40, .04, -1.98), (.33, .35, .42)), .13); return su(d, cap(p, (0, .62, -1.5), (0, 1.0, -1.95), .52, .26), .25)
def mantle(p):
    """A short cape over the shoulders, open on the breast and torn along the hem, long only at the back."""
    x, y, z = p[..., 0], p[..., 1], p[..., 2]; a = np.arctan2(x, -(y - .25)); r = np.sqrt((x / 1.06)**2 + (y - .25)**2); w = np.abs(a)
    t = np.clip((-z - .55) / 1.35, 0, 1); R = .84 + .50 * np.sin(t * np.pi * .5)**.8 + .10 * t**3
    f = np.cos(a * 11 + np.sin(a * 3) * 1.4) * (.018 + .085 * t) + np.cos(a * 23 + 1) * .018 * t
    back = np.clip((w - 1.75) / .5, 0, 1); hem = -1.30 - 1.0 * back + .10 * np.cos(a * 11 + np.sin(a * 3) * 1.4) + .07 * np.cos(a * 5 + .6) + .035 * np.abs(np.sin(a * 27 + 2 * np.sin(a * 5)))
    d = np.abs(r - R - f) - .040; d = np.maximum(d * .8, np.maximum(z + .52, (hem - z) * .8))
    slit = np.abs(x) - .10 - .78 * np.clip((-z - .62) / .75, 0, 1)**.9; slit = np.maximum(slit, y - .2); d = ss(d, slit, .05)
    roll = tor(p, (0, .25, -.60), .86, .13) + .03 * np.cos(a * 8 + 1); d = su(d, roll, .06)
    return d + .010 * noise(p, 3, 15) + .003 * noise(p, 15, 16)
STRAP = V(-.62, 0, .785)                                                            # the way the satchel strap runs, from one shoulder to the other hip
def strap(p):
    d = breast(p); k = p @ STRAP + 1.02; band = np.maximum(np.abs(k) - .085, np.abs(d - .115) - .022) - .008; edge = np.maximum(np.abs(np.abs(k) - .070) - .012, np.abs(d - .140) - .012)
    band = np.minimum(band, edge); return np.maximum(band, np.maximum(p[..., 1] - .5, -p[..., 2] - 2.0)) + .004 * noise(p, 9, 31)
BAG = V(-.80, -.44, -2.03)
def bagq(p): return rot(rot(p, 2, -28, tuple(BAG)), 1, 5, tuple(BAG)) - BAG
def satchel(p):
    q = bagq(p); x, y, z = q[..., 0], q[..., 1], q[..., 2]; d = box(q, (0, 0, 0), (.32, .115 + .03 * 1, .25), .07) - .02 * np.cos(x * 3.2) * np.clip(-z * 4, 0, 1)
    flap = box(q, (0, -.155, .06), (.335, .030, .185), .028); flap = np.maximum(flap, -(z + .125) + .20 * x**2 * 0 - .05 * np.cos(x * 4.4)); d = su(d, flap, .015); d = su(d, box(q, (0, -.02, .245), (.335, .150, .028), .025), .02)
    st = np.abs(np.abs(x) - .29) - .008; stitch = np.maximum(np.maximum(st, np.abs(y + .186) - .012), np.cos(z * 95) * .02 - .004); d = np.minimum(d, stitch)
    d = su(d, np.maximum(np.abs(x) - .045, np.maximum(np.abs(y + .185) - .016, np.abs(z + .02) - .19)), .01)
    return d + .006 * noise(q, 5, 33) + .002 * noise(q, 18, 34)
def buckles(p):
    q = bagq(p); d = box(q, (0, -.205, -.115), (.075, .016, .062), .012); d = np.maximum(d, -box(q, (0, -.205, -.115), (.046, .05, .034), .01)); d = np.minimum(d, cap(q, (0, -.215, -.055), (0, -.225, -.165), .011, .009))
    c = V(0, -.66, -.72); r = p - c; y = r[..., 1]; clasp = np.maximum(np.sqrt(r[..., 0]**2 + r[..., 2]**2) - .15, np.abs(y) - .030) - .010                      # the clasp of the cape, with a keyhole
    ring = tor(p, tuple(c + V(0, -.035, 0)), .135, .018, 1); key = np.minimum(np.sqrt(r[..., 0]**2 + (r[..., 2] - .03)**2) - .038, np.maximum(np.abs(r[..., 0]) - .016 + .16 * (r[..., 2] + .0) * .3, np.abs(r[..., 2] + .035) - .055))
    return np.minimum(d, np.maximum(np.minimum(clasp, ring), -np.maximum(key, y - .01)))
def feet(p):
    m = mirror(p); d = cap(m, (.43, .02, -2.15), (.46, -.12, BOOK + .10), .100, .078) + .008 * np.cos(p[..., 2] * 62) * np.clip((p[..., 2] - BOOK - .14) * 12, 0, 1)
    for tx, ty in ((.20, -.62), (.47, -.72), (.74, -.60)):
        k = V(.46 + (tx - .46) * .5, -.12 + (ty + .12) * .5, BOOK + .20); d = su(d, cap(m, (.46, -.12, BOOK + .10), tuple(k), .085, .075), .03); d = su(d, cap(m, tuple(k), (tx, ty, BOOK + .075), .072, .060), .03)
    return su(d, cap(m, (.46, -.10, BOOK + .10), (.46, .34, BOOK + .07), .08, .05), .03) + .010 * np.cos(p[..., 1] * 55) * .6
def claws(p):
    m = mirror(p); d = 9
    for tx, ty in ((.20, -.62), (.47, -.72), (.74, -.60)):
        n = V(tx - .46, ty + .12, 0); n = n / np.linalg.norm(n); a = V(tx, ty, BOOK + .10); b = a + n * .14 + V(0, 0, -.02); c = b + n * .07 + V(0, 0, -.13)
        d = np.minimum(d, su(cap(m, tuple(a), tuple(b), .046, .034), cap(m, tuple(b), tuple(c), .034, .006), .02))
    return d
BK = [((.04, .15, TOP), (1.52, 1.08), .50, 5), ((-.05, .11, TOP + .50), (1.28, .95), .40, -7)]
def tomes(p, part):
    d = 9
    for c, (w, l), h, r in BK:
        q = rot(p, 2, r, (c[0], c[1], 0)) - V(*c); z = q[..., 2] - h / 2
        if part == 'cover':
            k = np.minimum(box(q, (0, 0, .035), (w, l, .035), .025), box(q, (0, 0, h - .035), (w, l, .035), .025))
            sp = capf(q, (-w + .04, -l, h / 2), (-w + .04, l, h / 2), h / 2, h / 2, .45, 0); sp = np.maximum(np.maximum(sp, -(q[..., 0] + w + .02) * 0 + (q[..., 0] + w - .06)), np.abs(q[..., 1]) - l)
            for yy in (-.62, 0, .62): sp = np.minimum(sp, np.maximum(capf(q, (-w + .04, -l, h / 2), (-w + .04, l, h / 2), h / 2 + .045, h / 2 + .045, .5, 0), np.maximum(np.abs(q[..., 1] - yy * l) - .05, q[..., 0] + w - .06)))
            k = np.minimum(k, sp)
        elif part == 'page': k = box(q, (.03, 0, h / 2), (w - .10, l - .09, h / 2 - .05), .01) + .007 * np.sin(z * 150 + np.sin(q[..., 0] * 3)) 
        else:                                                                    # iron corners and clasps
            k = 9
            for zz in (.035, h - .035):
                cn = box(q, (0, 0, zz), (w + .02, l + .02, .055), .03); cn = np.maximum(cn, -(np.minimum(np.abs(q[..., 0]) - w + .30, 9) + np.abs(q[..., 1]) - l + .30) * .7 + 0)
                k = np.minimum(k, cn)
            for xx in (-.45, .5): k = np.minimum(k, np.maximum(box(q, (xx * w, -l + .02, h / 2), (.09, .10, h / 2 + .05), .03), -box(q, (xx * w, -l + .10, h / 2), (.2, .12, h / 2 - .0), .01)))
        d = np.minimum(d, k)
    return d + (.010 * noise(p, 4, 21) if part == 'cover' else 0)

if __name__ == '__main__':
    out = sys.argv[1]; s = float(sys.argv[2])
    save(f'{out}/rv-head.npz', head, (-.75, -.95, -1.2), (.75, .85, .8), s * .8)
    save(f'{out}/rv-bup.npz', beak_up, (-.32, -1.75, -.5), (.32, -.1, .4), s * .55)
    save(f'{out}/rv-blow.npz', beak_low, (-.3, -1.6, -.35), (.3, -.1, .1), s * .5)
    save(f'{out}/rv-hood.npz', hood, (-1.15, -1.2, -1.2), (1.15, 1.3, 1.5), s)
    import plume
    save(f'{out}/rv-skin.npz', lambda p: np.minimum(breast(p), plume.bones(mirror(p))) + .008 * noise(p, 6, 11), (-2.4, -.8, -2.6), (2.4, 1.5, -.25), s * 1.2)
    save(f'{out}/rv-mantle.npz', mantle, (-1.7, -1.4, -2.6), (1.7, 2.0, -.3), s)
    save(f'{out}/rv-feet.npz', feet, (-.95, -.95, -2.95), (.95, .5, -2.0), s * .6)
    save(f'{out}/rv-claws.npz', claws, (-1.0, -1.1, -2.95), (1.0, -.4, -2.4), s * .4)
    save(f'{out}/rv-strap.npz', strap, (-1.2, -1.0, -2.3), (1.2, .6, -.5), s * .7); save(f'{out}/rv-satchel.npz', satchel, (-1.3, -.95, -2.4), (-.35, .1, -1.65), s * .5)
    save(f'{out}/rv-buckles.npz', buckles, (-1.2, -.95, -2.4), (.25, -.35, -.5), s * .35)
    for q in ('cover', 'page', 'iron'): save(f'{out}/rv-{q}.npz', lambda p: tomes(p, q), (-1.8, -1.35, -3.7), (1.8, 1.55, -2.62), s * (.8 if q != 'page' else .6))
