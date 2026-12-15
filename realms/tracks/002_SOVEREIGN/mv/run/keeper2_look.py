"""REALMS 002 wardrobe for the keeper (Mixamo Alex, keeper.glb): the lighthouse keeper on a cold night.

The same man as 001 and 003, with the same Caesar cut, low fade and 360 waves from 003's keeper3_look.py. For the
lighthouse he wears a slate wool coat with long sleeves (Alex's bare forearms are painted as sleeve down to the
wrist: it is a cold night on the sea): a cool slate mid-tone, light enough to hold against the night sea where navy or
black would turn him into a silhouette. (The first build used oxblood; under the warm lamp it read as his own skin, so
the owner saw a bare torso in the Dec 14 render. A coat must never share the skin's hue.) Charcoal trousers, dark
brown boots.

Writes freq/circuit/keeper2_look.png, keeper2_hide.json and keeper2_rough.png (all git-ignored: derived from Mixamo's
texture and mesh).

    python3 -I realms/tracks/002_SOVEREIGN/mv/run/keeper2_look.py      (from the repository root)
"""
import sys, types
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
# long sleeves: 001's keeper_look paints skin-coloured texels inside the jacket (his bare arms) as skin; here they are coat
kl = (ROOT / 'realms/tracks/001_ABUNDANCE/mv/run/keeper_look.py').read_text()
a = "paint(L['jacket'] & skinny, 'skin', 0.7)"
assert kl.count(a) == 1
kl = kl.replace(a, "paint(L['jacket'] & skinny, 'jacket', 0.7)")
mod = types.ModuleType('keeper_look'); mod.__file__ = str(ROOT / 'realms/tracks/001_ABUNDANCE/mv/run/keeper_look.py')
exec(compile(kl, 'keeper_look', 'exec'), mod.__dict__); sys.modules['keeper_look'] = mod
src = (ROOT / 'realms/tracks/003_INFINITE_MIND/mv/run/keeper3_look.py').read_text()

def swap(a, b):
    global src
    assert src.count(a) == 1, a
    src = src.replace(a, b)

swap("K.OUT = ROOT / 'freq/circuit/keeper3_look.png'", "K.OUT = ROOT / 'freq/circuit/keeper2_look.png'")
swap("K.HIDE = ROOT / 'freq/circuit/keeper3_hide.json'", "K.HIDE = ROOT / 'freq/circuit/keeper2_hide.json'")
swap("ROUGH = ROOT / 'freq/circuit/keeper3_rough.png'", "ROUGH = ROOT / 'freq/circuit/keeper2_rough.png'")
swap("    'jacket': (34, 40, 58),", "    'jacket': (58, 64, 74),     # slate wool coat: cool, so it never reads as his skin under the warm lamp\n    'jacket_003': (34, 40, 58),")
# the coat covers the vest: Alex's pale vest back and hem (003 painted them cream as shirt) are coat here, so his back never reads as bare skin
swap("K.LIGHT = 0.86", "K.LIGHT = 0.86\nK.PALETTE['shirt'] = (58, 64, 74)")
# run it as if it were 003's script, from 003's folder, so its own relative paths (the waves swatch) resolve
g = {'__file__': str(ROOT / 'realms/tracks/003_INFINITE_MIND/mv/run/keeper3_look.py'), '__name__': '__main__'}
exec(compile(src, 'keeper2_look', 'exec'), g)

# Alex's pale grey trouser panels and the vest's serrated hem keep their light value through the recolour and read as
# bare skin or light cloth under the lamp. In the clothing part of the atlas (the upper-left block; the face, hands and
# eyes sit outside it), unsaturated light texels are taken down to the coat's charcoal and slate depth.
import numpy as np
from PIL import Image
out_p = ROOT / 'freq/circuit/keeper2_look.png'
im = np.asarray(Image.open(out_p).convert('RGB')).astype(np.float32) / 255
H, W = im.shape[:2]
mx, mn = im.max(-1), im.min(-1); sat = (mx - mn) / np.maximum(mx, 1e-3); lum = im @ np.array([.3, .59, .11], np.float32)
yy, xx = np.mgrid[0:H, 0:W]
cloth = (xx < 0.6 * W) & (yy < 0.53 * H)
pale = cloth & (sat < 0.22) & (lum > 0.2)
im[pale] *= (0.2 / np.maximum(lum[pale], 1e-3))[:, None] * 0.9
Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)).save(out_p)
print('darkened pale cloth texels', int(pale.sum()))

# Alex's back carries a faint printed line of lettering (atlas x 3-22%, y 56.5-60.5%); on the slate coat it read as a
# logo across his back in the over-shoulder shots. Covered with the plain wool just below it, feathered at the edges.
img = np.asarray(Image.open(out_p).convert('RGB')).astype(np.float32); H2, W2 = img.shape[:2]
x0, x1, y0, y1 = int(0.03 * W2), int(0.22 * W2), int(0.565 * H2), int(0.605 * H2)
patch = img[y1 + 6:y1 + 6 + (y1 - y0), x0:x1]
yy2, xx2 = np.mgrid[0:y1 - y0, 0:x1 - x0]
f = np.minimum.reduce([yy2, (y1 - y0 - 1) - yy2, xx2, (x1 - x0 - 1) - xx2]).astype(np.float32)
a = np.clip(f / 4.0, 0, 1)[..., None]
img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - a) + patch * a
Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(out_p)
print('covered back lettering', (x0, y0, x1, y1))

