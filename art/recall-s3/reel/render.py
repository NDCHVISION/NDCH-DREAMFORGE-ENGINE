"""THE RECALL S3 (THE SIX): 9:16 motion reel from the ten textless masters.

Each 1242x2208 plate (the master pixel-exact in the middle, the outpainted world round it) is lifted into 2.5D with
its Depth Anything V2 map and given its own camera. Seven beats carry Wan 2.2 image-to-video takes (free lane,
release free-recall-s3-clips), QC'd frame by frame: only each take's clean span is used, slowed with optical-flow
in-betweens, pasted over the master's 9:16 centre with the master's own fine detail put back where nothing moves.
Header, line and emblem are set in frame space; cuts land on the beat of Anansesem (The Recall). Every join is
made for its moment:

  1>2 NAMES>LOST         one son's glint is the last light; the frame breathes out to the lone wanderer
  2>3 LOST>SWALLOW       the frame drops: down from the jungle into the river
  3>4 SWALLOW>ROAD       the jaws close: an iris snaps shut on the mouth, two black frames, then miles away
  4>5 ROAD>RIVER         a whip down off the road to the riverbed
  5>6 RIVER>OPENING      the last of the river pours into a white-gold flare that opens on the cut
  6>7 OPENING>TALONS     a whip up: into the sky with the falcon
  7>8 TALONS>CATCH       the drop: the frame falls with him
  8>9 CATCH>LIGHT        the landing ring flashes and settles into the light he found
  9>10 LIGHT>MOON        the light carries the camera up: hung in the sky
  10>end                 the moon floods the frame, the end card lands, and dissolves back to frame one

usage: python3 render.py out.mp4 [from_s to_s] | python3 render.py --stills t1 t2 ...
"""
import json, math, os, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
PW, PH, AL, AT, AS = 1242, 2208, 81, 294, 1080 / 1024     # plate size; the art's place and scale in it
ASSETS = '/home/claude/ndch-dreamforge-engine/assets'
HERE = os.path.dirname(os.path.abspath(__file__))
tl = json.load(open('timeline.json'))
# v4: X's question is spoken on the end card, so X's line is timed to its first sentence only (vo 0.043..4.016 s)
Q_SPLIT, Q_LEAD = 4.2, 0.9
tl['speech'][9] = [tl['speech'][9][0], 4.016]
S, D, TOTAL, ENDC = tl['starts'], tl['durs'], tl['total'], tl['end_card']
# CATCH lands on the word 'land', the line's last word; the fall itself takes the 1.2 s before it
LAND = tl['vo_at'][7] + tl['speech'][7][0] + 0.95 * (tl['speech'][7][1] - tl['speech'][7][0])
LAND_TAU = (LAND - S[7]) / D[7]
FALL_TAU = 1.2 / D[7]
COLD = 1.4      # the cold open: the fish erupts and the jaws snap shut before the story begins
BEAT = tl['beat']
NS = 10
GRID_T0 = 0.19
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
LINES = json.load(open(os.path.join(HERE, 'lines.json')))
# LINES['10'] = LINES['10'][:1]      # (v2.4: removed; the question is read on X itself) v4: the reel says X's question on the end card only (the carousel keeps it on slide X)
ROMAN = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X']


def A(x, y):
    """art px (1024x1536 master) to plate px"""
    return AL + x * AS, AT + y * AS


# camera per slide: (y0 start, y0 end) frame-top offset into the plate (0..288), (z start, z end), parallax px, x drift
CAM = [((200, 170), (1.0, 1.05), 12, 0),     # NAMES: a slow push along the line of sons
       ((150, 170), (1.16, 1.0), 20, 0),     # LOST: pull back, he is small and alone
       ((240, 170), (1.0, 1.06), 4, 0),      # SWALLOW: low at the waterline, pushing in (clip)
       ((240, 250), (1.08, 1.04), 8, -110),  # ROAD: travel the strand from the sons back to the father (clip)
       ((140, 170), (1.05, 1.08), 4, 0),     # RIVER: in on the son who drinks (clip)
       ((200, 180), (1.0, 1.05), 4, 0),      # OPENING: hold, very slow push (clip)
       ((260, 225), (1.04, 1.09), 4, 0),     # TALONS: a short lift and push (v4: tilting to 120 showed the clip top edge cutting the wings)
       ((60, 288), (1.10, 1.02), 6, 0),      # CATCH: the frame falls from father to son
       ((210, 160), (1.0, 1.12), 20, 70),    # LIGHT: walk with them into the light
       ((90, 170), (1.18, 1.0), 10, 0)]      # MOON: pull back from the moon to the family (clip)

SONS = [(170, 815), (285, 650), (497, 770), (550, 560), (790, 525), (808, 770)]   # NAMES, roll-call order (measured on the master)
WANDER = (530, 620)
MOUTH = (440, 330)
CUT = (430, 520)
FATHER, SON = (512, 330), (512, 980)
LIGHT = (1000, 520)
ROAD = ((950, 470), (335, 605))       # the gold strand, sons' end to the father's cliff
MOON = (512, 250)

