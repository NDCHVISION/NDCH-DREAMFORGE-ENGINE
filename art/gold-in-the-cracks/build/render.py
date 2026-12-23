"""MOTICLIPS 002 GOLD IN THE CRACKS, v2 (Dec 22, 2026): 9:16 reel renderer (1080x1920, 30 fps, 19.6 s).

Changes from v1: the first line is on screen from frame one; the walk is four beats shorter so the reel ends on
the last line; no gap over 1.5 s between lines; the MEND line sits clear of the mask; the card carries 002.
Cuts sit on Gold Frame's beat grid (69.84 BPM, beat 0.8591 s; music starts at 71.54 s so the 71.84 s hit lands
on the shatter at 0.30 s). Run from a build folder with the three clips at 30 fps, music/ and vo/.

usage: python3 render.py out.mp4 [t_from t_to]   (stills: python3 render.py --stills t1 t2 ...)
"""
import os
import sys, math, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
HUB = os.environ.get('HUB', os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')))
ART, ASSETS = HUB + '/art/gold-in-the-cracks', HUB + '/assets'
B = 0.8591
HIT = 0.30
C1, C2 = HIT + 4 * B, HIT + 8 * B            # 3.737, 7.173
C3, C4 = C2 + 4 * B, HIT + 16 * B           # 10.609, 14.046
C5, EMB = HIT + 19 * B, HIT + 20 * B        # 16.62 (light floods), 17.48 (emblem lands)
LOOP_AT, TOTAL = 19.08, 19.60               # dissolve into the opening frame
GOLD = np.array([79, 169, 198], np.float32)  # BGR of #C6A94F
BONE = (245, 242, 235)

# narrator lines (start time, text): the on-screen line fades in just before the voice
LINES = [(0.42, 'Everything breaks.', 0), (3.36, 'Keep every piece.\nEven the sharp ones.', 1),
         (7.36, "Don't hide the crack.\nFill it.", 2), (10.80, 'Stronger at the seams now.', 3),
         (13.80, 'Where you broke\nis where the gold goes.', 4)]
LINE_START = [0.0] + [t - 0.12 for t, _, _ in LINES[1:]]
LINE_END = [3.16, C2 - 0.12, C3 - 0.12, 13.55, 16.92]
LINE_Y = [0.20, 0.80, 0.80, 0.735, 0.80]     # set per shot in its darkest band; same size everywhere


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def crop916(path):
    im = Image.open(path).convert('RGB'); w, h = im.size; cw = round(h * 9 / 16); x = (w - cw) // 2
    im = im.crop((x, 0, x + cw, h)).resize((W, H), Image.LANCZOS)
    return cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)


def load_clip(path):
    cap = cv2.VideoCapture(path); fr = []
    while True:
        ok, f = cap.read()
        if not ok: break
        fr.append(f)
    return fr


def clip_frame(frames, t, speed, t0=0.0):
    """frame of an interpolated 30 fps clip at shot time t, upscaled to 1080x1920 (scale to 1920 tall, centre crop)"""
    n = min(len(frames) - 1, max(0, int(round((t0 + t * speed) * FPS))))
    f = frames[n]; h, w = f.shape[:2]; s = H / h; nw = int(round(w * s))
    f = cv2.resize(f, (nw, H), interpolation=cv2.INTER_LANCZOS4)
    x = (nw - W) // 2; f = f[:, x:x + W]
    bl = cv2.GaussianBlur(f, (0, 0), 1.2)
    return cv2.addWeighted(f, 1.45, bl, -0.45, 0)                     # light unsharp after the 2.25x upscale


def zoom(img, s, cx=0.5, cy=0.5, blur=0.0):
    """scale about (cx, cy) in frame fractions; s>1 zooms in"""
    M = np.float32([[s, 0, (1 - s) * cx * W], [0, s, (1 - s) * cy * H]])
    out = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    if blur > 0.3: out = cv2.GaussianBlur(out, (0, 0), blur)
    return out


def bloom(img, amt, thresh=150):
    """glow from the bright pixels; amt 0..1+"""
    small = cv2.resize(img, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    br = cv2.threshold(cv2.cvtColor(small, cv2.COLOR_BGR2GRAY), thresh, 255, cv2.THRESH_TOZERO)[1]
    hl = cv2.bitwise_and(small, small, mask=(br > 0).astype(np.uint8) * 255)
    g = cv2.GaussianBlur(hl, (0, 0), 9); g = cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR)
    return cv2.addWeighted(img, 1.0, g, float(amt), 0)


def gold_mask(img):
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    m = ((hsv[..., 0] > 12) & (hsv[..., 0] < 32) & (hsv[..., 1] > 90) & (hsv[..., 2] > 140)).astype(np.uint8) * 255
    return cv2.dilate(m, np.ones((3, 3), np.uint8))


