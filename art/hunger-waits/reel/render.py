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
T = 17.5
# shot boundaries (s)
S2, S3, S4, S5, SM, S6, END = 1.3, 4.3, 7.0, 10.0, 11.5, 12.9, 15.6
LINES = [  # Astra 6.3 wording (Dec 28), timed to vo-hunger-waits as placed in audio.py
    (0.00, 1.27, "They see the strike."),
    (1.85, 3.85, "Not the hours under snow."),
    (7.15, 9.35, "Not frozen. Aiming."),
    (11.75, 12.85, "He missed."),
    (13.45, 15.55, "Hunger knows how to wait."),
]

def load(path):
    cap = cv2.VideoCapture(path); fr = []
    while True:
        ok, im = cap.read()
        if not ok: break
        fr.append(im)
    return fr

BURST = load('c30/hw_01_burst_take2.mp4')
BURST1 = load('c30/hw_01_burst_take1.mp4')          # shot 1: his eyes stay open in this take
EAR = load('c30/hw_03_ear_notched.mp4')
LOAD = load('c30/hw_04_load_take1.mp4')
RET = load('c30/hw_05_return_take1.mp4')
MOUND = cv2.imread('slides/02_the_mound_v1.png')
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
    k = (t - S2) / (S3 - S2)
    z = 1.0 + 0.10 * k                                   # slow push toward the nose
    src = MOUND; h, w = src.shape[:2]; cw = h * 9 / 16
    nose = np.array([262.0, 1040.0])                     # nose in the 1024x1536 slide
    cx = w / 2 + (nose[0] - w / 2) * 0.35 * k; cy = h / 2 + (nose[1] - h / 2) * 0.35 * k
    hw, hh = cw / 2 / z, h / 2 / z
    M = np.float32([[W / (2 * hw), 0, -(cx - hw) * W / (2 * hw)], [0, H / (2 * hh), -(cy - hh) * H / (2 * hh)]])
    img = cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    # breath plume from the nose: two exhales, soft and cold
    p = M @ np.array([nose[0], nose[1], 1.0])
    for b0 in (1.9, 3.3):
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
    band = np.exp(-((np.arange(H, dtype=np.float32) - (y + 48)) / 105.0) ** 4)[:, None]
    bx = np.exp(-((np.arange(W, dtype=np.float32) - W / 2) / (tw / 2 + 90)) ** 6)[None, :]
    img = (img * (1 - 0.55 * band * bx)[..., None]).astype(np.uint8)
    pil = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil)
    sh = Image.new('L', pil.size, 0); ds = ImageDraw.Draw(sh); ds.text((x, y), text, font=FONT, fill=200)
    from PIL import ImageFilter
    sh = sh.filter(ImageFilter.GaussianBlur(10))
    dark = Image.new('RGB', pil.size, (0, 0, 0)); pil = Image.composite(dark, pil, sh)
    d = ImageDraw.Draw(pil); d.text((x, y), text, font=FONT, fill=(245, 242, 235))
    return cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)

def endcard(base, t):
    """Night stays night: the drift sinks into dark, the title comes up in bone, then the strike comes back out of the dark."""
    k = t - END; d = T - END
    e = lambda v: max(0.0, min(1.0, v)) ** 2 * (3 - 2 * max(0.0, min(1.0, v)))
    w = e(k / 0.45) * 0.86
    img = cv2.addWeighted(base, 1 - w, np.full_like(base, (30, 19, 11)), w, 0)
    img = snow_over(img, t, 0.55, 1.0)
    a = e((k - 0.22) / 0.3) * (1 - e((k - (d - 0.52)) / 0.22))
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
    m = e((k - (d - 0.40)) / 0.38)                          # loop seam: into the opening frame, same grade
    if m > 0:
        first = cv2.warpAffine(BURST1[11], np.float32([[1.06, 0, -.06 * W * .35], [0, 1.06, -.06 * H * .35]]), (W, H), flags=cv2.INTER_CUBIC)
        img = cv2.addWeighted(img, 1 - m, first, m, 0)
    return img

def ease(k): k = max(0.0, min(1.0, k)); return k * k * (3 - 2 * k)

