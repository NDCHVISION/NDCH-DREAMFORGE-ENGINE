"""FREQ covers: a figure from the film, the affirmation in large type, AFFIRMATIONS on a gold bar, the FREQ number.

One layout for every episode, so the series reads as a set. Only the scene, the two lines and the number change.

    python3 scripts/freq_scene_cover.py NNN "LINE 1|LINE 2" horizontal SCENE.png OUT.jpg [--x 0.5] [--sun X,Y]
    python3 scripts/freq_scene_cover.py NNN "LINE 1|LINE 2" vertical   SCENE.png OUT.jpg [--sun X,Y]

horizontal: SCENE is the right-hand part, a portrait crop with the figure in it. vertical: the full 9:16 frame, figure in the lower half.
--sun adds a low sun behind the figure at that point of the scene (fractions). Scenes that already have one leave it out.
"""
import argparse, os
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ANTON = os.path.join(HERE, '..', 'assets/fonts/Anton-Regular.ttf')
EMBLEM = os.path.join(HERE, '..', 'assets/brand/ndch_emblem_gold_rgba.png')
IVORY = ((255, 250, 238), (226, 212, 186))
GOLD = ((255, 214, 128), (212, 146, 44))
INK = (14, 11, 8)


def sun(im, fx, fy):
    x = np.asarray(im).astype(np.float32) / 255
    h, w = x.shape[:2]; k = h
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); sx, sy = fx * w, fy * h
    r = np.hypot(xx - sx, yy - sy) / k
    dark = cv2.GaussianBlur((x.max(2) < .20).astype(np.float32), (0, 0), 1.2)
    th = np.arctan2(yy - sy, xx - sx)
    ray = .45 + .55 * np.cos(th * 15 + 1.3 * np.sin(th * 5))
    g = np.exp(-(r / .07) ** 2) * 1.6 + np.exp(-r / .17) * .95 + np.exp(-r / .55) * .5 * ray
    g *= np.clip((sy + .06 * k - yy) / (.12 * k), 0, 1) * .75 + .25
    glow = (g * (1 - .9 * dark))[..., None] * np.array([1.0, .58, .2], np.float32)
    x = np.clip(x, 0, 1) ** 1.55 * np.array([.82, .62, .5], np.float32)      # darker ground, so the sun carries it
    x = 1 - (1 - np.clip(x, 0, 1)) * (1 - np.clip(glow, 0, 1))
    return Image.fromarray((np.clip(x, 0, 1) * 255).astype(np.uint8))


def line(im, s, x, y, w, h, colors):
    """One line of type filling the box w x h exactly, so every episode's block has the same shape."""
    f = ImageFont.truetype(ANTON, 400)
    b = f.getbbox(s)
    m = Image.new('L', (b[2] - b[0], b[3] - b[1]))
    ImageDraw.Draw(m).text((-b[0], -b[1]), s, font=f, fill=255)
    m = m.resize((w, h), Image.LANCZOS)
    full = Image.new('L', im.size); full.paste(m, (x, y))
    shadow = Image.fromarray(cv2.GaussianBlur(np.asarray(full), (0, 0), 12))
    im.paste((0, 0, 0), (0, 0), shadow.point(lambda v: min(215, int(v * 1.1))))
    t = np.linspace(0, 1, h)[:, None, None]
    grad = np.repeat(np.array(colors[0]) * (1 - t) + np.array(colors[1]) * t, w, 1)
    im.paste(Image.fromarray(grad.astype(np.uint8)), (x, y), m)


def bar(im, s, x, y, w, h):
    t = np.linspace(0, 1, h)[:, None, None]
    im.paste(Image.fromarray(np.repeat(np.array(GOLD[0]) * (1 - t) + np.array(GOLD[1]) * t, w, 1).astype(np.uint8)), (x, y))
    pad = round(h * .17)
    f = ImageFont.truetype(ANTON, 400); b = f.getbbox(s)
    m = Image.new('L', (b[2] - b[0], b[3] - b[1])); ImageDraw.Draw(m).text((-b[0], -b[1]), s, font=f, fill=255)
    m = m.resize((w - 2 * pad, h - 2 * pad), Image.LANCZOS)
    im.paste(INK, (x + pad, y + pad), m)


