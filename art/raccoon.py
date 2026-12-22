"""The masked raccoon: same basalt, pale and dark stone for his markings, a forged mask and a lantern."""
import sys
from sdf import *
PIV = (0, .20, -.62); TOP = -3.62

def tufts(p, depth, H, n, c=(0, .2), lean=.2):
    """Soft pointed fur in staggered rows, for the body, tail and cheeks."""
    ang = np.arctan2(p[..., 0] - c[0], -(p[..., 1] - c[1])); t = p[..., 2] - np.abs(ang) * lean; best = 0
    for k in (0, 1, 2):
        r = t / H + k / 3; row = np.floor(r); fz = r - row; fa = ang * n / np.pi + (row % 2) * .5 + k * .37 + np.sin(row * 12.9 + k * 4) * .25
        cell = np.round(fa); fa = fa - cell + .2 * np.sin(fz * 3.4 + cell * 2.4) * (1 - fz); wid = .5 * np.clip(fz * 1.1 + .01, 0, 1)**.8
        prof = np.clip(1 - np.abs(fa) / np.maximum(wid, 1e-3), 0, 1)
        best = np.maximum(best, prof**.6 * (1 - fz * .95) * np.clip(fz * 5, 0, 1)**.7 * (1 - .2 * (np.cos(fa * 24 + cell) * .5 + .5)))
    return best * depth

def face(p):
    m = mirror(p); y, z = p[..., 1], p[..., 2]
    d = ell(m, (0, .12, .22), (.88, .68, .62)); d = su(d, ell(m, (0, -.22, .42), (.52, .40, .34)), .2)       # wide skull, brow
    for a, b, r, t in (((.58, .00, .06), (1.10, .16, .02), .23, .03), ((.60, -.02, -.02), (1.19, .14, -.17), .22, .018), ((.56, -.02, -.12), (1.10, .10, -.38), .21, .018), ((.48, -.02, -.20), (.92, .04, -.58), .20, .018), ((.36, -.02, -.24), (.68, .00, -.72), .18, .02), ((.62, .16, .16), (1.14, .32, .10), .20, .03)):
        c = tuple((u + v) / 2 + w for u, v, w in zip(a, b, (.05, -.05, .05))); q = np.minimum(cap(m, a, c, r, (r + t) * .56), cap(m, c, b, (r + t) * .56, t))       # each lock of the ruff bows out, then droops
        d = su(d, q, .06)
    d = su(d, capf(m, (0, -.35, .04), (0, -1.06, -.02), .36, .20, .90, 2), .16); d = su(d, ell(m, (.15, -.82, -.08), (.18, .28, .16)), .08)
    d = ss(d, ell(m, (.34, -.52, .245), (.17, .14, .115)), .05)
    d = su(d, su(ell(m, (0, -1.22, .085), (.155, .10, .10)), ell(m, (.075, -1.20, .045), (.085, .08, .07)), .03), .03)
    d = ss(d, ell(m, (.07, -1.30, .07), (.032, .05, .025)), .015); d = ss(d, cap(m, (0, -1.33, .05), (0, -1.28, -.12), .012), .015)
    bite = z + .125 - .06 * np.sin(np.clip((-y - .35) / .75, 0, 1) * np.pi) - .10 * np.clip(m[..., 0] / .3, 0, 1)**2                 # a crooked grin
    d = np.where(y < -.12, np.maximum(d, -(bite + np.clip(y + .40, 0, 1) * 2.2)), d)
    for s in (0, 1):                                                                                             # ears
        q = p.copy(); q[..., 0] = p[..., 0] * (1 if s else -1); c = (.62, .20, .72); q = rot(rot(q, 1, 24, c), 2, -14, c)
        e = su(ell(q, (.62, .20, .84), (.29, .125, .32)), cap(q, (.62, .20, .95), (.65, .17, 1.16), .20, .115), .12); e = ss(e, su(ell(q, (.62, .06, .86), (.18, .12, .23)), cap(q, (.62, .06, .95), (.64, .05, 1.08), .12, .055), .08), .04)
        if s: e = ss(e, cap(q, (.86, .2, 1.20), (.74, .2, 1.06), .05, .02), .02)                                 # a nick
        d = su(d, e, .10)
    a = np.arctan2(m[..., 0], z - .1); st = np.clip(np.cos(a * 22 + np.sin(y * 8 + a) * 1.5), 0, 1)**2
    d = d - .022 * st * np.clip((y + .55) * 3, 0, 1) * np.clip((1.0 - z) * 3, 0, 1)
    d = su(d, cap(p, (0, .16, -.1), (0, .22, -1.05), .58, .64), .15)
    return np.maximum(d, -.98 - z) + .007 * noise(p, 4, 1) + .002 * noise(p, 14, 2)
