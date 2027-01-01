"""THE RECALL S4-S7: 9:16 motion reel from the ten textless 2:3 masters (template v2.x, as S1 v10).

Each 1024x1536 master is scaled to 1280x1920 and lifted into 2.5D with its Depth Anything V2 map; every slide gets
its own camera (cfg), step-in re-frames on the beat grid (+0.11 zoom eased 0.28 s toward the slide's focus), type in
frame space (recall_type), and a join made for its moment (cfg 'joins'). The last 0.5 s dissolves into the
opening shot, so the last frame is frame one, which already carries its whole first sentence.

usage: python3 render_gen.py out.mp4 [t0 t1] | python3 render_gen.py --stills t1 t2 ...
Run inside the season's work folder (timeline.json, reel_cfg.json, lines.json, art/, plates/)."""
import json, math, os, subprocess, sys
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import recall_type as RT

W, H, FPS = 1080, 1920, 30
PW, PH = 1280, 1920
tl = json.load(open('timeline.json')); cfg = json.load(open('reel_cfg.json'))
S, D, TOTAL = tl['starts'], tl['durs'], tl['total']
NS = len(S)
OFF = 1 if 'cold' in cfg else 0
nc = {int(k) + OFF: tuple(v) for k, v in cfg['namecards'].items()}
_L = json.load(open('lines.json'))
if OFF:
    _L = {str(int(k) + 1): v for k, v in _L.items()}; _L['1'] = cfg['cold']['lines']
RT.setup(_L, tl, cfg['season'], cfg['nfirst'], nc, OFF)
RT.QUESTION = cfg.get('question')
if 'type' in cfg: RT.LINE_PX, RT.WEIGHT, RT.LINE_Y = cfg['type']['px'], cfg['type'].get('weight', 0), cfg['type'].get('y', RT.LINE_Y)
CAMS = ([dict(cfg['cams'][cfg['cold']['slide']], **cfg['cold'].get('cam', {}))] if OFF else []) + cfg['cams']
JOINS = ([cfg['cold']['join']] if OFF else []) + cfg['joins']
U = np.arange(W, dtype=np.float32)[None, :].repeat(H, 0); V = np.arange(H, dtype=np.float32)[:, None].repeat(W, 1)
SUB = tl.get('subcuts', [])


def ease(x):
    x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)


PL, DP = [], []
_src = ([cfg['cold']['slide']] if OFF else []) + list(range(10))
for k in _src:
    PL.append(cv2.imread(f'plates/plate{k+1:02d}.png')); DP.append(np.load(f'plates/pdepth{k+1:02d}.npy').astype(np.float16))


PATTERN = [tuple(x) for x in cfg.get('pattern', [(0.0, 0.0), (0.30, 0.9), (0.08, 0.35), (0.42, 1.0), (0.16, 0.6)])]   # v3: real changes of framing   # (extra zoom, pull toward focus)


def cam(i, t):
    """frame window for slide i at time t: centre (cx, cy) in plate px, zoom z, parallax px"""
    c = CAMS[i]
    tau = ease((t - S[i]) / D[i]) * 0.6 + 0.4 * min(max((t - S[i]) / D[i], 0), 1)
    x = c['x'][0] + (c['x'][1] - c['x'][0]) * tau
    y = c.get('y', [0, 0]); y = y[0] + (y[1] - y[0]) * tau
    z = c['z'][0] + (c['z'][1] - c['z'][0]) * tau
    foci = c.get('foci', [c.get('focus', [640, 960])])
    subs = [s for s in SUB if S[i] < s < S[i] + D[i]]
    j = sum(1 for s in subs if t >= s - 0.02)
    def shot(k):
        zk, wk = PATTERN[k % len(PATTERN)] if k else (0.0, 0.0)
        return zk * c.get('step', 1.0), wk, foci[(k - 1) % len(foci)] if k else foci[0]
    z1, w1, f1 = shot(j)
    if j:
        z0, w0, f0 = shot(j - 1); e = ease((t - subs[j - 1]) / 0.06)   # v3: a cut, not a drift
        zk = z0 + (z1 - z0) * e; wk = w0 + (w1 - w0) * e; fx = f0[0] + (f1[0] - f0[0]) * e; fy = f0[1] + (f1[1] - f0[1]) * e
    else:
        zk, wk, (fx, fy) = z1, w1, f1
    cx = PW / 2 + x; cy = PH / 2 + y
    cx = cx + (fx - cx) * wk * 0.6; cy = cy + (fy - cy) * wk * 0.6
    return cx, cy, z + zk, c.get('par', 10), tau


