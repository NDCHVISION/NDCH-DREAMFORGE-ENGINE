"""Covers for FREQ 004: an engine frame, the NDCH mark, the title (same layout as the FREQ 002 visual covers).

    python covers004.py STILL_V.png STILL_H.png OUT_DIR
"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'scripts', 'freq_cutpaper'))
from text import CREAM, GOLD, _mark, font   # noqa: E402


def text_c(d, cx, y, s, px, fill, tracking=0.0):
    f = font(px)
    w = sum(f.getlength(ch) for ch in s) + tracking * px * (len(s) - 1)
    x = cx - w / 2
    for ch in s:
        d.text((x, y), ch, font=f, fill=fill)
        x += f.getlength(ch) + tracking * px


def cover(still, fmt, out):
    img = Image.open(still).convert('RGBA')
    W, H = (1080, 1920) if fmt == 'v' else (1920, 1080)
    img = img.resize((W, H), Image.LANCZOS)
    shade = np.zeros((H, W), np.float32)
    yy = np.linspace(0, 1, H)[:, None]
    if fmt == 'v':
        shade += np.clip((yy - 0.62) / 0.12, 0, 1) * 0.75 + np.clip((0.16 - yy) / 0.12, 0, 1) * 0.8
    else:
        xx = np.linspace(0, 1, W)[None, :]
        shade += np.clip((0.46 - xx) / 0.2, 0, 1) * 0.72 + np.clip((0.12 - yy) / 0.12, 0, 1) * 0.5
    dark = Image.new('RGBA', (W, H), (14, 13, 11, 255))
    dark.putalpha(Image.fromarray((np.clip(shade, 0, 1) * 255).astype(np.uint8)))
    img.alpha_composite(dark)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d, ds = ImageDraw.Draw(lay), ImageDraw.Draw(sh)
    if fmt == 'v':
        cx = W / 2
        rows = [(1250, 'I TAKE CARE', 128, CREAM, 0.02), (1392, 'OF MYSELF', 180, GOLD, 0.04),
                (1640, 'AFFIRMATIONS  //  VISUAL', 40, CREAM, 0.32), (120, 'NDCH · FREQ 004', 40, GOLD, 0.36)]
        mpx, mpos = 120, (int(cx - 60), 190)
    else:
        cx = 430
        rows = [(380, 'I TAKE CARE', 104, CREAM, 0.02), (494, 'OF MYSELF', 150, GOLD, 0.04),
                (720, 'AFFIRMATIONS  //  VISUAL', 30, CREAM, 0.32), (66, 'NDCH · FREQ 004', 32, GOLD, 0.36)]
        mpx, mpos = 130, (int(cx - 65), 210)
    for y, s, px, col, tr in rows:
        text_c(ds, cx + 3, y + 5, s, px, (0, 0, 0, 200), tr)
        text_c(d, cx, y, s, px, col + (255,), tr)
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    img.alpha_composite(lay)
    img.alpha_composite(_mark(mpx), mpos)
    name = os.path.join(out, 'cover_vertical.jpg' if fmt == 'v' else 'cover_horizontal.jpg')
    q = 92
    while True:
        img.convert('RGB').save(name, quality=q)
        if os.path.getsize(name) < 2 * 1024 * 1024 or q < 70: break
        q -= 4
    print(name, os.path.getsize(name))


if __name__ == '__main__':
    os.makedirs(sys.argv[3], exist_ok=True)
    cover(sys.argv[1], 'v', sys.argv[3]); cover(sys.argv[2], 'h', sys.argv[3])
