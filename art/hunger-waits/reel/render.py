"""MOTICLIPS 004 HUNGER WAITS: picture build (1080x1920, 30 fps).

Run from a folder holding: c30/*.mp4 (the four picked free-lane takes, interpolated to 30 fps, 1080x1920),
slides/02_the_mound_v1.png, snow/snow_0001..0240.png (blender/snow_blender.py), fonts/ (Cormorant Garamond Bold,
the house caption face), emblem.png (NDCH emblem). Writes frames to ffmpeg; audio is muxed by audio.py's output.

Usage: python3 render.py out.mp4 [audio.wav]   |   python3 render.py sheet.jpg  (contact sheet at TS)
"""
import sys, subprocess, math, glob
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
T = 18.7
# v5 (owner, Dec 28: "what's the point if he misses"): most hunts fail, one is enough. A hare escapes the first strike;
# the second comes at the lens in silence and cuts to black; first light shows that he ate, and the last line lands there.
# Script and silences: Astra 6.3. Cold Gemini viewer on v4: idea understood, payoff never seen, jaw too wide. Both fixed.
MI0, RE0, MO0, EA0, LO0, X20, END, DAWN, TITLE = 1.5, 3.5, 5.6, 7.2, 9.85, 12.3, 13.4, 13.8, 16.75
LINES = [  # timed to the voice as placed in audio.py; burial, strike and black are silent on purpose
    (0.00, 1.45, "This one misses."),
    (1.95, 3.20, "Most do."),
    (3.90, 5.35, "He doesn't leave."),
    (7.45, 9.75, "He watches. He listens."),
    (10.15, 11.65, "Hunger knows how to wait."),
    (14.50, 16.30, "He only needs one."),
]

def load(path):
    cap = cv2.VideoCapture(path); fr = []
    while True:
        ok, im = cap.read()
        if not ok: break
        fr.append(im)
    return fr

S1 = load('c30/hw_s1_miss.mp4')                    # strike one: the hare gets away
S2 = load('c30/hw_s2_lands.mp4')                   # strike two: straight at the lens
S1_IN, S1_SPEED, S2_IN, S2_SPEED = 0, 1.75, 0, 2.5  # frame in, playback speed
EAR = load('c30/hw_03_ear_notched.mp4')
LOAD = load('c30/hw_04_load_take1.mp4')
RET = load('c30/hw_05_return_take1.mp4')
MOUND = cv2.imread('slides/02_the_mound_v1.png')
EATS, EATSC = cv2.imread('slides/07_he_eats.png'), cv2.imread('slides/07_he_eats_closed.png')                 # first light: fed, ravens waiting, nothing shown
MISS = cv2.imread('slides/04b_the_miss.png')               # the torn, empty drift between the leap and the return
SNOW = [cv2.imread(f, cv2.IMREAD_UNCHANGED) for f in sorted(glob.glob('snow/snow_*.png'))]
FONT = ImageFont.truetype(glob.glob('fonts/*Bold*')[0], 74)
FONT_T = ImageFont.truetype(glob.glob('fonts/*Bold*')[0], 92)
FONT_N = ImageFont.truetype(glob.glob('fonts/*Bold*')[0], 66)
EMB = cv2.imread('emblem.png', cv2.IMREAD_UNCHANGED)
GOLD = (106, 196, 233)  # BGR of (233,196,106)

def pick(frames, t, t0, src0, speed=1.0):
    i = int(round(src0 + (t - t0) * FPS * speed)); i = max(0, min(len(frames) - 1, i))
    return frames[i].copy()

def snow_over(img, t, amt=0.75, scale=1.0):
    s = SNOW[int(t * FPS) % len(SNOW)]
    s = cv2.resize(s, (W, H), interpolation=cv2.INTER_LINEAR)
    if scale != 1.0:
        s = cv2.resize(s, None, fx=scale, fy=scale)[:H, :W]
    a = (s[..., 3:4].astype(np.float32) / 255.0) * amt
    return (img * (1 - a) + s[..., :3] * a).astype(np.uint8)

