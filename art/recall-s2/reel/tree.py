"""IV and V as one continuous scene, in code: the approved still's spider (pot tied in front) cut out of its plate, the trunk scrolling
behind him. He climbs with a real alternating gait (planted feet travel with the bark), slips, falls, is caught, climbs, tumbles, climbs on.
The anatomy is the picture's and cannot change: eight legs, only bent from the hip out. Also the pot's drop before it breaks (VIII>IX)."""
import cv2, numpy as np
PW, PH = 1242, 2208; C = np.array([625., 800.])
Y, X = np.mgrid[0:PH, 0:PW].astype(np.float32)
_L = [[(520, 585), (405, 408), (360, 258), (274, 206)], [(515, 625), (245, 450), (107, 482)],
      [(525, 668), (262, 658), (130, 745), (100, 906)], [(435, 800), (272, 893), (216, 1060), (270, 1240), (242, 1332)]]
LEGS = _L + [[(1250 - x, y) for x, y in l] for l in _L]           # 0..3 left (front to back), 4..7 right
GROUP = [0, 1, 0, 1, 1, 0, 1, 0]                                  # alternating tetrapod: four feet always hold
def ss(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def _leg(l, sh):
    """distance to the leg and how far along it (0 hip .. 1 foot)"""
    y, x = np.mgrid[0:sh[0], 0:sh[1]].astype(np.float32); x *= 2; y *= 2
    seg = [np.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(l, l[1:])]; tot = sum(seg); best = np.full(sh, 1e9, np.float32); par = np.zeros(sh, np.float32); run = 0
    for (a, b), n in zip(zip(l, l[1:]), seg):
        u = np.clip(((x - a[0]) * (b[0] - a[0]) + (y - a[1]) * (b[1] - a[1])) / n ** 2, 0, 1)
        d = np.hypot(x - a[0] - u * (b[0] - a[0]), y - a[1] - u * (b[1] - a[1])); k = d < best
        best = np.where(k, d, best); par = np.where(k, (run + u * n) / tot, par); run += n
    return best, par
_s = {}
def setup():
    if _s: return
    im = cv2.imread('plates/plate04_pot.png')
    m = np.full((PH, PW), cv2.GC_BGD, np.uint8); pr = np.zeros((PH, PW), np.uint8); fg = pr.copy()
    for l in LEGS: p = np.int32(l); cv2.polylines(pr, [p], False, 1, 62); cv2.polylines(fg, [p], False, 1, 9)
    for c, r in (((625, 572), (104, 92)), ((625, 860), (140, 200)), ((621, 985), (280, 265))): cv2.ellipse(pr, c, (r[0] + 16, r[1] + 16), 0, 0, 360, 1, -1); cv2.ellipse(fg, c, (r[0] - 16, r[1] - 16), 0, 0, 360, 1, -1)
    cv2.rectangle(pr, (415, 712), (830, 800), 1, -1)
    m[pr > 0] = cv2.GC_PR_BGD; m[(pr > 0) & (im.max(2) > 88)] = cv2.GC_PR_FGD; m[fg > 0] = cv2.GC_FGD
    cv2.grabCut(im, m, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK)
    a = ((m == 1) | (m == 3)).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(a); a = (lab == 1 + np.argmax(st[1:, 4])).astype(np.float32)
    a = cv2.GaussianBlur(cv2.morphologyEx(a, cv2.MORPH_CLOSE, np.ones((5, 5))), (0, 0), 1.3)
    _s['a'] = np.clip((a - .35) / .5, 0, 1); _s['im'] = im.astype(np.float32)
    sh = (PH // 2, PW // 2); dp = [_leg(l, sh) for l in LEGS]; near = np.argmin([d for d, _ in dp], 0)
    _s['w'] = [cv2.GaussianBlur(ss(p / .95) * (1 - ss((d - 55) / 70)) * (near == k), (0, 0), 7) for k, (d, p) in enumerate(dp)]
    # the trunk: the plate's own bark, looped over a 200 px blend, four periods long, with its own slow light and gold cracks
    b = im[1395:2200].astype(np.float32); O = 190; r = ss(np.linspace(0, 1, O))[:, None, None]; per = len(b) - O
    lo = cv2.GaussianBlur(b, (0, 0), 90); b = b * (lo.mean() / (lo.mean(2, keepdims=True) + 4)) ; b[:O] = b[:O] * r + b[per:] * (1 - r); b = b[:per]
    strip = np.vstack([b] * 4); H_ = len(strip); rng = np.random.default_rng(4)
    yy = np.arange(H_, dtype=np.float32)[:, None]; xx = np.arange(PW, dtype=np.float32)[None]
    v = sum(np.sin(2 * np.pi * (k * yy / H_ + f * xx / PW) + p) / (1 + .4 * k) for k, f, p in ((1, .4, 0), (2, -.7, 2), (3, .9, 4), (5, -.3, 1)))
    strip = strip * (1.45 + .36 * v)[..., None]
    L = np.zeros((H_, PW), np.float32)
    for _ in range(17):                                            # cracks of gold light, running with the grain
        x, y = rng.uniform(0, PW), rng.uniform(0, H_); k = rng.uniform(.35, 1)
        for _ in range(int(rng.integers(14, 34))):
            nx, ny = x + rng.normal(6, 6), y - rng.uniform(9, 20)
            for o in (-H_, 0, H_): cv2.line(L, (int(x), int(y + o)), (int(nx), int(ny + o)), float(k), 2, cv2.LINE_AA)
            x, y = nx, ny
    L3 = np.vstack([L] * 3); g = (L3 + cv2.GaussianBlur(L3, (0, 0), 3) * 1.6 + cv2.GaussianBlur(L3, (0, 0), 16) * 2.2)[H_:2 * H_]
    strip += np.minimum(g, 1.3)[..., None] * np.array([30, 95, 180], np.float32)
    _s['strip'] = np.vstack([strip, strip[:PH + 260], ]) if H_ >= PH + 260 else np.vstack([strip] * 3); _s['H'] = H_
    _s['light'] = (np.exp(-(X ** 2 / 2.2e5 + (Y - 40) ** 2 / 4.5e5)))[..., None] * np.array([13, 42, 78], np.float32)
    _s['vig'] = (.42 + .75 * np.exp(-((X - 560) ** 2 / 5.5e5 + (Y - 760) ** 2 / 9e5)))[..., None]
    p = cv2.imread('plates/pot05.png', -1).astype(np.float32); _s['pot'] = p
    ys, xs = np.where(p[..., 3] > 128); _s['potc'] = (float(xs.mean()), float(np.percentile(ys, 62)))
def bark(pos, v, glow=1.0):
    """pos: how high he is on the trunk (px); v px/s for the shutter"""
    o = int(round(-pos)) % _s['H']; n = int(min(abs(v) / 30 * .55, 170)); im = _s['strip'][o:o + PH + n]
    if n > 2:
        c = np.cumsum(im, 0, dtype=np.float64); im = ((c[n:n + PH] - c[:PH]) / n).astype(np.float32)
    return im[:PH] * _s['vig'] + _s['light'] * glow
# ------------------------------------------------ the story clock. T = seconds since S[3]; V starts at 5.2013
V0 = 5.2013
#        start, rise, height, slip-back
HEAVE = [(.35, .42, 165, 55), (1.35, .42, 165, 55), (2.35, .42, 165, 60), (3.35, .42, 165, 60), (4.3, .42, 165, 30),
         (V0 + 1.52, .30, 170, 0), (V0 + 1.97, .30, 170, 0), (V0 + 2.42, .30, 170, 20), (V0 + 5.75, .5, 130, 60), (V0 + 6.8, .5, 130, 60), (V0 + 7.85, .5, 130, 40)]
FALLS = [(V0 + .12, V0 + 1.05, 3300., .55), (V0 + 2.95, V0 + 4.7, 4600., 2 * np.pi + .16)]      # from, caught, top speed, turn
def height(T):
    h = 0.0
    for t, r, up, sl in HEAVE: h += up * float(ss((T - t) / r)) - sl * float(ss((T - t - r - .03) / .11))
    for a, b, v, _ in FALLS:
        d = b - a; u = np.clip((T - a) / d, 0, 1); h -= v * d * (u ** 2 / 2 if u < .6 else .18 + .6 * (u - .6))     # gathers speed, then terminal
    return h
def falling(T):
    for k, (a, b, v, r) in enumerate(FALLS):
        if a <= T < b: return k, (T - a) / (b - a)
    return None
def pose(T):
    """screen offset, turn, size, and each foot's offset in his own frame"""
    D = 150.; n = 0; f = [np.zeros(2) for _ in LEGS]; bob = 0.0; side = 1; fr = .5
    for t, r, up, sl in HEAVE:
        if T >= t: n += 1; fr = float(ss((T - t) / r)); bob = -34 * fr * (1 - float(ss((T - t - r - .03) / .11))) if sl else -10 * np.sin(np.pi * fr)
    g0 = n % 2; roll = .035 * (1 if g0 else -1) * np.sin(np.pi * min(fr, 1)) if n else 0
    for k in range(8):
        sw = GROUP[k] == g0; o = D * ((.5 - fr) if sw else (fr - .5)); out = (-1 if k < 4 else 1) * (34 * np.sin(np.pi * fr) if sw and n else 0)
        f[k] = np.array([out, o - (18 * np.sin(np.pi * fr) if sw and n else 0)])
    dx, dy, th, sc, air = 0., bob, roll, 1.0, 0.0
    tr = 0
    for a, b, v, turn in FALLS:
        sgn = -1 if turn < 1 else 1
        if a <= T < b:
            u = (T - a) / (b - a); air = float(ss(u / .12)); e = u * u * (3 - 2 * u) if turn > 1 else np.sin(np.pi * min(u * 1.0, 1)) 
            th = sgn * turn * e; sc = 1 - .20 * float(ss(u / .5)) * (1 - float(ss((u - .86) / .14))); dx = sgn * 55 * np.sin(np.pi * u); dy = 130 * np.sin(np.pi * u) ** 1.0
            w = (T - a) * 17
            for k in range(8):                                     # the legs grab at nothing
                f[k] = f[k] * (1 - air) + air * np.array([46 * np.sin(w + k * 1.9) + (34 if k < 4 else -34), 58 * np.cos(w * .9 + k * 2.3) - 30])
        elif b <= T < b + .7:
            q = T - b; j = np.exp(-q / .13); dy += 70 * j * np.cos(q * 26); th += (.16 if turn > 1 else 0) * 0
    if T >= FALLS[1][1]:                                           # worn out: he hangs low and crooked, then goes at it again
        q = float(ss((T - FALLS[1][1]) / .25)); th += .10 * q * (1 - .5 * float(ss((T - V0 - 5.7) / 1.5))); dy += 46 * q + 7 * np.sin((T - V0) * 2.6) * (fr in (0., 1.))
    dx += 1.8 * np.sin(T * 61) * (air == 0)
    return dx, dy, th, sc, f, air
def _draw(bg, T, k=1.0):
    dx, dy, th, sc, f, air = pose(T); w = _s['w']
    fx = sum(o[0] * m for o, m in zip(f, w)); fy = sum(o[1] * m for o, m in zip(f, w))
    fx = cv2.resize(fx.astype(np.float32), (PW, PH)); fy = cv2.resize(fy.astype(np.float32), (PW, PH))
    c, s = np.cos(th) / sc, np.sin(th) / sc; qx, qy = X - C[0] - dx, Y - C[1] - dy
    u = (C[0] + c * qx + s * qy).astype(np.float32); v = (C[1] - s * qx + c * qy).astype(np.float32)
    ox = cv2.remap(fx, u, v, 1); oy = cv2.remap(fy, u, v, 1)
    for _ in range(2): ox, oy = cv2.remap(fx, u - ox, v - oy, 1), cv2.remap(fy, u - ox, v - oy, 1)
    a = cv2.remap(_s['a'], u - ox, v - oy, 1, borderValue=0); sp = cv2.remap(_s['im'], u - ox, v - oy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    sh = cv2.GaussianBlur(cv2.resize(a, (PW // 4, PH // 4), interpolation=cv2.INTER_AREA), (0, 0), 5 + 8 * air); d = int(18 + 50 * air)
    sh = cv2.warpAffine(cv2.resize(sh, (PW, PH)), np.float32([[1, 0, d * .5], [0, 1, d]]), (PW, PH))
    bg = bg * (1 - .72 * np.clip(sh * 1.25, 0, 1) * (1 - .45 * air))[..., None]
    return bg * (1 - a[..., None]) + sp * k * a[..., None]
def scene(T):
    setup(); h = height(T); v = (height(T + .016) - height(T - .016)) / .032
    low = float(ss((T - FALLS[1][0]) / 1.5))
    out = bark(h, v, 1 - .55 * low) * (1 - .12 * low)
    n = 5 if falling(T) else 1                                     # a short shutter on him too, so the tumble does not strobe
    return sum(_draw(out, T + (j - (n - 1) / 2) / 260) for j in range(n)) / n
def foot(T, k):
    """a foot in plate px, for the sparks"""
    dx, dy, th, sc, f, _ = pose(T); p = np.array(LEGS[k][-1]) + f[k] - C; c, s = np.cos(th) * sc, np.sin(th) * sc
    return C[0] + dx + c * p[0] - s * p[1], C[1] + dy + s * p[0] + c * p[1]
def potdrop(u):
    """u 0..1: the pot alone, turning over as the trunk tears past"""
    setup(); bg = bark(-5200 * u * .85, 5200, .5); out = 0; cx, cy = _s['potc']
    for j in (-1, 0, 1):
        q = u + j * .012; M = cv2.getRotationMatrix2D((cx, cy), 16 - 46 * q + 5 * np.sin(q * 15), 1.75 - .35 * q); M[0, 2] += 600 - cx + 40 * q; M[1, 2] += 330 + 640 * q ** 1.4 - cy
        s = cv2.warpAffine(_s['pot'], M, (PW, PH), flags=cv2.INTER_LINEAR); a = s[..., 3:] / 255; out = out + bg * (1 - a) + s[..., :3] * 1.25 * a
    return out / 3
if __name__ == '__main__':
    setup(); im = _s['im'] * _s['a'][..., None] + np.array([90, 0, 90]) * (1 - _s['a'][..., None]); st = cv2.resize(_s['strip'][:PH], (621, 1104))
    cv2.imwrite('chk.jpg', np.hstack([cv2.resize(im.astype(np.float32), (621, 1104)), st] + [cv2.resize(scene(t).astype(np.float32), (621, 1104)) for t in (1.0, V0 + .7)]))
