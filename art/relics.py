"""One relic per category, each standing in its own niche.
python3 relics.py mesh <dir> <step> [names]   |   python3 relics.py render <dir> <out> W H samples [names]"""
import sys, os
import numpy as np
from sdf import *
mn = np.minimum; mx = np.maximum
def many(*d):
    o = d[0]
    for x in d[1:]: o = mn(o, x)
    return o
def path(p, pts, r, k=0):                       # a tube through points; r may be a list
    d = 9; n = len(pts); r = r if hasattr(r, '__len__') else [r] * n
    for i in range(n - 1):
        c = cap(p, pts[i], pts[i + 1], r[i], r[i + 1]); d = c if i == 0 else (su(d, c, k) if k else mn(d, c))
    return d
def curve(f, a, b, n): return [f(t) for t in np.linspace(a, b, n)]
def ribbon(p, pts, half, th):                   # flat band: a line in x and z, given width in y
    q = p.copy(); y = q[..., 1].copy(); q[..., 1] = 0; d = 9
    for a, b in zip(pts, pts[1:]): d = mn(d, cap(q, (a[0], 0, a[1]), (b[0], 0, b[1]), th))
    return mx(d, np.abs(y) - half)
def lathe(p, prof, c=(0, 0)):                   # solid turned from (radius, height) points
    r = np.sqrt((p[..., 0] - c[0])**2 + (p[..., 1] - c[1])**2); z = p[..., 2]; d = np.full(r.shape, 1e9, np.float32); s = np.ones(r.shape, np.float32)
    P = [(0, prof[0][1])] + list(prof) + [(0, prof[-1][1])]; n = len(P); j = n - 1
    for i in range(n):
        ex, ey = P[j][0] - P[i][0], P[j][1] - P[i][1]; wx, wy = r - P[i][0], z - P[i][1]; t = np.clip((wx * ex + wy * ey) / max(ex * ex + ey * ey, 1e-9), 0, 1)
        d = mn(d, (wx - ex * t)**2 + (wy - ey * t)**2); c1, c2, c3 = z >= P[i][1], z < P[j][1], ex * wy > ey * wx
        s = np.where((c1 & c2 & c3) | (~c1 & ~c2 & ~c3), -s, s); j = i
    return s * np.sqrt(d)

# ---- ai: an orb with a fire in it, gripped by a claw
def orb_stand(p):
    d = many(cyl(p, (0, 0, .05), .40, .05, e=.02), cyl(p, (0, 0, .13), .31, .05, e=.02)); d = su(d, cyl(p, (0, 0, .24), .13, .12, e=.02), .10)
    a = np.arctan2(p[..., 1], p[..., 0]); r = np.sqrt(p[..., 0]**2 + p[..., 1]**2); k = np.pi * 2 / 5; b = (a + np.pi / 2 + k / 2) % k - k / 2
    q = np.stack([r * np.cos(b), r * np.sin(b), p[..., 2]], -1)
    t = path(q, [(.06, 0, .30), (.30, 0, .36), (.445, 0, .60), (.42, 0, .90), (.27, 0, 1.13)], [.085, .075, .062, .050, .012], .07)
    for x, z in ((.31, .37), (.45, .62), (.42, .88)): t = su(t, sph(q, (x, 0, z), .075), .03)
    return su(d, t, .06)
def orb(p): return sph(p, (0, 0, .80), .365)
def orb_fire(p):
    q = p - V(0, 0, .80); n = noise(p, 5.5, 4) * .30 + noise(p, 12, 5) * .12; return ln(q) - .20 + n
# ---- movies: a reel, with the film running off it
C = (0, 0, .74)
def reel(p):
    d = mn(cyl(p, (0, -.10, .74), .54, .022, 1, .012), cyl(p, (0, .10, .74), .54, .022, 1, .012)); x, z = p[..., 0], p[..., 2] - .74
    a = np.arctan2(z, x) + .35; k = np.pi * 2 / 5; b = (a + k / 2) % k - k / 2; r = np.hypot(x, z); d = ss(d, np.hypot(r * np.cos(b) - .315, r * np.sin(b)) - .118, .02)
    d = mn(d, cyl(p, (0, 0, .74), .13, .15, 1, .02)); d = ss(d, cyl(p, (0, 0, .74), .045, .3, 1), .01); d = mn(d, tor(p, (0, -.115, .74), .525, .020, 1))
    for i in range(5):
        t = i * k - .35 + k / 2; d = mn(d, sph(p, (.44 * np.cos(t), -.125, .74 + .44 * np.sin(t)), .024))
    return d
