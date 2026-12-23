"""MOTICLIPS 002, shot 03 THE SEAM (v4): the finger taps the tube on the beat, powder falls in puffs, and the gold runs
down the crack and fills it. Built on the still slides/03_the_seam_v4.png (the clip poured onto one spot for ever).
Points are on the still, 1024x1536; everything is drawn at 1280x1920."""
import math
import os
import cv2
import numpy as np
from skimage.graph import route_through_array
HUB = os.environ.get('HUB', os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')))
K = 1.25
SRC = cv2.imread(HUB + '/art/gold-in-the-cracks/slides/03_the_seam_v4.png')
LAND = (706, 812)
WAY = {
    'down': [LAND, (660, 848), (590, 882), (540, 912), (497, 965), (470, 1040), (460, 1082), (400, 1140), (350, 1180), (270, 1262), (197, 1303), (130, 1370), (80, 1450), (48, 1530)],
    'up': [LAND, (733, 793), (772, 782), (781, 730), (797, 692), (822, 650)],
    'right': [(772, 782), (796, 789), (822, 797)],
    'cheek': [(460, 1082), (500, 1090), (560, 1080), (620, 1073), (670, 1085), (706, 1120), (732, 1165)],
}


def clean():
    """take the finished gold and the frozen stream out of the still"""
    hsv = cv2.cvtColor(SRC, cv2.COLOR_BGR2HSV)
    g = ((hsv[..., 0] > 10) & (hsv[..., 0] < 32) & (hsv[..., 1] > 70) & (hsv[..., 2] > 42)).astype(np.uint8)
    zone = np.zeros_like(g)
    cv2.fillPoly(zone, [np.array([(655, 412), (742, 418), (775, 700), (800, 770), (800, 800), (740, 850), (590, 915), (540, 912), (540, 760), (640, 690)], np.int32)], 1)
    cv2.fillPoly(zone, [np.array([(520, 690), (690, 676), (690, 712), (520, 752)], np.int32)], 0)           # the eye's lit rim is not powder
    m = cv2.dilate(g * zone, np.ones((7, 7), np.uint8)); cv2.polylines(m, [np.array([(575, 893), (625, 866), (660, 848), (690, 828), (706, 812), (733, 793), (762, 785)], np.int32)], False, 1, 26)
    f = SRC.astype(np.float32); k = (1 - m).astype(np.float32)[..., None]
    low = cv2.GaussianBlur(f * k, (0, 0), 16) / (cv2.GaussianBlur(k, (0, 0), 16)[..., None] + 1e-4)          # the tone around it
    tex = f - cv2.GaussianBlur(f, (0, 0), 5); t = tex[935:1055, 560:760]; t = np.vstack([np.hstack([t, t[:, ::-1]]), np.hstack([t, t[:, ::-1]])[::-1]]); tex = np.tile(t, (7, 3, 1))[:f.shape[0], :f.shape[1]]                              # and the mask's own grain, from a plain patch of it
    fill = np.clip(low + tex, 0, 255)
    a = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.6)[..., None]
    out = f * (1 - a) + fill * a
    # the crack itself, empty and black, where the gold used to be
    L = np.zeros(m.shape, np.uint8); P = np.array([(566, 899), (590, 882), (625, 866), (660, 848), (690, 828), (706, 812), (733, 793), (762, 785), (775, 782)], np.int32)
    cv2.polylines(L, [P], False, 255, 7, cv2.LINE_AA); l = cv2.GaussianBlur(L, (0, 0), 1.0).astype(np.float32)[..., None] / 255
    out = out * (1 - l) + np.array([7, 7, 8], np.float32) * l
    H = np.zeros(m.shape, np.uint8); cv2.polylines(H, [P + [-1, -2]], False, 255, 1, cv2.LINE_AA)
    n = cv2.GaussianBlur(np.random.default_rng(4).random(m.shape).astype(np.float32), (0, 0), 3); h = (H / 255.0 * np.clip((n - n.mean()) / n.std() + .3, 0, 1.6))[..., None]
    return np.clip(out + h * 95, 0, 255).astype(np.uint8)


