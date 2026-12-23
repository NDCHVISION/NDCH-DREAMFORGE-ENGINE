"""MOTICLIPS 003 PULLED BACK, v4 (Dec 22, 2026): 9:16 reel, 1080x1920, 30 fps, 20.6 s.

v4, after Gemini's review: 01 and 04 use a true full draw (draw_fix.py); flight and strike are turned so the arrow
travels left to right, the way he aims; steel head. v3 put the string of 03 in his hand (strings.py).

Changes from v1: the first line is on screen from frame one; PULL and HOLD are one bar and five beats, so
the voice never drops out for long before the release; the breath in HOLD is matted out properly (v1 left a
pale smear on his beard); AIM cuts in to the disc on "Everything else is weather"; the flight uses the real
arrow from 05 MARK, not a drawn one; number is 003.

Scenes: 01 PULL 0.00, 02 HOLD 2.43, 03 AIM 5.46, 04 RELEASE 10.15 (arrow leaves 12.10 on the drop),
flight 13.15, 05 MARK 14.54 (strike), end card 18.18, dissolves into frame one.
Run from a build folder: python3 render.py out.mp4 [from_s to_s] | python3 render.py sheet.jpg t1 t2 ...
"""
import math
import os
import subprocess
import sys

import cv2
import draw_fix
import strings
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
HUB = os.environ.get('HUB', os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')))
T = 20.594
S2, S3, S4, REL, FL, S5, END = 2.427, 5.460, 10.151, 12.101, 13.151, 14.539, 18.179
PUNCH = S3 + 1.51                              # the cut in to the disc, on 'Everything'
CLIP = HUB + '/art/pulled-back/pose/PULLED_BACK_04_RELEASE_cut_v2.mp4'
FONT_B = HUB + '/assets/fonts/CormorantGaramond-Bold.ttf'
FONT_R = HUB + '/assets/fonts/CormorantGaramond-Regular.ttf'
EMBLEM = HUB + '/assets/brand/ndch_emblem_gold_rgba.png'
rng = np.random.default_rng(3)


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def lerp(a, b, k):
    return a + (b - a) * k


def sharpen(img, amt=0.35, sig=1.2):
    bl = cv2.GaussianBlur(img, (0, 0), sig)
    return cv2.addWeighted(img, 1 + amt, bl, -amt, 0)


# ---------- plates ----------
def load_plate(p):
    im = cv2.imread(f'{HUB}/art/pulled-back/pose/{p}.png')
    s = H / im.shape[0]
    return sharpen(cv2.resize(im, (round(im.shape[1] * s), H), interpolation=cv2.INTER_LANCZOS4), 0.3)


P1, P2, P3, P5 = (load_plate(n) for n in ('pick_01_pull_v5', 'pick_02_hold_v2', 'pick_03_aim_v3', 'pick_05_mark_v1'))

# 02: matte the breath out (it read as smoke). Everything right of his face and above the arrow goes to the
# plate's own navy; the bowstring is kept; haze lying over the edge of his beard is pulled down to its shadow tone.
def clean_hold(im):
    ox, oy = 350, 600                                                   # points below were read off a crop at (350, 600)
    poly = lambda pts: np.array([[x + ox, y + oy] for x, y in pts], np.int32)
    h, w = im.shape[:2]
    out_m = np.zeros((h, w), np.float32)
    cv2.fillPoly(out_m, [poly([(352, -260), (368, -60), (384, 10), (396, 90), (404, 170), (411, 250), (414, 310), (409, 370),
                               (399, 420), (388, 452), (400, 474), (470, 481), (528, 494), (560, 497), (980, 480), (980, -260)])], 1.0)
    out_m = cv2.GaussianBlur(out_m, (0, 0), 3.0)
    string = np.zeros((h, w), np.float32)
    cv2.line(string, (250 + ox, 432 + oy), (598 + ox, -290 + oy), 1.0, 24, cv2.LINE_AA)
    string = cv2.GaussianBlur(string, (0, 0), 2.0)
    lum = im.max(2).astype(np.float32)
    keep = string; keep[oy + 215:] = 0                                  # below this it lies on his face
    bg = np.median(im[300:500, 1100:1300].reshape(-1, 3), 0).astype(np.float32)
    fill = bg + np.random.default_rng(5).normal(0, 1.2, im.shape).astype(np.float32)
    f = im.astype(np.float32)
    # haze over the beard: pale, low-saturation pixels just inside the edge
    hz = np.zeros((h, w), np.float32)
    cv2.fillPoly(hz, [poly([(376, 330), (420, 300), (430, 480), (330, 478), (352, 420)])], 1.0)
    hz = cv2.GaussianBlur(hz, (0, 0), 9) * np.clip((lum - 40) / 60, 0, 1)
    f = f * (1 - hz[..., None] * 0.72) + np.array([10, 16, 26], np.float32) * hz[..., None] * 0.25
    a = (out_m * (1 - keep))[..., None]
    return np.clip(f * (1 - a) + fill * a, 0, 255).astype(np.uint8)


P2 = clean_hold(P2)

# 04 clip: all frames, upscaled to cover 9:16 and sharpened
cap = cv2.VideoCapture(CLIP)
CF = []
while True:
    ok, f = cap.read()
    if not ok:
        break
    s = H / f.shape[0]
    f = cv2.resize(f, (round(f.shape[1] * s), H), interpolation=cv2.INTER_LANCZOS4)
    x0 = (f.shape[1] - W) // 2
    CF.append(sharpen(f[:, x0:x0 + W], 0.45, 1.6))
CLIP_FPS = 16.0
LOOSE = 32                                                  # first clip frame with the arrow away
for _i in range(LOOSE):                                     # the clip was made from 01 v3: give it the true draw too
    CF[_i] = draw_fix.fix_clip(CF[_i], -2.0 * min(1.0, _i / 14))       # he drifts 2 px left over the first second (tracked)
OLD_BITS = [(797, 180), (613, 641)], [(613.5, 641), (605, 661), (600, 676)], [(604, 697), (628, 697)]      # scraps of string and arrow the clip leaves by his face
for _pts, _th in zip(OLD_BITS, (7, 4, 7)):
    CF[LOOSE] = strings.erase(CF[LOOSE], [(1.01 * a - 108, 1.01 * b - 6.4) for a, b in _pts], _th)

# ---------- rain ----------
def rain_layer(seed, n, length, alpha):
    r = np.random.default_rng(seed)
    L = np.zeros((H // 2 * 2, W // 2), np.float32)
    for _ in range(n):
        x, y = r.integers(0, W // 2), r.integers(0, L.shape[0])
        l = r.integers(length // 2, length)
        cv2.line(L, (int(x), int(y)), (int(x - l * 0.18), int(y + l)), float(r.uniform(0.4, 1.0)), 1, cv2.LINE_AA)
    L = cv2.GaussianBlur(L, (0, 0), 0.6) * alpha
    return np.vstack([L, L])                                    # tall, so it can scroll


RAIN = [rain_layer(1, 900, 40, 0.55), rain_layer(2, 350, 90, 0.8)]


def add_rain(img, t, k=1.0):
    out = img.astype(np.float32)
    acc = np.zeros((H // 2, W // 2), np.float32)
    for i, L in enumerate(RAIN):
        sp = (900, 1500)[i]
        off = int((t * sp) % (L.shape[0] // 2))
        acc += L[off:off + H // 2]
    acc = cv2.resize(acc, (W, H)) * k
    out += acc[..., None] * np.array([210, 215, 220], np.float32) * 0.35
    return np.clip(out, 0, 255).astype(np.uint8)


# ---------- camera ----------
def cam(plate, cx, cy, z, rot=0.0):
    """1080x1920 window of the plate centred on (cx, cy), zoom z (>= the cover scale), kept inside the plate"""
    ph, pw = plate.shape[:2]
    hw, hh = W / 2 / z, H / 2 / z
    cx = min(max(cx, hw), pw - hw)
    cy = min(max(cy, hh), ph - hh)
    M = cv2.getRotationMatrix2D((cx, cy), rot, z)
    M[0, 2] += W / 2 - cx
    M[1, 2] += H / 2 - cy
    return cv2.warpAffine(plate, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def shake(t, t0, amp, dur=0.45):
    d = t - t0
    if d < 0 or d > dur:
        return 0.0, 0.0
    e = amp * math.exp(-d * 9)
    return e * math.sin(d * 97), e * math.cos(d * 83)


def radial_blur(img, cx, cy, strength, n=6):
    if strength <= 0.002:
        return img
    acc = img.astype(np.float32)
    for i in range(1, n):
        z = 1 + strength * i / n
        M = cv2.getRotationMatrix2D((cx, cy), 0, z)
        acc += cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    return (acc / n).astype(np.uint8)


def vignette_k():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - W / 2) / (W * 0.7)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2)
    return np.clip(1 - 0.35 * d ** 2, 0.55, 1)[..., None]


VIG = vignette_k()

# ---------- type ----------
def text_layer(txt, size=74, track=0.04, font=FONT_B, color=(235, 242, 245)):
    f = ImageFont.truetype(font, size)
    widths = [f.getlength(c) for c in txt]
    total = sum(widths) + track * size * (len(txt) - 1)
    img = Image.new('RGBA', (W, size * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x = (W - total) / 2
    for c, w in zip(txt, widths):
        d.text((x, size * 0.3), c, font=f, fill=(*color, 255))
        x += w + track * size
    a = np.asarray(img).astype(np.float32) / 255
    return a


LINES = [('Let it pull you back.', 0.0, S2 - 0.05),
         ('Hold it where it hurts.', S2 + 0.06, S3 - 0.20),
         ('One point.', S3 + 0.02, PUNCH),
         ('One point.|Everything else is weather.', PUNCH, S4 - 0.75),
         ('Let go of everything|but the aim.', S4 - 0.75, REL + 0.10),
         ('It only looked like retreat.', S5 + 0.25, END - 0.10)]
LINE_Y = 262
LAYERS = []
for txt, a, b in LINES:
    rows = [text_layer(r, 78) for r in txt.split('|')]           # one size for every line
    lay = np.zeros((156 + 92 * (len(rows) - 1), W, 4), np.float32)
    for i, r in enumerate(rows):
        lay[92 * i:92 * i + 156] = np.maximum(lay[92 * i:92 * i + 156], r)
    lay[..., :3] = np.array([235, 242, 245], np.float32) / 255
    LAYERS.append((lay, a, b))


def set_line(img, t):
    out = img.astype(np.float32)
    for L, a, b in LAYERS:
        if t < a or t > b:
            continue
        still = a in (0.0, PUNCH)                                       # already there, no fade in
        k = 1.0 if still else ease((t - a) / 0.25)                 # the hook line is there on frame one
        k = k if b == PUNCH else min(k, ease((b - t) / 0.2))
        if b == PUNCH and t >= b: continue
        rise = 0 if still else (1 - ease((t - a) / 0.4)) * 14
        y = int(LINE_Y + rise)
        alpha = L[..., 3:4] * k
        sh = cv2.GaussianBlur(L[..., 3], (0, 0), 9)[..., None] * k * 0.75   # soft shadow for contrast on any plate
        hh = L.shape[0]
        out[y:y + hh] = out[y:y + hh] * (1 - sh)
        out[y:y + hh] = out[y:y + hh] * (1 - alpha) + L[..., [2, 1, 0]] * 255 * alpha
    return np.clip(out, 0, 255).astype(np.uint8)


# ---------- the flight arrow: the real arrow lifted out of 05 MARK, laid level, flexing ----------
def lift_arrow():
    ox, oy = 250, 500                                                    # crop of P5 the points were read from
    sc = P5.shape[0] / 1920
    c = P5[oy:oy + 550, ox:ox + 900].astype(np.float32)
    h, w = c.shape[:2]
    m = np.zeros((h, w), np.float32)
    p0, p1 = np.array([92., 336.]), np.array([700., 190.])
    d = (p1 - p0) / np.linalg.norm(p1 - p0); nrm = np.array([-d[1], d[0]])
    band = np.array([p0 - nrm * 11, p1 - nrm * 15, p1 + nrm * 15, p0 + nrm * 11], np.int32)
    cv2.fillPoly(m, [band], 1.0, cv2.LINE_AA)
    cv2.circle(m, (693, 191), 15, 1.0, -1, cv2.LINE_AA)
    v = np.zeros((h, w), np.float32)
    cv2.fillPoly(v, [np.array([(484, 236), (512, 200), (560, 170), (632, 152), (672, 180), (674, 214), (626, 266), (548, 276), (492, 258)], np.int32)], 1.0, cv2.LINE_AA)
    lum = c.max(2)
    v *= np.clip((lum - 78) / 30, 0, 1)
    m = np.clip(np.maximum(m, v), 0, 1)
    ang = math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
    k = 1.42
    M = cv2.getRotationMatrix2D((float(p0[0]), float(p0[1])), ang, k)
    M[0, 2] += 130 - p0[0]; M[1, 2] += 150 - p0[1]
    sz = (1080, 300)
    rgb = cv2.warpAffine(c, M, sz, flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    al = cv2.warpAffine(cv2.GaussianBlur(m, (0, 0), 0.8), M, sz, flags=cv2.INTER_LINEAR)
    # the strike's gold spills over the front of the shaft: replace it with clean shaft from further back
    src, sa = rgb[:, 330:560].copy(), al[:, 330:560].copy()
    rgb[:, 100:330] = src; al[:, 100:330] = sa
    j = np.linspace(0, 1, 24)[None, :, None]
    # steel head, as on the bow
    head = np.zeros((300 * 4, 1080 * 4), np.float32)
    cv2.fillPoly(head, [np.array([(22, 150), (104, 127), (92, 146), (122, 146), (122, 154), (92, 154), (104, 173)], np.int32) * 4], 1.0)
    head = cv2.resize(head, sz, interpolation=cv2.INTER_AREA)
    yy = np.linspace(-1, 1, 300)[:, None] * 6.5
    shade = np.clip(1.05 - 0.55 * (yy > 0) + 0.25 * np.exp(-(yy * 3) ** 2), 0.3, 1.3)
    gold = np.array([84, 86, 88], np.float32)[None, None] * shade[..., None]
    rgb = rgb * (1 - head[..., None]) + gold * head[..., None]
    al = np.maximum(al, head)
    return np.clip(rgb, 0, 255).astype(np.float32), al


ARROW, ARROW_A = lift_arrow()


def draw_arrow(img, cx, cy, flex, phase, tilt=0.0, smear=0):
    h, w = ARROW_A.shape
    xs, ys = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    off = flex * np.sin(2 * math.pi * xs / w * 1.0 + 0.4) * math.sin(phase) + (xs - w / 2) * tilt
    rgb = cv2.remap(ARROW, xs, ys + off.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    al = cv2.remap(ARROW_A, xs, ys + off.astype(np.float32), cv2.INTER_LINEAR)
    pre = rgb * al[..., None]
    if smear > 1:
        ker = np.zeros((1, smear * 2 + 1), np.float32); ker[0, :smear + 1] = 1 / (smear + 1)
        tr_p, tr_a = cv2.filter2D(pre, -1, ker), cv2.filter2D(al, -1, ker)   # trails behind it, to the right
        pre = pre + tr_p * (1 - al[..., None]) * 0.8; al = al + tr_a * (1 - al) * 0.8
    x0, y0 = int(cx - w / 2), int(cy - h / 2)
    a0, a1 = max(0, x0), min(W, x0 + w)
    reg = img[y0:y0 + h, a0:a1].astype(np.float32)
    q = al[:, a0 - x0:a1 - x0, None]
    img[y0:y0 + h, a0:a1] = np.clip(reg * (1 - q) + pre[:, a0 - x0:a1 - x0], 0, 255).astype(np.uint8)
    return img


# ---------- gold burst at the strike ----------
NB = 220
BURST = dict(ang=rng.uniform(-math.pi, math.pi, NB), sp=rng.uniform(250, 1100, NB), size=rng.uniform(1.5, 4.5, NB),
             life=rng.uniform(0.5, 1.4, NB))


def gold_burst(img, t, origin):
    d = t - S5
    if d < 0 or d > 1.6:
        return img
    L = np.zeros((H, W), np.float32)
    for a, sp, sz, lf in zip(BURST['ang'], BURST['sp'], BURST['size'], BURST['life']):
        if d > lf:
            continue
        r = sp * d * (1 - 0.35 * d)
        x = origin[0] + math.cos(a) * r
        y = origin[1] + math.sin(a) * r + 220 * d * d             # gravity
        k = 1 - d / lf
        cv2.circle(L, (int(x), int(y)), int(sz), float(k), -1, cv2.LINE_AA)
    L = L + cv2.GaussianBlur(L, (0, 0), 5) * 0.8
    out = img.astype(np.float32) + L[..., None] * np.array([90, 190, 245], np.float32)
    return np.clip(out, 0, 255).astype(np.uint8)


def flash(img, t, t0, peak=0.55, dur=0.35, color=(230, 235, 245)):
    d = t - t0
    if d < 0 or d > dur:
        return img
    k = peak * math.exp(-d * 12)
    return np.clip(img.astype(np.float32) * (1 - k) + np.array(color, np.float32) * k, 0, 255).astype(np.uint8)


# ---------- scenes ----------
FACE1, EYE2, DISC3, HIT5, ARCHER5 = (525, 600), (447, 786), (273, 720), (348, 810), (1173, 525)


def s1(t):                                     # PULL
    k = t / S2
    z = lerp(1.03, 1.14, k)
    cx, cy = lerp(640, 595, k), lerp(960, 880, k)
    sx, sy = math.sin(t * 2.3) * 3, math.cos(t * 1.7) * 2           # wind in the frame
    late = max(0.0, (t - (S2 - 0.32)) / 0.32)                       # ride the drawing hand to his face
    if late > 0:
        e = late ** 2
        z = lerp(z, 1.65, e); cx = lerp(cx, FACE1[0], e); cy = lerp(cy, FACE1[1] + 60, e)
    img = cam(P1, cx + sx, cy + sy, z)
    if late > 0:
        img = radial_blur(img, W / 2, H / 2, 0.06 * late ** 2)
    return add_rain(img, t)


def s2(t):                                     # HOLD
    d = t - S2
    k = d / (S3 - S2)
    z = lerp(1.18, 1.10, ease(d / 0.45)) if d < 0.45 else lerp(1.10, 1.20, ease((d - 0.45) / (S3 - S2 - 0.45)))
    cx, cy = lerp(620, EYE2[0] + 120, k), lerp(870, EYE2[1] + 60, k)
    img = cam(P2, cx, cy, z)
    late = max(0.0, (t - (S3 - 0.35)) / 0.35)                       # defocus into the AIM
    if late > 0:
        img = cv2.GaussianBlur(img, (0, 0), 1 + 14 * late ** 1.5)
    return add_rain(img, t, 0.6)


DISCMASK = None


def s3(t):                                     # AIM: rack focus to the disc
    global DISCMASK
    d = t - S3
    k = d / (S4 - S3)
    z = lerp(1.03, 1.10, k)
    cx, cy = lerp(560, 500, k), lerp(900, 860, k)
    if t >= PUNCH:                                                   # cut in: only the point is left
        kk = (t - PUNCH) / (S4 - PUNCH)
        z = lerp(1.62, 1.80, kk); cx, cy = lerp(400, 372, kk), lerp(800, 770, kk)
    img = cam(P3, cx, cy, z)
    # where the disc is in this frame
    hw, hh = W / 2 / z, H / 2 / z
    ccx = min(max(cx, hw), P3.shape[1] - hw); ccy = min(max(cy, hh), P3.shape[0] - hh)
    dx, dy = (DISC3[0] - ccx) * z + W / 2, (DISC3[1] - ccy) * z + H / 2
    m = np.zeros((H, W), np.float32)
    cv2.circle(m, (int(dx), int(dy)), int(230 * z), 1, -1)
    m = cv2.GaussianBlur(m, (0, 0), 90)[..., None]
    f = ease((d - 0.30) / 1.0)                                       # focus travels: shoulder sharp -> disc sharp
    small = cv2.resize(img, (W // 4, H // 4))
    blur_bg = cv2.resize(cv2.GaussianBlur(small, (0, 0), 3.5), (W, H))
    blur_fg = cv2.resize(cv2.GaussianBlur(small, (0, 0), 2.5), (W, H))
    start = img * (1 - m) + blur_bg * m                              # disc soft
    end = blur_fg * (1 - m) + img * m                                # shoulder soft, disc sharp
    out = start * (1 - f) + end * f
    if d < 0.35:                                                     # come out of HOLD's defocus
        out = cv2.GaussianBlur(out.astype(np.uint8), (0, 0), 1 + 12 * (1 - d / 0.35)).astype(np.float32)
    glow = m * (0.25 * f) * np.array([60, 150, 220], np.float32)     # the disc warms as it comes into focus
    out = out + glow
    dark = ease((t - (S4 - 0.75)) / 0.75) * 0.45                     # the breath: the world goes quiet
    out = out * (1 - dark)
    return add_rain(np.clip(out, 0, 255).astype(np.uint8), t, 0.5)


def s4(t):                                     # RELEASE (the Wan shot)
    tc = (t - S4) * CLIP_FPS
    if t >= REL: tc = LOOSE + (t - REL) * CLIP_FPS * 0.5              # half speed after the snap: the hand opens, it does not drop
    i = int(tc); fr = tc - i
    if i == LOOSE - 1: fr = 0.0                                       # the release is a snap, not a blend
    a, b = CF[min(i, len(CF) - 1)], CF[min(i + 1, len(CF) - 1)]
    img = cv2.addWeighted(a, 1 - fr, b, fr, 0)
    sx, sy = shake(t, REL, 14)
    if sx or sy:
        M = np.float32([[1.02, 0, sx - W * 0.01], [0, 1.02, sy - H * 0.01]])
        img = cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    if t < S4 + 0.12:                                                # out of the breath's dark
        img = (img * lerp(0.55, 1, (t - S4) / 0.12)).astype(np.uint8)
    if t >= REL:                                                     # and closer, on the hand, his face and the bow
        z = lerp(1.34, 1.40, (t - REL) / (FL - REL))
        img = cam(img, 560, 800, z)
        img = sharpen(img, 0.3, 1.4)
    img = flash(img, t, REL, 0.22, 0.22)
    return add_rain(img, t + 3.0, 0.7)


# the flight plate: 05's own chasm (mist, falls, rock), wrapped with a soft join so it streams without mirroring
_p = P5.copy(); _m = np.zeros(_p.shape[:2], np.uint8)                 # take the struck arrow out of the plate first
cv2.fillPoly(_m, [np.array([(560, 800), (690, 700), (760, 640), (920, 610), (990, 670), (970, 720), (900, 800), (720, 850), (560, 860)], np.int32)], 255)
_p = cv2.inpaint(_p, _m, 9, cv2.INPAINT_TELEA)
_fp = _p[330:1490, 640:1280]
_fp = cv2.resize(_fp, (int(_fp.shape[1] * 1.7), H), interpolation=cv2.INTER_CUBIC).astype(np.float32)
_ov = 260
_r = np.linspace(0, 1, _ov)[None, :, None]
_tile = _fp[:, _ov:].copy()
_tile[:, -_ov:] = _tile[:, -_ov:] * (1 - _r) + _fp[:, :_ov] * _r
FPLATE = np.clip(np.hstack([_tile] * 5) * 0.95, 0, 255).astype(np.uint8)


def flip(img):                                 # he aims left to right, so the flight and the strike must too
    return cv2.flip(img, 1)


def flight(t):                                 # side-on tracking shot across the chasm
    d = t - FL
    k = d / (S5 - FL)
    x0 = FPLATE.shape[1] - W - 40 - int(d * 900 + k ** 2.5 * 1500)      # he shoots left, so the world runs right
    img = FPLATE[:, max(0, x0):max(0, x0) + W].copy()
    blur = int(lerp(36, 170, k))
    img = cv2.blur(img, (blur, 1)).astype(np.float32)
    lines = np.zeros((H, W), np.float32)
    r = np.random.default_rng(int(d * 30))
    for _ in range(int(lerp(16, 40, k))):
        y = int(r.uniform(0.05, 0.95) * H); x = int(r.uniform(-0.3, 1.0) * W); ln = int(r.uniform(120, 420) * lerp(0.7, 1.8, k))
        cv2.line(lines, (x, y), (x + ln, y - int(ln * 0.03)), float(r.uniform(0.2, 0.6)), 1, cv2.LINE_AA)
    img += cv2.GaussianBlur(lines, (0, 0), 0.9)[..., None] * np.array([165, 172, 180], np.float32)
    xx = np.linspace(0, 1, W)[None, :, None]; yy = np.linspace(-1, 1, H)[:, None, None]
    glow = np.exp(-((xx / 0.55) ** 2 + (yy / 0.45) ** 2)) * k ** 2      # the disc's light, growing ahead of it
    img = np.clip(img * (1 - 0.25 * glow) + glow * np.array([70, 165, 235], np.float32) * 1.0, 0, 255).astype(np.uint8)
    img = draw_arrow(img, W / 2 + lerp(70, -30, k), H * 0.47 + 5 * math.sin(d * 9), lerp(15, 2, k), d * 34, tilt=0.015, smear=int(lerp(10, 90, k)))
    if k > 0.85:
        img = flash(img, t, S5 - 0.21, 0.5, 0.21, (120, 200, 245))
    return img


def s5(t):                                     # MARK
    d = t - S5
    punch = lerp(1.12, 1.0, ease(d / 0.25))
    pan = ease((d - 0.7) / 2.5)
    cx = lerp(W / 2 / punch, P5.shape[1] - W / 2, pan)
    cy = lerp(930, 900, pan)
    sx, sy = shake(t, S5, 18, 0.6)
    img = cam(P5, cx + sx, cy + sy, punch)
    # strike point in frame
    hw = W / 2 / punch; ccx = min(max(cx + sx, hw), P5.shape[1] - hw); ccy = min(max(cy + sy, H / 2 / punch), P5.shape[0] - H / 2 / punch)
    hx, hy = (HIT5[0] - ccx) * punch + W / 2, (HIT5[1] - ccy) * punch + H / 2
    img = gold_burst(img, t, (hx, hy))
    img = flash(img, t, S5, 0.35, 0.25, (120, 200, 245))
    return add_rain(img, t, 0.8)


def s5_last():
    return flip(s5(END - 1e-3))


# ---------- end card (house layout) ----------
NO = text_layer('003', 40, 0.5, FONT_R)
TITLE = text_layer('PULLED BACK', 100, 0.09, FONT_B, color=(233, 196, 106))   # gold #e9c46a
EMB = cv2.imread(EMBLEM, cv2.IMREAD_UNCHANGED)
EMB = cv2.resize(EMB, (150, int(150 * EMB.shape[0] / EMB.shape[1])), interpolation=cv2.INTER_AREA)


def put(out, L, y, k, color_bgr=True):
    hh = L.shape[0]
    alpha = L[..., 3:4] * k
    sh = cv2.GaussianBlur(L[..., 3], (0, 0), 10)[..., None] * k * 0.8
    out[y:y + hh] = out[y:y + hh] * (1 - sh)
    rgb = L[..., [2, 1, 0]] if color_bgr else L[..., :3]
    out[y:y + hh] = out[y:y + hh] * (1 - alpha) + rgb * 255 * alpha


LAST = None
OPEN = None


def endcard(t):
    global LAST, OPEN
    if LAST is None:
        LAST = s5_last(); OPEN = s1(0.0)
    d = t - END
    z = lerp(1.0, 1.03, d / (T - END))
    img = cv2.warpAffine(LAST, cv2.getRotationMatrix2D((W / 2, H / 2), 0, z), (W, H), borderMode=cv2.BORDER_REFLECT)
    out = img.astype(np.float32)
    scrim = ease(d / 0.6)                                             # stays down: the card dissolves straight into frame one
    yy = np.linspace(0, 1, H)[:, None, None]
    grad = np.interp(yy, [0, 0.26, 0.5, 0.62, 0.74, 1], [0.97, 0.95, 0.94, 0.86, 0.72, 0.6])
    out = out * (1 - grad * scrim) + np.array([6, 8, 10], np.float32) * grad * scrim
    out_k = 1 - ease((d - 1.7) / 0.55)
    put(out, NO, 470, 0.85 * ease((d - 0.15) / 0.5) * out_k)
    tk = ease((d - 0.25) / 0.9)
    put(out, TITLE, int(530 + 22 * (1 - tk)), tk * out_k)
    rw = int(360 * ease((d - 0.7) / 0.7))
    if rw > 2:
        y = 690
        x0 = W // 2 - rw // 2
        out[y:y + 2, x0:x0 + rw] = out[y:y + 2, x0:x0 + rw] * (1 - 0.85 * out_k) + np.array([106, 196, 233]) * 0.85 * out_k
    ek = ease((d - 0.9) / 0.6) * out_k                                # the emblem lands on the fork's ring
    eh, ew = EMB.shape[:2]
    ex, ey = W // 2 - ew // 2, 760
    ea = EMB[..., 3:4].astype(np.float32) / 255 * ek
    out[ey:ey + eh, ex:ex + ew] = out[ey:ey + eh, ex:ex + ew] * (1 - ea) + EMB[..., :3] * ea
    out = np.clip(out, 0, 255).astype(np.uint8)
    loop = ease((t - (T - 0.42)) / 0.42)                              # dissolve into frame one for the loop
    if loop > 0:
        out = cv2.addWeighted(out, 1 - loop, OPEN, loop, 0)
    return out


def frame(t):
    if t < S2: img = s1(t)
    elif t < S3: img = s2(t)
    elif t < S4: img = flip(s3(t))
    elif t < FL: img = s4(t)
    elif t < S5: img = flip(flight(t))
    elif t < END: img = flip(s5(t))
    else: return endcard(t)
    # short crossfades that hide the cuts the transitions do not already carry
    img = (img.astype(np.float32) * VIG).astype(np.uint8)
    return set_line(img, t)


if __name__ == '__main__':
    out = sys.argv[1]
    t0 = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0
    t1 = float(sys.argv[3]) if len(sys.argv) > 3 else T
    if out.endswith('.jpg'):                                         # contact sheet: python3 render.py sheet.jpg
        ts = [float(x) for x in sys.argv[2:]]
        ims = [cv2.resize(frame(t), (320, 569), interpolation=cv2.INTER_AREA) for t in ts]
        rows = [np.hstack(ims[i:i + 6]) for i in range(0, len(ims), 6)]
        cv2.imwrite(out, np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 88])
        sys.exit()
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS),
                          '-i', '-', '-i', 'audio_final.wav', '-ss', str(t0), '-map', '0:v', '-map', '1:a',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p',
                          '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    n0, n1 = int(t0 * FPS), int(round(t1 * FPS))
    for n in range(n0, n1):
        p.stdin.write(frame(n / FPS).tobytes())
        if n % 60 == 0:
            print(f'{n / FPS:5.1f}s', flush=True)
    p.stdin.close(); p.wait()
    print('done', out)
