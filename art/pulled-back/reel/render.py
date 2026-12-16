"""MOTICLIPS 002 PULLED BACK: 9:16 reel (1080x1920, 30 fps, 25.06 s).

Scenes (cut on the music's hits, see audio.py):
  01 PULL    0.00-4.85  the full draw against the gale; the camera is already moving on frame one,
                        then rides the drawing hand to his face (match cut into HOLD)
  02 HOLD    4.85-8.71  tight on the anchor, a slow push to the eye; rain; the cut is a defocus
  03 AIM     8.71-13.40 rack focus from his shoulder to the gold sun-disc across the chasm; the wind
                        drops out; the frame darkens for the breath
  04 RELEASE 13.40-16.40 the Wan shot from 01 (cut v2): the arrow leaves at 15.35 on the drop,
                        flash, shake
  flight     16.40-17.79 follow the arrow across the chasm into the disc (03's world, code arrow)
  05 MARK    17.79-22.64 the strike: flash, shake, gold burst; the camera pans to him on the far
                        ridge reaching for the next arrow
  end        22.64-25.06 house end card (number, title, rule), clears, dissolves into frame one
The five lines are set in code (Cormorant Garamond, bone, one size for all) and voiced.

python3 render.py out.mp4 [from_s to_s]
"""
import math
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
T = 25.056
S2, S3, S4, REL, FL, S5, END = 4.847, 8.709, 13.40, 15.35, 16.40, 17.788, 22.641
CLIP = '/home/claude/ndch-dreamforge-engine/art/pulled-back/pose/PULLED_BACK_04_RELEASE_cut_v2.mp4'
FONT_B = 'assets/CormorantGaramond-Bold.ttf'
FONT_R = 'assets/CormorantGaramond-Regular.ttf'
EMBLEM = 'assets/ndch_emblem_gold_rgba.png'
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
    return sharpen(cv2.imread(p), 0.3)


P1, P2, P3, P5 = (load_plate(f'{n}.png') for n in ('p1', 'p2', 'p3', 'p5'))

# 02: thin the breath (it read as cigarette smoke). The background there is a near-uniform navy, so pale
# wisps are pulled to it, leaving a faint trace; the bowstring (gold, saturated) and his face's rim light stay.
hsv = cv2.cvtColor(P2, cv2.COLOR_BGR2HSV).astype(np.float32)
bgc = np.median(P2[300:500, 1100:1300].reshape(-1, 3), 0).astype(np.float32)
diff = np.abs(P2.astype(np.float32) - bgc).max(2)
reg = np.zeros(P2.shape[:2], np.uint8)
cv2.rectangle(reg, (690, 440), (1200, 1135), 1, -1)
face = (hsv[..., 2] > 60) & (hsv[..., 1] > 60)                        # his skin, rim light and the gold string
keep = cv2.dilate(face.astype(np.uint8), np.ones((9, 9), np.uint8))
m = ((diff > 7) & (reg > 0) & (keep == 0)).astype(np.uint8)
m = cv2.dilate(m, np.ones((5, 5), np.uint8))
fill = np.full_like(P2, 0).astype(np.float32) + bgc
fill += np.random.default_rng(5).normal(0, 1.2, P2.shape)            # the background's own grain
a = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 3)[..., None] * 0.96
a *= (1 - cv2.GaussianBlur(keep.astype(np.float32), (0, 0), 2))[..., None]
P2 = np.clip(P2 * (1 - a) + fill * a, 0, 255).astype(np.uint8)
cv2.imwrite('/tmp/pb/p2_clean.png', P2)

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


LINES = [('Let it pull you back.', 0.45, S2 - 0.35),
         ('Hold it where it hurts.', 5.25, S3 - 0.30),
         ('One point. Everything else is weather.', 8.95, S4 - 0.35),
         ('Let go of everything but the aim.', S4 + 0.10, FL - 0.25),
         ('It only looked like retreat.', 18.60, END - 0.10)]
LINE_Y = 300
LAYERS = []
for txt, a, b in LINES:
    size = 74 if len(txt) < 30 else 56                          # the long AIM line fits the safe width
    LAYERS.append((text_layer(txt, size), a, b))