def jaw(p):
    m = mirror(p); y, z = p[..., 1], p[..., 2]; d = capf(m, (0, -.22, -.24), (0, -.66, -.215), .25, .185, .52, 2); d = su(d, capf(m, (0, -.66, -.215), (0, -.985, -.180), .185, .108, .62, 2), .05)      # slim, with the chin turned up
    bite = z + .140 - .06 * np.sin(np.clip((-y - .35) / .75, 0, 1) * np.pi) - .10 * np.clip(m[..., 0] / .3, 0, 1)**2
    d = np.maximum(ss(d, box(m, (0, -.62, -.10), (.09, .26, .05), .03), .02), bite - np.clip(y + .40, 0, 1) * .9); 
    for a_, b_, r, t in (((0, -.86, -.215), (0, -.80, -.40), .062, .012), ((.085, -.62, -.25), (.115, -.52, -.46), .075, .012), ((.17, -.36, -.26), (.235, -.24, -.50), .095, .014)): d = su(d, cap(m, a_, b_, r, t), .05)      # fur under the chin
    return d + .005 * noise(p, 5, 3)
def lip(x, y): return -.125 + .06 * np.sin(np.clip((-y - .35) / .75, 0, 1) * np.pi) + .10 * np.clip(x / .3, 0, 1)**2      # height of the bite along the mouth
def teeth(p, up):
    """Each tooth hangs from the lip where it stands, so the row follows the grin: small, a fang, then smaller again."""
    m = mirror(p); d = 9; k = -1 if up else 1
    for x, y, r, l, c in ([(.026, -1.115, .023, .036, 0), (.072, -1.095, .023, .040, 0), (.128, -1.035, .036, .125, .010), (.158, -.93, .026, .050, 0), (.172, -.84, .027, .046, 0), (.186, -.745, .027, .038, 0)] if up
                          else [(.030, -1.055, .020, .030, 0), (.095, -1.000, .030, .085, .004), (.132, -.91, .024, .042, 0), (.150, -.82, .024, .038, 0), (.164, -.73, .024, .032, 0)]):
        z = lip(x, y) + (.0 if up else -.012); d = np.minimum(d, cap(m, (x, y, z - k * .05), (x + c, y - c, z + k * l), r, .007))
    return d
def mask(p):
    """Forged half mask: the face pushed out a little, cut to a swept shape, with holes for the eyes."""
    m = mirror(p); x, y, z = m[..., 0], p[..., 1], p[..., 2]
    d = np.abs(face_smooth(p) - .045) - .030
    lo = .055 + .16 * np.clip((x - .25) / .5, 0, 1)**1.4 + .10 * np.exp(-(x / .10)**2); hi = .42 + .22 * np.clip((x - .18) / .62, 0, 1)**1.3 - .05 * np.exp(-(x / .12)**2)
    band = np.maximum(np.maximum(lo - z, z - hi), np.maximum(x - 1.05, y + .02)); d = np.maximum(d, band * .8)
    d = su(d, np.maximum(np.abs(face_smooth(p) - .075) - .026, np.abs(band + .035) - .026) * .8, .02)            # raised rim
    q = rot(m, 1, 16, (.34, 0, .245)); hole = ell(q, (.345, -.60, .238), (.180, .40, .082)); d = ss(d, hole, .02)
    for a, b in ((.13, .40), (.62, .55), (.60, .27), (.86, .50)): d = np.minimum(d, np.maximum(np.sqrt((x - a)**2 + (z - b)**2) - .028, np.abs(face_smooth(p) - .085) - .025))
    return d
def face_smooth(p):
    m = mirror(p); d = ell(m, (0, .12, .22), (.88, .68, .62)); d = su(d, ell(m, (0, -.22, .42), (.52, .40, .34)), .2)
    d = su(d, cap(m, (.55, .02, .05), (1.10, .20, .12), .27, .06), .2); return su(d, capf(m, (0, -.35, .04), (0, -1.06, -.02), .36, .20, .90, 2), .16)

def body(p):
    m = mirror(p); x, y, z = p[..., 0], p[..., 1], p[..., 2]
    d = ell(p, (0, .35, -2.45), (1.22, 1.02, 1.20)); d = su(d, ell(p, (0, .28, -1.35), (.86, .74, .80)), .4)
    d = d - tufts(p, .19, .50, 5, (0, .35)) * np.clip((-z - .6) * 4, 0, 1) * np.clip((z + 3.4) * 3, 0, 1)
    d = su(d, ell(m, (1.02, -.10, -3.00), (.50, .82, .64)) - tufts(m, .10, .42, 9, (1.0, .2)) * np.clip((z + 3.3) * 3, 0, 1), .10)                                                  # haunches
    foot = capf(m, (.98, -.55, -3.42), (1.08, -1.28, -3.44), .25, .27, .72, 2)
    for i in range(5):
        tx = 1.08 + (i - 2) * .125; foot = su(foot, cap(m, (tx, -1.28, -3.42), (tx + (i - 2) * .035, -1.62 + abs(i - 2) * .05, -3.49), .085, .065), .03)
    d = su(d, foot, .10); return np.maximum(d, TOP - z) + .010 * noise(p, 3, 5) + .003 * noise(p, 13, 6)