class Shot:
    """a Blender-rendered slide (shots/tNN.mp4): starts 0.5 s before the slide's cut, 30 fps, 1080x1920"""
    def __init__(self, path):
        self.cap = cv2.VideoCapture(path); self.n = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT)); self.last = -1; self.img = None

    def get(self, k):
        k = int(min(max(k, 0), self.n - 1))
        if k == self.last: return self.img
        if k != self.last + 1: self.cap.set(cv2.CAP_PROP_POS_FRAMES, k)
        ok, im = self.cap.read()
        if ok: self.img, self.last = im, k
        return self.img


SHOTS = {i: Shot(f'shots/t{i:02d}.mp4') for i in range(NS) if os.path.exists(f'shots/t{i:02d}.mp4')}


def move_window(moves, u):
    """the camera plan: moves = [[start s, end s, [z, cx, cy], [z, cx, cy]], ...] in 1080x1920 shot px. Inside a move the
    camera glides; between moves it cuts. Written per scene so the camera serves the line (no shared punch-in pattern)"""
    m = [x for x in moves if x[0] <= u + 1e-6]; m = m[-1] if m else moves[0]
    k = min(max((u - m[0]) / (m[1] - m[0]), 0), 1); k = 0.45 * k + 0.55 * ease(k)
    return [a + (b - a) * k for a, b in zip(m[2], m[3])]