# Wan takes: slide -> (file, first frame, last frame, tau where it starts, tau where it ends). QC notes:
#  III take 2: the jaws rise to him; after frame 36 he sits on the lip (wrong story), so the cut closes the jaws
#  VII take 1: the wings morph after frame 28
#  VIII take 1: the gold erupts and swallows both after frame 44; the catch itself is a camera fall in code
CLIPS = {2: ('recall3_03_the_swallow_take2', 0, 34, 0.22, 1.0),
         3: ('recall3_04_the_road_take2', 0, 80, 0.0, 1.0),
         4: ('recall3_05_the_river_take2', 0, 76, 0.0, 1.0),
         5: ('recall3_06_the_opening_take1', 0, 80, 0.0, 1.0),
         6: ('recall3_07_the_talons_take1', 0, 26, 0.05, 1.0),
         7: ('recall3_08_the_catch_take1', 0, 40, 0.0, 0.55),
         9: ('recall3_10_the_moon_take1', 0, 80, 0.0, 1.0)}
CX0, CW = 80, 864          # the clips are the master's centre 9:16 (cols 80..944, full height)


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def smooth_noise(seed, t, f=1.0):
    r = np.random.default_rng(seed); ph = r.uniform(0, 6.28, 3); fr = f * np.array([1.0, 1.7, 2.9])
    return float(sum(np.sin(2 * np.pi * fr[k] * t + ph[k]) / (k + 1) for k in range(3)) / 1.83)


def beat_phase(t):
    """0 on each beat of the music, rising to 1 just before the next"""
    return ((t - GRID_T0) / BEAT) % 1.0


def pulse(t, decay=0.22):
    return math.exp(-beat_phase(t) * BEAT / decay)


def load():
    P = []
    for i in range(NS):
        E = cv2.imread(f'plates/plate{i + 1:02d}.png').astype(np.float32)
        Dm = cv2.GaussianBlur(np.load(f'plates/pdepth{i + 1:02d}.npy'), (0, 0), 3).astype(np.float32)
        d = dict(E=E, D=Dm)
        if i in CLIPS: d['clip'] = Clip(i, E)
        P.append(d)
    return P