BASE = clean()


def trace(pts, img):
    """the hand-marked points snapped to the crack itself"""
    gr = cv2.GaussianBlur(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), (0, 0), 1).astype(np.float32)
    ridge = np.maximum(cv2.morphologyEx(gr, cv2.MORPH_BLACKHAT, np.ones((21, 21))), 1.4 * cv2.morphologyEx(gr, cv2.MORPH_TOPHAT, np.ones((9, 9))))
    cost = 1 / (0.04 + cv2.GaussianBlur(ridge, (0, 0), 2) / 40)
    out = []
    for a, b in zip(pts, pts[1:]):
        c = cost.copy(); far = np.ones_like(gr); cv2.line(far, a, b, 0, 34); c[far > 0] += 400
        p, _ = route_through_array(c, (min(a[1], 1535), a[0]), (min(b[1], 1535), b[0]), fully_connected=True, geometric=True)
        out += [(x, y) for y, x in p][(1 if out else 0):]
    q = np.array(out, np.float32); k = np.ones(13) / 13
    s = np.stack([np.convolve(np.pad(q[:, i], 6, 'edge'), k, 'valid') for i in (0, 1)], 1)
    return s


LINES = {n: trace(p, BASE) for n, p in WAY.items()}


def field():
    """for each pixel: distance to the seam, and when the gold gets there (path length from the landing point)"""
    H, W = 1920, 1280; best = np.full((H, W), 1e9, np.float32); when = np.zeros((H, W), np.float32); idx = np.full((H, W), 99, np.uint8)
    ln = lambda p: np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
    d = LINES['down']; sd = ln(d); u = LINES['up']; su = ln(u)
    start = {'down': 0.0, 'up': 0.0, 'right': su[np.argmin(np.hypot(*(u - WAY['right'][0]).T))], 'cheek': sd[np.argmin(np.hypot(*(d - WAY['cheek'][0]).T))]}
    pace = {'down': 1.0, 'up': 2.6, 'right': 2.6, 'cheek': 1.7}                # uphill and side cracks fill slower
    for i, (n, p) in enumerate(LINES.items()):
        s = ln(p) * pace[n] + (start[n] if n != 'right' else start[n] * pace['up'])
        P = p * K; m = np.ones((H, W), np.uint8)
        lab = np.zeros((H, W), np.int32)
        for (x, y) in np.round(P).astype(int):
            if 0 <= x < W and 0 <= y < H: m[y, x] = 0
        dist, lb = cv2.distanceTransformWithLabels(m, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
        t = np.zeros(lb.max() + 1, np.float32)
        for (x, y), v in zip(np.round(P).astype(int), s):
            if 0 <= x < W and 0 <= y < H: t[lb[y, x]] = v
        w = dist < best; best[w] = dist[w]; when[w] = t[lb][w]; idx[w] = i
    return best, when, idx


DIST, WHEN, IDX = field()
LEN = float(WHEN[IDX == 0].max())
_r = np.random.default_rng(11)


def gold_layer():
    """raised grains of gold in the crack: a rounded bead, broken by grain, lit from the upper left like the hands"""
    H, W = DIST.shape
    n1 = cv2.GaussianBlur(_r.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 1.1); n1 /= n1.std()
    n2 = cv2.GaussianBlur(_r.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 9); n2 /= n2.std()
    hw = np.choose(np.minimum(IDX, 3), [8.2, 6.0, 5.0, 5.2]).astype(np.float32) * (1 + .16 * n2)
    lx, ly = LAND[0] * K, LAND[1] * K; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    hw += 5.5 * np.exp(-(((xx - lx) / 46) ** 2 + ((yy - ly) / 34) ** 2))                         # it heaps a little where it lands
    a = np.clip((hw + .8 * n1 - DIST) / 1.6, 0, 1)
    h = np.sqrt(np.clip(1 - (DIST / (hw + 1.5)) ** 2, 0, 1)) * hw * .85 + n1 * .75
    gx, gy = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3) / 8, cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3) / 8
    nz = 1 / np.sqrt(gx ** 2 + gy ** 2 + 1); nx, ny = -gx * nz, -gy * nz
    L = np.array([-.42, -.62, .66]); dif = np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, 1)
    hv = L + [0, 0, 1]; hv = hv / np.linalg.norm(hv); sp = np.clip(nx * hv[0] + ny * hv[1] + nz * hv[2], 0, 1) ** 26
    glint = np.clip(n1 - 1.7, 0, 1.2) * .7
    c = np.array([14, 62, 118], np.float32) * (.35 + .4 * dif[..., None]) + np.array([34, 128, 196], np.float32) * dif[..., None] ** 1.3 + np.array([120, 205, 250], np.float32) * (sp + glint)[..., None] * .85
    lum = cv2.GaussianBlur(cv2.resize(BASE, (W, H)).mean(2).astype(np.float32), (0, 0), 40); shade = np.clip(.72 + lum / 90, .72, 1.15)[..., None]
    return np.clip(c * shade, 0, 255), a


