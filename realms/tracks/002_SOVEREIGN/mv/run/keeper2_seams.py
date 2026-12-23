"""Clean seams on the keeper's coat (REALMS 002): the vest's serrated hem and speckled band across his back, the brown
saw-tooth pieces at the collar, and the jagged edge where the painted collar meets his neck. They showed in the
over-shoulder shots (Gemini review, Dec 23).

    python3 -I realms/tracks/002_SOVEREIGN/mv/run/keeper2_seams.py freq/circuit/keeper2_look.png

Run once, straight after keeper2_look.py. Coordinates are fractions of the 1024 px atlas.
"""
import sys
import numpy as np
from PIL import Image, ImageFilter

path = sys.argv[1]
im = np.asarray(Image.open(path).convert('RGB')).astype(np.float32)
H, W = im.shape[:2]
yy, xx = np.mgrid[0:H, 0:W]
X, Y = xx / W * 900, yy / H * 900


def feather(mask, r=2.0):
    return np.asarray(Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255


def wool(x0, y0, x1, y1):
    """a mirrored tile of plain coat cloth from the atlas, the size of the whole sheet"""
    a = im[int(y0 / 900 * H):int(y1 / 900 * H), int(x0 / 900 * W):int(x1 / 900 * W)].copy()
    a = np.concatenate([a, a[:, ::-1]], 1); a = np.concatenate([a, a[::-1]], 0)
    return np.tile(a, (H // a.shape[0] + 2, W // a.shape[1] + 2, 1))[:H, :W]


cloth = wool(60, 555, 175, 600)
lum = im.mean(-1)


def fill(mask, r=2.0):
    global im
    m = feather(mask, r)[..., None]
    im = im * (1 - m) + cloth * m


back = (X > 18) & (X < 222) & (Y > 402) & (Y < 556)
fill(back & (lum > 26))
warm = (im[..., 0] > im[..., 2] + 6)
fill((X > 82) & (X < 152) & (Y > 655) & (Y < 684) & warm)
fill((X > 548) & (X < 700) & (Y > 244) & (Y < 292) & warm)
# the collar on his neck: one clean edge instead of teeth
edge = 636 + 37 * np.abs((X - 680) / 210) ** 1.6 + 23
fill((X > 466) & (X < 892) & (Y > 630) & (Y < edge), 1.2)
# salt-and-pepper speckle left by the recolour on the pockets and panels, and the two pale strap pieces at his waist
base = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8))
med = np.asarray(base.filter(ImageFilter.MedianFilter(9)).filter(ImageFilter.GaussianBlur(1))).astype(np.float32)
blue = med[..., 2] > med[..., 0] + 4
m = feather(((X < 715) & (Y < 670) & blue & (im.mean(-1) > 24)) * 1.0, 1.2)[..., None]
im = im * (1 - m) + (med * .8 + cloth * .2) * m
for x0, y0, x1, y1 in [(192, 600, 262, 684), (392, 396, 466, 476)]:
    fill((X > x0) & (X < x1) & (Y > y0) & (Y < y1) & (im.mean(-1) > 26))
Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).save(path)
print('seams cleaned:', path)
