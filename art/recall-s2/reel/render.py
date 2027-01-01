"""THE RECALL S2 (THE POT): 9:16 motion reel from the ten textless masters. Code only: no image or video generation
here (the plates were extended by the free outpaint lane).

Each 1242x2208 plate (the master pixel-exact in the middle, the outpainted world around it) is lifted into 2.5D with
its Depth Anything V2 map and given its own camera and its own motion. The art carries no text, so the header, the
line and the emblem are set here, in frame space: the line's words land as the narrator says them. Cuts land on the
beat of Anansesem (The Recall) (timeline.json), and every join is made for its moment:

  1>2 GATHERING>SEAL     into the glowing mouth of the pot; the light closes into the seal (match on the pot)
  2>3 SEAL>TREE          a breath, then the frame tilts up: from his secret to the tallest tree
  3>4 TREE>CLIMB         a whip up the trunk
  4>5 CLIMB>FALL         the slip: the frame lurches and drops
  5>6 FALL>WITNESS       the landing: a thud, black for two frames, then stillness at ground level
  6>7 WITNESS>WORDS      a focus pull: the son comes sharp, the world follows
  7>8 WORDS>SUMMIT       the son's line of light carries the camera up the tree
  8>9 SUMMIT>BREAK       he lets it fall: a whip down, and a white flash on impact
  9>10 BREAK>QUESTION    the burst of light settles into the dawn
  10>end                 the dawn floods the frame, the emblem and the title land on the chord, and the end
                         dissolves back into the opening frame for the loop

usage: python3 render.py out.mp4 [from_s to_s]   (a range renders a preview of just that part)
       python3 render.py --stills t1 t2 ...      (contact sheet stills.jpg)
"""
import json, math, os, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import clipplate, tree

W, H, FPS = 1080, 1920, 30
PW, PH, AL, AT, AS = 1242, 2208, 81, 294, 1080 / 1024     # plate size; the art's place and scale in it
ASSETS = '/home/claude/ndch-dreamforge-engine/assets'
HERE = os.path.dirname(os.path.abspath(__file__))
tl = json.load(open('timeline.json'))
S, D, TOTAL, ENDC = tl['starts'], tl['durs'], tl['total'], tl['end_card']
BEAT = tl['beat']
NS = 10
GRID_T0 = 0.19
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
LINES = json.load(open(os.path.join(HERE, 'lines.json')))
NFIRST = 7          # words in the hook line's first sentence (on screen from frame one)
ROMAN = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X']


def A(x, y):
    """art px (1024x1536 master) to plate px"""
    return AL + x * AS, AT + y * AS


# camera per slide: (y0 start, y0 end) frame-top offset into the plate (0..288), (z start, z end), parallax px, x drift
CAM = [((250, 200), (1.0, 1.06), 12, 0),     # GATHERING: low, pushing in on the pot
       ((170, 150), (1.02, 1.07), 8, 0),     # SEAL: close and closing in
       ((288, 210), (1.0, 1.03), 14, 0),     # TREE: tilt up the impossible trunk (he stays clear of the line)
       ((60, 30), (0.90, 0.92), 10, 0),      # CLIMB: wide enough to keep every foot, and his head clear of the header
       ((30, 30), (0.92, 0.92), 10, 0),      # FALL: the same shot, held; tree.py drops him through it
       ((200, 200), (1.0, 1.03), 10, 0),     # WITNESS: still, ground level
       ((170, 140), (1.0, 1.035), 9, 0),     # WORDS: a slow push between them
       ((200, 150), (1.04, 1.0), 12, 0),     # SUMMIT: pull back to the world
       ((130, 150), (1.0, 1.08), 6, 0),      # BREAK: slow push into the light
       ((140, 170), (1.04, 1.0), 12, 0)]     # QUESTION: pull back, the valley opens