def mound_shot(t):
    k = (t - MO0) / (EA0 - MO0)
    z = 1.0 + 0.10 * k                                   # slow push toward the nose
    src = MOUND; h, w = src.shape[:2]; cw = h * 9 / 16
    nose = np.array([262.0, 1040.0])                     # nose in the 1024x1536 slide
    cx = w / 2 + (nose[0] - w / 2) * 0.35 * k; cy = h / 2 + (nose[1] - h / 2) * 0.35 * k
    hw, hh = cw / 2 / z, h / 2 / z
    M = np.float32([[W / (2 * hw), 0, -(cx - hw) * W / (2 * hw)], [0, H / (2 * hh), -(cy - hh) * H / (2 * hh)]])
    img = cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    # breath plume from the nose: two exhales, soft and cold
    p = M @ np.array([nose[0], nose[1], 1.0])
    for b0 in (MO0 + .5,):
        u = (t - b0) / 1.1
        if 0 < u < 1:
            layer = np.zeros((H, W), np.float32)
            for j in range(14):
                r = 18 + 90 * u * (0.6 + 0.4 * math.sin(j * 1.7))
                x = p[0] - 160 * u * (0.5 + 0.06 * j) + 10 * math.sin(j * 2.3)
                y = p[1] - 30 - 70 * u * (0.3 + 0.05 * j)
                cv2.circle(layer, (int(x), int(y)), int(r), 1.0, -1, cv2.LINE_AA)
            layer = cv2.GaussianBlur(layer, (0, 0), 24) * (0.16 * math.sin(math.pi * u))
            img = np.clip(img + layer[..., None] * np.array([235, 232, 228]), 0, 255).astype(np.uint8)
    return img

def caption(img, text, y=300):
    pil = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil)
    bb = d.textbbox((0, 0), text, font=FONT); tw = bb[2] - bb[0]
    x = (W - tw) // 2
    band = np.exp(-((np.arange(H, dtype=np.float32) - (y + 48)) / 150.0) ** 2)[:, None]
    bx = np.exp(-((np.arange(W, dtype=np.float32) - W / 2) / (tw / 2 + 190)) ** 4)[None, :]
    img = (img * (1 - 0.56 * band * bx)[..., None]).astype(np.uint8)
    pil = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil)
    sh = Image.new('L', pil.size, 0); ds = ImageDraw.Draw(sh); ds.text((x, y), text, font=FONT, fill=200)
    from PIL import ImageFilter
    sh = sh.filter(ImageFilter.GaussianBlur(10))
    dark = Image.new('RGB', pil.size, (0, 0, 0)); pil = Image.composite(dark, pil, sh)
    d = ImageDraw.Draw(pil); d.text((x, y), text, font=FONT, fill=(245, 242, 235))
    return cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)

