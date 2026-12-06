"""THE ASCENT: 9:16 motion reel from the five approved 4:5 slides (no image or video generation).

Each slide is lifted into 2.5D with its Depth Anything V2 depth map and given its own camera and motion,
cut on the music's hits (Iron Center, a bar of 8 beats per slide), voiced by the house narrator, joined by
transitions that carry the story upward, and closed on the official emblem, dissolving into the opening frame.

The lines are set in the art itself, so there are no caption overlays; the text area of every slide is kept
rigid (flattened depth) and inside the frame for as long as its line is on screen.

usage: python3 render.py out.mp4 [from_s] [to_s]
"""
import subprocess, sys, math, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
BEAT = 5.215 / 8                  # Iron Center: a hit every 8 beats from 10.54 s
SL = 6 * BEAT                     # v3: 6 beats (3.91 s) per slide; the bed is edited so each slide still opens on a hit
END = 3 * BEAT                    # end card, lands on the hit at 36.62 s
TOTAL = 5 * SL + END              # ~28.0 s
K = 1.0                           # slide scale into the plate (native)
PW, PH = 1242, 2208               # v3: the 9:16 plate plus ~7.5% of extra world on every side, so the camera can travel
LEFT = (PW - 1080) // 2           # where the 1080x1920 frame-sized plate sits inside the margin plate
TOP = (PH - 1920) // 2 + 285      # the slide's top row inside the margin plate
ASSETS = sys.argv[4] if len(sys.argv) > 4 else '/home/claude/ndch-dreamforge-engine/assets'
GOLD = np.array([79, 169, 214], np.float32)       # BGR
EMBER = np.array([40, 70, 220], np.float32)       # BGR, crimson-orange
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)

# text boxes in slide pixels (x0, y0, x1, y1), kept rigid
TEXT = [(70, 95, 690, 345), (70, 95, 820, 280), (60, 95, 580, 280), (60, 95, 760, 330), (60, 85, 580, 280)]
# camera per slide: (cx0, cy0, z0) -> (cx1, cy1, z1) in plate coords; parallax amplitude (x, y)
C0X, C0Y = PW / 2, PH / 2
CAM = [((C0X, C0Y + 10, 1.04), (C0X + 10, C0Y - 30, 1.11), (0, 0)),   # CARRY: a slow push-in on the real shot (the clip carries the motion)
       ((C0X - 20, C0Y + 40, 0.93), (C0X - 30, C0Y + 10, 1.07), (0, 16)),                  # PRESSURE: the press closes in on the core
       ((C0X, C0Y, 1.0), (C0X, C0Y - 8, 1.008), (0, 0)),     # FIRE: the real shot carries it (the pull, the pour); the line sits at the left edge, so the camera stays put
       ((C0X + 250, C0Y - 250, 1.60), (C0X - 20, C0Y + 20, 0.95), (26, 18)),     # SUMMIT: pull back from the climber to the whole range
       ((C0X, C0Y, 1.0), (C0X + 3, C0Y - 12, 1.01), (0, 0))]    # CROWN: the real shot carries it; the line and the arch sit at the left edge, so the camera stays put
VO_AT = [0.30, 0.45, 0.45, 0.90, 0.45]   # VO start inside each slide
VO_LEN = [2.74, 2.79, 1.95, 2.55, 2.65]


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


NOTEXT = set()
LIFT = {2: 0, 4: 0}     # CROWN: the line is cleaned out of the clip and set back on top, rigid, where it was
FULLVID = {0, 2, 4}    # CARRY (remade slide, no line): the whole frame is the clip, a real shot, not a still with a moving patch
PLATE_SRC = {0: 'carry_v2_916.png', 2: 'plate03_916.png', 4: 'plate05_916.png'}   # CARRY: the line sat right on top of the stone, so the moving stone looked squeezed under it; lift it