def film(p):
    r = np.hypot(p[..., 0], p[..., 2] - .74); return mx(np.abs(r - .30) - .15 + .004 * np.sin(r * 300), np.abs(p[..., 1]) - .072)
S1 = [(.45, .74), (.47, .50), (.52, .28), (.50, .10), (.38, .035), (.22, .05), (.06, .13), (-.10, .15), (-.26, .08), (-.42, .035), (-.58, .06)]
def strip(p):
    d = ribbon(p, S1, .085, .009); s = np.minimum.reduce([np.hypot(p[..., 0] - x, p[..., 2] - z) for x, z in S1]); u = p[..., 0] * 1.0 + p[..., 2]
    hole = mx(np.abs(((u * 22) % 1) - .5) / 22 - .012, np.abs(np.abs(p[..., 1]) - .066) - .010); return mx(d, -hole)
# ---- anime: a fox mask on a stand
def fox(p):
    m = mirror(p); x, y, z = m[..., 0], m[..., 1], m[..., 2]; d = ell(m, (0, .10, .86), (.40, .30, .40)); d = su(d, ell(m, (.17, -.02, .74), (.20, .20, .17)), .12)
    d = su(d, path(m, [(0, -.06, .74), (0, -.40, .585)], [.15, .058], .1), .14); d = su(d, ell(m, (0, -.05, .52), (.16, .17, .13)), .12); d = su(d, cap(m, (.12, -.13, 1.03), (.27, -.08, 1.05), .045, .03), .06)
    ear = capf(m, (.22, .08, 1.10), (.345, .10, 1.50), .165, .012, .42, 1); d = su(d, ear, .07); d = ss(d, capf(m, (.235, .00, 1.15), (.335, .03, 1.40), .085, .008, .6, 1), .03)
    ex = rot(m, 1, -24, (.19, 0, .90)); d = ss(d, ell(ex, (.19, -.20, .90), (.115, .30, .030)), .025); d = ss(d, cap(m, (0, -.40, .525), (.16, -.20, .575), .014, .008), .015)
    d = su(d, ell(m, (0, -.45, .62), (.042, .03, .03)), .01); return mx(d, y - .10)
def fox_mark(m):                                # where the red paint goes, by face centre
    x, y, z = np.abs(m[:, 0]), m[:, 1], m[:, 2]; i = np.zeros(len(m), int)
    c = np.cos(np.radians(-24)); s = np.sin(np.radians(-24)); u = (x - .19) * c - (z - .90) * s; w = (x - .19) * s + (z - .90) * c
    i[(np.hypot(u / .165, w / .060) < 1) & (y < .05)] = 1; i[(np.abs(x - .30 - .06 * np.sin((z - .60) * 9)) < .017) & (z < .76) & (z > .56)] = 1; i[(np.abs(x - .235 - .05 * np.sin((z - .55) * 9)) < .015) & (z < .70) & (z > .55)] = 1
    i[(z > 1.13) & (y < .06) & (np.abs(x - .235 - (z - 1.15) * .4) < .075 * (1.44 - z) / .3) & (z < 1.44)] = 1; i[(x < .030 * (1 - np.abs(z - 1.10) / .13)) & (y < 0)] = 1; i[(y < -.415) & (z > .585)] = 1; return i
def fox_stand(p): return many(cyl(p, (0, .16, .035), .30, .035, e=.015), cap(p, (0, .18, .05), (0, .18, .95), .035), cap(p, (-.20, .16, .98), (.20, .16, .98), .03))
def fox_cord(p):
    m = mirror(p); d = path(m, [(.385, .10, .86), (.47, .06, .70), (.455, .04, .52)], .016, .02); d = mn(d, sph(m, (.455, .04, .50), .042)); a = np.arctan2(p[..., 1] - .04, m[..., 0] - .455)
    return mn(d, cap(m, (.455, .04, .47), (.462, .03, .20), .030, .052) - .006 * np.sin(a * 9))
# ---- asian drama: a paper lantern on a hook
def lan_paper(p):
    q = p - V(0, -.05, .73); r = np.hypot(q[..., 0], q[..., 1]); z = q[..., 2]; d = ell(np.stack([r, z * 0, z], -1), (0, 0, 0), (.37, 9, .345)); return mx(d + .010 * np.cos(z * 58), np.abs(z) - .295)
