"""One arrow in every shot (v7, Dec 22, 2026). Gemini cleared the painted arrows and strings from each picture
(pose/clean_*.png); the arrow is one Blender model (arrow.py) rendered at each shot's angle (reel/arrow/*.png).
Points are on the 1280x1920 pictures (HOLD is 1329 wide). It is nocked between his first and second fingers."""
import json
import os
import cv2
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
HUB = os.environ.get('HUB', os.path.abspath(os.path.join(HERE, '../../..')))
POSE = HUB + '/art/pulled-back/pose/'
AR = {n: (cv2.imread(f'{HERE}/arrow/{n}.png', -1).astype(np.float32), json.load(open(f'{HERE}/arrow/{n}.json'))) for n in ('side', 'hold', 'aim', 'mark')}


_s = AR['side'][0]; _h = _s[:, 2440:, :3]; _g = _h.mean(2, keepdims=True); _sat = _h.max(2, keepdims=True) - _h.min(2, keepdims=True)
_h[:] = np.where(_h[..., :1] > _h[..., 2:3], _g * np.array([.98, 1.0, 1.02], np.float32), _h)               # the head: steel grey, not sky blue


def plate(clean, old, force=()):
    """the sharper original, with the cleared picture only where something was removed"""
    o = cv2.imread(POSE + old + '.png'); o = cv2.resize(o, (round(o.shape[1] * 1920 / o.shape[0]), 1920), interpolation=cv2.INTER_LANCZOS4)
    c = cv2.imread(POSE + clean + '.png'); b = cv2.GaussianBlur(c, (0, 0), 1.4); c = cv2.addWeighted(c, 1.6, b, -0.6, 0)
    d = cv2.GaussianBlur(cv2.absdiff(cv2.GaussianBlur(o, (0, 0), 2), cv2.GaussianBlur(c, (0, 0), 2)).max(2).astype(np.float32), (0, 0), 1.5)
    m = cv2.morphologyEx((d > 11).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3)))
    for q in force: cv2.fillPoly(m, [np.array(q, np.int32)], 1)               # where thin remains of the old string or arrow would slip under the threshold
    m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25)))
    m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 5)[..., None]
    return np.clip(o * (1 - m) + c * m, 0, 255).astype(np.uint8), m[..., 0]


def lay(name, size, nock, end, key='tip'):
    """the arrow as premultiplied BGR and alpha on a (w, h) canvas, nock and end (its tip or its rest on the bow) pinned"""
    im, p = AR[name]; a = im[..., 3:] / 255; pre = np.dstack([im[..., :3] * a, a * 255])
    s0, s1 = np.array(p['nock']), np.array(p[key]); d0, d1 = np.array(nock, float), np.array(end, float)
    v, w = s1 - s0, d1 - d0; k = np.hypot(*w) / np.hypot(*v); t = np.arctan2(w[1], w[0]) - np.arctan2(v[1], v[0])
    A = k * np.array([[np.cos(t), -np.sin(t)], [np.sin(t), np.cos(t)]]); M = np.hstack([A, (d0 - A @ s0)[:, None]])
    if k < .8:                                                             # soften first so thin parts do not alias
        pre = cv2.GaussianBlur(pre, (0, 0), .42 / k)
    o = cv2.warpAffine(pre, M, size, flags=cv2.INTER_LINEAR)
    return o[..., :3], o[..., 3] / 255


def over(img, pre, al, gain=1.0, keep=None, shadow=0.0, off=(3, 9)):
    """keep: 0..1 mask of what stays in front of the arrow; shadow: soft contact shadow under it"""
    if keep is not None: pre, al = pre * (1 - keep[..., None]), al * (1 - keep)
    f = img.astype(np.float32)
    if shadow:
        s = cv2.GaussianBlur(cv2.warpAffine(al, np.float32([[1, 0, off[0]], [0, 1, off[1]]]), al.shape[::-1]), (0, 0), 5)
        if keep is not None: s = s * (1 - keep)
        f *= 1 - shadow * s[..., None]
    return np.clip(f * (1 - al[..., None]) + pre * gain, 0, 255).astype(np.uint8)