# story points in art px
POT_MOUTH = (512, 748)
SEAL = (512, 735)
CLIMB_PIVOT, CLIMB_POT = (512, 528), (535, 880)
CLIMB_FEET = [(147, 982), (871, 982)]
FALL_PIVOT, FALL_POT = (598, 640), (735, 1000)
SON, FATHER = (500, 1050), (600, 250)
WORDS_FROM, WORDS_TO = (398, 744), (565, 418)
WORDS_PIVOT, WORDS_POT = (775, 385), (805, 710)
SUMMIT_SUN = (830, 718)
BURST = (530, 720)
DAWN_SUN = (715, 382)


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
        if i + 1 in RIGGED:                          # the pot is its own piece: a clean plate behind it, the sprite on top
            d['E'] = cv2.imread(f'plates/clean{i + 1:02d}.png').astype(np.float32)
            d['Dc'] = cv2.GaussianBlur(np.load(f'plates/cdepth{i + 1:02d}.npy'), (0, 0), 3).astype(np.float32)
            spr = cv2.imread(f'plates/pot{i + 1:02d}.png', cv2.IMREAD_UNCHANGED).astype(np.float32)
            d['S'] = spr[..., :3]; d['Sa'] = spr[..., 3] / 255.0
        if i == 5:                                   # WITNESS: a blurred copy and the son's mask for the focus pull
            d['Eb'] = cv2.GaussianBlur(E, (0, 0), 10)
            m = np.zeros((PH, PW), np.float32)
            cx, cy = A(500, 1080)
            cv2.ellipse(m, (int(cx), int(cy)), (int(400 * AS), int(200 * AS)), 0, 0, 360, 1.0, -1)
            d['sonm'] = cv2.GaussianBlur(m, (0, 0), 40)
        P.append(d)
    return P


# ------------------------------------------------------------------ camera
class Cam:
    """the frame's window into the plate: frame = (plate - (ox, oy)) * z"""
    def __init__(self, cx, cy, z):
        self.z = z; self.ox = cx - W / (2 * z); self.oy = cy - H / (2 * z)

    def f(self, px, py):
        return (px - self.ox) * self.z, (py - self.oy) * self.z


def cam_for(i, tau, extra=(0.0, 0.0, 1.0)):
    (y0a, y0b), (za, zb), amp, _ = CAM[i]
    e = ease(tau) if i else (tau * (2 - tau) if tau < 1 else 1.0)     # the opening is already moving on frame one
    z = (za + (zb - za) * e) * extra[2]
    y0 = y0a + (y0b - y0a) * e
    cx = PW / 2 + extra[0]; cy = y0 + H / 2 + extra[1]
    t = S[i] + tau * D[i]
    if i == 4:                                                     # FALL: the camera falls back as he goes, and jolts when he catches
        T_ = t - S[3]; z *= 1.06 - .12 * ease((T_ - tree.V0 - .1) / .9) + .07 * ease((T_ - tree.V0 - 5.0) / 3.5)
        for a_, b_, *_ in tree.FALLS:
            if T_ > b_: q_ = math.exp(-(T_ - b_) / .15); cx += 20 * q_ * math.sin(70 * (T_ - b_)); cy += 34 * q_ * math.cos(62 * (T_ - b_))
            if a_ < T_ < b_: cx += 7 * smooth_noise(1, t, 5.0); cy += 7 * smooth_noise(2, t, 4.4)
    if i == 8:                                                     # BREAK: the impact shakes, then settles
        sh = 44 * math.exp(-tau * D[8] / 0.9)
        cx += sh * smooth_noise(3, t, 4.0); cy += sh * smooth_noise(4, t, 3.6)
    # v2 template: a new framing every three beats (wide, tight on the subject, mid), cut on the beat
    k = sum(1 for c in SUBCUTS if S[i] - 1e-6 < c <= t)
    if k and i != 4:                                                # v2.2: each re-frame is a fast eased push (0.28 s), not a jump
        last = max(c for c in SUBCUTS if S[i] - 1e-6 < c <= t)
        g = ease((t - last) / 0.28)
        za_, pa_ = (1.0 + 0.10 * (k - 1), min(0.9, 0.3 * (k - 1)))   # v2.3: a step-in on each re-frame, never back out
        zb_, pb_ = (1.0 + 0.10 * k, min(0.9, 0.3 * k))
        za_, zb_ = min(za_, 1.42), min(zb_, 1.42)
        if i == 3: za_, zb_, pa_, pb_ = 1 + (za_ - 1) * .2, 1 + (zb_ - 1) * .2, 0, 0
        zt = za_ + (zb_ - za_) * g; pull = pa_ + (pb_ - pa_) * g
        fx, fy = A(*FOCUS[i])
        z *= zt; cx += (fx - cx) * pull; cy += (fy - cy) * pull
    if k and i == 4 and 4 not in clipplate.CLIPS:                                               # v2.3 FALL: each beat-step drops him, the next climbs back (moves long enough to read)
        last = max(c for c in SUBCUTS if S[i] - 1e-6 < c <= t); p_ = ease((t - last) / 0.9)
        cy += 120 * (p_ if k % 2 else 1 - p_)
    if False:                                         # each re-frame lands with a jolt: up on the climb, down on the fall
        last = max(c for c in SUBCUTS if S[i] - 1e-6 < c <= t)
        cy += (-1 if i == 3 else 1) * 26 * math.exp(-(t - last) / 0.12) * math.sin(min(1.0, (t - last) / 0.05) * math.pi / 2)
    if i == 8: z *= 1 + 0.08 * math.exp(-(t - S[8]) / 0.12)        # the break: a snap from 1.08 back to the frame
    
    if i == 0 and t < 1.0: z *= 1 + 0.30 * (1 - min(t / 0.8, 1)) ** 3       # frame one is already falling into the light
    if i != 5: z *= 1 + 0.014 * pulse(t, 0.16)                     # a small punch on every beat
    cx = min(max(cx, W / (2 * z)), PW - W / (2 * z)); cy = min(max(cy, H / (2 * z)), PH - H / (2 * z))
    return Cam(cx, cy, z), e, amp


