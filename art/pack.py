"""Frames to sheets: python3 pack.py <frames dir> <plate.png> <points.json> <meshes> <out dir>"""
import sys, json, numpy as np
from PIL import Image, ImageFilter
from depth import grids, REST
src, plate, pts, meshes, out = sys.argv[1:6]
inf = json.load(open(f'{src}/info.json')); p = json.load(open(pts)); W, H, n, h = inf['W'], inf['H'], inf['nyaw'], inf['head']
K = W / 1760; res = dict(W=W, H=H, yaw=dict(mid=inf['yaw']), nyaw=n, pitch=inf['pitch'], jaw=inf['jaw'], eye=8.5 * K, flames=[[round(v * K, 1) for v in f] for f in p['flames']], fire=[1060 * K, 1340 * K, 560 * K], heads={})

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

pl = Image.open(plate); full = pl.convert('RGB').copy(); s = full.width / W; cols = 7; sh = Image.new('RGBA', (cols * h['w'], 6 * h['h']))
for i in range(42):
    f = Image.open(f'{src}/mid-{i:02d}.png').convert('RGBA'); assert f.size == (h['w'], h['h']), (i, f.size); sh.paste(f, (i % cols * h['w'], i // cols * h['h']))
sh.save(f'{out}/raven-mid.webp', quality=88, alpha_quality=92, method=6)
res['heads']['mid'] = dict(x=h['x'], y=h['y'], w=h['w'], h=h['h'], cols=cols, rest=REST, pivot=h['pivot'], eyes=h['eyes'], **grids(inf, meshes))
lo, hi = inf['yaw']; f = Image.open(f'{src}/mid-{n + round((REST - lo) / (hi - lo) * (n - 1)):02d}.png').convert('RGBA')               # the still picture: the head at rest
f = f.resize((round(h['w'] * s), round(h['h'] * s)), Image.LANCZOS); full.paste(f, (round(h['x'] * s), round(h['y'] * s)), f)
a, y, x = grade(pl); finish(a, y, x).save(f'{out}/raven.webp', quality=84, method=6)
a, y, x = grade(full); st = finish(a, y, x); st.save(f'{out}/raven-still.webp', quality=84, method=6)
json.dump(res, open(f'{out}/raven.json', 'w'), separators=(',', ':'))