def lan_iron(p):
    d = 9
    for z in (.425, 1.035): d = mn(d, cyl(p, (0, -.05, z), .205, .030, e=.012))
    d = many(d, tor(p, (0, -.05, 1.12), .055, .012, 1), cyl(p, (0, .22, .035), .33, .035, e=.015)); d = mn(d, path(p, [(.40, .26, .05), (.44, .26, .60), (.42, .24, 1.12), (.32, .16, 1.32), (.14, .02, 1.37), (.01, -.05, 1.28), (0, -.05, 1.18)], [.040, .034, .030, .027, .024, .020, .014], .06)); return mn(d, cyl(p, (.40, .26, .05), .07, .05, e=.02))
def lan_tassel(p):
    a = np.arctan2(p[..., 1] + .05, p[..., 0]); d = many(cap(p, (0, -.05, .40), (0, -.05, .30), .010), sph(p, (0, -.05, .30), .036)); return mn(d, cap(p, (0, -.05, .27), (0, -.05, .09), .026, .050) - .006 * np.sin(a * 9))
# ---- manga: books, an ink pot and a brush
BK = [(.0, 0, .115, 7, .43, .33), (.02, .0, .10, -6, .40, .31), (-.02, 0, .085, 11, .39, .30)]
def bk(p, part):
    z = 0; d = 9
    for x, y, h, a, w, l in BK:
        q = rot(p, 2, a) - V(x, y, 0)
        if part == 'cover':
            c = many(box(q, (0, 0, z + .014), (w, l, .016), .008), box(q, (0, 0, z + 2 * h - .014), (w, l, .016), .008), box(q, (0, -l + .012, z + h), (w, .022, h), .014)); s = ss(c, mx(np.abs(np.abs(q[..., 0]) - w * .72) - .012, q[..., 1] + l - .006), .006); d = mn(d, s)
        else: d = mn(d, box(q, (0, .02, z + h), (w - .025, l - .03, h - .018), .004) + .004 * np.sin(q[..., 2] * 230))
        z += 2 * h + .003
    return d
ZT = .609
def inkpot(p): q = p - V(-.13, -.04, ZT); return ss(lathe(q, [(.12, 0), (.165, .05), (.165, .13), (.12, .20), (.085, .22), (.105, .25)]), lathe(q, [(.085, .19), (.07, .30)]), .01)
def brush(p): return many(path(p, [(-.12, -.03, ZT + .12), (.13, .05, ZT + .74)], [.020, .026]), sph(p, (.135, .052, ZT + .755), .034))
def page_flap(p):                               # one book open and leaning at the front
    q = rot(p - V(.33, -.33, .0), 2, -18); q = rot(q, 0, 16); m = q.copy(); m[..., 0] = np.abs(m[..., 0]); m = rot(m, 2, -16); return mn(box(m, (.17, .0, .27), (.17, .016, .25), .008), box(m, (.165, -.022, .27), (.155, .014, .235), .006))
# ---- gaming: a stone gamepad
def pad(p):
    q = rot(p, 0, -16, (0, 0, .60)); m = mirror(q); d = box(m, (0, 0, .72), (.44, .10, .20), .10); d = su(d, path(m, [(.40, 0, .72), (.50, -.01, .50), (.46, -.03, .26)], [.185, .150, .095], .1), .10); d = su(d, box(m, (.33, .05, .925), (.13, .07, .035), .03), .03)
    d = ss(d, cyl(m, (.185, -.14, .565), .115, .06, 1), .02); d = ss(d, cyl(q, (-.33, -.15, .755), .150, .055, 1), .02); d = ss(d, cyl(q, (.33, -.15, .755), .160, .055, 1), .02); return ss(d, box(q, (0, -.12, .80), (.10, .03, .035), .02), .012)
def pad_iron(p):
    q = rot(p, 0, -16, (0, 0, .60)); m = mirror(q); d = su(cyl(m, (.185, -.13, .565), .050, .08, 1), ss(cyl(m, (.185, -.205, .565), .088, .024, 1, .015), sph(m, (.185, -.36, .565), .15), .01), .02)
    d = mn(d, mn(box(q, (-.33, -.125, .755), (.112, .035, .038), .012), box(q, (-.33, -.125, .755), (.038, .035, .112), .012))); return mn(d, path(p, [(-.24, .30, .02), (-.20, .16, .22), (.20, .16, .22), (.24, .30, .02)], .03, .04))
