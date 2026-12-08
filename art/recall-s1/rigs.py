"""THE RECALL S1 v6: rigs. Parts of the approved slides are cut out in code and moved with simple physics, so the
art itself moves (no generation):

  PRICE      the balance scale rocks on its pivot: the beam is a damped pendulum kicked at the cut and again
             on the line, and each pan hangs from its beam end and swings a beat behind it
  CLIMB      Anansi climbs: his body (with the free Wan clip's leg motion inside it) is pulled up the thread one
             step per beat, tilting into each pull, and the strand he leaves below him burns fresh gold
             ("No ladder was given. He spun one.")
  CALABASH   the same climb, heavier: one step every two beats, a deeper settle after each pull
  WRONG TURN the knotted thread trembles: a transverse wave runs along it, kicked at the cut and on the line

Every cut-out leaves a hole that is filled from its own surroundings (normalised blur), and a thread that ran
behind a moving part is redrawn from its own pixels, so nothing smears. All coordinates are slide px (1080x1350);
plates put the slide at (81, 429).
"""
import json, math
import numpy as np, cv2

SL, ST = 81, 429


def _fill(E, hole, sigma=22):
    """fill hole (0..1) from its surroundings: normalised blur of everything outside it"""
    w = (1 - hole).astype(np.float32)
    num = cv2.GaussianBlur(E * w[..., None], (0, 0), sigma)
    den = cv2.GaussianBlur(w, (0, 0), sigma)[..., None] + 1e-4
    out = E * w[..., None] + (num / den) * hole[..., None]
    return out


