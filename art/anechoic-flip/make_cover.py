#!/usr/bin/env python3
"""Cover for an NDCH artifact short: one act, one huge title, nothing else. Rules: docs/ARTIFACT_SHORTS.md

    python3 -I art/anechoic-flip/make_cover.py PLATE.png TITLE OUT.jpg
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
FONT = str(ROOT / "assets/fonts/CormorantGaramond-Bold.ttf")
W, H, LEFT, WIDE, BASE, BONE = 1080, 1920, 72, 936, 1600, (242, 232, 212)

plate, title, out = sys.argv[1:4]
im = Image.open(plate).convert("RGB").resize((W, H), Image.LANCZOS); a = np.asarray(im).astype(np.float32)
glow = np.asarray(im.point(lambda v: max(0, v - 190) * 4).filter(ImageFilter.GaussianBlur(14))).astype(np.float32)
a = 255 - (255 - a) * (255 - .45 * glow) / 255                                  # glow on the sparks and the hottest metal
a = 255 * np.clip(a / 255, 0, 1) ** .90                                         # a little lift, so it holds at thumbnail size
size = 560
while True:                                                                      # the largest size that fits the width, up to a fixed cap height
    f = ImageFont.truetype(FONT, size); x0, y0, x1, y1 = f.getbbox(title, anchor="ls")
    if x1 - x0 <= WIDE and y1 - y0 <= 300:
        break
    size -= 2
top = BASE + y0
v = np.clip((top + 10 - np.arange(H)) / 170, 0, 1); a *= (.10 + .90 * v * v * (3 - 2 * v))[:, None, None]
img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(img)
d.text((LEFT + (WIDE - (x1 - x0)) / 2 - x0, BASE), title, font=f, fill=BONE, anchor="ls")
img.save(out, quality=95, subsampling=0); print(title, "size", size, "cap", y1 - y0, "width", x1 - x0)