def pad_btn(p, hot):
    q = rot(p, 0, -16, (0, 0, .60)); P = [(0, .085), (.085, 0), (0, -.085), (-.085, 0)]; P = P[1:2] if hot else P[:1] + P[2:]; return many(*[cyl(q, (.33 + a, -.115, .755 + b), .038, .040, 1, .012) for a, b in P])
# ---- web games: an arcade stick and a chess king
def stick(p, k):
    q = rot(p - V(-.20, .02, 0), 2, 17); d = 9
    if k == 'base':
        d = box(q, (0, 0, .125), (.350, .270, .085), .035); d = ss(d, box(q, (0, 0, .213), (.300, .220, .012), .008), .01); d = np.maximum(d, -(np.abs(q[..., 2] - .075) - .006) - .012 * (d < -.014))
        for sx in (-1, 1):
            for sy in (-1, 1): d = su(d, cyl(q, (sx * .27, sy * .19, .02), .045, .022, 2, .008), .012)
        return d + .004 * noise(p, 6, 2)
    if k == 'iron':
        d = su(ell(q, (-.13, .0, .205), (.115, .115, .045)), cap(q, (-.13, 0, .20), (-.095, .0, .52), .027), .03)
        for x, y in BTN: d = mn(d, tor(q, (x, y, .212), .064, .013))
        for sx in (-1, 1):
            for sy in (-1, 1): d = mn(d, ell(q, (sx * .318, sy * .238, .208), (.016, .016, .010)))
        return d
    if k == 'ball': return sph(q, (-.088, 0, .585), .108)
    for x, y in BTN: d = mn(d, ell(q, (x, y, .212), (.055, .055, .036)))
    return d
BTN = ((.075, -.085), (.205, -.020), (.105, .075), (.235, .135))
def king(p):
    q = p - V(.36, -.12, 0); d = lathe(q, [(.20, 0), (.215, .05), (.19, .10), (.15, .13), (.145, .17), (.095, .26), (.072, .44), (.072, .60), (.12, .635), (.12, .665), (.085, .685), (.085, .70), (.125, .88), (.130, .90), (.08, .935), (.03, .955)]); return many(su(d, box(q, (0, 0, 1.01), (.024, .022, .075), .008), .02), box(q, (0, 0, 1.025), (.062, .022, .024), .008))
# ---- music: a gramophone
def gr_box(p): return many(box(p, (0, .05, .15), (.44, .36, .11), .02), box(p, (0, .05, .035), (.48, .40, .035), .02), box(p, (0, .05, .275), (.46, .38, .022), .012)) + .0
def gr_disc(p): r = np.hypot(p[..., 0] + .05, p[..., 1] + .02); return mx(r - .31, np.abs(p[..., 2] - .325) - .010) + .0025 * np.sin(r * 230)
def gr_horn(p):
    A = V(.30, .22, .62); B_ = V(-.16, -.20, 1.06); ax = (B_ - A) / np.linalg.norm(B_ - A); q = p - A; t = q @ ax; L_ = float(np.linalg.norm(B_ - A)); r = ln(q - t[..., None] * ax); u = np.clip(t / L_, 0, 1); e1 = np.cross(ax, V(0, 0, 1)); e1 /= np.linalg.norm(e1); e2 = np.cross(ax, e1); th = np.arctan2(q @ e2, q @ e1)
    R = .045 + .11 * u + .27 * u**4.5; R = R * (1 + .045 * u**2 * np.cos(th * 9)); d = (np.abs(r - R) - .012) * .55; d = mx(d, mx(-t, t - L_)); d = mn(d, path(p, [(.30, .22, .62), (.36, .25, .50), (.36, .22, .38)], [.045, .042, .040], .04)); return d
def gr_iron(p): return many(cyl(p, (.36, .22, .33), .055, .06, e=.01), path(p, [(.36, .20, .40), (.24, .02, .40), (.10, -.10, .375)], [.022, .020, .026], .02), cyl(p, (.09, -.11, .355), .036, .016), cyl(p, (-.05, -.02, .345), .024, .02), path(p, [(.46, .05, .16), (.555, .05, .16), (.555, .05, .06), (.60, .05, .06)], .017))
# ---- coding: an old terminal
def crt(p):
    q = rot(p, 0, -5, (0, 0, .3)); d = box(q, (0, .10, .76), (.45, .33, .36), .06); d = su(d, box(q, (0, .30, .74), (.32, .28, .26), .08), .08); d = ss(d, box(q, (0, -.27, .80), (.355, .09, .265), .07), .02); d = ss(d, many(*[box(q, (x, -.24, .455), (.006, .06, .018)) for x in np.arange(-.36, -.10, .035)]), .004)
    return many(d, su(cyl(p, (0, .12, .36), .16, .07, e=.02), box(p, (0, .12, .275), (.34, .28, .035), .02), .05))