def shot_frame(i, t, dx, dy, zmul):
    """the Blender frame, with the beat re-frames (zoom toward the slide's focus) and join offsets laid on top"""
    base = SHOTS[i].get(round((t - S[i] + 0.5) * FPS))
    c = CAMS[i]
    if 'moves' in c:
        z, cx, cy = move_window(c['moves'], t - S[i]); z *= zmul
        for p0, amt in c.get('punch', []):               # a hit you can see: in over four frames, settling after
            z *= 1 + amt * ease((t - S[i] - p0) / 0.13) * (1 - ease((t - S[i] - p0 - 0.13) / 0.6))
        hw, hh = W / 2 / z, H / 2 / z
        cx = min(max(cx, hw), W - hw); cy = min(max(cy, hh), H - hh)
        M = np.float32([[z, 0, W / 2 - z * (cx + dx / 1.2)], [0, z, H / 2 - z * (cy + dy / 1.2)]])
        return cv2.warpAffine(base, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    foci = c.get('foci', [c.get('focus', [640, 960])])
    subs = [s for s in SUB if S[i] < s < S[i] + D[i]]
    j = sum(1 for s in subs if t >= s - 0.02)
    pat = [tuple(x) for x in c['pattern']] if 'pattern' in c else PATTERN
    def shot(k):
        zk, wk = pat[k % len(pat)] if k or 'pattern' in c else (0.0, 0.0)
        f = foci[(k - 1) % len(foci)] if k else foci[0]
        return zk * c.get('step', 1.0) * 0.8, wk, (f[0] * W / PW, f[1] * H / PH)
    z1, w1, f1 = shot(j)
    if j:
        z0, w0, f0 = shot(j - 1); e = ease((t - subs[j - 1]) / 0.06)
        zk = z0 + (z1 - z0) * e; wk = w0 + (w1 - w0) * e; fx = f0[0] + (f1[0] - f0[0]) * e; fy = f0[1] + (f1[1] - f0[1]) * e
    else:
        zk, wk, (fx, fy) = z1, w1, f1
    z = (1 + zk) * zmul
    if c.get('drift'):   # opt-in slow push across the whole slide (closing shots that would otherwise sit still)
        tau = min(max((t - S[i]) / D[i], 0), 1); z *= c['z'][0] + (c['z'][1] - c['z'][0]) * tau
        fx = fx + c['x'][0] + (c['x'][1] - c['x'][0]) * tau
    pull = cfg.get('pull', 0.5)
    cx = W / 2 + (fx - W / 2) * wk * pull; cy = H / 2 + (fy - H / 2) * wk * pull
    hw, hh = W / 2 / z, H / 2 / z
    cx = min(max(cx, hw), W - hw); cy = min(max(cy, hh), H - hh)
    M = np.float32([[z, 0, W / 2 - z * (cx + dx / 1.2)], [0, z, H / 2 - z * (cy + dy / 1.2)]])
    return cv2.warpAffine(base, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def frame_of(i, t, dx=0.0, dy=0.0, zmul=1.0):
    if i in SHOTS:
        return shot_frame(i, t, dx, dy, zmul)
    cx, cy, z, par, tau = cam(i, t)
    z *= zmul
    hw, hh = W / 2 / z, H / 2 / z
    cx = min(max(cx, hw), PW - hw); cy = min(max(cy, hh), PH - hh)
    mx = cx + (U - W / 2) / z + dx; my = cy + (V - H / 2) / z + dy
    d = cv2.remap(DP[i].astype(np.float32), mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    off = (d - 0.5) * par * (tau - 0.5) * 2
    img = cv2.remap(PL[i], mx - off, my - off * 0.35, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return img


def dirblur(img, k, horiz):
    if k < 3: return img
    k = int(k) | 1
    return cv2.blur(img, (k, 1) if horiz else (1, k))


def join(i, t):
    """frame for time t near the cut into slide i (i>=1), or None"""
    kind, dur = JOINS[i - 1]
    c = S[i]; a = c - dur / 2; b = c + dur / 2
    if not (a <= t < b): return None
    u = (t - a) / dur
    if kind in ('whip_up', 'whip_down', 'whip_left', 'whip_right'):
        sgn = {'whip_up': (0, 1), 'whip_down': (0, -1), 'whip_left': (1, 0), 'whip_right': (-1, 0)}[kind]
        span = 150.0
        if u < 0.5:
            e = ease(u * 2) ** 1.6; img = frame_of(i - 1, t, -sgn[0] * e * span, -sgn[1] * e * span, zmul=1 + 0.06 * e)
        else:
            e = 1 - ease((u - 0.5) * 2) ** 0.6; img = frame_of(i, t, sgn[0] * e * span, sgn[1] * e * span, zmul=1 + 0.06 * e)
        bl = math.sin(math.pi * u) ** 1.5 * 140
        return dirblur(img, bl, sgn[0] != 0).astype(np.float32), i if u >= 0.5 else i - 1
    if kind == 'dip':
        if u < 0.5: img = frame_of(i - 1, t).astype(np.float32) * (1 - 0.92 * ease(u * 2)); return img, i - 1
        img = frame_of(i, t).astype(np.float32) * (0.08 + 0.92 * ease((u - 0.5) * 2)); return img, i
    if kind == 'flash':
        g = math.exp(-((u - 0.5) / 0.18) ** 2)
        img = (frame_of(i - 1, t) if u < 0.5 else frame_of(i, t)).astype(np.float32)
        img = img + (np.array([150, 215, 255], np.float32) - img * 0.3) * g * 0.85
        return np.clip(img, 0, 255), i if u >= 0.5 else i - 1
    if kind == 'push':          # the outgoing frame pushes through into the incoming one
        e = ease(u)
        A = frame_of(i - 1, t, zmul=1 + 0.18 * e).astype(np.float32); B = frame_of(i, t, zmul=1.12 - 0.12 * e).astype(np.float32)
        return A * (1 - e) + B * e, i if u >= 0.5 else i - 1
    if kind == 'drop':          # the frame falls: outgoing slides up out, incoming drops in from above with a jolt
        if u < 0.5:
            e = ease(u * 2) ** 2; img = frame_of(i - 1, t, 0, -e * 170)
            return dirblur(img, e * 120, False).astype(np.float32), i - 1
        e = (1 - ease((u - 0.5) * 2)); img = frame_of(i, t, 0, e * 170)
        return dirblur(img, e * 110, False).astype(np.float32), i
    if kind == 'wing':          # a crow crosses the lens: its wing carries the next scene in behind it
        e = 0.5 * u + 0.5 * ease(u); X = -900 + e * 2900; q = U * 0.94 + V * 0.34 - 330       # the wing leans as it beats
        w = V * 0.94 - U * 0.34; back = np.clip((X - q) / 760, 0, 1.3); fl = (w + 210 * back ** 2) / 150 + 0.4 * u; fr = fl % 1      # each feather sweeps back from the leading edge
        fe = 150 * (np.abs(fr - 0.5) * 2) ** 2.2 + 26 * np.sin(np.floor(fl) * 2.4)                                         # rounded tips, no two the same length
        lead = np.clip((X - q + 24 * np.sin(V / 160 + 2)) / 26, 0, 1); trail = np.clip((X - 860 + fe - q) / 14, 0, 1)
        A = frame_of(i - 1, t).astype(np.float32) if lead.min() < 1 else 0; B = frame_of(i, t, zmul=1.06 - 0.06 * ease(u)).astype(np.float32)
        body = 5 + 11 * fr ** 2 + 3.5 * np.sin(fr * 40 + back * 30) * (0.3 + fr); quill = np.exp(-((fr - 0.42) / 0.022) ** 2) * 13; edge = np.exp(-(fr / 0.05) ** 2) * 20 * np.clip(back * 1.6, 0, 1)
        C = cv2.GaussianBlur((body + quill).astype(np.float32), (0, 0), 2.0)[..., None] * np.array([0.72, 0.92, 1.12], np.float32) + cv2.GaussianBlur(edge.astype(np.float32), (0, 0), 1.6)[..., None] * np.array([0.5, 1.3, 2.4], np.float32)
        img = A * (1 - lead[..., None]) + C * lead[..., None]; img = img * (1 - trail[..., None]) + B * trail[..., None]
        return img, i if u >= 0.55 else i - 1
    if kind == 'dawn':          # out of the den: first light opens from its mouth
        R = ease(u) ** 1.3 * 1500; r = np.hypot((U - W * 0.62) * 1.15, V - H * 0.36); m = np.clip((R - r) / (60 + 240 * u), 0, 1)[..., None]
        A = frame_of(i - 1, t, zmul=1 + 0.10 * ease(u)).astype(np.float32) * (1 - 0.45 * ease(u)); B = frame_of(i, t, zmul=1.08 - 0.08 * ease(u)).astype(np.float32)
        rim = np.exp(-((r - R) / (50 + 110 * u)) ** 2)[..., None] * math.sin(math.pi * u) * np.array([26, 66, 105], np.float32)
        return np.clip(A * (1 - m) + B * m + rim, 0, 255), i if u >= 0.5 else i - 1
    if kind == 'jaws':          # the crocodile's own cut: teeth close over the lens, and open on the next scene
        shut = 0.46; k = ease(u / shut) ** 1.7 if u < shut else (1 if u < shut + 0.1 else 1 - ease((u - shut - 0.1) / (0.9 - shut)) ** 0.8)
        A = (frame_of(i - 1, t, zmul=1 + 0.10 * k) if u < shut + 0.05 else frame_of(i, t, zmul=1 + 0.10 * k)).astype(np.float32); lay = np.zeros((H, W), np.float32); tone = np.zeros((H, W, 3), np.float32)
        for up in (1, 0):
            w = 168; off = 0 if up else w / 2; reach = (H * 0.5 + 40) * k - 260 * (1 - k); gumline = reach + 34 * np.sin(U / 190 + up * 2) + 14 * np.sin(U / 61)
            d = V if up else H - 1 - V; x = U + 22 * np.sin(up + 1) - off; c = np.floor(x / w)
            for dc in (-1, 0, 1):                                    # curved fangs, each its own length and lean, the big ones paired as a crocodile's are
                cc = c + dc; ln = 150 + 120 * (np.sin(cc * 2.1 + up * 1.7) > 0.25) + 46 * np.sin(cc * 5.1); q = np.clip((d - gumline + 26) / ln, 0, 1.2); lean = 26 * np.sin(cc * 3.3 + up) * q ** 2
                e = (x - (cc + 0.5) * w - lean) / (54 * np.clip(1 - q, 0, 1) ** 0.62 + 1e-3); m = np.clip((1 - np.abs(e)) * 54 * np.clip(1 - q, 0.02, 1) ** 0.62 / 2.2, 0, 1) * (q < 1)
                body = np.clip(1 - e * e, 0, 1) ** 0.5; spec = np.exp(-((e + 0.32) / 0.16) ** 2) * (0.35 + 0.65 * q); col = np.array([26, 66, 104], np.float32) * (body * (0.25 + 0.75 * q))[..., None] + np.array([70, 128, 168], np.float32) * (spec * 0.75)[..., None]
                tone = tone * (1 - m[..., None]) + col * m[..., None]; lay = np.maximum(lay, m)
            gum = np.clip((gumline - d) / 5, 0, 1); wet = np.exp(-((gumline - d - 16) / 11) ** 2) * (0.5 + 0.5 * np.sin(U / 37 + up)) ** 3
            tone = tone * (1 - gum[..., None]) + (np.array([4, 6, 9], np.float32) + np.array([20, 40, 62], np.float32) * wet[..., None]) * gum[..., None]; lay = np.maximum(lay, gum)
        tone = tone * (1 - 0.95 * k ** 8); bl = int(46 * np.sin(np.pi * min(u / shut, 1)) if u < shut else 0) | 1
        if bl > 3: tone = cv2.blur(tone, (1, bl)); lay = cv2.blur(lay, (1, bl))
        return A * (1 - lay[..., None]) + tone, i if u >= shut + 0.05 else i - 1
    if kind == 'cut':           # a hard cut on the beat, for an eyeline or a match of the same face
        return (frame_of(i - 1, t) if u < 0.5 else frame_of(i, t, zmul=1 + 0.05 * (1 - ease((u - 0.5) * 2)))).astype(np.float32), i if u >= 0.5 else i - 1
    if kind == 'horizon':       # the den goes dark, then first light runs along the horizon and opens
        y0 = cfg.get('horizon_y', 690)
        if u < 0.42: return frame_of(i - 1, t, zmul=1 + 0.04 * u).astype(np.float32) * (1 - ease(u / 0.42)), i - 1
        v = (u - 0.42) / 0.58; wd = 40 + 1300 * ease(v * 2.2); slit = 6 + 1500 * ease((v - 0.12) / 0.88) ** 1.6; m = np.clip((wd - np.abs(U - W / 2)) / 160, 0, 1) * np.clip((slit - np.abs(V - y0)) / (20 + 260 * v), 0, 1)
        glow = np.exp(-((V - y0) / (5 + 26 * v)) ** 2) * np.clip((wd - np.abs(U - W / 2)) / 200, 0, 1) * (1 - ease(v)) ** 1.2
        return np.clip(frame_of(i, t).astype(np.float32) * m[..., None] + glow[..., None] * np.array([40, 110, 175], np.float32), 0, 255), i if v > 0.25 else i - 1
    if kind == 'iris':
        r = np.hypot(U - W / 2, V - H * 0.42)
        if u < 0.5:
            R = (1 - ease(u * 2)) * 1300; m = np.clip((R - r) / 30, 0, 1)
            return frame_of(i - 1, t).astype(np.float32) * m[..., None], i - 1
        R = ease((u - 0.5) * 2) * 1300; m = np.clip((R - r) / 30, 0, 1)
        return frame_of(i, t).astype(np.float32) * m[..., None], i
    if kind == 'ripple':        # water: the outgoing frame wobbles and dissolves into the incoming one
        e = ease(u); amp = math.sin(math.pi * u) * 14
        A = frame_of(i - 1, t).astype(np.float32); B = frame_of(i, t).astype(np.float32)
        mix = A * (1 - e) + B * e
        mx = U + amp * np.sin(V / 38 + t * 9); my = V + amp * 0.6 * np.sin(U / 44 + t * 7)
        return cv2.remap(mix, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT), i if u >= 0.5 else i - 1
    return None


def slide_at(t):
    for i in range(NS - 1, -1, -1):
        if t >= S[i]: return i
    return 0


LOOP = cfg.get('loop_dissolve', 0.5)      # LOOPING.md: no fade to black; the close dissolves into the opening shot


def render_t(t):
    """the last LOOP seconds dissolve into the seconds before frame one, so the last frame is the first frame"""
    img = render_core(t)
    if t > TOTAL - LOOP:
        a = ease((t - (TOTAL - LOOP)) / (LOOP - 0.13)); img = img * (1 - a) ** 1.7 + render_core(t - TOTAL, 0.0) * a      # the opening line stays off until frame one
    return np.clip(img, 0, 255).astype(np.uint8)


def render_core(t, type_a=1.0):
    out = None
    for i in range(1, NS):
        r = join(i, t)
        if r is not None: out = r; break
    if out is None:
        i = slide_at(t); img = frame_of(i, t).astype(np.float32); out = (img, i)
    img, i = out
    # type: the outgoing slide's line fades as its join begins
    fade = 1.0
    if i + 1 < NS:
        kind, dur = JOINS[i]
        fade = (1 - ease((t - (S[i + 1] - dur / 2 - 0.15)) / 0.2))
    elif LOOP: type_a = type_a * (1 - min(max((t - (TOTAL - LOOP - 0.30)) / 0.30, 0), 1))      # the closing line clears evenly before the dissolve; the header and the dark stay
    img = RT.type_layer(img, i, t, fade, line=type_a)
    # grain and vignette, the house finish
    vg = cfg.get('vignette', 0.22)
    r = ((U - W / 2) / (W / 2)) ** 2 + ((V - H / 2) / (H / 2)) ** 2
    img = img * (1 - vg * np.clip(r - 0.35, 0, 1))[..., None]
    return np.clip(img, 0, 255)


if __name__ == '__main__':
    if sys.argv[1] == '--stills':
        ts = [float(x) for x in sys.argv[2:]]
        ims = [cv2.resize(render_t(t), (270, 480), interpolation=cv2.INTER_AREA) for t in ts]
        rows = [np.hstack(ims[k:k + 6] + [np.zeros_like(ims[0])] * (6 - len(ims[k:k + 6]))) for k in range(0, len(ims), 6)]
        cv2.imwrite('stills.jpg', np.vstack(rows)); print('stills.jpg'); sys.exit()
    out = sys.argv[1]
    t0, t1 = (float(sys.argv[2]), float(sys.argv[3])) if len(sys.argv) > 3 else (0, TOTAL)
    n0, n1 = int(round(t0 * FPS)), int(round(t1 * FPS))
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709',
                          '-color_trc', 'bt709', '-colorspace', 'bt709', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    for n in range(n0, n1):
        p.stdin.write(render_t(n / FPS)[:, :, ::-1].tobytes())
        if n % 150 == 0: print(f'{n / FPS:.1f}s', flush=True)
    p.stdin.close(); p.wait(); print('done', out)