def line_mask(shape, pts, th):
    S = 4; m = np.zeros((shape[0], shape[1]), np.float32)
    P = np.array(pts, float); x0, y0 = np.floor(P.min(0) - th - 6).astype(int); x1, y1 = np.ceil(P.max(0) + th + 6).astype(int)
    c = np.zeros(((y1 - y0) * S, (x1 - x0) * S), np.uint8)
    cv2.polylines(c, [np.round((P - [x0, y0]) * S).astype(np.int32)], False, 255, max(1, round(th * S)), cv2.LINE_AA)
    c = cv2.resize(c, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(shape[1], x1), min(shape[0], y1)
    m[Y0:Y1, X0:X1] = c[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]
    return m


def string(img, pts, th, dark=(16, 17, 20), lit=(120, 150, 172), k=.55, keep=None, shadow=0.0, soft=0.0, op=.96):
    P = np.array(pts, float); core = line_mask(img.shape, P, th); hi = line_mask(img.shape, P + [th * .26, 0], max(.8, th * .28))
    if soft: core, hi = cv2.GaussianBlur(core, (0, 0), soft), cv2.GaussianBlur(hi, (0, 0), soft)
    f = img.astype(np.float32)
    if shadow: f *= 1 - shadow * cv2.GaussianBlur(line_mask(img.shape, P + [-th * 1.4, th], th * 1.6), (0, 0), th * .7)[..., None]
    if keep is not None: core, hi = core * (1 - keep), hi * (1 - keep)
    f = f * (1 - op * core[..., None]) + np.array(dark, np.float32) * op * core[..., None]
    f = f * (1 - k * hi[..., None]) + np.array(lit, np.float32) * k * hi[..., None]
    return np.clip(f, 0, 255).astype(np.uint8)


def poly(shape, pts, soft=1.0):
    m = np.zeros(shape[:2], np.float32); cv2.fillPoly(m, [np.array(pts, np.int32)], 1.0, cv2.LINE_AA)
    return cv2.GaussianBlur(m, (0, 0), soft)


# ---------- 01 PULL: right-handed, chest to us, so the arrow lies on the far side of the bow ----------
N1, T1, TOP1, BOT1 = (563.0, 729.0), (1186.0, 673.0), (803.0, 178.0), (941.0, 1268.0)


def pull():
    c, m = plate('clean_01', 'pick_01_pull_v5', [[(780, 165), (812, 165), (640, 600), (600, 690), (560, 690), (570, 640)], [(600, 660), (1279, 655), (1279, 730), (1130, 700), (1040, 690), (600, 725)], [(530, 730), (600, 730), (975, 1270), (930, 1300)]])
    grip = poly(c.shape, [(500, 697), (566, 697), (577, 703), (580, 712), (579, 724), (574, 729), (580, 735), (580, 750), (576, 757), (577, 766), (570, 778), (500, 778)], .8)
    front = np.maximum(poly(c.shape, [(1066, 560), (1111, 560), (1112, 690), (1140, 690), (1142, 775), (1066, 790), (1044, 745), (1046, 703), (1067, 688)]),
                       grip)
    d = string(c, [N1, BOT1], 4.2, k=.75, shadow=.35, keep=grip)
    pre, al = lay('side', (1280, 1920), (N1[0] - 4, N1[1]), T1)
    d = over(d, pre, al, .74, front, .38)
    d = string(d, [TOP1, N1], 4.2, k=.5, shadow=.35, keep=grip)
    return c, d


# ---------- 02 HOLD ----------
def hold():
    c, _ = plate('clean_02', 'pick_02_hold_v2', [[(-60, -60), (1400, -60), (1400, 1980), (-60, 1980)]])
    N = (577.0, 1131.0)
    fingers = poly(c.shape, [(500, 1016), (556, 1018), (588, 1030), (612, 1046), (630, 1068), (640, 1096), (637, 1122), (622, 1131), (634, 1146), (633, 1190), (618, 1222), (616, 1262), (606, 1300), (540, 1300)], 1.4)
    d = string(c, [N, (1150, 1960)], 8.5, k=.7, lit=(130, 170, 196), shadow=.4, keep=fingers)
    pre, al = lay('hold', (c.shape[1], 1920), (N[0], N[1]), (N[0] + 1950, N[1] + 128))
    d = over(d, pre, al, np.array([1.24, 1.32, 1.38], np.float32), fingers, .5, (4, 22))
    return string(d, [(1048, -40), N], 8.5, k=.75, lit=(120, 190, 226), shadow=.45, keep=fingers)


# ---------- 03 AIM (turned: seen from behind, the arrow is on our side of the bow) ----------
def aim():
    c, _ = plate('clean_03', 'pick_03_aim_v4')
    # the disc comes up 34 px so the arrow, the bow and the mark share one line
    hand = poly(c.shape, [(838, 480), (897, 480), (893, 672), (925, 676), (948, 712), (952, 770), (936, 806), (926, 850), (926, 1000), (560, 1000), (560, 800), (770, 740), (838, 676)], 2.2)
    bg = cv2.inpaint(c, (cv2.dilate(hand, np.ones((9, 9))) > .05).astype(np.uint8), 7, cv2.INPAINT_TELEA)
    yy, xx = np.mgrid[0:1920, 0:1280].astype(np.float32)
    mir = cv2.remap(c, 2 * 995 - xx, yy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)     # the disc is symmetric: its hidden side is its other side
    r = np.hypot(xx - 995, yy - 717); q = (np.clip((116 - r) / 5, 0, 1) * cv2.GaussianBlur((cv2.dilate(hand, np.ones((9, 9))) > .05).astype(np.float32), (0, 0), 1.5))[..., None]
    bg = np.clip(bg * (1 - q) + mir * q, 0, 255).astype(np.uint8)
    g = 34 * np.exp(-(((xx - 995) / 190) ** 4 + ((yy - 700) / 190) ** 4))
    mv = cv2.remap(bg, xx, yy + g, cv2.INTER_CUBIC); k = hand[..., None]
    c = np.clip(mv * (1 - k) + c * k, 0, 255).astype(np.uint8)
    N = (366.0, 790.0)
    fingers = poly(c.shape, [(340, 755), (372, 762), (377, 776), (374, 787), (369, 790), (375, 795), (378, 810), (372, 822), (340, 822)], 1.0)
    d = string(c, [N, (774, 1392)], 5, k=.8, lit=(120, 140, 150), shadow=.4, keep=fingers)
    pre, al = lay('aim', (1280, 1920), (N[0] - 4, N[1]), (962, 684))
    d = over(d, pre, al, .82, fingers, 0)
    return string(d, [(541, 176), N], 5, k=.75, lit=(110, 128, 138), keep=fingers)


# ---------- 05 THE MARK (turned) ----------
def mark():
    c, _ = plate('clean_05', 'pick_05_mark_v2', [[(230, 600), (600, 610), (960, 790), (960, 870), (600, 800), (230, 790)]])
    H = np.array([938.0, 834.0]); N = np.array([318.0, 688.0]); d0 = (H - N) / np.hypot(*(H - N))
    pre, al = lay('mark', (1280, 1920), N, H + d0 * 46)                       # the head is in the stone
    yy, xx = np.mgrid[0:1920, 0:1280].astype(np.float32); s = (xx - H[0]) * d0[0] + (yy - H[1]) * d0[1]
    inside = np.clip((s + 3) / 5, 0, 1)
    near = np.exp(-np.clip(-s, 0, None) / 120)[..., None]                      # the strike's light climbing the shaft
    pre = pre * (1 + near * np.array([.25, .75, 1.2], np.float32))
    o = over(c, pre, al, .95, inside, 0).astype(np.float32)
    r = np.hypot(xx - H[0], yy - H[1]); o += np.exp(-(r / 26) ** 2)[..., None] * np.array([70, 170, 235], np.float32) * .55
    return np.clip(o, 0, 255).astype(np.uint8)


# ---------- 04 RELEASE: the moving clip, plate point (x, y) at (1.01x + ox + dx, 1.01y - 6.4) ----------
FRONT1 = [(1066, 560), (1111, 560), (1112, 690), (1140, 690), (1142, 775), (1066, 790), (1044, 745), (1046, 703), (1067, 688)]


def clip_draw(frames, loose, ox):
    """the true draw in every frame before the release; the old arrow and string cleared just after it"""
    c, d = cv2.imread(POSE + 'pick_01_clean_v6.png'), cv2.imread(POSE + 'pick_01_pull_v6.png')
    m = np.zeros((1920, 1280), np.uint8); P = lambda q: np.array(q, np.int32)
    head = [(405, 505), (560, 490), (640, 560), (690, 640), (690, 760), (640, 780), (600, 815), (400, 825), (395, 700)]
    up, low = [(770, 160), (825, 160), (650, 640), (560, 700), (560, 640)], [(520, 720), (610, 720), (985, 1255), (925, 1300), (820, 1160), (530, 838)]
    band = [(600, 645), (1279, 640), (1279, 730), (1130, 705), (1040, 700), (760, 740), (600, 780)]
    soft = lambda ps: cv2.GaussianBlur(cv2.fillPoly(np.zeros_like(m), [P(p) for p in ps], 255), (0, 0), 7).astype(np.float32) / 255
    M = lambda dx: np.float32([[1.01, 0, ox + dx], [0, 1.01, -6.4]]); wh = (1080, 1920)
    full = np.zeros((1920, 1280), np.float32)
    for p in (head, up, low, band): full = np.maximum(full, soft([p]))
    band2 = soft([[(640, 640), (1030, 640), (1030, 700), (640, 728)]])                                          # the painted arrow
    aft = [np.maximum(np.maximum(soft([[(640, 640), (1279, 636), (1279, 730), (1130, 700), (1040, 692), (640, 728)]]), soft([[(770, 185), (800, 200), (665, 610), (622, 645), (618, 600)]])), soft([[(590, 780), (640, 780), (960, 1225), (925, 1275), (820, 1160), (560, 860), (560, 815)]])), band2]
    for i in range(min(len(frames), loose + 2)):
        dx = -2.0 * min(1.0, i / 14); src, mk = (d, full) if i < loose else (c, aft[i - loose])
        s = cv2.warpAffine(src, M(dx), wh).astype(np.float32); a = cv2.warpAffine(mk, M(dx), wh)
        ring = (a > .05) & (a < .4); gain = (frames[i][ring].mean(0) + 1) / (s[ring].mean(0) + 1)
        a = a[..., None]; frames[i] = np.clip(frames[i] * (1 - a) + np.clip(s * np.clip(gain, .8, 1.25), 0, 255) * a, 0, 255).astype(np.uint8)
    return frames


_c = {}


# where the string leaves the limbs in the clip as the bow springs forward: frame, top (x, y), bottom (x, y)
TIPS = np.array([(32, 662, 170, 808, 1282), (33, 690, 192, 838, 1292), (34, 709, 215, 843, 1300), (35, 714, 215, 845, 1302), (36, 723, 215, 847, 1303),
                 (38, 743, 215, 855, 1303), (41, 765, 215, 860, 1305), (45, 783, 215, 843, 1310)], float)


def let_go(img, d, ox, tc):
    """d seconds after the release: the string snaps straight and shivers, the whole arrow leaves"""
    q = lambda p: (1.01 * p[0] + ox - 2, 1.01 * p[1] - 6.4)
    if 'front' not in _c: _c['front'] = cv2.warpAffine(poly((1920, 1280), FRONT1), np.float32([[1.01, 0, ox - 2], [0, 1.01, -6.4]]), (1080, 1920))
    e = [np.interp(tc, TIPS[:, 0], TIPS[:, i]) for i in range(1, 5)]; a, b = np.array(e[:2]), np.array(e[2:]); u = np.linspace(0, 1, 60)[:, None]
    base = a + (b - a) * u
    for ph, op in ((0, .8),):
        amp = 30 * np.exp(-d * 9) * np.cos(2 * np.pi * (d * 13 + ph))
        img = string(img, base + np.hstack([np.sin(np.pi * u) * amp, 0 * u]), 3.6, k=.5 * op, op=op, soft=1.1 if d < .2 else .4)
    go = (d + 1 / 45) * 9000
    if go < 1400:
        n, t = np.array(q(N1)), np.array(q(T1)); v = (t - n) / np.hypot(*(t - n))
        pre, al = lay('side', (1080, 1920), n + v * go, t + v * go)
        L = 150; K = np.zeros((L * 2 + 1,) * 2, np.float32)
        cv2.line(K, (L, L), (int(L - v[0] * L), int(L - v[1] * L)), 1, 1, cv2.LINE_AA); K /= K.sum()       # its own motion blur
        pre, al = .12 * pre + .88 * cv2.filter2D(pre, -1, K), .12 * al + .88 * cv2.filter2D(al, -1, K)
        img = over(img, pre, al, 1.0, _c['front'])
    return img


def in_flight(img, cx, cy, phase, flex, tilt, smear, length=960):
    """side on across the chasm, flying left to right"""
    if 'fly' not in _c: _c['fly'] = lay('side', (1400, 320), (220, 160), (220 + length, 160))
    pre, al = _c['fly']; h, w = al.shape
    xs, ys = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); z = (xs - 220) / length
    o = (flex * np.sin(2 * np.pi * z * .95 + .4) * np.sin(phase) + (z - .5) * length * tilt).astype(np.float32)
    pre, al = cv2.remap(pre, xs, ys - o, cv2.INTER_LINEAR), cv2.remap(al, xs, ys - o, cv2.INTER_LINEAR)
    K = np.zeros((1, 2 * smear + 1), np.float32); K[0, smear:] = 1 / (smear + 1)
    tp, ta = cv2.filter2D(pre, -1, K), cv2.filter2D(al, -1, K)                          # the trail lies behind it, to the left
    pre, al = pre + tp * (1 - al[..., None]) * .7, al + ta * (1 - al) * .7
    M = np.float32([[1, 0, cx - 220 - length / 2], [0, 1, cy - 160]])
    return over(img, cv2.warpAffine(pre, M, img.shape[1::-1]), cv2.warpAffine(al, M, img.shape[1::-1]), 1.05)


if __name__ == '__main__':
    a, b = pull(); cv2.imwrite(POSE + 'pick_01_clean_v6.png', a); cv2.imwrite(POSE + 'pick_01_pull_v6.png', b)
    cv2.imwrite(POSE + 'pick_02_hold_v3.png', hold()); cv2.imwrite(POSE + 'pick_03_aim_v5.png', aim()); cv2.imwrite(POSE + 'pick_05_mark_v3.png', mark())
