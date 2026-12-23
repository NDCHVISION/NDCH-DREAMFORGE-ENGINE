"""NDCH X profile banner: ChatGPT background (no text) + the real NDCH emblem + type set in code. Run from the repo root."""
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
import numpy as np
W, H = 3000, 1000
CX, FONT = 1588, 'assets/fonts/CormorantGaramond-Bold.ttf'
bg = Image.open('docs/x-banner/x_banner_bg.png').convert('RGB')
s = max(W / bg.width, H / bg.height); bg = bg.resize((round(bg.width * s), round(bg.height * s)), Image.LANCZOS)
x = (bg.width - W) // 2; y = (bg.height - H) // 2; im = bg.crop((x, y, x + W, y + H)).filter(ImageFilter.UnsharpMask(2, 60, 2))
def gold(mask):                                             # burnished gold, lighter at the top
    g = np.linspace(0, 1, H)[:, None]; ys = np.where(np.asarray(mask).max(1) > 0)[0]
    t = np.clip((np.arange(H) - ys[0]) / max(1, ys[-1] - ys[0]), 0, 1)[:, None, None]
    c = np.array([255, 226, 150]) * (1 - t) + np.array([196, 138, 48]) * t
    return Image.fromarray(np.broadcast_to(c, (H, W, 3)).astype('uint8'))
def spaced(txt, size, track, cy):
    f = ImageFont.truetype(FONT, size); w = sum(f.getlength(c) for c in txt) + track * (len(txt) - 1)
    m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m); px = CX - w / 2
    for c in txt: d.text((px, cy), c, font=f, fill=255, anchor='lm'); px += f.getlength(c) + track
    return m, w
em = Image.open('assets/brand/ndch_emblem_gold_rgba.png'); em = em.crop(em.getchannel('A').getbbox())
eh = 190; em = em.resize((round(em.width * eh / em.height), eh), Image.LANCZOS)
ta, wa = spaced('VISUAL', 138, 42, 385)
tb, w1 = spaced('PHILOSOPHY', 138, 10, 515)
t1 = ImageChops.lighter(ta, tb)                             # stacked: it sits in the open sky between the man and the face
t2, w2 = spaced('CINEMATIC STOICISM', 47, 17, 655)
rule = Image.new('L', (W, H), 0); rx = np.arange(W); a = np.clip(1 - np.abs(rx - CX) / (w1 / 2), 0, 1) ** .6 * 255
r = np.zeros((H, W), 'uint8'); r[597:600] = a.astype('uint8'); rule = Image.fromarray(r)
ema = Image.new('L', (W, H), 0); ex = CX - em.width // 2; ey = 105; ema.paste(em.getchannel('A'), (ex, ey))
allm = ImageChops.lighter(ImageChops.lighter(t1, t2), ImageChops.lighter(rule, ema))
im = Image.composite(Image.new('RGB', (W, H), (3, 7, 11)), im, allm.filter(ImageFilter.GaussianBlur(26)).point(lambda v: int(min(255, v * 1.5) * .75)))
im = ImageChops.screen(im, Image.composite(Image.new('RGB', (W, H), (92, 58, 16)), Image.new('RGB', (W, H)), allm.filter(ImageFilter.GaussianBlur(20))))
im.paste(gold(t1), (0, 0), t1); im.paste(gold(rule), (0, 0), rule)
im.paste(Image.new('RGB', (W, H), (232, 224, 206)), (0, 0), t2)
im.paste(em.convert('RGB'), (ex, ey), em.getchannel('A'))
im.save('docs/x-banner/ndch_x_banner.jpg', quality=93, subsampling=0)
print(w1, w2, CX - w1 / 2, CX + w1 / 2)
