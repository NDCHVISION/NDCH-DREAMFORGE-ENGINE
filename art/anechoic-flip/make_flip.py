#!/usr/bin/env python3
"""ANECHOIC flip: two TikTok photo slides (1080x1920), one bell on one chain, one change.

    python3 -I art/anechoic-flip/make_flip.py   # plates/ -> finished slides

plates/ are the textless ChatGPT stills. This cuts the bell and chain out of
each, sets them on clean black and hangs both from the same pivot, so on slide 1
the chain leans with the swing and the sparks stay at the strike point
(Gemini reviews, reviews/ANECHOIC_FLIP/).
"""
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
FONT = HERE.parents[1] / "assets/fonts/CormorantGaramond-Bold.ttf"
W, H = 1080, 1920
PIVOT, REACH = np.array([350.0, 330.0]), 560.0   # chain pivot, and pivot to crown, in slide pixels
CROWN = np.array([262.0, 690.0])                 # where the chain meets the crown, in both plates
SWING, TURN = 15.0, 5.0                          # slide 1: chain lean, extra turn of the bell (degrees)
STILL = 1.175                                    # slide 2 scale: its rim is as wide as slide 1's
SIZE, LEAD, TX, TY = 100, 106, 468, 262
IVORY = (242, 232, 212)

BELL1 = [(213,745),(212,715),(222,695),(240,682),(262,677),(290,680),(310,695),(328,714),(360,715),(400,722),(440,745),(465,775),(485,815),(510,860),(540,895),(580,925),(620,949),(650,970),(671,993),(683,1015),(687,1035),(680,1065),(650,1095),(600,1125),(540,1155),(470,1185),(400,1205),(330,1216),(260,1218),(200,1210),(160,1195),(138,1170),(130,1140),(135,1100),(150,1065),(165,1020),(175,970),(175,920),(168,880),(164,850),(170,820),(185,795),(213,765)]
BELL2 = [(195,740),(196,715),(205,695),(225,682),(255,677),(285,682),(300,697),(306,715),(307,738),(350,755),(385,785),(402,820),(410,870),(412,920),(425,980),(445,1030),(470,1080),(490,1110),(499,1145),(490,1165),(460,1180),(400,1195),(296,1205),(292,1215),(275,1230),(255,1234),(235,1230),(218,1212),(212,1205),(100,1195),(40,1180),(10,1160),(3,1140),(12,1105),(35,1080),(60,1030),(80,970),(92,900),(98,840),(110,800),(140,765),(170,748)]

LIP = [(200,1210),(260,1217),(330,1215),(400,1204),(470,1185),(540,1157),(600,1124),(650,1088),(680,1055),(686,1030)]


def load(name):
    return cv2.imread(str(HERE / f"plates/{name}.png")).astype(np.float32)


def bell_mask(im, poly):
    """Hand outline, tightened to the real edge by GrabCut in a narrow band."""
    p = np.zeros(im.shape[:2], np.uint8)
    cv2.fillPoly(p, [np.array(poly, np.int32)], 1)
    k = np.ones((3, 3), np.uint8)
    m = np.full(p.shape, cv2.GC_BGD, np.uint8)
    m[cv2.dilate(p, k, iterations=5) > 0] = cv2.GC_PR_BGD
    m[p > 0] = cv2.GC_PR_FGD
    m[cv2.erode(p, k, iterations=6) > 0] = cv2.GC_FGD
    lift = np.clip((im / 255) ** 0.55 * 255, 0, 255).astype(np.uint8)
    cv2.grabCut(lift, m, None, np.zeros((1, 65)), np.zeros((1, 65)), 5, cv2.GC_INIT_WITH_MASK)
    a = np.isin(m, (cv2.GC_FGD, cv2.GC_PR_FGD)).astype(np.uint8)
    a = cv2.morphologyEx(cv2.morphologyEx(a, cv2.MORPH_OPEN, k, iterations=2), cv2.MORPH_CLOSE, k, iterations=3)
    return cv2.GaussianBlur(a.astype(np.float32), (0, 0), 1.0)