HAND = (0, -1.42, -1.62)
def arms(p):
    m = mirror(p); d = cap(m, (.80, .16, -1.30), (1.12, -.40, -1.98), .32, .25); d = su(d, cap(m, (1.12, -.40, -1.98), (.30, -1.22, -1.74), .25, .145), .14)
    d = d - tufts(p, .06, .34, 9, (0, .6)) * np.clip((p[..., 1] + 1.0) * 4, 0, 1)
    d = su(d, ell(m, (.24, -1.30, -1.70), (.17, .19, .15)), .08)
    for i in range(4):                                                                                             # fingers wrapped over the lantern's ring
        a = (.24 - i * .062, -1.36, -1.60 + i * .012); b = (.205 - i * .058, -1.56, -1.60 + i * .010); c = (.19 - i * .055, -1.55, -1.745)
        f = su(cap(m, a, b, .052, .046), cap(m, b, c, .046, .036), .02); d = su(d, f, .02)
    return d + .006 * noise(p, 5, 8)
def claws(p):
    m = mirror(p); d = 9
    for i in range(5):
        tx = 1.08 + (i - 2) * .16; ty = -1.67 + abs(i - 2) * .05; d = np.minimum(d, cap(m, (tx, ty, -3.49), (tx + (i - 2) * .02, ty - .19, -3.585), .036, .006))
    return d
def lantern(p, part):
    q = p - V(0, -1.50, -2.36); x, y, z = q[..., 0], q[..., 1], q[..., 2]; r = np.sqrt(x * x + y * y)
    a = np.arctan2(y, x); n = 8; s = 2 * np.pi / n; o = r * np.cos((a + s / 2) % s - s / 2)                      # eight sides, like the Parchrome ring
    if part == 'glass': return np.maximum(np.abs(o - .245) - .012, np.abs(z) - .28)
    if part == 'fire': return flamey(q - V(0, 0, -.22))
    if part == 'wick': return cyl(q, (0, 0, -.25), .11, .06, e=.02)
    d = np.maximum(o - .34, np.abs(z + .32) - .045); d = np.minimum(d, np.maximum(o - .29, np.abs(z + .265) - .03)); d = np.minimum(d, np.maximum(o - .32, np.abs(z - .30) - .035))
    d = np.minimum(d, np.maximum((o + (z - .33) * .85 - .30) * .75, np.maximum(.33 - z, z - .55))); d = np.minimum(d, cyl(q, (0, 0, .57), .10, .035, e=.01))
    c = (np.floor(a / s) + .5) * s; bx = r * np.cos(a - c); by = r * np.sin(a - c); d = np.minimum(d, np.maximum(np.maximum(np.abs(by) - .020, np.abs(bx - .272) - .022), np.abs(z) - .30))
    d = np.minimum(d, np.maximum(o - .285, np.maximum(.262 - o, np.abs(z - .02) - .014)))
    return np.minimum(d, tor(q, (0, 0, .72), .125, .024, 1))
def flamey(q):
    r = np.sqrt(q[..., 0]**2 + q[..., 1]**2); z = q[..., 2]; w = .088 * np.sin(np.clip(z / .36, 0, 1)**.55 * np.pi) + .001; return np.maximum(r - w, np.abs(z - .18) - .18) * .7
TAIL = [(1.05, 1.30, -3.18), (1.75, 1.02, -3.16), (2.12, .42, -3.12), (2.14, -.26, -3.10), (1.80, -.86, -3.12), (1.42, -1.42, -3.16)]
def tail(p):
    P = np.array(TAIL, np.float32); d = 9; best = 0; R = (.30, .42, .48, .47, .38, .10); acc = 0; u = np.zeros(p.shape[:-1], np.float32); cur = np.full(p.shape[:-1], 9., np.float32)
    for i in range(5):
        a, b = P[i], P[i + 1]; ab = b - a; t = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1); k = ln(p - a - t[..., None] * ab) - (R[i] + (R[i + 1] - R[i]) * t)
        L = np.linalg.norm(ab); u = np.where(k < cur, acc + t * L, u); cur = np.minimum(cur, k); acc += L; d = su(d, k, .25) if i else k
    a = np.arctan2(p[..., 2] + 3.12, p[..., 0] - np.interp(p[..., 1], P[::-1, 1][:-1], P[::-1, 0][:-1])); f = (u / .30) % 1
    d = d - .07 * f * (.6 + .4 * np.cos(a * 11 + np.floor(u / .30) * 1.7)) ; return np.maximum(d, TOP + .01 - p[..., 2]) + .006 * noise(p, 6, 9), u