def set_line(img, t):
    out = img.astype(np.float32)
    for L, a, b in LAYERS:
        if t < a or t > b:
            continue
        k = min(ease((t - a) / 0.35), ease((b - t) / 0.3))
        rise = (1 - ease((t - a) / 0.5)) * 14
        y = int(LINE_Y + rise)
        alpha = L[..., 3:4] * k
        sh = cv2.GaussianBlur(L[..., 3], (0, 0), 9)[..., None] * k * 0.75   # soft shadow for contrast on any plate
        hh = L.shape[0]
        out[y:y + hh] = out[y:y + hh] * (1 - sh)
        out[y:y + hh] = out[y:y + hh] * (1 - alpha) + L[..., [2, 1, 0]] * 255 * alpha
    return np.clip(out, 0, 255).astype(np.uint8)


# ---------- the flight arrow (code), seen from behind and to the side, flexing (archer's paradox) ----------
def draw_arrow(img, tip, tail, flex, blur):
    layer = np.zeros((H, W), np.float32)
    n = 24
    pts = []
    for i in range(n + 1):
        u = i / n
        x = lerp(tail[0], tip[0], u); y = lerp(tail[1], tip[1], u)
        nx, ny = -(tip[1] - tail[1]), tip[0] - tail[0]
        ln = math.hypot(nx, ny) + 1e-6
        off = flex * math.sin(math.pi * u * 2)                    # an S that straightens out
        pts.append((x + nx / ln * off, y + ny / ln * off))
    pts = np.array(pts, np.int32)
    thick = max(3, int(math.hypot(tip[0] - tail[0], tip[1] - tail[1]) / 60))
    cv2.polylines(layer, [pts], False, 1.0, thick, cv2.LINE_AA)
    out = img.astype(np.float32)
    if blur > 0:
        k = np.zeros((1, int(blur) * 2 + 1), np.float32); k[0, :int(blur) + 1] = 1; k /= k.sum()
        layer = cv2.filter2D(layer, -1, k)
    rim = cv2.dilate(layer, np.ones((5, 5), np.uint8)) - layer
    out = out * (1 - rim[..., None] * 0.9) + np.array([120, 190, 230], np.float32) * rim[..., None] * 0.9   # gold rim light
    out = out * (1 - layer[..., None] * 0.95)                    # black shaft
    # bone fletching at the tail
    f = np.zeros((H, W), np.float32)
    tx, ty = tail
    ux, uy = (tail[0] - tip[0]), (tail[1] - tip[1]); ln = math.hypot(ux, uy) + 1e-6; ux, uy = ux / ln, uy / ln
    fl = max(30, ln * 0.12)
    for side in (-1, 1):
        p = np.array([[tx - ux * fl, ty - uy * fl], [tx, ty], [tx - ux * fl * 0.15 - uy * side * fl * 0.32, ty - uy * fl * 0.15 + ux * side * fl * 0.32]], np.int32)
        cv2.fillPoly(f, [p], 1.0, cv2.LINE_AA)
    out = out * (1 - f[..., None]) + np.array([228, 236, 240], np.float32) * f[..., None]
    return np.clip(out, 0, 255).astype(np.uint8)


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
    z = lerp(1.02, 1.10, ease(k))
    cx, cy = lerp(640, 600, k), lerp(960, 900, k)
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
    z = lerp(1.03, 1.16, ease(k))
    cx, cy = lerp(560, 470, ease(k)), lerp(900, 840, ease(k))
    img = cam(P3, cx, cy, z)
    # where the disc is in this frame
    hw, hh = W / 2 / z, H / 2 / z
    ccx = min(max(cx, hw), P3.shape[1] - hw); ccy = min(max(cy, hh), P3.shape[0] - hh)
    dx, dy = (DISC3[0] - ccx) * z + W / 2, (DISC3[1] - ccy) * z + H / 2
    m = np.zeros((H, W), np.float32)
    cv2.circle(m, (int(dx), int(dy)), int(230 * z), 1, -1)
    m = cv2.GaussianBlur(m, (0, 0), 90)[..., None]
    f = ease((d - 0.35) / 1.4)                                       # focus travels: shoulder sharp -> disc sharp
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
    i = int(tc); fr = tc - i
    a, b = CF[min(i, len(CF) - 1)], CF[min(i + 1, len(CF) - 1)]
    img = cv2.addWeighted(a, 1 - fr, b, fr, 0)
    sx, sy = shake(t, REL, 14)
    if sx or sy:
        M = np.float32([[1.02, 0, sx - W * 0.01], [0, 1.02, sy - H * 0.01]])
        img = cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    if t < S4 + 0.12:                                                # out of the breath's dark
        img = (img * lerp(0.55, 1, (t - S4) / 0.12)).astype(np.uint8)
    img = flash(img, t, REL, 0.22, 0.22)
    return add_rain(img, t + 3.0, 0.7)