def endcard(t):
    """The morning sinks into dark, the title comes up in bone, and the first strike breaks out of it again."""
    k = t - TITLE; d = T - TITLE
    e = lambda v: max(0.0, min(1.0, v)) ** 2 * (3 - 2 * max(0.0, min(1.0, v)))
    base = dawn(t); w = e(k / .5) * .86; img = cv2.addWeighted(base, 1 - w, np.full_like(base, (26, 17, 10)), w, 0)
    a = e((k - 0.18) / 0.3) * (1 - e((k - (d - 0.98)) / 0.35))
    if a > 0:
        pil = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)); dr = ImageDraw.Draw(pil)
        for txt, f, y, col in (("004", FONT_N, 700, (233, 196, 106)), ("HUNGER WAITS", FONT_T, 790, (245, 242, 235))):
            bb = dr.textbbox((0, 0), txt, font=f); dr.text(((W - bb[2] + bb[0]) // 2, y), txt, font=f, fill=col)
        dr.line([(W // 2 - 150, 930), (W // 2 + 150, 930)], fill=(198, 169, 79), width=3)
        over = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
        ew = 170; eh = round(EMB.shape[0] * ew / EMB.shape[1]); m = cv2.resize(EMB, (ew, eh), interpolation=cv2.INTER_AREA); x0, y0 = W // 2 - ew // 2, 985
        ea = m[..., 3:4] / 255.0; roi = over[y0:y0 + eh, x0:x0 + ew]
        over[y0:y0 + eh, x0:x0 + ew] = (roi * (1 - ea) + m[..., :3] * ea).astype(np.uint8)
        img = cv2.addWeighted(img, 1 - a, over, a, 0)
    m = e((k - (d - 0.80)) / 0.78)                          # loop seam: into the opening frame
    if m > 0: img = cv2.addWeighted(img, 1 - m, strike1(0.0), m, 0)
    return img

def ease(k): k = max(0.0, min(1.0, k)); return k * k * (3 - 2 * k)

def push(img, z, cx, cy, dx=0.0, dy=0.0):
    return cv2.warpAffine(img, np.float32([[z, 0, -(z - 1) * cx + dx], [0, z, -(z - 1) * cy + dy]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)

def strike1(t):
    """The jaws close at 0.35 s; the hit of the landing shakes the frame, then it settles."""
    k = t / MI0; src = min(t, .7) * 2.65 + max(0, t - .7) * .15      # the hare bolts at speed, then the frame hangs on his empty jaws (later frames open them too wide)
    img = pick(S1, src, 0, S1_IN, 1.0); sh = 12 * math.exp(-max(0, t - .35) * 6) * (t >= .35)
    return push(img, 1.03 + .13 * ease(t / .55) + .03 * k, 430, 1050, sh * math.sin(t * 95), sh * math.cos(t * 71))

def zoomblur(img, amt, cx, cy, n=7):
    if amt < .004: return img
    acc = np.zeros(img.shape, np.float32)
    for i in range(n): acc += push(img, 1 + amt * i / (n - 1), cx, cy)
    return (acc / n).astype(np.uint8)

def strike2(t):
    """Straight at us, close and fast: the paws leave the frame, the eyes stay, then black."""
    k = (t - X20) / (END - X20); img = pick(S2, t, X20, 6, 2.6); sh = 14 * max(0, 1 - k / .3)
    img = push(img, 1.16 + .16 * k + 1.3 * max(0, (k - .45) / .55) ** 2.4, 545, 900, sh * math.sin(t * 88), sh * math.cos(t * 67))
    img = zoomblur(img, .015 + .13 * k * k, 545, 900)
    return cv2.convertScaleAbs(img, alpha=1 - ease((k - .88) / .12) * .8)

def dawn(t):
    """First light. He breathes, his breath catches the sun, the light grows. Nothing else has to happen."""
    u = t - DAWN; h, w = EATS.shape[:2]; k = ease(u / 3.6); br = math.sin(u * 2 * math.pi / 2.3)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); g = np.exp(-(((xx - 640) / 210) ** 2 + ((yy - 720) / 150) ** 2)) * br * .010   # ribs, one breath every 2.3 s
    dx, dy = (xx - 640) * g, (yy - 720) * g
    def turn(cx, cy, px, py, rx, ry, deg):                    # rotate one soft-edged part about a joint
        q = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2; m = np.clip(1.55 - q, 0, 1); m = m * m * (3 - 2 * m) * math.radians(deg)
        return -(yy - py) * m, (xx - px) * m
    jerk = lambda ks: sum(a * ease((u - b) / .10) for b, a in ks)      # ravens look in snaps, not in curves
    for p in ((238, 1040, 205, 1072, 52, 42, jerk(((.75, -9), (1.75, 14), (2.6, -7)))), (722, 1040, 752, 1072, 52, 42, jerk(((.35, 8), (1.3, -13), (2.25, 9)))),
              (695, 222, 728, 232, 40, 40, jerk(((1.0, 10), (2.0, -9)))), (905, 860, 835, 690, 75, 175, 3.2 * math.sin(u * 2.1)), (385, 640, 470, 720, 150, 170, 1.9 * math.sin(u * 1.5 - .4))):
        a, b = turn(*p); dx += a; dy += b
    lick = 1 - ease((u - .95) / .16); E = EATS if lick >= 1 else cv2.addWeighted(EATS, lick, EATSC, 1 - lick, 0)
    src = cv2.remap(E, xx - dx, yy - dy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    z = 1.0 + .13 * k; cw = h * 9 / 16; hw, hh = cw / 2 / z, h / 2 / z; cx = np.clip(470 - 20 * k, hw, w - hw); cy = np.clip(h / 2 - 40 * k, hh, h - hh)
    M = np.float32([[W / (2 * hw), 0, -(cx - hw) * W / (2 * hw)], [0, H / (2 * hh), -(cy - hh) * H / (2 * hh)]])
    img = cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    p = M @ np.array([392., 742., 1.]); s0 = M @ np.array([0., 500., 1.])
    for b0 in (.15, 2.45):
        v = (u - b0) / 1.5
        if 0 < v < 1:
            l = np.zeros((H, W), np.float32)
            for j in range(16): cv2.circle(l, (int(p[0] - 230 * v * (.4 + .07 * j) + 14 * math.sin(j * 2.3)), int(p[1] - 60 * v * (.2 + .06 * j) + 10 * math.cos(j * 1.9))), int(16 + 85 * v * (.6 + .4 * math.sin(j * 1.7))), 1.0, -1, cv2.LINE_AA)
            img += cv2.GaussianBlur(l, (0, 0), 24)[..., None] * (.22 * math.sin(math.pi * v)) * np.array([120, 185, 245], np.float32)
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32); glow = np.exp(-(((X - s0[0]) / 620) ** 2 + ((Y - s0[1]) / 420) ** 2)) * (.10 + .20 * k)
    img += glow[..., None] * np.array([70, 150, 255], np.float32)
    img = snow_over(np.clip(img, 0, 255).astype(np.uint8), t, .16)
    return cv2.convertScaleAbs(img, alpha=ease(u / .45))

def miss_shot(t):
    k = (t - MI0) / (RE0 - MI0); h, w = MISS.shape[:2]; cw = h * 9 / 16
    z = 1.07 - 0.06 * ease(k); hw, hh = cw / 2 / z, h / 2 / z          # the frame arrives still travelling left, and stops
    cx = np.clip(438 + 45 * (1 - ease(min(1, k * 1.8))), hw, w - hw); cy = np.clip(h / 2 + 30, hh, h - hh)
    img = cv2.warpAffine(MISS, np.float32([[W / (2 * hw), 0, -(cx - hw) * W / (2 * hw)], [0, H / (2 * hh), -(cy - hh) * H / (2 * hh)]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    return snow_over(img, t, 0.7)

def shot(t):
    if t < MI0: return strike1(t)
    if t < RE0: return miss_shot(t)
    if t < MO0:
        img = pick(RET, t, RE0, 0, 0.8); k = (t - RE0) / (MO0 - RE0); z = 1.0 + 0.06 * k
        img = cv2.warpAffine(img, np.float32([[z, 0, -(z - 1) * 430], [0, z, -(z - 1) * 1290]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        return snow_over(img, t, 0.5)
    if t < EA0: return snow_over(mound_shot(t), t, 0.6)
    if t < LO0:
        img = pick(EAR, t, EA0, 0, 1.0); k = (t - EA0) / (LO0 - EA0); z = 1.02 + 0.10 * k      # creep toward the eye
        cx, cy = 300, 1165
        return cv2.warpAffine(img, np.float32([[z, 0, -(z - 1) * cx], [0, z, -(z - 1) * cy]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    if t < X20:
        img = pick(LOAD, t, LO0, 0, 0.93)
        kk = ease((t - LO0) / 2.4); z = 1.12 + 0.16 * kk                                    # push low, toward the head
        cx, cy = 60, 1010
        img = cv2.warpAffine(img, np.float32([[z, 0, -(z - 1) * cx], [0, z, -(z - 1) * cy]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        img = snow_over(img, t, 0.35)
        d = ease((t - X20 + .65) / 0.3) * 0.16                                               # the held breath: a touch darker
        return cv2.convertScaleAbs(img, alpha=1 - d)
    if t < END: return strike2(t)
    if t < DAWN: return np.full((H, W, 3), (6, 4, 3), np.uint8)
    if t < TITLE: return dawn(t)
    return endcard(t)

_n = lambda s, a, b: cv2.resize(np.random.default_rng(s).normal(0, 1, (a, b)).astype(np.float32), (W * 2, H), interpolation=cv2.INTER_CUBIC)
WN2 = .8 * _n(6, 26, 4) + .5 * _n(7, 90, 9) + .3 * _n(8, 260, 30); XX = np.arange(W, dtype=np.float32)[None, :]
def gust(a, b, k):                                           # a gust of powder crosses the frame and he is under it
    o = int((1 - k) * (W - 1)) ; WN = WN2[:, W - o:2 * W - o]        # streaks travel with the wind
    x = (W + 640) * (1 - k) - 320 + WN * 95; m = np.clip((XX - x) / 260 + .5, 0, 1)[..., None]; m = m * m * (3 - 2 * m)
    p = np.exp(-((XX - x) / 250) ** 2)[..., None] * (.55 + .16 * WN[..., None]); p = np.clip(p, 0, .78)
    return np.clip((a * (1 - m) + b * m) * (1 - p) + np.array([176, 158, 142], np.float32) * p, 0, 255).astype(np.uint8)

def frame(t):
    img = shot(t)
    if MO0 <= t < MO0 + .62: img = gust(shot(MO0 - 1 / FPS), img, (t - MO0) / .62)
    for c, d in ((MI0, .23), (RE0, .45), (EA0, .30)):      # powder settles; the snow covers him; breath drifts into the eye
        if c <= t < c + d:
            k = ease((t - c) / d); img = cv2.addWeighted(shot(c - 1 / FPS), 1 - k, img, k, 0)
    for (s, e, txt) in LINES:
        if s <= t < e: img = caption(img, txt, 205)                    # one place for every line
    return img

out = sys.argv[1]
if out.endswith('.jpg'):
    TS = [0.0, 0.4, 0.9, 1.45, 2.5, 4.4, 6.2, 7.6, 9.2, 11.6, 13.2, 13.7, 14.05, 15.0, 16.4, 18.2]
    ims = [cv2.resize(frame(t), (216, 384)) for t in TS]
    for im, t in zip(ims, TS): cv2.putText(im, f'{t:.1f}', (6, 18), 0, 0.5, (0, 255, 255), 1)
    cv2.imwrite(out, np.vstack([np.hstack(ims[:8]), np.hstack(ims[8:])]))
else:
    audio = sys.argv[2] if len(sys.argv) > 2 else None
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-']
    if audio: cmd += ['-i', audio, '-c:a', 'aac', '-b:a', '256k', '-shortest']
    cmd += ['-c:v', 'libx264', '-crf', '16', '-maxrate', '20M', '-bufsize', '40M', '-preset', 'medium', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for n in range(int(T * FPS)):
        p.stdin.write(frame(n / FPS).tobytes())
    p.stdin.close(); p.wait(); print('done', out)