def tag(im, num, x, y, cap, center=False):
    """FREQ NNN, tracked, in gold."""
    s = f'FREQ {num}'; z = 20
    while ImageFont.truetype(ANTON, z).getbbox('F')[3] - ImageFont.truetype(ANTON, z).getbbox('F')[1] < cap:
        z += 1
    f = ImageFont.truetype(ANTON, z); tr = cap * .16
    w = sum(f.getlength(c) + tr for c in s) - tr
    if center:
        x = x - w / 2
    d = ImageDraw.Draw(im); top = f.getbbox('F')[1]
    for c in s:
        d.text((x, y - top), c, font=f, fill=(240, 188, 92)); x += f.getlength(c) + tr


def emblem(im, cx, y, w):
    e = Image.open(EMBLEM).convert('RGBA'); e = e.crop(e.getbbox())
    e = e.resize((w, round(e.height * w / e.width)), Image.LANCZOS)
    a = Image.new('L', im.size); a.paste(e.split()[3], (round(cx - w / 2), y))
    im.paste((6, 4, 2), (0, 0), Image.fromarray(cv2.GaussianBlur(np.asarray(a), (0, 0), 9)).point(lambda v: min(255, int(v * 1.6))))
    im.paste(e, (round(cx - w / 2), y), e)


def main():
    p = argparse.ArgumentParser()
    for k in ('num', 'lines', 'kind', 'scene', 'out'):
        p.add_argument(k)
    p.add_argument('--sun')
    p.add_argument('--down', type=float, default=0, help='vertical: slide the scene down by this fraction, so his head clears the type')
    a = p.parse_args()
    l1, l2 = a.lines.split('|')
    sc = Image.open(a.scene).convert('RGB')
    if a.sun:
        sc = sun(sc, *map(float, a.sun.split(',')))
    if a.kind == 'horizontal':
        W, H = 1920, 1080
        sc = sc.resize((round(sc.width * H / sc.height), H), Image.LANCZOS)
        im = Image.new('RGB', (W, H), (10, 8, 6)); x0 = W - sc.width
        fade = np.clip((np.arange(sc.width)) / 260, 0, 1) ** 1.2
        px = np.asarray(sc).astype(np.float32) * fade[None, :, None] + np.array([10, 8, 6]) * (1 - fade[None, :, None])
        im.paste(Image.fromarray(px.astype(np.uint8)), (x0, 0))
        tag(im, a.num, 72, 66, 74)
        line(im, l1, 70, 190, 1090, 268, IVORY)
        line(im, l2, 70, 496, 1090, 300, GOLD)
        bar(im, 'AFFIRMATIONS', 70, 842, 1090, 172)
        emblem(im, 1808, 44, 132)
    else:
        W, H = 1080, 1920
        sc = sc.resize((W, H), Image.LANCZOS)
        if a.down:
            dy = round(a.down * H); moved = Image.new('RGB', (W, H), (10, 8, 6)); moved.paste(sc, (0, dy)); sc = moved
        g = np.clip((1190 - np.arange(H)) / 200, 0, 1)[:, None, None]
        im = Image.fromarray((np.asarray(sc).astype(np.float32) * (1 - g * .97) + np.array([10, 8, 6]) * g * .97).astype(np.uint8))
        emblem(im, 540, 262, 128)                 # everything sits inside Instagram's 3:4 grid crop (y 240 to 1680)
        tag(im, a.num, 540, 392, 58, center=True)
        line(im, l1, 90, 486, 900, 202, IVORY)
        line(im, l2, 90, 716, 900, 226, GOLD)
        bar(im, 'AFFIRMATIONS', 90, 974, 900, 138)
    im.save(a.out, quality=94, subsampling=0)
    print(a.out, im.size, os.path.getsize(a.out))


if __name__ == '__main__':
    main()