def _solid(binary, min_area=300, max_hole=1500):
    n, lab, st, _ = cv2.connectedComponentsWithStats(binary.astype(np.uint8), 8)
    keep = np.zeros_like(binary, np.uint8)
    for k in range(1, n):
        if st[k, cv2.CC_STAT_AREA] >= min_area: keep[lab == k] = 1
    keep = cv2.morphologyEx(keep, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    ff = keep.copy(); h, w = ff.shape; m = np.zeros((h + 2, w + 2), np.uint8)
    cv2.floodFill(ff, m, (0, 0), 1); holes = (ff == 0).astype(np.uint8)
    # fill only small holes (engraving gaps); the background enclosed between legs or chains stays open
    n2, lab2, st2, _ = cv2.connectedComponentsWithStats(holes, 8)
    for k in range(1, n2):
        if st2[k, cv2.CC_STAT_AREA] <= max_hole: keep[lab2 == k] = 1
    return keep


def _val(E):
    return cv2.cvtColor(np.clip(E, 0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV)[..., 2].astype(np.float32)


def _place(dst, spr, alpha, M):
    """composite sprite (crop-space BGR float + alpha) into dst with affine M (crop -> plate)"""
    H, W = dst.shape[:2]
    a = cv2.warpAffine(alpha, M, (W, H), flags=cv2.INTER_LINEAR)
    x, y, w, h = cv2.boundingRect((a > 0.003).astype(np.uint8))
    if w == 0: return dst
    Ms = M.copy(); Ms[:, 2] -= (x, y)
    s = cv2.warpAffine(spr, Ms, (w, h), flags=cv2.INTER_LINEAR)
    aa = a[y:y + h, x:x + w][..., None]
    dst[y:y + h, x:x + w] = dst[y:y + h, x:x + w] * (1 - aa) + s * aa
    return dst


# ---------------------------------------------------------------- PRICE: the scale
PIV = (540, 193); LEND = (289, 123); REND = (787, 267)


def build_price(d):
    E = d['E']
    V = _val(E)
    H, W = V.shape
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    P = np.array(PIV, np.float32) + (SL, ST); L = np.array(LEND, np.float32) + (SL, ST); R = np.array(REND, np.float32) + (SL, ST)
    # the beam: a band along L-R plus the boss
    v = R - L; ln = np.linalg.norm(v); u = v / ln
    s = ((xx - L[0]) * u[0] + (yy - L[1]) * u[1]); dperp = np.abs((xx - L[0]) * (-u[1]) + (yy - L[1]) * u[0])
    band = (s > -30) & (s < ln + 30) & (dperp < 30)
    boss = np.hypot(xx - P[0], yy - P[1]) < 46
    lit = V > 34

    def box(x0, y0, x1, y1):
        b = np.zeros((H, W), bool); b[y0 + ST:y1 + ST, x0 + SL:x1 + SL] = True; return b
    beam = _solid(lit & (band | boss), 200)
    lpan = _solid(lit & box(165, 118, 420, 408) & ~(band | boss), 200)
    rpan = _solid(lit & box(675, 255, 920, 548) & ~(band | boss), 200)
    hole = cv2.dilate(((beam | lpan | rpan) > 0).astype(np.uint8), np.ones((11, 11), np.uint8)).astype(np.float32)
    clean = _fill(E, hole, 26)
    # the thread from the boss down to his back stays in the plate: redraw it through the hole from its own column
    col = E[ST + 330:ST + 450, SL + 532:SL + 549].mean(0)          # x profile of the thread below the pans
    for y in range(ST + 236, ST + 330):
        if hole[y, SL + 540] > 0: clean[y, SL + 532:SL + 549] = col
    parts = []
    for m, hang in ((beam, P), (lpan, L), (rpan, R)):
        a = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.0)
        parts.append((a, hang))
    d['price'] = dict(clean=clean, parts=parts, P=P)


def _damped(t, A, period, tau):
    return 0.0 if t < 0 else A * math.exp(-t / tau) * math.sin(2 * math.pi * t / period)


def apply_price(d, t, kick2):
    r = d['price']; out = r['clean'].copy()
    th = _damped(t, 3.2, 1.35, 1.2) + _damped(t - kick2, 2.2, 1.35, 1.1)          # degrees, beam
    th_lag = _damped(t - 0.2, 3.2, 1.35, 1.2) + _damped(t - kick2 - 0.2, 2.2, 1.35, 1.1)
    (ab, P), (al, L), (ar, R) = r['parts']
    Mb = cv2.getRotationMatrix2D((float(P[0]), float(P[1])), th, 1.0)
    E = d['E']
    for a, hang in ((al, L), (ar, R)):
        h2 = Mb @ np.array([hang[0], hang[1], 1.0])
        phi = -1.6 * th_lag                                                     # the pan swings behind the beam
        M = cv2.getRotationMatrix2D((float(hang[0]), float(hang[1])), phi, 1.0); M[:, 2] += h2 - hang
        out = _place(out, E, a, M)
    out = _place(out, E, ab, Mb)
    return out


# ---------------------------------------------------------------- CLIMB / CALABASH: he goes up his thread
def build_climb(d, key, box, thread_x, rise, every, clip=None):
    """box: slide crop (x0,y0,x1,y1) holding him; thread_x: slide x of his thread"""
    E = d['E']; x0, y0, x1, y1 = box
    X0, Y0, X1, Y1 = x0 + SL, y0 + ST, x1 + SL, y1 + ST
    crop = E[Y0:Y1, X0:X1]
    V = _val(crop)
    tx = thread_x - x0
    body = (V > 36).astype(np.uint8)
    body[:, max(0, tx - 5):tx + 6] = 0                                  # his thread is not part of him
    body = _solid(body, 900)
    body = cv2.dilate(body, np.ones((5, 5), np.uint8))
    hole = np.zeros(E.shape[:2], np.float32)
    hole[Y0:Y1, X0:X1] = cv2.dilate(body, np.ones((21, 21), np.uint8)).astype(np.float32)
    clean = _fill(E, hole, 30)
    # the thread runs on through where he hung: redraw it from its own pixels above the hole
    ys = np.where(hole[:, SL + thread_x] > 0)[0]
    if len(ys):
        top = ys.min(); ref = E[top - 60:top - 10, SL + thread_x - 6:SL + thread_x + 7].mean(0); d[key + '_tref'] = ref
        for y in ys: clean[y, SL + thread_x - 6:SL + thread_x + 7] = ref
    d[key] = dict(clean=clean, box=(X0, Y0, X1, Y1), alpha0=cv2.GaussianBlur(body.astype(np.float32), (0, 0), 1.0),
                  tx=SL + thread_x, rise=rise, every=every, clip=clip)


def climb_offset(t, beat, rise, every, dur):
    """he rises in pulls on the beat: each pull takes 40% of its step, then he holds"""
    step = beat * every
    n = max(1, int(dur / step))
    k = min(n, int(t / step)); f = (t - k * step) / step
    pull = 0.0 if k >= n else min(1.0, f / 0.4)
    pull = pull * pull * (3 - 2 * pull)
    y = rise * (k + pull) / n
    tilt = (1.6 if k % 2 == 0 else -1.6) * math.sin(math.pi * min(1.0, f / 0.4)) if k < n else 0.0
    return y, tilt


def apply_climb(d, key, t, beat, dur, frame=None):
    r = d[key]; out = r['clean'].copy()
    X0, Y0, X1, Y1 = r['box']
    src = d['E'][Y0:Y1, X0:X1] if frame is None else frame
    alpha = r['alpha0']
    dx = 0.0
    if frame is not None:                                                # the Wan frame's own silhouette
        V = _val(frame); m = (V > 36).astype(np.uint8); h, w = m.shape
        tx = int(round(r['tx'] - X0))
        # v8: the clip's thread drifts while he drifts the other way. Find it each frame in the rows he is not in,
        # lock his grip onto the plate's thread, and cut the clip's own strand out of him (one thread, never two)
        body = _solid(cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8)), 900)
        ys_b = np.nonzero(body.sum(1))[0]
        lo, hi = max(0, tx - 45), min(w, tx + 46)
        if len(ys_b) and ys_b.max() + 80 < h:                           # the strand right under him
            prof = V[ys_b.max() + 5:ys_b.max() + 80, lo:hi].mean(0)
        else:
            prof = V[body.sum(1) == 0][:, lo:hi].mean(0)
        prof = np.convolve(prof, np.ones(3) / 3, 'same')
        wx = lo + int(np.argmax(prof))
        dx = float(tx - wx)
        wide = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((1, 13), np.uint8))   # runs wider than a thread
        tall = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((11, 1), np.uint8))   # near-vertical lines
        core = cv2.erode(body, np.ones((3, 3), np.uint8))
        cut = np.zeros_like(m); c0, c1 = max(0, wx - 28), min(w, wx + 29)
        cut[:, c0:c1] = (m & (1 - wide) & tall & (1 - core))[:, c0:c1]   # thin strands off his body: the clip's
        cut[:, max(0, wx - 5):wx + 6] |= (m & (1 - wide))[:, max(0, wx - 5):wx + 6]   # and the one he holds
        m = m * (1 - cut)
        m = cv2.dilate(_solid(m, 900), np.ones((5, 5), np.uint8)) * (1 - cv2.dilate(cut, np.ones((1, 3), np.uint8)))
        alpha = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.0)
    dy, tilt = climb_offset(t, beat, r['rise'], r['every'], dur)
    cx, cy = (X1 - X0) / 2, (Y1 - Y0) / 2
    M = cv2.getRotationMatrix2D((cx, cy), tilt, 1.0); M[:, 2] += (X0 + dx, Y0 - dy)
    # the strand he leaves below him burns fresh, then cools
    ys, xs = np.nonzero(alpha > 0.5)
    if len(ys):
        bottom = Y0 - dy + ys.max(); x = r['tx']
        H = out.shape[0]
        yy = np.arange(int(bottom), min(H, int(bottom + 420)))
        glow = np.exp(-(yy - bottom) / 160.0) * (0.85 + 0.15 * math.sin(t * 9))
        for k, w in ((0, 1.0), (1, 0.55), (2, 0.25), (3, 0.1)):
            for sgn in ((1, -1) if k else (1,)):
                xx = x + sgn * k
                out[yy, xx] = out[yy, xx] + (glow * w)[:, None] * np.array([70, 170, 255], np.float32)
    lim = ST + 105 - (Y0 - dy)                                          # crop row of the header band's foot
    if lim > 0:
        alpha = alpha.copy(); ramp = np.clip((np.arange(alpha.shape[0]) - lim) / 25.0, 0, 1)
        alpha *= ramp[:, None]
    out = _place(out, src.astype(np.float32), alpha, M)
    if frame is not None and key + '_tref' in d:
        # v8: the one true thread, laid back over him wherever his body is not in front of it
        H, W = out.shape[:2]
        occ = cv2.warpAffine(cv2.erode(body, np.ones((5, 5), np.uint8)).astype(np.float32), M, (W, H))
        occ = cv2.GaussianBlur(occ, (0, 0), 1.5)
        x = int(r['tx']); ref = d[key + '_tref']                         # 13 px column profile of the thread
        bg = (ref[0] + ref[-1]) / 2; line = np.clip(ref - bg, 0, None)  # the thread's own light over its dark
        top = ST + 105
        k = np.clip(1 - occ[top:, x - 6:x + 7], 0, 1)[..., None]
        seg = out[top:, x - 6:x + 7]
        out[top:, x - 6:x + 7] = np.maximum(seg, seg * (1 - k) + (bg + line) * k * 0 + np.maximum(seg, bg + line) * k * 0 + (seg * 0.35 + (bg + line) * 0.65) * k)
    return out