def lift_line(E, i):
    """move the set line up by LIFT[i] slide px: clean the old place (inpaint), set the same letters higher.
    returns the new plate, the old letters' mask (frame coords, for cleaning the clip) and the letter layer"""
    x0, y0, x1, y1 = TEXT[i]; pad = 10
    ys, xs = slice(TOP + y0 - pad, TOP + y1 + pad), slice(LEFT + x0 - pad, LEFT + x1 + pad)
    R = np.clip(E[ys, xs], 0, 255).astype(np.uint8)
    hsv = cv2.cvtColor(R, cv2.COLOR_BGR2HSV)
    core = ((hsv[..., 2] > 120) & (hsv[..., 1] < 70)).astype(np.uint8)
    n, lab, stt, cen = cv2.connectedComponentsWithStats(core)
    for k in range(1, n):                                           # the stone's pale glints are not letters
        if i == 0 and cen[k][0] > 415 and cen[k][1] > 150: core[lab == k] = 0
    hole = cv2.dilate(core, np.ones((7, 7), np.uint8))
    full = np.zeros(E.shape[:2], np.uint8); full[ys, xs] = hole
    clean = cv2.inpaint(np.clip(E, 0, 255).astype(np.uint8), full, 5, cv2.INPAINT_TELEA).astype(np.float32)
    Lt = float(np.median(hsv[..., 2][core > 0 & (hsv[..., 2] > 200)])) if (hsv[..., 2] > 200).any() else 235.0
    col = np.median(R[(core > 0) & (hsv[..., 2] > 200)].reshape(-1, 3), 0).astype(np.float32)
    Lbg = cv2.cvtColor(np.clip(clean[ys, xs], 0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV)[..., 2].astype(np.float32)
    a = np.clip((hsv[..., 2].astype(np.float32) - Lbg) / np.maximum(Lt - Lbg, 30), 0, 1) * (hole > 0)
    out = clean.copy(); d = LIFT[i]; CLEAN[i] = clean
    if i in NOTEXT: a = a * 0                                       # no line on this slide: the action carries it
    ys2 = slice(ys.start - d, ys.stop - d)
    out[ys2, xs] = out[ys2, xs] * (1 - a[..., None]) + col * a[..., None]
    box = np.zeros(E.shape[:2], np.float32); box[TOP + y0 - 70:TOP + y1 + 90, LEFT + x0 - 40:LEFT + x1 + 120] = 1
    fmask = box[TOP - 285:TOP - 285 + 1920, LEFT:LEFT + 1080]   # wide: the clip's letters wander
    return out, fmask, (ys2, xs, a, col)


def emblem_onto(E, i, off=(0, 0)):
    """the official emblem, set into the stone like the other slides (slide px box EMBLEM[i], moved by off px)"""
    x0, y0, x1, y1 = EMBLEM[i]; dx, dy = int(round(off[0])), int(round(off[1])); x0 += dx; x1 += dx; y0 += dy; y1 += dy
    em = cv2.imread(EMBLEM_PNG, cv2.IMREAD_UNCHANGED); em = cv2.resize(em, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)
    a = em[..., 3:4].astype(np.float32) / 255 * 0.92
    ys, xs = slice(TOP + y0, TOP + y1), slice(LEFT + x0, LEFT + x1)
    E[ys, xs] = E[ys, xs] * (1 - a) + em[..., :3].astype(np.float32) * a
    return E


def plate(i):
    if i in FULLVID:
        F = cv2.imread(PLATE_SRC[i]).astype(np.float32)                 # 1080x1920 frame; the margin is never seen
        E = cv2.copyMakeBorder(F, TOP - 285, PH - (TOP - 285) - 1920, LEFT, PW - LEFT - 1080, cv2.BORDER_REFLECT)
        if i in LIFT:
            E, _oldtext, _layer = lift_line(E, i); LAYER[i] = (_oldtext, _layer)
        if i == 0: E = emblem_onto(E, i)        # plates 03/05 already carry their emblem; the clip's is tracked          # plate05 already carries its emblem; the clip one is tracked
        hsv = cv2.cvtColor(np.clip(E, 0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32)
        gold = ((hsv[..., 0] > 8) & (hsv[..., 0] < 30) & (hsv[..., 1] > 70) & (hsv[..., 2] > 90)).astype(np.float32)
        return dict(E=E, D=np.full(E.shape[:2], 0.45, np.float32), gold=cv2.GaussianBlur(gold, (0, 0), 1.5))
    E = cv2.imread(f'plate0{i + 1}.png').astype(np.float32)
    if i in LIFT:
        E, _oldtext, _layer = lift_line(E, i); LAYER[i] = (_oldtext, _layer)
    bl = cv2.GaussianBlur(E, (0, 0), 1.0); E = np.clip(E + 0.25 * (E - bl), 0, 255)
    D = np.load(f'pdepth0{i + 1}.npy')
    x0, y0, x1, y1 = TEXT[i]
    if i in LIFT: y0 -= LIFT[i]; y1 -= LIFT[i]
    m = np.zeros(D.shape, np.float32); m[TOP + y0:TOP + y1, LEFT + x0:LEFT + x1] = 1
    m = cv2.GaussianBlur(m, (0, 0), 18)
    D = D * (1 - m) + np.median(D[TOP + y0:TOP + y1, LEFT + x0:LEFT + x1]) * m      # the lettering stays rigid
    D = cv2.GaussianBlur(D, (0, 0), 4)
    if i in FIG:      # the figure moves in the clip, but the depth map is the still slide's: inside the figure's zone the
        cx0, cy0, cx1, cy1 = FIG[i][1] or (0, -285, 1080, 1635)        # depth is smoothed so the parallax moves him rigidly
        zx0, zy0, zx1, zy1 = FIGZONE[i]; Wc, Hc = cx1 - cx0, cy1 - cy0  # instead of squeezing him through the old depth edges
        zm = np.zeros(D.shape, np.float32)
        zm[TOP + cy0 + int(Hc * zy0):TOP + cy0 + int(Hc * zy1), LEFT + cx0 + int(Wc * zx0):LEFT + cx0 + int(Wc * zx1)] = 1
        zm = cv2.GaussianBlur(zm, (0, 0), 60)
        D = D * (1 - zm) + cv2.GaussianBlur(D, (0, 0), 90) * zm
    hsv = cv2.cvtColor(np.clip(E, 0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32)
    gold = ((hsv[..., 0] > 8) & (hsv[..., 0] < 30) & (hsv[..., 1] > 70) & (hsv[..., 2] > 90)).astype(np.float32)
    gold = cv2.GaussianBlur(gold, (0, 0), 1.5)
    tm = np.zeros(D.shape, np.float32); tm[TOP + y0:TOP + y1, LEFT + x0:LEFT + x1] = 1
    gold *= 1 - tm                                # never light the lettering
    return dict(E=E, D=D.astype(np.float32), gold=gold)


# --- v3 + Runway: the figure in CARRY and CROWN moves (image-to-video clips, camera locked), blended in only
# inside a soft figure region; the line, the emblem and the rest of the slide stay the approved pixels.
FIG = {0: ('clip01.mp4', None), 2: ('clip03.mp4', None), 3: ('clip04.mp4', (750, 120, 990, 536)), 4: ('clip05.mp4', None)}
SPEED = {0: 1.0, 2: 1.0, 3: 1.0, 4: 0.48}   # CROWN slowed so he is still mid-stride, fully in frame, when the slide ends
FIGZONE = {0: (0.0, 0.2, 0.6, 0.8), 2: (0.18, 0.04, 0.98, 0.6), 3: (0.1, 0.45, 0.8, 0.9), 4: (0.35, 0.15, 1.0, 0.72)}   # where the figure moves (x0, y0, x1, y1 as fractions): no tracking points there
EMBLEM_PNG = 'ndch_emblem_gold_rgba.png'
EMBLEM = [(838, 1150, 918, 1230), (500, 1108, 580, 1188), (865, 770, 945, 850), (843, 1121, 923, 1201), (163, 1094, 243, 1174)]
_clips = {}
LAYER = {}
CLEAN = {}


def figure_frame(i, ts, P):
    """the slide with the clip's moving figure in it: only where the clip has changed since its first frame
    (accumulated, so the ground he left is clean too), never over the line or the emblem"""
    if i not in FIG or not os.path.exists(FIG[i][0]):
        return P['E']
    st = _clips.get(i)
    if st is None:
        cap = cv2.VideoCapture(FIG[i][0])
        cx0, cy0, cx1, cy1 = FIG[i][1] or (0, -285, 1080, 1635)        # slide px; None = the whole 9:16 frame
        W, H = cx1 - cx0, cy1 - cy0
        fy0, fx0 = TOP + cy0, LEFT + cx0                                # plate px
        st = _clips[i] = dict(cap=cap, fps=cap.get(cv2.CAP_PROP_FPS) or 24, n=int(cap.get(cv2.CAP_PROP_FRAME_COUNT)),
                              idx=-1, box=(fy0, fy0 + H, fx0, fx0 + W), ref=P['E'][fy0:fy0 + H, fx0:fx0 + W].copy(),
                              union=np.zeros((H, W), np.float32), W=W, H=H)
        keep = np.ones((H, W), np.float32)
        for bx in ((EMBLEM[i],) if i in LIFT else (TEXT[i], EMBLEM[i])):
            x0, y0, x1, y1 = bx; x0 -= cx0; x1 -= cx0; y0 -= cy0; y1 -= cy0
            keep[max(0, y0 - 24):max(0, y1 + 24), max(0, x0 - 24):max(0, x1 + 24)] = 0
        zx0, zy0, zx1, zy1 = FIGZONE[i]          # only where the figure moves: the models also relight the sky
        zone = np.zeros((H, W), np.float32); zone[int(H * zy0):int(H * zy1), int(W * zx0):int(W * zx1)] = 1
        r = np.minimum(np.arange(W), np.arange(W)[::-1]) / 90.0; c = np.minimum(np.arange(H), np.arange(H)[::-1]) / 90.0
        edge = np.clip(np.minimum(c[:, None], r[None, :]), 0, 1)   # fade before the region's edge: no seam
        st['keep'] = cv2.GaussianBlur(keep, (0, 0), 8) * cv2.GaussianBlur(zone, (0, 0), 30) * edge
    ft = min(max(ts, 0) * st['fps'] * SPEED[i], st['n'] - 1.001); want = int(ft) + 1
    while st['idx'] < want:
        ok, raw = st['cap'].read()
        if not ok: break
        st['idx'] += 1
        # stabilise: Runway drifts the camera a little even when told to lock it. Track background points
        # (away from the figure) from the first frame and warp each frame back onto it.
        g = cv2.cvtColor(raw, cv2.COLOR_BGR2GRAY)
        if i in FULLVID:                         # a real tracking shot: keep its camera; the emblem rides the stone it is set in
            k = g.shape[1] / 1080.0; x0, y0, x1, y1 = EMBLEM[i]
            if st['idx'] == 0:
                st['emb'] = np.zeros(2, np.float32)
            else:
                cx, cy = ((x0 + x1) / 2 + st['emb'][0]) * k, ((y0 + y1) / 2 + 285 + st['emb'][1]) * k
                m = np.zeros(g.shape, np.uint8); r = int(110 * k)
                m[max(0, int(cy) - r):int(cy) + r, max(0, int(cx) - r):int(cx) + r] = 255
                pts = cv2.goodFeaturesToTrack(st['gprev'], 120, 0.005, 4, mask=m)
                if pts is not None and len(pts) >= 6:
                    p2, ok2, _ = cv2.calcOpticalFlowPyrLK(st['gprev'], g, pts, None, winSize=(21, 21), maxLevel=3)
                    d = (p2[ok2 == 1] - pts[ok2 == 1]).reshape(-1, 2)
                    if len(d) >= 4: st['emb'] += np.median(d, 0) / k
            st['gprev'] = g
        elif st['idx'] == 0:
            h, w = g.shape; m = np.full(g.shape, 255, np.uint8)
            fx0, fy0, fx1, fy1 = FIGZONE[i]; m[int(h * fy0):int(h * fy1), int(w * fx0):int(w * fx1)] = 0
            st['g0'] = g; st['pts'] = cv2.goodFeaturesToTrack(g, 800, 0.01, 8, mask=m)
        else:
            p2, ok2, _ = cv2.calcOpticalFlowPyrLK(st['g0'], g, st['pts'], None, winSize=(31, 31), maxLevel=4)
            A, _ = cv2.estimateAffinePartial2D(p2[ok2 == 1], st['pts'][ok2 == 1], method=cv2.RANSAC, ransacReprojThreshold=2.0)
            if A is not None:
                raw = cv2.warpAffine(raw, A, (raw.shape[1], raw.shape[0]), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        f = cv2.resize(raw, (st['W'], st['H']), interpolation=cv2.INTER_AREA if raw.shape[1] > st['W'] else cv2.INTER_CUBIC).astype(np.float32)
        if st['idx'] == 0:                       # colour match the clip to the slide (per channel, whole frame)
            st['gain'] = (st['ref'].reshape(-1, 3).std(0) + 1e-3) / (f.reshape(-1, 3).std(0) + 1e-3)
            st['off'] = st['ref'].reshape(-1, 3).mean(0) - f.reshape(-1, 3).mean(0) * st['gain']
        f = f * st['gain'] + st['off']
        bl = cv2.GaussianBlur(f, (0, 0), 1.2); f = np.clip(f + 0.6 * (f - bl), 0, 255)
        if i in LAYER:                           # the clip still carries the old line (and lets it wander): any pale,
            hv = cv2.cvtColor(np.clip(f, 0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV)   # unsaturated letter pixel near it
            lm = ((hv[..., 2] > 70) & (hv[..., 1] < 100)).astype(np.float32) * LAYER[i][0]   # becomes the clean plate
            lm = cv2.GaussianBlur(cv2.dilate(lm, np.ones((9, 9), np.uint8)), (0, 0), 3)[..., None]
            cl = CLEAN[i][st['box'][0]:st['box'][1], st['box'][2]:st['box'][3]] if i in CLEAN else st['ref']
            f = f * (1 - lm) + cl * lm
        if st['idx'] == 0:
            st['f0'] = f
        d = cv2.GaussianBlur(np.abs(f - st['f0']).max(2), (0, 0), 3)
        dr = cv2.GaussianBlur(np.abs(f - st['ref']).max(2), (0, 0), 3)   # also where the slide still shows the old pose
        st['union'] = np.maximum(st['union'], ((d > 16) | ((d > 4 if st['idx'] else True) & (dr > 12))).astype(np.float32))   # frame 0: wherever the clip's pose already differs from the slide, so the opening never jumps
        m = cv2.dilate(st['union'], np.ones((31, 31), np.uint8))
        st['mask'] = np.ones((st['H'], st['W'], 1), np.float32) if i in FULLVID else np.clip(cv2.GaussianBlur(m, (0, 0), 10) * 1.4, 0, 1)[..., None] * st['keep'][..., None]
        st['fprev'] = st.get('f', f); st['f'] = f
    if 'f' not in st:
        return P['E']
    E = P['E'].copy(); fy0, fy1, fx0, fx1 = st['box']
    a = min(1.0, max(0.0, ft - (st['idx'] - 1)))
    f = st['fprev'] * (1 - a) + st['f'] * a
    E[fy0:fy1, fx0:fx1] = st['ref'] * (1 - st['mask']) + f * st['mask']
    if i in FULLVID:
        E = emblem_onto(E, i, st.get('emb', (0, 0)))
    if i in LAYER:                               # the line always sits on top
        ys2, xs, a, col = LAYER[i][1]; E[ys2, xs] = E[ys2, xs] * (1 - a[..., None]) + col * a[..., None]
    return E


def to_plate(i, u, extra=(0.0, 0.0, 1.0)):
    (a, b, par) = CAM[i][0], CAM[i][1], CAM[i][2]
    if i == 3:                                    # SUMMIT: the pull-back lands fast, then drifts
        e = 0.92 * ease(min(1, u / 0.15)) + 0.08 * u
    else:
        e = ease(u)
    cx = a[0] + (b[0] - a[0]) * e + extra[0]
    cy = a[1] + (b[1] - a[1]) * e + extra[1]
    z = (a[2] + (b[2] - a[2]) * e) * extra[2]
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
    img = cv2.remap(figure_frame(i, ts, P), mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    gold = cv2.remap(P['gold'], mx, my, cv2.INTER_LINEAR)
    sx = lambda px: W / 2 + (LEFT + px * K - cx) * z                     # slide px -> screen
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
        fog = cv2.remap(FOG, (XX * 0.6 + 230 * ts) % FOG.shape[1], (YY * 0.6) % FOG.shape[0], cv2.INTER_LINEAR)
        band = np.exp(-((YY - sy(1000)) / 300) ** 2) + 0.6 * np.exp(-((YY - sy(250)) / 260) ** 2)
        img = img * (1 - 0.4 * (fog * band)[..., None]) + (fog * band)[..., None] * 130
        sweep = np.exp(-(((XX + YY * 0.55) - (2400 - 1100 * ts)) / 240) ** 2)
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


def cloud(a, b, p):
    """a cloud bank rolls across the lens: it thickens to a full veil at the middle, so the two lines never overlap"""
    fog = cv2.remap(FOG, (XX * 0.5 + 1800 * p) % FOG.shape[1], (YY * 0.5) % FOG.shape[0], cv2.INTER_LINEAR)
    veil = np.clip(math.sin(math.pi * p) * 1.35 * (0.55 + 0.45 * fog), 0, 1)[..., None]
    base = a if p < 0.5 else b
    col = np.array([92, 96, 102], np.float32) * (0.7 + 0.5 * fog[..., None])
    return base * (1 - veil) + col * veil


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
                    img = cloud(img, frame(Ps, 4, ts - SL), 0.5 * v)
            if i > 0 and ts < HW:                  # incoming half of the join
                v = ts / HW
                if i == 1:
                    img = img * (1 + 0.9 * (1 - v) ** 3) + 70 * (1 - v) ** 3
                elif i == 2:
                    img = hscale(img, ease(v), 1 - v)
                elif i == 3:
                    img = vpush(frame(Ps, 2, ts + SL), img, 0.5 + 0.5 * v)
                elif i == 4:
                    img = cloud(frame(Ps, 3, ts + SL), img, 0.5 + 0.5 * v)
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
