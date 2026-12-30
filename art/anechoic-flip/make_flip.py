#!/usr/bin/env python3
"""ANECHOIC flip: two TikTok photo slides (1080x1920), same frame, one change.

    python3 -I art/anechoic-flip/make_flip.py   # plates/ -> finished slides

Both plates (ChatGPT stills, no text) get the identical scale, offset and edge treatment, so the swipe
reads as one shot. Text sits right of the chain and above the bell, clear of
TikTok's top bar, right-hand buttons and caption.
"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
W, H = 1080, 1920
SCALE, OX, OY = 1.10, 112, 44       # same for both slides
FONT = ROOT / "assets/fonts/CormorantGaramond-Bold.ttf"
SIZE, LEAD, TX, TY = 104, 108, 466, 250
IVORY = (242, 232, 212)
SLIDES = {
    "01_strike": ["You kept", "explaining", "yourself."],
    "02_still": ["Then you", "let them", "be wrong", "about you."],
}


def finish(name, lines):
    im = np.asarray(Image.open(HERE / f"plates/{name}.png").convert("RGB")).astype(np.float32)
    h, w, _ = im.shape
    # Room to the left: mirror the wall, fade it out, and stop above the rim so no metal or dust repeats.
    pad = int(OX / SCALE) + 2
    x = np.linspace(0, 1, pad)[None, :, None]
    y = np.clip((960 - np.arange(h)) / 160, 0, 1)[:, None, None]
    left = im[:, :pad][:, ::-1] * x**1.6 * y
    # The wall's own first pixels fade where nothing is mirrored next to them.
    full = np.concatenate([left, im], axis=1)
    img = Image.fromarray(full.clip(0, 255).astype(np.uint8))
    img = img.resize((round(img.width * SCALE), round(h * SCALE)), Image.LANCZOS)
    out = Image.new("RGB", (W, H))
    out.paste(img, (OX - round(pad * SCALE), OY))
    # Top and bottom melt into black.
    a = np.asarray(out).astype(np.float32)
    r = np.arange(H)
    a *= (np.clip((r - OY - 66) / 150, 0, 1) * np.clip((H - 60 - r) / 160, 0, 1))[:, None, None]
    out = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    d = ImageDraw.Draw(out)
    f = ImageFont.truetype(str(FONT), SIZE)
    for i, t in enumerate(lines):
        assert TX + d.textlength(t, f) < W - 70, t
        d.text((TX, TY + i * LEAD), t, font=f, fill=IVORY)
    out.save(HERE / f"ANECHOIC_flip_{name}.png", optimize=True)


if __name__ == "__main__":
    for n, l in SLIDES.items():
        finish(n, l)