def scarf(p):
    x, y, z = p[..., 0], p[..., 1], p[..., 2]; a = np.arctan2(x, -(y - .2)); d = 9
    for i, (zz, R, r, t) in enumerate([(-.78, .80, .15, .05), (-1.00, .93, .17, -.06)]):
        q = p - V(0, .2, zz); h = q[..., 2] + .14 * np.cos(a + i) * .6 + .02 * np.cos(a * 7 + i * 2); rr = np.sqrt(q[..., 0]**2 + q[..., 1]**2) - R - .03 * np.cos(a * 5 + i)
        k = np.sqrt((rr * .9)**2 + (h * .85)**2) - r - .018 * np.cos(np.arctan2(h, rr) * 5 + a * 6 + i); d = su(d, k, .05) if i else k
    for a_, b_, w in (((.50, -.72, -1.05), (.98, -1.02, -1.78), .22), ((.42, -.74, -1.05), (.55, -1.10, -1.72), .18)):
        A, Bv = V(*a_), V(*b_); ab = Bv - A; L = np.linalg.norm(ab); u = ab / L; s_ = (p - A) @ u; side = np.cross(u, V(0, -1, .3)); side = side / np.linalg.norm(side); w_ = (p - A) @ side; nn = np.cross(side, u); h = (p - A) @ nn
        W = w * (.55 + .55 * np.clip(s_ / L, 0, 1)); h = h + .035 * np.cos(w_ * 26) * np.clip(s_ / L, 0, 1) + .05 * np.sin(s_ * 5)
        t = np.maximum(np.maximum(np.abs(h) - .035, np.abs(w_) - W) * .8, np.maximum(-s_, s_ - L - .06 * np.cos(w_ * 30))) - .012; d = su(d, t, .05)
    d = su(d, ell(p, (.47, -.80, -.98), (.21, .15, .17)), .05)
    return d + .010 * noise(p, 4, 14) + .003 * noise(p, 15, 15)
def keys(p):                                                                                                      # a ring of keys on the plinth by his foot
    q = rot(p - V(-1.95, -1.05, TOP + .03), 2, 20); d = tor(q, (0, 0, 0), .30, .026)
    for i, a in enumerate((200, 250, 300)):
        k = rot(q, 2, a); L = .62 + i * .06; bow = np.minimum(tor(k, (.44, 0, .02 + i * .03), .10, .028), cap(k, (.54, 0, .02 + i * .03), (.54 + L, 0, .02), .026))
        for j in (0, 1): bow = np.minimum(bow, box(k, (.54 + L - .05 - j * .11, .07, .02), (.030, .065, .018), .006))
        d = np.minimum(d, bow)
    return d

if __name__ == '__main__':
    out = sys.argv[1]; s = float(sys.argv[2])
    save(f'{out}/rc-face.npz', face, (-1.4, -1.45, -1.1), (1.4, 1.0, 1.5), s)
    save(f'{out}/rc-jaw.npz', jaw, (-.38, -1.25, -.62), (.38, .1, .1), s * .6)
    save(f'{out}/rc-mask.npz', mask, (-1.2, -1.0, -.05), (1.2, .1, .8), s * .6)
    for n, u in (('tup', True), ('tlow', False)): save(f'{out}/rc-{n}.npz', lambda p: teeth(p, u), (-.30, -1.18, -.32), (.30, -.5, .0), s * .35)
    save(f'{out}/rc-body.npz', body, (-1.8, -1.9, -3.7), (1.8, 1.6, -.4), s); save(f'{out}/rc-arms.npz', arms, (-1.6, -1.75, -2.4), (1.6, .7, -.8), s * .9)
    save(f'{out}/rc-claws.npz', claws, (-1.6, -2.0, -3.65), (1.6, -1.5, -3.4), s * .5)
    for q in ('glass', 'fire', 'wick', 'iron'): save(f'{out}/rc-l{q}.npz', lambda p: lantern(p, q), (-.42, -1.92, -2.76), (.42, -1.08, -1.45), s * .5)
    save(f'{out}/rc-tail.npz', lambda p: tail(p)[0], (.6, -1.7, -3.7), (2.9, 1.9, -2.4), s); save(f'{out}/rc-scarf.npz', scarf, (-1.4, -1.5, -2.2), (1.6, 1.5, -.4), s)
    save(f'{out}/rc-keys.npz', keys, (-3.1, -2.4, -3.7), (-.9, .3, -3.45), s * .55)
    d = np.load(f'{out}/rc-tail.npz'); c = d['v'][d['f']].mean(1); np.savez(f'{out}/rc-tail-u.npz', u=tail(c)[1])
