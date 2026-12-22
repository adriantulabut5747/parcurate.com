"""Trims the finished pictures and saves them for the site. Run: python3 art/pack.py <raven.png> <folder of object pictures>"""
import os, sys
import numpy as np
from PIL import Image, ImageChops, ImageDraw

SITE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'site', 'art')
OBJECTS = 'ai movies anime asiandrama manga gaming webgaming music parcode torrenting fun all'.split()

def raven(path):
    im = Image.open(path).convert('RGBA')
    # The wing runs out of the frame at the lower left; finish it on a curve so no straight edge shows.
    k = 6; mask = Image.new('L', (160 * k, 120 * k), 255); draw = ImageDraw.Draw(mask)
    p = [np.array(v) for v in ((171, 254), (120, 338), (124, 480))]
    curve = [tuple((1 - s) ** 2 * p[0] + 2 * s * (1 - s) * p[1] + s * s * p[2]) for s in np.linspace(0, 1, 40)]
    draw.polygon([(0, 254)] + curve + [(124, 720), (0, 720)], fill=0); mask = mask.resize((160, 120), Image.LANCZOS)
    a = im.getchannel('A'); box = (30, 440, 190, 560)
    a.paste(ImageChops.multiply(a.crop(box), mask), box); im.putalpha(a)
    im = im.crop((40, 40, 1166, 1040)); im = im.resize((960, round(960 * im.height / im.width)), Image.LANCZOS)
    im.save(f'{SITE}/raven.webp', quality=84, alpha_quality=90, method=6)

def objects(folder):
    os.makedirs(f'{SITE}/topics', exist_ok=True)
    for name in OBJECTS:                                  # every object ends up centred in the same square, filling it the same way
        im = Image.open(os.path.join(folder, f'{name}.png')).convert('RGBA')
        ys, xs = np.nonzero(np.array(im.getchannel('A')) > 12)
        im = im.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
        side = round(max(im.size) * 1.04); out = Image.new('RGBA', (side, side))
        out.paste(im, ((side - im.width) // 2, (side - im.height) // 2))
        out.resize((192, 192), Image.LANCZOS).save(f'{SITE}/topics/{name}.webp', quality=86, alpha_quality=90, method=6)

if __name__ == '__main__': raven(sys.argv[1]); objects(sys.argv[2])