GL = ((0, 1.0, .80), (1.45, 1.238, 1.25))
def crt_glass(p): q = rot(p, 0, -5, (0, 0, .3)); return mx(ell(q, *GL), box(q, (0, -.20, .80), (.352, .08, .262), .07))
def crt_text(p):                                # lines of code, words of different lengths, and a cursor
    q = rot(p, 0, -5, (0, 0, .3)); d = 9; T = [(0, (3, 5)), (1, (2, 4, 3)), (1, (6, 2)), (2, (3, 3, 2)), (1, (2,)), (0, (4, 1))]
    for i, (dent, words) in enumerate(T):
        x = -.285 + dent * .055; z = .985 - i * .072
        for w in words:
            for c in range(w): d = mn(d, box(q, (x + .012, -.24, z), (.0105, .1, .0165 if c % 3 else .0205), .003)); x += .030
            x += .024
    d = mn(d, box(q, (-.265, -.24, .558), (.020, .1, .024), .003)); return mx(d, np.abs(ell(q, *GL) - .003) - .006)
def crt_keys(p):
    q = rot(p, 0, 7, (0, -.42, .05)); d = box(q, (0, -.43, .05), (.42, .14, .035), .02); k = q - V(0, -.43, .098); c = V(.072, .072, 0); i = np.round(k[..., :2] / c[:2]); i[..., 0] = np.clip(i[..., 0], -5, 5); i[..., 1] = np.clip(i[..., 1], -1, 1); e = k.copy(); e[..., :2] -= i * c[:2]; return mn(d, box(e, (0, 0, 0), (.029, .029, .022), .009))
# ---- torrenting: a horseshoe magnet with filings
def mag(p, tips):
    q = rot(p, 1, 9, (0, 0, .5)); x, y, z = q[..., 0], q[..., 1], q[..., 2]; r = np.where(z < .56, np.hypot(x, z - .56), np.abs(x)); d = np.stack([np.abs(r - .32) - .105, np.abs(y) - .105], -1) + .02
    d = mn(d.max(-1), 0) + ln(mx(d, 0)) - .02; d = mx(d, z - 1.10); return mx(d, .875 - z) if tips else mx(d, z - .870)
def filings(p):
    rn = np.random.default_rng(8); d = 9
    for sx in (-1, 1):
        for i in range(46):
            a, b = rn.uniform(-.095, .095), rn.uniform(-.095, .095); n = V(a * 4 + rn.normal(0, .25) - sx * .35, b * 4 + rn.normal(0, .25), 1); n /= np.linalg.norm(n); o = V(sx * .32 + a, b, 1.095); l = rn.uniform(.05, .14); d = mn(d, cap(p_mag(p), o, o + n * l, .010, .004))
    for i in range(34): x, y, t = rn.uniform(-.55, .55), rn.uniform(-.42, .10), rn.uniform(0, 3.1); d = mn(d, cap(p, (x, y, .012), (x + .05 * np.cos(t), y + .05 * np.sin(t), .014), .009, .005))
    return d
