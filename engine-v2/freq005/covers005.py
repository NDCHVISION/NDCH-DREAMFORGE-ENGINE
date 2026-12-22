"""FREQ 005 covers: an engine frame (the climber above the Machu Picchu ruins), the NDCH mark, the title.
Same family as engine-v2/freq004/covers004.py, with the title set in the sky so the figure stays clear.
    python covers005.py STILL_V STILL_H OUT_DIR
"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'scripts', 'freq_cutpaper'))
from text import CREAM, GOLD, _mark, font  # noqa: E402

def text_c(d, cx, y, s, px, fill, tr=0.0):
    f = font(px); w = sum(f.getlength(c) for c in s) + tr * px * (len(s) - 1); x = cx - w / 2
    for c in s:
        d.text((x, y), c, font=f, fill=fill); x += f.getlength(c) + tr * px

def grade(img):
    img = ImageEnhance.Contrast(img).enhance(1.12)
    img = ImageEnhance.Color(img).enhance(0.92)
    a = np.asarray(img).astype(np.float32)
    a[..., 0] *= 1.04; a[..., 2] *= 0.93                      # warm dawn
    H, W = a.shape[:2]; yy, xx = np.mgrid[0:H, 0:W]
    r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H * 0.55) / (H / 2)) ** 2)
    a *= (1 - 0.38 * np.clip(r - 0.55, 0, 1))[..., None]      # vignette
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def cover(still, fmt, out):
    W, H = (1080, 1920) if fmt == 'v' else (1920, 1080)
    img = grade(Image.open(still).convert('RGB').resize((W, H), Image.LANCZOS)).convert('RGBA')
    yy = np.linspace(0, 1, H)[:, None]; xx = np.linspace(0, 1, W)[None, :]
    if fmt == 'v':
        shade = np.clip((0.44 - yy) / 0.24, 0, 1) * 0.78 + np.clip((yy - 0.86) / 0.1, 0, 1) * 0.7 + 0 * xx
    else:
        shade = np.clip((0.50 - xx) / 0.26, 0, 1) * 0.74 + np.clip((0.14 - yy) / 0.14, 0, 1) * 0.45
    dark = Image.new('RGBA', (W, H), (14, 13, 11, 255))
    dark.putalpha(Image.fromarray((np.clip(shade, 0, 1) * 255).astype(np.uint8))); img.alpha_composite(dark)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d, ds = ImageDraw.Draw(lay), ImageDraw.Draw(sh)
    if fmt == 'v':
        cx = W / 2
        rows = [(96, 'NDCH · FREQ 005', 40, GOLD, 0.36), (330, 'I PRIORITIZE', 116, CREAM, 0.02),
                (462, 'MYSELF', 200, GOLD, 0.05), (1790, 'AFFIRMATIONS  //  VISUAL', 40, CREAM, 0.32)]
        mpx, mpos = 120, (int(cx - 60), 168)
    else:
        cx = 450
        rows = [(70, 'NDCH · FREQ 005', 32, GOLD, 0.36), (380, 'I PRIORITIZE', 96, CREAM, 0.02),
                (488, 'MYSELF', 168, GOLD, 0.05), (730, 'AFFIRMATIONS  //  VISUAL', 30, CREAM, 0.32)]
        mpx, mpos = 130, (int(cx - 65), 214)
    for y, s, px, col, tr in rows:
        text_c(ds, cx + 3, y + 5, s, px, (0, 0, 0, 210), tr); text_c(d, cx, y, s, px, col + (255,), tr)
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6))); img.alpha_composite(lay)
    img.alpha_composite(_mark(mpx), mpos)
    name = os.path.join(out, f'FREQ_005_I_PRIORITIZE_MYSELF_3D_{"vertical" if fmt == "v" else "horizontal"}.jpg')
    q = 92
    while True:
        img.convert('RGB').save(name, quality=q)
        if os.path.getsize(name) < 2 * 1024 * 1024 or q < 70: break
        q -= 4
    print(name, os.path.getsize(name))

if __name__ == '__main__':
    os.makedirs(sys.argv[3], exist_ok=True); cover(sys.argv[1], 'v', sys.argv[3]); cover(sys.argv[2], 'h', sys.argv[3])