GOLD, GA = gold_layer()
EDGE = cv2.GaussianBlur(_r.normal(0, 1, DIST.shape).astype(np.float32), (0, 0), 3); EDGE = EDGE / EDGE.std() * 7
PLATE = cv2.resize(BASE, (1280, 1920), interpolation=cv2.INTER_LANCZOS4); PLATE = cv2.addWeighted(PLATE, 1.25, cv2.GaussianBlur(PLATE, (0, 0), 1.3), -.25, 0)
YY, XX = np.mgrid[0:1920, 0:1280].astype(np.float32)
TIP, MOUTH = (655 * K, 300 * K), (703 * K, 400 * K)
DUR = 3.436
B = DUR / 4                                                                         # one bar: four taps
TAPS = [0.10 + i * B / 2 for i in range(8)]
N = 11000
PT = np.sort(_r.uniform(-.35, DUR, N)); PX = _r.normal(0, 1, N); PV = _r.uniform(.85, 1.15, N); PS = _r.random(N)


def tap(u):
    k = 0.0
    for t in TAPS:
        d = u - t
        if -.09 < d < 0: k = max(k, (1 + d / .09) ** 2)
        elif 0 <= d < .30: k = max(k, math.exp(-d * 13))
    return k


def flow(u):
    """how thick the fall is: it swells just after every tap"""
    return .38 + .95 * max([math.exp(-((u - t - .05) / .13) ** 2) for t in TAPS] + [0])


def front(u):
    p = min(max((u - .30) / 2.75, 0), 1); return (p ** .92) * (LEN + 60)


