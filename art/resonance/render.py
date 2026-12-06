"""RESONANCE v2: depth-parallax motion loop from the five approved slides (no generation).

What v2 adds over v1: a hook (tight on the tines, struck, pull back, first line on screen at 0.2 s),
real 2.5D parallax from Depth Anything V2 depth maps, tines that visibly vibrate after each strike,
gold veins that light as the wave crosses them, a synthesized tuning-fork strike in D (in tune with
the drone), hub-rule captions, and one tailored transition per join.

usage: python3 render2.py out.mp4 [from_s] [to_s]
"""
import subprocess, sys, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
SRC_W, SRC_H = 1122, 1402
S = H / SRC_H
UW = round(SRC_W * S)
BEAT = 0.7059
SLIDE = 5 * BEAT                 # 3.53 s
END = 2 * BEAT
TOTAL = 5 * SLIDE + END          # ~19.1 s
T0_AUDIO = 30.98
ASSETS = '/home/claude/ndch-dreamforge-engine/assets'
GOLD = np.array([79, 169, 214], np.float32)       # BGR
CREAM = (245, 242, 235); HIL = (233, 196, 106)    # caption cream, highlight #E9C46A

# per slide: file, camera (x0 a, x0 b, zoom a, zoom b), parallax amp (px x, px y),
# strikes [(src x, src y, t, strength)], fork bbox for the vibration (x0, y0, x1, y1), caption (text, highlight word)
SLIDES = [
    dict(f='s01', cam=(180, 180, 1.00, 1.06), par=(34, 10), strikes=[(575, 981, 0.14, 1.0, 587.3)],
         bbox=(430, 90, 720, 1010), cap=('Strike one fork.', 'Strike')),
    dict(f='s02', cam=(200, 160, 1.06, 1.00), par=(-30, 12), strikes=[(575, 995, 0.0, 1.0, 440.0)],
         bbox=(400, 40, 750, 1080), cap=('The rest stay silent.', 'silent.')),
    dict(f='s03', cam=(170, 333, 1.02, 1.03), par=(40, 8), strikes=[(224, 1037, 0.0, 1.0, 698.5), (973, 336, 2.5 * BEAT, 1.0, 1397.0)],
         bbox=(110, 150, 345, 1075), cap=('What matches it answers.', 'answers.')),
    dict(f='s04', cam=(333, 333, 1.00, 1.09), par=(0, 22), strikes=[(735, 575, 0.0, 1.0, 392.0)],
         bbox=(688, 140, 790, 600), cap=("You don't chase it.", 'chase')),
    dict(f='s05', cam=(0, 260, 1.05, 1.00), par=(30, 10),
         strikes=[(412, 935, 0.0, 1.0, 587.3), (754, 500, 1.0 * BEAT, 0.8, 784.0), (138, 386, 1.3 * BEAT, 0.8, 1568.0), (134, 656, 1.6 * BEAT, 0.8, 1174.7),
                  (1014, 364, 1.9 * BEAT, 0.8, 1760.0), (1042, 590, 2.2 * BEAT, 0.8, 1396.9), (948, 800, 2.5 * BEAT, 0.8, 1046.5), (968, 1250, 2.8 * BEAT, 0.8, 880.0)],
         bbox=(270, 100, 490, 950), cap=('You hold your note.', 'note.')),
]

