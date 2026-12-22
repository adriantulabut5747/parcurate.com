"""Real feathers for the raven: a few sculpted blades, laid one by one along the wings, the breast and the tail."""
import numpy as np
from sdf import *
from raven import breast, head, BOOK
UP = V(0, 0, 1)
def blade(L, W, seed=0, kind='flight', nt=164, nw=13):
    """One feather hanging down from the origin, its good side toward -y. The rows of points run along the barbs, so splits and frayed ends follow them."""
    r = np.random.default_rng(seed); u = np.linspace(-1, 1, 2 * nw + 1); s = np.sign(u) * np.abs(u)**1.25; t = np.linspace(0, 1, nt)**.92
    T, S = np.meshgrid(t, s, indexing='ij'); side = (S > 0).astype(int)
    if kind == 'flight': w = np.clip(T / .16, 0, 1)**.6 * (1 - np.clip((T - .70) / .30, 0, 1)**2.6)**.55; lean = np.where(S > 0, 1.0, .62); slant = .13
    elif kind == 'hackle': w = np.clip(T / .2, 0, 1)**.7 * (1 - np.clip((T - .3) / .7, 0, 1)**1.3); lean = 1; slant = .20
    else: w = np.clip(T / .22, 0, 1)**.6 * (1 - np.clip((T - .42) / .58, 0, 1)**2.4)**.6; lean = np.where(S > 0, 1, .9); slant = .20
    rough = np.repeat(r.normal(size=(nt // 3 + 1, 2)), 3, 0)[:nt]; fray = 1 + (.03 if kind == 'flight' else .055) * rough[:, [0, 1]][np.arange(nt)[:, None], side]      # barbs of uneven length
    for k in range({'flight': 3, 'cover': 2, 'hackle': 1}[kind]):                        # a vane splits here and there
        a, sd, w0, dp = r.uniform(.35, .9), r.integers(2), r.uniform(.006, .014), r.uniform(.35, .7); fray = fray * (1 - dp * np.exp(-((T - a) / w0)**2) * (side == sd))
    x = S * W * w * lean * np.where(np.abs(S) > .25, fray, 1); z = -L * (T + slant * np.abs(S) * w * (1 - .85 * T))
    z = -L * np.minimum(-z / L, 1 + .01 * np.abs(S))
    barb = np.cos((T * nt * .5) * np.pi) * (.0017 if kind == 'flight' else .0011) * np.clip(np.abs(S) * 4, 0, 1)
    shaft = np.exp(-(S / .085)**2) * .017 * (1.15 - T)
    y = .22 * W * S**2 * (2 if kind != 'flight' else 1.2) + {'flight': .10, 'cover': .10, 'hackle': .10}[kind] * L * T**2.2 - shaft * (L / 1.2)**.4 + barb + .01 * L * np.sin(T * 5 + seed) * S
    v = np.stack([x, y, z], -1).reshape(-1, 3); m = 2 * nw + 1; i = np.arange((nt - 1) * m).reshape(nt - 1, m)[:, :-1].ravel()
    f = np.concatenate([np.stack([i, i + 1, i + m], 1), np.stack([i + 1, i + m + 1, i + m], 1)])
    return v.astype(np.float32), f.astype(np.int32), np.stack([np.abs(S).ravel(), T.ravel()], 1).astype(np.float32)
KINDS = {'prim': (1.0, .125, 'flight', 4), 'cov': (1.0, .23, 'cover', 4), 'small': (1.0, .33, 'cover', 4), 'hack': (1.0, .16, 'hackle', 3)}

def frame(at, d, n, roll=0, L=1, wide=1):
    """4x4 matrix that puts a feather at a point, lying along d, its good side toward n."""
    d = d / np.linalg.norm(d); n = n - d * (n @ d); n = n / np.linalg.norm(n); x = np.cross(n, d)
    if roll: c, s = np.cos(roll), np.sin(roll); x, n = x * c + n * s, n * c - x * s
    M = np.eye(4); M[:3, 0] = x * L * wide; M[:3, 1] = -n * L; M[:3, 2] = -d * L; M[:3, 3] = at; return M

# the bones of the right wing: shoulder, elbow, wrist, last finger
BONE = np.array([(.72, .52, -1.02), (1.30, .70, -1.22), (1.68, .52, -.12), (2.10, .40, -.30)])
def along(u):
    k = np.array([0, .24, .62, 1.0]); return np.array([np.interp(u, k, BONE[:, i]) for i in range(3)])
def fan(u):
    """Which way the long feathers point at u: straight down along the arm, then spreading over the hand."""
    a = np.radians(np.interp(u, [0, .3, .62, .8, 1.0], [100, 97, 88, 72, 43])); return V(np.cos(a), -.06 - .10 * np.clip(u - .5, 0, 1), -np.sin(a))
def reach(u): return float(np.interp(u, [0, .24, .5, .62, .75, .9, 1.0], [1.00, 1.24, 1.52, 1.78, 1.94, 1.88, 1.56]))
def wing(rn):
    out = []; face = V(-.10, -1, .16)
    for i, u in enumerate(np.linspace(.03, 1, 25)):                                    # flight feathers
        out.append(('prim', frame(along(u) + V(0, .02 + .012 * (25 - i) * .8, 0), fan(u) + V(*rn.normal(0, .012, 3)), face, .20 + rn.normal(0, .03), reach(u) * rn.uniform(.98, 1.02), 1.12 / max(1, reach(u) * .85))))
    for row, (n, dn, ln, y, w, kind) in enumerate([(27, .02, .60, -.05, .95, 'cov'), (31, .02, .40, -.105, 1.0, 'cov'), (35, .0, .27, -.145, 1.0, 'small'), (37, -.03, .20, -.165, 1.05, 'small'), (37, -.075, .17, -.150, 1.05, 'small')]):
        for i in range(n):
            u = np.clip((i + .5 * (row % 2)) / (n - 1), 0, 1); d = fan(u) + V(0, .02, 0); L = ln * (.72 + .28 * reach(u) / 1.5) * rn.uniform(.93, 1.07)
            p = along(u) + V(0, y + rn.uniform(-.006, .006), 0) + d * dn * 2; tilt = V(0, 0, 0) if row < 3 else V(0, 0, .5 * (row - 2))
            out.append((kind, frame(p, d + V(*rn.normal(0, .035, 3)), face + tilt, .10 + rn.normal(0, .06), L, w)))
    for i, u in enumerate(np.linspace(0, 1, 30)):                                      # the leading edge folds over the bone
        out.append(('small', frame(along(u) + V(0, .02, .115), fan(u) * .55 + V(0, -.9, .1), V(0, -.3, 1), rn.normal(0, .08), .19 * rn.uniform(.9, 1.1), 1.05)))
    return out
def bones(p):
    d = None
    for a, b, r0, r1 in zip(BONE[:-1], BONE[1:], (.17, .13, .085), (.13, .085, .04)): c = cap(p, tuple(a), tuple(b), r0, r1); d = c if d is None else su(d, c, .06)
    return d
def surface(az, z, f=breast, axis=(0, .3)):
    """Where a ray from the middle of the bird leaves its skin, and which way the skin faces there."""
    d = V(np.sin(az), -np.cos(az), 0); s = np.linspace(.1, 1.5, 141); q = np.array([(axis[0], axis[1], z)]) + s[:, None] * d; v = f(q); k = np.nonzero(v < 0)[0]
    if not len(k): return None
    p = q[k[-1]]; e = .02; g = np.array([f((p + e * a)[None])[0] - f((p - e * a)[None])[0] for a in np.eye(3)]); return p, g / np.linalg.norm(g)
def breast_feathers(rn):
    out = []; rows = np.arange(-2.26, -.60, .080)
    for r, z in enumerate(rows):
        n = 23
        for i in range(n):
            az = np.radians(-118 + 236 * (i + .5 * (r % 2)) / (n - 1)) + rn.normal(0, .02); h = surface(az, z + rn.normal(0, .012))
            if h is None: continue
            p, nn = h; d = -UP + nn * (nn @ UP); d = d / np.linalg.norm(d) if np.linalg.norm(d) > .2 else V(0, -.4, -1)
            top = np.clip((z + 1.35) / .5, 0, 1); L = (.36 + .06 * top) * rn.uniform(.9, 1.1); d = d + nn * (.17 + .07 * rn.random()) + V(rn.normal(0, .05), 0, 0)
            out.append(('hack' if top > .6 else 'cov', frame(p - nn * .005, d, nn, rn.normal(0, .10), L, 1.35 if top > .6 else 1.02)))
    return out
def crown(seed=9):
    """The feathers of the head: small and swept back from the bill, long and ragged on the throat, a few bristles over the nostrils. In the head's own space."""
    rn = np.random.default_rng(seed); c = V(0, .02, .10); n = 1900; k = np.arange(n) + .5; ph = np.arccos(1 - 2 * k / n); th = np.pi * (1 + 5**.5) * k
    D = np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1).astype(np.float32); s = np.linspace(.2, 1.1, 91).astype(np.float32); vol = head(c + s[None, :, None] * D[:, None])
    hit = np.array([np.nonzero(v < 0)[0][-1] if (v < 0).any() else 0 for v in vol]); P = c + s[hit][:, None] * D; e = .025; G = np.stack([head(P + e * a) - head(P - e * a) for a in np.eye(3, dtype=np.float32)], 1); G /= np.linalg.norm(G, axis=1, keepdims=True); out = []
    for p, g in zip(P, G):
        x, y, z = abs(p[0]), p[1], p[2]; eye = np.linalg.norm((V(x, y, z) - V(.345, -.46, .205)) / V(1, 1, .86))
        if y > .45 or eye < .175 or (x < .23 and y < -.58 and z < .30) or (z < .34 and z > .02 and g[2] < -.35 and y < -.2): continue
        if z > -.12:                                                                 # crown, brow and cheeks
            d = V(p[0] * .55, 1, -.10 - .5 * np.clip(.35 - z, 0, 1)); L = .17 + .11 * np.clip((y + .5) / .7, 0, 1); kind, lift, w = 'small', .15, .78
            if g[1] < -.45: L, lift = .12, .22; d[2] += .3                         # standing up a little on the brow
        else: d = V(p[0] * .3, -.10, -1); L = rn.uniform(.24, .34); kind, lift, w = 'hack', .14, 1.9
        d = V(*d); d = d - g * (d @ g); m = np.linalg.norm(d)
        if m < .15 or min(np.linalg.norm((V(abs(q[0]), q[1], q[2]) - V(.345, -.50, .205)) / V(1, 1.3, .9)) for q in (p + d / m * L * f for f in (.35, .7, 1))) < .15: continue      # none across the eye
        out.append((kind, frame(p + g * .004, d / m + g * (lift + .05 * rn.random()) + rn.normal(0, .05, 3), g, rn.normal(0, .1), L * rn.uniform(.9, 1.12), w)))
    for i in range(34):                                                                # bristles lying along the top of the bill
        x = rn.uniform(-.21, .21); out.append(('hack', frame(V(x, -.57 - .05 * rn.random(), .352 - 2.4 * x * x), V(x * .5, -1, -.16 - abs(x) * .5) + rn.normal(0, .05, 3), V(x * 2.6, -.1, 1), 0, rn.uniform(.20, .33), .8)))
    return out
def tail(rn):
    return [('prim', frame(V(.075 * k, .98 + .012 * abs(k), -1.75), V(.055 * k, .10, -1), V(0, -1, .1), .1 * np.sign(k), 1.18 - .025 * abs(k), 1.15)) for k in (-5, 5, -4, 4, -3, 3, -2, 2, -1, 1, 0)]
def lay(seed=4):
    """Every feather on the bird as (kind, matrix). The left wing is the right one in a mirror."""
    rn = np.random.default_rng(seed); w = wing(rn); mir = np.diag([-1., 1, 1, 1]); return w + [(k, mir @ m) for k, m in w] + breast_feathers(rn) + tail(rn)
