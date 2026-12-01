"""Captions, corner tag and mark for FREQ cut-paper frames (the caption law: cream body,
gold key word, soft dark shadow on every word)."""
from __future__ import annotations

import os
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
FONT = os.path.join(ROOT, 'assets', 'fonts', 'NDCHFreqSerif-Regular.ttf')
MARK = os.path.join(ROOT, 'assets', 'brand', 'flat', 'ndch_mark_flat_gold_512.png')
CREAM = (246, 242, 238)
GOLD = (233, 196, 106)


@lru_cache(None)
def font(px: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT, px)


def _layout(lines, px, tracking=0):
    """lines: list of list of (text, colour, alpha). Returns placed runs and block size."""
    f = font(px)
    asc, desc = f.getmetrics()
    lh = int(px * 1.06)
    rows = []
    for runs in lines:
        x = 0
        placed = []
        for txt, col, a in runs:
            w = f.getlength(txt) + tracking * len(txt)
            placed.append((x, txt, col, a))
            x += w
        rows.append((x, placed))
    return rows, lh, f


def caption(img: Image.Image, lines, cx: int, cy: int, px: int = 118, shadow=0.75, tracking=0, alpha=1.0):
    """Centre a block of lines on (cx, cy). Each run can fade on its own (the Up reveals)."""
    if alpha <= 0:
        return img
    rows, lh, f = _layout(lines, px, tracking)
    W, H = img.size
    total = lh * len(rows)
    top = cy - total / 2
    txt = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sh = Image.new('L', (W, H), 0)
    dt = ImageDraw.Draw(txt)
    ds = ImageDraw.Draw(sh)
    for i, (rw, placed) in enumerate(rows):
        y = top + i * lh
        x0 = cx - rw / 2
        for x, t, col, a in placed:
            a = max(0.0, min(1.0, a * alpha))
            if a <= 0:
                continue
            if tracking:
                xx = x0 + x
                for ch in t:
                    dt.text((xx, y), ch, font=f, fill=col + (int(255 * a),))
                    ds.text((xx, y), ch, font=f, fill=int(255 * a))
                    xx += f.getlength(ch) + tracking
            else:
                dt.text((x0 + x, y), t, font=f, fill=col + (int(255 * a),))
                ds.text((x0 + x, y), t, font=f, fill=int(255 * a))
    # soft dark shadow: a wide blur and a tight one
    wide = sh.filter(ImageFilter.GaussianBlur(px * 0.22))
    tight = sh.filter(ImageFilter.GaussianBlur(px * 0.05))
    base = np.asarray(img, np.float32)
    k = np.clip(np.asarray(wide, np.float32) / 255.0 * 0.85 + np.asarray(tight, np.float32) / 255.0 * 0.6, 0, 1) * shadow
    base *= (1 - k[..., None])
    out = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8), 'RGB').convert('RGBA')
    out.alpha_composite(txt)
    return out.convert('RGB')


def hook_lines(alpha=1.0):
    return [[('I master my ', CREAM, alpha), ('focus', GOLD, alpha)], [('and actions', CREAM, alpha)]]


def up_lines(n_shown: float):
    """Seven 'up' hits over two lines; n_shown may be fractional for the fade-in of the next hit."""
    words = ['Up, ', 'up, ', 'up, ', 'up,', 'up, ', 'up, ', 'up!']
    runs = []
    for i, w in enumerate(words):
        a = max(0.0, min(1.0, n_shown - i))
        runs.append((w, GOLD if i == 6 else CREAM, a))
    return [runs[:4], runs[4:]]


@lru_cache(None)
def _mark(px: int):
    m = Image.open(MARK).convert('RGBA')
    return m.resize((px, px), Image.LANCZOS)


def corner(img: Image.Image, label='NDCH FREQ 002', vertical=True, alpha=0.9):
    """Series tag small in the top-left, flat gold mark top-right; clear of the platform UI."""
    W, H = img.size
    out = img.convert('RGBA')
    px = 30 if vertical else 26
    y = 196 if vertical else 54
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    f = font(px)
    x = 64 if vertical else 70
    for ch in label:
        d.text((x, y), ch, font=f, fill=GOLD + (int(220 * alpha),))
        x += f.getlength(ch) + px * 0.42
    out.alpha_composite(lay)
    mpx = 74 if vertical else 64
    m = _mark(mpx).copy()
    a = np.asarray(m.split()[3], np.float32) * alpha * 0.92
    m.putalpha(Image.fromarray(a.astype(np.uint8)))
    out.alpha_composite(m, (W - mpx - 58, y - 22 if vertical else y - 18))
    return out.convert('RGB')


def corner_layer(W: int, H: int, vertical=True, alpha=1.0, label='NDCH FREQ 002') -> Image.Image:
    """The corner tag and mark alone, on a transparent layer, for ffmpeg to lay over the plates."""
    base = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    px = 30 if vertical else 26
    y = 196 if vertical else 54
    f = font(px)
    x = 64 if vertical else 70
    # a soft shadow under the tag keeps it legible on the gold drop
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ds = ImageDraw.Draw(sh)
    xs = x
    for ch in label:
        ds.text((xs + 2, y + 3), ch, font=f, fill=(0, 0, 0, 150))
        xs += f.getlength(ch) + px * 0.42
    sh = sh.filter(ImageFilter.GaussianBlur(3))
    # and a wide, soft dark halo, so the tag and mark hold over the bright gold after the drop
    halo = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    dh = ImageDraw.Draw(halo)
    xs = x
    for ch in label:
        dh.text((xs, y), ch, font=f, fill=(11, 13, 14, 255), stroke_width=7, stroke_fill=(11, 13, 14, 255))
        xs += f.getlength(ch) + px * 0.42
    for ch in label:
        d.text((x, y), ch, font=f, fill=GOLD + (int(220 * alpha),))
        x += f.getlength(ch) + px * 0.42
    mpx = 74 if vertical else 64
    m = _mark(mpx).copy()
    mpos = (W - mpx - 58, y - 22 if vertical else y - 18)
    mh = Image.new('L', (W, H), 0)
    mh.paste(m.split()[3], mpos)
    mh = mh.filter(ImageFilter.MaxFilter(13))
    halo.paste((11, 13, 14, 255), (0, 0), mh)
    ha = np.asarray(halo.split()[3].filter(ImageFilter.GaussianBlur(10)), np.float32) * 0.72 * alpha
    halo.putalpha(Image.fromarray(ha.astype(np.uint8)))
    base.alpha_composite(halo)
    base.alpha_composite(sh)
    base.alpha_composite(lay)
    a = np.asarray(m.split()[3], np.float32) * alpha * 0.92
    m.putalpha(Image.fromarray(a.astype(np.uint8)))
    base.alpha_composite(m, mpos)
    return base
