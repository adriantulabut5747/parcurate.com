"""Cerberus: one head (skull and jaw apart, so he can open his mouth), ears that differ, and a chest."""
import sys, numpy as np
from sdf import *

def locks(p, depth=.125, H=.50, n=4.0):
    """Carved mane: overlapping pointed locks in rows that sweep down the neck. Returns how far they stand out."""
    ang = np.arctan2(p[..., 0], -(p[..., 1] - .5)); t = p[..., 2] - np.abs(ang) * .20
    best = 0
    for k in (0, 1, 2):                                # three staggered rows overlap
        row = np.floor(t / H + k / 3); fz = t / H + k / 3 - row
        jit = np.sin(row * 12.9 + k * 4.1) * .25
        fa = ang * n / np.pi + (row % 2) * .5 + k * .37 + jit; cell = np.round(fa); fa = fa - cell
        fa = fa + .22 * np.sin(fz * 3.4 + cell * 2.4) * (1 - fz)       # each lock curls its own way
        wid = .50 * np.clip(fz * 1.1 + .01, 0, 1)**.75
        prof = np.clip(1 - np.abs(fa) / np.maximum(wid, 1e-3), 0, 1)
        h = prof**.6 * (1 - fz * .95) * np.clip(fz * 5, 0, 1)**.7
        h = h * (1 - .22 * (np.cos(fa * 26 + cell + fz * 2) * .5 + .5) * np.clip(prof * 2, 0, 1))   # strands
        best = np.maximum(best, h)
    return best * depth

def strokes(p, m):
    """Short chisel strokes for fur on the skull, running back from the face."""
    a = np.arctan2(m[..., 0], p[..., 2] - .05)
    w = .35 * np.sin(p[..., 1] * 5 + a * 3) + .5 * np.sin(p[..., 1] * 2.1)
    row = np.floor(p[..., 1] * 4.2 + a * 1.4); g = np.cos(a * 30 + w * 2 + row * 1.9)
    seg = p[..., 1] * 4.2 + a * 1.4 - row
    k = np.clip((p[..., 1] + .62) / .3, 0, 1) * np.clip((p[..., 2] + .35) / .3, 0, 1) * np.clip((.75 - p[..., 2]) / .12, 0, 1)
    return np.clip(g, 0, 1)**2 * np.sin(np.clip(seg, 0, 1) * np.pi) * k

def skull(p, ear=(1, 1), scar=False, cut=-.72):
    m = mirror(p); y, z = p[..., 1], p[..., 2]
    # skull and muzzle, nose toward -y
    d = ell(m, (0, .14, .33), (.54, .62, .44))
    d = su(d, ell(m, (.34, .02, .05), (.29, .46, .40)), .22)          # cheeks
    muz = capf(m, (0, -.40, .15), (0, -1.20, .06), .345, .245, .92, 2)
    muz = su(muz, box(m, (0, -.92, .20), (.160, .46, .12), .08), .12) # flat bridge
    muz = su(muz, ell(m, (.155, -1.06, -.05), (.145, .32, .19)), .10)   # flews
    muz = su(muz, ell(m, (.24, -.64, -.04), (.15, .34, .19)), .12)
    d = su(d, muz, .18)
    brow = capf(m, (.09, -.63, .385), (.47, -.29, .590), .115, .05, .9, 2)
    d = su(d, brow, .13)
    d = su(d, cap(m, (.34, -.46, .14), (.47, .02, .18), .10, .12), .12)  # cheekbone
    d = ss(d, ell(m, (.268, -.60, .322), (.150, .13, .086)), .045)       # eye socket
    q = m - V(.258, -.540, .322); slope = q[..., 2] - .52 * q[..., 0]; ball = ell(q, (0, 0, 0), (.150, .108, .098))
    d = su(d, np.maximum(ball, .030 - slope), .014); d = su(d, np.maximum(ball, slope + .052), .014)            # lids
    d = ss(d, cap(m, (0, -.34, .80), (0, .30, .86), .07), .13)           # furrow between the brows
    d = ss(d, cap(m, (.13, -.66, .41), (.02, -.53, .60), .024), .04)
    for i in range(4):                                                   # snarl folds: raised rolls across the bridge
        yy = -.62 - i * .135; zz = .452 - i * .040
        d = su(d, cap(m, (.0, yy - .07, zz + .002), (.27, yy + .13, zz - .14), .050, .032), .025)
        d = ss(d, cap(m, (.0, yy - .005, zz + .012), (.28, yy + .175, zz - .11), .030, .020), .03)
    d = ss(d, cap(m, (.30, -.56, .16), (.40, -.18, .02), .022, .012), .05)   # line under the eye
    nose = su(ell(m, (0, -1.44, .20), (.19, .11, .12)), ell(m, (.10, -1.42, .145), (.10, .09, .085)), .04)
    nose = ss(nose, ell(m, (.082, -1.545, .180), (.050, .075, .042)), .02); nose = ss(nose, cap(m, (.10, -1.53, .165), (.190, -1.42, .150), .024, .012), .02)
    nose = ss(nose, cap(m, (0, -1.58, .16), (0, -1.54, .0), .013), .02)
    d = su(d, nose, .045)
    lip = .06 * np.sin(np.clip((-y - .35) / 1.0, 0, 1) * np.pi * 1.6) + .075 * np.exp(-((y + 1.10) / .20)**2)    # the mouth: jaw sits apart, lip curled off the fang
    roll = np.sqrt((z + .125 - lip)**2 + (np.minimum(muz, .4) + .010)**2) - .042; d = su(d, np.maximum(roll, np.maximum(y + .42, -y - 1.36)), .035)      # rolled edge of the lip
    bite = z - (-.155 + lip)
    d = np.where(y < .1, np.maximum(d, -(bite + np.maximum(y + .25, 0) * 1.6)), d)
    d = ss(d, box(m, (0, -.75, -.15), (.18, .55, .11), .06), .04)
    for side in (0, 1):                                                  # ears: cropped, hollow in front
        q = p.copy(); q[..., 0] = p[..., 0] * (1 if side else -1)      # set wide, tips out and laid back
        e = capf(q, (.37, .26, .50), (.60, .34, 1.30), .27, .016, .50, 1); e = su(e, cap(q, (.60, .16, .46), (.63, .26, 1.00), .055, .016), .05)
        e = ss(e, capf(q, (.375, .05, .64), (.575, .19, 1.14), .180, .010, .80, 1), .03)
        for k in range(3): e = su(e, capf(q, (.30 + k * .085, .17, .56), (.38 + k * .070, .15, .84 + .08 * (k == 1)), .040, .006, .7, 1), .03)      # tufts inside
        if ear[side] < 1:
            e = np.maximum(e, (q[..., 2] - 1.00) - 1.0 * (q[..., 0] - .52) + .03 * np.sin(q[..., 0] * 40))
            e = ss(e, cap(q, (.74, .3, .86), (.58, .3, .82), .040), .03)
        d = su(d, e, .10)
    for i, (zz, l) in enumerate(((.20, .30), (.02, .38), (-.16, .34))):       # ruff: long points of fur behind the cheek
        d = su(d, capf(m, (.44, .10, zz), (.62 + .02 * i, .30 + l * .9, zz - .20), .15, .012, .55, 0), .07)
    if scar: d = ss(d, cap(p, (.44, -.52, .56), (.20, -.86, .10), .020), .025)
    neck = capf(p, (0, .28, .10), (0, .80, -.98), .50, .64, 1.0, 0)
    mask = np.clip((.40 - z) / .3, 0, 1) * np.clip((y + .06) / .22, 0, 1)
    d = d + .042 * strokes(p, m)
    d = su(d, neck - locks(p) * mask, .10)
    d = np.maximum(d, cut - z - np.clip(y - .5, -.3, 2) * .48)                          # ends inside the collar
    return d + .010 * noise(p, 3.4, 1) + .0022 * noise(p, 13, 2)            # worn stone