SUBCUTS = tl.get('subcuts', [])
SHOTS = [(1.40, 0.95), (1.12, 0.25)]            # v2.1: distinct hard cuts: tight on the subject, then wide
# the subject of each slide in art px (what the tight shot frames)
FOCUS = [(512, 748), (512, 735), (512, 330), (511, 520), (640, 760), (500, 1050), (437, 662), (430, 560), (530, 720), (470, 860)]


RIGGED = {4: 'CLIMB', 5: 'FALL', 7: 'WORDS'}


def rotate(sx, sy, pivot, ang):
    """sampling coordinates for an image turned by ang (deg) round the pivot (art px)"""
    px, py = A(*pivot)
    th = math.radians(ang); c, s_ = math.cos(th), math.sin(th)
    dx, dy = sx - px, sy - py
    return px + c * dx + s_ * dy, py - s_ * dx + c * dy


def swing(sx, sy, pivot, pot, ang):
    """rotate the plate sampling round the pivot by ang (deg), weighted to the hanging pot and its threads"""
    px, py = A(*pivot); qx, qy = A(*pot)
    L = math.hypot(qx - px, qy - py)
    # weight: 0 above the pivot, rising along the hang, falling off with distance from the pot's line
    dx, dy = sx - px, sy - py
    along = np.clip(dy / (L * 1.25), 0, 1)
    side = np.exp(-((dx - (qx - px) * along) / (L * 0.42)) ** 2)
    w = np.clip(along * 1.4, 0, 1) * side * (dy > -10)
    th = np.deg2rad(ang) * w
    c, s = np.cos(th), np.sin(th)
    return px + c * dx + s * dy, py - s * dx + c * dy


