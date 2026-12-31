#!/usr/bin/env python3
"""ANECHOIC flip: two TikTok photo slides (1080x1920), one Blender bell in two poses.

    python3 art/anechoic-flip/blender/bell.py strike art/anechoic-flip/plates/strike.png 100 150
    python3 art/anechoic-flip/blender/bell.py still  art/anechoic-flip/plates/still.png 100 150
    python3 -I art/anechoic-flip/make_flip.py        # plates -> finished slides

Both slides get the same fade, type size, left edge and line spacing.
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
FONT = HERE.parents[1] / "assets/fonts/CormorantGaramond-Bold.ttf"
W, H = 1080, 1920
SCALE, OX, OY = 0.93, 48, 92                                             # same framing for both plates
SIZE, LEAD, TX, TY = 98, 100, 502, 258
IVORY = (242, 232, 212)


def finish(plate, lines, out):
    src = Image.open(HERE / "plates" / plate).convert("RGB")
    im = Image.new("RGB", (W, H))
    im.paste(src.resize((round(W * SCALE), round(H * SCALE)), Image.LANCZOS), (OX, OY))
    a = np.asarray(im).astype(np.float32)
    bloom = np.asarray(im.point(lambda v: max(0, v - 215) * 5).filter(ImageFilter.GaussianBlur(9))).astype(np.float32)
    a = 255 - (255 - a) * (255 - .32 * bloom) / 255                      # a little glow on the hottest metal only
    f = np.clip((np.arange(H) - 100) / 700, 0, 1)
    a *= (f * f * (3 - 2 * f))[:, None, None]                            # the chain comes down out of the dark
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d, font = ImageDraw.Draw(img), ImageFont.truetype(str(FONT), SIZE)
    for i, t in enumerate(lines):
        assert TX + d.textlength(t, font) < W - 150, t                    # clear of TikTok's right-hand buttons
        d.text((TX, TY + i * LEAD), t, font=font, fill=IVORY)
    img.save(HERE / out, optimize=True)


if __name__ == "__main__":
    finish("strike.png", ["You kept", "explaining", "yourself."], "ANECHOIC_flip_01_strike.png")
    finish("still.png", ["Then you", "let them", "be wrong", "about you."], "ANECHOIC_flip_02_still.png")
