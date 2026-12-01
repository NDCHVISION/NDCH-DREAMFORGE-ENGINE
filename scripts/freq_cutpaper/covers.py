"""Covers for FREQ 002 // Visual: a frame from the drop, the NDCH mark, the title.

  python3 covers.py OUT_DIR [song time]
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import timeline as T
from text import CREAM, GOLD, _mark, font

OUT = sys.argv[1]
TIME = float(sys.argv[2]) if len(sys.argv) > 2 else 113.0
os.makedirs(OUT, exist_ok=True)


def text_c(d, cx, y, s, px, fill, tracking=0.0):
    f = font(px)
    w = sum(f.getlength(ch) for ch in s) + tracking * px * (len(s) - 1)
    x = cx - w / 2
    for ch in s:
        d.text((x, y), ch, font=f, fill=fill)
        x += f.getlength(ch) + tracking * px


def cover(fmt):
    W, H = T.FMT[fmt]
    import scenes
    from paper import Frame
    cam = T.aim(fmt, 540, 1250, 1.0, 0.5, 0.56, 1.35) if fmt == 'v' else T.aim(fmt, 540, 1000, 1.0, 0.68, 0.47, 1.45)
    fr = Frame(W, H, cam)
    scenes.world_wall(fr, TIME, mouth=520 if fmt == 'h' else 0, crack=1.0, burst=T.burst_amt(TIME), pose='rise',
                      lantern_glow=0.0, crack_glow=1.0, pulse=0.2)
    fr.vignette(0.35)
    fr.grade()
    img = fr.to_image().convert('RGBA')
    # darken where the type sits so it reads at a thumbnail size
    shade = np.zeros((H, W), np.float32)
    yy = np.linspace(0, 1, H)[:, None]
    if fmt == 'v':
        shade += np.clip((yy - 0.62) / 0.12, 0, 1) * 0.75 + np.clip((0.2 - yy) / 0.12, 0, 1) * 0.8
    else:
        xx = np.linspace(0, 1, W)[None, :]
        shade += np.clip((0.46 - xx) / 0.2, 0, 1) * 0.72 + np.clip((0.12 - yy) / 0.12, 0, 1) * 0.5
    a = Image.fromarray((np.clip(shade, 0, 1) * 255).astype(np.uint8))
    dark = Image.new('RGBA', (W, H), (14, 13, 11, 255))
    dark.putalpha(a)
    img.alpha_composite(dark)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d, ds = ImageDraw.Draw(lay), ImageDraw.Draw(sh)
    if fmt == 'v':
        cx = W / 2
        rows = [(1250, 'MASTER MY', 132, CREAM, 0.02), (1398, 'FOCUS', 196, GOLD, 0.04),
                (1640, 'AFFIRMATIONS  //  VISUAL', 40, CREAM, 0.32), (120, 'NDCH · FREQ 002', 40, GOLD, 0.36)]
        mpx, mpos = 120, (int(cx - 60), 190)
    else:
        cx = 430
        rows = [(380, 'MASTER MY', 110, CREAM, 0.02), (500, 'FOCUS', 168, GOLD, 0.04),
                (720, 'AFFIRMATIONS  //  VISUAL', 30, CREAM, 0.32), (66, 'NDCH · FREQ 002', 32, GOLD, 0.36)]
        mpx, mpos = 130, (int(cx - 65), 210)
    for y, s, px, col, tr in rows:
        text_c(ds, cx + 3, y + 5, s, px, (0, 0, 0, 200), tr)
        text_c(d, cx, y, s, px, col + (255,), tr)
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    img.alpha_composite(lay)
    img.alpha_composite(_mark(mpx), mpos)
    name = 'cover_vertical.jpg' if fmt == 'v' else 'cover_horizontal.jpg'
    img.convert('RGB').save(os.path.join(OUT, name), quality=92)
    print(name)


for f in ('v', 'h'):
    cover(f)