class Clip:
    """a Wan take, read once, colour-matched to the master and placed over the master's 9:16 centre in the plate"""
    def __init__(self, i, E):
        name, self.f0, self.f1, self.a, self.b = CLIPS[i]
        cap = cv2.VideoCapture(f'clips/{name}.mp4'); fr = []
        while True:
            ok, im = cap.read()
            if not ok: break
            fr.append(im.astype(np.float32))
        self.fr = fr
        self.x0 = int(round(AL + CX0 * AS)); self.w = int(round(CW * AS)); self.y0 = AT; self.h = int(round(1536 * AS))
        art = E[self.y0:self.y0 + self.h, self.x0:self.x0 + self.w]
        f0 = cv2.resize(fr[0], (self.w, self.h), interpolation=cv2.INTER_CUBIC)
        self.gain = (cv2.GaussianBlur(art, (0, 0), 25) + 4) / (cv2.GaussianBlur(f0, (0, 0), 25) + 4)
        self.gain = np.clip(self.gain, 0.6, 1.6)
        self.art = art
        self.art_lp = cv2.GaussianBlur(art, (0, 0), 2.2); self.art_hp = art - self.art_lp
        r = np.minimum.reduce([np.arange(self.w)[None].repeat(self.h, 0), np.arange(self.w)[::-1][None].repeat(self.h, 0)]).astype(np.float32)
        self.wm = (0.5 - 0.5 * np.cos(np.pi * np.clip(r / 40, 0, 1)))[..., None]
        self.cache = {}
        self.dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)

    def raw(self, x):
        """frame at fractional index x, with an optical-flow in-between for slow motion"""
        k = int(math.floor(x)); u = x - k
        k = min(max(k, 0), len(self.fr) - 1); k2 = min(k + 1, len(self.fr) - 1)
        if u < 0.04 or k2 == k: return self.fr[k]
        if u > 0.96: return self.fr[k2]
        key = (k, 'flow')
        if key not in self.cache:
            g1 = cv2.cvtColor(self.fr[k].astype(np.uint8), cv2.COLOR_BGR2GRAY); g2 = cv2.cvtColor(self.fr[k2].astype(np.uint8), cv2.COLOR_BGR2GRAY)
            if len(self.cache) > 12: self.cache.clear()
            self.cache[key] = (self.dis.calc(g1, g2, None), self.dis.calc(g2, g1, None))
        fw, bw = self.cache[key]
        h, w = fw.shape[:2]; gy, gx = np.mgrid[0:h, 0:w].astype(np.float32)
        a = cv2.remap(self.fr[k], gx - fw[..., 0] * u, gy - fw[..., 1] * u, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        b = cv2.remap(self.fr[k2], gx - bw[..., 0] * (1 - u), gy - bw[..., 1] * (1 - u), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        return a * (1 - u) + b * u

    def plate(self, E, tau):
        p = min(max((tau - self.a) / (self.b - self.a), 0.0), 1.0)
        return self.plate_x(E, self.f0 + (self.f1 - self.f0) * p)

    def plate_x(self, E, x):
        if x <= 0.02: return E
        f = cv2.resize(self.raw(x), (self.w, self.h), interpolation=cv2.INTER_CUBIC) * self.gain
        lp = cv2.GaussianBlur(f, (0, 0), 2.2)
        still = np.exp(-np.abs(lp - self.art_lp).mean(2, keepdims=True) / 10.0)     # the master's detail where nothing moved
        f = lp + (f - lp) * (1 - still) * 1.35 + self.art_hp * still
        out = E.copy()
        reg = out[self.y0:self.y0 + self.h, self.x0:self.x0 + self.w]
        out[self.y0:self.y0 + self.h, self.x0:self.x0 + self.w] = reg * (1 - self.wm) + f * self.wm
        return out


# ------------------------------------------------------------------ camera
class Cam:
    """the frame's window into the plate: frame = (plate - (ox, oy)) * z"""
    def __init__(self, cx, cy, z):
        self.z = z; self.ox = cx - W / (2 * z); self.oy = cy - H / (2 * z)

    def f(self, px, py):
        return (px - self.ox) * self.z, (py - self.oy) * self.z


def cam_for(i, tau, extra=(0.0, 0.0, 1.0)):
    (y0a, y0b), (za, zb), amp, dx = CAM[i]
    e = ease(tau) if i else (tau * (2 - tau) if tau < 1 else 1.0)     # the opening is already moving on frame one
    if i == 7:                                                         # CATCH: tight on the father, then the fall
        f0 = LAND_TAU - FALL_TAU
        if tau < f0:
            k = tau / f0; z = 1.78 - 0.06 * k; y0 = -80 + 10 * k; e = 0.0
        else:
            e = min(1.0, (tau - f0) / FALL_TAU) ** 2.2
            z = 1.72 + (1.0 - 1.72) * e; y0 = -70 + (250 + 70) * e
        z *= extra[2]
        cx = PW / 2 + extra[0]; cy = y0 + H / 2 + extra[1]
        t = S[i] + tau * D[i]
        age = t - LAND
        if age > 0:
            sh = 26 * math.exp(-age / 0.45)
            cx += sh * smooth_noise(3, t, 4.0); cy += sh * smooth_noise(4, t, 3.6)
        return Cam(cx, cy, z), e, amp
    z = (za + (zb - za) * e) * extra[2]
    y0 = y0a + (y0b - y0a) * e
    cx = PW / 2 + dx * e + extra[0]; cy = y0 + H / 2 + extra[1]
    t = S[i] + tau * D[i]
    if False:
        age = 0
        if age > 0:
            sh = 20 * math.exp(-age / 0.5)
            cx += sh * smooth_noise(3, t, 4.0); cy += sh * smooth_noise(4, t, 3.6)
    if i == 2:                                                     # SWALLOW: the water heaves
        cy += 6 * smooth_noise(5, t, 0.8)
    k = sum(1 for c in SUBCUTS if S[i] - 1e-6 < c <= t)           # v2 template: a new framing every few beats
    if k:                                                           # v2.2: each re-frame is a fast eased push (0.28 s), not a jump
        last = max(c for c in SUBCUTS if S[i] - 1e-6 < c <= t)
        g = ease((t - last) / 0.28)
        za_, pa_ = (1.0 + 0.10 * (k - 1), min(0.9, 0.3 * (k - 1)))   # v2.3: a step-in on each re-frame, never back out
        zb_, pb_ = (1.0 + 0.10 * k, min(0.9, 0.3 * k))
        za_, zb_ = min(za_, 1.42), min(zb_, 1.42)
        zt = za_ + (zb_ - za_) * g; pull = pa_ + (pb_ - pa_) * g
        fx, fy = A(*FOCUS[i])
        z *= zt; cx += (fx - cx) * pull; cy += (fy - cy) * pull
    z *= 1 + 0.014 * pulse(t, 0.16)
    cx = min(max(cx, W / (2 * z)), PW - W / (2 * z)); cy = min(max(cy, H / (2 * z)), PH - H / (2 * z))
    return Cam(cx, cy, z), e, amp


SUBCUTS = tl.get('subcuts', [])
SHOTS = [(1.40, 0.95), (1.12, 0.25)]
FOCUS = [(512, 700), (475, 625), (500, 480), (640, 560), (500, 900), (475, 860), (480, 380), (512, 700), (520, 820), (512, 880)]


def view(P, i, tau, extra=(0.0, 0.0, 1.0)):
    cam, e, amp = cam_for(i, tau, extra)
    sx = XX / cam.z + cam.ox; sy = YY / cam.z + cam.oy
    d = P[i]
    if amp:
        ph = (e - 0.5) * 2
        Dv = cv2.remap(d['D'], sx, sy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        sx = sx + amp * (Dv - 0.5) * ph
        sy = sy + amp * 0.7 * (Dv - 0.5) * ph
    src = d['clip'].plate(d['E'], tau) if 'clip' in d else d['E']
    img = cv2.remap(src, sx.astype(np.float32), sy.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return img, cam


# ------------------------------------------------------------------ light, in frame space
def glow(img, x, y, r, rgb, k):
    if k <= 0.003: return img
    x0, x1 = int(max(0, x - 3 * r)), int(min(W, x + 3 * r)); y0, y1 = int(max(0, y - 3 * r)), int(min(H, y + 3 * r))
    if x1 <= x0 or y1 <= y0: return img
    g = np.exp(-(((XX[y0:y1, x0:x1] - x) ** 2 + (YY[y0:y1, x0:x1] - y) ** 2) / (2 * r * r)))
    img[y0:y1, x0:x1] += (g * k)[..., None] * (np.array(rgb, np.float32) / 255)
    return img


def dot(img, x, y, r, rgb, k):
    return glow(img, x, y, r, rgb, k)


def trail(layer, pts, width, k):
    """a soft line along pts on the light layer (brightness k at the head, fading to the tail)"""
    n = len(pts)
    for j in range(n - 1):
        a = k * (1 - j / n)
        cv2.line(layer, (int(pts[j][0] * 4), int(pts[j][1] * 4)), (int(pts[j + 1][0] * 4), int(pts[j + 1][1] * 4)),
                 float(a), max(1, int(width)), cv2.LINE_AA, shift=2)


def apply_light(img, layer, rgb=None, soft=1.4):
    rgb = np.array(rgb or (150, 225, 255), np.float32) / 255
    core = cv2.GaussianBlur(layer, (0, 0), soft)
    halo = cv2.GaussianBlur(layer, (0, 0), 6) * 0.8
    return img + (core + halo)[..., None] * rgb


WG = (150, 225, 255)       # white-gold (BGR)
GOLD = (60, 165, 240)

_streams = np.random.default_rng(21).uniform(0, 1, (46, 4))


def line_t(i, frac):
    """reel time at which the narrator is frac of the way through slide i's line"""
    a0, a1 = tl['speech'][i]; at = tl['vo_at'][i]
    return at + a0 + (a1 - a0) * frac


def sun(img, cam, c, k, r1=220, r2=60):
    x, y = cam.f(*A(*c))
    img = glow(img, x, y, r1, GOLD, 30 * k)
    return glow(img, x, y, r2, WG, 50 * k)


def roll_call(img, cam, t):
    """NAMES: a glint lands on each son in turn as the narrator counts them, then all six hold a low glow"""
    t0 = line_t(0, 0.05); t1 = line_t(0, 0.36)
    for k, p in enumerate(SONS):
        tk = t0 + (t1 - t0) * k / 5
        age = t - tk
        if age < 0: continue
        x, y = cam.f(*A(*p))
        flash = math.exp(-age / 0.45)
        img = glow(img, x, y, 120, GOLD, 70 * flash + 14)
        img = glow(img, x, y, 30, WG, 160 * flash)
    return img


def ring(img, cam, t, t0, c, life=1.1, speed=1300):
    """a ring of refraction and light running out from c (the landing)"""
    age = t - t0
    if age < 0 or age > life: return img
    cx, cy = cam.f(*A(*c))
    R = 40 + speed * age
    r = np.hypot(XX - cx, (YY - cy) * 1.6)
    band = np.exp(-((r - R) / 38) ** 2) * (1 - age / life)
    amp = 20 * band
    ux, uy = (XX - cx) / (r + 1e-3), (YY - cy) / (r + 1e-3)
    out = cv2.remap(img, (XX - ux * amp).astype(np.float32), (YY - uy * amp).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    out = out + band[..., None] * 70 * np.array([0.6, 0.85, 1.0], np.float32)
    return glow(out, cx, cy, 90, WG, 90 * math.exp(-age / 0.25))


_dust = np.random.default_rng(55).uniform(0, 1, (140, 4))


def dust_burst(img, cam, t, t0, c):
    age = t - t0
    if age < 0 or age > 2.4: return img
    cx, cy = cam.f(*A(*c))
    L = np.zeros((H, W), np.float32)
    for a, s_, p, q in _dust:
        ang = a * 2 * math.pi; v = 300 + 900 * s_
        d = v * (1 - math.exp(-age / 0.7)); x, y = cx + math.cos(ang) * d, cy + math.sin(ang) * d * 0.45 - 40 * age
        fade = max(0.0, 1 - age / (1.2 + 1.2 * p))
        if fade > 0: cv2.circle(L, (int(x * 4), int(y * 4)), int(4 + 6 * q), float(120 * fade), -1, cv2.LINE_AA, shift=2)
    return apply_light(img, L, GOLD, 1.2)


_motes = np.random.default_rng(3).uniform(0, 1, (70, 5))


def motes(img, t, k=1.0):
    for x, y, z, s, p in _motes:
        depth = 0.3 + z
        px = (x * W + 30 * math.sin(t * 0.4 + p * 6)) % W
        py = (y * H - t * 40 * depth) % H
        a = (0.25 + 0.5 * z) * (0.5 + 0.5 * math.sin(t * (1 + s) + p * 6)) * k
        if a < 0.05: continue
        img = dot(img, px, py, 1.0 + 2.2 * z, (90, 180, 245), a * 200)
    return img




def effects(img, cam, i, tau):
    t = S[i] + tau * D[i]
    if i == 0: img = roll_call(img, cam, t)
    elif i == 1:                                        # LOST: one faint light on him, far from home
        x, y = cam.f(*A(*WANDER)); img = glow(img, x, y - 10, 60, GOLD, 10 + 6 * pulse(t, 0.5))
    elif i == 3:                                        # ROAD: light runs down the strand to the father, on every second beat
        (x0, y0), (x1, y1) = ROAD
        per = 2 * tl['beat']
        for back, k in ((0.0, 1.0), (0.05, 0.55), (0.10, 0.3), (0.15, 0.15)):
            u = ((t - S[3]) / per - back * 2) % 1.0
            x, y = cam.f(*A(x0 + (x1 - x0) * u, y0 + (y1 - y0) * u))
            img = glow(img, x, y, 26, GOLD, 70 * k)
            img = glow(img, x, y, 7, WG, 170 * k)
    elif i == 5:                                        # OPENING: the light out of the cut swells as he walks out
        img = sun(img, cam, CUT, 0.25 + 0.5 * ease(tau), 260, 70)
    elif i == 7:                                        # CATCH: the landing
        tl_ = LAND
        img = ring(img, cam, t, tl_, SON)
        img = dust_burst(img, cam, t, tl_, SON)
    elif i == 8:                                        # LIGHT: the light breathes on the beat
        img = sun(img, cam, LIGHT, 0.55 + 0.25 * pulse(t, 0.5) + 0.3 * ease(tau), 300, 90)
    elif i == 9:
        img = sun(img, cam, MOON, 0.25 + 0.15 * ease(tau), 330, 120)
    return img


# ------------------------------------------------------------------ type (frame space)
SERIF = f'{ASSETS}/fonts/CormorantGaramond-Regular.ttf'
SERIF_B = f'{ASSETS}/fonts/CormorantGaramond-Bold.ttf'
EMB = cv2.imread(f'{ASSETS}/brand/ndch_emblem_gold_rgba.png', cv2.IMREAD_UNCHANGED)
LINE_Y, LINE_PX, LEFT = 1270, 60, 64      # v2.1
_tcache = {}


def _word_masks(i):
    """each word of slide i's line as its own mask, plus the header and the wordmark"""
    if i in _tcache: return _tcache[i]
    px = LINE_PX
    widest = max(ImageFont.truetype(SERIF, LINE_PX).getlength(ln) for ln in LINES[str(i + 1)])
    if widest > W * 0.80 - LEFT: px = int(LINE_PX * (W * 0.80 - LEFT) / widest)      # v2.5: clear of the right-hand buttons (80 % of the width)      # a long line is set smaller, never off the edge
    f_line = ImageFont.truetype(SERIF, px); f_hdr = ImageFont.truetype(SERIF_B, 36); f_mk = ImageFont.truetype(SERIF_B, 32)
    words = []
    y = LINE_Y
    for ln in LINES[str(i + 1)]:
        x = LEFT
        im0 = Image.new('L', (W, H)); dr0 = ImageDraw.Draw(im0)
        for wd in ln.split(' '):
            im = Image.new('L', (W, H)); dr = ImageDraw.Draw(im)
            dr.text((x, y), wd, font=f_line, fill=255)
            words.append(np.array(im, np.float32) / 255)
            x += dr0.textlength(wd + ' ', font=f_line)
        y += int(px * 1.16)
    hdr = 'THE RECALL  ·  SEASON 3' if i == 0 else f'THE RECALL  ·  {ROMAN[i]}'
    im = Image.new('L', (W, H)); dr = ImageDraw.Draw(im)
    ws = [dr.textlength(c, font=f_hdr) for c in hdr]; tw = sum(ws) + 9 * (len(hdr) - 1); x = (W - tw) / 2
    for c, w_ in zip(hdr, ws): dr.text((x, 250), c, font=f_hdr, fill=255); x += w_ + 9
    hm = np.array(im, np.float32) / 255
    im = Image.new('L', (W, H)); dr = ImageDraw.Draw(im)
    ws = [dr.textlength(c, font=f_mk) for c in 'NDCH']; tw = sum(ws) + 18; x = 900 - tw
    x = (W - tw) / 2 + 22
    for c, w_ in zip('NDCH', ws): dr.text((x, 302), c, font=f_mk, fill=255); x += w_ + 6
    mk = np.array(im, np.float32) / 255
    e = cv2.resize(EMB, (int(34 * EMB.shape[1] / EMB.shape[0]), 34), interpolation=cv2.INTER_AREA)
    ex, ey = int((W - tw) / 2 - e.shape[1] + 12), 305
    em = np.zeros((H, W, 4), np.float32); em[ey:ey + e.shape[0], ex:ex + e.shape[1]] = e
    shadow_src = np.clip(sum(words) + hm + mk, 0, 1)
    sh = cv2.GaussianBlur(shadow_src, (0, 0), 7)
    _tcache[i] = (words, hm, mk, em, sh, [len(ln.split(' ')) for ln in LINES[str(i + 1)]])
    return _tcache[i]


def type_layer(img, i, t, fade=1.0):
    words, hm, mk, em, sh, _ = _word_masks(i)
    a0, a1 = tl['speech'][i]; at = tl['vo_at'][i]
    s0, s1 = at + a0, at + a1
    text = ' '.join(LINES[str(i + 1)]).split(' ')
    lens = np.cumsum([len(w) + 1 for w in text]); lens = lens / lens[-1]
    # the dark under the line, so it reads over any art
    g = (np.clip((YY[:, :1] - 960) / 260, 0, 1) ** 1.3 * 0.76 + np.clip((YY[:, :1] - 1560) / 200, 0, 1) * 0.3) * fade
    img = img * (1 - g[..., None])
    hk = (1.0 if i == 0 else ease((t - S[i] + 0.05) / 0.35)) * fade
    img = img * (1 - (np.clip((460 - YY[:, :1]) / 220, 0, 1) * 0.86 * fade)[..., None])
    vis = np.zeros((H, W), np.float32); shk = np.zeros((H, W), np.float32)
    for k, m in enumerate(words):
        wt = s0 + (s1 - s0) * (lens[k - 1] if k else 0.0) - 0.06
        a = (1.0 if i == 0 and k < 4 else ease((t - wt) / 0.28)) * fade      # v2.4: the hook sentence is on screen from frame one
        if a <= 0: continue
        vis = np.maximum(vis, m * a)
    shk = sh * max(vis.max(), hk * 0.5)
    img = img * (1 - 0.75 * shk[..., None])
    img = img * (1 - vis[..., None]) + vis[..., None] * np.array([214, 230, 238], np.float32)
    gold = np.array([98, 172, 214], np.float32)
    hv = hm * hk; img = img * (1 - hv[..., None]) + hv[..., None] * gold
    mv = mk * hk; img = img * (1 - mv[..., None]) + mv[..., None] * gold
    ea = em[..., 3:4] / 255 * hk
    return img * (1 - ea) + em[..., :3] * ea


# ------------------------------------------------------------------ end card
def text_mask(lines):
    im = Image.new('L', (W, H), 0); dr = ImageDraw.Draw(im)
    for txt, size, y, track in lines:
        f = ImageFont.truetype(SERIF, size)
        ws = [dr.textlength(c, font=f) for c in txt]; tw = sum(ws) + track * (len(txt) - 1); x = (W - tw) / 2
        for c, w_ in zip(txt, ws): dr.text((x, y), c, font=f, fill=255); x += w_ + track
    return np.array(im, np.float32) / 255


_card = {}


def end_card(f):
    if not _card:
        _card['t'] = text_mask([('THE RECALL', 92, 1010, 22)])
        _card['s'] = text_mask([('SEASON 3', 40, 1135, 16), ('Who caught you when you fell?', 52, 1210, 1)])
        _card['e'] = cv2.resize(EMB, (210, int(210 * EMB.shape[0] / EMB.shape[1])), interpolation=cv2.INTER_AREA)
    img = np.zeros((H, W, 3), np.float32)
    yy = YY - 980; xx = XX - 540
    img += (np.exp(-(xx ** 2 / 9e4 + yy ** 2 / 2.2e5)) * 38)[..., None] * np.array([0.35, 0.7, 1.0], np.float32)
    e = _card['e']; a_e = ease(f / 0.25); s = 1.12 - 0.12 * a_e
    ee = cv2.resize(e, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    h, w = ee.shape[:2]; x0, y0 = W // 2 - w // 2, 870 - h
    al = ee[..., 3:4].astype(np.float32) / 255 * a_e
    img[y0:y0 + h, x0:x0 + w] = img[y0:y0 + h, x0:x0 + w] * (1 - al) + ee[..., :3].astype(np.float32) * al
    gold = np.array([120, 200, 238], np.float32)
    k = ease((f - 0.12) / 0.25)
    img = img * (1 - _card['t'][..., None] * k) + _card['t'][..., None] * gold * k
    sa = _card['s'] * ease((f - 0.3) / 0.25) * 0.85
    return img * (1 - sa[..., None]) + sa[..., None] * np.array([200, 222, 236], np.float32)


# ------------------------------------------------------------------ the lens (one finish over every frame)
_GOLD = np.array([0.42, 0.78, 1.0], np.float32)
_grain = np.stack([cv2.GaussianBlur(g, (0, 0), 0.9) * 2.2 for g in np.random.default_rng(11).normal(0, 1, (8, H // 3, W // 3)).astype(np.float32)])


_EDGE = (1 - np.clip((YY[:, :1] - 1500) / 260, 0, 1) ** 1.1 * 0.97)[..., None]


def lens(img, t):
    x = np.clip(img, 0, 255) * _EDGE
    sm = cv2.resize(x, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    hsv = cv2.cvtColor(sm.astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32)
    v = hsv[..., 2] / 255.0; sat = hsv[..., 1] / 255.0
    gold = np.clip((sat - 0.3) / 0.25, 0, 1)
    hal = cv2.GaussianBlur(np.clip((v - 0.62) / 0.38, 0, 1) ** 1.5 * (0.35 + 0.65 * gold), (0, 0), 7)
    hot = np.clip((v - 0.80) / 0.2, 0, 1) ** 2 * gold
    streak = cv2.GaussianBlur(hot, (0, 0), sigmaX=34, sigmaY=0.8) * 3.0
    x = x + cv2.resize(hal * 38 + streak * 46, (W, H), interpolation=cv2.INTER_CUBIC)[..., None] * _GOLD
    g = cv2.resize(_grain[(int(round(t * FPS)) // 3) % len(_grain)], (W, H), interpolation=cv2.INTER_LINEAR)
    lum = x.mean(2, keepdims=True) / 255.0
    return x + g[..., None] * (1.9 * (1 - lum) + 0.4)


# ------------------------------------------------------------------ frames and joins
TR = BEAT


def slide_frame(P, i, tau, extra=(0.0, 0.0, 1.0), with_type=True):
    img, cam = view(P, i, tau, extra)
    img = effects(img, cam, i, tau)
    t = S[i] + tau * D[i]
    img = motes(img, t, 0.5 if i in CLIPS else 1.0)
    return img


def vblur(img, px):
    if px < 2: return img
    k = np.zeros((int(px) | 1, 1), np.float32); k[:] = 1 / k.size
    return cv2.filter2D(img, -1, k)


def stack_whip(a, b, g, up):
    """the camera travels from a to the slide stacked above (up) or below it; the two meet in a soft 200 px fade"""
    O = 200
    top, bot = (b, a) if up else (a, b)
    canvas = np.zeros((2 * H - O, W, 3), np.float32)
    canvas[:H] = top
    ramp = np.linspace(0, 1, O)[:, None, None]
    canvas[H - O:H] = top[H - O:] * (1 - ramp) + bot[:O] * ramp
    canvas[H:] = bot[O:]
    span = H - O
    y0 = int(round((1 - g) * span)) if up else int(round(g * span))
    return vblur(canvas[y0:y0 + H], 80 * math.sin(math.pi * g))


def iris(img, c, k):
    """a soft iris closing on c (k 0 open .. 1 shut)"""
    x, y = c
    R = (1 - k) * 2300 + 1
    m = np.clip((R - np.hypot(XX - x, YY - y)) / 90, 0, 1)
    return img * m[..., None]


def join(P, i, img, f, out):
    """i: the join's left slide; f 0..1 through this half of the join"""
    g = 0.5 * ease(f) if out else 0.5 + 0.5 * ease(f)            # 0..1 across the whole join
    if i == 0:                 # one glint is the last light: the frame breathes out to the lone wanderer
        return img * (1 - 0.8 * (ease(f) if out else 1 - ease(f)))
    if i in (1, 3, 6):         # LOST>SWALLOW, ROAD>RIVER: the frame drops / TALONS>CATCH: the fall
        a = img if out else slide_frame(P, i, 1.0)
        b = slide_frame(P, i + 1, 0.0) if out else img
        return stack_whip(a, b, g, False)
    if i in (5, 8):            # OPENING>TALONS: into the sky / LIGHT>MOON: the light carries him up
        a = img if out else slide_frame(P, i, 1.0)
        b = slide_frame(P, i + 1, 0.0) if out else img
        return stack_whip(a, b, g, True)
    if i == 2:                 # the jaws close: an iris snaps shut on the mouth, black, then miles away
        if out:
            cam, _, _ = cam_for(2, 1.0)
            return iris(img, cam.f(*A(*MOUTH)), ease(f) ** 1.6)
        return img * ease((f - 0.2) / 0.8)
    if i == 4:                 # the last of the river flares white-gold and opens on the cut
        k = (ease(f) if out else 1 - ease(f)) ** 1.5
        return img + k * 70 * np.array([0.6, 0.88, 1.0], np.float32)
    if i == 7:                 # the landing ring settles into the light he found
        if out: return img + ease(f) * 55 * np.array([0.65, 0.88, 1.0], np.float32)
        return img + (1 - ease(f)) * 55 * np.array([0.65, 0.88, 1.0], np.float32)
    return img


def _frame_at(P, t):
    if t >= ENDC:
        return end_frame(P, t)
    i = max(k for k in range(NS) if S[k] <= t + 1e-6)
    tau = (t - S[i]) / D[i]
    img = slide_frame(P, i, tau)
    into = t - S[i]; left = S[i] + D[i] - t; h = TR / 2
    jf = 1.0
    if i + 1 < NS and left < h:
        img = join(P, i, img, 1 - left / h, out=True); jf = left / h
    if i > 0 and into < h:
        img = join(P, i - 1, img, into / h, out=False); jf = into / h
    # the type rides on top of the picture (not the joins' blur), easing out and in round each cut
    tfade = ease((left - 0.05) / 0.25) if i + 1 < NS else 1.0
    img = type_layer(img, i, t, fade=min(tfade, ease(into / 0.2) if i else 1.0))
    return img


def end_frame(P, t):
    """v2 template: no end card. The last line breathes on the chord, leaves, and the picture crosses into the cold open"""
    tout = 1 - ease((t - (TOTAL - 0.95)) / 0.3)
    last = type_layer(slide_frame(P, NS - 1, 1.0 + (t - ENDC) / D[NS - 1]), NS - 1, t, fade=tout)
    # v2.5: through the dark, never a double exposure
    k = (t - (TOTAL - 0.8)) / 0.8
    if k <= 0: return last
    if k < 0.45: return last * (1 - 0.92 * ease(k / 0.45))
    return type_layer(cold_frame(P, 0.0), 0, -COLD) * (0.08 + 0.92 * ease((k - 0.45) / 0.55))


def cold_frame(P, t):
    """the cold open: the fish erupts at full speed, the camera rushes the jaws, and they snap shut to black"""
    if t >= 1.15: return np.zeros((H, W, 3), np.float32)
    d = P[2]
    src = d['clip'].plate_x(d['E'], 8 + 24 * min(1.0, t / 1.1))
    cam, _, _ = cam_for(2, 0.55, (0.0, -60 * ease(t / 1.15), 1.0 + 0.16 * ease(t / 1.15)))
    sx = (XX / cam.z + cam.ox).astype(np.float32); sy = (YY / cam.z + cam.oy).astype(np.float32)
    img = cv2.remap(src, sx, sy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    # v2.5: no iris; the jaws rush the lens and it hard-cuts on the gulp
    return img


def frame_at(P, t):
    # v2.4: the hook line and header ride the cold open from frame one; when the jaws close it cuts
    # straight to slide I (held until its motion starts), no black, no fade
    if t < 1.15:
        return lens(type_layer(cold_frame(P, t), 0, t - COLD), t)
    if t < COLD:
        return lens(_frame_at(P, 0.0), 0.0)
    u = t - COLD
    return lens(_frame_at(P, u), u)


def main():
    P = load()
    if sys.argv[1] == '--stills':
        ts = [float(x) for x in sys.argv[2:]]
        ims = [cv2.resize(np.clip(frame_at(P, t), 0, 255).astype(np.uint8), (360, 640)) for t in ts]
        for im, t in zip(ims, ts): cv2.putText(im, f'{t:.2f}', (8, 630), 0, 0.8, (0, 255, 0), 2)
        rows = [np.hstack(ims[k:k + 6] + [np.zeros_like(ims[0])] * (6 - len(ims[k:k + 6]))) for k in range(0, len(ims), 6)]
        cv2.imwrite('stills.jpg', np.vstack(rows)); return
    out = sys.argv[1]
    a, b = (float(sys.argv[2]), float(sys.argv[3])) if len(sys.argv) > 3 else (0.0, TOTAL + COLD)
    n0, n1 = int(round(a * FPS)), int(round(b * FPS))
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-']
    if a == 0 and len(sys.argv) <= 3:
        cmd += ['-i', 'audio_final.wav', '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '256k', '-shortest']
    cmd += ['-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for n in range(n0, n1):
        p.stdin.write(np.clip(frame_at(P, n / FPS), 0, 255).astype(np.uint8).tobytes())
        if n % 150 == 0: print(f'{n / FPS:.1f}s', flush=True)
    p.stdin.close(); p.wait()


if __name__ == '__main__':
    main()
