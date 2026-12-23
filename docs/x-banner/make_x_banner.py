"""NDCH X profile banner: ChatGPT background (no text) + the real NDCH emblem + type set in code. Run from the repo root."""
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
import numpy as np
W, H = 3000, 1000
CX, FONT = 1600, 'assets/fonts/CormorantGaramond-Bold.ttf'
bg = Image.open('docs/x-banner/x_banner_bg.png').convert('RGB')
s = max(W / bg.width, H / bg.height); bg = bg.resize((round(bg.width * s), round(bg.height * s)), Image.LANCZOS)
x = (bg.width - W) // 2; y = (bg.height - H) // 2; im = bg.crop((x, y, x + W, y + H)).filter(ImageFilter.UnsharpMask(2, 60, 2))
def lift_man(im):                                           # Astra's fix: rim light and sash, so he survives phone size
    x0, y0, x1, y1 = 830, 455, 1110, 745
    c = np.asarray(im.crop((x0, y0, x1, y1))).astype('float32'); r, g, b = c[..., 0], c[..., 1], c[..., 2]
    soft = lambda m, k: np.asarray(Image.fromarray((np.clip(m, 0, 1) * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(k))).astype('float32') / 255
    man = soft((r - b + 4) / 10, 1.6); man[262:] *= np.linspace(1, 0, man.shape[0] - 262)[:, None]
    yy, xx = np.mgrid[0:c.shape[0], 0:c.shape[1]]
    halo = np.exp(-(((xx - 180) / 105) ** 2 + ((yy - 140) / 135) ** 2) * 1.6) * (yy < 262) * (1 - man)
    win = np.clip(np.minimum.reduce([xx, c.shape[1] - 1 - xx, yy]) / 75, 0, 1); win = win * win * (3 - 2 * win)
    c += (win * halo * np.minimum(1, (262 - np.minimum(yy, 262)) / 40))[..., None] * np.array([27, 36, 45])   # cold mist behind him
    rim = np.clip((r - b - 28) / 60, 0, 1) * (r - g > 8) * (g > b)                                     # the gold already on his edges
    red = soft(np.clip((r - np.maximum(g, b) * 1.45 - 12) / 30, 0, 1), 1.0)                              # the sash
    c = c * (1 + .95 * (rim * (1 - red)))[..., None]
    c[..., 0] += red * r * .75; c[..., 1] *= 1 - red * .12; c[..., 2] *= 1 - red * .10
    sh = man * (yy < 150) * np.clip((xx - 178) / 60 + .35, 0, 1) * np.clip(r / 70, 0, 1) * (1 - red)            # warm key on the shoulder toward the gold
    c += sh[..., None] * np.array([48, 27, 4])
    im = im.copy(); im.paste(Image.fromarray(np.clip(c, 0, 255).astype('uint8')), (x0, y0)); return im
im = lift_man(im)
def gold(mask):                                             # burnished gold, lighter at the top
    g = np.linspace(0, 1, H)[:, None]; ys = np.where(np.asarray(mask).max(1) > 0)[0]
    t = np.clip((np.arange(H) - ys[0]) / max(1, ys[-1] - ys[0]), 0, 1)[:, None, None]
    c = np.array([255, 226, 150]) * (1 - t) + np.array([196, 138, 48]) * t
    return Image.fromarray(np.broadcast_to(c, (H, W, 3)).astype('uint8'))
def spaced(txt, size, track, cy):
    f = ImageFont.truetype(FONT, size); w = sum(f.getlength(c) for c in txt) + track * (len(txt) - 1)
    m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m); px = CX - w / 2
    for c in txt: d.text((px, cy), c, font=f, fill=255, anchor='lm', stroke_width=1 if size < 60 else 0, stroke_fill=255); px += f.getlength(c) + track
    return m, w
em = Image.open('assets/brand/ndch_emblem_gold_rgba.png'); em = em.crop(em.getchannel('A').getbbox())
eh = 178; em = em.resize((round(em.width * eh / em.height), eh), Image.LANCZOS)
ta, wa = spaced('VISUAL', 126, 38, 372)
tb, w1 = spaced('PHILOSOPHY', 126, 9, 490)
t1 = ImageChops.lighter(ta, tb)                             # stacked: it sits in the open sky between the man and the face
t2, w2 = spaced('CINEMATIC STOICISM', 52, 10, 626)
rule = Image.new('L', (W, H), 0); rx = np.arange(W); a = np.clip(1 - np.abs(rx - CX) / (w1 / 2), 0, 1) ** .6 * 255
r = np.zeros((H, W), 'uint8'); r[565:568] = a.astype('uint8'); rule = Image.fromarray(r)
ema = Image.new('L', (W, H), 0); ex = CX - em.width // 2; ey = 108; ema.paste(em.getchannel('A'), (ex, ey))
allm = ImageChops.lighter(ImageChops.lighter(t1, t2), ImageChops.lighter(rule, ema))
im = Image.composite(Image.new('RGB', (W, H), (3, 7, 11)), im, allm.filter(ImageFilter.GaussianBlur(26)).point(lambda v: int(min(255, v * 1.5) * .75)))
im = ImageChops.screen(im, Image.composite(Image.new('RGB', (W, H), (92, 58, 16)), Image.new('RGB', (W, H)), ImageChops.lighter(ImageChops.lighter(t1, rule).filter(ImageFilter.GaussianBlur(20)), ema.filter(ImageFilter.GaussianBlur(9)).point(lambda v: v // 3))))
im.paste(gold(t1), (0, 0), t1); im.paste(gold(rule), (0, 0), rule)
im.paste(Image.new('RGB', (W, H), (250, 243, 226)), (0, 0), t2)
e = em.convert('RGB').filter(ImageFilter.UnsharpMask(3, 130, 2)); e = Image.fromarray(np.clip((np.asarray(e).astype('float32') - 118) * 1.18 + 122, 0, 255).astype('uint8'))
im.paste(e, (ex, ey), em.getchannel('A'))
im.save('docs/x-banner/ndch_x_banner.jpg', quality=93, subsampling=0)
print(w1, w2, CX - w1 / 2, CX + w1 / 2)
