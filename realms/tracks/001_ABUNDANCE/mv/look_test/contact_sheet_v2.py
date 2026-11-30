#!/usr/bin/env python3
"""Look test v2 (after review): the five animate frames, two of them new (a close-up and the bridge),
captioned with overlay.py. usage: contact_sheet_v2.py <frames dir> <out.jpg>"""
import sys
from PIL import Image, ImageDraw, ImageFont
O, OUT = sys.argv[1], sys.argv[2]
ROOT = __file__.rsplit('/realms/', 1)[0]
cells = [('1_0m02_intro', '0:02 intro · home shot'), ('2_0m36_closeup', '0:35.9 verse 1 · close-up (new)'),
         ('3_1m13_chorus1', '1:12.6 chorus 1 · wide of the room'), ('4_3m28_bridge', '3:27.9 bridge · chair by the window (new)'),
         ('5_3m58_final-chorus', '3:58.4 final chorus · in bloom')]
tw, th, g, lab = 800, 450, 24, 40
W = 3 * tw + 4 * g; H = 90 + 2 * (lab + th + g) + g
im = Image.new('RGB', (W, H), (28, 27, 26)); d = ImageDraw.Draw(im)
f = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf', 21)
fb = ImageFont.truetype(f'{ROOT}/assets/fonts/CormorantGaramond-Bold.ttf', 44)
d.text((g, 20), 'REALMS 001 · ABUNDANCE · look test v2 · animate (cut paper) · times from the aligned master', font=fb, fill=(245, 242, 235))
for i, (stem, cap) in enumerate(cells):
    r, c = divmod(i, 3)
    x = g + c * (tw + g) + (0 if r == 0 else (tw + g) // 2); y = 90 + r * (lab + th + g)
    d.text((x, y + 10), cap, font=f, fill=(233, 196, 106) if 'new' in cap else (245, 242, 235))
    im.paste(Image.open(f'{O}/{stem}.png').convert('RGB').resize((tw, th), Image.LANCZOS), (x, y + lab))
im.save(OUT, quality=88)
print(OUT, im.size)