# the flight plate: the chasm from 05's right half (mist, falls, no disc, no archer), widened so it can stream past
_fp = P5[760:1920, 560:1280]
FPLATE = cv2.resize(_fp, (int(_fp.shape[1] * H / _fp.shape[0]), H), interpolation=cv2.INTER_CUBIC)
FPLATE = np.hstack([FPLATE, cv2.flip(FPLATE, 1), FPLATE, cv2.flip(FPLATE, 1)])   # long enough to scroll; the streak hides the joins
FPLATE = cv2.convertScaleAbs(FPLATE, alpha=0.62)


def flight(t):                                 # follow the arrow across the chasm: side-on tracking shot
    d = t - FL
    k = d / (S5 - FL)
    speed = lerp(1400, 3400, k ** 1.5)                               # slow motion that snaps to real speed
    x0 = int((d * 1400 + k ** 2.5 * 1800) % (FPLATE.shape[1] - W))
    img = FPLATE[:, x0:x0 + W].copy()
    blur = int(lerp(90, 200, k))
    kern = np.ones((1, blur), np.float32) / blur
    img = cv2.filter2D(img, -1, kern).astype(np.float32)            # the world streaks past
    # speed lines: thin streaks of rain-lit air racing right
    lines = np.zeros((H, W), np.float32)
    r = np.random.default_rng(int(d * 30))
    for _ in range(26):
        y = int(r.uniform(0.15, 0.85) * H); x = int(r.uniform(-0.3, 1.0) * W); ln = int(r.uniform(180, 520))
        cv2.line(lines, (x, y), (x + ln, y), float(r.uniform(0.25, 0.7)), 1, cv2.LINE_AA)
    img += cv2.GaussianBlur(lines, (0, 0), 0.8)[..., None] * np.array([150, 160, 170], np.float32)
    # the disc's gold light grows from the left as the arrow closes in
    xx = np.linspace(0, 1, W)[None, :, None]
    glow = np.clip(1 - xx * 1.6, 0, 1) ** 2 * (k ** 2) * 0.9
    img = np.clip(img * (1 - glow * 0.3) + glow * np.array([80, 170, 235], np.float32) * 1.1, 0, 255).astype(np.uint8)
    # the arrow holds the centre of the frame, flying left, flexing in an S that settles (archer's paradox)
    cx, cy = W / 2 + lerp(60, -40, k), H * 0.5
    length = 1000
    tip = (cx - length / 2, cy - 18)
    tail = (cx + length / 2, cy + 18)
    flex = lerp(26, 3, k) * math.sin(d * 34)
    img = draw_arrow(img, tip, tail, flex=flex, blur=0)
    # a gold arrowhead
    hx, hy = int(tip[0]), int(tip[1])
    pts = np.array([[hx - 34, hy - 2], [hx + 4, hy - 12], [hx + 4, hy + 10]], np.int32)
    cv2.fillPoly(img, [pts], (79, 169, 214), cv2.LINE_AA)
    if k > 0.85:                                                     # the disc's light floods in just before the hit
        img = flash(img, t, S5 - 0.21, 0.5, 0.21, (120, 200, 245))
    return img                                                       # the speed lines are the rain here


def s5(t):                                     # MARK
    d = t - S5
    punch = lerp(1.12, 1.0, ease(d / 0.25))
    pan = ease((d - 1.0) / 3.4)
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
    return s5(END - 1e-3)


# ---------- end card (house layout) ----------
NO = text_layer('002', 40, 0.5, FONT_R)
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
    scrim = ease(d / 0.6) * (1 - ease((d - 1.75) / 0.6))
    yy = np.linspace(0, 1, H)[:, None, None]
    grad = np.interp(yy, [0, 0.26, 0.5, 0.62, 0.74, 1], [0.97, 0.9, 0.82, 0.4, 0.0, 0.0])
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
    elif t < S4: img = s3(t)
    elif t < FL: img = s4(t)
    elif t < S5: img = flight(t)
    elif t < END: img = s5(t)
    else: return endcard(t)
    # short crossfades that hide the cuts the transitions do not already carry
    img = (img.astype(np.float32) * VIG).astype(np.uint8)
    return set_line(img, t)


if __name__ == '__main__':
    out = sys.argv[1]
    t0 = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0
    t1 = float(sys.argv[3]) if len(sys.argv) > 3 else T
    if out.endswith('.jpg'):                                         # contact sheet: python3 render.py sheet.jpg
        ts = [16.45, 16.8, 17.1, 17.4, 17.6, 17.75]
        ims = [cv2.resize(frame(t), (270, 480)) for t in ts]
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
