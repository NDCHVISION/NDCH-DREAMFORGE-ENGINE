"""THE RECALL S4: set the type and the emblem over the ChatGPT artwork (art is textless, 2:3).

Outputs per slide:
  carousel  1080x1350 (4:5) for Instagram / Facebook
  tiktok    1080x1920 (9:16), full bleed: the art itself, extended into dark at top and bottom,
            type kept inside TikTok's safe area (clear of the right-hand buttons and the caption)
Usage: python3 layout.py <art.png> <slide_no 1-10> <out_prefix> [crop_y]
"""
import sys, json, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HUB = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SERIF = f'{HUB}/assets/fonts/CormorantGaramond-Regular.ttf'
SERIF_B = f'{HUB}/assets/fonts/CormorantGaramond-Bold.ttf'
EMBLEM = f'{HUB}/assets/brand/ndch_emblem_gold_rgba.png'
LINES = json.load(open(os.path.join(os.path.dirname(__file__), 'lines.json')))
ROMAN = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X']
GOLD = (214, 172, 98)
BONE = (238, 230, 214)


def tracked(draw, xy, text, font, fill, track, anchor_center=True):
    w = sum(draw.textlength(c, font=font) for c in text) + track * (len(text) - 1)
    x, y = xy
    if anchor_center:
        x -= w / 2
    for c in text:
        draw.text((x, y), c, font=font, fill=fill)
        x += draw.textlength(c, font=font) + track
    return w


def shadowed(base, fn):
    """draw with a soft dark shadow under the type, so it reads on any art"""
    sh = Image.new('RGBA', base.size, (0, 0, 0, 0))
    fn(ImageDraw.Draw(sh), (0, 0, 0, 200))
    sh = sh.filter(ImageFilter.GaussianBlur(6))
    base.alpha_composite(sh)
    top = Image.new('RGBA', base.size, (0, 0, 0, 0))
    fn(ImageDraw.Draw(top), None)
    base.alpha_composite(top)


def type_layer(base, n, header_y, lines_y, left_x, mark_right, mark_y, scale=1.0, line_px=44):
    W, H = base.size
    hdr = 'THE RECALL  ·  SEASON 4' if n == 1 else f'THE RECALL  ·  {ROMAN[n - 1]}'
    f_hdr = ImageFont.truetype(SERIF_B, int(30 * scale))
    f_line = ImageFont.truetype(SERIF, int(line_px * scale))
    f_mark = ImageFont.truetype(SERIF_B, int(30 * scale))
    lines = LINES[str(n)]

    def draw_all(d, shadow):
        tracked(d, (W / 2, header_y), hdr, f_hdr, shadow or GOLD, int(9 * scale))
        y = lines_y
        for ln in lines:
            d.text((left_x, y), ln, font=f_line, fill=shadow or BONE)
            y += int(line_px * 1.13 * scale)
        tw = sum(d.textlength(c, font=f_mark) for c in 'NDCH') + 6 * scale * 3
        tracked(d, (mark_right - tw, mark_y), 'NDCH', f_mark, shadow or GOLD, int(6 * scale), anchor_center=False)
    shadowed(base, draw_all)
    # the official emblem, left of the wordmark
    em = Image.open(EMBLEM).convert('RGBA')
    eh = int(34 * scale)
    em = em.resize((int(em.width * eh / em.height), eh), Image.LANCZOS)
    d = ImageDraw.Draw(base)
    tw = sum(d.textlength(c, font=f_mark) for c in 'NDCH') + 6 * scale * 3
    ex = int(mark_right - tw - em.width - 10 * scale)
    base.alpha_composite(em, (ex, int(mark_y + 4 * scale)))
    return base


# per-slide framing for the 4:5 carousel: (scale, crop_y, lines_y). Default: full width, crop 200 from the top.
FIT = {2: (1.0, 110, 1150), 3: (1.0, 110, 1150), 6: (1.0, 40, 1150), 7: (1.0, 60, 1150), 8: (1.0, 120, 1150), 9: (1.0, 40, 1150), 10: (0.86, 0, 1150)}


