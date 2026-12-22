"""Frames to sheets: python3 pack.py <who> <frames dir> <plate.png> <points.json> <out dir> [meshes]"""
import os, sys, json, numpy as np
from PIL import Image, ImageFilter
from depth import grids
who, src, plate, pts, out = sys.argv[1:6]; MESH = sys.argv[6] if len(sys.argv) > 6 else os.path.join(src, '../../mesh')
EYE = dict(cerberus=8.5, raven=8.5, raccoon=9.5)[who]; REST = dict(raven=dict(mid=-14), raccoon=dict(mid=-8), cerberus=dict(left=-26, mid=-8, right=26))[who]
CROP = dict(cerberus=(1200, 382, 752), raven=(1200, 300, 470), raccoon=(1200, 300, 500))[who]
inf = json.load(open(f'{src}/info.json')); p = json.load(open(pts)); W, H, n = inf['W'], inf['H'], inf['nyaw']
K = W / 1760; res = dict(W=W, H=H, yaw=inf['yaw'], nyaw=n, pitch=inf['pitch'], jaw=inf['jaw'], eye=EYE * K, flames=[[round(v * K, 1) for v in f] for f in p['flames']], lamp=p['lamp'] and [v * K for v in p['lamp']], fire=[1060 * K, 1340 * K, 560 * K], heads={})

def grade(im):
    """A little bloom, warmer lights, cooler darks, and a fall-off at the edges."""
    a = np.asarray(im.convert('RGB'), np.float32) / 255; h, w = a.shape[:2]
    lum = a.max(2, keepdims=True); hot = np.clip(a * np.clip((lum - .55) / .45, 0, 1), 0, 1); hi = Image.fromarray((hot * 255).astype('uint8'))
    glow = sum(np.asarray(hi.filter(ImageFilter.GaussianBlur(w * r)), np.float32) / 255 * k for r, k in ((.004, .22), (.014, .20), (.045, .22)))
    a = 1 - (1 - a) * (1 - glow); return a, h, w
def finish(a, h, w):
    y, x = np.mgrid[0:h, 0:w]; d = np.hypot((x / w - .682) * 1.25, (y / h - .46) * 1.05); a = a * (1 - .62 * np.clip((d - .34) / .75, 0, 1) ** 1.5)[..., None]
    a = np.clip(a, 0, 1); a = a + .16 * (a * a * (3 - 2 * a) - a); g = a.mean(2, keepdims=True); a = g + (a - g) * 1.06          # a touch more contrast
    return Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('uint8'))

pl = Image.open(plate); full = pl.convert('RGB').copy(); s = full.width / W
for k, h in inf['heads'].items():
    cols = 7; sh = Image.new('RGBA', (cols * h['w'], 6 * h['h']))
    for i in range(42):
        f = Image.open(f'{src}/{k}-{i:02d}.png').convert('RGBA'); assert f.size == (h['w'], h['h']), (k, i, f.size)
        sh.paste(f, (i % cols * h['w'], i // cols * h['h']))
    sh.save(f'{out}/{who}-{k}.webp', quality=88, alpha_quality=92, method=6)
    res['heads'][k] = dict(x=h['x'], y=h['y'], w=h['w'], h=h['h'], cols=cols, rest=REST[k], pivot=h['pivot'], eyes=h['eyes'], **grids(who, k, inf, MESH))
order = [k for k in ('left', 'right', 'mid') if k in inf['heads']]
for k in order:                                                                 # the still picture: every head at rest
    h = inf['heads'][k]; lo, hi = inf['yaw'][k]; i = round((REST[k] - lo) / (hi - lo) * (n - 1)); f = Image.open(f'{src}/{k}-{n + i:02d}.png').convert('RGBA')
    f = f.resize((round(h['w'] * s), round(h['h'] * s)), Image.LANCZOS); full.paste(f, (round(h['x'] * s), round(h['y'] * s)), f)
a, h, w = grade(pl); finish(a, h, w).save(f'{out}/{who}.webp', quality=84, method=6)
a, h, w = grade(full); st = finish(a, h, w); st.save(f'{out}/../{who}-still.png'); st.save(f'{out}/{who}-still.webp', quality=84, method=6)
cx, cy, r = CROP; c = st.crop([round(v * full.width / 1760) for v in (cx - r / 2, cy - r / 2, cx + r / 2, cy + r / 2)]).resize((420, 420), Image.LANCZOS); c.save(f'{out}/{who}-app.webp', quality=88, method=6)
st.crop([round(v * full.width / 1760) for v in (880, 90, 1520, 730)]).resize((760, 760), Image.LANCZOS).save(f'{out}/{who}-card.webp', quality=84, method=6)
json.dump(res, open(f'{out}/{who}.json', 'w'), separators=(',', ':'))
