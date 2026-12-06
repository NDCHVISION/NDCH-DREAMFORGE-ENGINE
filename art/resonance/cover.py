"""RESONANCE MOTION cover: ChatGPT art plate + the official NDCH emblem and title, composited exactly.

Layout (1080x1920): everything that matters sits inside the 3:4 grid crop (y 240..1680) and above the
bottom 20% (y < 1536). Title RESONANCE high in the calm zone, HOLD YOUR NOTE under it, emblem at ~72%.
usage: python3 cover.py plate.png out.jpg [zoom]
"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

W, H = 1080, 1920
ASSETS = '/home/claude/ndch-dreamforge-engine/assets'
plate = Image.open(sys.argv[1]).convert('RGB')
zoom = float(sys.argv[3]) if len(sys.argv) > 3 else 1.06

# fill 1080x1920, then a slight push-in so the instrument reads more imposing in the grid crop
sc = max(W / plate.width, H / plate.height) * zoom
pl = plate.resize((round(plate.width * sc), round(plate.height * sc)), Image.LANCZOS)
x0 = (pl.width - W) // 2; y0 = int((pl.height - H) * 0.55)
base = pl.crop((x0, y0, x0 + W, y0 + H))

# quiet the top zone a touch so the title sits on calm dark, without a visible band
y = np.arange(H, dtype=np.float32)
bump = np.exp(-((y - 420) / 260) ** 2)                 # smooth, no edges: deepest behind the title
a = np.asarray(base).astype(np.float32) * (1 - 0.38 * bump)[:, None, None]
base = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(lay)
title_f = ImageFont.truetype(f'{ASSETS}/fonts/CormorantGaramond-Bold.ttf', 150)
sub_f = ImageFont.truetype(f'{ASSETS}/fonts/CormorantGaramond-Bold.ttf', 46)


def tracked(draw, text, font, y, fill, track, shadow=None):
    widths = [draw.textlength(ch, font=font) for ch in text]
    total = sum(widths) + track * (len(text) - 1)
    x = (W - total) / 2
    for ch, w in zip(text, widths):
        if shadow:
            draw.text((x, y), ch, font=font, fill=shadow, stroke_width=8, stroke_fill=shadow)
        draw.text((x, y), ch, font=font, fill=fill)
        x += w + track


shadow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(shadow)
tracked(sd, 'RESONANCE', title_f, 300, (8, 6, 5, 200), 14, shadow=(8, 6, 5, 200))
tracked(sd, 'HOLD YOUR NOTE', sub_f, 482, (8, 6, 5, 200), 16, shadow=(8, 6, 5, 200))
shadow = shadow.filter(ImageFilter.GaussianBlur(10))
tracked(d, 'RESONANCE', title_f, 300, (233, 196, 106, 255), 14)        # #E9C46A, passes the hub contrast rule
tracked(d, 'HOLD YOUR NOTE', sub_f, 482, (245, 242, 235, 235), 16)     # cream

# the official emblem, exact, with a soft gold glow and a contact shadow on the stone
em = Image.open(f'{ASSETS}/brand/ndch_emblem_gold_rgba.png').convert('RGBA')
ew = 210; em = em.resize((ew, round(em.height * ew / em.width)), Image.LANCZOS)
ex, ey = (W - ew) // 2, int(H * float(sys.argv[4] if len(sys.argv) > 4 else 0.72)) - em.height // 2
glow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); glow.alpha_composite(em, (ex, ey))
glow = glow.filter(ImageFilter.GaussianBlur(22)); glow = ImageEnhance.Brightness(glow).enhance(0.8)
cshadow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
cs = Image.new('RGBA', em.size, (0, 0, 0, 0)); cs.putalpha(em.split()[3].point(lambda v: int(v * 0.7)))
cshadow.alpha_composite(cs, (ex + 4, ey + 8)); cshadow = cshadow.filter(ImageFilter.GaussianBlur(6))

out = base.convert('RGBA')
for layer in (shadow, lay, cshadow, glow):
    out.alpha_composite(layer)
out.alpha_composite(em, (ex, ey))
out.convert('RGB').save(sys.argv[2], quality=95)
print('wrote', sys.argv[2])