def pour(u):
    """the full 1280x1920 picture u seconds into the shot"""
    k = tap(u); img = PLATE
    # the finger presses the tube; both give a few pixels and spring back
    g1 = np.exp(-(((XX - TIP[0]) / 170) ** 2 + ((YY - TIP[1] + 40) / 150) ** 2)) * 9 * k
    g2 = np.exp(-(((XX - MOUTH[0] - 60) / 150) ** 2 + ((YY - MOUTH[1] + 90) / 190) ** 2)) * 4 * k
    fade = np.clip((MOUTH[1] + 60 - YY) / 60, 0, 1)
    img = cv2.remap(img, XX - (g1 * .75 + g2 * .5) * fade, YY - (g1 * .65 + g2 * .8) * fade, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    # the gold in the crack, up to the front
    f = front(u); r = np.clip((f - WHEN + EDGE) / 10, 0, 1) * GA
    sh = cv2.GaussianBlur(np.roll(r, (5, 4), (0, 1)), (0, 0), 4)[..., None]
    img *= 1 - .45 * sh * (1 - r[..., None])
    img = img * (1 - r[..., None]) + GOLD * r[..., None]
    hot = r * np.exp(-np.clip(f - WHEN, 0, None) / 42) * (f < LEN + 40)                                # fresh gold is brightest at the front
    img += hot[..., None] * np.array([70, 150, 205], np.float32) * .75
    small = cv2.resize(GOLD * r[..., None], (320, 480), interpolation=cv2.INTER_AREA)
    gl = cv2.resize(cv2.GaussianBlur(small, (0, 0), 5) * .55 + cv2.GaussianBlur(small, (0, 0), 20) * .9, (1280, 1920)); img += gl * .8
    # the fall
    x0, y0, y1 = MOUTH[0] + 2, MOUTH[1] + 12, LAND[1] * K - 4
    bx, by, bw, bh, Q = int(x0) - 170, int(y0) - 20, 340, int(y1 - y0) + 130, 3                        # drawn three times finer, then reduced
    big = np.zeros((bh * Q, bw * Q), np.float32); T = .30                                              # seconds from tube to crack
    pt = lambda x, y: (int((x - bx) * Q * 4), int((y - by) * Q * 4))
    for i in range(N):
        a = (u - PT[i]) / (T * PV[i])
        if 0 <= a <= 1 and PS[i] < flow(PT[i]) / 1.33:
            q = .25 * a + .75 * a * a; y = y0 + (y1 - y0) * q; x = x0 + PX[i] * (3.0 + 9.5 * a) + 1.5 * a
            cv2.line(big, pt(x, y - 1.5 - 6.5 * a), pt(x, y), float(.35 + .65 * PS[(i * 5) % N]), 2 + (i % 3 == 0), cv2.LINE_AA, 2)
        elif 1 < a < 2.3 and i % 6 == 0 and PS[i] < flow(PT[i]) / 1.33:                                  # a few grains bounce
            d = (a - 1) * T; x = x0 + PX[i] * 60 * d * 3.0 + PX[(i * 7) % N] * 26 * d * 3; y = y1 + 6 - 120 * d * PS[(i * 3) % N] + 900 * d * d
            cv2.circle(big, pt(x, y), 5, float(.7 * (2.3 - a) / 1.3), -1, cv2.LINE_AA, 2)
    lay = np.zeros((1920, 1280), np.float32); lay[by:by + bh, bx:bx + bw] = cv2.resize(big, (bw, bh), interpolation=cv2.INTER_AREA) * 1.5
    lay = lay + cv2.GaussianBlur(lay, (0, 0), 5) * .5
    img += lay[..., None] * np.array([62, 160, 225], np.float32)
    puff = flow(u - .3) * .16
    img += (np.exp(-(((XX - LAND[0] * K) / 62) ** 2 + ((YY - LAND[1] * K + 10) / 36) ** 2)) * puff)[..., None] * np.array([60, 150, 210], np.float32)
    return np.clip(img, 0, 255).astype(np.uint8)


def cam(u):
    """starts on the tube and the first gold, then falls back as it runs, until the whole mended cheek is in frame"""
    e = min(max(u / DUR, 0), 1); e = e * e * (3 - 2 * e)
    z = 1.42 + (1.02 - 1.42) * e; cx = (690 + (505 - 690) * e) * K + 3 * math.sin(u * 1.9); cy = (640 + (790 - 640) * e) * K + 2.5 * math.cos(u * 1.4)
    hw, hh = 540 / z, 960 / z; cx = min(max(cx, hw), 1280 - hw); cy = min(max(cy, hh), 1920 - hh)
    return np.float32([[z, 0, 540 - z * cx], [0, z, 960 - z * cy]])


def shot(u):
    return cv2.warpAffine(pour(u), cam(u), (1080, 1920), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
