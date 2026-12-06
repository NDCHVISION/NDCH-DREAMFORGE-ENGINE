"""THE ASCENT: 9:16 motion reel from the five approved 4:5 slides (no image or video generation).

Each slide is lifted into 2.5D with its Depth Anything V2 depth map and given its own camera and motion,
cut on the music's hits (Iron Center, a bar of 8 beats per slide), voiced by the house narrator, joined by
transitions that carry the story upward, and closed on the official emblem, dissolving into the opening frame.

The lines are set in the art itself, so there are no caption overlays; the text area of every slide is kept
rigid (flattened depth) and inside the frame for as long as its line is on screen.

usage: python3 render.py out.mp4 [from_s] [to_s]
"""
import subprocess, sys, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
BEAT = 5.215 / 8                  # Iron Center: a hit every 8 beats from 10.54 s
SL = 8 * BEAT                     # 5.215 s per slide
END = 3 * BEAT                    # end card, lands on the hit at 36.62 s
TOTAL = 5 * SL + END              # ~28.0 s
TOP = 170                         # extended headroom above each slide: keeps the set lines clear of app chrome
K = (H - TOP) / 1350              # slide scale into the 9:16 plate
PW = round(1080 * K)              # plate width (1400)
import os
ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets')
GOLD = np.array([79, 169, 214], np.float32)       # BGR
EMBER = np.array([40, 70, 220], np.float32)       # BGR, crimson-orange
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)

# text boxes in slide pixels (x0, y0, x1, y1), kept rigid
TEXT = [(70, 95, 690, 345), (70, 95, 820, 280), (60, 95, 580, 280), (60, 95, 760, 330), (60, 85, 580, 280)]
# camera per slide: (cx0, cy0, z0) -> (cx1, cy1, z1) in plate coords; parallax amplitude (x, y)
CAM = [((500, 920, 1.12), (550, 880, 1.03), (26, 18)),
       ((577, 960, 0.96), (577, 990, 0.99), (0, 10)),
       ((520, 1000, 1.02), (800, 940, 1.04), (30, 8)),
       ((980, 760, 1.55), (530, 960, 1.00), (22, 14)),
       ((540, 960, 1.06), (555, 940, 1.00), (34, 8))]
