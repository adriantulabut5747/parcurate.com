"""The flat pieces: the tiling stone behind the pages, the Parchive mark and the app icons. Run: python3 art/flat.py"""
import io, os, numpy as np, cairosvg
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__)); out = os.path.join(here, '..', 'site', 'art')
N = 768; rng = np.random.default_rng(7)
def cloud(beta, lo, hi, sx=1, sy=1):                     # noise that tiles, between two sizes of detail
    fy, fx = np.meshgrid(np.fft.fftfreq(N) * N * sy, np.fft.fftfreq(N) * N * sx, indexing='ij'); r = np.hypot(fx, fy)
    amp = np.where((r >= lo) & (r <= hi), 1 / np.maximum(r, 1) ** beta, 0)
    f = np.fft.ifft2(np.fft.fft2(rng.standard_normal((N, N))) * amp).real
    return f / f.std()
def stone():
    h = cloud(1.9, 2, 300) * 1.1 + cloud(1.2, 14, 200) * .35
    pits = np.minimum(cloud(.6, 30, 160) + 1.35, 0) * .55                 # little chips out of the face
    strokes = cloud(1.0, 8, 130, .34, 1.5) * .28                          # the drag of the chisel, slightly level
    h = h + pits + strokes
    gx, gy = np.roll(h, -1, 1) - np.roll(h, 1, 1), np.roll(h, -1, 0) - np.roll(h, 1, 0)
    light = gy * 1.0 + gx * .45; light /= light.std()
    v = 12.5 + np.clip(light, -2.6, 3.4) * 3.9 + cloud(2.0, 1, 6) * 1.2 + rng.normal(0, .5, (N, N))
    rgb = np.stack([v * 1.06 + .6, v * .93, v * .84], -1)
    Image.fromarray(np.clip(rgb, 2, 44).astype('uint8')).save(f'{out}/stone.webp', quality=78, method=6)
RED, WINE, WHITE = '#c23b3b', '#611e1e', '#f1f2f4'
# The family ring, eight sides with a gap as on Parchrome. Here the gap is at the foot, and a keyhole in two reds stands in it like a door.
RING = f'<path fill="{WHITE}" d="M33.500 5h33L95 33.500v33L74 87.500 66.300 72.500 78 60.800V39.200L60.800 22H39.200L22 39.200v21.600L33.700 72.500 26 87.500 5 66.500v-33z"/>'
HOLE = f'<path fill="{RED}" d="M50 30 40.500 34 36.500 43.500 40.500 53 43.500 55.500 29 95H50z"/><path fill="{WINE}" d="M50 30 59.500 34 63.500 43.500 59.500 53 56.500 55.500 71 95H50z"/>'
def svg(inner, box='0 0 100 100'): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{box}">{inner}</svg>'
def marks():
    open(f'{out}/mark.svg', 'w').write(svg(RING + HOLE) + '\n')
    bg = '<rect x="-22" y="-22" width="144" height="144" fill="#0c0a09"/>'
    for n in (180, 192, 512): cairosvg.svg2png(svg(bg + RING + HOLE, '-22 -22 144 144').encode(), write_to=f'{out}/icon-{n}.png', output_width=n, output_height=n)
if __name__ == '__main__': stone(); marks()