def p_mag(p): return rot(p, 1, 9, (0, 0, .5))
def mag_base(p): return ss(box(p, (0, .02, .06), (.30, .20, .06), .025), cyl(rot(p, 1, 9, (0, 0, .5)), (0, 0, .56), .425, .4, 1), .01)
# ---- fun: a spinning top and two dice
def top_at(p): return rot(p, 1, -17, (-.16, 0, 0))
def top_wood(p): q = top_at(p) - V(-.16, .02, .0); return lathe(q, [(.012, .06), (.10, .17), (.27, .36), (.36, .48), (.365, .54), (.30, .60), (.17, .63), (.11, .70), (.075, .74)])
def top_band(p): q = top_at(p) - V(-.16, .02, .0); r = np.hypot(q[..., 0], q[..., 1]); return many(tor(q, (0, 0, .51), .355, .030), tor(q, (0, 0, .645), .150, .014), tor(q, (0, 0, .255), .175, .016))
def top_iron(p): q = top_at(p) - V(-.16, .02, .0); return lathe(q, [(.004, .0), (.026, .06), (.02, .10)]) if False else many(cap(q, (0, 0, .012), (0, 0, .10), .006, .026), cap(q, (0, 0, .72), (0, 0, .96), .030, .026), sph(q, (0, 0, .985), .046))
DICE = [((.30, -.20, .135), 24, 0), ((.40, .12, .135), -28, 1)]
def dice(p, pips):
    d = 9
    for c, a, f in DICE:
        q = rot(p - V(*c), 2, a); b = box(q, (0, 0, 0), (.13, .13, .13), .035); g = .062; P = []
        for ax, s, n in ((1, -1, 5 if not f else 3), (2, 1, 6 if not f else 2), (0, 1, 4), (0, -1, 1 if f else 3)):
            L_ = {1: [(0, 0)], 2: [(-g, -g), (g, g)], 3: [(-g, -g), (0, 0), (g, g)], 4: [(-g, -g), (g, g), (-g, g), (g, -g)], 5: [(-g, -g), (g, g), (-g, g), (g, -g), (0, 0)], 6: [(-g, -g), (g, g), (-g, g), (g, -g), (0, -g), (0, g)]}[n]
            for u, w in L_: v = [0, 0, 0]; o = [k for k in range(3) if k != ax]; v[ax] = s * .13; v[o[0]] = u; v[o[1]] = w; P.append(sph(q, v, .021))
        pp = many(*P); d = mn(d, mx(pp, b + .004) if pips else ss(b, pp, .004))
    return d

# ---- everything: a master key and candles
def m_key(p):
    q = rot(rot(p, 1, 13, (0, 0, 0)), 0, 9, (0, 0, 0)) - V(-.10, .10, .0); x, y, z = np.abs(q[..., 0]), np.abs(q[..., 1]), np.abs(q[..., 2] - 1.10); o = mx(mx(x, z), (x + z) * .7071)
    ring = np.stack([np.abs(o - .215) - .050, y - .050], -1) + .015; d = mn(ring.max(-1), 0) + ln(mx(ring, 0)) - .015
    d = su(d, cap(q, (0, 0, .92), (0, 0, .10), .052, .046), .03); 
    for h, r in ((.84, .080), (.77, .066), (.20, .060)): d = su(d, cyl(q, (0, 0, h), r, .020, e=.01), .015)
    b = box(q, (.17, 0, .25), (.13, .026, .115), .008); b = ss(b, box(q, (.23, 0, .25), (.09, .1, .020)), .004); b = ss(b, box(q, (.12, 0, .345), (.022, .1, .05)), .004); b = ss(b, box(q, (.20, 0, .155), (.022, .1, .04)), .004); return mn(d, b)
CN = [(.40, .04, .70, .105), (.24, -.27, .30, .115), (-.43, -.20, .44, .110)]
def candles(p):
    d = 9
    for i, (x, y, h, r) in enumerate(CN):
        q = p - V(x, y, 0); a = np.arctan2(q[..., 1], q[..., 0]); w = noise(np.stack([a * 1.9 + i * 5, q[..., 2] * .8, a * 0], -1), 1.6, i); c = cyl(q, (0, 0, h / 2), r, h / 2, e=.03) - .012 * w; c = ss(c, sph(q, (0, 0, h + .05), .085), .03)
        for k in range(5): t = k * 1.31 + i * 2.1; l = .10 + .22 * ((k * 7 + i * 3) % 5) / 5; c = su(c, cap(q, (r * np.cos(t), r * np.sin(t), h - .03), (r * 1.02 * np.cos(t), r * 1.02 * np.sin(t), h - l * h), .020, .027), .03)
        d = mn(d, su(c, cyl(q, (0, 0, .015), r * 1.45, .012, e=.01), .05))
    return d
def wicks(p): return many(*[cap(p, (x, y, h - .04), (x + .006, y, h + .045), .008) for x, y, h, r in CN])
def flames(p):
    d = 9
    for x, y, h, r in CN: q = (p - V(x + .006, y, h + .10)) * V(1, 1, .5); t = np.clip((p[..., 2] - h - .10) / .14, -1, 1); d = mn(d, ln(q) - .036 * (1 - .75 * mx(t, 0)))
    return d

