#!/usr/bin/env python3
"""NDCH overlay for the REALMS 001 look-test stills: the caption and the flat mark, drawn the way the REALMS Remotion
template draws them (remotion/src/realms/Captions.tsx and LogoMark.tsx), so both engines are judged on the art alone.

Caption: Cormorant Garamond Bold 88 px, cream #F5F2EB, centred, bottom 15%, a soft dark radial pool behind it and a
soft dark shadow on every glyph. Mark: flat cream mark (the song is bright), 76 px box, bottom-right 34/42 px, 80%.
It also measures the caption contrast against what is actually behind the glyphs (target 4.5:1 or better).

usage: overlay.py <in.png> <out.png> "<caption line>"
"""
import sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import numpy as np

ROOT = __file__.rsplit('/realms/', 1)[0]
FONT = f'{ROOT}/assets/fonts/CormorantGaramond-Bold.ttf'
MARK = f'{ROOT}/assets/brand/flat/ndch_mark_flat_cream_512.png'
CREAM = (245, 242, 235)
SIZE, CAP_BOTTOM, POOL = 88, 0.15, 0.42


def lum(rgb):
    c = rgb / 255.0
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * c[..., 0] + 0.7152 * c[..., 1] + 0.0722 * c[..., 2]


def main(src, out, text):
    im = Image.open(src).convert('RGB')
    W, H = im.size
    font = ImageFont.truetype(FONT, SIZE)
    # wrap at 74% of the width, as the template's flex-wrap does; lines stack up from the caption baseline
    lines, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if cur and font.getlength(t) > W * 0.74: lines.append(cur); cur = w
        else: cur = t
    lines.append(cur)
    lh = SIZE * 1.08
    asc = font.getbbox('Ag')[1]
    base_bottom = H * (1 - CAP_BOTTOM)
    tw = max(font.getlength(l) for l in lines)
    th = lh * (len(lines) - 1) + (font.getbbox('Ag')[3] - asc)
    # the soft dark pool
    pool = Image.new('L', (W, H), 0)
    px0, py0, px1, py1 = (W - tw) / 2 - SIZE * 0.55, base_bottom - th - SIZE * 0.32, (W + tw) / 2 + SIZE * 0.55, base_bottom + SIZE * 0.32
    cx, cy, rx, ry = (px0 + px1) / 2, (py0 + py1) / 2, (px1 - px0) / 2, (py1 - py0) / 2
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2)
    a = np.interp(d, [0, 0.6, 1.0], [POOL, POOL * 0.55, 0.0])
    a = np.array(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(14))) / 255.0
    arr = np.asarray(im).astype(float)
    dark = np.array([15, 14, 13], float)
    arr = arr * (1 - a[..., None]) + dark * a[..., None]
    # the glyph shadow: a tight dark halo, a wider soft one, and a small drop
    mask = Image.new('L', (W, H), 0)
    dr = ImageDraw.Draw(mask)
    for i, l in enumerate(lines):
        dr.text(((W - font.getlength(l)) / 2, base_bottom - th - asc + i * lh), l, font=font, fill=255)
    m = np.asarray(mask) / 255.0
    for blur, alpha, dy in ((2, 0.95, 0), (8, 0.75, 0), (0, 0.75, 3), (7, 0.42, 2)):
        sh = Image.fromarray((m * 255).astype(np.uint8))
        if dy: sh = sh.transform(sh.size, Image.AFFINE, (1, 0, 0, 0, 1, -dy))
        if blur: sh = sh.filter(ImageFilter.GaussianBlur(blur))
        s = np.minimum(1, np.asarray(sh) / 255.0 * (2.2 if blur else 1)) * alpha
        arr = arr * (1 - s[..., None]) + dark * s[..., None]
    # contrast: cream against what sits behind the glyphs (a 6 px ring round each glyph, after pool and shadow)
    ring = np.asarray(mask.filter(ImageFilter.MaxFilter(13))) / 255.0
    behind = (ring > 0.5) & (m < 0.05)
    Lb = lum(arr[behind])
    Lc = lum(np.array(CREAM, float))
    ratio_worst = (Lc + 0.05) / (np.percentile(Lb, 99) + 0.05)
    ratio_med = (Lc + 0.05) / (np.median(Lb) + 0.05)
    arr = arr * (1 - m[..., None]) + np.array(CREAM, float) * m[..., None]
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    # the flat mark, bottom-right
    mk = Image.open(MARK).convert('RGBA').resize((76, 76), Image.LANCZOS)
    alpha = mk.getchannel('A').point(lambda v: int(v * 0.8))
    shadow = Image.new('RGBA', mk.size, (15, 14, 13, 0)); shadow.putalpha(alpha.filter(ImageFilter.GaussianBlur(4)).point(lambda v: int(v * 0.55)))
    mk.putalpha(alpha)
    pos = (W - 42 - 76, H - 34 - 76)
    im = im.convert('RGBA'); im.alpha_composite(shadow, pos); im.alpha_composite(mk, pos)
    im.convert('RGB').save(out)
    print(f'{out}: caption contrast worst {ratio_worst:.1f}:1, median {ratio_med:.1f}:1')


if __name__ == '__main__':
    main(*sys.argv[1:4])