# ---------------- assets ----------------
P2 = crop916(f'{ART}/slides/02_the_pieces_v4.png')
P4 = crop916(f'{ART}/slides/04_the_mend_v3.png')
G4 = gold_mask(P4); G4[int(0.70 * H):] = 0                      # seams only, not the cloth under the stand
G4_GLOW = cv2.resize(cv2.GaussianBlur(cv2.resize(cv2.bitwise_and(P4, P4, mask=G4), (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 6), (W, H))
K1 = load_clip('clip_01_break_take2.mp4')
K3 = load_clip('clip_03_seam_take1.mp4')
K5 = load_clip('clip_05_return_take1.mp4')

# lantern light on 02: a warm wash from the upper left whose strength flickers
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
LANT = np.exp(-(((xx - 0.12 * W) / (0.55 * W)) ** 2 + ((yy - 0.30 * H) / (0.45 * H)) ** 2))[..., None]
VIG = np.clip(1.0 - 0.55 * np.clip(np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2) - 0.40, 0, 1) ** 1.5, 0, 1)[..., None]
rng = np.random.default_rng(3)
FLICK = np.convolve(rng.normal(0, 1, 2000), np.ones(5) / 5, 'same')


def flicker(t):
    return 0.5 * FLICK[int(t * FPS) % 2000] + 0.25 * math.sin(t * 7.3) + 0.15 * math.sin(t * 13.1)


# ---------------- lines ----------------
FONT = ImageFont.truetype(f'{ASSETS}/fonts/CormorantGaramond-Bold.ttf', 84)
_line_cache = {}


def line_layer(i):
    if i in _line_cache: return _line_cache[i]
    txt = LINES[i][1]; c = Image.new('L', (W, H), 0); d = ImageDraw.Draw(c)
    rows = txt.split('\n'); lh = 98; total = lh * len(rows); y0 = int(LINE_Y[i] * H - total / 2)
    for k, r in enumerate(rows):
        tw = d.textlength(r, font=FONT); d.text(((W - tw) / 2, y0 + k * lh), r, font=FONT, fill=255)
    a = np.asarray(c).astype(np.float32) / 255
    sh = cv2.GaussianBlur(cv2.dilate(a, np.ones((5, 5), np.uint8)), (0, 0), 7)
    _line_cache[i] = (a[..., None], np.clip(sh * 1.1, 0, 1)[..., None])
    return _line_cache[i]


def draw_lines(img, t):
    out = img.astype(np.float32)
    for i, (t0, _, _) in enumerate(LINES):
        a0, a1 = LINE_START[i], LINE_END[i]
        if not (a0 <= t <= a1): continue
        op = (1.0 if i == 0 else ease((t - a0) / 0.20)) * (1 - ease((t - (a1 - 0.20)) / 0.20))
        a, sh = line_layer(i)
        out = out * (1 - sh * 0.75 * op)                                  # soft dark halo for contrast
        out = out * (1 - a * op) + np.array(BONE[::-1], np.float32) * a * op
    return np.clip(out, 0, 255).astype(np.uint8)


# ---------------- end card ----------------
def end_card():
    em = Image.open(f'{ASSETS}/brand/ndch_emblem_gold_rgba.png').convert('RGBA')
    size = 300; em = em.resize((size, round(em.height * size / em.width)), Image.LANCZOS)
    c = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ey0 = int(H * 0.34); c.alpha_composite(em, (W // 2 - size // 2, ey0))
    d = ImageDraw.Draw(c); f = ImageFont.truetype(f'{ASSETS}/fonts/CormorantGaramond-Bold.ttf', 92)
    fn = ImageFont.truetype(f'{ASSETS}/fonts/CormorantGaramond-Regular.ttf', 44); no = '0 0 2'
    d.text(((W - d.textlength(no, font=fn)) / 2, ey0 + em.height + 34), no, font=fn, fill=BONE + (230,))
    ttl = 'GOLD IN THE CRACKS'; tw = d.textlength(ttl, font=f); ty = ey0 + em.height + 100
    d.text(((W - tw) / 2, ty), ttl, font=f, fill=BONE + (255,))
    a = np.asarray(c).astype(np.float32); bgr = a[..., [2, 1, 0]]; al = a[..., 3:4] / 255
    base = np.zeros((H, W, 3), np.float32) + 6
    card = base * (1 - al) + bgr * al + cv2.GaussianBlur(bgr * al, (0, 0), 30) * 0.5
    return np.clip(card, 0, 255).astype(np.uint8)


CARD = end_card()


# ---------------- shots ----------------
def shot(t):
    if t < C1:                                             # 01 THE BREAK
        f = clip_frame(K1, t, 0.85)
        if t < HIT + 0.12: f = bloom(f, 0.6 * (1 - (t - HIT) / 0.12) if t > HIT else 0.0)
        if C1 - t < 0.22:                                  # whip toward the bench, shard leads the eye
            p = 1 - (C1 - t) / 0.22; k = int(3 + 60 * p) | 1
            f = cv2.blur(f, (k, 1)); f = zoom(f, 1 + 0.08 * p, 0.62, 0.72)
        return f
    if t < C2:                                             # 02 THE PIECES
        u = t - C1; p = u / (C2 - C1)
        f = P2.astype(np.float32) * (1 + LANT * (0.10 + 0.09 * flicker(t)))
        f = np.clip(f, 0, 255).astype(np.uint8)
        if u < 0.22: f = cv2.blur(f, (int(3 + 60 * (1 - u / 0.22)) | 1, 1))
        f = zoom(f, 1.0 + 0.06 * ease(p), 0.62, 0.55)
        if C2 - t < 0.40:                                  # the lantern gutters: weeks pass in the dark
            q = 1 - (C2 - t) / 0.40; dim = 1 - 0.92 * ease(q) * (0.85 + 0.15 * abs(math.sin(t * 40)))
            f = (f.astype(np.float32) * dim).astype(np.uint8)
        return f
    if t < C3:                                             # 03 THE SEAM
        u = t - C2
        f = clip_frame(K3, u, 1.0, 0.15)
        f = zoom(f, 1.0 + 0.13 * u / (C3 - C2), 0.5, 0.55)       # a steady push toward the pour, so the shot never sits still
        if u < 0.35: f = (f.astype(np.float32) * ease(u / 0.35)).astype(np.uint8); f = zoom(f, 1.06 - 0.06 * ease(u / 0.35), 0.5, 0.45)
        if C3 - t < 0.30:                                  # the gold catches fire with light
            q = 1 - (C3 - t) / 0.30; f = bloom(f, 2.5 * q, 120)
            f = cv2.addWeighted(f, 1 - 0.55 * q, np.full_like(f, (150, 215, 240)), 0.55 * q, 0)
        return f
    if t < C4:                                             # 04 THE MEND
        u = t - C3; p = u / (C4 - C3)
        s = 1.18 - 0.18 * ease(u / 0.7) + 0.04 * ease(max(0, u - 0.7) / (C4 - C3 - 0.7))
        beat = math.exp(-((u % B) / 0.18))                 # the seams pulse on each beat
        glow = 0.35 + 0.9 * ease(p) + 0.35 * beat
        f = cv2.addWeighted(P4, 1.0, G4_GLOW, glow, 0)
        f = zoom(f, s, 0.5, 0.40)
        if u < 0.30: k = 0.55 * (1 - ease(u / 0.30)); f = cv2.addWeighted(bloom(f, 2.0 * k, 120), 1 - k, np.full_like(f, (150, 215, 240)), k, 0)
        if C4 - t < 0.40:                                  # the mask comes up to the lens
            q = ease(1 - (C4 - t) / 0.40); f = zoom(f, 1 + 1.4 * q, 0.5, 0.40, blur=6 * q)
            f = (f.astype(np.float32) * (1 - 0.6 * q)).astype(np.uint8)
        return f
    if t < C5 + 0.86:                                      # 05 THE RETURN (runs under the flood of light)
        u = t - C4
        p5 = (1.90 + u * 0.55) * FPS; n5 = int(p5)            # from 1.9 s his grip holds; before that the staff slides up through a closed fist
        f = cv2.addWeighted(clip_frame(K5, 0, 1, n5 / FPS), 1 - (p5 - n5), clip_frame(K5, 0, 1, (n5 + 1) / FPS), p5 - n5, 0)
        if u < 0.5: f = zoom(f, 1.25 - 0.25 * ease(u / 0.5), 0.5, 0.25, blur=4 * (1 - u / 0.5))
        if t > C5:                                         # the seams flare and the light floods in
            q = ease((t - C5) / 0.86); f = bloom(f, 3.0 * q, 110)
            f = cv2.addWeighted(f, 1 - q, np.full_like(f, (180, 225, 245)), q, 0)
        return f
    te = t - EMB                                           # emblem lands out of the light
    if te < 0.25:
        q = ease(te / 0.25); return cv2.addWeighted(np.full_like(CARD, (180, 225, 245)), 1 - q, CARD, q, 0)
    if t > LOOP_AT:                                        # dissolve into the opening frame for the loop
        q = ease((t - LOOP_AT) / (TOTAL - LOOP_AT)); return cv2.addWeighted(CARD, 1 - q, clip_frame(K1, 0, 0.85), q, 0)
    return CARD


def finish(img, t):
    f = (img.astype(np.float32) * VIG)
    f += np.random.default_rng(int(t * FPS)).normal(0, 3.0, (H // 2, W // 2, 1)).repeat(2, 0).repeat(2, 1)
    return np.clip(f, 0, 255).astype(np.uint8)


def frame(t):
    f = finish(shot(t), t)
    return draw_lines(f, t) if t < C5 + 0.3 else f


if __name__ == '__main__':
    if sys.argv[1] == '--stills':
        ts = [float(x) for x in sys.argv[2:]]
        tiles = [cv2.resize(frame(t), (270, 480)) for t in ts]
        cv2.imwrite('sheet.jpg', np.hstack(tiles), [cv2.IMWRITE_JPEG_QUALITY, 88]); sys.exit()
    out = sys.argv[1]; t0 = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0; t1 = float(sys.argv[3]) if len(sys.argv) > 3 else TOTAL
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    n0, n1 = int(round(t0 * FPS)), int(round(t1 * FPS))
    for n in range(n0, n1):
        p.stdin.write(frame(n / FPS).tobytes())
    p.stdin.close(); p.wait()
