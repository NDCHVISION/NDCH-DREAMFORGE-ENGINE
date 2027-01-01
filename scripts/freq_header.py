"""Make the FREQ number readable on the marble YouTube covers.

Swaps the thin "NDCH . FREQ 005 . headphones" line for a large "FREQ 005" and bigger headphones.
Everything else on the cover stays as it is.

    python3 scripts/freq_header.py 005 assets/covers/FREQ_005_X_horizontal.jpg OUT.jpg
"""
import os, sys
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets/fonts/CormorantGaramond-Bold.ttf')
W, H = 1920, 1080
BOX = (610, 88, 1740, 214)      # the old header line
HEADPHONES = (1612, 92, 1722, 212)
LNUM = ['lnum']                  # full-height numerals
CENTER_X, CAP_TOP, CAP_H = 1240, 84, 92


def main(num, src, out):
    im = Image.open(src).convert('RGB').resize((W, H), Image.LANCZOS)
    a = np.array(im)
    hp = im.crop(HEADPHONES)
    # erase only the lettering, so the stone texture stays
    mask = np.zeros((H, W), np.uint8)
    x0, y0, x1, y1 = BOX
    lum = a[y0:y1, x0:x1].max(2)
    mask[y0:y1, x0:x1] = (lum > 44).astype(np.uint8) * 255
    mask = cv2.dilate(mask, np.ones((9, 9), np.uint8))
    im = Image.fromarray(cv2.inpaint(a, mask, 7, cv2.INPAINT_TELEA))

    text = f'FREQ {num}'
    px = 40
    while True:
        b = ImageFont.truetype(FONT, px).getbbox('F')
        if b[3] - b[1] >= CAP_H:
            break
        px += 1
    font = ImageFont.truetype(FONT, px)
    track = 10
    width = sum(font.getlength(c, features=LNUM) + track for c in text) - track
    k = 1.15
    hp = hp.resize((round(hp.width * k), round(hp.height * k)), Image.LANCZOS)
    x = CENTER_X - (width + 34 + hp.width) / 2
    m = Image.new('L', (W, H))
    d = ImageDraw.Draw(m)
    top = font.getbbox('F')[1]
    cx = x
    for c in text:
        d.text((cx, CAP_TOP - top), c, font=font, fill=255, stroke_width=2, stroke_fill=255, features=LNUM)
        cx += font.getlength(c, features=LNUM) + track
    # the title's ivory to gold metal
    t = np.clip((np.arange(H) - CAP_TOP) / CAP_H, 0, 1)[:, None, None]
    stops = [(0, (255, 240, 205)), (.45, (255, 205, 110)), (.55, (232, 150, 40)), (1, (255, 196, 84))]
    grad = np.stack([np.interp(t[:, 0, 0], [s[0] for s in stops], [s[1][i] for s in stops]) for i in range(3)], 1)
    metal = Image.fromarray(np.repeat(grad[:, None, :], W, 1).astype(np.uint8))
    glow = Image.new('RGB', (W, H), (255, 140, 30))
    im.paste(glow, (0, 0), m.filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * .28)))
    im.paste(metal, (0, 0), m)
    # headphones: lighten only, so no box shows
    layer = Image.new('RGB', (W, H))
    layer.paste(hp, (round(cx - track + 34), round(CAP_TOP + CAP_H / 2 - hp.height / 2)))
    la = np.array(layer).astype(int)
    la[la.max(2) < 55] = 0
    im = Image.fromarray(np.maximum(np.array(im).astype(int), la).astype(np.uint8))
    im.save(out, quality=93, subsampling=0)
    print(out, os.path.getsize(out))


if __name__ == '__main__':
    main(*sys.argv[1:4])