B1 = ((-.64, -.62, -.01), (.64, .62, 1.55))
def rn_(*a): return a
RELICS = {                                       # name: [(part, function, material)], then where its own light sits
    'ai': [('stand', orb_stand, 'iron'), ('glass', orb, 'glass'), ('fire', orb_fire, 'ember')],
    'movies': [('reel', reel, 'iron'), ('film', film, 'horn'), ('strip', strip, 'film')],
    'anime': [('fox', fox, 'bone'), ('stand', fox_stand, 'iron'), ('cord', fox_cord, 'cloth')],
    'asiandrama': [('paper', lan_paper, 'lantern'), ('iron', lan_iron, 'iron'), ('tassel', lan_tassel, 'cloth')],
    'manga': [('cover', lambda p: bk(p, 'cover'), 'cover'), ('page', lambda p: bk(p, 'page'), 'page'), ('pot', inkpot, 'iron'), ('brush', brush, 'wood'), ('open', page_flap, 'page')],
    'gaming': [('pad', pad, 'stone'), ('iron', pad_iron, 'iron'), ('btn', lambda p: pad_btn(p, 0), 'bone'), ('hot', lambda p: pad_btn(p, 1), 'hot')],
    'webgaming': [('base', lambda p: stick(p, 'base'), 'stone'), ('iron', lambda p: stick(p, 'iron'), 'iron'), ('ball', lambda p: stick(p, 'ball'), 'red'), ('btn', lambda p: stick(p, 'btn'), 'bone'), ('king', king, 'bone')],
    'music': [('box', gr_box, 'wood'), ('disc', gr_disc, 'horn'), ('horn', gr_horn, 'brass'), ('iron', gr_iron, 'iron')],
    'parcode': [('crt', crt, 'stone'), ('glass', crt_glass, 'screen'), ('text', crt_text, 'type'), ('keys', crt_keys, 'stone')],
    'torrenting': [('mag', lambda p: mag(p, 0), 'red'), ('tips', lambda p: mag(p, 1), 'steel'), ('fil', filings, 'steel'), ('base', mag_base, 'stone')],
    'fun': [('wood', top_wood, 'red'), ('band', top_band, 'brass'), ('iron', top_iron, 'iron'), ('dice', lambda p: dice(p, 0), 'bone'), ('pips', lambda p: dice(p, 1), 'horn')],
    'all': [('key', m_key, 'iron'), ('wax', candles, 'wax'), ('wick', wicks, 'horn'), ('flame', flames, 'flame')],
}
FINE = {('parcode', 'text'), ('movies', 'strip'), ('torrenting', 'fil'), ('fun', 'pips'), ('music', 'disc'), ('music', 'horn'), ('asiandrama', 'tassel'), ('fun', 'band'), ('all', 'flame'), ('all', 'wick')}
MARK = {('anime', 'fox'): (fox_mark, ['cloth'])}