def smooth_lip(im, a):
    """The dust leaves a ragged lower lip. Fit an ellipse to the lit rim and cut along it."""
    lum, pts = cv2.GaussianBlur(im.max(2), (0, 0), 1.5), []
    for (x0, y0), (x1, y1) in zip(LIP, LIP[1:]):
        n = np.array([y1 - y0, -(x1 - x0)], float) / np.hypot(x1 - x0, y1 - y0)
        for t in np.linspace(0, 1, 12, endpoint=False):
            c = np.array([x0 + t * (x1 - x0), y0 + t * (y1 - y0)])
            line = [c + n * d for d in np.arange(-9, 10)]
            pts.append(line[int(np.argmax([lum[int(round(q[1])), int(round(q[0]))] for q in line]))])
    el = cv2.fitEllipse(np.array(pts, np.float32))
    e = np.zeros((a.shape[0] * 4, a.shape[1] * 4), np.uint8)
    cv2.ellipse(e, ((el[0][0] * 4, el[0][1] * 4), ((el[1][0] + 3) * 4, (el[1][1] + 3) * 4), el[2]), 255, -1)
    e = cv2.resize(e, a.shape[::-1], interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    yy, xx = np.mgrid[: a.shape[0], : a.shape[1]]
    below = np.clip((yy - 1160 + (xx - 150) * (1160 - 1012) / (672 - 150)) / 6, 0, 1) * np.clip((xx - 215) / 50, 0, 1)
    a = a * (1 - below) + cv2.GaussianBlur(e, (0, 0), .7) * below
    # Hand outline where dust and the old chain fooled the cut: the right shoulder and the crown loop.
    p = np.zeros(a.shape, np.uint8)
    cv2.fillPoly(p, [cv2.approxPolyDP(np.array(BELL1, np.int32), 0, True)], 1)
    p = cv2.GaussianBlur(p.astype(np.float32), (0, 0), 2)
    hand = ((xx > 600) & (yy < 1022)) | (yy < 712)
    return np.where(hand, np.minimum(a, p), a)


def place(layer, src, dst, deg, scale):
    """Rotate (positive = the lower end moves right) and scale about src, landing src on dst."""
    t = np.deg2rad(deg)
    A = scale * np.array([[np.cos(t), np.sin(t)], [-np.sin(t), np.cos(t)]])
    M = np.hstack([A, (np.asarray(dst) - A @ np.asarray(src))[:, None]])
    return cv2.warpAffine(layer, M, (W, H), flags=cv2.INTER_CUBIC)


def chain_layer(im):
    x, y = np.arange(im.shape[1]), np.arange(im.shape[0])
    wide = ((x > 226) & (x < 288))[None, :] & (y < 664)[:, None]
    last = ((x > 239) & (x < 273))[None, :] & (y >= 664)[:, None]      # the last link only, not the crown loop
    c = im * (wide | last)[..., None] * np.clip((708 - y) / 8, 0, 1)[:, None, None]
    return np.clip((c - 9) * 1.04, 0, 255)          # drop the wall behind the links


def slide(swinging):
    im = load("01_strike" if swinging else "02_still")
    a = bell_mask(im, BELL1 if swinging else BELL2)
    if swinging:
        a = smooth_lip(im, a)
    out = np.zeros((H, W, 3), np.float32)
    lean, turn, scale = (SWING, TURN, 1.03) if swinging else (0.0, 0.0, STILL)
    crown = PIVOT + REACH * np.array([np.sin(np.deg2rad(lean)), np.cos(np.deg2rad(lean))])
    if swinging:
        yy, xx = np.mgrid[: im.shape[0], : im.shape[1]].astype(np.float32)
        dist = np.hypot(xx - 143, yy - 1172)
        near = np.exp(-((dist / 70) ** 2))                                # 1 at the strike
        few = np.exp(-((dist / 115) ** 2)) * .8
        dust = im * (np.clip((im.max(2) - 70) / 110, 0, 1) * few)[..., None] * (yy > 1000)[..., None]
        # Away from the strike the rim is plain lit bronze, not a glowing line.
        lum = im.max(2)
        band = cv2.GaussianBlur((cv2.erode((a > .5).astype(np.uint8), np.ones((3, 3), np.uint8), iterations=11) == 0).astype(np.float32), (0, 0), 3)
        band = np.minimum(band, np.clip((yy - (1235 - 0.5 * xx)) / 40, 0, 1))  # lower lip only
        cap = 92 + 170 * near
        gain = np.where(lum > cap, (cap + (lum - cap) * .12) / np.maximum(lum, 1), 1)
        im = im * (1 - band[..., None] * (1 - gain[..., None]))
        # Loose dust printed on the dark inside of the bell goes; the metal's own texture stays.
        inside = np.clip((yy - (1165 - 0.30 * (xx - 150))) / 30, 0, 1) * np.clip((xx - 290) / 40, 0, 1)
        calm = cv2.medianBlur(np.clip(im, 0, 255).astype(np.uint8), 7).astype(np.float32)
        im = im * (1 - inside[..., None]) + np.minimum(im, calm + 14) * inside[..., None]
        # The flash lights the metal around it: clapper, lip and the near inner wall.
        bounce = np.exp(-((dist / 170) ** 2))[..., None] * np.array([.60, .72, .80], np.float32)
        im = im * (1 + bounce)
        im = im * np.minimum(1, 252 / np.maximum(im.max(2), 1))[..., None]    # keep the hue where it peaks
    bell, alpha = place(im * a[..., None], CROWN, crown, turn, scale), place(a, CROWN, crown, turn, scale)
    chain = place(chain_layer(load("02_still")), CROWN, crown, lean, STILL)
    f = np.clip((np.arange(H) - 165) / 560, 0, 1)
    fade = (f * f * (3 - 2 * f))[:, None, None]
    out = np.maximum(out, chain * fade)
    out = bell + out * (1 - alpha[..., None])
    # The last link shows in front of the crown loop, so lay it back over the bell there.
    loop = np.zeros((H, W), np.float32)
    cv2.circle(loop, tuple(int(v) for v in crown), 26, 1, -1)
    loop = cv2.GaussianBlur(loop, (0, 0), 4)[..., None]
    out = np.maximum(out, chain * loop)
    if swinging:
        out = np.maximum(out, place(dust, CROWN, crown, turn, scale))
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)[..., ::-1])


def finish(img, lines, path):
    d, f = ImageDraw.Draw(img), ImageFont.truetype(str(FONT), SIZE)
    for i, t in enumerate(lines):
        assert TX + d.textlength(t, f) < W - 110, t
        d.text((TX, TY + i * LEAD), t, font=f, fill=IVORY)
    img.save(path, optimize=True)


if __name__ == "__main__":
    finish(slide(True), ["You kept", "explaining", "yourself."], HERE / "ANECHOIC_flip_01_strike.png")
    finish(slide(False), ["Then you", "let them", "be wrong", "about you."], HERE / "ANECHOIC_flip_02_still.png")
