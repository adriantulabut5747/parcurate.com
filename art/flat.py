"""The flat pieces: the Parchive mark and the app icons. Run: python3 art/flat.py"""
import os, cairosvg
here = os.path.dirname(os.path.abspath(__file__)); out = os.path.join(here, '..', 'site', 'art')
RED, WINE, WHITE = '#c23b3b', '#611e1e', '#f1f2f4'
# The family ring, eight sides with a gap as on Parchrome. Here the gap is at the foot, and a keyhole in two reds stands in it like a door.
RING = f'<path fill="{WHITE}" d="M33.500 5h33L95 33.500v33L74 87.500 66.300 72.500 78 60.800V39.200L60.800 22H39.200L22 39.200v21.600L33.700 72.500 26 87.500 5 66.500v-33z"/>'
HOLE = f'<path fill="{RED}" d="M50 30 40.500 34 36.500 43.500 40.500 53 43.500 55.500 29 95H50z"/><path fill="{WINE}" d="M50 30 59.500 34 63.500 43.500 59.500 53 56.500 55.500 71 95H50z"/>'
def svg(inner, box='0 0 100 100'): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{box}">{inner}</svg>'
def marks():
    open(f'{out}/mark.svg', 'w').write(svg(RING + HOLE) + '\n')
    bg = '<rect x="-22" y="-22" width="144" height="144" fill="#121214"/>'
    for n in (180, 192, 512): cairosvg.svg2png(svg(bg + RING + HOLE, '-22 -22 144 144').encode(), write_to=f'{out}/icon-{n}.png', output_width=n, output_height=n)
if __name__ == '__main__': marks()