def jaw(p):
    m = mirror(p); y, z = p[..., 1], p[..., 2]
    d = capf(m, (0, -.20, -.25), (0, -1.12, -.245), .31, .205, .62, 2)
    d = su(d, cap(m, (.30, .0, -.10), (.17, -.9, -.22), .11, .08), .10)
    d = su(d, ell(m, (0, -1.12, -.28), (.185, .15, .12)), .08)
    d = ss(d, box(m, (0, -.66, -.08), (.15, .46, .10), .05), .04)
    lip = .055 * np.sin(np.clip((-y - .35) / 1.0, 0, 1) * np.pi * 1.6)
    d = np.maximum(d, z - (-.155 + lip) - np.maximum(y + .25, 0) * .9)
    return d + .008 * noise(p, 3.4, 3) + .002 * noise(p, 13, 4)

def teeth_up(p):
    m = mirror(p)
    d = capf(m, (.195, -1.20, -.02), (.200, -1.235, -.36), .066, .006, 1.0, 0)
    for i, (yy, r, l) in enumerate([(-1.05, .032, .10), (-.93, .036, .12), (-.80, .042, .13), (-.66, .044, .12)]):
        d = np.minimum(d, cap(m, (.222 + i * .016, yy, -.03), (.222 + i * .016, yy - .01, -.07 - l), r, .006))
    for i in range(3):
        d = np.minimum(d, cap(m, (.03 + i * .055, -1.325 + i * .025, -.03), (.03 + i * .055, -1.335 + i * .025, -.145), .029, .006))
    return d
def teeth_low(p):
    m = mirror(p)
    d = capf(m, (.145, -1.17, -.22), (.15, -1.235, .065), .054, .006, 1.0, 0)
    for i, (yy, r, l) in enumerate([(-1.0, .030, .09), (-.87, .034, .11), (-.73, .038, .11)]):
        d = np.minimum(d, cap(m, (.172 + i * .016, yy, -.21), (.172 + i * .016, yy, -.12 + l * .5), r, .006))
    for i in range(3):
        d = np.minimum(d, cap(m, (.024 + i * .042, -1.24 + i * .016, -.21), (.024 + i * .042, -1.25 + i * .016, -.085), .022, .005))
    return d

KINDS = {'left': dict(ear=(.6, 1)), 'mid': dict(scar=True), 'right': dict(ear=(1, .6))}
if __name__ == '__main__':
    out = sys.argv[1]; s = float(sys.argv[2]) if len(sys.argv) > 2 else .02
    lo, hi = (-1.0, -1.7, -1.3), (1.0, 1.4, 1.5)
    for k, kw in KINDS.items(): save(f'{out}/skull-{k}.npz', lambda p: skull(p, **kw), lo, hi, s)
    save(f'{out}/jaw.npz', jaw, (-.5, -1.5, -.6), (.5, .4, .3), s * .7)
    save(f'{out}/tup.npz', teeth_up, (-.4, -1.5, -.4), (.4, -.5, .2), s * .4)
    save(f'{out}/tlow.npz', teeth_low, (-.3, -1.5, -.4), (.3, -.5, .2), s * .4)