def leap(t):
    """Second strike: the rise, then the frame tracks right while he drives out of it to the left."""
    k = (t - S5) / (SM - S5)
    img = pick(BURST, t, S5, 44, 1.35)
    z = 1.16 + 0.16 * k; slack = W * (z - 1)
    vx = slack * (0.05 + 0.95 * ease((k - 0.15) / 0.85)); vy = H * (z - 1) * 0.35
    img = cv2.warpAffine(img, np.float32([[z, 0, -vx], [0, z, -vy]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    n = 1 + 2 * int(17 * ease((k - 0.35) / 0.65))
    if n > 1: img = cv2.blur(img, (n, 1))
    sh = (1 - min(1, k / 0.25)) * 14                      # impact shake, decays in 0.4 s
    if sh > 0.5:
        img = cv2.warpAffine(img, np.float32([[1.03, 0, -16 + sh * math.sin(t * 95)], [0, 1.03, -28 + sh * math.cos(t * 71)]]), (W, H), borderMode=cv2.BORDER_REFLECT)
    return img

def miss_shot(t):
    k = (t - SM) / (S6 - SM); h, w = MISS.shape[:2]; cw = h * 9 / 16
    z = 1.07 - 0.06 * ease(k); hw, hh = cw / 2 / z, h / 2 / z          # the frame arrives still travelling left, and stops
    cx = np.clip(438 + 45 * (1 - ease(min(1, k * 1.8))), hw, w - hw); cy = np.clip(h / 2 + 30, hh, h - hh)
    img = cv2.warpAffine(MISS, np.float32([[W / (2 * hw), 0, -(cx - hw) * W / (2 * hw)], [0, H / (2 * hh), -(cy - hh) * H / (2 * hh)]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    return snow_over(img, t, 0.7)

def shot(t):
    if t < S2:
        img = pick(BURST1, t, 0, 12, 2.0)
        k = t / S2; z = 1.06 + 0.10 * ease(k)
        return cv2.warpAffine(img, np.float32([[z, 0, -(z - 1) * W * 0.35], [0, z, -(z - 1) * H * 0.35]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    if t < S3: return snow_over(mound_shot(t), t, 0.55)
    if t < S4:
        img = pick(EAR, t, S3, 0, 1.0); k = (t - S3) / (S4 - S3); z = 1.02 + 0.10 * k      # creep toward the eye
        cx, cy = 300, 1165
        return cv2.warpAffine(img, np.float32([[z, 0, -(z - 1) * cx], [0, z, -(z - 1) * cy]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    if t < S5:
        img = pick(LOAD, t, S4, 0, 0.93)
        kk = ease((t - S4) / 2.4); z = 1.12 + 0.16 * kk                                    # push low, toward the head
        cx, cy = 60, 1010
        img = cv2.warpAffine(img, np.float32([[z, 0, -(z - 1) * cx], [0, z, -(z - 1) * cy]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        img = snow_over(img, t, 0.35)
        d = ease((t - 9.3) / 0.3) * 0.16                                                   # the held breath: a touch darker
        return cv2.convertScaleAbs(img, alpha=1 - d)
    if t < SM: return leap(t)
    if t < S6: return miss_shot(t)
    if t < END:
        img = pick(RET, t, S6, 0, 0.8); k = (t - S6) / (END - S6); z = 1.0 + 0.06 * k
        img = cv2.warpAffine(img, np.float32([[z, 0, -(z - 1) * 430], [0, z, -(z - 1) * 1290]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        return snow_over(img, t, 0.5)
    k = 1.0; z = 1.06
    base = cv2.warpAffine(pick(RET, END, S6, 0, 0.8), np.float32([[z, 0, -(z - 1) * 430], [0, z, -(z - 1) * 1290]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    return endcard(base, t)

def frame(t):
    img = shot(t)
    for c, d in ((S3, 0.30), (SM, 0.23), (S6, 0.45)):                  # breath drifts into the eye; powder settles into the drift
        if c <= t < c + d:
            k = ease((t - c) / d)
            old = mound_shot(c - 0.02) if c == S3 else (leap(SM - 0.01) if c == SM else miss_shot(S6 - 0.01))
            img = cv2.addWeighted(old, 1 - k, img, k, 0)
    for (s, e, txt) in LINES:
        if s <= t < e: img = caption(img, txt, 225 if s == 0 else 300)
    return img

out = sys.argv[1]
if out.endswith('.jpg'):
    TS = [0.0, 1.2, 3.6, 5.0, 7.4, 9.8, 10.1, 11.4, 11.9, 12.7, 14.0, 15.8, 16.5, 17.45]
    ims = [cv2.resize(frame(t), (216, 384)) for t in TS]
    for im, t in zip(ims, TS): cv2.putText(im, f'{t:.1f}', (6, 18), 0, 0.5, (0, 255, 255), 1)
    cv2.imwrite(out, np.vstack([np.hstack(ims[:7]), np.hstack(ims[7:])]))
else:
    audio = sys.argv[2] if len(sys.argv) > 2 else None
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-']
    if audio: cmd += ['-i', audio, '-c:a', 'aac', '-b:a', '256k', '-shortest']
    cmd += ['-c:v', 'libx264', '-crf', '15', '-preset', 'medium', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for n in range(int(T * FPS)):
        p.stdin.write(frame(n / FPS).tobytes())
    p.stdin.close(); p.wait(); print('done', out)