# ---------------------------------------------------------------- WRONG TURN: the knotted thread trembles
def build_wrong(d):
    E = d['E']; x0, y0, x1, y1 = 590 + SL, 280 + ST, 1000 + SL, 640 + ST
    crop = E[y0:y1, x0:x1]
    hsv = cv2.cvtColor(np.clip(crop, 0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV)
    # the thread: thin, warm and brighter than the floor around it
    V = hsv[..., 2].astype(np.float32); bg = cv2.GaussianBlur(V, (0, 0), 6)
    thin = ((V - bg) > 14) & (hsv[..., 0] > 6) & (hsv[..., 0] < 32) & (hsv[..., 1] > 60)
    thin = cv2.morphologyEx(thin.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(thin, 8)
    keep = np.zeros_like(thin)
    for k in range(1, n):
        if st[k, cv2.CC_STAT_AREA] > 25: keep[lab == k] = 1
    a = cv2.GaussianBlur(cv2.dilate(keep, np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 0.8)
    hole = np.zeros(E.shape[:2], np.float32); hole[y0:y1, x0:x1] = cv2.dilate(keep, np.ones((5, 5), np.uint8))
    d['wrong'] = dict(clean=_fill(E, hole, 6), box=(x0, y0, x1, y1), alpha=a, crop=crop.copy())


def apply_wrong(d, t, kick2):
    r = d['wrong']; out = r['clean'].copy(); x0, y0, x1, y1 = r['box']
    h, w = r['alpha'].shape
    A = 6.0 * math.exp(-t / 1.4) + (0 if t < kick2 else 5.0 * math.exp(-(t - kick2) / 1.2)) + 1.2
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    env = np.clip(xx / 120, 0, 1)                                       # fixed at his end, free out at the knot
    dy = A * env * np.sin(2 * math.pi * (xx / 170.0 - t * 1.7)) + 0.5 * A * env * np.sin(2 * math.pi * (yy / 140.0 - t * 1.3))
    mx, my = xx, yy - dy
    a = cv2.remap(r['alpha'], mx, my, cv2.INTER_LINEAR)
    c = cv2.remap(r['crop'], mx, my, cv2.INTER_LINEAR)
    out[y0:y1, x0:x1] = out[y0:y1, x0:x1] * (1 - a[..., None]) + c * a[..., None]
    return out


# ---------------------------------------------------------------- THRESHOLD: he reaches for the thread (v7 hook)
JOINT = (608, 622); TIP = (678, 544); THREAD_X = 676


def build_reach(d):
    """the upper part of his raised front leg, from the joint by his head to the tip on the thread"""
    E = d['E']; H, W = E.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    J = np.array(JOINT, np.float32) + (SL, ST); T = np.array(TIP, np.float32) + (SL, ST)
    v = T - J; ln = np.linalg.norm(v); u = v / ln
    s = ((xx - J[0]) * u[0] + (yy - J[1]) * u[1]) / ln
    dp = np.abs((xx - J[0]) * (-u[1]) + (yy - J[1]) * u[0])
    near = (s > 0.04) & (s < 1.08) & (dp < 24)
    lit = _val(E) > 40
    leg = _solid(lit & near, 300)
    leg[:, SL + THREAD_X - 2:SL + THREAD_X + 3] &= (s[:, SL + THREAD_X - 2:SL + THREAD_X + 3] < 0.97)   # not the thread above the tip
    a = cv2.GaussianBlur(leg.astype(np.float32), (0, 0), 1.0)
    # soft root: the leg's base blends into the joint so the rotation never opens a gap there
    a *= np.clip((s - 0.04) / 0.10, 0, 1)
    hole = cv2.dilate((leg > 0).astype(np.uint8), np.ones((9, 9), np.uint8)).astype(np.float32) * (s > 0.14)
    clean = _fill(E, hole, 16)
    ys = np.where(hole[:, SL + THREAD_X] > 0)[0]                         # redraw his thread through the hole
    if len(ys):
        ref = E[ys.max() + 8:ys.max() + 40, SL + THREAD_X - 4:SL + THREAD_X + 5].mean(0)
        for y in ys: clean[y, SL + THREAD_X - 4:SL + THREAD_X + 5] = ref
    d['reach'] = dict(clean=clean, alpha=a, J=J, T=T)


def reach_angle(t, beat):
    """reaches up on frame one and grips by half a beat, then tugs on each beat after the first"""
    if t < 0.5:
        f = t / 0.5; f = 1 - (1 - f) ** 3
        return -16.0 * (1 - f), True
    k = int((t - 0.19) / beat); ph = ((t - 0.19) / beat) - k
    tug = -3.2 * math.sin(math.pi * min(1.0, ph / 0.35)) if k >= 1 else 0.0
    return tug, ph < 0.1 and k >= 1


def apply_reach(d, t, beat):
    r = d['reach']; out = r['clean'].copy()
    ang, spark = reach_angle(t, beat)
    M = cv2.getRotationMatrix2D((float(r['J'][0]), float(r['J'][1])), ang, 1.0)
    out = _place(out, d['E'], r['alpha'], M)
    # where his tip meets the thread: a hot point that flares on each grip and tug
    tip = M @ np.array([r['T'][0], r['T'][1], 1.0])
    k = int((t - 0.19) / beat); ph = ((t - 0.19) / beat) - k
    flare = 0.55 + (0.9 * math.exp(-ph * 5) if k >= 1 else 0.9 * math.exp(-max(0.0, t - 0.4) * 5) * (t > 0.4))
    x0, y0 = int(tip[0]) - 40, int(tip[1]) - 40
    g = np.exp(-((np.arange(80)[None] - 40) ** 2 + (np.arange(80)[:, None] - 40) ** 2) / (2 * 9.0 ** 2))
    out[y0:y0 + 80, x0:x0 + 80] += (g * flare)[..., None] * np.array([90, 190, 255], np.float32)
    return out, (k if t >= 0.4 else -1), ph