XX, YY = np.mgrid[0:H, 0:W].astype(np.float32)[::-1]
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def prep(sl):
    im = cv2.imread(f"{sl['f']}.png").astype(np.float32)
    d = np.load(f"depth{sl['f'][1:]}.npy")
    # fork mask from depth inside the bbox: the fork stands clearly forward of its world
    x0, y0, x1, y1 = sl['bbox']
    crop = d[y0:y1, x0:x1]
    t, _ = cv2.threshold((crop * 255).astype(np.uint8), 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    m = ((crop * 255) > t).astype(np.uint8)
    n, lab, stats, _ = cv2.connectedComponentsWithStats(m)
    big = 1 + np.argmax(stats[1:, cv2.CC_STAT_AREA])
    m = (lab == big).astype(np.float32)
    rows = np.where(m.any(1))[0]
    ext = np.array([(np.where(r)[0][-1] - np.where(r)[0][0]) if r.any() else 0 for r in m > 0])
    top = rows[0]; span = rows[-1] - top
    upper = ext[top:top + int(0.6 * span) + 1]
    junction = top + np.where(upper > 0.55 * upper.max())[0][-1]
    ramp = np.clip((junction - np.arange(m.shape[0])) / max(1, junction - top), 0, 1)[:, None] ** 1.3
    mask = np.zeros(d.shape, np.float32); mask[y0:y1, x0:x1] = m
    amp = np.zeros(d.shape, np.float32); amp[y0:y1, x0:x1] = m * ramp
    forks = [((x0, y0, x1, y1), amp.copy(), mask.copy(), 0)]
    for k, (px, py, st, s_, _f) in enumerate(sl['strikes'][1:], 1):
        bx0, by0, bx1, by1 = max(0, px - 48), max(0, py - 300), min(SRC_W, px + 48), min(SRC_H, py + 14)
        c2 = d[by0:by1, bx0:bx1]
        t2, _ = cv2.threshold((c2 * 255).astype(np.uint8), 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        m2 = ((c2 * 255) > t2).astype(np.uint8)
        n2, lab2, st2, _ = cv2.connectedComponentsWithStats(m2)
        if n2 < 2:
            continue
        # the component nearest the base point
        best = min(range(1, n2), key=lambda j: abs(st2[j, cv2.CC_STAT_LEFT] + st2[j, cv2.CC_STAT_WIDTH] / 2 - (px - bx0)) + 0.3 * abs(st2[j, cv2.CC_STAT_TOP] + st2[j, cv2.CC_STAT_HEIGHT] - (py - by0)))
        m2 = (lab2 == best).astype(np.float32)
        r2 = np.where(m2.any(1))[0]
        if len(r2) < 20:
            continue
        e2 = np.array([(np.where(r)[0][-1] - np.where(r)[0][0]) if r.any() else 0 for r in m2 > 0])
        sp2 = r2[-1] - r2[0]; up2 = e2[r2[0]:r2[0] + int(0.6 * sp2) + 1]
        j2 = r2[0] + np.where(up2 > 0.55 * up2.max())[0][-1]
        ramp2 = np.clip((j2 - np.arange(m2.shape[0])) / max(1, j2 - r2[0]), 0, 1)[:, None] ** 1.3
        fm = np.zeros(d.shape, np.float32); fm[by0:by1, bx0:bx1] = m2
        fa = np.zeros(d.shape, np.float32); fa[by0:by1, bx0:bx1] = m2 * ramp2
        forks.append(((bx0, by0, bx1, by1), fa, fm, k))
        mask = np.maximum(mask, fm)
    bg = cv2.inpaint(im.astype(np.uint8), cv2.dilate((mask > 0).astype(np.uint8), np.ones((9, 9), np.uint8)), 5, cv2.INPAINT_TELEA).astype(np.float32)
    hsv = cv2.cvtColor(im.astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32)
    gold = ((hsv[..., 0] > 8) & (hsv[..., 0] < 28) & (hsv[..., 1] > 80) & (hsv[..., 2] > 110)).astype(np.float32)
    gold = cv2.GaussianBlur(gold, (0, 0), 1.5) * (1 - mask)
    up = lambda a, interp=cv2.INTER_CUBIC: cv2.resize(a, (UW, H), interpolation=interp)
    img = up(im, cv2.INTER_LANCZOS4); blur = cv2.GaussianBlur(img, (0, 0), 1.2); img = np.clip(img + 0.35 * (img - blur), 0, 255)
    fl = [(tuple(int(v * S) for v in bb), up(fa, cv2.INTER_LINEAR), up(fm, cv2.INTER_LINEAR), k) for bb, fa, fm, k in forks]
    return dict(img=img, bg=up(bg), forks=fl, mask=up(mask, cv2.INTER_LINEAR), amp=up(amp, cv2.INTER_LINEAR),
                depth=cv2.GaussianBlur(up(d, cv2.INTER_LINEAR), (0, 0), 3), gold=up(gold, cv2.INTER_LINEAR),
                bbox=tuple(int(v * S) for v in sl['bbox']))


def vis_rate(f):
    """pitch -> visible swing rate (Hz): low forks sway slowly, high forks shiver fast (kept under 30 fps Nyquist)"""
    return 3.5 + 8.5 * min(1.0, max(0.0, math.log2(f / 380.0) / math.log2(1800.0 / 380.0)))


def vibrate(P, envs, ages, freqs):
    """each struck fork's tines swing at its own rate, decaying; shutter blur + a glow that pulses with the swing"""
    img = None
    for (bb, A_full, M_full, k) in P['forks']:
        env = envs[k] if k < len(envs) else 0.0
        if env < 0.01:
            continue
        if img is None:
            img = P['img'].copy()
        x0, y0, x1, y1 = bb; tine_h = (y1 - y0) * 0.55
        a = min(24.0, max(16.0 if k else 9.0, 0.05 * tine_h)) * env * (P.get('boost', 1.0) if k == 0 else 1.0)
        pad = int(a) + 8
        x0 = max(0, x0 - pad); x1 = min(UW, x1 + pad)
        F = P['img'][y0:y1, x0:x1] * M_full[y0:y1, x0:x1, None]
        M = M_full[y0:y1, x0:x1]; A = A_full[y0:y1, x0:x1]
        w = 2 * math.pi * vis_rate(freqs[k]); t0 = ages[k]
        cols = np.where((M * (A > 0.3)).any(0))[0]
        cx_f = (cols[0] + cols[-1]) / 2 if len(cols) else M.shape[1] / 2
        side = np.sign(np.arange(M.shape[1], dtype=np.float32) - np.float32(cx_f)).astype(np.float32)[None, :]
        Fb = np.zeros_like(F); Mb = np.zeros_like(M); K = 6
        gy, gx = np.mgrid[0:y1 - y0, 0:x1 - x0].astype(np.float32)
        for j in range(K):
            s_ = 0.6 * a * math.sin(w * (t0 + (j / K) / FPS)) + 0.12 * a * math.sin(2 * math.pi * (j + 0.5) / K)
            dx = s_ * A * side
            Fb += cv2.remap(F, gx - dx, gy, cv2.INTER_LINEAR); Mb += cv2.remap(M, gx - dx, gy, cv2.INTER_LINEAR)
        Fb /= K; Mb /= K
        base = img[y0:y1, x0:x1] * (1 - M[..., None]) + P['bg'][y0:y1, x0:x1] * M[..., None]
        glow = (Mb * cv2.resize(A, (A.shape[1], A.shape[0])) * env * (0.55 + 0.45 * math.cos(w * t0)))[..., None]
        img[y0:y1, x0:x1] = base * (1 - Mb[..., None]) + Fb + glow * GOLD * (0.55 if k == 0 else 1.3)
    return P['img'] if img is None else img


def cam_maps(P, cam, par, u, extra_zoom=1.0, focus=None):
    x0a, x0b, za, zb = cam
    e = ease(u)
    x0 = (x0a + (x0b - x0a) * e) * S
    z = (za + (zb - za) * u) * extra_zoom
    cx, cy = (W / 2, H / 2) if focus is None else focus
    bx = x0 + cx + (XX - cx) / z
    by = cy + (YY - cy) / z
    D = cv2.remap(P['depth'], bx, by, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    k = (u - 0.5) * 2
    mx = bx - par[0] * k * (D - 0.45)
    my = by - par[1] * k * (D - 0.45)
    return mx, my, x0, z, (cx, cy)


def to_screen(px, py, x0, z, c):
    cx, cy = c
    return cx + (px * S - x0 - cx) * z, cy + (py * S - cy) * z


def strike_env(t):
    return math.exp(-1.25 * t) if t >= 0 else 0.0


def frame_for(i, ts, Ps, extra_zoom=1.0, focus=None):
    sl = SLIDES[i]; P = Ps[i]
    u = ts / (SLIDE + BEAT)
    envs = [strike_env(ts - st[2]) * st[3] for st in sl['strikes']]
    ages = [ts - st[2] for st in sl['strikes']]
    freqs = [st[4] for st in sl['strikes']]
    P['boost'] = 1.4 if i == 0 else 1.0
    src = vibrate(P, envs, ages, freqs)
    mx, my, x0, z, c = cam_maps(P, sl['cam'], sl['par'], max(u, 0), extra_zoom, focus)
    img = cv2.remap(src, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    gold = cv2.remap(P['gold'], mx, my, cv2.INTER_LINEAR)
    glow = np.zeros((H, W), np.float32); light = np.zeros((H, W), np.float32); fl = 0.0
    for (px, py, st, s, _f) in sl['strikes']:
        age = ts - st
        if not (0 <= age < 2.4):
            continue
        sx, sy = to_screen(px, py, x0, z, c)
        r = np.sqrt((XX - sx) ** 2 + ((YY - sy) / 0.42) ** 2)
        front = 60 + 600 * age
        band = np.exp(-((r - front) / 85) ** 2) * math.exp(-1.3 * age) * s
        light += band
        for k, lag in enumerate((0.0, 0.25)):
            a = age - lag
            if a < 0:
                continue
            al = s * math.exp(-1.7 * a) * (0.8 - 0.35 * k)
            ring = np.zeros((H, W), np.float32)
            rad = 40 + 600 * a
            cv2.ellipse(ring, (int(sx), int(sy)), (int(rad), int(rad * 0.42)), 0, 0, 360, al, 2, cv2.LINE_AA)
            glow += ring
        fl = max(fl, s * math.exp(-6 * age))
    img = img * (1 + (1.8 * gold * light)[..., None])           # the gold veins light as the wave crosses them
    img = img + (cv2.GaussianBlur(glow, (0, 0), 2.5) + 2.0 * cv2.GaussianBlur(glow, (0, 0), 16))[..., None] * GOLD * 0.9
    img = img * (1 + 0.22 * fl)
    for k, (px, py, st, s_, fq) in enumerate(sl['strikes']):  # every struck fork sends a burst off its tines
        age = ts - st
        if not (0 <= age < 1.2) or k >= len(P['forks']):
            continue
        bb = P['forks'][k][0]
        top, bot = bb[1] / S, bb[3] / S
        tx, ty = to_screen(px, top + 0.3 * (bot - top), x0, z, c)
        size = (bot - top) * S * z
        r = np.sqrt((XX - tx) ** 2 + ((YY - ty) / 1.15) ** 2)
        speed = 1500 * min(1.0, max(0.35, size / 1100))
        big = (i == 0 and k == 0)
        for lag, wdt, gain in ((0.0, 28 if big else 14, 1.0), (0.08, 18 if big else 10, 0.6)):
            a2 = age - lag
            if a2 < 0:
                continue
            front = 20 + speed * a2
            img = img + (np.exp(-((r - front) / wdt) ** 2) * math.exp(-3.2 * a2) * gain * (1.0 if big else 0.8))[..., None] * GOLD * 1.6
        if big:
            hit = math.exp(-22 * age)
            img = img * (1 + 0.9 * hit) + 55 * hit                  # 2-3 frame impact flash on the opening strike
    return img, (x0, z, c)


def caption_layer(text, hil):
    f = ImageFont.truetype(f'{ASSETS}/fonts/CormorantGaramond-Bold.ttf', 108)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    words = text.split(' ')
    space = d.textlength(' ', font=f)
    widths = [d.textlength(w, font=f) for w in words]
    total = sum(widths) + space * (len(words) - 1)
    lines = [words] if total <= W * 0.84 else [words[:math.ceil(len(words) / 2)], words[math.ceil(len(words) / 2):]]
    bottom = H - 537; lh = 118
    y = bottom - lh * len(lines)
    halo = Image.new('RGBA', (W, H), (0, 0, 0, 0)); hd = ImageDraw.Draw(halo)
    for ln in lines:
        lw = sum(d.textlength(w, font=f) for w in ln) + space * (len(ln) - 1)
        x = (W - lw) / 2
        for w in ln:
            col = HIL if w == hil else CREAM
            hd.text((x, y), w, font=f, fill=(12, 10, 9, 215), stroke_width=6, stroke_fill=(12, 10, 9, 215))
            d.text((x, y), w, font=f, fill=col + (255,))
            x += d.textlength(w, font=f) + space
        y += lh
    halo = halo.filter(ImageFilter.GaussianBlur(3))
    halo.alpha_composite(lay)
    a = np.asarray(halo).astype(np.float32)
    return a[..., [2, 1, 0]], a[..., 3:4] / 255


rng = np.random.default_rng(7)
DUST = np.c_[rng.uniform(0, W, 140), rng.uniform(0, H, 140), rng.uniform(0.6, 2.0, 140), rng.uniform(0.2, 1, 140)]
VIG = None


def finish(img, t):
    global VIG
    if VIG is None:
        r = np.sqrt(((XX - W / 2) / (W * 0.62)) ** 2 + ((YY - H / 2) / (H * 0.62)) ** 2)
        VIG = np.clip(1.0 - 0.55 * np.clip(r - 0.35, 0, 1) ** 1.5, 0, 1)[..., None]
    layer = np.zeros((H, W), np.float32)
    for x, y, size, b in DUST:
        cv2.circle(layer, (int((x + 14 * t * b + 18 * math.sin(t * 0.7 + y)) % W), int((y - 22 * t * b) % H)), int(size), 0.3 * b, -1, cv2.LINE_AA)
    img = img + cv2.GaussianBlur(layer, (0, 0), 1.1)[..., None] * GOLD
    lum = img.mean(2, keepdims=True)
    img = img + 0.5 * cv2.GaussianBlur(np.clip(img - 170, 0, 255) * (lum > 140), (0, 0), 22)
    img = img * VIG
    return np.clip(img + np.random.default_rng(int(t * FPS)).normal(0, 4.5, (H, W, 1)).astype(np.float32), 0, 255)


def end_card():
    em = Image.open(f'{ASSETS}/brand/ndch_emblem_gold_rgba.png').convert('RGBA')
    size = 320; em = em.resize((size, round(em.height * size / em.width)), Image.LANCZOS)
    c = Image.new('RGBA', (W, H), (0, 0, 0, 0)); c.alpha_composite(em, (W // 2 - size // 2, int(H * 0.40)))
    a = np.asarray(c).astype(np.float32); bgr = a[..., [2, 1, 0]]; al = a[..., 3:4] / 255
    base = np.zeros((H, W, 3), np.float32) + 6
    return base * (1 - al) + bgr * al + cv2.GaussianBlur(bgr * al, (0, 0), 34) * 0.55


def render(out, t_from, t_to):
    Ps = [prep(s) for s in SLIDES]
    caps = [caption_layer(*s['cap']) for s in SLIDES]
    END_IMG = end_card()
    ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-ss', str(t_from), '-i', 'audio_v2.wav', '-t', str(t_to - t_from),
                           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-maxrate', '16M', '-bufsize', '32M',
                           '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-c:a', 'aac', '-b:a', '320k', '-shortest', out], stdin=subprocess.PIPE)
    for n in range(int(round(t_from * FPS)), int(round(t_to * FPS))):
        t = n / FPS
        i = int(t // SLIDE)
        if i < 5:
            ts = t - i * SLIDE
            ez, foc = 1.0, None
            if i == 0 and ts < 1.0:                         # hook: hold tight on the tines, snap back on the strike
                k_ = max(0.0, ts - 0.14) / 0.86
                ez = 1.0 + 0.55 * (1 - ease(k_)) ** 2 + (0.03 * math.exp(-40 * max(0, ts - 0.14)) if ts >= 0.14 else 0)
            img, (x0, z, c) = frame_for(i, ts, Ps, ez, foc)
            tail = SLIDE - ts                               # transitions, one per join
            if tail < 0.45 and i < 4:
                v = 1 - tail / 0.45
                if i == 0:                                  # 01 -> 02: the wave washes forward
                    nxt, _ = frame_for(1, ts - SLIDE, Ps)
                    sx, sy = to_screen(575, 981, x0, z, c)
                    r = np.sqrt((XX - sx) ** 2 + ((YY - sy) / 0.8) ** 2); front = ease(v) * 2300
                    m = np.clip((front - r) / 80, 0, 1)[..., None]
                    img = img * (1 - m) + nxt * m + np.exp(-((r - front) / 24) ** 2)[..., None] * GOLD * (1 - v)
                elif i == 1:                                # 02 -> 03: whip pan along the sound
                    nxt, _ = frame_for(2, ts - SLIDE, Ps)
                    sh = int(ease(v) * W)
                    a = np.roll(img, -sh, axis=1); b = np.roll(nxt, W - sh, axis=1)
                    comp = np.where((XX < W - sh)[..., None], a, b)
                    k = int(5 + 120 * math.sin(math.pi * v))
                    img = cv2.blur(comp, (k, 1))
                elif i == 2:                                # 03 -> 04: push through the far fork
                    fx, fy = to_screen(973, 336, x0, z, c)
                    zz = 1 + 3.0 * ease(v) ** 2
                    M = np.float32([[zz, 0, fx - zz * fx], [0, zz, fy - zz * fy]])
                    img = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
                    nxt, _ = frame_for(3, ts - SLIDE, Ps, 1.0 + 0.6 * (1 - ease(v)))
                    img = img * (1 - ease(v)) + nxt * ease(v) + (255 * math.sin(math.pi * v) * 0.35)
                elif i == 3:                                # 04 -> 05: flare off the shaft of light
                    nxt, _ = frame_for(4, ts - SLIDE, Ps)
                    fl = math.sin(math.pi * v)
                    img = img * (1 - ease(v)) + nxt * ease(v)
                    flare = np.exp(-(((XX - W * 0.78) / 260) ** 2 + ((YY - H * 0.12) / 520) ** 2))[..., None]
                    img = img + flare * np.array([170, 215, 255], np.float32) * 1.6 * fl + 60 * fl
            if i == 4 and tail < 0.55:                      # 05 -> end: every fork rings, the emblem rises out of the glow
                v = 1 - tail / 0.55
                img = img * (1 - ease(v)) + END_IMG * ease(v) + 120 * math.sin(math.pi * v)
            # caption: in at the strike (0.2 s on the hook), out before the join
            ca, cal = caps[i]
            a_in = ease((ts - (0.4 if i == 0 else 0.1)) / 0.2); a_out = 1 - ease((ts - (SLIDE - 0.35)) / 0.25)
            al = cal * a_in * a_out
            img = img * (1 - al) + ca * al
        else:
            te = t - 5 * SLIDE
            img = END_IMG.copy()
            if te < 1.4:                                     # the emblem is struck: a ring burst out from the mark
                ex, ey = W / 2, H * 0.40 + 140
                r = np.sqrt((XX - ex) ** 2 + ((YY - ey) / 1.0) ** 2)
                for lag, wdt, gain in ((0.0, 26, 1.0), (0.09, 16, 0.65), (0.2, 12, 0.4)):
                    a2 = te - lag
                    if a2 < 0:
                        continue
                    front = 170 + 1100 * a2
                    img = img + (np.exp(-((r - front) / wdt) ** 2) * math.exp(-2.6 * a2) * gain)[..., None] * GOLD * 1.5
                img = img * (1 + 0.5 * math.exp(-18 * te))
            if te > END - 0.45:                             # loop: dissolve into the opening frame
                first, _ = frame_for(0, 0.0, Ps, 1.55)
                img = img + (first - img) * ease((te - (END - 0.45)) / 0.45)
        ff.stdin.write(finish(img, t).astype(np.uint8).tobytes())
    ff.stdin.close(); ff.wait()


if __name__ == '__main__':
    render(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 0.0, float(sys.argv[3]) if len(sys.argv) > 3 else TOTAL)
