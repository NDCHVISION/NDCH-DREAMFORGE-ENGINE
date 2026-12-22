"""FREQ 005 large-text covers: ChatGPT art (9.37, Dec 21 2026) + the real NDCH mark; the vertical reuses its scene.
    python affirm005.py CHATGPT.png OUT_DIR
"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HUB = os.environ.get('HUB') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
MARK = os.path.join(HUB, 'assets/brand/flat/ndch_mark_flat_gold_512.png')
ANTON = '/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
GOLD = (255, 214, 10); WHITE = (255, 255, 255); INK = (10, 9, 8)

def mark(im, px, x, y):
    m = Image.open(MARK).convert('RGBA'); m = m.crop(m.getbbox()); m = m.resize((px, round(px * m.height / m.width)), Image.LANCZOS)
    pad = 60; a = Image.new('L', (m.width + 2 * pad, m.height + 2 * pad)); a.paste(m.getchannel('A'), (pad, pad))
    a = a.filter(ImageFilter.GaussianBlur(18)).point(lambda v: min(255, int(v * 1.6)))
    s = Image.new('RGBA', a.size, (0, 0, 0, 255)); s.putalpha(a)
    im.paste(s, (x - pad, y - pad), s); im.paste(m, (x, y), m)

def fit(s, w):
    px = 20
    while True:
        b = ImageFont.truetype(ANTON, px + 2).getbbox(s)
        if b[2] - b[0] > w: return ImageFont.truetype(ANTON, px)
        px += 2

def save(im, p):
    im.convert('RGB').save(p, quality=93, subsampling=0); print(p, os.path.getsize(p))

def main(src, out):
    os.makedirs(out, exist_ok=True)
    s = Image.open(src).convert('RGB')
    h = s.resize((1920, 1080), Image.LANCZOS).convert('RGBA'); mark(h, 150, 1920 - 150 - 50, 46)
    save(h, os.path.join(out, 'FREQ_005_I_PRIORITIZE_MYSELF_affirmations_horizontal.jpg'))
    # vertical: scene (right part of the art) below, text above
    W, H = 1080, 1920
    sc = s.crop((1092, 0, 1672, 941)); k = W / sc.width; sc = sc.resize((W, round(sc.height * k)), Image.LANCZOS)
    v = Image.new('RGB', (W, H), (6, 6, 5)); top = 1075 - round(205 * k)  # his head starts just below the title
    a = np.ones((sc.height, W), np.float32); f = 330; a[:f] = np.linspace(0, 1, f)[:, None] ** 1.3
    v.paste(sc, (0, top), Image.fromarray((a * 255).astype(np.uint8))); v = v.convert('RGBA')
    lay = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(lay); x, w, y = 100, W - 200, 372
    for t, c in (('I PRIORITIZE', WHITE), ('MYSELF', GOLD)):
        fo = fit(t, w); b = fo.getbbox(t); d.text((x - b[0], y - b[1]), t, font=fo, fill=c); y += b[3] - b[1] + 28
    fo = fit('AFFIRMATIONS', w - 50); b = fo.getbbox('AFFIRMATIONS'); bh = b[3] - b[1] + 50
    d.rectangle((x, y, x + w, y + bh), fill=GOLD)
    d.text((x + (w - b[2] + b[0]) / 2 - b[0], y + 25 - b[1]), 'AFFIRMATIONS', font=fo, fill=INK)
    g = np.zeros((H, W), np.float32); g[1640:] = np.linspace(0, .85, H - 1640)[:, None]
    bk = Image.new('RGBA', (W, H), (6, 6, 5, 255)); bk.putalpha(Image.fromarray((g * 255).astype(np.uint8))); v.alpha_composite(bk)
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 255)); sh.putalpha(lay.getchannel('A').filter(ImageFilter.GaussianBlur(20)))
    v.alpha_composite(sh); v.alpha_composite(lay); mark(v, 100, (W - 100) // 2, 250)
    print('text ends', y + bh, 'scene top', top)
    save(v, os.path.join(out, 'FREQ_005_I_PRIORITIZE_MYSELF_affirmations_vertical.jpg'))

if __name__ == '__main__': main(sys.argv[1], sys.argv[2])