def view(P, i, tau, extra=(0.0, 0.0, 1.0)):
    cam, e, amp = cam_for(i, tau, extra)
    t = S[i] + tau * D[i]
    sx = XX / cam.z + cam.ox; sy = YY / cam.z + cam.oy
    d = P[i]
    bx, by = sx, sy
    clip = i in clipplate.CLIPS
    if clip: amp = 0                                # real motion: the take moves, the camera only frames it
    if amp:
        ph = (e - 0.5) * 2
        Dv = cv2.remap(d.get('Dc', d['D']), bx, by, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        sx = bx + amp * (Dv - 0.5) * ph
        sy = by + amp * 0.7 * (Dv - 0.5) * ph
    # the pot swings on its threads (a damped pendulum, kicked on the beat): only the pot turns, the world holds still
    rig = None
    if i == 3:
        rig = (CLIMB_PIVOT, 4.5 * math.sin(2 * math.pi * t / (BEAT * 2)) * (0.7 + 0.3 * pulse(t, 0.4)))
    if i == 4:
        rig = (FALL_PIVOT, 7.0 * math.sin(2 * math.pi * t / (BEAT * 1.5) + 0.7))
    if i == 6:
        rig = (WORDS_PIVOT, 2.4 * math.sin(2 * math.pi * t / (BEAT * 2.5)))
    if clip: rig = None
    src = clipplate.plate_at(i, tau * D[i], D[i]) if clip else d['E']
    if i == 5:                                     # WITNESS: focus from the father (far) to the son (near)
        line_a = tl['vo_at'][5] + tl['speech'][5][0]
        k = ease((t - line_a - 0.3) / 1.4)
        m = d['sonm']                               # the son: soft at first, sharp as the line names him
        blur = ((1 - k) * m + k * (1 - m) * 0.55)[..., None]
        src = d['E'] * (1 - blur) + d['Eb'] * blur
    img = cv2.remap(src, sx.astype(np.float32), sy.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    if rig is not None and 'S' in d:
        px_, py_ = bx, by
        if amp:                                    # the pot rides the parallax at its own depth
            Dp = cv2.remap(d['D'], bx, by, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
            px_ = bx + amp * (Dp - 0.5) * ph; py_ = by + amp * 0.7 * (Dp - 0.5) * ph
        rx, ry = rotate(px_, py_, rig[0], rig[1])
        rx = rx.astype(np.float32); ry = ry.astype(np.float32)
        a = cv2.remap(d['Sa'], rx, ry, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        sp = cv2.remap(d['S'], rx, ry, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        sh = cv2.GaussianBlur(a, (0, 0), 14 * cam.z)
        sh = np.roll(np.roll(sh, int(14 * cam.z), 0), int(10 * cam.z), 1)      # a soft contact shadow on the bark
        img = img * (1 - 0.38 * sh[..., None])
        img = img * (1 - a[..., None]) + sp * a[..., None]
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


def gathering(img, cam, t, tau):
    """threads of light stream in from the dark and pour into the pot's mouth"""
    mx, my = cam.f(*A(*POT_MOUTH))
    global LAYER
    LAYER = np.zeros((H, W), np.float32)
    for a, b, c, p in _streams:
        ang = a * 2 * math.pi
        R = 900 + 400 * b
        sx_, sy_ = mx + math.cos(ang) * R, my - abs(math.sin(ang)) * R * 0.9 - 200 * c
        ctrl = (mx + math.cos(ang + 0.9) * R * 0.45, my - R * 0.55)
        ph = (t * (0.32 + 0.25 * c) + p) % 1.0
        pts = []
        for j in range(16):                              # a comet: head plus a fading tail
            u = ph - j * 0.012
            if u < 0: break
            u = u ** 1.6
            pts.append(((1 - u) ** 2 * sx_ + 2 * (1 - u) * u * ctrl[0] + u * u * mx,
                        (1 - u) ** 2 * sy_ + 2 * (1 - u) * u * ctrl[1] + u * u * my))
        if len(pts) > 1: trail(LAYER, pts, 2, 150 * (0.4 + 0.6 * ph))
    img = apply_light(img, LAYER)
    k = 0.55 + 0.45 * pulse(t, 0.3)
    img = glow(img, mx, my, 70, WG, 40 * k)
    return glow(img, mx, my - 10, 24, (220, 245, 255), 60 * k)


def seal(img, cam, t, tau):
    """the light trapped under the seal breathes; glints run round the wraps"""
    cx, cy = cam.f(*A(*SEAL))
    rx, ry = 150 * cam.z, 22 * cam.z
    br = 0.55 + 0.45 * pulse(t, 0.35)
    for k in range(3):
        a = t * 1.6 + k * 2.1
        x, y = cx + rx * math.cos(a), cy + ry * math.sin(a)
        img = dot(img, x, y, 9, WG, 110 * br * (0.6 + 0.4 * math.sin(a) ** 2))
    return glow(img, cx, cy, 120, GOLD, 26 * br)


def sparks(img, cam, t, pts, seed=0, k=1.0):
    """bright sparks off his slipping feet, thrown out on each beat"""
    rng = np.random.default_rng(seed)
    base = math.floor((t - GRID_T0) / BEAT)
    for nb in range(base - 1, base + 1):
        t0 = GRID_T0 + nb * BEAT; age = t - t0
        if age < 0 or age > 0.9: continue
        r = np.random.default_rng(seed * 1000 + nb)
        for (fx, fy) in pts:
            x0, y0 = cam.f(*A(fx, fy))
            for _ in range(9):
                vx, vy = r.normal(0, 260), r.uniform(-420, -120)
                x = x0 + vx * age; y = y0 + vy * age + 900 * age * age
                img = dot(img, x, y, 2.2, WG, 140 * k * max(0, 1 - age / 0.9))
    return img


def catch(img, cam, T, at, k=1.0):
    """claws bite the bark: sparks thrown from the feet that are really there"""
    age = T - at
    if not 0 <= age < .8: return img
    r = np.random.default_rng(int(at * 100))
    for f_ in range(8):
        x0, y0 = cam.f(*tree.foot(at + .01, f_))
        for _ in range(7):
            vx, vy = r.normal(0, 300), r.uniform(-520, -60)
            img = dot(img, x0 + vx * age, y0 + vy * age + 1000 * age * age, 2.3, WG, 150 * k * (1 - age / .8))
    return img


_debris = np.random.default_rng(33).uniform(0, 1, (60, 4))


_CHIP = (22, 38, 62)      # dark warm bark (BGR)


def debris(img, t, k=1.0):
    """bark fragments rushing up past the camera as he falls: warm bark, motion-streaked, never hard black ovals"""
    lay = np.zeros((H, W), np.float32); glints = []
    for x, y, s, p in _debris:
        px = x * W + 20 * math.sin(t * 3 + p * 6)
        py = (y * H - t * (700 + 900 * s)) % (H + 200) - 100
        r = 2 + 4 * s
        cv2.ellipse(lay, (int(px), int(py)), (int(r), int(r * (3 + 4 * s))), 0, 0, 360, 1.0, -1, cv2.LINE_AA)
        if s > 0.6: glints.append((px, py - r))
    a = cv2.GaussianBlur(lay, (0, 0), sigmaX=1.2, sigmaY=6)[..., None] * 0.7       # chips streak with the fall
    img = img * (1 - a) + np.array(_CHIP, np.float32) * a
    for gx, gy in glints: img = dot(img, gx, gy, 1.6, GOLD, 50 * k)
    return img


def thread_light(img, cam, t, a, b, k=1.0):
    """a pulse of light running from a to b (art px), launched on each beat"""
    ax, ay = cam.f(*A(*a)); bx, by = cam.f(*A(*b))
    u = beat_phase(t) * 1.15
    L = np.zeros((H, W), np.float32)
    pts = [(ax + (bx - ax) * v, ay + (by - ay) * v) for v in [u - j * 0.012 for j in range(20)] if 0 <= v <= 1]
    if len(pts) > 1: trail(L, pts, 3, 220 * k)
    img = apply_light(img, L)
    if u > 1.0:
        img = glow(img, bx, by, 26, WG, 60 * k * max(0, 1.15 - u) / 0.15)
    return img


def sun(img, cam, c, k):
    x, y = cam.f(*A(*c))
    img = glow(img, x, y, 220, GOLD, 30 * k)
    return glow(img, x, y, 60, WG, 50 * k)


_burst = np.random.default_rng(55).uniform(0, 1, (180, 4))


def burst(img, cam, t, tau):
    """THE BREAK: the white flash, the shockwave and the light flying out"""
    cx, cy = cam.f(*A(*BURST))
    age = t - S[8]
    flash = math.exp(-age / 0.18)
    img = img + flash * 80 * np.array([0.75, 0.92, 1.0], np.float32)
    LB = np.zeros((H, W), np.float32)
    for a, s, p, q in _burst:
        ang = a * 2 * math.pi
        v = 380 + 1300 * s
        dist = v * (1 - math.exp(-age / 0.9)) * 1.0
        d2 = v * (1 - math.exp(-max(0, age - 0.05) / 0.9))
        x, y = cx + math.cos(ang) * dist, cy + math.sin(ang) * dist * 0.8 + 120 * age * age
        x2, y2 = cx + math.cos(ang) * d2, cy + math.sin(ang) * d2 * 0.8 + 120 * age * age
        fade = max(0.0, 1 - age / (1.4 + 1.6 * p))
        if fade > 0: cv2.line(LB, (int(x2 * 4), int(y2 * 4)), (int(x * 4), int(y * 4)), float(200 * fade), 1 + int(2 * q), cv2.LINE_AA, shift=2)
    img = apply_light(img, LB)
    img = glow(img, cx, cy, 140, WG, 50 * (0.5 + 0.5 * pulse(t, 0.4)))
    return img


def shock(img, cam, t):
    """a ring of refraction running out from the impact"""
    age = t - S[8]
    if age > 1.2: return img
    cx, cy = cam.f(*A(*BURST))
    R = 60 + 1500 * age
    r = np.hypot(XX - cx, YY - cy)
    band = np.exp(-((r - R) / 40) ** 2) * (1 - age / 1.2)
    amp = 22 * band
    ux, uy = (XX - cx) / (r + 1e-3), (YY - cy) / (r + 1e-3)
    out = cv2.remap(img, (XX - ux * amp).astype(np.float32), (YY - uy * amp).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return out + band[..., None] * 60 * np.array([0.7, 0.9, 1.0], np.float32)


_paths = None


def spread(img, cam, t, tau):
    """QUESTION: threads of light travel out over the valley to the villages"""
    global _paths
    if _paths is None:
        r = np.random.default_rng(77)
        _paths = [((r.uniform(380, 640), r.uniform(560, 640)), (r.uniform(60, 980), r.uniform(470, 900)), r.uniform(0, 1), r.uniform(0.2, 0.5)) for _ in range(34)]
    LS = np.zeros((H, W), np.float32)
    for a, b, p, sp in _paths:
        ax, ay = cam.f(*A(*a)); bx, by = cam.f(*A(*b))
        cxp, cyp = (ax + bx) / 2, min(ay, by) - 80 * cam.z
        u = (t * sp + p) % 1.0
        pts = []
        for j in range(14):
            v = u - j * 0.012
            if v < 0: break
            pts.append(((1 - v) ** 2 * ax + 2 * (1 - v) * v * cxp + v * v * bx, (1 - v) ** 2 * ay + 2 * (1 - v) * v * cyp + v * v * by))
        if len(pts) > 1: trail(LS, pts, 2, 120 * (1 - abs(u - 0.5) * 1.2))
    img = apply_light(img, LS)
    return sun(img, cam, DAWN_SUN, 0.6 + 0.4 * ease(tau))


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
    if i == 0: img = gathering(img, cam, t, tau)
    elif i == 1: img = seal(img, cam, t, tau)
    elif i == 2:                                        # TREE: the shaft of light from above breathes
        x, y = cam.f(*A(512, 200)); img = glow(img, x, y + 300, 380, GOLD, 30 * (0.6 + 0.4 * pulse(t, 0.6)))
    elif i == 3:
        for h_ in tree.HEAVE[:5]: img = catch(img, cam, t - S[3], h_[0] + h_[1] + .1, .6)
    elif i == 4:
        T_ = t - S[3]
        if tree.falling(T_): img = debris(img, t, .8)
        for b_ in (tree.FALLS[0][1], tree.FALLS[1][1]): img = catch(img, cam, T_, b_)
    elif i == 6: img = thread_light(img, cam, t, WORDS_FROM, WORDS_TO)
    elif i == 7: img = sun(img, cam, SUMMIT_SUN, 0.4 + 0.8 * ease(tau))
    elif i == 8:
        img = shock(img, cam, t)
        img = burst(img, cam, t, tau)
    elif i == 9: img = spread(img, cam, t, tau)
    return img


# ------------------------------------------------------------------ type (frame space)
SERIF = f'{ASSETS}/fonts/CormorantGaramond-Regular.ttf'
SERIF_B = f'{ASSETS}/fonts/CormorantGaramond-Bold.ttf'
EMB = cv2.imread(f'{ASSETS}/brand/ndch_emblem_gold_rgba.png', cv2.IMREAD_UNCHANGED)
LINE_Y, LINE_PX, LEFT = 1270, 60, 64      # v2.1: raised out of the platforms' caption zone, larger
_tcache = {}


def _word_masks(i):
    """each word of slide i's line as its own mask, plus the header and the wordmark"""
    if i in _tcache: return _tcache[i]
    px = LINE_PX
    _d = ImageDraw.Draw(Image.new('L', (8, 8)))
    while px > 40 and max(_d.textlength(ln, font=ImageFont.truetype(SERIF, px)) for ln in LINES[str(i + 1)]) > W - 2 * LEFT:
        px -= 2                                                   # a line too wide is set smaller, never off the edge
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
    hdr = 'THE RECALL  ·  SEASON 2' if i == 0 else 'THE RECALL'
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
    g = (np.clip((YY[:, :1] - 960) / 260, 0, 1) ** 1.3 * 0.62 + np.clip((YY[:, :1] - 1560) / 200, 0, 1) * 0.3) * fade      # under the line, and the bottom edge sinks to black
    img = img * (1 - g[..., None])
    hk = (1.0 if i == 0 else ease((t - S[i] + 0.05) / 0.35)) * fade
    img = img * (1 - (np.clip((400 - YY[:, :1]) / 200, 0, 1) * (0.95 if i in (0, 1, 2, 8) else 0.80) * fade)[..., None])
    vis = np.zeros((H, W), np.float32); shk = np.zeros((H, W), np.float32)
    for k, m in enumerate(words):
        wt = s0 + (s1 - s0) * (lens[k - 1] if k else 0.0) - 0.06
        a = (1.0 if i == 0 and k < NFIRST else ease((t - wt) / 0.12)) * fade      # the hook's first sentence lands in the first 5 frames      # the hook's first sentence is there on frame one
        if a <= 0: continue
        vis = np.maximum(vis, m * a)
    shk = sh * max(vis.max(), hk * 0.5)
    img = img * (1 - 0.75 * shk[..., None])
    img = img * (1 - vis[..., None]) + vis[..., None] * np.array([214, 230, 238], np.float32)
    gold = np.array([98, 172, 214], np.float32)
    hv = hm * hk; img = img * (1 - hv[..., None]) + hv[..., None] * gold
    mv = mk * hk; img = img * (1 - mv[..., None]) + mv[..., None] * gold
    ea = em[..., 3:4] / 255 * hk
    img = img * (1 - ea) + em[..., :3] * ea
    if i in NAMECARDS:                                              # who this is, for a viewer who never heard the tale
        nm, k1 = _namecard(i)
        a = ease((t - S[i] - (0.9 if i == 0 else 0.4)) / 0.3) * (1 - ease((t - S[i] - (2.85 if i == 0 else 3.4)) / 0.4)) * fade
        if a > 0:
            img = img * (1 - 0.6 * k1[..., None] * a)
            img = img * (1 - nm[..., None] * a) + nm[..., None] * a * np.array([120, 200, 238], np.float32)
    return img


NAMECARDS = {0: ('KWAKU ANANSI', 'the spider who owned every story'), 5: ('NTIKUMA', 'his son')}
_nc = {}


def _namecard(i):
    if i not in _nc:
        big, small = NAMECARDS[i]
        im = Image.new('L', (W, H)); dr = ImageDraw.Draw(im)
        f1 = ImageFont.truetype(SERIF_B, 52); f2 = ImageFont.truetype(SERIF, 32)
        y1 = 1410
        ws = [dr.textlength(c, font=f1) for c in big]; tw = sum(ws) + 12 * (len(big) - 1); x = (W - tw) / 2
        for c, w_ in zip(big, ws): dr.text((x, y1), c, font=f1, fill=255); x += w_ + 12
        tw2 = dr.textlength(small, font=f2); dr.text(((W - tw2) / 2, y1 + 64), small, font=f2, fill=255)
        nm = np.array(im, np.float32) / 255
        _nc[i] = (nm, cv2.GaussianBlur(nm, (0, 0), 9) * 1.6)
    return _nc[i]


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
        _card['s'] = text_mask([('SEASON 2', 40, 1135, 16), ('What are you still holding alone?', 38, 1215, 1)])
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


_EDGE = (1 - np.clip((YY[:, :1] - 1500) / 260, 0, 1) ** 1.1 * 0.97)[..., None]     # v2.1: the plate's bottom edge sinks to black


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
    if i == 0: img = img * (1 - np.clip((YY[:, :1] - 1540) / 70, 0, 1))[..., None]     # a stray reflection at the plate's edge
    img = motes(img, t, 0.6 if i in (5, 6) else 1.0)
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


def join(P, i, img, f, out):
    """i: the join's left slide; f 0..1 through this half of the join"""
    g = 0.5 * ease(f) if out else 0.5 + 0.5 * ease(f)            # 0..1 across the whole join
    if i == 0:                 # into the pot's glowing mouth; out of the light, onto the seal
        if out:
            cam, _, _ = cam_for(0, 1.0); mx, my = cam.f(*A(*POT_MOUTH))
            M = cv2.getRotationMatrix2D((mx, my), 0, 1 + 0.35 * ease(f) ** 2); img = cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REFLECT)
            return img + ease(f) ** 2 * 70 * np.array([0.6, 0.88, 1.0], np.float32)
        return img + (1 - ease(f)) ** 2 * 70 * np.array([0.6, 0.88, 1.0], np.float32)
    if i == 1:                 # a breath, then the tilt up: from the secret to the tree
        return img * (1 - 0.85 * (ease(f) if out else 1 - ease(f)))
    if i in (2, 6):            # a whip up the trunk / up the son's line of light
        a = img if out else slide_frame(P, i, 1.0)
        b = slide_frame(P, i + 1, 0.0) if out else img
        return stack_whip(a, b, g, True)
    if i in (3, 7): return img       # IV>V is one continuous shot; VIII>IX is carried by the pot's own fall (potdrop)
    if False:
        a = img if out else slide_frame(P, i, 1.0)
        b = slide_frame(P, i + 1, 0.0) if out else img
        fr = stack_whip(a, b, g, False)
        return fr
    if i == 4:                 # the landing: a thud, two black frames, then stillness
        if out: return img * (1 - ease(f) ** 0.5)
        return img * ease((f - 0.15) / 0.85)
    if i == 5:                 # a focus pull: everything softens and comes back sharp on the son's words
        k = math.sin(math.pi * g)
        return cv2.GaussianBlur(img, (0, 0), 1 + 9 * k) * (1 - 0.15 * k)
    if i == 8:                 # the burst of light settles into the dawn
        if out: return img + ease(f) * 60 * np.array([0.65, 0.88, 1.0], np.float32)
        return img + (1 - ease(f)) * 60 * np.array([0.65, 0.88, 1.0], np.float32)
    return img


DROP_S = 0.80


def _frame_at(P, t):
    if t >= ENDC:
        return end_frame(P, t)
    i = max(k for k in range(NS) if S[k] <= t + 1e-6)
    tau = (t - S[i]) / D[i]
    img = slide_frame(P, i, tau)
    u_ = (t - (S[8] - DROP_S)) / DROP_S
    if i == 7 and u_ >= -1e-6:                                       # he lets it go: the pot alone, down the whole tree, into the break
        pd = tree.potdrop(min(u_, 1)); img = cv2.resize(pd[130:130 + 2208 - 288 + 158, 36:1206], (W, H), interpolation=cv2.INTER_AREA)
        img = debris(img, t, .8)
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
    tout = 1 - ease((t - (TOTAL - 0.85)) / 0.25)                    # the last line leaves before the pictures cross
    last = type_layer(slide_frame(P, NS - 1, 1.0 + (t - ENDC) / D[NS - 1]), NS - 1, t, fade=tout)
    back = ease((t - (TOTAL - 0.6)) / 0.45)
    if back <= 0: return last
    first = type_layer(slide_frame(P, 0, 0.0), 0, 0.0)                    # exactly frame one (its line is still at zero alpha there)
    return last * (1 - back) + first * back


def end_frame_v4(P, t):
    f = (t - ENDC) / (TOTAL - ENDC)
    card = end_card(min(1.0, f / 0.62))
    if f < 0.14:
        last = slide_frame(P, 9, 1.0, (0, 0, 1 + 0.02 * f / 0.14))
        last = type_layer(last, 9, t, fade=1 - ease(f / 0.14))
        k = ease(f / 0.14)
        flood = last + k * 230 * np.array([0.5, 0.82, 1.0], np.float32)
        return flood * (1 - k) + card * k
    back = (t - (TOTAL - 0.7)) / 0.7
    if back > 0:
        first = type_layer(slide_frame(P, 0, 0.0), 0, 0.0)
        first = type_layer(first, 0, 0.0, fade=1.0)     # exactly frame one, so the loop is seamless
        return card * (1 - ease(back)) + first * ease(back)
    return card


def frame_at(P, t):
    return lens(_frame_at(P, t), t)


def main():
    P = load()
    if sys.argv[1] == '--stills':
        ts = [float(x) for x in sys.argv[2:]]
        ims = [cv2.resize(np.clip(frame_at(P, t), 0, 255).astype(np.uint8), (360, 640)) for t in ts]
        for im, t in zip(ims, ts): cv2.putText(im, f'{t:.2f}', (8, 630), 0, 0.8, (0, 255, 0), 2)
        rows = [np.hstack(ims[k:k + 6] + [np.zeros_like(ims[0])] * (6 - len(ims[k:k + 6]))) for k in range(0, len(ims), 6)]
        cv2.imwrite('stills.jpg', np.vstack(rows)); return
    out = sys.argv[1]
    a, b = (float(sys.argv[2]), float(sys.argv[3])) if len(sys.argv) > 3 else (0.0, TOTAL)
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