VO_AT = [0.30, 0.45, 0.45, 0.90, 0.45]   # VO start inside each slide
VO_LEN = [2.74, 2.79, 1.95, 2.55, 2.65]


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def plate(i):
    im = cv2.imread(f's0{i + 1}.png').astype(np.float32)
    d = np.load(f'depth0{i + 1}.npy')
    x0, y0, x1, y1 = TEXT[i]
    m = np.zeros(d.shape, np.float32); m[y0:y1, x0:x1] = 1
    m = cv2.GaussianBlur(m, (0, 0), 18)
    d = d * (1 - m) + np.median(d[y0:y1, x0:x1]) * m
    up = cv2.resize(im, (PW, H - TOP), interpolation=cv2.INTER_LANCZOS4)
    bl = cv2.GaussianBlur(up, (0, 0), 1.0); up = np.clip(up + 0.4 * (up - bl), 0, 255)
    # headroom: the top rows stretched and blurred upward, falling to near black
    top = cv2.resize(cv2.GaussianBlur(up[:40], (0, 0), 6), (PW, TOP), interpolation=cv2.INTER_LINEAR)
    fade = np.linspace(0.12, 1.0, TOP)[:, None, None] ** 1.6
    top = cv2.GaussianBlur(top, (0, 0), 10) * fade
    E = np.vstack([top, up]).astype(np.float32)
    blend = np.clip(np.arange(30) / 30, 0, 1)[:, None, None]
    E[TOP:TOP + 30] = E[TOP:TOP + 30] * blend + top[-1:] * (1 - blend)
    D = cv2.resize(d, (PW, H - TOP)); D = np.vstack([np.full((TOP, PW), D[:10].mean(), np.float32), D])
    D = cv2.GaussianBlur(D, (0, 0), 4)
    hsv = cv2.cvtColor(np.clip(E, 0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32)
    gold = ((hsv[..., 0] > 8) & (hsv[..., 0] < 30) & (hsv[..., 1] > 70) & (hsv[..., 2] > 90)).astype(np.float32)
    gold = cv2.GaussianBlur(gold, (0, 0), 1.5)
    tm = np.zeros(D.shape, np.float32)
    tm[TOP + int(y0 * K):TOP + int(y1 * K), int(x0 * K):int(x1 * K)] = 1
    gold *= 1 - tm                                # never light the lettering
    return dict(E=E, D=D, gold=gold)


def to_plate(i, u, extra=(0.0, 0.0, 1.0)):
    (a, b, par) = CAM[i][0], CAM[i][1], CAM[i][2]
    if i == 3:                                    # SUMMIT: the pull-back lands fast, then drifts
        e = ease(min(1, u / 0.18)) * 0.94 + 0.06 * u
    else:
        e = ease(u)
    cx = a[0] + (b[0] - a[0]) * e + extra[0]
    cy = a[1] + (b[1] - a[1]) * e + extra[1]
    z = (a[2] + (b[2] - a[2]) * e) * extra[2]
    if i == 2:                                    # FIRE: hold on the line, then pan to the operator
        p = ease((u - 0.48) / 0.52)
        cx = a[0] + (b[0] - a[0]) * p + extra[0]
    return cx, cy, z, par


def frame(Ps, i, ts, extra=(0.0, 0.0, 1.0)):
    P = Ps[i]; u = max(0.0, ts) / SL
    cx, cy, z, par = to_plate(i, u, extra)
    bx = cx + (XX - W / 2) / z
    by = cy + (YY - H / 2) / z
    Dm = cv2.remap(P['D'], bx, by, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    k = (u - 0.5) * 2
    mx = bx - par[0] * k * (Dm - 0.45)
    my = by - par[1] * k * (Dm - 0.45)
    img = cv2.remap(P['E'], mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    gold = cv2.remap(P['gold'], mx, my, cv2.INTER_LINEAR)
    sx = lambda px: W / 2 + (px * K - cx) * z                     # slide px -> screen
    sy = lambda py: H / 2 + (TOP + py * K - cy) * z
    if i == 0:                                     # CARRY: every footfall lights the gold seams under him
        beat = (ts % BEAT) / BEAT
        hit = math.exp(-5 * beat * BEAT)
        r = np.sqrt((XX - sx(270)) ** 2 + ((YY - sy(1250)) / 0.5) ** 2)
        img = img * (1 + (gold * hit * 1.6 * np.exp(-(r / 520) ** 2))[..., None])
        dust = np.exp(-(((XX - sx(250)) / 170) ** 2 + ((YY - sy(1290)) / 60) ** 2)) * hit * 0.5
        img = img + dust[..., None] * np.array([150, 160, 170], np.float32)
    if i == 1:                                     # PRESSURE: the masses bear in on each beat; the core holds and glows
        beat = (ts % BEAT) / BEAT; hit = math.exp(-6 * beat * BEAT)
        c = sx(540)
        pinch = 9 * hit * np.tanh((XX - c) / 260) * np.exp(-((YY - sy(600)) / 700) ** 2)
        img = cv2.remap(img, XX + pinch, YY, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        core = np.exp(-(((XX - c) / 330) ** 2 + ((YY - sy(600)) / 170) ** 2))
        img = img * (1 + (0.35 * hit + 0.08 * math.sin(ts * 2.2)) * core[..., None])
    if i == 2:                                     # FIRE: embers rise off the basin, heat shimmers above it
        sh = 3.0 * np.sin(YY / 23 + ts * 9) * np.clip((YY - sy(900)) / 500, 0, 1)
        img = cv2.remap(img, XX + sh, YY, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        lay = np.zeros((H, W), np.float32)
        for (x, y0, sp, sz, ph) in EMBERS:
            yy = (y0 - sp * (ts + 3)) % 900
            px = sx(x + 30 * math.sin(ph + ts * 1.7 + yy / 90)); py = sy(1300 - yy)
            if 0 <= px < W and 0 <= py < H:
                cv2.circle(lay, (int(px), int(py)), max(1, int(sz * z)), 1.0 - yy / 900, -1, cv2.LINE_AA)
        lay = cv2.GaussianBlur(lay, (0, 0), 1.2) + 0.5 * cv2.GaussianBlur(lay, (0, 0), 7)
        img = img + lay[..., None] * EMBER * 1.3
        pulse = 0.12 + 0.06 * math.sin(ts * 5.1) + 0.04 * math.sin(ts * 11.3)
        img = img * (1 + pulse * np.exp(-(((XX - sx(540)) / 380) ** 2 + ((YY - sy(1300)) / 240) ** 2))[..., None])
    if i == 3:                                     # SUMMIT: cloud banks drift through, light sweeps up the strata
        fog = cv2.remap(FOG, (XX * 0.6 + 140 * ts) % FOG.shape[1], (YY * 0.6) % FOG.shape[0], cv2.INTER_LINEAR)
        band = np.exp(-((YY - sy(1000)) / 260) ** 2)
        img = img * (1 - 0.35 * (fog * band)[..., None]) + (fog * band)[..., None] * 120
        sweep = np.exp(-(((XX + YY * 0.55) - (2600 - 900 * ts)) / 240) ** 2)
        img = img * (1 + (gold * sweep * 1.1)[..., None])
    if i == 4:                                     # CROWN: the light breaks open from the upper right
        br = 0.5 + 0.5 * math.sin(ts * 0.9)
        img = img + (np.exp(-(((XX - W * 0.95) / 420) ** 2 + ((YY - H * 0.16) / 380) ** 2)) * (40 + 30 * br))[..., None] * np.array([150, 200, 235], np.float32) / 100
    return img


rng = np.random.default_rng(11)
EMBERS = np.c_[rng.uniform(380, 700, 90), rng.uniform(0, 900, 90), rng.uniform(80, 210, 90), rng.uniform(1.2, 3.4, 90), rng.uniform(0, 6.3, 90)]
_n = rng.normal(0, 1, (240, 480)).astype(np.float32)
FOG = np.clip(cv2.resize(cv2.GaussianBlur(_n, (0, 0), 9), (2160, 3840)) * 3.2 + 0.3, 0, 1).astype(np.float32)
DUST = np.c_[rng.uniform(0, W, 120), rng.uniform(0, H, 120), rng.uniform(0.6, 2.0, 120), rng.uniform(0.2, 1, 120)]
VIG = None


def finish(img, t):
    global VIG
    if VIG is None:
        r = np.sqrt(((XX - W / 2) / (W * 0.62)) ** 2 + ((YY - H / 2) / (H * 0.62)) ** 2)
        VIG = np.clip(1.0 - 0.5 * np.clip(r - 0.38, 0, 1) ** 1.5, 0, 1)[..., None]
    layer = np.zeros((H, W), np.float32)
    for x, y, size, b in DUST:
        cv2.circle(layer, (int((x + 12 * t * b + 16 * math.sin(t * 0.7 + y)) % W), int((y - 18 * t * b) % H)), int(size), 0.25 * b, -1, cv2.LINE_AA)
    img = img + cv2.GaussianBlur(layer, (0, 0), 1.1)[..., None] * GOLD
    img = img * VIG
    return np.clip(img + np.random.default_rng(int(t * FPS)).normal(0, 4.0, (H, W, 1)).astype(np.float32), 0, 255)


def end_card():
    em = Image.open(f'{ASSETS}/brand/ndch_emblem_gold_rgba.png').convert('RGBA')
    size = 300; em = em.resize((size, round(em.height * size / em.width)), Image.LANCZOS)
    c = Image.new('RGBA', (W, H), (0, 0, 0, 0)); c.alpha_composite(em, (W // 2 - size // 2, int(H * 0.36)))
    d = ImageDraw.Draw(c)
    f = ImageFont.truetype(f'{ASSETS}/fonts/CormorantGaramond-Bold.ttf', 96)
    ttl = 'THE ASCENT'; tw = d.textlength(ttl, font=f)
    ey = int(H * 0.36) + em.height + 70
    d.text(((W - tw) / 2, ey), ttl, font=f, fill=(245, 242, 235, 255))
    a = np.asarray(c).astype(np.float32); bgr = a[..., [2, 1, 0]]; al = a[..., 3:4] / 255
    base = np.zeros((H, W, 3), np.float32) + 6
    return base * (1 - al) + bgr * al + cv2.GaussianBlur(bgr * al, (0, 0), 30) * 0.5, int(H * 0.36) + em.height // 2


def hscale(img, s, seam=0.0):
    """squeeze the frame horizontally toward a centre seam (s=1 untouched, s->0 a line of light)"""
    s = max(s, 0.002)
    out = cv2.remap(img, W / 2 + (XX - W / 2) / s, YY, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(4, 4, 4))
    return out + (np.exp(-((XX - W / 2) / (6 + 40 * seam)) ** 2) * seam * 1.6)[..., None] * GOLD


STILLS=None; OUT=[]
def vpush(a, b, p):
    """a slides up and out while b rises in under it; p 0..1 across the whole join"""
    off = H * ease(p)
    m = np.float32([[1, 0, 0], [0, 1, -off]]); a2 = cv2.warpAffine(a, m, (W, H), borderMode=cv2.BORDER_CONSTANT)
    m = np.float32([[1, 0, 0], [0, 1, H - off]]); b2 = cv2.warpAffine(b, m, (W, H), borderMode=cv2.BORDER_CONSTANT)
    out = np.where((YY < H - off)[..., None], a2, b2)
    k = int(3 + 140 * math.sin(math.pi * p))
    return cv2.blur(out, (1, k))


def render(out, t_from, t_to):
    Ps = [plate(i) for i in range(5)]
    END_IMG, EMB_Y = end_card()
    first = frame(Ps, 0, 0.0)
    ff = None if STILLS else subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-ss', str(t_from), '-i', 'audio_final.wav', '-t', str(t_to - t_from),
                           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-maxrate', '18M', '-bufsize', '36M',
                           '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-c:a', 'aac', '-b:a', '320k', '-shortest', out], stdin=subprocess.PIPE)
    HW = 0.30                                      # half-width of each join
    frames = [int(round(x*FPS)) for x in STILLS] if STILLS else range(int(round(t_from * FPS)), int(round(t_to * FPS)))
    for n in frames:
        t = n / FPS
        i = min(5, int(t // SL)); ts = t - i * SL
        if i < 5:
            ext = (0.0, 0.0, 1.0)
            if i == 0 and ts < 0.6:                # hook: already moving, the opening hit kicks the camera
                ext = (0.0, 26 * math.exp(-9 * ts), 1.0 + 0.04 * math.exp(-7 * ts))
            if i == 1 and ts < 0.8:                # the weight lands: shake out of the slam
                a = 22 * math.exp(-6 * ts)
                ext = (a * math.sin(ts * 70), a * math.cos(ts * 53), 1.0)
            img = frame(Ps, i, ts, ext)
            if i == 0 and ts < 0.12:
                img = img * (1 + 0.6 * (1 - ts / 0.12))
            to_cut = SL - ts                       # outgoing half of the join
            if i < 4 and to_cut < HW:
                v = 1 - to_cut / HW
                if i == 0:                         # 01 -> 02 the slam: the camera drops with the weight
                    img = frame(Ps, 0, ts, (0, 160 * ease(v) ** 2, 1 + 0.05 * v))
                    img = cv2.blur(img, (1, int(3 + 80 * v)))
                elif i == 1:                       # 02 -> 03 the press closes to a seam of gold
                    img = hscale(img, 1 - ease(v), v)
                elif i == 2:                       # 03 -> 04 heat carries the eye up into the sky over the mountain
                    img = vpush(img, frame(Ps, 3, ts - SL), 0.5 * v)
                elif i == 3:                       # 04 -> 05 a cloud bank passes across the lens
                    nxt = frame(Ps, 4, ts - SL)
                    fog = cv2.remap(FOG, (XX * 0.5 + 900 * v) % FOG.shape[1], (YY * 0.5) % FOG.shape[0], cv2.INTER_LINEAR)
                    m = np.clip((fog * 0.8 + v * 1.6 - 0.8) * 1.6, 0, 1)[..., None]
                    img = img * (1 - m) + nxt * m + 150 * math.sin(math.pi * v) * fog[..., None] * 0.5
            if i > 0 and ts < HW:                  # incoming half of the join
                v = ts / HW
                if i == 1:
                    img = img * (1 + 0.9 * (1 - v) ** 3) + 70 * (1 - v) ** 3
                elif i == 2:
                    img = hscale(img, ease(v), 1 - v)
                elif i == 3:
                    img = vpush(frame(Ps, 2, ts + SL), img, 0.5 + 0.5 * v)
                elif i == 4:
                    prv = frame(Ps, 3, ts + SL)
                    fog = cv2.remap(FOG, (XX * 0.5 + 900 * (1 + v)) % FOG.shape[1], (YY * 0.5) % FOG.shape[0], cv2.INTER_LINEAR)
                    m = np.clip((fog * 0.8 + (1 + v) * 1.6 - 0.8) * 1.6, 0, 1)[..., None]
                    img = prv * (1 - m) + img * m + 150 * math.sin(math.pi * (1 - v) * 0.5) * fog[..., None] * 0.5 * (1 - v)
            if i == 4 and SL - ts < 0.5:            # 05 -> end: the light floods in, the emblem rises out of it
                v = 1 - (SL - ts) / 0.5
                img = img + np.array([170, 215, 255], np.float32) * 0.9 * ease(v) * np.exp(-(((XX - W * 0.95) / (420 + 1400 * v)) ** 2 + ((YY - H * 0.16) / (380 + 1600 * v)) ** 2))[..., None]
        else:
            te = ts
            img = END_IMG.copy()
            if te < 0.3:
                img = img + (1 - te / 0.3) ** 2 * 70
            if te < 1.3:                           # the emblem lands on the hit: a gold ring off the mark
                r = np.sqrt((XX - W / 2) ** 2 + (YY - EMB_Y) ** 2)
                for lag, wdt, gain in ((0.0, 26, 1.0), (0.1, 16, 0.6)):
                    a2 = te - lag
                    if a2 >= 0:
                        img = img + (np.exp(-((r - (160 + 1100 * a2)) / wdt) ** 2) * math.exp(-2.6 * a2) * gain)[..., None] * GOLD * 1.5
            if te > END - 0.45:                    # loop: dissolve into the opening frame
                img = img + (first - img) * ease((te - (END - 0.45)) / 0.45)
        OUT.append((t, finish(img, t).astype(np.uint8))) if ff is None else ff.stdin.write(finish(img, t).astype(np.uint8).tobytes())
    if ff: ff.stdin.close(); ff.wait()


if __name__ == '__main__':
    render(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 0.0, float(sys.argv[3]) if len(sys.argv) > 3 else TOTAL)