def materials():
    from rig import stone, metal, plain, glow
    m = dict(iron=metal('iron', (.075, .068, .064), .36, 1, (.38, .30, .24)), brass=metal('brass', (.34, .19, .07), .30, 1, (.70, .47, .22)), steel=metal('steel', (.30, .29, .28), .32, 1, (.62, .58, .52)),
        horn=stone('horn', (.012, .011, .012), (.12, .10, .09), (.14, .30), 4, .10, 0, 0), film=plain('film', (.055, .020, .012), .22), bone=stone('bone', (.34, .30, .24), (.66, .59, .48), (.30, .5), 3, .18, .0, 0),
        cloth=stone('cloth', (.12, .012, .010), (.42, .075, .05), (.55, .85), 3, .2, 0, 0, 60), red=stone('red', (.16, .012, .010), (.50, .085, .055), (.26, .48), 3, .16, .05, .5), cover=stone('cover', (.075, .012, .010), (.34, .10, .06), (.40, .7), 2.4, .4, .12, 0),
        page=plain('page', (.50, .41, .29), .8), wood=stone('wood', (.050, .022, .012), (.26, .13, .07), (.28, .5), 2.2, .2, .1, 0), stone=stone('st', (.050, .048, .050), (.30, .285, .265), (.34, .62), 3, .3, .12),
        glass=plain('glass', (1, .80, .62), .03, trans=1), ember=glow('ember', (1, .24, .035), 9), hot=glow('hot', (1, .12, .03), 5), type=glow('type', (1, .26, .06), 7), screen=plain('screen', (.020, .008, .006), .10, coat=.6), wax=plain('wax', (.62, .47, .27), .42), flame=glow('flame', (1, .42, .10), 14), lantern=plain('lantern', (.40, .10, .04), .7))
    from rig import bsdf
    b = bsdf(m['lantern']); nt = m['lantern'].node_tree; L = nt.links.new; tc = nt.nodes.new('ShaderNodeTexCoord'); g = nt.nodes.new('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'], g.inputs[0]); r = nt.nodes.new('ShaderNodeValToRGB'); mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value = .42; mr.inputs[2].default_value = 1.05; L(g.outputs[2], mr.inputs[0]); e = r.color_ramp.elements
    e[0].color = (.55, .07, .02, 1); e[1].color = (.28, .02, .008, 1); k = e.new(.42); k.color = (1, .30, .07, 1); L(mr.outputs[0], r.inputs[0]); L(r.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .85
    return m

def shift(m, by):                              # every niche gets its own cracks
    nt = m.node_tree
    for g in [x for x in nt.nodes if x.type in ('TEX_COORD', 'NEW_GEOMETRY')]:
        for name in ('Object', 'Position'):
            o = g.outputs.get(name); to = [l.to_socket for l in o.links] if o else []
            if not to: continue
            a = nt.nodes.new('ShaderNodeVectorMath'); a.inputs[1].default_value = by; nt.links.new(o, a.inputs[0])
            for t in to: nt.links.new(a.outputs[0], t)
def do_mesh(out, step, names):
    os.makedirs(out, exist_ok=True)
    for n in names:
        for part, f, _ in RELICS[n]: save(f'{out}/{n}-{part}.npz', f, *B1, step * (.55 if (n, part) in FINE else 1))
def do_render(src, out, W, H, sm, names, niches='/home/user/work/out/mesh/'):
    import bpy, math, time; from rig import reset, load, area, point, camera, render, stone, EMBER, MOON
    os.makedirs(out, exist_ok=True)
    for i, n in enumerate(names):
        t = time.time(); s = reset(W, H, sm, False, .15); mt = materials(); wall = stone('wall', (.030, .029, .030), (.17, .16, .15), (.6, .92), 1.2, .6, .5)
        k = list(RELICS).index(n); shift(wall, (k * 5.3, k * 2.1, k * 3.7))
        for dx in (-2.02, 0, 2.02):
            for dz in (-2.32, 0, 2.32): o = load('n', f'{niches}niche{(k + int(dx) + int(dz)) % 3}.npz', wall); o.location = (dx, 0, dz); o.scale = (-1 if (k + dx + dz) % 2 > .9 else 1, 1, 1)
        for part, f, m in RELICS[n]:
            o = load(part, f'{src}/{n}-{part}.npz', mt[m]); o.location = (0, .34, -.815); o.scale = (1.0,) * 3
            if m in ('glass',): o.visible_shadow = False
            if (n, part) in MARK:
                fn, ms = MARK[(n, part)]; me = o.data; c = np.empty(len(me.polygons) * 3, np.float32); me.polygons.foreach_get('center', c)
                for x in ms: me.materials.append(mt[x])
                me.polygons.foreach_set('material_index', fn(c.reshape(-1, 3)).astype(np.int32)); me.update()
        camera((0, -9.0, .35), (0, 0, 0), 36 * 9.0 / 2.02)
        cold = area((-2.6, -3.6, 3.4), (0, .2, -.2), 150, MOON, .8); fill = area((0, -6, .4), (0, 0, 0), 16, (1, .86, .74), 3); fill.visible_glossy = False; render(f'{out}/{n}-dim.png')
        area((1.7, -2.8, -.2), (0, .3, -.15), 150, (1, .42, .20), .7); area((0, .25, .98), (0, .30, -.6), 26, (1, .50, .24), .5); point((-.40, .66, -.35), 9, EMBER, .12)
        if n == 'ai': point((0, .34, -.0), 16, EMBER, .15)
        if n == 'all':
            for x, y, h, r in CN: point((x, .34 + y, h - .70), 5, EMBER, .05)
        if n == 'asiandrama': point((0, -.25, -.1), 10, EMBER, .3)
        render(f'{out}/{n}-lit.png'); print(n, round(time.time() - t, 1), flush=True)
if __name__ == '__main__':
    a = sys.argv
    if a[1] == 'mesh': do_mesh(a[2], float(a[3]), a[4:] or list(RELICS))
    else: do_render(a[2], a[3], int(a[4]), int(a[5]), int(a[6]), a[7:] or list(RELICS))