def _fit(art, scale):
    """scale the art down inside a 1080-wide canvas, extending its own left/right edges (blurred) into the margins"""
    w = int(1080 * scale)
    a = art.resize((w, int(art.height * w / art.width)), Image.LANCZOS)
    H = a.height
    bg = art.resize((1080, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(30))
    bg = Image.eval(bg, lambda v: int(v * 0.6))
    ox = (1080 - w) // 2
    m = np.ones((H, w), np.float32)
    f = 40
    m[:, :f] *= np.linspace(0, 1, f)[None, :]
    m[:, -f:] *= np.linspace(1, 0, f)[None, :]
    ar = a.convert('RGBA'); ar.putalpha(Image.fromarray((m * 255).astype(np.uint8)))
    bg = bg.convert('RGBA'); bg.alpha_composite(ar, (ox, 0))
    return bg.convert('RGB')


def carousel(art, n, crop_y=None):
    scale, cy, lines_y = FIT.get(n, (1.0, 200, 1150))
    a = _fit(art, scale) if scale < 1 else art.resize((1080, int(art.height * 1080 / art.width)), Image.LANCZOS)
    crop_y = cy if crop_y is None else crop_y
    c = a.crop((0, crop_y, 1080, crop_y + 1350)).convert('RGBA')
    # a quiet fade into black under the lines, as in Season 1
    g = np.zeros((1350, 1080, 4), np.uint8)
    ramp = np.clip((np.arange(1350) - 960) / 300, 0, 1) ** 1.4 * 215
    g[..., 3] = ramp[:, None].astype(np.uint8)
    c.alpha_composite(Image.fromarray(g, 'RGBA'))
    top = np.zeros((1350, 1080, 4), np.uint8)
    top[..., 3] = (np.clip(1 - np.arange(1350) / 170, 0, 1) ** 1.2 * 215)[:, None].astype(np.uint8)
    c.alpha_composite(Image.fromarray(top, 'RGBA'))
    return type_layer(c, n, header_y=26, lines_y=lines_y, left_x=58, mark_right=1024, mark_y=max(1272, lines_y + 122)).convert('RGB')


def tiktok(art, n):
    a = art.resize((1080, int(art.height * 1080 / art.width)), Image.LANCZOS)   # 1080x1620
    canvas = Image.new('RGBA', (1080, 1920), (0, 0, 0, 255))
    oy = 0     # art at the top: TikTok's top bar covers only the art's empty top 9%; lines sit below every subject
    # extend the art's own edges into the bands, blurred and darkened, so it reads full bleed
    bg = a.resize((1080, 1920), Image.LANCZOS).filter(ImageFilter.GaussianBlur(40))
    bg = Image.eval(bg, lambda v: int(v * 0.35)).convert('RGBA')
    canvas.alpha_composite(bg)
    m = np.ones((a.height, 1080), np.float32)
    f = 110
    m[-f:] *= np.linspace(1, 0, f)[:, None]
    ar = a.convert('RGBA'); ar.putalpha(Image.fromarray((m * 255).astype(np.uint8)))
    canvas.alpha_composite(ar, (0, oy))
    # TikTok safe area: header below the top bar, lines above the caption, clear of the right buttons
    g = np.zeros((1920, 1080, 4), np.uint8)
    g[..., 3] = (np.clip((np.arange(1920) - 1180) / 260, 0, 1) ** 1.3 * 225)[:, None].astype(np.uint8)
    canvas.alpha_composite(Image.fromarray(g, 'RGBA'))
    top = np.zeros((1920, 1080, 4), np.uint8)
    top[..., 3] = (np.clip(1 - (np.arange(1920) - 60) / 220, 0, 1) ** 1.2 * 200)[:, None].astype(np.uint8)
    canvas.alpha_composite(Image.fromarray(top, 'RGBA'))
    return type_layer(canvas, n, header_y=150, lines_y=1385, left_x=64, mark_right=900, mark_y=1500, line_px=44).convert('RGB')


if __name__ == '__main__':
    src, n, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    cy = int(sys.argv[4]) if len(sys.argv) > 4 else None
    art = Image.open(src).convert('RGB')
    carousel(art, n, cy).save(out + '.png')
    tiktok(art, n).save(out + '_tiktok_916.jpg', quality=94)
