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
T = 16.5
# shot boundaries (s)
S2, S3, S4, S5, S6, END = 1.3, 4.3, 7.0, 10.0, 11.5, 14.5
LINES = [  # (start, end, text) on screen while spoken; replaced by the Astra-approved lines and VO timings
    (0.00, 1.25, "They only see the strike."),
    (1.55, 4.05, "Not the hours buried in the drift."),
    (7.25, 9.30, "Not frozen. Aiming."),
    (11.9, 14.4, "Hunger knows how to wait."),
]

def load(path):
    cap = cv2.VideoCapture(path); fr = []
    while True:
        ok, im = cap.read()
        if not ok: break
        fr.append(im)
    return fr

BURST = load('c30/hw_01_burst_take2.mp4')
EAR = load('c30/hw_03_ear_take1.mp4')
LOAD = load('c30/hw_04_load_take1.mp4')
RET = load('c30/hw_05_return_take1.mp4')
MOUND = cv2.imread('slides/02_the_mound_v1.png')
SNOW = [cv2.imread(f, cv2.IMREAD_UNCHANGED) for f in sorted(glob.glob('snow/snow_*.png'))]
FONT = ImageFont.truetype(glob.glob('fonts/*Bold*')[0], 74)
FONT_T = ImageFont.truetype(glob.glob('fonts/*Bold*')[0], 92)
FONT_N = ImageFont.truetype(glob.glob('fonts/*Bold*')[0], 40)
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

def caption(img, text):
    pil = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil)
    bb = d.textbbox((0, 0), text, font=FONT); tw = bb[2] - bb[0]
    x, y = (W - tw) // 2, 300
    sh = Image.new('L', pil.size, 0); ds = ImageDraw.Draw(sh); ds.text((x, y), text, font=FONT, fill=200)
    from PIL import ImageFilter
    sh = sh.filter(ImageFilter.GaussianBlur(10))
    dark = Image.new('RGB', pil.size, (0, 0, 0)); pil = Image.composite(dark, pil, sh)
    d = ImageDraw.Draw(pil); d.text((x, y), text, font=FONT, fill=(245, 242, 235))
    return cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)

def endcard(base, t):
    k = (t - END) / (T - END)
    white = np.full_like(base, (238, 236, 234))
    w = min(1.0, k / 0.35)                               # snow fills the frame white
    img = cv2.addWeighted(base, 1 - w * 0.92, white, w * 0.92, 0)
    img = snow_over(img, t, 0.9, 1.0)
    a = min(1.0, max(0.0, (k - 0.15) / 0.2)) * (1 - min(1.0, max(0.0, (k - 0.80) / 0.12)))
    if a > 0:
        pil = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil)
        for txt, f, y, col in (("004", FONT_N, 760, (60, 60, 64)), ("HUNGER WAITS", FONT_T, 830, (26, 26, 26))):
            bb = d.textbbox((0, 0), txt, font=f); d.text(((W - bb[2] + bb[0]) // 2, y), txt, font=f, fill=col)
        d.line([(W // 2 - 140, 960), (W // 2 + 140, 960)], fill=(198, 169, 79), width=3)
        over = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
        if EMB is not None:
            e = cv2.resize(EMB, (150, 150)); x0, y0 = W // 2 - 75, 1010
            ea = e[..., 3:4] / 255.0; roi = over[y0:y0 + 150, x0:x0 + 150]
            over[y0:y0 + 150, x0:x0 + 150] = (roi * (1 - ea) + e[..., :3] * ea).astype(np.uint8)
        img = cv2.addWeighted(img, 1 - a, over, a, 0)
    # last 0.3 s: the white clears into the opening frame (loop seam)
    m = max(0.0, (t - (T - 0.3)) / 0.3)
    if m > 0:
        img = cv2.addWeighted(img, 1 - m, BURST[8], m, 0)
    return img

def frame(t):
    if t < S2:
        img = pick(BURST, t, 0, 8, 1.0)
    elif t < S3:
        img = mound_shot(t); img = snow_over(img, t, 0.55)
    elif t < S4:
        img = pick(EAR, t, S3, 0, 1.0)
    elif t < S5:
        img = pick(LOAD, t, S4, 0, 0.95)
        if t > 9.4:                                       # the held breath: the frame goes still and a touch darker
            img = (img * 0.92).astype(np.uint8)
    elif t < S6:
        k = (t - S5) / (S6 - S5)
        img = pick(BURST, t, S5, 40, 1.4)
        z = 1.0 + 0.06 * k                                # a hard push left with the leap
        M = np.float32([[z, 0, -(z - 1) * W * 0.2 - 40 * k], [0, z, -(z - 1) * H / 2]])
        img = cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REFLECT)
        img = cv2.blur(img, (1 + int(18 * k), 1))         # motion blur rising as it leaves
    elif t < END:
        img = pick(RET, t, S6, 0, 0.8); img = snow_over(img, t, 0.5)
    else:
        img = endcard(pick(RET, END, S6, 0, 0.8), t)
    # short dissolves at the cuts (no flashes)
    for c, a_fn in ((S3, lambda tt: mound_shot(tt)),):
        pass
    for (s, e, txt) in LINES:
        if s <= t < e:
            img = caption(img, txt)
    return img

out = sys.argv[1]
if out.endswith('.jpg'):
    TS = [0.2, 1.0, 2.0, 3.8, 5.0, 6.5, 8.0, 9.6, 10.4, 11.2, 12.5, 14.0, 15.0, 16.4]
    ims = [cv2.resize(frame(t), (216, 384)) for t in TS]
    for im, t in zip(ims, TS): cv2.putText(im, f'{t:.1f}', (6, 18), 0, 0.5, (0, 255, 255), 1)
    cv2.imwrite(out, np.vstack([np.hstack(ims[:7]), np.hstack(ims[7:])]))
else:
    audio = sys.argv[2] if len(sys.argv) > 2 else None
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-']
    if audio: cmd += ['-i', audio, '-c:a', 'aac', '-b:a', '256k', '-shortest']
    cmd += ['-c:v', 'libx264', '-crf', '16', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for n in range(int(T * FPS)):
        p.stdin.write(frame(n / FPS).tobytes())
    p.stdin.close(); p.wait(); print('done', out)
