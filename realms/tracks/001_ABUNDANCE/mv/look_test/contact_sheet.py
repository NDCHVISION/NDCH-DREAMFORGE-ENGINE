#!/usr/bin/env python3
"""Lay the six look-test frames side by side, labelled by engine and timestamp. usage: contact_sheet.py <frames dir>"""
import sys
from PIL import Image, ImageDraw, ImageFont
O = sys.argv[1]
ROOT = __file__.rsplit('/realms/', 1)[0]
cols = [('1_0m05_intro', '≈0:05 intro · "Light on the glass..."'), ('2_1m16_chorus1', '≈1:16 chorus 1 · "This is abundance, an open room,"'), ('3_3m58_final-chorus', '≈3:58 final chorus · "I keep the books and I ring the bell."')]
rows = [('animate', 'cut paper'), ('anidoodle', 'folk-tale gouache')]
tw, th, g, lab, side = 800, 450, 24, 40, 280
W = side + 3 * tw + 4 * g; H = 80 + 2 * (lab + th + g) + g
im = Image.new('RGB', (W, H), (28, 27, 26)); d = ImageDraw.Draw(im)
f = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf', 21)
fb = ImageFont.truetype(f'{ROOT}/assets/fonts/CormorantGaramond-Bold.ttf', 44)
fr = ImageFont.truetype(f'{ROOT}/assets/fonts/CormorantGaramond-Bold.ttf', 38)
d.text((g, 18), 'REALMS 001 · ABUNDANCE · look test · same concept, two engines', font=fb, fill=(245, 242, 235))
for r, (key, style) in enumerate(rows):
    y = 80 + r * (lab + th + g)
    d.text((g, y + lab + th // 2 - 30), key.upper(), font=fr, fill=(233, 196, 106)); d.text((g, y + lab + th // 2 + 20), style, font=f, fill=(245, 242, 235))
    for c, (stem, cap) in enumerate(cols):
        x = side + g + c * (tw + g)
        d.text((x, y + 10), f'{key} · {cap}', font=f, fill=(245, 242, 235))
        im.paste(Image.open(f'{O}/{key}_{stem}.png').resize((tw, th), Image.LANCZOS), (x, y + lab))
im.save(f'{O}/contact_sheet_001_abundance_look.jpg', quality=92)
print(im.size)
